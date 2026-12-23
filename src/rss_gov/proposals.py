"""Proposals from people outside the code: what they may set, checking it, and storage.

A proposal is a rule in the reward family of `mechanisms.py`, plus a name, the idea behind
it and, optionally, who proposed it. Like every rule it runs at every budget in
`designs.budgets_ada` (every fee in `designs.fees_ada`, or both), so it is ranked with everything
else on the same footing. It sets its own pledge leverage L, if it uses one. `FIELDS` is the
single description of what a proposal may set: the web form is generated from it and every
submission is checked against it. Each proposal is kept as `results/proposals/<name>.yaml`;
`rss-gov run` simulates it.
"""

from dataclasses import replace
from datetime import datetime, timezone
import math
from pathlib import Path
import re

import yaml

from rss_gov import mechanisms

META = {"hypothesis": 2000, "author": 80}  # free text a proposal may carry, with length limits
EXTRA = {"submitted", "source"}  # bookkeeping kept with a submission

# Each field: `label` and `help` for the form, `short` for the list of a design's settings.
# The building blocks of the grid (config.yaml `designs.grid`) come first; the other groups
# refine a rule.

FIELDS = [
    dict(
        name="alpha",
        short="Pay grows with power",
        group="The building blocks",
        kind="number",
        min=0,
        max=1.5,
        step=0.05,
        label="How pay grows with voting power",
        help="0: every paid DRep gets the same. 1: in proportion to voting power. 0.5: square "
        "root, in between. Above 1 favours large DReps even more.",
    ),
    dict(
        name="pledge_leverage",
        short="Pledge soft cap",
        group="The building blocks",
        kind="number",
        min=0,
        max=10_000,
        step=1,
        label="Pledge leverage L: count voting power only up to L times the DRep's pledge (0: off)",
        help="A pledge soft cap: it ties pay to the ADA the DRep owns itself, its pledge. L is "
        "like L in CIP-50 for stake pools, from 1 to 10,000: at L = 2, a DRep with 1,000 ADA of "
        "its own counts at most 2,000 ADA of voting power. A larger L lets delegated ADA count "
        "for more. Needs DReps to declare their accounts.",
    ),
    dict(
        name="activity_gate",
        short="Minimum vote rate",
        group="The building blocks",
        kind="share",
        min=0,
        max=1,
        step=0.05,
        label="Minimum recent vote rate",
        help="Only DReps that voted on at least this share of the actions closed in the last "
        "12 epochs are paid. Pay always grows with the vote rate; this adds a floor.",
    ),
    dict(
        name="k_exclude",
        short="Skip the largest",
        group="The building blocks",
        kind="int",
        min=0,
        max=500,
        step=1,
        label="Skip the largest DReps",
        help="The DReps with the most voting power, this many of them, are not paid.",
    ),
    dict(
        name="n_pay",
        short="Then pay at most",
        group="The building blocks",
        kind="int",
        min=0,
        max=5_000,
        step=1,
        label="Pay at most this many DReps (0: no limit)",
        help="After skipping the largest, only the next this-many qualifying DReps by voting "
        "power are paid.",
    ),
    dict(
        name="delegator_share",
        short="To delegators",
        group="The building blocks",
        kind="share",
        min=0,
        max=1,
        step=0.05,
        label="Share of the budget paid to delegators",
        help="Paid only through DReps that voted. Delegating to always-abstain or to a DRep "
        "that does not vote earns nothing.",
    ),
    dict(
        name="delegator_mode",
        short="Delegators paid",
        group="The building blocks",
        kind="choice",
        choices=[
            ["passthrough", "Share the DRep's award"],
            ["flat", "Same yield per ADA"],
            ["per_drep", "A pot per DRep, by its counted power"],
        ],
        label="How delegators are paid",
        help="Delegators always share their DRep's part per ADA delegated; this sets how the "
        "delegators' money is split across DReps. Passthrough follows the DRep rule. Flat pays "
        "the same yield per ADA through every paid DRep, whatever its size or pledge. A pot per "
        "DRep splits it by the DRep's counted voting power (after any cap and pledge soft cap) "
        "to the power set below.",
    ),
    dict(
        name="delegator_k_exclude",
        short="Not via the largest",
        group="The building blocks",
        kind="int",
        min=0,
        max=500,
        step=1,
        label="Delegators of the largest DReps are not paid",
        help="Delegators of this many of the DReps with the most voting power get nothing, "
        "though those DReps themselves can still be paid; their part goes to the other "
        "delegators. Rewards delegating away from the largest DReps. Delegators are always "
        "paid through at least this many DReps where that many are paid: if fewer are paid "
        "below them, the delegators of the smallest paid among them are paid too.",
    ),
    dict(
        name="min_power_ada",
        short="Minimum voting power",
        group="Who qualifies",
        kind="ada",
        min=0,
        max=1_000_000_000,
        step=10_000,
        label="Minimum voting power",
        help="DReps with less delegated voting power than this are not paid.",
    ),
    dict(
        name="min_share",
        short="Minimum share of power",
        group="Who qualifies",
        kind="share",
        min=0,
        max=0.2,
        step=0.001,
        label="Minimum share of all DRep voting power",
        help="DReps holding less than this share of the voting power delegated to all DReps "
        "are not paid. 1% (one in a hundred) is the Threshold(k) rule with k = 100: few DReps "
        "reach it, and each new one must win real delegation to get there.",
    ),
    dict(
        name="min_delegators",
        short="Minimum delegators",
        group="Who qualifies",
        kind="int",
        min=0,
        max=10_000,
        step=1,
        label="Minimum number of delegators",
        help="Delegating accounts of at least 100 ADA. Makes every extra (fake) DRep more "
        "expensive to set up.",
    ),
    dict(
        name="skip_share",
        short="Skip the largest, by share",
        group="Who qualifies",
        kind="share",
        min=0,
        max=0.99,
        step=0.01,
        label="Or skip the largest DReps that together hold this share of voting power",
        help="Instead of a number: the largest DReps, as many as together hold no more than "
        "this share of all DRep voting power, are not paid. Counted again every round, so as "
        "power spreads out, more DReps are skipped. Use this or the number above, not both.",
    ),
    dict(
        name="min_paid",
        short="Pay at least",
        group="Who qualifies",
        kind="int",
        min=0,
        max=500,
        step=1,
        label="When skipping the largest, pay at least this many DReps (0: as many as skipped)",
        help="A design that skips the largest DReps always pays at least as many DReps as it "
        "skips, as far as that many qualify: if too few qualify below the line, the smallest "
        "of the skipped that qualify are paid too. This raises that floor; below the number "
        "skipped it changes nothing.",
    ),
    dict(
        name="roll_down",
        short="Pass places down",
        group="Who qualifies",
        kind="bool",
        label="Pass a paid place down when a DRep above does not vote",
        help="Each action pays the first this-many voters below the skipped DReps, so a DRep "
        "just outside the paid ranks is paid whenever one above it stays silent. Needs a limit "
        "on how many are paid.",
    ),
    dict(
        name="top_weight",
        short="Pay to the skipped",
        group="Who qualifies",
        kind="share",
        min=0,
        max=1,
        step=0.05,
        label="Pay to the skipped largest DReps, relative to the rest",
        help="0%: the largest DReps are skipped entirely. 25%: they are paid a quarter of what "
        "their votes and size would otherwise earn.",
    ),
    dict(
        name="basis",
        short="Size means",
        group="How the money is split",
        kind="choice",
        choices=[
            ["power", "Voting power"],
            ["delegators", "Number of delegators"],
        ],
        label="What size means",
        help="What the setting above applies to. Counting delegators favours DReps with many "
        "small holders, but accounts are cheap to create, so it invites fake delegators.",
    ),
    dict(
        name="equal_share",
        short="Split equally",
        group="How the money is split",
        kind="share",
        min=0,
        max=1,
        step=0.05,
        label="Share of the DReps' money split equally",
        help="This part is split by vote rate alone, whatever a DRep's size; the rest by the "
        "rule above. 50% with proportional pay is a base-plus-power hybrid. Must be 0 with "
        "fixed pay per vote.",
    ),
    dict(
        name="power_share",
        short="Split by voting power",
        group="How the money is split",
        kind="share",
        min=0,
        max=1,
        step=0.05,
        label="Share of the DReps' money split by voting power without the pledge soft cap",
        help="The rest keeps the pledge soft cap. Set pledge leverage and the exponent on "
        "voting power above zero and leave the hard cap off. "
        "This share and the equal share must total less than 100%. If all pay goes to "
        "delegators, choose “Share the DRep's award”.",
    ),
    dict(
        name="per_vote_ada",
        short="Pay per vote",
        group="How the money is split",
        kind="ada",
        min=0,
        max=10_000,
        step=1,
        label="Fixed pay per vote (0: split the whole budget)",
        help="Every paid DRep earns this much for each vote, whatever its size, and the budget "
        "becomes a ceiling: what is not earned is not spent. If votes would cost more than the "
        "budget, every payment is scaled down. Needs how pay grows with voting power at 0, "
        "nothing for delegators, no separate equal share and no rationale bonus.",
    ),
    dict(
        name="base_per_vote_ada",
        short="Base pay per vote",
        group="How the money is split",
        kind="ada",
        min=0,
        max=10_000,
        step=1,
        label="Base pay per vote, before the rest is split (0: none)",
        help="Every DRep that qualifies first earns this much for each vote, whatever its size "
        "and even if it is among the skipped largest. The rules above split what is left. "
        "Delegators share only what is left. Needs no fixed pay per vote and no rationale bonus.",
    ),
    dict(
        name="base_n_pay",
        short="Base pay to",
        group="How the money is split",
        kind="int",
        min=0,
        max=5_000,
        step=1,
        label="Pay base pay to this many of the largest DReps (0: all that qualify)",
        help="The qualifying DReps with the most voting power, the skipped ones included. "
        "Without base pay, it changes nothing.",
    ),
    dict(
        name="base_max_share",
        short="Base pay at most",
        group="How the money is split",
        kind="share",
        min=0.01,
        max=1,
        step=0.01,
        label="Most that base pay may take (share of the money)",
        help="If the votes would cost more, every base payment is scaled down. Without base "
        "pay, it changes nothing.",
    ),
    dict(
        name="max_award_share",
        short="Most to one DRep",
        group="How the money is split",
        kind="share",
        min=0,
        max=1,
        step=0.01,
        label="Most any one DRep may receive (share of the DReps' money; 0: no limit)",
        help="By default pay above this stays unspent; turn on redistribution below to share "
        "it among the remaining uncapped paid DReps.",
    ),
    dict(
        name="redistribute_cap",
        short="Redistribute cap excess",
        group="How the money is split",
        kind="bool",
        label="Share excess above the per-DRep cap among the other paid DReps",
        help="Off: pay above the per-DRep limit stays unspent. On: the excess is shared among "
        "the remaining uncapped paid DReps in proportion to their awards, so the full pot is "
        "distributed whenever enough DReps qualify. Needs a per-DRep limit above 0 and no fixed "
        "pay per vote.",
    ),
    dict(
        name="cap_ada",
        short="Counted power cap",
        group="How the money is split",
        kind="ada",
        optional=True,
        min=0,
        max=10_000_000_000,
        step=100_000,
        label="Count at most this much voting power (empty: no cap)",
        help="Voting power above this counts for nothing when the money is split. Voting power "
        "itself is not changed.",
    ),
    dict(
        name="rationale_bonus",
        short="Rationale bonus",
        group="How the money is split",
        kind="share",
        min=0,
        max=5,
        step=0.25,
        label="Extra weight for votes with a published rationale",
        help="100% means a DRep whose votes all carry a rationale counts double. The chain shows "
        "that a rationale exists, not whether it is any good. Must be 0 with fixed pay per vote.",
    ),
    dict(
        name="min_pledge_ada",
        short="Minimum pledge",
        group="Pledge",
        kind="ada",
        min=0,
        max=100_000_000,
        step=1_000,
        label="Minimum pledge to be paid",
        help="DReps with less pledge than this are not paid, nor are their delegators. Every "
        "extra (fake) DRep then needs this much of its owner's own ADA. Needs DReps to declare "
        "their accounts. In R23.1, DReps below the minimum can reach it with a pledge soft cap "
        "and a large enough top-up in one epoch. Without pledge leverage, they never top up.",
    ),
    dict(
        name="pledge_rate",
        short="Pot grows with pledge",
        group="Pledge",
        kind="share",
        min=0,
        max=1,
        step=0.01,
        label="Pot grows with pledge: pay at most this share of the pledge behind paid votes, "
        "a year (0: off)",
        help="Each round pays at most this yearly rate on all the pledge of the paid DReps that "
        "vote, so the pot starts small and grows as DReps add pledge, up to the budget. What it "
        "does not pay stays unspent. Needs DReps to declare their accounts.",
    ),
    dict(
        name="pledge_pot_rate",
        short="Pledge pot grows with pledge",
        group="Pledge",
        kind="share",
        min=0,
        max=1,
        step=0.01,
        label="Only the pledge pot grows with pledge: pay at most this share of the pledge "
        "behind paid votes from it, a year (0: off)",
        help="Like the setting above, for one part of the money: the equal and the voting power "
        "shares are paid in full, and the rest starts small and grows as DReps add pledge. What "
        "it does not pay stays unspent. Needs an equal or a voting power share, pledge leverage "
        "above zero with the hard cap off, and the setting above at 0.",
    ),
    dict(
        name="pledge_hold_epochs",
        short="Pledge held for",
        group="Pledge",
        kind="int",
        min=0,
        max=73,
        step=1,
        label="Pledge counts only once held this many epochs (0: from the next epoch)",
        help="The pledge rules above count only the pledge the DRep held at every epoch "
        "boundary over this many epochs: ADA added waits this long, ADA taken out stops "
        "counting at once. Pledge already in place when the programme starts counts. Without "
        "a pledge rule above, it changes nothing.",
    ),
    dict(
        name="lock_above_ada",
        short="Pay locked above",
        group="Pledge",
        kind="ada",
        min=0,
        max=10_000_000_000,
        step=1_000_000,
        label="Lock the pay of DReps with more voting power than this (0: off)",
        help="These DReps are still paid in full, but in ADA that is locked as their own pledge "
        "until the programme ends, which is meant to keep it from attracting more delegators. The "
        "score assumes that a quarter of it does so all the same. The details show what happens if "
        "the lock holds in full or fails. Needs no declared accounts.",
    ),
    dict(
        name="hard_cap",
        short="Pledge hard cap",
        group="Pledge",
        kind="bool",
        label="Pledge hard cap: also limit voting power itself (needs a hard fork)",
        help="Applies the pledge soft cap to voting power, not only to pay: no DRep votes with "
        "more than L times its pledge. This changes how actions are ratified, so it needs a "
        "hard fork.",
    ),
    dict(
        name="delegator_alpha",
        short="Delegator pots grow as",
        group="Delegators",
        kind="number",
        min=0,
        max=1,
        step=0.05,
        label="With a pot per DRep: how it grows with counted voting power",
        help="1: in proportion, so every delegator earns the same per ADA counted. 0: the same "
        "pot for every DRep, so delegators of small DReps earn much more per ADA. 0.5 is in "
        "between. Ignored unless delegators are paid by a pot per DRep.",
    ),
    dict(
        name="delegator_yield_cap",
        short="Delegator yield cap",
        group="Delegators",
        kind="number",
        min=0,
        max=20,
        step=0.5,
        label="Cap any DRep's delegator yield at this multiple of a flat yield (0: off)",
        help="No paid DRep's delegators earn more per ADA than this multiple of what one yield "
        "for all would pay; the excess goes to the other delegators. 1 is the same yield "
        "everywhere. It stops a DRep with much pledge and few delegators from offering a yield "
        "far above everyone else's. Ignored with a flat yield.",
    ),
    dict(
        name="fee_ada",
        short="Proposer fee",
        group="Paid by a proposer fee",
        kind="bool",
        label="Pay from a proposer fee instead of a budget (needs a hard fork)",
        help="Each governance action that closes adds a fee to the pot: part of its proposer's "
        "deposit, kept instead of returned. Today every deposit is returned, so this needs a "
        "hard fork. There is no fee to set, as there is no budget: a rule paid by a fee runs "
        "at each of the same few fees as every other, on the fee alone. A fee puts some "
        "proposals off, more the higher it is (How it works: fewer proposals).",
    ),
    dict(
        name="fee_tops_up",
        short="Fee on top of a budget",
        group="Paid by a proposer fee",
        kind="bool",
        label="Pay from a budget and the proposer fee together",
        help="The rule runs at every budget like the others, with the same 10,000 ADA fee per "
        "action added to each. Only the budget's part counts as Treasury cost.",
    ),
]
BY_NAME = {f["name"]: f for f in FIELDS}


