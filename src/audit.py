"""F00 raw data audit; no imputation or model fitting."""
import argparse, hashlib, json, re
from pathlib import Path
import pandas as pd
import numpy as np
ANALOG = ['tp2','tp3','h1','dv_pressure','reservoirs','oil_temperature','motor_current']
DIGITAL = ['comp','dv_eletric','towers','mpg','lps','pressure_switch','oil_level','caudal_impulses']
def normalize(s):
    return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def audit(path, events):
    df = pd.read_csv(path, low_memory=False)
    df.columns = [normalize(c) for c in df.columns]
    if 'dv_electric' in df and 'dv_eletric' not in df: df = df.rename(columns={'dv_electric':'dv_eletric'})
    if 'caudal_impulse' in df and 'caudal_impulses' not in df: df = df.rename(columns={'caudal_impulse':'caudal_impulses'})
    if df.columns.duplicated().any():
        return {'status':'FAIL_SCHEMA','reason':'duplicate normalized columns'}
    required = ['timestamp'] + ANALOG + DIGITAL
    missing = sorted(set(required)-set(df.columns))
    with open(path,'rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
    result={'sha256':digest,'rows':len(df),'expected_rows':1516948,'columns':list(df.columns),'missing_columns':missing,'nulls':df.isna().sum().to_dict(),'duplicate_rows':int(df.duplicated().sum())}
    if missing: return result | {'status':'FAIL_SCHEMA'}
    t=pd.to_datetime(df.timestamp,errors='coerce'); dt=t.diff().dt.total_seconds(); positive=dt[dt>0]; mode=float(positive.mode().iloc[0]) if len(positive) else None
    result.update({'start':str(t.min()),'end':str(t.max()),'invalid_timestamps':int(t.isna().sum()),'duplicate_timestamps':int(t.duplicated().sum()),'backward_steps':int((dt<0).sum()),'interval_counts_seconds':{str(k):int(v) for k,v in dt.value_counts().head(20).items()},'modal_positive_interval_s':mode,'gaps_gt_2x_mode':int((dt>2*mode).sum()) if mode else None})
    result['signals']={}
    for c in ANALOG+DIGITAL:
        x=pd.to_numeric(df[c],errors='coerce'); finite=x[np.isfinite(x)]
        result['signals'][c]={'invalid_or_nonfinite':int((~np.isfinite(x)).sum()),'min':float(finite.min()) if len(finite) else None,'max':float(finite.max()) if len(finite) else None,'distinct':int(x.nunique()),'unchanged_adjacent':int(x.eq(x.shift()).sum())}
        if c in DIGITAL: result['signals'][c]['nonbinary']=int((~x.isin([0,1]) & x.notna()).sum())
    result['index_steps'] = {}
    for c in ('index','unnamed_0'):
        if c in df:
            result['index_steps'][c] = {str(k):int(v) for k,v in pd.to_numeric(df[c],errors='coerce').diff().value_counts().head(20).items()}
    result['events']=[]
    for e in pd.read_csv(events).itertuples():
        a,b=pd.Timestamp(e.start),pd.Timestamp(e.end); mask=t.between(a,b); q=t[mask]
        result['events'].append({'id':e.event_id,'rows':int(mask.sum()),'first':str(q.min()),'last':str(q.max()),'source_note':e.quality_note,'coverage_fraction_nominal':min(1.0,len(q)/((b-a).total_seconds()/mode+1)) if mode else None})
    result['status']='REVIEW_REQUIRED' if len(df)!=1516948 or result['invalid_timestamps'] or result['backward_steps'] or result['duplicate_timestamps'] or result['duplicate_rows'] or any(v['invalid_or_nonfinite'] or v.get('nonbinary',0) for v in result['signals'].values()) or any(not e['rows'] for e in result['events']) else 'STRUCTURAL_CHECKS_PASS_REVIEW_REQUIRED'
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('csv'); p.add_argument('--events',default='config/events.csv'); p.add_argument('--out',default='reports/audit.json'); a=p.parse_args(); r=audit(a.csv,a.events); Path(a.out).parent.mkdir(parents=True,exist_ok=True); Path(a.out).write_text(json.dumps(r,indent=2,allow_nan=False)); print(r['status']); raise SystemExit(1 if r['status']=='FAIL_SCHEMA' else 0)
