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
over the first six months (`short_epochs`, `short`), what an interim review would see.

Every design is scored on the same seeds (the holdout), so intervals are paired. The
search's finalists and the proposals are simulated on them anyway; `fill` (`rss-gov rank`)
simulates every other design on them too, and every design over the first six months. The
site recomputes all of this in the browser when a visitor changes a value (web/ranking.js);
tests/test_ranking.py keeps the two equal.
"""

import hashlib
import json

import numpy as np
import pandas as pd
import yaml

from rss_gov import experiment, mechanisms, proposals
from rss_gov.experiment import BASELINE

GAINS = ("participation", "tau67", "backing")
COLUMNS = (*GAINS, "annual_cost_ada")
SHAKE = 0.5  # the robustness check moves every value by up to this share, either way


RUNS = "ranking_runs.parquet"  # over the programme: the designs the holdout lacks
SHORT_RUNS = "ranking_short_runs.parquet"  # over the first six months: every ranked design


def rule(config, scenarios):
    """Where the score and the floor are read: indices into `scenarios`, and the floor's share."""
    r = config["ranking"]
    return dict(
        score=scenarios.index(r["score"]),
        floor=scenarios.index(r["floor"]["scenario"]),
        share=float(r["floor"]["cost_share"]),
    )


def short_epochs(config):
    """How long every design is also run, with the score's reactions: six months."""
    return int(config["ranking"]["short_epochs"])


def _span(study, short):
    """Epochs and scenarios of the runs: the programme in every ranking scenario, or its
    first six months with the score's reactions."""
    if short:
        return short_epochs(study.config), [study.config["ranking"]["score"]]
    return study.epochs, study.ranking_scenarios


def _key(study, scheme, seeds, scenarios, epochs):
    """What a design's runs depend on: the calibration, the model settings, the rule, the seeds."""
    config = study.config
    blob = json.dumps(
        [
            (study.results / "calibration.json").read_text(),
            {name: config["scenarios"][name] for name in scenarios},
            config["assumptions"],
            config["programme"],
            scheme.to_dict(),
            mechanisms.RULES_VERSION,
            [int(s) for s in seeds],
            epochs,
        ],
        sort_keys=True,
        default=str,
    )
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def ranked(study):
    """Every paid design there is to rank: the experiment's, the search's, the proposals'."""
    rows = list(mechanisms.experiment_rows(study.config))
    finalists = study.results / "search_finalists.yaml"
    if finalists.exists():
        rows += yaml.safe_load(finalists.read_text()) or []
    rows += [proposals.split(r)[0] for r in proposals.submitted(study.results).values()]
    seen, out = set(), []
    for s in study.schemes(rows):
        if s.paid and s.name not in seen:
            seen.add(s.name)
            out.append(s)
    return out


def _designs(study, holdout, short=False):
    """The designs to simulate, with their keys: over the programme, those the holdout lacks;
    over six months, every one."""
    seeds = sorted(holdout.seed.unique())
    schemes = ranked(study)
    if short:
        schemes = study.schemes([BASELINE]) + schemes
    else:
        taken = set(holdout.scheme.unique())
        schemes = [s for s in schemes if s.name not in taken]
    length, scenarios = _span(study, short)
    return {s.name: (s, _key(study, s, seeds, scenarios, length)) for s in schemes}


def stored(study, holdout, short=False):
    """The runs `fill` kept that still match the holdout seeds and the current model."""
    path = study.results / (SHORT_RUNS if short else RUNS)
    if not path.exists():
        return holdout.iloc[:0]
    keys = {n: k for n, (_, k) in _designs(study, holdout, short).items()}
    runs = pd.read_parquet(path)
    return runs[runs.key == runs.scheme.map(keys)].drop(columns="key")


def fill(study, log=print, processes=None):
    """Simulate every design the holdout lacks on its seeds over the programme, so all can be
    ranked together, and every design on them over the first six months.

    Runs that still match are kept; a new calibration, other holdout seeds or a changed
    rule make a design's runs stale, and it is simulated again.
    """
    holdout = pd.read_parquet(study.results / "search_holdout_runs.parquet")
    seeds = sorted(holdout.seed.unique())
    for short in (False, True):
        designs = _designs(study, holdout, short)
        length, scenarios = _span(study, short)
        path = study.results / (SHORT_RUNS if short else RUNS)
        kept = pd.read_parquet(path) if path.exists() else pd.DataFrame(columns=["scheme", "key"])
        total = len(kept)
        kept = kept[kept.key == kept.scheme.map({n: k for n, (_, k) in designs.items()})]
        todo = [s for n, (s, _) in designs.items() if n not in set(kept.scheme)]
        what = f"over the first {length} epochs" if short else "over the programme"
        log(f"{what}: {len(designs) - len(todo)} designs up to date, {len(todo)} to simulate")
        if not todo and len(kept) == total and path.exists():
            continue  # nothing changed: leave the file as it is
        if todo:
            runs = experiment.evaluate(study, todo, scenarios, seeds, processes, length)
            runs["key"] = runs.scheme.map({n: k for n, (_, k) in designs.items()})
            kept = pd.concat([kept, runs], ignore_index=True) if len(kept) else runs
        kept.to_parquet(path)
        log(f"wrote {path}")


def values(config):
    """ADA a year one unit of each gain is worth, in the axis's own units; and the Sybil loss."""
    rows = config["ranking"]["value"]
    return [rows[a]["ada"] / rows[a]["per"] for a in GAINS], float(config["ranking"]["sybil_loss"])


def inputs(runs, scenarios):
    """Per design: mean paired differences from unpaid (scenario x COLUMNS), the covariance
    of those means over seeds (scenario-major, as one flat vector), and its split gain."""
    cols = list(COLUMNS)
    runs = runs[runs.scenario.isin(scenarios)]
    if BASELINE not in set(runs.scheme):
        return {}  # nothing to compare with, e.g. no run over a year yet
    table = runs.groupby(["scheme", "scenario", "seed"])[[*cols, "split_gain"]].mean()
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
            split=float(own.split_gain.iloc[0]),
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
    return frame.sort_values(["floor", "score"], ascending=False, ignore_index=True)


def designs(study, holdout, extra=()):
    """Every ranked design's inputs over the programme (the holdout, `fill`'s runs, and
    `extra`: the proposals' own runs), and over the first six months with the score's
    reactions."""
    runs = pd.concat([holdout, stored(study, holdout), *extra])
    whole = inputs(runs, study.ranking_scenarios)
    short = inputs(stored(study, holdout, short=True), [study.config["ranking"]["score"]])
    return whole, short


def ranking_table(study, holdout, extra=()):
    """The table for every design, at the config's values."""
    scenarios = study.ranking_scenarios
    value, loss = values(study.config)
    whole, short = designs(study, holdout, extra)
    return table(whole, value, loss, scenarios, rule(study.config, scenarios), short)
