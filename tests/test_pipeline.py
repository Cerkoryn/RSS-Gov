"""The steps the workflows chain together, end to end on a tiny synthetic study."""

from dataclasses import replace
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from rss_gov import calibrate, cli, dataset, designs, experiment, model, proposals, report
from rss_gov import mechanisms, ranking, website
from tests.conftest import make_params

CONFIG = Path(__file__).parents[1] / "config.yaml"
IDEAS = ("proportional", "capped", "skipped_paid_quarter", "proposer_fee", "locked_pay")
PROPOSAL = dict(name="Flat test", alpha=0.0, k_exclude=3, author="tester", hypothesis="why")


@pytest.fixture
def study(pull, monkeypatch):
    """The real config, shrunk: few epochs, seeds, budgets and designs on the synthetic pull."""
    monkeypatch.setattr(calibrate, "FIRST_VOTING_EPOCH", 560)
    monkeypatch.setattr(
        calibrate, "ahead", lambda data, *a: data.closed()[["proposal_id"]].assign(salience=0.0)
    )
    config = experiment.load_config(CONFIG)
    config.update(results=str(pull / "results"), data=str(pull))
    config["programme"]["epochs"] = 6
    config["ranking"]["short_epochs"] = 3
    d = config["designs"]
    d.update(seeds=3, check_seeds=1, budgets_ada=[1_000_000, 5_000_000])
    d["more_seeds"] = dict(low=2, high=2, central_abstainers_stay=2, central_size_pull=2)
    d["grid"].update(split=["equal", "pledge"], skip=[0, 30], next={}, delegators=[0, 0.8])
    d["ideas"] = [i for i in d["ideas"] if i["name"] in IDEAS]
    d["ideas"][-1]["rule"]["lock_above_ada"] = 2_000_000  # the synthetic DReps hold 1M to 6M
    data = dataset.load(pull)
    params = make_params()
    world = calibrate.build_world(data, data.tip_epoch, params)
    scenarios = {k: model.Scenario(k, **(v or {})) for k, v in config["scenarios"].items()}
    study = experiment.Study(config, data, params, world, scenarios, validation_passed=True)
    checks = [
        dict(
            metric=m, kind="relative", error=0.03, bias=0.01, no_change=0.05, inside=2,
            tolerance=0.15, passed=True, latest=dict(error=-0.02),
        )
        for m in calibrate.SERIES
    ]  # fmt: skip
    validation = dict(starts=[561, 565], epochs=5, window=80, seeds=2, passed=True, checks=checks)
    (study.results / "calibration.json").write_text(
        json.dumps(dict(tip_epoch=data.tip_epoch, validation=validation))
    )
    return study


def _run(study):
    said = []
    runs, summary = experiment.run(study, said.append, processes=1)
    return runs, summary, said


