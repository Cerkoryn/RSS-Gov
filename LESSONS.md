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
- **Keep it current.** Rewrite a lesson when the evidence changes; delete one that no
  longer holds and say so in the next one that replaces it. Lessons are numbered C1, C2,
  … and a number is not reused. `LESSONS-HISTORY.md` is not changed.

## The runs

Every design is a rule at every budget (1M, 2M, 5M, 10M and 20M ADA a year, over a year) or,
for rules paid by a proposer fee, at 1,000, 5,000 and 10,000 ADA per action: 857 designs, all
on the same seeds, with data to epoch 666. Unless stated, a number is net benefit in ADA a year
with the `central` reactions over the year, and `±` is a paired 95% interval. "DReps" is the
number of DReps holding two thirds of the voting power: more is more decentralised. "The base
rule" is `by_pledge_skip30_d80_not70`: it led R14 to R18, and most ideas change one setting in
it.

- **R15** (2026-12-08): 626 designs, the first with every rule at every budget.
- **R17** (2026-12-09): fee designs, each 10,000 ADA of fee halving the actions made (assumed),
  and treasury ADA counted as 1.2 ADA of cost. (R16, the same day, was replaced by it.)
- **R18** (2026-12-09): the pledge leverage L as a setting, 1 and 2; skin in the game as a share
  of the ADA delegated to DReps.
- **R19** (2026-12-10): yield felt in full only up to 3 points, and designs ranked by score
  alone (the floor only marks).
- **R20** (2026-12-10): the 857 designs of R19 after an outside review. Four changes:
  - Corrected rules: a DRep's gain from voting is worked out as if it alone changed its vote;
    money held back by a limit per DRep stays unspent; the year has 73 epochs; what splitting
    takes is a share of what is paid, not of the budget.
  - The Sybil test tries outsiders with 1M, 3M, 10M and 30M ADA and counts the one that gains
    most by splitting. Before, it tried 1M only. This changed the ranking most (C16).
  - Two new stress tests, 40 runs each, on what delegators are assumed to do (C15).
  - Designs no further behind the first than luck explains are marked as tied with it (C11).

Every number below is from R20 unless marked. A few are also given **without the splitting
loss**: what the score would be if nothing were lost to splitting. They show what a rule buys
from honest people.

## What money buys

**C1. With weak reactions, nothing paid from a budget is clearly worth its cost.** *Holds.*
History: L11, L12, L48.
- Evidence (`low`): no design is above zero by more than its interval. Nearest are the fee
  designs that pay DReps only (+0.15M), `by_power_skip30_next100_1m` (+0.12M ± 0.24M) and
  `middle_out_1m` (+0.11M ± 0.27M). All of them pay DReps only.
- With `central`, 118 of 857 designs are above zero, 79 by more than their interval (R19: 213
  and 150). Of the 118, 94 have a budget of 1M or 2M and 10 a fee.
- Why: gains scale with the assumed reactions, cost does not.

**C2. Paying DReps buys votes quickly, and stops buying at about 1M to 2M ADA a year.**
*Holds; rests on the voting reaction.* History: L15, L47, L50.
- Evidence (the best grid design that pays DReps only, by budget): +2.16M at 1M
  (`by_power_skip30_next100_1m`), +1.97M at 2M (`by_pledge_skip30_2m`), +0.22M at 5M, −4.38M at
  10M, −14.65M at 20M. `by_power_skip30` at 1M beats 2M by +0.59M ± 0.34M.
- Its gains rest on DReps voting more and on reach: with `voting_only` it adds +0.71 points of
  participation of its +0.81, and with `reinvest_only` 1.4 of its 2.5 DReps.
- Why: a DRep's reaction grows with the log of pay per vote against the effort of voting, and
  its vote rate cannot pass 1.

**C3. Paying delegators buys the most decentralisation and participation, but from 5M ADA a year
it costs about as much as it buys, or more.** *Changed in R20 (before, it paid best at 5M to
10M); rests on C15 and C16.* History: L4, L5, L45, L46, L50.
- What it buys is as before: the base rule adds +3.5 / +7.0 / +12.2 DReps and +2.6 / +4.1 / +5.9
  points of participation at 5M / 10M / 20M. With `yield_only` at 10M, +1.8 DReps and +3.2
  points.
