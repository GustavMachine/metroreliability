import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import pandas as pd
from cycles import analyze
from alerts import persistence

def fixture():
    return pd.DataFrame({'timestamp':pd.date_range('2020-01-01',periods=8,freq='10s'),'segment_id':[1]*8,'motor_current':[0,7,7,4,7,7,4,0],'comp':[1,0,0,1,0,0,1,1],'reservoirs':[8,8,9,9,8,9,9,8]})
class TestCycles(unittest.TestCase):
    def test_cycle(self):
        d,r,c=analyze(fixture(),1,6,0); self.assertEqual(len(c),1); self.assertEqual(c.iloc[0].cycle_seconds,30); self.assertAlmostEqual(c.iloc[0].loaded_fraction,2/3)
    def test_gap(self):
        x=fixture(); x.loc[4:,'segment_id']=2; self.assertTrue(analyze(x,1,6,0)[2].empty)
    def test_unknown(self):
        x=fixture(); x.loc[3,'comp']=0; self.assertTrue(analyze(x,1,6,0)[2].empty)
    def test_invalid(self):
        with self.assertRaises(ValueError): analyze(fixture(),6,1,0)
    def test_persistence(self):
        self.assertEqual([e['time_s'] for e in persistence([(t,1,2) for t in [0,10,20,30]],1,20,10)],[20])
    def test_alert_gap(self):
        self.assertEqual(persistence([(0,1,2),(10,1,2),(40,1,2),(50,1,2)],1,20,10),[])
    def test_alert_reset(self):
        self.assertEqual([e['time_s'] for e in persistence([(0,1,2),(10,1,2),(20,1,0),(30,1,2),(40,1,2)],1,10,10)],[10,40])
