import unittest,tempfile
from pathlib import Path
import pandas as pd
from src.export_maintenance import export_maintenance
class MaintenanceExport(unittest.TestCase):
    def test_empty(self):
        with tempfile.TemporaryDirectory() as p:
            export_maintenance(pd.DataFrame(columns=['start','cycle_seconds']),dict(alerts=[],episodes=[]),p)
            self.assertEqual(len(pd.read_csv(Path(p)/'fact_alert.csv')),0)
    def test_rows(self):
        with tempfile.TemporaryDirectory() as p:
            export_maintenance(pd.DataFrame([dict(start='2020-01-01',cycle_seconds=10)]),dict(alerts=[dict(time_s=0,segment=1,onset_s=0,score=2)],episodes=[]),p)
            self.assertEqual(pd.read_csv(Path(p)/'fact_alert.csv').date_key.iloc[0],'1970-01-01')
