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

**R15** = 2026-12-08, data to epoch 666, the model and calibration of R14. Every design is a
rule at every budget (1M, 2M, 5M, 10M and 20M ADA a year, over a year): 89 grid rules of
the building blocks, 36 ideas, and one rule paid by a 10,000 ADA proposer fee, 626 designs
in all, each on the same 100 seeds in `low`, `central` and `high` and 10 in every other
scenario. Unless stated, a number is net benefit in ADA a year with the `central`
reactions over the year, and `±` is a paired 95% interval. "DReps" is the number of DReps
holding two thirds of the voting power: more is more decentralised.

**R17** = 2026-12-09, the runs of R15 plus six fee designs, 631 in all: two rules paid by a
proposer fee and no budget, each at 1,000, 5,000 and 10,000 ADA per action (`proposer_fee`,
which pays DReps only, and `proposer_fee_delegators`, the leading rule). A fee now puts
proposals off: every 10,000 ADA of fee halves the governance actions made
(`assumptions.fee_halving_ada`, assumed). The score counts each ADA from the treasury as 1.2
ADA of cost and each ADA from a fee as one (`ranking.treasury_weight`); the floor still
counts every ADA as one. Numbers marked R15 count every ADA as one. (R16, the same day, ran
fees up to 100,000 ADA with no proposals put off; it was replaced by R17.)

**R18** = 2026-12-09, the runs of R17 with the pledge leverage L as a setting (`designs.L`), 857
designs in all. Every grid rule and idea with a pledge soft cap runs at L = 1 and, with `_L2`
in its name, at L = 2 (`pledge_soft_cap` used 1,000 before); `pledge_hard_cap` stays at 1,000.
Skin in the game (`backing`) is now a share of the ADA delegated to DReps instead of their
voting power. The two differ only under a hard cap. The change was made after a trial of the
hard cap at L = 1 came first by 440M ADA: all the voting power left was pledge, so it counted
as 100% backed. Treasury ADA counts as 1.2, as in R17.

**R19** = 2026-12-10, the 857 designs of R18 with a change in how delegators feel yield. The
pull of yield was measured on stake pools, which offered about 3 points a year at most, but the
model used it in full up to 50 points, and rules that pay delegators of small DReps offer up to
200. Now yield is felt in full up to 3 points, and beyond that each further point pulls less
than the last (`assumptions.yield_seen_pp`; `METHODS.md`, *How delegators behave*). The fit to
history and every design that pays DReps only are the same to the last digit. Every number below
is from R19 unless marked, and counts treasury ADA as 1.2. From R19 designs are ranked by score
alone: losing more than half the cost with `low` (the floor) marks a design and no longer puts
it after all the others (C14). "The base rule" is
`by_pledge_skip30_d80_not70`: it led R14 to R18, and most ideas change one setting in it.

## What money buys

**C1. With weak reactions, nothing paid from a budget is clearly worth its cost.** *Holds.*
History: L11, L12, L48.
- Evidence (`low`): no design is above zero by more than its interval. Nearest are the fee
  designs (up to +0.21M), `middle_out_1m` (+0.12M ± 0.27M) and `by_power_skip30_1m` (0.00M),
  all of which pay DReps only. The base rule loses 0.87M / 3.67M / 7.92M / 17.66M at 1M / 5M /
  10M / 20M.
- With `central`, 213 of 857 designs are above zero, 150 by more than their interval.
- Why: gains scale with the assumed reactions, cost does not.

**C2. Paying DReps buys votes quickly, and stops buying at about 1M to 2M ADA a year.**
*Holds; rests on the voting reaction.* History: L15, L47, L50.
- Evidence (the best grid design that pays DReps only, by budget): +2.12M at 1M
  (`by_power_skip30_1m`), +2.10M at 2M (`by_pledge_skip10_2m`), −0.04M at 5M, −4.57M at 10M,
  −15.45M at 20M. `by_power_skip30` at 1M beats 2M by +0.66M ± 0.32M.
- Its gains rest on DReps voting more and on reach: with `voting_only` it adds +0.61 points of
  participation of its +0.72, and with `reinvest_only` 1.5 of its 2.6 DReps.
- Why: a DRep's reaction grows with the log of pay per vote against the effort of voting, and
  its vote rate cannot pass 1.