- Score: −2.62M / −6.22M / −18.15M. Without the splitting loss: +1.69M / +2.41M / −0.91M, as in
  R19.
- The best designs that pay delegators, by budget: +1.54M at 2M (`by_power_skip30_d50_not70_2m`,
  19th), +0.96M ± 0.42M at 5M (`by_pledge_skip30_next100_d50_5m`, 39th), −1.11M at 10M
  (`delegator_even_yield_10m`).
- Half to delegators is the better split: on the base rule it beats 80% by +2.92M ± 0.35M at 5M
  and +2.96M ± 0.44M at 10M.
- It is slow: after the first six months the base rule is at −11.3M at 10M, and half to
  delegators at −3.3M at 5M. An interim review would see a loss.
- Why: delegators move a few at a time, and the moves add up over the programme. A larger
  budget raises yields already past 3 points, where each further point pulls less.

## Where the money goes

**C4. Keeping delegator pay away from the largest DReps buys much more, but a rich holder can get
round it by splitting.** *Changed in R20 (before, it clearly paid).* History: L21, L33, L39,
L40, L41.
- Evidence (the base rule at 10M, without the splitting loss): not through the 70 largest beats
  through every paid DRep by +3.90M ± 0.48M; skipping the 30 largest beats 10 by +2.49M ± 0.45M
  and none by +8.59M ± 0.55M (these two are the same in the score).
- In the score, not through the 70 largest is 4.73M ± 0.48M behind: 72% of the pay is open to
  splitting, against none.
- Split by voting power, where splitting gains much the same either way, the score still favours
  it: skipping 30, by +2.25M at 5M (median).
- Why: delegators move toward the DReps they are paid through. Paid through the largest, they
  concentrate power; paid only below them, they spread it. But someone with 30M ADA in one DRep
  is among the 70, and in ten DReps is not.

**C5. Paying DReps only, splitting the money by pledge beats splitting it by voting power from 2M
ADA a year, and beats equal pay everywhere.** *Holds for DReps only; changed in R20 where
delegators are paid.* History: L3, L8, L9, L10, L13, L14, L17.
- Evidence (DReps only, skipping 30): by pledge is ahead by +0.41M ± 0.34M at 2M, +1.62M ± 0.37M
  at 5M and +4.59M ± 0.41M at 10M; at 1M there is no clear difference (−0.30M ± 0.32M). Skipping
  10, it is ahead at every budget, by +0.68M ± 0.33M at 1M.
- With half to delegators, not through the 70 largest, and skipping 30, voting power is ahead at
  1M (+0.94M ± 0.29M) and 2M (+0.68M ± 0.35M) and level from 5M. The base rule at 10M is 1.69M ±
  0.47M behind the same rule split by voting power, and 6.28M ± 0.56M ahead of it split equally.
- Splitting gains, exact: by pledge, at most 1% where DReps only or the delegators of every paid
  DRep are paid, and 42% to 72% where the delegators of the largest are not; by voting power,
  typically 26% skipping 10 and 51% skipping 30; equally, 26% to 98%.
- Skin in the game still rises little: from 0.60% of the ADA delegated by +0.34 points at 10M
  and +0.43 at 20M (the base rule).
- Why: counting power only up to pledge pays nothing for splitting and nothing through power
  with no ADA of its own behind it; most large DReps have almost no traced pledge. What
  splitting can take grows with the budget, so a small one can afford it.

**C6. Flat pay invites fake DReps, proportional pay feeds concentration, and caps and limits by
rank invite the large to split.** *Holds (exact).* History: L1, L2, L7.
- Evidence (share of the pay gained by splitting): `equal` 97%, `sqrt` 46%, `proportional` 0%,
  `capped` 30%, `middle_out` 24%, `by_power_skip30` 51%, the base rule 72%. `proportional` is
  below zero at every budget (best −2.28M at 1M).
- Why: under flat pay every extra identity earns a full share; under proportional pay awards
  buy reach (`reinvest_response`) and the largest DReps grow. A limit by rank pays whoever gets
  below it, and splitting is the way to get there.

