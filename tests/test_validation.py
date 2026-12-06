import unittest
import pandas as pd
import numpy as np
from src.validation import walk_forward, policy_costs

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.d=pd.DataFrame(dict(timestamp=pd.date_range('2020-01-01',periods=200,freq='s'),state='LOADED',segment_id=1,x=np.sin(np.arange(200))))
        self.e=[dict(id='a',start=self.d.timestamp[150],end=self.d.timestamp[160])]
        self.p=[dict(quantile=.9,persistence_s=2)]
    def run_fold(self): return walk_forward(self.d,self.e,['x'],40,10,self.p,2,10)
    def test_split(self):
        r=self.run_fold(); self.assertEqual(len(r),2); self.assertEqual(r[0]['train_rows'],100); self.assertEqual(r[0]['calibration_rows'],40); self.assertEqual(r[0]['test_rows'],21)
    def test_missing(self):
        self.d.loc[140:160,'x']=np.nan
        for r in self.run_fold(): self.assertEqual(r['report']['episodes'][0]['status'],'insufficient_coverage')
    def test_overlap(self):
        self.e.append(dict(id='b',start=self.d.timestamp[155],end=self.d.timestamp[170]))
        with self.assertRaises(ValueError): self.run_fold()
    def test_cost_unknown(self):
        self.d.loc[140:160,'x']=np.nan
        self.assertIsNone(policy_costs(self.run_fold()[0]['report'],[dict(inspection_cost=1,missed_event_cost=10)])[0]['hypothetical_cost'])
