import json
import math
from pathlib import Path
import re
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest

from rss_gov import designs, experiment, website


def test_every_page_and_asset_ships_with_the_package():
    for name in [*website.PAGES, "methods.html", "nav.html", "inter-latin.woff2"]:
        assert (website.WEB / name).exists(), name
    for name in ("index.html", "methods.html", "propose.html", "nav.html"):
        assert (website.WEB / "ja" / name).exists(), f"ja/{name}"
    for path in (website.WEB / "methods.html", website.WEB / "ja" / "methods.html"):
        page = path.read_text()
        assert all(
            page.count(mark) == 1 for mark in ("<!--TOC-->", "<!--METHODS-->", "<!--EDIT-->")
        )


def test_pages_load_only_local_files():
    for name in (
        "index.html",
        "methods.html",
        "propose.html",
        "nav.html",
        "ja/index.html",
        "ja/methods.html",
        "ja/propose.html",
        "ja/nav.html",
    ):
        page = (website.WEB / name).read_text()
        sources = re.findall(r'(?:src|href)="([^"#]+)"', page)
        assert sources and all("//" not in s for s in sources), (name, sources)


def test_values_become_plain_json():
    out = website._plain(
        {"a": np.float64(0.123456789), "b": math.nan, "c": [np.int64(3), np.bool_(True)], 4: None}
    )
    assert out == {"a": 0.123456789, "b": None, "c": [3, True], "4": None}


def test_methods_page_renders_tables_and_contents(tmp_path):
    source = tmp_path / "METHODS.md"
    source.write_text(
        "# Methods\n\n## The axes\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n### Detail\n\nText.\n"
    )
    toc, body = website.methods(source)
    assert 'href="#the-axes"' in toc and 'href="#detail"' in toc
    assert '<div class="tablewrap"><table>' in body and "<td>2</td>" in body


def test_designs_link_to_where_their_idea_comes_from():
    config = experiment.load_config(Path(__file__).parents[1] / "config.yaml")
    by = {d.name: d for d in designs.every(config)}
    (paper,) = website._sources(config, by["middle_out_5m"])
    assert paper["url"].endswith("ExcludeKPayN/blob/main/paper.md")
    fee = website._sources(config, by["proposer_fee_fee_10k"])
    urls = [r["url"] for r in fee]
    assert "methods.html#paying-from-a-proposer-fee" in urls
    assert any(u.endswith("Benefit_principle") for u in urls)
    assert urls[-1].endswith("CIP-0050")  # it counts voting power up to L times the pledge
    assert [r["url"] for r in website._sources(config, by["by_pledge_L2_10m"])] == [urls[-1]]
    assert website._sources(config, by["by_power_10m"]) == []
    assert all(
        url.startswith(("https://", "methods.html#")) for _, url in config["sources"].values()
    )
    keys = {k for d in by.values() for k in d.sources}
    assert keys <= set(config["sources"])


def test_every_diagram_in_the_methods_page_exists(tmp_path):
    for filename in ("METHODS.md", "METHODS.ja.md"):
        source = (website.WEB.parents[2] / filename).read_text()
        names = website.FIGURE.findall(source)
        assert names and all((website.WEB / "figures" / f"{n}.svg").exists() for n in names)
    page = tmp_path / "METHODS.md"
    page.write_text(f"# M\n\nText.\n\n<!--FIGURE:{names[0]}-->\n\n*Caption.*\n")
    body = website.methods(page)[1]
    assert '<figure class="diagram"><svg' in body and "<!--FIGURE" not in body