def amount(ada):
    """ADA briefly: 2.5M, 100k, 10."""
    ada = float(ada)
    if ada >= 1e6:
        return f"{ada / 1e6:g}M"
    return f"{ada / 1e3:g}k" if ada >= 1e3 else f"{ada:g}"


def _number(field, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field['name']} must be a number")
    value = float(value)
    if not math.isfinite(value) or not field["min"] <= value <= field["max"]:
        low, high = (f"{v:,.0f}" if v >= 1000 else f"{v:g}" for v in (field["min"], field["max"]))
        raise ValueError(f"{field['name']} must be between {low} and {high}")
    return value


def _value(field, value):
    kind = field["kind"]
    if field.get("optional") and value in (None, ""):
        return None
    if kind == "bool":
        if not isinstance(value, bool):
            raise ValueError(f"{field['name']} must be true or false")
        return value
    if kind == "choice":
        if value not in [c[0] for c in field["choices"]]:
            raise ValueError(f"{field['name']} must be one of {[c[0] for c in field['choices']]}")
        return value
    number = _number(field, value)
    if kind == "int":
        if number != int(number):
            raise ValueError(f"{field['name']} must be a whole number")
        return int(number)
    return number


def _text(key, value):
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"{key} must be text")
    value = "".join(c for c in value if c in "\n\t" or c.isprintable()).strip()
    if len(value) > META[key]:
        raise ValueError(f"{key} is longer than {META[key]} characters")
    return value


