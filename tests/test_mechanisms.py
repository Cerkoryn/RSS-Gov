import numpy as np
import pytest

from rss_gov import designs
from rss_gov import mechanisms as m
from tests.conftest import RULES, rule


def make_round(n=5):
    return m.Round(
        power=np.array([100.0, 50.0, 20.0, 10.0, 0.5])[:n] * 1e6,
        activity=np.array([1.0, 0.5, 1.0, 0.0, 1.0])[:n],
        rationale=np.array([1.0, 0.0, 0.5, 0.0, 0.0])[:n],
        delegators=np.array([500.0, 100.0, 30.0, 5.0, 1.0])[:n],
        pledge=np.array([1.0, 0.1, 2.0, 0.0, 0.5])[:n] * 1e6,
    )


@pytest.mark.parametrize("name", sorted(RULES))
def test_every_listed_rule_pays_out_at_most_the_pot(name):
    scheme = rule(name, 3600.0)
    r = make_round()
    award, yields = m.allocate(scheme, r, 100.0)
    total = award.sum() + (yields * r.power).sum()
    assert (award >= 0).all() and (yields >= 0).all()
    assert total <= 100.0 + 1e-9
    ceiling = scheme.per_vote_ada or scheme.max_award_share  # these may leave money unspent
    if award.sum() > 0 and not ceiling:
        assert total == pytest.approx(100.0)


def test_unpaid_pays_nothing():
    award, yields = m.allocate(m.Scheme(), make_round(), 0.0)
    assert award.sum() == 0 and yields.sum() == 0


def test_proportional_pays_by_power_times_activity():
    award, _ = m.allocate(m.Scheme(budget_ada=1, alpha=1), make_round(), 100.0)
    weights = np.array([100, 25, 20, 0, 0.5])
    assert award == pytest.approx(100 * weights / weights.sum())


def test_equal_pays_active_dreps_by_activity_only():
    award, _ = m.allocate(m.Scheme(budget_ada=1, alpha=0), make_round(), 70.0)
    assert award == pytest.approx([20, 10, 20, 0, 20])


def test_exclude_k_pay_n_skips_the_largest_and_inactive():
    scheme = m.Scheme(budget_ada=1, alpha=0, k_exclude=1, n_pay=2)
    award, _ = m.allocate(scheme, make_round(), 30.0)
    assert award[0] == 0 and award[3] == 0 and award[4] == 0
    assert award[1] > 0 and award[2] > 0


def test_cap_limits_counted_power():
    award, _ = m.allocate(m.Scheme(budget_ada=1, cap_ada=20e6), make_round(3), 90.0)
    assert award == pytest.approx([36, 18, 36])  # equal counted power, so by vote rate only


def test_floors_and_gate_exclude():
    scheme = m.Scheme(budget_ada=1, min_power_ada=15e6, min_delegators=50, activity_gate=0.75)
    award, _ = m.allocate(scheme, make_round(), 10.0)
    assert (award > 0).tolist() == [True, False, False, False, False]


def test_delegator_share_splits_the_pot():
    r = make_round()
    for mode in ("flat", "passthrough"):
        scheme = m.Scheme(budget_ada=1, delegator_share=0.8, delegator_mode=mode)
        award, yields = m.allocate(scheme, r, 100.0)
        assert award.sum() == pytest.approx(20.0)
        assert (yields * r.power).sum() == pytest.approx(80.0)
    scheme = m.Scheme(budget_ada=1, delegator_share=0.5, delegator_mode="flat")
    flat = m.allocate(scheme, r, 100.0)[1]
    per_vote = flat[flat > 0] / r.activity[flat > 0]
    assert per_vote == pytest.approx(per_vote[0])  # one yield per unit of vote rate
    assert flat[3] == 0  # delegators of a DRep that did not vote get nothing


def test_per_drep_delegator_pots_follow_their_own_rule():
    r = make_round()
    pots = lambda **kw: (lambda y: y * r.power)(  # noqa: E731
        m.allocate(
            m.Scheme(budget_ada=1, delegator_share=0.5, delegator_mode="per_drep", **kw), r, 100.0
        )[1]
    )
    # by counted power, nothing capped: the same as a flat yield, whatever the DRep rule
    flat = m.allocate(m.Scheme(budget_ada=1, delegator_share=0.5, delegator_mode="flat"), r, 100.0)[
        1
    ]
    for alpha in (1.0, 0.5, 0.0):
        assert pots(alpha=alpha) == pytest.approx(flat * r.power)
    # equal per DRep: every paid DRep's delegators share the same pot per unit of vote rate
    equal = pots(delegator_alpha=0.0)
    per_vote = equal[equal > 0] / r.activity[equal > 0]
    assert per_vote == pytest.approx(per_vote[0]) and equal.sum() == pytest.approx(50.0)
    assert equal[3] == 0  # a DRep that did not vote: its delegators get nothing
    # a pledge soft cap limits what each DRep's delegators share, unlike a flat yield
    capped = pots(pledge_leverage=1.0)
    counted = np.minimum(r.power, r.pledge) * r.activity
    assert capped == pytest.approx(50.0 * counted / counted.sum())
    with pytest.raises(ValueError):
        m.Scheme(delegator_mode="per_drep", delegator_alpha=1.5)


