"""Simulate every design against the calibrated model, on the same seeds, and keep the runs.

Every design starts from the same chain snapshot and sees the same seeds (common random
numbers), so comparisons are paired: a design's effect is the mean of (design - unpaid)
within a seed, with an interval across seeds. Every design gets the same runs:
`designs.seeds` in the scenario the score is read in, and in every other scenario the number
in `designs.more_seeds` or else `designs.check_seeds`. A design that locks pay also runs in
`ranking.lock_cases`, where the lock leaks, and is scored in one of them (ranking.official);
elsewhere nothing could change. What a design's runs depend on is kept
as its key, so `run` simulates only designs that are new or whose key changed (a new
calibration, other settings); the rest are read back.

    results/runs.parquet     per design, ranked, paired stress or lock scenario and seed: the measures the ranking
                             reads, over the programme and over its first `short_epochs`
                             (scenario `short`, the score's reactions)
    results/summary.parquet  per design and scenario: every measure's mean and its paired
                             change from unpaid, with 95% intervals, and the design's key
    results/static.csv       every design applied to today's DReps (static.py)
"""

from dataclasses import dataclass, replace
import hashlib
import json
import multiprocessing
import os
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from rss_gov import calibrate, dataset, designs, mechanisms, model, static
from rss_gov.metrics import mean_ci

BASELINE = "unpaid"
SHORT = "short"  # the runs' first `short_epochs`, as a scenario of its own in runs.parquet
RUNS = "runs.parquet"
SUMMARY = "summary.parquet"
STATIC = "static.csv"
# Kept per seed. `annual_cost_ada` is everything paid, `treasury_cost_ada` the Treasury's part.
RANKED = ["participation", "tau67", "backing", "annual_cost_ada", "treasury_cost_ada"]
PAIRED_STRESS = ("central_no_retention", "central_no_reach")
CHUNK = 16  # designs simulated between two writes, so a long run can resume
_STUDY = None


@dataclass(frozen=True)
class Axis:
    """One measured dimension of the comparison."""

    name: str
    family: str
    label: str
    better: str  # "higher" or "lower"
    meaningful: float  # smallest difference from unpaid worth acting on

    @property
    def sign(self):
        return 1.0 if self.better == "higher" else -1.0

    def verdict(self, diff, half):
        """+1 better than unpaid, -1 worse, 0 no meaningful or no clear difference."""
        gain = self.sign * diff
        half = 0.0 if np.isnan(half) else half
        if gain - half > 0 and gain >= self.meaningful:
            return 1
        if gain + half < 0 and -gain >= self.meaningful:
            return -1
        return 0


@dataclass
class Study:
    config: dict
    data: dataset.Data
    params: model.Params
    world: model.World
    scenarios: dict
    validation_passed: bool

    @property
    def results(self):
        path = Path(self.config["results"])
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def epochs(self):
        return int(self.config["programme"]["epochs"])

    @property
    def short_epochs(self):
        return int(self.config["ranking"]["short_epochs"])

    @property
    def axes(self):
        return [
            Axis(name, row["family"], row["label"], row["better"], float(row["meaningful"]))
            for name, row in self.config["axes"].items()
        ]

    @property
    def ranking_scenarios(self):
        return list(self.config["ranking_scenarios"])

    @property
    def lock_cases(self):
        """The score's reactions, with a lock on pay that leaks: for designs that lock pay."""
        r = self.config["ranking"]
        return {
            name: replace(self.scenarios[r["score"]], name=name, **changes)
            for name, changes in r.get("lock_cases", {}).items()
        }

    def seeds(self, scenario):
        """How many runs every design gets in a scenario."""
        d = self.config["designs"]
        if scenario == self.config["ranking"]["score"] or scenario in self.lock_cases:
            return int(d["seeds"])
        return int(d.get("more_seeds", {}).get(scenario, d["check_seeds"]))

    def designs(self):
        """Every design to rank (designs.py), the stored proposals included."""
        return designs.every(self.config, self.results)


def load_config(path="config.yaml"):
    return yaml.safe_load(Path(path).read_text())


