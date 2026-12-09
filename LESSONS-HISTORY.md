# Lessons: the history

Every lesson found in rounds R1 to R14, kept as it was written, with its evidence and the
runs it comes from. `LESSONS.md` holds the current lessons and points here by number.
Design names here are those of their round: R15 replaced the named designs, variations and
search finalists with the building blocks (`METHODS.md`), so most names below are no
longer listed. Nothing here is updated any more; a lesson that changes is changed in
`LESSONS.md`.

## How to keep it

- **One trend per lesson**, stated as a claim across designs, not about one design.
- **Evidence**: the designs compared (names as in `config.yaml` or the report), the
  scenario (`central`, or a single-reaction scenario such as `yield_only` to show which
  reaction drives it) and the size of the effect, with the run it comes from. Numbers are
  from that run and drift when the data or the model changes; the direction should not.
  If a number changes sign or falls inside its interval, the lesson needs checking.
- **Only meaningful effects count.** Effects are paired differences from unpaid. One whose
  95% interval includes zero, or that is smaller than the axis's `meaningful` difference
  in `config.yaml` (1 point of participation, 1 DRep, 0.2 points of backing, 2 points of
  Sybil gain), is not a trend.
- **Why**: the mechanism in the model behind it (a `METHODS.md` section). A lesson that
  rests on an assumed reaction says so.
- **Numbers are names**: a new lesson takes the next free number wherever it is filed, so
  references to it stay valid.
- **Status**: *holds*, *holds with exceptions* or *contradicted*. When a design breaks a
  lesson, list it under the lesson as a counter-example instead of deleting the lesson;
  when the exceptions show where the trend really stops, rewrite the claim.

Runs cited: **R1** = 2026-11-22, data to epoch 666, 100 seeds per design, budget 5M ADA
over the six-month programme (about 10M a year) unless stated. **R2** = the same day and
data, with `per_drep` delegator pots added to the search and eleven variations around the
leading design; numbers for designs in both runs are the same. **R3** = the same day and
data, with 51 pledge contest designs (`pledge_contest*`, L17 to L22); the search was not
rerun, and earlier designs' numbers are unchanged. **R4** = 2026-11-23, the same data, with
a wealthy newcomer in the model (`central_whale`), two wealth stress tests (`central_poor`,
`central_rich`), pots that grow with pledge (`pledge_rate`) and combinations of the R3
contest winners (L23 to L28); the search was rerun with `pledge_rate` and leverages of 1×
and 2× among its choices, so its finalists are new (R2's `g10_0` is gone). Designs in
earlier runs keep their numbers. **R5** = the same day and data, with DReps taking back
added pledge that stops paying (all scenarios), and two more newcomer tests: wanting only
1% a year (`central_whale_idle`) and also splitting over up to 20 DReps
(`central_whale_split`), whose DReps count as one actor in the concentration measures
(L29 to L31). The search was rerun; designs' numbers moved by at most a few hundredths of
a point in `central` (L29). **R6** = the same day and data, with a cap on any DRep's
delegator yield as a multiple of the flat yield (`*_ycap*`, L32), the leading design
skipping 30 to 100 of the largest DReps (`skip_top{30,50,70,100}_*`, L33) and the share of
voting power the newcomer's DReps hold (`whale_power`, L34); the search was rerun with both
among its choices. Designs in R5 have the same numbers. **R7** = 2026-11-25, the same
data, with a floor on how many DReps are paid when the largest are skipped (`min_paid`,
`*_floor10`, L37), skipping the largest by the share of voting power they hold
(`skip_share`, L38) and the splitting newcomer with the `low` reactions
(`low_whale_split`, L36); the search was rerun with both among its choices. Designs in R6
have the same numbers. **R8** = 2026-11-28, the same data, with a rule in every design: one
that skips the K largest DReps pays at least K, as far as that many qualify (the smallest
that qualify among the skipped are paid too), so no design leaves out more DReps than it
pays (L39). The `*_floor10` designs are gone, as the rule pays at least as many. Only
designs that skip changed: those skipping 30 or more, or by share, by 0.8M to 40M ADA a
year; those skipping 20 by at most 0.11M in `low`. Every other design has its R7 numbers. The search
was rerun under the rule. **R9** = 2026-11-29, the same data, with the rule extended to
delegators: a design that leaves out the delegators of the K largest DReps
(`delegator_k_exclude`) pays delegators through at least K DReps, as far as that many are
paid (L40, L41). Four named designs leave out the delegators of more than they skip
(`*_not_top50`, `*_not_top70`), and the search was rerun with 50 and 70 among its choices.
No earlier named design changed: in none of them were too few paid below the line. **R10**
= 2026-11-29, the same data, with pledge that counts only once held a while
(`pledge_hold_epochs`): six designs, one for each way pledge enters pay, each with waits of
1, 3, 18 and 36 epochs (`*_hold*`, L42); the splitting newcomer expecting a year more of
pay after the programme (`central_whale_stays`, L43); and the search rerun with the four
waits among its choices. Calibration was rerun for the model change and gave the same fit.
Every design without a wait has its R9 numbers to the last digit. **R11** = 2026-11-30,
the same data, with delegators' reaction to yield set from stake pools (`rss-gov chasing`:
0.56 per point when choosing a pool, so `delegator_response` 0.14 / 0.28 / 0.56 in `low` /
`central` / `high`, against 0.5 / 1 / 2 before), each DRep candidate weighing registering
by its own pay, and a new ranking: the score is net benefit in `central`, designs that lose
more than 25% of their cost in `low` come after the rest, and every design is also run for
a year (72 epochs, the same pay a year). The search climbed `central` only, for 20
generations. The 12 best inside the floor that need only CIP-159 (6 in R11) are checked
again on seeds 2,000,000 to 2,000,099 (`shortlist`). Every number moved; where a lesson cites
R10 or earlier, its sizes in `central` and `high` rest on the stronger reaction to yield,
and those resting on delegators moving are about a third as large in `central` now (L45).
**R12** = 2026-12-07, the same data and model, ranked over a year: every design is run for
72 epochs in `low`, `central` and `high` on the holdout seeds, the score is `central` over
that year and the floor is `low` over that year (still 25% of cost); six months stand
beside it. The shortlist takes only designs that also beat paying nothing, runs every check
over a year, and gives the worst rank over the `low` and `central` checks. The search was
not rerun (it still climbs six months). Every six-month number, and every `central` number
over a year, is R11's to the last digit (L48, L49). **R13** = the same day, R12 with the
floor at 50% of cost; nothing was simulated again but the shortlist, whose designs changed.
**R14** = 2026-12-08, the same data and model, with the programme itself a year (72 epochs,
10M ADA) in every step, the experiment and the search included; six months is an extra run
of every design beside the score (`ranking.short_epochs`). Budgets in names are now a year:
`_2m` is 2M ADA a year, which R13 called 1M over six months. The design set was cut from 191
to 82 and the proposer-fee versions to the 10k one: the named designs; the leading design
with its budget crossed with its delegator share, and its other settings one at a time; the
best contest designs; and designs paying DReps only from a small budget. The search was
rerun over the year, with 1M to 20M a year among its budgets. Every design whose rule did
not change has its R13 numbers to the last digit (`g7_14` is now
`skip_top30_by_power_1x_not_top50_20m`, `g12_9` `skip_top30_by_power_1x_not_top50_25_2m`).
Checks outside the pipeline say "ad hoc" and give their seeds. "DReps" below is the number
of DReps holding two thirds of the voting power: more is more decentralised.

## DRep pay

**L1. Proportional pay buys participation, and concentrates power through the reach that
awards buy.** *Holds.*
- Evidence (R1, `central`): `proportional` +4.4 points of participation and −2.1 DReps;
  `sqrt` +4.6 and −1.2; `equal` +3.5 and +0.2. The concentration comes from
  `reinvest_only` (`proportional` −2.2), none from `voting_only` (−0.0).
- Why: awards buy reach (`reinvest_response`), and proportional pay gives the largest
  awards to the largest DReps. Assumed reaction.

**L2. The flatter the DRep rule, the more splitting into many DReps pays.** *Holds.*
- Evidence (R1, exact): share of the budget gained by splitting, `proportional` 0%,
  `sqrt` 15%, `equal` 87%; caps and skip-the-largest designs in between (`capped` 30%,
  `middle_out` 24%, `top_m_equal` 23%). R3: the pledge contest by counted power gains 1%,
  by its square root 12% (`pledge_contest_sqrt`).
- Why: an exact property of the rule on today's DReps (`static.py`); no reaction assumed.

**L3. Requiring pledge removes the Sybil gain of skip-the-largest designs, as long as pay
per DRep grows with the pledge behind it.** *Holds with exceptions; claim narrowed in R2.*
- Evidence (R1): `skip_top20_delegators` gains 34% by splitting;
  `skip_top20_delegators_min_pledge` (10,000 ADA per DRep) 0%, and also does better on
  participation (+5.2 against +3.9 points). Limiting delegator pay by pledge does the
  same without a minimum: `skip_top20_delegators_by_power` 0% (L9).
- Counter-examples (R2): with the same 10,000 ADA minimum, a delegator pot per DRep by the
  square root of counted power gains 26% (`skip_top20_min_pledge_delegators_sqrt`), an
  equal pot 52% (`skip_top20_min_pledge_delegators_equal`), and the search's `g10_0`
  (equal DRep pay, square root pots) 28.5%.
- Why: each fake DRep then needs its owner's own ADA; without pledge it earns its
  delegators nothing. But a fixed minimum is cheap next to an equal or square root pot:
  splitting still pays once the minimum is met.

## Delegator pay

**L4. Delegators move on differences in yield between DReps, not on the amount.** *Holds.*
- Evidence (R1, half the budget to delegators, `yield_only`): an equal pot per DRep
  (`*_delegators_equal`) adds +2.2 DReps under every DRep rule; a pot by counted power
  (`*_delegators_by_power`, the same yield per ADA everywhere, about 0.1% a year) adds
  +0.6 points of participation and no meaningful change in DReps (−0.5); the square root
  is in between (+0.05). In `high`, `equal_delegators_equal` reaches +5.1 DReps.
- Why: delegators react per point of annual yield (`delegator_response`), and 5M ADA a
  year over 5.4B delegated ADA is a tenth of a point unless it is concentrated. An equal
  pot per DRep gives the delegators of small DReps a few percent a year. Assumed reaction.

