"""Write results/report.md and its figure from whatever results exist."""

import dataclasses
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from rss_gov import designs as listing, experiment, model, ranking, static  # noqa: E402
from rss_gov.experiment import BASELINE  # noqa: E402


SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e0"
BLUE = "#2a78d6"
LABELS = dict(
    tau67="DReps needed for over 67% of power",
    effective_n="Effective number of DReps",
    drep_power="Delegated to DReps (B ADA)",
    abstain="Always-abstain (B ADA)",
)

# Per axis: what the number rests on, and how a real programme would show it.
EVIDENCE = dict(
    participation=(
        "simulated; rests on the voting and yield responses",
        "on chain: votes and delegation each epoch",
    ),
    tau67=(
        "simulated; rests on the yield and reinvestment responses",
        "on chain: DRep voting power each epoch",
    ),
    backing=(
        "starts from accounts linked on chain; changes rest on the pledge response",
        "needs DReps to declare their accounts and sign for them",
    ),
    annual_cost_ada=(
        "Treasury share of simulated payouts including delivery",
        "the programme's own books",
    ),
    split_gain=(
        "largest extra group share among the splits tested today",
        "indirectly: new look-alike DReps and delegation splits",
    ),
)
SHARES = ("participation", "backing")


def _scale(axis):
    """Display multiplier and unit for an axis."""
    if axis.name in SHARES:
        return 100.0, "points"
    if axis.name == "annual_cost_ada":
        return 1e-6, "M ADA a year"
    if axis.name == "split_gain":
        return 100.0, "% of the pay"
    return 1.0, ""


def _value(axis, value, signed=True):
    if value is None or np.isnan(value):
        return ""
    if axis.name == "annual_cost_ada":
        return f"{value / 1e6:.1f}M"
    if axis.name == "split_gain":
        return f"{value:.0%}"
    digits = 2 if axis.name == "backing" else 1
    scaled = value * _scale(axis)[0]
    return f"{scaled:+.{digits}f}" if signed else f"{scaled:.{digits}f}"


def _base(study, name):
    """The ranked scenario a stress test changes: the one it differs from in fewest settings."""
    mine = dataclasses.asdict(study.scenarios[name])

    def apart(other):
        theirs = dataclasses.asdict(study.scenarios[other])
        return sum(mine[k] != theirs[k] for k in mine if k != "name")

    return min(study.ranking_scenarios, key=apart)


def stress(study):
    """The stress tests, each as the ranked scenario it changes and what it changes, in words."""
    out = []
    for name, sc in study.scenarios.items():
        if name in study.ranking_scenarios or name.endswith("_only"):
            continue
        base = _base(study, name)
        if not sc.direct_retention:
            text = "Pay still encourages voting but no longer directly reduces stopping"
        elif name == "central_no_reach":
            text = "Promotion has no effect. Delegators can still prefer active DReps"
        elif sc.abstainers_indifferent:
            text = "Always-abstain holders move no sooner because DReps pay"
        elif sc.size_pull is not None:
            text = (
                f"Delegators favour large DReps more (exponent {sc.size_pull:.2f}, "
                f"not {study.params.theta:.2f})"
            )
        elif sc.whale_ada:
            want = sc.pledge_min_return if sc.whale_min_return is None else sc.whale_min_return
            text = f"A newcomer with {sc.whale_ada / 1e6:,.0f}M ADA that wants {want:.0%} a year"
            if sc.whale_identities > 1:
                text += f", as up to {sc.whale_identities} DReps"
            if sc.whale_stays:
                text += f", expecting {sc.whale_stays} more epochs of pay after the programme"
        else:
            text = f"DReps can pledge up to {sc.pledge_wealth_multiple:g}× what they hold"
            text += (
                f", at least {sc.untraced_wealth_share:.1%} of their voting power"
                if sc.untraced_wealth_share
                else ", only what can be traced"
            )
        whale = bool(sc.whale_ada)
        out.append(dict(name=name, base=base, label=text, whale=whale, seeds=study.seeds(name)))
    return out


def _mark(verdicts):
    """Solid when the verdict holds in every scenario, hollow when in some."""
    verdicts = [int(v) for v in verdicts if not np.isnan(v)]
    if verdicts and all(v == 1 for v in verdicts):
        return " ▲"
    if verdicts and all(v == -1 for v in verdicts):
        return " ▼"
    if any(v == -1 for v in verdicts):
        return " ▽"
    if any(v == 1 for v in verdicts):
        return " △"
    return ""


def _style():
    plt.rcParams.update(
        {
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "font.size": 10,
            "text.color": INK,
            "axes.labelcolor": MUTED,
            "axes.edgecolor": GRID,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": GRID,
            "grid.linewidth": 1,
            "axes.axisbelow": True,
        }
    )