def slug(text):
    """A safe design name: lower case letters, digits and underscores, starting with a letter."""
    name = re.sub(r"[^a-z0-9]+", "_", str(text or "").lower()).strip("_")[:40].strip("_")
    if not name:
        return "proposal"
    return name if name[0].isalpha() else f"p_{name}"


def unique(name, taken):
    if name not in taken:
        return name
    n = 2
    while f"{name}_{n}" in taken:
        n += 1
    return f"{name}_{n}"


def parse(payload, taken=()):
    """Check a submission. Returns (Scheme, meta) or raises ValueError with a readable reason."""
    if not isinstance(payload, dict):
        raise ValueError("expected an object with the proposal's fields")
    if payload.get("budget_ada"):
        raise ValueError("a proposal is a rule: it runs at every budget, so it sets none")
    payload = {k: v for k, v in payload.items() if k != "budget_ada"}
    if not isinstance(payload.get("name") or "", str):
        raise ValueError("the name must be text")
    unknown = set(payload) - set(BY_NAME) - set(META) - {"name"}
    if unknown:
        raise ValueError(f"unknown fields: {', '.join(sorted(map(str, unknown)))}")
    values = {name: _value(BY_NAME[name], payload[name]) for name in BY_NAME if name in payload}
    meta = {key: _text(key, payload.get(key)) for key in META}
    name = unique(slug(payload.get("name")), set(taken))
    scheme = mechanisms.scheme(name=name, **values)  # raises on inconsistent values
    return scheme, meta


