"""Write the results site: results/site/, a folder of static pages.

    index.html     every design ranked, what each one does and what it would take
    methods.html   how it works: METHODS.md rendered, so the site never disagrees with it
    propose.html   a form for proposing a rule
    data.js        every number the pages show
    today.js       today's DReps, for the exact checks on the proposal page (checks.js)
    accounts.js    their delegating accounts; loaded only for rules that pay delegators

The folder can be opened from disk or published on any static host. Every design's numbers
come from the same runs (experiment.py); a design not simulated yet is left out.
"""

import hashlib
import json
import os
from pathlib import Path
import re

import markdown
import numpy as np
import pandas as pd

from rss_gov import designs, experiment, mechanisms, model, proposals, report, static
from rss_gov import ranking as scoring

WEB = Path(__file__).with_name("web")
PAGES = [
    "index.html",
    "propose.html",
    "site.css",
    "common.js",
    "dashboard.js",
    "propose.js",
    "checks.js",
    "ranking.js",
]
ASSET = re.compile(r'(src|href)="([\w.-]+\.(?:js|css))"')
# A diagram in METHODS.md: invisible where the file is read as plain markdown (GitHub), drawn
# inline on the site from web/figures/<name>.svg so that it follows the site's theme.
FIGURE = re.compile(r"<!--FIGURE:([a-z0-9-]+)-->")
BASELINE = experiment.BASELINE
# Per axis: plain name, the question it answers, what a change is measured in, unit, decimals.
DISPLAY = dict(
    participation=(
        "Participation", "How much delegated ADA casts a vote", "change in points", " pts", 1
    ),
    tau67=(
        "Decentralisation", "How many DReps it takes to hold 2/3 of the voting power",
        "change in DReps", "", 1,
    ),
    backing=(
        "Skin in the game", "How much of the ADA delegated to DReps is their own pledge",
        "change in points", " pts", 2,
    ),
    annual_cost_ada=("Cost", "ADA paid out each year, from a budget or from fees", "M ADA a year", "M", 1),
    split_gain=(
        "Sybil risk", "How much of the budget one actor gains by posing as many DReps",
        "% of budget", "%", 0,
    ),
)  # fmt: skip
CHANNELS = dict(
    voting_only="DReps vote more",
    yield_only="Delegators chase yield",
    reinvest_only="Awards buy reach",
    pledge_only="DReps add pledge",
)
FACTS = [
    "paid_dreps", "max_award", "top10_award_share", "newcomer_capture", "newcomer_extra",
    "newcomer_identities", "incumbent_extra", "incumbent_rank", "incumbent_parts", "power_kept",
    "paid_delegators", "fee_share",
]  # fmt: skip
EXACT = ("annual_cost_ada", "split_gain")
CHECKS = dict(
    report.LABELS,
    dreps="DReps with voting power",
    turnover="Delegation share moving per epoch",
    turnout="Turnout of active DRep power",
    supported_ratified="Supported actions ratified",
    ratified="Actions ratified",
    ballots="Ballots per action",
)


def _plain(value):
    """Numpy and pandas values as JSON types, six significant digits, NaN as null."""
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray, pd.Series, pd.Index)):
        return [_plain(v) for v in value]
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return float(f"{value:.6g}") if np.isfinite(value) else None
    return value


def _short(values, digits=4):
    """Numbers shown, not computed with: four significant digits are plenty."""
    return [float(f"{v:.{digits}g}") if np.isfinite(v) else None for v in values]


def _axes(study):
    rows = []
    for axis in study.axes:
        short, question, change, unit, digits = DISPLAY.get(
            axis.name, (axis.label, axis.label, "change", "", 2)
        )
        basis, pilot = report.EVIDENCE.get(axis.name, ("simulated", ""))
        factor, long_unit = report._scale(axis)
        rows.append(
            dict(
                name=axis.name,
                family=axis.family,
                label=axis.label,
                better=axis.better,
                short=short,
                question=question,
                change=change,
                unit=unit,
                digits=digits,
                factor=factor,
                meaningful=f"{axis.meaningful * factor:g} {long_unit}".strip(),
                threshold=axis.meaningful * factor,
                exact=axis.name in EXACT,
                basis=basis,
                pilot=pilot,
            )
        )
    return rows


def stress(study):
    """The stress tests, each as the ranked scenario it changes and what it changes, in words."""
    out = []
    for name in study.scenarios:
        if name in study.ranking_scenarios or name.endswith("_only"):
            continue
        sc, base = study.scenarios[name], report._base(study, name)
        if sc.whale_ada:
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
        out.append(dict(name=name, base=base, label=text, whale=bool(sc.whale_ada)))
    return out


