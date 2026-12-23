"""Write the results site: results/site/, a folder of static pages.

    index.html     Pareto frontiers, five measures and the adjustable ranking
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
    "favicon.svg",
    "site.css",
    "common.js",
    "community.js",
    "ja.js",
    "approvals.js",
    "approvals-LICENSE.txt",
    "dashboard.js",
    "frontier.js",
    "inter-LICENSE.txt",
    "propose.js",
    "checks.js",
    "ranking.js",
]
ASSET = re.compile(r'(src|href)="([\w.-]+\.(?:js|css|svg))"')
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
        "Decentralisation", "How many DReps it takes to hold over 67% of the voting power",
        "change in DReps", "", 1,
    ),
    backing=(
        "Skin in the game", "How much of the ADA delegated to DReps is their own pledge",
        "change in points", " pts", 2,
    ),
    annual_cost_ada=("Treasury cost", "Annual Treasury spending including delivery, in ADA", "M ADA a year", "M", 3),
    split_gain=(
        "Sybil risk", "Largest extra group share in the tested splits",
        "extra share in pp", " pp", 1,
    ),
)  # fmt: skip
CHANNELS = dict(
    voting_only="DReps vote more",
    yield_only="Delegators chase yield",
    reinvest_only="Promotion attracts delegators",
    pledge_only="DReps add pledge",
)
FACTS = [
    "paid_dreps", "max_award", "top10_award_share", "newcomer_capture",
    "newcomer_extra", "newcomer_identities", "incumbent_extra", "incumbent_rank", "incumbent_parts", "power_kept",
    "paid_delegators", "fee_share", "operator_extra", "operator_rank", "operator_parts",
    "self_move_extra", "self_move_rank", "self_move_base_share", "self_move_split_share",
    "self_shed_extra", "incumbent_cash_gain_ada", "operator_cash_gain_ada",
    "reference_spend_ada", "split75_extra", "annual_budget_ceiling_ada", "annual_snapshot_cost_ada",
]  # fmt: skip
EXACT = ("split_gain",)
CHECKS = dict(
    report.LABELS,
    dreps="DReps with voting power",
    turnover="Delegation share moving per epoch",
    turnout="Turnout of active DRep power",
    supported_ratified="Supported actions ratified",
    ballots="Ballots per action",
)


def _plain(value):
    """Keep ten significant digits for reranking in ADA, and write NaN as null."""
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray, pd.Series, pd.Index)):
        return [_plain(v) for v in value]
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return float(f"{value:.10g}") if np.isfinite(value) else None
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


def _sources(config, design):
    """Links for a design: its idea's sources, the proposer fee's where it has one, and
    CIP-50's where it counts voting power up to L times the pledge."""
    table = config.get("sources") or {}
    keys = list(design.sources) + (["cip1117", "fee", "benefit"] if design.scheme.fee_ada else [])
    keys += ["cip50"] if design.scheme.pledge_leverage else []
    return [dict(title=table[k][0], url=table[k][1]) for k in dict.fromkeys(keys) if k in table]


# Freeze each ballot's resolved settings, including name and funding.
# Never infer neutral values from new defaults. Register only additions that
# provably leave earlier rules unchanged at that value. A changed interpretation
# of an existing rule must use a new version, even with identical settings.
_BALLOT_V1 = frozenset(
    """name budget_ada fee_ada alpha cap_ada k_exclude skip_share top_weight n_pay
    min_paid roll_down min_power_ada min_share min_delegators min_pledge_ada
    activity_gate rationale_bonus basis equal_share per_vote_ada max_award_share
    delegator_share delegator_mode delegator_alpha delegator_k_exclude
    delegator_yield_cap pledge_leverage hard_cap pledge_rate pledge_hold_epochs""".split()
)
# What each later version added, with the value that leaves earlier rules unchanged.
_BALLOT_ADDED = {
    2: {"redistribute_cap": False},
    3: {"power_share": 0.0},
    4: dict(
        fee_tops_up=False,
        base_per_vote_ada=0.0,
        base_n_pay=0,
        base_max_share=1.0,
        pledge_pot_rate=0.0,
    ),
    5: {"lock_above_ada": 0.0},
}
_BALLOT_NEUTRAL = {k: v for added in _BALLOT_ADDED.values() for k, v in added.items()}


def _vote_id(s):
    settings = s.to_dict()
    used = [v for v, new in _BALLOT_ADDED.items() if any(settings[k] != new[k] for k in new)]
    return _ballot_id(settings, version=max(used, default=1))


