"""A prospective check scores its original saved prefix, without refitting or overwriting."""

from copy import deepcopy
import hashlib
import json

import numpy as np
import pandas as pd
import pytest

from rss_gov import calibrate, dataset, experiment, prospective
from tests.conftest import make_params


@pytest.fixture
def frozen(pull, tmp_path, monkeypatch):
    manifest = dict(
        tip=dict(epoch_no=570),
        tables={
            p.stem: dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest())
            for p in (pull / "tables").glob("*.parquet")
        },
    )
    (pull / "manifest.json").write_text(json.dumps(manifest))
    config = experiment.load_config()
    config["data"] = str(pull)
    config_path = tmp_path / "config.yaml"
    config_path.write_text(json.dumps(config))
    calibration = tmp_path / "calibration.json"
    calibration.write_text(
        json.dumps(
            dict(
                tip_epoch=570,
                params=make_params().to_dict(),
                data={k: v["sha256"] for k, v in manifest["tables"].items()},
            )
        )
    )
    monkeypatch.setattr(calibrate, "FIRST_VOTING_EPOCH", 560)
    monkeypatch.setattr(
        calibrate, "ahead", lambda data, *args: data.closed()[["proposal_id"]].assign(salience=0.0)
    )
    calls = []

    def trace(world, params, epochs, seed):
        calls.append(seed)
        index = pd.Index(range(571, 571 + epochs), name="epoch")
        series = pd.DataFrame({c: np.arange(1, epochs + 1) for c in calibrate.SERIES}, index=index)
        actions = pd.DataFrame(
            dict(
                epoch=index,
                turnout=0.4,
                participation=0.3,
                ballots=3,
                binding=True,
                supported=True,
                ratified=True,
            )
        )
        return series, actions

    monkeypatch.setattr(calibrate, "trace", trace)
    folder = tmp_path / "frozen"
    prospective.freeze(config_path, calibration, folder, origin=570, epochs=6, seeds=2)
    assert calls == [3000, 3001]
    return folder, config_path, calibration


def test_saved_prefix_scoring_preserves_forecast_and_inputs(frozen, pull, tmp_path, monkeypatch):
    folder, config, calibration = frozen
    original = (folder / "freeze.json").read_bytes()
    observed = deepcopy(dataset.load(pull))
    observed.tip_epoch = 574
    for epoch in range(571, 575):
        observed.power.loc[epoch] = observed.power.loc[570]
        observed.special.loc[epoch] = observed.special.loc[570]
    observed.proposals.loc[observed.proposals.proposal_id == "gov4", "close"] = 572
    monkeypatch.setattr(prospective.dataset, "load", lambda path: observed)
    monkeypatch.setattr(calibrate, "trace", lambda *a: pytest.fail("must score stored paths"))
    result = prospective.score(folder, "unused", tmp_path / "prefix.json", end=572)
    tau = next(r for r in result["checks"] if r["metric"] == "tau67")
    assert tau["simulated"] == 1.5  # later saved values never enter a short prefix
    assert result["kind"] == "prefix diagnostic"
    prefix = tmp_path / "no-actions.json"
    prospective.score(folder, "unused", prefix, end=571)
    rows = {row["metric"]: row for row in json.loads(prefix.read_text())["checks"]}
    for metric in ("turnout", "supported_ratified", "ballots", "participation"):
        assert rows[metric]["observed"] is None
        assert rows[metric]["within_tolerance"] is None
    assert rows["tau67"]["contributing_paths"] == 2
    assert (folder / "freeze.json").read_bytes() == original
    assert (folder / "inputs" / "tables" / "drep_power.parquet").read_bytes() == (
        pull / "tables" / "drep_power.parquet"
    ).read_bytes()
    with pytest.raises(FileExistsError):
        prospective.score(folder, "unused", tmp_path / "prefix.json", end=572)
    with pytest.raises(ValueError, match="within observed"):
        prospective.score(folder, "unused", tmp_path / "later.json", end=575)
    with pytest.raises(FileExistsError):
        prospective.freeze(config, calibration, folder, origin=574, epochs=6, seeds=2)


def test_freeze_records_definitions_seed_ranges_and_detects_changed_paths(frozen, tmp_path):
    folder, _, _ = frozen
    saved = json.loads((folder / "freeze.json").read_text())
    assert saved["seeds"] == [3000, 3001]
    assert saved["fit_seeds"]["start"] == 0
    assert saved["historical_seeds"]["start"] == 2000
    assert "over 67%" in saved["definitions"]["tau67"]
    (folder / "series.parquet").write_bytes(b"changed")
    with pytest.raises(ValueError, match="frozen artifact changed: series.parquet"):
        prospective.score(folder, "unused", tmp_path / "score.json")
