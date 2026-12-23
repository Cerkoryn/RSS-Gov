"""Net benefit: the score, its interval, and the browser's copy (web/ranking.js)."""

import json
import shutil
import subprocess
from types import SimpleNamespace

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
    frame = pd.DataFrame(rows)
    return frame.assign(treasury_cost_ada=frame.annual_cost_ada)  # no fee: the Treasury pays all


def inputs(scenarios=SCENARIOS):
    frame = runs()
    return ranking.inputs(frame, scenarios, frame.groupby("scheme").split_gain.first())


def with_treasury_share(design, t):
    """The same design where proposers pay all but `t` of it in every run."""
    part = np.diag([1.0, 1.0, 1.0, t, 1.0])
    return dict(
        design,
        mean=design["mean"] @ part,
        cov=np.array([part @ cov @ part for cov in design["cov"]]),
    )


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


def test_each_action_a_fee_puts_off_costs_the_same_in_every_scenario_and_no_luck():
    designs = inputs()
    plain = ranking.table(designs, VALUE, 1.0, SCENARIOS, RULE).set_index("scheme")
    designs["risky"]["forgone"] = 40 * 50_000.0
    table = ranking.table(designs, VALUE, 1.0, SCENARIOS, RULE).set_index("scheme")
    before, after = plain.loc["risky"], table.loc["risky"]
    assert list(after[SCENARIOS]) == pytest.approx(list(before[SCENARIOS] - 2e6))
    assert after.floor_margin == pytest.approx(before.floor_margin - 2e6)
    assert (after.ci, after.floor_ci) == (before.ci, before.floor_ci)
    k = after.worth_from  # the gains must pay for it too
    assert ranking.score(designs["risky"], VALUE, 1.0, k=k)[0][1] == pytest.approx(0, abs=1)
    pd.testing.assert_series_equal(table.loc["buys", SCENARIOS], plain.loc["buys", SCENARIOS])
    # it is shaken like the Sybil loss: where it decides who leads, some draws go either way
    lead = plain.loc["risky", "score"] - plain.loc["buys", "score"]
    designs["risky"]["forgone"] = lead
    shaken = ranking.table({k: designs[k] for k in ("risky", "buys")}, VALUE, 1.0, SCENARIOS, RULE)
    assert (shaken.set_index("scheme")["first"][["risky", "buys"]] > 0.1).all()


def test_what_the_treasury_pays_is_read_run_by_run_not_as_a_share_of_the_payout():
    """A budget paid in full beside fees that vary: the luck is in the fees, not in the budget."""
    frame = runs()
    fees = np.random.default_rng(1).normal(4e5, 1e5, len(frame))
    paid = frame.scheme == "gamed"
    frame.loc[paid, "annual_cost_ada"] = 2e6 + fees[paid]
    frame.loc[paid, "treasury_cost_ada"] = 2e6
    d = ranking.inputs(frame, SCENARIOS, frame.groupby("scheme").split_gain.first() * 0)["gamed"]
    by, half = ranking.score(d, VALUE, 1.0)
    assert by == pytest.approx([1e6 - 1.25e6 - 2e6] * 3) and half == pytest.approx([0] * 3, abs=1)
    study = SimpleNamespace(
        config=dict(ranking=dict(lock_score="lock_leaks", score="central")), results=None
    )
    mean, ci = ranking.paid_by_proposers(study, frame)["gamed", "central"]
    mine = fees[paid & (frame.scenario == "central")]
    assert mean == pytest.approx(mine.mean())
    assert ci == pytest.approx(1.96 * mine.std(ddof=1) / np.sqrt(len(mine)))


def test_a_design_that_locks_pay_is_scored_where_its_lock_leaks():
    config = dict(ranking=dict(lock_score="lock_leaks", score="central"))
    rows = [("unpaid", "central", 0), ("plain", "central", 1), ("plain", "low", 2)]
    rows += [("locked", s, i) for i, s in enumerate(("low", "central", "lock_leaks"), 3)]
    frame = pd.DataFrame(rows, columns=["scheme", "scenario", "x"])
    read = ranking.official(SimpleNamespace(config=config), frame).set_index(["scheme", "scenario"])
    assert read.x["locked", "central"] == 5 and read.x["locked", "low"] == 3
    assert read.x["plain", "central"] == 1 and read.x["unpaid", "central"] == 0
    assert "lock_leaks" not in read.index.get_level_values("scenario") and len(read) == 5


