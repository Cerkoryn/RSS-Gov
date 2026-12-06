"""The yield-chasing estimate recovers what synthetic delegators were made to do."""

import numpy as np
import pandas as pd
import pytest

from rss_gov import chasing


def test_the_choice_logit_recovers_the_log_weight_per_point():
    rng = np.random.default_rng(1)
    events, options = 3000, 30
    x = np.stack([rng.uniform(0, 4, (events, options)), rng.normal(13, 2, (events, options))], 2)
    u = 0.8 * x[..., 0] + 0.5 * x[..., 1] + rng.gumbel(size=(events, options))
    pick = u.argmax(axis=1)
    # the chosen alternative first, as choice_design lays them out
    order = np.argsort(np.arange(options)[None, :] != pick[:, None], axis=1, kind="stable")
    x = np.take_along_axis(x, order[..., None], 1)
    b = chasing._logit(x, np.ones(events))
    assert b == pytest.approx([0.8, 0.5], abs=0.08)


def test_the_leaving_rate_recovers_how_much_faster_low_payers_lose_delegators():
    rng = np.random.default_rng(2)
    gap = rng.uniform(0, 2, 400_000)
    moved = (rng.random(len(gap)) < 0.005 * (1 + 0.6 * gap)).astype(float)
    r, h = chasing._leaving_fit(moved, gap, np.ones(len(gap)))
    assert r == pytest.approx(0.6, abs=0.15) and h == pytest.approx(0.005, rel=0.1)


def test_a_pools_expected_yield_falls_with_its_fees_and_above_saturation():
    rows = []
    for epoch in (100, 101):
        for pool, stake, margin, fixed in (
            ("a", 10e6, 0.0, 170e6), ("b", 10e6, 0.05, 340e6), ("c", 100e6, 0.0, 170e6),
        ):  # fmt: skip
            rows.append(dict(
                pool_id=pool, epoch_no=epoch, active_stake=int(stake * 1e6), margin=margin,
                fixed_cost=int(fixed), saturation_pct=100 * stake / 50e6,
                pool_fees=0, deleg_rewards=int(stake * 1e6 * 0.03 / 73), epoch_ros=3.0,
            ))  # fmt: skip
    y = chasing.pool_yields(pd.DataFrame(rows)).set_index("pool_id")
    y = y[y.epoch_no == 101].expected
    assert y["a"] > y["b"]  # fees cost delegators
    assert y["c"] < y["a"]  # half its stake is above saturation and earns nothing
    assert 2.0 < y["a"] < 3.0


def test_moves_are_pool_changes_between_consecutive_epochs():
    accounts = pd.DataFrame(
        dict(
            stake_address=["x"] * 4 + ["y"] * 3,
            epoch_no=[10, 11, 12, 13, 10, 12, 13],
            pool_id=["a", "a", "b", "b", "a", "b", "b"],
            weight=1.0,
            stratum="small",
        )
    )
    panel = chasing.events(accounts, first=0)
    assert panel.moved.sum() == 1  # y's gap at 11 is not a move
    move = panel[panel.moved].iloc[0]
    assert (move.account, move.pool, move.chosen, move.epoch) == ("x", "a", "b", 12 - chasing.LAG)
