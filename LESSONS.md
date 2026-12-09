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

## What money buys

**C1. With weak reactions, nothing that spends more than about 1M ADA a year is worth its
cost.** *Holds (R15).* History: L11, L12, L48.
- Evidence (R15, `low`): the only designs above zero spend at most 1M a year and pay
  DReps only: `middle_out_1m` +0.38M, `by_power_skip30_1m` +0.30M,
  `by_power_skip30_d50_not70_1m` +0.25M, and a few within 0.2M of zero. The leading
  design, `by_pledge_skip30_d80_not70_20m`, is +8.75M ± 0.53M with `central` and −7.62M
  with `low`: it loses 38% of its cost, inside the floor of half.
- At the starting values the leader pays off from 70% of them (`worth_from`), the cheap
  DReps-only designs from about 40%: which leads depends on what a gain is worth.
- Why: gains scale with the assumed reactions, cost does not.

**C2. Paying DReps buys votes quickly, and stops buying at about 1M to 2M ADA a year.**
*Holds (R15); rests on the voting reaction.* History: L15, L47, L50.
- Evidence (R15, the best grid design that pays DReps only, by budget): +2.43M at 1M
  (`by_power_skip30_1m`), +2.51M at 2M (`by_pledge_skip10_2m`), +0.97M at 5M, −2.54M at
  10M, −11.39M at 20M. `by_power_skip30` at 1M beats 2M by +0.35M ± 0.32M.
- Its gains rest on DReps voting more: with `voting_only` it adds +0.61 points of
  participation of its +0.72, and with `reinvest_only` 1.5 of its 2.6 DReps.
- Why: a DRep's reaction grows with the log of pay per vote against the effort of voting,
  and its vote rate cannot pass 1.

**C3. Paying delegators buys decentralisation slowly, and keeps buying with more money.**
*Holds (R15); rests on the reaction per point of yield, which no history has measured
for DReps.* History: L4, L5, L45, L46, L50.
- Evidence (R15, `by_pledge_skip30_d80_not70`): +3.99M / +7.34M / +8.75M at 5M / 10M /
  20M; 10M beats 5M by +3.35M ± 0.50M and 20M beats 10M by +1.41M ± 0.54M. At 20M it adds
  +16.5 DReps and +6.1 points of participation; with `yield_only` alone +10.6 DReps and
  +4.9 points.
- The best grid design by budget pays DReps only at 1M and 2M, half to delegators at 5M
  (+4.44M, against +3.99M at 80%: +0.45M ± 0.38M), and 80% from 10M. At 10M paying
  DReps only loses 9.88M ± 0.57M against 80% to delegators; at 1M it gains 1.41M ± 0.32M.
- Over the first six months of the same runs the leader is +1.18M at 20M and +1.96M at
  10M: most of what it buys comes in the second half.
- The last 10M only just pays: with treasury ADA counted as 1.2 (R17), 20M is 0.62M ±
  0.54M behind 10M.
- Why: delegators move a few at a time on differences in yield between DReps, and the
  moves add up over the programme. A small budget is best spent on DReps, a large one on
  delegators.

## Where the money goes

**C4. Delegator pay helps only where it is kept away from the largest DReps.** *Holds
(R15).* History: L21, L33, L39, L40, L41.
- Evidence (R15, split by pledge, 80% to delegators, 10M): not through the 70 largest
  +5.70M ± 0.49M against through every paid DRep; skipping the 30 largest +3.50M ± 0.49M
  against 10 and +9.01M ± 0.48M against none. The best grid design that pays delegators
  through every DRep is `by_pledge_skip30_d50_5m`, +2.23M.
- Why: delegators move toward the DReps they are paid through. Paid through the largest,
  they concentrate power; paid only below them, they spread it.

**C5. Splitting the money by pledge beats splitting it by voting power or equally,
wherever delegators are paid.** *Holds (R15); the exception is DReps-only pay on a small
budget.* History: L3, L8, L9, L10, L13, L14, L17.
- Evidence (R15, skip 30, 80% to delegators not through the 70 largest, 10M): by pledge
  against by voting power +8.32M ± 0.46M, against equally +13.08M ± 0.62M.
