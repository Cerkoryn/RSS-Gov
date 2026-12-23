"""Every design: the grid, ideas and proposals, each at every budget, and the rule in words."""

import json
import shutil
import subprocess

import pytest
import yaml

from rss_gov import designs, mechanisms, proposals, website

CONFIG = yaml.safe_load(open("config.yaml"))


def test_every_rule_runs_at_every_budget_once():
    every = designs.every(CONFIG)
    budgets = CONFIG["designs"]["budgets_ada"]
    fees = CONFIG["designs"]["fees_ada"]
    by_rule = {}
    for d in every:
        by_rule.setdefault(d.rule, []).append(d)
    for rule, items in by_rule.items():
        if items[0].scheme.fee_tops_up:  # at every budget, with the same fee on top
            assert sorted(d.scheme.budget_ada for d in items) == sorted(map(float, budgets))
            assert {d.scheme.fee_ada for d in items} == {CONFIG["designs"]["top_up_fee_ada"]}
        elif items[0].scheme.fee_ada:  # at every fee instead, on the fee alone
            assert sorted(d.scheme.fee_ada for d in items) == sorted(map(float, fees))
            assert all(d.name.startswith(rule + "_fee_") and not d.scheme.budget_ada for d in items)
        else:
            assert sorted(d.scheme.budget_ada for d in items) == sorted(map(float, budgets))
    # a grid rule with a pledge soft cap runs at every L, an idea at the first; a hard cap at its own
    levels = {"grid": {}, "idea": {}}
    for rule, items in by_rule.items():
        s = items[0].scheme
        if s.pledge_leverage and not s.hard_cap:
            stem = rule.removesuffix(designs.leverage_tag(s.pledge_leverage))
            levels[items[0].kind].setdefault(stem, []).append(s.pledge_leverage)
    each = [float(L) for L in CONFIG["designs"]["L"]]
    assert levels["grid"] and all(v == each for v in levels["grid"].values())
    assert levels["idea"] and all(v == each[:1] for v in levels["idea"].values())
    assert by_rule["pledge_hard_cap"][0].scheme.pledge_leverage == 1000
    names = [d.name for d in every]
    assert len(names) == len(set(names))
    # no rule twice under two names
    marks = {
        designs._signature(mechanisms.scheme(**{**d.scheme.to_dict(), "name": ""}))
        for d in every
        if d.scheme.budget_ada == budgets[0]
    }
    assert len(marks) == len([r for r in by_rule if by_rule[r][0].scheme.budget_ada])


def test_grid_has_every_combination():
    g = CONFIG["designs"]["grid"]
    rules = designs.grid_rules(CONFIG)
    paid = sum(1 for s in g["delegators"] if s) * len(g["not_via"])
    tops = sum(len(g["next"].get(split, [0])) for split in g["split"])
    assert len(rules) == tops * len(g["skip"]) * (paid + 1)
    rule = rules["by_pledge_skip30_d80_not70"]
    assert rule["pledge_leverage"] is True and rule["k_exclude"] == 30  # at each L
    assert rule["delegator_share"] == 0.8 and rule["delegator_k_exclude"] == 70


def test_an_idea_changes_one_thing_in_its_base():
    ideas = {i["name"]: i for i in CONFIG["designs"]["ideas"]}
    rules = {name: rule for name, rule, _ in designs.rules(CONFIG)}
    for name, idea in ideas.items():
        if idea.get("base"):
            assert rules[name] == {**rules[idea["base"]], **idea.get("rule", {})}


def test_an_idea_must_change_a_grid_rule():
    config = {**CONFIG, "designs": {**CONFIG["designs"], "ideas": [
        dict(name="x", idea="x", base="no_such_rule", rule={})
    ]}}  # fmt: skip
    with pytest.raises(ValueError, match="not a grid rule"):
        designs.every(config)


