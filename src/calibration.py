"""Independent state thresholds, fitted exclusively on calibration observations."""
import numpy as np
import pandas as pd

METHODS = ('distance', 'robust_max')

def calibrate(frame, scores, quantile, min_samples=30):
    if not 0 < quantile < 1 or min_samples < 2: raise ValueError('Invalid calibration policy')
    result = {}
    for method in METHODS:
        result[method] = {}
        for state, group in frame.groupby('state'):
            values = pd.to_numeric(scores.loc[group.index, method], errors='coerce').to_numpy(float)
            values = values[np.isfinite(values)]
            if len(values) >= min_samples:
                threshold = float(np.quantile(values, quantile))
                if threshold > 0: result[method][state] = threshold
    return result

def ratios(frame, scores, thresholds, method):
    limits = frame.state.map(thresholds[method]).astype(float)
    values = pd.to_numeric(scores[method], errors='coerce').astype(float)
    return (values / limits).where(np.isfinite(values) & np.isfinite(limits) & (limits > 0))