- Splitting gains, exact: every grid rule split by pledge under 0.1%; split by voting
  power, typically 26% skipping 10 and 51% skipping 30; split equally, 19% to 92%.
- Exception: paying DReps only at 1M, by voting power beats by pledge (skip 30, +0.45M ±
  0.27M), even with half the budget open to splitting.
- Pledge backing still rises little: from 0.59% of voting power by +0.42 points at 10M
  and +0.51 at 20M.
- Why: counting power only up to pledge pays nothing for splitting and nothing through
  power with no ADA of its own behind it; most large DReps have almost no traced pledge.

**C6. Flat pay invites fake DReps, proportional pay feeds concentration, and caps and
skipping invite large DReps to split.** *Holds (exact, R15).* History: L1, L2, L7.
- Evidence (R15, share of the budget gained by splitting): `equal` 87%, `sqrt` 15%,
  `proportional` 0%, `capped` 30%, `middle_out` 24%, `by_power_skip30` 51%.
  `proportional` is below zero at every budget (best −1.58M at 1M).
- Why: under flat pay every extra identity earns a full share; under proportional pay
  awards buy reach (`reinvest_response`) and the largest DReps grow.

## Ideas and settings

**C7. On the leading rule, every extra setting tried costs something or changes
nothing.** *Holds (R15); the rule was chosen as the base because it led R14.* History:
L27, L32, L37, L38, L42, L44.
- Evidence (R15, each idea against `by_pledge_skip30_d80_not70` at 10M, paired): a
  minimum pledge −5.51M ± 0.51M; at least 10 delegators −5.90M ± 0.52M; no minimum vote
  rate −5.24M ± 0.49M; one delegator yield for all −4.54M ± 0.50M; delegator pots by the
  square root of power −7.06M ± 0.48M; a cap on any DRep's delegator yield −3.81M ±
  0.47M; the skipped DReps paid at a quarter −4.56M ± 0.53M; at most 5M ADA counted per
  DRep −1.33M ± 0.41M; pledge counting only after three months −1.90M ± 0.45M; power
  counted up to twice the pledge −1.05M ± 0.46M.
- No difference: a rationale bonus −0.11M ± 0.43M, skipping by share of power −0.34M ±
  0.37M and paying at least 60 DReps +0.04M ± 0.08M. Delegators sharing their DRep's own
  award gave the same numbers to the last digit: it is what the grid's delegator block
  already does, so it was dropped from the ideas after the run.
- A pot that grows with pledge spends little (0.37M a year whatever the budget), so it
  loses 7.31M ± 0.53M with `central` but is +3.92M ± 0.47M with `low`.
- Why: each block of the rule already does what the setting adds, or the setting pays
  for something the model gives no reaction to.

**C8. The published proposals buy little; the best of them pay DReps from a small
budget.** *Holds (R15).* History: L11, L13, L47.
- Evidence (R15, each at its best budget): `middle_out_1m` +1.93M (45th),
  `top_m_equal_1m` +0.71M, `top_100_gated_1m` +0.69M, `capped_1m` +0.51M,
  `exclude_k_pay_n` +0.28M (10 ADA a vote spends about 0.14M a year at any budget). Below
  zero at every budget: `threshold_k`, `threshold_k_proportional`, `equal_plus_power`,
  `top_m_proportional`, `top_haircut`, `delegators_first`, `delegator_count_sqrt`,
  `pledge_soft_cap`, `pledge_contest` (best −0.11M at 2M). `pledge_hard_cap` (a hard fork)
  is −16.4M at 1M: limiting voting power to 1,000 times traced pledge takes 17 points off
  participation.
- Why: they pay DReps only, so they stop buying at 1M to 2M (C2), or pay delegators
  through the largest DReps (C4).

**C9. A proposer fee of up to 10,000 ADA brings in too little to pay delegators; paying
DReps only, it buys more per ADA than a budget.** *Holds (R17); rests on the assumed fall
in proposals.* History: L11.
- At about 85 actions a year, less those put off, fees of 1K / 5K / 10K ADA bring in
  0.08M / 0.30M / 0.42M a year, all below the smallest budget. Numbers here count every
  ADA as one.