def figure_validation(bands, path):
    """Held-out history against the model started before it."""
    panels = [("tau67", 1), ("effective_n", 1), ("drep_power", 1e9), ("abstain", 1e9)]
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.4), sharex=True)
    for ax, (name, scale) in zip(axes.flat, panels):
        x = bands.index
        ax.fill_between(
            x,
            bands[f"{name}_low"] / scale,
            bands[f"{name}_high"] / scale,
            color=BLUE,
            alpha=0.12,
            lw=0,
        )
        ax.plot(x, bands[f"{name}_mean"] / scale, color=BLUE, lw=2, solid_capstyle="round")
        ax.plot(x, bands[f"{name}_observed"] / scale, color=INK, lw=2, solid_capstyle="round")
        ax.set_title(LABELS[name])
        ax.grid(axis="x", visible=False)
        low = min(bands[f"{name}_low"].min(), bands[f"{name}_observed"].min()) / scale
        high = max(bands[f"{name}_high"].max(), bands[f"{name}_observed"].max()) / scale
        ax.set_ylim(low - 0.25 * (high - low), high + 0.25 * (high - low))
    first = axes.flat[0]
    end = bands.index[-1]
    first.annotate(
        "observed", (end, bands.tau67_observed.iloc[-1]), xytext=(-4, -14),
        textcoords="offset points", ha="right", color=INK,
    )  # fmt: skip
    first.annotate(
        "model (mean, 95% of runs)", (end, bands.tau67_high.iloc[-1]), xytext=(-4, 6),
        textcoords="offset points", ha="right", color=INK,
    )  # fmt: skip
    for ax in axes[1]:
        ax.set_xlabel("epoch")
    fig.suptitle(
        "Unpaid model started at the first epoch shown, against what then happened",
        x=0.01, ha="left", fontsize=12, fontweight="bold",
    )  # fmt: skip
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _table(frame, formats=None):
    """A GitHub-flavoured markdown table."""
    formats = formats or {}

    def cell(column, value):
        if value is None or (isinstance(value, float) and np.isnan(value)):
            return ""
        if column in formats:
            return formats[column].format(value)
        if isinstance(value, (bool, np.bool_)):
            return "yes" if value else "no"
        if isinstance(value, (float, np.floating)):
            return f"{value:,.3f}"
        return str(value)

    lines = [
        "| " + " | ".join(frame.columns) + " |",
        "|" + "|".join("---" for _ in frame.columns) + "|",
    ]
    for row in frame.itertuples(index=False):
        lines.append("| " + " | ".join(cell(c, v) for c, v in zip(frame.columns, row)) + " |")
    return "\n".join(lines)


def _chasing(study, out):
    """The stake-pool estimate of how much delegators chase yield, beside the scenarios."""
    path = out / "yield_chasing.json"
    if not path.exists():
        return []
    r = json.loads(path.read_text())
    used = {n: study.scenarios[n].delegator_response for n in study.ranking_scenarios}
    rows = []
    for key, v in r["choice"].items():
        lo, hi = v["per_point_ci"]
        rows.append(
            {
                "measure": f"choice of pool ({key.replace('_', ', ')})",
                "moves or account-epochs": f"{v['moves']:,}",
                "per point of yield a year": f"{v['per_point']:.2f} ({lo:.2f} to {hi:.2f})",
            }
        )
    for key, v in r["leaving"].items():
        lo, hi = v["per_point_ci"]
        rows.append(
            {
                "measure": f"leaving a pool ({key})",
                "moves or account-epochs": f"{v['account_epochs']:,}",
                "per point of yield a year": f"{v['per_point']:.2f} ({lo:.2f} to {hi:.2f})",
            }
        )
    spread = r["spread"]
    return [
        "## How much delegators chase yield: stake pools",
        "",
        f"The same accounts choose stake pools, which have paid a yield for years. A sample of "
        f"{r['accounts']:,} accounts that delegate to DReps (or abstain), followed from epoch "
        f"{r['first_epoch']} to {r['tip_epoch']}: {r['moves']:,} moves between pools. *Choice*: "
        "a conditional logit of the pool chosen on its expected yield to delegators and its "
        "stake (log-weight per point a year, the model's unit); *competitive* keeps only pools "
        "paying at least a point, *realised* uses the last 18 epochs' actual return. *Leaving*: "
        "how much faster an account leaves a pool per point it pays below the average. 95% "
        "intervals resample whole accounts.",
        "",
        _table(pd.DataFrame(rows)),
        "",
        f"The scenarios assume {', '.join(f'{v:g} (`{n}`)' for n, v in used.items())} for both. "
        f"The pools chosen paid {spread['p10']:.1f} to {spread['p90']:.1f} points a year "
        "(10th to 90th percentile): the estimate holds at most within that range. Pools are "
        "chosen for yield and DReps mostly for other reasons, so for DReps these are an uncertain "
        "stand-in. The scenario settings remain anchored to the epoch 666 estimate. "
        "Refreshing the sample does not change them automatically.",
        "",
    ]


RECENT_EPOCHS = 12  # window for today's observed participation


def today(study):
    """Facts about the chain at the snapshot every scheme starts from."""
    data, world = study.data, study.world
    series = data.series()
    last = series.iloc[-1]
    on_drep = world.acct_target >= 0
    power = np.bincount(
        world.acct_target[on_drep], weights=world.acct_ada[on_drep], minlength=len(world.p)
    )
    # Participation as the model defines it: voting power that voted on an action, over all
    # delegated ADA (always-abstain and no-confidence included), for recently closed actions.
    recent = data.closed(int(series.index[-1]) - RECENT_EPOCHS + 1)
    participation = None
    if len(recent):
        _, voted, _ = data.ballots(recent)
        shares = []
        for j, close in enumerate(recent.close.astype(int)):
            held = data.power.loc[close].values
            row = series.loc[close]
            shares.append(held[voted[:, j]].sum() / (held.sum() + row.abstain + row.no_confidence))
        participation = float(np.mean(shares))
    return dict(
        participation=participation,
        participation_actions=len(recent),
        recent_epochs=RECENT_EPOCHS,
        dreps=int(last.dreps),
        tau67=int(last.tau67),
        effective_n=float(last.effective_n),
        drep_power=float(last.drep_power),
        abstain=float(last.abstain),
        no_confidence=float(last.no_confidence),
        closed_actions=len(data.closed()),
        ballots=len(data.votes),
        pledge=float(world.pledge.sum()),
        linked_dreps=int(((world.pledge > 0) & (power > 0)).sum()),
        dreps_with_power=int((power > 0).sum()),
        backing=float(np.minimum(power, world.pledge).sum() / power.sum()),
    )