def test_every_design_gets_the_same_runs_and_reaches_the_site_and_report(study):
    runs, summary, said = _run(study)
    listed = study.designs()
    names = {d.name for d in listed}
    grid = len(designs.grid_rules(study.config))
    fees = len(study.config["designs"]["fees_ada"])
    twins = {n for n in names if "_L2" in n}  # each L: a grid rule tied to pledge, again at 2
    assert len(names - twins) == (grid + len(IDEAS) - 1) * 2 + fees  # each budget; each fee
    tied = {d.name for d in listed if d.scheme.pledge_leverage == 1 and d.kind == "grid"}
    assert tied and {n.replace("_L2", "") for n in twins} == tied
    assert set(summary.scheme) == names | {experiment.BASELINE}
    seeds = dict((name, len(s)) for name, s in experiment.plan(study, locks=True))
    for (name, scenario), group in summary.groupby(["scheme", "scenario"]):
        assert group.seeds.iloc[0] == seeds[scenario], (name, scenario)
    # a design that locks pay also runs in the cases where the lock leaks; paying nothing does not
    count = summary.groupby("scheme").scenario.nunique()
    locks = count.index.str.startswith("locked_pay")
    assert locks.sum() == 2 and len(study.lock_cases) == 2
    assert count[~locks].eq(len(study.scenarios)).all()
    assert count[locks].eq(len(study.scenarios) + 2).all()
    # per seed: the ranked reactions, and the first months of the score's runs
    assert set(runs.scenario) == {
        *study.ranking_scenarios,
        *experiment.PAIRED_STRESS,
        *study.lock_cases,
        experiment.SHORT,
    }
    kept = runs.groupby(["scheme", "scenario"]).seed.nunique().unstack()
    assert all((kept[s] == study.seeds(s)).all() for s in study.ranking_scenarios)
    assert (kept[experiment.SHORT] == study.seeds("central")).all()
    # paying nothing is run once and is the same whatever the reaction
    unpaid = summary[summary.scheme == experiment.BASELINE].set_index("scenario")
    assert unpaid.participation.nunique() == 1 or unpaid.seeds.nunique() > 1

    data = website.build(study)
    assert {d["name"] for d in data["designs"]} == names
    assert set(data["ranking"]["designs"]) == names
    assert {a["name"] for a in data["axes"] if a["exact"]} == {"split_gain"}
    # a design that locks pay is scored where a quarter of it leaks, on every page and table
    assert data["meta"]["lock_score"] == 0.25 and data["meta"]["lock_cases"] == [0, 1]
    locks = {n: d for n, d in data["ranking"]["designs"].items() if "lock" in d}
    assert set(locks) == {"locked_pay_1m", "locked_pay_5m"}
    base = runs[(runs.scheme == "unpaid") & (runs.scenario == "central")].set_index("seed").tau67
    shown = {d["name"]: d["results"] for d in data["designs"]}
    for name, d in locks.items():  # paired with unpaid in the score's own runs
        own = runs[runs.scheme == name].set_index(["scenario", "seed"]).tau67
        change = {s: (own[s] - base).mean() for s in ("central", "lock_leaks", "lock_fails")}
        assert d["m"][1][1] == pytest.approx(change["lock_leaks"], abs=1e-5)
        assert shown[name]["central"]["d"][1] == pytest.approx(change["lock_leaks"], abs=1e-5)
        assert d["lock"]["m"][0][1] == pytest.approx(change["central"], abs=1e-5)
        assert d["lock"]["m"][1][1] == pytest.approx(change["lock_fails"], abs=1e-5)
    assert data["meta"]["method_version"] == study.config["method_version"]
    kinds = {d["kind"] for d in data["designs"]}
    assert kinds == {"grid", "idea"}
    fee = [d for d in data["designs"] if d["fee"]]
    assert "treasury" not in data["ranking"]
    assert len(fee) == fees
    assert data["axes"][3]["short"] == "Treasury cost"
    for d in fee:
        result = d["results"]["central"]
        assert result["d"][3] == result["c"][3] == 0
        assert d["marks"]["annual_cost_ada"] == ""
        ranked = data["ranking"]["designs"][d["name"]]
        raw = runs[(runs.scheme == d["name"]) & (runs.scenario == "central")].annual_cost_ada
        assert ranked["m"][1][3] == 0 and ranked["m"][1][4] == pytest.approx(raw.mean(), rel=1e-5)
        assert ranked["f"] == pytest.approx(50_000 * d["forgone"]) and d["forgone"] > 0
        assert result["payout"] == pytest.approx(raw.mean(), rel=1e-5)
        assert result["payoutCi"] == pytest.approx(1.96 * raw.sem(), rel=1e-5)
        assert result["fees"] == pytest.approx([raw.mean(), 1.96 * raw.sem()], rel=1e-5)
    assert all(d["fork"] for d in fee)
    assert all(
        "methods.html#paying-from-a-proposer-fee" in [r["url"] for r in d["refs"]] for d in fee
    )
    assert data["meta"]["epochs_per_year"] == model.EPOCHS_PER_YEAR
    folder = website.write(study)
    assert (folder / "index.html").exists() and (folder / "data.js").exists()
    for page in ("index.html", "methods.html", "propose.html"):
        content = (folder / page).read_text()
        assert "<!--NAV-->" not in content
        assert f'href="{page}" aria-current="page"' in content
    assert (folder / "inter-latin.woff2").read_bytes().startswith(b"wOF2")
    assert 'src="frontier.js?v=' in (folder / "index.html").read_text()
    text = report.write(study).read_text()
    assert "## Ranking by net benefit" in text and "## Every idea at every budget" in text
    ranking_part, lock_part = text.split("## Ranking by net benefit")[1].split(
        "## Designs that lock pay"
    )
    assert "leaks" not in ranking_part and "tied" not in ranking_part
    assert "| lock holds | 25% leaks (the score) | lock fails |" in lock_part

    # the report's tables by scenario use the ranking's own score, including the split penalty on fee payouts
    runs = runs.fillna(0.3)  # six epochs may close no action
    few = experiment.few_seeds(ranking.official(study, runs), 3)
    few = few.xs("central", level=1).loc[sorted(names)]
    table = ranking.ranking_table(study, runs).set_index("scheme")
    want = table.score[few.index].to_numpy()
    assert report._net(study, few).to_numpy() == pytest.approx(want, abs=1000)  # ADA; float32

    # unpaid is run once for all scenarios, but again where one changes governance without rewards
    study.params = replace(study.params, hazard_large=0.5, hazard_small=0.5)  # many move
    experiment._STUDY = study
    alone = experiment.evaluate(study, [mechanisms.Scheme(name="unpaid")])
    by = alone.groupby("scenario")
    for name, s in study.scenarios.items():
        assert by.get_group(name).seed.tolist() == list(range(study.seeds(name)))
    a, b = (by.get_group(n).effective_n.tolist() for n in ("central_abstainers_stay", "central"))
    assert a == b[:2] and by.get_group("central_size_pull").effective_n.tolist() != b[:2]