def _ballot_id(settings, *, version=1):
    fields = _BALLOT_V1.union(*(new for v, new in _BALLOT_ADDED.items() if v <= version))
    extra = settings.keys() - fields
    if not fields <= settings.keys() or any(
        k not in _BALLOT_NEUTRAL or settings[k] != _BALLOT_NEUTRAL[k] for k in extra
    ):
        raise ValueError("Review changed ballot fields and assign a new version")
    settings = {k: settings[k] for k in fields}
    payload = settings if version == 1 else {"version": version, "settings": settings}
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    return f"{settings['name']}@{digest[:32]}"


def _treasury_costs(summary, axis):
    """On the pages the cost axis is what the Treasury pays; everything paid is shown as `payout`."""
    for suffix in ("diff", "diff_ci"):
        column = f"annual_cost_ada_{suffix}"
        summary[f"payout_{suffix}"] = summary[column]
        summary[column] = summary[f"treasury_cost_ada_{suffix}"]
    summary["annual_cost_ada_verdict"] = [
        axis.verdict(mean, half)
        for mean, half in zip(summary.annual_cost_ada_diff, summary.annual_cost_ada_diff_ci)
    ]


def build(study):
    """Everything the pages show, as one JSON-ready dictionary."""
    out = study.results
    config = study.config
    names = [a.name for a in study.axes]
    ranked = study.ranking_scenarios
    runs, summary = experiment.stored(study)
    whole, short = scoring.designs(study, runs)
    outreach = scoring.outreach_inputs(study, runs)
    locks = scoring.lock_inputs(study, runs)
    fees = scoring.paid_by_proposers(study, runs)
    tests = report.stress(study)
    few = {
        n: experiment.few_seeds(runs, n)
        for n in sorted({int(config["designs"]["check_seeds"])} | {t["seeds"] for t in tests})
    }
    ranking_axes = [f"{a}_diff" for a in scoring.COLUMNS]
    facts = pd.read_csv(out / experiment.STATIC).set_index("scheme")
    _treasury_costs(summary, next(a for a in study.axes if a.name == "annual_cost_ada"))
    summary = scoring.official(study, summary)
    summary = summary.set_index(["scheme", "scenario"])
    simulated = set(summary.index.unique(level=0))
    listed = study.designs()
    shown = [d for d in listed if d.name in simulated and d.name in whole]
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
            r = dict(d=_short((row[f"{a}_diff"] for a in names), 6))
            if scenario in ranked:
                r["c"] = _short((row[f"{a}_diff_ci"] for a in names), 6)
            if s.fee_ada:
                r["payout"], r["payoutCi"] = _short([row.payout_diff, row.payout_diff_ci], 6)
                if scenario in ranked:
                    r["fees"] = _short(fees[d.name, scenario], 6)
            if scenario in whales:
                r["take"] = _short([row["whale_take"]], 3)[0]
            results[scenario] = r
        feasible = s.feasibility()
        # A different rule or funding level must never inherit an old approval.
        entry = dict(
            name=d.name,
            voteId=_vote_id(s),
            rule=d.rule,
            kind=d.kind,
            idea=d.idea,
            base=d.base,
            budget=s.budget_ada,
            fee=s.fee_ada or 0,  # some rule files say false; the pages format a number
            forgone=facts.forgone_actions[d.name],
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
            # the ranked scenarios on as few seeds as the others get: gains, then costs
            few={
                n: {sc: _short(f.loc[(d.name, sc), ranking_axes], 6) for sc in ranked}
                for n, f in few.items()
            },
            facts=facts.loc[d.name, FACTS].to_dict(),
            scheme={k: v for k, v in s.to_dict().items() if k != "name" and v != defaults[k]},
            refs=_sources(config, d),
        )
        if d.kind == "proposal" and d.rule in submitted:
            entry["proposal"] = submitted[d.rule]
        entries.append(entry)

    calibration = json.loads((out / "calibration.json").read_text())["validation"]
    checks = [{**c, "metric": CHECKS[c["metric"]]} for c in calibration.pop("checks")]
    bands = None
    if (out / "validation_bands.csv").exists():
        table = pd.read_csv(out / "validation_bands.csv", index_col=0)
        bands = dict(epochs=table.index, panels=[])
        for name, label in report.LABELS.items():
            scale = 1e9 if name in ("drep_power", "abstain") else 1.0
            series = {k: table[f"{name}_{k}"] / scale for k in ("observed", "mean", "low", "high")}
            bands["panels"].append(dict(label=label, **series))

    value, loss = scoring.values(config)
    upper = np.triu_indices(len(scoring.COLUMNS))

    def spread(design):
        return [cov[upper] for cov in design["cov"]]

    def inputs(n):
        d = whole[n]
        row = dict(m=d["mean"].tolist(), c=spread(d), s=d["split"])
        if d["forgone"]:
            row["f"] = d["forgone"]
        if n in short:
            row.update(p=short[n]["mean"][0].tolist(), pc=spread(short[n]))
        if n in outreach:
            pair = outreach[n]
            row["outreach"] = dict(m=pair["mean"], c=spread(pair), n=pair["n"])
        if n in locks:
            row["lock"] = dict(m=locks[n]["mean"], c=spread(locks[n]))
        return row

    site = config.get("site") or {}
    return _plain(
        dict(
            meta=dict(
                method_version=config.get("method_version"),
                tip_epoch=study.data.tip_epoch,
                epochs=study.epochs,
                short_epochs=study.short_epochs,
                period=designs.period(config),
                epochs_per_year=model.EPOCHS_PER_YEAR,
                fee_halving=study.params.fee_halving_ada,
                treasury=study.data.treasury,
                seeds=int(config["designs"]["seeds"]),
                runs=sum(len(s) for _, s in experiment.plan(study)),
                check_seeds=int(config["designs"]["check_seeds"]),
                budgets=config["designs"]["budgets_ada"],
                fees=config["designs"]["fees_ada"],
                top_up_fee=config["designs"]["top_up_fee_ada"],
                L=config["designs"]["L"],
                listed=len(listed),
                scenarios=ranked,
                scenario_seeds={name: study.seeds(name) for name in study.scenarios},
                channels=[
                    dict(name=k, label=CHANNELS.get(k, k))
                    for k in study.scenarios
                    if k.endswith("_only")
                ],
                stress=tests,
                # the share of locked pay that buys reach in the score and in each case of `lock` below
                lock_score=study.lock_cases[config["ranking"]["lock_score"]].lock_reach,
                lock_cases=list(scoring.lock_cases(study).values()),
                validation_passed=study.validation_passed,
                validation=calibration,
                outsider=static.largest_account(study.world),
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
                forgone_action_ada=config["ranking"]["forgone_action_ada"],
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
        extensions=["tables", "fenced_code", "toc", "sane_lists", "attr_list"],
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
    if isinstance(text, bytes):
        part.write_bytes(text)
    else:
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
    data = build(study)
    files["data.js"] = _script("RSS", data)
    files["ballots.json"] = json.dumps([d["voteId"] for d in data["designs"]]) + "\n"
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
    nav = (WEB / "nav.html").read_text()
    for name, page in pages.items():
        current = f'href="{name}"'
        bar = nav.replace(current, current + ' aria-current="page"').replace(
            "<!--LANG-->", f"ja/{name}"
        )
        page = page.replace("<!--NAV-->", bar)
        files[name] = ASSET.sub(
            lambda m: f'{m[1]}="{m[2]}?v={versions[m[2]]}"' if m[2] in versions else m[0], page
        )
    ja_web = WEB / "ja"
    methods_ja_path = Path(site.get("methods_ja", "METHODS.ja.md"))
    if ja_web.is_dir() and methods_ja_path.exists():
        (folder / "ja").mkdir(parents=True, exist_ok=True)
        ja_toc, ja_body = methods(methods_ja_path)
        ja_edit = ""
        if site.get("repository"):
            ja_url = f"{site['repository'].rstrip('/')}/edit/main/METHODS.ja.md"
            ja_edit = f'<a class="button" href="{ja_url}">このページの修正を提案</a>'
        ja_pages = {name: (ja_web / name).read_text() for name in PAGES if name.endswith(".html")}
        ja_methods = (ja_web / "methods.html").read_text()
        ja_methods = ja_methods.replace("<!--TOC-->", ja_toc).replace("<!--METHODS-->", ja_body)
        ja_pages["methods.html"] = ja_methods.replace("<!--EDIT-->", ja_edit)
        ja_nav = (ja_web / "nav.html").read_text()
        for name, page in ja_pages.items():
            current = f'href="{name}"'
            bar = ja_nav.replace(current, current + ' aria-current="page"').replace(
                "<!--LANG-->", f"../{name}"
            )
            page = page.replace("<!--NAV-->", bar)
            files[f"ja/{name}"] = ASSET.sub(
                lambda m: f'{m[1]}="../{m[2]}?v={versions[m[2]]}"' if m[2] in versions else m[0],
                page,
            )
    files[".nojekyll"] = ""  # GitHub Pages: serve the files as they are
    if site.get("cname"):
        files["CNAME"] = f"{site['cname'].strip()}\n"
    for name, text in files.items():
        _put(folder / name, text)
    _put(folder / "inter-latin.woff2", (WEB / "inter-latin.woff2").read_bytes())
    return folder
