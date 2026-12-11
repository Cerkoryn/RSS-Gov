import json
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from rss_gov import calibrate, dataset, experiment, koios, mechanisms, model, report, static
from tests.conftest import make_params, rule


def test_a_retry_after_date_falls_back_to_the_default_wait():
    assert koios._seconds("7", 2) == 7.0
    assert koios._seconds("Wed, 21 Oct 2026 07:28:00 GMT", 2) == 2
    assert koios._seconds(None, 4) == 4


def test_a_pull_never_mixes_epochs(tmp_path, monkeypatch):
    (tmp_path / "tables").mkdir()
    (tmp_path / "manifest.json").write_text(json.dumps({"tip": {"epoch_no": 600}}))
    (tmp_path / "tip.json").write_text(json.dumps({"epoch_no": 600}))
    with pytest.raises(FileExistsError, match="--fresh"):  # tables without their pages
        koios.pull(tmp_path, log=lambda *_: None)

    class Stop(Exception):
        pass

    def tip(out):
        raise Stop

    monkeypatch.setattr(koios, "k_tip", tip)
    (tmp_path / "raw").mkdir()
    (tmp_path / "raw" / "page.json.gz").write_bytes(b"")
    with pytest.raises(Stop):
        koios.pull(tmp_path, log=lambda *_: None, fresh=True)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["raw"]  # the cache, empty again
    assert not any((tmp_path / "raw").iterdir())


def test_long_lists_are_sampled_without_paging_far_into_them():
    """Koios refuses large offsets, so a page past the middle is counted from the end."""
    accounts = [dict(stake_address=f"s{i:06}", epoch_no=600, amount="5") for i in range(20_400)]

    class Fake(koios.Koios):
        def __init__(self):
            self.offsets = []

        def count(self, endpoint, params):
            return len(accounts)

        def page(self, endpoint, params=None, body=None):
            if "amount" in params:  # the large accounts, fetched apart: none here
                return []
            self.offsets.append(params["offset"])
            rows = accounts[::-1] if params["order"].endswith("desc") else accounts
            return rows[params["offset"] :][: params["limit"]]

    k = Fake()
    rows = koios.delegator_rows(k, "drep_always_abstain", None)
    want = [i for start in (0, 6000, 13_000) for i in range(start, start + 1000)]
    assert sorted(int(r[1][1:]) for r in rows) == want
    assert max(k.offsets) < len(accounts) / 2
    assert sum(r[4] for r in rows) == pytest.approx(len(accounts))


def test_epoch_arithmetic():
    assert koios.epoch_of(koios.SHELLEY_START) == 208
    assert koios.epoch_of(koios.SHELLEY_START + 432000 * 10 + 5) == 218


def test_load_derives_outcomes_and_support(pull):
    data = dataset.load(pull)
    assert data.tip_epoch == 570
    assert list(data.proposals.outcome) == [
        "ratified",
        "expired",
        "ratified",
        "expired",
        "ratified",
    ]
    assert data.proposals.support.iloc[0] == 1.0  # every active vote was Yes
    assert data.proposals.abstain_share.iloc[0] == 0.0
    assert data.proposals.threshold.iloc[0] == 0.67
    assert data.special.loc[570, dataset.ABSTAIN] == 5e6
    assert data.series().loc[570, "dreps"] == 6


def test_ballots_only_count_dreps_with_power_at_the_close(pull):
    data = dataset.load(pull)
    eligible, voted, rationale = data.ballots(data.closed())
    assert eligible[:, 0].sum() == 5 and eligible[:, -1].sum() == 6  # drep5 appears at 565
    assert voted.sum(axis=1).tolist() == [0, 0, 5, 5, 5, 0]
    assert rationale.sum(axis=1).tolist() == [0, 0, 0, 0, 5, 0]


def test_propensity_separates_voters_from_non_voters(pull, monkeypatch):
    monkeypatch.setattr(calibrate, "FIRST_VOTING_EPOCH", 560)
    data = dataset.load(pull)
    p, q = calibrate.propensity(data, 570, 570, half_life=10, strength=2)
    assert p[0] < 0.2 and p[2] > 0.8
    assert q[4] > q[2]