def test_soft_pledge_limits_counted_power_but_not_voting_power():
    scheme = m.Scheme(budget_ada=1, pledge_leverage=10)
    r = make_round()
    assert m.counted_power(scheme, r)[1] == pytest.approx(1e6)
    assert (m.voting_power(scheme, r.power, r.pledge) == r.power).all()
    hard = m.Scheme(budget_ada=1, pledge_leverage=10, hard_cap=True)
    assert m.voting_power(hard, r.power, r.pledge)[1] == pytest.approx(1e6)


def test_feasibility_flags_hard_fork_only_designs():
    assert rule("proportional", 1).feasibility()["pilot_testable"]
    hard = rule("pledge_hard_cap", 1).feasibility()
    assert hard["requires_hard_fork"] and not hard["pilot_testable"]


@pytest.mark.parametrize("name", sorted(RULES))
def test_only_explicit_votes_are_paid(name):
    """A DRep that did not vote earns nothing, and neither do its delegators."""
    r = make_round()
    award, yields = m.allocate(rule(name, 1), r, 100.0)
    assert award[3] == 0 and yields[3] == 0


def test_every_vote_earns_the_same_increment():
    r = make_round()
    half = m.weights(m.Scheme(budget_ada=1), m.replace(r, activity=np.full(5, 0.5)))
    full = m.weights(m.Scheme(budget_ada=1), m.replace(r, activity=np.ones(5)))
    assert full == pytest.approx(2 * half)


def test_one_more_vote_is_worth_something_to_a_drep_that_has_not_voted():
    r = make_round()
    value = m.vote_value(rule("proportional", 1), r, 100.0)
    assert value[3] > 0
    assert value[0] > value[2]


def test_what_a_vote_or_pledge_is_worth_is_reckoned_one_drep_at_a_time():
    """A DRep weighs its own change only: others that do not vote, or lack the pledge, take
    nobody's place in its reckoning. Checked against changing each DRep alone."""
    rng = np.random.default_rng(0)
    n, pot = 40, 1000.0
    rules = [
        dict(n_pay=8, activity_gate=0.7),
        dict(k_exclude=5, n_pay=8, activity_gate=0.7),
        dict(k_exclude=12, activity_gate=0.7),
        dict(k_exclude=12, min_paid=20, activity_gate=0.9),
        dict(skip_share=0.8, n_pay=3, activity_gate=0.7),
        dict(k_exclude=5, top_weight=0.25, n_pay=6),
        dict(k_exclude=5, n_pay=8, roll_down=True),
        dict(k_exclude=5, n_pay=8, min_pledge_ada=5e5),
        dict(n_pay=8, min_pledge_ada=5e5, pledge_leverage=2.0),
        dict(k_exclude=5, n_pay=8, min_pledge_ada=5e5, pledge_rate=0.01, activity_gate=0.7),
        dict(k_exclude=5, n_pay=8, activity_gate=0.7, equal_share=0.5),
        dict(activity_gate=0.7, max_award_share=0.05),
    ]
    for kw in rules:
        s = m.Scheme(budget_ada=1, alpha=1.0, **kw)
        r = m.Round(
            power=rng.lognormal(14, 2, n),
            activity=rng.choice([0.0, 0.3, 0.8, 1.0], n),
            rationale=rng.random(n),
            delegators=np.ones(n),
            pledge=rng.lognormal(13, 1, n),
        )
        me = np.eye(n, dtype=bool)
        votes = [m.replace(r, activity=np.where(i, 1.0, r.activity)) for i in me]
        alone = [m.allocate(s, v, pot)[0][i] for i, v in enumerate(votes)]
        assert m.vote_value(s, r, pot) == pytest.approx(alone), kw
        assert (m.vote_value(s, r, pot)[m._kept(s, r) > 0] > 0).all(), kw
        now = m.allocate(s, r, pot)[0]
        for extra in (5e5, -0.5 * r.pledge):  # adding pledge, and taking some back
            other = [m.replace(r, pledge=np.where(i, r.pledge + extra, r.pledge)) for i in me]
            alone = [m.allocate(s, v, pot)[0][i] for i, v in enumerate(other)]
            assert m.pledge_gain(s, r, pot, extra) == pytest.approx(alone - now, abs=1e-9), kw