def normalized(scheme):
    """The effective rule for duplicate detection; inactive controls carry no meaning."""
    values = dict(name="", budget_ada=0.0, fee_ada=float(bool(scheme.fee_ada)))
    if not scheme.delegator_share:
        values.update(
            delegator_mode="passthrough",
            delegator_alpha=1.0,
            delegator_k_exclude=0,
            delegator_yield_cap=0.0,
        )
    elif scheme.delegator_mode != "per_drep":
        values["delegator_alpha"] = 1.0
    if scheme.delegator_mode == "flat":
        values["delegator_yield_cap"] = 0.0
    if not scheme.pledge_leverage:
        values["hard_cap"] = False
    if not scheme.reads_pledge:
        values["pledge_hold_epochs"] = 0
    if not scheme.n_pay:
        values["roll_down"] = False
    if not scheme.max_award_share:
        values["redistribute_cap"] = False
    if not scheme.base_per_vote_ada:
        values.update(base_n_pay=0, base_max_share=1.0)
    if not (scheme.k_exclude or scheme.skip_share):
        values["top_weight"] = 0.0
        if not scheme.n_pay:
            values["min_paid"] = 0
    return replace(scheme, **values)


def accept(config, payload):
    """Check a submission against the rules and every listed rule: (Scheme, meta)."""
    from rss_gov import designs

    rules = designs.rules(config, config["results"])
    scheme, meta = parse(payload, {name for name, _, _ in rules} | taken(config["results"]))

    for d in designs.every(config, config["results"]):
        if normalized(d.scheme) == normalized(scheme):
            raise ValueError(f"this rule is already listed as {d.rule}")
    return scheme, meta