def test_world_matches_observed_totals(pull, monkeypatch):
    monkeypatch.setattr(calibrate, "FIRST_VOTING_EPOCH", 560)
    monkeypatch.setattr(
        calibrate, "ahead", lambda data, *a: data.closed()[["proposal_id"]].assign(salience=0.0)
    )
    data = dataset.load(pull)
    world = calibrate.build_world(data, 570, make_params())
    on_drep = world.acct_target >= 0
    power = np.bincount(world.acct_target[on_drep], weights=world.acct_ada[on_drep])
    assert np.allclose(power, data.power.loc[570].values)
    assert world.acct_ada[world.acct_target == model.ABSTAIN].sum() == 5e6
    assert world.acct_ada[world.acct_target == model.NO_CONFIDENCE].sum() == 1e5
    assert world.pledge[0] == world.holdings[0] == 0.6e6  # the earliest delegator stands in
    assert world.actions.shape[1] == 5 and len(world.actions) == world.closes.sum()
    assert list(world.acct_owner[:4]) == [0, model.OTHERS, 1, model.OTHERS]  # the stand-in

    study = experiment.Study(
        config=dict(
            results=str(pull / "results"),
            programme=dict(epochs=36),
        ),
        data=data, params=make_params(), world=world, scenarios={}, validation_passed=True,
    )  # fmt: skip
    schemes = [mechanisms.Scheme()] + [rule(n, 36_000) for n in ("proportional", "equal", "capped")]
    table = static.analyse(study, schemes)
    table = table.set_index("scheme")
    assert table.loc["unpaid", "split_gain"] == 0
    assert table.loc["proportional", "split_gain"] < 1e-9  # splitting never helps a linear rule
    assert table.loc["equal", "newcomer_extra"] > 0.5  # fake DReps swamp an equal split
    assert table.loc["equal", "newcomer_identities"] > 100


def test_linked_accounts_replace_the_stand_in_for_pledge(pull, monkeypatch):
    import pandas as pd

    monkeypatch.setattr(calibrate, "FIRST_VOTING_EPOCH", 560)
    monkeypatch.setattr(
        calibrate, "ahead", lambda data, *a: data.closed()[["proposal_id"]].assign(salience=0.0)
    )
    rows = [
        dict(drep_id="drep0", stake_address="s0a", source="funder", balance=int(7e9)),
        dict(drep_id="drep0", stake_address="s0a", source="declared", balance=int(7e9)),
        dict(drep_id="drep0", stake_address="x", source="declared", balance=int(1e9)),
        dict(drep_id="drep1", stake_address="y", source="funder", balance=-5),
    ]
    delegated = ["drep0", "drep0", "drep_always_abstain", None]
    links = pd.DataFrame(rows).assign(delegated_drep=delegated)
    links.to_parquet(pull / "tables" / "drep_own.parquet")
    data = dataset.load(pull)
    world = calibrate.build_world(data, 570, make_params())
    assert world.holdings[:3].tolist() == [8000.0, 0.0, 0.0]  # an account counts once
    assert world.pledge[:3].tolist() == [7000.0, 0.0, 0.0]  # only what votes with the DRep
    assert np.flatnonzero(world.acct_owner == 0).tolist() == [0]  # s0a, which stays with drep0


def test_a_drep_left_by_its_last_delegator_has_not_retired(pull):
    """The model empties DReps by itself, so only deregistrations are fitted as exits."""
    path = pull / "tables" / "drep_power.parquet"
    gone = [
        dict(drep_id=d, epoch_no=e, amount=int(2e12))
        for d in ("emptied", "retired")
        for e in range(560, 568)
    ]
    pd.concat([pd.read_parquet(path), pd.DataFrame(gone)]).to_parquet(path)
    path = pull / "tables" / "drep_updates.parquet"
    left = dict(drep_id="retired", epoch_no=568, action="deregistered", block_time=2)
    pd.concat([pd.read_parquet(path), pd.DataFrame([left])]).to_parquet(path)
    moves = calibrate.churn(dataset.load(pull), 570)
    assert moves["exit_rate"] == 1 / 9 and moves["exit_power"].tolist() == [2e6]
    assert moves["entry_rate"] == 1 / 9  # drep5, from 565


def test_history_is_read_as_the_model_is(pull):
    data = dataset.load(pull)
    seen = calibrate.happened(data, 564, 570)
    assert seen["supported_ratified"] == 2 / 3 and seen["ballots"] == 3  # 566, 568 and 570
    assert seen["turnout"] == pytest.approx(12 / 21)  # DReps 3 to 5 of six
    assert seen["dreps"] == 6 and seen["drep_power"] == 21e6