def test_japanese_methods_preserves_every_linked_anchor():
    toc, body = website.methods(website.WEB.parents[2] / "METHODS.ja.md")
    required = (
        "in-short",
        "reading-the-frontier",
        "ranking-by-net-benefit-rankingpy",
        "how-the-five-measures-are-taken",
        "what-is-assumed-four-response-channels",
        "data",
        "community-approvals",
        "paying-from-a-proposer-fee",
        "the-building-blocks",
        "validation-gate",
        "tier-a-static-analysis-staticpy",
        "tier-c-measuring-real-reactions",
    )
    for anchor in required:
        assert f'id="{anchor}"' in body, anchor
        assert f'href="#{anchor}"' in toc, anchor


def test_the_top_up_diagram_quotes_the_scenarios_in_config_yaml():
    """web/figures/top-up.svg spells out the pledge scenarios: it must follow the config."""
    config = experiment.load_config(Path(__file__).parents[1] / "config.yaml")
    low, central, high = (config["scenarios"][k] for k in ("low", "central", "high"))
    svg = (website.WEB / "figures" / "top-up.svg").read_text()
    multiple = [f"{s['pledge_wealth_multiple']:g}×" for s in (low, central, high)]
    assert f"{multiple[0]}, {multiple[1]} or {multiple[2]}" in svg
    floor = [f"{s['pledge_min_return']:.0%}" for s in (low, central, high)]
    assert f"{floor[0]}, {floor[1]} or" in svg and f"{floor[2]} of the ADA added" in svg
    assert central["pledge_response"] == 0.25 and "a quarter" in svg


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_frontier_matches_pairwise_dominance_in_all_directions():
    """Keep ties, including with unpaid. Never let missing results count as zero."""
    points = [(0, 0), (0, 0), (1, -1), (1, -1), (2, -2), (1, -2), (-1, 1), (-2, 2)]
    directions = [(x, y) for x in (-1, 1) for y in (-1, 1)]
    script = f"""
        const pareto = require({json.dumps(str(website.WEB / "frontier.js"))});
        const points = {json.dumps(points)}.map(([x, y], id) => ({{ x, y, id }}));
        points.push({{ x: null, y: 5 }}, {{ x: 5, y: NaN }});
        const results = {json.dumps(directions)}.map(([x, y]) =>
          pareto(points, x > 0, y > 0).map(p => p.id));
        console.log(JSON.stringify(results));
    """
    output = json.loads(subprocess.check_output(["node", "-e", script]))
    for (dx, dy), result in zip(directions, output, strict=True):
        expected = [
            i
            for i, (x, y) in enumerate(points)
            if not any(
                (u, v) != (x, y) and dx * (u - x) >= 0 and dy * (v - y) >= 0 for u, v in points
            )
        ]
        assert sorted(result) == expected
        xs = [points[i][0] for i in result]
        assert xs == sorted(xs)


def test_ballot_version_preserves_v1_and_fails_closed_on_schema_changes(monkeypatch):
    scheme = website.mechanisms.Scheme(name="proportional_1m", budget_ada=1e6, alpha=1)
    settings = scheme.to_dict()
    original = "proportional_1m@ca8bbcada7e3fc827fc6f767d9bb99fc"
    assert website._vote_id(scheme) == original
    assert website._ballot_id(settings) == original
    assert website._ballot_id(settings | {"redistribute_cap": False}) == original
    with pytest.raises(ValueError):
        website._ballot_id(settings | {"redistribute_cap": True})
    with pytest.raises(ValueError):
        website._ballot_id(settings | {"power_share": 0.5})
    assert website._ballot_id(settings | {"redistribute_cap": True}, version=2) != original
    for change in (dict(budget_ada=2e6), dict(fee_ada=1), dict(alpha=0.5)):
        assert website._ballot_id(settings | change) != original
    assert website._ballot_id(settings, version=2) != original
    extended = settings | {"new_option": 0}
    with pytest.raises(ValueError):
        website._ballot_id(extended)
    monkeypatch.setitem(website._BALLOT_NEUTRAL, "new_option", 0)
    assert website._ballot_id(extended) == original
    with pytest.raises(ValueError):
        website._ballot_id(extended | {"new_option": 1})
    del settings["alpha"]
    with pytest.raises(ValueError):
        website._ballot_id(settings)