**L5. The DRep rule and the delegator rule work through different reactions, so they can
be chosen separately.** *Holds.*
- Evidence (R1): in `yield_only` the 12 designs of the DRep rule × delegator rule grid give
  the same numbers for every DRep rule; in `voting_only` and `reinvest_only`, the same for
  every delegator rule. So proportional DReps with an equal delegator pot per DRep
  (`proportional_delegators_equal`) keep proportional pay's participation (+4.4 points)
  and lose most of its concentration (−0.6 DReps against −2.1), where equal DReps with
  equal pots (`equal_delegators_equal`) spread power more (+2.4) but buy a point less
  participation (+3.3).
- Why: in the model DReps react to their own award (voting, reach) and delegators to
  their yield; neither reacts to the other's pay. The effects do not simply add up in
  `central`, because a DRep that gains delegation also votes with more ADA.

**L6. Moving money from DReps to delegators trades DReps voting more for delegators
moving.** *Holds with exceptions; rests on a model assumption.*
- Evidence (R1, proportional DReps, delegator pot by counted power, 0 / 20 / 50 / 80% to
  delegators): `voting_only` participation +4.3 / +4.2 / +3.8 / +3.1 points;
  `yield_only` 0 / +0.3 / +0.6 / +0.9; `central` +4.4 / +4.6 / +4.6 / +4.3. With an equal
  pot per DRep, decentralisation rises with the share: −1.6 / −0.6 / +0.7 DReps at
  20 / 50 / 80%.
- Counter-example (R2): where DRep pay buys little voting, more to delegators is better.
  `skip_top20_delegators_min_pledge_by_power` (80%) against `_half` (50%): participation
  +4.2 against +3.2 points, DReps +7.2 against +6.0, net benefit +1.3M ± 0.2M ADA a year.
  Its DRep pay adds only +0.3 points in `voting_only`: the 20 largest are skipped and
  the rest must vote on 70% of actions.
- Evidence (R3, pledge contest with 0 / 20 / 50 / 80% to delegators): net benefit +1.6 /
  +2.2 / +0.4 / −3.3M ADA a year; a fifth to delegators beats none by +0.6M ± 0.15M.
- Why: a DRep weighs only its own award when deciding to vote, not that its delegators
  are paid only when it votes (`METHODS.md`, "How DReps behave"). If real DReps do care,
  paying delegators costs less participation than this. The trade only matters where the
  DRep part buys voting.

**L7. A design's Sybil gain mixes its DRep and delegator parts, weighted by their
shares.** *Holds.*
- Evidence (R1, exact): an equal delegator pot per DRep carries equal pay's 87% into
  proportional pay: 17%, 44% and 70% with a fifth, half and four fifths to delegators.
  A delegator pot by counted power, or a flat yield, adds none (`equal_delegators_by_power`
  44%, half of `equal`'s 87%). Pass-through keeps the DRep rule's gain on both parts.
  R2: the same with a minimum pledge, 0% / 26% / 52% for pots by power, square root
  and equal (L3).
- Why: splitting multiplies whatever is paid per DRep rather than per ADA.

**L33. The more of the largest DReps are skipped, the more delegator pay buys; beyond
about 50, the pay goes to the delegators of a handful of DReps, unless a floor keeps more
paid.** *Holds in the model; rests on the reaction per point of yield (L35) and on DReps
voting more to pass the gate.*
- Evidence (R6, the leader's settings — 10,000 ADA minimum pledge, a 70% vote gate, 80% to
  delegators, L = 1 — skipping 20 / 30 / 50 / 70 / 100, with a flat yield): net benefit
  +7.1 / +13.5 / +24.8 / +32.9 / +34.0M ADA a year, in `low` −1.5 / +2.9 / +14.0 / +8.9 /
  +4.3M. With pots by counted power +7.5 / +12.6 / +20.3 / +28.4 / +37.1M, and
  `skip_top100_min_pledge_by_power_1x` is first of all designs. Paired: skipping 30 with a
  flat yield against the leader +5.92M ± 0.19M, 50 against 30 +11.32M ± 0.31M. Given 30 to
  100 among its choices, the search puts two designs skipping 70 at #4 and #6 (`g9_4`,
  `g6_0`).
- Evidence (R6, flat yield): the delegator yield at the start, a year, weighted by ADA, is
  4.3% / 8.6% / 20% / 25% / 57%. Late in a run (ad hoc, 3 seeds) it falls to 0.5% / 0.6% /
  0.9% / 1.3% / 24% in `central` as delegators arrive; in `low` it is 1.6% / 2.5% / 5.1%,
  then hundreds to thousands of percent. Skipping 70 or 100, the pay goes to 5 and 3 DReps a
  round in `low` (29 skipping 20; in `central` 28 and 10), and DReps holding two thirds fall
  below unpaid (−3.6 and −4.1). With pots by counted power they stay above it (+12.7 and
  +11.2, 13 and 4 DReps a round). In `yield_only`, a flat yield skipping 50 or 100
  concentrates power (−6.2 and −6.9 DReps): the spread in `central` needs the other
  reactions too.
- Why: skipping more leaves fewer, smaller DReps whose delegators are paid, so the same
  pot is a higher yield. Movers weigh a paid DRep by exp(`delegator_response` × points of
  yield) up to 50 points (`max_yield_pp`), so a few percent draws most of them. How many are
  left to pay depends on how many DReps outside the K largest vote on 70% of actions with
  10,000 ADA pledged: when DReps hardly react (`low`), few do. Arriving delegators lift a
  DRep into the K largest, where its delegators stop being paid; the model's delegators do
  not learn this. Whether real delegators would chase such yields is untested.
- Not pursued (ad hoc, 20 seeds): a fixed ceiling on any delegator's yield, the rest left
  unspent. At 10% a year it lifts the flat designs skipping 70 and 100 in `low` (+7.8 →
  +22.9M and +4.3 → +19.6M) but lowers the one by counted power skipping 100 (+38.2 →
  +32.2M over the three scenarios), and in `low` the 10 best-paid DReps still take 98% to
  100% of the pay. It bounds the yield, not how few are paid.
- R7: paying at least 10 DReps whatever is skipped removes the collapse (L37), and skipping
  by the share of power the largest hold does better still (L38).
- R8: under the rule that a design pays at least as many DReps as it skips, skipping more
  helps only up to about 50 (L39). Leaving out the delegators of more of the largest brings
  the collapse back through delegators (L40).

**L35. Skipping many of the largest pays through delegators reacting to the first few
points of yield, not to the very high yields it offers at first.** *Holds (ad hoc); rests on
the strength of the reaction per point.*
- Evidence (ad hoc, 20 seeds, delegators ignoring yield above 50 points a year as in the
  study, 20, 10 or 5, `max_yield_pp`): net benefit of `skip_top30_min_pledge_flat_1x` +13.3
  / +13.3 / +13.3 / +12.5M ADA a year; the leader +7.4 / +7.3 / +7.2 / +6.7M;
  `skip_top100_min_pledge_flat_1x` +34.8 / +38.2 / +44.8 / +39.7M, first or second at every
  ceiling; `skip_top100_min_pledge_by_power_1x` +38.2 / +37.5 / +36.3 / +29.7M. The order
  of the 13 designs tried hardly changes. Only at 5 points does `low` turn for skipping
  100: −2.1M with a flat yield and −4.5M by counted power, against +4.3M and +14.2M.
- Why: movers weigh a paid DRep by exp(`delegator_response` × points of yield), and an
  account's rate of re-delegating rises by 1 + `delegator_response` × points, up to 10
  times. At `central` strength, 5 points already weigh e⁵ ≈ 150 and nearly saturate the
  rate, so yields above it add little; at `low` strength (e^2.5 ≈ 12) the next points still
  count. What these designs rest on is the reaction per point (L4), not how far it is
  extrapolated.

