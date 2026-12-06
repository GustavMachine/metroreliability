"""Frozen, retrospective alternative detector study for MetroPT-3."""
import argparse
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import cast

import pandas as pd

from src.alerts import persistence

BIN = pd.Timedelta(minutes=5)
DAY = pd.Timedelta(hours=24)
EPOCH = pd.Timestamp("1970-01-01")
FEATURES = ["loaded_duty", "pressure_deficit", "pressure_gradient"]
TRAIN_END = pd.Timestamp("2020-03-01")
CALIBRATION_END = pd.Timestamp("2020-04-01")
PROTOCOL = Path(__file__).resolve().parents[1] / "docs" / "v1-protocol.md"


def block_features(frame: pd.DataFrame) -> pd.DataFrame:
    start = frame.timestamp.dt.floor("5min")
    valid = start.eq(start.shift()) & frame.segment_id.eq(frame.segment_id.shift())
    seconds = frame.dt_s.where(valid, 0).fillna(0)
    weighted = pd.DataFrame({
        "observed_seconds": seconds,
        "loaded_duty": seconds * (frame.motor_current.ge(5.5) & frame.comp.eq(0)),
        "pressure_deficit": seconds * (8.2 - frame.reservoirs).clip(lower=0),
        "pressure_gradient": seconds * (frame.tp3 - frame.reservoirs).clip(lower=0),
    })
    result = cast(pd.DataFrame, weighted.groupby(start + BIN).sum())
    result[FEATURES] = result[FEATURES].div(
        result.observed_seconds.where(result.observed_seconds.ge(240)), axis=0,
    )
    return result


def ewma_scores(standardized: pd.DataFrame) -> pd.Series:
    valid = standardized.dropna()
    group = valid.index.to_series().diff().ne(BIN).cumsum()
    smooth = valid.groupby(group).transform(
        lambda values: values.ewm(alpha=0.25, adjust=False, min_periods=4).mean()
    )
    return smooth.max(axis=1).reindex(standardized.index)


def evaluate_bins(test: pd.DataFrame, score: pd.Series, threshold, events):
    index = pd.DatetimeIndex(score.index)
    seconds = (index - EPOCH).total_seconds()
    alerts = persistence(
        zip(seconds, [1] * len(score), score.to_numpy()),
        threshold,
        BIN.total_seconds(),
        BIN.total_seconds(),
    )
    times = [EPOCH + pd.Timedelta(seconds=a["time_s"]) for a in alerts]
    outside = pd.Series(True, index=score.index)
    outside_alerts = set(times)
    episodes = []
    for event_id, start, end in events:
        outside &= ~((score.index > start - DAY) & (score.index - BIN < end))
        outside_alerts.difference_update(t for t in times if start - DAY <= t < end)
        lead = {}
        for hours in (1, 6, 24):
            duration = pd.Timedelta(hours=hours)
            left = start - duration
            hits = [t for t in times if left <= t < start]
            qualified = cast(pd.Series, score.loc[(index >= left) & (index < start)])
            lead[str(hours)] = {
                "activations": len(hits),
                "first_alert": hits[0].isoformat() if hits else None,
                "lead_seconds": (start - hits[0]).total_seconds() if hits else None,
                "eligible_bins": int(qualified.count()),
                "expected_bins": int(duration.total_seconds() / BIN.total_seconds()),
            }
        during = [t for t in times if start <= t < end]
        episodes.append({
            "id": event_id,
            "lead_hours": lead,
            "during_activations": len(during),
            "first_during_alert": during[0].isoformat() if during else None,
        })
    observed_days = float(test.observed_seconds[outside & score.notna()].sum()) / DAY.total_seconds()
    return {
        "threshold": threshold,
        "activations": len(alerts),
        "eligible_bins": int(score.count()),
        "total_clock_bins": int((index[-1] - CALIBRATION_END).total_seconds() / BIN.total_seconds()),
        "unmatched_activations": len(outside_alerts),
        "outside_observed_hours": observed_days * 24,
        "unmatched_per_observed_day": len(outside_alerts) / observed_days if observed_days else None,
        "episodes": episodes,
    }


