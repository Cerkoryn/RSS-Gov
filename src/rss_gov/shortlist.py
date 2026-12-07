"""A last check of the leading designs, on seeds nobody has looked at and other models.

The ranking reads one model, tuned over many rounds, on one set of holdout seeds. Here the
leading designs that run without another hard fork are simulated again on fresh seeds:
with each reaction strength, with each reaction alone (which reactions their gains rest
on), and with variants of the behaviour rules that are assumptions rather than fits, each
over the ranking's year. A design that holds up only in the model it was tuned in shows it
here.
"""

from dataclasses import replace

import pandas as pd

from rss_gov import experiment, ranking
from rss_gov.experiment import BASELINE

RUNS = "shortlist_runs.parquet"
TABLE = "shortlist.csv"


def checks(config):
    """(name, scenario, overrides) for every check. A variant's overrides change the model's
    assumptions; under `scenario`, the central reactions themselves."""
    s = config["shortlist"]
    out = [(name, name, {}) for name in s["scenarios"]]
    out += [(f"central@{v}", "central", over) for v, over in s["variants"].items()]
    return out


def chosen(study):
    """The leading designs inside the floor that need no other hard fork and beat paying
    nothing, by score."""
    holdout = pd.read_parquet(study.results / "search_holdout_runs.parquet")
    table = ranking.ranking_table(study, holdout, _proposal_runs(study, holdout))
    schemes = {s.name: s for s in ranking.ranked(study)}
    names = [
        n
        for n in table[table.floor & (table.score > 0)].scheme
        if n in schemes and schemes[n].feasibility()["pilot_testable"]
    ]
    return [schemes[n] for n in names[: int(study.config["shortlist"]["size"])]]


def _proposal_runs(study, holdout):
    from rss_gov import website  # the site's own list, so both rank the same designs

    return [runs for _, _, runs in website._proposals(study, holdout).values()]


def run(study, log=print, processes=None):
    config = study.config["shortlist"]
    designs = chosen(study)
    first = int(config["seed_offset"])
    seeds = range(first, first + int(config["seeds"]))
    schemes = study.schemes([BASELINE]) + designs
    epochs = ranking.epochs(study.config)
    log(
        f"{len(designs)} designs on {len(seeds)} fresh seeds over {epochs} epochs: "
        + ", ".join(d.name for d in designs)
    )
    parts = []
    for name, scenario, over in checks(study.config):
        over = dict(over)
        reactions = over.pop("scenario", {})
        model_study = replace(study, params=replace(study.params, **over)) if over else study
        if reactions:
            changed = replace(study.scenarios[scenario], **reactions)
            model_study = replace(model_study, scenarios={**study.scenarios, scenario: changed})
        runs = experiment.evaluate(model_study, schemes, [scenario], seeds, processes, epochs)
        parts.append(runs.assign(scenario=name))
        log(f"  {name}: done")
    runs = pd.concat(parts, ignore_index=True)
    runs.to_parquet(study.results / RUNS)
    table = summarise(study, runs)
    table.to_csv(study.results / TABLE, index=False)
    log(f"wrote {study.results / TABLE}")
    return table


def summarise(study, runs):
    """Net benefit of each design in each check, its interval and its rank among the shortlist
    (paying nothing included)."""
    value, loss = ranking.values(study.config)
    names = [c[0] for c in checks(study.config)]
    designs = ranking.inputs(runs, names)
    rows = []
    for design, d in designs.items():
        by, half = ranking.score(d, value, loss)
        for check, v, h, m in zip(names, by, half, d["mean"]):
            rows.append(dict(scheme=design, check=check, net=v, ci=h, cost=m[3]))
    for check in names:
        rows.append(dict(scheme=BASELINE, check=check, net=0.0, ci=0.0, cost=0.0))
    frame = pd.DataFrame(rows)
    frame["rank"] = frame.groupby("check").net.rank(ascending=False, method="min").astype(int)
    return frame


def judged(config):
    """The checks a design is judged on: those with the reactions the ranking scores or
    floors on. The strongest reactions are the upside, and one reaction alone shows only
    what the gains rest on."""
    r = config["ranking"]
    return [
        name
        for name, scenario, _ in checks(config)
        if scenario in (r["score"], r["floor"]["scenario"])
    ]


def robust(table, config):
    """Per design: the worst rank and least net benefit over the checks it is judged on,
    and the net benefit with each reaction alone."""
    alone = [c for c in config["shortlist"]["scenarios"] if c.endswith("_only")]
    whole = table[table.check.isin(judged(config))]
    out = whole.groupby("scheme").agg(worst_rank=("rank", "max"), least=("net", "min"))
    for c in alone:
        out[c] = table[table.check == c].set_index("scheme").net
    return out.sort_values(["worst_rank", "least"], ascending=[True, False])


def stored(study):
    path = study.results / TABLE
    return pd.read_csv(path) if path.exists() else None
