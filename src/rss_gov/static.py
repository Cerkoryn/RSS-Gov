"""What a formula does to today's real DReps, before anyone changes behaviour.

No simulation and no assumptions about responses: the scheme is applied to the observed
snapshot. This is where payability, capture by the largest DReps and the reward for
splitting one identity into many show up. These numbers are exact properties of a rule.
"""

from dataclasses import replace

import numpy as np
import pandas as pd

from rss_gov import mechanisms, model

NEWCOMER_SPLITS = (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000)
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
    """An outsider splits its own ADA (`capital`) over fake DReps that vote on everything.

    Each fake DRep pays its deposit, attaches a rationale to every vote, holds its power
    in minimum-size accounts, and counts it as pledge. Returns the best share of
    the pay, the number of identities that achieves it, and the share with one identity.
    """
    best, best_m, single = 0.0, 1, 0.0
    for m in NEWCOMER_SPLITS:
        each = capital / m - deposit
        floor = (scheme.min_power_ada, scheme.min_delegators * delegator_min, scheme.min_pledge_ada)
        if each < max(*floor, 1.0):
            break
        plus = _with(rnd, None, each, 1.0, 1.0, np.floor(each / delegator_min), each, m)
        share = _take(scheme, plus, pot, slice(len(rnd.power), None))
        if m == 1:
            single = share
        if share > best + 1e-12:  # in a tie (up to rounding), the fewest identities
            best, best_m = share, m
    return best, best_m, single


def incumbent_split(scheme, rnd, pot):
    """The most any existing DRep gains by splitting into equal parts, as a share of the pay.

    Its delegators and pledge are assumed to follow in equal parts. That takes
    cooperation a real DRep may not get, so this is an upper bound on the temptation.
    Returns (extra share, power rank of the DRep, number of parts).
    """
    order = np.argsort(-rnd.power, kind="stable")
    best = (0.0, None, 1)
    for rank in INCUMBENT_RANKS:
        if rank >= len(order):
            break
        i = order[rank]
        whole = _take(scheme, rnd, pot, [i])
        for m in INCUMBENT_SPLITS:
            parts = _with(
                rnd, i, rnd.power[i] / m, rnd.activity[i], rnd.rationale[i],
                rnd.delegators[i] / m, rnd.pledge[i] / m, m,
            )  # fmt: skip
            extra = _take(scheme, parts, pot, slice(len(rnd.power) - 1, None)) - whole
            if extra > best[0]:
                best = (extra, rank + 1, m)
    return best


def _constants(study):
    return dict(
        deposit=float(study.data.params.get("drep_deposit", 500_000_000)) / 1e6,
        outsiders=[float(x) for x in study.config["sybil"]["outsider_ada"]],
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
        top10=np.argsort(-rnd.power)[:10].tolist(),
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
    deposit, epochs = c["deposit"], c["epochs"]
    on_drep = w.acct_target >= 0
    unit = w.acct_ada[on_drep] / np.maximum(w.acct_count[on_drep], 1)
    top10 = np.argsort(-today.power)[:10]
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
            pot = scheme.income(epochs, rnd.actions)
            award, yields = mechanisms.allocate(scheme, rnd, pot)
            paid = award[award > 0]
            # the outsider, of those tried, that gains most by splitting (in a tie the smallest)
            size, best, identities, single = None, 0.0, 1, 0.0
            for capital in c["outsiders"]:
                tried = newcomer_split(scheme, rnd, pot, capital, deposit, c["delegator_min"])
                if size is None or tried[0] - tried[2] > best - single + 1e-12:
                    size, (best, identities, single) = capital, tried
            extra, rank, parts = incumbent_split(scheme, rnd, pot)
            paid_to = yields[w.acct_target[on_drep]] * unit > 0
            row.update(
                paid_dreps=int(len(paid)),
                max_award=float(paid.max()) if len(paid) else 0.0,
                top10_award_share=float(award[top10].sum() / max(award.sum(), 1e-9)),
                newcomer_ada=size,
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