**C3. Paying delegators buys decentralisation and participation, pays best at 5M to 10M ADA a
year, and no longer pays at 20M.** *Changed in R19 (before, it kept paying up to 20M); rests on
how yields beyond 3 points are felt, which nothing has measured.* History: L4, L5, L45, L46,
L50.
- Evidence (the base rule): +1.74M / +2.39M / −0.62M at 5M / 10M / 20M. 10M beats 5M by +0.64M ±
  0.50M and 20M is 3.01M ± 0.53M behind 10M. At 10M it adds +7.0 DReps and +4.2 points of
  participation; with `yield_only` alone +1.8 DReps and +3.2 points.
- In R18, with yields felt in full up to 50 points, the same designs scored +2.98M / +5.31M /
  +4.70M: much of what large budgets bought was delegators following yields no one has seen.
- Half to delegators is the better split up to 5M (+2.80M, against +1.74M at 80%: +1.06M ±
  0.41M). At 10M half and 80% are level (+2.25M, +2.39M). At 1M paying DReps only is best, by
  +1.99M ± 0.31M over 80%.
- It is slow: after the first six months the base rule is at −2.91M at 10M, and half to
  delegators at −0.70M at 5M. An interim review would see a loss.
- Why: delegators move a few at a time, and the moves add up over the programme. A larger
  budget raises yields already past 3 points, where each further point pulls less.

## Where the money goes

**C4. Delegator pay helps only where it is kept away from the largest DReps.** *Holds.*
History: L21, L33, L39, L40, L41.
- Evidence (the base rule at 10M): not through the 70 largest +4.13M ± 0.51M against through
  every paid DRep; skipping the 30 largest +2.40M ± 0.47M against 10 and +8.40M ± 0.53M
  against none. The best grid design that pays delegators through every paid DRep is
  `by_pledge_skip30_next100_d50_2m`, +1.30M.
- Why: delegators move toward the DReps they are paid through. Paid through the largest, they
  concentrate power; paid only below them, they spread it.

**C5. Splitting the money by pledge beats splitting it by voting power or equally, from 5M ADA
a year; at 1M by voting power is better.** *Holds for 5M and more; changed in R19 for delegator
pay at 1M.* History: L3, L8, L9, L10, L13, L14, L17.
- Evidence: the base rule at 10M beats the same rule split by voting power by +7.04M ± 0.49M
  and split equally by +14.02M ± 0.51M; half to delegators at 5M, by +2.55M ± 0.40M and +7.11M
  ± 0.43M.
- At 1M, skipping 30, by voting power beats by pledge by +0.35M ± 0.27M paying DReps only and
  +0.64M ± 0.29M with half to delegators, even with about half the budget open to splitting.
  At 2M by pledge is ahead paying DReps only (+0.43M ± 0.36M), with no clear difference with
  half to delegators.
- Splitting gains, exact: every grid rule split by pledge under 0.1%; split by voting power,
  typically 26% skipping 10 and 51% skipping 30; split equally, 19% to 92%.
- Skin in the game still rises little: from 0.59% of the ADA delegated by +0.35 points at 10M
  and +0.45 at 20M.
- Why: counting power only up to pledge pays nothing for splitting and nothing through power
  with no ADA of its own behind it; most large DReps have almost no traced pledge. What
  splitting can take grows with the budget, so a small one can afford it.

**C6. Flat pay invites fake DReps, proportional pay feeds concentration, and caps and skipping
invite large DReps to split.** *Holds (exact).* History: L1, L2, L7.
- Evidence (share of the budget gained by splitting): `equal` 87%, `sqrt` 15%, `proportional`
  0%, `capped` 30%, `middle_out` 24%, `by_power_skip30` 51%. `proportional` is below zero at
  every budget (best −1.78M at 1M).
- Why: under flat pay every extra identity earns a full share; under proportional pay awards
  buy reach (`reinvest_response`) and the largest DReps grow.

## Ideas and settings

