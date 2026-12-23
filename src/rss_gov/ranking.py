"""Net benefit: one score per design, in ADA a year, to rank designs by.

What an improvement is worth is a judgement, kept in `config.yaml` under `ranking`: ADA a
year for a unit of participation, decentralisation and pledge backing. Each ADA the Treasury
pays in a run counts once. Proposer fees have zero direct Treasury cost, but every governance
action they are expected to put off costs `forgone_action_ada`. The penalty for splitting
applies to total payouts including delivery, regardless of who pays. Paying nothing scores 0. A negative score favours unpaid governance at those values.

Designs are ranked over the programme, a year: pledge, delegation and registrations take
time to move, and a programme worth trying is one worth keeping. The score is the net
benefit with the central reactions, not an average over reactions: an average is mostly
what the strongest reactions give. With the weakest reactions, the paired interval of net
benefit plus a stated share of Treasury cost (`floor`) gives three
warning states: below the loss line, overlapping it, or above it. The warning does
not move a design in the order. The strongest reactions show the upside. Beside
the score stands the net benefit over the first six months of the same runs
(`short_epochs`, `short`), what an interim review would see.

A design that locks pay is scored where its lock leaks a little (`lock_score`, `official`).
What it would score if the lock held, or failed, is reported apart (`lock_inputs`).

Every design is simulated on the same seeds (experiment.py), so intervals are paired. The
site recomputes all of this in the browser when a visitor changes a value (web/ranking.js);
tests/test_ranking.py keeps the two equal.
"""

import numpy as np
import pandas as pd

from rss_gov import experiment
from rss_gov.experiment import BASELINE, SHORT
from rss_gov.metrics import mean_ci

GAINS = ("participation", "tau67", "backing")
COLUMNS = (*GAINS, "treasury_cost_ada", "annual_cost_ada")
SHAKE = 0.5  # the robustness check moves every value by up to this share, either way
OUTREACH_SCENARIOS = ("central", "central_no_reach")


def rule(config, scenarios):
    """Where the score and the floor are read: indices into `scenarios`, and the floor's share."""
    r = config["ranking"]
    return dict(
        score=scenarios.index(r["score"]),
        floor=scenarios.index(r["floor"]["scenario"]),
        share=float(r["floor"]["cost_share"]),
    )


def values(config):
    """ADA a year one unit of each gain is worth, in the axis's own units; and the Sybil loss."""
    rows = config["ranking"]["value"]
    return [rows[a]["ada"] / rows[a]["per"] for a in GAINS], float(config["ranking"]["sybil_loss"])


def _facts(study):
    """By design, from the exact facts (`static.csv`): the extra share that splitting gains, and
    what the governance actions its fee is expected to put off are worth, ADA a year."""
    facts = pd.read_csv(study.results / experiment.STATIC).set_index("scheme")
    return facts.split_gain, facts.forgone_actions * study.config["ranking"]["forgone_action_ada"]


def official(study, frame):
    """`frame` (the runs, or their summary) as the score reads it: for a design that locks pay,
    the runs in which the lock leaks (`ranking.lock_score`) take the place of those in which it
    holds. Only the score's own reactions were run with a leak."""
    r = study.config["ranking"]
    leaks = frame[frame.scenario == r["lock_score"]]
    holds = (frame.scenario == r["score"]) & frame.scheme.isin(leaks.scheme)
    rest = frame[~holds & (frame.scenario != r["lock_score"])]
    return pd.concat([rest, leaks.assign(scenario=r["score"])], ignore_index=True)