def test_v2_ballot_is_frozen_and_power_share_uses_v3():
    scheme = website.mechanisms.Scheme(
        name="issue_29_1m",
        budget_ada=1e6,
        fee_ada=False,
        n_pay=100,
        max_award_share=0.05,
        redistribute_cap=True,
        delegator_share=0.5,
        delegator_mode="per_drep",
        delegator_k_exclude=20,
        pledge_leverage=1.0,
    )
    original = "issue_29_1m@0e945cd664c3a3b82e5c036a1a748ad6"
    assert website._vote_id(scheme) == original
    settings = scheme.to_dict()
    for later in website._BALLOT_ADDED[3] | website._BALLOT_ADDED[4]:
        del settings[later]
    assert website._ballot_id(settings, version=2) == original
    with pytest.raises(ValueError):
        website._ballot_id(settings | {"new_option": 0}, version=2)
    for redistribute in (False, True):
        mixed = website.mechanisms.replace(scheme, redistribute_cap=redistribute, power_share=0.5)
        with pytest.raises(ValueError):
            website._ballot_id(mixed.to_dict(), version=2)
        assert website._vote_id(mixed) == website._ballot_id(mixed.to_dict(), version=3)
    del settings["redistribute_cap"]
    with pytest.raises(ValueError):
        website._ballot_id(settings, version=2)


V3_BALLOT = "power_plus_pledge_1m@4ccfe77e768556f1b240450462cb774d"


def test_v3_ballot_is_frozen_and_each_later_block_uses_v4():
    two_pots = website.mechanisms.Scheme(
        name="power_plus_pledge_1m",
        budget_ada=1e6,
        k_exclude=30,
        activity_gate=0.7,
        pledge_leverage=1.0,
        power_share=0.5,
    )
    assert website._vote_id(two_pots) == V3_BALLOT
    for change in (
        dict(pledge_pot_rate=0.08),
        dict(base_per_vote_ada=50.0),
        dict(base_per_vote_ada=50.0, base_n_pay=100, base_max_share=0.25),
        dict(fee_ada=10_000.0, fee_tops_up=True),
    ):
        changed = website.mechanisms.replace(two_pots, **change)
        settings = changed.to_dict()
        assert website._vote_id(changed) == website._ballot_id(settings, version=4) != V3_BALLOT
        with pytest.raises(ValueError):
            website._ballot_id(settings, version=3)
    locked = website.mechanisms.replace(two_pots, lock_above_ada=5e7)
    assert website._vote_id(locked) == website._ballot_id(locked.to_dict(), version=5)
    with pytest.raises(ValueError):
        website._ballot_id(locked.to_dict(), version=4)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_frontier_shares_axes_and_protects_outlying_frontiers_across_responses():
    script = """
        const assert = require("node:assert/strict");
        const { frontierData } = require(process.argv[1]);
        const x = { name: "tau67", better: "higher" };
        const y = { name: "participation", better: "higher" };
        const scenarios = ["low", "central", "high"];
        const value = (d, key, sc) => d[key][scenarios.indexOf(sc)];
        const ordinary = { tau67: [1, 2, 3], participation: [.01, .03, .06] };
        const outlier = { tau67: [-1, -1, -1], participation: [-.15, -.1, 0] };
        const designs = [...Array(20).fill(ordinary), outlier];
        const data = (sc, full = false) =>
          frontierData(designs, scenarios, sc, x, y, value, "", full);
        for (const [i, sc] of scenarios.entries()) {
          const d = data(sc);
          assert.equal(d.canZoom, true);
          assert.equal(d.shown.length, i === 2 ? 22 : 21);
          assert.equal(d.edge[0].x, i + 1);
          assert.deepEqual(d.scalePoints, data("low").scalePoints);
          assert.equal(Math.max(...d.scalePoints.map(p => p.y)), .06);
          assert.equal(Math.min(...d.scalePoints.map(p => p.y)), 0);
          assert.equal(Math.min(...data(sc, true).scalePoints.map(p => p.y)), -.15);
        }
        // A point on even one response's frontier must prevent cropping for all.
        outlier.tau67[0] = 4;
        assert.equal(data("central").canZoom, false);
        // The same protection applies if only the earlier frontier needs it.
        outlier.tau67[0] = -1;
        designs.push({ ...ordinary, tau67: [6, 6, 6], proposal: { submitted: "2026-08-02" } });
        outlier.tau67[1] = 5;
        const d = data("high");
        assert.equal(d.canZoom, false);
        assert.equal(d.prior[0].x, 3);
        assert.equal(d.edge[0].x, 6);
    """
    subprocess.run(["node", "-e", script, str(website.WEB / "frontier.js")], check=True)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_fee_frontier_keeps_zero_cost_ties_and_unpaid_on_either_axis():
    script = """
        const assert = require("node:assert/strict");
        const {frontierData} = require(process.argv[1]);
        const cost = {name: "annual_cost_ada", better: "lower"};
        const gain = {name: "participation", better: "higher"};
        const fees = Array.from({length:54}, (_, i) => ({annual_cost_ada:0, participation:i%3}));
        for (const [x,y,key] of [[cost,gain,"x"],[gain,cost,"y"]]) {
          for (const full of [false,true]) {
            const d = frontierData(fees, ["low","central","high"], "central",
              x,y,(s,k) => s[k],"",full);
            assert.equal(d.shown.length,55);
            assert.deepEqual(d.unpaid,{x:0,y:0});
            assert(d.shown.includes(d.unpaid));
            assert(d.scalePoints.every(p => p[key] === 0));
            assert.equal(d.edge.length,18);
            assert(d.edge.every(p => p.design.participation === 2));
          }
        }
    """
    subprocess.run(["node", "-e", script, str(website.WEB / "frontier.js")], check=True)