def test_a_rule_can_give_the_whole_pot_to_delegators():
    r = make_round()
    for mode in ("passthrough", "flat", "per_drep"):
        s = m.Scheme(budget_ada=1, delegator_share=1.0, delegator_mode=mode)
        award, yields = m.allocate(s, r, 100.0)
        assert not award.any() and (yields * r.power).sum() == pytest.approx(100.0)
        assert yields[3] == 0  # still only through DReps that vote


def test_a_fee_per_action_funds_the_pot_and_needs_a_hard_fork():
    fee = m.Scheme(name="fee", alpha=0.0, fee_ada=25_000)
    assert fee.paid and fee.income(36, 2) == 50_000 and fee.income(36, 0) == 0
    assert m.Scheme(name="mix", budget_ada=3.6e6, fee_ada=1e3).income(36, 1.5) == 101_500
    flags = fee.feasibility()
    assert flags["requires_hard_fork"] and not flags["pilot_testable"]
    with pytest.raises(ValueError):
        m.Scheme(fee_ada=-1)


def test_a_pledge_holding_period_is_part_of_the_rule_only_where_pledge_counts():
    held = m.Scheme(budget_ada=5e6, min_pledge_ada=1e4, pledge_hold_epochs=18)
    assert held.pledge_wait == 18 and "held for 18 epochs" in designs.sentence(held)
    assert any("held for a time" in note for note in held.feasibility()["notes"])
    plain = m.Scheme(budget_ada=5e6, pledge_hold_epochs=18)  # nothing reads pledge
    assert plain.pledge_wait == 0 and "held" not in designs.sentence(plain)
    assert not any("held for a time" in note for note in plain.feasibility()["notes"])
    with pytest.raises(ValueError):
        m.Scheme(pledge_hold_epochs=-1)


def test_a_rule_refuses_unknown_or_inconsistent_settings():
    with pytest.raises(ValueError):
        m.scheme(nope=1)
    with pytest.raises(ValueError):
        m.Scheme(hard_cap=True)
    assert m.scheme(cap_ada=None).cap_ada == float("inf")  # null: no cap


def test_min_share_pays_only_dreps_over_that_share_of_all_power():
    r = make_round()  # total 180.5M: 10% is 18.05M
    award, _ = m.allocate(m.Scheme(budget_ada=1, alpha=0, min_share=0.1), r, 30.0)
    assert (award > 0).tolist() == [True, True, True, False, False]


def test_threshold_k_pays_at_most_one_kth_each_and_keeps_the_rest():
    scheme = rule("threshold_k", 1)
    r = make_round()
    award, _ = m.allocate(m.replace(scheme, min_share=0.1, max_award_share=0.1), r, 100.0)
    assert award == pytest.approx([10, 10, 10, 0, 0])  # B/k each; 70 stays in the pot


def test_pay_per_vote_is_a_rate_until_the_pot_runs_out():
    r = m.replace(make_round(), actions=4.0)
    scheme = m.Scheme(budget_ada=1, alpha=0, per_vote_ada=2.0)
    award, _ = m.allocate(scheme, r, 1000.0)
    assert award == pytest.approx([8, 4, 8, 0, 8])  # 2 ADA x 4 actions x vote rate
    short, _ = m.allocate(scheme, r, 14.0)
    assert short == pytest.approx(np.array([8, 4, 8, 0, 8]) * 14 / 28)
    assert m.vote_value(scheme, r, 1000.0) == pytest.approx([2, 2, 2, 2, 2])
    with pytest.raises(ValueError):
        m.Scheme(budget_ada=1, alpha=1, per_vote_ada=2.0)


@pytest.mark.parametrize("pot, each", [(10_000, 100), (100, 50)])
def test_fixed_pay_matches_the_one_action_promise(pot, each):
    r = m.replace(make_round(2), activity=np.ones(2), rationale=np.ones(2))
    s = m.Scheme(budget_ada=1, alpha=0, per_vote_ada=100)
    award, yields = m.allocate(s, r, pot)
    assert award == pytest.approx([each, each])
    assert not yields.any()
    assert m.vote_value(s, r, pot) == pytest.approx([each, each])


@pytest.mark.parametrize("pot, values", [(10_000, [100, 100]), (90, [60, 90])])
def test_fixed_pay_unilateral_incentives_obey_the_same_ceiling(pot, values):
    r = m.replace(make_round(2), activity=np.array([0, 0.5]))
    s = m.Scheme(budget_ada=1, alpha=0, per_vote_ada=100)
    assert m.vote_value(s, r, pot) == pytest.approx(values)
    for i, want in enumerate(values):
        changed = m.replace(r, activity=np.where(np.arange(2) == i, 1, r.activity))
        assert m.allocate(s, changed, pot)[0][i] == pytest.approx(want)