def test_a_proposal_repeating_a_rule_is_left_out(tmp_path):
    config = {**CONFIG, "results": str(tmp_path)}
    scheme = mechanisms.scheme(name="mine", alpha=0.5)  # the idea `sqrt`
    proposals.submit(tmp_path, scheme, {}, "test")
    names = {d.rule for d in designs.every(config, tmp_path)}
    assert "sqrt" in names and "mine" not in names
    with pytest.raises(ValueError, match="already listed as sqrt"):
        proposals.accept(config, dict(name="again", alpha=0.5))


def test_a_stored_proposal_with_an_inactive_floor_is_left_out(tmp_path):
    config = {**CONFIG, "results": str(tmp_path)}
    proposals.submit(tmp_path, mechanisms.scheme(name="copy", alpha=1, min_paid=1), {}, "test")
    assert [d.name for d in designs.every(config, tmp_path)] == [
        d.name for d in designs.every(config)
    ]


def test_sentence():
    s = designs.every(CONFIG)
    by = {d.name: d.scheme for d in s}
    assert designs.sentence(by["by_pledge_skip30_d80_not70_10m"]) == (
        "Pays 10M ADA a year. DReps that voted on at least 70% of recent actions qualify. "
        "The 30 largest DReps are not paid. 20% goes to DReps, split by voting power counted "
        "up to each DRep's pledge. 80% goes to their delegators, split across the paid DReps "
        "the same way, but not through the 70 largest."
    )
    two_pots = by["power_plus_pledge_2m"]
    assert designs.sentence(two_pots) == (
        "Pays 2M ADA a year. DReps that voted on at least 70% of recent actions qualify. "
        "The 30 largest DReps are not paid. All of it goes to DReps, 50% of it split by voting "
        "power and the rest by voting power counted up to each DRep's pledge."
    )
    three_pots = mechanisms.replace(two_pots, equal_share=0.25, power_share=0.25)
    assert "25% of it split equally, 25% by voting power and the rest by" in (
        designs.sentence(three_pots)
    )
    assert designs.sentence(mechanisms.Scheme()) == "Pays nothing."
    assert "The part split by pledge pays at most 8% a year of the pledge behind paid votes; " in (
        designs.sentence(by["pledge_pot_grows_1m"])
    )
    assert "First, the 100 largest of them get 50 ADA a vote, from at most 25% of the money. " in (
        designs.sentence(by["base_pay_first_1m"])
    )
    assert designs.sentence(by["budget_plus_fee_1m_fee_10k"]).startswith(
        "Pays 1M ADA a year plus a 10k ADA fee kept from each governance action that closes."
    )
    assert designs.sentence(by["locked_pay_1m"]) == (
        "Pays 1M ADA a year. DReps that vote qualify. Only the 100 largest of them are paid. All of "
        "it goes to DReps, split equally. A DRep with more than 50M ADA of voting power gets its "
        "pay locked as its own pledge until the programme ends."
    )