## Ideas and settings

**C7. No extra setting tried makes the base rule clearly worth its cost from 5M ADA a year; the
ones that raise its score do so by closing the gain from splitting.** *Changed in R20 (before,
every setting cost or made no difference).* History: L27, L32, L37, L38, L42, L44.
- Evidence (each idea against the base rule at 10M, paired) that raises the score: a minimum
  pledge +5.01M ± 0.47M, one delegator yield for all +5.10M ± 0.55M, at least 10 delegators
  +4.25M ± 0.52M, a cap on any DRep's delegator yield +3.50M ± 0.46M. All four stay below zero
  at 10M (−1.11M at best); at 5M a minimum pledge is at +0.17M ± 0.37M.
- Without the splitting loss only the even yield helps (+1.87M ± 0.55M; R19, −2.67M); a minimum
  pledge costs 3.18M ± 0.47M and at least 10 delegators 4.12M ± 0.52M.
- It costs either way: no minimum vote rate −2.77M ± 0.46M; delegator pots by the square root of
  power −1.81M ± 0.45M; the skipped DReps paid at a quarter −4.76M ± 0.58M; at most 5M ADA
  counted per DRep −1.63M ± 0.38M; pledge counting only after three months −1.88M ± 0.42M.
- No clear difference: a rationale bonus (−0.13M ± 0.39M), skipping by share of power (−0.17M ±
  0.38M) and paying at least 60 DReps (+0.01M ± 0.09M).
- A pot that grows with pledge spends little (0.36M a year whatever the budget) and buys as
  little: −0.27M ± 0.24M.
- Why: a minimum leaves fewer than 70 DReps to pay (22 with a minimum pledge), so delegators
  are paid through large ones again, and a rich holder is paid in full as one DRep: it takes 43%
  without splitting, against 18%. The settings stop the splitting, not the taking.
- The ideas were tried on this rule because it led. Nothing tells how they do on the small
  DReps-only designs that lead now.

**C8. The published proposals buy little; the best of them pay DReps from a small budget.**
*Holds.* History: L11, L13, L47.
- Evidence (each at its best budget): `middle_out_1m` +1.49M (22nd), `top_m_equal_1m` +0.31M,
  `capped_1m` +0.25M, `exclude_k_pay_n` +0.25M (10 ADA a vote spends about 0.14M a year at any
  budget), `top_100_gated_1m` +0.07M. Below zero at every budget: `threshold_k`,
  `threshold_k_proportional`, `equal_plus_power`, `top_m_proportional`, `top_haircut`,
  `delegators_first`, `delegator_count_sqrt`, `pledge_soft_cap` (best −0.91M) and
  `pledge_contest` (best −1.08M), the last two at L = 1 and at L = 2.
- `pledge_hard_cap` (a hard fork) is −22.4M ± 0.5M at 1M: limiting voting power to 1,000 times
  traced pledge takes 17 points off participation, and pledge hardly grows. At a smaller L it
  takes away more: all but 17% of today's voting power at 1,000, all but 1% at 1 or 2.
- Why: they pay DReps only, so they stop buying at 1M to 2M (C2), or pay delegators through the
  largest DReps (C4).

**C9. A proposer fee of up to 10,000 ADA brings in too little to pay delegators; paying DReps
only, it buys more per ADA than a budget.** *Holds; rests on the assumed fall in proposals.*
History: L11.
- At about 85 actions a year, less those put off, fees of 1K / 5K / 10K ADA bring in 0.08M /
  0.30M / 0.42M a year, all below the smallest budget.
- Evidence (DReps only, `proposer_fee`: `by_pledge_skip30` paid by a fee): +0.24M / +1.10M /
  +1.71M ± 0.34M. 10K beats 5K by +0.61M ± 0.28M and 5K beats 1K by +0.86M ± 0.31M. The same
  rule on a 1M budget scores 0.14M ± 0.34M more, no clear difference, for 2.4 times the money.
- Evidence (DReps and delegators, `proposer_fee_delegators`): +0.16M / +0.07M / −0.09M, 1.79M ±
  0.31M behind the DReps-only rule at 10K.
