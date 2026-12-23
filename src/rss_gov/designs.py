"""Every design there is to rank, built from a few plain building blocks.

A design is a rule and a budget. The rules come from three places, treated alike:

- the grid: every combination of the building blocks in config.yaml (`designs.grid`);
- ideas: one rule for each idea tried so far, whether it led anywhere or not, the published
  proposals among them (`designs.ideas`);
- proposals: rules people submitted (results/proposals/).

Every rule runs at every budget in `designs.budgets_ada`, so no idea is judged at a budget
that suits another; a rule paid by a proposer fee runs at every fee in `designs.fees_ada`
instead, on the fee alone, or with `fee_tops_up` at every budget with one fee on top. A rule with `pledge_leverage: true` counts voting power up to L
times the DRep's pledge: a grid rule at each L in `designs.L`, each its own rule, an idea at
the first; a number is a rule's own L, as in a proposal. Rules that are the same are run once, under the first name: ideas
before the grid, the grid before proposals.
"""

from dataclasses import dataclass, field, replace
import itertools

from rss_gov import mechanisms, proposals

# The DReps' split, and the delegators' pots split the same way across paid DReps; and how
# a grid rule's name begins.
NAMES = {"equal": "equally", "power": "by_power", "pledge": "by_pledge"}
SPLITS = {
    "equal": dict(alpha=0.0, delegator_alpha=0.0),
    "power": dict(alpha=1.0),
    "pledge": dict(alpha=1.0, pledge_leverage=True),  # up to L times the pledge, at each L
}


@dataclass(frozen=True)
class Design:
    scheme: mechanisms.Scheme  # its name is the design's: the rule's, then the budget
    rule: str  # the rule's name, the same at every budget
    kind: str  # "grid", "idea" or "proposal"
    idea: str = ""  # the idea in a few words
    base: str = ""  # the rule an idea changes one thing in
    sources: tuple = field(default_factory=tuple)  # keys into config `sources`

    @property
    def name(self):
        return self.scheme.name


def grid_rules(config):
    """{name: settings} for every combination of the grid's blocks."""
    g = config["designs"]["grid"]
    paid = [(share, n) for share in g["delegators"] if share for n in g["not_via"]]
    delegators = [(0, 0)] * (0 in g["delegators"]) + paid
    out = {}
    blocks = [
        (split, *rest)
        for split in g["split"]
        for rest in itertools.product(g["skip"], g["next"].get(split, [0]), delegators)
    ]
    for split, skip, top, (share, not_via) in blocks:
        name = NAMES[split] + (f"_skip{skip}" if skip else "") + (f"_next{top}" if top else "")
        if share:
            name += f"_d{round(share * 100)}" + (f"_not{not_via}" if not_via else "")
        rule = dict(SPLITS[split], k_exclude=skip, n_pay=top, activity_gate=g["activity_gate"])
        if share:
            rule.update(
                delegator_share=share, delegator_mode="per_drep", delegator_k_exclude=not_via
            )
        else:
            rule.pop("delegator_alpha", None)  # nothing for delegators: nothing to split
        out[name] = rule
    return out


def _signature(scheme):
    return tuple(sorted((k, v) for k, v in scheme.to_dict().items() if k != "name"))


def budget_tag(ada):
    return proposals.amount(ada).lower()


def _at_budgets(config, name, rule, **meta):
    """One design per budget, or per fee for a rule paid by a proposer fee; per budget, each
    with the same fee, for a rule paid by both."""
    base = mechanisms.scheme(name=name, **{k: v for k, v in rule.items() if k != "budget_ada"})
    d = config["designs"]
    # What a rule is not paid by keeps its stored value, which ballot IDs record as it is.
    amounts = []
    if base.fee_tops_up or not base.fee_ada:
        amounts.append([(f"_{budget_tag(b)}", "budget_ada", b) for b in d["budgets_ada"]])
    if base.fee_ada:
        fees = [d["top_up_fee_ada"]] if base.fee_tops_up else d["fees_ada"]
        amounts.append([(f"_fee_{budget_tag(f)}", "fee_ada", f) for f in fees])
    return [
        Design(
            replace(
                base,
                name=name + "".join(tag for tag, _, _ in picked),
                **{key: float(ada) for _, key, ada in picked},
            ),
            name,
            **meta,
        )
        for picked in itertools.product(*amounts)
    ]


