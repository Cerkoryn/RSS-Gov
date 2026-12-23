from dataclasses import replace

import pytest
import numpy as np

from rss_gov import mechanisms, model
from tests.conftest import RULES, rule

IDEAS = [n for n in RULES if not n.startswith(("equally", "by_"))]


def run(world, params, scheme="unpaid", response=(0.0, 0.0), seed=3, budget=200_000.0, **kw):
    scenario = model.Scenario("s", *response)
    scheme = mechanisms.Scheme() if scheme == "unpaid" else rule(scheme, budget)
    return model.run(world, params, scheme, scenario, epochs=12, seed=seed, **kw)


def test_same_seed_same_result(world, params):
    assert run(world, params) == run(world, params)
    assert run(world, params) != run(world, params, seed=4)


def test_without_a_response_paying_changes_nothing(world, params):
    unpaid = run(world, params)
    for name in ("proportional", "equal", "delegator_flat", "by_power_d80"):
        paid = run(world, params, name)
        for key in ("participation", "tau67", "supported_ratified", "backing", "drep_power"):
            assert paid[key] == unpaid[key], (name, key)
        assert paid["spent_ada"] > 0


def test_past_actions_are_replayed_whole_and_in_order(world, params):
    """Every stretch repeats consecutive epochs of history, each with its own actions."""
    numbered = replace(world, actions=np.arange(4.0)[:, None] * np.ones(5))
    closing, rows = model.replay(numbered, params, np.random.default_rng(1), 25)
    assert len(closing) == 25 and len(rows) == closing.sum()
    assert np.array_equal(closing[4:10], closing[:6])  # history is 4 epochs long and wraps
    steps = np.diff(rows[: closing[:10].sum(), 0])
    assert set(steps) <= {1.0, -3.0}  # the next action, or back to the first


def test_dreps_that_stop_voting_stay_silent_and_pay_keeps_them(world, params):
    def voting(params, scheme="unpaid", response=(0.0, 0.0)):
        return np.mean([run(world, params, scheme, response, s)["ballots"] for s in range(5)])

    everyone_stays = voting(replace(params, lapse_rate=0.0))
    assert voting(params) < everyone_stays
    assert voting(replace(params, lapse_rate=1.0, lapse_size=0.0, lapse_top=np.inf)) == 0
    # pay raises the odds of voting and lowers the odds of stopping
    likely = replace(params, lapse_rate=0.1)
    gain = voting(likely, "equal", (1.0, 0.0)) / voting(likely)
    assert gain > voting(replace(params, lapse_rate=0.0), "equal", (1.0, 0.0)) / everyone_stays
    small, large, largest = model.lapse_rates(np.array([1e4, 1e6, 1e9]), *params.lapse)
    assert small > large > 100 * largest


def test_a_dreps_own_account_stays_until_it_retires(params):
    """The pledge behind a DRep does not wander off, whatever others pay."""
    always = replace(params, hazard_large=1.0, hazard_small=1.0)
    target = np.array([0, 0, model.NONE])  # its own, a delegator's, and one whose DRep retired
    owner = np.array([0, model.OTHERS, 1])
    moved = model._move(
        always, mechanisms.Scheme(), model.Scenario(), np.random.default_rng(0), target, owner,
        np.full(3, 1e5), np.ones(3), np.array([2e5, 0.0, 1e5]), np.array([True, False, True]),
        np.zeros(3), np.zeros(3), np.ones(3),
    )  # fmt: skip
    assert moved[0] == 0 and moved[2] != model.NONE


def test_the_budget_is_never_overspent(world, params):
    for name in [n for n in IDEAS if not RULES[n].get("fee_ada")]:  # a fee adds to the pot
        out = run(world, params, name, response=(1.0, 2.0, 0.5, 0.5))
        assert out["spent_ada"] <= 200_000.0 + 1e-6, name


def test_the_first_months_are_read_from_the_same_run(world, params):
    """`interim`: the measures after the first epochs of the run, not a run of their own."""
    whole = run(world, params, "proportional", response=(1.0, 0.5))
    both = run(world, params, "proportional", response=(1.0, 0.5), interim=6)
    assert {k: v for k, v in both.items() if not k.startswith("short_")} == whole
    # the budget is spread evenly: half the programme costs the same a year
    assert both["short_annual_cost_ada"] == pytest.approx(whole["annual_cost_ada"], rel=0.05)
    assert 0 <= both["short_participation"] <= 1 and both["short_tau67"] > 0


def test_a_stronger_drep_response_never_lowers_ballots_under_an_activity_scheme(world, params):
    ballots = [run(world, params, "equal", response=(r, 0.0))["ballots"] for r in (0.0, 0.5, 2.0)]
    assert ballots[0] < ballots[1] < ballots[2]


