import unittest
from src.evaluate import evaluate,hypothetical_cost

class EvaluationTests(unittest.TestCase):
    def run_case(self, scores, events=None):
        return evaluate([(i*10,0,x) for i,x in enumerate(scores)],events if events is not None else [{'id':'E','start':40,'end':60}],2,10,10,20)
    def test_early(self):
        r=self.run_case([0,0,3,3,3,0,0,0]); self.assertEqual(r['episodes'][0]['lead_s'],10); self.assertEqual(r['unmatched_alerts'],0)
    def test_late(self):
        r=self.run_case([0,0,0,0,3,3,0,0]); self.assertEqual(r['episodes'][0]['lead_s'],-10)
    def test_miss(self):
        r=self.run_case([0]*8); self.assertEqual(r['episodes'][0]['status'],'missed'); self.assertEqual(hypothetical_cost(r,10,100),100)
    def test_gap(self):
        r=self.run_case([0,0,0,float('nan'),0,0,0,0]); self.assertEqual(r['episodes'][0]['status'],'insufficient_coverage'); self.assertIsNone(hypothetical_cost(r,10,100))
    def test_unmatched(self):
        r=self.run_case([3,3,0,0,0,0,0,0]); self.assertEqual(r['unmatched_alerts'],1); self.assertAlmostEqual(r['unmatched_per_hour'],120)
    def test_overlap(self):
        with self.assertRaises(ValueError): self.run_case([0]*8,[{'id':'A','start':30,'end':40},{'id':'B','start':50,'end':60}])
    def test_no_exposure(self):
        r=self.run_case([],[]); self.assertIsNone(r['unmatched_per_hour'])
