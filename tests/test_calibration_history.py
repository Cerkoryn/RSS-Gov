"""Historical diagnostics must not silently change the R22 fitting period or gate."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from rss_gov import calibrate, dataset
from tests.conftest import make_params


def test_lapse_fit_uses_all_available_origins_and_reports_action_counts(monkeypatch):
    closes = [559, 560, 560, 561, 579, 580, 600]
    actions = pd.DataFrame(dict(close=closes))
    power = pd.DataFrame({"drep": np.full(61, 1e6)}, index=range(540, 601))
    data = SimpleNamespace(
        power=power,
        closed=lambda first, last: actions[actions.close.between(first, last)],
        ballots=lambda a: (np.ones((1, len(a)), bool), np.ones((1, len(a)), bool), None),
    )
    origins = []

    def propensity(data, votes_until, power_epoch, *args):
        origins.append(votes_until)
        return np.array([0.5]), None

    monkeypatch.setattr(calibrate, "propensity", propensity)
    monkeypatch.setattr(calibrate, "LAPSE_RATES", [0.0])
    monkeypatch.setattr(calibrate, "LAPSE_SIZES", [0.0])
    monkeypatch.setattr(calibrate, "LAPSE_TOPS", [1e9])
    result = calibrate.fit_lapses(data, 600, 10, 5)
    assert result["lapse_rate"] == 0
    assert min(origins) == 540  # the early origin remains, despite the dynamics' 561 floor
    assert calibrate.lapse_period(data, 600)["by_lag"] == [
        dict(lag=20, actions=6, origin_floor=540, earliest_origin=540, latest_origin=580),
        dict(lag=40, actions=2, origin_floor=540, earliest_origin=540, latest_origin=560),
    ]


def test_validation_uses_disjoint_seeds_and_aligned_diagnostics(pull, monkeypatch):
    data = dataset.load(pull)
    monkeypatch.setattr(calibrate, "FIRST_VOTING_EPOCH", 560)
    monkeypatch.setattr(
        calibrate, "ahead", lambda data, *args: data.closed()[["proposal_id"]].assign(salience=0.0)
    )
    seen = []

    def trace(world, params, epochs, seed):
        seen.append(seed)
        series = data.series().loc[world.epoch + 1 : world.epoch + epochs].copy()
        series["tau67"] = np.arange(1, len(series) + 1)
        actions = pd.DataFrame(
            dict(
                turnout=[0.6],
                participation=[0.3],
                ballots=[3],
                binding=[True],
                supported=[True],
                ratified=[True],
            )
        )
        return series, actions

    monkeypatch.setattr(calibrate, "trace", trace)
    with np.errstate(divide="ignore", invalid="ignore"):
        rows, _ = calibrate.validate(data, make_params(), 565, 570, 3)
    assert seen == [2000, 2001, 2002]
    by = rows.set_index("metric")
    assert by.loc["tau67", "simulated"] == 3
    assert by.loc["tau67_second_half", "simulated"] == 4
    assert by.loc["participation", "error"] == pytest.approx(
        0.3 - calibrate.happened(data, 565, 570)["participation"]
    )


def test_recent_and_worst_are_diagnostics_and_do_not_replace_typical_gate():
    rows = pd.DataFrame(
        [
            dict(
                start=600 + i,
                metric="ballots",
                observed=100,
                simulated=100 * (1 + error),
                low=10,
                high=200,
                error=error,
                no_change=0.1,
            )
            for i, error in enumerate([-0.1, 0.1, 0.2, 0.3])
        ]
    )
    (check,) = calibrate.verdict(rows, {"ballots": 0.2})
    assert check["passed"]
    assert check["error"] == pytest.approx(0.175)
    assert check["bias"] == pytest.approx(0.125)
    assert check["recent_three_error"] == pytest.approx(0.2)
    assert check["worst_start"] == 603
    assert check["worst_error"] == 0.3


def test_ballot_context_preserves_action_and_size_counts(pull):
    data = dataset.load(pull)
    context = calibrate.ballot_context(data, 560, 570)
    assert context["by_type"] == [dict(proposal_type="TreasuryWithdrawals", actions=5, ballots=3.0)]
    assert {row["half"]: row["actions"] for row in context["by_half"]} == {"first": 2, "second": 3}
    assert sum(row["actions"] for row in context["by_batch"]) == 5
    assert sum(row["ballots"] for row in context["by_drep_power"]) == 15