def test_each_response_channel_is_off_unless_switched_on(world, params):
    """Reinvestment and pledge top-ups must not leak into the other scenarios."""
    scheme = mechanisms.Scheme(name="soft", budget_ada=200_000.0, pledge_leverage=5)

    def backing(*response):
        return model.run(world, params, scheme, model.Scenario("s", *response), 12, 3)["backing"]

    assert backing(0.0, 0.0) == run(world, params, "unpaid")["backing"]
    assert backing(0.0, 0.0, 0.0, 0.5) > backing(0.0, 0.0)


def test_always_abstain_accounts_can_be_left_out_of_the_reaction_to_yield(world, params):
    def go(scheme, **kw):
        scenario = model.Scenario("s", delegator_response=2.0, **kw)
        return [model.run(world, params, scheme, scenario, 12, s)["abstain"] for s in range(6)]

    yielding = rule("delegator_flat", 2e6)
    assert np.mean(go(yielding)) < np.mean(go(yielding, abstainers_indifferent=True))
    # with no yield to react to, it changes nothing
    assert go(rule("equal", 2e6)) == go(rule("equal", 2e6), abstainers_indifferent=True)


def test_a_stronger_pull_of_size_concentrates_power_and_is_no_reaction_to_pay(world, params):
    def tau(scheme, **kw):
        scenario = model.Scenario("s", **kw)
        return [model.run(world, params, scheme, scenario, 36, s)["effective_n"] for s in range(6)]

    unpaid = mechanisms.Scheme()
    assert np.mean(tau(unpaid, size_pull=1.5)) < np.mean(tau(unpaid, size_pull=0.2))
    assert tau(unpaid, size_pull=params.theta) == tau(unpaid)
    assert tau(rule("proportional", 2e5), size_pull=1.5) == tau(unpaid, size_pull=1.5)


def test_reinvested_awards_concentrate_power_under_a_proportional_rule(world, params):
    def tau_gap(scheme):
        gaps = []
        for seed in range(6):
            base = run(world, params, "unpaid", seed=seed, budget=5e6)
            paid = run(world, params, scheme, (0.0, 0.0, 1.0), seed=seed, budget=5e6)
            gaps.append(paid["effective_n"] - base["effective_n"])
        return np.mean(gaps)

    assert tau_gap("proportional") < 0
    assert tau_gap("proportional") < tau_gap("equal")


def test_a_fee_per_action_pays_what_the_closing_actions_bring(world, params):
    fee = mechanisms.Scheme(name="fee", alpha=0.0, fee_ada=1_000.0)
    params = replace(params, fee_halving_ada=np.inf)  # a fee that puts no one off
    draw = np.random.default_rng(np.random.SeedSequence(3).spawn(1)[0])  # the run's own draw
    closing = model.replay(world, params, draw, 12)[0].sum()
    out = model.run(world, params, fee, model.Scenario("s"), epochs=12, seed=3)
    assert closing > 0 and np.isclose(out["spent_ada"], 1_000.0 * closing)
    assert out["participation"] == run(world, params)["participation"]  # no response: no change


def test_a_fee_buys_the_reactions_of_a_budget_of_the_same_expected_size(world, params):
    """Behaviour follows the fee's average flow; only the money paid follows the lumps."""
    params = replace(params, fee_halving_ada=np.inf)
    fee = mechanisms.Scheme(name="fee", alpha=0.0, fee_ada=1_000.0)
    budget = mechanisms.Scheme(
        name="budget", alpha=0.0, budget_ada=1_000.0 * world.action_rate * 12
    )
    scenario = model.Scenario("s", 1.0, 2.0, 0.5, 0.5)
    a, b = (model.run(world, params, s, scenario, epochs=12, seed=3) for s in (fee, budget))
    for key in ("participation", "tau67", "ballots", "drep_power"):
        assert np.isclose(a[key], b[key]), key
    assert not np.isclose(a["spent_ada"], b["spent_ada"])


def test_a_fee_puts_proposals_off_so_fewer_actions_bring_less(world, params):
    """Every `fee_halving_ada` of fee halves the actions made; each made pays the fee."""
    fee = mechanisms.Scheme(name="fee", alpha=0.0, fee_ada=params.fee_halving_ada)
    assert model.proposals_made(fee, params) == 0.5
    free = replace(params, fee_halving_ada=np.inf)
    a, b = (
        model.run(world, p, fee, model.Scenario("s"), epochs=36, seed=3) for p in (params, free)
    )
    actions = lambda out: out["ballots"] / out["ballots_per_action"]  # noqa: E731
    assert np.isclose(a["spent_ada"], fee.fee_ada * actions(a))
    assert 0.3 < actions(a) / actions(b) < 0.7


