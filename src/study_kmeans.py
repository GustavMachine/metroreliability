"""Exploratory state-conditioned k-means distance for the local MetroPT-3 study."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

from src.calibration import calibrate, ratios
from src.cycles import classify
from src.evaluate import evaluate
from src.monitor import chronological_masks


def learned_distances(frame, train, config):
    """Fit eight standardized prototypes per state using reference rows only."""
    rng = np.random.default_rng(2020)
    features = config["features"]
    output = pd.Series(np.nan, index=frame.index)
    for state in ("OFF", "LOADED", "UNLOADED"):
        mask = frame.state.eq(state)
        reference = frame.loc[mask & train, features].dropna().to_numpy(float)
        if len(reference) < 30:
            continue
        reference = reference[rng.choice(len(reference), min(4096, len(reference)), replace=False)]
        center, scale = reference.mean(axis=0), reference.std(axis=0)
        variable = scale > 0
        if not variable.any():
            continue
        fit = ((reference - center)[:, variable] / scale[variable])
        prototypes = fit[rng.choice(len(fit), 8, replace=False)].copy()
        for _ in range(12):
            assignments = ((fit[:, None] - prototypes) ** 2).sum(axis=2).argmin(axis=1)
            for index in range(len(prototypes)):
                members = fit[assignments == index]
                if len(members):
                    prototypes[index] = members.mean(axis=0)
        queries = frame.loc[mask & ~train, features].dropna()
        for start in range(0, len(queries), 32768):
            batch = queries.iloc[start:start + 32768]
            scaled = (batch.to_numpy() - center)[:, variable] / scale[variable]
            distances = ((scaled[:, None] - prototypes) ** 2).sum(axis=2)
            output.loc[batch.index] = np.sqrt(distances.min(axis=1))
    return output


def run_study(run_dir, events_path):
    run_dir = Path(run_dir)
    config = json.loads((run_dir / "config.json").read_text())
    run = json.loads((run_dir / "run.json").read_text())
    with closing(sqlite3.connect(run_dir / "etl" / "asset.sqlite")) as db:
        frame = pd.read_sql_query("SELECT * FROM observations ORDER BY timestamp", db,
                                  parse_dates=["timestamp"])
    frame["state"] = classify(frame, config["off_max"], config["load_min"], config["loaded_comp"])
    train, calibration, test = chronological_masks(frame, config["train_end"], config["calibration_end"])
    events = pd.read_csv(events_path, parse_dates=["start", "end"])
    lead = pd.Timedelta(seconds=config["lead_s"])
    epoch = pd.Timestamp("1970-01-01")
    clean = pd.Series(True, index=frame.index)
    episodes = []
    for event_id, start, end in events[["event_id", "start", "end"]].itertuples(index=False, name=None):
        clean &= ~frame.timestamp.between(start - lead, end, inclusive="left")
        if start - lead >= pd.Timestamp(config["calibration_end"]) and start <= frame.timestamp.max():
            episodes.append({
                "id": event_id,
                "start": (start - epoch).total_seconds(),
                "end": (end - epoch).total_seconds(),
            })

    scores = learned_distances(frame, train & clean, config).rename("distance").to_frame()
    cal = calibration & clean
    limits = calibrate(frame[cal], scores[cal].assign(robust_max=np.nan),
                       config["quantile"], config["min_calibration_samples"])
    held = frame[test]
    ratio = ratios(held, scores[test], limits, "distance")
    seconds = (held.timestamp - epoch).dt.total_seconds()
    report = evaluate(zip(seconds, held.segment_id, ratio), episodes, 1.0,
                      config["persistence_s"], config["max_gap_s"], config["lead_s"])
    payload = {
        "source_sha256": run["source_sha256"],
        "status": "EXPLORATORY_KMEANS",
        "thresholds": limits["distance"],
        "evaluation": report,
    }
    (run_dir / "kmeans.json").write_text(json.dumps(payload, indent=2, allow_nan=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run")
    parser.add_argument("--events", default="config/events.csv")
    args = parser.parse_args()
    run_study(args.run, args.events)
