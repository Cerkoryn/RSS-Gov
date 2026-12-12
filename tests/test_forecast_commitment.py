"""Offline integrity and persistence arithmetic for the versioned prospective record."""

import hashlib
import importlib.util
import json
from pathlib import Path
import tarfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("forecast_tools", ROOT / "scripts/verify-forecast.py")
TOOLS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TOOLS)


def test_public_bundle_is_exact_frozen_subset_without_input_tables():
    record = ROOT / "forecasts/epoch-673-r23"
    committed = json.loads((record / "commitment.json").read_text())
    assert TOOLS.digest(record / "freeze.json") == TOOLS.MANIFEST_SHA256
    assert TOOLS.digest(record / "forecast.tar.gz") == committed["lean_archive_sha256"]
    frozen = json.loads((record / "freeze.json").read_text())
    assert len(frozen["files"]) == 45
    with tarfile.open(record / "forecast.tar.gz") as archive:
        members = archive.getmembers()
        expected = {
            f"unpaid-forecast-673-r23/{name}"
            for name in (set(frozen["files"]) | {"freeze.json"})
            if not name.startswith("inputs/tables/")
        } | {"LICENSE", "NOTICE"}
        assert {m.name for m in members} == expected
        assert len(members) == len(expected)
        for member in members:
            assert member.isfile()
            name = member.name.removeprefix("unpaid-forecast-673-r23/")
            expected_hash = (
                TOOLS.MANIFEST_SHA256 if name == "freeze.json" else frozen["files"].get(name)
            )
            if expected_hash:
                assert (
                    hashlib.sha256(archive.extractfile(member).read()).hexdigest() == expected_hash
                )


def test_compare_uses_signed_shared_metrics_and_missingness(tmp_path):
    record = ROOT / "forecasts/epoch-673-r23"
    baseline = json.loads((record / "persistence.json").read_text())["prefixes"]["713"]
    rows = [
        dict(metric="turnout", observed=baseline["turnout"] + 0.02, tolerance=0.05),
        dict(metric="drep_power", observed=baseline["drep_power"] * 2, tolerance=0.1),
        dict(metric="ballots", observed=None, tolerance=0.2),
    ]
    source = tmp_path / "score.json"
    source.write_text(
        json.dumps(dict(origin=673, end=713, freeze_sha256=TOOLS.MANIFEST_SHA256, checks=rows))
    )
    out = tmp_path / "comparison.json"
    TOOLS.compare(source, record / "persistence.json", out)
    result = json.loads(out.read_text())["checks"]
    assert result[0]["persistence_error"] == pytest.approx(-0.02)
    assert result[0]["persistence_within_tolerance"] is True
    assert result[1]["persistence_error"] == pytest.approx(-0.5)
    assert result[1]["persistence_within_tolerance"] is False
    assert result[2]["persistence_error"] is None
    assert result[2]["persistence_within_tolerance"] is None
    with pytest.raises(FileExistsError):
        TOOLS.compare(source, record / "persistence.json", out)
    changed = tmp_path / "baseline.json"
    changed.write_bytes((record / "persistence.json").read_bytes() + b"\n")
    with pytest.raises(ValueError, match="baseline differs"):
        TOOLS.compare(source, changed, tmp_path / "rejected.json")


def test_baseline_covers_all_prefixes_and_rejects_foreign_freeze(tmp_path):
    record = ROOT / "forecasts/epoch-673-r23"
    committed = json.loads((record / "commitment.json").read_text())
    assert TOOLS.digest(record / "persistence.json") == committed["persistence_sha256"]
    saved = json.loads((record / "persistence.json").read_text())
    assert set(saved["prefixes"]) == {str(e) for e in range(674, 747)}
    (tmp_path / "freeze.json").write_text("{}")
    with pytest.raises(ValueError, match="not the committed R23"):
        TOOLS.verify(tmp_path)