def open_study(config_path="config.yaml"):
    """Load data and the saved calibration, and build the starting state at the tip."""
    config = load_config(config_path)
    data = dataset.load(config["data"])
    saved = Path(config["results"]) / "calibration.json"
    if not saved.exists():
        raise FileNotFoundError("no calibration found; run `rss-gov calibrate` first")
    calibration = json.loads(saved.read_text())
    if calibration["tip_epoch"] != data.tip_epoch:
        raise ValueError(
            "the calibration belongs to a different data pull; run `rss-gov calibrate`"
        )
    # Assumptions come from the current config, so changing one needs no refit.
    fields = model.Params.__dataclass_fields__
    assumed = {k: v for k, v in config["assumptions"].items() if k in fields}
    params = replace(model.Params(**calibration["params"]), **assumed)
    world = calibrate.build_world(data, data.tip_epoch, params)
    scenarios = {
        name: model.Scenario(name, **(row or {})) for name, row in config["scenarios"].items()
    }
    return Study(config, data, params, world, scenarios, calibration["validation"]["passed"])


def plan(study, locks=False):
    """(scenario, seeds) for every run a design gets, and with `locks` one that locks pay."""
    names = [*study.scenarios, *(study.lock_cases if locks else ())]
    return [(name, range(study.seeds(name))) for name in names]


def key(study, scheme):
    """What a design's runs depend on: the calibration, the model settings, the rule, the seeds.

    Not its name: a design renamed keeps its runs. Only the settings a rule sets count, so a
    new setting that is off changes no design's key."""
    config = study.config
    unset = mechanisms.Scheme(name=scheme.name).to_dict()
    assumptions = dict(config["assumptions"])
    if not scheme.fee_ada:  # how proposers meet a fee matters only where there is one
        assumptions.pop("fee_halving_ada", None)
    # Historical diagnostic tables and forecast seeds do not affect the starting world.
    fitted = json.loads((study.results / "calibration.json").read_text())
    blob = json.dumps(
        [
            {k: fitted.get(k) for k in ("tip_epoch", "data", "params")},
            config["scenarios"],
            config["ranking_scenarios"],
            assumptions,
            config["programme"],
            config["ranking"]["short_epochs"],
            # The original cache always used central. A different scoring scenario
            # changes both the seed schedule and the source of the short horizon.
            *([] if config["ranking"]["score"] == "central" else [config["ranking"]["score"]]),
            config["designs"]["seeds"],
            config["designs"]["check_seeds"],
            config["designs"].get("more_seeds"),
            {k: v for k, v in scheme.to_dict().items() if v != unset[k]},
            mechanisms.rules_version(scheme),
            *([config["ranking"].get("lock_cases")] if scheme.lock_above_ada else []),
        ],
        sort_keys=True,
        default=str,
    )
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def _run(task):
    scheme, scenario, seed = task
    s = _STUDY
    out = model.run(s.world, s.params, scheme, scenario, s.epochs, seed, interim=s.short_epochs)
    return {"scheme": scheme.name, "scenario": scenario.name, "seed": seed, **out}