def closings(monkeypatch, world, counts):
    """Let exactly `counts` actions close, one number per epoch, whatever the seed."""
    counts = np.array(counts)
    rows = world.actions[np.zeros(counts.sum(), int)]
    monkeypatch.setattr(model, "replay", lambda *_: (counts, rows))


@pytest.mark.parametrize("money", [dict(budget_ada=26_000.0), dict(fee_ada=1_000.0)])
def test_no_one_is_paid_for_a_window_without_a_closed_action(world, params, monkeypatch, money):
    """The pot waits for the next vote; none of it is lost, and none goes to idle DReps."""
    params = replace(params, fee_halving_ada=np.inf)
    scheme = mechanisms.Scheme(name="s", alpha=0.0, **money)
    counts = [1] * 6 + [0] * 18 + [2, 0]  # rounds 18 to 24 look back on 12 epochs without one

    def out(n):
        closings(monkeypatch, world, counts[:n])
        epochs = dict(budget_ada=1_000.0 * n) if scheme.budget_ada else {}
        return model.run(world, params, replace(scheme, **epochs), epochs=n, seed=3)

    whole = 26_000 if scheme.budget_ada else 8_000
    before = 18_000 if scheme.budget_ada else 6_000
    assert out(18)["spent_ada"] == out(25)["spent_ada"] == pytest.approx(before)
    assert out(26)["spent_ada"] == pytest.approx(whole)


def test_a_fee_alone_pays_per_vote_for_the_actions_that_brought_it(world, params, monkeypatch):
    """Behaviour still follows the usual pace, and so does pay beside a steady budget."""
    params = replace(params, fee_halving_ada=np.inf)
    counts = [3, 0, 1, 5]
    closings(monkeypatch, world, counts)
    allocate, seen = mechanisms.allocate, []

    def watch(scheme, r, pot, *rest):
        if scheme.base_per_vote_ada:  # not the parts it splits the pot into
            seen.append((r.actions, pot))
        return allocate(scheme, r, pot, *rest)

    monkeypatch.setattr(mechanisms, "allocate", watch)
    fee = mechanisms.Scheme(
        name="s", alpha=0.0, n_pay=5, base_per_vote_ada=50.0, power_share=0.0, fee_ada=1_000.0
    )
    usual = world.action_rate
    model.run(world, params, fee, epochs=4, seed=3)
    assert [n for n, _ in seen[::2]] == [3, usual, 1, 5]
    assert [n for n, _ in seen[1::2]] == [usual] * 4
    assert [pot for _, pot in seen[::2]] == pytest.approx([3_000, 0, 1_000, 5_000])
    seen.clear()
    model.run(world, params, replace(fee, budget_ada=4_000.0), epochs=4, seed=3)
    assert [n for n, _ in seen] == [usual] * 8


def test_what_the_pledge_pot_leaves_of_a_fee_waits_for_the_next_round(world, params, monkeypatch):
    """A yearly rate on pledge is over in one round of a lump; a limit per DRep still binds."""
    params = replace(params, fee_halving_ada=np.inf)
    closings(monkeypatch, world, [4] + [0] * 11)
    pots = dict(alpha=1.0, pledge_leverage=1.0, power_share=0.5, pledge_pot_rate=1e-4)

    def spent(**rule):
        scheme = mechanisms.Scheme(name="s", fee_ada=10_000.0, **rule)
        return model.run(world, params, scheme, epochs=12, seed=3)["spent_ada"]

    assert spent(**pots) == pytest.approx(40_000, rel=0.01)
    assert spent(alpha=0.0, n_pay=10, max_award_share=0.05) <= 20_000 + 1e-6


def test_proposals_a_fee_puts_off_do_not_make_pay_go_further(world, params, monkeypatch):
    """Pay buys reach and draws newcomers against the upkeep of the usual number of actions."""
    sure = replace(world, p=np.full_like(world.p, 0.998), entrant_p=np.full(2, 0.998))
    calm = replace(params, lapse_rate=0.0)
    scheme = mechanisms.Scheme(name="s", budget_ada=2e6)
    scenario = model.Scenario("s", drep_response=1.0, reinvest_response=0.5)

    def mean(key, made):
        monkeypatch.setattr(model, "proposals_made", lambda *_: made)
        runs = [model.run(sure, calm, scheme, scenario, 12, seed)[key] for seed in range(8)]
        return np.mean(runs)

    for key in ("entrants", "effective_n"):  # the same pay, everyone voting either way
        assert mean(key, 0.25) == pytest.approx(mean(key, 1.0), rel=0.02), key


