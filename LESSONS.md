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
for rules paid by a proposer fee, at 1,000, 5,000 and 10,000 ADA per action: 521 designs, all
on the same seeds, with data to epoch 673. Unless stated, a number is net benefit in ADA a year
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

Every number below is from R22 unless marked. A few are also given **without the splitting
loss**: what the score would be if nothing were lost to splitting. They show what a rule buys
from honest people.

## What money buys

**C1. With weak reactions, little that is paid is worth its cost, and only small budgets for DReps
alone come out clearly ahead.** *Changed in R22: until R21 nothing did.* History: L11, L12, L48.
- Evidence (`low`): above zero by more than its interval are `middle_out_1m` (+0.81M ± 0.46M),
  `by_power_skip30_1m` (+0.58M ± 0.49M) and `pot_grows_with_pledge` (+0.33M ± 0.26M at any
  budget, of which it spends 0.2M). Next is `proposer_fee_fee_10k` (+0.46M ± 0.64M).
- With `central`, 143 of 521 designs are above zero, 103 by more than their interval: 49 at 1M,
  34 at 2M, 11 at 5M, 4 at 10M and 5 paid by a fee.
- Why: gains scale with the assumed reactions, cost does not.

**C2. Paying DReps buys votes quickly, and stops buying at about 1M to 2M ADA a year.**
*Holds; rests on the voting reaction.* History: L15, L47, L50.
- Evidence (the best grid design that pays DReps only, by budget): +2.83M at 1M
  (`by_power_skip30_1m`), +2.60M at 2M (`by_pledge_skip30_2m`), −0.37M at 5M, −6.15M at 10M,
  −19.10M at 20M. Between 1M and 2M there is no clear difference (`by_power_skip30`: +0.33M ±
  0.35M for 1M).
- The gains of `by_power_skip30_1m` rest on DReps voting more and on reach: with `voting_only` it
  adds 1.0 of its 1.1 points of participation and 2.1 of its 2.9 DReps, with `reinvest_only` 1.4
  DReps.
- Why: a DRep's reaction grows with the log of pay per vote against the effort of voting, and
  its vote rate cannot pass 1.

**C3. Paying delegators buys the most decentralisation and participation, and scores best at about
5M ADA a year; whether that is worth its cost rests on C15.** *Holds.* History: L4, L5, L45, L46,
L50.
- What it buys: the base rule adds +4.5 / +8.3 / +13.4 DReps and +2.0 / +3.2 / +5.0 points of
  participation at 5M / 10M / 20M. With `yield_only` at 10M, +3.3 DReps and +1.6 points.
- Score: +1.58M / +1.15M / −4.40M. Without the splitting loss: +2.63M / +3.26M / −0.17M.
- The best designs that pay delegators, by budget: +2.24M at 1M (`by_power_skip30_d50_not70_1m`),
  +2.24M at 2M (`by_pledge_skip30_d50_not70_2m`), +2.54M ± 0.45M at 5M
  (`by_pledge_skip30_d50_not70_5m`, fifth of all), +1.15M at 10M (the base rule). At 20M only
  `pot_grows_with_pledge`, which hardly spends, is above zero.
- Half to delegators beats 80% on the base rule by +1.40M ± 0.33M at 2M and +0.97M ± 0.43M at 5M;
  at 10M there is no clear difference (−0.38M ± 0.44M).
- It is slow: after the first six months the base rule is at −4.4M at 10M, and half to
  delegators at −1.3M at 5M. An interim review would see a loss.
- Why: delegators move a few at a time, and the moves add up over the programme. A larger
  budget raises yields already past 3 points, where each further point pulls less.

## Where the money goes

**C4. Keeping delegator pay away from the largest DReps buys much more than it loses to
splitting.** *Holds.* History: L21, L33, L39, L40, L41.
- Evidence (the base rule at 10M): not through the 70 largest beats through every paid DRep by
  +3.39M ± 0.46M; skipping the 30 largest beats 10 by +4.32M ± 0.40M and none by +9.11M ± 0.44M.
- Splitting takes 18% of the pay where the delegators of the 70 largest are not paid, against 24%
  where all are. Without that loss the first gap would be +2.63M ± 0.46M.
- Split by voting power, it pays where the largest are skipped (by +1.52M at 5M skipping 30,
  median) and costs where they are not (−1.55M at 5M).