**C7. On the base rule, every extra setting tried costs something or makes no consistent
difference.** *Holds. The ideas were built on this rule because it led; nothing tells how they do
on half to delegators at 5M or on the small DReps-only designs, which now score about as well.* History: L27, L32, L37, L38, L42, L44.
- Evidence (each idea against the base rule at 10M, paired): a minimum pledge −3.95M ± 0.50M;
  at least 10 delegators −4.06M ± 0.46M; no minimum vote rate −3.68M ± 0.46M; one delegator
  yield for all −2.67M ± 0.60M; delegator pots by the square root of power −6.47M ± 0.45M; a
  cap on any DRep's delegator yield −2.22M ± 0.47M; the skipped DReps paid at a quarter −4.43M
  ± 0.55M; pledge counting only after three months −1.76M ± 0.46M. All eight also cost at 5M.
  For a larger pledge leverage see C13.
- No consistent difference: a rationale bonus (+0.49M ± 0.38M at 10M, −0.33M ± 0.37M at 5M),
  at most 5M ADA counted per DRep (−0.38M ± 0.44M), skipping by share of power (+0.20M ±
  0.43M) and paying at least 60 DReps (−0.01M ± 0.07M).
- A pot that grows with pledge spends little (0.36M a year whatever the budget) and buys as
  little: −0.08M ± 0.24M.
- Why: each block of the rule already does what the setting adds, or the setting pays for
  something the model gives no reaction to.

**C8. The published proposals buy little; the best of them pay DReps from a small budget.**
*Holds.* History: L11, L13, L47.
- Evidence (each at its best budget): `middle_out_1m` +1.68M (40th), `top_m_equal_1m` +0.46M,
  `top_100_gated_1m` +0.45M, `capped_1m` +0.25M, `exclude_k_pay_n` +0.25M (10 ADA a vote
  spends about 0.14M a year at any budget). Below zero at every budget: `threshold_k`,
  `threshold_k_proportional`, `equal_plus_power`, `top_m_proportional`, `top_haircut`,
  `delegators_first`, `delegator_count_sqrt`, `pledge_soft_cap` (best −0.75M) and
  `pledge_contest` (best −0.52M), the last two at L = 1 and at L = 2.
- `pledge_hard_cap` (a hard fork) is −22.1M ± 0.5M at 1M: limiting voting power to 1,000 times
  traced pledge takes 17 points off participation, and pledge hardly grows (0.59% to 0.61% of
  the ADA delegated; R18). At a smaller L it takes away more: all but 17% of today's voting
  power at 1,000, all but 1% at 1 or 2.
- Why: they pay DReps only, so they stop buying at 1M to 2M (C2), or pay delegators through the
  largest DReps (C4).

**C9. A proposer fee of up to 10,000 ADA brings in too little to pay delegators; paying DReps
only, it buys more per ADA than a budget.** *Holds; rests on the assumed fall in proposals.*
History: L11.
- At about 85 actions a year, less those put off, fees of 1K / 5K / 10K ADA bring in 0.08M /
  0.30M / 0.42M a year, all below the smallest budget.
- Evidence (DReps only, `proposer_fee`: `by_pledge_skip30` paid by a fee): +0.14M / +1.12M /
  +1.52M ± 0.30M. 10K beats 5K by +0.40M ± 0.30M and 5K beats 1K by +0.97M ± 0.29M. The same
  rule on a 1M budget scores 0.25M ± 0.32M more, no clear difference, for 2.4 times the money.
- Evidence (DReps and delegators, `proposer_fee_delegators`): +0.02M / +0.19M / +0.17M, 1.34M ±
  0.28M behind the DReps-only rule at 10K.
- At L = 2 the DReps-only rule at 10K scores 0.21M ± 0.22M more: no clear difference.
- Every fee design needs a hard fork.
- Why: fewer actions bring in less money, but each vote earns what it did, so DReps vote as
  much while the cost falls (`METHODS.md`, *Fewer proposals*). Delegator pay needs millions a
  year to move delegation (C3). What the proposals put off were worth is not counted.

## Limits of the ranking

**C10. A wealthy newcomer that can run many DReps takes a large share of any pay tied to
pledge, and more as the budget shrinks.** *Holds (stress tests, not in the score); rests on
cheap identities, as a DRep deposit is refundable.* History: L23, L25, L26, L30, L31, L34, L36,
L43.
- Evidence (`central_whale_split`, share of the pay): the base rule 25% / 37% / 52% at 20M /
  10M / 5M, and 55% / 64% / 67% with `low_whale_split`; its DReps hold 19% / 15% / 9% of all
  voting power. `by_pledge_skip10_2m`, `by_pledge_skip30_d50_not70_5m` and `pledge_contest_2m`
  65%, `proposer_fee_fee_10k` 45%. DReps-only rules by voting power or equal
  (`by_power_skip30_1m`, `middle_out_1m`) 0%.