@pytest.mark.parametrize(
    "options, message",
    [
        (dict(equal_share=0.5), "equal_share"),
        (dict(equal_share=1), "equal_share"),
        (dict(rationale_bonus=1), "rationale_bonus"),
        (dict(equal_share=0.5, rationale_bonus=1), "equal_share"),
    ],
)
def test_fixed_pay_refuses_separate_equal_pots_and_rationale_bonuses(options, message):
    with pytest.raises(ValueError, match=message):
        m.Scheme(alpha=0, per_vote_ada=100, **options)


def test_award_cap_is_not_passed_on_to_others():
    award, _ = m.allocate(m.Scheme(budget_ada=1, alpha=1, max_award_share=0.3), make_round(), 100)
    weights = np.array([100, 25, 20, 0, 0.5])
    assert award == pytest.approx(np.minimum(100 * weights / weights.sum(), 30))


def test_redistribute_cap_shares_excess_among_uncapped_paid_dreps():
    r = make_round()  # weights: [100, 25, 20, 0 (non-voter), 0.5]
    # 30% cap: DRep 0 capped at 30; remaining 70 split over [25, 20, 0.5] -> [38.46, 30.77, 0.77]
    # iter 2: DReps 1 and 2 also exceed 30, so DReps 0,1,2 capped at 30; remaining 10 goes to DRep 4
    s = m.Scheme(budget_ada=1, alpha=1, max_award_share=0.3, redistribute_cap=True)
    award, _ = m.allocate(s, r, 100.0)
    assert award == pytest.approx([30.0, 30.0, 30.0, 0.0, 10.0])
    assert award.sum() == pytest.approx(100.0)
    assert award[3] == 0.0  # non-voter never receives redistributed excess

    # When too few DReps qualify to absorb the pot (4 voters * 20% = 80%), remainder stays unspent
    s20 = m.Scheme(budget_ada=1, alpha=1, max_award_share=0.2, redistribute_cap=True)
    award20, _ = m.allocate(s20, r, 100.0)
    assert award20 == pytest.approx([20.0, 20.0, 20.0, 0.0, 20.0])

    # pledge_gain is zero for zero extra pledge and zero for an already-capped DRep
    sp = m.Scheme(
        budget_ada=1, alpha=1, pledge_leverage=1, max_award_share=0.3, redistribute_cap=True
    )
    assert m.pledge_gain(sp, r, 100.0, np.zeros(len(r.power))) == pytest.approx(0.0)
    vv = m.vote_value(sp, r, 100.0)
    assert np.all(vv >= 0) and np.all(vv <= 30.0 + 1e-9)

    with pytest.raises(ValueError, match="max_award_share"):
        m.Scheme(budget_ada=1, redistribute_cap=True)
    with pytest.raises(ValueError, match="redistribute"):
        m.Scheme(alpha=0, per_vote_ada=10, max_award_share=0.3, redistribute_cap=True)


TWO_POTS = dict(alpha=1.0, pledge_leverage=1.0, power_share=0.5)