- Why: delegators move toward the DReps they are paid through. Paid through the largest, they
  concentrate power; paid only below them, they spread it.

**C5. Splitting the money by pledge beats splitting it by voting power from 5M ADA a year, because
splitting gains less, and beats equal pay everywhere.** *Holds; narrower again in R22.* History: L3,
L8, L9, L10, L13, L14, L17.
- Evidence (DReps only, skipping 30): by pledge is ahead by +0.77M ± 0.43M at 5M and +2.33M ±
  0.41M at 10M; at 1M and 2M there is no clear difference. Skipping 10, it is ahead at every
  budget, by +1.21M ± 0.31M at 1M.
- With half to delegators, not through the 70 largest, and skipping 30, it is behind at 1M (−0.43M
  ± 0.35M), level at 2M, and ahead by +1.87M ± 0.44M at 5M. The base rule at 10M is 6.12M ± 0.40M
  ahead of the same rule split by voting power, and 8.57M ± 0.53M ahead of it split equally.
- The lead over voting power is mostly what splitting could take, not what the rule buys. Without
  the splitting loss the base rule at 10M leads by only +1.49M ± 0.40M, half to delegators at 5M
  not clearly (+0.36M ± 0.44M), and DReps only at 5M it is 1.05M ± 0.43M behind.
- Splitting gains, exact: by pledge, typically 20% skipping 10 and 24% skipping 30, and nothing
  without a limit by rank; by voting power, 29% and 54%; equally, 46% to 97%.
- By pledge it is one DRep that gains: the seventh largest, with 224M ADA of power and 0.5M of
  traced pledge, is skipped whole and paid in parts. R21 put this near zero, because that DRep
  was then a few votes short of the minimum (C16).
- Skin in the game still rises little: from 0.79% of the ADA delegated by +0.39 points at 10M
  and +0.45 at 20M (the base rule).
- Why: counting power only up to pledge pays nothing for splitting and nothing through power
  with no ADA of its own behind it. What splitting can take grows with the budget, so a small
  one can afford it.

**C6. Flat pay invites fake DReps, proportional pay feeds concentration, and caps and limits by
rank invite the large to split.** *Holds (exact).* History: L1, L2, L7.
- Evidence (share of the pay gained by splitting): `equal` 97%, `sqrt` 59%, `proportional` 0%,
  `capped` 29%, `middle_out` 27%, `by_power_skip30` 54%, `by_pledge_skip30` 24%, the base rule
  18%. `proportional` is below zero at every budget (best −1.98M at 1M).
- Why: under flat pay every extra identity earns a full share; under proportional pay awards
  buy reach (`reinvest_response`) and the largest DReps grow. A limit by rank pays whoever gets
  below it, and splitting is the way to get there.

## Ideas and settings

**C7. Of the extra settings tried on the base rule, only a minimum pledge at small budgets makes it
better; most cost a lot.** *Changed in R22: until then a minimum pledge was no help.* History: L27,
L32, L37, L38, L42, L44.
- What helps: a minimum pledge to be paid, by +0.51M ± 0.28M at 1M, +0.63M ± 0.33M at 2M and
  +0.49M ± 0.45M at 5M (`min_pledge_5m` is 14th). It leaves 21 DReps to pay and splitting gains
  4% instead of 18%. Without the splitting loss it is 2.19M ± 0.47M behind at 10M, so it buys
  less and is harder to game.
- What costs (each idea against the base rule at 10M, paired): a cap on any DRep's delegator
  yield −6.40M ± 0.39M, the skipped DReps paid at a quarter −5.39M ± 0.50M, at least 10 delegators
  −4.66M ± 0.42M, delegator pots by the square root of power −3.47M ± 0.39M, one delegator yield
  for all −3.34M ± 0.42M, no minimum vote rate −2.00M ± 0.51M, pledge counting only after three
  months −1.48M ± 0.40M, at most 5M ADA counted per DRep −1.06M ± 0.41M.
- No clear difference at any budget: `rationale`, where a vote with a rationale counts double (−0.20M ± 0.45M).
- A pot that grows with pledge spends little (0.23M a year whatever the budget) and buys as
  little: +0.25M ± 0.26M.
- Why: a cap on yield or size gives each fake DRep a share of its own, and paying through the
  largest concentrates power (C4).