def leverage_tag(L):
    """What a rule's name gets at pledge leverage L: nothing at 1, "_L2" at 2."""
    return "" if L == 1 else "_L" + f"{float(L):g}".replace(".", "_")


def _at_leverage(config, name, rule, meta):
    """A rule with `pledge_leverage: true` at each L (an idea at the first); others as they are."""
    if rule.get("pledge_leverage") is not True:
        return [(name, rule, meta)]
    levels = config["designs"]["L"][: None if meta["kind"] == "grid" else 1]
    return [(name + leverage_tag(L), {**rule, "pledge_leverage": float(L)}, meta) for L in levels]


def rules(config, results=None):
    """(name, settings, meta) for every rule: ideas, the grid, then stored proposals."""
    grid = grid_rules(config)
    out = []
    for idea in config["designs"]["ideas"]:
        idea = dict(idea)
        name, base = idea.pop("name"), idea.pop("base", "")
        meta = dict(
            kind="idea", idea=idea.pop("idea"), base=base, sources=tuple(idea.pop("sources", ()))
        )
        if base and base not in grid:
            raise ValueError(f"idea {name} changes {base}, which is not a grid rule")
        start = dict(grid[base]) if base else {}
        out.append((name, {**start, **idea.pop("rule", {})}, meta))
    out += [(name, rule, dict(kind="grid")) for name, rule in grid.items()]
    if results is not None:
        for name, row in proposals.submitted(results).items():
            rule = {k: v for k, v in proposals.split(row)[0].items() if k != "name"}
            out.append((name, rule, dict(kind="proposal")))
    return [x for name, rule, meta in out for x in _at_leverage(config, name, rule, meta)]


def every(config, results=None):
    """Every design to rank, unpaid excluded; a rule that repeats an earlier one is left out."""
    seen, out = set(), []
    for name, rule, meta in rules(config, results):
        designs = _at_budgets(config, name, rule, **meta)
        mark = _signature(proposals.normalized(designs[0].scheme))
        if mark in seen:
            continue
        seen.add(mark)
        out += designs
    names = [d.name for d in out]
    if len(set(names)) != len(names):
        raise ValueError("two designs share a name: rename an idea or a proposal")
    return out


# ---------- the rule in words ----------
# web/checks.js `sentence` writes the same words; tests/test_designs.py keeps them equal.


def _pct(x):
    return f"{round(x * 100, 2):g}%"


def _ada(x):
    return proposals.amount(x) + " ADA"


def _times(x):
    return {1.0: "", 2.0: "twice "}.get(x, f"{x:g} times ")


def _size(s, pledge=True):
    """What DReps are weighed by, as words: "voting power counted up to each DRep's pledge".
    Without `pledge`, the same with no pledge soft cap."""
    what = "the number of delegators" if s.basis == "delegators" else "voting power"
    if s.basis == "power":
        limits = []
        if s.pledge_leverage and pledge:
            limits.append(f"up to {_times(s.pledge_leverage)}each DRep's pledge")
        if s.cap_ada != float("inf"):
            limits.append(f"up to {_ada(s.cap_ada)}")
        if limits:
            what += " counted " + " and ".join(limits)
    return what


def _by(alpha, size):
    """How a pot is split, after "split": "equally", "by voting power"."""
    if alpha == 0:
        return "equally"
    if alpha == 1:
        return f"by {size}"
    if alpha == 0.5:
        return f"by the square root of {size}"
    return f"by {size} to the power {alpha:g}"


