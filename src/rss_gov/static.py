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


def _receipts(scheme, rnd, pot, rows):
    """Group and operator cash, and the common total used for their shares.

    Only traced pledge is treated as the operator's own delegation. Other delegators'
    payouts belong to the group, not to the operator.
    """
    award, yields = mechanisms.allocate(scheme, rnd, pot)
    group = award + yields * rnd.power
    operator = award + yields * np.minimum(rnd.pledge, rnd.power)
    return np.array([group[rows].sum(), operator[rows].sum()]), max(group.sum(), 1e-9)


def _diagnostic_defaults():
    fields = ("incumbent", "operator", "self_move", "self_shed", "split75")
    out = {f"{k}_extra": 0.0 for k in fields}
    for k in fields:
        out[f"{k}_rank"], out[f"{k}_parts"] = None, 1
    out.update(
        incumbent_cash_gain_ada=0.0,
        operator_cash_gain_ada=0.0,
        self_move_cash_gain_ada=0.0,
        self_shed_cash_gain_ada=0.0,
        self_move_base_share=0.0,
        self_move_split_share=0.0,
    )

    return out


def incumbent_diagnostics(scheme, rnd, pot, deposit=500.0):
    """Largest extra shares found, with every incumbent tried at equal full activity.

    The primary group test uses 2, 5, 10 and 20 equal parts. The separate 75-part,
    traced-self move and delegation-shedding cases are sensitivities, not penalties.
    Cash gains compare receipts before taking a share: for an underspending rule,
    the whole and split allocations need not spend the same amount.
    """
    out = _diagnostic_defaults()

    def cash_gain(delta):
        return float(delta) if delta > max(pot, 1.0) * 1e-12 else 0.0

    def record(key, extra, rank, m):
        if extra > out[f"{key}_extra"] + 1e-12:
            out[f"{key}_extra"] = float(extra)
            out[f"{key}_rank"], out[f"{key}_parts"] = rank + 1, m
            return True
        return False

    for rank, i in enumerate(np.argsort(-rnd.power, kind="stable")):
        power, own, accts = rnd.power[i], rnd.pledge[i], rnd.delegators[i]

        def parts(m):
            return _with(rnd, i, power / m, 1.0, 1.0, accts / m, own / m, m)

        whole = parts(1)
        base, total = _receipts(scheme, whole, pot, slice(-1, None))
        for m in (*INCUMBENT_SPLITS, 75):
            cash, spend = _receipts(scheme, parts(m), pot, slice(-m, None))
            delta = cash / spend - base / total
            if m == 75:
                record("split75", delta[0], rank, m)
                continue
            for j, key in enumerate(("incumbent", "operator")):
                record(key, delta[j], rank, m)
                out[f"{key}_cash_gain_ada"] = max(
                    out[f"{key}_cash_gain_ada"], cash_gain(cash[j] - base[j])
                )
        # With outside delegators staying put, only the traced own ADA moves. Account
        # counts are not inferred, so this test is unavailable to rules reading them.
        if (
            own > deposit
            and power > own
            and not scheme.min_delegators
            and scheme.basis != "delegators"
        ):
            both = _with(whole, None, own - deposit, 1.0, 1.0, 1.0, own - deposit, 1)
            both.power[-2], both.pledge[-2] = power - own, 0.0
            cash, spend = _receipts(scheme, both, pot, slice(-2, None))
            if record("self_move", cash[1] / spend - base[1] / total, rank, 2):
                out["self_move_base_share"] = float(base[1] / total)
                out["self_move_split_share"] = float(cash[1] / spend)
            out["self_move_cash_gain_ada"] = max(
                out["self_move_cash_gain_ada"], cash_gain(cash[1] - base[1])
            )
            shed = _with(rnd, i, own, 1.0, 1.0, 1.0, own, 1)
            cash, spend = _receipts(scheme, shed, pot, slice(-1, None))
            record("self_shed", cash[1] / spend - base[1] / total, rank, 1)
            out["self_shed_cash_gain_ada"] = max(
                out["self_shed_cash_gain_ada"], cash_gain(cash[1] - base[1])
            )
    return out