def _sources(config, design):
    """Links for a design: its idea's sources, the proposer fee's where it has one, and
    CIP-50's where it counts voting power up to L times the pledge."""
    table = config.get("sources") or {}
    keys = list(design.sources) + (["cip1117", "fee", "benefit"] if design.scheme.fee_ada else [])
    keys += ["cip50"] if design.scheme.pledge_leverage else []
    return [dict(title=table[k][0], url=table[k][1]) for k in dict.fromkeys(keys) if k in table]


def build(study):
    """Everything the pages show, as one JSON-ready dictionary."""
    out = study.results
    config = study.config
    names = [a.name for a in study.axes]
    ranked = study.ranking_scenarios
    runs, summary = experiment.stored(study)
    net = scoring.designs(study, runs, summary)
    summary = summary.set_index(["scheme", "scenario"])
    simulated = set(summary.index.unique(level=0))
    listed = study.designs()
    shown = [d for d in listed if d.name in simulated and d.name in net[0]]
    facts = pd.read_csv(out / experiment.STATIC).set_index("scheme")
    score = config["ranking"]["score"]
    base = summary.loc[(BASELINE, score)]
    whales = {name for name, sc in study.scenarios.items() if sc.whale_ada}
    submitted = {p["name"]: p for p in proposals.listing(out)}
    defaults = {k: v for k, v in mechanisms.Scheme().to_dict().items() if k != "name"}

    entries = []
    for d in shown:
        s = d.scheme
        results = {}
        for scenario in summary.loc[d.name].index:
            row = summary.loc[(d.name, scenario)]
            r = dict(d=_short(row[f"{a}_diff"] for a in names))
            if scenario in ranked:
                r["c"] = _short(row[f"{a}_diff_ci"] for a in names)
            if scenario in whales:
                r["take"] = _short([row["whale_take"]], 3)[0]
            results[scenario] = r
        feasible = s.feasibility()
        entry = dict(
            name=d.name,
            rule=d.rule,
            kind=d.kind,
            idea=d.idea,
            base=d.base,
            budget=s.budget_ada,
            fee=s.fee_ada,
            fork=feasible["requires_hard_fork"],
            inputs=feasible["inputs"],  # its notes: Checks.notes in the browser
            pledge=s.reads_pledge,
            pay=summary.loc[(d.name, score), "payments"],
            marks={
                a: report._mark(
                    [summary.loc[(d.name, sc), f"{a}_verdict"] for sc in ranked]
                ).strip()
                for a in names
            },
            results=results,
            facts=facts.loc[d.name, FACTS].to_dict(),
            scheme={k: v for k, v in s.to_dict().items() if k != "name" and v != defaults[k]},
            refs=_sources(config, d),
        )
        if d.kind == "proposal" and d.rule in submitted:
            entry["proposal"] = submitted[d.rule]
        entries.append(entry)

    calibration = json.loads((out / "calibration.json").read_text())["validation"]
    checks = []
    for check in calibration["checks"]:
        scale = 1e9 if check["metric"] in ("drep_power", "abstain") else 1.0
        label = CHECKS.get(check["metric"], check["metric"].replace("_", " "))
        scaled = {k: check[k] / scale for k in ("observed", "simulated", "low", "high")}
        checks.append({**check, **scaled, "metric": label})
    bands = None
    if (out / "validation_bands.csv").exists():
        table = pd.read_csv(out / "validation_bands.csv", index_col=0)
        bands = dict(epochs=table.index, panels=[])
        for name, label in report.LABELS.items():
            scale = 1e9 if name in ("drep_power", "abstain") else 1.0
            series = {k: table[f"{name}_{k}"] / scale for k in ("observed", "mean", "low", "high")}
            bands["panels"].append(dict(label=label, **series))

    value, loss = scoring.values(config)
    whole, short = net
    upper = np.triu_indices(len(ranked) * len(scoring.COLUMNS))
    one = np.triu_indices(len(scoring.COLUMNS))

    def inputs(n):
        d = whole[n]
        row = dict(m=d["mean"].tolist(), c=_short(d["cov"][upper]), s=d["split"], t=d["treasury"])
        if n in short:
            row.update(p=short[n]["mean"][0].tolist(), pc=_short(short[n]["cov"][one]))
        return row

    site = config.get("site") or {}
    return _plain(
        dict(
            meta=dict(
                tip_epoch=study.data.tip_epoch,
                epochs=study.epochs,
                short_epochs=study.short_epochs,
                period=designs.period(config),
                epochs_per_year=model.EPOCHS_PER_YEAR,
                fee_halving=study.params.fee_halving_ada,
                treasury=study.data.treasury,
                seeds=int(config["designs"]["seeds"]),
                check_seeds=int(config["designs"]["check_seeds"]),
                budgets=config["designs"]["budgets_ada"],
                fees=config["designs"]["fees_ada"],
                L=config["designs"]["L"],
                listed=len(listed),
                scenarios=ranked,
                channels=[
                    dict(name=k, label=CHANNELS.get(k, k))
                    for k in study.scenarios
                    if k.endswith("_only")
                ],
                stress=stress(study),
                validation_passed=study.validation_passed,
                validation=calibration,
                capital=config["sybil"]["newcomer_capital_ada"],
                repository=site.get("repository"),
                built=proposals.now(),
            ),
            today=report.today(study),
            baseline={a: base[a] for a in names},
            axes=_axes(study),
            designs=entries,
            checks=checks,
            bands=bands,
            ranking=dict(
                gains=list(scoring.GAINS),
                value=value,  # ADA a year per unit of each gain, in the axis's own units
                sybil_loss=loss,
                treasury=scoring.treasury_weight(config),  # an ADA from the treasury counts as
                shake=scoring.SHAKE,
                rule=scoring.rule(config, ranked),
                floor=config["ranking"]["floor"],
                score_scenario=config["ranking"]["score"],
                designs={d.name: inputs(d.name) for d in shown},
            ),
            form=dict(fields=proposals.FIELDS, meta=proposals.META, defaults=defaults),
            proposals=list(submitted.values()),
        )
    )