- Evidence (R17, DReps only, `proposer_fee`: `by_pledge_skip30` paid by a fee): +0.14M /
  +1.12M / +1.52M ± 0.30M. 10K beats 5K by +0.40M ± 0.30M and 5K beats 1K by +0.97M ±
  0.29M. All three are inside the floor and above zero even with `low`. The same rule on a
  1M budget scores 0.46M ± 0.32M more, for 2.4 times the money.
- Evidence (R17, DReps and delegators, `proposer_fee_delegators`): +0.05M / +0.24M / +0.34M,
  1.18M ± 0.26M behind the DReps-only rule at 10K.
- Every fee design needs a hard fork. In R16, with no proposals put off, the leading rule
  paid by a 100K fee (8.5M a year) bought about what the same rule buys from a budget of
  that size.
- Why: fewer actions bring in less money, but each vote earns what it did, so DReps vote
  as much while the cost falls (`METHODS.md`, *Fewer proposals*). Delegator pay needs
  millions a year to move delegation (C3). What the proposals put off were worth is not
  counted.

## Limits of the ranking

**C10. A wealthy newcomer that can run many DReps takes a large share of any pay tied to
pledge, and more as the budget shrinks.** *Holds (R15, stress tests, not in the score);
rests on cheap identities, as a DRep deposit is refundable.* History: L23, L25, L26, L30,
L31, L34, L36, L43.
- Evidence (R15, `central_whale_split`, share of the pay): the leading rule takes 20% /
  29% / 46% at 20M / 10M / 5M, and 33% / 54% / 63% with `low_whale_split`; its DReps hold
  22% / 16% / 10% of all voting power. `pledge_contest_2m` 65%, `proposer_fee_fee_10k`
  45% (R17), `by_pledge_skip10_2m` 65%. DReps-only rules by voting power or equal
  (`by_power_skip30_1m`, `middle_out_1m`, `top_m_equal_1m`) 0%.
- Why: pledge pays for ADA one already holds, and nothing stops one holder from running
  many DReps. The score counts splitting through `split_gain`, not this.

**C11. The top of the list is a family of near-equal designs; small leads are luck.**
*Holds (R15, R17).* History: L49.
- Evidence (R15): the first 11 designs are the leading rule at 10M or 20M and the ideas
  that change one setting in it. At 10M and at 20M the first four are within 0.4M of each
  other, inside one interval (±0.5M). When the values
  are shaken, first place goes to `skip_by_share_20m` in 39% of draws, the leader at 20M
  in 27% and `pay_at_least_10m` in 15%. In R12 leads of a few hundred thousand ADA on one
  set of seeds did not survive fresh seeds, while leads of millions did (L49).
- With treasury ADA counted as 1.2 (R17), the first four are the leading rule and its ideas
  at 10M, within 0.4M of each other (`pay_at_least_10m` +5.36M ± 0.52M). When the values
  are shaken, first place goes to `pay_at_least_10m` in 33% of draws, `skip_by_share_20m`
  in 32% and the leading rule at 20M in 11%.
- Why: 631 designs ranked on the same seeds put at the top those the seeds favour. A
  design picked from this list should be run again on fresh seeds first.

**C12. How much more a treasury ADA counts than a fee ADA decides between budgets of 10M
and 20M, and a small fee leads only when it counts for much more.** *Holds (R17); rests on
`treasury_weight`, a judgement, not a measurement.* New in R16.
- Evidence (R17): with every ADA counted as one, the leading rule at 20M is first (+8.75M)
  and the best fee design (`proposer_fee_fee_10k`, +1.52M) is 52nd. At 1.2 the leader is at
  10M (+5.36M) and the fee design 39th. It is first only from a weight of about 1.6, where
  every design paid from a budget has fallen below it.
- The floor and the stress tests do not use the weight: the 108 designs inside the floor
  are the same at any weight.
- Why: the weight raises the cost of designs paid from the treasury and leaves fee
  designs as they are. Fees of up to 10,000 ADA buy too little to pass the large budgets
  until those count for much more than they cost.