def incumbent_split(scheme, rnd, pot):
    """Group extra share, one-based power rank and parts; every incumbent is tried.

    The actor votes on everything with a rationale on both sides. Delegators and traced
    pledge follow equally. This is group exposure under cooperation, not personal income.
    """
    out = incumbent_diagnostics(scheme, rnd, pot)
    return out["incumbent_extra"], out["incumbent_rank"], out["incumbent_parts"]


def _split_key(scheme):
    """Reuse across budgets only where allocations scale with the pot.

    Keep fee, fixed-vote and pledge-sized pots separate. Yield caps are kept separate
    conservatively as well. No snapshot-dependent cache survives an analyse call.
    """
    s = scheme
    sized = s.per_vote_ada or s.base_per_vote_ada or s.pledge_rate or s.pledge_pot_rate
    if s.fee_ada or sized or s.delegator_yield_cap:
        return replace(scheme, name="")
    return replace(scheme, name="", budget_ada=1e6)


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
    rows, split_cache = [], {}
    for scheme in schemes:
        feasibility = scheme.feasibility()
        power = mechanisms.voting_power(scheme, today.power, today.pledge)
        row = dict(
            **_diagnostic_defaults(),
            reference_spend_ada=0.0,
            annual_budget_ceiling_ada=0.0,
            annual_snapshot_cost_ada=0.0,
            **{
                f"{k}_cash_gain_share": None
                for k in ("incumbent", "operator", "self_move", "self_shed")
            },
            scheme=scheme.name,
            budget_ada=scheme.budget_ada,
            fee_ada=scheme.fee_ada,
            pilot_testable=feasibility["pilot_testable"],
            power_kept=float(power.sum() / today.power.sum()),
            paid_dreps=0,
            split_gain=0.0,
            newcomer_extra=0.0,
            fee_share=0.0,
            # governance actions a year that the fee is expected to put off
            forgone_actions=today.actions
            * model.EPOCHS_PER_YEAR
            * (1 - model.proposals_made(scheme, study.params)),
        )
        if scheme.paid:
            # A fee per action is counted at the average pace of closing actions in history,
            # less the proposals it puts off.
            rnd = replace(today, actions=today.actions * model.proposals_made(scheme, study.params))
            pot = scheme.income(c["epochs"], rnd.actions)
            award, yields = mechanisms.allocate(scheme, rnd, pot)
            paid = award[award > 0]
            key = _split_key(scheme)
            if key not in split_cache:
                key_pot = key.income(c["epochs"], rnd.actions)
                outsider = newcomer_split(
                    key, rnd, key_pot, c["outsider"], c["deposit"], c["delegator_min"]
                )
                diagnostics = incumbent_diagnostics(key, rnd, key_pot, c["deposit"])
                split_cache[key] = outsider, diagnostics, key_pot
            (best, identities, single), diagnostics, key_pot = split_cache[key]
            row.update(
                {
                    k: v * pot / key_pot if k.endswith("_cash_gain_ada") else v
                    for k, v in diagnostics.items()
                }
            )
            extra = row["incumbent_extra"]
            rank, parts = row["incumbent_rank"], row["incumbent_parts"]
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
                reference_spend_ada=float((award + yields * rnd.power).sum()),
                annual_budget_ceiling_ada=float(pot * model.EPOCHS_PER_YEAR),
                annual_snapshot_cost_ada=float(
                    (award + yields * rnd.power).sum() * model.EPOCHS_PER_YEAR
                ),
                paid_delegators=float(w.acct_count[on_drep][paid_to].sum()),
            )
        for key in ("incumbent", "operator", "self_move", "self_shed"):
            if row["reference_spend_ada"] > 0:
                row[f"{key}_cash_gain_share"] = (
                    row[f"{key}_cash_gain_ada"] / row["reference_spend_ada"]
                )
        row["notes"] = " ".join(feasibility["notes"])
        rows.append(row)
    return pd.DataFrame(rows)