def test_the_treasury_is_charged_for_its_budget_and_not_for_fees(world, params):
    def out(budget, fee, **rule):
        scheme = mechanisms.Scheme(name="s", alpha=0.0, budget_ada=budget, fee_ada=fee, **rule)
        return model.run(world, params, scheme, epochs=12, seed=3, interim=6)

    year = model.EPOCHS_PER_YEAR / 12
    only = out(240_000.0, 0.0)
    assert only["treasury_cost_ada"] == only["annual_cost_ada"]
    assert only["short_treasury_cost_ada"] == only["short_annual_cost_ada"]
    fee = out(0.0, 5_000.0)
    assert fee["treasury_cost_ada"] == fee["short_treasury_cost_ada"] == 0 < fee["annual_cost_ada"]
    both = out(240_000.0, 5_000.0)
    paid = both["spent_ada"]
    assert paid > 240_000  # all of the budget and all of the fees, each with its own delivery
    assert both["treasury_cost_ada"] == pytest.approx(both["annual_cost_ada"] * 240_000 / paid)
    assert both["treasury_cost_ada"] * paid / both["annual_cost_ada"] <= 240_000 + 1e-6
    assert both["annual_cost_ada"] - both["treasury_cost_ada"] >= (paid - 240_000) * year
    # money a limit holds back is never charged to anyone
    held = out(240_000.0, 5_000.0, n_pay=5, max_award_share=0.05)
    assert 0 < held["treasury_cost_ada"] < 0.3 * 240_000 * year
    assert out(0.0, 0.0)["treasury_cost_ada"] == 0


def test_cost_counts_what_was_paid_plus_delivery(world, params):
    out = run(world, params, "delegator_flat", budget=200_000.0)
    paid = out["spent_ada"] + out["payments"] * params.payout_fee_ada
    assert out["annual_cost_ada"] == paid * model.EPOCHS_PER_YEAR / 12
    assert run(world, params)["annual_cost_ada"] == 0


def test_every_recipient_is_paid_however_little(world, params):
    """CIP-159 direct deposits: no minimum payout, so who is paid does not depend on how much."""
    tiny, large = (run(world, params, "delegator_flat", budget=b) for b in (1.0, 200_000.0))
    assert tiny["payments"] == large["payments"] > 0


def test_participation_counts_ada_outside_dreps_as_not_voting(world, params):
    out = run(world, params)
    assert 0 < out["participation"] < out["turnout"]


def test_delegator_rewards_pull_ada_out_of_abstain(world, params):
    base = run(world, params, "unpaid")
    paid = run(world, params, "delegator_flat", response=(0.0, 5.0), budget=5e7)
    assert paid["abstain"] < base["abstain"]


def test_a_hard_cap_cuts_voting_power_even_without_a_response(world, params):
    base = run(world, params, "unpaid")
    scheme = mechanisms.Scheme(name="cap", budget_ada=1.0, pledge_leverage=10, hard_cap=True)
    capped = model.run(world, params, scheme, model.Scenario(), epochs=12, seed=3)
    assert capped["represented_share"] < base["represented_share"]
    # taking voting power away is not backing: at L = 10 a tenth of what is left is pledge
    assert capped["backing"] == pytest.approx(base["backing"], rel=0.1)


def test_trace_returns_one_row_per_epoch(world, params):
    series, actions = run(world, params, trace=True)
    assert len(series) == 12
    assert abs(sum(series[-1]["shares"].values()) - 1) < 1e-9
    assert all(0 <= a["turnout"] <= 1 for a in actions)


def test_unpaid_concentration_stays_near_its_start(world, params):
    """Guards against the old model's failure: a baseline that dissolves on its own."""
    start = np.bincount(
        world.acct_target[world.acct_target >= 0], weights=world.acct_ada[world.acct_target >= 0]
    )
    from rss_gov.metrics import effective_number

    out = model.run(world, params, mechanisms.Scheme(), epochs=36, seed=1)
    assert abs(out["effective_n"] / effective_number(start) - 1) < 0.35


