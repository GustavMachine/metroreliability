"""Reproduce the MetroPT-3 physical baseline and state evidence for a completed run."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.evaluate import evaluate


def evaluate_study(run_dir, events_path):
    run_dir = Path(run_dir)
    run = json.loads((run_dir / "run.json").read_text())
    config = json.loads((run_dir / "config.json").read_text())
    scores = pd.read_csv(
        run_dir / "test_scores.csv",
        usecols=["timestamp", "state", "segment_id", "reservoirs", "tp2", "lps"],
        parse_dates=["timestamp"],
    )
    events = pd.read_csv(events_path, parse_dates=["start", "end"])
    epoch = pd.Timestamp("1970-01-01")
    lead = pd.Timedelta(seconds=config["lead_s"])
    windows = []
    traces = []
    for event_id, start, end in events[["event_id", "start", "end"]].itertuples(index=False, name=None):
        if start - lead < scores.timestamp.min() or start > scores.timestamp.max():
            raise ValueError(f"Full lead window unavailable for {event_id}")
        windows.append({
            "id": event_id,
            "start": (start - epoch).total_seconds(),
            "end": (end - epoch).total_seconds(),
        })
        for phase, left, right in (("lead", start - lead, start), ("reported", start, end)):
            frame = scores[scores.timestamp.between(left, right, inclusive="left")]
            traces.append({
                "event": event_id,
                "phase": phase,
                "rows": len(frame),
                "states": frame.state.value_counts().to_dict(),
                "min_reservoir_bar": float(frame.reservoirs.min()) if len(frame) else None,
                "median_tp2_bar": float(frame.tp2.median()) if len(frame) else None,
                "lps_active": int(frame.lps.sum()),
            })

    # The publisher describes LPS activation below 7 bar. Use the reservoir
    # reading as a separate physical proxy and keep its own observed exposure.
    seconds = (scores.timestamp - epoch).dt.total_seconds()
    low_pressure = np.where(scores.reservoirs < 7.0, 1.0, 0.0)
    report = evaluate(
        zip(seconds, scores.segment_id, low_pressure),
        windows,
        1.0,
        config["persistence_s"],
        config["max_gap_s"],
        config["lead_s"],
    )
    payload = {
        "source_sha256": run["source_sha256"],
        "rule": "reservoirs < 7 bar",
        "persistence_s": config["persistence_s"],
        "evaluation": report,
        "event_traces": traces,
        "pressure_lps_counts": pd.crosstab(low_pressure, scores.lps).to_dict(),
    }
    (run_dir / "physical_baseline.json").write_text(json.dumps(payload, indent=2, allow_nan=False))
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run")
    parser.add_argument("--events", default="config/events.csv")
    args = parser.parse_args()
    evaluate_study(args.run, args.events)
