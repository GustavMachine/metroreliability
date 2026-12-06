import unittest
import pandas as pd
from src.calibration import calibrate, ratios
from src.alerts import durations

class CalibrationTests(unittest.TestCase):
    def test_state_thresholds(self):
        f=pd.DataFrame({'state':['OFF']*3+['LOADED']*3}); s=pd.DataFrame({'distance':[1,2,3,10,20,30],'robust_max':[1,2,3,10,20,30]})
        t=calibrate(f,s,.5,3)
        self.assertEqual(t['distance'],{'OFF':2.,'LOADED':20.})
        self.assertEqual(ratios(f,s,t,'distance').tolist(),[.5,1,1.5,.5,1,1.5])
    def test_missing_calibration(self):
        f=pd.DataFrame({'state':['OFF','LOADED','LOADED']}); s=pd.DataFrame({'distance':[1,0,0],'robust_max':[1,0,0]})
        self.assertTrue(ratios(f,s,calibrate(f,s,.5,2),'distance').isna().all())
    def test_duration(self):
        a=durations([(0,1,2),(10,1,2),(20,1,2),(30,1,0)],1,10,10)[0]
        self.assertEqual(a['observed_duration_s'],10); self.assertFalse(a['right_censored'])
    def test_gap(self):
        a=durations([(0,1,2),(10,1,2),(40,1,2)],1,10,10)[0]
        self.assertEqual(a['observed_duration_s'],0); self.assertTrue(a['right_censored'])