@pytest.mark.parametrize("mode", ["passthrough", "per_drep"])
def test_a_delegator_pot_per_drep_dilutes_as_delegation_arrives(params, mode):
    """Two DReps share the same delegator award. Arrivals must not all pile into the
    smaller one: its yield falls as it fills."""
    from tests.conftest import make_params

    params = make_params(hazard_large=0.1, hazard_small=0.1, abstain_large=0.05, abstain_small=0.05)
    n = 2000
    target = np.concatenate([[0, 1], np.full(n, model.ABSTAIN)])
    acct_ada = np.concatenate([[1_000.0, 100_000.0], np.full(n, 1_000.0)])
    power = np.array([1_000.0, 100_000.0])
    yield_pp = 50_000.0 / power  # the same award (in points x ADA) behind both DReps
    scheme = mechanisms.Scheme(budget_ada=1.0, delegator_share=0.8, delegator_mode=mode)
    moved = model._move(
        params, scheme, model.Scenario("s", 0.0, 1.0), np.random.default_rng(0), target,
        np.full(n + 2, model.OTHERS), acct_ada, np.ones(n + 2), power, np.array([True, True]), np.zeros(2), yield_pp,
        np.ones(2),
    )  # fmt: skip
    after = np.bincount(moved[moved >= 0], weights=acct_ada[moved >= 0], minlength=2)
    assert after.sum() > 300_000  # the yield pulled abstaining accounts in
    assert after[0] > 20 * power[0]  # the high-yield DRep grew a lot ...
    assert after[0] < 0.5 * after.sum()  # ... but stopped attracting once its yield fell


def test_pledge_is_added_only_where_it_pays(world, params):
    """Under a pledge soft cap, a DRep adds pledge only for a return; under equal pay, never."""

    def backing(scheme, hurdle=0.0):
        scenario = model.Scenario("s", pledge_response=0.5, pledge_min_return=hurdle)
        return model.run(world, params, scheme, scenario, epochs=12, seed=3)["backing"]

    base = run(world, params, "unpaid")["backing"]
    soft = mechanisms.Scheme(name="soft", budget_ada=200_000.0, pledge_leverage=5)
    assert backing(soft) > base
    assert backing(soft, hurdle=1e9) == base
    equal = mechanisms.Scheme(name="eq", alpha=0.0, budget_ada=200_000.0, pledge_leverage=5)
    assert backing(equal) == base
    capped = mechanisms.Scheme(name="capped", budget_ada=200_000.0, pledge_leverage=5, cap_ada=1.0)
    assert backing(capped) < backing(soft)


def test_pledge_added_is_limited_by_wealth_and_votes_with_the_drep(world, params):
    soft = mechanisms.Scheme(name="soft", budget_ada=200_000.0, pledge_leverage=5)

    def out(multiple):
        scenario = model.Scenario("s", pledge_response=0.5, pledge_wealth_multiple=multiple)
        return model.run(world, params, soft, scenario, epochs=12, seed=3)

    base, poor, free = run(world, params, "unpaid"), out(1.0), out(0.0)
    assert base["backing"] < poor["backing"] < free["backing"]
    assert free["drep_power"] > poor["drep_power"] > base["drep_power"]


ALL = dict(
    drep_response=1.0,
    delegator_response=0.5,
    reinvest_response=0.5,
    pledge_response=0.5,
    pledge_min_return=0.05,
)


def test_a_lock_line_above_every_drep_is_the_rule_without_it(world, params):
    def out(line):
        scheme = rule("power_plus_pledge", 5e6, lock_above_ada=line)
        return model.run(world, params, scheme, model.Scenario("s", **ALL), epochs=12, seed=3)

    assert out(1e15) == out(0.0) != out(1.0)


def test_locked_pay_becomes_pledge_even_without_a_response(world, params):
    """The lock is part of the rule, not a reaction: the ADA paid stays delegated to the DRep."""
    unpaid = run(world, params)
    paid = run(world, params, "equal", budget=5e6)
    lock = model.run(
        world, params, rule("equal", 5e6, lock_above_ada=1.0), model.Scenario(), epochs=12, seed=3
    )
    assert paid["backing"] == unpaid["backing"] and lock["backing"] > unpaid["backing"]
    assert lock["spent_ada"] == pytest.approx(5e6)
    # on average half of it is out over the run, and three quarters over the second half
    assert 0.6 * 5e6 < lock["drep_power"] - unpaid["drep_power"] < 0.9 * 5e6


def test_locked_pay_buys_only_the_reach_that_leaks(world, params):
    def out(leak=0.0, reach=0.5, line=1.0):
        scheme = rule("proportional", 5e6, lock_above_ada=line)
        scenario = model.Scenario("s", reinvest_response=reach, lock_reach=leak)
        return [
            model.run(world, params, scheme, scenario, epochs=12, seed=s)["effective_n"]
            for s in range(6)
        ]

    assert out() == out(reach=0.0)  # nothing leaks: as if pay bought no reach at all
    assert np.mean(out()) > np.mean(out(leak=0.25)) > np.mean(out(leak=1.0))
    assert out(line=0.0) == out(leak=1.0, line=0.0)  # nothing locked: a leak means nothing


