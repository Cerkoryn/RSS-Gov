"""Net benefit: the score, its interval, and the browser's copy (web/ranking.js)."""

import json
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest

from rss_gov import ranking, website

SCENARIOS = ["low", "central", "high"]
VALUE = [1e8, 1.25e6, 4.5e8]  # ADA a year per unit: participation share, DRep, backing share
RULE = dict(score=1, floor=0, share=0.25)  # score in central; marked if low loses over 25% of cost


def runs(seeds=30):
    """Paired runs: unpaid, a design that buys gains, a cheap one that splitting can game, and
    one that buys more than any with central reactions but nothing with weak ones."""
    rng = np.random.default_rng(7)
    rows = []
    for scenario, strength in zip(SCENARIOS, [0.5, 1.0, 2.0]):
        for seed in range(seeds):
            luck = rng.normal(0, 0.01)
            base = dict(participation=0.25 + luck, tau67=19 + 10 * luck, backing=0.007)
            rows.append(
                dict(
                    scheme="unpaid",
                    scenario=scenario,
                    seed=seed,
                    **base,
                    annual_cost_ada=0.0,
                    split_gain=0.0,
                )
            )
            rows.append(
                dict(
                    scheme="buys",
                    scenario=scenario,
                    seed=seed,
                    participation=base["participation"] + 0.04 * strength + rng.normal(0, 0.005),
                    tau67=base["tau67"] + 3 * strength,
                    backing=0.009,
                    annual_cost_ada=5e6 + rng.normal(0, 1e5),
                    split_gain=0.0,
                )
            )
            rows.append(
                dict(
                    scheme="gamed",
                    scenario=scenario,
                    seed=seed,
                    participation=base["participation"] + 0.01,
                    tau67=base["tau67"] - 1,
                    backing=0.007,
                    annual_cost_ada=2e6,
                    split_gain=0.4,
                )
            )
            rows.append(
                dict(
                    scheme="risky",
                    scenario=scenario,
                    seed=seed,
                    participation=base["participation"] + (0 if strength < 1 else 0.2),
                    tau67=base["tau67"],
                    backing=0.007,
                    annual_cost_ada=5e6,
                    split_gain=0.0,
                )
            )
    return pd.DataFrame(rows)


def inputs(scenarios=SCENARIOS):
    frame = runs()
    return ranking.inputs(frame, scenarios, frame.groupby("scheme").split_gain.first())


def test_net_benefit_is_gains_at_the_stated_values_minus_cost_and_what_splitting_takes():
    designs = inputs()
    assert set(designs) == {"buys", "gamed", "risky"}
    d = designs["gamed"]
    by, half = ranking.score(d, VALUE, sybil_loss=1.0)
    # +1 point of participation, -1 DRep, no pledge change; 2M ADA cost plus 0.8M taken by splitting
    assert by == pytest.approx([1e6 - 1.25e6 - 2e6 - 0.8e6] * 3)
    assert half == pytest.approx([0, 0, 0], abs=1e-3)
    # ranked by the central net benefit alone, paying nothing at zero
    table = ranking.table(designs, VALUE, 1.0, SCENARIOS, RULE).set_index("scheme")
    assert table.loc["risky", "score"] > table.loc["buys", "score"] > 0
    assert list(table.index) == ["risky", "buys", "unpaid", "gamed"]
    assert table.loc["buys", "floor"] and not table.loc["risky", "floor"]
    assert table.loc["unpaid", "score"] == 0 and np.isnan(table.loc["unpaid", "worth_from"])
    # gains worth k times as much: the break-even k is where the central score crosses zero
    k = table.loc["buys", "worth_from"]
    assert ranking.score(designs["buys"], VALUE, 1.0, k=k)[0][1] == pytest.approx(0, abs=1)
    assert table["first"].sum() == pytest.approx(1)
    assert table.loc["risky", "first"] > 0.5  # a big loss if reactions are weak moves no rank


def test_a_big_loss_with_weak_reactions_marks_a_design_and_does_not_move_it():
    designs = inputs()
    table = ranking.table(designs, VALUE, 1.0, SCENARIOS, RULE).set_index("scheme")
    for name in designs:
        cost = designs[name]["mean"][0, 3]
        assert table.loc[name, "floor"] == (table.loc[name, "low"] >= -0.25 * cost)
    looser = ranking.table(designs, VALUE, 1.0, SCENARIOS, dict(RULE, share=1.0))
    assert looser.floor.sum() > table.floor.sum() and list(looser.scheme) == list(table.index)


def test_a_design_ties_with_the_first_when_the_gap_is_within_the_luck_of_both():
    designs = inputs()
    table = ranking.table(designs, VALUE, 1.0, SCENARIOS, RULE).set_index("scheme")
    assert list(table.index[table.ties]) == ["risky"]  # the first ties with itself only
    # the same two with far more luck in their runs
    for d in designs.values():
        d["cov"] = d["cov"] + np.eye(len(ranking.COLUMNS)) * 1e-2
    table = ranking.table(designs, VALUE, 1.0, SCENARIOS, RULE).set_index("scheme")
    gap = table.loc["risky", "score"] - table.loc["buys", "score"]
    luck = np.hypot(table.loc["risky", "ci"], table.loc["buys", "ci"])
    assert table.loc["buys", "ties"] == (gap <= luck) and table.loc["buys", "ties"]