FENCE = re.compile(r"```ya?ml[ \t]*\n(.*?)```", re.S)
SECTION = re.compile(r"^###[ \t]*Hypothesis[ \t]*\n(.*?)(?=^###[ \t]|\Z)", re.S | re.M)


def from_text(text):
    """A submission from text: a YAML proposal, or a GitHub issue that contains one.

    The issue form puts the rule in a ```yaml block under its own heading, and the idea
    behind it under "### Hypothesis". Everything read here is checked by `parse` after.
    """
    block = FENCE.search(text)
    rows = yaml.safe_load(block.group(1) if block else text)
    if isinstance(rows, list) and len(rows) == 1:
        rows = rows[0]
    if not isinstance(rows, dict):
        raise ValueError("expected one proposal: a YAML mapping of its fields")
    section = SECTION.search(text) if block else None
    idea = section.group(1).strip() if section else ""
    if idea and idea != "_No response_" and not rows.get("hypothesis"):
        rows["hypothesis"] = idea
    return rows


def split(row):
    """A stored row without the proposal's text: (scheme row, meta)."""
    if not isinstance(row, dict):
        return row, {}
    row = dict(row)
    meta = {k: row.pop(k) for k in list(row) if k in META or k in EXTRA}
    return row, meta


def folder(results):
    path = Path(results) / "proposals"
    path.mkdir(parents=True, exist_ok=True)
    return path


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def submitted(results):
    """Every stored submission by name: scheme fields plus meta."""
    out = {}
    for path in sorted(folder(results).glob("*.yaml")):
        rows = yaml.safe_load(path.read_text()) or []
        if rows and isinstance(rows[0], dict):
            out[path.stem] = rows[0]
    return out


