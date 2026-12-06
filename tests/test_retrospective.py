import unittest

import numpy as np
import pandas as pd

from src.retrospective import block_features, evaluate_bins, ewma_scores


class RetrospectiveTests(unittest.TestCase):
    def test_blocks_respect_gap_and_bin_boundaries(self):
        time = pd.date_range("2020-02-01 00:00", periods=90, freq="10s")
        sample = pd.DataFrame({
            "timestamp": time,
            "dt_s": 10.0,
            "segment_id": np.where(time < time[40], 1, 2),
            "motor_current": 7.0,
            "comp": 0,
            "reservoirs": 8.0,
            "tp3": 8.1,
        })
        sample.loc[35:45, "dt_s"] = np.nan
        sample.loc[59, "reservoirs"] = 7.0
        features = block_features(sample)
        self.assertEqual(features.index[0], time[30])
        self.assertEqual(features.loc[time[30], "observed_seconds"], 290)
        self.assertAlmostEqual(features.loc[time[30], "pressure_deficit"], 0.2)
        self.assertTrue(pd.isna(features.loc[time[60], "pressure_deficit"]))
        self.assertAlmostEqual(features.loc[time[60] + pd.Timedelta(minutes=5), "pressure_deficit"], 0.2)

    def test_activation_at_reported_start_is_not_a_prediction(self):
        time = pd.date_range("2020-04-01 00:05", periods=4, freq="5min")
        bins = pd.DataFrame({"observed_seconds": [290] * 4}, index=time)
        scores = pd.Series([1.0, 1.0, 0.5, 0.5], index=time)
        event = ("E01", time[1], time[3])
        result = evaluate_bins(bins, scores, 1.0, [event])
        episode = result["episodes"][0]
        self.assertEqual(episode["lead_hours"]["1"]["activations"], 0)
        self.assertEqual(episode["during_activations"], 1)

    def test_ewma_restarts_after_gap_and_is_causal(self):
        idx = pd.date_range("2020-02-01", periods=12, freq="5min")
        values = pd.DataFrame({"pressure": [1.] * 12}, index=idx).drop(idx[5])
        first = ewma_scores(values)
        changed = values.copy()
        changed.loc[idx[10]:, "pressure"] = 100
        second = ewma_scores(changed)
        self.assertTrue(first.iloc[:3].isna().all())
        self.assertEqual(first.loc[idx[3]], 1)
        self.assertTrue(first.loc[idx[6]:idx[8]].isna().all())
        pd.testing.assert_series_equal(first.loc[:idx[9]], second.loc[:idx[9]])


if __name__ == "__main__":
    unittest.main()