TOP = 25  # designs in the ranking table, and the leaders the later tables follow (15)
LEADERS = 15


def _money(v):
    return f"{v / 1e6:+.1f}M"


def _net(study, view):
    """Net benefit, ADA a year, of each design (the index) in one scenario, from its changes
    against unpaid: the ranking's score, there on every seed."""
    value, loss = ranking.values(study.config)
    facts = pd.read_csv(study.results / experiment.STATIC).set_index("scheme").loc[view.index]
    gains = view[[f"{g}_diff" for g in ranking.GAINS]] @ np.array(value)
    return gains - view.annual_cost_ada_diff * (1 - facts.fee_share + loss * facts.split_gain)


CAPTURE_RISE_THRESHOLD = 0.25  # newcomer share in a whale stress test that triggers the mark


def _capture_rise(study, runs, summary, schemes):
    """Schemes whose score rises in a score-scenario whale test while one newcomer takes >= 25%."""
    if runs is None or summary is None or not len(summary):
        return {}
    score = study.config["ranking"]["score"]
    tests = [t for t in stress(study) if t["whale"] and t["base"] == score]
    if not tests:
        return {}
    s = summary.set_index(["scheme", "scenario"])
    few_by_n, out = {}, {}
    for t in tests:
        n = t["seeds"]
        if n not in few_by_n:
            few_by_n[n] = experiment.few_seeds(runs, n)
        if score not in few_by_n[n].index.get_level_values("scenario"):
            continue
        if t["name"] not in s.index.get_level_values("scenario"):
            continue
        base_rows = few_by_n[n].xs(score, level="scenario")
        test_rows = s.xs(t["name"], level="scenario")
        common = [k for k in schemes if k in base_rows.index and k in test_rows.index]
        if not common:
            continue
        b, q = _net(study, base_rows.loc[common]), _net(study, test_rows.loc[common])
        takes = test_rows.loc[common, "whale_take"]
        for name in common:
            take = float(takes.loc[name])
            if take >= CAPTURE_RISE_THRESHOLD and float(q.loc[name]) > float(b.loc[name]):
                if name not in out or take > out[name]:
                    out[name] = take
    return out


def _lock_names(study):
    reach = [case.lock_reach for case in study.lock_cases.values()]
    return [f"{x:.0%} leaks" if x < 1 else "lock fails" for x in reach]


def _lock_cases(study, runs):
    """{design: what it scores if its lock on pay leaks, in words} for the designs that lock pay.
    Their score takes the lock to hold, so these stand beside it wherever it is shown."""
    if runs is None or runs.empty:
        return {}
    value, loss = ranking.values(study.config)
    out = {}
    for design, inputs in ranking.lock_inputs(study, runs).items():
        by = zip(_lock_names(study), ranking.score(inputs, value, loss)[0])
        out[design] = "; ".join(f"{name} {_money(v)}" for name, v in by)
    return out


def _locks(study, runs, table):
    """Every design that locks pay, with the lock holding, leaking and failing."""
    if runs.empty or not (locks := ranking.lock_inputs(study, runs)):
        return []
    value, loss = ranking.values(study.config)
    rows = []
    for i, r in enumerate(table.itertuples(), 1):
        if r.scheme not in locks:
            continue
        by, half = ranking.score(locks[r.scheme], value, loss)
        cells = [(r.score, r.ci), *zip(by, half)]
        names = ["lock holds (the score)", *_lock_names(study)]
        shown = {n: f"{_money(v)} ± {h / 1e6:.1f}M" for n, (v, h) in zip(names, cells)}
        rows.append({"rank": i, "design": f"`{r.scheme}`", **shown})
    return [
        "## Designs that lock pay",
        "",
        "These designs pay DReps above a size in ADA locked as their own pledge until the "
        "programme ends (`lock_above_ada`). The score assumes that locked pay attracts no "
        "delegators. No one has tested this, and a DRep could spend other ADA instead. So "
        "each design is also run on the same seeds with part of the locked pay, or all of it, "
        "attracting delegators as spendable pay does. A design that is only good while the lock "
        "holds is only as sure as the lock. The other tables of leaders take the lock to hold.",
        "",
        _table(pd.DataFrame(rows)),
        "",
    ]