def test_the_cost_axis_shows_what_the_treasury_pays_and_keeps_payouts():
    axis = experiment.Axis("annual_cost_ada", "Treasury cost", "ADA/year", "lower", 500_000)
    summary = pd.DataFrame(
        dict(
            scheme=["budget", "mixed", "fee"],
            annual_cost_ada_diff=800_000,
            annual_cost_ada_diff_ci=20_000,
            annual_cost_ada_verdict=-1,
            treasury_cost_ada_diff=[800_000, 400_000, 0],
            treasury_cost_ada_diff_ci=[20_000, 10, 0],
        )
    )
    website._treasury_costs(summary, axis)
    assert summary.annual_cost_ada_diff.tolist() == [800_000, 400_000, 0]
    assert summary.annual_cost_ada_diff_ci.tolist() == [20_000, 10, 0]
    assert summary.annual_cost_ada_verdict.tolist() == [-1, 0, 0]
    assert summary.payout_diff.eq(800_000).all()
    assert summary.payout_diff_ci.eq(20_000).all()


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_every_published_design_has_a_funding_label():
    script = """
        const fs = require("node:fs"), assert = require("node:assert/strict");
        global.window = {};
        global.addEventListener = () => {};
        global.document = {querySelector: () => null, querySelectorAll: () => []};
        const [data, common] = process.argv.slice(1).map((p) => fs.readFileSync(p, "utf8"));
        eval(data);
        const {pays, paysShort} = eval(common + ";({pays, paysShort})");
        for (const s of window.RSS.designs) {
            assert.equal(typeof s.fee, "number", s.name);
            assert.equal(typeof s.budget, "number", s.name);
            assert.ok(pays(s) && paysShort(s), s.name);
        }
    """
    data = Path(__file__).parents[1] / "results/site/data.js"
    subprocess.run(["node", "-e", script, data, website.WEB / "common.js"], check=True)
