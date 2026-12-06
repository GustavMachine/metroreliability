"""Candidate maintenance facts, exported only after configured evaluation."""
from pathlib import Path
import pandas as pd


def export_maintenance(cycles, report, out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    c=cycles.copy(); c.insert(0,'cycle_id',range(1,len(c)+1))
    c['date_key']=pd.to_datetime(c['start']).dt.strftime('%Y-%m-%d')
    a=pd.DataFrame(report['alerts'],columns=['time_s','segment','onset_s','score'])
    a.insert(0,'alert_id',range(1,len(a)+1))
    a['date_key']=pd.to_datetime(a.time_s,unit='s').dt.strftime('%Y-%m-%d')
    e=pd.DataFrame(report['episodes'],columns=['id','first_alert_s','lead_s','coverage_fraction','status'])
    c.to_csv(out/'fact_cycle.csv',index=False); a.to_csv(out/'fact_alert.csv',index=False); e.to_csv(out/'fact_episode.csv',index=False)
