# RSS-Gov

Research tool for governance reward designs on Cardano. Every way of paying
DReps and their delegators trades something off. If awards attract delegation,
proportional pay can concentrate power.
Equal pay invites fake DReps, paying delegators spreads money thin, and ignoring a DRep's
pledge (the ADA it owns itself) rewards power with nothing at risk. RSS-Gov builds
reward rules from a few plain building blocks, runs every combination beside every idea
tried so far and every rule people propose, at every budget and on the same runs,
measures each on all of those dimensions at once, says how sure it is, and ranks them by
net benefit (what their gains are worth, at stated values anyone can change, minus direct
Treasury spending, a Sybil penalty on all payouts and a cost for each proposal a fee deters),
so that the trade-offs of any reward design are in plain view.

It replaces the earlier simulator (archived next to this folder as `OLD_RSS-Gov`). The
design goal is that every number can be traced to chain data, to a stated assumption, or
to both, and that the two are never confused.

**The results are online at <https://rssgov.xyz/>.** Anyone can propose a
reward rule there; it is simulated on GitHub's servers at every budget and ranked with
every other design.

**Phase 1 · Epoch 673.** Explore hypotheses
under the same assumptions for a full contribution cycle. The default ranking uses
100 central seeds. Ten matched runs show how the rankings change if advertising
funded by rewards attracts no new delegators. Pledge-sensitive conclusions remain provisional.
[Challenge the method](https://github.com/cerkoryn/RSS-Gov/issues/new?template=method.yml)
or [verify the frozen unpaid forecast](forecasts/epoch-673-r23/README.md).

## The five axes

| Family | Measure | Better |
|---|---|---|
| Participation | Share of all delegated ADA that casts an explicit vote | higher |
| Decentralisation | DReps needed for over 67% of DRep voting power | higher |
| Skin in the game | Share of the ADA delegated to DReps that their own pledge backs | higher |
| Treasury cost | Annual Treasury spending including delivery. Proposer fees add zero direct Treasury cost. | lower |
| Sybil resistance | Largest extra group share in the tested splits | lower |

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

- **Results** opens on the two-measure Pareto frontier. Choose any two measures,
  change the assumed response and inspect all five outcomes for a point. Filters
  recalculate the frontier against the visible designs and paying nothing. Once
  proposals arrive, compare against the frontier before a submission under the
  same method. **Each measure** compares designs side by side. **Net benefit**
  ranks all designs using adjustable values. Open a design for its rule, other
  funding levels, feasibility, uncertainty and stress tests.
- **How it works** starts with a voter guide and links to the full calculations,
  evidence and assumptions in [METHODS.md](METHODS.md).
- **Contribute** provides agent briefs for design and lesson review, a rule builder with browser-based split
  checks, a community proposal list and a separate path for method reviews.

The site is published on GitHub Pages from the `gh-pages` branch (see "How the site is
published" in `CONTRIBUTING.md`). Locally, open `results/site/index.html` from disk.
Proposals go through GitHub issues and are simulated on GitHub's runners.
`results/report.md` has the same results as tables. `METHODS.md` explains how each number is produced and what it does not
show. Things to keep in mind:

1. **The unpaid model is fitted and tested.** From eight reconstructed starts it forecasts
   40 epochs and checks the average absolute errors in concentration,
   delegation totals, turnout and ratification. Windows overlap and reuse today’s account mix.
   A separate frozen forecast from epoch 673 is described in `METHODS.md`. No DRep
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

An agent can propose a rule, add a building block, or [challenge a lesson](program.md#challenge-a-lesson).
Test counterexamples and revise or remove claims the evidence disproves. See
[program.md](program.md) for the brief and [AGENTS.md](AGENTS.md) for repository rules.

## Contributing

Anyone can propose a reward rule (on the site, or as a YAML file), a new building block,
or a change to the method. `CONTRIBUTING.md` explains how, and what reviewers check.

## Licence

Apache-2.0. See `LICENSE` and `NOTICE`.