@pytest.mark.parametrize(
    "rule",
    [
        dict(max_award_share=0.1, redistribute_cap=True),
        dict(max_award_share=0.3, redistribute_cap=True, k_exclude=3, n_pay=6, activity_gate=0.5),
        dict(max_award_share=0.08, redistribute_cap=True, skip_share=0.5, delegator_share=0.4),
        dict(max_award_share=0.12, redistribute_cap=True, k_exclude=4, n_pay=8, roll_down=True),
        dict(max_award_share=0.1, redistribute_cap=True, **TWO_POTS, equal_share=0.2),
        dict(max_award_share=0.1, redistribute_cap=True, pledge_leverage=2, pledge_rate=0.05),
        dict(max_award_share=0.1, redistribute_cap=True, min_pledge_ada=5e5, rationale_bonus=1),
        dict(k_exclude=3, activity_gate=0.5, **TWO_POTS),
        dict(pledge_pot_rate=0.05, **TWO_POTS),
        dict(pledge_pot_rate=0.05, equal_share=0.4, pledge_leverage=2, k_exclude=3, n_pay=6),
        dict(pledge_pot_rate=0.05, max_award_share=0.1, redistribute_cap=True, **TWO_POTS),
        dict(base_per_vote_ada=50),
        dict(base_per_vote_ada=5e3, base_n_pay=6, base_max_share=0.25, k_exclude=4, **TWO_POTS),
        dict(base_per_vote_ada=50, base_n_pay=6, activity_gate=0.5, delegator_share=0.5),
        dict(base_per_vote_ada=500, base_n_pay=9, pledge_pot_rate=0.05, k_exclude=2, **TWO_POTS),
        dict(base_per_vote_ada=500, max_award_share=0.1, redistribute_cap=True, min_pledge_ada=5e5),
    ],
)
def test_a_dreps_own_vote_and_pledge_are_worth_what_the_rule_then_pays_it(rule):
    rng = np.random.default_rng(7)
    n, pot = 24, 1e5
    r = m.Round(
        power=rng.lognormal(15, 1.5, n),
        activity=rng.choice([0.0, 0.3, 0.8, 1.0], n),
        rationale=rng.random(n),
        delegators=rng.integers(1, 99, n).astype(float),
        pledge=rng.lognormal(13, 1.5, n),
        actions=2.0,
    )
    s, extra = m.Scheme(budget_ada=1, **rule), rng.lognormal(13, 1, n)
    now = m.allocate(s, r, pot)[0]
    vote, pledge = np.zeros(n), np.zeros(n)
    for i in range(n):
        alone = np.arange(n) == i
        voting = m.replace(r, activity=np.where(alone, 1.0, r.activity))
        vote[i] = m.allocate(s, voting, pot)[0][i] / r.actions
        pledged = m.replace(r, pledge=r.pledge + alone * extra)
        pledge[i] = (m.allocate(s, pledged, pot)[0] - now)[i]
    assert m.vote_value(s, r, pot) == pytest.approx(vote, abs=1e-6)
    assert m.pledge_gain(s, r, pot, extra) == pytest.approx(pledge, abs=1e-6)


def test_the_pledge_pot_alone_can_grow_with_pledge():
    r = make_round()
    s = m.Scheme(budget_ada=1, **TWO_POTS, pledge_pot_rate=0.1)
    backed = np.minimum(r.pledge, r.power) * r.activity
    by_power = 5e5 * r.power * r.activity / (r.power * r.activity).sum()
    # the power pot is paid in full, and each DRep earns the rate on its own pledge behind votes
    award, _ = m.allocate(s, r, 1e6)
    assert award == pytest.approx(by_power + 0.1 * backed / m.ROUNDS_PER_YEAR)
    # enough pledge fills the pledge pot, and the setting then changes nothing
    full = m.allocate(m.Scheme(budget_ada=1, **TWO_POTS), r, 100.0)[0]
    assert m.allocate(s, r, 100.0)[0] == pytest.approx(full)
    # the pledge pot pays nothing where nobody has any
    none = m.replace(r, pledge=np.zeros(5))
    assert m.allocate(s, none, 1e6)[0] == pytest.approx(by_power)


def test_base_pay_comes_first_and_the_rest_of_the_rule_splits_what_is_left():
    r = make_round()  # largest first; DRep 1 votes half the time, DRep 3 never
    r.actions = 2.0
    rule = dict(budget_ada=1, alpha=1.0, k_exclude=1)
    s = m.Scheme(**rule, base_per_vote_ada=5.0, base_n_pay=2)
    base = np.array([10.0, 5.0, 0, 0, 0])  # the two largest that qualify, the skipped one too
    left = m.allocate(m.Scheme(**rule), r, 85.0)[0]
    assert m.allocate(s, r, 100.0)[0] == pytest.approx(base + left)
    # never more than its share of the pot: then every base payment is scaled down
    tight = m.allocate(m.replace(s, base_max_share=0.06), r, 100.0)[0]
    assert tight == pytest.approx(base * 6 / 15 + m.allocate(m.Scheme(**rule), r, 94.0)[0])
    # delegators share only what is left
    shared = m.replace(s, delegator_share=0.5, delegator_mode="flat")
    award, yields = m.allocate(shared, r, 100.0)
    assert award == pytest.approx(base + left / 2)
    assert (yields * r.power).sum() == pytest.approx(42.5)


@pytest.mark.parametrize(
    "rule, message",
    [
        (dict(pledge_pot_rate=0.1), "soft cap"),
        (dict(pledge_pot_rate=0.1, pledge_leverage=1), "beside pledge"),
        (dict(pledge_pot_rate=0.1, pledge_leverage=1, equal_share=1), "beside pledge"),
        (dict(pledge_pot_rate=0.1, pledge_rate=0.1, **TWO_POTS), "pledge_rate 0"),
        (dict(base_per_vote_ada=10, rationale_bonus=1), "rationale_bonus"),
        (dict(base_per_vote_ada=10, per_vote_ada=5, alpha=0), "per_vote_ada 0"),
        (dict(base_per_vote_ada=10, base_max_share=0), "base_max_share"),
        (dict(fee_tops_up=True), "proposer fee"),
        (dict(lock_above_ada=-1), "non-negative"),
    ],
)
def test_the_newer_blocks_refuse_rules_they_mean_nothing_in(rule, message):
    with pytest.raises(ValueError, match=message):
        m.Scheme(**rule)