- At L = 2 the DReps-only rule at 10K scores the same (+0.01M ± 0.21M).
- Every fee design needs a hard fork.
- Why: fewer actions bring in less money, but each vote earns what it did, so DReps vote as
  much while the cost falls (`METHODS.md`, *Fewer proposals*). Delegator pay needs millions a
  year to move delegation (C3). What the proposals put off were worth is not counted.

## Limits of the ranking

**C10. A wealthy newcomer takes most of any pay tied to pledge, and more as the budget shrinks.**
*Holds (stress tests, not in the score); rests on cheap identities, as a DRep deposit is
refundable.* History: L23, L25, L26, L30, L31, L34, L36, L43.
- Evidence (`central_whale_split`, 100M ADA, share of the pay): the base rule 26% / 35% / 50% at
  20M / 10M / 5M, and 52% / 62% / 67% with `low_whale_split`; its DReps hold 20% / 15% / 9% of
  all voting power. `by_pledge_skip30_2m` 68%, `by_pledge_skip10_2m` 63%, `pledge_contest_2m`
  66%, `proposer_fee_fee_10k` 45%. DReps-only rules by voting power or equal
  (`by_power_skip30_1m`, `middle_out_1m`) 0%.
- Often it need not split. On today's DReps, someone pledging 30M ADA in one DRep takes 89% of
  the pay of `by_pledge_skip30_2m`. That is not counted against a design: the pledge is its own
  ADA, at risk like any DRep's, and counts as skin in the game. So a design can score higher
  with such a newcomer than without (`by_pledge_skip10_2m`, +3.3M against +1.3M on the same 10
  runs).
- Why: pledge pays for ADA one already holds, all DReps together have little of it traced, and
  nothing stops one holder from running many DReps. The score counts only what is gained by
  splitting (`split_gain`).

**C11. Small leads at the top are luck: the first designs differ by less than the runs can tell
apart.** *Holds; who they are changed in R20.* History: L49.
- Evidence: 14 designs are tied for first, from `by_power_skip30_next100_1m` (+2.16M ± 0.37M) to
  `proposer_fee_fee_10k` (+1.71M ± 0.34M). All pay DReps only, from 1M, 2M or a 10,000 ADA fee,
  and split the money by voting power skipping 30 or by pledge skipping 10 or 30.
- When the values are shaken, first place goes to `by_power_skip30_next100_1m` in 41% of draws,
  `by_pledge_skip10_next100_2m` in 27%, `by_pledge_skip30_2m` in 12%, `delegator_even_yield` at
  10M in 11% and `proposer_fee_L2_fee_10k` in 5%.
- The leader of R19, `rationale_10m`, was 29th of the 316 designs run again on fresh seeds with
  the corrected rules, before the Sybil test changed. In R12 too, leads of a few hundred
  thousand ADA did not survive fresh seeds, while leads of millions did (L49).
- Why: 857 designs ranked on the same seeds put at the top those the seeds favour. A design
  picked from this list should be run again on fresh seeds first.

**C12. How much more a treasury ADA counts than a fee ADA decides between a small budget and a
fee.** *Holds; rests on `treasury_weight`, a judgement, not a measurement.* New in R16.
- Evidence (who is first): up to a weight of 1.4 `by_power_skip30_next100_1m`; from 1.5 the best
  fee design, `proposer_fee_L2_fee_10k` (+1.72M at any weight), which is 27th at 1 and 13th at
  1.2. The order among the budgets no longer turns on it: 1M and 2M lead at any weight from 1.
- The floor and the stress tests do not use the weight: the 59 designs inside the floor are the
  same at any weight.
- Why: the weight raises the cost of designs paid from the treasury, the more the larger the
  budget, and leaves fee designs as they are.

**C13. Counting voting power up to twice the pledge instead of once changes little up to 5M ADA
a year and costs a little on larger budgets.** *Holds; rests on the pledge reaction.* New in
R18.
- Evidence (each rule at L = 2 against itself at L = 1, paired; 225 pairs paid from a budget):
  worse in 71, better in 10, no clear difference in 144. About 6 would look better by luck
  alone. Median by budget: +0.02M at 1M, −0.01M at 2M, −0.15M at 5M, −0.37M at 10M, −0.39M at
  20M.