@pytest.mark.parametrize("t", [0, 0.5, 1])
def test_only_treasury_spending_counts_toward_cost_and_the_loss_allowance(t):
    d = with_treasury_share(inputs()["gamed"], t)
    floor = dict(RULE, share=0.5)
    # 1M of gains, 2M of payouts and 40% split gain. Even at t=0, the
    # 1.5x split penalty puts net benefit below zero, with no fee allowance.
    value = [1e8, 0, 0]
    expected = 1e6 - 2e6 * (t + 1.5 * 0.4)
    assert ranking.score(d, value, 1.5)[0] == pytest.approx([expected] * 3)
    margin, _, state = ranking.floor_margin(d, value, 1.5, floor)
    assert margin == pytest.approx(expected + 0.5 * t * 2e6)
    assert state == "below"
    row = ranking.table({"d": d}, value, 1.5, SCENARIOS, floor).set_index("scheme").loc["d"]
    assert row.worth_from == pytest.approx(2 * (t + 1.5 * 0.4))
    d["split"] = 0
    row = ranking.table({"d": d}, value, 1.5, SCENARIOS, floor).set_index("scheme").loc["d"]
    assert row.worth_from == pytest.approx(2 * t)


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


def test_warning_margin_uses_paired_cost_covariance_and_three_states():
    frame = runs()
    d = inputs()["buys"]
    margin, half, state = ranking.floor_margin(d, VALUE, 1.0, RULE)
    weak = frame[frame.scenario == "low"].set_index(["scheme", "seed"])
    diff = weak.loc["buys", list(ranking.COLUMNS)] - weak.loc["unpaid", list(ranking.COLUMNS)]
    sample = (
        diff[list(ranking.GAINS)].to_numpy() @ VALUE - (1 - RULE["share"]) * diff.annual_cost_ada
    )
    assert margin == pytest.approx(sample.mean())
    assert half == pytest.approx(1.96 * sample.std(ddof=1) / np.sqrt(len(sample)))
    for mean, expected in [(-3, "below"), (0, "overlap"), (3, "above")]:
        # Perfect gain/cost correlation cancels in the margin, unlike treating cost as fixed.
        sample = np.array([[0, 0, 0, 0, 0], [2, 0, 0, 4, 4]])
        cov = np.cov(sample, rowvar=False) / len(sample)
        design = dict(mean=np.array([[mean, 0, 0, 0, 0]]), cov=np.array([cov]), split=0)
        got = ranking.floor_margin(design, [1, 0, 0], 1, dict(floor=0, share=0.5))
        assert got[:2] == pytest.approx((mean, 0))
        assert got[2] == expected
    # A nonzero interval spanning the line is unresolved even with a negative mean.
    d["mean"][0] = [-1e-3, 0, 0, 0, 0]
    assert ranking.floor_margin(d, VALUE, 1.0, RULE)[2] == "overlap"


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
    assert some[1] == pytest.approx(all_seeds[1])
    subset = few[few.scenario == "low"].set_index(["scheme", "seed"])
    diff = subset.loc["buys", list(ranking.COLUMNS)] - subset.loc["unpaid", list(ranking.COLUMNS)]
    sample = diff.to_numpy() @ ranking._weights(b, VALUE, 1.0)
    assert ranking.score(b, VALUE, 1.0)[0][0] == pytest.approx(sample.mean())
    assert some[0] == pytest.approx(1.96 * sample.std(ddof=1) / np.sqrt(len(sample)))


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


@pytest.fixture
def outreach(tmp_path):
    """Noncontiguous seeds, unequal case sizes, different unpaid worlds and correlated costs."""
    rows, samples = [], {}
    for scenario in ranking.OUTREACH_SCENARIOS:
        for seed in [2, 7, 9, 12] if scenario == "central" else [2, 7, 9]:
            base = np.array([0.3, 20, 0.01, 0, 0]) + seed * np.array([0.001, 1, 0, 0, 0])
            if scenario == "central_no_reach":
                base += [0.1, 50, 0.2, 100, 100]
            for name, factor in [("unpaid", 0), ("paid", 1), ("proposal_1", 2)]:
                cost = 1e5 + seed * 1000 + (seed * 200 if scenario == "central_no_reach" else 0)
                effect = factor * np.array([seed * 0.001, seed / 2, 0.002, cost, cost])
                if scenario == "central_no_reach":
                    effect[:2] += factor * np.array([seed * 0.0001, 2 - seed / 5])
                if name == "proposal_1":  # proposers pay for it
                    effect[3] = 0
                samples[name, scenario, seed] = effect
                rows.append(
                    dict(
                        scheme=name,
                        scenario=scenario,
                        seed=seed,
                        **dict(zip(ranking.COLUMNS, base + effect)),
                    )
                )
    pd.DataFrame(
        dict(scheme=["paid", "proposal_1"], split_gain=[0.2, 0.3], forgone_actions=[0.0, 40.0])
    ).to_csv(tmp_path / "static.csv", index=False)
    config = dict(ranking=dict(score="central", lock_score="lock_leaks", forgone_action_ada=50_000))
    return SimpleNamespace(results=tmp_path, config=config), pd.DataFrame(rows), samples