def test_only_new_or_changed_designs_are_simulated_again(study):
    _run(study)
    path = study.results / experiment.SUMMARY
    before = path.read_bytes()
    _, _, said = _run(study)
    assert said[0].endswith(" 0 to simulate") and path.read_bytes() == before
    # renamed: it keeps its runs
    ideas = study.config["designs"]["ideas"]
    ideas[0] = dict(ideas[0], name="by_power_alone")
    runs, summary, said = _run(study)
    assert said[0].endswith(" 0 to simulate")
    assert "by_power_alone_1m" in set(summary.scheme) and "proportional_1m" not in set(runs.scheme)
    # changed: run again, at each budget; the others are kept
    ideas[1] = dict(ideas[1], rule=dict(ideas[1]["rule"], cap_ada=10_000_000))
    _, summary, said = _run(study)
    assert said[0].endswith(" 2 to simulate")
    # another case of a leaking lock: only the designs that lock pay are run again
    study.config["ranking"]["lock_cases"]["lock_leaks"]["lock_reach"] = 0.5
    _, _, said = _run(study)
    assert said[0].endswith(" 2 to simulate")
    # gone from the list: gone from the files
    del ideas[1]
    runs, summary, _ = _run(study)
    assert not any(n.startswith("capped_") for n in set(summary.scheme) | set(runs.scheme))


def test_a_proposal_runs_at_every_budget_and_shows_no_text_of_its_own(study, tmp_path):
    """Published with nobody reviewing it: the idea is linked on GitHub, not shown."""
    _run(study)
    path = tmp_path / "config.yaml"
    path.write_text(json.dumps(study.config))  # YAML reads JSON
    issue = tmp_path / "issue.md"
    issue.write_text("```yaml\n" + json.dumps([PROPOSAL]) + "\n```\n")
    cli.main(["--config", str(path), "submit", str(issue), "--name", "issue_1",
              "--author", "login", "--source", "issue #1"])  # fmt: skip
    _, _, said = _run(study)
    assert said[0].endswith(" 2 to simulate")
    data = website.build(study)
    mine = [d for d in data["designs"] if d["rule"] == "issue_1"]
    assert {d["budget"] for d in mine} == {1e6, 5e6}
    assert all(d["kind"] == "proposal" for d in mine)
    shown = mine[0]["proposal"]
    assert shown["issue"] == 1 and shown["hypothesis"] == "" and shown["author"] == "login"
    with pytest.raises(ValueError, match="already listed as issue_1"):
        proposals.accept(study.config, dict(PROPOSAL, name="again"))


def test_a_budget_is_spread_evenly_over_the_programme(study):
    """`budgets_ada` is what the whole programme pays: a year when it runs a year."""
    (scheme,) = [d.scheme for d in designs.every(study.config) if d.name == "capped_1m"]
    central = study.scenarios["central"]
    short = model.run(study.world, study.params, scheme, central, 6, 0)
    long = model.run(study.world, study.params, scheme, central, 12, 0)
    assert short["spent_ada"] == pytest.approx(1e6) == long["spent_ada"]
    assert long["annual_cost_ada"] == pytest.approx(short["annual_cost_ada"] / 2)
    assert designs.period(study.config) == "over 6 epochs"


