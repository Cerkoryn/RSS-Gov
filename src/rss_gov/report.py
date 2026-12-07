"""Write results/report.md and its figures from whatever results exist."""

import dataclasses
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from rss_gov import mechanisms, proposals, ranking, search  # noqa: E402
from rss_gov.experiment import BASELINE  # noqa: E402


SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e0"
BLUE, ORANGE = "#2a78d6", "#eb6834"  # validated together for colour-vision deficiency
NEUTRAL = "#a3a19a"
LABELS = dict(
    tau67="DReps needed for 2/3 of power",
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
        "accounting; exact for a budget, follows the number of actions for a fee",
        "the programme's own books",
    ),
    split_gain=(
        "exact property of the formula on today's DReps",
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
        return 100.0, "% of budget"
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


def _stress(study, summary, axes, middle, skip=(), rows=25):
    """Scenarios outside the ranking: a wealthy newcomer, and what DReps can afford to pledge."""
    backing = next((a for a in axes if a.name == "backing"), None)
    named = set(study.config["scenarios"])
    stress = [
        s
        for s in summary.scenario.unique()
        if s in named and s not in study.ranking_scenarios and not s.endswith("_only")
    ]
    if backing is None or not stress:
        return []
    mid = summary[summary.scenario == middle].set_index("scheme")
    text = [
        "### Stress tests",
        "",
        "Scenarios outside the ranking, each the reactions of a ranked scenario (named first) "
        "with one thing changed.",
        "",
    ]
    whales = [s for s in stress if study.scenarios[s].whale_ada > 0]
    if whales:
        views = {s: summary[summary.scenario == s].set_index("scheme") for s in whales}
        value, loss = ranking.values(study.config)
        paid = mid[(mid.spent_ada > 0) & ~mid.index.isin(skip)]
        net = (
            paid[[f"{g}_diff" for g in ranking.GAINS]].to_numpy() @ np.array(value)
            - paid.annual_cost_ada_diff.to_numpy()
            - loss * paid.split_gain.to_numpy() * paid.annual_cost_ada.to_numpy()
        )
        best = pd.Series(net, index=paid.index).sort_values(ascending=False)[:rows]
        table = pd.DataFrame({"scheme": best.index})
        table[f"net benefit, `{middle}`"] = [f"{v / 1e6:+.1f}M" for v in best]
        for s, v in views.items():
            table[f"`{s}`"] = [
                f"{v.loc[n, 'whale_take']:.0%} ({v.loc[n, 'whale_pledge'] / 1e6:.0f}M"
                + (
                    f" in {v.loc[n, 'whale_dreps']:.0f}"
                    if study.scenarios[s].whale_identities > 1
                    else ""
                )
                + (f"; {v.loc[n, 'whale_power']:.0%} of power)" if "whale_power" in v else ")")
                for n in table.scheme
            ]
        split = [s for s in whales if study.scenarios[s].whale_identities > 1] or whales[-1:]
        for s in split:
            base = _base(study, s)
            before = summary[summary.scenario == base].set_index("scheme")
            table[f"DReps holding ⅔: `{base}` → `{s}`"] = [
                f"{before.loc[n, 'tau67_diff']:+.1f} → {views[s].loc[n, 'tau67_diff']:+.1f}"
                for n in table.scheme
            ]

        def who(s):
            sc = study.scenarios[s]
            want = sc.pledge_min_return if sc.whale_min_return is None else sc.whale_min_return
            split = (
                f", over as many as {sc.whale_identities} DReps" if sc.whale_identities > 1 else ""
            )
            if sc.whale_stays:
                split += f", expecting {sc.whale_stays} more epochs of pay after the programme"
            paid = int((views[s].spent_ada > 0).sum())
            hit = int((views[s].whale_take >= 0.01).sum())
            return (
                f"`{s}` {sc.whale_ada / 1e6:,.0f}M ADA wanting {want:.0%} a year{split} "
                f"(1% of the pay or more under {hit} of {paid} paid designs)"
            )

        text += [
            "A wealthy newcomer self-delegates each epoch the part of its ADA that earns the "
            "most over the return it wants on that ADA and the cost of voting on everything: "
            + "; ".join(who(s) for s in whales)
            + ". Cells are its share of all that is paid, with the ADA it self-delegates"
            + (
                " and the DReps it runs"
                if any(study.scenarios[s].whale_identities > 1 for s in whales)
                else ""
            )
            + ", and the share of all voting power its DReps hold, with what others delegate to "
            "them"
            + "; the last columns are the change against unpaid in DReps holding two thirds of "
            "the voting power without the newcomer and with it, counting its DReps as one"
            + f". The {len(table)} designs with the highest net benefit in `{middle}` (from "
            "these runs, at the ranking's values; fee variants left out):",
            "",
            _table(table) if len(table) else "(none)",
            "",
        ]
    wealth = [s for s in stress if not study.scenarios[s].whale_ada]
    if wealth:
        top = (
            mid[(mid.spent_ada > 0) & ~mid.index.isin(skip)]
            .sort_values("backing_diff", ascending=False)
            .index[:rows]
            .tolist()
        )
        table = pd.DataFrame({"scheme": top})
        for name in wealth[:1] + [middle] + wealth[1:]:
            view = summary[summary.scenario == name].set_index("scheme")
            table[f"`{name}`"] = [_value(backing, view.loc[n, "backing_diff"]) for n in top]
        text += [
            "What DReps can afford to add as pledge: "
            + "; ".join(
                f"`{s}` up to {study.scenarios[s].pledge_wealth_multiple:g}× their holdings, "
                + (
                    f"taken as at least {share:.1%} of their voting power"
                    if (share := study.scenarios[s].untraced_wealth_share)
                    else "only what can be traced"
                )
                for s in [*wealth[:1], middle, *wealth[1:]]
            )
            + f". Change in skin in the game against unpaid (points), for the {len(top)} paid "
            f"designs that raise it most in `{middle}` (fee variants left out):",
            "",
            _table(table),
            "",
        ]
    return text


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


def figure_scorecard(summary, axes, scenarios, path, names):
    """Every axis for every named scheme: change against unpaid, with its uncertainty."""
    low, central, high = (summary[summary.scenario == s].set_index("scheme") for s in scenarios)
    fig, panels = plt.subplots(2, 3, figsize=(13.5, 0.62 * len(names) + 3.0), sharey=True)
    rows = np.arange(len(names))[::-1]
    for ax in panels.flat[len(axes) :]:
        ax.axis("off")
    for ax, axis in zip(panels.flat, axes):
        scale, unit = _scale(axis)
        key = f"{axis.name}_diff"
        ax.axvline(0, color=MUTED, lw=1)
        exact = axis.name in ("annual_cost_ada", "split_gain")
        colours = []
        for name in names:
            verdicts = [frame.loc[name, f"{axis.name}_verdict"] for frame in (low, central, high)]
            mark = _mark(verdicts).strip()
            colours.append(NEUTRAL if exact else {"▲": BLUE, "▼": ORANGE}.get(mark, NEUTRAL))
        if exact:
            ax.barh(rows, central.loc[names, key] * scale, height=0.5, color=NEUTRAL)
        else:
            ax.hlines(
                rows, low.loc[names, key] * scale, high.loc[names, key] * scale,
                color=colours, alpha=0.35, lw=6, capstyle="round",
            )  # fmt: skip
            ax.errorbar(
                central.loc[names, key] * scale, rows, xerr=central.loc[names, f"{key}_ci"] * scale,
                fmt="none", ecolor=INK, elinewidth=1,
            )  # fmt: skip
            ax.scatter(
                central.loc[names, key] * scale, rows, s=46, c=colours, edgecolors=SURFACE,
                linewidths=1.5, zorder=3,
            )  # fmt: skip
        ax.set_title(f"{axis.family}: {axis.better} is better", fontsize=10)
        ax.set_xlabel(f"{axis.label}\nchange against unpaid" + (f", {unit}" if unit else ""))
        ax.grid(axis="y", visible=False)
        ax.xaxis.set_major_locator(plt.MaxNLocator(5))
        ax.set_yticks(rows)
        ax.set_yticklabels(names, color=INK)
        ax.tick_params(length=0)
    handles = [
        plt.Line2D([], [], marker="o", ls="", color=BLUE, ms=7, label="better than unpaid in every scenario"),
        plt.Line2D([], [], marker="o", ls="", color=ORANGE, ms=7, label="worse in every scenario"),
        plt.Line2D([], [], marker="o", ls="", color=NEUTRAL, ms=7, label="no meaningful or no consistent difference; exact quantities"),
    ]  # fmt: skip
    fig.legend(handles=handles, loc="lower left", ncol=3, frameon=False, bbox_to_anchor=(0.01, 0.0))
    fig.suptitle(
        "Change against unpaid on each axis. Dot: central response (line: 95% interval). "
        "Band: low to high response.",
        x=0.01, ha="left", fontsize=11.5, fontweight="bold",
    )  # fmt: skip
    fig.tight_layout(rect=(0, 0.04, 1, 0.97))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_front(front, path, named):
    """The trade-off no formula escapes: resisting splitting against spreading power."""
    fig, ax = plt.subplots(figsize=(9.6, 6.0))
    groups = (
        (front.pilot_testable, BLUE, "o", "needs only CIP-159"),
        (~front.pilot_testable, NEUTRAL, "D", "needs another hard fork"),
    )
    for mask, colour, marker, label in groups:
        part = front[mask]
        if len(part):
            ax.scatter(
                part.split_gain * 100, part.tau67_diff, s=70, color=colour, marker=marker,
                edgecolors=SURFACE, linewidths=1.8, label=label, zorder=3,
            )  # fmt: skip
    ax.axhline(0, color=MUTED, lw=1)
    top = max(front.tau67_diff.max() * 1.08, 1.0)
    ax.set_ylim(min(front.tau67_diff.min() - 1.2, -1.0), top)
    ax.set_xlim(-3, max(front.split_gain.max() * 100 + 12, 60))
    # One label per cluster of points that sit on top of each other.
    fig.canvas.draw()
    familiar = front.scheme.isin(named) & ~front.scheme.str.fullmatch(r".*_\d+m\d*")
    wanted = front[familiar | (front.best_of_its_kind & (front.tau67_diff > 2))]
    pixels = ax.transData.transform(wanted[["split_gain", "tau67_diff"]].values * [100, 1])
    clusters = []
    for name, (x, y) in sorted(zip(wanted.scheme, pixels), key=lambda item: -item[1][1]):
        for cluster in clusters:
            if abs(cluster["x"] - x) < 16 and abs(cluster["y"] - y) < 13 * (
                1 + len(cluster["names"]) / 3
            ):
                cluster["names"].append(name)
                break
        else:
            clusters.append(dict(x=x, y=y, names=[name]))
    for cluster in clusters:
        names = cluster["names"]
        lines = [", ".join(names[k : k + 3]) for k in range(0, len(names), 3)]
        ax.annotate(
            "\n".join(lines), ax.transData.inverted().transform((cluster["x"], cluster["y"])),
            xytext=(8, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK,
        )  # fmt: skip
    ax.set_xlabel("share of the budget gained by splitting one identity, % (left: harder to game)")
    ax.set_ylabel("change in DReps needed for 2/3 of voting power (up: power more spread)")
    ax.set_title(
        "Resisting splitting against spreading power: holdout seeds, mean of the scenarios"
    )
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _fee_tables(central, fees, axes, budget, scenario):
    """Each named design paid from the budget beside the same rule paid by each fee."""
    levels = sorted({row["fee_ada"] for row in fees.values()}, reverse=True)
    designs = list(dict.fromkeys(row["preset"] for row in fees.values()))
    by_fee = {(row["preset"], row["fee_ada"]): n for n, row in fees.items()}
    columns = {f"{mechanisms._ada(budget)} budget": designs}
    columns |= {
        f"{mechanisms._ada(fee)} proposer fee": [by_fee[d, fee] for d in designs] for fee in levels
    }
    cost = {
        c: f"{np.median(central.loc[names, 'annual_cost_ada']) / 1e6:.1f}M"
        for c, names in columns.items()
    }
    text = [
        "### Paid from a budget or by a proposer fee",
        "",
        "Each named design with its budget, and the same rule with no budget, paid instead by "
        f"a proposer fee kept from every governance action that closes; `{scenario}` scenario, change "
        "against unpaid. Simulated DReps react to the fee's average flow, so a fee differs "
        "from a budget by how much money it brings, how its cost varies with the number of "
        "actions, and the hard fork it needs. Median cost a year: "
        + ", ".join(f"{c} {v}" for c, v in cost.items())
        + ".",
        "",
    ]
    for axis in [a for a in axes if a.name in ("participation", "tau67", "backing")]:
        table = pd.DataFrame({"scheme": designs})
        for column, names in columns.items():
            table[column] = [_value(axis, central.loc[n, f"{axis.name}_diff"]) for n in names]
        unit = _scale(axis)[1] or "DReps"
        text += [f"{axis.family}: change in {axis.label} ({unit})", "", _table(table), ""]
    return text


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


def _cells(frame, axis, marks=None):
    """Change against unpaid, ± its 95% interval, with a verdict mark."""
    scale = _scale(axis)[0]
    digits = 2 if axis.name == "backing" else 1
    out = []
    for i, (diff, half) in enumerate(
        zip(frame[f"{axis.name}_diff"], frame[f"{axis.name}_diff_ci"])
    ):
        if axis.name in ("annual_cost_ada", "split_gain"):
            out.append(_value(axis, diff))
            continue
        text = _value(axis, diff)
        if not np.isnan(half):
            text += f" ± {half * scale:.{digits}f}"
        out.append(text + (marks[i] if marks is not None else ""))
    return out


def _design_tables(part, axes, scenarios):
    """Two tables for a set of designs: every axis, then the main axes by scenario."""
    part = part.reset_index(drop=True)
    table = pd.DataFrame({"scheme": part.scheme, "rule": part.rule})
    for axis in axes:
        marks = [{1: " ▲", -1: " ▼"}.get(int(v), "") for v in part[f"{axis.name}_robust"]]
        table[axis.family] = _cells(part, axis, marks)
    by_scenario = pd.DataFrame({"scheme": part.scheme})
    for axis in [a for a in axes if a.name in ("participation", "tau67")]:
        for scenario in scenarios:
            by_scenario[f"{axis.family} ({scenario})"] = [
                _value(axis, v) for v in part[f"{axis.name}_diff_{scenario}"]
            ]
    return [_table(table), "", "By response scenario:", "", _table(by_scenario), ""]


def _ranking(study, out, front):
    """Every design on the holdout seeds ranked by net benefit over a year at the values in
    config.yaml."""
    scenarios = study.ranking_scenarios
    value, loss = ranking.values(study.config)
    rule = ranking.rule(study.config, scenarios)
    score = study.config["ranking"]["score"]
    floor = study.config["ranking"]["floor"]
    year = ranking.epochs(study.config)
    holdout = pd.read_parquet(out / "search_holdout_runs.parquet")
    designs, short = ranking.designs(study, holdout)
    # the finalists were judged on the holdout; the rest of the experiment's designs on its seeds
    info = front.set_index("scheme")[["rule", "pilot_testable", "breaks"]]
    summary = pd.read_csv(out / "experiment_summary.csv").set_index(["scheme", "scenario"])
    guard = study.config["guardrails"]
    rows = {}
    for scheme in study.schemes(mechanisms.experiment_rows(study.config)):
        if scheme.name in designs and scheme.name not in info.index:
            worst = {
                a.name: min(
                    int(summary.loc[(scheme.name, s), f"{a.name}_verdict"]) for s in scenarios
                )
                for a in study.axes
            }
            rows[scheme.name] = dict(
                rule=scheme.label(),
                pilot_testable=scheme.feasibility()["pilot_testable"],
                breaks=search.breaks(worst, study.axes, guard),
            )
    info = pd.concat([info, pd.DataFrame.from_dict(rows, orient="index")])
    fork = {n for n in designs if not info.pilot_testable.get(n, True)}
    # designs that need another hard fork are ranked apart, as on the site's default view
    pilot = ranking.table(
        {n: d for n, d in designs.items() if n not in fork}, value, loss, scenarios, rule, short
    )
    pilot["short_rank"] = pilot.short.rank(ascending=False, method="min")
    months = study.epochs
    money = lambda v: f"{v / 1e6:+.1f}M"  # noqa: E731
    rows = pd.concat([pilot.head(15), pilot[pilot.scheme == BASELINE]]).drop_duplicates("scheme")
    shown = pd.DataFrame(
        {
            "rank": rows.index + 1,
            "scheme": ["paying nothing" if n == BASELINE else n for n in rows.scheme],
            "rule": [info.rule.get(n, "") for n in rows.scheme],
            f"net benefit, `{score}`": [
                f"{money(v)} ± {h / 1e6:.1f}M" for v, h in zip(rows.score, rows.ci)
            ],
            **{f"`{s}`": [money(v) for v in rows[s]] for s in scenarios if s != score},
            f"over {months} epochs": [
                "" if np.isnan(v) else f"{money(v)} ± {h / 1e6:.1f}M"
                for v, h in zip(rows.short, rows.short_ci)
            ],
            f"rank over {months}": ["" if np.isnan(v) else f"{v:.0f}" for v in rows.short_rank],
            "behind the best": [f"{v / 1e6:.1f}M" for v in rows.behind],
            "pays off from": [
                "" if np.isnan(v) else "never" if np.isinf(v) else f"{v:.2f}×"
                for v in rows.worth_from
            ],
            f"first, values ±{ranking.SHAKE:.0%}": [f"{v:.0%}" for v in rows.first],
            "gives up": [info.breaks.get(n, "") or "" for n in rows.scheme],
        }
    )
    worth = study.config["ranking"]["value"]
    inside = int(pilot.floor.sum()) - 1
    text = [
        "## Ranking by net benefit",
        "",
        "One score per design: what its gains are worth at the values in `config.yaml` "
        "(`ranking`), minus its cost and what one actor could take by splitting into many "
        f"DReps, in ADA a year, with the `{score}` reactions, over {year} epochs (a year) of "
        "paying at the programme's rate: pledge, delegation and registrations take time to "
        "move, and a programme worth trying is one worth keeping. An average over the reactions "
        "would mostly be what the strongest give. With the weakest reactions "
        f"(`{floor['scenario']}`) a design may lose at most {floor['cost_share']:.0%} of its "
        "yearly cost; designs that lose more are ranked after all that do not. The values are "
        "judgements, not measurements: "
        f"{worth['participation']['ada'] / 1e6:g}M ADA a year for 1 point of participation, "
        f"{worth['tau67']['ada'] / 1e6:g}M for 1 more DRep holding two thirds of the power, "
        f"{worth['backing']['ada'] / 1e6:g}M for 1 point of pledge backing; ADA lost to "
        f"splitting counts {loss:g}× on top of the cost. Paying nothing scores 0. Every design "
        "is scored on the same holdout seeds; ± is the 95% interval.",
        "",
        f"*Over {months} epochs*: the same design over the programme's six months with the "
        f"`{score}` reactions, what a first programme would show by its end, and its rank "
        "there. *Behind the best*: the most it falls short of the best design in any one "
        "scenario. *Pays off from*: the share of these values at which its gains cover its cost "
        f"with the `{score}` reactions. *First*: how often it ranks first when every value moves "
        f"by up to {ranking.SHAKE:.0%} either way. *Gives up*: the guardrail it crosses.",
        "",
        f"Designs that need only CIP-159 ({len(pilot) - 1} designs: the experiment's and the "
        f"search's finalists; {inside} inside the floor), the top 15:",
        "",
        _table(shown),
        "",
    ]
    least = pilot[pilot.floor].loc[lambda f: f.behind.idxmin()]
    text.append(
        f"- Smallest shortfall in any scenario, inside the floor: `{least.scheme}`, never more "
        f"than {least.behind / 1e6:.1f}M ADA a year behind the best."
    )
    ran = pilot[(pilot.scheme != BASELINE) & pilot.short.notna()]
    if len(ran):
        best_short = ran.sort_values("short", ascending=False).iloc[0]
        text.append(
            f"- Best over the programme's {months} epochs: `{best_short.scheme}`, "
            f"{money(best_short.short)} ADA a year (rank "
            f"{pilot.index[pilot.scheme == best_short.scheme][0] + 1} over a year)."
        )
    if fork:
        others = ranking.table({n: designs[n] for n in fork}, value, loss, scenarios, rule)
        best = others[others.scheme != BASELINE].iloc[0]
        text.append(
            f"- Best design that needs another hard fork: `{best.scheme}`, "
            f"{money(best.score)} ADA a year."
        )
    return [*text, ""]


def _shortlist(study, out):
    """The leading designs again on fresh seeds and under other assumptions."""
    from rss_gov import shortlist

    table = shortlist.stored(study)
    if table is None:
        return []
    config = study.config["shortlist"]
    money = lambda v: f"{v / 1e6:+.1f}M"  # noqa: E731
    robust = shortlist.robust(table, study.config)
    wide = table.pivot(index="scheme", columns="check", values="net")
    rank = table.pivot(index="scheme", columns="check", values="rank")
    alone = [c for c in config["scenarios"] if c.endswith("_only")]
    whole = [c for c in wide.columns if c not in alone]
    order = [c[0] for c in shortlist.checks(study.config) if c[0] in whole]
    names = [n for n in robust.index if n != BASELINE]
    shown = pd.DataFrame(
        {
            "scheme": names,
            **{
                f"`{c}`": [f"{money(wide.loc[n, c])} ({rank.loc[n, c]:.0f})" for n in names]
                for c in order
            },
            "worst rank": [f"{robust.loc[n, 'worst_rank']:.0f}" for n in names],
        }
    )
    parts = pd.DataFrame(
        {"scheme": names, **{f"`{c}`": [money(wide.loc[n, c]) for n in names] for c in alone}}
    )
    variants = ", ".join(
        f"`{v}` ({', '.join(f'{k} {x:g}' for k, x in {**over, **over.get('scenario', {})}.items() if k != 'scenario')})"
        for v, over in config["variants"].items()
    )
    return [
        "## The leading designs, checked again",
        "",
        f"The {len(names)} best designs inside the floor that need only CIP-159 and beat "
        f"paying nothing, simulated again on {config['seeds']} seeds no earlier step used, "
        "each over a year as ranked: "
        "with each reaction strength and with the `central` reactions under other assumptions "
        f"about behaviour ({variants}). Net benefit in ADA a year at the ranking's values, "
        "with the design's rank among these and paying nothing in brackets; *worst rank* is "
        "its lowest rank in any of these checks but `high`, which is the upside. A design "
        "that leads only in the model the search was tuned in falls here.",
        "",
        _table(shown),
        "",
        "What the gains rest on: net benefit with only one reaction switched on at its central "
        "strength (voting, delegators chasing yield, DReps turning pay into reach, DReps adding "
        "pledge). A design whose gains rest on one reaction is only as sure as that reaction.",
        "",
        _table(parts),
        "",
    ]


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
        "(10th to 90th percentile): the estimate holds within that range. Pool delegation is "
        "chosen for yield, DRep delegation mostly for other reasons, so for DReps these are "
        "likely upper bounds. The scenarios follow the choice of pool (`high` at it, `central` "
        "half, `low` a quarter; METHODS.md); the leading designs are also checked with yield "
        "chased as readily as delegators leave a pool (`central@leaving_2`).",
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


def write(study):
    _style()
    out = study.results
    figures = out / "figures"
    figures.mkdir(exist_ok=True)
    axes = study.axes
    ranking = study.ranking_scenarios
    calibration = json.loads((out / "calibration.json").read_text())
    validation = calibration["validation"]
    data = study.data
    now = today(study)
    text = [
        "# RSS-Gov results",
        "",
        f"Chain data to epoch {data.tip_epoch}. Default programme: "
        f"{study.budget:,.0f} ADA over {study.epochs} epochs. "
        "Regenerate with `rss-gov all`; method in `METHODS.md`. Interactive charts: "
        "`site/index.html` in this folder.",
        "",
        "## The chain today",
        "",
        f"- {now['dreps']} DReps hold voting power; {now['tau67']} of them hold two thirds of it "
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
        "## How schemes are compared",
        "",
        "Every scheme starts from the same chain snapshot, runs on the same random seeds, and "
        "pays only for explicit votes (Yes, No and Abstain count alike). Named schemes get the "
        "same budget. Each is then measured on one axis per objective family; nothing is "
        "folded into a single score.",
        "",
    ]
    rows = []
    for axis in axes:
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
        "A change smaller than `meaningful change` counts as no difference even when it is "
        "statistically clear. Marks in the tables: ▲ better than unpaid in every response "
        "scenario, ▼ worse in every one, △ / ▽ better / worse in some. No mark: no meaningful "
        "difference.",
        "",
        "## Does the unpaid model reproduce history?",
        "",
        f"Fitted on epochs {validation['start'] - (validation['end'] - validation['start']) + 1}"
        f"–{validation['start']}, started from the observed state at epoch {validation['start']}, "
        f"and compared with epochs {validation['start'] + 1}–{validation['end']} "
        f"({validation['seeds']} runs). "
        + (
            "**Every gated check passed.**"
            if validation["passed"]
            else "**At least one gated check failed; treat everything below as provisional.**"
        ),
        "",
    ]
    checks = pd.DataFrame(validation["checks"])
    for name in ("drep_power", "abstain"):  # show voting power in billions of ADA
        mask = checks.metric == name
        checks.loc[mask, ["observed", "simulated", "low", "high"]] /= 1e9
        checks.loc[mask, "metric"] = f"{name} (B ADA)"
    checks["result"] = [
        "context" if not g else "pass" if p else "FAIL" for g, p in zip(checks.gated, checks.passed)
    ]
    columns = ["metric", "observed", "simulated", "low", "high", "error", "kind", "tolerance"]
    text += [
        _table(
            checks[columns + ["result"]],
            {c: "{:,.3f}" for c in ("observed", "simulated", "low", "high")} | {"error": "{:+.3f}"},
        ),
        "",
        "`error` is relative unless `kind` says absolute. `context` rows depend on which "
        "proposals get submitted, which the model takes from history rather than predicts.",
        "",
    ]
    bands_path = out / "validation_bands.csv"
    if bands_path.exists():
        figure_validation(pd.read_csv(bands_path, index_col=0), figures / "validation.png")
        text += ["![validation](figures/validation.png)", ""]
    text += _chasing(study, out)

    static_path = out / "static.csv"
    if static_path.exists():
        static = pd.read_csv(static_path)
        view = pd.DataFrame(
            {
                "scheme": static.scheme,
                "rule": static.rule,
                "DReps paid": static.paid_dreps,
                "largest award / epoch": static.max_award.map("{:,.0f}".format),
                "to 10 largest": static.top10_award_share.map("{:.0%}".format),
                "outsider's take": static.newcomer_capture.map("{:.0%}".format),
                "of which from splitting": static.newcomer_extra.map("{:.0%}".format),
                "insider split gain": static.incumbent_extra.map("{:.0%}".format),
                "voting power kept": static.power_kept.map("{:.0%}".format),
                "delegators paid": [
                    "" if np.isnan(v) or not v else f"{v:,.0f}" for v in static.paid_delegators
                ],
            }
        )
        capital = study.config["sybil"]["newcomer_capital_ada"]
        text += [
            "## What each formula does to today's DReps (no behaviour change)",
            "",
            "Exact arithmetic on the current snapshot. `outsider's take` is the share of the "
            f"budget an outsider gets by bringing {capital:,.0f} ADA and voting on everything, "
            "using as many fake DReps as pays best; the next column is how much of that comes "
            "from splitting rather than from simply taking part. `insider split gain` is the "
            "most any existing DRep adds by splitting into 2–20 DReps with its delegators "
            "following (an upper bound: delegators may not follow). The Sybil axis is the larger "
            "of the two splitting gains. `delegators paid` counts the delegating accounts that "
            "would be paid anything at all: each gets a CIP-159 direct deposit, however small.",
            "",
            _table(view[static.paid_dreps > 0]),
            "",
        ]

    summary_path = out / "experiment_summary.csv"
    if summary_path.exists():
        summary = pd.read_csv(summary_path)
        middle = ranking[len(ranking) // 2]  # the central response
        base = summary[(summary.scheme == BASELINE) & (summary.scenario == middle)].iloc[0]
        variations = {  # config rows that start from a named design and change a setting
            row["name"]: row
            for row in study.config["experiment"]["schemes"]
            if isinstance(row, dict) and row.get("preset") and row["name"] != row["preset"]
        }
        fees = {  # the named designs paid by a fee instead (`experiment.fees_ada`)
            row["name"]: row
            for row in mechanisms.experiment_rows(study.config)[
                len(study.config["experiment"]["schemes"]) :
            ]
        }
        names = [
            n
            for n in summary.scheme.unique()
            if n != BASELINE and n not in variations and n not in fees
        ]
        by_scenario = {s: summary[summary.scenario == s].set_index("scheme") for s in ranking}
        central = by_scenario[middle].loc[names].reset_index()
        text += [
            "## Scorecard: named schemes at the same budget",
            "",
            f"{int(base.seeds)} seeds per scheme and scenario. Unpaid baseline: "
            + "; ".join(
                f"{a.label} {_value(a, base[a.name], signed=False)}"
                + (" points" if a.name in SHARES else "")
                for a in axes
                if a.name not in ("annual_cost_ada", "split_gain")
            )
            + f". Cells are the change against unpaid in the `{middle}` scenario ± 95%; the marks "
            "use all of " + ", ".join(f"`{s}`" for s in ranking) + ".",
            "",
        ]
        table = pd.DataFrame({"scheme": names})
        for axis in axes:
            marks = [
                _mark([by_scenario[s].loc[n, f"{axis.name}_verdict"] for s in ranking])
                for n in names
            ]
            table[f"{axis.family} ({_scale(axis)[1] or 'DReps'})"] = _cells(central, axis, marks)
        text += [_table(table), ""]
        figure_scorecard(summary, axes, ranking, figures / "scorecard.png", names)
        text += ["![scorecard](figures/scorecard.png)", ""]

        channels = [s for s in study.scenarios if s.endswith("_only")]
        if channels:
            text += [
                "### Which assumption each result rests on",
                "",
                "Each column switches on one response channel at its central strength and leaves "
                "the others off. A scheme whose result comes from one channel stands or falls "
                "with that assumption. With every channel off, paying changes nothing "
                "(a hard cap on voting power excepted).",
                "",
            ]
            for axis in [a for a in axes if a.name in ("participation", "tau67", "backing")]:
                table = pd.DataFrame({"scheme": names})
                for scenario in channels + [middle]:
                    view = summary[summary.scenario == scenario].set_index("scheme")
                    table[scenario.replace("_only", " only")] = [
                        _value(axis, view.loc[n, f"{axis.name}_diff"]) for n in names
                    ]
                unit = _scale(axis)[1] or "DReps"
                text += [
                    f"{axis.family}: change in {axis.label} ({unit})",
                    "",
                    _table(table),
                    "",
                ]

        text += _stress(study, summary, axes, middle, skip=set(fees))

        if variations:
            steps = by_scenario[middle].loc[list(variations)]
            rules = {s.name: s.to_dict() for s in study.schemes(list(variations.values()))}
            table = pd.DataFrame({"scheme": steps.index})
            table["varies"] = [
                f"`{row['preset']}`: "
                + ", ".join(
                    proposals.tag(k, rules[n][k]) for k in row if k not in ("name", "preset")
                )
                for n, row in variations.items()
            ]
            cost = steps.annual_cost_ada.values
            table["cost a year"] = [f"{c / 1e6:.1f}M" for c in cost]
            if data.treasury:
                table["cost ÷ treasury"] = [f"{c / data.treasury:.2%}" for c in cost]
            for axis in [a for a in axes if a.name in ("participation", "tau67")]:
                table[axis.family] = _cells(steps.reset_index(), axis)
            gain = steps.participation_diff.values * 100
            table["ADA a year per point of participation"] = [
                f"{c / g:,.0f}" if g > 0 else "" for c, g in zip(cost, gain)
            ]
            text += [
                "### Variations of named designs",
                "",
                f"Named designs with a setting changed, `{middle}` scenario; compare each with its "
                "named design in the scorecard. The response to a reward is assumed to grow with "
                "its logarithm, so a bigger budget buys less than proportionally more.",
                "",
                _table(table),
                "",
            ]

        if fees:
            text += _fee_tables(by_scenario[middle], fees, axes, study.budget, middle)

    if (out / "search_holdout_runs.parquet").exists():
        from rss_gov import search as search_module

        search_module.rejudge(study, log=lambda *_: None)  # applies the current guardrails
        front = pd.read_csv(out / "search_front.csv").fillna({"breaks": ""})
        search = json.loads((out / "search.json").read_text())
        low, high = search["hypervolume_ci"]
        gain_low, gain_high = search["search_gain_ci"]
        text += [
            "## Search over the scheme family",
            "",
            f"{search['history'][-1]['evaluated']} designs simulated over "
            f"{len(search['history']) - 1} generations, with the budget as one of the searched "
            f"parameters. The finalists were re-run on {search['holdout_seeds']} seeds the search "
            "never saw; all numbers here are from those seeds, averaged over "
            + ", ".join(f"`{s}`" for s in search["scenarios"])
            + ". Marks: ▲ better than unpaid in every scenario, ▼ worse in at least one.",
            "",
            f"- {len(search['front'])} of {len(front)} finalists are unbeaten: no other design is "
            f"at least as good on all {len(axes)} axes.",
            "- Guardrail: no axis other than cost and Sybil resistance may be worse than unpaid "
            "in any scenario; those two are exact trade-offs, weighed on the front like the "
            f"others. **{int(front.acceptable.sum())} of {len(front)} finalists stay inside it.**",
            f"- Hypervolume of the front (progress measure, in the units of `axes.scale`): "
            f"**{search['hypervolume']:.5f}** (95% {low:.5f}–{high:.5f}); unpaid alone "
            f"{search['hypervolume_unpaid']:.5f}. The search adds **{search['search_gain']:.5f}** "
            f"over the named schemes (95% {gain_low:.5f}–{gain_high:.5f})."
            + ("" if gain_low > 0 else " The interval includes zero: no clear gain."),
            "",
        ]
        shortlist = front[front.shortlist]
        if len(shortlist):
            text += ["### Shortlist: inside every guardrail and unbeaten", ""]
            text += _design_tables(shortlist, axes, search["scenarios"])
        else:
            text += [
                "No design is free of a downside. The tables below therefore group the "
                "unbeaten designs by the downside they accept, which is the choice a "
                "programme has to make.",
                "",
            ]
        best = front[front.best_of_its_kind & ~front.acceptable]
        groups = sorted(
            best.groupby(["pilot_testable", "breaks"], sort=False),
            key=lambda item: (not item[0][0], item[0][1].count(","), item[0][1]),
        )
        for (pilot, breaks), part in groups:
            part = part.assign(split=part.split_gain.round(2)).sort_values(
                ["split", "participation_diff"], ascending=[True, False]
            )
            title = f"### Accepting a cost in {breaks}" + (
                "" if pilot else " (needs another hard fork)"
            )
            note = f"{len(part)} unbeaten among the finalists that give up exactly this"
            if len(part) > 10:
                note += "; the 10 that are hardest to game by splitting are shown"
            text += [title, "", note + ".", ""]
            text += _design_tables(part.head(10), axes, search["scenarios"])
        named = front[front.scheme.isin(search_module.named(study))]
        table = pd.DataFrame(
            {
                "scheme": named.scheme.values,
                "gives up": [b or "nothing" for b in named.breaks],
                "unbeaten among designs giving up the same": named.best_of_its_kind.values,
            }
        )
        text += [
            "### Where the named schemes end up",
            "",
            _table(table),
            "",
            "The guardrails are judgement calls in `config.yaml`. Moving one and running "
            "`rss-gov report` regroups these tables without simulating anything.",
            "",
        ]
        figure_front(front, figures / "front.png", search_module.named(study))
        text += ["![front](figures/front.png)", ""]
        text += _ranking(study, out, front)
        text += _shortlist(study, out)

    text += [
        "## How to read this",
        "",
        "- The unpaid world is fitted to chain history and tested on held-out epochs. How people "
        "react to money is **assumed**: four response channels, each at low, central and high "
        "strength. A result that holds only in `high` is a hope, not a finding.",
        "- Cost and the gain from splitting are exact for a given formula. The other axes "
        "are conditional on the response assumptions.",
        "- Pledge comes from accounts linked to a DRep on chain (the funder of its "
        "registration, its declared payment address). That misses ADA the DRep holds elsewhere and "
        "can count ADA that is not the DRep's. A real programme needs signed declarations.",
        "- A hard cap on voting power is simulated mechanically: delegators of a capped DRep "
        "are not modelled as moving away, so its cost in participation is an upper bound.",
        "- Differences smaller than their ± are not differences.",
        "- Only real-world data can measure the responses. `METHODS.md` describes how a "
        "programme could be set up to measure them.",
        "",
    ]
    path = out / "report.md"
    path.write_text("\n".join(text))
    return path
