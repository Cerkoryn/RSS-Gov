# Research programme for an AI agent

You are improving reward schemes for Cardano governance. The evaluator is fixed; your job
is to propose better designs and to explain why they should work.

## The loop

1. Read `LESSONS.md`: the trends found so far, and the designs that showed them. Then read
   `results/report.md` and `results/search_front.csv`: which trade-offs the current
   shortlist offers and which it lacks. Read `results/ledger.jsonl` and
   `results/proposals/*.json`: what has been tried, by you and by others.
2. Form a hypothesis about the mechanism, in one or two sentences, naming the axis it
   should move and the axis it risks. Example: "A cap keeps the participation gain of
   proportional pay but invites the largest DReps to split; adding a floor of 50
   delegators per DRep should make splitting costly without losing participation."
3. Write up to five designs in `candidates.yaml` (format below).
4. Run `rss-gov static --schemes candidates.yaml`. It is instant and exact: look at
   `split_gain` and who gets paid before spending simulation time.
5. Run `rss-gov try --source agent candidates.yaml`. Put each design's hypothesis in its
   `hypothesis` field: it is shown with the design if it is accepted.
6. Record the hypothesis and the outcome in `notes/` (one short file per round). A
   rejected proposal that kills a hypothesis is a useful result. When the outcome shows a
   new trend, or confirms or contradicts one in `LESSONS.md`, update that file too.

The five axes are in `config.yaml` under `axes`: participation, decentralisation, skin in
the game, cost and Sybil resistance. A proposal is accepted only when
it widens the front: it raises the holdout hypervolume by an amount whose 95% interval
excludes zero, and no design already on the front matches or beats it on every axis (within
each axis's meaningful margin). Most proposals will be rejected. That is expected. An accepted proposal is
not a recommendation: the report's shortlist also applies the guardrails.

## Proposal format

```yaml
- name: capped_floor_25          # unique, descriptive
  hypothesis: A floor of 25 delegators makes splitting costly without losing participation.
  alpha: 1.0                     # weight = counted voting power ** alpha
  cap_ada: 10000000              # counted voting power is at most this
  min_delegators: 25
  budget_ada: 2500000            # optional; default is the programme budget
- preset: sqrt                   # or start from a named scheme and override
  name: sqrt_gate
  activity_gate: 0.5
```

Fields: `budget_ada`, `alpha`, `basis` (`power` or `delegators`), `cap_ada`, `k_exclude`,
`skip_share`, `min_paid`, `top_weight`, `n_pay`, `roll_down`, `min_power_ada`, `min_share`,
`min_delegators`, `min_pledge_ada`, `activity_gate`, `rationale_bonus`, `equal_share`, `per_vote_ada`,
`max_award_share`, `delegator_share`, `delegator_mode` (`passthrough`, `flat` or
`per_drep`), `delegator_alpha` (with `per_drep`: 1 by counted power, 0 equal per DRep),
`delegator_k_exclude`, `delegator_yield_cap`, `pledge_leverage`, `pledge_rate`,
`pledge_hold_epochs` (epochs pledge must be held before it counts), `hard_cap`,
`fee_ada` (ADA per governance action, on top of `budget_ada`; needs a hard fork). See
`src/rss_gov/mechanisms.py`.
Every scheme pays only for explicit votes; that is not a parameter. Nor is this: a scheme
that skips the K largest DReps pays at least K where that many qualify, and one that leaves
out the delegators of the K largest pays delegators through at least K DReps where that
many are paid.

## What you may change

- `candidates.yaml`, `notes/` and `LESSONS.md`: freely, keeping `LESSONS.md` to its format.
- `src/rss_gov/mechanisms.py`: you may add a new field to the family when a hypothesis
  cannot be expressed with the existing ones. It must read only what `Round` provides,
  default to "off", pay nothing to a DRep that has not voted, come with a test in
  `tests/test_mechanisms.py`, and state what it needs on chain in `feasibility()`.

## What you may not change

- `model.py`, `calibrate.py`, `experiment.py`, `search.py`, `metrics.py`, `static.py`,
  the axes, guardrails, scenarios, assumptions or tolerances in `config.yaml`, or anything
  under `results/` by hand. If you believe the evaluator is wrong, write the argument in
  `notes/` and stop; a human decides.

## Standards

- Do not claim an effect that is smaller than its interval, or smaller than the axis's
  `meaningful` difference.
- Report every axis a design moves, including the ones it makes worse.
- Do not propose a design only because it scores well. Say what behaviour it relies on,
  and check that behaviour is one the model actually has (`METHODS.md`, "What is
  assumed"). A design that wins by exploiting a gap in the model is a bug report, not a
  result.
- Say whether a design needs anything not on chain today.
- The holdout seeds are reused by every `try`. `rss-gov try` replaces them after
  `search.tries_per_holdout` new designs and tries the accepted ones again; a design
  accepted on luck then drops out. Do not try to work around this.
