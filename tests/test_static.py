"""Independent split examples, including an actor missed by the old rank sample."""

from dataclasses import replace

import numpy as np
import pytest

from rss_gov import mechanisms, static
from tests.test_checks import study


def round_for(power, pledge):
    n = len(power)
    return mechanisms.Round(
        power=np.array(power, dtype=float),
        pledge=np.array(pledge, dtype=float),
        activity=np.ones(n),
        rationale=np.ones(n),
        delegators=np.ones(n),
    )


def test_rank_37_is_pivotal_independently_of_browser_parity():
    rnd = round_for(1000 - np.arange(40) * 10, np.zeros(40))
    rnd.pledge[0], rnd.pledge[36] = 1, 40
    rnd.activity[36] = 0  # full activity is held equal on both sides
    scheme = mechanisms.scheme(alpha=0, min_pledge_ada=1)
    gain, rank, parts = static.incumbent_split(scheme, rnd, 100)
    # Whole earns 1/2; splitting gives 20 of 21 eligible identities, a 19/42 gain.
    assert (rank, parts) == (37, 20)
    assert gain == pytest.approx(19 / 42)
    assert static.incumbent_split(scheme, replace(rnd, activity=np.ones(40)), 100) == (
        gain,
        rank,
        parts,
    )


def test_group_and_operator_count_only_traced_own_delegation():
    rnd = round_for([100, 80, 60], [50, 40, 30])
    scheme = mechanisms.scheme(alpha=0, delegator_share=1)
    out = static.incumbent_diagnostics(scheme, rnd, 100)
    assert out["incumbent_extra"] == pytest.approx(19 / 33)
    assert out["operator_extra"] == pytest.approx(19 / 66)
    out = static.incumbent_diagnostics(scheme, replace(rnd, pledge=np.zeros(3)), 100)
    assert out["operator_extra"] == 0
    assert out["incumbent_extra"] > 0.5


def test_underspending_cash_gain_is_not_difference_of_share_times_pot():
    rnd = round_for([100, 80, 60], [0, 0, 0])
    scheme = mechanisms.scheme(alpha=0, per_vote_ada=1)
    out = static.incumbent_diagnostics(scheme, rnd, 100)
    # The whole allocation spends 3, split spends 22. Actor earns 1 then 20.
    assert out["incumbent_extra"] == pytest.approx(19 / 33)
    assert out["incumbent_cash_gain_ada"] == pytest.approx(19)
    assert out["operator_cash_gain_ada"] == pytest.approx(19)


def test_budget_cache_only_reuses_scale_invariant_allocations(monkeypatch):
    original = static.incumbent_diagnostics
    calls = []

    def track(scheme, *args):
        calls.append(scheme)
        return original(scheme, *args)

    monkeypatch.setattr(static, "incumbent_diagnostics", track)
    s = study()
    schemes = [
        mechanisms.scheme(name=f"linear{i}", budget_ada=b, alpha=0.5)
        for i, b in enumerate((1e4, 1e6))
    ]
    together = static.analyse(s, schemes)
    assert len(calls) == 1
    assert together.split_gain[0] == together.split_gain[1]
    assert together.incumbent_cash_gain_ada[1] == pytest.approx(
        together.incumbent_cash_gain_ada[0] * 100
    )
    for options in (
        dict(alpha=0, per_vote_ada=100),
        dict(pledge_rate=0.1),
        dict(fee_ada=100),
        dict(delegator_yield_cap=2),
    ):
        calls.clear()
        schemes = [
            mechanisms.scheme(name=f"r{i}", budget_ada=b, **options)
            for i, b in enumerate((1e4, 1e6))
        ]
        together = static.analyse(s, schemes)
        assert len(calls) == 2
        separate = [static.analyse(s, [scheme]).iloc[0] for scheme in schemes]
        for i, one in enumerate(separate):
            assert together.split_gain[i] == pytest.approx(one.split_gain)
            assert together.incumbent_cash_gain_ada[i] == pytest.approx(one.incumbent_cash_gain_ada)
