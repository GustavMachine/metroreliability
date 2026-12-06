from contextlib import closing
import tempfile,sqlite3,json,unittest
from pathlib import Path
from src.export_dashboard import export,SIGNALS
class ExportTests(unittest.TestCase):
    def test_export_and_limit(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); db=p/'asset.sqlite'; (p/'manifest.json').write_text(json.dumps({'source_sha256':'a'*64}))
            with closing(sqlite3.connect(db)) as c, c:
                c.execute('CREATE TABLE observations(timestamp TEXT,segment_id INTEGER,'+','.join(s+' REAL' for s in SIGNALS)+')')
                for day in [1,2]: c.execute('INSERT INTO observations VALUES (?,?,?,?,?,?,?,?)',(f'2020-01-0{day} 00:00:00',1,*([1]*6)))
            r=export(db,'2020-01-01','2020-01-03',p/'out.json'); self.assertEqual(len(r['rows']),2); self.assertEqual(r['status'],'CANDIDATE_HISTORICAL')
            with self.assertRaises(ValueError): export(db,'2020-01-01','2020-01-03',p/'out.json',1)
    def test_invalid_window(self):
        with self.assertRaises(ValueError): export('none','2020-01-02','2020-01-01','none')
