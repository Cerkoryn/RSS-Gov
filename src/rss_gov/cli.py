"""Command line: rss-gov data|calibrate|chasing|static|run|submit|report|site|all."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import pandas as pd
import yaml


def _say(text=""):
    print(text, flush=True)


def cmd_data(args):
    from rss_gov import dataset, experiment, koios

    config = experiment.load_config(args.config)
    if args.action == "verify":
        return _verify(Path(args.out or config["data"]), Path(config["results"]))
    if args.action == "pools":
        koios.pull_pools(args.out or config["pools"], config["data"], koios.api_key(), _say)
        return
    if args.action == "pull":
        folder = args.out or config["data"]
        try:
            koios.pull(folder, koios.api_key(), not args.no_delegators, _say, args.fresh)
        except FileExistsError as error:
            sys.exit(str(error))
    data = dataset.load(args.out or config["data"])
    series = data.series()
    closed = data.closed()
    _say(
        f"tip epoch {data.tip_epoch}; DRep power history {series.index.min()}..{series.index.max()}"
    )
    _say(
        f"governance actions {len(data.proposals)} ({len(closed)} closed); DRep ballots {len(data.votes)}"
    )
    last = series.iloc[-1]
    _say(
        f"DReps with power {int(last.dreps)}; delegated to DReps {last.drep_power / 1e9:.2f}B ADA; "
        f"always-abstain {last.abstain / 1e9:.2f}B; no-confidence {last.no_confidence / 1e9:.2f}B"
    )
    _say(
        f"DReps holding over 67% of DRep power: {int(last.tau67)}; effective number {last.effective_n:.1f}"
    )
    if data.delegators is None:
        _say("no account table: run `rss-gov data pull` without --no-delegators")
    else:
        _say(f"delegating accounts represented {data.delegators.weight.sum():,.0f}")


def _verify(folder, results):
    """Every table matches the pull's manifest and the data the calibration was fitted to."""
    manifest = json.loads((folder / "manifest.json").read_text())
    fitted = json.loads((results / "calibration.json").read_text()).get("data", {})
    wrong = []
    for name, entry in manifest["tables"].items():
        digest = hashlib.sha256((folder / "tables" / f"{name}.parquet").read_bytes()).hexdigest()
        if digest != entry["sha256"] or fitted.get(name, digest) != digest:
            wrong.append(name)
    if wrong or set(fitted) - set(manifest["tables"]):
        sys.exit(f"data in {folder} differs from what the calibration used: {wrong or 'tables'}")
    _say(f"data for epoch {manifest['tip']['epoch_no']} matches results/calibration.json")


def cmd_calibrate(args):
    from rss_gov import calibrate, dataset, experiment

    config = experiment.load_config(args.config)
    data = dataset.load(config["data"])
    if data.delegators is None:
        sys.exit("calibration needs the account table: run `rss-gov data pull`")
    result, bands = calibrate.run(data, config, _say, args.processes)
    result["data"] = {k: v["sha256"] for k, v in data.manifest.get("tables", {}).items()}
    out = Path(config["results"])
    out.mkdir(parents=True, exist_ok=True)
    (out / "calibration.json").write_text(json.dumps(result, indent=2, default=float))
    bands.to_csv(out / "validation_bands.csv")
    verdict = "passed" if result["validation"]["passed"] else "FAILED at least one check"
    _say(f"validation {verdict}; wrote {out / 'calibration.json'}")


def _study(args):
    from rss_gov import experiment

    study = experiment.open_study(args.config)
    if not study.validation_passed:
        _say("warning: the model failed part of its validation; see results/calibration.json")
    return study


def cmd_chasing(args):
    from rss_gov import chasing, experiment

    config = experiment.load_config(args.config)
    study = type("Paths", (), dict(config=config, results=Path(config["results"])))
    chasing.run(study, _say)