def inputs(runs, scenarios, split, forgone=None):
    """Per design: mean paired differences from unpaid (scenario x COLUMNS), the covariance
    of those means over seeds in each scenario, its split gain (`split`, by design) and what
    the governance actions it puts off are worth, ADA a year (`forgone`, by design; else 0)."""
    cols = list(COLUMNS)
    runs = runs[runs.scenario.isin(scenarios)]
    if BASELINE not in set(runs.scheme):
        return {}  # nothing to compare with
    table = runs.groupby(["scheme", "scenario", "seed"])[cols].mean().astype(float)
    base = table.loc[BASELINE, cols]
    out = {}
    for name in table.index.unique(level=0):
        own = table.loc[name]
        if name == BASELINE or set(own.index.unique(level=0)) != set(scenarios):
            continue
        diff = own[cols] - base.reindex(own.index)  # same scenario, same seed
        per_seed = [diff.loc[s].to_numpy() for s in scenarios]
        out[name] = dict(
            mean=np.array([x.mean(axis=0) for x in per_seed]),
            cov=np.array([np.cov(x, rowvar=False) / len(x) for x in per_seed]),
            split=float(split[name]),
            forgone=0.0 if forgone is None else float(forgone[name]),
        )
    return out


def outreach_inputs(study, runs):
    """Compare paid outreach on/off using the same complete seeds and unpaid pairs.

    Like ``inputs``, each design has ``mean`` and covariance of the means, ``cov``.
    Their three rows are central, central_no_reach, and off minus on. The last
    covariance comes from within-seed changes, retaining correlation across cases.
    Both cases put off the same actions, so that cost is not in the change.
    ``n`` is the common number of shared seeds; a single seed has no estimable
    interval. Missing or duplicate pairs raise rather than ranking different samples.
    Nonfinite outcomes remove that seed for everyone (short synthetic runs may have
    no actions). All stored designs, including proposals, enter the comparison.
    """
    if runs.empty or not set(OUTREACH_SCENARIOS).issubset(set(runs.scenario)):
        return {}
    runs = official(study, runs)
    cols = list(COLUMNS)
    selected = runs[runs.scenario.isin(OUTREACH_SCENARIOS)]
    keys = ["scheme", "scenario", "seed"]
    if selected.duplicated(keys).any():
        raise ValueError("Paid-outreach comparison has duplicate scheme/scenario/seed rows")
    table = selected.set_index(keys)[cols].astype(float).sort_index()
    if BASELINE not in table.index.get_level_values("scheme"):
        return {}
    baseline = table.loc[BASELINE]
    if not set(OUTREACH_SCENARIOS).issubset(baseline.index.get_level_values("scenario")):
        raise ValueError("Paid-outreach comparison is missing an unpaid scenario")
    seeds = baseline.loc[OUTREACH_SCENARIOS[0]].index.intersection(
        baseline.loc[OUTREACH_SCENARIOS[1]].index
    )
    if seeds.empty:
        return {}
    names = table.index.unique(level="scheme").difference([BASELINE])
    required = pd.MultiIndex.from_product([OUTREACH_SCENARIOS, seeds])
    for name in names:
        if len(required.difference(table.loc[name].index)):
            raise ValueError(f"Paid-outreach comparison is missing shared seed pairs for {name}")
        for scenario in OUTREACH_SCENARIOS:
            if not table.loc[name, scenario].index.equals(baseline.loc[scenario].index):
                raise ValueError(f"Paid-outreach comparison has unmatched unpaid seeds for {name}")
    # Missing outcomes differ from missing stored pairs: omit these seeds uniformly.
    matched = table[table.index.get_level_values("seed").isin(seeds)]
    valid = pd.Series(np.isfinite(matched).all(axis=1), index=matched.index).groupby("seed").all()
    seeds = seeds.intersection(valid.index[valid])
    if seeds.empty:
        return {}
    split, forgone = _facts(study)
    out = {}
    for name in names:
        own = table.loc[name]
        n = len(seeds)
        on, off = (
            (own.loc[s].loc[seeds] - baseline.loc[s].loc[seeds]).to_numpy()
            for s in OUTREACH_SCENARIOS
        )
        samples = [on, off, off - on]
        out[name] = dict(
            mean=np.array([x.mean(axis=0) for x in samples]),
            cov=np.array(
                [
                    np.cov(x, rowvar=False) / n if n > 1 else np.full([len(cols)] * 2, np.nan)
                    for x in samples
                ]
            ),
            split=float(split[name]),
            forgone=np.array([forgone[name], forgone[name], 0.0]),
            n=n,
        )
    return out


