"""Export a bounded historical slice; never label candidate data as live."""
import argparse,json,sqlite3
from contextlib import closing
from pathlib import Path
import pandas as pd
SIGNALS=['reservoirs','tp2','tp3','motor_current','oil_temperature','comp']
def export(db,start,end,out,limit=20000):
    a,b=pd.Timestamp(start),pd.Timestamp(end)
    if a>=b or not 1<=limit<=20000: raise ValueError('Invalid window or limit')
    with closing(sqlite3.connect(db)) as con:
        d=pd.read_sql_query('SELECT timestamp,segment_id,'+','.join(SIGNALS)+' FROM observations WHERE timestamp>=? AND timestamp<? ORDER BY timestamp LIMIT ?',con,params=(str(a),str(b),limit+1))
    if len(d)>limit: raise ValueError('Window too large; narrow it rather than silently truncate')
    manifest=json.loads(Path(db).with_name('manifest.json').read_text())
    payload={'status':'CANDIDATE_HISTORICAL','source_sha256':manifest['source_sha256'],'rows':json.loads(d.to_json(orient='records'))}
    Path(out).write_text(json.dumps(payload,allow_nan=False)); return payload
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('db'); p.add_argument('start'); p.add_argument('end'); p.add_argument('out'); a=p.parse_args(); export(a.db,a.start,a.end,a.out)