**L39. When a design must pay at least as many DReps as it skips, skipping more helps only
while more qualify below the line than are skipped; today the best is about 50.** *Holds
(R8); rests on the reaction per point of yield, as L33.*
- Evidence (R8, the leader's settings with a flat yield, skipping 20 / 30 / 50 / 70 / 100):
  net benefit +7.0 / +11.4 / +15.8 / +9.7 / −3.2M ADA a year, against +7.1 / +13.5 / +24.8 /
  +32.9 / +34.0M in R6 without the rule. With pots by counted power +7.5 / +11.7 / +15.7 /
  +10.6 / −2.5M. Paired: 30 against 20 +4.36M ± 0.21M, 50 against 30 +4.43M ± 0.25M, 100
  against 50 −19.04M ± 0.29M. Ad hoc (100 holdout seeds), 40 and 60 against 50: −1.94M ±
  0.23M and −1.24M ± 0.31M, by counted power −1.90M ± 0.26M and −0.98M ± 0.29M.
- In `low`, every design skipping 50 or more, by number or by share, pays the same 32 to 34
  DReps a round and scores the same (−6.7M with a flat yield, −4.2M by counted power): all
  that qualify, the largest included. Skipping 20 or 30, −1.5M and −1.6M. In `central`,
  skipping 70 or 100 pays more DReps than 50 (68 and 75 against 51), and DReps holding two
  thirds are +3.6 and −0.2 against +13.2.
- Why: when fewer qualify below the line than are skipped, the floor brings back the
  smallest that qualify among the skipped. Once the skip reaches the number that qualify at
  all, all of them are paid, the largest too, and so are their delegators: the yield that
  drew movers to smaller DReps (L33) is spread over the largest again. How many qualify
  depends on DReps voting and pledging to pass the gate: about 33 in `low`, 70 to 80 in
  `central`.

**L40. Leaving out the delegators of many more of the largest DReps than are skipped buys a
lot in the model, but only by paying the delegators of a handful of DReps.** *Held (ad hoc,
R8), where the rule covered only DReps; from R9 delegators are paid through at least as many
DReps as have theirs left out, which ends it (L41).*
- Evidence (ad hoc, 100 holdout seeds, `delegator_k_exclude`): skipping 50 with pots by
  counted power, leaving out the delegators of the 70 or 100 largest adds +12.01M ± 0.35M
  and +17.88M ± 0.48M ADA a year (to +33.6M; `low` +10.9M); with a flat yield, 70 adds
  +15.54M ± 0.44M. Skipping 20 by counted power, 30 (`g10_16`, which the search found) adds
  +3.41M ± 0.21M, 50 adds +10.62M ± 0.25M and 70 adds +18.55M ± 0.31M. The gains are in all
  three scenarios.
- Evidence (ad hoc, 5 seeds, the second half of each run, `low`): the delegator pot goes
  through 1.7 DReps a round skipping 50 with a flat yield and the delegators of 70 left out
  (the largest of them takes 90%), 1.9 by counted power with 100 left out (88%), and 6.2
  skipping 20 with 70 (the three largest 84%). Without it, skipping 50 pays through 34
  (56%); `g10_16` 28 (39%). In `central`, with 100 left out, 8.4 DReps, the largest 52%.
  The splitting newcomer's share of voting power with weak reactions rises, with a flat
  yield, from 6.1% to 24.3% and 36.9% (70 and 100 left out).
- Why: only delegators of DReps outside the largest left out can be paid, and when
  reactions are weak few of those qualify. The same pot is then a very high yield on a few
  DReps' delegators: L33's collapse, which the rule removed for DReps, comes back through
  delegators.

**L41. With delegators paid through at least as many DReps as have theirs left out, leaving
out the delegators of somewhat more of the largest than are skipped still adds a lot where
reactions are not weak, and nothing where they are.** *Holds (R9); rests on the reaction per
point of yield, as L33.*
- Evidence (R9): leaving out the delegators of the 50 largest adds, skipping 30 with a flat
  yield, +5.46M ± 0.20M ADA a year (`central` +5.57M, `high` +10.89M, `low` −0.09M); by
  counted power +4.23M ± 0.17M; skipping 20 by counted power +6.75M ± 0.19M. Skipping 50
  and leaving out 70 adds +0.82M ± 0.19M, all in `high`. Leaving out as many as are
  skipped, or 100 with 50 skipped (ad hoc), adds nothing.
  `skip_top30_min_pledge_flat_1x_not_top50` is the best named design (+16.9M). It is level
  with skipping 50 and leaving out 70 (+0.21M ± 0.26M), but better in `low` (+4.97M ±
  0.45M) and worse in `high` (−5.15M ± 0.60M). DReps holding two thirds: +4.2 in `low`
  against +0.9, and +8.5 against +1.3 when DReps are poor (`central_poor`). The search's
  two best also leave out more than they skip: `g7_20` (30 and 50, by counted power, 10M
  ADA; L15) and `g8_13` (50 and 70).
- Evidence (ad hoc, 5 seeds, the second half of each run, `low`): the delegator pot goes
  through 30 to 34 DReps a round, the largest taking 18% to 25%, against 1.7 to 6.2 DReps
  without the floor (L40).
- The splitting newcomer: `skip_top30_min_pledge_flat_1x_not_top50` 12.2% of voting power
  in `central` and 9.4% with weak reactions, against 7.5% and 9.4% skipping 30 without it;
  skipping 50 and leaving out 70, 9.5% and 5.4%, the same as skipping 50. Sybil gain 1.7%
  against 0.8%.
- Why: the floor brings back as many as are left out where too few are paid below them. In
  `low` only about 30 DReps are paid, so leaving out 50 changes almost nothing; in
  `central` and `high`, with 50 to 80 paid, the delegators of DReps ranked 31 to 50 lose
  their pay and move to smaller paid DReps, while those DReps are still paid and keep
  voting. Leaving out 100 brings them all back, as fewer than 100 are paid.
- R14 (over a year, by counted power, no minimum pledge, 10M ADA a year): skipping 30 and
  leaving out the delegators of the 70 largest instead of 50 adds +2.24M ± 0.50M ADA a year
  in `central` (+6.50M against +4.26M; +6.54M against +3.95M on fresh seeds), +4.05M ±
  0.39M in `high` and +0.35M ± 0.38M in `low`. Skipping 50 and leaving out 70: +5.38M.
  Ad hoc (R14 model, the holdout seeds, a year): leaving out 100 with 30 skipped +2.13M,
  outside the floor (−64% of cost in `low`), 150 +1.13M; skipping 20 and leaving out 70
  +6.18M. Over a year, 70 is the best of these.

**L45. Paying delegators is worth its cost only if they chase DRep yield harder than they
chase pool yield, or the scheme runs longer than six months.** *Holds (R11); rests on the
reaction per point of yield.*
- Evidence (R11, `central`, ADA a year): the designs that skip 30 and pay delegators by
  counted power lose over six months and gain over a year: without a minimum pledge
  (`skip_top30_by_power_1x_not_top50`) −0.26M ± 0.41M against +4.26M ± 0.50M; with it
  −0.64M against +3.37M; with a flat yield −1.73M against +2.10M; `g7_14` (80% to
  delegators, 10M ADA) −2.08M against +4.27M. In R10 they were +12M to +17M over six months.
  DReps holding two thirds: +4.5 for the leading skip designs against +13.5 in R10.
- Evidence (R11 model, ad hoc, seeds 2,000,000 to 2,000,099, `central`, and `central` with
  `delegator_response` 2, as readily as pool delegators leave a pool): the same designs
  +27.0M against −0.24M (no minimum), +23.8M against −0.66M (minimum), `g7_14` +29.0M
  against −1.80M. Every design that pays DReps only is the same in both.
- Why: at 0.28 per point the yields the pot can pay (a few points on small DReps) move
  delegators slowly; the moves add up over the programme, so the gains are still growing
  when six months end, while the cost is paid from the start (L11). Pool delegators leave a
  pool that pays less about four times as readily as their choices suggest (2.3 per point),
  which is why a trial has to measure this reaction before delegator pay can be judged.
- R13, fresh seeds over a year: `skip_top30_by_power_1x_not_top50` +3.95M ± 0.52M with
  `central`; with yield chasing alone −3.02M, with any other reaction alone about −9M (its
  whole cost); with `delegator_response` 2 +33.9M. `g7_14` and `g12_9` are the same in
  kind. The gains rest on delegators moving and grow when DReps react too, so no one
  reaction measured alone would show them.

## Pledge

**L8. Under a `flat` delegator yield, pledge decides whether delegators are paid, not how
much.** *Holds (structural).*
- Evidence (R1, exact): `skip_top20_delegators_min_pledge` pays delegators through 22
  DReps holding 0.19B ADA, while their pledge, counted twice, supports about 0.01B.
- Why: `flat` pays per delegated ADA through every paid DRep. `per_drep` limits delegator
  pay by the pledge soft cap instead (L9).

**L9. Limiting delegator pay by pledge spreads power and removes Sybil gain, and costs
participation where pay was concentrated on a few pledged DReps.** *Holds; confirmed in
other designs in R2.*
- Evidence (R1, `central`, by counted power against flat, paired net benefit):
  `skip_top20_delegators`: +1.6 DReps, Sybil 0% against 34%, participation −0.2 points
  (not meaningful), net benefit +5.3M ± 0.2M ADA a year. With a 10,000 ADA minimum
  pledge: +1.1 DReps, participation −0.95 points, net benefit +0.3M ± 0.2M; it became the
  top design. A plain 2× pledge soft cap with half to delegators: +1.5 DReps,
  +1.7M ± 0.2M. Backing rises in each, by less than the meaningful 0.2 points.
- Evidence (R2, the same comparison in two more designs): `haircut_top20_delegators`
  +2.8 DReps, +4.5M ± 0.2M; `delegators_not_top20` with a 2× pledge soft cap +1.0 DReps,
  Sybil 2% against 20%, +2.9M ± 0.2M. When the search may choose (R2), 10 of its 14 new
  finalists use pots by counted power or its square root. R3: in the pledge contest
  with half to delegators, a flat yield instead of pots −2.1M ± 0.15M.
- Why: an ADA delegated to a DRep with more pledge per ADA then earns more, so delegators
  move to pledge-backed DReps, which are mostly not the largest. Under a flat yield all
  pledged DReps pay the same, and the minimum-pledge design drew more delegation to its
  22 DReps (`yield_only` +7.9 points of participation against +5.3).

**L10. Tying pay to pledge raises pledge backing only by tenths of a point, unless DReps
can afford more.** *Holds in `central`; contradicted in `high` (R3).*
- Evidence (R1, `central`): `pledge_soft_cap_2x_delegators_by_power` +0.8 points,
  `pledge_soft_cap_skip20` +0.6, the skip-the-largest delegator designs +0.2 to +0.4;
  designs without a pledge soft cap about 0. R3: the pledge contests reach +1.2 in
  `central` but about +6 in `high` (L17).
- Why: little pledge stands behind votes today; DReps add only part of what is missing,
  and only while it pays (`pledge_response`, `pledge_min_return`). Assumed reaction.

**L14. The tighter the pledge limit on pay, the better, down to 1×.** *Holds; widened from
delegator pay to all pay in R3.*
- Evidence (R2, `skip_top20_delegators_min_pledge_by_power` at 1× / 2× / 5× / 10× pledge
  leverage, `central`): backing +0.45 / +0.35 / +0.21 / +0.10 points; DReps and
  participation about the same. Net benefit against 2×: +0.35M ± 0.18M, 0, −0.39M ± 0.17M,
  −1.41M ± 0.20M ADA a year. 1× also has the smallest shortfall in any scenario.
- Evidence (R3, `pledge_contest`, the top 100 at 1× / 2× / 5× / 10× / 100× / no pledge
  limit): backing +0.75 / +0.63 / +0.54 / +0.49 / +0.17 / 0 points; net benefit +1.6 /
  +1.3 / +0.8 / −2.5 / −8.0 / −8.6M ADA a year (2× against 1×: −0.34M ± 0.08M). The same
  order with 50, 200 or all DReps competing, and with delegators.
- Why: the looser the limit, the less an extra pledged ADA adds to the DRep's share (and
  its delegators' pot), so the less pledge pays (`pledge_response`). Below 1× the split is
  the same as at 1×: pledge is part of voting power, so at L = 1 every DRep is already
  paid by its pledge alone.

**L42. Making pledge wait before it counts lowers net benefit wherever pay depends on
pledge, the more the longer the wait; it pays fewer DReps more each, but no fewer
delegators, and backing falls.** *Holds (R10); rests on the reactions that bring new
pledge, so it costs most where they are strong.*
- Evidence (R10, holdout seeds, paired against the same design with no wait, waits of 1 /
  3 / 18 / 36 epochs, M ADA a year): `skip_top30_min_pledge_flat_1x_not_top50` −0.38 ±
  0.20 / −0.82 ± 0.21 / −5.32 ± 0.23 / −10.57 ± 0.27 (at 36: `low` −1.54, `central`
  −9.57, `high` −20.59); by counted power −0.35 / −0.85 / −3.46 / −6.90; the 2× soft cap
  `skip_top20_delegators` −0.11 / −0.29 / −2.00 / −3.46; `pledge_contest_delegators_skip20`
  −0.01 / −0.36 / −4.27 / −8.09; `pledge_contest_rate5` −0.05 / −0.14 / −2.51 / −6.00, all
  in `high`. A minimum pledge alone that pays the 100 largest
  (`top100_delegators_not_top20_min_pledge`): no change at any wait (within ±0.06M).
- Without the minimum pledge, with pots by counted power (L44, ad hoc), a 36-epoch wait
  costs nothing measurable in `low` and `central` (−0.24M ± 0.33M, −0.15M ± 0.47M) and
  −7.27M ± 0.54M in `high`. The ranking's mean over the three scenarios is mostly `high`:
  in R10, 78% of the top ten's score.
- Ad hoc (seeds 0–19, 72 epochs with twice the budget, the same pay a year): the flat
  leader loses −1.4M a year to an 18-epoch wait and −5.4M to a 36-epoch one, against −4.8M
  and −10.2M over 36 epochs. Most of the cost over six months is that waiting pledge counts
  only near the end.
- What it does (`central`, the flat leader, no wait / 1 / 3 / 18 / 36): DReps paid a round
  59 / 58 / 55 / 39 / 30, each paid DRep's own part 470 / 481 / 502 / 711 / 940 ADA a
  round; delegating accounts paid 39k / 41k / 41k / 43k / 41k; DReps holding two thirds
  +12.9 / +12.7 / +12.4 / +9.6 / +7.0; backing +0.18 / +0.17 / +0.12 / −0.08 / −0.19
  points, below paying nothing at 18 and 36.
- Exception: `pledge_contest_rate5` pays 5% a year on pledge, the central DReps' hurdle,
  so any wait at all stops every top-up: participation +1.74 → +0.49 points, the pot
  spent 0.67M → 0.25M over the programme. (A rate at the hurdle is a knife edge, not a
  trend.)
- The search (R10) chose a wait in 82 of the 320 candidates that read pledge and 25 of
  195 finalists; the best, `g7_19` (+15.1M, 10th), has a 36-epoch wait and no minimum
  pledge (L44).
- Why: what waits is pledge added during the programme, by DReps topping up and by new
  DReps' own ADA; pledge in place at the start counts at once (`METHODS.md`, "Pledge").
  New DReps with 10,000 ADA of their own, registering at the usual rate (under a minimum,
  the registration response hardly moves: a newcomer of typical size is below it), are
  much of what the leaders pay, and the smaller DReps delegators move to; with a wait, fewer of them are paid during the
  programme, the same pot goes to fewer DReps, mostly those pledged before it began, and
  top-ups pay later, so fewer are made. Where few react (`low`), little would have been
  added anyway. Nothing in the model makes pledge held longer worth more than new pledge,
  so the wait has nothing to gain on the ranked axes.

**L44. With delegator pots by counted power, a minimum pledge protects against nothing and
costs where reactions are weak.** *Holds (ad hoc, R10); not yet a named design.*
- Evidence (ad hoc, seeds 0–99, mean of `low`, `central`, `high`): leaving the 10,000 ADA
  minimum out of `skip_top30_min_pledge_by_power_1x_not_top50` adds +1.65M ± 0.26M a year
  (`low` +3.22 ± 0.43, `central` +1.58 ± 0.46, `high` +0.15 ± 0.38), and +0.71M ± 0.34M
  over the flat leader (`low` +3.43, `central` +1.22, `high` −2.52). DReps paid a round:
  96 against 62 in `central`, 88 against 31 in `low`; DReps holding two thirds in `low`
  +7.1 against +4.8. Sybil gain 0.1% against 2.3%. With a flat yield, leaving it out
  loses −3.75M ± 0.34M and the Sybil gain is 54% (L3).
- With an 18-epoch wait (L42, L43) it is level with the flat leader (+0.33M ± 0.36M;
  `low` +3.28, `central` +1.74, `high` −4.02), at −0.38M ± 0.26M against no wait. The
  splitting newcomer takes 16.0% of the pay and holds 7.8% of voting power (as far split
  as it may from the start), against 23.0% and 14.0% under the flat leader. With a 36-epoch
  wait: +15.0M (−2.55M ± 0.25M against no wait, nearly all in `high`) and nothing for the
  newcomer in the programme. The search's `g7_19` is this design with that wait.
- Why: since R8 a design that skips 30 pays at least 30 (L39). With the minimum, about 31
  are paid with weak reactions, so the floor brings back the largest that qualify;
  without it, every DRep with any pledge qualifies, and pots by counted power keep each
  DRep's pay in proportion to its pledge, so splitting gains nothing. Under a flat yield
  the minimum is what makes splitting cost pledge (L3, L8).

## The pledge contest

The paid DReps share the whole pot by voting power counted up to their pledge (L = 1: by
pledge), so they compete for it with their own ADA. `pledge_contest` pays the 100 largest;
`pledge_contest_delegators` gives half to their delegators in pots by the same counted
power.

**L17. Paying by pledge buys skin in the game more cheaply than any other rule tried, and
the cheapest contest buys the most per ADA.** *Holds; the size rests on wealth assumptions.*
- Evidence (R3, `central`): `pledge_contest` doubles backing, 0.71% to 1.46% of voting
  power (+0.75 points, about 40M ADA more pledge behind votes), for 10.1M ADA a year; the
  R2 leader `skip_top20_min_pledge_by_power_1x` adds +0.45. Of the 25 budget-funded designs
  that buy the most backing per ADA, 22 are contests (the other 3 pay delegators by pledge). Backing
  stops growing with money: 1M / 2.5M / 5M / 10M budgets add +0.50 / +0.73 / +0.75 /
  +0.75 points, so 2.5 / 1.4 / 0.7 / 0.4 points per 10M ADA a year; paid by a 10,000 ADA
  proposer fee (0.9M a year, hard fork), 4.2. In `high` the contests add about 6 points,
  more than any other design. All of it comes from `pledge_only` (+0.73). R4: a pot that
  grows with pledge buys more per ADA still (`pledge_contest_rate5`, 2.8 per 10M; L24), and
  the size does rest on wealth: `central_poor` +0.18, `central_rich` +3.53 (L28).
- Why: the pot is shared, so a pledged ADA earns the pot over all pledge, a very high
  return today (12M ADA of traced pledge). DReps add pledge until what they can afford
  stops them (`pledge_wealth_multiple`, `untraced_wealth_share`), and more money cannot
  buy past that. The order of designs should survive other wealth assumptions; the
  points will not.

**L18. In a pledge contest, limiting who may compete saves nothing and shuts out small
pledged DReps.** *Holds.*
- Evidence (R3, L = 1, the 25 / 50 / 100 / 200 / 400 largest / all): net benefit −2.9 /
  +0.4 / +1.6 / +2.1 / +2.1 / +2.2M ADA a year; backing +0.41 / +0.61 / +0.75 / +0.82 /
  +0.83 / +0.83 points; DReps −3.1 / −2.0 / −1.6 / −1.4 / −1.4 / −1.4. The cost is the
  whole pot in every case, and the Sybil gain at most 1% (0% with everyone). The same
  order at 2× and 10×. Other limits: 0.5% of all power to compete −0.7M; a 70% vote-rate
  gate −1.1M ± 0.2M; roll-down within the top 100, which reaches further down, +0.4M ± 0.1M.
- Why: pay by pledge is already Sybil-proof (pledge split across DReps adds to no more),
  so a limit buys no protection. The 100th DRep holds about 1M ADA, which leaves out
  small self-funded DReps whose pledge is a large part of their power.

**L19. Pledge works as a share of the pot, not as an entry ticket.** *Holds; partly by
model assumption.*
- Evidence (R3): `pledge_contest` against the same top 100 paid by voting power
  (`top_m_proportional`) +10.2M ± 0.15M ADA a year: backing +0.75 against 0, DReps −1.6
  against −2.1. Against the top 100 with a 10,000 ADA minimum pledge (`top100_min_pledge`)
  +12.0M ± 0.2M; the minimum adds no backing and only +1.7 points of participation, as
  most of the top 100 are left out.
- Why: under a share every extra pledged ADA earns more; under a ticket nothing past the
  minimum does. The model also takes a DRep below a minimum to stay below it (`METHODS.md`,
  "Topping up pledge"), so a ticket buys no new pledge by assumption.

**L20. Paying by pledge buys little voting from the largest DReps.** *Holds; rests on traced
pledge.*
- Evidence (R3, `voting_only`): `pledge_contest` +1.2 points of participation,
  `top_m_proportional` +4.3. In `central` +4.0 against +4.4: the rest comes from DReps
  that add pledge and then earn.
- Why: the largest DReps have almost no traced pledge (among the top 20, a median under a
  millionth of their voting power), so they earn nothing for voting, and they hold most
  of the ADA. If they declared their own ADA in a pilot this would change (`METHODS.md`,
  "What the chain cannot show").

**L21. Skipping the largest DReps pays only together with delegator pay.** *Holds.*
- Evidence (R3): skipping the 20 largest in the contest without delegators −1.4M ± 0.2M
  ADA a year (DReps +2.4 against −1.6, participation +1.5 against +4.0 points); with half
  to delegators +5.5M ± 0.2M (DReps +5.5, the best contest design,
  `pledge_contest_delegators_skip20`). Leaving out only the delegators of the 20 largest,
  who are still paid themselves, +2.2M ± 0.15M. Every R1/R2 leader skips the top 20 and
  pays delegators; `pledge_soft_cap_skip20`, without delegators, +0.7M.
- Why: a skipped DRep loses its pay and votes less, but only delegators react to yield.
  With delegator pay, the delegators of the largest move to paid DReps (`yield_only`).
- R6: the more are skipped, the more it buys, up to 100 (L33). R8: under the rule that a
  design pays at least as many as it skips, only up to about 50 (L39).

**L22. Capping counted power per DRep, against one large pledge taking the pot, costs a lot
in the model.** *Holds; R4 models the threat (L23): the cap stops it, but the score does not
count the harm.*
- Evidence (R3): counting at most 1M ADA per DRep −7.4M ± 0.2M ADA a year against the
  uncapped contest (backing +0.21 against +0.75); at most 5M about −4.4M (+0.50).
  Requiring 10 delegators instead costs nothing (+0.04M ± 0.06M).
- Why: a cap removes pay for pledge beyond it, the very thing that buys backing. The
  model has no newcomer who self-delegates a fortune to win the pot, which is what a cap
  or a delegator minimum would guard against; whether either is worth it cannot be
  judged until that is modelled.
- R4 (`central_whale`): counting at most 1M ADA per DRep holds a newcomer with 100M ADA to
  7% of the pay (51% uncapped), and 7% again with a 1% hurdle; 5M to 15%. Requiring 10
  delegators stops nothing (51%): the newcomer holds its ADA in as many accounts as it
  needs. By the ranking values its ADA is backing like any other, so the newcomer raises
  the uncapped contest's `central` score (−4.9M to −0.9M) and the cap still costs.
- R5 (`central_whale_split`): a newcomer that splits over up to 20 DReps gets past both
  caps: 59% of the pay at 1M (19 DReps), 73% at 5M (L30).

## A wealthy newcomer, and a pot that grows with pledge

`central_whale` adds a newcomer with 100M ADA that each epoch self-delegates whatever part
of it earns most over 5% a year and the cost of voting (`METHODS.md`, "What is assumed").
`pledge_rate` caps each round's pot at a yearly rate on the pledge behind paid votes, up to
the budget. An ad hoc check (30 seeds) put every hurdle, DReps' and the newcomer's, at 1%.

**L23. A wealthy newcomer takes about half of a pot paid by pledge, more when the pot is
large against the pledge already there.** *Holds; the harm is not on the axes.*
- Evidence (R4, `central_whale`): `pledge_contest` 51% of the pay for 50M ADA
  self-delegated (0.9% of voting power). The 25 / 50 / 100 / 200 largest / all competing:
  67 / 57 / 51 / 48 / 46%. Budgets of 1M / 2.5M / 5M / 10M: 8 / 36 / 51 / 65% (all 100M
  at 10M). Leverage 1× / 2× / 5× / 10×: 51 / 40 / 12 / 4%. Without any pledge rule at most
  5% (mean 0.2% over 41 designs). DReps' own pledge hardly changes (+0.71 points against
  +0.75 without it). With a 1% hurdle: `pledge_contest` 66% for all 100M, the 1M contest
  52%.