def test_a_locked_ada_is_worth_less_to_a_drep_by_the_return_it_wants(world, params):
    def ballots(line, hurdle):
        scheme = rule("equal", 5e6, lock_above_ada=line)
        scenario = model.Scenario("s", drep_response=1.0, pledge_min_return=hurdle)
        return sum(
            model.run(world, params, scheme, scenario, epochs=12, seed=s)["ballots"]
            for s in range(4)
        )

    assert ballots(0.0, 0.9) == ballots(0.0, 0.0)
    assert ballots(1.0, 0.9) < ballots(1.0, 0.0)


def test_locked_pay_is_not_taken_back(world, params, monkeypatch):
    """A DRep may take back pledge it added itself. With none added there is nothing to take."""
    asked = []
    gain = mechanisms.pledge_gain

    def spy(scheme, rnd, pot, step):
        asked.append(step.min())
        return gain(scheme, rnd, pot, step)

    monkeypatch.setattr(mechanisms, "pledge_gain", spy)
    scheme = rule("power_plus_pledge", 5e6, lock_above_ada=1.0)
    scenario = model.Scenario("s", pledge_response=0.5, pledge_min_return=1e9)
    model.run(world, params, scheme, scenario, epochs=12, seed=3)
    assert asked and min(asked) == 0.0


def test_no_confidence_ada_backs_a_motion_of_no_confidence_and_nothing_else(world, params):
    """As in the ledger: always-no-confidence counts as yes there, and as no on the rest."""
    special = world.acct_target == model.NO_CONFIDENCE
    ada = world.acct_ada.copy()
    ada[special] = 9 * ada[world.acct_target >= 0].sum() / special.sum()

    def ratified(motion):
        pool = np.array([[0.67, 0.9, 0.0, 0.0, motion]])
        w = replace(world, acct_ada=ada, actions=pool, closes=np.array([1]))
        _, actions = run(w, params, trace=True)
        return {a["ratified"] for a in actions}

    assert ratified(1.0) == {True} and ratified(0.0) == {False}


def test_untraced_wealth_raises_what_a_drep_can_add_and_nothing_else(world, params):
    soft = mechanisms.Scheme(name="soft", budget_ada=200_000.0, pledge_leverage=1)

    def out(scheme, share):
        scenario = model.Scenario(
            "s", pledge_response=0.5, pledge_wealth_multiple=1.0, untraced_wealth_share=share
        )
        return model.run(world, params, scheme, scenario, epochs=12, seed=3)

    traced, rich = out(soft, 0.0), out(soft, 0.5)
    assert rich["backing"] > traced["backing"]
    assert out(soft, 1e-12)["backing"] == pytest.approx(traced["backing"])
    plain = mechanisms.Scheme(name="plain", budget_ada=200_000.0)  # no pledge in the rule
    assert out(plain, 0.5) == out(plain, 0.0)


def test_pledge_added_counts_in_the_ada_participation_is_measured_against(world, params):
    soft = mechanisms.Scheme(name="soft", budget_ada=200_000.0, pledge_leverage=1)
    scenario = model.Scenario("s", pledge_response=0.99)
    _, actions = model.run(world, params, soft, scenario, epochs=12, seed=3, trace=True)
    assert all(a["participation"] <= a["turnout"] + 1e-12 for a in actions)


def test_what_a_limit_per_drep_holds_back_is_never_paid(world, params):
    def spent(**kw):
        rule = dict(alpha=0.0, n_pay=10) | kw
        scheme = mechanisms.Scheme(name="s", budget_ada=1.2e6, **rule)
        return model.run(world, params, scheme, model.Scenario(), epochs=12, seed=3)["spent_ada"]

    assert spent() == pytest.approx(1.2e6)
    assert spent(max_award_share=0.05) <= 0.5 * 1.2e6 + 1  # at most ten times 5% every round
    # nor what the pledge pot does not pay: carried over, it would swell the power pot
    pots = dict(alpha=1.0, pledge_leverage=1.0, power_share=0.5)
    assert spent(**pots) == pytest.approx(1.2e6)
    assert 0.6e6 < spent(**pots, pledge_pot_rate=1e-4) < 0.61e6


