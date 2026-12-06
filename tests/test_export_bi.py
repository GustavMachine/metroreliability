from contextlib import closing
import unittest, tempfile, sqlite3, json
from pathlib import Path
from src.export_bi import export
class TestBI(unittest.TestCase):
    def test_reconciliation(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); db=p/'asset.sqlite'
            with closing(sqlite3.connect(db)) as c, c:
                c.execute('CREATE TABLE observations(timestamp,dt_s,reservoirs,motor_current,oil_temperature)')
                c.executemany('INSERT INTO observations VALUES(?,?,?,?,?)',[('2020-01-01 00:00:00',None,8,4,50),('2020-01-01 00:00:10',10,9,7,51)])
                c.execute('CREATE TABLE quarantine(x)')
            m=dict(accepted_rows=2,quarantined_rows=0,input_rows=2,source_sha256='fixture'); (p/'manifest.json').write_text(json.dumps(m))
            r=export(db,p/'bi'); self.assertEqual(r['exported_samples'],2); self.assertEqual(r['observed_seconds'],10)
            m['accepted_rows']=3; (p/'manifest.json').write_text(json.dumps(m))
            with self.assertRaises(ValueError): export(db,p/'bi')
