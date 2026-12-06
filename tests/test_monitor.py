import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from monitor import Monitor, chronological_masks
import pandas as pd
import numpy as np
class TestMonitor(unittest.TestCase):
    def setUp(self):
        self.d=pd.DataFrame({'timestamp':pd.date_range('2020-01-01',periods=40,freq='s'),'state':'LOADED','p':np.arange(40.),'i':np.arange(40.)*2}); self.cut='2020-01-02'; self.m=Monitor(['p','i']).fit(self.d,self.cut)
    def test_future_rejected(self):
        with self.assertRaises(ValueError): Monitor(['p']).fit(self.d,'2020-01-01')
    def test_past_rejected(self):
        with self.assertRaises(ValueError): self.m.score(self.d)
    def test_anomaly(self):
        x=pd.DataFrame({'timestamp':[self.cut]*2,'state':['LOADED']*2,'p':[20,200],'i':[40,40]}); s=self.m.score(x); self.assertGreater(s.distance.iloc[1],s.distance.iloc[0]); self.assertEqual(s.top_feature.iloc[1],'p')
    def test_unknown(self):
        x=self.d.iloc[:1].assign(timestamp=self.cut,state='UNKNOWN'); self.assertEqual(self.m.score(x).status.iloc[0],'UNSCORABLE')
    def test_constant(self):
        m=Monitor(['p']).fit(self.d.assign(p=1),self.cut); self.assertFalse(m.models)
    def test_split(self):
        masks=chronological_masks(self.d,'2020-01-01 00:00:10','2020-01-01 00:00:20'); self.assertEqual([int(x.sum()) for x in masks],[10,10,20])
