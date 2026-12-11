"""What a formula does to today's real DReps, before anyone changes behaviour.

No simulation and no assumptions about responses: the scheme is applied to the observed
snapshot. This is where payability, capture by the largest DReps and the reward for
splitting one identity into many show up. These numbers are exact properties of a rule.
"""

from dataclasses import replace

import numpy as np
import pandas as pd

from rss_gov import mechanisms, model

NEWCOMER_SPLITS = (2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000)
INCUMBENT_SPLITS = (2, 5, 10, 20)
INCUMBENT_RANKS = tuple(range(20)) + (49, 99, 199)  # which existing DReps try splitting


def snapshot(study):
    """Today's reward round."""
    w, p = study.world, study.params
    on_drep = w.acct_target >= 0
    n = len(w.p)
    power = np.bincount(w.acct_target[on_drep], weights=w.acct_ada[on_drep], minlength=n)
    counted = w.acct_count * (w.acct_ada >= p.delegator_min_ada * w.acct_count)
    activity, rationale = model._activity(w.window, np.zeros(n), np.zeros(n))
    return mechanisms.Round(
        power=power,
        activity=activity,
        rationale=rationale,
        delegators=np.bincount(w.acct_target[on_drep], weights=counted[on_drep], minlength=n),
        pledge=w.pledge,
        actions=w.action_rate,
    )


def _take(scheme, rnd, pot, rows):
    """Share of what is paid (not of the budget, which some rules leave part of) that goes to
    these DReps and their delegators."""
    award, yields = mechanisms.allocate(scheme, rnd, pot)
    received = award + yields * rnd.power
    return float(received[rows].sum() / max(received.sum(), 1e-9))


def _with(rnd, drop, power, activity, rationale, delegators, pledge, copies):
    """The round with DRep `drop` removed (or nobody) and `copies` identical DReps added."""

    def join(values, new):
        values = values if drop is None else np.delete(values, drop)
        return np.concatenate([values, np.full(copies, new)])

    return mechanisms.Round(
        power=join(rnd.power, power),
        activity=join(rnd.activity, activity),
        rationale=join(rnd.rationale, rationale),
        delegators=join(rnd.delegators, delegators),
        pledge=join(rnd.pledge, pledge),
        actions=rnd.actions,
    )


def newcomer_split(scheme, rnd, pot, capital, deposit, delegator_min):
    """What an outsider with `capital` ADA of its own could take, as one DRep or as several.

    One DRep may hold part of the ADA back: where a rule pays the largest DReps less, the
    best size is right below one of them. Tried: all of it, and as much as each existing DRep
    holds (in a tie the newcomer ranks below). Several share all of it equally. Each DRep pays
    its deposit, votes on everything with a rationale, holds its power in minimum-size
    accounts, and counts it as pledge. Returns the best share of the pay, the number of DReps
    that achieves it, and the best share with one.
    """
    floor = max(
        scheme.min_power_ada, scheme.min_delegators * delegator_min, scheme.min_pledge_ada, 1.0
    )

    def take(each, m):
        plus = _with(rnd, None, each, 1.0, 1.0, np.floor(each / delegator_min), each, m)
        return _take(scheme, plus, pot, slice(len(rnd.power), None))

    most = capital - deposit
    sizes = np.unique(np.append(rnd.power[rnd.power < most], most))
    single = max((take(x, 1) for x in sizes[sizes >= floor]), default=0.0)
    best, best_m = single, 1
    for m in NEWCOMER_SPLITS:
        each = capital / m - deposit
        if each < floor:
            break
        share = take(each, m)
        if share > best + 1e-12:  # in a tie (up to rounding), the fewest DReps
            best, best_m = share, m
    return best, best_m, single


def incumbent_split(scheme, rnd, pot):
    """The most any existing DRep gains by splitting into equal parts, as a share of the pay.

    It votes on everything with a rationale, whole or split, like the outsider: otherwise a
    DRep that happens to be below the minimum vote rate today would seem unable to gain. Its
    delegators and pledge are assumed to follow in equal parts. That takes
    cooperation a real DRep may not get, so for rules that do not read pledge this is an upper
    bound. Rules that do count only traced pledge, so for them it may be too low.
    Returns (extra share, power rank of the DRep, number of parts).
    """
    order = np.argsort(-rnd.power, kind="stable")
    best = (0.0, None, 1)

    def take(i, m):
        power, delegators, pledge = rnd.power[i] / m, rnd.delegators[i] / m, rnd.pledge[i] / m
        parts = _with(rnd, i, power, 1.0, 1.0, delegators, pledge, m)
        return _take(scheme, parts, pot, slice(len(rnd.power) - 1, None))

    for rank in INCUMBENT_RANKS:
        if rank >= len(order):
            break
        whole = take(order[rank], 1)
        for m in INCUMBENT_SPLITS:
            extra = take(order[rank], m) - whole
            if extra > best[0]:
                best = (extra, rank + 1, m)
    return best


