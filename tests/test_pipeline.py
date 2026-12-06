import unittest,tempfile,json
from pathlib import Path
from src.pipeline import run
from test_prepare import fixture

class Integration(unittest.TestCase):
    def test_unconfigured_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); fixture().to_csv(p/'raw.csv',index=False)
            result=run(p/'raw.csv','config/events.csv',p/'run')
            self.assertEqual(result['rows'],5)
            self.assertEqual(result['monitor'],'NOT_RUN_NO_REVIEWED_CONFIG')
            self.assertEqual(json.loads((p/'run/bi/reconciliation.json').read_text())['exported_samples'],5)
            self.assertTrue((p/'run/historical.json').exists())
            with self.assertRaises(FileExistsError): run(p/'raw.csv','config/events.csv',p/'run')
    def test_bad_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); (p/'raw.csv').write_text('bad\n1\n')
            with self.assertRaises(ValueError): run(p/'raw.csv','config/events.csv',p/'run')
            self.assertFalse((p/'run/etl').exists())
    def test_configured_pipeline(self):
        import pandas as pd
        from src.prepare import SIGNALS
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); n=150
            d=pd.DataFrame({c:[0]*n for c in SIGNALS}); d['timestamp']=pd.date_range('2020-01-01',periods=n,freq='10s'); d['reservoirs']=[5+i%11/10 for i in range(n)]; d['motor_current']=7; d['comp']=1
            d.to_csv(p/'raw.csv',index=False)
            c=dict(off_max=1,load_min=6,loaded_comp=1,features=['reservoirs'],train_end=str(d.timestamp.iloc[60]),calibration_end=str(d.timestamp.iloc[100]),quantile=.95,lead_s=60,persistence_s=20,max_gap_s=10)
            result=run(p/'raw.csv','config/events.csv',p/'run',c)
            self.assertEqual(result['monitor'],'CANDIDATE_EVALUATED'); self.assertTrue((p/'run/evaluation.json').exists())
