"""The browser's exact checks (web/checks.js) give the same answers as static.analyse."""

import json
import math
import shutil
import subprocess
from types import SimpleNamespace

import pytest
import numpy as np

from rss_gov import mechanisms, static, website
from tests.conftest import RULES as LISTED
from tests.conftest import make_params, make_world

RULES = [
    *(LISTED[name] for name in LISTED if not name.startswith(("equally", "by_"))),  # the ideas
    dict(alpha=0.25, k_exclude=3, n_pay=20, cap_ada=2e6),
    dict(alpha=1.0, activity_gate=0.5, rationale_bonus=2.0, min_power_ada=50_000),
    dict(alpha=0.75, delegator_share=0.5, delegator_mode="flat", min_delegators=3),
    dict(alpha=1.0, delegator_share=0.3, pledge_leverage=50),
    dict(alpha=0.0, k_exclude=2, top_weight=0.5, n_pay=15, roll_down=True, per_vote_ada=3.0),
    dict(alpha=0.5, equal_share=0.3, min_share=0.002, max_award_share=0.05),
    dict(alpha=1.0, pledge_leverage=1.0, max_award_share=0.05, redistribute_cap=True),
    dict(
        alpha=1.0,
        pledge_leverage=1.0,
        n_pay=20,
        max_award_share=0.05,
        redistribute_cap=True,
        delegator_share=0.5,
        delegator_k_exclude=3,
        fee_ada=10_000.0,
    ),
    dict(alpha=1.0, pledge_leverage=1.0, k_exclude=3, power_share=0.5),
    dict(
        alpha=0.5,
        pledge_leverage=2.0,
        cap_ada=30e6,
        equal_share=0.2,
        power_share=0.3,
        delegator_share=0.4,
        delegator_mode="per_drep",
        max_award_share=0.2,
        redistribute_cap=True,
    ),
    dict(alpha=0.75, basis="delegators", delegator_share=0.4, rationale_bonus=1.0),
    dict(alpha=0.5, fee_ada=20_000.0, max_award_share=0.05),
    dict(alpha=1.0, delegator_share=0.6, delegator_k_exclude=5, pledge_leverage=10),
    dict(alpha=0.5, min_pledge_ada=50_000, delegator_share=0.4, delegator_k_exclude=3),
    dict(alpha=1.0, delegator_share=0.5, delegator_mode="per_drep", delegator_alpha=0.0),
    dict(alpha=0.0, delegator_share=0.5, delegator_mode="per_drep", pledge_leverage=20),
    dict(
        alpha=0.5, cap_ada=3e6, delegator_share=0.6, delegator_mode="per_drep", delegator_alpha=0.5
    ),
    dict(alpha=1.0, n_pay=30, pledge_leverage=1.0, pledge_rate=0.1),
    dict(
        alpha=1.0,
        k_exclude=2,
        pledge_leverage=1.0,
        pledge_rate=0.5,
        delegator_share=0.3,
        delegator_mode="per_drep",
        roll_down=False,
        activity_gate=0.4,
    ),
    dict(alpha=0.0, n_pay=10, roll_down=True, pledge_rate=2.0),
    dict(
        alpha=1.0,
        k_exclude=1,
        pledge_leverage=1.0,
        delegator_share=0.8,
        delegator_mode="per_drep",
        delegator_yield_cap=1.5,
    ),
    dict(alpha=0.5, delegator_share=0.5, delegator_k_exclude=1, delegator_yield_cap=1.0),
    dict(alpha=1.0, k_exclude=5, activity_gate=0.7, delegator_share=0.8, delegator_k_exclude=40),
    dict(
        alpha=0.5,
        min_pledge_ada=50_000,
        delegator_share=0.6,
        delegator_mode="flat",
        delegator_k_exclude=55,
    ),
    dict(alpha=1.0, k_exclude=4, min_paid=3, delegator_share=0.8, min_pledge_ada=1.0),
    dict(alpha=1.0, delegator_share=1.0),  # all of it to delegators
    dict(alpha=0.0, k_exclude=3, n_pay=2, roll_down=True, min_paid=4, activity_gate=0.3),
    dict(alpha=1.0, skip_share=0.8, min_paid=5, delegator_share=0.8, pledge_leverage=1.0),
    dict(alpha=0.5, skip_share=0.6, top_weight=0.25, n_pay=30, delegator_share=0.3),
    dict(alpha=1.0, k_exclude=2, min_pledge_ada=1.0, pledge_leverage=1.0, pledge_hold_epochs=18),
    dict(alpha=0.5, delegator_share=0.5, pledge_hold_epochs=3),  # nothing reads pledge
    dict(
        alpha=1.0,
        n_pay=20,
        delegator_share=0.4,
        delegator_mode="per_drep",
        delegator_alpha=0.0,
        delegator_yield_cap=3.0,
        activity_gate=0.3,
    ),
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
    dict(alpha=0.5, pledge_leverage=2.0, lock_above_ada=2e6),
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


def study():
    world = make_world()
    world.acct_count[::3] = 2.5  # some accounts stand for several, as in the real table
    return SimpleNamespace(
        world=world,
        params=make_params(),
        data=SimpleNamespace(params={"drep_deposit": 500_000_000}),
        epochs=36,
    )


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
@pytest.mark.parametrize("budget", [5e5, 5e6])
def test_browser_checks_match_python(tmp_path, budget):
    s = study()
    schemes = [mechanisms.scheme(name=f"r{i}", budget_ada=budget, **r) for i, r in enumerate(RULES)]
    today, accounts = static.export(s)
    (tmp_path / "in.json").write_text(
        json.dumps(dict(today=today, accounts=accounts, schemes=[x.to_dict() for x in schemes]))
    )
    script = (
        f"const C = require({json.dumps(str(website.WEB / 'checks.js'))});"
        f"const d = JSON.parse(require('fs').readFileSync({json.dumps(str(tmp_path / 'in.json'))}));"
        "console.log(JSON.stringify(d.schemes.map((s) => [C.analyse(s, d.today, d.accounts), C.notes(s)])));"
    )
    out = json.loads(subprocess.run(["node", "-e", script], capture_output=True, check=True).stdout)
    table = static.analyse(s, schemes).set_index("scheme")
    for scheme, (row, notes) in zip(schemes, out):
        assert notes == scheme.feasibility()["notes"]
        for key in [*website.FACTS, "split_gain"]:
            want, got = table.loc[scheme.name, key], row[key]
            if key in ("incumbent_rank", "incumbent_parts"):
                continue  # which DRep gains most is arbitrary in a tie (equal pay ties them all)
            if want is None or (isinstance(want, float) and math.isnan(want)):
                assert got is None, (scheme.name, key, got)
            else:
                assert got == pytest.approx(float(want), rel=1e-9, abs=1e-12), (scheme.name, key)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_duplicate_normalization_matches_python(tmp_path):
    from rss_gov import proposals

    schemes = [mechanisms.scheme(name=f"r{i}", budget_ada=1e6, **r) for i, r in enumerate(RULES)]
    schemes.extend(
        [
            mechanisms.scheme(
                delegator_mode="per_drep",
                delegator_alpha=0,
                delegator_k_exclude=70,
                pledge_hold_epochs=18,
            ),
            mechanisms.scheme(delegator_share=0.5, delegator_mode="flat", delegator_yield_cap=2),
            mechanisms.scheme(min_paid=1),
            mechanisms.scheme(min_paid=4, n_pay=2),
            mechanisms.scheme(min_paid=4, k_exclude=2),
            mechanisms.scheme(min_paid=4, skip_share=0.5),
            mechanisms.scheme(alpha=0, min_pledge_ada=1000, pledge_hold_epochs=18),
        ]
    )
    inp = tmp_path / "normalize.json"
    inp.write_text(json.dumps([s.to_dict() for s in schemes]))
    script = (
        f"const C = require({json.dumps(str(website.WEB / 'checks.js'))});"
        f'const d = JSON.parse(require("fs").readFileSync({json.dumps(str(inp))}));'
        "console.log(JSON.stringify(d.map(C.normalized)));"
    )
    rows = json.loads(
        subprocess.run(["node", "-e", script], capture_output=True, check=True).stdout
    )
    assert rows == [proposals.normalized(s).to_dict() for s in schemes]
    rnd = static.snapshot(study())
    for scheme in schemes:
        original = mechanisms.allocate(scheme, rnd, 100)
        normalized = mechanisms.allocate(proposals.normalized(scheme), rnd, 100)
        for before, after in zip(original, normalized):
            np.testing.assert_allclose(before, after, rtol=1e-12, atol=1e-12)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_browser_fixed_pay_matches_hand_calculated_fixtures_and_rejects_invalid_rules(tmp_path):
    from tests.test_mechanisms import make_round

    scheme = mechanisms.scheme(budget_ada=1, alpha=0, per_vote_ada=100).to_dict()
    rnd = make_round(2)
    round_data = {
        key: np.ones(2).tolist() if key in ("activity", "rationale") else value.tolist()
        for key, value in vars(rnd).items()
        if key != "actions"
    }
    round_data["actions"] = 1
    inp = tmp_path / "fixed.json"
    inp.write_text(json.dumps(dict(scheme=scheme, round=round_data)))
    script = (
        f"const C = require({json.dumps(str(website.WEB / 'checks.js'))});"
        f"const d = JSON.parse(require('fs').readFileSync({json.dumps(str(inp))}));"
        f"const source = require('fs').readFileSync({json.dumps(str(website.WEB / 'propose.js'))}, 'utf8');"
        "const vm = require('vm');"
        "const ctx = { D: {form: {defaults: d.scheme, fields: []}, meta: {}},"
        "document: {querySelector: () => null}, Checks: C };"
        "vm.createContext(ctx); vm.runInContext(source.replace(/start\\(\\);\\s*$/, ''), ctx);"
        "const paid = [10000, 100].map(pot => Array.from(C.allocate(d.scheme, d.round, pot)[0]));"
        "const unilateral = [10000, 90].map(pot => [0, 1].map(i => {"
        "const activity = [0, 0.5]; activity[i] = 1;"
        "return C.allocate(d.scheme, {...d.round, activity}, pot)[0][i]; }));"
        "const errors = [ {equal_share: 0.5}, {equal_share: 1}, {rationale_bonus: 1},"
        "{equal_share: 0.5, rationale_bonus: 1} ].map(change => {"
        "const s = {...d.scheme, ...change};"
        "const form = vm.runInContext('invalid(' + JSON.stringify(s) + ')', ctx);"
        "return [form, ...[10000, 100, 0].map(pot => {"
        "try { C.allocate(s, d.round, pot); return null; } catch (e) { return e.message; } })]; });"
        "console.log(JSON.stringify({paid, unilateral, errors}));"
    )
    out = json.loads(subprocess.run(["node", "-e", script], capture_output=True, check=True).stdout)
    assert out["paid"] == [[100, 100], [50, 50]]
    assert out["unilateral"] == [[100, 100], [60, 90]]
    for messages, field in zip(
        out["errors"], ["equal_share", "equal_share", "rationale_bonus", "equal_share"]
    ):
        assert all(message and field in message for message in messages)
