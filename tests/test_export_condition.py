import unittest,tempfile
from pathlib import Path
import pandas as pd
from src.export_condition import export_condition
class ConditionTest(unittest.TestCase):
    def test_bounded_and_null(self):
        d=pd.DataFrame(dict(timestamp=pd.date_range('2020-01-01',periods=2),segment_id=[0,0],state=['OFF','OFF'],distance=[None,2],robust_max=[None,1],top_feature=[None,'tp2'],status=['UNSCORABLE','SCORED']))
        r=dict(alerts=[],episodes=[],observed_hours=0,unmatched_per_hour=None)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'condition.json'; a=export_condition(d,r,1,'a'*64,p,1); self.assertIsNone(a['rows'][0]['distance']); self.assertEqual(a['total_scored_period_rows'],2); self.assertTrue(p.exists())
            with self.assertRaises(ValueError): export_condition(d,r,0,'a'*64,p)
