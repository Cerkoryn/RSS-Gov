"""The report discovers leaders under both cases and labels historical misses."""

from types import SimpleNamespace

import numpy as np
import pandas as pd

from rss_gov import ranking, report


def test_outreach_report_shows_union_and_keeps_official_levels_separate(monkeypatch):
    names = ["proposal_99", *[f"rule_{i}" for i in range(1, 24)]]
    inputs = {
        name: dict(
            mean=np.array([[0, i, 0, 0], [0, 24 - i, 0, 0], [0, 24 - 2 * i, 0, 0]]),
            cov=np.zeros((3, 4, 4)),
            split=0,
            treasury=1,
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