def _ranking(study, table, info, runs=None, summary=None):
    """Every design ranked by net benefit over the programme at the values in config.yaml."""
    scenarios = study.ranking_scenarios
    score = study.config["ranking"]["score"]
    floor = study.config["ranking"]["floor"]
    _, loss = ranking.values(study.config)
    worth = study.config["ranking"]["value"]
    rows = pd.concat([table.head(TOP), table[table.scheme == BASELINE]]).drop_duplicates("scheme")
    capture = _capture_rise(study, runs, summary, [n for n in rows.scheme if n != BASELINE])
    locks = _lock_cases(study, runs)
    shown = pd.DataFrame(
        {
            "rank": rows.index + 1,
            "design": ["paying nothing" if n == BASELINE else f"`{n}`" for n in rows.scheme],
            "idea": [info[n].idea if n in info else "" for n in rows.scheme],
            f"`{score}`": [
                f"{_money(v)} ± {h / 1e6:.1f}M" + (f" ({locks[n]})" if n in locks else "")
                for n, v, h in zip(rows.scheme, rows.score, rows.ci)
            ],
            **{f"`{s}`": [_money(v) for v in rows[s]] for s in scenarios if s != score},
            "big loss if weak": rows.floor_state.map(
                {"below": "yes", "overlap": "uncertain", "above": "no"}
            ),
            "capture raises score": [
                f"yes ({capture[n]:.0%})" if n in capture else "" for n in rows.scheme
            ],
            f"first {study.short_epochs} epochs": [
                "" if np.isnan(v) else _money(v) for v in rows.short
            ],
            "tied for first": [
                "yes" if t and i and n != BASELINE else ""
                for i, n, t in zip(rows.index, rows.scheme, rows.ties)
            ],
            "behind the best": [f"{v / 1e6:.1f}M" for v in rows.behind],
            "pays off from": [
                "" if np.isnan(v) else "never" if np.isinf(v) else f"{v:.2f}×"
                for v in rows.worth_from
            ],
            f"first, values ±{ranking.SHAKE:.0%}": [f"{v:.0%}" for v in rows["first"]],
            "needs": [
                ""
                if n not in info
                else "another hard fork"
                if info[n].scheme.feasibility()["requires_hard_fork"]
                else "CIP-159"
                for n in rows.scheme
            ],
        }
    )
    counts = table[table.scheme != BASELINE].floor_state.value_counts()
    return [
        "## Ranking by net benefit",
        "",
        f"Official default ordering: `{score}`, {study.seeds(score)} seeds. The matched "
        "paid-outreach comparison below uses a separate, common subset of seeds on both sides.",
        "",
        "One score per design: what its gains are worth at the values in `config.yaml` "
        "(`ranking`), minus direct Treasury cost and a penalty for the extra group share found by splitting into several "
        f"DReps, in ADA a year, with the `{score}` reactions, over the programme "
        f"({study.epochs} epochs). *Big loss if weak* marks a design that with the weakest "
        f"reactions (`{floor['scenario']}`) loses more than {floor['cost_share']:.0%} of its "
        "annual Treasury cost. For fee-only designs the loss limit is zero. A 95% interval touching the threshold is uncertain. "
        f"*Capture raises score* marks a design whose net benefit rises in a `{score}` whale stress test while one newcomer takes at least {CAPTURE_RISE_THRESHOLD:.0%} of payouts (mostly via its own pledge). Neither mark changes rank. Values are judgements, not "
        "measurements: "
        f"{worth['participation']['ada'] / 1e6:g}M ADA a year for 1 point of participation, "
        f"{worth['tau67']['ada'] / 1e6:g}M for 1 more DRep holding over 67% of the power, "
        f"{worth['backing']['ada'] / 1e6:g}M for 1 point of pledge backing. Each ADA paid from "
        "the Treasury counts as one ADA of cost. Proposer fees contribute zero direct "
        f"Treasury cost. The Sybil penalty is {loss:g} × split gain × total annual payouts "
        "including delivery, whoever pays. Paying nothing scores 0. ± is the 95% "
        "interval over the same seeds for every design.",
        "",
        f"*First {study.short_epochs} epochs*: the same runs read after their first "
        f"{study.short_epochs} epochs, what an interim review would see. *Tied for first*: it falls "
        "short of the first by no more than the luck of both their runs (their ± combined), so "
        "which of the two is better is not known. *Behind the best*: "
        "the most it falls short of the best design in any one scenario. *Pays off from*: the "
        f"share of these values at which its gains cover Treasury cost and the penalty with the `{score}` reactions. "
        f"*First*: how often it ranks first when every value moves by up to {ranking.SHAKE:.0%} "
        "either way.",
        "",
        f"Of {len(table) - 1} designs, {counts.get('below', 0)} show a big loss if weak, "
        f"{counts.get('overlap', 0)} are uncertain and {counts.get('above', 0)} clear the threshold. "
        f"The table shows the first {TOP} and paying nothing.",
        "",
        _table(shown),
        "",
    ]


