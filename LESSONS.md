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
- **R20** (2026-12-10): the 857 designs of R19 run again after an outside review, with corrected
  rules: a DRep's gain from voting is worked out as if it alone changed its vote; money held back
  by a limit per DRep stays unspent; the year has 73 epochs; what splitting takes is a share of
  what is paid, not of the budget. Two new stress tests, 40 runs each, on what delegators are
  assumed to do (C15). Designs no further behind the first than luck explains are marked as tied
  with it (C11).
- **R21** (2026-12-11): the runs of R20 with a corrected Sybil test, after a second outside review.
  Splitting is compared with the best one honest DRep could do, which may mean holding ADA back,
  for an outsider with as much ADA as the largest account (91.4M). R20 compared it with one DRep
  holding all of it and tried 1M to 30M, which put designs with limits by rank far too low (C16).

Every number below is from R21 unless marked. A few are also given **without the splitting
loss**: what the score would be if nothing were lost to splitting. They show what a rule buys
from honest people.

## What money buys

**C1. With weak reactions, nothing paid from a budget is clearly worth its cost.** *Holds.*
History: L11, L12, L48.
- Evidence (`low`): no design is above zero by more than its interval. Nearest are the fee
  designs that pay DReps only (+0.15M), `by_power_skip30_next100_1m` (+0.12M ± 0.24M) and
  `by_power_skip30_1m` (+0.11M ± 0.24M). All of them pay DReps only.
- With `central`, 163 of 857 designs are above zero, 110 by more than their interval: 64 at 1M,
  53 at 2M, 24 at 5M, 10 at 10M or more and 12 paid by a fee.
- Why: gains scale with the assumed reactions, cost does not.

**C2. Paying DReps buys votes quickly, and stops buying at about 1M to 2M ADA a year.**
*Holds; rests on the voting reaction.* History: L15, L47, L50.
- Evidence (the best grid design that pays DReps only, by budget): +2.16M at 1M
  (`by_power_skip30_next100_1m`), +1.87M at 2M (`by_pledge_skip30_2m`), −0.07M at 5M, −4.94M at
  10M, −15.69M at 20M. `by_power_skip30` at 1M beats 2M by +0.59M ± 0.34M.
- Its gains rest on DReps voting more and on reach: with `voting_only` it adds +0.71 points of
  participation of its +0.81, and with `reinvest_only` 1.4 of its 2.5 DReps.
- Why: a DRep's reaction grows with the log of pay per vote against the effort of voting, and
  its vote rate cannot pass 1.

**C3. Paying delegators buys the most decentralisation and participation, and scores best at about
5M ADA a year; whether that is worth its cost rests on C15.** *Holds in direction; R20 scored it
far lower because of its Sybil test (C16).* History: L4, L5, L45, L46, L50.
- What it buys: the base rule adds +3.5 / +7.0 / +12.2 DReps and +2.6 / +4.1 / +5.9 points of
  participation at 5M / 10M / 20M. With `yield_only` at 10M, +1.8 DReps and +3.2 points.
- Score: +1.04M / +1.11M / −3.51M. Without the splitting loss: +1.69M / +2.41M / −0.91M.
- The best designs that pay delegators, by budget: +1.52M at 1M
  (`by_power_skip30_next100_d50_not70_1m`), +1.67M at 2M (`by_pledge_skip30_d50_not70_2m`),
  +2.33M ± 0.44M at 5M (`by_pledge_skip30_d50_not70_5m`, first of all), +1.11M at 10M
  (`pay_at_least_10m`), none above zero at 20M.
- Half to delegators beats 80% on the base rule by +1.29M ± 0.35M at 5M; at 10M there is no clear
  difference (−0.29M ± 0.44M).
- It is slow: after the first six months the base rule is at −4.0M at 10M, and half to
  delegators at −1.2M at 5M. An interim review would see a loss.
- Why: delegators move a few at a time, and the moves add up over the programme. A larger
  budget raises yields already past 3 points, where each further point pulls less.

## Where the money goes

**C4. Keeping delegator pay away from the largest DReps buys much more than it loses to
splitting.** *Holds; R20 had the loss far too high (C16).* History: L21, L33, L39, L40, L41.
- Evidence (the base rule at 10M): not through the 70 largest beats through every paid DRep by
  +3.11M ± 0.48M; skipping the 30 largest beats 10 by +2.52M ± 0.45M and none by +8.62M ± 0.55M.
- Splitting takes 11% of the pay where the delegators of the 70 largest are not paid, against 4%
  where all are. Without that loss the first gap would be +3.90M ± 0.48M.
- Split by voting power, it pays where the largest are skipped (by +2.25M at 5M skipping 30,
  median) and costs where they are not (−1.67M at 5M).