def test_a_wealthy_newcomer_joins_only_where_it_pays_more_than_its_hurdle(world, params):
    contest = mechanisms.Scheme(
        name="contest", budget_ada=5e6, alpha=1.0, pledge_leverage=1.0, n_pay=100
    )

    def go(scheme, **kw):
        scenario = model.Scenario("w", pledge_min_return=0.05, **kw)
        return model.run(world, params, scheme, scenario, epochs=12, seed=3)

    none = go(contest)
    assert none["whale_take"] == 0 and none["whale_pledge"] == 0
    assert go(contest, whale_ada=0.0) == none  # no newcomer: the same run, draw for draw
    rich = go(contest, whale_ada=5e7)
    assert rich["whale_pledge"] > 0 and 0 < rich["whale_take"] < 1
    assert rich["backing"] > none["backing"]  # its own ADA backs its votes in full
    # nothing paid, or a return on its ADA below the hurdle: it stays out
    unpaid = go(mechanisms.Scheme(name="unpaid"), whale_ada=5e7)
    assert unpaid["whale_take"] == 0 and unpaid["whale_pledge"] == 0
    steep = model.run(
        world, params, contest, model.Scenario("w", pledge_min_return=50.0, whale_ada=5e7), 12, 3
    )
    assert steep["whale_pledge"] == 0
    # while it stays out, everyone else has the same luck as without it
    assert steep == model.run(
        world, params, contest, model.Scenario("w", pledge_min_return=50.0), 12, 3
    )
    # a pot that grows with pledge pays it that rate on its ADA: below the hurdle, nothing
    slow = mechanisms.scheme(**{**contest.to_dict(), "pledge_rate": 0.02})
    assert go(slow, whale_ada=5e7)["whale_pledge"] == 0
    fast = mechanisms.scheme(**{**contest.to_dict(), "pledge_rate": 0.5})
    assert go(fast, whale_ada=5e7)["whale_pledge"] > 0


def test_a_newcomer_has_its_own_hurdle_and_may_split_into_several_dreps(world, params):
    capped = mechanisms.Scheme(
        name="capped contest", budget_ada=5e6, alpha=1.0, pledge_leverage=1.0, cap_ada=2e5
    )

    def go(**kw):
        scenario = model.Scenario("w", pledge_min_return=0.05, whale_ada=5e7, **kw)
        return model.run(world, params, capped, scenario, epochs=12, seed=3)

    one = go()
    assert go(whale_min_return=0.05) == one  # None: the DReps' hurdle
    assert go(whale_min_return=50.0)["whale_pledge"] == 0
    assert one["whale_dreps"] <= 1
    # a cap on counted power per DRep binds one identity, not twenty
    many = go(whale_identities=20)
    assert many["whale_dreps"] > 1 and many["whale_take"] > one["whale_take"]
    with pytest.raises(ValueError):
        go(whale_identities=0)


def test_a_pledge_holding_period_changes_nothing_where_no_rule_reads_pledge(world, params):
    plain = mechanisms.Scheme(name="plain", budget_ada=5e6, alpha=1.0, delegator_share=0.5)
    scenario = model.Scenario(
        "w", 0.5, 1.0, 0.2, 0.5, 0.05, whale_ada=5e7, whale_min_return=0.01, whale_identities=5
    )
    held = replace(plain, pledge_hold_epochs=6)
    assert model.run(world, params, held, scenario, 12, 3) == model.run(
        world, params, plain, scenario, 12, 3
    )


def test_pledge_added_waits_before_it_counts(world, params):
    """Pledge added during the programme pays only after the wait: a wait as long as the
    programme leaves DReps nothing to add for, and pledge they hold from the start counts."""
    soft = mechanisms.Scheme(name="soft", budget_ada=200_000.0, pledge_leverage=5)
    scenario = model.Scenario("s", pledge_response=0.5)

    def backing(hold):
        scheme = replace(soft, pledge_hold_epochs=hold)
        return model.run(world, params, scheme, scenario, epochs=12, seed=3)["backing"]

    base = run(world, params, "unpaid")["backing"]
    assert backing(0) > backing(6) > base
    assert backing(11) == base  # added now, it would first count after the last round
    # with no reactions, pledge held from the start is paid for as before
    quiet = model.Scenario("q")
    minimum = mechanisms.Scheme(name="min", budget_ada=200_000.0, min_pledge_ada=1.0)
    paid = model.run(world, params, minimum, quiet, 12, 3)
    waited = model.run(world, params, replace(minimum, pledge_hold_epochs=11), quiet, 12, 3)
    assert waited["spent_ada"] == pytest.approx(paid["spent_ada"])