- Why: a contest pays a pledge W out of others' S a share W/(S+W) of the pot P; the best
  W for a newcomer with hurdle h is √(PS/h) − S, for a share of 1 − √(hS/P). It stays out
  only once others' pledge reaches P/h: about 200M ADA for 10M a year at 5%, against about
  40M in `central`. Self-delegating ADA one already holds locks nothing, so a holder's
  hurdle may be far below 5%.
- Not on the axes: the newcomer's ADA counts as backing and its DRep is one more
  mid-sized one, so by the ranking values it *raises* a contest's score (`pledge_contest`
  −4.9M to −0.9M in `central`). Whether one actor taking half the pay for about 1% of the
  voting power is acceptable is a judgement the score does not make.
- R5 (`central_whale_idle`, hurdle 1%): `pledge_contest` 68% for all 100M, the 1M contest
  61% for 50M, `pledge_contest_5x` 45% for 98M. Over the 136 paid pilot-testable designs
  (fee variants left out) it takes 10% or more under 49 at a 5% hurdle and 70 at 1%.

**L24. A pot that grows with pledge spends only what DReps respond to, which removes the
contest's loss when reactions are weak.** *Holds with an exception; the size rests on the
hurdle.*
- Evidence (R4): `pledge_contest_rate5` against `pledge_contest` +4.46M ± 0.15M ADA a year,
  `rate10` +4.59M ± 0.12M, `pledge_contest_all_rate5` against `pledge_contest_all` +3.95M ±
  0.16M, `pledge_contest_delegators_rate10` against `pledge_contest_delegators` +2.75M ±
  0.20M; `rate5` against the 1M contest +3.33M ± 0.12M. By scenario, `rate5` against the
  plain contest: `low` −0.2M (it spends 0.4M a year and buys nothing) against −8.8M;
  `central` +0.38 points of backing for 1.4M (2.8 points per 10M ADA a year, the most of
  any budget-funded design); `high` the full 10.1M and +5.92 points, as the contest. Of the
  search's 12 new finalists, 5 use a rate (10% or 20%).