def evaluate(study, schemes, pool=None):
    """One row per (scheme, scenario, seed) of `plan`, every measure of model.run.

    Unpaid runs are shared across scenarios, the lock cases too: nothing is paid, so no
    reaction can matter. Only a scenario that changes governance without rewards (`size_pull`)
    gets its own.
    """
    scenarios = study.scenarios | study.lock_cases
    runs_for = plan(study, locks=True)
    own = {name for name, _ in runs_for if scenarios[name].size_pull is not None}
    widest = max(runs_for, key=lambda p: len(p[1]))[0]  # unpaid runs here, on every seed
    tasks = []
    for scheme in schemes:
        alike = not scheme.paid and not scheme.hard_cap
        for name, seeds in runs_for if alike else plan(study, scheme.lock_above_ada > 0):
            if not alike or name == widest or name in own:
                tasks += [(scheme, scenarios[name], seed) for seed in seeds]
    if pool is None:
        rows = [_run(task) for task in tasks]
    else:
        rows = pool.map(_run, tasks, chunksize=max(1, len(tasks) // (pool._processes * 8)))
    runs = pd.DataFrame(rows)
    copies = []
    for scheme in schemes:
        if not scheme.paid and not scheme.hard_cap:
            mine = runs[(runs.scheme == scheme.name) & (runs.scenario == widest)]
            copies += [
                mine[mine.seed.isin(seeds)].assign(scenario=name)
                for name, seeds in runs_for
                if name != widest and name not in own
            ]
    return pd.concat([runs, *copies], ignore_index=True)


METRICS = [
    "participation",
    "tau67",
    "backing",
    "annual_cost_ada",
    "treasury_cost_ada",
    "supported_ratified",
    "turnout",
    "represented_share",
    "effective_n",
    "drep_power",
    "abstain",
    "rationale_rate",
    "ballots_per_action",
    "voting_dreps",
    "dreps",
    "entrants",
    "paid_per_round",
    "top10_reward_share",
    "payments",
    "spent_ada",
    "whale_take",
    "whale_pledge",
    "whale_dreps",
    "whale_power",
]


def summarise(runs, axes=(), metrics=METRICS, baseline=BASELINE):
    """Mean per scheme and scenario, the paired difference from the baseline, and for
    each axis a verdict: +1 better than unpaid, -1 worse, 0 no meaningful difference."""
    base = runs[runs.scheme == baseline].set_index(["scenario", "seed"])
    by_name = {a.name: a for a in axes}
    rows = []
    for (scheme, scenario), group in runs.groupby(["scheme", "scenario"], sort=False):
        group = group.set_index(["scenario", "seed"])
        row = dict(scheme=scheme, scenario=scenario, seeds=len(group))
        for metric in metrics:
            mean, half = mean_ci(group[metric].values)
            row[metric] = mean
            row[f"{metric}_ci"] = half
            if len(base):
                diff = (group[metric] - base[metric].reindex(group.index)).values
                row[f"{metric}_diff"], row[f"{metric}_diff_ci"] = mean_ci(diff)
                if metric in by_name:
                    row[f"{metric}_verdict"] = by_name[metric].verdict(
                        row[f"{metric}_diff"], row[f"{metric}_diff_ci"]
                    )
        rows.append(row)
    return pd.DataFrame(rows)


def _ranked(study, runs):
    """The per-seed rows runs.parquet keeps: ranking, paired stresses, lock cases, first months."""
    kept = [*study.ranking_scenarios, *PAIRED_STRESS, *study.lock_cases]
    whole = runs[runs.scenario.isin(kept)][["scheme", "scenario", "seed", *RANKED]]
    first = runs[runs.scenario == study.config["ranking"]["score"]]
    first = first[["scheme", "seed"] + [f"short_{c}" for c in RANKED]].rename(
        columns=lambda c: c.removeprefix("short_")
    )
    out = pd.concat([whole, first.assign(scenario=SHORT)], ignore_index=True)
    return out.astype({c: "float32" for c in RANKED})


def stored(study):
    """(runs, summary) as last written; empty frames when nothing has run yet."""
    out = study.results
    if not (out / SUMMARY).exists() or not (out / RUNS).exists():
        return pd.DataFrame(columns=["scheme", "scenario", "seed"]), pd.DataFrame(
            columns=["scheme", "scenario", "key"]
        )
    runs, summary = (_with_treasury(pd.read_parquet(out / name)) for name in (RUNS, SUMMARY))
    return runs, _with_split(study, summary)


def _with_treasury(frame):
    """Runs kept from before the Treasury's part was recorded are all of designs without a fee
    (`mechanisms.rules_version`): for them it is everything paid."""
    for suffix in ("", "_ci", "_diff", "_diff_ci"):
        part, whole = f"treasury_cost_ada{suffix}", f"annual_cost_ada{suffix}"
        if whole in frame:
            frame[part] = frame[part].fillna(frame[whole]) if part in frame else frame[whole]
    return frame


def _with_split(study, summary):
    """`summary` with the Sybil figure of the exact facts (`static.csv`). It comes from no run
    and is in no design's key, so the facts may be newer than the runs."""
    (axis,) = [a for a in study.axes if a.name == "split_gain"]
    split = pd.read_csv(study.results / STATIC).set_index("scheme").split_gain
    split = summary.scheme.map(split).astype(float)
    return summary.assign(
        split_gain=split,
        split_gain_diff=split,  # paying nothing has none
        split_gain_diff_ci=0.0,
        split_gain_verdict=[axis.verdict(v, 0.0) for v in split],
    )


def few_seeds(runs, seeds):
    """Each design's change from unpaid in the ranked scenarios on the first `seeds` alone: what
    a scenario run only on those is compared with, so that the same luck is on both sides."""
    few = runs[runs.seed < seeds]
    mean = few.groupby(["scheme", "scenario"])[RANKED].mean().astype(float)
    base = mean.loc[BASELINE].reindex(mean.index, level="scenario")
    return (mean - base).add_suffix("_diff")


def run(study, log=print, processes=None):
    """Simulate every design that has no runs under its current key, and keep them all.

    Designs no longer listed are dropped from the files. Writes after every CHUNK designs,
    so a run that stops loses at most one chunk.
    """
    global _STUDY
    wanted = study.designs()
    unpaid = mechanisms.Scheme(name=BASELINE)
    keys = {d.name: key(study, d.scheme) for d in wanted} | {BASELINE: key(study, unpaid)}
    facts = static.analyse(study, [unpaid] + [d.scheme for d in wanted])
    facts.to_csv(study.results / STATIC, index=False)
    runs, summary = stored(study)
    have = summary.drop_duplicates("scheme").set_index("scheme").key.to_dict()
    # a design renamed keeps its runs: match on the key
    named = {k: n for n, k in have.items()}
    renames = {named[k]: n for n, k in keys.items() if k in named and named[k] != n}
    runs, summary = (f.replace({"scheme": renames}) for f in (runs, summary))
    have = {renames.get(n, n): k for n, k in have.items()}
    keep = [n for n, k in keys.items() if have.get(n) == k]
    runs, summary = runs[runs.scheme.isin(keep)], summary[summary.scheme.isin(keep)]
    todo = [d.scheme for d in wanted if d.name not in keep]
    log(f"{len(wanted)} designs: {len(wanted) - len(todo)} up to date, {len(todo)} to simulate")
    if not todo and BASELINE in keep:
        _write(study, runs, summary)
        return stored(study)
    _STUDY = study
    processes = processes or max(1, (os.cpu_count() or 2) - 1)
    with multiprocessing.get_context("fork").Pool(processes) as pool:
        base = evaluate(study, [unpaid], pool)
        if BASELINE not in keep:
            # its copies for the lock cases are not kept: whether they exist must not depend on when
            # the first design that locks pay was run
            own = base[base.scenario.isin(study.scenarios)]
            runs = pd.concat([runs, _ranked(study, own)], ignore_index=True)
            summary = pd.concat([summary, summarise(own, study.axes).assign(key=keys[BASELINE])])
        for start in range(0, len(todo), CHUNK):
            part = todo[start : start + CHUNK]
            new = evaluate(study, part, pool)
            table = summarise(pd.concat([base, new]), study.axes)
            table = table[table.scheme != BASELINE]
            runs = pd.concat([runs, _ranked(study, new)], ignore_index=True)
            summary = pd.concat([summary, table.assign(key=table.scheme.map(keys))])
            _write(study, runs, summary)
            log(f"  {start + len(part)} of {len(todo)} simulated")
    _write(study, runs, summary)
    return stored(study)


def _write(study, runs, summary):
    out = study.results
    for frame, name in ((runs, RUNS), (_with_split(study, summary), SUMMARY)):
        part = out / (name + ".part")
        frame = frame.reset_index(drop=True)
        if (out / name).exists() and pd.read_parquet(out / name).equals(frame):
            continue  # nothing new: the files are in git, so leave them byte for byte
        frame.to_parquet(part)
        os.replace(part, out / name)
