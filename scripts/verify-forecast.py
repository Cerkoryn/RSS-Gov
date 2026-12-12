#!/usr/bin/env python3
"""Verify, restore and compare the committed epoch-673 R23 unpaid forecast offline."""

import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import tarfile

MANIFEST_SHA256 = "ec9ca5f6722de82628429da07830d6bf5523855e2cefed1bff344e1b8f597ea7"
ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "forecasts" / "epoch-673-r23"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_new(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")


def verify(folder):
    """Check identity, exact inventory and every byte before importing archived code."""
    folder = Path(folder)
    if digest(folder / "freeze.json") != MANIFEST_SHA256:
        raise ValueError("freeze.json is not the committed R23 manifest")
    frozen = json.loads((folder / "freeze.json").read_text())
    expected = set(frozen["files"]) | {"freeze.json"}
    actual = {str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file()}
    if len(frozen["files"]) != 45 or actual != expected:
        raise ValueError("archive must contain exactly 45 listed files and freeze.json")
    for name, checksum in frozen["files"].items():
        path = folder / name
        if path.is_symlink() or digest(path) != checksum:
            raise ValueError(f"frozen artifact changed: {name}")
    if (frozen["origin"], frozen["end"], frozen["seeds"], frozen["checkpoints"]) != (
        673,
        746,
        list(range(3000, 3040)),
        [713, 746],
    ):
        raise ValueError("unexpected forecast identity")
    import pandas as pd

    paths = pd.read_parquet(folder / "series.parquet", columns=["seed", "epoch"])
    expected_pairs = {(s, e) for s in frozen["seeds"] for e in range(674, 747)}
    if len(paths) != 2920 or set(paths.itertuples(index=False, name=None)) != expected_pairs:
        raise ValueError("forecast must contain 2,920 distinct seed/epoch rows")
    return frozen


def bundle(folder, out, *, lean=False):
    """Canonical gzip/tar: sorted paths, zero timestamps and stable permissions."""
    folder = Path(folder)
    frozen = verify(folder)
    names = sorted(set(frozen["files"]) | {"freeze.json"})
    if lean:
        names = [name for name in names if not name.startswith("inputs/tables/")]
    # No directory metadata, machine paths, owners or credentials are included.
    with (
        Path(out).open("xb") as raw,
        gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as gz,
    ):
        with tarfile.open(fileobj=gz, mode="w") as archive:
            entries = {f"unpaid-forecast-673-r23/{n}": folder / n for n in names}
            entries |= {n: ROOT / n for n in ("LICENSE", "NOTICE")}
            for name, path in sorted(entries.items()):
                content = path.read_bytes()
                info = tarfile.TarInfo(name)
                info.size, info.mode = len(content), 0o644
                archive.addfile(info, io.BytesIO(content))
    return digest(out)


def restore(archive, data, out):
    """Restore missing tables from an extracted, previously obtained data release."""
    archive, data, out = Path(archive), Path(data), Path(out)
    committed = json.loads((RECORD / "commitment.json").read_text())
    if digest(archive) != committed["lean_archive_sha256"]:
        raise ValueError("lean archive differs from the committed asset")
    if out.exists():
        raise FileExistsError(out)
    frozen = json.loads((RECORD / "freeze.json").read_text())
    if digest(RECORD / "freeze.json") != MANIFEST_SHA256:
        raise ValueError("committed manifest changed")
    tables = {n: h for n, h in frozen["files"].items() if n.startswith("inputs/tables/")}
    for name, checksum in tables.items():
        if digest(data / "tables" / Path(name).name) != checksum:
            raise ValueError(f"data release table differs: {name}")
    with tarfile.open(archive, "r:gz") as saved:
        prefix = "unpaid-forecast-673-r23/"
        members = {m.name: m for m in saved.getmembers()}
        expected = {prefix + n for n in (set(frozen["files"]) | {"freeze.json"}) - tables.keys()}
        if set(members) != expected | {"LICENSE", "NOTICE"}:
            raise ValueError("unexpected lean archive inventory")
        if any(not m.isfile() for m in members.values()):
            raise ValueError("lean archive contains a non-file member")
        out.mkdir(parents=True, exist_ok=False)
        # Write only manifest names; never extract archive-supplied filesystem paths.
        for name in sorted((set(frozen["files"]) | {"freeze.json"}) - tables.keys()):
            target = out / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(saved.extractfile(members[prefix + name]).read())
    (out / "inputs" / "tables").mkdir()
    for name in tables:
        shutil.copyfile(data / "tables" / Path(name).name, out / name)
    verify(out)


def persistence(folder, out):
    """Freeze the historical validation no-change comparator for every possible prefix."""
    folder = Path(folder)
    frozen = verify(folder)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(folder.resolve() / "source"))
    import numpy as np

    from rss_gov import calibrate, dataset

    data = dataset.load(folder / "inputs")
    series = data.series()
    start = frozen["origin"]
    prefixes = {}
    for horizon in range(1, frozen["end"] - start + 1):
        before = calibrate.happened(data, start - horizon, start)
        before["zero_power_ballots"] = 0.0
        before |= series.loc[start, ["tau67", "effective_n"]].to_dict()
        prefixes[str(start + horizon)] = {
            k: float(v) if np.isfinite(v) else None for k, v in before.items()
        }
    write_new(out, dict(freeze_sha256=MANIFEST_SHA256, prefixes=prefixes))