def test_a_newcomer_waits_out_the_holding_period_only_if_it_stays_long_enough(world, params):
    contest = mechanisms.Scheme(
        name="contest", budget_ada=5e6, alpha=1.0, pledge_leverage=1.0, n_pay=100
    )
    scenario = model.Scenario(
        "w", pledge_min_return=0.05, whale_ada=5e7, whale_min_return=0.01, whale_identities=5
    )

    def go(hold, stays=0):
        scheme = replace(contest, pledge_hold_epochs=hold)
        return model.run(world, params, scheme, replace(scenario, whale_stays=stays), 12, 3)

    takes = [go(hold)["whale_take"] for hold in (0, 3, 9)]
    assert takes[0] > takes[1] > takes[2] > 0  # it comes, but is paid for fewer rounds
    assert go(0, stays=73) == go(0)  # without a wait, how long it stays changes nothing
    # here for the programme only, it cannot wait 11 rounds out of 11
    assert go(11)["whale_pledge"] == 0 and go(11)["whale_take"] == 0
    # expecting to stay on, it self-delegates anyway: no pay yet, but its voting power
    long = go(11, stays=73)
    assert long["whale_take"] == 0 and long["whale_pledge"] > 0 and long["whale_power"] > 0


def test_a_drep_takes_back_added_pledge_once_it_stops_paying(world, params, monkeypatch):
    soft = mechanisms.Scheme(name="soft", budget_ada=2e5, alpha=1.0, pledge_leverage=1.0)
    hard = mechanisms.scheme(**{**soft.to_dict(), "hard_cap": True})
    scenario = model.Scenario("s", pledge_response=0.9, pledge_min_return=0.0001)
    real, calls = mechanisms.pledge_gain, []

    def pays_at_first(s, r, pot, extra):  # pledge pays for three epochs, then never again
        calls.append(1)
        return real(s, r, pot, extra) if len(calls) <= 3 else np.zeros(len(r.power))

    def backing(scheme):
        calls.clear()
        series, _ = model.run(world, params, scheme, scenario, 12, 3, trace=True)
        return np.array([row["backing"] for row in series])

    monkeypatch.setattr(mechanisms, "pledge_gain", pays_at_first)
    soft_backing, hard_backing = backing(soft), backing(hard)
    monkeypatch.undo()
    unpaid = run(world, params, "unpaid")["backing"]
    assert soft_backing.max() > soft_backing[-1] > unpaid * 0.99  # some taken back, not more
    assert hard_backing[-1] >= hard_backing.max() * 0.99  # kept under a hard cap


def test_each_candidate_weighs_registering_by_its_own_pay(world, params):
    """Under a minimum pledge only would-be DReps holding it are drawn in by pay; the
    median newcomer holds too little, so judging all by it drew none."""

    def entrants(min_pledge, response):
        scheme = mechanisms.Scheme(name="m", budget_ada=2e6, min_pledge_ada=min_pledge)
        scenario = model.Scenario("s", drep_response=response)
        return sum(
            model.run(world, params, scheme, scenario, 12, seed)["entrants"] for seed in range(6)
        )

    unpaid = entrants(0, 0.0)
    assert entrants(10_000, 1.0) > unpaid  # the candidates with 20,000 ADA of their own
    assert entrants(50_000, 1.0) == unpaid  # nobody holds enough: nobody is drawn in
    assert entrants(0, 1.0) > entrants(10_000, 1.0)


def test_yield_is_felt_in_full_only_as_far_as_it_was_measured(params):
    felt = model.yield_pull(np.array([-1, 0, 1, 3, 3.001, 5, 9, 200]), params)
    assert params.yield_seen_pp == 3
    np.testing.assert_allclose(felt[:4], [0, 0, 1, 3])
    assert felt[4] - felt[3] == pytest.approx(0.001, rel=0.01)  # no jump or kink at 3
    assert 1 > (felt[5] - felt[3]) / 2 > (felt[6] - felt[5]) / 4 > 0  # then less and less
    assert felt[7] > felt[6]  # but always more


def test_the_caps_on_reactions_are_assumptions(world, params):
    scheme = mechanisms.Scheme(name="m", budget_ada=2e6)
    scenario = model.Scenario("s", drep_response=2.0)
    wide = model.run(world, params, scheme, scenario, 12, 1)["entrants"]
    tight = model.run(world, replace(params, entry_cap=1.0), scheme, scenario, 12, 1)["entrants"]
    assert tight <= wide


def test_removing_direct_retention_preserves_the_voting_response(world, params):
    pay = rule("equal", 200_000.0)
    normal = model.Scenario(drep_response=1.0)
    off = replace(normal, direct_retention=False)
    never = replace(params, lapse_rate=0.0)
    assert model.run(world, never, pay, normal, 12, 3) == model.run(world, never, pay, off, 12, 3)
    assert (
        model.run(world, never, pay, off, 12, 3)["ballots"]
        > model.run(world, never, pay, model.Scenario(), 12, 3)["ballots"]
    )
    certain = replace(params, lapse_rate=1.0, lapse_size=0.0, lapse_top=np.inf)
    assert model.run(world, certain, pay, off, 12, 3)["ballots"] == 0
    assert model.run(world, certain, pay, normal, 12, 3)["ballots"] > 0