def cmd_static(args):
    from rss_gov import experiment, mechanisms, static

    study = _study(args)
    unpaid = [mechanisms.Scheme(name=experiment.BASELINE)]
    table = static.analyse(study, unpaid + [d.scheme for d in study.designs()])
    table.to_csv(study.results / experiment.STATIC, index=False)
    columns = [
        "scheme", "paid_dreps", "max_award", "top10_award_share",
        "newcomer_capture", "newcomer_extra", "incumbent_extra", "split_gain", "power_kept", "paid_delegators",
        "pilot_testable",
    ]  # fmt: skip
    with pd.option_context("display.width", 250, "display.float_format", "{:,.3f}".format):
        _say(table[[c for c in columns if c in table]].to_string(index=False))
    _say(f"wrote {study.results / experiment.STATIC}")


def cmd_run(args):
    from rss_gov import experiment

    study = _study(args)
    started = time.time()
    experiment.run(study, _say, args.processes)
    _say(f"done in {time.time() - started:.0f}s; wrote {study.results / experiment.SUMMARY}")


def cmd_submit(args):
    """Store a proposal from YAML or a GitHub issue body; prints the name it was given."""
    from rss_gov import experiment, proposals

    config = experiment.load_config(args.config)
    try:
        payload = proposals.from_text(Path(args.file).read_text())
        payload.update({k: v for k, v in (("name", args.name), ("author", args.author)) if v})
        scheme, meta = proposals.accept(config, payload)
    except (ValueError, OverflowError, RecursionError, yaml.YAMLError) as error:
        sys.exit(f"refused: {error}")
    proposals.submit(config["results"], scheme, meta, args.source)
    _say(scheme.name)


def cmd_report(args):
    from rss_gov import report, website

    study = _study(args)
    _say(f"wrote {report.write(study)}")
    _say(f"wrote {website.write(study)}/ (open index.html)")


def cmd_site(args):
    from rss_gov import website

    _say(f"wrote {website.write(_study(args))}/")


def cmd_all(args):
    args.action, args.out, args.no_delegators, args.fresh = "summary", None, False, False
    for step in ALL:
        _say(f"\n== {step.__name__[4:]} ==")
        step(args)


ALL = (cmd_data, cmd_calibrate, cmd_chasing, cmd_run, cmd_report)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="rss-gov", description=__doc__)
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--processes", type=int, default=None, help="worker processes")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser(
        "data", help="download or summarise the chain data; `pools`: the stake-pool history"
    )
    p.add_argument("action", choices=["pull", "pools", "summary", "verify"])
    p.add_argument("--out", help="data folder (default: `data` in the config)")
    p.add_argument("--no-delegators", action="store_true", help="skip the account table")
    p.add_argument(
        "--fresh", action="store_true", help="delete the earlier pull and start at the current tip"
    )
    p.set_defaults(run=cmd_data)

    p = sub.add_parser("calibrate", help="fit the unpaid model and validate it on held-out epochs")
    p.set_defaults(run=cmd_calibrate)

    p = sub.add_parser(
        "chasing", help="estimate from stake-pool moves how much delegators chase yield"
    )
    p.set_defaults(run=cmd_chasing)

    p = sub.add_parser("static", help="apply every design to today's DReps, no behaviour")
    p.set_defaults(run=cmd_static)

    p = sub.add_parser(
        "run", help="simulate every design that has no runs yet, or whose runs are out of date"
    )
    p.set_defaults(run=cmd_run)

    p = sub.add_parser("submit", help="check and store a proposal (YAML, or a GitHub issue body)")
    p.add_argument("file", help="the proposal, or a text file with a ```yaml block")
    p.add_argument("--name", help="the name to store it under, instead of the proposal's own")
    p.add_argument("--author", help="who proposed it, instead of what the proposal says")
    p.add_argument("--source", default="cli", help="where it came from, e.g. 'issue #12'")
    p.set_defaults(run=cmd_submit)

    p = sub.add_parser("report", help="write results/report.md with figures, and the site")
    p.set_defaults(run=cmd_report)

    p = sub.add_parser("site", help="rebuild the results site in results/site/")
    p.set_defaults(run=cmd_site)

    p = sub.add_parser(
        "all",
        help="pull the data, calibrate, measure yield chasing, run every design, report",
    )
    p.set_defaults(run=cmd_all)

    args = parser.parse_args(argv)
    args.run(args)


if __name__ == "__main__":
    main()