def lock_cases(study):
    """{scenario: share of locked pay that buys reach} in the cases beside the one that a design
    that locks pay is scored in: the lock that holds, the score's own reactions, comes first."""
    r = study.config["ranking"]
    cases = {r["score"]: study.scenarios[r["score"]], **study.lock_cases}
    return {name: s.lock_reach for name, s in cases.items() if name != r["lock_score"]}


def lock_inputs(study, runs=None):
    """The same for each design that locks pay, a row for each of `lock_cases`. They are compared
    with unpaid in the score's own runs, where nothing could leak."""
    if runs is None:
        runs, _ = experiment.stored(study)
    r, cases = study.config["ranking"], list(lock_cases(study))
    unpaid = runs[(runs.scheme == BASELINE) & (runs.scenario == r["score"])]
    names = runs.scheme[(runs.scenario == r["lock_score"]) & (runs.scheme != BASELINE)].unique()
    if not len(names):
        return {}
    paid = runs[runs.scheme.isin(names) & runs.scenario.isin(cases)]
    runs = pd.concat([paid, *(unpaid.assign(scenario=case) for case in cases)])
    return inputs(runs, cases, *_facts(study))


def _weights(design, value, sybil_loss, k=1.0):
    """What one unit of each column is worth: the gains at k times their value, then the
    Treasury's cost, then all that is paid, of which splitting could take a share."""
    return np.array([k * v for v in value] + [-1.0, -sybil_loss * design["split"]])


def score(design, value, sybil_loss, k=1.0):
    """Net benefit in each scenario, and the 95% half-interval of each."""
    g = _weights(design, value, sybil_loss, k)
    half = [1.96 * float(np.sqrt(max(g @ cov @ g, 0))) for cov in design["cov"]]
    return design["mean"] @ g - design.get("forgone", 0.0), np.array(half)


def floor_margin(design, value, sybil_loss, rule):
    """Plain-ADA distance to the weak-loss line and its paired 95% half-interval.

    Add the allowed share of Treasury cost on each seed before taking the interval, retaining
    covariance between gains and cost. Fee-only designs have no loss allowance.
    """
    g = _weights(design, value, sybil_loss)
    g[COLUMNS.index("treasury_cost_ada")] += rule["share"]
    scenario = rule["floor"]
    margin = float(design["mean"][scenario] @ g) - design.get("forgone", 0.0)
    half = 1.96 * float(np.sqrt(max(g @ design["cov"][scenario] @ g, 0)))
    state = "below" if margin + half < 0 else "above" if margin - half > 0 else "overlap"
    return margin, half, state


def _draws(n, seed):
    """Mulberry32, matching web/ranking.js so the same 2,000 valuations are compared."""
    a = np.arange(1, 5 * n + 1, dtype=np.uint32) * np.uint32(0x6D2B79F5) + np.uint32(seed)
    t = (a ^ (a >> 15)) * (a | 1)
    t ^= t + (t ^ (t >> 7)) * (t | 61)
    return 1 - SHAKE + 2 * SHAKE * ((t ^ (t >> 14)).reshape(n, 5) / 2**32)