def test_outreach_uses_shared_seeds_unpaid_pairs_and_covariance_of_within_seed_changes(outreach):
    study, frame, samples = outreach
    designs = ranking.outreach_inputs(study, frame.sample(frac=1, random_state=3))
    assert set(designs) == {"paid", "proposal_1"}
    for name, design in designs.items():
        assert design["mean"].shape == (3, 5) and design["cov"].shape == (3, 5, 5)
        assert design["n"] == 3
        on, off = (
            np.array([samples[name, scenario, seed] for seed in [2, 7, 9]])
            for scenario in ranking.OUTREACH_SCENARIOS
        )
        scores, half = ranking.score(design, VALUE, 1.4)
        for i, values in enumerate([on, off, off - on]):
            np.testing.assert_allclose(design["mean"][i], values.mean(axis=0), atol=1e-10)
            np.testing.assert_allclose(design["cov"][i], np.cov(values, rowvar=False) / 3)
            score = values @ ranking._weights(design, VALUE, 1.4)
            # both cases put off the same 40 actions, so that cost is not in the change
            forgone = 40 * 50_000 if name == "proposal_1" and i < 2 else 0
            assert scores[i] == pytest.approx(score.mean() - forgone)
            assert half[i] == pytest.approx(1.96 * score.std(ddof=1) / np.sqrt(3))
    assert designs["paid"]["split"] == 0.2
    # Combining independent case intervals would discard their shared luck.
    design = designs["paid"]
    _, half = ranking.score(design, VALUE, 1.4)
    assert half[2] != pytest.approx(np.hypot(half[0], half[1]))


def test_outreach_does_not_rank_incomplete_or_duplicate_pairs(outreach):
    study, frame, _ = outreach
    missing = (frame.scheme == "paid") & (frame.scenario == "central_no_reach") & (frame.seed == 7)
    with pytest.raises(ValueError, match="missing shared seed pairs for paid"):
        ranking.outreach_inputs(study, frame[~missing])
    unpaid = (frame.scheme == "unpaid") & (frame.scenario == "central_no_reach") & (frame.seed == 7)
    with pytest.raises(ValueError, match="unmatched unpaid seeds"):
        ranking.outreach_inputs(study, frame[~unpaid])
    with pytest.raises(ValueError, match="duplicate"):
        ranking.outreach_inputs(study, pd.concat([frame, frame.iloc[:1]]))


