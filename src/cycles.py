"""Candidate operational segmentation. Thresholds require explicit calibration."""
import argparse, json, sqlite3
from contextlib import closing
from pathlib import Path
import numpy as np
import pandas as pd

def classify(frame, off_max, load_min, loaded_comp):
    """Classify samples by current and inlet valve polarity."""
    current = frame.motor_current
    inlet_loaded = frame.comp.eq(loaded_comp)
    return np.select(
        [
            current.between(0, off_max),
            current.ge(load_min) & inlet_loaded,
            current.gt(off_max) & current.lt(load_min) & ~inlet_loaded,
        ],
        ['OFF', 'LOADED', 'UNLOADED'],
        default='UNKNOWN',
    )


def analyze(d, off_max, load_min, loaded_comp):
    if not np.isfinite([off_max,load_min]).all() or not 0<=off_max<load_min or loaded_comp not in (0,1):
        raise ValueError('Invalid calibration')
    d=d.copy().sort_values('timestamp').reset_index(drop=True)
    d['timestamp']=pd.to_datetime(d.timestamp)
    if d.timestamp.duplicated().any(): raise ValueError('Duplicate timestamps')
    d['state'] = classify(d, off_max, load_min, loaded_comp)
    boundary=d.segment_id.ne(d.segment_id.shift())|d.state.ne(d.state.shift())
    d['run_id']=boundary.cumsum()
    runs=[]
    for rid,g in d.groupby('run_id',sort=False):
        duration=(g.timestamp.iloc[-1]-g.timestamp.iloc[0]).total_seconds()
        delta=float(g.reservoirs.iloc[-1]-g.reservoirs.iloc[0])
        runs.append(dict(run_id=int(rid),segment_id=int(g.segment_id.iloc[0]),state=g.state.iloc[0],start=g.timestamp.iloc[0],end=g.timestamp.iloc[-1],samples=len(g),observed_seconds=duration,pressure_delta_bar=delta,pressure_rate_bar_s=delta/duration if duration>0 else None))
    r=pd.DataFrame(runs,columns=['run_id','segment_id','state','start','end','samples','observed_seconds','pressure_delta_bar','pressure_rate_bar_s'])
    r['complete_run']=(r.segment_id.eq(r.segment_id.shift()) & r.segment_id.eq(r.segment_id.shift(-1)) & r.state.ne('UNKNOWN') & r.state.shift().isin(['OFF','LOADED','UNLOADED']) & r.state.shift(-1).isin(['OFF','LOADED','UNLOADED']))
    # A cycle is a loaded onset to the next loaded onset, without unknown states or gaps.
    cycles=[]
    for _,g in r.groupby('segment_id'):
        g=g.reset_index(drop=True); starts=g.index[(g.state=='LOADED') & g.complete_run].tolist()
        for a,b in zip(starts,starts[1:]):
            part=g.iloc[a:b]; end=g.start.iloc[b]; duration=(end-g.start.iloc[a]).total_seconds()
            if 'UNKNOWN' in set(part.state) or duration<=0: continue
            loaded=(g.start.iloc[a+1]-g.start.iloc[a]).total_seconds()
            cycles.append(dict(segment_id=int(g.segment_id.iloc[a]),start=g.start.iloc[a],end=end,cycle_seconds=duration,loaded_seconds=loaded,loaded_fraction=loaded/duration))
    return d,r,pd.DataFrame(cycles,columns=['segment_id','start','end','cycle_seconds','loaded_seconds','loaded_fraction'])

def main():
    p=argparse.ArgumentParser(); p.add_argument('database'); p.add_argument('--off-max',type=float,required=True); p.add_argument('--load-min',type=float,required=True); p.add_argument('--loaded-comp',type=int,choices=[0,1],required=True); p.add_argument('--out',default='data/candidate_cycles'); a=p.parse_args()
    with closing(sqlite3.connect(a.database)) as db: d=pd.read_sql_query('SELECT * FROM observations ORDER BY timestamp',db)
    _,r,c=analyze(d,a.off_max,a.load_min,a.loaded_comp); out=Path(a.out); out.mkdir(parents=True,exist_ok=True); r.to_csv(out/'runs.csv',index=False); c.to_csv(out/'cycles.csv',index=False)
    (out/'manifest.json').write_text(json.dumps({'status':'UNVALIDATED_CANDIDATE','off_max':a.off_max,'load_min':a.load_min,'loaded_comp':a.loaded_comp,'runs':len(r),'cycles':len(c)},indent=2))
if __name__=='__main__': main()