- Why: delegators move toward the DReps they are paid through. Paid through the largest, they
  concentrate power; paid only below them, they spread it.

**C5. Splitting the money by pledge beats splitting it by voting power from 5M ADA a year, because
splitting gains less, and beats equal pay everywhere.** *Holds; narrower in R21: by pledge the gain
from splitting is no longer zero.* History: L3, L8, L9, L10, L13, L14, L17.
- Evidence (DReps only, skipping 30): by pledge is ahead by +1.36M ± 0.37M at 5M and +4.08M ±
  0.41M at 10M; at 2M there is no clear difference (+0.30M ± 0.34M) and at 1M it is behind (−0.36M
  ± 0.32M). Skipping 10, it is ahead at every budget, by +0.68M ± 0.33M at 1M.
- With half to delegators, not through the 70 largest, and skipping 30, it is behind at 1M (−0.53M
  ± 0.29M), level at 2M, and ahead by +2.05M ± 0.42M at 5M. The base rule at 10M is 5.63M ± 0.47M
  ahead of the same rule split by voting power, and 13.46M ± 0.56M ahead of it split equally.
- The lead over voting power is what splitting could take, not what the rule buys. Without the
  splitting loss the base rule leads by only +0.67M ± 0.47M, half to delegators at 5M by +0.14M ±
  0.42M, and DReps only at 5M it is 1.41M ± 0.37M behind.
- Splitting gains, exact: by pledge, at most 7% where DReps only or the delegators of every paid
  DRep are paid, and 11% to 20% where the delegators of the largest are not; by voting power,
  typically 26% skipping 10 and 51% skipping 30; equally, 44% to 97%. By voting power it is an
  existing DRep that gains, if its delegators follow. By pledge an existing DRep gains nothing
  only because so little of its pledge can be traced (C17).
- Skin in the game still rises little: from 0.60% of the ADA delegated by +0.34 points at 10M
  and +0.43 at 20M (the base rule).
- Why: counting power only up to pledge pays nothing for splitting and nothing through power
  with no ADA of its own behind it. What splitting can take grows with the budget, so a small
  one can afford it.

**C6. Flat pay invites fake DReps, proportional pay feeds concentration, and caps and limits by
rank invite the large to split.** *Holds (exact).* History: L1, L2, L7.
- Evidence (share of the pay gained by splitting): `equal` 97%, `sqrt` 60%, `proportional` 0%,
  `capped` 30%, `middle_out` 31%, `by_power_skip30` 51%, the base rule 11%. `proportional` is
  below zero at every budget (best −2.28M at 1M).
- Why: under flat pay every extra identity earns a full share; under proportional pay awards
  buy reach (`reinvest_response`) and the largest DReps grow. A limit by rank pays whoever gets
  below it, and splitting is the way to get there.

## Ideas and settings

**C7. No extra setting tried makes the base rule better; most cost a lot.** *Holds; R20 had four of
them ahead because of its Sybil test (C16).* History: L27, L32, L37, L38, L42, L44.
- Evidence (each idea against the base rule at 10M, paired) that costs: a cap on any DRep's
  delegator yield −6.75M ± 0.46M, no minimum vote rate −6.67M ± 0.46M, delegator pots by the square
  root of power −5.86M ± 0.45M, the skipped DReps paid at a quarter −4.77M ± 0.58M, at most 5M ADA
  counted per DRep −4.03M ± 0.38M, at least 10 delegators −3.15M ± 0.52M, one delegator yield for
  all −2.22M ± 0.55M, a minimum pledge −1.94M ± 0.47M, pledge counting only after three months
  −1.88M ± 0.42M.
- No clear difference: a rationale bonus (−0.03M ± 0.39M), skipping by share of power (−0.17M ±
  0.38M) and paying at least 60 DReps (+0.01M ± 0.09M).
- Without the splitting loss one of them helps: one yield for all (+1.87M ± 0.55M). But it opens
  45% of the pay to splitting.
- A pot that grows with pledge spends little (0.36M a year whatever the budget) and buys as
  little: −0.00M ± 0.24M.
- Why: a minimum leaves fewer than 70 DReps to pay (22 with a minimum pledge), so delegators
  are paid through large ones again. A cap on yield or size gives each fake DRep a share of its
  own.
- The ideas were tried on this rule because it led until R18. Nothing tells how they do on the
  small DReps-only designs.