- The ideas were tried on this rule because it led until R18. Nothing tells how they do on the
  small DReps-only designs.

**C8. The published proposals buy little; the best of them pay DReps from a small budget.**
*Holds.* History: L11, L13, L47.
- Evidence (each at its best budget): `middle_out_1m` +2.14M (11th), `top_100_gated_1m` +0.89M,
  `top_m_equal_1m` +0.76M, `capped_1m` +0.49M, `exclude_k_pay_n` +0.23M ± 0.27M (10 ADA a vote
  spends about 0.1M a year at any budget). Below zero at every budget: `threshold_k`,
  `threshold_k_proportional`, `equal_plus_power`, `top_m_proportional`, `top_haircut`,
  `delegators_first`, `delegator_count_sqrt` and `pledge_soft_cap` (best −0.50M).
- `pledge_hard_cap` (a hard fork) is −21.7M ± 0.5M at 1M: limiting voting power to 1,000 times
  traced pledge leaves 17% of today's voting power and takes 15 of the 23 points of
  participation, and pledge hardly grows.
- Why: they pay DReps only, so they stop buying at 1M to 2M (C2), or pay delegators through the
  largest DReps (C4).

**C9. A proposer fee of up to 10,000 ADA brings in too little to pay delegators; paying DReps
only, it buys more per ADA than a budget.** *Holds; rests on the assumed fall in proposals.*
History: L11.
- Fees of 1K / 5K / 10K ADA an action bring in 0.08M / 0.31M / 0.43M a year, less the proposals
  they put off: all below the smallest budget.
- Evidence (DReps only, `proposer_fee`: `by_pledge_skip30` paid by a fee): +0.74M / +1.70M /
  +2.59M ± 0.34M. 10K beats 5K by +0.89M ± 0.36M and 5K beats 1K by +0.96M ± 0.33M. The same
  rule on a 1M budget scores the same (+0.01M ± 0.43M), for 2.3 times the money.
- Evidence (DReps and delegators, `proposer_fee_delegators`): +0.13M / +0.53M / +0.72M, 1.87M ±
  0.35M behind the DReps-only rule at 10K.
- Every fee design needs a hard fork.
- Why: fewer actions bring in less money, but each vote earns what it did, so DReps vote as
  much while the cost falls (`METHODS.md`, *Fewer proposals*). Delegator pay needs millions a
  year to move delegation (C3). What the proposals put off were worth is not counted.

## Limits of the ranking

**C10. A wealthy newcomer takes most of any pay tied to pledge, and more as the budget shrinks.**
*Holds (stress tests, not in the score); rests on cheap identities, as a DRep deposit is
refundable.* History: L23, L25, L26, L30, L31, L34, L36, L43.
- Evidence (`central_whale_split`, 100M ADA, share of the pay): the base rule 29% / 40% / 50% at
  20M / 10M / 5M; its DReps hold 22% / 16% / 10% of all voting power. `by_pledge_skip30_2m` 71%,
  `by_pledge_skip10_2m` 67%, `proposer_fee_fee_10k` 52%. DReps-only rules by voting power
  (`by_power_skip30_1m`, `middle_out_1m`) 0%.
- It need not split. On today's DReps, someone with the ADA of the largest account (88.9M) takes
  96% of the pay of `by_pledge_skip30_2m` with one DRep, and 98% with five. Only the 2% counts
  against the design: the pledge is its own ADA, at risk like any DRep's, and counts as skin in
  the game. So a design can score higher with such a newcomer than without
  (`by_pledge_skip10_2m`, +3.8M against +1.6M on the same 10 runs). Anyone choosing a rule should
  look at this share beside the score.
- Without a newcomer pay by pledge is concentrated too: the 10 best-paid DReps get 91% of it
  under `by_pledge_skip30_2m` on today's DReps (73% over the year with `central`), against 56%
  under `by_power_skip30_1m` and 15% under `middle_out_1m`.
- Why: pledge pays for ADA one already holds, all DReps together have little of it traced, and
  nothing stops one holder from running many DReps. The score counts only what is gained by
  splitting (`split_gain`).

