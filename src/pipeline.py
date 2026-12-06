"""Reproducible integration; candidate outputs only, never automatic approval."""
import argparse, json, sqlite3
from contextlib import closing
from pathlib import Path
import pandas as pd
from src.audit import audit
from src.prepare import build
from src.export_bi import export as bi_export
from src.export_dashboard import export as dashboard_export
from src.cycles import analyze
from src.monitor import Monitor, chronological_masks
from src.evaluate import evaluate
from src.calibration import calibrate, ratios, METHODS
from src.alerts import durations
from src.export_condition import export_condition
from src.export_maintenance import export_maintenance
from src.experiment import export_experiment


def run(csv, events, out, config=None):
    out=Path(out); out.mkdir(parents=True,exist_ok=False)
    a=audit(csv,events)
    (out/'audit.json').write_text(json.dumps(a,indent=2,allow_nan=False))
    if a['status']=='FAIL_SCHEMA': raise ValueError('Schema audit failed')
    m=build(csv,out/'etl',max_gap_s=config.get('max_gap_s') if config else None); db=out/'etl'/'asset.sqlite'
    if a['sha256']!=m['source_sha256']: raise ValueError('Source changed during processing')
    bi_export(db,out/'bi')
    with closing(sqlite3.connect(db)) as con:
        d=pd.read_sql_query('SELECT * FROM observations ORDER BY timestamp',con)
    if d.empty: raise ValueError('No accepted observations')
    d.timestamp=pd.to_datetime(d.timestamp)
    start=d.timestamp.iloc[0]; end=min(start+pd.Timedelta(hours=12),d.timestamp.iloc[min(len(d)-1,19999)]+pd.Timedelta(microseconds=1))
    dashboard_export(db,start,end,out/'historical.json')
    result={'status':'CANDIDATE_NOT_APPROVED','source_sha256':m['source_sha256'],'rows':len(d),'monitor':'NOT_RUN_NO_REVIEWED_CONFIG'}
    if config is not None:
        c=config; (out/'config.json').write_text(json.dumps(c,indent=2))
        d,r,cycles=analyze(d,c['off_max'],c['load_min'],c['loaded_comp'])
        r.to_csv(out/'runs.csv',index=False); cycles.to_csv(out/'cycles.csv',index=False)
        train,cal,test=chronological_masks(d,c['train_end'],c['calibration_end'])
        ev=pd.read_csv(events); ev.start=pd.to_datetime(ev.start); ev.end=pd.to_datetime(ev.end)
        lead=pd.Timedelta(seconds=c['lead_s']); cutoff=pd.Timestamp(c['calibration_end'])
        # Keep known episode and lead windows out of baseline and calibration.
        clean=pd.Series(True,index=d.index)
        for e in ev.itertuples(): clean &= ~d.timestamp.between(e.start-lead,e.end,inclusive='left')
        model=Monitor(c['features']).fit(d[train&clean],c['train_end'])
        calibration=d[cal&clean]; scores=model.score(calibration)
        limits=calibrate(calibration,scores,c['quantile'],c.get('min_calibration_samples',30))
        if not limits['distance']: raise ValueError('No valid state calibration thresholds')
        held=d[test].copy()
        if held.empty: raise ValueError('Empty held-out period')
        scores=model.score(held); held=held.join(scores)
        def seconds(t): return (pd.Timestamp(t)-pd.Timestamp('1970-01-01')).total_seconds()
        episodes=[dict(id=e.event_id,start=seconds(e.start),end=seconds(e.end)) for e in ev.itertuples() if e.start-lead>=cutoff and e.start<=held.timestamp.max()]
        comparison={}
        for method in METHODS:
            ratio=ratios(held,scores,limits,method)
            held[method+'_ratio']=ratio
            samples=[(seconds(t),s,float(v)) for t,s,v in zip(held.timestamp,held.segment_id,ratio)]
            report=evaluate(samples,episodes,1.,c['persistence_s'],c['max_gap_s'],c['lead_s'])
            report['alerts']=durations(samples,1.,c['persistence_s'],c['max_gap_s'])
            comparison[method]=report
        held.to_csv(out/'test_scores.csv',index=False)
        (out/'comparison.json').write_text(json.dumps(comparison,indent=2,allow_nan=False))
        (out/'thresholds.json').write_text(json.dumps(limits,indent=2,allow_nan=False))
        report=comparison['distance']; threshold=1.
        held['distance_raw']=held.distance; held['distance']=held.distance_ratio
        held.loc[held.distance.isna(),'status']='UNSCORABLE'
        export_maintenance(cycles,report,out/"bi")
        (out/'evaluation.json').write_text(json.dumps(report,indent=2,allow_nan=False))
        if threshold>0: export_condition(held,report,threshold,m['source_sha256'],out/'condition.json')
        if 'walk_forward' in c:
            export_experiment(d, ev, c, m['source_sha256'], out)
            result['walk_forward']='CANDIDATE_EXPORTED'
        result.update(monitor='CANDIDATE_EVALUATED',threshold=threshold,held_out_episodes=len(episodes),excluded_episodes=len(ev)-len(episodes))
    (out/'run.json').write_text(json.dumps(result,indent=2)); return result

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('csv'); p.add_argument('--events',default='config/events.csv'); p.add_argument('--out',required=True); p.add_argument('--config'); a=p.parse_args(); print(run(a.csv,a.events,a.out,json.loads(Path(a.config).read_text()) if a.config else None))