def _outreach(study, runs, official, info):
    """Discover leaders in both outreach cases, without changing the official screen."""
    inputs = ranking.outreach_inputs(study, runs)
    inputs = {n: d for n, d in inputs.items() if n in info}
    if not inputs:
        return []
    value, loss = ranking.values(study.config)
    scores = {}
    for name, design in inputs.items():
        mean, half = ranking.score(design, value, loss)
        scores[name] = dict(mean=mean, half=half)
    ordered = [sorted(scores, key=lambda n: (-scores[n]["mean"][i], n)) for i in (0, 1)]
    ranks = [{name: i + 1 for i, name in enumerate(names)} for names in ordered]
    union = list(dict.fromkeys([*ordered[0][:10], *ordered[1][:10]]))
    locks = _lock_cases(study, runs)
    paid = official[official.scheme != BASELINE].reset_index(drop=True)
    default_rank = {name: i + 1 for i, name in enumerate(paid.scheme)}
    default = paid.set_index("scheme")

    def interval(mean, half):
        level = f"{mean / 1e6:+.2f}"
        return (
            f"{level} ± {half / 1e6:.2f}"
            if np.isfinite(half)
            else f"{level} (interval unavailable)"
        )

    rows = []
    for name in union:
        result = scores[name]
        rows.append(
            {
                "design": f"`{name}`",
                "matched seeds": inputs[name]["n"],
                "central rank": ranks[0][name],
                "central score": interval(result["mean"][0], result["half"][0]),
                "no paid outreach rank": ranks[1][name],
                "no paid outreach score": interval(result["mean"][1], result["half"][1]),
                "paired change, off − on": interval(result["mean"][2], result["half"][2]),
                "official central rank": default_rank.get(name, ""),
                "official central score": interval(
                    default.loc[name, "score"], default.loc[name, "ci"]
                )
                + (f" ({locks[name]})" if name in locks else "")
                if name in default.index
                else "",
            }
        )
    n = next(iter(inputs.values()))["n"]
    overlap = len(set(ordered[0][:10]) & set(ordered[1][:10]))
    return [
        "## Leaders with and without paid outreach",
        "",
        f"**{overlap} of the top {min(10, len(inputs))} paid designs appear in both groups.** "
        "The default ranking assumes awards make a DRep more attractive to people changing "
        "delegation. We cannot observe how much DReps would spend or how many people they "
        "would reach. Both cases allow movers to prefer active DReps.",
        "",
        f"The table includes the top ten from either case among {len(inputs)} paid designs. "
        f"Both cases use the same {n} complete seeds, paired with unpaid within each case. "
        "Scores are in millions of ADA per year. The paired change removes paid outreach "
        "within each seed. The official central columns use "
        f"{study.seeds('central')} seeds and give the default ranking. Use only the matched "
        "columns to compare the two cases. The results site lets you sort all entries.",
        "",
        _table(pd.DataFrame(rows)),
        "",
        "Paying large DReps can reinforce their advantage in attracting delegation. "
        "Excluding them can redirect that advantage. The score values the number of "
        "DRep identities needed to exceed 67% of power, even if several have one owner. "
        "The 95% intervals cover simulation noise only. Uncertainty about outreach "
        "and selection among related designs remain. Neither case has an assigned "
        "probability. Consider promising families from both for further testing.",
        "",
    ]


def _budgets(study, table, info, runs):
    """Each idea, each proposal and the leading grid rules at every budget."""
    rank = {n: i + 1 for i, n in enumerate(table.scheme)}
    locks = _lock_cases(study, runs)
    score = {
        n: _money(v) + (f" ({locks[n]})" if n in locks else "")
        for n, v in zip(table.scheme, table.score)
    }
    rules = {}
    for d in info.values():
        rules.setdefault(d.rule, []).append(d)
    best = {r: min(ds, key=lambda d: rank.get(d.name, 1e9)) for r, ds in rules.items()}
    grid = sorted(
        (r for r, d in best.items() if d.kind == "grid"), key=lambda r: rank.get(best[r].name, 1e9)
    )
    shown = [r for r, d in best.items() if d.kind != "grid"] + grid[:10]
    shown += sorted({best[r].base for r in shown if best[r].base in best} - set(shown))
    shown.sort(key=lambda r: rank.get(best[r].name, 1e9))
    budgets = study.config["designs"]["budgets_ada"]
    out = pd.DataFrame(
        {
            "best rank": [rank.get(best[r].name, "") for r in shown],
            "rule": [f"`{r}`" for r in shown],
            "idea": [best[r].idea or "grid" for r in shown],
        }
    )
    for b in budgets:
        tag = listing.budget_tag(b)
        out[f"{tag.upper()} a year"] = [score.get(f"{r}_{tag}", "") for r in shown]
    out["proposer fee, per action"] = [
        " · ".join(
            (f"{listing.budget_tag(b).upper()} + " if (b := d.scheme.budget_ada) else "")
            + f"{listing.budget_tag(d.scheme.fee_ada).upper()} {score[d.name]}"
            for d in sorted(rules[r], key=lambda d: (d.scheme.fee_ada, d.scheme.budget_ada))
            if d.scheme.fee_ada and d.name in score
        )
        for r in shown
    ]
    return [
        "## Every idea at every budget",
        "",
        "Net benefit with the `central` reactions, ADA a year, of each idea tried so far, "
        "each proposal, the ten best rules of the grid and the grid rules the ideas change, at "
        "each budget; a rule paid by a proposer fee runs at each fee instead, and one paid by "
        "both at each budget with one fee on top (`1M + 10K`). *Best rank*: the "
        "rank of its best budget in the ranking above. An idea that leads nowhere stays here, "
        "so its trade-offs can be seen.",
        "",
        _table(out),
        "",
    ]


def _rests(study, summary, few, leaders):
    """What the leaders' gains rest on: one reaction switched on at a time."""
    alone = [s for s in study.scenarios if s.endswith("_only")]
    if not alone:
        return []
    middle = study.config["ranking"]["score"]
    out = pd.DataFrame({"design": [f"`{n}`" for n in leaders]})
    for s in alone:
        view = summary[summary.scenario == s].set_index("scheme").loc[leaders]
        out[f"`{s}`"] = [_money(v) for v in _net(study, view)]
    out[f"`{middle}`"] = [_money(v) for v in _net(study, few.xs(middle, level=1).loc[leaders])]
    return [
        "## What the gains rest on",
        "",
        f"Net benefit of the {len(leaders)} leading designs with only one reaction switched on "
        "at its central strength (DReps voting more, delegators chasing yield, DReps turning "
        "pay into reach, DReps adding pledge), beside all four together. A design whose gains "
        "rest on one reaction is only as sure as that reaction. Every column is on the same "
        f"{study.config['designs']['check_seeds']} seeds, so the last differs a little from the "
        "ranking.",
        "",
        _table(out),
        "",
    ]