- Exception: on the leader (`skip_top20_min_pledge_by_power_1x`), whose pay goes mostly to
  delegators and DReps with little pledge, a 10% rate −4.18M ± 0.22M.
- Why: below the budget, the pot is the rate times the pledge behind paid votes, so it
  stays small until DReps add pledge. A DRep adds pledge when the return is at least
  `pledge_min_return`, and in the model that test is a threshold: `rate2` buys nothing in
  `central` (hurdle 5%), `rate5` pays exactly the hurdle and buys +0.38. The rate that works
  is the one just above what DReps want, which a pilot would have to find.

**L25. A pot that grows with pledge keeps a wealthy newcomer out only while its rate is
below the newcomer's hurdle.** *Holds.*
- Evidence (R4, `central_whale`, hurdle 5%): `pledge_contest_rate2` and `rate5` 0% of the
  pay; `rate10` 64% (67M self-delegated), `rate20` 55%, `rate50` 52%, against 51% for the
  plain contest. With a 1% hurdle: `rate2` 72% and `rate5` 70%, each with all 100M.
- Why: below the budget every pledged ADA earns the rate, the newcomer's included, and its
  pledge grows the pot. It is a yield, not a prize that shrinks as the newcomer adds more:
  above its hurdle the newcomer adds all it can until the pot reaches the budget, and then
  it is a contest (L23). A rate low enough to keep it out also keeps out DReps with the
  same hurdle, and a holder of idle ADA likely has the lower one.
- R5 (`central_whale_idle`): `rate2` 91% and `rate5` 78% of the pay, each for all 100M.

**L26. Skipping the largest DReps holds a single wealthy newcomer to a few percent, when
delegators follow pay.** *Holds for one identity; a newcomer that splits gets past it (L30).*
- Evidence (R4, `central_whale`): with delegator pay, `skip_top20_min_pledge_by_power_1x`
  2.2%, `pledge_contest_delegators_skip20` 3.3%, the search's `g10_5` 6% (50 seeds); with a
  1% hurdle 2.6%, 4.0% and 7.0%. Without delegator pay, `pledge_contest_skip20` 41% and
  `pledge_soft_cap_skip20` 37%; skipping 10, `pledge_contest_skip10` 53%.
- Why: its pay draws delegation, 76M to 120M ADA in a traced run under the skip-20 designs
  (28M under the plain contest), and more of its own ADA would put it among the 20 largest,
  who are not paid. A DRep cannot refuse delegation. Several DReps, each below the line,
  would escape it: splitting is measured on the Sybil axis, not here.

**L27. The best contest settings do not add up.** *Holds.*
- Evidence (R4): everyone competing with a fifth to delegators against
  `pledge_contest_delegators` +2.13M ± 0.19M, as R3's parts suggest. But with the 20
  largest skipped, a fifth to delegators −2.55M ± 0.18M (`pledge_contest_delegators_skip20_20`
  against `pledge_contest_delegators_skip20`), −2.19M ± 0.16M with everyone competing too;
  everyone competing +0.31M ± 0.17M; 2.5M instead of 5M −0.30M ± 0.18M. The best combination
  (`pledge_contest_delegators_all_skip20`, +6.1M) is still −1.56M ± 0.25M behind the
  leader. The search's `g10_5` (the top 100 after skipping 20, half to delegators, a 20%
  rate) ties the leader (−0.31M ± 0.24M) and beats `pledge_contest_delegators_skip20` by
  +1.56M ± 0.19M.
- Why: skipping the largest pays only through delegators moving (L21), so a smaller
  delegator share undoes it; a fifth is best only when nobody is skipped.

**L29. Letting DReps take back pledge that stops paying changes results only where pledge
outgrows what the pot pays.** *Holds.*
- Evidence (R5 against R4, the 128 designs with a pledge rule): backing in `central`
  −0.009 points on average (at most −0.07, `pledge_contest_fee_10k`); in `low` nothing; in
  `high` −0.15 on average and up to −0.81 (`pledge_contest_1m`, −3.5M ADA a year of net
  benefit); `central_rich` −0.08, up to −0.59 (`pledge_contest_rate10`). With the newcomer
  in the contest, DReps' own backing is +0.71 points in both runs (+0.75 without it).
- Why: a DRep takes pledge back only once its part earns less than its hurdle. In `central`
  the contest still pays well above 5% on DReps' pledge even with a newcomer taking half;
  only when strong reactions or rich DReps pile in does the return fall below it, most in
  the 1M contest and the pots that grow with pledge.

**L30. A newcomer that can run many DReps gets past every per-DRep limit tried; only rules
that pay nothing for pledge or for being one more DRep keep it out.** *Holds; rests on
cheap identities (a DRep deposit is refundable).*
- Evidence (R5, wanting 1% a year, one DRep → up to 20): the leader
  `skip_top20_min_pledge_by_power_1x` 3% → 26% of the pay (95M ADA over 13 DReps);
  `pledge_contest_delegators_skip20` 4% → 46%; `pledge_contest_skip20` 40% → 77%;
  `pledge_contest_cap1m` 7% → 59%; `pledge_contest_cap5m` 14% → 73%; `pledge_contest_sqrt`
  15% → 48%; `middle_out` 1% → 21% (all 20 DReps); `top_m_equal` 1% → 17%. 0% under
  `proportional`, `capped`, `threshold_k`, `exclude_k_pay_n`, `delegator_flat`,
  `delegators_not_top20`. Mean share over 136 paid pilot-testable designs: 14% (5%, one
  DRep), 25% (1%, one DRep), 35% (1%, split). Among designs worth their cost, the least
  exposed are `exclude_k_pay_n` and `capped_1m` (0%, +0.3M and +0.2M) and the
  `skip_top20_*` family (17% to 36%).
- Why: skipping the largest, caps and square roots all act per DRep, and one actor can be
  any number of DReps, each below the line. Pay by voting power earns a newcomer only its
  share of all power (100M is about 2% of the pot), less than it wants.