def largest_account(world):
    """The most ADA one delegating account holds: the outsider of the splitting test. Two
    accounts may have one owner, but the chain does not show it."""
    return float((world.acct_ada / np.maximum(world.acct_count, 1)).max())


def _constants(study):
    return dict(
        deposit=float(study.data.params.get("drep_deposit", 500_000_000)) / 1e6,
        outsider=largest_account(study.world),
        delegator_min=float(study.params.delegator_min_ada),
        epochs=int(study.epochs),
        fee_halving=float(study.params.fee_halving_ada),
    )


def export(study):
    """Today's round as plain lists, for the same checks in the browser (web/checks.js).

    Returns (round, accounts). Values keep full precision so the browser gets the same
    answers; tests/test_checks.py holds the two implementations together. The accounts
    are only needed for delegator payouts: per DRep, its accounts' ADA per account in
    ascending order, with the account count as an index into a short list of values.
    """
    rnd = snapshot(study)
    w = study.world
    on_drep = w.acct_target >= 0
    target, count = w.acct_target[on_drep], w.acct_count[on_drep]
    unit = w.acct_ada[on_drep] / np.maximum(count, 1)
    order = np.lexsort((unit, target))
    palette, which = np.unique(count, return_inverse=True)
    today = dict(
        {k: getattr(rnd, k).tolist() for k in ("power", "activity", "rationale", "delegators")},
        pledge=rnd.pledge.tolist(),
        actions=rnd.actions,
        **_constants(study),
    )
    accounts = dict(
        per_drep=np.bincount(target, minlength=len(rnd.power)).tolist(),
        unit=unit[order].tolist(),
        palette=palette.tolist(),
        count=which[order].tolist(),
    )
    return today, accounts


def analyse(study, schemes):
    """One row per scheme: who would be paid today, how much, and what splitting earns."""
    today = snapshot(study)
    w = study.world
    c = _constants(study)
    on_drep = w.acct_target >= 0
    unit = w.acct_ada[on_drep] / np.maximum(w.acct_count[on_drep], 1)
    rows = []
    for scheme in schemes:
        feasibility = scheme.feasibility()
        power = mechanisms.voting_power(scheme, today.power, today.pledge)
        row = dict(
            scheme=scheme.name,
            budget_ada=scheme.budget_ada,
            fee_ada=scheme.fee_ada,
            pilot_testable=feasibility["pilot_testable"],
            power_kept=float(power.sum() / today.power.sum()),
            paid_dreps=0,
            split_gain=0.0,
            newcomer_extra=0.0,
            incumbent_extra=0.0,
            fee_share=0.0,
        )
        if scheme.paid:
            # A fee per action is counted at the average pace of closing actions in history,
            # less the proposals it puts off.
            rnd = replace(today, actions=today.actions * model.proposals_made(scheme, study.params))
            pot = scheme.income(c["epochs"], rnd.actions)
            award, yields = mechanisms.allocate(scheme, rnd, pot)
            paid = award[award > 0]
            best, identities, single = newcomer_split(
                scheme, rnd, pot, c["outsider"], c["deposit"], c["delegator_min"]
            )
            extra, rank, parts = incumbent_split(scheme, rnd, pot)
            paid_to = yields[w.acct_target[on_drep]] * unit > 0
            row.update(
                paid_dreps=int(len(paid)),
                max_award=float(paid.max()) if len(paid) else 0.0,
                top10_award_share=float(np.sort(award)[-10:].sum() / max(award.sum(), 1e-9)),
                newcomer_capture=best,
                newcomer_identities=identities,
                newcomer_extra=best - single,
                incumbent_extra=extra,
                incumbent_rank=rank,
                incumbent_parts=parts,
                split_gain=max(best - single, extra),
                fee_share=float(scheme.fee_ada * rnd.actions / pot),
                paid_delegators=float(w.acct_count[on_drep][paid_to].sum()),
            )
        row["notes"] = " ".join(feasibility["notes"])
        rows.append(row)
    return pd.DataFrame(rows)