def methods(path="METHODS.md"):
    """METHODS.md as HTML: (contents list, body)."""
    text = Path(path).read_text()
    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        extension_configs={"toc": {"toc_depth": "2-3", "permalink": "#"}},
    )
    body = md.convert(text).replace("<table>", '<div class="tablewrap"><table>')
    body = body.replace("</table>", "</table></div>")
    body = FIGURE.sub(
        lambda m: (
            f'<figure class="diagram">{(WEB / "figures" / f"{m[1]}.svg").read_text()}</figure>'
        ),
        body,
    )
    return md.toc, body


def _put(path, text):
    """Replace a file in one step, so no reader ever sees half of it."""
    part = path.with_name(path.name + ".part")
    part.write_text(text)
    os.replace(part, path)


def _version(text):
    return hashlib.sha256(text.encode()).hexdigest()[:10]


def _script(variable, value):
    return f"window.{variable} = {json.dumps(value, allow_nan=False, separators=(',', ':'))};\n"


def write(study, folder=None):
    """Write every page of the site; returns the folder."""
    folder = Path(folder or study.results / "site")
    folder.mkdir(parents=True, exist_ok=True)
    files = {name: (WEB / name).read_text() for name in PAGES if not name.endswith(".html")}
    files["data.js"] = _script("RSS", build(study))
    today, accounts = static.export(study)
    files["accounts.js"] = _script("RSS_ACCOUNTS", accounts)
    today["accounts"] = f"accounts.js?v={_version(files['accounts.js'])}"
    files["today.js"] = _script("RSS_TODAY", today)
    site = study.config.get("site") or {}
    toc, body = methods(site.get("methods", "METHODS.md"))
    edit = ""
    if site.get("repository"):
        url = f"{site['repository'].rstrip('/')}/edit/main/METHODS.md"
        edit = f'<a class="button" href="{url}">Suggest a change to this page</a>'
    pages = {name: (WEB / name).read_text() for name in PAGES if name.endswith(".html")}
    page = (WEB / "methods.html").read_text()
    page = page.replace("<!--TOC-->", toc).replace("<!--METHODS-->", body)
    pages["methods.html"] = page.replace("<!--EDIT-->", edit)
    # Each page asks for its scripts and styles by content hash, so a browser or a cache
    # (GitHub Pages keeps files for ten minutes) never mixes a new page with an old file.
    versions = {name: _version(text) for name, text in files.items()}
    for name, page in pages.items():
        files[name] = ASSET.sub(
            lambda m: f'{m[1]}="{m[2]}?v={versions[m[2]]}"' if m[2] in versions else m[0], page
        )
    files[".nojekyll"] = ""  # GitHub Pages: serve the files as they are
    for name, text in files.items():
        _put(folder / name, text)
    return folder