def test_all_runs_every_design_before_the_report():
    assert cli.ALL.index(cli.cmd_calibrate) < cli.ALL.index(cli.cmd_run)
    assert cli.ALL.index(cli.cmd_run) < cli.ALL.index(cli.cmd_report)


def test_the_sybil_figure_is_the_same_everywhere_without_new_runs(study):
    """It is in no design's key: the table of measures must follow the facts, not old runs."""
    _run(study)
    path = study.results / experiment.STATIC
    facts = pd.read_csv(path).set_index("scheme")
    facts["split_gain"] = np.where(facts.index == "unpaid", 0.0, 0.25)
    facts.to_csv(path)
    _, table = experiment.stored(study)
    paid = table[table.scheme != "unpaid"]
    assert (paid.split_gain_diff == 0.25).all() and (paid.split_gain_verdict == -1).all()
    shown = website.build(study)
    at = [a["name"] for a in shown["axes"]].index("split_gain")
    for d in shown["designs"]:
        in_the_ranking = shown["ranking"]["designs"][d["name"]]["s"]
        assert d["results"]["central"]["d"][at] == in_the_ranking == 0.25
    _, _, said = _run(study)  # worked out anew, with nothing to simulate
    assert said[0].endswith(" 0 to simulate")
    kept = pd.read_parquet(study.results / experiment.SUMMARY).set_index("scheme")
    facts = pd.read_csv(path).set_index("scheme")
    assert kept.split_gain.to_numpy() == pytest.approx(facts.split_gain[kept.index].to_numpy())


def test_runs_kept_from_before_the_treasurys_part_was_recorded_still_count(study):
    """They are all of designs without a fee, for which it is everything paid."""
    runs, summary, _ = _run(study)
    free = [d.name for d in study.designs() if not d.scheme.fee_ada] + ["unpaid"]
    for name, whole in ((experiment.RUNS, runs), (experiment.SUMMARY, summary)):
        path = study.results / name
        old = pd.read_parquet(path)
        old = old.drop(columns=[c for c in old if c.startswith("treasury_cost_ada")])
        old[old.scheme.isin(free)].to_parquet(path)
    _, _, said = _run(study)
    assert said[0].endswith(f" {len(study.config['designs']['fees_ada'])} to simulate")
    for before, after in zip((runs, summary), experiment.stored(study)):
        columns = [c for c in before if c.startswith("treasury_cost_ada")]
        assert columns and "verdict" not in "".join(columns)
        before, after = (f.set_index(["scheme", "scenario"])[columns] for f in (before, after))
        pd.testing.assert_frame_equal(after.sort_index(), before.sort_index(), check_like=True)


def test_the_stored_runs_are_read_back_as_written(study):
    runs, summary, _ = _run(study)
    again, table = experiment.stored(study)
    pd.testing.assert_frame_equal(again, runs.reset_index(drop=True), check_dtype=False)
    assert set(table.key) == set(summary.key)


def test_stress_switches_change_only_one_central_assumption(study):
    for name, change in (
        ("central_no_retention", {"direct_retention": False}),
        ("central_no_reach", {"reinvest_response": 0}),
    ):
        assert study.scenarios[name] == replace(study.scenarios["central"], name=name, **change)
        assert name not in study.ranking_scenarios
        assert study.seeds(name) == study.config["designs"]["check_seeds"]


def test_validation_diagnostics_are_not_forward_simulation_inputs(study):
    scheme = study.designs()[0].scheme
    before = experiment.key(study, scheme)
    saved = study.results / "calibration.json"
    fit = json.loads(saved.read_text())
    fit["validation"]["passed"] = False
    saved.write_text(json.dumps(fit))
    assert experiment.key(study, scheme) == before
    fit["params"] = {"lapse_rate": 0.1}
    saved.write_text(json.dumps(fit))
    assert experiment.key(study, scheme) != before


def test_scoring_scenario_changes_short_horizon_cache_even_when_seed_counts_match(study):
    scheme = study.designs()[0].scheme
    study.config["designs"]["more_seeds"]["high"] = study.seeds("central")
    before = experiment.key(study, scheme)
    study.config["ranking"]["score"] = "high"
    assert experiment.key(study, scheme) != before
