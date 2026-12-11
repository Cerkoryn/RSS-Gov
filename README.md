# RSS-Gov

Research tool for governance reward designs on Cardano. Every way of paying
DReps and their delegators trades something off: proportional pay feeds concentration,
equal pay invites fake DReps, paying delegators spreads money thin, and ignoring a DRep's
pledge (the ADA it owns itself) rewards power with nothing at risk. RSS-Gov builds
reward rules from a few plain building blocks, runs every combination beside every idea
tried so far and every rule people propose, at every budget and on the same runs,
measures each on all of those dimensions at once, says how sure it is, and ranks them by
net benefit (what their gains are worth, at stated values anyone can change, minus what
they cost), so that the trade-offs of any reward design are in plain view.

It replaces the earlier simulator (archived next to this folder as `OLD_RSS-Gov`). The
design goal is that every number can be traced to chain data, to a stated assumption, or
to both, and that the two are never confused.

**The results are online at <https://cerkoryn.github.io/RSS-Gov/>.** Anyone can propose a
reward rule there; it is simulated on GitHub's servers at every budget and ranked with
every other design.

## The five axes

| Family | Measure | Better |
|---|---|---|
| Participation | Share of all delegated ADA that casts an explicit vote | higher |
| Decentralisation | DReps needed for two thirds of DRep voting power | higher |
| Skin in the game | Share of the ADA delegated to DReps that their own pledge backs | higher |
| Reward sustainability | Cost a year, from a budget or from fees | lower |
| Sybil resistance | Share of the pay gained by splitting one identity | lower |

Decision quality is deliberately left out: it cannot be observed on chain. Proposal
completion is left out too: too few actions close during one programme to compare schemes
on it. Every scheme pays only for explicit votes (Yes, No and Abstain count alike).

## What it does

| Step | Command | Evidence |
|---|---|---|
| Download governance history from Koios | `rss-gov data pull` | chain data |
| Download stake-pool history and the pool moves of a sample of DRep delegators | `rss-gov data pools` | chain data |
| Fit a model of unpaid behaviour and test it on held-out epochs | `rss-gov calibrate` | chain data |
| Estimate from stake-pool moves how much delegators chase yield | `rss-gov chasing` | chain data |
| Apply each rule to today's real DReps: who is paid, what splitting earns | `rss-gov static` | chain data |
| Simulate every design that has no runs yet, on the same seeds and scenarios, and keep its runs | `rss-gov run` | chain data + assumed response |
| Write `results/report.md` with figures, and the results site in `results/site/` | `rss-gov report` | |
| Check and store a proposal (YAML or a GitHub issue) | `rss-gov submit` | |

`rss-gov all` runs everything after the download, stored proposals included. A design is a
rule and a budget; the rules are listed in `config.yaml` (`designs`) and in
`results/proposals/`, and every one runs at every budget. `rss-gov run` keeps each
design's runs and simulates only new or changed designs, so a proposal costs minutes; new
chain data runs everything again, which takes a few hours on an 8-core desktop. One
simulated year-long programme takes 0.2–0.5 seconds. `--processes` set to the number of physical cores is
usually fastest: simulations gain little from a second thread per core.

## Quick start

    uv sync --extra dev      # the versions in uv.lock; or: uv venv && uv pip install -e ".[dev]"
    rss-gov data pull        # about 30 minutes; KOIOS_API_KEY in the environment or .env is optional
    rss-gov data pools       # about 30 minutes more: stake-pool history (optional)
    rss-gov all
    pytest -q

To work on the published results instead of a fresh pull, download the data they were
computed from: `gh release download data-epoch-<tip> -p data.tar.gz`, where `<tip>` is
`tip_epoch` in `results/calibration.json`. Unpack it into `data/pull/` and check it with
`rss-gov data verify`. To replace it with the latest data, run `rss-gov data pull --fresh`.

Settings live in `config.yaml`: the programme length, the axes and what counts as a
meaningful difference on each, the response scenarios, the values the ranking uses, the
building blocks, ideas and budgets, and the validation tolerances.

## Reading the results

The results site in `results/site/` has three pages:

- **Results**: every design ranked by net benefit, with weights anyone can change, and
  each design's effect on every axis. A design opens on its rule written out as a
  sentence, what it would take to run on mainnet, the same rule at every budget, which
  reactions its gains rest on, the stress tests and the check against history.
- **How it works**: `METHODS.md`, starting with a plain-language summary.
- **Propose a rule**: a form built from the same building blocks that writes the rule
  out as it is built, shows its exact checks at once (computed in the browser) and
  submits it for simulation. Every proposal is listed with its results.

The site is published on GitHub Pages from the `gh-pages` branch (see "How the site is
published" in `CONTRIBUTING.md`). Locally, open `results/site/index.html` from disk.
Proposals go through GitHub issues and are simulated on GitHub's runners.
`results/report.md` has the same results as tables. `METHODS.md` explains how each number is produced and what it does not
show. Things to keep in mind:

1. **The unpaid model is fitted and tested.** From each of eight past dates, fitted only on
   what was known then, it has to foresee what the next 40 epochs did to concentration,
   delegation totals, turnout and ratification. `rss-gov calibrate` prints the result. No DRep
   has been paid on mainnet, so this tests the world without rewards that designs are compared
   with, not how people react to them.
2. **The response to money is assumed.** Nobody has been paid yet. Four response channels
   (DReps voting more, delegators chasing yield, awards buying reach, DReps adding
   pledge) each run from "no reaction" to "strong reaction". A verdict counts only if it
   holds from `low` to `high`, and the report shows which channel each result rests on.
3. **Noise is measured.** Every design gets the same runs, on the same seeds, and effects
   come with 95% intervals. The top of a long list ranked on the same seeds is flattered
   by their luck, so small leads are not findings.
4. **Measurement and judgement are separate.** The axes are measured. What a gain is
   worth for the ranking is under `ranking` in `config.yaml`; changing it re-ranks the
   designs without re-running anything, and the site lets anyone change it.

## Scope and limits

- DReps and their delegators only. SPO and Constitutional Committee votes are not
  modelled.
- Vote direction and decision quality are not modelled; only whether DReps vote and
  publish a rationale.
- A DRep's pledge (the ADA it owns itself) is read from accounts linked to it on chain (the funder of its
  registration, its declared payment address). That is a proxy with errors in both
  directions; a real programme needs signed declarations.
- The insider splitting gain assumes a DRep's delegators follow it into its new
  identities, which they may not. For rules that read pledge it counts only the pledge
  that can be traced, and may understate the gain.
- Rules that change voting power itself (a hard cap) need a hard fork. They are simulated
  and flagged, and delegators leaving a capped DRep are not modelled.
- The model cannot foresee one-off events such as a very large account moving.

## Working with an AI agent

An agent (Claude Code, Codex) can propose a rule the way a person does, or a new building
block as a pull request. `program.md` is its brief. `AGENTS.md` has the rules for changing
the code.

## Contributing

Anyone can propose a reward rule (on the site, or as a YAML file), a new building block,
or a change to the method. `CONTRIBUTING.md` explains how, and what reviewers check.

## Licence

Apache-2.0. See `LICENSE` and `NOTICE`.