**C8. The published proposals buy little; the best of them pay DReps from a small budget.**
*Holds.* History: L11, L13, L47.
- Evidence (each at its best budget): `middle_out_1m` +1.41M (28th), `top_m_equal_1m` +0.31M,
  `capped_1m` +0.25M, `exclude_k_pay_n` +0.24M (10 ADA a vote spends about 0.14M a year at any
  budget). Below zero at every budget: `top_100_gated` (best −0.15M), `threshold_k`,
  `threshold_k_proportional`, `equal_plus_power`, `top_m_proportional`, `top_haircut`,
  `delegators_first`, `delegator_count_sqrt`, `pledge_soft_cap` (best −0.91M) and
  `pledge_contest` (best −1.06M), the last two at L = 1 and at L = 2.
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
- Evidence (DReps only, `proposer_fee`: `by_pledge_skip30` paid by a fee): +0.24M / +1.09M /
  +1.69M ± 0.34M. 10K beats 5K by +0.60M ± 0.28M and 5K beats 1K by +0.85M ± 0.31M. The same
  rule on a 1M budget scores 0.11M ± 0.34M more, no clear difference, for 2.4 times the money.
- Evidence (DReps and delegators, `proposer_fee_delegators`): +0.21M / +0.26M / +0.17M, 1.52M ±
  0.31M behind the DReps-only rule at 10K.
- At L = 2 the DReps-only rule at 10K scores the same (+0.00M ± 0.21M).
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
- It need not split. On today's DReps, someone with 91M ADA takes 92% of the pay of
  `by_pledge_skip30_2m` with one DRep, and 96% with five. Only the 4% counts against the design:
  the pledge is its own ADA, at risk like any DRep's, and counts as skin in the game. So a design
  can score higher with such a newcomer than without (`by_pledge_skip10_2m`, +3.3M against +1.3M
  on the same 10 runs). Anyone choosing a rule should look at this share beside the score.
- Without a newcomer pay by pledge is concentrated too: the 10 best-paid DReps get 89% of it
  under `by_pledge_skip30_2m` on today's DReps (70% over the year with `central`), against 54%
  under `by_power_skip30_1m` and 13% under `middle_out_1m`.
- Why: pledge pays for ADA one already holds, all DReps together have little of it traced, and
  nothing stops one holder from running many DReps. The score counts only what is gained by
  splitting (`split_gain`).

**C11. Small leads at the top are luck: the first designs differ by less than the runs can tell
apart.** *Holds; who they are changed in R20 and R21.* History: L49.
- Evidence: 9 designs are tied for first, from `by_pledge_skip30_d50_not70_5m` (+2.33M ± 0.44M) to
  `by_pledge_skip10_2m` (+1.76M ± 0.38M). Seven pay DReps only, from 1M or 2M, and split the money
  by voting power skipping 30 or by pledge skipping 10 or 30. Two pay delegators half, from 5M.
- On 100 fresh seeds (1000 to 1099) the nine score +1.8M to +2.3M; `by_pledge_skip30_2m` is first
  there and `by_pledge_skip30_d50_not70_5m` (+1.98M ± 0.45M) sixth.
- When the values are shaken, first place goes to `by_pledge_skip30_d50_not70_5m` in 29% of draws,
  `by_power_skip30_next100_1m` in 23%, `by_pledge_skip10_2m` in 13%, `by_pledge_skip10_next100_2m`
  in 9% and the base rule's kin at 10M in 12%.
- The leader of R19, `rationale_10m`, is 47th (+1.08M ± 0.52M). In R12 too, leads of a few hundred
  thousand ADA did not survive fresh seeds, while leads of millions did (L49).
- Why: 857 designs ranked on the same seeds put at the top those the seeds favour. A design
  picked from this list should be run again on fresh seeds first.

**C12. How much more a treasury ADA counts than a fee ADA decides between a large budget, a small
one and a fee.** *Holds; rests on `treasury_weight`, a judgement, not a measurement.* New in R16.
- Evidence (who is first): up to a weight of 1.2 `by_pledge_skip30_d50_not70_5m`; from 1.3 to 1.5
  `by_power_skip30_next100_1m`; from 1.6 the best fee design, `proposer_fee_L2_fee_10k` (+1.69M at
  any weight), which is 13th at 1.2. At a weight of 1, 10M designs take second to fourth place.
- The floor does not use the weight: the 71 designs inside it are the same at any weight. The
  stress tests do.
- Why: the weight raises the cost of designs paid from the treasury, the more the larger the
  budget, and leaves fee designs as they are.

**C13. Counting voting power up to twice the pledge instead of once changes little up to 2M ADA
a year and costs more the larger the budget.** *Holds; rests on the pledge reaction.* New in
R18.
- Evidence (each rule at L = 2 against itself at L = 1, paired; 225 pairs paid from a budget):
  worse in 134, better in 2, no clear difference in 89. Median by budget: −0.04M at 1M, −0.09M at
  2M, −0.45M at 5M, −1.00M at 10M, −1.25M at 20M.
- The base rule: −0.23M ± 0.33M at 5M, −1.24M ± 0.43M at 10M, −1.73M ± 0.43M at 20M. Splitting
  takes 16% of its pay at L = 2, against 11%.