- Not tried in the pipeline: counting pledge only as far as others' delegation matches it.
  A prototype kept this newcomer out entirely at a cost of up to 0.12 points of backing,
  but only because the model's newcomer does not campaign; delegating half its ADA from
  accounts it does not declare would undo it (by the formula in L23, about 56% of the
  plain contest's pay instead of 68%).

**L31. Under delegator pay by counted power, a splitting newcomer gathers a voting bloc; a
flat delegator yield does not.** *Holds; rests on delegators chasing yield without seeing
that the DReps are one actor.*
- Evidence (R5, `central_whale_split`): under the leader, others delegate about 1.1B ADA
  to the newcomer's DReps, a bloc of 19% of voting power (traced runs, 4 seeds), and DReps
  holding two thirds fall from +7.1 to +1.4 against unpaid. `pledge_contest_delegators_skip20`
  15%, +5.4 to +0.5; the search's `g10_10` (pots by √power) +8.5 to +1.2 (30 seeds). With a
  flat yield (`skip_top20_delegators_min_pledge`): 6%, +6.1 to +5.2; the plain contest 3%.
  Paired over 100 seeds, the flat design trails the leader by −1.39M ± 0.44M ADA a year in
  `central` and leads it by +1.11M ± 0.50M with the splitting newcomer.
- Why: a pot per DRep by counted power pays each DRep's delegators in proportion to its
  pledge, and the newcomer's DReps carry much pledge and few delegators, so they offer the
  highest yields and movers go to them. A flat yield is the same at every paid DRep, so
  nothing draws movers to the newcomer. Under the contest it pays no delegators.
- R6: the leader with a flat yield (`skip_top20_min_pledge_flat_1x`) trails it by −0.49M ±
  0.21M and holds the splitting newcomer to 4.6% of voting power against 14.7%; DReps
  holding two thirds go +6.2 → +5.3 against +7.1 → +1.4. A cap on yields does not get
  there (L32).

**L32. Capping any DRep's delegator yield at a multiple of the flat yield does worse than a
flat yield, with or without a splitting newcomer.** *Holds.*
- Evidence (R6, the leader `skip_top20_min_pledge_by_power_1x` capped at 5× / 3× / 2× /
  1.5× the flat yield): net benefit +6.9 / +6.5 / +5.7 / +5.3M ADA a year, against +7.5M
  uncapped and +7.1M flat; 2× against flat −1.39M ± 0.22M. DReps holding two thirds in
  `central` +6.6 / +6.3 / +5.3 / +5.2, against +7.1 uncapped and +6.2 flat: a cap in
  between is worse than either end. The splitting newcomer's DReps hold 13.4% / 11.1% /
  8.5% / 7.2% of voting power, against 14.7% uncapped and 4.6% flat. On
  `pledge_contest_delegators_skip20`, 2× −3.81M ± 0.18M, with Sybil gain up from 4% to 13%.
  The search, offered 1.5× to 3×, kept no cap among its finalists.
- Why: at the start, a 2× cap binds on 11 of the 22 paid DReps, those with the most pledge
  for their delegation (median 19% of their power, up to 43× the flat yield): the ones pots
  by counted power reward (L9). What it frees goes mostly to the six largest paid DReps,
  with 84% of the paid power and almost no pledge. So it gives up the uncapped design's
  backing (+0.43 → +0.29 points at 2×) and DReps without reaching the flat yield's
  participation (+4.2 against +5.2 points). The newcomer's DReps still offer yields up to
  the line. In the contest, evening out delegator pay per DRep makes splitting pay (L7).

**L34. Net benefit and a splitting newcomer's bloc rise together with how many of the
largest DReps are skipped; at each number, a flat yield gives the smaller bloc.** *Holds;
tracked beside the ranking, not in it.*
- Evidence (R6, the 153 named pilot-testable designs, fee variants left out: holdout net
  benefit against the newcomer's share of voting power in `central_whale_split`): those no
  other design beats on both are, from the top, skipping 100 with pots by counted power
  (+37.1M, 18.1%); with a flat yield skipping 70 (+32.9M, 14.1%), 50 (+24.8M, 9.8%), 30
  (+13.5M, 5.8%) and 20 (+7.1M, 4.6%); `skip_top20_delegators_min_pledge` (+6.9M, 4.4%);
  `pledge_contest_rate10` and `rate20` (+6.1M and +4.5M, 3.2%); `pledge_contest_1m` (+1.5M,
  1.7%); `exclude_k_pay_n` (+0.3M, 0%). With pots by counted power the bloc is 15% to 18%
  whatever is skipped. In 216 variations around the leader (ad hoc, 20 seeds), the 15 best
  under the splitting newcomer all have a flat yield; skipping 30 beats 20 on average by
  +3.5M in `central` and +1.6M with the newcomer.
- Why: the more are skipped, the higher the yield the newcomer's DReps can offer (L33); with
  pots by counted power its pledge buys them the top yields (L31).
- Not in the ranking: the newcomer's ADA counts as backing there, so scoring this scenario
  would reward being exposed to it.
- R7: with the new designs the front runs `skip_share93_min_pledge_flat_1x_floor10` (+45.5M,
  17.6%), `skip_share88_*_floor10` (+38.8M, 15.1%), `skip_share88_min_pledge_flat_1x`
  (+37.6M, 15.0%), skipping 70 with and without the floor (+35.0M and +32.9M, 14.2% and
  14.1%), 50 with the floor (+25.2M, 9.8%), 30 (+13.5M, 5.8%), then as in R6. Taking the
  larger of the bloc with `central` and `low` reactions, skipping 70 with pots by counted
  power (+28.4M; 16.6% and 15.2%) joins it: with pots by counted power, weak reactions
  shrink the bloc, and with a flat yield they grow it (L36).
- R8, under the rule that a design pays at least as many as it skips: both now peak near
  50 skipped. The front runs skipping 50 with a flat yield (+15.8M, 9.5%), 88% of power
  (+15.0M, 8.8%), skipping 30 (+11.4M, 7.5%), 70 (+9.7M, 7.2%), 93% (+9.6M, 4.8%), 20
  (+7.0M, 4.6%), then as in R6. Skipping 50 by counted power scores the same (+15.7M) with
  nearly twice the bloc (17.8%). The leader is also first with weak reactions (5.4%), so
  the two fronts nearly agree: skipping more than about 50 now lowers both net benefit and
  the bloc, since the floor pays the largest that qualify and the yield falls.
- R9: the front runs `skip_top30_min_pledge_flat_1x_not_top50` (+16.9M, 12.2%),
  `skip_top50_min_pledge_flat_1x_not_top70` (+16.6M, 9.5%), then as in R8 from 88% of power.
  Skipping 50 drops off, beaten on net with the same bloc. The front with weak reactions
  starts with the same two (9.4% and 5.4%).
- R10: pledge that must wait 18 or 36 epochs adds points at the bottom of the front (L43).

**L36. With weak reactions a splitting newcomer takes more of the pay under almost every
design, and where many are skipped with a flat yield it gathers more voting power.**
*Holds for the take; rests on cheap identities, as L30. The voting power part ends in R8: under
the rule that a design pays at least as many as it skips, few DReps paid is no longer
possible.*
- Evidence (R7, `low_whale_split` against `central_whale_split`, the 162 paid
  pilot-testable designs, fee variants left out): it takes more of the pay under 125 and
  less under none; 30% or more under 100 against 79; 43% on average against 33%.
  `pledge_contest` 68% → 86%, `pledge_contest_rate10` 72% → 91%, the leader
  `skip_top20_min_pledge_by_power_1x` 26% → 37%, `skip_top20_min_pledge_flat_1x` 18% → 30%,
  `skip_top100_min_pledge_flat_1x` 9% → 15%. Its DReps' share of voting power falls under
  pots by counted power (the leader 14.7% → 10.2%, `pledge_contest_delegators_skip20`
  12.3% → 6.7%) and rises where many are skipped with a flat yield: skipping 100 19.9% →
  31.9%, where DReps holding two thirds fall to −10.8 against unpaid, and skipping 70
  14.1% → 19.9%.
- Why: with weak reactions other DReps add less pledge and vote less, so a newcomer that
  pledges and votes on everything meets less competition for the same pot; its own hurdle
  (1%) does not change with them. Delegators move less, so under pots by counted power its
  bloc is smaller; but where few DReps qualify below the line, its DReps are a large part
  of those paid, and what movers there are go to them.
- R8 (156 designs): it takes more with weak reactions under 119 and less under none (45%
  on average against 34%), but its share of voting power is smaller (4.0% on average
  against 5.6%). Skipping 100 with a flat yield, 31.9% with weak reactions in R7, is now
  4.0% (2.0% in `central`); skipping 50, 9.5% in `central` → 5.4%; 70, 7.2% → 4.1%. The
  largest blocs with weak reactions are now all under pots by counted power, the largest
  19.2% (`skip_top20_*_10m`). With the floor, the newcomer's DReps are among at least as
  many paid as are skipped.

**L37. A floor on how many DReps are paid stops the pay from going to a handful when many
are skipped, and costs nothing where enough qualify.** *Holds; from R8 every design that
skips has a floor of as many as it skips (L39), and the `*_floor10` designs are gone.*
- Evidence (R7, flat yield, at least 10 paid (`*_floor10`) against none): skipping 100
  +7.68M ± 0.53M ADA a year (`low` +10.6M ± 0.9M, `central` +12.2M ± 1.5M); 70 +2.17M ±
  0.26M (`low` +6.4M ± 0.8M, `central` +0.13M ± 0.17M); 50 +0.42M ± 0.25M. In `low`, DReps
  paid a round 3 → 10 and 5 → 10, and DReps holding two thirds −4.1 → +11.1 and −3.6 →
  +10.7. The splitting newcomer's share of voting power with weak reactions, skipping 100,
  31.9% → 24.2%. With pots by counted power, skipping 100, +0.28M ± 0.30M: no difference.
  Ad hoc (20 seeds): a floor of 5 does about as well as 10, 15 a little worse, and 20
  starts to pay for splitting (Sybil gain 1% to 6%).
- Why: when fewer than 10 qualify below the line, the smallest that qualify among the
  skipped are paid too, mostly DReps that grew past the line by drawing delegators. The pot
  is then shared by at least 10, and movers spread over them instead of piling onto two or
  three.

**L38. Skipping the largest by the share of power they hold beats skipping a fixed number.**
*Contradicted in R8: under the rule that a design pays at least as many as it skips, it
does no better.*
- Evidence (R7): `skip_share93_min_pledge_flat_1x_floor10` (the largest that together hold
  up to 93% of voting power, about 70 DReps today, and at least 10 paid) is first of all
  designs at +45.5M ± 0.65M ADA a year (`low` +15.5M, `high` +72.2M): against skipping 70
  with the same floor +10.49M ± 0.53M, against 100 +3.88M ± 0.63M. At 88% (about 50 today)
  +38.8M, against skipping 50 with the floor +13.61M ± 0.46M and 70 +3.78M ± 0.41M. By
  counted power, 93% against skipping 100 +1.24M ± 0.44M. In `central`, DReps holding two
  thirds +31.4 against +23.9 skipping 70; when DReps are rich (`central_rich`),
  participation +22.0 points and DReps +32.9 against +13.9 and +24.6. The splitting
  newcomer's share of voting power is 17.6% in `central` and 22.4% with weak reactions,
  against 14.2% and 18.9% skipping 70 with the floor.
- Why: as delegators leave the largest DReps, the largest hold less, so it takes more of
  them to make up the share, and the line moves down: pay keeps following the spread
  instead of stopping at a fixed rank. With a fixed number, a DRep that grows into the K
  largest only swaps places with one that drops below.
- Counter-evidence (R8, flat yield): 88% against skipping 50 −0.80M ± 0.26M ADA a year
  (`central` −2.30M ± 0.49M); 93% against 70 −0.09M ± 0.34M, no difference (`central`
  +1.99M, `high` −2.25M). By counted power, 93% against 70 −3.57M ± 0.33M. In `low` every
  pair is within 0.1M: they pay the same DReps.
- Why it breaks: the line moving down skips more DReps, and under the rule the floor rises
  with it, so the extra skipped come back as soon as too few qualify below the line. What
  the share bought in R7, pay still going to the smaller DReps as the largest shrink, the
  floor now gives back to the largest that qualify (L39).

**L43. In a six-month pilot, a wait before pledge counts cuts what a splitting newcomer
takes and the bloc it holds, mostly by leaving too little of the pilot to be paid in;
after the wait it is paid as before.** *Holds (R10); the pipeline understates the newcomer
under pots by counted power, see the ad hoc check.*
- Evidence (R10, `central_whale_split`, no wait / 1 / 3 / 18 / 36): the flat leader, its
  share of the pay 22.6 / 21.8 / 21.1 / 11.5 / 0% and of voting power 12.2 / 12.1 / 11.0 /
  4.7 / 0%; by counted power 22.4 / 21.7 / 19.5 / 2.7 / 0% and 21.8 / 21.2 / 16.4 / 2.4 /
  0%; `pledge_contest_delegators_skip20` 45.6 / 43.6 / 40.1 / 22.7 / 0%;
  `top100_delegators_not_top20_min_pledge` 11.0 / 9.8 / 7.6 / 1.1 / 0%. `low_whale_split`
  runs the same way. Under `pledge_contest_rate5` it takes more with a wait (78% → 90% at
  1), as the DReps' top-ups stop (L42).
- Evidence (ad hoc, 30 seeds, the newcomer as far split as it may, 20 DReps, from the
  start): at an 18-epoch wait, by counted power 16.4% of the pay and 8.7% of voting power
  (3.1% and 2.5% as it chooses), the flat leader 12.6% and 6.1% (11.6% and 4.7%); with no
  wait 23.8% and 22.1%, 23.0% and 14.0%. At 36, nothing either way.
- A newcomer expecting a year more of pay (`central_whale_stays`) still comes: at 18 it
  takes 11.3% (flat) and 7.4% (by counted power) of the pay; at 36 it is paid nothing in
  the programme yet self-delegates 78M and 39M ADA, 1.8% and 0.9% of voting power: with no
  pay, nobody delegates to it.
- Front (L34, R10): by counted power with an 18-epoch wait (+12.5M, 2.4%) and with 36
  (+9.0M, 0%) join it below `skip_share88_min_pledge_flat_1x` (+15.0M, 8.8%), replacing
  everything there. As far split as it may, the 18-epoch point is at 8.7% and no better
  than `skip_share88`; the 36-epoch point stays at 0%, far above the old zero-bloc design
  (`exclude_k_pay_n`, +0.3M).
- Why: in a 36-epoch programme a wait of N leaves at most 36 − N rounds in which the
  newcomer's pledge counts, and none at 36; its 1% hurdle on ADA it holds makes waiting
  cheap, so a wait removes pay inside the pilot, not the reason to come. After the wait it
  is paid as before, so in a scheme that runs on, the protection lasts only as long as the
  wait. Waits of 1 and 3 epochs leave nearly all of it. The model's newcomer picks how many
  DReps to run without foreseeing the delegators its pay draws: with no wait it re-splits
  every six epochs, with one re-splitting restarts the wait, so it can be caught with too
  few DReps among the largest that are skipped, which is why the ad hoc check splits it
  fully from the start.

## Cost and ranking

**L11. With weak reactions to rewards, no design that costs millions a year is worth its
cost at the starting values.** *Holds with exceptions; skipping 30 or more of the largest
DReps broke it (R6, L33), but not under the rule of R8, where a different design is the
exception (L40).*
- Evidence (R1, R2): the leader (`skip_top20_delegators_min_pledge_by_power`) is −1.4M ADA
  a year in `low`, +4.4M in `central`, +19M in `high`; every design costing 1M ADA a year
  or more is negative in `low`.
- Counter-examples: very cheap designs are positive even in `low`: `exclude_k_pay_n`
  (10 ADA a vote, about 0.14M a year) and its proposer-fee versions, and
  `middle_out_fee_10k` (fee-funded, needs a hard fork).
- Counter-examples (R6): skipping 30, 50 or 100 of the largest with a flat yield, +2.9M,
  +14.0M and +4.3M ADA a year in `low`; skipping 100 with pots by counted power +13.6M.
  Concentrating the delegator pot on fewer DReps makes the yield large enough for weak
  reactions too, though from 70 on the pay goes to a few DReps (L33).
- R8: under the rule that a design pays at least as many as it skips, these are negative in
  `low` (skipping 30, 50 and 100 with a flat yield −1.6M, −6.7M and −6.8M). The only ranked
  design costing millions that is positive there is `g10_16`, which skips 20 and leaves out
  the delegators of the 30 largest: +0.87M ± 0.43M. Leaving out the delegators of more of
  the largest makes more designs positive in `low`, by paying a handful (L40).
- R9: with delegators paid through at least as many DReps as have theirs left out, `g10_16`
  of R8 is −0.6M in `low` (ad hoc), and no design costing millions is positive there; only
  `exclude_k_pay_n` and `pledge_contest_rate2`, within their intervals of zero.
- R10: `g7_19` (pots by counted power, no minimum pledge, a 36-epoch wait) is +2.0M in
  `low`, and the same design with no wait +2.1M (ad hoc, L44).
- Ad hoc (R10 model, seeds 0–19, 72 epochs with twice the budget, so the same pay a year):
  in `low` the flat leader `skip_top30_min_pledge_flat_1x_not_top50` is +1.3M against
  −1.4M over 36 epochs, by counted power +3.6M against −1.0M, and without the minimum
  +8.2M against +2.1M. Part of this lesson is the length of the programme: the gains are
  still growing when it ends (DReps holding two thirds +4.3 after 36 epochs, +5.5 after
  72), the cost is not.
- R11 (yield chasing from stake pools): no design costing millions is positive in `low`
  beyond its interval; the floor of 25% of cost leaves 6 that need only CIP-159, all within
  0.1M of zero there (L47).
- R14 (a year): designs paying DReps only from a small budget are positive in `low`:
  `middle_out_0m5` (0.5M ADA a year) +0.76M ± 0.22M, `middle_out_1m` +0.42M ± 0.27M; at 2M
  a year −0.08M ± 0.30M. Still none costing millions is positive there beyond its interval.
- Why: gains scale with the assumed reactions, cost does not.

**L12. Which design leads depends on what an improvement is worth: cheaper designs lead at
low values, 10M designs at high ones.** *Holds.*
- Evidence (R1): halving every value makes paying nothing first under weak and medium
  reactions; doubling them puts 10M designs first.
- Why: net benefit is a straight line in the value of improvements; bigger budgets have
  steeper lines.

**L13. A 5M design is worth its cost only if pay is tied to pledge: a pledge soft cap or a
minimum pledge.** *Holds with exceptions; claim widened in R2.*
- Evidence (R1): 21 designs that need only CIP-159 rank above paying nothing; 19 have a
  pledge soft cap. The plain DRep × delegator grid scores −8M to −12M ADA a year.
  R2: 33 above paying nothing; 30 have a pledge soft cap, and `g2_4` (square root DReps and
  pots, no soft cap) has a 10,000 ADA minimum pledge. R3: the top 50, 100 or 200, or all
  DReps, paid by voting power score −8.5M to −9.1M; paid by pledge (L = 1), +0.4M to
  +2.2M.
- Counter-examples: `exclude_k_pay_n` (10 ADA a vote, about 0.14M a year) and
  `capped_1m` (1M budget): cheap designs can clear the bar without either.
- Why: at the starting values, Sybil gain counts as lost ADA and concentration as a loss;
  tying pay to pledge removes most of both.

**L15. The middle budget is best.** *Holds with exceptions: in R9 a 10M design leads.*
- Evidence (R2, `skip_top20_delegators_min_pledge_by_power` at 2.5M / 5M / 10M over the
  programme): participation +2.4 / +4.2 / +7.4 points and DReps +4.2 / +7.2 / +11.3, so
  gains grow, but less than in proportion to money; net benefit against 5M −1.9M ± 0.2M
  and −1.4M ± 0.2M ADA a year. The 10M version found by the search with 1× leverage (`g3_17`)
  is also below the 5M one (−0.7M ± 0.2M).
- Evidence (R3, `pledge_contest` at 1M / 2.5M / 5M / 10M): net benefit +2.7 / +3.6 / +1.6 /
  −7.8M ADA a year; 2.5M beats 1M by +0.9M ± 0.1M and 5M by +2.0M ± 0.1M.
- Why: net benefit peaks where an extra ADA buys gains worth one ADA; from 2.5M to 5M it
  buys more than that, from 5M to 10M less. With weak reactions the cheapest is least bad
  (−0.6M), with strong ones the largest is best (L12).
- Counter-example (R9): `g7_20`, the search's best design, is
  `skip_top30_min_pledge_by_power_1x_not_top50` at 10M ADA over the programme. It is
  +1.54M ± 0.27M ADA a year above the 5M one (`low` −3.75M, `central` +2.62M, `high`
  +5.75M) and first of all designs, never more than 5.0M behind the best in any scenario.
  Where the pot moves many delegators (L41), the step from 5M to 10M still buys more than it
  costs at the `central` reactions.
- R11: with yield chasing from stake pools, the 10M `g7_14` loses over six months (−2.08M)
  and is first over a year (+4.27M ± 0.51M): the counter-example now holds only for a
  longer programme (L46).
- R14 (a year): it depends on who is paid (L50). Paying DReps only, a middle budget is best:
  `middle_out` at 0.5M / 1M / 2M / 5M / 10M ADA a year +1.85 / +2.05 / +2.12 / −0.27 /
  −5.35M. Paying 80% to delegators, more money keeps paying up to 10M a year and no further:
  the leading design at 1M / 2M / 5M / 10M / 20M +0.54 / +1.10 / +2.81 / +4.26 / +4.27M
  (20M against 10M +0.01M ± 0.54M). Leaving out the delegators of the 70 largest, 20M is
  still ahead (`g5_13` +8.61M against +6.50M; ad hoc, 5M +3.70M and 2M +1.37M).

**L28. The leading design does not depend on what DReps can afford to pledge; the contest
does.** *Holds.*
- Evidence (R4, net benefit from the `central` reactions, with `central_poor` / `central`
  / `central_rich` wealth): `skip_top20_min_pledge_by_power_1x` +6.6 / +5.3 / +5.9M ADA a
  year; `pledge_contest` −8.1 / −4.9 / +6.7M (backing +0.18 / +0.75 / +3.53 points). The
  five best when DReps are poor all skip the top 20 and pay delegators; when they are rich,
  pots that grow with pledge and contests lead (`pledge_contest_rate10` +10.3M). Rank
  correlation of all designs with `central`: 0.96 poor, 0.71 rich.
- Why: the contest buys pledge, which wealth caps (L17); the leader buys DReps and
  participation through delegators moving (L5), which wealth does not touch.

**L16. Buying a lot of decentralisation can outweigh a Sybil gain at the starting values,
but only if reactions are not weak.** *Holds (one design).*
- Evidence (R2): `g10_0` (equal DRep pay, cap 2M, skip top 20, 10,000 ADA minimum pledge,
  80% to delegators in square root pots) gains 28.5% by splitting but adds +11.6 DReps in
  `central` (+21.7 in `high`). Its net benefit ties the 1× leader (+0.07M ± 0.25M) and is
  the highest score, but it is −4.0M a year in `low` against −1.4M.
- Why: the Sybil loss is a fixed share of cost; the decentralisation gain scales with the
  reactions. Choosing between them is a question of how sure one is of the reactions.

**L46. Which designs lead depends on how long the programme runs: DRep pay for voting leads
over six months, delegator pay over a year.** *Holds (R11).*
- Evidence (R11, `central`, six months against 72 epochs, ADA a year): `g1_1` (a pledge
  contest, half the pot equal, at most 10% of pledge a year) +1.10M ± 0.24M against +0.27M
  ± 0.31M, first over six months and 39th over a year; `g19_13` +0.66M against +0.87M;
  the delegator-paying designs of L45 from −0.3M to −2.1M against +2.1M to +4.3M.
- Why: voting reacts to pay within a few epochs and stays where it is; delegators move a
  few at a time and the moves accumulate (L45). A pilot of six months reads the first and
  not the second.
- R14: over the first six months of a year-long programme the same split shows. Designs
  paying DReps only from 1M to 2M a year lead there (`g15_19` +2.01M, `skip_top30_1x_2m`
  +1.29M) and stay in the top 15 over the year; the leading design with 80% to delegators is
  below zero there at every budget (−0.14M to −2.08M), and its versions lead over the year.

**L47. Inside the floor, only designs that pay DReps for voting are left, they are robust to
the rules of behaviour, and they buy little.** *Holds (R11); rests on the voting reaction.*
- Evidence (R11): 16 of 309 ranked designs (6 of 207 that need only CIP-159; most of the
  rest are funded by proposer fees) lose less than 25% of their cost in `low`; none pays
  delegators. On fresh seeds `g1_1` is first in
  `central` (+1.26M) and under every change of the rules of behaviour, but worst rank 5 in
  `low` (−0.05M); with each reaction alone it gains only with voting (+0.71M), and a vote
  costing 200 ADA of effort takes it to +0.09M. `g19_13`: +0.75M, +1.05M with voting
  alone, −0.17M at 200 ADA a vote. `exclude_k_pay_n` (+0.30M, about 0.14M a year) is
  cheap enough to stay within 0.1M of zero in every check.
- Why: with yield chasing at the stake-pool estimate, voting is the one reaction that pays
  within six months at these values; how much effort a considered vote costs decides
  whether it covers the pay, so a trial must measure turnout against pay.
- R12, over a year: two designs that pay delegators are now inside the floor, both with
  pots tied to pledge and so small: `skip_top20_min_pledge_by_power_1x_rate5` (80% to
  delegators, at most 5% of pledge a year) +0.48M with `central` (+0.28M on fresh seeds,
  +1.46M there with `delegator_response` 2) and `pledge_contest_delegators_rate5` +0.23M
  (−0.20M on fresh seeds). The claim holds for every design that pays delegators much.
  On fresh seeds over a year `exclude_k_pay_n` is first in `low`, `central` and under
  every change of the rules of behaviour but two, where it is second (worst rank 2).

**L48. Over a year, designs that pay delegators lose less with weak reactions, but still
about half their cost.** *Holds (R12); rests on the reaction per point of yield.*
- Evidence (R12, `low`, six months against a year, ADA a year, share of cost lost in
  brackets): `skip_top30_by_power_1x_not_top50` −6.90M (68%) against −4.67M (46%);
  `g7_14` −13.3M (66%) against −9.98M (49%); `g12_9` −1.23M (60%) against −0.87M (43%).
  The same designs with `central` over a year: +4.26M, +4.27M, +2.58M; with `high`
  +23.5M, +28.8M, +14.2M. Inside a floor of 25% of cost, 16 of 207 designs that need only
  CIP-159, led by `g19_13` (+0.87M); inside 50%, 30, led by `g7_14` and
  `skip_top30_by_power_1x_not_top50` (+4.3M, the second at half the cost).
- Why: the gains come from delegators moving, which add up over the programme (L45, L46);
  with `low` (0.14 per point) they still add up too slowly to pay for what is spent from the
  first epoch. A floor stated as a share of cost asks less of a cheap design in ADA: `g12_9`
  loses less in `low` (0.87M) than a 25% floor allows `g7_14` to lose (5.1M).
- R13: with the floor at 50% they are inside it and lead: 30 of 207 designs that need only
  CIP-159 are inside. On fresh seeds `g12_9` has the best worst rank (7 of 13, against 9 for
  `skip_top30_by_power_1x_not_top50` and 13 for `g7_14`), because it loses least in `low`
  (−0.97M against −5.16M and −10.26M), and stays +0.86M when a vote costs 200 ADA.
- R14: leaving out the delegators of the 70 largest instead of 50 loses a little less in
  `low` (−4.31M, 43%, against −4.67M) while gaining more (L41). 45 of 97 designs that need
  only CIP-159 are inside the floor; on fresh seeds
  `skip_top30_by_power_1x_not_top70` has the best worst rank of the 12 checked (6 of 13).

**L49. Among the designs inside the floor, leads of a few hundred thousand ADA a year on the
holdout seeds do not survive fresh seeds.** *Holds (R12).*
- Evidence (R12, `central` over a year, holdout against seeds 2,000,000 to 2,000,099):
  `g19_13`, first on the holdout, +0.87M against +0.21M; `pledge_contest_rate2` +0.51M
  against +0.05M; the `pledge_contest_rate5_hold*` designs +0.19M to +0.22M against −0.21M
  to −0.25M; `skip_top20_min_pledge_by_power_1x_rate5` +0.48M against +0.28M. Those that
  held: `g1_1` +0.27M against +0.33M, `exclude_k_pay_n` +0.27M against +0.36M. Each
  interval is about ±0.2M to ±0.3M.
- Why: the ranking picks the best of 300 designs on one set of seeds, so the designs at its
  top are those the seeds happened to favour, and a search finalist was picked twice. The
  order of small gains is read from the fresh seeds, not the holdout.
- R13, fresh seeds over a year: the large leads hold. `skip_top30_by_power_1x_not_top50`
  +4.26M on the holdout against +3.95M ± 0.52M, `g7_14` +4.27M against +3.76M, `g12_9`
  +2.58M against +2.33M ± 0.35M, `pledge_contest_delegators_skip20_rate10` +1.44M against
  +1.13M. The small ones did not: `skip_top20_min_pledge_by_power_2m5` +1.22M against
  +0.73M, `g13_5` +0.49M against −0.15M.
- R14, fresh seeds: every design checked keeps its sign, the first three keep their order
  and the rest swap only with designs within about 0.5M. Ten of the 12 lose 0.2M to 0.65M,
  about one interval (±0.3M to ±0.6M), as if the fresh seeds were harder on paid designs. `g5_13` +8.61M on the holdout against +8.22M,
  `skip_top30_by_power_1x_not_top70` +6.50M against +6.54M,
  `skip_top50_by_power_1x_not_top70` +5.38M against +5.21M, `g15_19` +3.46M against
  +3.27M, `skip_top30_1x_2m` +2.64M against +2.23M,
  `skip_top30_by_power_1x_not_top50_5m` +2.81M against +2.16M. The shortlist now holds
  only designs of +2M or more, so it no longer tests the small leads.

**L50. The more money a programme has, the more of it should go to delegators: pay to DReps
stops buying much at about 2M ADA a year, pay to delegators goes on buying up to 10M or
more.** *Holds (R14); rests on the reaction per point of yield, as L45.*
- Evidence (R14, the leading design's shape: 30 largest skipped, pay by voting power counted
  up to pledge, `central` over a year, ADA a year; share to delegators 80% / 50% / 25% /
  none; * outside the floor):
  - 1M a year: +0.54 / +1.17 / +1.75 / +2.22M; DReps only beat 80% by +1.68M ± 0.28M.
  - 2M a year: +1.10 / +2.40 / +2.58 / +2.64M; DReps only beat 80% by +1.53M ± 0.35M.
  - 5M a year: +2.81 / +3.45* / +2.57* / +1.32*.
  - 10M a year: +4.26 / +3.22* / +0.80* / −2.34*; 80% beats DReps only by +6.60M ± 0.49M.
  - 20M a year: +4.27 / +1.33* / −3.98* / −11.27*.
  With weak reactions every cell from 5M up loses more than half its cost but the 80% one.
  Over the first six months the order is the same at 1M and 2M, and paying 80% to
  delegators is below zero at every budget (L46). `middle_out`, which pays DReps only,
  peaks at 1M to 2M a year (L15).
- Why: a DRep's reaction grows with the log of pay per vote against the effort of voting,
  and its vote rate cannot pass 1, so once votes are well paid more pay to DReps buys little.
  Delegators move by points of yield, which a larger delegator pot raises in proportion, and
  their moves add up over the programme (L45). A small budget is best spent on DReps, a large
  one on delegators; the gains from delegators rest on the reaction no history has measured.
