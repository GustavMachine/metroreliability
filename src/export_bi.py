"""Export reconciled hourly facts and date dimension from candidate ETL database."""
import argparse, json, sqlite3
from contextlib import closing
from pathlib import Path
import pandas as pd

def export(db, out):
    db, out = Path(db), Path(out)
    manifest=json.loads(db.with_name('manifest.json').read_text())
    with closing(sqlite3.connect(db)) as con:
        facts=pd.read_sql_query('''SELECT substr(timestamp,1,13) AS hour_key, substr(timestamp,1,10) AS date_key, count(*) AS samples, count(dt_s) AS observed_intervals, sum(coalesce(dt_s,0)) AS observed_seconds, sum(reservoirs) AS pressure_sum, min(reservoirs) AS pressure_min, sum(motor_current) AS current_sum, sum(oil_temperature) AS oil_sum FROM observations GROUP BY 1,2 ORDER BY 1''',con)
        accepted=con.execute('SELECT count(*) FROM observations').fetchone()[0]
        rejected=con.execute('SELECT count(*) FROM quarantine').fetchone()[0]
    if int(facts.samples.sum())!=accepted or accepted!=manifest['accepted_rows'] or rejected!=manifest['quarantined_rows'] or accepted+rejected!=manifest['input_rows']:
        raise ValueError('Reconciliation failed')
    dates=pd.DataFrame({'date_key':sorted(facts.date_key.unique())})
    out.mkdir(parents=True,exist_ok=True)
    facts.to_csv(out/'fact_hour.csv',index=False); dates.to_csv(out/'dim_date.csv',index=False)
    report=dict(status='CANDIDATE_NOT_APPROVED',source_sha256=manifest['source_sha256'],input_rows=accepted+rejected,accepted_rows=accepted,quarantined_rows=rejected,exported_samples=int(facts.samples.sum()),observed_seconds=float(facts.observed_seconds.sum()))
    (out/'reconciliation.json').write_text(json.dumps(report,indent=2)); return report
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('db'); p.add_argument('out'); a=p.parse_args(); print(export(a.db,a.out))
