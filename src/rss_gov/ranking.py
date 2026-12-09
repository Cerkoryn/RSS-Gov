"""Net benefit: one score per design, in ADA a year, to rank designs by.

What an improvement is worth is a judgement, kept in `config.yaml` under `ranking`: ADA a
year for a unit of participation, decentralisation and pledge backing. Cost counts as
itself, and the ADA one actor could take by splitting (`split_gain` of the yearly cost)
counts as lost on top of it. Paying nothing scores 0, so a negative score means a design
is not worth its cost at those values.

Designs are ranked over the programme, a year: pledge, delegation and registrations take
time to move, and a programme worth trying is one worth keeping. The score is the net
benefit with the central reactions, not an average over reactions: an average is mostly
what the strongest reactions give. With the weakest reactions a design must not lose more
than a stated share of its cost (`floor`); designs that do are ranked after all those that
do not. The strongest reactions show the upside. Beside the score stands the net benefit
over the first six months of the same runs (`short_epochs`, `short`), what an interim
review would see.

Every design is simulated on the same seeds (experiment.py), so intervals are paired. The
site recomputes all of this in the browser when a visitor changes a value (web/ranking.js);
tests/test_ranking.py keeps the two equal.
"""

import numpy as np
import pandas as pd

from rss_gov import experiment
from rss_gov.experiment import BASELINE, SHORT

GAINS = ("participation", "tau67", "backing")
COLUMNS = (*GAINS, "annual_cost_ada")
SHAKE = 0.5  # the robustness check moves every value by up to this share, either way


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


def inputs(runs, scenarios, split):
    """Per design: mean paired differences from unpaid (scenario x COLUMNS), the covariance
    of those means over seeds (scenario-major, as one flat vector), and its split gain
    (`split`, by design)."""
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
        wide = np.hstack([diff.loc[s].sort_index().to_numpy() for s in scenarios])
        out[name] = dict(
            mean=wide.mean(axis=0).reshape(len(scenarios), len(cols)),
            cov=np.cov(wide, rowvar=False) / len(wide),
            split=float(split[name]),
        )
    return out


def _weights(design, value, sybil_loss, k=1.0):
    """What one unit of each column is worth: the gains at k times their value, then cost."""
    return np.array([k * v for v in value] + [-(1 + sybil_loss * design["split"])])


def score(design, value, sybil_loss, k=1.0):
    """Net benefit in each scenario, and the 95% half-interval of each."""
    g = _weights(design, value, sybil_loss, k)
    by_scenario = design["mean"] @ g
    n = len(g)
    half = [
        1.96
        * float(np.sqrt(max(g @ design["cov"][s * n : (s + 1) * n, s * n : (s + 1) * n] @ g, 0)))
        for s in range(len(by_scenario))
    ]
    return by_scenario, np.array(half)


def passes(by_scenario, cost, rule):
    """Inside the floor: with the weakest reactions it loses at most `share` of its cost."""
    return by_scenario[..., rule["floor"]] >= -rule["share"] * cost[..., rule["floor"]]


def table(designs, value, sybil_loss, scenarios, rule, short=None, draws=2000, seed=0):
    """Every design ranked, with paying nothing as a row at zero: first those inside the floor,
    by net benefit with the central reactions (`score`), then those outside it.

    `ci`: the score's 95% half-interval. `floor`: inside the floor. `short`, `short_ci`: the
    net benefit over the first six months with the score's reactions, where it was run
    (`short` holds its inputs).
    `behind`: the most it falls short of the best design in any one scenario (regret).
    `worth_from`: the share of the stated values at which its gains pay for its cost.
    `first`: how often it ranks first when every value moves by up to SHAKE either way.
    """
    names = list(designs)
    rows = []
    for name in names:
        by, half = score(designs[name], value, sybil_loss)
        rows.append([name, *by, by[rule["score"]], half[rule["score"]]])
    frame = pd.DataFrame(rows, columns=["scheme", *scenarios, "score", "ci"])
    frame.loc[len(frame)] = [BASELINE, *[0.0] * len(scenarios), 0.0, 0.0]
    means = np.array([designs[n]["mean"] for n in names] + [np.zeros((len(scenarios), 4))])
    split = np.array([designs[n]["split"] for n in names] + [0.0])
    cost = means[:, :, 3]
    frame["floor"] = passes(frame[scenarios].to_numpy(), cost, rule)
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
    paid = central[:, 3] * (1 + sybil_loss * split)
    with np.errstate(divide="ignore", invalid="ignore"):
        frame["worth_from"] = np.where(gains > 0, paid / gains, np.inf)
    frame.loc[frame.scheme == BASELINE, "worth_from"] = np.nan
    shake = np.random.default_rng(seed).uniform(1 - SHAKE, 1 + SHAKE, (draws, 4))
    # scores[d, s, i]: design d, scenario s, draw i
    scores = np.einsum("dsj,ij->dsi", means[:, :, :3] * value, shake[:, :3]) - means[:, :, 3:4] * (
        1 + sybil_loss * split[:, None, None] * shake[None, None, :, 3]
    )
    inside = passes(np.moveaxis(scores, 2, 0), np.broadcast_to(cost, (draws, *cost.shape)), rule)
    top = np.where(inside.T, scores[:, rule["score"]], -np.inf).argmax(axis=0)
    frame["first"] = np.bincount(top, minlength=len(frame)) / draws
    # equal scores (two rules that pay the same) are put in order of name, as in web/ranking.js
    frame["key"] = frame.scheme.where(frame.scheme != BASELINE, "")
    frame = frame.sort_values(
        ["floor", "score", "key"], ascending=[False, False, True], kind="stable"
    )
    return frame.drop(columns="key").reset_index(drop=True)


def designs(study, runs=None, summary=None):
    """Every design's inputs over the programme, and over its first six months with the
    score's reactions; from the stored runs unless given."""
    if runs is None:
        runs, summary = experiment.stored(study)
    split = summary.drop_duplicates("scheme").set_index("scheme").split_gain
    whole = inputs(runs, study.ranking_scenarios, split)
    return whole, inputs(runs, [SHORT], split)


def ranking_table(study, runs=None, summary=None):
    """The table for every design, at the config's values."""
    scenarios = study.ranking_scenarios
    value, loss = values(study.config)
    whole, short = designs(study, runs, summary)
    return table(whole, value, loss, scenarios, rule(study.config, scenarios), short)