def _stress(study, summary, runs, leaders):
    """The leaders when one thing about the world is changed, beside the same runs without it."""
    tests, lines = stress(study), []
    for seeds in sorted({t["seeds"] for t in tests}, reverse=True):
        few = experiment.few_seeds(runs, seeds)
        out = pd.DataFrame({"design": [f"`{n}`" for n in leaders]})
        mine = [t for t in tests if t["seeds"] == seeds]
        for base in dict.fromkeys(t["base"] for t in mine):  # what they are compared with
            out[f"`{base}`"] = [_money(v) for v in _net(study, few.xs(base, level=1).loc[leaders])]
        for t in mine:
            view = summary[summary.scenario == t["name"]].set_index("scheme").loc[leaders]
            cells = [_money(v) for v in _net(study, view)]
            if t["whale"]:
                cells = [f"{c} ({w:.0%})" for c, w in zip(cells, view.whale_take)]
            out[f"`{t['name']}`"] = cells
        lines += [f"On {seeds} seeds:", ""]
        lines += [f"- `{t['name']}` (`{t['base']}` reactions): {t['label']}." for t in mine]
        lines += ["", _table(out), ""]
    if not tests:
        return []
    return [
        "## Stress tests",
        "",
        f"Net benefit of the {len(leaders)} leading designs, ADA a year, when one thing about "
        "the world is changed. The official ranking uses the central assumptions; these "
        "checks do not establish that its ordering survives other assumptions. The paid-outreach "
        "comparison above discovers leaders under both cases. In brackets: a newcomer's share of "
        "all that is paid; the ADA it pledges counts as skin in the game like any DRep's, since "
        "its value rides on how the newcomer votes. Columns of one table are on the same seeds; "
        "with so few, small differences can be luck.",
        "",
        *lines,
    ]


def forgone(study, scheme):
    """Expected annual proposals deterred under the assumed fee response."""
    return (
        study.world.action_rate
        * model.EPOCHS_PER_YEAR
        * (1 - model.proposals_made(scheme, study.params))
    )


def _fees(study, table, info, summary):
    central = summary[summary.scenario == study.config["ranking"]["score"]].set_index("scheme")
    share = pd.read_csv(study.results / experiment.STATIC).set_index("scheme").fee_share
    rows = []
    for r in table.itertuples():
        if r.scheme not in info or not (scheme := info[r.scheme].scheme).fee_ada:
            continue
        lost = forgone(study, scheme)
        payout = central.loc[r.scheme, ["annual_cost_ada_diff", "annual_cost_ada_diff_ci"]]
        mean, half = payout * share[r.scheme]
        rows.append(
            {
                "design": f"`{r.scheme}`",
                "paid by proposers incl. delivery (ADA/year, 95% interval)": (
                    f"{mean:,.0f} ± {half:,.0f}"
                ),
                "expected actions forgone / year": f"{lost:.1f}",
                "break-even loss per action (ADA)": f"{max(r.score, 0) / lost:,.0f}"
                if lost
                else "—",
            }
        )
    if not rows:
        return []
    return [
        "## Proposer fees and missing actions",
        "",
        "Proposers fund these payouts, or their part of them where a budget pays the rest. "
        "What they pay costs the Treasury nothing directly. Beside a budget, a fee also raises "
        "the score by spreading the budget over fewer votes. "
        "A fee requires a ledger change. In the model, higher fees deter more proposals. "
        "Lower fees allow more governance actions but leave a smaller reward pot. "
        "Proposers could include fees in withdrawal requests. Ratified Treasury Withdrawals "
        "accounted for 70 of 167 actions at epoch 673 (42%). The score excludes this possible "
        "pass-through and the value of deterred proposals, including non-Treasury actions. "
        "The table divides positive central scores by the expected "
        "number deterred. At this average harm per missing action the score would reach "
        "zero. Zero means the design already scores at or below zero.",
        "",
        _table(pd.DataFrame(rows)),
        "",
    ]


def _paired_stress(study, runs, leaders):
    """Change in score when a channel is removed, with within-seed uncertainty.

    Both switches leave unpaid unchanged, so the unpaid term cancels in each pair.
    """
    cases = [k for k in experiment.PAIRED_STRESS if k in set(runs.scenario)]
    if not cases:
        return []
    value, loss = ranking.values(study.config)
    facts = pd.read_csv(study.results / experiment.STATIC).set_index("scheme")
    central = study.config["ranking"]["score"]
    data = runs.set_index(["scheme", "scenario", "seed"]).sort_index()
    rows = []
    for name in leaders:
        r = facts.loc[name]
        weights = ranking._weights(
            {"treasury": 1 - r.fee_share, "split": r.split_gain}, value, loss
        )
        row = {"design": f"`{name}`"}
        for case in cases:
            changed = data.loc[(name, case), experiment.RANKED].astype(float)
            normal = data.loc[(name, central), experiment.RANKED].loc[changed.index]
            gap = (changed - normal) @ weights / 1e6
            row[case] = f"{gap.mean():+.2f} ± {1.96 * gap.sem():.2f}" if len(gap) > 1 else "—"
        rows.append(row)
    return [
        "### What changes when one effect is removed?",
        "",
        "Score change in M ADA per year against the central case on the same seeds, "
        "with a paired 95% Monte Carlo interval. Negative means the design loses value "
        "when the assumption is removed. These short tests screen for sensitivity.",
        "",
        _table(pd.DataFrame(rows)),
        "",
    ]