- The base rule: no clear difference from 1M to 10M (−0.14M ± 0.43M at 10M), +0.48M ± 0.43M at
  20M.
- A much larger L costs more, with shrinking steps (R18, so with the old reaction to yield; the
  base rule at 10M against L = 1, run beside the study on the same seeds): −1.91M at L = 5,
  −2.52M at 20, −2.99M at 100, −3.76M at 1,000.
- Why: the larger L is, the less pledge a DRep must add to be paid for the same voting power,
  so it adds less.

**C14. The larger the budget, the more rides on how strongly people react.** *Changed in R20:
the designs with the highest scores are no longer the ones that lose most.* New in R19.
- Evidence: 59 designs lose less than half their cost with `low`: 35 at 1M, 15 at 2M, 6 paid by a
  fee, and `exclude_k_pay_n` at 5M and more, which spends 0.14M a year at any budget. Of the
  first 25 designs, 4 lose more, all `by_pledge_skip30` rules at 2M, and by little
  (`by_pledge_skip30_2m`: 53%). In R19 it was 22.
- With `high` large budgets lead: `delegator_even_yield_20m` is first at +22.5M, and the base
  rule at 10M is at +16.3M, against +6.5M for `by_power_skip30_1m` and +14.7M for
  `by_pledge_skip30_2m`.
- Why: a large budget costs millions a year whether or not people react; a small one risks
  little. Which is better depends on how strongly people react, which only a real programme can
  measure.

**C15. What paying delegators is worth at 5M ADA a year and more rests on two guesses about
delegators; small budgets for DReps only do not.** *New in R20 (stress tests, not in the score).*
- The guesses: always-abstain holders move sooner when DReps' delegators are paid
  (`central_abstainers_stay`: they do not), and delegators favour large DReps as little as over
  all 80 epochs (`central_size_pull`: as much as over the first 40).
- Evidence (median change from `central` on the same 40 seeds, designs that pay delegators):
  abstainers that stay cost 0.3M / 0.7M / 1.3M / 2.3M / 3.7M at 1M / 2M / 5M / 10M / 20M, and
  the stronger pull of size 0.2M / 0.4M / 0.6M / 1.1M / 1.8M. For designs that pay DReps only
  the first changes nothing and the second adds about 0.6M.
- 76 designs stay above zero in both. Of those that pay delegators (34), all have a budget of 1M
  or 2M. The best at 5M, `by_pledge_skip30_next100_d50_5m`, goes from +0.7M to +0.3M and −0.5M.
- The leaders hold: `by_power_skip30_1m` +2.2M and +1.7M, `by_pledge_skip30_2m` +2.1M and +1.6M,
  `by_pledge_skip10_2m` +1.9M and +2.9M.
- Why: always-abstain accounts hold more ADA than all DReps together, so much of what delegator
  pay buys is some of them leaving sooner.

**C16. How rich an outsider the Sybil test tries decides who leads.** *New in R20 (exact, but the
sizes are a judgement).*
- Evidence (the largest outsider tried, the rest unchanged): up to 20M ADA,
  `by_pledge_skip30_d50_not70_5m` is first at +2.99M and the first ten all pay delegators; at
  30M it is at +0.30M (77th) and the first twelve all pay DReps only. At 50M,
  `by_pledge_skip30_2m` would fall too, from +1.97M to −0.26M, and `proposer_fee_fee_10k` from
  +1.71M to +1.31M.
- Little changes at any size for `by_power_skip30_1m` (+2.15M, first or second from 30M up),
  `by_pledge_skip10_2m` (+1.76M) and `middle_out_1m` (+1.49M; +1.41M at 100M).
- At epoch 666, 187 accounts that delegate hold 20M ADA or more, 151 hold 30M, 40 hold 50M, and
  none holds 100M.
- Why: limits by rank are cliffs. One DRep with 22M ADA is among the largest whose delegators
  are not paid, and one with more than 41M is among the 30 skipped. An outsider just below a
  cliff is paid in full as one DRep, so splitting gains it nothing; just above, splitting gains
  it nearly everything. What it takes in the end is much the same (C10).
