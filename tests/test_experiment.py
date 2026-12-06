import unittest,tempfile,json
from pathlib import Path
import pandas as pd
import numpy as np
from src.experiment import export_experiment

class ExperimentTests(unittest.TestCase):
    def test_export(self):
        d=pd.DataFrame(dict(timestamp=pd.date_range('2020-01-01',periods=200,freq='s'),state='LOADED',segment_id=1,x=np.sin(np.arange(200))))
        e=pd.DataFrame([dict(event_id='E1',start=d.timestamp[150],end=d.timestamp[160])])
        c=dict(features=['x'],lead_s=10,max_gap_s=2,walk_forward=dict(calibration_s=40,min_samples=10,policies=[dict(quantile=.9,persistence_s=2)],cost_scenarios=[dict(inspection_cost=2,missed_event_cost=10)]))
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); r=export_experiment(d,e,c,'a'*64,p)
            self.assertEqual(len(r['rows']),2)
            self.assertEqual(json.loads((p/'walk_forward.json').read_text()),r)
            self.assertEqual(len(pd.read_csv(p/'walk_forward.csv')),2)
    def test_empty_policies(self):
        with self.assertRaises(ValueError): export_experiment(None,None,{'walk_forward':{'policies':[]}},'a'*64,'.')