def _validation_summary(validation):
    """Average validation status and the newest ballot/turnout misses, with signs."""
    status = (
        "Unpaid model meets average limits."
        if validation["passed"]
        else "Unpaid model misses at least one average limit."
    )
    checks = {c["metric"]: c for c in validation["checks"]}
    latest = []
    for metric, label, unit in (
        ("ballots", "ballots", "%"),
        ("turnout", "turnout", " percentage points"),
    ):
        if metric in checks and np.isfinite(error := checks[metric]["latest"]["error"]):
            direction = "high" if error > 0 else "low" if error < 0 else "on target"
            latest.append(f"{label} {abs(error) * 100:.2f}{unit} {direction}")
    return status + (" Latest " + " and ".join(latest) + "." if latest else "")


def _diagnostics(validation):
    rows = []
    labels = {
        "participation": "Participation",
        "tau67_second_half": "DReps over 67%, second half",
        "zero_power_ballots": "Zero-power ballots per action",
    }
    for c in validation.get("diagnostics", []):
        last = c["latest"]
        rows.append(
            {
                "measure": labels.get(c["metric"], c["metric"]),
                "typical error": c["error"],
                "no change": c["no_change"],
                "latest observed": last["observed"],
                "latest simulated": last["simulated"],
                "latest error": last["error"],
            }
        )
    if not rows:
        return []
    return [
        "### Participation, second-half concentration and ballot eligibility",
        "",
        "These do not affect the pass. Participation is a share of all delegated ADA "
        "casting explicit votes. Observations exclude stranded balances the model can retain. "
        "The second-half concentration error is relative. Historical ballots require positive closing power. The final row counts simulated ballots excluded by that convention. Positive errors mean overprediction.",
        "",
        _table(pd.DataFrame(rows)),
        "",
    ]


def _facts(study, leaders):
    """What the leaders do to today's DReps, before anyone reacts."""
    path = study.results / experiment.STATIC
    if not path.exists():
        return []
    facts = pd.read_csv(path).set_index("scheme").loc[leaders]
    view = pd.DataFrame(
        {
            "design": [f"`{n}`" for n in leaders],
            "DReps paid": facts.paid_dreps.to_numpy(),
            "largest award / epoch": facts.max_award.map("{:,.0f}".format).to_numpy(),
            "to 10 best paid": facts.top10_award_share.map("{:.0%}".format).to_numpy(),
            "outsider's take": facts.newcomer_capture.map("{:.0%}".format).to_numpy(),
            "of which from splitting": facts.newcomer_extra.map("{:.0%}".format).to_numpy(),
            "insider group gain": facts.incumbent_extra.map("{:.1%}".format).to_numpy(),
            "operator gain": facts.operator_extra.map("{:.1%}".format).to_numpy(),
            "delegators paid": [
                "" if np.isnan(v) or not v else f"{v:,.0f}" for v in facts.paid_delegators
            ],
        }
    )
    size = f"{static.largest_account(study.world) / 1e6:.0f}M"
    return [
        "## What the leaders do to today's DReps",
        "",
        "Exact arithmetic on the current snapshot, no behaviour change. *To 10 best paid*: their "
        "share of the DReps' pay. *Outsider's take*: the most of the pay an outsider could take "
        f"with {size} ADA of its own, as much as the largest account holds, as one DRep or across "
        "2 to 5,000 equal DReps. *Insider group gain* includes all followers. *Operator gain* counts only "
        "the award and yield on traced self-stake. Each is the largest extra share found "
        "across all incumbents at 2, 5, 10 or 20 equal parts with full voting either way "
        "(allowing more identities can raise it; 75-part sensitivity is in `results/static.csv`). "
        "The two maxima can come from different actors. *Delegators paid* counts "
        "delegating accounts paid anything at all, one CIP-159 deposit each. "
        "`results/static.csv` has every design.",
        "",
        _table(view),
        "",
    ]


