"""Walk-forward episode evaluation; policies fixed before held-out scoring."""
import pandas as pd
import numpy as np
from src.monitor import Monitor
from src.calibration import calibrate, ratios, METHODS
from src.evaluate import evaluate, hypothetical_cost


def walk_forward(frame, events, features, calibration_s, lead_s, policies, max_gap_s, min_samples=30):
    d=frame.copy(); d.timestamp=pd.to_datetime(d.timestamp)
    if d.timestamp.isna().any() or not d.timestamp.is_monotonic_increasing or d.timestamp.duplicated().any(): raise ValueError('Invalid time axis')
    if not np.isfinite([calibration_s,lead_s,max_gap_s]).all() or calibration_s<=0 or lead_s<0 or max_gap_s<=0: raise ValueError('Invalid windows')
    ev=sorted(events,key=lambda e:e['start']); windows=[]; ids=set()
    for e in ev:
        a,b=pd.Timestamp(e['start']),pd.Timestamp(e['end']); start=a-pd.Timedelta(seconds=lead_s)
        if pd.isna(a) or pd.isna(b) or a>=b or e['id'] in ids or (windows and start<windows[-1][2]): raise ValueError('Invalid episode windows')
        windows.append((e['id'],start,b,a)); ids.add(e['id'])
    clean=pd.Series(True,index=d.index)
    for _,a,b,_ in windows: clean &= ~d.timestamp.between(a,b,inclusive='left')
    results=[]
    for eid,start,end,onset in windows:
        cutoff=start-pd.Timedelta(seconds=calibration_s)
        train=d[(d.timestamp<cutoff)&clean]; cal=d[(d.timestamp>=cutoff)&(d.timestamp<start)&clean]
        held=d[d.timestamp.between(start,end,inclusive='both')]
        model=Monitor(features,min_samples=min_samples).fit(train,cutoff)
        cs=model.score(cal); hs=model.score(held)
        for p in policies:
            limits=calibrate(cal,cs,p['quantile'],min_samples)
            for method in METHODS:
                r=ratios(held,hs,limits,method)
                samples=[((t-pd.Timestamp('1970-01-01')).total_seconds(),s,float(v)) for t,s,v in zip(held.timestamp,held.segment_id,r)]
                report=evaluate(samples,[dict(id=eid,start=(onset-pd.Timestamp('1970-01-01')).total_seconds(),end=(end-pd.Timestamp('1970-01-01')).total_seconds())],1.,p['persistence_s'],max_gap_s,lead_s)
                results.append(dict(episode=eid,method=method,policy=dict(p),train_rows=len(train),calibration_rows=len(cal),test_rows=len(held),scored_rows=int(r.notna().sum()),train_end=cutoff.isoformat(),test_start=start.isoformat(),report=report))
    return results


def policy_costs(report, scenarios):
    return [dict(scenario=dict(s),hypothetical_cost=hypothetical_cost(report,s['inspection_cost'],s['missed_event_cost'])) for s in scenarios]