RULES = [
    dict(alpha=0.25, k_exclude=3, n_pay=20, cap_ada=2e6, top_weight=0.5),
    dict(alpha=1.0, activity_gate=0.5, rationale_bonus=2.0, min_power_ada=50_000),
    dict(alpha=0.75, delegator_share=0.5, delegator_mode="flat", min_delegators=3),
    dict(alpha=0.0, k_exclude=2, n_pay=15, roll_down=True, per_vote_ada=3.0),
    dict(alpha=0.5, equal_share=0.3, min_share=0.002, max_award_share=0.05),
    dict(alpha=1.0, fee_ada=10_000.0, max_award_share=0.05, redistribute_cap=True),
    dict(alpha=0.5, pledge_leverage=2.0, cap_ada=3e6, equal_share=0.2, power_share=0.3),
    dict(
        alpha=1.0,
        pledge_leverage=1.0,
        power_share=0.5,
        delegator_share=0.4,
        delegator_mode="per_drep",
    ),
    dict(alpha=0.75, basis="delegators", delegator_share=0.4, rationale_bonus=1.0),
    dict(alpha=0.5, fee_ada=20_000.0, max_award_share=0.05),
    dict(alpha=1.0, n_pay=30, pledge_leverage=2.0, pledge_rate=0.1, pledge_hold_epochs=18),
    dict(alpha=1.0, skip_share=0.8, min_paid=5, delegator_share=0.8, pledge_leverage=1.0),
    dict(alpha=1.0, pledge_leverage=10, hard_cap=True, delegator_share=0.3),
    dict(alpha=0.5, delegator_share=0.5, delegator_mode="per_drep", delegator_alpha=0.0),
    dict(alpha=1.0, delegator_share=0.6, delegator_yield_cap=1.5, pledge_hold_epochs=3),
    dict(alpha=1.0, k_exclude=3, pledge_leverage=1.0, power_share=0.5, pledge_pot_rate=0.05),
    dict(
        alpha=0.5,
        equal_share=0.4,
        pledge_leverage=2.0,
        pledge_pot_rate=0.02,
        delegator_share=0.4,
        max_award_share=0.1,
        redistribute_cap=True,
    ),
    dict(alpha=1.0, base_per_vote_ada=40.0),
    dict(alpha=1.0, pledge_leverage=2.0, hard_cap=True, lock_above_ada=2.5e6),
    dict(
        alpha=1.0,
        k_exclude=4,
        pledge_leverage=1.0,
        power_share=0.5,
        base_per_vote_ada=50.0,
        base_n_pay=20,
        base_max_share=0.25,
        delegator_share=0.3,
        activity_gate=0.4,
        fee_ada=10_000.0,
        fee_tops_up=True,
    ),
]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_browser_sentence_matches_python(tmp_path):
    schemes = [d.scheme for d in designs.every(CONFIG)]
    schemes += [mechanisms.scheme(name=f"r{i}", budget_ada=3e6, **r) for i, r in enumerate(RULES)]
    schemes.append(mechanisms.Scheme())
    (tmp_path / "in.json").write_text(json.dumps([s.to_dict() for s in schemes]))
    script = (
        f"const C = require({json.dumps(str(website.WEB / 'checks.js'))});"
        f"const d = JSON.parse(require('fs').readFileSync({json.dumps(str(tmp_path / 'in.json'))}));"
        "console.log(JSON.stringify(d.map((s) => C.sentence(s, 'over 36 epochs'))));"
    )
    out = json.loads(subprocess.run(["node", "-e", script], capture_output=True, check=True).stdout)
    for scheme, words in zip(schemes, out):
        assert words == designs.sentence(scheme, "over 36 epochs"), scheme.name


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_japanese_power_and_pledge_sentence():
    script = """
        global.window = {};
        require(process.argv[1]);
        const ja = window.RSS_JA;
        const s = {budget_ada: 1e6, basis: "power", alpha: 1, pledge_leverage: 1, power_share: 0.5};
        console.log(ja.ideas.power_plus_pledge, ja.sentence(s));
        console.log(ja.sentence({...s, equal_share: 0.2, delegator_share: 0.5,
            delegator_mode: "per_drep", delegator_alpha: 1}));
        console.log(ja.ideas.locked_pay, ja.sentence({...s, lock_above_ada: 5e7}));
        console.log(ja.notes({...s, lock_above_ada: 5e7}).join(""));
    """
    out = subprocess.check_output(["node", "-e", script, website.WEB / "ja.js"], text=True)
    assert "半分を投票力に比例、半分をプレッジに比例配分" in out
    assert "50%を投票力に比例して、残りを投票力（自己プレッジと同額までを上限に計算）" in out
    assert "20%を均等に、50%を投票力に比例して" in out
    assert "DRep枠と同じ方式で" not in out
    assert "投票力が5000万ADAを超えるDRepの報酬は" in out and "時限スクリプト" in out
