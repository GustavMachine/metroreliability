"""F01/F02 candidate pipeline. No empirical approval implied."""
import argparse, hashlib, json, sqlite3
from contextlib import closing
from pathlib import Path
import numpy as np
import pandas as pd
from src.audit import ANALOG, DIGITAL, normalize

SIGNALS=ANALOG+DIGITAL

def transform(raw, *, max_gap_s=None):
    if max_gap_s is not None and (not np.isfinite(max_gap_s) or max_gap_s <= 0):
        raise ValueError("max_gap_s must be finite and positive")
    d=raw.copy(); d.columns=[normalize(c) for c in d.columns]
    d=d.rename(columns={'dv_electric':'dv_eletric','caudal_impulse':'caudal_impulses'})
    if d.columns.duplicated().any(): raise ValueError('Ambiguous columns')
    d=d[['timestamp']+SIGNALS].copy()
    d.insert(0,'source_row',np.arange(len(d)))
    d['timestamp']=pd.to_datetime(d.timestamp,errors='coerce')
    for c in SIGNALS: d[c]=pd.to_numeric(d[c],errors='coerce').replace([np.inf,-np.inf],np.nan)
    valid=d.timestamp.notna() & ~d.timestamp.duplicated(keep=False) & d[SIGNALS].notna().all(axis=1) & d[DIGITAL].isin([0,1]).all(axis=1)
    rejected=d.loc[~valid].copy(); d=d.loc[valid].sort_values('timestamp').reset_index(drop=True)
    dt=d.timestamp.diff().dt.total_seconds(); mode=dt[dt>0].mode(); cadence=float(mode.iloc[0]) if len(mode) else None
    within_cadence = dt.eq(cadence) if max_gap_s is None else dt.gt(0) & dt.le(max_gap_s)
    boundary = ~within_cadence | d.source_row.diff().ne(1)
    d['segment_id']=boundary.cumsum(); d['dt_s']=dt.mask(boundary)
    d['reservoir_rate_bar_s']=d.reservoirs.diff()/d.dt_s
    d['tp2_tp3_bar']=d.tp2-d.tp3
    d['oil_rate_c_s']=d.oil_temperature.diff()/d.dt_s
    return d,rejected,cadence

def build(path,out, *, max_gap_s=None):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    raw=pd.read_csv(path,low_memory=False); d,r,c=transform(raw, max_gap_s=max_gap_s)
    tmp=out/'asset.tmp.sqlite'; final=out/'asset.sqlite'
    tmp.unlink(missing_ok=True)
    with closing(sqlite3.connect(tmp)) as db, db:
        d.to_sql('observations',db,index=False,if_exists='fail'); r.to_sql('quarantine',db,index=False,if_exists='fail')
        db.execute('CREATE UNIQUE INDEX obs_time ON observations(timestamp)'); db.execute('CREATE INDEX obs_segment ON observations(segment_id, timestamp)')
        db.execute('CREATE VIEW hourly_condition AS SELECT substr(timestamp,1,13) AS hour, count(*) AS samples, avg(reservoirs) AS mean_pressure_bar, min(reservoirs) AS min_pressure_bar, avg(motor_current) AS mean_current_a, avg(oil_temperature) AS mean_oil_c FROM observations GROUP BY 1')
    tmp.replace(final)
    with open(path,'rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
    report={'status':'CANDIDATE_NOT_APPROVED','source_sha256':sha,'input_rows':len(raw),'accepted_rows':len(d),'quarantined_rows':len(r),'modal_cadence_s':c,'segments':int(d.segment_id.nunique())}
    report['max_gap_s'] = max_gap_s
    assert len(raw)==len(d)+len(r)
    (out/'manifest.json').write_text(json.dumps(report,indent=2)); return report
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('csv'); p.add_argument('--out',default='data/processed'); a=p.parse_args(); print(build(a.csv,a.out))