def test_locked_pay_changes_who_is_paid_in_locked_ada_and_not_how_much():
    power = np.array([10.0, 50.0, 51.0])
    assert m.locked(m.Scheme(lock_above_ada=50), power).tolist() == [False, False, True]
    assert not m.locked(m.Scheme(), power).any()
    plain, lock = rule("top_m_equal", 1e6), rule("locked_pay", 1e6)
    assert m.replace(lock, name=plain.name, lock_above_ada=0.0) == plain
    r = make_round()
    for a, b in zip(m.allocate(plain, r, 100.0), m.allocate(lock, r, 100.0)):
        assert a.tolist() == b.tolist()
    needs = lock.feasibility()
    assert needs["pilot_testable"] and "time-locked" in needs["notes"][0]


def test_top_weight_pays_the_largest_a_fraction_instead_of_nothing():
    r = make_round()
    award, _ = m.allocate(m.Scheme(budget_ada=1, alpha=0, k_exclude=1, top_weight=0.5), r, 35)
    assert award == pytest.approx(np.array([5, 5, 10, 0, 10]) * 35 / 30)


def test_roll_down_passes_a_slot_down_when_a_drep_above_may_not_vote():
    r = make_round()  # by power: 0 (votes always), 1 (half), 2, 3 (never), 4
    hard = m.weights(m.Scheme(budget_ada=1, alpha=0, n_pay=2), r)
    rolled = m.weights(m.Scheme(budget_ada=1, alpha=0, n_pay=2, roll_down=True), r)
    assert hard == pytest.approx([1, 0.5, 0, 0, 0])
    assert rolled == pytest.approx([1, 0.5, 0.5, 0, 0])  # 1.5 voters expected above rank 3
    with pytest.raises(ValueError):
        m.Scheme(budget_ada=1, roll_down=True)


def test_equal_share_blends_equal_and_power_parts():
    r = make_round()
    award, _ = m.allocate(m.Scheme(budget_ada=1, alpha=1, equal_share=0.5), r, 100)
    votes = r.activity
    weights = r.power * r.activity
    want = 50 * votes / votes.sum() + 50 * weights / weights.sum()
    assert award == pytest.approx(want)


def test_power_share_keeps_the_ada_cap_and_only_the_pledge_pot_rewards_more_pledge():
    r = make_round()
    r.pledge[1] = 0  # still earns from voting power
    pledge = m.Scheme(pledge_leverage=1, cap_ada=30e6)
    s = m.replace(pledge, equal_share=0.2, power_share=0.3)
    votes = r.activity
    power = np.minimum(r.power, 30e6) * votes
    backed = r.pledge * votes
    want = 20 * votes / votes.sum() + 30 * power / power.sum() + 50 * backed / backed.sum()
    assert m.allocate(s, r, 100)[0] == pytest.approx(want)
    assert m.weights(s, r) == pytest.approx(backed)
    extra = np.full(len(votes), 1e6)
    gain = m.pledge_gain(pledge, r, 100, extra)
    assert (gain[:3] > 0).all()
    assert m.pledge_gain(s, r, 100, extra) == pytest.approx(0.5 * gain)


@pytest.mark.parametrize(
    "change",
    [
        dict(pledge_leverage=0),
        dict(hard_cap=True),
        dict(alpha=0),
        dict(basis="delegators"),
        dict(power_share=-0.1),
        dict(power_share=1),
        dict(equal_share=0.6),
        dict(equal_share=0.5),
        dict(equal_share=0.5 - 5e-10),
        dict(delegator_share=1, delegator_mode="flat"),
        dict(delegator_share=1 - 5e-10, delegator_mode="per_drep"),
    ],
)
def test_power_share_needs_distinct_power_and_pledge_pots(change):
    with pytest.raises(ValueError, match="power_share"):
        m.Scheme(**(dict(pledge_leverage=1, power_share=0.5) | change))


def test_delegator_basis_weighs_by_delegator_count():
    r = make_round()
    award, _ = m.allocate(m.Scheme(budget_ada=1, alpha=1, basis="delegators"), r, 100)
    weights = r.delegators * r.activity
    assert award == pytest.approx(100 * weights / weights.sum())
    assert "invites fake ones" in " ".join(rule("delegator_count_sqrt", 1).feasibility()["notes"])