def taken(results):
    path = folder(results)
    return {p.stem for p in path.iterdir() if p.suffix in (".yaml", ".json")}


def submit(results, scheme, meta, source):
    """Store a checked submission; returns its path."""
    row = {**scheme.to_dict(), **meta, "submitted": now(), "source": source}
    path = folder(results) / f"{scheme.name}.yaml"
    path.write_text(yaml.safe_dump([row], sort_keys=False, allow_unicode=True))
    return path


def issue(source):
    """The GitHub issue a submission came from (its `source` is "issue #12"), or None.

    Pages uses this number to attach the public title and link to the original issue.
    """
    found = re.fullmatch(r"issue #(\d+)", str(source or ""))
    return int(found.group(1)) if found else None


def listing(results):
    """Every stored proposal, newest first: who, when, and the idea unless it came as an
    issue (the site links to the original hypothesis)."""
    rows = []
    for name, row in submitted(results).items():
        number = issue(row.get("source"))
        rows.append(
            dict(
                name=name,
                author=row.get("author", ""),
                hypothesis="" if number else row.get("hypothesis", ""),
                issue=number,
                submitted=row.get("submitted"),
                source=row.get("source", ""),
            )
        )
    rows.sort(key=lambda r: r.get("submitted") or "", reverse=True)
    return rows