- A much larger L costs more, with shrinking steps (R18, so with the old reaction to yield; the
  base rule at 10M against L = 1, run beside the study on the same seeds): −1.91M at L = 5,
  −2.52M at 20, −2.99M at 100, −3.76M at 1,000.
- Why: the larger L is, the less pledge a DRep must add to be paid for the same voting power,
  so it adds less. And one with ADA to spare needs less of it in each fake DRep.

**C14. The larger the budget, the more rides on how strongly people react.** *Holds.* New in R19.
- Evidence: 71 designs lose less than half their cost with `low`: 34 at 1M, 17 at 2M, 11 paid by a
  fee, and 9 with a larger budget that they hardly spend (`exclude_k_pay_n`,
  `pot_grows_with_pledge`). Of the first 25 designs, 9 lose more, the first among them
  (`by_pledge_skip30_d50_not70_5m`: 66%; `by_pledge_skip30_2m`: 57%).
- With `high` large budgets lead: `skip_by_share_20m` is first at +28.8M, and the base rule at 10M
  is at +23.6M, against +6.5M for `by_power_skip30_1m` and +14.6M for `by_pledge_skip30_2m`.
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
- 83 designs stay above zero in both. Of those that pay delegators (42), all have a budget of 1M
  or 2M or a fee. The first of the ranking, `by_pledge_skip30_d50_not70_5m`, goes from +2.7M to
  −0.2M and +0.4M.
- The small leaders hold: `by_power_skip30_1m` +2.2M and +1.7M, `by_pledge_skip30_2m` +2.0M and
  +1.5M, `by_pledge_skip10_2m` +1.9M and +2.9M.
- Why: always-abstain accounts hold more ADA than all DReps together, so much of what delegator
  pay buys is some of them leaving sooner.

**C16. What splitting is compared with decides how rules with limits by rank score.** *New in R20,
rewritten in R21 (exact).*
- Limits by rank are cliffs. Under `by_pledge_skip30_2m` someone with 42M ADA in one DRep is among
  the 30 largest and gets nothing; with just under 41M in it and the rest held back, 92% of the
  pay; split over many, 92%. R20 compared splitting with the first and counted 92% as lost. R21
  compares it with the second and counts next to nothing.
- Evidence (the largest outsider tried): as R20 compared it, `by_pledge_skip30_d50_not70_5m` was at
  +2.99M up to 20M ADA, +0.30M at 30M and −2.61M at 50M, so the size chosen decided who led. As
  R21 compares it, +2.73M at 30M, +2.50M at 50M and +2.33M at the largest account, first at each.
- Without limits by rank, or where an existing DRep gains more, nothing depends on it:
  `by_power_skip30_1m` is at +2.15M at every size, either way.
- At epoch 666, 151 accounts that delegate hold 30M ADA or more, 40 hold 50M, and the largest
  holds 91.4M. Most of them always abstain (139 and 32), so they may be custodians.
- Why: an owner who would earn nothing as one large DRep would run a smaller one, not give up.

**C17. Rules that pay by pledge rest on DReps owning more ADA than they show.** *New in R21 (stress
tests and one-off checks, not in the score).*
- Evidence (what the rise in skin in the game adds to the score): 1.4M of `by_pledge_skip30_2m`'s
  +1.9M and 2.0M of `by_pledge_skip10_2m`'s +1.8M; nothing for rules by voting power or equal.
- If DReps can pledge only from what is traced (`central_poor`), `by_pledge_skip30_2m` is at −0.6M
  and `by_pledge_skip30_d50_not70_5m` at −0.9M, but `by_pledge_skip10_2m` at +0.9M and
  `by_pledge_skip30_1m` at +0.5M. If they own 1% of their voting power (`central_rich`): +5.0M,
  +5.6M, +2.6M and +2.6M.
- The gain is ADA added, not ADA declared. One-off check: DReps declare the 0.1% of their voting
  power they are assumed to hide on the first day, paid or not (100 seeds). Scores change by
  +0.33M ± 0.26M (`by_pledge_skip30_2m`), +0.15M ± 0.24M (`by_pledge_skip10_2m`) and −0.05M ±
  0.31M (`by_pledge_skip30_d50_not70_5m`). Declaring 0.5% or 1%, seven designs tried all stay
  above zero; the most any loses is 0.9M (`by_pledge_skip10_2m`).
- It would also make splitting pay for existing DReps. If all of them pledged the most `central`
  lets them afford, one would gain 14% under `by_pledge_skip30` and 10% under `by_pledge_skip10`.
  Counted in the score, that takes about 0.25M off each at 2M and leaves the first four in place.
- Why: traced pledge is less than 1% of the ADA delegated to DReps, so what they really own is the
  largest unknown for these rules. Only signed declarations would show it.
