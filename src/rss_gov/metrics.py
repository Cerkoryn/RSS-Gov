"""Concentration measures and intervals. Pure functions."""

import numpy as np


def tau(power, threshold=0.67):
    """Smallest number of holders controlling strictly more than `threshold` of the total."""
    power = np.asarray(power, float)
    total = power.sum()
    if total <= 0:
        return np.nan
    ordered = np.sort(power)[::-1]
    return int(np.searchsorted(np.cumsum(ordered), threshold * total, side="right") + 1)


def effective_number(power):
    """Inverse Herfindahl index: the number of equal holders with the same concentration."""
    power = np.asarray(power, float)
    total = power.sum()
    if total <= 0:
        return np.nan
    share = power / total
    return float(1.0 / np.square(share).sum())


def mean_ci(values, z=1.96):
    """Mean and normal-approximation half-width across independent seeds."""
    values = np.asarray(values, float)
    values = values[~np.isnan(values)]
    n = len(values)
    if n == 0:
        return np.nan, np.nan
    if n == 1:
        return float(values[0]), np.nan
    return float(values.mean()), float(z * values.std(ddof=1) / np.sqrt(n))