def write(study):
    _style()
    out = study.results
    figures = out / "figures"
    figures.mkdir(exist_ok=True)
    validation = json.loads((out / "calibration.json").read_text())["validation"]
    data = study.data
    now = today(study)
    budgets = ", ".join(
        listing.budget_tag(b).upper() for b in study.config["designs"]["budgets_ada"]
    )
    text = [
        "# RSS-Gov results",
        "",
        f"Method {study.config.get('method_version', '')} · Epoch {data.tip_epoch} · "
        f"{study.epochs} epochs per run. Treasury rules have annual ceilings of {budgets} ADA. "
        "Fee rules charge proposers per action and have zero direct Treasury cost. "
        "Total simulated payouts include delivery and may differ from available funding. See [the method](../METHODS.md) and "
        "[interactive results](site/index.html).",
        "",
        "## The chain today",
        "",
        f"- {now['dreps']} DReps hold voting power; {now['tau67']} of them hold over 67% of it "
        f"(effective number {now['effective_n']:.1f}).",
        f"- {now['drep_power'] / 1e9:.2f}B ADA is delegated to DReps, {now['abstain'] / 1e9:.2f}B "
        f"to always-abstain and {now['no_confidence'] / 1e9:.2f}B to always-no-confidence.",
        f"- {now['closed_actions']} governance actions have closed; {now['ballots']:,} DRep ballots.",
        f"- Accounts that funded a DRep's registration or that it declares as its payment address "
        f"hold {now['pledge'] / 1e6:.1f}M ADA in total, for {now['linked_dreps']} of "
        f"{now['dreps_with_power']} DReps. That backs **{now['backing']:.2%}** of DRep voting "
        f"power: the average vote is cast with about {1 / now['backing']:,.0f} times the voter's "
        "pledge.",
        "",
        "## How designs are compared",
        "",
        "Every design starts from the same chain snapshot, runs on the same random seeds, and "
        "pays only for explicit votes (Yes, No and Abstain count alike). Each is measured on "
        "five axes and ranked by one score, its net benefit.",
        "",
    ]
    rows = []
    for axis in study.axes:
        scale, unit = _scale(axis)
        basis, pilot = EVIDENCE.get(axis.name, ("simulated", ""))
        rows.append(
            {
                "family": axis.family,
                "measure": axis.label,
                "better": axis.better,
                "meaningful change": f"{axis.meaningful * scale:g} {unit}".strip(),
                "what the number rests on": basis,
                "how a real programme would show it": pilot,
            }
        )
    text += [
        _table(pd.DataFrame(rows)),
        "",
        "## Does the unpaid model reproduce history?",
        "",
        f"**{_validation_summary(validation)}**",
        "",
        f"The unpaid model was reconstructed at {len(validation['starts'])} past dates "
        f"(epochs {validation['starts'][0]}–{validation['starts'][-1]}) and forecast the next "
        f"{validation['epochs']} epochs ({validation['seeds']} runs). "
        + (
            "**The typical error is within its limit on every measure.**"
            if validation["passed"]
            else "**At least one typical error is over its limit; treat everything below as "
            "provisional.**"
        )
        + " No DRep has been paid on mainnet, so this tests the model without rewards. How "
        "people react to pay cannot be tested yet: it is assumed, at three strengths.",
        "",
        _table(
            pd.DataFrame(
                [
                    {
                        "measure": c["metric"],
                        "typical error": f"{c['error']:.3f}",
                        "if nothing changed": f"{c['no_change']:.3f}",
                        "limit": c["tolerance"],
                        "result": "pass" if c["passed"] else "FAIL",
                        "last three, typical": c.get("recent_three_error"),
                        "worst signed error": c.get("worst_error"),
                        "worst start": c.get("worst_start"),
                        "mean signed error": f"{c['bias']:+.3f}",
                        "inside 95% of runs": f"{c['inside']} of {len(validation['starts'])}",
                        "newest forecast": f"{c['latest']['error']:+.4f}"
                        + (" (over limit)" if abs(c["latest"]["error"]) > c["tolerance"] else ""),
                    }
                    for c in validation["checks"]
                ]
            )
        ),
        "",
        "Errors are relative, except turnout and supported_ratified (in shares). `if nothing "
        "changed` is the typical error of forecasting that each measure stays as it was. The "
        "chart is the newest forecast. The windows overlap and model choices drew on this "
        "history. Reconstruction uses today's account mix. Voting decay uses the full "
        "available history at each origin.",
        "",
    ]
    text += _diagnostics(validation)
    bands_path = out / "validation_bands.csv"
    if bands_path.exists():
        figure_validation(pd.read_csv(bands_path, index_col=0), figures / "validation.png")
        text += ["![validation](figures/validation.png)", ""]
    text += _chasing(study, out)

    runs, summary = experiment.stored(study)
    if len(summary):
        info = {d.name: d for d in study.designs()}
        table = ranking.ranking_table(study, runs)
        table = table[table.scheme.isin([*info, BASELINE])].reset_index(drop=True)
        few = experiment.few_seeds(runs, int(study.config["designs"]["check_seeds"]))
        leaders = [n for n in table.scheme if n != BASELINE][:LEADERS]
        text += _ranking(study, table, info, runs, summary)
        text += _locks(study, runs, table)
        text += _outreach(study, runs, table, info)
        text += _budgets(study, table, info, runs)
        text += _rests(study, summary, few, leaders)
        text += _stress(study, summary, runs, leaders)
        text += _paired_stress(study, runs, leaders)
        text += _facts(study, leaders)
        text += _fees(study, table, info, summary)

    text += [
        "## How to read this",
        "",
        "- The unpaid world is fitted to chain history and tested on held-out epochs. How people "
        "react to money is **assumed**: four reactions, each at low, central and high "
        "strength. A result that holds only in `high` is a hope, not a finding.",
        "- Spending is simulated. The split penalty uses a snapshot and a limited set of strategies. "
        "The score is a valuation under assumptions, not treasury income.",
        "- Pledge comes from accounts linked to a DRep on chain (the funder of its "
        "registration, its declared payment address). That misses ADA the DRep holds elsewhere and "
        "can count ADA that is not the DRep's. A real programme needs signed declarations.",
        "- A hard cap on voting power is simulated mechanically: delegators of a capped DRep "
        "are not modelled as moving away, so its cost in participation is an upper bound.",
        "- Intervals describe simulation noise. They do not cover model uncertainty or selection among designs.",
        "- Only real-world data can measure the reactions. `METHODS.md` describes how a "
        "programme could be set up to measure them.",
        "",
    ]
    path = out / "report.md"
    path.write_text("\n".join(text))
    return path
