"""Bounded candidate condition view; no inferred probability of failure."""
import json, math
from pathlib import Path
import pandas as pd

def export_condition(frame, report, threshold, source_hash, out, limit=20000):
    if not math.isfinite(threshold) or threshold<=0: raise ValueError('Positive threshold required')
    if not 1<=limit<=20000: raise ValueError('Invalid limit')
    d=frame.iloc[:limit].copy()
    cols=['timestamp','segment_id','state','distance','robust_max','top_feature','status']
    rows=json.loads(d[cols].to_json(orient='records',date_format='iso'))
    payload=dict(status='CANDIDATE_CONDITION',source_sha256=source_hash,threshold=threshold,rows=rows,total_scored_period_rows=len(frame),alerts=report['alerts'],episodes=report['episodes'],observed_hours=report['observed_hours'],unmatched_per_hour=report['unmatched_per_hour'])
    Path(out).write_text(json.dumps(payload,allow_nan=False)); return payload