**C11. Small leads at the top are luck: the first designs differ by less than the runs can tell
apart.** *Holds; who they are changes with each round.* History: L49.
- Evidence: 6 designs are tied for first: `by_power_skip30_1m` (+2.83M ± 0.34M),
  `by_pledge_skip30_2m`, `by_pledge_skip30_1m`, `proposer_fee_fee_10k`,
  `by_pledge_skip30_d50_not70_5m` and `by_power_skip30_2m` (+2.50M ± 0.43M). Five pay DReps only.
- On 100 fresh seeds (1000 to 1099) the six score +2.3M to +3.2M. `by_power_skip30_1m` is first
  there too, and ahead of the next by +0.53M ± 0.38M, so it may be a little better than the rest.
- When the values are shaken, first place goes to `by_power_skip30_1m` in 25% of draws,
  `by_pledge_skip30_d50_not70_5m` and `proposer_fee_fee_10k` in 19% each, and the base rule at
  10M in 14%.
- Why: 521 designs ranked on the same seeds put at the top those the seeds favour. A design
  picked from this list should be run again on fresh seeds first.

**C12. How much more a treasury ADA counts than a fee ADA decides between a large budget, a small
one and a fee.** *Holds; rests on `treasury_weight`, a judgement, not a measurement.* New in R16.
- Evidence (who is first): up to a weight of 1.1 `by_pledge_skip30_d50_not70_5m`; at 1.2 and 1.3
  `by_power_skip30_1m`; from 1.4 the best fee design, `proposer_fee_fee_10k` (+2.59M at any
  weight), which is fourth at 1.2. At a weight of 1, 10M designs take second and third place.
- The floor does not use the weight: the 118 designs inside it are the same at any weight. The
  stress tests do.
- Why: the weight raises the cost of designs paid from the treasury, the more the larger the
  budget, and leaves fee designs as they are.

**C13. Counting voting power up to twice the pledge instead of once changes little up to 2M ADA
a year and costs more the larger the budget.** *Holds; rests on the pledge reaction.* New in
R18.
- Evidence (each grid rule at L = 2 against itself at L = 1, paired; 75 pairs): worse in 47,
  better in none, no clear difference in 28. Median by budget: −0.15M at 1M, −0.14M at 2M, −0.39M
  at 5M, −0.61M at 10M, −1.05M at 20M.
- The base rule: −0.31M ± 0.32M at 5M, −0.98M ± 0.38M at 10M, −0.75M ± 0.45M at 20M.
- A much larger L costs more, with shrinking steps (R18, so with the old reaction to yield; the
  base rule at 10M against L = 1, run beside the study on the same seeds): −1.91M at L = 5,
  −2.52M at 20, −2.99M at 100, −3.76M at 1,000.
- Why: the larger L is, the less pledge a DRep must add to be paid for the same voting power,
  so it adds less. And one with ADA to spare needs less of it in each fake DRep.

**C14. The larger the budget, the more rides on how strongly people react.** *Holds.* New in R19.
- Evidence: 118 designs lose less than half their cost with `low`: 71 at 1M, 35 at 2M, 5 paid by a
  fee, `middle_out_5m`, and 6 with a larger budget that they hardly spend (`exclude_k_pay_n`,
  `pot_grows_with_pledge`). Of the first 25 designs 6 lose more, among them
  `by_pledge_skip30_d50_not70_5m` (65%) and, just, `by_pledge_skip30_2m` (52%).
- With `high` large budgets lead: `no_vote_minimum_20m` is first at +25.0M, and the base rule at
  10M is at +21.0M, against +7.0M for `by_power_skip30_1m` and +15.9M for `by_pledge_skip30_2m`.
- Why: a large budget costs millions a year whether or not people react; a small one risks
  little. Which is better depends on how strongly people react, which only a real programme can
  measure.

**C15. What paying delegators is worth at 5M ADA a year and more rests on two guesses about
delegators; small budgets for DReps only do not.** *Holds (stress tests, not in the score).* New in
R20.
- The guesses: always-abstain holders move sooner when DReps' delegators are paid
  (`central_abstainers_stay`: they do not), and delegators favour large DReps as little as the
  moves of the whole fitted window show (`central_size_pull`: in full proportion to size).
- Evidence (median change from `central` on the same 20 seeds, designs that pay delegators):
  abstainers that stay cost 0.2M / 0.5M / 1.1M / 2.1M / 3.5M at 1M / 2M / 5M / 10M / 20M, and
  the stronger pull of size 0.4M / 0.6M / 1.4M / 2.2M / 4.0M. For designs that pay DReps only
  the first changes nothing and the second adds about 0.5M.
