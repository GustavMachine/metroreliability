from contextlib import closing
import sys, unittest, tempfile, sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from prepare import transform,build,SIGNALS
import pandas as pd

def fixture():
    d=pd.DataFrame({c:[0,0,0,0,0] for c in SIGNALS}); d['timestamp']=pd.to_datetime(['2020-01-01 00:00:00','2020-01-01 00:00:10','2020-01-01 00:00:20','2020-01-01 00:01:00','2020-01-01 00:01:10']); d['reservoirs']=[1,2,3,9,8]; return d
class TestPrepare(unittest.TestCase):
    def test_gap(self):
        d,r,c=transform(fixture()); self.assertEqual(c,10); self.assertTrue(pd.isna(d.reservoir_rate_bar_s.iloc[3])); self.assertAlmostEqual(d.reservoir_rate_bar_s.iloc[4],-.1)
    def test_explicit_gap_limit_accepts_jitter(self):
        raw = fixture()
        raw.loc[1, 'timestamp'] += pd.Timedelta(seconds=1)
        observations, _, _ = transform(raw, max_gap_s=13)
        self.assertEqual(observations.segment_id.tolist(), [1, 1, 1, 2, 2])
        self.assertEqual(observations.dt_s.iloc[1:3].tolist(), [11, 9])
        self.assertTrue(pd.isna(observations.dt_s.iloc[3]))

    def test_quarantine(self):
        x=fixture(); x.loc[1,'comp']=2; d,r,c=transform(x); self.assertEqual(len(r),1); self.assertEqual(len(d)+len(r),5); self.assertTrue(pd.isna(d.dt_s.iloc[1]))
    def test_duplicate(self):
        x=fixture(); x.loc[1,'timestamp']=x.loc[0,'timestamp']; d,r,c=transform(x); self.assertEqual(len(r),2)
    def test_database(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'raw.csv'; fixture().to_csv(p,index=False); result=build(p,t); self.assertEqual(result['accepted_rows'],5)
            with closing(sqlite3.connect(Path(t)/'asset.sqlite')) as db: self.assertEqual(db.execute('select sum(samples) from hourly_condition').fetchone()[0],5)