- Why: pledge pays for ADA one already holds, and nothing stops one holder from running many
  DReps. The score counts splitting through `split_gain`, not this.

**C11. Small leads at the top are luck: the first designs differ by less than the runs can
tell apart.** *Holds; who they are changed in R19.* History: L49.
- Evidence: the leader `rationale_10m` (+2.87M ± 0.52M) is not clearly ahead of
  `by_pledge_skip30_d50_not70_5m` (by +0.07M ± 0.52M) or `skip_by_share_10m` (+0.29M ± 0.45M).
  The first 13 are the base rule at 10M, half to delegators at 5M or 10M, and rules one or two
  settings away; 14th and 15th, 0.75M ± 0.50M behind, are two that pay DReps only for 1M or 2M.
- When the values are shaken, first place goes to `rationale_10m` in 44% of draws,
  `by_pledge_skip10_2m` in 18%, half to delegators at 5M in 19% (skipping 10 or 30) and
  `by_power_skip30_1m` in 8%. In R12 leads of a few hundred thousand ADA on one set of seeds did
  not survive fresh seeds, while leads of millions did (L49).
- Why: 857 designs ranked on the same seeds put at the top those the seeds favour. A design
  picked from this list should be run again on fresh seeds first.

**C12. How much more a treasury ADA counts than a fee ADA decides between large budgets, small
ones and a fee.** *Holds, at lower weights than before R19; rests on `treasury_weight`, a
judgement, not a measurement.* New in R16.
- Evidence (who is first): up to a weight of 1.2 `rationale_10m`; at 1.3
  `by_pledge_skip30_d50_not70_5m`; at 1.4 `by_power_skip30_1m`; from 1.5 the best fee design,
  `proposer_fee_L2_fee_10k` (+1.73M at any weight), which is 86th at 1 and 35th at 1.2. In R18
  it was first only from 1.6.
- The floor and the stress tests do not use the weight: the 89 designs inside the floor are the
  same at any weight.
- Why: the weight raises the cost of designs paid from the treasury, the more the larger the
  budget, and leaves fee designs as they are.

**C13. Counting voting power up to twice the pledge instead of once changes little up to 5M ADA
a year and costs a little on larger budgets.** *Holds; rests on the pledge reaction.* New in
R18.
- Evidence (each rule at L = 2 against itself at L = 1, paired; 225 pairs paid from a budget):
  worse in 90, better in 4, no clear difference in 131. About 6 would look better by luck
  alone. Median by budget: +0.01M at 1M, −0.07M at 2M, −0.18M at 5M, −0.39M at 10M, −0.70M at
  20M.
- The base rule: no clear difference from 1M to 10M (−0.09M ± 0.42M at 10M), −0.95M ± 0.41M at
  20M.
- A much larger L costs more, with shrinking steps (R18, so with the old reaction to yield; the
  base rule at 10M against L = 1, run beside the study on the same seeds): −1.91M at L = 5,
  −2.52M at 20, −2.99M at 100, −3.76M at 1,000.
- Why: the larger L is, the less pledge a DRep must add to be paid for the same voting power,
  so it adds less.

**C14. The designs with the highest scores are also the ones that lose most if people react
weakly.** *Holds; rests on the strength of the reactions, which are assumed.* New in R19.
- Evidence: 22 of the first 25 designs lose more than half their cost with `low`. The leader
  `rationale_10m` is at −7.87M there (58% of its cost, in plain ADA) and
  `by_pledge_skip30_d50_not70_5m` at −3.88M (57%); `by_power_skip30_1m`, 14th, is at 0.00M.
- With `high` it is the other way round: the base rule is at +25.2M at 10M and +30.9M at 20M,
  `by_power_skip30_1m` at +6.4M.
- Until R19 the floor put designs that lose more than half after all the others, so
  `rationale_10m` would have come after 89 designs with lower scores; with a limit of 60% it
  would have been first. Where the cut-off stood decided the order, so it is now only a mark.
- Why: pay for delegators costs millions a year whether or not they react; a small budget for
  DReps risks little. Which is better depends on how strongly people react, which only a real
  programme can measure.
