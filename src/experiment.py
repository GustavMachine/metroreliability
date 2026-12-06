"""Explicit opt-in experiment; episode windows are not continuous exposure."""
import json
from pathlib import Path
import pandas as pd
from src.validation import walk_forward, policy_costs


def export_experiment(frame, events, config, source_sha256, out):
    w=config['walk_forward']; out=Path(out)
    policies=w['policies']; scenarios=w.get('cost_scenarios',[])
    if not policies or len(policies)>20 or len(scenarios)>20:
        raise ValueError('Require 1–20 policies and at most 20 scenarios')
    ev=[dict(id=e.event_id,start=e.start,end=e.end) for e in events.itertuples()]
    folds=walk_forward(frame,ev,config['features'],w['calibration_s'],config['lead_s'],policies,config['max_gap_s'],w.get('min_samples',30))
    rows=[]
    for f in folds:
        e=f['report']['episodes'][0]
        rows.append(dict(episode=f['episode'],method=f['method'],policy=f['policy'],train_rows=f['train_rows'],calibration_rows=f['calibration_rows'],test_rows=f['test_rows'],scored_rows=f['scored_rows'],status=e['status'],lead_s=e['lead_s'],coverage_fraction=e['coverage_fraction'],alerts=len(f['report']['alerts']),costs=policy_costs(f['report'],scenarios)))
    payload=dict(status='CANDIDATE_EPISODE_EXPERIMENT',source_sha256=source_sha256,rows=rows,folds=folds)
    (out/'walk_forward.json').write_text(json.dumps(payload,indent=2,allow_nan=False))
    pd.DataFrame([{**r,'policy':json.dumps(r['policy']),'costs':json.dumps(r['costs'])} for r in rows]).to_csv(out/'walk_forward.csv',index=False)
    return payload
