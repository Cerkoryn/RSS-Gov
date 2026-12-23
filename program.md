# A contribution brief for an AI agent

RSS-Gov is in **Phase 1**: broad exploration of Cardano governance reward designs across
participation, decentralisation, skin in the game, Treasury cost and Sybil risk. Later phases will
stress-test a shortlist, evaluate a potential treasury-funded mainnet multisig pilot, and
(only far in the future, if validated) consider protocol changes. Keep that goal in mind:
pilot-testable rules (no hard fork) are directly actionable, while hard-fork rules are still
worth testing when they clarify trade-offs.

Choose a task: improve a reward design, [challenge or add a lesson](#challenge-a-lesson),
or audit a weakness in the method. A lesson review or method audit can use existing results
without submitting a new rule.

## Read before proposing

Read `AGENTS.md`, `METHODS.md`, `LESSONS.md` and `CONTRIBUTING.md`. Inspect the current
ranking and all five axes in `results/report.md`, `results/summary.parquet`, or the
results site (`results/site/index.html`). Check `config.yaml` under `designs.ideas` and
`results/proposals/` for previous attempts so you do not duplicate them.

Keep two behavioural caveats in mind before chasing a score:
- **Responses to rewards are assumed, not measured.** Nobody has been paid on mainnet yet.
  A gain that appears only under one untested channel (for example, promotion attracting
  delegators or delegators chasing high yields) is fragile. Check the single-response
  diagnostics and stress tests.
- **Pledge is traced from linked accounts on chain.** Large DReps often hold ADA in
  untraced accounts, so pledge-sensitive results remain provisional.

For each submission report, record the submission date, evaluated method and code revision,
snapshot epoch, comparison universe (including funding levels and unpaid governance),
and reproducible commands. Declare a primary outcome before searching and distinguish
exploratory findings from that planned comparison. Report all five measures, including
losses outside any selected pair of axes.

For a design, state a hypothesis in one or two sentences. Name the axis it should improve, the axis
it risks and the behaviour it relies on. Check that the model represents that behaviour.
An apparent win that exploits a model gap belongs in a method review.

## Define the comparison

Every design is a rule at one budget or fee. Every rule runs at every configured budget
or fee, with the same scenario, seeds and programme as its competitors.

For the ranking, report the net benefit under the stated values and scenario, together
with paired differences and intervals. Do not change the evaluator to make an idea win.

For a two-axis Pareto frontier, name both axes and their preferred directions. Compare
with every design at every budget or fee, including unpaid governance, in the same
scenario and programme. A design dominates another only when it is no worse on either
selected axis and strictly better on at least one. A frontier design has no dominating
competitor in that complete comparison. Beating one selected rule does not establish a
frontier improvement. State whether the new design adds a trade-off point or dominates
an existing frontier point.

Inspect all five axes even when targeting two. Participation, decentralisation and
pledge backing prefer higher values. Treasury cost and split exposure prefer lower values.
The stored `annual_cost_ada` includes all payouts and delivery. `treasury_cost_ada` is the
Treasury's part, its direct cost. Apply the Sybil penalty to the full amount.
A two-axis frontier can conceal losses on the other three and need not improve net
benefit. Report those losses and whether the result persists across the configured
response scenarios, single-reaction diagnostics and stress tests.

Use paired differences with intervals and the configured `meaningful` differences.
A point estimate on the frontier is not proof of a reliable improvement when the
uncertainty allows a reversal. Intervals describe simulation noise, not uncertainty in
behavioural assumptions. Do not tune many settings to the fixed seeds, select a lucky
scenario or give a favourite extra runs. A small lead after many tries is not a finding.

## Propose a rule using existing settings

If the form can express the idea, no code is needed. For example

```yaml
name: capped_floor_50
hypothesis: A delegator floor may reduce splitting while retaining participation.
alpha: 1.0
cap_ada: 20000000
min_delegators: 50
```

Use the fields in `proposals.FIELDS`. Set no budget. `fee_ada: true` selects fee funding
rather than a particular fee, and `fee_tops_up: true` with it a budget and a fee together. Run `rss-gov submit your.yaml`, `rss-gov run` and
`rss-gov report` to check and evaluate locally (requires the epoch data pull, see `README.md`
under Quick start). Duplicate rules are refused.

To publish, use the site's [Contribute page](https://rssgov.xyz/propose.html#builder)
and create the filled-in GitHub proposal issue. This requires a GitHub account and opens
an English form: review `Hypothesis` and `Rule`, then select **Create**. Explanations may
be written in Japanese. If a long prefilled link fails, use the builder’s copyable
`Hypothesis` and `Rule` fields and its empty-form link.
The proposal issue form adds the `proposal` label. `.github/workflows/proposal.yml`
checks it, runs the simulations, commits the results and publishes the site without a
merge approval. It comments on the issue and closes it after success. Automatic runs
allow 20 proposals per author and 100 in all over 24 hours. Beyond those limits,
a proposal waits for a maintainer. A local submission alone does not publish anything.

## Add a building block

If existing settings cannot express the idea, first open an issue describing the rule
and the on-chain data it needs, then propose a pull request.

- Add a field to `Scheme` in `src/rss_gov/mechanisms.py`, defaulting to off. Read only
  what `Round` provides, reward only explicit votes and state on-chain requirements in
  `feasibility()`. Preserve the unpaid equivalence required by `AGENTS.md`.
- Add its plain sentence in `designs.sentence` and mirror it in `web/checks.js`.
  Mirror `weights` and `allocate` there if allocation changes.
- Add a field in `proposals.FIELDS` with a range and plain label.
- Add an idea under `designs.ideas` in `config.yaml`, preferably changing one block in
  an existing rule so its effect is clear. Keep distinct dead ends listed too.
- Add meaningful mechanism tests and update `METHODS.md` to match the code.
- Raise the version in `mechanisms.rules_version` only when existing settings change
  behaviour, and only for the rules it changes: their designs are simulated again.
- A new setting changes no ballot: add it, with its neutral value, to `_BALLOT_ADDED` in
  `website.py` under a new version.

Run `pytest -q`, `ruff check .` and `ruff format --check .`. Report the changes,
verification and remaining uncertainty. Say whether deployment needs data unavailable
on chain today or a hard fork.

## Keep evaluation fixed

For a design contribution, do not change `model.py`, `calibrate.py`, `experiment.py`,
`ranking.py`, `metrics.py`, `static.py`, or the axes, scenarios, assumptions, ranking
values, seeds or tolerances in `config.yaml`. Do not edit generated results by hand.
Follow `AGENTS.md` for required changes that support a new block.

If the evaluator seems wrong, use the [method review fields](.github/ISSUE_TEMPLATE/method.yml).
Identify the claim and data epoch, counterexample, affected stakeholders, predicted
direction of change and a check that could disprove your explanation. Method reviews
open a discussion outside the reward-rule queue. Explain a proposed correction and its
evidence separately from claims that a design performs better.

## Challenge a lesson

1. Pick a claim in `LESSONS.md`. Quote its ID, prediction and scope. State what
   would contradict it before looking for examples. Distinguish a claim about
   every design from a trend or a result limited to one scenario.
2. Reproduce the cited comparison. Look for an exception within its scope.
   For example, if a claim says excluding large DReps always spreads power,
   compare rules differing only in that exclusion at matched funding levels.
   Check other configured budgets and responses to see where the claim holds.
3. Keep the evaluator fixed. For simulated effects, use paired differences on
   the same seeds. Check that the 95% interval excludes zero and the effect exceeds
   the configured meaningful difference. For exact claims, show the calculation
   on the same snapshot. Report inconclusive results as such.
4. Edit `LESSONS.md` according to the evidence. Keep a supported claim, narrow
   one that holds only under specific conditions, or remove a disproved claim
   from the active list. A clear exception can disprove an “always” claim.
   A trend needs evidence across designs. An isolated noisy reversal is insufficient.
   No replacement lesson is required. Keep other IDs stable, never reuse retired
   IDs and leave `LESSONS-HISTORY.md` untouched.
5. In the pull request, cite the ID, original evidence, counterexample, designs,
   funding levels, epoch, scenarios and reproducible commands. Report all five
   measures, uncertainty and the reason for the edit. Update references to the
   changed claim. If the issue is a model gap, use a method review.

For a new finding, add a lesson only when the evidence supports a trend across
designs. Include the mechanism, trade-offs, scope and supporting comparisons.