def table(designs, value, sybil_loss, scenarios, rule, short=None, draws=2000, seed=1):
    """Every design ranked by net benefit with the central reactions (`score`), with paying
    nothing as a row at zero.

    `ci`: the score's 95% half-interval. `floor_state`: below, overlapping or above the weak-loss
    line, using the paired interval of `floor_margin` ± `floor_ci`, in plain ADA.
    `floor` retains the legacy point-estimate check. `short`, `short_ci`: the
    net benefit over the first six months with the score's reactions, where it was run
    (`short` holds its inputs).
    `behind`: the most it falls short of the best design in any one scenario (regret).
    `worth_from`: the share of the stated values at which its gains pay for its cost.
    `first`: how often it ranks first when every value, the Sybil loss and the worth of a
    forgone action move by up to SHAKE either way, each by itself.
    """
    names = sorted(designs)
    rows = []
    margins = []
    for name in names:
        by, half = score(designs[name], value, sybil_loss)
        rows.append([name, *by, by[rule["score"]], half[rule["score"]]])
        margins.append(floor_margin(designs[name], value, sybil_loss, rule))
    frame = pd.DataFrame(rows, columns=["scheme", *scenarios, "score", "ci"])
    frame.loc[len(frame)] = [BASELINE, *[0.0] * len(scenarios), 0.0, 0.0]
    zero = np.zeros((len(scenarios), len(COLUMNS)))
    means = np.array([designs[n]["mean"] for n in names] + [zero])
    split = np.array([designs[n]["split"] for n in names] + [0.0])
    forgone = np.array([designs[n].get("forgone", 0.0) for n in names] + [0.0])
    frame["floor_margin"], frame["floor_ci"], frame["floor_state"] = zip(
        *(margins + [(0.0, 0.0, "above")])
    )
    frame["floor"] = frame.floor_margin >= 0  # legacy point estimate; use floor_state for warnings
    frame["short"] = frame["short_ci"] = np.nan
    for i, name in enumerate(names):
        if short and name in short:
            by, half = score(short[name], value, sybil_loss)
            frame.loc[i, ["short", "short_ci"]] = by[0], half[0]
    frame.loc[frame.scheme == BASELINE, ["short", "short_ci"]] = 0.0
    best = frame[scenarios].max()
    frame["behind"] = (best - frame[scenarios]).max(axis=1)
    central = means[:, rule["score"]]
    gains = central[:, :3] @ np.array(value)
    treasury, taken = central[:, 3], central[:, 4] * split  # what splitting could redirect
    paid = treasury + sybil_loss * taken + forgone
    with np.errstate(divide="ignore", invalid="ignore"):
        frame["worth_from"] = np.where(gains > 0, paid / gains, np.inf)
    frame.loc[frame.scheme == BASELINE, "worth_from"] = np.nan
    shake = _draws(draws, seed)
    gains = (central[:, :3] * value) @ shake[:, :3].T  # design x draw
    spent = treasury[:, None] + sybil_loss * np.outer(taken, shake[:, 3])
    spent = spent + np.outer(forgone, shake[:, 4])
    top = (gains - spent).argmax(axis=0)
    frame["first"] = np.bincount(top, minlength=len(frame)) / draws
    # equal scores (two rules that pay the same) are put in order of name, as in web/ranking.js
    frame["key"] = frame.scheme.where(frame.scheme != BASELINE, "")
    frame = frame.sort_values(["score", "key"], ascending=[False, True], kind="stable")
    return frame.drop(columns="key").reset_index(drop=True)


def designs(study, runs=None):
    """Every design's inputs over the programme, and over its first six months with the
    score's reactions; from the stored runs unless given. The exact facts (`static.csv`) are
    worked out anew by every `run`, so a change to the Sybil test needs no new simulation.
    The six months of a design that locks pay were kept only with a lock that holds."""
    if runs is None:
        runs, _ = experiment.stored(study)
    facts = _facts(study)
    whole = inputs(official(study, runs), study.ranking_scenarios, *facts)
    return whole, inputs(runs, [SHORT], *facts)


def paid_by_proposers(study, runs):
    """{(design, scenario): (mean, 95% half-interval)} of what fees pay a year, delivery included:
    in each run, what the Treasury does not."""
    runs = official(study, runs)
    paid = runs.annual_cost_ada.astype(float) - runs.treasury_cost_ada
    return {key: mean_ci(x) for key, x in paid.groupby([runs.scheme, runs.scenario])}


def ranking_table(study, runs=None):
    """The table for every design, at the config's values."""
    scenarios = study.ranking_scenarios
    value, loss = values(study.config)
    whole, short = designs(study, runs)
    return table(whole, value, loss, scenarios, rule(study.config, scenarios), short)