def test_pledge_gain_counts_only_while_pledge_limits_the_reward():
    r = make_round()
    scheme = m.Scheme(budget_ada=1, pledge_leverage=1)
    gain = m.pledge_gain(scheme, r, 1000.0, np.full(len(r.power), 1e5))
    limited = r.pledge < r.power
    assert (gain[limited & (r.activity > 0)] > 0).all() and (gain[~limited] <= 0).all()
    equal = m.Scheme(budget_ada=1, alpha=0.0, pledge_leverage=1)
    assert not m.pledge_gain(equal, r, 1000.0, 1e5).any()


def test_delegators_of_the_largest_are_not_paid_but_their_dreps_are():
    r = make_round()
    plain = m.scheme(budget_ada=1, alpha=1.0, delegator_share=0.5)
    skip = m.scheme(budget_ada=1, alpha=1.0, delegator_share=0.5, delegator_k_exclude=1)
    award, yields = m.allocate(skip, r, 100.0)
    assert award[0] > 0 and yields[0] == 0  # the largest DRep is paid, its delegators are not
    assert np.allclose(award, m.allocate(plain, r, 100.0)[0])
    assert (yields * r.power).sum() == pytest.approx(50.0)  # their part goes to the others
    assert yields[2] > m.allocate(plain, r, 100.0)[1][2]
    flat = m.scheme(
        budget_ada=1, alpha=1.0, delegator_share=0.5, delegator_mode="flat", delegator_k_exclude=1
    )
    assert m.allocate(flat, r, 100.0)[1][0] == 0


def test_delegators_are_paid_through_at_least_as_many_dreps_as_are_left_out():
    r = make_round()  # largest first: 0, 1, 2, 3, 4; DRep 3 never votes, so is never paid

    def via(k):
        s = m.scheme(budget_ada=1, alpha=1.0, delegator_share=0.5, delegator_k_exclude=k)
        return set(np.flatnonzero(m.allocate(s, r, 100.0)[1]))

    assert via(2) == {2, 4}  # two left out, two paid below them
    # three left out, one paid below: the two smallest paid among them count again
    assert via(3) == {1, 2, 4}
    assert via(5) == {0, 1, 2, 4}  # only four are paid at all


def test_a_minimum_pledge_keeps_drep_and_delegators_unpaid():
    r = make_round()
    scheme = m.scheme(budget_ada=1, alpha=1.0, delegator_share=0.5, min_pledge_ada=500_000)
    award, yields = m.allocate(scheme, r, 100.0)
    assert award[1] == 0 and yields[1] == 0  # 100k pledge: below the floor
    assert award[0] > 0 and yields[0] > 0
    assert "Pledge is not a ledger concept" in " ".join(scheme.feasibility()["notes"])


def test_a_pot_that_grows_with_pledge_pays_a_yearly_rate_on_it_up_to_the_budget():
    r = make_round()
    rate = 0.1
    s = m.Scheme(budget_ada=1, alpha=1.0, pledge_leverage=1.0, pledge_rate=rate)
    # pledge behind paid votes: pledge (at most power) times vote rate; DRep 3 did not vote
    behind = (np.minimum(r.pledge, r.power) * r.activity).sum()
    per_round = rate * behind / m.ROUNDS_PER_YEAR
    award, _ = m.allocate(s, r, 1e9)
    assert award.sum() == pytest.approx(per_round)  # the rest of the budget is not spent
    # paid by pledge (L = 1), each voting DRep earns the rate on its own pledge behind votes
    own = np.minimum(r.pledge, r.power) * r.activity
    assert award == pytest.approx(rate * own / m.ROUNDS_PER_YEAR)
    # a small budget is the ceiling: then it is a contest for the whole of it again
    award, _ = m.allocate(s, r, 1.0)
    assert award.sum() == pytest.approx(1.0)
    assert m.spendable(m.Scheme(budget_ada=1), 5.0, behind) == 5.0  # off: the whole pot
    # adding pledge enlarges the pot as well as the share: it earns the rate on what is added
    extra = np.zeros(len(r.power))
    extra[2] = 1e6
    gain = m.pledge_gain(s, r, 1e9, extra)
    assert gain[2] == pytest.approx(rate * 1e6 * r.activity[2] / m.ROUNDS_PER_YEAR)
    # a vote is worth more when it also brings the DRep's pledge behind paid votes
    value = m.vote_value(s, r, 1e9)
    full = m.allocate(s, m.replace(r, activity=np.where(np.arange(5) == 1, 1.0, r.activity)), 1e9)
    assert value[1] * r.actions == pytest.approx(full[0][1])
    with pytest.raises(ValueError):
        m.Scheme(pledge_rate=-0.1)