def compare(score, baseline, out):
    """Add a separately saved baseline comparison to an archived scorer's output."""
    committed = json.loads((RECORD / "commitment.json").read_text())
    if digest(baseline) != committed["persistence_sha256"]:
        raise ValueError("persistence baseline differs from commitment")
    scored = json.loads(Path(score).read_text())
    saved = json.loads(Path(baseline).read_text())
    if scored["freeze_sha256"] != MANIFEST_SHA256 or saved["freeze_sha256"] != MANIFEST_SHA256:
        raise ValueError("score or baseline uses a different forecast")
    if scored["origin"] != 673:
        raise ValueError("score uses a different origin")
    predictions = saved["prefixes"][str(scored["end"])]
    absolute = {"turnout", "supported_ratified", "participation", "zero_power_ballots"}
    checks = []
    for row in scored["checks"]:
        metric, observed = row["metric"], row["observed"]
        value = predictions[metric]
        error = None
        if observed is not None and value is not None:
            gap = value - observed
            error = gap if metric in absolute else gap / observed if observed else None
        limit = row["tolerance"]
        checks.append(
            row
            | dict(
                persistence=value,
                persistence_error=error,
                persistence_within_tolerance=abs(error) <= limit
                if error is not None and limit is not None
                else None,
            )
        )
    write_new(out, scored | dict(checks=checks, persistence_sha256=digest(baseline)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("verify", "bundle", "persistence"):
        command = commands.add_parser(name)
        command.add_argument("--freeze", default="../unpaid-forecast-673-r23")
        if name != "verify":
            command.add_argument("--out", required=True)
        if name == "bundle":
            command.add_argument("--lean", action="store_true")
    command = commands.add_parser("restore")
    command.add_argument("--archive", default=str(RECORD / "forecast.tar.gz"))
    command.add_argument("--data", required=True)
    command.add_argument("--out", required=True)
    command = commands.add_parser("compare")
    command.add_argument("--score", required=True)
    command.add_argument("--baseline", default=str(RECORD / "persistence.json"))
    command.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.command == "verify":
        verify(args.freeze)
        print(f"verified 45 files plus freeze.json: {MANIFEST_SHA256}")
    elif args.command == "bundle":
        print(bundle(args.freeze, args.out, lean=args.lean))
    elif args.command == "restore":
        restore(args.archive, args.data, args.out)
        print(f"restored and verified {args.out}")
    elif args.command == "persistence":
        persistence(args.freeze, args.out)
    else:
        compare(args.score, args.baseline, args.out)


if __name__ == "__main__":
    main()