def sentence(s, period="a year"):
    """The rule in plain words, as one short paragraph."""
    if not s.paid:
        return "Pays nothing."
    money = [f"{_ada(s.budget_ada)} {period}"] if s.budget_ada else []
    if s.fee_ada:
        money.append(f"a {_ada(s.fee_ada)} fee kept from each governance action that closes")
    out = ["Pays " + " plus ".join(money) + "."]

    votes = f"voted on at least {_pct(s.activity_gate)} of recent actions"
    votes = votes if s.activity_gate else "vote"
    needs = []
    if s.min_power_ada:
        needs.append(f"{_ada(s.min_power_ada)} of voting power")
    if s.min_share:
        needs.append(f"{_pct(s.min_share)} of all DRep voting power")
    if s.min_delegators:
        needs.append(f"{s.min_delegators} delegators")
    if s.min_pledge_ada:
        needs.append(f"{_ada(s.min_pledge_ada)} of pledge")
    if needs:
        out.append(f"DReps qualify if they {votes} and have at least {' and '.join(needs)}.")
    else:
        out.append(f"DReps that {votes} qualify.")

    if s.base_per_vote_ada:
        who = f"the {s.base_n_pay} largest of them get" if s.base_n_pay else "each of them gets"
        most = f", from at most {_pct(s.base_max_share)} of the money" * (s.base_max_share < 1)
        out.append(f"First, {who} {_ada(s.base_per_vote_ada)} a vote{most}.")
        out.append("What is left is paid as follows.")

    ranks = []
    if s.skip_share:
        ranks.append(
            f"The largest DReps that together hold up to {_pct(s.skip_share)} of voting power"
        )
    elif s.k_exclude:
        ranks.append(f"The {s.k_exclude} largest DReps")
    if ranks:
        ranks[0] += (
            f" are paid at {_pct(s.top_weight)} of the rate" if s.top_weight else " are not paid"
        )
        if s.min_paid > s.k_exclude:
            ranks[0] += f", but at least {s.min_paid} DReps are paid"
    if s.n_pay:
        ranks.append(
            f"of the others, only the {s.n_pay} largest are paid"
            if ranks
            else f"Only the {s.n_pay} largest of them are paid"
        )
        if s.roll_down:
            ranks[-1] += ", a place passing down whenever a DRep above does not vote"
    if ranks:
        out.append("; ".join(ranks) + ".")

    reps = (
        "All of it goes to DReps"
        if not s.delegator_share
        else f"{_pct(1 - s.delegator_share)} goes to DReps"
    )
    how = "split " + _by(s.alpha, _size(s))
    pots = [f"{_pct(s.equal_share)} of it split equally"] if s.equal_share else []
    if s.power_share:
        plain = _by(s.alpha, _size(s, pledge=False))
        pots.append(f"{_pct(s.power_share)} " + (plain if pots else f"of it split {plain}"))
    if pots:
        how = ", ".join(pots) + f" and the rest {_by(s.alpha, _size(s))}"
    extras = []
    if s.rationale_bonus:
        extras.append(f"a vote with a published rationale counting {1 + s.rationale_bonus:g} times")
    if s.per_vote_ada:
        extras.append(f"at most {_ada(s.per_vote_ada)} a vote")
    if s.max_award_share:
        cap = f"no DRep getting more than {_pct(s.max_award_share)} of it"
        if s.redistribute_cap:
            cap += " (excess shared among the rest)"
        extras.append(cap)
    out.append(f"{reps}, {how}" + "".join(f", {x}" for x in extras) + ".")

    if s.delegator_share:
        if s.delegator_mode == "flat":
            how = "at the same yield per ADA through every paid DRep"
        elif s.delegator_mode == "passthrough":
            how = "through each paid DRep in proportion to its own pay"
        elif (
            s.delegator_alpha == s.alpha
            and s.basis == "power"
            and not (s.equal_share or s.power_share)
        ):
            how = "split across the paid DReps the same way"
        else:
            size = _size(replace(s, basis="power"))
            how = "split across the paid DReps " + _by(s.delegator_alpha, size)
        line = f"{_pct(s.delegator_share)} goes to their delegators, {how}"
        if s.delegator_k_exclude:
            line += f", but not through the {s.delegator_k_exclude} largest"
        if s.delegator_yield_cap and s.delegator_mode != "flat":
            cap = s.delegator_yield_cap
            line += f", no DRep's delegators earning more than {cap:g} times the even yield"
        out.append(line + ".")

    if s.pledge_rate:
        out.append(
            f"Each round pays at most {_pct(s.pledge_rate)} a year of the pledge behind paid "
            "votes; the rest is not spent."
        )
    if s.pledge_pot_rate:
        out.append(
            f"The part split by pledge pays at most {_pct(s.pledge_pot_rate)} a year of the pledge "
            "behind paid votes; what it does not pay is not spent."
        )
    if s.pledge_wait:
        out.append(f"Pledge counts once held for {s.pledge_hold_epochs} epochs.")
    if s.lock_above_ada:
        out.append(
            f"A DRep with more than {_ada(s.lock_above_ada)} of voting power gets its pay locked as "
            "its own pledge until the programme ends."
        )
    if s.hard_cap:
        out.append(f"Voting power itself is capped at {_times(s.pledge_leverage)}pledge.")
    return " ".join(out)


def period(config):
    """How long a budget lasts, in words."""
    epochs = int(config["programme"]["epochs"])
    return "a year" if epochs in (72, 73) else f"over {epochs} epochs"
