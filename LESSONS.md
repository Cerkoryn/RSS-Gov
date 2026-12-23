# Lessons

The trends that hold across reward designs now, with the evidence. A working log for
people and agents proposing designs (`program.md`); it is not published on the site.
Every lesson of earlier rounds, with how it was found, is in `LESSONS-HISTORY.md`
(L1 to L50); each lesson here names the ones it rests on.

## How to keep it

- **One trend per lesson**, stated as a claim across designs, not about one design.
- **Evidence**: the designs compared (names as on the site), the scenario, and the size
  of the effect, with the run it comes from. Numbers drift when the data or the model
  changes; the direction should not. If a number changes sign or falls inside its
  interval, the lesson needs checking.
- **Only meaningful effects count**: a paired difference whose 95% interval excludes zero
  and that is larger than the axis's `meaningful` difference in `config.yaml`.
- **Why**: the mechanism in the model behind it (`METHODS.md`). A lesson that rests on an
  assumed reaction says so.
- **Keep it current.** [Test a lesson against counterexamples](program.md#challenge-a-lesson).
  Narrow claims that hold only in some cases. Remove disproved lessons even if there
  is no replacement. Cite the ID and evidence in the pull request. Keep the remaining
  IDs stable and never reuse a retired ID. Leave `LESSONS-HISTORY.md` unchanged.

## The runs

Every design is a rule at every budget (1M, 2M, 5M, 10M and 20M ADA a year, over a year) or,
for rules paid by a proposer fee, at 1,000, 5,000 and 10,000 ADA per action (plus hybrid rules
that combine a budget with a fee): 743 paid designs (595 Treasury-only, 138 fee-only and 10
hybrid), all on the same seeds, with data to epoch 673. Unless stated, a number is net benefit
in ADA a year with the `central` reactions over the year, and `±` is a paired 95% interval.
"DReps" is the number of DReps holding over 67% of the voting power: more is more decentralised.
"The base rule" is `by_pledge_skip30_d80_not70`: it led R14 to R18, and most ideas change one
setting in it.

- **R15** (2026-12-08): 626 designs, the first with every rule at every budget.
- **R17** (2026-12-09): fee designs, each 10,000 ADA of fee halving the actions made (assumed),
  and the former premium on Treasury spending. (R16, the same day, was replaced by it.)
- **R18** (2026-12-09): the pledge leverage L as a setting, 1 and 2; skin in the game as a share
  of the ADA delegated to DReps.
- **R19** (2026-12-10): yield felt in full only up to 3 points, and designs ranked by score
  alone (the floor only marks).
- **R20** (2026-12-10): the 857 designs of R19 run again after an outside review, with corrected
  rules: a DRep's gain from voting is worked out as if it alone changed its vote; money held back
  by a limit per DRep stays unspent; the year has 73 epochs; what splitting takes is a share of
  what is paid, not of the budget. Two new stress tests on what delegators are assumed to do
  (C15). Designs no further behind the first than luck explains are marked as tied with it (C11).
- **R21** (2026-12-11): the runs of R20 with a corrected Sybil test, after a second outside review.
  Splitting is compared with the best one honest DRep could do, which may mean holding ADA back,
  for an outsider with as much ADA as the largest account. R20 compared it with one DRep holding
  all of it and tried 1M to 30M, which put designs with limits by rank far too low (C16).
- **R22** (2026-12-11): new data, to epoch 673, with which the model of R21 failed its own check
  against history. The model was reworked: DReps stop voting for good at a fitted rate, and less
  often when paid; a DRep's own ADA stays with it; past actions are replayed in stretches. The
  check now forecasts 40 epochs from eight past dates instead of one, against the same
  tolerances, and passes. History has no pay in it, so the check tests only the unpaid world.
  Designs that repeat others were taken off (C19) and stress tests run on fewer seeds: 100 for
  `central`, 40 for `low` and `high`, 20 for the two of C15 and 10 for the rest.

- **R23** (2026-12-11) retains the epoch 673 paid runs and values, expands the split
  calculation from 23 to all 837 incumbents and checks reach and retention separately
  on ten paired seeds each. Weak-loss warnings now reflect uncertainty. Nothing in the
  stake-pool refresh changed the assumed responses.

- **R23.1** (2026-12-11) freezes the Phase 1 method. It adds both outreach
  rankings using the same ten seeds, shows cost intervals and operator incentives,
  and rejects fixed-rate rules with a separate equal share or rationale bonus.
  All 521 original entries retain their scores and runs.

- **Direct Treasury cost** (2026-12-14) revalues the stored epoch 673 runs for
  525 Treasury and 66 fee designs. Each Treasury ADA counts once. Fees add zero
  direct Treasury cost. The splitting penalty still applies to all payouts.
  Both the report and browser use the same 2,000 draws for the sensitivity check.

- **Two pots & method reviews** (2026-12-14) adds the `power_share` building block, the
  `power_plus_pledge` idea, and proposal `issue_38` (C22), and qualifies C3, C7, C11, and
  C15 for method reviews #41 and #53. No existing design's runs or scores change.

- **Lesson review** (2026-12-15, PR #54) tests C4, C5, C7, C10, C13, C14, C17 and C19 against
  the stored runs of the 649 paid designs listed at `7d556a2`, and against one-off runs of the
  same evaluator on the same seeds where the stored runs cannot answer. What would contradict
  each claim was written down before computing. Each change is marked in its lesson. The other
  lessons were checked for direction and left as they are.

- **Three blocks & a cap fix** (2026-12-23) adds `pledge_pot_rate`, base pay
  (`base_per_vote_ada`) and `fee_tops_up`, each with one idea that changes `power_plus_pledge`
  (C23, C24, C25). It also corrects what a DRep expects from voting or adding pledge under
  `redistribute_cap`: the others' excess is now shared out again for each DRep's own case. The
  11 such rules were run again; no central score moved by more than 0.07M ADA. No other
  design's runs, scores or ballots changed, and the calibration is the same.

- **Locked pay** (2026-12-23) adds `lock_above_ada`: a DRep above this size is paid in ADA that is
  locked as its own pledge until the programme ends. Three ideas use it, above 50M ADA (C26). No
  other design's runs, scores or ballots changed, and the calibration is the same.

- **Fee engine fixes & ranking defaults** (2026-12-23) fixes four bugs affecting the 148 fee and
  hybrid designs only: reach and newcomer entry now use voting effort at history's action rate so
  deterring proposals no longer inflates promotion; fee-only base-per-vote and pledge-pot payouts
  use actual closing actions and carry unspent pledge-pot remainders forward; payouts wait during
  idle 12-epoch windows with no closing action; and `treasury_cost_ada` is tracked per seed. In
  the ranking, deterred proposals cost `forgone_action_ada` (50,000 ADA/action), locked-pay
  designs are scored at the 25% leak case (`lock_leaks`) with holds and fails shown beside them in
  the report and details, and the `"tied for first"` mark is retired. Only the 148 fee/hybrid
  designs were simulated again; all 595 Treasury-only designs, all 743 ballot IDs and the
  calibration are unchanged.

Unless a round is specified, scores below use this valuation. A few are also given **without the splitting
loss**: what the score would be if nothing were lost to splitting. They show what a rule buys
from honest people.

## What money buys

**C1. Few designs clear their cost with weak reactions.** History L11, L12, L48.
- In `low`, 30 of 743 paid designs have pointwise intervals above zero: 28
  Treasury-only and two fee-only (`issue_57_fee_1k` +0.59M ± 0.44M and
  `issue_58_fee_1k` +0.52M ± 0.43M). Top examples are `issue_60_1m`
  (+1.60M ± 0.51M), `issue_60_2m` (+1.34M ± 0.48M) and `issue_56_1m`
  (+1.27M ± 0.45M). The intervals cover simulation noise on 40 seeds and leave
  selection effects open.
- In `central`, 253 scores are positive and 193 have lower bounds above zero.
  Of those, 69 have a 1M Treasury budget, 58 have 2M, 31 have 5M, six have 10M,
  23 are fee-only and six combine a budget with a fee. Treasury spending,
  deterred-proposal costs and split exposure remain when reactions weaken.

**C2. Paying DReps buys votes quickly, and stops buying at about 1M to 2M ADA a year.**
*Holds; rests on the voting reaction.* History: L15, L47, L50.
- Evidence (the best grid design that pays DReps only, by budget): +3.14M at 1M
  and +3.12M at 2M (both `by_power_skip30`), then +0.87M, −3.68M and −14.17M
  at 5M, 10M and 20M (`by_pledge_skip30`). The paired advantage of 1M over
  2M is +0.02M ± 0.35M.
- The gains of `by_power_skip30_1m` rest on DReps voting more and on reach: with `voting_only` it
  adds 1.0 of its 1.1 points of participation and 2.1 of its 2.9 DReps, with `reinvest_only` 1.4
  DReps.
- Why: a DRep's reaction grows with the log of pay per vote against the effort of voting, and
  its vote rate cannot pass 1.
- Narrowed by C22: this is what one pot buys. With the DReps' money in two pots the best
  budget is still 2M, but DRep-only rules stay well above zero at 5M
  (`power_plus_pledge_5m` +3.46M ± 0.45M and `issue_38_5m` +3.39M ± 0.40M, against +0.87M
  for the best one-pot grid rule and +1.61M for `issue_50_5m`) and fall below zero from 10M.

**C3. Paying delegators can spread power, but the best central score in this family
uses a 5M budget.** History L4, L5, L45, L46, L50.
- The base rule still adds 4.5, 8.3 and 13.4 DReps and 2.0, 3.2 and 5.0 participation
  points at 5M, 10M and 20M. The corresponding scores are +0.67M, −0.67M and
  −8.04M. Before the split penalty they are +3.63M, +5.26M and +3.83M.
- The best delegator-paying scores at 1M and 2M are +2.53M and +2.67M from
  `by_power_skip30_d50_not70`. At 5M the half-share pledge rule leads (+2.89M).
  At 10M `min_pledge_10m` leads (+2.00M). At 20M the best is `pot_grows_with_pledge`, which spends only about 0.23M.
- Half to delegators beats 80% on the base rule by +1.90M ± 0.33M at 2M,
  +2.22M ± 0.43M at 5M and +2.13M ± 0.44M at 10M. The 5M half-share rule
  scores −0.91M after six months and +2.89M after a year. Moves take time to build up.
- Caveat (method review #41): in frozen R23.1 the leaving reference averages only DReps whose
  delegators are paid, which can overstate always-abstain outflows for rules that pay
  delegators through a narrow set of small DReps; check `central_abstainers_stay` (C15).

## Where the money goes

**C4. Excluding large DReps from delegator pay can reverse the trade-off once splitting
is counted, where the DRep award itself leaves little to gain by splitting.** *Narrowed in
the lesson review.* History L21, L33, L39, L40, L41.
- At 10M the base rule loses 0.90M ± 0.46M against paying through every qualifying
  DRep. Without the penalty it gains 2.63M ± 0.46M. The additional exclusion spreads
  delegation but gives a large traced pledge a way to qualify in pieces.
- Keeping that delegator exclusion, skipping 30 for DRep awards still beats skipping
  10 by 4.41M ± 0.40M and skipping none by 9.68M ± 0.44M.
- Across the 120 grid pairs with and without the exclusion, it is clearly worse with the
  penalty in 27, clearly better in 73 and unclear in 20. It is worse in 19 of the 20 pairs
  that pay DReps by power or pledge and skip none: there the exclusion is the only way to
  gain by splitting (exposure 0% without it, 31.7% and 37.1% with it and half to
  delegators). It is also worse in 7 of 20 pairs by pledge that skip 10 or 30, and in one
  by power that skips 10. In 21 of the 27 it is clearly better without the penalty.
- It is never clearly worse under equal pay (better in 53 of 60; the exposure is 97% either
  way) or by power skipping 30 (better in 8 of 10; the exposure falls from 54.3% to 45.2%).

**C5. The advantage of paying by pledge depends on the delegator share and on how many of
the largest DReps are skipped.** *Widened in the lesson review.* History L3,
L8, L9, L10, L13, L14, L17.
- For DRep-only rules skipping 30, pledge beats power by 0.46M ± 0.43M at 5M
  and 1.71M ± 0.41M at 10M. At 1M and 2M the intervals on their gaps include zero.
- For DRep-only rules skipping 10, pledge beats power at every budget: by 1.19M ± 0.31M,
  1.69M ± 0.35M, 2.25M ± 0.43M, 3.33M ± 0.36M and 3.95M ± 0.38M at 1M to 20M. Skipping
  none it leads by 1.03M ± 0.29M at 1M and 2.42M to 3.44M above, though both rules are
  below zero there. The tie at 1M and 2M is specific to skipping 30.
- With half to delegators outside the largest 70, pledge trails by 0.65M ± 0.35M at
  1M and leads by 0.77M ± 0.44M at 5M. At 10M with 80% to delegators it leads
  by 1.17M ± 0.40M over power and 2.81M ± 0.53M over equal pay.
- At the same skip of 30, the group split gain under pledge rises from 24.1% for
  DRep-only to 37.1% with half and 59.4% with 80% routed outside the top 70.
  Where an award follows pledge, a large traced balance below the DRep cutoff
  but above the delegator cutoff can change who gets the second pot.

**C6. Flat pay, caps and rank exclusions can redirect rewards to a splitting group.**
History L1, L2, L7.
- Evidence (share of the pay gained by splitting): `equal` 97%, `sqrt` 59%, `proportional` 0%,
  `capped` 29%, `middle_out` 27%, `by_power_skip30` 54%, `by_pledge_skip30` 24%, the base rule
  59%. These are snapshot calculations with full voting and cooperation. A new identity
  can earn an equal share or clear a rank cutoff without increasing total stake.
- Concentration depends on behavior. When awards help attract delegation, paying by
  power can reinforce large DReps' lead. With the default 100 seeds, `proportional`
  scores below zero at every budget. On ten matched seeds, `proportional_1m` moves
  from −1.90M with paid outreach to +1.98M without it, a gain of 3.88M ± 0.98M.

## Ideas and settings

**C7. Minimum pledge cuts the base rule's split exposure substantially.** History L27,
L32, L37, L38, L42, L44.
- A minimum lowers group exposure from 59.4% to 10.7% and raises the score by
  0.84M ± 0.28M at 1M, 1.29M ± 0.33M at 2M, 2.13M ± 0.45M at 5M and
  2.67M ± 0.47M at 10M. `min_pledge_5m` ranked 10th before the two-pot rules (16th of 659
  now). It pays 21 DReps today. At 10M it scores +2.00M. Without the penalty it trails the
  base by 2.19M.
- Caveat (method reviews #53 and #41; lesson review): the cut is in the scored group test.
  With 75 identities the group exposure is 11.3%, while an operator moving only its traced
  self-stake to a second identity still gains 44.2 points (58.9 on the base rule), which
  the score does not count (C20). The score gain also rests on DReps with `pledge_leverage`
  buying their way past the 10,000 ADA minimum (`paid_per_round` rises from 21 at the
  snapshot to 39.5–57.4 in `central`; `METHODS.md` was updated in `dc23b1f` to match).
  Blocking top-ups below the minimum (one-off run on the same 100 seeds, issue #53) drops
  `min_pledge` by 1.65M to 5.76M and leaves it trailing the base rule by 0.81M ± 0.31M,
  1.76M ± 0.45M, 3.35M ± 0.51M and 2.95M ± 0.52M at 1M to 10M, though its 10.7% snapshot
  split exposure still holds. Paying delegators through a narrow qualifying set also inherits
  the paying-only leaving reference of #41.
- At 10M a flat delegator yield improves the score by 1.49M ± 0.42M, while
  capping yield costs 1.34M ± 0.39M and paying the skipped DReps a quarter costs
  5.58M ± 0.50M. Removing the vote minimum changes it by −0.07M ± 0.51M.
- These are variations on the old base. Their gains do not establish how the same
  changes work on the small DRep-only leaders.

**C8. The published proposals buy little; the best of them pay DReps from a small budget.**
*Holds.* History: L11, L13, L47.
- Evidence (each at its best budget): `middle_out_1m` +2.40M (14th), `top_100_gated_1m` +1.18M,
  `top_m_equal_1m` +1.01M, `capped_1m` +0.75M, `exclude_k_pay_n` +0.26M ± 0.27M (10 ADA a vote
  spends about 0.1M a year at any budget). Below zero at every budget: `threshold_k`,
  `threshold_k_proportional`, `equal_plus_power`, `top_m_proportional`, `top_haircut`,
  `delegators_first`, `delegator_count_sqrt` and `pledge_soft_cap` (best −0.10M).
- `pledge_hard_cap` (a hard fork) is −21.5M ± 0.5M at 1M: limiting voting power to 1,000 times
  traced pledge leaves 17% of today's voting power and takes 15 of the 23 points of
  participation, and pledge hardly grows.
- Why: they pay DReps only, so they stop buying at 1M to 2M (C2), or pay delegators through the
  largest DReps (C4).

**C9. Fees can buy participation at zero direct Treasury cost, but their net score turns on what
deterred proposals are worth.** *Updated (2026-12-23) after the fee engine fixes and the default
50,000 ADA cost per deterred action.* History L11.
- The DRep-only `proposer_fee` now scores +0.53M ± 0.28M, +0.55M ± 0.34M and
  +0.30M ± 0.33M at 1K, 5K and 10K per action. With delegator pay the
  corresponding scores are −0.17M, −0.89M and −1.15M. All require a ledger
  change.
- At 10K the model deters half of proposals, about 42 actions a year. The DRep-only
  design pays 429,400 ± 25,911 ADA annually from fees, including delivery. Its
  direct Treasury cost is zero, and the split penalty still applies to those payouts.
  With `upkeep` held at history's action rate, harm of 57,183 ADA per missing
  action erases the estimated advantage over unpaid governance (the default
  50,000 ADA/action leaves +0.30M, inside its interval). The model cannot infer
  that harm from willingness to pay.
- A ratified withdrawal could pass a fee back to the Treasury. The score does not
  price pass-through, and the 50,000 ADA/action figure is a screening default
  rather than a calibrated cost; sweep that cost before considering fees.

**C23. A fee on top of a budget no longer beats the same budget alone once deterrence is not
rewarded.** *Revised (2026-12-23) after fixing `upkeep` scaling and pricing forgone actions at
50,000 ADA each; rests on `fee_halving_ada` and `forgone_action_ada`.*
- Before the fix, `budget_plus_fee` led `power_plus_pledge` (+6.13M vs +3.72M at 1M,
  +6.91M vs +4.26M at 2M) because halving actions shrank `upkeep` in the reach and entry
  formulas while lost proposals cost nothing.
- With undeterred `upkeep`, per-seed Treasury accounting and 50,000 ADA per deterred action
  (`central`, 100 seeds), `budget_plus_fee` trails `power_plus_pledge` at every budget:
  +2.99M ± 0.43M vs +3.72M ± 0.41M at 1M (−0.73M ± 0.39M), +3.54M ± 0.42M vs +4.26M ± 0.38M
  at 2M (−0.72M ± 0.39M) and +2.40M ± 0.47M vs +3.46M ± 0.45M at 5M (−1.06M ± 0.40M).
- Why: the fee money alone adds only about 0.43M ADA a year at 10K, while deterring roughly
  42 actions a year costs 2.10M ADA at 50,000 ADA each. Under the Phase 1 defaults, hybrid
  fee top-ups rank behind the leading Treasury-only two-pot rules.

## Limits of the ranking

**C10. A wealthy newcomer takes about half to four fifths of what a DRep-only rule pays by pledge
from the Treasury, and more as the budget grows to 5M. Its share shrinks as the budget grows only
where most of the pay goes to delegators.** *Narrowed in the lesson review (it said "most of any pay
tied to pledge, and more as the budget shrinks"); stress tests, not in the score; rests on cheap
identities, as a DRep deposit is refundable.* History: L23, L25, L26, L30, L31, L34, L36, L43.
- Evidence (`central_whale_split`, 100M ADA, share of the pay): the base rule 29% / 40% / 50% at
  20M / 10M / 5M; its DReps hold 22% / 16% / 10% of all voting power. `by_pledge_skip30_2m` 71%,
  `by_pledge_skip10_2m` 67%, `proposer_fee_fee_10k` 52%. DReps-only rules by voting power
  (`by_power_skip30_1m`, `middle_out_1m`) 0%.
- By budget (1M / 2M / 5M / 10M / 20M): `by_pledge_skip30` 67% / 71% / 77% / 79% / 79% and
  `by_pledge` 57% / 67% / 76% / 72% / 71%; the eight DRep-only Treasury rules by pledge without
  a hard cap give it 48% to 79%. Paired on the ten seeds, the share under
  `by_pledge_skip30` rises by 4.7 ± 1.5 points from 1M to 2M and 6.1 ± 2.0 from 2M to 5M. The
  base rule has 57% / 55% / 50% / 40% / 29%: the falls of 10.6 ± 2.2 and 11.2 ± 1.7 points come
  at 10M and 20M, and 1M to 2M is unclear (−2.1 ± 2.1). Over the 46 Treasury rules that read
  pledge (at `7d556a2`), the share clearly rises from 1M to 2M in 22 and falls in 1; from 10M to
  20M it rises in 1 and falls in 37 (unpaired intervals from the stored summary). The newcomer
  wants 1% a year on the ADA it brings, so a small pot draws less of it.
- The share stays under half at every budget for five of those 46 rules, each of which changes
  how the pledge or the delegator pot counts: `delegator_even_yield` (10% to 27%),
  `delegator_yield_cap` (20% to 44%), `delegator_sqrt_pots` (28% to 47%), `pledge_held` (25% to
  39%) and `pledge_hard_cap` (0% to 10%). It also stays under half for 31 of the 32 fee rules
  that read pledge (0% to 23% at 1,000 ADA an action, 4% to just under 50% at 10,000): they
  pay out less than 1M a year. Only 14 of the 78 rules give the newcomer half or more at
  every level.
- It need not split. On today's DReps, someone with the ADA of the largest account (88.9M) takes
  96% of the pay of `by_pledge_skip30_2m` with one DRep, and 98% with five. Only the excess counts in the outsider test. The larger incumbent gain sets the penalty here: the pledge is its own ADA, at risk like any DRep's, and counts as skin in
  the game. So a design can score higher with such a newcomer than without
  (`by_pledge_skip10_2m`, +4.3M against +2.1M on the same 10 runs). Anyone choosing a rule should
  look at this share beside the score.
- Without a newcomer pay by pledge is concentrated too: the 10 best-paid DReps get 91% of it
  under `by_pledge_skip30_2m` on today's DReps (73% over the year with `central`), against 56%
  under `by_power_skip30_1m` and 15% under `middle_out_1m`.
- Why: pledge pays for ADA one already holds, all DReps together have little of it traced, and
  nothing stops one holder from running many DReps. The score counts only what is gained by
  splitting (`split_gain`).

**C11. The leading group is close under the default values.** History L49.
- Ten designs meet the combined-interval tie rule. `by_power_skip30_1m` scores
  +3.14M ± 0.34M, followed by `by_power_skip30_2m`, `by_pledge_skip30_2m`,
  `proposer_fee_fee_10k` and `by_pledge_skip30_d50_not70_5m`. The leader's
  paired gap to second is +0.02M ± 0.35M.
- Shaking values gives first place to the 10K fee in 24.75% of draws, the 2M
  power rule in 13.85%, the 5M half-share pledge rule in 9.90% and the 1M
  power rule in 9.50%.
- R22's six-design confirmation used seeds 1000–1099 and different penalties.
  Reserve new seeds for a future frozen shortlist. Neither the tie rule nor these
  pointwise intervals corrects for selection among hundreds.
- Resampling the 100 central seeds jointly across all rules 4,000 times puts
  `by_power_skip30_1m` first in 31.1% of resamples at fixed values
  (NumPy default generator, seed 0, multinomial seed counts). This measures
  simulation variability under the model. It gives no probability of winning on chain.
- With the two-pot designs listed (C22, 659 paid designs) that earlier group is no longer
  first. `power_plus_pledge_2m` scores +4.26M ± 0.38M, and `issue_38_2m` (+3.97M ± 0.39M)
  and `power_plus_pledge_1m` (+3.72M ± 0.41M) meet the tie rule with it. Their paired leads
  over `by_power_skip30_1m` are +1.13M ± 0.31M, +0.84M ± 0.31M and +0.58M ± 0.31M; against
  the prior leader `issue_50_2m` (+3.48M ± 0.35M), they are +0.78M ± 0.38M, +0.49M ± 0.37M
  and +0.24M ± 0.37M (inconclusive at 1M). Shaking values ±50% puts `power_plus_pledge_2m`
  first in 67% of draws. Both rules were pre-registered on holdout seeds (5000–5059, checked
  on 6000–6099), though fresh-seed confirmation still belongs before any pilot shortlist.
- Across all 743 paid designs after the fee fixes and defaults, the `"tied for first"` mark
  was retired and Treasury-only two-pot proposals lead: `issue_60_2m` (+4.74M ± 0.40M, first
  in 79% of ±50% value draws), `issue_56_2m` (+4.55M ± 0.42M) and `power_plus_pledge_2m`
  (+4.26M ± 0.38M).

**C12. Direct Treasury cost alone cannot distinguish fee-only designs.** The former
Treasury premium comparison from R16 is retired.
- All 138 fee-only designs tie with unpaid at zero direct Treasury cost (10 hybrid
  designs add a Treasury budget). Their central scores range from −1.70M
  (`issue_15_fee_10k`) to +1.74M (`issue_57_fee_5k`). Differences come from
  governance gains, deterred-proposal costs and split exposure on total payouts.
- With weak reactions the loss allowance is zero for all 138. Two paired net
  benefit intervals are entirely positive, 57 touch or cross zero and 79 are
  entirely negative.

**C13. Counting voting power up to twice the pledge instead of once changes little up to 2M ADA
a year and costs more the larger the budget.** *Holds; rests on the pledge reaction.* New in
R18.
- Evidence (each grid rule at L = 2 against itself at L = 1, paired; 75 pairs): worse in 46,
  better in none, no clear difference in 29. Median by budget: −0.14M at 1M, −0.06M at 2M, −0.39M
  at 5M, −0.58M at 10M, −1.01M at 20M.
- A much larger L costs more (the base rule at 10M against L = 1, run beside the study on the
  same 100 seeds in the lesson review): −1.72M ± 0.35M at L = 5, −1.25M ± 0.36M at L = 20,
  −2.83M ± 0.48M at L = 100, −3.64M ± 0.49M at L = 1,000. The steps are uneven: L = 20 is
  0.47M ± 0.37M ahead of L = 5, where its split exposure is lower (52.6% against 61.7%). R18,
  with the old reaction to yield, had −1.91M, −2.52M, −2.99M and −3.76M.
- "Better in none" is a `central` result. With `low` the 75 pairs give worse in 9, better in
  none and no clear difference in 66. With `high` they give worse in 30 and better in 5, all
  five on rules that skip no DRep (`by_pledge_1m` +0.88M ± 0.38M, `by_pledge_d50_2m` +0.93M ±
  0.36M). Five of 75 is too few to call a trend.
- Why: the larger L is, the less pledge a DRep must add to be paid for the same voting power,
  so it adds less. And one with ADA to spare needs less of it in each fake DRep.

**C14. The larger the budget, the more rides on the assumed reactions, unless the rule pays the
largest DReps by voting power.** *Narrowed in the lesson review.* New in R19.
- Under weak reactions, 371 intervals lie entirely below the loss limit of half
  the direct Treasury cost, 177 overlap and 43 clear it. Among the first 25 the
  counts are 4, 8 and 13 respectively. `by_pledge_skip30_2m` has a margin of
  −0.033M ± 0.397M.
- With strong reactions `no_vote_minimum_20m` leads at +25.19M. It scores
  −5.42M centrally. At 1M the power leader scores +7.36M with strong
  reactions and +3.14M centrally. Budget costs remain even when gains shrink.
- The score with `high` minus the score with `low` (paired on their 40 seeds) is above zero at
  20M and clearly larger than at 1M for 94 of the 107 Treasury rules (at `7d556a2`): 12.5M
  against 6.5M for `by_power_skip30`, 44.2M against 4.8M for the base rule. Two of the other 13
  spend the same at every budget (`exclude_k_pay_n`, `pot_grows_with_pledge`), and
  `pledge_hard_cap` gains about 18M at every budget.
- Most of the rest pay by voting power with no skip. They score lower with strong reactions
  than with weak ones, and the budget does not widen the gap: `threshold_k_proportional` by
  2.6M to 3.1M and `top_m_proportional` by 0.5M to 0.9M (clear at all five budgets), `by_power`
  by 1.45M ± 0.54M at 1M and 0.58M ± 0.62M at 20M, `proportional` by 0.75M ± 0.48M and
  0.34M ± 0.54M. Stronger reactions there mean more reach for the largest (C6).

**C15. What paying delegators is worth at 5M ADA a year and more rests on two guesses about
delegators; small budgets for DReps only do not.** *Holds (stress tests, not in the score).* New in
R20.
- The guesses: always-abstain holders move sooner when DReps' delegators are paid
  (`central_abstainers_stay`: they do not), and delegators favour large DReps as little as the
  moves of the whole fitted window show (`central_size_pull`: in full proportion to size).
- Evidence (median change from `central` on the same 20 seeds, designs that pay delegators):
  abstainers that stay cost 0.2M / 0.5M / 1.1M / 2.1M / 3.5M at 1M / 2M / 5M / 10M / 20M, and
  the stronger pull of size 0.3M / 0.5M / 1.3M / 2.0M / 3.9M. For designs that pay DReps only
  the first changes nothing and the second adds about 0.6M.
- 132 designs stay positive in both. `by_pledge_skip30_d50_not70_5m` scores
  +1.39M and −0.73M in the two tests. The 10M base scores −4.86M and −6.22M.
- The small leaders hold: `by_power_skip30_1m` +2.8M and +2.0M, `by_pledge_skip30_1m` +2.5M and
  +1.3M, `proposer_fee_fee_10k` +2.9M and +2.2M, `middle_out_1m` +2.8M and +2.7M.
- Why: always-abstain accounts hold more ADA than all DReps together, so much of what delegator
  pay buys is some of them leaving sooner. In frozen R23.1 that effect is amplified for
  narrow delegator-paying sets because the leaving reference averages only paying DReps
  (method review #41).

**C16. What splitting is compared with decides how rules with limits by rank score.** *New in R20,
rewritten in R21, extended in R22 (exact).*
- Limits by rank are cliffs. Under `by_pledge_skip30_2m` an outsider with 50M ADA in one DRep is
  among the 30 largest and gets nothing; with just under 37M in it and the rest held back, or
  split over many, almost everything. R20 compared splitting with the first and counted 97% as
  lost. Since R21 it is compared with the second, and the outsider gains 1%.
- Who may split matters as much as who may not. An existing DRep now counts as voting on
  everything, whole or split, as the outsider does. Before, a large DRep a few votes short of the
  minimum seemed unable to gain: `by_pledge_skip30` went from 4% to 20% in seven epochs, mostly
  because one DRep voted again. With the change it goes from 12% to 24%, from other changes in who
  is paid.
- An existing DRep gains more than the outsider for nine of the ten designs
  tied for first in C11. For `equally_skip30_next100_2m` the outsider gains
  52.5% and the incumbent group 20.9%.
- At epoch 673, 156 accounts that delegate hold 30M ADA or more and 42 hold 50M. Most of them
  always abstain (143 and 34), so they may be custodians.
- Why: an owner who would earn nothing as one large DRep would run a smaller one, not give up.
  And one who would split for money would also vote for it.

**C17. Rules that pay by pledge and skip the largest DReps rest on DReps owning more ADA than they
show; pledge rules that pay the largest too can score higher if they own less.** *Narrowed in the
lesson review (stress tests and one-off checks, not in the score).* New in R21.
- Evidence (what the rise in skin in the game adds to the score): 1.5M of `by_pledge_skip30_2m`'s
  +3.1M and 2.1M of `by_pledge_skip10_2m`'s +2.1M; nothing for rules by voting power or equal.
- If DReps can pledge only from what is traced (`central_poor`), `by_pledge_skip30_2m` is at +0.3M
  and `by_pledge_skip30_d50_not70_5m` at −0.5M, but `by_pledge_skip10_2m` at +0.9M,
  `by_pledge_skip30_1m` at +0.8M and `proposer_fee_fee_10k` at +1.9M. If they own 1% of their
  voting power (`central_rich`): +6.3M, +6.7M, +4.7M, +4.3M and +3.9M.
- The gain is ADA added, not ADA declared. One-off check (R21): DReps declare the 0.1% of their
  voting power they are assumed to hide on the first day, paid or not (100 seeds). Scores changed
  by +0.33M ± 0.26M (`by_pledge_skip30_2m`), +0.15M ± 0.24M (`by_pledge_skip10_2m`) and −0.05M ±
  0.31M (`by_pledge_skip30_d50_not70_5m`).
- Which way it cuts depends on the skip (`central_poor` against `central`, paired, run beside
  the study on seeds 0 to 39; the stored test has the first ten). Rules that skip the largest
  lose at every budget: `by_pledge_skip30` 1.98M ± 0.64M at 1M and 4.15M ± 0.77M at 20M,
  `by_pledge_skip10` 1.29M ± 0.64M and 3.16M ± 0.76M, the base rule 0.56M ± 0.45M and 3.21M ±
  0.67M. Rules that skip none and pay delegators gain at small budgets: `by_pledge_d50`
  +1.14M ± 0.49M at 1M and +1.19M ± 0.55M at 2M, `by_pledge_d80` +1.15M ± 0.60M at 2M and
  +1.95M ± 0.66M at 5M, `by_pledge_d80_not70` +1.15M to +1.73M at 2M to 10M. DRep-only
  `by_pledge` is unclear up to 2M (+0.70M ± 0.73M, −0.12M ± 0.59M) and loses 1.8M to 2.3M above.
  Where the largest are paid, hidden ADA is what lets them take the pot and the reach it buys:
  `by_pledge_d80_5m` adds −2.4 DReps with `central` and +0.8 with `central_poor`. None of
  the designs that gain is above +0.4M in either world. In the stored ten-seed test (at
  `7d556a2`), 175 of the 326 designs that read pledge fall by over 0.5M and 45 rise by over 0.5M.
- Declaring would also make splitting pay for more DReps than those observed today.
- Why: traced pledge is less than 1% of the ADA delegated to DReps, so what they really own is the
  largest unknown for these rules. Only signed declarations would show it.

**C18. Scores moved materially between R21 and R22 even though the overall order
changed little.** This is a comparison across revisions.
- Across the 521 common designs the median signed movement was +0.553M, the rank
  correlation was 0.981 and 19 of the first 25 remained. Positive scores rose from
  87 to 143, with 56 crossing up and none down. Data, model and split field all
  changed. A single median movement cannot establish an error bound.
- Holding R22's runs fixed and changing only incumbent coverage in R23 lowers that
  count to 117. Of the 521 designs, 103 gain over one percentage point of split
  exposure. Rank 37 determines the base rule and rank 131 the minimum-pledge rule.
  A rank cutoff in the test can miss important incentives.

**C19. Several ideas were archived after similar central results.** *New in R22: taken off the list, with the
evidence from R21's runs.*
- `rationale_bonus` (a rationale counting double, on `sqrt`) is behind `sqrt` by 0.2M to 1.5M at every
  budget. `rationale` tries the same on the base rule.
- `delegator_flat` is within 0.55M of `delegators_first`, and `pledge_contest` within 0.3M of
  `pledge_soft_cap` up to 5M ADA a year.
- `skip_by_share` (skip by share of power, not by rank) is within 0.25M of the base rule, and
  `pay_at_least` (at least 60 DReps) within 0.08M.
- `delegator_passthrough_sqrt` falls between two grid rules with the same share for delegators, split
  equally (`equally_d80`) and by voting power (`by_power_d80`), and is below zero at every budget.
- Two options were dropped where they decided nothing. Paying only the next 100 DReps is now tried
  on equal pay alone: split by power or pledge it moved no budget's best score by more than 0.35M,
  except −1.1M by power at 20M. Ideas run at L = 1 only: at L = 2 their effects were highly correlated
  (correlation 0.985, median difference 0.23M). A proposal may still set either.
- Three stress tests went too. `central_whale_stays` gave the newcomer the same share as
  `central_whale_split` (within 0.02), which now includes it. `central_whale_idle` fell between
  `central_whale` and `central_whale_split`. `low_whale_split` showed the same as C10, with larger
  shares (the base rule at 10M: 62% against 35%).
- Run again in the lesson review with the current evaluator (the archived rules on the
  study's 100 seeds, paired with the listed rules): three of the "within" figures no longer
  hold. `pledge_contest` is 0.68M ± 0.22M behind `pledge_soft_cap` at 5M (within 0.34M up to
  2M). `pay_at_least` is behind the base rule by 0.93M ± 0.41M, 1.09M ± 0.45M and 0.86M ±
  0.40M at 5M, 10M and 20M. `skip_by_share` is ahead of the base rule at every budget,
  clearly at 2M (0.28M ± 0.25M) and 20M (0.89M ± 0.50M). The others hold: `rationale_bonus`
  is behind `sqrt` by 0.35M to 1.17M at every budget, `delegator_flat` is within 0.57M of
  `delegators_first`, and `delegator_passthrough_sqrt` is below zero at every budget (at 5M
  below both grid rules). The best archived score is +0.78M (`skip_by_share` at 5M), which
  would rank about 139th, so the archive stands.


Similar central scores leave open distributional and weak-response differences.
The R21 configurations and results remain in git before `5dfa9e8`. A new hypothesis
or snapshot can justify restoring them.

**C20. Group exposure and operator income can differ sharply.** New in R23.
- On `by_pledge_skip30_d50_not70_5m` the largest extra group share is 37.1%.
  Counting only the award and yield on traced self-stake gives 12.2% for equal
  splits. Moving only self-stake can give an operator 36.8 extra points. Shedding
  outside delegation can give a similar result with one identity.
- On `middle_out_1m`, testing 75 identities raises group exposure from 26.7% to
  58.4%. The score uses the four original split counts. It is sensitive to the
  strategies assumed feasible.

**C21. Paid outreach changes which families lead.** Epoch 673.
- Among all 591 paid designs, the two top tens on the same ten seeds have no
  overlap. Removing the extra attraction bought with awards moves 70 designs
  above zero and 60 below it. Fifteen of the new top 20 have no rank exclusion
  for large DReps, compared with none before. Related rules and budgets share
  the same runs.
- `pledge_soft_cap_5m` moves from rank 246 to first, −0.01M to +3.34M, a
  paired gain of 3.34M ± 1.30M. `by_pledge_2m` scores +3.09M without outreach.
  Credited pledge can diverge from owner balances, so these results are provisional.
- Removing only paid promotion reduces the score of `by_power_skip30_2m` by
  2.72M ± 1.54M and `by_pledge_skip30_2m` by 1.97M ± 1.23M. For the 1M power
  leader, the estimated loss is 1.10M ± 1.49M. Its interval includes zero.
  Delegators can still favour active DReps in this test.
- Removing only direct retention reduces the 1M power score by 0.09M ± 0.69M.
  None of the five leaders has a resolved retention effect on ten matched seeds.
  The screen cannot rule out material effects.

**C22. Two pots beat one: DReps' money split between a pot for voting and reach and a pot for
pledge is worth more than all of it in either.** *New (2026-12-14); rests on the voting, reach
and pledge reactions together.*
- Evidence (`power_plus_pledge`: half by voting power, half by pledge, the 30 largest skipped;
  paired against each parent at the same budget, `central`, 100 seeds): against
  `by_power_skip30` +0.58M ± 0.31M at 1M, +1.15M ± 0.39M at 2M, +3.05M ± 0.38M at 5M,
  +4.22M ± 0.38M at 10M and +7.04M ± 0.39M at 20M; against `by_pledge_skip30` +0.87M ± 0.33M,
  +1.17M ± 0.33M, +2.59M ± 0.40M, +2.51M ± 0.37M and +1.96M ± 0.43M (peaking at 5M).
- With an equal pot in place of the power pot (`issue_38`: half split equally among the next
  100, half by pledge; existing settings, no new code): against `equally_skip30_next100`
  +0.57M ± 0.31M, +1.30M ± 0.33M, +2.91M ± 0.35M, +4.16M ± 0.42M and +6.69M ± 0.44M; against
  `by_pledge_skip30` +0.12M ± 0.30M (inconclusive at 1M), +0.88M ± 0.39M, +2.52M ± 0.33M,
  +2.79M ± 0.43M and +2.61M ± 0.44M.
- Comparing the two variants directly (`power_plus_pledge` minus `issue_38`, paired): the power
  pot leads at 1M by +0.75M ± 0.32M, while 2M (+0.29M ± 0.38M) and 5M (+0.06M ± 0.39M) are
  not clearly apart. Scored split exposure is 29.5% vs 27.3%, but at 75 identities (C20)
  `power_plus_pledge` stays at 29.5% while `issue_38` rises to 55.5%.
- What it gives up. With weak reactions neither budget of `power_plus_pledge` is clearly apart
  from `by_power_skip30_1m` (−0.07M ± 0.38M at 1M, −0.28M ± 0.46M at 2M), and 5M trails by
  3.05M ± 0.53M. The pledge half remains open to a wealthy holder: on today's snapshot an
  outsider with the largest account could take 51.7% as one honest DRep and 57.5% across 5
  identities (7.7% / 16.7% by power alone; 95.8% / 98.2% by pledge alone; 48.5% / 75.8% for
  `issue_38`). In `central_whale_split` the newcomer takes 33% to 42% (47% to 49% for
  `issue_38`) and the score rises, so the 1M, 2M and 5M designs carry the *capture raises
  score* mark (C10).
- Paid outreach (C21, 10 matched seeds across 659 designs): `power_plus_pledge_1m` is 1st with
  it (+4.38M ± 1.20M) and 19th without (+2.43M ± 1.26M); the two top tens still share none.
- Why: each reaction saturates on its own. The first ADA per vote buys the most voting and
  reach (C2), and DReps stop adding pledge once a pledge pot pays less than their return
  hurdle. Half a pot on each buys more than a whole pot on one, and the power or equal half
  cannot be won with pledge alone.

**C24. Letting only the pledge pot grow with pledge saves money where pledge is slow to come.**
*New (2026-12-23); rests on the pledge reaction.*
- Evidence (`pledge_pot_grows` minus `power_plus_pledge`, paired, same budget): in `low`
  +1.43M ± 0.42M at 5M and +4.32M ± 0.42M at 10M; in `central` nothing clear up to 5M
  (−0.22M ± 0.28M, −0.17M ± 0.33M, +0.19M ± 0.37M) and +2.21M ± 0.36M at 10M. In `high` it
  gives up 0.61M ± 0.51M at 2M and 1.71M ± 0.64M at 5M.
- What it gives up: scored split exposure rises from 29.5% to between 43% and 54%. On today's
  DReps the pledge pot would pay about 0.13M ADA a year at any budget, so nearly all that is paid
  is the voting power pot, and the largest DRep, itself skipped, could split into 20 to win
  about half of it.
- Why: a pledge pot nobody competes for stays unspent. In `central` DReps add enough pledge to
  fill nearly all of it at 1M and 2M, so little changes there.

**C25. Base pay for the largest DReps buys participation and costs decentralisation.** *New
(2026-12-23); rests on the voting and reach reactions.*
- Evidence (`base_pay_first` minus `power_plus_pledge`, paired, `central`, by budget):
  participation +0.84 ± 0.07 to +1.00 ± 0.06 points, and −0.96 ± 0.29 to −1.22 ± 0.32 DReps.
  Both are clear of zero and about the size of the smallest difference that counts (1 point,
  1 DRep). Score −0.74M ± 0.36M at 1M, −0.52M ± 0.34M at 2M and −0.52M ± 0.42M at 10M, not
  clear at 5M and 20M.
- Without paid outreach the difference is between +0.4M and +1.1M, on 10 seeds and inside its
  interval at every budget: not established.
- Why: the 30 largest hold most of the voting power and are paid nothing by the parent rule. Pay
  makes them vote more, and makes them more attractive to people who move.

**C26. Locking the largest DReps' pay avoids much of what paying them costs in decentralisation, but
only while the lock holds.** *New (2026-12-23); updated to rank at 25% leak (`lock_leaks`); rests
on the reach reaction and on an untested lock.*
- Evidence (`locked_pay` minus `top_m_equal`, the same equal pay for the 100 largest without the
  lock; paired, `central`, 100 seeds): +2.69M ± 0.29M at 1M, +3.63M ± 0.37M at 2M and
  +4.80M ± 0.40M at 5M while the lock holds. It is all decentralisation: +2.29 ± 0.24,
  +3.00 ± 0.31 and +3.93 ± 0.33 DReps, for 0.2 to 0.3 points of participation.
- If a quarter of the locked pay buys reach all the same (now the ranked score), about half of
  that is left (+1.25M ± 0.28M, +1.89M ± 0.34M, +2.14M ± 0.29M; `locked_pay_2m` scores
  +2.39M ± 0.36M, 46th). If all of it does, nothing is left at 1M and 2M (−0.04M ± 0.17M,
  −0.01M ± 0.18M).
- Against a leading rule that pays the 30 largest nothing (`locked_three_pots` minus
  `power_plus_pledge`): level while the lock holds at 1M and 2M (+0.19M ± 0.38M,
  +0.12M ± 0.34M) and ahead at 5M (+1.03M ± 0.40M). With a quarter leaking (the ranked score) it
  is behind by 1.78M, 2.52M and 3.06M (`locked_three_pots_2m` +1.74M, 74th; `locked_three_pots_5m`
  +0.39M, 190th), and with a failed lock by 3.43M, 4.52M and 5.21M.
- It gets there another way: at 2M +2.26 ± 0.10 points of participation and −2.13 ± 0.28 DReps
  against `power_plus_pledge`.
- Against base pay for everyone without a lock (`base_pay_first_2m`), `locked_three_pots_2m` is ahead
  by 0.64M ± 0.31M while the lock holds, but behind by 2.00M ± 0.33M at the ranked 25% leak.
- From a proposer fee less rests on the lock: after the fee fixes and 50K deterrence cost,
  `locked_pay_fee_fee_10k` scores +1.02M ± 0.36M at the ranked 25% leak (+1.36M holds, +0.11M
  fails). Against `issue_67_fee_10k` (+1.14M ± 0.40M), which pays the 30 largest a fixed 50 ADA a
  vote with no lock, that is +0.22M ± 0.32M (holds), −0.12M ± 0.33M (25% leak) and
  −1.02M ± 0.34M (fails).
- Not priced: a DRep above the line can split into several below it to be paid in ADA it can spend.
- Why: `reach` turns pay into delegation, and the largest DReps already hold most of it. Pay they
  cannot spend still makes them vote. A lock cannot stop them from spending other ADA instead.