def test_a_delegator_yield_cap_holds_every_yield_to_a_multiple_of_the_flat_one():
    r = make_round()
    by_power = dict(budget_ada=1, alpha=1.0, delegator_share=0.6, delegator_mode="per_drep")
    pledged = dict(by_power, pledge_leverage=1.0)
    pot = 1e6
    flat = m.allocate(m.Scheme(**{**by_power, "delegator_mode": "flat"}), r, pot)[1]
    for k in (1.0, 1.5, 3.0):
        award, capped = m.allocate(m.Scheme(**pledged, delegator_yield_cap=k), r, pot)
        _, free = m.allocate(m.Scheme(**pledged), r, pot)
        assert (capped <= k * flat * (1 + 1e-9)).all()  # no one above the line
        assert (capped * r.power).sum() == pytest.approx((free * r.power).sum())  # all paid
        assert award == pytest.approx(m.allocate(m.Scheme(**pledged), r, pot)[0])  # DReps alike
    # at 1 it is the flat yield; far above every yield it changes nothing
    assert m.allocate(m.Scheme(**pledged, delegator_yield_cap=1.0), r, pot)[1] == pytest.approx(
        flat
    )
    loose = m.allocate(m.Scheme(**pledged, delegator_yield_cap=1e6), r, pot)[1]
    assert loose == pytest.approx(m.allocate(m.Scheme(**pledged), r, pot)[1])
    with pytest.raises(ValueError):
        m.Scheme(delegator_yield_cap=0.5)


def test_a_design_never_pays_fewer_dreps_than_it_skips_where_that_many_qualify():
    r = make_round()  # largest first: 0, 1, 2, 3, 4; DRep 3 never votes, so never qualifies

    def paid(**kw):
        return set(np.flatnonzero(m.allocate(m.Scheme(budget_ada=1, alpha=1.0, **kw), r, 1e6)[0]))

    assert paid(k_exclude=2) == {2, 4}  # two skipped, two qualify below the line
    # three skipped, one qualifies below: the two smallest that qualify among them come back
    assert paid(k_exclude=3) == {1, 2, 4}
    assert paid(k_exclude=4) == {0, 1, 2, 4}  # only four qualify at all
    assert paid(k_exclude=1, min_paid=4) == {0, 1, 2, 4}  # min_paid raises the floor
    assert paid(k_exclude=3, min_paid=2) == paid(k_exclude=3)  # below the number skipped: no change
    assert paid(k_exclude=3, n_pay=1) == {1, 2, 4}  # "pay at most N" gives way to it
    # paying the largest a part of their share leaves nobody out: no floor
    weighted = m.allocate(m.Scheme(budget_ada=1, alpha=1.0, k_exclude=3, top_weight=0.25), r, 1e6)[
        0
    ]
    assert (
        weighted[0] > 0
        and weighted[0] < m.allocate(m.Scheme(budget_ada=1, alpha=1.0), r, 1e6)[0][0]
    )
    with pytest.raises(ValueError):
        m.Scheme(min_paid=-1)


def test_skipping_by_share_skips_the_largest_that_together_hold_at_most_that_share():
    r = make_round()  # 100, 50, 20, 10, 0.5 (M ADA): the largest hold 55%, 83%, 94%, 99.7%
    order = np.argsort(-r.power, kind="stable")
    for share, k in [(0.5, 0), (0.6, 1), (0.84, 2), (0.95, 3), (0.99, 3), (0.998, 4)]:
        s = m.Scheme(budget_ada=1, alpha=1.0, skip_share=share)
        assert m.skipped(s, r, order) == k
        by_number = m.Scheme(budget_ada=1, alpha=1.0, k_exclude=k)
        assert m.allocate(s, r, 1e6)[0] == pytest.approx(m.allocate(by_number, r, 1e6)[0])
    # as many paid as skipped that round, as with a number: three skipped, three paid
    by_share = m.Scheme(budget_ada=1, alpha=1.0, skip_share=0.99)
    assert (m.allocate(by_share, r, 1e6)[0] > 0).sum() == 3
    with pytest.raises(ValueError):
        m.Scheme(skip_share=0.5, k_exclude=2)
    with pytest.raises(ValueError):
        m.Scheme(skip_share=1.0)


def test_only_designs_whose_runs_changed_lose_their_kept_runs():
    version = m.rules_version
    capped = dict(max_award_share=0.05, redistribute_cap=True)
    assert version(m.Scheme()) == version(m.Scheme(budget_ada=1e6)) == 6
    assert version(m.Scheme(budget_ada=1e6, **capped)) == 7
    assert version(m.Scheme(fee_ada=1e3)) == version(m.Scheme(budget_ada=1e6, fee_ada=1e3)) == 8
    assert version(m.Scheme(fee_ada=1e3, **capped)) == 8
