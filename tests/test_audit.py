import unittest,tempfile
from pathlib import Path
import pandas as pd
from src.audit import audit,ANALOG,DIGITAL
class AuditTest(unittest.TestCase):
    def test_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.csv'; df=pd.DataFrame({c:[0,1,0] for c in ANALOG+DIGITAL}); df['timestamp']=['2020-04-18 00:00:00','2020-04-18 00:00:10','2020-04-18 00:00:40']; df.to_csv(p,index=False); r=audit(p,'config/events.csv'); self.assertEqual(r['rows'],3); self.assertEqual(r['gaps_gt_2x_mode'],1); self.assertEqual(r['events'][0]['rows'],3); self.assertEqual(r['status'],'REVIEW_REQUIRED')
    def test_schema(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.csv'; p.write_text('timestamp\n2020-01-01\n'); self.assertEqual(audit(p,'config/events.csv')['status'],'FAIL_SCHEMA')
if __name__=='__main__': unittest.main()