def test_the_check_judges_the_typical_error_over_all_start_dates():
    rows = pd.DataFrame(
        [
            dict(metric=m, start=s, observed=1.0, simulated=1 + e, low=0.9, high=1.1, error=e,
                 no_change=0.2)
            for m, errors in dict(tau67=(0.2, -0.04), turnout=(0.2, 0.1)).items()
            for s, e in zip((605, 609), errors)
        ]
    )  # fmt: skip
    tau, turnout = calibrate.verdict(rows, dict(tau67=0.15, turnout=0.05))
    assert tau["passed"] and not turnout["passed"]
    # errors in both directions do not cancel out
    assert tau["error"] == pytest.approx(0.12) and tau["bias"] == pytest.approx(0.08)
    assert tau["latest"]["error"] == -0.04 and tau["inside"] == 2


def test_splitting_is_compared_with_the_best_single_drep():
    """Above a limit by rank, one honest DRep holds ADA back instead of going unpaid."""
    rnd = mechanisms.Round(
        power=np.array([400.0, 30.0, 20.0, 10.0]) * 1e6,
        activity=np.ones(4),
        rationale=np.zeros(4),
        delegators=np.full(4, 100.0),
        pledge=np.array([0.0, 1.0, 1.0, 1.0]) * 1e6,
    )
    skip = mechanisms.scheme(alpha=1.0, k_exclude=2, pledge_leverage=1.0)
    all_in = static._with(rnd, None, 90e6, 1.0, 1.0, 1.0, 90e6, 1)
    assert static._take(skip, all_in, 100.0, [4]) == 0.0  # second largest: not paid
    best, many, single = static.newcomer_split(skip, rnd, 100.0, 90e6, 500, 100)
    assert single == pytest.approx(30 / 32)  # with 30M it ranks below the 30M DRep, beside 2M
    assert many > 1 and best == pytest.approx(90 / 92, rel=1e-3)
    # nothing to hold back for, and nothing to gain, where every ADA counts alike
    linear = mechanisms.scheme(alpha=1.0)
    best, many, single = static.newcomer_split(linear, rnd, 100.0, 90e6, 500, 100)
    assert many == 1 and best == single == pytest.approx(90 / 550, rel=1e-4)
    # an outsider too small for the minimum is not paid
    floor = mechanisms.scheme(alpha=1.0, min_power_ada=1e9)
    assert static.newcomer_split(floor, rnd, 100.0, 90e6, 500, 100) == (0.0, 1, 0.0)


def test_an_incumbent_above_a_cap_gains_by_splitting():
    rnd = mechanisms.Round(
        power=np.array([400.0, 30.0, 20.0, 10.0]) * 1e6,
        activity=np.ones(4),
        rationale=np.zeros(4),
        delegators=np.full(4, 100.0),
        pledge=np.zeros(4),
    )
    capped = static.incumbent_split(rule("capped", 1), rnd, 100.0)
    linear = static.incumbent_split(rule("proportional", 1), rnd, 100.0)
    assert capped[0] > 0.3 and capped[1] == 1  # the largest DRep is the one that gains
    assert linear[0] < 1e-9
    # a DRep below the minimum vote rate today gains what it would if it voted
    silent = replace(rnd, activity=np.array([0.0, 1.0, 1.0, 1.0]))
    strict = mechanisms.scheme(alpha=1.0, k_exclude=1, activity_gate=0.5)
    gain = static.incumbent_split(strict, rnd, 100.0)
    assert gain[0] > 0.3 and static.incumbent_split(strict, silent, 100.0) == gain


def test_todays_facts_hold_when_a_drep_with_past_power_has_none_now(pull):
    """History has more DReps than today's snapshot: recent votes are read against history."""
    path = pull / "tables" / "drep_power.parquet"
    gone = [dict(drep_id="drep_gone", epoch_no=e, amount=int(2e12)) for e in range(560, 570)]
    pd.concat([pd.read_parquet(path), pd.DataFrame(gone)]).to_parquet(path)
    data = dataset.load(pull)
    world = calibrate.build_world(data, data.tip_epoch, make_params())
    assert data.power.shape[1] > len(world.p)
    now = report.today(SimpleNamespace(data=data, world=world))
    assert now["dreps_with_power"] == len(world.p) and 0 < now["participation"] < 1