def test_outreach_handles_unavailable_scenarios_and_no_action_synthetic_outcomes(outreach):
    study, frame, _ = outreach
    assert ranking.outreach_inputs(study, frame[frame.scenario == "central"]) == {}
    assert ranking.outreach_inputs(study, frame[frame.scheme != "unpaid"]) == {}
    frame.loc[(frame.scheme == "paid") & (frame.seed == 7), "participation"] = np.nan
    assert {d["n"] for d in ranking.outreach_inputs(study, frame).values()} == {2}
    frame.loc[(frame.scheme == "paid") & (frame.seed == 9), "participation"] = np.nan
    designs = ranking.outreach_inputs(study, frame)
    assert {d["n"] for d in designs.values()} == {1}
    assert all(np.isnan(d["cov"]).all() for d in designs.values())
    frame.loc[(frame.scheme == "paid") & (frame.seed == 2), "participation"] = np.nan
    assert ranking.outreach_inputs(study, frame) == {}


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
@pytest.mark.parametrize("t", [0, 0.5, 1])
def test_browser_ranking_matches_python(tmp_path, t):
    designs = inputs()
    short = inputs(["high"])  # stands in for the first six months
    for group in (designs, short):
        for name, share in (("gamed", t), ("buys", t), ("risky", 1 - t)):
            group[name] = with_treasury_share(group[name], share)
            group[name]["forgone"] = (1 - share) * 2e6
        group["buys"]["split"] = 0.2
    designs["gamed"]["mean"][:, 0] += 0.07
    upper = np.triu_indices(len(ranking.COLUMNS))
    exported = {
        n: dict(
            m=d["mean"].tolist(),
            c=[cov[upper].tolist() for cov in d["cov"]],
            s=d["split"],
            f=d["forgone"],
            outreach=dict(m=d["mean"].tolist(), c=[cov[upper].tolist() for cov in d["cov"]], n=30),
            p=short[n]["mean"][0].tolist(),
            pc=[cov[upper].tolist() for cov in short[n]["cov"]],
        )
        for n, d in designs.items()
    }
    exported["buys"]["lock"] = {k: exported["gamed"][k] for k in ("m", "c")}  # stands in for them
    (tmp_path / "in.json").write_text(json.dumps(exported))
    script = (
        f"const R = require({json.dumps(str(website.WEB / 'ranking.js'))});"
        f"const d = JSON.parse(require('fs').readFileSync({json.dumps(str(tmp_path / 'in.json'))}));"
        f"const out = R.outreach(d, {json.dumps(VALUE)}, 1.5);"
        f"const go = (x) => R.table(x, {json.dumps(VALUE)}, 1.5, {ranking.SHAKE}, {json.dumps(RULE)})"
        ".map((r) => ({ ...r, outreach: out[r.name], worthFrom: r.worthFrom === Infinity ? 'inf' : r.worthFrom }));"
        "const { risky, ...rest } = d;"  # the filters of the page leave a part of the designs
        "console.log(JSON.stringify([go(d), go(rest)]));"
    )
    run = subprocess.run(["node", "-e", script], capture_output=True, check=True)
    got, filtered = json.loads(run.stdout)
    want = ranking.table(designs, VALUE, 1.5, SCENARIOS, RULE, short)
    part = {n: d for n, d in designs.items() if n != "risky"}
    part = ranking.table(part, VALUE, 1.5, SCENARIOS, RULE, short)
    assert [r["name"] or "unpaid" for r in filtered] == list(part.scheme)
    assert [r["first"] for r in filtered] == list(part["first"])
    assert [r["behind"] for r in filtered] == pytest.approx(list(part.behind), rel=1e-9)
    assert [r["name"] or "unpaid" for r in got] == list(want.scheme)
    for row, (_, ref) in zip(got, want.iterrows()):
        assert row["score"] == pytest.approx(ref.score, rel=1e-9)
        assert row["ci"] == pytest.approx(ref.ci, rel=1e-9, abs=1e-6)
        assert row["by"] == pytest.approx(list(ref[SCENARIOS]), rel=1e-9)
        assert row["behind"] == pytest.approx(ref.behind, rel=1e-9)
        assert row["floor"] == bool(ref.floor)
        assert row["floorState"] == ref.floor_state
        assert row["floorMargin"] == pytest.approx(ref.floor_margin, abs=1e-6)
        assert row["floorCi"] == pytest.approx(ref.floor_ci, abs=1e-6)
        assert row["short"] == pytest.approx(ref.short, rel=1e-9, abs=1e-6)
        assert row["shortCi"] == pytest.approx(ref.short_ci, rel=1e-9, abs=1e-6)
        if row["worthFrom"] is None:
            assert np.isnan(ref.worth_from)
        elif row["worthFrom"] == "inf":
            assert np.isinf(ref.worth_from)
        else:
            assert row["worthFrom"] == pytest.approx(ref.worth_from, rel=1e-9)
        assert row["first"] == ref["first"]
        if row["name"]:
            by, half = ranking.score(designs[row["name"]], VALUE, 1.5)
            by[2] += designs[row["name"]]["forgone"]  # not in the change between the cases
            assert row["outreach"]["by"] == pytest.approx(by)
            assert row["outreach"]["half"] == pytest.approx(half, abs=1e-6)
        assert ("lock" in row) == (row["name"] == "buys")
        if "lock" in row:
            leaks = {
                **designs["buys"],
                "mean": designs["gamed"]["mean"],
                "cov": designs["gamed"]["cov"],
            }
            by, half = ranking.score(leaks, VALUE, 1.5)
            assert row["lock"]["by"] == pytest.approx(by)
            assert row["lock"]["half"] == pytest.approx(half, abs=1e-6)