def test_treasury_money_counts_for_more_than_a_fee_but_not_in_the_floor():
    designs = inputs()
    designs["gamed"]["treasury"] = 0.0  # paid by a proposer fee
    for name, weight in [("buys", 1.5), ("gamed", 1.0)]:
        plain, _ = ranking.score(designs[name], VALUE, 1.0)
        dear, _ = ranking.score(designs[name], VALUE, 1.0, treasury=1.5)
        spent = designs[name]["mean"][:, 3] * (1 + designs[name]["split"])
        assert dear == pytest.approx(plain - (weight - 1) * spent)
    table = ranking.table(designs, VALUE, 1.0, SCENARIOS, RULE, treasury=1.5).set_index("scheme")
    plain = ranking.table(designs, VALUE, 1.0, SCENARIOS, RULE).set_index("scheme")
    assert (table.floor == plain.floor).all()  # the floor counts every ADA as one
    assert table.loc["buys", "score"] < plain.loc["buys", "score"]
    assert table.loc["gamed", "score"] == pytest.approx(plain.loc["gamed", "score"])


def test_the_interval_comes_from_the_paired_seeds():
    designs = inputs()
    d = designs["buys"]
    by, half = ranking.score(d, VALUE, 1.0)
    frame = runs()
    per_seed = []
    for seed in range(30):
        row = frame[(frame.seed == seed) & (frame.scenario == "central")].set_index("scheme")
        cols = [*ranking.COLUMNS]
        diff = row.loc["buys", cols] - row.loc["unpaid", cols]
        total = diff.participation * VALUE[0] + diff.tau67 * VALUE[1]
        per_seed.append(total + diff.backing * VALUE[2] - diff.annual_cost_ada)
    assert by[1] == pytest.approx(np.mean(per_seed))
    assert half[1] == pytest.approx(1.96 * np.std(per_seed, ddof=1) / np.sqrt(30))


def test_reactions_may_be_run_on_different_numbers_of_seeds():
    """Only the score's reactions need them all; the others keep their own, wider intervals."""
    frame = runs()
    few = frame[(frame.scenario == "central") | (frame.seed < 10)]
    split = frame.groupby("scheme").split_gain.first()
    a, b = (ranking.inputs(f, SCENARIOS, split)["buys"] for f in (frame, few))
    assert b["mean"][1] == pytest.approx(a["mean"][1]) and b["mean"][0] != pytest.approx(
        a["mean"][0], rel=1e-9
    )
    (_, all_seeds), (_, some) = (ranking.score(d, VALUE, 1.0) for d in (a, b))
    assert some[1] == pytest.approx(all_seeds[1]) and some[0] > all_seeds[0]


def test_config_values_are_ada_a_year_per_unit():
    config = {
        "ranking": {
            "value": {
                "participation": {"per": 0.01, "ada": 1e6},
                "tau67": {"per": 1, "ada": 2e6},
                "backing": {"per": 0.01, "ada": 3e6},
            },
            "sybil_loss": 2,
        }
    }
    assert ranking.values(config) == ([1e8, 2e6, 3e8], 2.0)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_browser_ranking_matches_python(tmp_path):
    designs = inputs()
    designs["gamed"]["treasury"] = 0.0  # paid by a proposer fee
    short = inputs(["high"])  # stands in for the first six months
    upper = np.triu_indices(len(ranking.COLUMNS))
    exported = {
        n: dict(
            m=d["mean"].tolist(),
            c=[cov[upper].tolist() for cov in d["cov"]],
            s=d["split"],
            t=d["treasury"],
            p=short[n]["mean"][0].tolist(),
            pc=[cov[upper].tolist() for cov in short[n]["cov"]],
        )
        for n, d in designs.items()
    }
    (tmp_path / "in.json").write_text(json.dumps(exported))
    script = (
        f"const R = require({json.dumps(str(website.WEB / 'ranking.js'))});"
        f"const d = JSON.parse(require('fs').readFileSync({json.dumps(str(tmp_path / 'in.json'))}));"
        f"console.log(JSON.stringify(R.table(d, {json.dumps(VALUE)}, 1.5, {ranking.SHAKE}, {json.dumps(RULE)}, 1.3)"
        ".map((r) => ({ ...r, worthFrom: r.worthFrom === Infinity ? 'inf' : r.worthFrom }))));"
    )
    got = json.loads(subprocess.run(["node", "-e", script], capture_output=True, check=True).stdout)
    for n in short:
        short[n]["treasury"] = designs[n]["treasury"]
    want = ranking.table(designs, VALUE, 1.5, SCENARIOS, RULE, short, treasury=1.3)
    assert [r["name"] or "unpaid" for r in got] == list(want.scheme)
    for row, (_, ref) in zip(got, want.iterrows()):
        assert row["score"] == pytest.approx(ref.score, rel=1e-9)
        assert row["ci"] == pytest.approx(ref.ci, rel=1e-9, abs=1e-6)
        assert row["by"] == pytest.approx(list(ref[SCENARIOS]), rel=1e-9)
        assert row["behind"] == pytest.approx(ref.behind, rel=1e-9)
        assert row["floor"] == bool(ref.floor)
        assert row["ties"] == bool(ref.ties)
        assert row["short"] == pytest.approx(ref.short, rel=1e-9, abs=1e-6)
        assert row["shortCi"] == pytest.approx(ref.short_ci, rel=1e-9, abs=1e-6)
        if row["worthFrom"] is None:
            assert np.isnan(ref.worth_from)
        elif row["worthFrom"] == "inf":
            assert np.isinf(ref.worth_from)
        else:
            assert row["worthFrom"] == pytest.approx(ref.worth_from, rel=1e-9)
        assert row["first"] == pytest.approx(ref["first"], abs=0.05)  # different random draws
