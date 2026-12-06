import unittest,tempfile,zipfile
from pathlib import Path
from src.acquire import acquire,digest
class AcquisitionTest(unittest.TestCase):
    def test_import(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); z=p/'source.zip'
            with zipfile.ZipFile(z,'w') as f: f.writestr('MetroPT3(AirCompressor).csv','timestamp\n2020-01-01\n')
            m=acquire(p/'raw',z); self.assertEqual(m['csv_sha256'],digest(p/'raw/metropt3.csv')); self.assertEqual(m['acquisition'],'local_unverified_origin')
    def test_wrong_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); z=p/'source.zip'
            with zipfile.ZipFile(z,'w') as f: f.writestr('wrong.csv','x\n')
            with self.assertRaises(ValueError): acquire(p/'raw',z)
            self.assertFalse((p/'raw/provenance.json').exists())
