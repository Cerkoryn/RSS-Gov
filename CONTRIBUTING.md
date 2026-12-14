# Contributing

RSS-Gov exists so that the trade-offs of rewarding Cardano governance are in plain view.
That only works if the people affected (DReps, delegators, SPOs, the Constitutional
Committee) can check the method and add to it. There are three ways to help.

## 1. Propose a reward rule

A proposal is a rule built from the building blocks and settings described in
`METHODS.md`: who qualifies, whether the largest DReps are skipped, how the DReps' money is
split, what share goes to delegators and through which DReps, and how pay is tied to a
DRep's pledge (the ADA it owns itself). It sets no budget: every rule runs at every budget.
Every rule pays only for explicit votes.

**On the site.** The [rule builder](https://rssgov.xyz/propose.html#builder) writes the rule as a sentence and shows today’s allocation. Select **Run all split checks**
to compare every incumbent and the outsider. **Submit on GitHub** opens a
filled-in English issue form; you need a GitHub account. Review **Hypothesis** and
**Rule**, then select **Create**. Explanations may be written in Japanese. If a long
prefilled link fails, copy each field from the builder into its linked empty form.
Creating the issue starts the simulation on
GitHub's servers: the rule runs at every budget, on the same runs as every other design.
Within about a quarter of an hour it is ranked on the results page with every other
design, whether or not it beats them, and posted on the issue. [Recent submissions](https://rssgov.xyz/#community)
lists your public issue title and GitHub handle. Pending entries link to the issue.
Once results are published, the title opens your best-ranked funding level and the
fee or budget menu links to every variant. Each person can submit 20
proposals a day, and the repository takes 100; beyond that a proposal waits for a
maintainer.

**As a file.** Download the YAML from the form, or write it by hand:

```yaml
name: capped_20m_floor_50
hypothesis: A floor of 50 delegators per DRep makes splitting costly while keeping
  the participation a cap buys.
author: your-handle            # optional, shown publicly
alpha: 1.0
cap_ada: 20000000
min_delegators: 50
```

Then run `rss-gov submit your.yaml` (checks it and stores it in `results/proposals/`) and
`rss-gov run` (simulates it at every budget, about a quarter of an hour). To have it
published, open a proposal issue with the YAML. Opening a proposal issue via CLI or API
(e.g., `gh issue create`) without triage rights also runs automatically as long as the title
starts with `Proposal:` or `Scheme proposal:` and the body includes a `### Rule` YAML block—the
workflow adds the `proposal` label and starts the simulation without needing maintainer
approval.

**With an AI agent.** Copy the [agent brief](https://rssgov.xyz/propose.html#agent)
or start with [program.md](program.md). For a frontier claim, compare all designs
and unpaid governance under the same assumptions. Include trade-offs on the three
other measures and check the intervals.

**Challenge a lesson.** Use the [lesson review brief](https://rssgov.xyz/propose.html#lessons)
to test an existing claim without submitting a rule. Follow the [counterexample
checks](program.md#challenge-a-lesson). Propose a correction or removal in a pull
request with the lesson ID and evidence.

**What to report.** Include the submission date, evaluated method and code revision,
snapshot epoch, comparison universe and a primary outcome declared before searching.
Report all five measures and paired intervals, including losses outside the chosen
axes. The community proposal list shows the submission date and links every published
rule regardless of score or poll support.

**What makes a useful proposal.** Say what it should improve and what it is willing to
give up: every design gives something up. A proposal that fails is a result too: it
rules an idea out under the selected assumptions, and it stays listed.

**A new building block** (a new eligibility rule, a different way to pay delegators, a
rule using data the model does not have) needs code, as a pull request: see section 3 and
`program.md`, which an AI agent can follow too. Open an issue first describing the rule and
the on-chain data it would read. Once it is merged, the block is on the form, and one rule
that uses it is listed among the ideas whether or not it does well.

## 2. Improve the method

`METHODS.md` is the method. The "How it works" page of the site is generated from it, so a
change there is a change to the public explanation.

To report something that looks wrong, link the page, describe what you expected and
what you saw, and give reproduction steps. A new rule or complete diagnosis is not
required. The form requires a GitHub account and uses English labels; descriptions
may be written in Japanese.

Use the [method review form](https://github.com/cerkoryn/RSS-Gov/issues/new?template=method.yml) to identify the claim,
a counterexample, affected stakeholders, predicted direction and a check that could
disprove the explanation. Method reviews do not enter the reward proposal queue.

- **Unclear or wrong explanation**: edit `METHODS.md` and say what was misleading.
- **Disagree with an assumption** (a response strength, a cost, what a gain is worth):
  these live in `config.yaml` under `assumptions`, `scenarios`, `axes` and `ranking`.
  Propose a new value with its source or argument. Changing what a gain is worth needs no
  new simulation: run `rss-gov report`, or change it on the site.
- **Disagree with the model** (how DReps vote, how delegators move): describe the evidence
  from chain data. A change to `model.py` or `calibrate.py` must come with a rerun of
  `rss-gov calibrate` and its validation table, pass or fail.
- **Missing objective**: an axis needs a measure that can be computed from chain data, a
  direction, a meaningful difference, and an argument for why a programme should weigh it.

## 3. Code

```
uv venv --python 3.12 && uv pip install -e ".[dev]"
pytest -q && ruff check . && ruff format --check .
```

`AGENTS.md` holds the rules every change follows. The main ones:

- Evidence tiers stay separate. Nothing fitted to history may depend on a reward scheme,
  and no assumption may be presented as a measurement.
- Every quantity a reward formula reads must be computable from chain data.
- With every response switched off, a paid scheme must equal unpaid exactly.
- Net benefit subtracts direct Treasury spending and a split penalty on payouts from
  all sources. Gain values and the penalty rate are set under `ranking` and adjustable
  on the site. No axis acts as a hidden pass/fail filter.
- Every design gets the same runs.
- Do not loosen a validation tolerance to make it pass.
- Keep the code small.

## What reviewers check

1. The result can be reproduced from the data pull, `config.yaml` and the code.
2. Every new number says whether it is exact, fitted (from what) or assumed.
3. Tests pass, and the validation table is reported if the model changed.
4. The explanation in `METHODS.md` still matches the code.

## Running the site

`rss-gov site` rebuilds `results/site/` from the current results. Open
`results/site/index.html` from disk to look at it; every page works without a server.

## How the site is published

Everything but the data refresh runs on GitHub, with no server of our own:

| Workflow | When | What it does |
|---|---|---|
| `pages.yml` | Site files or proposal issues change, or a simulation finishes | Adds issue titles and pending entries, then copies the site to `gh-pages` |
| `proposal.yml` | a `proposal` issue is opened (or labelled `approved`) | checks the daily limits and the rule, runs `rss-gov run` and `rss-gov report`, commits the result to `main`, starts `pages.yml`, comments on and closes the issue |
| `tests.yml` | every push and pull request | tests and lint |

**Data.** Runs use the mainnet data the calibration was fitted to, published as a release
named `data-epoch-<tip>` (`data.tar.gz`: `manifest.json`, `tip.json`, `tables/`).
`rss-gov data verify` checks it against the hashes in `results/calibration.json`.

**Refreshing the data.** Keep the epoch-673 contribution snapshot and defaults fixed
through Phase 1. Use a separate working directory for monthly
observations and pool diagnostics. Preserve the reference pool sample, weights and
data hashes. Review the coefficients at a scheduled full rerun. Version any adopted
change and apply it to all entries together. New chain data changes every design's runs, and a
full run takes about two hours on 8 cores, more than GitHub's runners allow, so a maintainer
does it on their own machine:

```
rss-gov data pull --fresh      # without --fresh, a finished pull is rebuilt at its old epoch
rss-gov --processes 8 all      # stopped, `rss-gov --processes 8 run` carries on; then `rss-gov report`
```

**Review schedule.** Hold the yield response at 0.14, 0.28 and 0.56 for this cycle.
At the next scheduled full rerun, review the evidence for separating the decision
to leave from the choice of destination. For subsequent pool refreshes, keep epoch
673 as the reference. Compare the full expected-yield choice estimate with 0.65984.
For the common-account comparison, use the same accounts in the reference and
both refreshes, preserve their reference weights and recompute their epoch-673
estimate. Review the strengths if both estimates move at least 20% in the same
direction from their respective baselines on two consecutive refreshes.
This is an administrative trigger. Credible direct governance evidence can prompt
an earlier review. Before changing settings, compare both versions on paired runs
for all entries. A pool refresh alone never changes the ranking assumptions.

After refreshing the snapshot, also score the original unpaid forecast against the
available prefix. The [epoch-673 R23 commitment](forecasts/epoch-673-r23/README.md)
includes the exact archived scorer, saved paths, digest, restoration instructions and
frozen persistence comparison. Verify it first; keep the archive and use a new output
name for each epoch. Disable Python bytecode writes to keep the archive unchanged.

```sh
python scripts/verify-forecast.py verify --freeze ../unpaid-forecast-673-r23
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../unpaid-forecast-673-r23/source \
  python -m rss_gov.prospective score --freeze ../unpaid-forecast-673-r23 \
  --data data/pull --out ../forecast-check-<tip>-r23.json
python scripts/verify-forecast.py compare --score ../forecast-check-<tip>-r23.json \
  --out ../forecast-check-<tip>-r23-persistence.json
```

Replace `<tip>` with the epoch number. Each scorer output preserves its observation
manifest; retain that snapshot separately as well. Earlier prefixes are descriptive
diagnostics. Checkpoints 713 and 746 are nested, not independent validations. If the
40-epoch checkpoint misses a recorded limit, flag affected conclusions and diagnose
action type and cohort before developing a challenger. Preserve the original 73-epoch
forecast. Neither checkpoint validates a response to rewards.

Read the validation table `calibrate` prints before anything else: if the model check failed,
do not publish. Then publish the data as a release, and the new `results/` on `main`:

```
tar -czf data.tar.gz -C data/pull manifest.json tip.json tables
gh release create data-epoch-<tip> data.tar.gz --title "Mainnet data, epoch <tip>"
```

A proposal published in the meantime makes `results/` conflict: pull, keep your own
`runs.parquet` and `summary.parquet`, and run `rss-gov run` and `rss-gov report` again, which
simulates only that proposal.

**Looking after proposals.** Nobody approves a proposal: it is published as it arrives,
as one commit ("Simulate proposal issue_N (#N)") that changes only `results/`; the job
refuses to push anything else. To take one down, revert its commit. A proposal over the
daily limit waits with a comment; add the `approved` label to run it anyway. **Actions →
Simulate a proposal → Run workflow** with the issue number runs one that failed for a
reason outside it (an edited rule is a new proposal: open a new issue). A proposal is
stored as `issue_N` under its author's GitHub name, whatever the YAML says.

**Why the runs can be trusted.** Python and package versions come from `uv.lock`, the data
is checked by hash, and every run is seeded, so a workflow run reproduces what
`rss-gov run` gives locally. Its log is public.
