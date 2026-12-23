"""The report discovers leaders under both cases and labels historical misses."""

from types import SimpleNamespace

import numpy as np
import pandas as pd

from rss_gov import ranking, report


def test_outreach_report_shows_union_and_keeps_official_levels_separate(monkeypatch):
    names = ["proposal_99", *[f"rule_{i}" for i in range(1, 24)]]
    inputs = {
        name: dict(
            mean=np.array([[0, i, 0, 0, 0], [0, 24 - i, 0, 0, 0], [0, 24 - 2 * i, 0, 0, 0]]),
            cov=np.zeros((3, 5, 5)),
            split=0,
            n=10,
        )
        for i, name in enumerate(names)
    }
    monkeypatch.setattr(ranking, "outreach_inputs", lambda study, runs: inputs)
    config = dict(
        ranking=dict(
            value={name: dict(ada=1e6, per=1) for name in ranking.GAINS},
            sybil_loss=1,
        )
    )
    study = SimpleNamespace(config=config, seeds=lambda scenario: 100)
    official = pd.DataFrame(dict(scheme=[*reversed(names), "unpaid"], score=30e6, ci=1e6))
    text = "\n".join(report._outreach(study, pd.DataFrame(), official, dict.fromkeys(names)))
    assert "same 10 complete seeds" in text
    assert "official central columns use 100 seeds" in text
    assert "0 of the top 10 paid designs appear in both groups" in text
    assert "`proposal_99`" in text
    assert "`rule_9`" in text and "`rule_14`" in text
    assert "`rule_10`" not in text and "`rule_13`" not in text
    assert len([line for line in text.splitlines() if line.startswith("| `")]) == 20
    assert "+30.00 ± 1.00" in text  # official levels are not replaced with matched levels
    assert "paired change, off − on" in text


def test_a_newcomer_that_takes_a_lot_is_shown_whether_or_not_the_score_rises(monkeypatch):
    tests = [dict(name=n, base="central", whale=True, seeds=1) for n in ("whale", "split")]
    monkeypatch.setattr(report, "stress", lambda study: tests)
    monkeypatch.setattr(report, "_net", lambda study, view: view.net)
    # share taken and net benefit in each test, against a net benefit of 0 without the newcomer
    cases = dict(
        rises=[(0.3, 1), (0.6, -1)], falls=[(0.3, -1), (0.325, -1)], little=[(0.1, 1), (0.2, 1)]
    )
    index = ["scheme", "scenario"]
    base = pd.DataFrame([dict(scheme=n, scenario="central", net=0) for n in cases])
    monkeypatch.setattr(report.experiment, "few_seeds", lambda runs, n: base.set_index(index))
    summary = pd.DataFrame(
        dict(scheme=n, scenario=t["name"], whale_take=take, net=net)
        for n, rows in cases.items()
        for t, (take, net) in zip(tests, rows)
    )
    study = SimpleNamespace(config=dict(ranking=dict(score="central")))
    got = report._capture(study, pd.DataFrame(), summary, list(cases))
    assert got == dict(rises=(0.3, True), falls=(0.325, False))


def test_validation_summary_is_dynamic_signed_and_separates_average_from_latest():
    validation = dict(
        passed=True,
        checks=[
            dict(metric="ballots", latest=dict(error=0.294572)),
            dict(metric="turnout", latest=dict(error=0.050364)),
        ],
    )
    assert report._validation_summary(validation) == (
        "Unpaid model meets average limits. Latest ballots 29.46% high and turnout "
        "5.04 percentage points high."
    )
    validation["passed"] = False
    validation["checks"][0]["latest"]["error"] = -0.1
    assert report._validation_summary(validation).startswith(
        "Unpaid model misses at least one average limit. Latest ballots 10.00% low"
    )
    validation["checks"] = []
    assert (
        report._validation_summary(validation) == "Unpaid model misses at least one average limit."
    )
