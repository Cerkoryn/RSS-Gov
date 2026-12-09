import numpy as np

from rss_gov import metrics


def test_tau_counts_holders_needed_to_exceed_the_threshold():
    assert metrics.tau([50, 30, 20], 0.5) == 2  # 50 is not more than half
    assert metrics.tau([60, 30, 10], 0.5) == 1
    assert metrics.tau([25, 25, 25, 25], 0.67) == 3


def test_effective_number_of_equal_holders_is_their_count():
    assert metrics.effective_number([1, 1, 1, 1]) == 4
    assert metrics.effective_number([1, 0, 0]) == 1


def test_mean_ci_shrinks_with_more_seeds():
    rng = np.random.default_rng(1)
    _, few = metrics.mean_ci(rng.normal(size=10))
    _, many = metrics.mean_ci(rng.normal(size=1000))
    assert many < few
