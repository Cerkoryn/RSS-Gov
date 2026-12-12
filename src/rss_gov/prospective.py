"""Freeze an unpaid forecast and score later prefixes without replacing that forecast.

Run `python -m rss_gov.prospective freeze --help` or `score --help`. A freeze archives
its actual input tables and source, not only references to mutable local paths.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil

import numpy as np
import pandas as pd

from rss_gov import calibrate, dataset, experiment, model

PROSPECTIVE_SEED_START = 3000
DEFINITIONS = {
    "tau67": "mean whole-period count holding over 67% of DRep power",
    "tau67_second_half": "mean count holding over 67% of DRep power in the second half",
    "participation": "mean explicit-voting ADA / all delegated ADA on closed actions; observed totals include DReps, always-abstain and no-confidence; model may retain stranded balances",
    "errors": "forecast minus observed; share points for turnout, supported_ratified and participation; counts for zero_power_ballots; relative otherwise",
    "bands": "pointwise 2.5% and 97.5% quantiles of the saved simulation paths; 40 paths give coarse tail estimates",
    "prefix": "recompute the frozen forecast's summaries on (origin, prefix_end]; no refit or resimulation; tolerances stay fixed; incomplete prefixes are diagnostics",
    "limitations": "historical origins overlap and were used in model development; observed ballots require positive closing power, simulated ballots may include registered zero-power voters; irreversible stopping approximates aggregate decay including returns",
}


def _hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _clean(value):
    if isinstance(value, dict):
        return {k: _clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    if isinstance(value, (float, np.floating)) and not np.isfinite(value):
        return None
    if isinstance(value, np.generic):
        return value.item()
    return value


def _write_new(path, value):
    with Path(path).open("x") as stream:
        json.dump(_clean(value), stream, indent=2, allow_nan=False)
        stream.write("\n")


def freeze(
    config_path,
    calibration_path,
    out,
    *,
    origin=673,
    epochs=73,
    seeds=40,
    seed_start=PROSPECTIVE_SEED_START,
):
    """Archive inputs, fitted parameters and all unpaid paths in a new directory."""
    if epochs <= 0 or seeds < 2 or seed_start < 0:
        raise ValueError("positive horizon, at least two paths and nonnegative seeds required")
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    config = experiment.load_config(config_path)
    data = dataset.load(config["data"])
    fitted = json.loads(Path(calibration_path).read_text())
    if data.tip_epoch != origin or fitted["tip_epoch"] != origin:
        raise ValueError("input snapshot and fitted parameters must both match the frozen origin")
    actual = {
        name: _hash(Path(config["data"]) / "tables" / f"{name}.parquet")
        for name in data.manifest["tables"]
    }
    if actual != fitted.get("data") or any(
        actual[name] != entry["sha256"] for name, entry in data.manifest["tables"].items()
    ):
        raise ValueError("input table hashes must match both manifest and calibration")
    params = model.Params(**fitted["params"])
    world = calibrate.build_world(data, origin, params)
    out.mkdir(parents=True, exist_ok=False)
    (out / "inputs").mkdir()
    shutil.copy2(Path(config["data"]) / "manifest.json", out / "inputs" / "manifest.json")
    shutil.copytree(Path(config["data"]) / "tables", out / "inputs" / "tables")
    shutil.copy2(config_path, out / "config.yaml")
    shutil.copy2(calibration_path, out / "calibration.json")
    source = Path(__file__).parent
    shutil.copytree(
        source, out / "source" / "rss_gov", ignore=shutil.ignore_patterns("__pycache__")
    )
    root = source.parents[1]
    for name in ("pyproject.toml", "uv.lock"):
        if (root / name).exists():
            shutil.copy2(root / name, out / name)
    series, actions = [], []
    seed_set = list(range(seed_start, seed_start + seeds))
    for seed in seed_set:
        path, ballots = calibrate.trace(world, params, epochs, seed)
        series.append(path.reset_index().assign(seed=seed))
        if len(ballots):
            actions.append(ballots.assign(seed=seed))
    pd.concat(series, ignore_index=True).to_parquet(out / "series.parquet", index=False)
    (
        pd.concat(actions, ignore_index=True)
        if actions
        else pd.DataFrame(columns=["epoch", "seed"])
    ).to_parquet(out / "actions.parquet", index=False)
    hashes = {str(p.relative_to(out)): _hash(p) for p in sorted(out.rglob("*")) if p.is_file()}
    result = dict(
        schema=1,
        created_utc=datetime.now(timezone.utc).isoformat(),
        origin=origin,
        end=origin + epochs,
        checkpoints=[origin + n for n in (40, 73) if n <= epochs],
        seeds=seed_set,
        fit_seeds=dict(start=calibrate.FIT_SEED_START, count=config["calibration"]["fit_seeds"]),
        historical_seeds=dict(
            start=config["calibration"].get("test_seed_start", 2000),
            count=config["calibration"]["test_seeds"],
        ),
        tolerances=config["calibration"]["tolerances"],
        definitions=DEFINITIONS,
        params=params.to_dict(),
        lapse_period=fitted.get("detail", {}).get("voting", {}).get("lapse_period"),
        inputs=data.manifest,
        files=hashes,
        packages={
            name: importlib.metadata.version(name)
            for name in ("numpy", "pandas", "pyarrow", "PyYAML")
        },
    )
    _write_new(out / "freeze.json", result)
    return result


def score(folder, data_folder, out, *, end=None):
    """Score saved paths against a later snapshot; output is always a new file."""
    folder = Path(folder)
    frozen = json.loads((folder / "freeze.json").read_text())
    for name, expected in frozen["files"].items():
        if _hash(folder / name) != expected:
            raise ValueError(f"frozen artifact changed: {name}")
    # Definitions and arithmetic cannot silently drift between freezing and scoring.
    for name in ("calibrate.py", "dataset.py", "prospective.py"):
        archived = folder / "source" / "rss_gov" / name
        if _hash(Path(__file__).with_name(name)) != _hash(archived):
            raise ValueError(f"scoring source differs from frozen {name}; use the archived source")
    observed = dataset.load(data_folder)
    start = frozen["origin"]
    end = min(observed.tip_epoch, frozen["end"]) if end is None else end
    if not start < end <= min(observed.tip_epoch, frozen["end"]):
        raise ValueError("prefix must end after origin and within observed and frozen history")
    series = pd.read_parquet(folder / "series.parquet")
    actions = pd.read_parquet(folder / "actions.parquet")
    series = series[series.epoch.between(start + 1, end)]
    actions = actions[actions.epoch.between(start + 1, end)]
    expected = pd.DataFrame(
        [
            calibrate._as_happened(
                (series[series.seed == seed].set_index("epoch"), actions[actions.seed == seed])
            )
            for seed in frozen["seeds"]
        ]
    )
    actual = calibrate.happened(observed, start, end)
    actual["zero_power_ballots"] = 0.0 if np.isfinite(actual["ballots"]) else np.nan
    rows = []
    for metric, value in actual.items():
        forecasts = expected[metric] if metric in expected else pd.Series(dtype=float)
        mean = forecasts.mean()
        gap = mean - value
        error = (
            gap
            if metric in (*calibrate.ABSOLUTE, "zero_power_ballots")
            else gap / value
            if value
            else np.nan
        )
        limit = frozen["tolerances"].get(metric)
        rows.append(
            dict(
                metric=metric,
                observed=value,
                simulated=mean,
                contributing_paths=int(forecasts.count()),
                error=error,
                low=forecasts.quantile(0.025),
                high=forecasts.quantile(0.975),
                tolerance=limit,
                within_tolerance=bool(abs(error) <= limit)
                if limit is not None and np.isfinite(error)
                else None,
            )
        )
    result = dict(
        origin=start,
        end=end,
        kind="complete checkpoint" if end in frozen["checkpoints"] else "prefix diagnostic",
        freeze_sha256=_hash(folder / "freeze.json"),
        observation_manifest=observed.manifest,
        checks=rows,
    )
    _write_new(out, result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("freeze")
    make.add_argument("--config", default="config.yaml")
    make.add_argument("--calibration", default="results/calibration.json")
    make.add_argument("--out", required=True)
    make.add_argument("--origin", type=int, default=673)
    make.add_argument("--epochs", type=int, default=73)
    make.add_argument("--seeds", type=int, default=40)
    make.add_argument("--seed-start", type=int, default=PROSPECTIVE_SEED_START)
    check = commands.add_parser("score")
    check.add_argument("--freeze", required=True)
    check.add_argument("--data", required=True)
    check.add_argument("--out", required=True)
    check.add_argument("--end", type=int)
    args = parser.parse_args(argv)
    if args.command == "freeze":
        result = freeze(
            args.config,
            args.calibration,
            args.out,
            origin=args.origin,
            epochs=args.epochs,
            seeds=args.seeds,
            seed_start=args.seed_start,
        )
        print(
            f"froze {len(result['seeds'])} unpaid paths: {result['origin']}..{result['end']} in {args.out}"
        )
    else:
        result = score(args.freeze, args.data, args.out, end=args.end)
        print(f"scored {result['kind']} through {result['end']}: {args.out}")


if __name__ == "__main__":
    main()