- 74 designs stay above zero in both. Of the 43 that pay delegators, 40 have a budget of 1M or 2M
  or a fee. `by_pledge_skip30_d50_not70_5m` goes from +2.5M to +1.1M and −1.1M, and the base rule
  at 10M from +1.1M to −3.0M and −4.4M.
- The small leaders hold: `by_power_skip30_1m` +2.5M and +1.7M, `by_pledge_skip30_1m` +2.2M and
  +1.1M, `proposer_fee_fee_10k` +2.5M and +1.9M, `middle_out_1m` +2.5M and +2.4M.
- Why: always-abstain accounts hold more ADA than all DReps together, so much of what delegator
  pay buys is some of them leaving sooner.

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
- An existing DRep gains more than the outsider under every design named in C11, so the outsider's
  size no longer decides the order among them.
- At epoch 673, 156 accounts that delegate hold 30M ADA or more and 42 hold 50M. Most of them
  always abstain (143 and 34), so they may be custodians.
- Why: an owner who would earn nothing as one large DRep would run a smaller one, not give up.
  And one who would split for money would also vote for it.

**C17. Rules that pay by pledge rest on DReps owning more ADA than they show.** *Holds (stress tests
and one-off checks, not in the score).* New in R21.
- Evidence (what the rise in skin in the game adds to the score): 1.5M of `by_pledge_skip30_2m`'s
  +2.6M and 2.1M of `by_pledge_skip10_2m`'s +1.6M; nothing for rules by voting power or equal.
- If DReps can pledge only from what is traced (`central_poor`), `by_pledge_skip30_2m` is at −0.2M
  and `by_pledge_skip30_d50_not70_5m` at −0.8M, but `by_pledge_skip10_2m` at +0.4M,
  `by_pledge_skip30_1m` at +0.6M and `proposer_fee_fee_10k` at +1.5M. If they own 1% of their
  voting power (`central_rich`): +5.9M, +6.4M, +4.2M, +4.0M and +3.5M.
- The gain is ADA added, not ADA declared. One-off check (R21): DReps declare the 0.1% of their
  voting power they are assumed to hide on the first day, paid or not (100 seeds). Scores changed
  by +0.33M ± 0.26M (`by_pledge_skip30_2m`), +0.15M ± 0.24M (`by_pledge_skip10_2m`) and −0.05M ±
  0.31M (`by_pledge_skip30_d50_not70_5m`).
- Declaring would also make splitting pay for more DReps than the one of C5.
- Why: traced pledge is less than 1% of the ADA delegated to DReps, so what they really own is the
  largest unknown for these rules. Only signed declarations would show it.

**C18. A better model of the unpaid world moves the scores more than it moves their order.** *New in
R22.*
- Evidence (the 521 designs in both rounds, `central`): scores rose by 0.55M at the median, by
  about as much at every budget (0.50M at 1M, 0.68M at 20M), and one in ten changed by more than
  2.5M. The order hardly moved: the rank correlation is 0.98, and 19 of the first 25 are the same.
  Among the first 50 it is 0.74, which is C11 again.
- Three things changed between the rounds: the data, the model (above all, DReps now stop voting)
  and the splitting test (C16). Their effects were not told apart.
- So read a score as good to about half a million ADA, whatever its interval says: the interval
  covers luck, not what the model leaves out.
- Why: a change to the unpaid world hits the paid and the unpaid runs alike. What tells designs
  apart is who is paid and how people react, and the reactions are assumptions that no history
  can test, as no DRep has been paid yet.

**C19. Several ideas do what a listed rule already does.** *New in R22: taken off the list, with the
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
  except −1.1M by power at 20M. Ideas run at L = 1 only: at L = 2 their effects were the same
  (correlation 0.985, median difference 0.23M). A proposal may still set either.
- Three stress tests went too. `central_whale_stays` gave the newcomer the same share as
  `central_whale_split` (within 0.02), which now includes it. `central_whale_idle` fell between
  `central_whale` and `central_whale_split`. `low_whale_split` showed the same as C10, with larger
  shares (the base rule at 10M: 62% against 35%).