def diagnose_prior(run_dir, events):
    scores = pd.read_csv(
        run_dir / "test_scores.csv",
        parse_dates=["timestamp"],
        usecols=["timestamp", "segment_id", "reservoirs", "state", "distance_ratio", "robust_max_ratio"],
    )
    result = []
    for event_id, start, _ in events:
        lead = cast(pd.DataFrame, scores.loc[scores.timestamp.between(
            start - pd.Timedelta(hours=6), start, inclusive="left",
        )])
        entry = {
            "id": event_id,
            "raw_samples": len(lead),
            "unknown_samples": int(lead.state.eq("UNKNOWN").sum()),
            "min_reservoir_bar": float(lead.reservoirs.min()),
            "methods": {},
        }
        for name in ("distance", "robust_max"):
            ratio = cast(pd.Series, lead[name + "_ratio"])
            above = ratio.ge(1)
            breaks = ~above | ~above.shift(fill_value=False) | lead.segment_id.ne(lead.segment_id.shift())
            elapsed = lead[above].groupby(breaks.cumsum()).timestamp.agg(["min", "max"])
            longest = (elapsed["max"] - elapsed["min"]).dt.total_seconds()
            entry["methods"][name] = {
                "scored_samples": int(ratio.count()),
                "above_threshold_samples": int(above.sum()),
                "maximum_ratio": float(ratio.max()) if ratio.notna().any() else None,
                "longest_above_seconds": float(longest.max()) if len(longest) else 0,
            }
        result.append(entry)
    return result


def run_study(run_dir, events_path, out):
    run_dir = Path(run_dir)
    manifest = json.loads((run_dir / "etl" / "manifest.json").read_text())
    run = json.loads((run_dir / "run.json").read_text())
    if manifest["source_sha256"] != run["source_sha256"] or manifest["max_gap_s"] != 13:
        raise ValueError("Use the original integrated MetroPT-3 study with the 13-second gap limit")
    events = list(pd.read_csv(events_path, parse_dates=["start", "end"])[
        ["event_id", "start", "end"]
    ].itertuples(index=False, name=None))
    if not events or any(start - DAY < CALIBRATION_END or end <= start for _, start, end in events):
        raise ValueError("Every episode and lead window must be held out")

    with closing(sqlite3.connect(run_dir / "etl" / "asset.sqlite")) as db:
        select = "SELECT timestamp, segment_id, dt_s, motor_current, comp, reservoirs, tp3 FROM observations"
        train, cal, test = [
            block_features(pd.read_sql_query(
                f"{select} WHERE {predicate} ORDER BY timestamp",
                db, params=list(boundaries), parse_dates=["timestamp"],
            ))
            for predicate, boundaries in (
                ("timestamp < ?", (str(TRAIN_END),)),
                ("timestamp >= ? AND timestamp < ?", (str(TRAIN_END), str(CALIBRATION_END))),
                ("timestamp >= ?", (str(CALIBRATION_END),)),
            )
        ]
    reference = cast(pd.DataFrame, train[FEATURES])
    center = cast(pd.Series, reference.median())
    mad = cast(pd.Series, reference.sub(center).abs().median()) * 1.4826
    scale = mad.where(mad.gt(0), reference.std())
    eligible = scale[scale.gt(0)].index
    scale = scale.loc[eligible]
    if scale.empty:
        raise ValueError("February has no variable feature")
    cal_z = cast(pd.DataFrame, cal[eligible]).sub(center[eligible]).div(scale)
    test_z = cast(pd.DataFrame, test[eligible]).sub(center[eligible]).div(scale)
    methods = {}
    for name, calibration, held in (
        ("directional_max", cal_z.max(axis=1), test_z.max(axis=1)),
        ("directional_ewma", ewma_scores(cal_z), ewma_scores(test_z)),
    ):
        threshold = float(calibration.quantile(0.995))
        if not pd.notna(threshold):
            raise ValueError(f"{name} has no calibration scores")
        methods[name] = evaluate_bins(test, held, threshold, events)
        methods[name]["calibration_eligible_bins"] = int(calibration.count())
    result = {
        "source_sha256": run["source_sha256"],
        "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "training_eligible_bins": int(reference.dropna().shape[0]),
        "feature_reference": {"median": cast(pd.Series, center.loc[eligible]).to_dict(), "scale": scale.to_dict()},
        "methods": methods,
        "v0_16_diagnostics": diagnose_prior(run_dir, events),
    }
    Path(out).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run")
    parser.add_argument("--events", default="config/events.csv")
    parser.add_argument("--out", default="reports/v1-retrospective.json")
    args = parser.parse_args()
    run_study(args.run, args.events, args.out)
