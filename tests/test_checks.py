"""The browser's exact checks (web/checks.js) give the same answers as static.analyse."""

import json
import math
import shutil
import subprocess
from types import SimpleNamespace

import pytest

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
]


def study():
    world = make_world()
    world.acct_count[::3] = 2.5  # some accounts stand for several, as in the real table
    return SimpleNamespace(
        world=world,
        params=make_params(),
        data=SimpleNamespace(params={"drep_deposit": 500_000_000}),
        config={"sybil": {"outsider_ada": [1_000_000, 30_000_000]}},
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
