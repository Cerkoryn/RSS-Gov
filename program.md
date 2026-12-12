# Proposing a rule or a building block: a brief for an AI agent

You are adding to a ranked list of reward rules for Cardano governance. Every design is a
rule and a budget, every rule runs at every budget, and every design gets the same runs.
The evaluator is fixed. Your job is to add ideas that someone could understand from one
sentence and run on mainnet, and to say what each one trades off. A person can follow
this brief too.

## First, read

1. `LESSONS.md`: what holds so far, and the designs that show it.
2. `METHODS.md`, *The building blocks*: the grid of blocks, the ideas already listed and
   every setting the rules can use.
3. `results/report.md`, or the results site: the ranking, and each design's effect on
   every axis with each reaction alone.
4. `config.yaml` under `designs.ideas`, and `results/proposals/`: what has been tried.

Then form a hypothesis in one or two sentences, naming the axis it should move and the
axis it risks. Example: "A cap keeps the participation gain of proportional pay but
invites the largest DReps to split; a floor of 50 delegators per DRep should make
splitting costly without losing participation."

## A rule from the settings there are

If the settings can express it, propose it as a rule. No code is needed.

```yaml
name: capped_floor_50          # unique, descriptive
hypothesis: A floor of 50 delegators makes splitting costly without losing participation.
alpha: 1.0                     # weight = counted voting power ** alpha
cap_ada: 20000000              # counted voting power is at most this
min_delegators: 50
```

The fields are those of the Propose page (`proposals.FIELDS`); a rule sets no budget, and
no fee (`fee_ada: true` only says a fee pays it). It does set its own pledge leverage, if it
uses one (`pledge_leverage: 5` counts voting power up to 5 times the pledge). Run `rss-gov
submit your.yaml`, which checks it and refuses a rule that is already listed, then `rss-gov
run`, which simulates it at every budget (or every fee), and `rss-gov report`. Or open a
proposal issue with the YAML, and GitHub runs it.

## A new building block

If no setting can express the idea, add one, as a pull request. It needs all of these:

- **The formula** in `src/rss_gov/mechanisms.py`: a new field on `Scheme` that defaults to
  off. It reads only what `Round` provides, pays nothing to a DRep that has not voted, and
  states what it needs on chain in `feasibility()`. With every reaction switched off a
  paid rule must still equal paying nothing.
- **The words** in `designs.sentence`, so that a rule using it still reads as one
  sentence, and the same in `web/checks.js` (`sentence`, and `weights`/`allocate` if it
  changes who is paid). The tests keep the two equal.
- **The form**: a field in `proposals.FIELDS`, with its range and a plain label.
- **One idea that uses it**, under `designs.ideas` in `config.yaml`: usually one block
  changed in a grid rule (`base`), so that what the block does on its own is plain. It
  stays listed whether or not it does well; a dead end is a result.
- **Tests** in `tests/test_mechanisms.py`, and `METHODS.md` updated to describe it.
- Bump `mechanisms.RULES_VERSION` only if the change alters what an existing setting does;
  that runs every design again.

`AGENTS.md` has the rules every change follows.

## What you may not change

`model.py`, `calibrate.py`, `experiment.py`, `ranking.py`, `metrics.py`, `static.py`, the
axes, scenarios, assumptions, ranking values or tolerances in `config.yaml`, the seeds,
or anything under `results/` by hand. If you believe the evaluator is wrong, say so in the
pull request or an issue, with the argument; a person decides.

## Standards

- Do not claim an effect smaller than its interval, or smaller than the axis's
  `meaningful` difference.
- Report every axis a design moves, including the ones it makes worse.
- Do not propose a design only because it ranks well. Say what behaviour it relies on, and
  check that the model has that behaviour (`METHODS.md`, *What is assumed*). A design
  that wins by exploiting a gap in the model is a bug report, not a result.
- Say whether a design needs anything not on chain today, or a hard fork.
- Every design is ranked on the same seeds, so many tries will find some that the seeds
  happen to favour. A small lead is not a finding; do not tune settings to climb the list.
- When a result shows a new trend, or confirms or contradicts one in `LESSONS.md`, update
  that file.


## Challenging the method

Use the same [method review fields](.github/ISSUE_TEMPLATE/method.yml) as other
contributors. State the claim and epoch, a counterexample, affected stakeholders,
the predicted direction of change and a check that could disprove the explanation.
A methodological challenge belongs outside the simulated reward-rule list.
