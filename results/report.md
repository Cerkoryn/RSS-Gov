# RSS-Gov results

Chain data to epoch 666. Default programme: 10,000,000 ADA over 72 epochs. Regenerate with `rss-gov all`; method in `METHODS.md`. Interactive charts: `site/index.html` in this folder.

## The chain today

- 848 DReps hold voting power; 20 of them hold two thirds of it (effective number 30.0).
- 5.42B ADA is delegated to DReps, 10.49B to always-abstain and 0.13B to always-no-confidence.
- 158 governance actions have closed; 30,299 DRep ballots.
- Accounts that funded a DRep's registration or that it declares as its payment address hold 46.3M ADA in total, for 748 of 848 DReps. That backs **0.85%** of DRep voting power: the average vote is cast with about 117 times the voter's pledge.

## How schemes are compared

Every scheme starts from the same chain snapshot, runs on the same random seeds, and pays only for explicit votes (Yes, No and Abstain count alike). Named schemes get the same budget. Each is then measured on one axis per objective family; nothing is folded into a single score.

| family | measure | better | meaningful change | what the number rests on | how a real programme would show it |
|---|---|---|---|---|---|
| Participation | Delegated ADA casting an explicit vote | higher | 1 points | simulated; rests on the voting and yield responses | on chain: votes and delegation each epoch |
| Decentralisation | DReps needed for 2/3 of voting power | higher | 1 | simulated; rests on the yield and reinvestment responses | on chain: DRep voting power each epoch |
| Skin in the game | Voting power backed by the DRep's pledge | higher | 0.2 points | starts from accounts linked on chain; changes rest on the pledge response | needs DReps to declare their accounts and sign for them |
| Reward sustainability | Cost per year (ADA), from a budget or from fees | lower | 0.5 M ADA a year | accounting; exact for a budget, follows the number of actions for a fee | the programme's own books |
| Sybil resistance | Share of the budget gained by splitting one identity | lower | 2 % of budget | exact property of the formula on today's DReps | indirectly: new look-alike DReps and delegation splits |

A change smaller than `meaningful change` counts as no difference even when it is statistically clear. Marks in the tables: ▲ better than unpaid in every response scenario, ▼ worse in every one, △ / ▽ better / worse in some. No mark: no meaningful difference.

## Does the unpaid model reproduce history?

Fitted on epochs 587–626, started from the observed state at epoch 626, and compared with epochs 627–666 (40 runs). **Every gated check passed.**

| metric | observed | simulated | low | high | error | kind | tolerance | result |
|---|---|---|---|---|---|---|---|---|
| tau67 | 22.300 | 22.455 | 21.055 | 23.779 | +0.007 | relative | 0.150 | pass |
| effective_n | 28.317 | 26.061 | 24.086 | 27.991 | -0.080 | relative | 0.150 | pass |
| drep_power (B ADA) | 5.417 | 5.956 | 5.651 | 6.254 | +0.099 | relative | 0.100 | pass |
| abstain (B ADA) | 10.492 | 10.212 | 9.851 | 10.529 | -0.027 | relative | 0.100 | pass |
| dreps | 848.000 | 802.825 | 764.975 | 830.100 | -0.053 | relative | 0.100 | pass |
| turnover | 0.010 | 0.007 | 0.006 | 0.008 | -0.355 | relative | 0.500 | pass |
| turnout | 0.790 | 0.791 | 0.758 | 0.817 | +0.000 | absolute | 0.050 | pass |
| supported_ratified | 0.750 | 0.766 | 0.600 | 1.000 | +0.016 | absolute | 0.150 | pass |
| ratified | 0.500 | 0.696 | 0.532 | 0.850 | +0.196 | absolute |  | context |
| ballots | 172.797 | 197.267 | 183.617 | 207.731 | +0.142 | relative | 0.200 | pass |

`error` is relative unless `kind` says absolute. `context` rows depend on which proposals get submitted, which the model takes from history rather than predicts.

![validation](figures/validation.png)

## How much delegators chase yield: stake pools

The same accounts choose stake pools, which have paid a yield for years. A sample of 11,968 accounts that delegate to DReps (or abstain), followed from epoch 466 to 666: 7,232 moves between pools. *Choice*: a conditional logit of the pool chosen on its expected yield to delegators and its stake (log-weight per point a year, the model's unit); *competitive* keeps only pools paying at least a point, *realised* uses the last 18 epochs' actual return. *Leaving*: how much faster an account leaves a pool per point it pays below the average. 95% intervals resample whole accounts.

| measure | moves or account-epochs | per point of yield a year |
|---|---|---|
| choice of pool (all, expected) | 6,670 | 0.56 (0.46 to 0.67) |
| choice of pool (all, competitive) | 5,803 | 1.68 (0.34 to 4.17) |
| choice of pool (all, realised) | 6,509 | 0.43 (0.26 to 0.66) |
| choice of pool (large, expected) | 2,591 | 0.65 (0.51 to 0.84) |
| choice of pool (small, expected) | 4,079 | 0.55 (0.43 to 0.68) |
| leaving a pool (all) | 1,712,099 | 2.34 (1.87 to 3.25) |
| leaving a pool (large) | 568,744 | 0.92 (0.65 to 1.25) |
| leaving a pool (small) | 1,143,355 | 2.58 (1.83 to 4.81) |

The scenarios assume 0.14 (`low`), 0.28 (`central`), 0.56 (`high`) for both. The pools chosen paid 0.0 to 2.8 points a year (10th to 90th percentile): the estimate holds within that range. Pool delegation is chosen for yield, DRep delegation mostly for other reasons, so for DReps these are likely upper bounds. The scenarios follow the choice of pool (`high` at it, `central` half, `low` a quarter; METHODS.md); the leading designs are also checked with yield chased as readily as delegators leave a pool (`central@leaving_2`).

## What each formula does to today's DReps (no behaviour change)

Exact arithmetic on the current snapshot. `outsider's take` is the share of the budget an outsider gets by bringing 1,000,000 ADA and voting on everything, using as many fake DReps as pays best; the next column is how much of that comes from splitting rather than from simply taking part. `insider split gain` is the most any existing DRep adds by splitting into 2–20 DReps with its delegators following (an upper bound: delegators may not follow). The Sybil axis is the larger of the two splitting gains. `delegators paid` counts the delegating accounts that would be paid anything at all: each gets a CIP-159 direct deposit, however small.

| scheme | rule | DReps paid | largest award / epoch | to 10 largest | outsider's take | of which from splitting | insider split gain | voting power kept | delegators paid |
|---|---|---|---|---|---|---|---|---|---|
| proportional | linear; 10M ADA | 193 | 18,907 | 55% | 0% | 0% | 0% | 100% |  |
| equal | equal; 10M ADA | 193 | 1,030 | 5% | 88% | 87% | 12% | 100% |  |
| sqrt | power^0.5; 10M ADA | 193 | 7,445 | 28% | 5% | 5% | 15% | 100% |  |
| capped | linear, cap 20M; 10M ADA | 193 | 3,181 | 16% | 0% | 0% | 30% | 100% |  |
| middle_out | equal, skip top 10, pay 100; 10M ADA | 100 | 1,862 | 0% | 1% | 0% | 24% | 100% |  |
| activity_gate | linear, gate 70%; 10M ADA | 102 | 20,907 | 54% | 0% | 0% | 0% | 100% |  |
| rationale_bonus | power^0.5, rationale +100%; 10M ADA | 193 | 9,327 | 29% | 6% | 6% | 18% | 100% |  |
| small_drep_floor | power^0.5, min 100k, min 10 delegators; 10M ADA | 126 | 7,791 | 29% | 1% | 0% | 15% | 100% |  |
| delegator_flat | linear, 80% to delegators (flat); 10M ADA | 193 | 3,781 | 55% | 0% | 0% | 0% | 100% | 63,839 |
| delegator_passthrough_sqrt | power^0.5, 80% to delegators (passthrough); 10M ADA | 193 | 1,489 | 28% | 5% | 5% | 15% | 100% | 63,839 |
| pledge_soft_cap | linear, pledge soft cap 1000x; 10M ADA | 180 | 34,765 | 49% | 0% | 0% | 0% | 100% |  |
| pledge_hard_cap | linear, pledge hard cap 1000x; 10M ADA | 180 | 34,765 | 49% | 0% | 0% | 0% | 17% |  |
| top_m_equal | equal, pay 100; 10M ADA | 100 | 1,804 | 9% | 0% | 0% | 23% | 100% |  |
| top_m_proportional | linear, pay 100; 10M ADA | 100 | 19,006 | 55% | 0% | 0% | 0% | 100% |  |
| threshold_k | equal, award cap 1%, min 1.00% of power; 10M ADA | 21 | 1,389 | 43% | 0% | 0% | 4% | 100% |  |
| threshold_k_proportional | linear, min 1.00% of power; 10M ADA | 21 | 23,361 | 68% | 0% | 0% | 0% | 100% |  |
| equal_plus_power | linear, 50% equal; 10M ADA | 193 | 9,968 | 30% | 44% | 44% | 6% | 100% |  |
| exclude_k_pay_n | equal, 10 ADA per vote, skip top 10, pay 200 (roll-down); 10M ADA | 184 | 12 | 0% | 1% | 1% | 0% | 100% |  |
| top_haircut | linear, top 20 at 25%, min 10 delegators, gate 70%; 10M ADA | 80 | 12,619 | 33% | 0% | 0% | 19% | 100% |  |
| top_100_gated | equal, pay 100, gate 70%; 10M ADA | 100 | 1,435 | 6% | 8% | 7% | 19% | 100% |  |
| delegators_first | linear, award cap 10%, gate 70%, 90% to delegators (flat); 10M ADA | 102 | 1,389 | 50% | 0% | 0% | 1% | 100% | 47,097 |
| delegator_count_sqrt | delegators^0.5, award cap 5%; 10M ADA | 190 | 6,944 | 27% | 64% | 59% | 22% | 100% |  |
| pledge_soft_cap_skip20 | linear, skip top 20, pledge soft cap 1x; 10M ADA | 164 | 26,294 | 0% | 12% | 0% | 3% | 100% |  |
| pledge_soft_cap_skip10 | linear, skip top 10, pledge soft cap 2x; 10M ADA | 172 | 19,949 | 0% | 8% | 0% | 3% | 100% |  |
| pledge_soft_cap_capped | linear, cap 5M, pledge soft cap 1x; 10M ADA | 180 | 25,292 | 4% | 12% | 0% | 0% | 100% |  |
| pledge_backed_delegators | linear, cap 5M, 80% to delegators (passthrough), pledge soft cap 1x; 10M ADA | 180 | 5,058 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| skip_top20_delegators | linear, skip top 20, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 10M ADA | 84 | 4,683 | 0% | 3% | 0% | 34% | 100% | 8,433 |
| haircut_top20_delegators | linear, top 20 at 25%, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 10M ADA | 96 | 4,681 | 0% | 3% | 0% | 0% | 100% | 45,017 |
| small_drep_delegators | power^0.5, min 100k, min 10 delegators, 80% to delegators (passthrough), pledge soft cap 1x; 10M ADA | 115 | 2,016 | 6% | 18% | 9% | 8% | 100% | 60,161 |
| delegators_not_top20 | linear, 50% to delegators (flat), not via top 20; 10M ADA | 193 | 9,453 | 55% | 0% | 0% | 19% | 100% | 12,297 |
| top100_delegators_not_top20 | linear, pay 100, 50% to delegators (flat), not via top 20; 10M ADA | 100 | 9,503 | 55% | 0% | 0% | 20% | 100% | 10,553 |
| pledge_contest | linear, pay 100, pledge soft cap 1x; 10M ADA | 91 | 34,729 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_delegators | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 10M ADA | 91 | 17,365 | 5% | 0% | 0% | 1% | 100% | 59,191 |
| skip_top30_by_power_1x_not_top50 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | 79 | 8,822 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_1m | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 1M ADA | 79 | 882 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_2m | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 2M ADA | 79 | 1,764 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_5m | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | 79 | 4,411 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_20m | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 20M ADA | 79 | 17,644 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_50_1m | linear, skip top 30, gate 70%, 50% to delegators (by counted power), not via top 50, pledge soft cap 1x; 1M ADA | 79 | 2,206 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_50_2m | linear, skip top 30, gate 70%, 50% to delegators (by counted power), not via top 50, pledge soft cap 1x; 2M ADA | 79 | 4,411 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_50_5m | linear, skip top 30, gate 70%, 50% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | 79 | 11,028 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_50 | linear, skip top 30, gate 70%, 50% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | 79 | 22,055 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_50_20m | linear, skip top 30, gate 70%, 50% to delegators (by counted power), not via top 50, pledge soft cap 1x; 20M ADA | 79 | 44,110 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_25_1m | linear, skip top 30, gate 70%, 25% to delegators (by counted power), not via top 50, pledge soft cap 1x; 1M ADA | 79 | 3,308 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_25_2m | linear, skip top 30, gate 70%, 25% to delegators (by counted power), not via top 50, pledge soft cap 1x; 2M ADA | 79 | 6,617 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_25_5m | linear, skip top 30, gate 70%, 25% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | 79 | 16,541 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_25 | linear, skip top 30, gate 70%, 25% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | 79 | 33,083 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_25_20m | linear, skip top 30, gate 70%, 25% to delegators (by counted power), not via top 50, pledge soft cap 1x; 20M ADA | 79 | 66,165 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_1x_1m | linear, skip top 30, gate 70%, pledge soft cap 1x; 1M ADA | 79 | 4,411 | 0% | 22% | 0% | 0% | 100% |  |
| skip_top30_1x_2m | linear, skip top 30, gate 70%, pledge soft cap 1x; 2M ADA | 79 | 8,822 | 0% | 22% | 0% | 0% | 100% |  |
| skip_top30_1x_5m | linear, skip top 30, gate 70%, pledge soft cap 1x; 5M ADA | 79 | 22,055 | 0% | 22% | 0% | 0% | 100% |  |
| skip_top30_1x | linear, skip top 30, gate 70%, pledge soft cap 1x; 10M ADA | 79 | 44,110 | 0% | 22% | 0% | 0% | 100% |  |
| skip_top30_1x_20m | linear, skip top 30, gate 70%, pledge soft cap 1x; 20M ADA | 79 | 88,220 | 0% | 22% | 0% | 0% | 100% |  |
| skip_top20_by_power_1x_not_top50 | linear, skip top 20, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | 84 | 7,868 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top50_by_power_1x_not_top70 | linear, skip top 50, gate 70%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 10M ADA | 71 | 9,332 | 0% | 23% | 0% | 0% | 100% | 3,927 |
| skip_top30_by_power_1x | linear, skip top 30, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 10M ADA | 79 | 8,822 | 0% | 22% | 0% | 0% | 100% | 7,408 |
| skip_top30_by_power_1x_not_top70 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 10M ADA | 79 | 8,822 | 0% | 23% | 0% | 0% | 100% | 3,927 |
| skip_top30_flat_1x_not_top50 | linear, skip top 30, gate 70%, 80% to delegators (flat), not via top 50, pledge soft cap 1x; 10M ADA | 79 | 8,822 | 0% | 5% | 0% | 54% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_rate5 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pot at most 5% of pledge a year; 10M ADA | 79 | 157 | 0% | 1% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_rate10 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | 79 | 313 | 0% | 1% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_hold3 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 3 epochs; 10M ADA | 79 | 8,822 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_hold18 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 18 epochs; 10M ADA | 79 | 8,822 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_hold36 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 36 epochs; 10M ADA | 79 | 8,822 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_min_pledge_by_power_1x_not_top50 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | 22 | 7,961 | 0% | 22% | 2% | 0% | 100% | 1,907 |
| pledge_contest_rate2 | linear, pay 100, pledge soft cap 1x, pot at most 2% of pledge a year; 10M ADA | 91 | 367 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_rate5 | linear, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year; 10M ADA | 91 | 917 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_rate10 | linear, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | 91 | 1,834 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_delegators_rate5 | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 5% of pledge a year; 10M ADA | 91 | 458 | 5% | 0% | 0% | 0% | 100% | 59,191 |
| pledge_contest_delegators_skip20 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 10M ADA | 92 | 15,235 | 0% | 14% | 0% | 4% | 100% | 9,791 |
| pledge_contest_delegators_skip20_rate5 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 5% of pledge a year; 10M ADA | 92 | 458 | 0% | 0% | 0% | 0% | 100% | 9,791 |
| pledge_contest_delegators_skip20_rate10 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | 92 | 917 | 0% | 1% | 0% | 0% | 100% | 9,791 |
| middle_out_0m5 | equal, skip top 10, pay 100; 500k ADA | 100 | 93 | 0% | 1% | 0% | 24% | 100% |  |
| middle_out_1m | equal, skip top 10, pay 100; 1M ADA | 100 | 186 | 0% | 1% | 0% | 24% | 100% |  |
| middle_out_2m | equal, skip top 10, pay 100; 2M ADA | 100 | 372 | 0% | 1% | 0% | 24% | 100% |  |
| middle_out_5m | equal, skip top 10, pay 100; 5M ADA | 100 | 931 | 0% | 1% | 0% | 24% | 100% |  |
| capped_1m | linear, cap 20M; 1M ADA | 193 | 318 | 16% | 0% | 0% | 30% | 100% |  |
| top_m_equal_1m | equal, pay 100; 1M ADA | 100 | 180 | 9% | 0% | 0% | 23% | 100% |  |
| top_100_gated_1m | equal, pay 100, gate 70%; 1M ADA | 100 | 143 | 6% | 8% | 7% | 19% | 100% |  |
| pledge_soft_cap_skip20_1m | linear, skip top 20, pledge soft cap 1x; 1M ADA | 164 | 2,629 | 0% | 12% | 0% | 3% | 100% |  |
| pledge_soft_cap_skip10_1m | linear, skip top 10, pledge soft cap 2x; 1M ADA | 172 | 1,995 | 0% | 8% | 0% | 3% | 100% |  |
| pledge_soft_cap_capped_1m | linear, cap 5M, pledge soft cap 1x; 1M ADA | 180 | 2,529 | 4% | 12% | 0% | 0% | 100% |  |
| proportional_fee_10k | linear; 10k ADA proposer fee | 193 | 1,580 | 55% | 0% | 0% | 0% | 100% |  |
| equal_fee_10k | equal; 10k ADA proposer fee | 193 | 86 | 5% | 88% | 87% | 12% | 100% |  |
| sqrt_fee_10k | power^0.5; 10k ADA proposer fee | 193 | 622 | 28% | 5% | 5% | 15% | 100% |  |
| capped_fee_10k | linear, cap 20M; 10k ADA proposer fee | 193 | 266 | 16% | 0% | 0% | 30% | 100% |  |
| middle_out_fee_10k | equal, skip top 10, pay 100; 10k ADA proposer fee | 100 | 156 | 0% | 1% | 0% | 24% | 100% |  |
| activity_gate_fee_10k | linear, gate 70%; 10k ADA proposer fee | 102 | 1,747 | 54% | 0% | 0% | 0% | 100% |  |
| rationale_bonus_fee_10k | power^0.5, rationale +100%; 10k ADA proposer fee | 193 | 779 | 29% | 6% | 6% | 18% | 100% |  |
| small_drep_floor_fee_10k | power^0.5, min 100k, min 10 delegators; 10k ADA proposer fee | 126 | 651 | 29% | 1% | 0% | 15% | 100% |  |
| delegator_flat_fee_10k | linear, 80% to delegators (flat); 10k ADA proposer fee | 193 | 316 | 55% | 0% | 0% | 0% | 100% | 63,839 |
| delegator_passthrough_sqrt_fee_10k | power^0.5, 80% to delegators (passthrough); 10k ADA proposer fee | 193 | 124 | 28% | 5% | 5% | 15% | 100% | 63,839 |
| pledge_soft_cap_fee_10k | linear, pledge soft cap 1000x; 10k ADA proposer fee | 180 | 2,905 | 49% | 0% | 0% | 0% | 100% |  |
| pledge_hard_cap_fee_10k | linear, pledge hard cap 1000x; 10k ADA proposer fee | 180 | 2,905 | 49% | 0% | 0% | 0% | 17% |  |
| top_m_equal_fee_10k | equal, pay 100; 10k ADA proposer fee | 100 | 151 | 9% | 0% | 0% | 23% | 100% |  |
| top_m_proportional_fee_10k | linear, pay 100; 10k ADA proposer fee | 100 | 1,588 | 55% | 0% | 0% | 0% | 100% |  |
| threshold_k_fee_10k | equal, award cap 1%, min 1.00% of power; 10k ADA proposer fee | 21 | 116 | 43% | 0% | 0% | 4% | 100% |  |
| threshold_k_proportional_fee_10k | linear, min 1.00% of power; 10k ADA proposer fee | 21 | 1,952 | 68% | 0% | 0% | 0% | 100% |  |
| equal_plus_power_fee_10k | linear, 50% equal; 10k ADA proposer fee | 193 | 833 | 30% | 44% | 44% | 6% | 100% |  |
| exclude_k_pay_n_fee_10k | equal, 10 ADA per vote, skip top 10, pay 200 (roll-down); 10k ADA proposer fee | 184 | 12 | 0% | 8% | 8% | 2% | 100% |  |
| top_haircut_fee_10k | linear, top 20 at 25%, min 10 delegators, gate 70%; 10k ADA proposer fee | 80 | 1,054 | 33% | 0% | 0% | 19% | 100% |  |
| top_100_gated_fee_10k | equal, pay 100, gate 70%; 10k ADA proposer fee | 100 | 120 | 6% | 8% | 7% | 19% | 100% |  |
| delegators_first_fee_10k | linear, award cap 10%, gate 70%, 90% to delegators (flat); 10k ADA proposer fee | 102 | 116 | 50% | 0% | 0% | 1% | 100% | 47,097 |
| delegator_count_sqrt_fee_10k | delegators^0.5, award cap 5%; 10k ADA proposer fee | 190 | 580 | 27% | 64% | 59% | 22% | 100% |  |
| pledge_soft_cap_skip20_fee_10k | linear, skip top 20, pledge soft cap 1x; 10k ADA proposer fee | 164 | 2,197 | 0% | 12% | 0% | 3% | 100% |  |
| pledge_soft_cap_skip10_fee_10k | linear, skip top 10, pledge soft cap 2x; 10k ADA proposer fee | 172 | 1,667 | 0% | 8% | 0% | 3% | 100% |  |
| pledge_soft_cap_capped_fee_10k | linear, cap 5M, pledge soft cap 1x; 10k ADA proposer fee | 180 | 2,113 | 4% | 12% | 0% | 0% | 100% |  |
| pledge_backed_delegators_fee_10k | linear, cap 5M, 80% to delegators (passthrough), pledge soft cap 1x; 10k ADA proposer fee | 180 | 423 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| skip_top20_delegators_fee_10k | linear, skip top 20, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 10k ADA proposer fee | 84 | 391 | 0% | 3% | 0% | 34% | 100% | 8,433 |
| haircut_top20_delegators_fee_10k | linear, top 20 at 25%, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 10k ADA proposer fee | 96 | 391 | 0% | 3% | 0% | 0% | 100% | 45,017 |
| small_drep_delegators_fee_10k | power^0.5, min 100k, min 10 delegators, 80% to delegators (passthrough), pledge soft cap 1x; 10k ADA proposer fee | 115 | 168 | 6% | 18% | 9% | 8% | 100% | 60,161 |
| delegators_not_top20_fee_10k | linear, 50% to delegators (flat), not via top 20; 10k ADA proposer fee | 193 | 790 | 55% | 0% | 0% | 19% | 100% | 12,297 |
| top100_delegators_not_top20_fee_10k | linear, pay 100, 50% to delegators (flat), not via top 20; 10k ADA proposer fee | 100 | 794 | 55% | 0% | 0% | 20% | 100% | 10,553 |
| pledge_contest_fee_10k | linear, pay 100, pledge soft cap 1x; 10k ADA proposer fee | 91 | 2,902 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_delegators_fee_10k | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 10k ADA proposer fee | 91 | 1,451 | 5% | 0% | 0% | 1% | 100% | 59,191 |

## Scorecard: named schemes at the same budget

100 seeds per scheme and scenario. Unpaid baseline: Delegated ADA casting an explicit vote 24.6 points; DReps needed for 2/3 of voting power 18.5; Voting power backed by the DRep's pledge 0.59 points. Cells are the change against unpaid in the `central` scenario ± 95%; the marks use all of `low`, `central`, `high`.

| scheme | Participation (points) | Decentralisation (DReps) | Skin in the game (points) | Reward sustainability (M ADA a year) | Sybil resistance (% of budget) |
|---|---|---|---|---|---|
| proportional | +4.3 ± 0.1 ▲ | -3.0 ± 0.3 ▼ | -0.01 ± 0.01 | 10.1M | 0% |
| equal | +3.2 ± 0.1 ▲ | +0.3 ± 0.3 | +0.02 ± 0.01 | 10.1M | 87% |
| sqrt | +4.3 ± 0.1 ▲ | -1.5 ± 0.2 ▽ | -0.00 ± 0.01 | 10.1M | 15% |
| capped | +4.3 ± 0.1 ▲ | -0.3 ± 0.2 | -0.00 ± 0.00 | 10.1M | 30% |
| middle_out | +2.5 ± 0.1 ▲ | +3.7 ± 0.3 ▲ | -0.00 ± 0.01 | 10.1M | 24% |
| activity_gate | +4.3 ± 0.1 ▲ | -3.2 ± 0.3 ▼ | -0.01 ± 0.01 | 10.1M | 0% |
| rationale_bonus | +4.3 ± 0.1 ▲ | -1.5 ± 0.2 ▽ | -0.01 ± 0.01 | 10.1M | 18% |
| small_drep_floor | +4.3 ± 0.1 ▲ | -1.9 ± 0.3 ▼ | -0.01 ± 0.01 | 10.1M | 15% |
| delegator_flat | +3.7 ± 0.1 ▲ | -3.2 ± 0.3 ▼ | -0.02 ± 0.01 | 10.1M | 0% |
| delegator_passthrough_sqrt | +3.5 ± 0.1 ▲ | -1.5 ± 0.3 ▽ | -0.00 ± 0.01 | 10.1M | 15% |
| pledge_soft_cap | +3.9 ± 0.1 ▲ | -2.9 ± 0.3 ▽ | +0.01 ± 0.01 | 10.1M | 0% |
| pledge_hard_cap | -16.6 ± 0.2 ▼ | -3.5 ± 0.4 ▼ | +1.22 ± 0.03 ▲ | 10.1M | 0% |
| top_m_equal | +4.1 ± 0.1 ▲ | -0.1 ± 0.2 | -0.00 ± 0.01 | 10.1M | 23% |
| top_m_proportional | +4.2 ± 0.1 ▲ | -3.1 ± 0.3 ▼ | -0.01 ± 0.01 | 10.1M | 0% |
| threshold_k | +3.5 ± 0.1 ▲ | -4.0 ± 0.3 ▼ | -0.01 ± 0.01 | 9.6M | 4% |
| threshold_k_proportional | +3.5 ± 0.1 ▲ | -4.9 ± 0.3 ▼ | -0.02 ± 0.01 | 10.1M | 0% |
| equal_plus_power | +4.1 ± 0.1 ▲ | -2.1 ± 0.3 ▼ | +0.00 ± 0.01 | 10.1M | 44% |
| exclude_k_pay_n | +0.1 ± 0.0 | +0.2 ± 0.2 | +0.01 ± 0.00 | 0.1M | 1% |
| top_haircut | +4.4 ± 0.1 ▲ | -2.0 ± 0.3 ▼ | -0.01 ± 0.01 | 10.1M | 19% |
| top_100_gated | +4.0 ± 0.1 ▲ | -0.1 ± 0.2 | -0.00 ± 0.01 | 10.1M | 19% |
| delegators_first | +3.3 ± 0.1 ▲ | -3.2 ± 0.3 ▼ | -0.03 ± 0.01 | 10.1M | 1% |
| delegator_count_sqrt | +4.1 ± 0.1 ▲ | -1.8 ± 0.2 ▽ | -0.00 ± 0.01 | 10.1M | 59% |
| pledge_soft_cap_skip20 | +1.3 ± 0.1 △ | +4.4 ± 0.3 △ | +0.62 ± 0.02 △ | 10.1M | 3% |
| pledge_soft_cap_skip10 | +2.2 ± 0.1 △ | +2.2 ± 0.3 △ | +0.56 ± 0.01 △ | 10.1M | 3% |
| pledge_soft_cap_capped | +3.6 ± 0.1 △ | -1.0 ± 0.2 ▽ | +0.60 ± 0.01 △ | 10.1M | 0% |
| pledge_backed_delegators | +2.4 ± 0.1 △ | -0.1 ± 0.3 △ | +0.44 ± 0.01 △ | 10.1M | 0% |
| skip_top20_delegators | +2.1 ± 0.1 △ | +4.2 ± 0.3 ▲ | +0.27 ± 0.01 △ | 10.1M | 34% |
| haircut_top20_delegators | +2.4 ± 0.1 △ | -0.7 ± 0.3 △ | +0.39 ± 0.01 △ | 10.1M | 0% |
| small_drep_delegators | +2.9 ± 0.1 △ | -0.5 ± 0.3 | +0.30 ± 0.01 △ | 10.1M | 9% |
| delegators_not_top20 | +4.4 ± 0.1 ▲ | -2.6 ± 0.2 ▼ | -0.03 ± 0.01 | 10.1M | 19% |
| top100_delegators_not_top20 | +4.4 ± 0.1 ▲ | -2.6 ± 0.2 ▼ | -0.04 ± 0.01 | 10.1M | 20% |
| pledge_contest | +3.9 ± 0.1 △ | -2.4 ± 0.3 ▽ | +0.75 ± 0.02 △ | 10.1M | 1% |
| pledge_contest_delegators | +3.7 ± 0.1 △ | -1.8 ± 0.3 ▽ | +0.86 ± 0.02 △ | 10.1M | 1% |

![scorecard](figures/scorecard.png)

### Which assumption each result rests on

Each column switches on one response channel at its central strength and leaves the others off. A scheme whose result comes from one channel stands or falls with that assumption. With every channel off, paying changes nothing (a hard cap on voting power excepted).

Participation: change in Delegated ADA casting an explicit vote (points)

| scheme | voting only | yield only | reinvest only | pledge only | central |
|---|---|---|---|---|---|
| proportional | +4.0 | +0.0 | +0.4 | +0.0 | +4.3 |
| equal | +3.1 | +0.0 | +0.2 | +0.0 | +3.2 |
| sqrt | +4.2 | +0.0 | +0.3 | +0.0 | +4.3 |
| capped | +4.1 | +0.0 | +0.3 | +0.0 | +4.3 |
| middle_out | +2.3 | +0.0 | +0.0 | +0.0 | +2.5 |
| activity_gate | +4.1 | +0.0 | +0.6 | +0.0 | +4.3 |
| rationale_bonus | +4.1 | +0.0 | +0.3 | +0.0 | +4.3 |
| small_drep_floor | +4.1 | +0.0 | +0.3 | +0.0 | +4.3 |
| delegator_flat | +2.9 | +0.4 | +0.3 | +0.0 | +3.7 |
| delegator_passthrough_sqrt | +2.9 | +0.3 | +0.2 | +0.0 | +3.5 |
| pledge_soft_cap | +2.0 | +0.0 | -0.2 | -0.0 | +3.9 |
| pledge_hard_cap | -19.8 | -21.0 | -20.2 | -18.5 | -16.6 |
| top_m_equal | +3.9 | +0.0 | +0.3 | +0.0 | +4.1 |
| top_m_proportional | +4.0 | +0.0 | +0.4 | +0.0 | +4.2 |
| threshold_k | +3.1 | +0.0 | +0.3 | +0.0 | +3.5 |
| threshold_k_proportional | +3.1 | +0.0 | +0.4 | +0.0 | +3.5 |
| equal_plus_power | +3.9 | +0.0 | +0.4 | +0.0 | +4.1 |
| exclude_k_pay_n | +0.2 | +0.0 | -0.0 | +0.0 | +0.1 |
| top_haircut | +4.2 | +0.0 | +0.5 | +0.0 | +4.4 |
| top_100_gated | +3.9 | +0.0 | +0.4 | +0.0 | +4.0 |
| delegators_first | +2.4 | +0.6 | +0.4 | +0.0 | +3.3 |
| delegator_count_sqrt | +3.8 | +0.0 | +0.3 | +0.0 | +4.1 |
| pledge_soft_cap_skip20 | +0.3 | +0.0 | -0.1 | +0.0 | +1.3 |
| pledge_soft_cap_skip10 | +0.5 | +0.0 | -0.1 | +0.1 | +2.2 |
| pledge_soft_cap_capped | +1.1 | +0.0 | -0.1 | +0.1 | +3.6 |
| pledge_backed_delegators | +0.7 | +0.3 | -0.1 | +0.1 | +2.4 |
| skip_top20_delegators | +0.2 | +1.4 | -0.0 | +0.0 | +2.1 |
| haircut_top20_delegators | +0.6 | +0.5 | -0.0 | +0.1 | +2.4 |
| small_drep_delegators | +1.2 | +0.3 | -0.1 | +0.1 | +2.9 |
| delegators_not_top20 | +3.6 | +0.5 | +0.4 | +0.0 | +4.4 |
| top100_delegators_not_top20 | +3.6 | +0.5 | +0.3 | +0.0 | +4.4 |
| pledge_contest | +1.1 | +0.0 | -0.1 | +0.1 | +3.9 |
| pledge_contest_delegators | +1.0 | +0.1 | -0.1 | +0.1 | +3.7 |

Decentralisation: change in DReps needed for 2/3 of voting power (DReps)

| scheme | voting only | yield only | reinvest only | pledge only | central |
|---|---|---|---|---|---|
| proportional | +0.2 | +0.0 | -3.3 | +0.0 | -3.0 |
| equal | +0.6 | +0.0 | -0.5 | +0.0 | +0.3 |
| sqrt | +0.6 | +0.0 | -2.0 | +0.0 | -1.5 |
| capped | +0.6 | +0.0 | -1.1 | +0.0 | -0.3 |
| middle_out | +1.0 | +0.0 | +2.3 | +0.0 | +3.7 |
| activity_gate | +0.2 | +0.0 | -3.6 | +0.0 | -3.2 |
| rationale_bonus | +0.5 | +0.0 | -2.1 | +0.0 | -1.5 |
| small_drep_floor | +0.3 | +0.0 | -2.1 | +0.0 | -1.9 |
| delegator_flat | +0.1 | -0.1 | -2.7 | +0.0 | -3.2 |
| delegator_passthrough_sqrt | +0.2 | +0.3 | -1.7 | +0.0 | -1.5 |
| pledge_soft_cap | +0.1 | +0.0 | -1.6 | -0.0 | -2.9 |
| pledge_hard_cap | -12.4 | -12.6 | -14.0 | -0.4 | -3.5 |
| top_m_equal | +0.5 | +0.0 | -0.8 | +0.0 | -0.1 |
| top_m_proportional | +0.3 | +0.0 | -3.3 | +0.0 | -3.1 |
| threshold_k | -0.4 | +0.0 | -3.8 | +0.0 | -4.0 |
| threshold_k_proportional | -0.5 | +0.0 | -4.7 | +0.0 | -4.9 |
| equal_plus_power | +0.5 | +0.0 | -2.6 | +0.0 | -2.1 |
| exclude_k_pay_n | +0.0 | +0.0 | +0.1 | +0.0 | +0.2 |
| top_haircut | +0.2 | +0.0 | -2.5 | +0.0 | -2.0 |
| top_100_gated | +0.5 | +0.0 | -1.1 | +0.0 | -0.1 |
| delegators_first | -0.1 | -0.2 | -2.5 | +0.0 | -3.2 |
| delegator_count_sqrt | +0.3 | +0.0 | -2.1 | +0.0 | -1.8 |
| pledge_soft_cap_skip20 | +0.2 | +0.0 | +1.4 | +0.2 | +4.4 |
| pledge_soft_cap_skip10 | +0.2 | +0.0 | +1.2 | +0.0 | +2.2 |
| pledge_soft_cap_capped | +0.1 | +0.0 | -0.1 | +0.1 | -1.0 |
| pledge_backed_delegators | -0.1 | +1.4 | +0.1 | +0.1 | -0.1 |
| skip_top20_delegators | +0.1 | +1.8 | +0.7 | +0.2 | +4.2 |
| haircut_top20_delegators | +0.1 | -0.2 | +0.4 | +0.1 | -0.7 |
| small_drep_delegators | +0.1 | +1.2 | -0.0 | +0.1 | -0.5 |
| delegators_not_top20 | +0.0 | +0.9 | -3.2 | +0.0 | -2.6 |
| top100_delegators_not_top20 | +0.1 | +0.9 | -3.2 | +0.0 | -2.6 |
| pledge_contest | +0.0 | +0.0 | -0.4 | +0.0 | -2.4 |
| pledge_contest_delegators | +0.0 | +0.7 | -0.2 | +0.1 | -1.8 |

Skin in the game: change in Voting power backed by the DRep's pledge (points)

| scheme | voting only | yield only | reinvest only | pledge only | central |
|---|---|---|---|---|---|
| proportional | +0.01 | +0.00 | -0.01 | +0.00 | -0.01 |
| equal | +0.02 | +0.00 | -0.00 | +0.00 | +0.02 |
| sqrt | +0.01 | +0.00 | -0.01 | +0.00 | -0.00 |
| capped | +0.01 | +0.00 | -0.01 | +0.00 | -0.00 |
| middle_out | +0.00 | +0.00 | +0.00 | +0.00 | -0.00 |
| activity_gate | +0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| rationale_bonus | +0.01 | +0.00 | -0.01 | +0.00 | -0.01 |
| small_drep_floor | +0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| delegator_flat | +0.00 | -0.01 | -0.00 | +0.00 | -0.02 |
| delegator_passthrough_sqrt | +0.00 | +0.00 | -0.00 | +0.00 | -0.00 |
| pledge_soft_cap | +0.01 | +0.00 | -0.00 | +0.02 | +0.01 |
| pledge_hard_cap | +2.86 | +2.99 | +2.21 | +1.33 | +1.22 |
| top_m_equal | +0.00 | +0.00 | -0.00 | +0.00 | -0.00 |
| top_m_proportional | +0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| threshold_k | +0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| threshold_k_proportional | +0.00 | +0.00 | -0.01 | +0.00 | -0.02 |
| equal_plus_power | +0.02 | +0.00 | -0.00 | +0.00 | +0.00 |
| exclude_k_pay_n | +0.01 | +0.00 | +0.00 | +0.00 | +0.01 |
| top_haircut | +0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| top_100_gated | +0.01 | +0.00 | -0.00 | +0.00 | -0.00 |
| delegators_first | +0.00 | -0.02 | -0.00 | +0.00 | -0.03 |
| delegator_count_sqrt | +0.01 | +0.00 | -0.01 | +0.00 | -0.00 |
| pledge_soft_cap_skip20 | +0.03 | +0.00 | +0.02 | +0.50 | +0.62 |
| pledge_soft_cap_skip10 | +0.03 | +0.00 | +0.02 | +0.45 | +0.56 |
| pledge_soft_cap_capped | +0.03 | +0.00 | +0.02 | +0.55 | +0.60 |
| pledge_backed_delegators | +0.01 | +0.07 | +0.01 | +0.41 | +0.44 |
| skip_top20_delegators | +0.02 | -0.06 | +0.01 | +0.22 | +0.27 |
| haircut_top20_delegators | +0.02 | -0.02 | +0.00 | +0.39 | +0.39 |
| small_drep_delegators | +0.01 | +0.01 | +0.00 | +0.31 | +0.30 |
| delegators_not_top20 | +0.00 | -0.02 | -0.01 | +0.00 | -0.03 |
| top100_delegators_not_top20 | +0.00 | -0.02 | -0.01 | +0.00 | -0.04 |
| pledge_contest | +0.01 | +0.00 | +0.01 | +0.71 | +0.75 |
| pledge_contest_delegators | +0.01 | +0.02 | +0.01 | +0.68 | +0.86 |

### Stress tests

Scenarios outside the ranking, each the reactions of a ranked scenario (named first) with one thing changed.

A wealthy newcomer self-delegates each epoch the part of its ADA that earns the most over the return it wants on that ADA and the cost of voting on everything: `central_whale` 100M ADA wanting 5% a year (1% of the pay or more under 49 of 114 paid designs); `central_whale_idle` 100M ADA wanting 1% a year (1% of the pay or more under 66 of 114 paid designs); `central_whale_split` 100M ADA wanting 1% a year, over as many as 20 DReps (1% of the pay or more under 76 of 114 paid designs); `central_whale_stays` 100M ADA wanting 1% a year, over as many as 20 DReps, expecting 73 more epochs of pay after the programme (1% of the pay or more under 76 of 114 paid designs); `low_whale_split` 100M ADA wanting 1% a year, over as many as 20 DReps (1% of the pay or more under 76 of 114 paid designs). Cells are its share of all that is paid, with the ADA it self-delegates and the DReps it runs, and the share of all voting power its DReps hold, with what others delegate to them; the last columns are the change against unpaid in DReps holding two thirds of the voting power without the newcomer and with it, counting its DReps as one. The 25 designs with the highest net benefit in `central` (from these runs, at the ranking's values; fee variants left out):

| scheme | net benefit, `central` | `central_whale` | `central_whale_idle` | `central_whale_split` | `central_whale_stays` | `low_whale_split` | DReps holding ⅔: `central` → `central_whale_split` | DReps holding ⅔: `central` → `central_whale_stays` | DReps holding ⅔: `low` → `low_whale_split` |
|---|---|---|---|---|---|---|---|---|---|
| skip_top30_by_power_1x_not_top70 | +7.3M | 2% (2M; 1% of power) | 2% (4M; 2% of power) | 28% (57M in 15; 17% of power) | 28% (57M in 15; 17% of power) | 53% (84M in 14; 9% of power) | +9.3 → +0.1 | +9.3 → +0.1 | +3.0 → -0.3 |
| skip_top50_by_power_1x_not_top70 | +5.6M | 1% (1M; 1% of power) | 1% (1M; 1% of power) | 26% (54M in 17; 16% of power) | 26% (54M in 17; 16% of power) | 52% (88M in 16; 9% of power) | +8.5 → +0.5 | +8.5 → +0.5 | +3.1 → -0.5 |
| skip_top30_by_power_1x_not_top50 | +4.7M | 3% (2M; 1% of power) | 3% (4M; 1% of power) | 39% (94M in 18; 16% of power) | 39% (94M in 18; 16% of power) | 60% (96M in 16; 9% of power) | +7.8 → -0.8 | +7.8 → -0.8 | +2.6 → -0.2 |
| skip_top30_by_power_1x_not_top50_20m | +4.6M | 2% (2M; 2% of power) | 2% (2M; 2% of power) | 24% (89M in 18; 23% of power) | 24% (89M in 18; 23% of power) | 43% (95M in 18; 15% of power) | +14.0 → +0.2 | +14.0 → +0.2 | +5.7 → -1.1 |
| skip_top20_by_power_1x_not_top50 | +4.3M | 3% (2M; 2% of power) | 4% (6M; 2% of power) | 39% (95M in 18; 17% of power) | 39% (95M in 18; 17% of power) | 60% (98M in 16; 9% of power) | +7.2 → -0.9 | +7.2 → -0.9 | +2.7 → -0.2 |
| skip_top30_by_power_1x_not_top50_hold3 | +4.2M | 2% (2M; 1% of power) | 2% (4M; 1% of power) | 40% (98M in 20; 15% of power) | 40% (99M in 20; 15% of power) | 58% (100M in 20; 8% of power) | +7.6 → -0.6 | +7.6 → -0.6 | +2.6 → -0.1 |
| skip_top30_min_pledge_by_power_1x_not_top50 | +3.8M | 3% (2M; 2% of power) | 3% (3M; 2% of power) | 38% (91M in 16; 15% of power) | 38% (91M in 16; 15% of power) | 59% (94M in 11; 8% of power) | +7.5 → -0.3 | +7.5 → -0.3 | +2.2 → -0.1 |
| skip_top30_by_power_1x_not_top50_hold18 | +3.6M | 2% (1M; 1% of power) | 2% (4M; 1% of power) | 34% (100M in 20; 10% of power) | 35% (100M in 20; 10% of power) | 46% (100M in 20; 6% of power) | +7.7 → +2.4 | +7.7 → +2.2 | +2.6 → +0.8 |
| skip_top30_by_power_1x_not_top50_50 | +3.4M | 7% (4M; 1% of power) | 7% (4M; 1% of power) | 59% (99M in 18; 13% of power) | 59% (99M in 18; 13% of power) | 75% (98M in 15; 7% of power) | +6.9 → +0.2 | +6.9 → +0.2 | +1.9 → +0.1 |
| skip_top30_by_power_1x_not_top50_50_5m | +3.2M | 11% (4M; 1% of power) | 11% (5M; 1% of power) | 68% (92M in 16; 8% of power) | 68% (92M in 16; 8% of power) | 77% (73M in 12; 4% of power) | +3.8 → +0.3 | +3.8 → +0.3 | +1.1 → +0.3 |
| skip_top30_by_power_1x_not_top50_hold36 | +2.6M | 2% (3M; 1% of power) | 2% (4M; 1% of power) | 23% (95M in 19; 6% of power) | 25% (100M in 20; 6% of power) | 30% (92M in 19; 4% of power) | +7.7 → +5.1 | +7.7 → +5.0 | +2.6 → +1.9 |
| skip_top30_by_power_1x_not_top50_5m | +2.6M | 3% (1M; 1% of power) | 5% (4M; 1% of power) | 54% (96M in 16; 10% of power) | 54% (96M in 16; 10% of power) | 70% (88M in 13; 5% of power) | +3.8 → -0.0 | +3.8 → -0.0 | +1.1 → +0.1 |
| skip_top30_1x_2m | +2.3M | 27% (6M; 1% of power) | 30% (6M; 1% of power) | 67% (35M in 10; 3% of power) | 67% (35M in 10; 3% of power) | 75% (30M in 5; 2% of power) | +2.0 → +1.2 | +2.0 → +1.2 | +0.3 → +0.5 |
| skip_top30_by_power_1x_not_top50_25_2m | +2.3M | 21% (4M; 1% of power) | 26% (8M; 1% of power) | 70% (35M in 15; 3% of power) | 70% (35M in 15; 3% of power) | 76% (32M in 11; 2% of power) | +1.9 → +0.9 | +1.9 → +0.9 | +0.3 → +0.4 |
| skip_top30_by_power_1x_not_top50_25_5m | +2.1M | 18% (5M; 1% of power) | 18% (5M; 1% of power) | 74% (79M in 16; 7% of power) | 74% (79M in 16; 7% of power) | 81% (62M in 12; 4% of power) | +3.4 → +1.0 | +3.4 → +1.0 | +0.8 → +0.5 |
| skip_top30_1x_1m | +2.0M | 15% (2M; 0% of power) | 38% (8M; 1% of power) | 62% (22M in 5; 2% of power) | 62% (22M in 5; 2% of power) | 69% (19M in 3; 1% of power) | +1.4 → +0.9 | +1.4 → +0.9 | +0.2 → +0.3 |
| middle_out_1m | +1.9M | 0% (0M; 0% of power) | 0% (0M; 0% of power) | 0% (0M in 0; 0% of power) | 0% (0M in 0; 0% of power) | 0% (0M in 0; 0% of power) | +1.6 → +1.5 | +1.6 → +1.5 | +0.8 → +0.9 |
| middle_out_2m | +1.9M | 0% (0M; 0% of power) | 1% (1M; 0% of power) | 0% (0M in 0; 0% of power) | 0% (0M in 0; 0% of power) | 0% (0M in 0; 0% of power) | +2.3 → +2.2 | +2.3 → +2.2 | +1.2 → +1.2 |
| skip_top30_by_power_1x_not_top50_50_2m | +1.9M | 15% (2M; 1% of power) | 19% (7M; 1% of power) | 65% (38M in 13; 3% of power) | 65% (38M in 13; 3% of power) | 72% (33M in 12; 2% of power) | +1.7 → +0.8 | +1.7 → +0.8 | +0.5 → +0.7 |
| pledge_soft_cap_skip20_1m | +1.8M | 1% (0M; 0% of power) | 40% (13M; 1% of power) | 53% (24M in 4; 2% of power) | 53% (24M in 4; 2% of power) | 62% (24M in 2; 1% of power) | +1.5 → +1.1 | +1.5 → +1.1 | +0.3 → +0.4 |
| skip_top30_by_power_1x | +1.6M | 2% (1M; 1% of power) | 2% (2M; 1% of power) | 42% (97M in 15; 13% of power) | 42% (97M in 15; 13% of power) | 61% (96M in 12; 8% of power) | +6.1 → -0.2 | +6.1 → -0.2 | +1.9 → -0.1 |
| middle_out_0m5 | +1.5M | 0% (0M; 0% of power) | 0% (0M; 0% of power) | 0% (0M in 0; 0% of power) | 0% (0M in 0; 0% of power) | 0% (0M in 0; 0% of power) | +1.1 → +1.3 | +1.1 → +1.3 | +0.6 → +0.5 |
| skip_top30_by_power_1x_not_top50_25_1m | +1.5M | 18% (2M; 0% of power) | 33% (8M; 1% of power) | 63% (23M in 9; 2% of power) | 63% (23M in 9; 2% of power) | 68% (19M in 6; 1% of power) | +1.2 → +0.7 | +1.2 → +0.7 | +0.2 → +0.3 |
| pledge_soft_cap_skip10_1m | +1.2M | 0% (0M; 0% of power) | 45% (18M; 2% of power) | 47% (20M in 2; 2% of power) | 47% (20M in 2; 2% of power) | 56% (20M in 1; 1% of power) | +0.5 → +0.8 | +0.5 → +0.8 | +0.3 → +0.4 |
| pledge_contest_delegators_skip20_rate10 | +1.2M | 26% (4M; 2% of power) | 26% (4M; 2% of power) | 65% (100M in 17; 12% of power) | 65% (100M in 17; 12% of power) | 78% (99M in 14; 7% of power) | +1.3 → -0.3 | +1.3 → -0.3 | +0.1 → -0.1 |

What DReps can afford to add as pledge: `central_poor` up to 2× their holdings, only what can be traced; `central` up to 5× their holdings, taken as at least 0.1% of their voting power; `central_rich` up to 7× their holdings, taken as at least 1.0% of their voting power. Change in skin in the game against unpaid (points), for the 25 paid designs that raise it most in `central` (fee variants left out):

| scheme | `central_poor` | `central` | `central_rich` |
|---|---|---|---|
| pledge_hard_cap | +2.00 | +1.22 | +1.22 |
| pledge_contest_delegators | +0.29 | +0.86 | +1.58 |
| pledge_contest | +0.18 | +0.75 | +3.32 |
| pledge_contest_rate10 | +0.16 | +0.70 | +3.37 |
| pledge_contest_delegators_skip20 | +0.31 | +0.68 | +1.84 |
| skip_top30_by_power_1x_not_top50_25_20m | +0.30 | +0.65 | +1.62 |
| skip_top30_by_power_1x_not_top50_50_20m | +0.25 | +0.65 | +1.66 |
| pledge_soft_cap_skip20 | +0.29 | +0.62 | +2.42 |
| pledge_soft_cap_capped | +0.20 | +0.60 | +1.39 |
| skip_top30_by_power_1x_not_top50_20m | +0.15 | +0.56 | +1.29 |
| skip_top30_by_power_1x_not_top50_50 | +0.23 | +0.56 | +1.45 |
| pledge_soft_cap_skip10 | +0.21 | +0.56 | +2.95 |
| skip_top30_by_power_1x_not_top50_25 | +0.24 | +0.51 | +1.43 |
| skip_top30_by_power_1x | +0.18 | +0.46 | +0.73 |
| skip_top20_by_power_1x_not_top50 | +0.19 | +0.46 | +0.60 |
| skip_top30_min_pledge_by_power_1x_not_top50 | +0.14 | +0.45 | +0.68 |
| skip_top30_by_power_1x_not_top50 | +0.18 | +0.45 | +0.65 |
| skip_top30_by_power_1x_not_top50_50_5m | +0.20 | +0.45 | +0.89 |
| pledge_backed_delegators | +0.22 | +0.44 | +0.50 |
| skip_top30_1x_20m | +0.21 | +0.42 | +1.41 |
| skip_top30_by_power_1x_not_top50_hold3 | +0.16 | +0.42 | +0.56 |
| skip_top30_by_power_1x_not_top70 | +0.14 | +0.42 | +0.61 |
| skip_top30_by_power_1x_not_top50_25_5m | +0.20 | +0.42 | +1.22 |
| pledge_contest_rate5 | +0.07 | +0.40 | +3.47 |
| skip_top30_1x | +0.18 | +0.40 | +1.34 |

### Variations of named designs

Named designs with a setting changed, `central` scenario; compare each with its named design in the scorecard. The response to a reward is assumed to grow with its logarithm, so a bigger budget buys less than proportionally more.

| scheme | varies | cost a year | cost ÷ treasury | Participation | Decentralisation | ADA a year per point of participation |
|---|---|---|---|---|---|---|
| skip_top30_by_power_1x_not_top50 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50 | 10.1M | 0.73% | +3.0 ± 0.1 | +7.8 ± 0.4 | 3,376,174 |
| skip_top30_by_power_1x_not_top50_1m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 1M ADA | 1.0M | 0.07% | +0.5 ± 0.1 | +0.6 ± 0.3 | 2,161,601 |
| skip_top30_by_power_1x_not_top50_2m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 2M ADA | 2.0M | 0.15% | +0.9 ± 0.1 | +1.4 ± 0.3 | 2,235,067 |
| skip_top30_by_power_1x_not_top50_5m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 5M ADA | 5.1M | 0.36% | +1.9 ± 0.1 | +3.8 ± 0.4 | 2,611,484 |
| skip_top30_by_power_1x_not_top50_20m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 20M ADA | 20.3M | 1.45% | +4.9 ± 0.2 | +14.0 ± 0.4 | 4,169,752 |
| skip_top30_by_power_1x_not_top50_50_1m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 50% to delegators, 1M ADA | 1.0M | 0.07% | +0.4 ± 0.1 | +0.9 ± 0.2 | 2,398,693 |
| skip_top30_by_power_1x_not_top50_50_2m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 50% to delegators, 2M ADA | 2.0M | 0.15% | +0.7 ± 0.1 | +1.7 ± 0.3 | 2,724,120 |
| skip_top30_by_power_1x_not_top50_50_5m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 50% to delegators, 5M ADA | 5.1M | 0.36% | +1.5 ± 0.1 | +3.8 ± 0.3 | 3,320,688 |
| skip_top30_by_power_1x_not_top50_50 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 50% to delegators | 10.1M | 0.73% | +2.4 ± 0.1 | +6.9 ± 0.4 | 4,285,621 |
| skip_top30_by_power_1x_not_top50_50_20m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 50% to delegators, 20M ADA | 20.3M | 1.45% | +3.6 ± 0.1 | +11.9 ± 0.4 | 5,685,386 |
| skip_top30_by_power_1x_not_top50_25_1m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 25% to delegators, 1M ADA | 1.0M | 0.07% | +0.3 ± 0.1 | +1.2 ± 0.2 | 2,955,086 |
| skip_top30_by_power_1x_not_top50_25_2m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 25% to delegators, 2M ADA | 2.0M | 0.15% | +0.6 ± 0.1 | +1.9 ± 0.3 | 3,319,414 |
| skip_top30_by_power_1x_not_top50_25_5m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 25% to delegators, 5M ADA | 5.1M | 0.36% | +1.1 ± 0.1 | +3.4 ± 0.3 | 4,673,087 |
| skip_top30_by_power_1x_not_top50_25 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 25% to delegators | 10.1M | 0.73% | +1.6 ± 0.1 | +5.5 ± 0.3 | 6,286,151 |
| skip_top30_by_power_1x_not_top50_25_20m | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, 25% to delegators, 20M ADA | 20.3M | 1.45% | +2.4 ± 0.1 | +8.9 ± 0.4 | 8,290,309 |
| skip_top30_1x_1m | `skip_top20_delegators`: pledge soft cap 1×, skip 30, 0% to delegators, 1M ADA | 1.0M | 0.07% | +0.3 ± 0.1 | +1.4 ± 0.2 | 3,525,341 |
| skip_top30_1x_2m | `skip_top20_delegators`: pledge soft cap 1×, skip 30, 0% to delegators, 2M ADA | 2.0M | 0.15% | +0.4 ± 0.1 | +2.0 ± 0.2 | 4,746,575 |
| skip_top30_1x_5m | `skip_top20_delegators`: pledge soft cap 1×, skip 30, 0% to delegators, 5M ADA | 5.1M | 0.36% | +0.6 ± 0.0 | +3.1 ± 0.3 | 8,707,149 |
| skip_top30_1x | `skip_top20_delegators`: pledge soft cap 1×, skip 30, 0% to delegators | 10.1M | 0.73% | +0.7 ± 0.0 | +4.1 ± 0.3 | 14,368,407 |
| skip_top30_1x_20m | `skip_top20_delegators`: pledge soft cap 1×, skip 30, 0% to delegators, 20M ADA | 20.3M | 1.45% | +0.8 ± 0.1 | +4.9 ± 0.3 | 24,109,600 |
| skip_top20_by_power_1x_not_top50 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 20, delegators not via top 50 | 10.1M | 0.73% | +3.4 ± 0.2 | +7.2 ± 0.4 | 2,992,587 |
| skip_top50_by_power_1x_not_top70 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 50, delegators not via top 70 | 10.1M | 0.73% | +3.7 ± 0.2 | +8.5 ± 0.4 | 2,737,154 |
| skip_top30_by_power_1x | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30 | 10.1M | 0.73% | +2.1 ± 0.1 | +6.1 ± 0.3 | 4,829,772 |
| skip_top30_by_power_1x_not_top70 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 70 | 10.1M | 0.73% | +4.0 ± 0.2 | +9.3 ± 0.4 | 2,518,830 |
| skip_top30_flat_1x_not_top50 | `skip_top20_delegators`: pledge soft cap 1×, skip 30, delegators not via top 50 | 10.1M | 0.73% | +3.5 ± 0.2 | +7.3 ± 0.4 | 2,918,301 |
| skip_top30_by_power_1x_not_top50_rate5 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pot ≤ 5% of pledge a year | 0.4M | 0.03% | +0.2 ± 0.1 | +0.2 ± 0.2 | 2,291,895 |
| skip_top30_by_power_1x_not_top50_rate10 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pot ≤ 10% of pledge a year | 0.8M | 0.06% | +0.4 ± 0.1 | +0.3 ± 0.3 | 2,147,057 |
| skip_top30_by_power_1x_not_top50_hold3 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 3 epochs | 10.1M | 0.73% | +3.0 ± 0.1 | +7.6 ± 0.4 | 3,336,087 |
| skip_top30_by_power_1x_not_top50_hold18 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 18 epochs | 10.1M | 0.73% | +2.9 ± 0.2 | +7.7 ± 0.4 | 3,474,242 |
| skip_top30_by_power_1x_not_top50_hold36 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 36 epochs | 10.1M | 0.73% | +2.8 ± 0.2 | +7.7 ± 0.4 | 3,593,845 |
| skip_top30_min_pledge_by_power_1x_not_top50 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50 | 10.1M | 0.73% | +2.8 ± 0.1 | +7.5 ± 0.3 | 3,604,256 |
| pledge_contest_rate2 | `pledge_contest`: pot ≤ 2% of pledge a year | 0.2M | 0.01% | +0.3 ± 0.1 | +0.0 ± 0.2 | 659,952 |
| pledge_contest_rate5 | `pledge_contest`: pot ≤ 5% of pledge a year | 1.5M | 0.11% | +1.9 ± 0.1 | -2.1 ± 0.3 | 782,873 |
| pledge_contest_rate10 | `pledge_contest`: pot ≤ 10% of pledge a year | 4.3M | 0.31% | +3.2 ± 0.1 | -2.3 ± 0.3 | 1,343,504 |
| pledge_contest_delegators_rate5 | `pledge_contest_delegators`: pot ≤ 5% of pledge a year | 0.5M | 0.04% | +0.4 ± 0.1 | +0.0 ± 0.2 | 1,385,297 |
| pledge_contest_delegators_skip20 | `pledge_contest_delegators`: skip 20 | 10.1M | 0.73% | +1.6 ± 0.1 | +4.9 ± 0.3 | 6,252,340 |
| pledge_contest_delegators_skip20_rate5 | `pledge_contest_delegators`: skip 20, pot ≤ 5% of pledge a year | 0.5M | 0.04% | +0.1 ± 0.0 | +0.2 ± 0.2 | 5,448,680 |
| pledge_contest_delegators_skip20_rate10 | `pledge_contest_delegators`: skip 20, pot ≤ 10% of pledge a year | 1.6M | 0.11% | +0.4 ± 0.1 | +1.3 ± 0.3 | 4,347,318 |
| middle_out_0m5 | `middle_out`: 500k ADA | 0.5M | 0.04% | +0.8 ± 0.0 | +1.1 ± 0.3 | 617,962 |
| middle_out_1m | `middle_out`: 1M ADA | 1.0M | 0.07% | +1.2 ± 0.1 | +1.6 ± 0.3 | 862,449 |
| middle_out_2m | `middle_out`: 2M ADA | 2.0M | 0.15% | +1.6 ± 0.0 | +2.3 ± 0.3 | 1,292,611 |
| middle_out_5m | `middle_out`: 5M ADA | 5.1M | 0.36% | +2.1 ± 0.0 | +2.9 ± 0.3 | 2,416,600 |
| capped_1m | `capped`: 1M ADA | 1.0M | 0.07% | +2.3 ± 0.1 | -0.4 ± 0.2 | 439,042 |
| top_m_equal_1m | `top_m_equal`: 1M ADA | 1.0M | 0.07% | +2.1 ± 0.1 | -0.1 ± 0.2 | 488,877 |
| top_100_gated_1m | `top_100_gated`: 1M ADA | 1.0M | 0.07% | +2.0 ± 0.0 | -0.1 ± 0.2 | 515,459 |
| pledge_soft_cap_skip20_1m | `pledge_soft_cap_skip20`: 1M ADA | 1.0M | 0.07% | +0.3 ± 0.1 | +1.5 ± 0.2 | 2,908,201 |
| pledge_soft_cap_skip10_1m | `pledge_soft_cap_skip10`: 1M ADA | 1.0M | 0.07% | +0.8 ± 0.1 | +0.5 ± 0.3 | 1,340,239 |
| pledge_soft_cap_capped_1m | `pledge_soft_cap_capped`: 1M ADA | 1.0M | 0.07% | +1.0 ± 0.1 | -0.2 ± 0.3 | 991,478 |

### Paid from a budget or by a proposer fee

Each named design with its budget, and the same rule with no budget, paid instead by a proposer fee kept from every governance action that closes; `central` scenario, change against unpaid. Simulated DReps react to the fee's average flow, so a fee differs from a budget by how much money it brings, how its cost varies with the number of actions, and the hard fork it needs. Median cost a year: 10M budget 10.1M, 10k proposer fee 0.8M.

Participation: change in Delegated ADA casting an explicit vote (points)

| scheme | 10M budget | 10k proposer fee |
|---|---|---|
| proportional | +4.3 | +2.5 |
| equal | +3.2 | +1.1 |
| sqrt | +4.3 | +2.3 |
| capped | +4.3 | +2.1 |
| middle_out | +2.5 | +1.1 |
| activity_gate | +4.3 | +2.6 |
| rationale_bonus | +4.3 | +2.2 |
| small_drep_floor | +4.3 | +2.4 |
| delegator_flat | +3.7 | +1.3 |
| delegator_passthrough_sqrt | +3.5 | +1.0 |
| pledge_soft_cap | +3.9 | +2.1 |
| pledge_hard_cap | -16.6 | -17.2 |
| top_m_equal | +4.1 | +1.9 |
| top_m_proportional | +4.2 | +2.5 |
| threshold_k | +3.5 | +2.1 |
| threshold_k_proportional | +3.5 | +2.3 |
| equal_plus_power | +4.1 | +2.1 |
| exclude_k_pay_n | +0.1 | +0.1 |
| top_haircut | +4.4 | +2.5 |
| top_100_gated | +4.0 | +1.8 |
| delegators_first | +3.3 | +0.9 |
| delegator_count_sqrt | +4.1 | +2.1 |
| pledge_soft_cap_skip20 | +1.3 | +0.3 |
| pledge_soft_cap_skip10 | +2.2 | +0.7 |
| pledge_soft_cap_capped | +3.6 | +0.8 |
| pledge_backed_delegators | +2.4 | +0.2 |
| skip_top20_delegators | +2.1 | +0.2 |
| haircut_top20_delegators | +2.4 | +0.2 |
| small_drep_delegators | +2.9 | +0.3 |
| delegators_not_top20 | +4.4 | +2.0 |
| top100_delegators_not_top20 | +4.4 | +2.0 |
| pledge_contest | +3.9 | +1.7 |
| pledge_contest_delegators | +3.7 | +1.2 |

Decentralisation: change in DReps needed for 2/3 of voting power (DReps)

| scheme | 10M budget | 10k proposer fee |
|---|---|---|
| proportional | -3.0 | -2.4 |
| equal | +0.3 | +0.1 |
| sqrt | -1.5 | -1.4 |
| capped | -0.3 | -0.4 |
| middle_out | +3.7 | +1.5 |
| activity_gate | -3.2 | -2.6 |
| rationale_bonus | -1.5 | -1.4 |
| small_drep_floor | -1.9 | -1.4 |
| delegator_flat | -3.2 | -1.5 |
| delegator_passthrough_sqrt | -1.5 | -0.8 |
| pledge_soft_cap | -2.9 | -2.1 |
| pledge_hard_cap | -3.5 | -2.8 |
| top_m_equal | -0.1 | -0.1 |
| top_m_proportional | -3.1 | -2.4 |
| threshold_k | -4.0 | -2.4 |
| threshold_k_proportional | -4.9 | -3.2 |
| equal_plus_power | -2.1 | -1.7 |
| exclude_k_pay_n | +0.2 | +0.2 |
| top_haircut | -2.0 | -1.4 |
| top_100_gated | -0.1 | -0.1 |
| delegators_first | -3.2 | -1.0 |
| delegator_count_sqrt | -1.8 | -1.5 |
| pledge_soft_cap_skip20 | +4.4 | +1.1 |
| pledge_soft_cap_skip10 | +2.2 | +0.6 |
| pledge_soft_cap_capped | -1.0 | -0.2 |
| pledge_backed_delegators | -0.1 | +0.3 |
| skip_top20_delegators | +4.2 | +0.4 |
| haircut_top20_delegators | -0.7 | +0.1 |
| small_drep_delegators | -0.5 | +0.1 |
| delegators_not_top20 | -2.6 | -1.9 |
| top100_delegators_not_top20 | -2.6 | -1.9 |
| pledge_contest | -2.4 | -1.9 |
| pledge_contest_delegators | -1.8 | -1.3 |

Skin in the game: change in Voting power backed by the DRep's pledge (points)

| scheme | 10M budget | 10k proposer fee |
|---|---|---|
| proportional | -0.01 | -0.01 |
| equal | +0.02 | +0.00 |
| sqrt | -0.00 | -0.00 |
| capped | -0.00 | -0.00 |
| middle_out | -0.00 | +0.00 |
| activity_gate | -0.01 | -0.01 |
| rationale_bonus | -0.01 | -0.00 |
| small_drep_floor | -0.01 | -0.01 |
| delegator_flat | -0.02 | -0.00 |
| delegator_passthrough_sqrt | -0.00 | +0.00 |
| pledge_soft_cap | +0.01 | +0.01 |
| pledge_hard_cap | +1.22 | +1.24 |
| top_m_equal | -0.00 | +0.00 |
| top_m_proportional | -0.01 | -0.00 |
| threshold_k | -0.01 | -0.01 |
| threshold_k_proportional | -0.02 | -0.01 |
| equal_plus_power | +0.00 | -0.00 |
| exclude_k_pay_n | +0.01 | +0.01 |
| top_haircut | -0.01 | -0.01 |
| top_100_gated | -0.00 | +0.00 |
| delegators_first | -0.03 | -0.00 |
| delegator_count_sqrt | -0.00 | -0.00 |
| pledge_soft_cap_skip20 | +0.62 | +0.11 |
| pledge_soft_cap_skip10 | +0.56 | +0.14 |
| pledge_soft_cap_capped | +0.60 | +0.08 |
| pledge_backed_delegators | +0.44 | +0.04 |
| skip_top20_delegators | +0.27 | +0.01 |
| haircut_top20_delegators | +0.39 | +0.02 |
| small_drep_delegators | +0.30 | +0.02 |
| delegators_not_top20 | -0.03 | -0.00 |
| top100_delegators_not_top20 | -0.04 | -0.00 |
| pledge_contest | +0.75 | +0.22 |
| pledge_contest_delegators | +0.86 | +0.18 |

## Search over the scheme family

432 designs simulated over 20 generations, with the budget as one of the searched parameters. The finalists were re-run on 100 seeds the search never saw; all numbers here are from those seeds, averaged over `low`, `central`, `high`. Marks: ▲ better than unpaid in every scenario, ▼ worse in at least one.

- 34 of 98 finalists are unbeaten: no other design is at least as good on all 5 axes.
- Guardrail: no axis other than cost and Sybil resistance may be worse than unpaid in any scenario; those two are exact trade-offs, weighed on the front like the others. **66 of 98 finalists stay inside it.**
- Hypervolume of the front (progress measure, in the units of `axes.scale`): **0.09109** (95% 0.08945–0.09269); unpaid alone 0.00455. The search adds **0.01083** over the named schemes (95% 0.01046–0.01117).

### Shortlist: inside every guardrail and unbeaten

| scheme | rule | Participation | Decentralisation | Skin in the game | Reward sustainability | Sybil resistance |
|---|---|---|---|---|---|---|
| skip_top30_by_power_1x_not_top50_5m | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | +2.2 ± 0.1 ▲ | +4.9 ± 0.3 ▲ | +0.37 ± 0.01 | 5.1M | 0% |
| skip_top30_by_power_1x_not_top50_50 | linear, skip top 30, gate 70%, 50% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | +2.8 ± 0.1 ▲ | +8.2 ± 0.3 ▲ | +1.03 ± 0.02 | 10.1M | 0% |
| skip_top50_by_power_1x_not_top70 | linear, skip top 50, gate 70%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 10M ADA | +4.0 ± 0.2 ▲ | +10.6 ± 0.3 ▲ | +0.58 ± 0.01 | 10.1M | 0% |
| skip_top30_by_power_1x_not_top70 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 10M ADA | +4.5 ± 0.2 ▲ | +9.9 ± 0.3 ▲ | +0.72 ± 0.01 | 10.1M | 0% |
| g5_13 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 20M ADA | +6.8 ± 0.2 ▲ | +16.7 ± 0.3 ▲ | +1.03 ± 0.02 | 20.3M | 0% |
| g14_13 | linear, gate 70%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 20M ADA | +9.6 ± 0.2 ▲ | +3.4 ± 0.3 ▲ | +0.97 ± 0.01 | 20.3M | 0% |
| g11_18 | linear, skip top 30, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 20M ADA | +4.7 ± 0.2 ▲ | +14.0 ± 0.3 ▲ | +1.26 ± 0.02 | 20.3M | 2% |
| g14_5 | linear, 50% equal, award cap 1%, gate 70%, rationale +100%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 20M ADA | +9.5 ± 0.2 ▲ | +10.6 ± 0.3 ▲ | +0.26 ± 0.01 | 20.3M | 8% |
| skip_top30_by_power_1x_not_top50_50_5m | linear, skip top 30, gate 70%, 50% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | +1.8 ± 0.1 | +5.4 ± 0.2 ▲ | +0.85 ± 0.01 | 5.1M | 0% |
| pledge_contest_delegators_skip20 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 10M ADA | +2.0 ± 0.1 | +5.5 ± 0.2 ▲ | +1.37 ± 0.02 | 10.1M | 4% |
| top_100_gated_1m | equal, pay 100, gate 70%; 1M ADA | +2.2 ± 0.1 ▲ | -0.1 ± 0.2 | -0.00 ± 0.01 | 1.0M | 19% |
| g16_6 | linear, 50% equal, award cap 1%, gate 70%, rationale +100%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 5M ADA | +4.4 ± 0.1 ▲ | +2.4 ± 0.2 | +0.01 ± 0.01 | 5.1M | 8% |
| g20_6 | linear, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 20M ADA | +7.6 ± 0.2 ▲ | +1.4 ± 0.3 | +1.10 ± 0.02 | 20.3M | 1% |
| pledge_soft_cap_skip10 | linear, skip top 10, pledge soft cap 2x; 10M ADA | +2.3 ± 0.0 | +2.2 ± 0.2 | +1.54 ± 0.01 | 10.1M | 3% |
| pledge_backed_delegators | linear, cap 5M, 80% to delegators (passthrough), pledge soft cap 1x; 10M ADA | +2.6 ± 0.1 | +1.0 ± 0.2 | +0.66 ± 0.01 | 10.1M | 0% |
| skip_top30_by_power_1x_not_top50_2m | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 2M ADA | +1.1 ± 0.1 | +2.1 ± 0.2 | +0.12 ± 0.01 | 2.0M | 0% |
| skip_top30_1x_1m | linear, skip top 30, gate 70%, pledge soft cap 1x; 1M ADA | +0.4 ± 0.0 | +2.3 ± 0.2 | +0.39 ± 0.01 | 1.0M | 0% |
| skip_top30_1x_2m | linear, skip top 30, gate 70%, pledge soft cap 1x; 2M ADA | +0.6 ± 0.0 | +3.2 ± 0.2 | +0.68 ± 0.01 | 2.0M | 0% |
| pledge_contest_delegators_skip20_rate5 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 5% of pledge a year; 10M ADA | +0.7 ± 0.0 | +2.3 ± 0.2 | +0.71 ± 0.01 | 1.6M | 0% |
| pledge_contest_delegators_skip20_rate10 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | +1.4 ± 0.0 | +3.6 ± 0.2 | +1.05 ± 0.01 | 4.2M | 0% |
| middle_out_0m5 | equal, skip top 10, pay 100; 500k ADA | +1.0 ± 0.1 | +1.4 ± 0.2 | -0.00 ± 0.00 | 0.5M | 24% |
| middle_out_1m | equal, skip top 10, pay 100; 1M ADA | +1.3 ± 0.1 | +1.9 ± 0.2 | -0.00 ± 0.01 | 1.0M | 24% |
| pledge_soft_cap_capped_1m | linear, cap 5M, pledge soft cap 1x; 1M ADA | +1.3 ± 0.1 | -0.1 ± 0.2 | +0.24 ± 0.01 | 1.0M | 0% |
| g8_4 | linear, award cap 1%, pay 100, rationale +50%, pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | +2.1 ± 0.1 | +0.6 ± 0.2 | +0.50 ± 0.01 | 2.2M | 0% |
| g6_20 | linear, cap 5M, 25% to delegators (passthrough), pledge soft cap 1x; 10M ADA | +3.4 ± 0.1 | +0.3 ± 0.2 | +1.07 ± 0.01 | 10.1M | 0% |

By response scenario:

| scheme | Participation (low) | Participation (central) | Participation (high) | Decentralisation (low) | Decentralisation (central) | Decentralisation (high) |
|---|---|---|---|---|---|---|
| skip_top30_by_power_1x_not_top50_5m | +1.1 | +2.0 | +3.6 | +1.1 | +3.9 | +9.8 |
| skip_top30_by_power_1x_not_top50_50 | +1.4 | +2.4 | +4.5 | +1.8 | +6.8 | +15.9 |
| skip_top50_by_power_1x_not_top70 | +2.4 | +3.8 | +5.9 | +2.8 | +8.3 | +20.8 |
| skip_top30_by_power_1x_not_top70 | +2.4 | +4.1 | +7.0 | +2.7 | +8.5 | +18.4 |
| g5_13 | +3.8 | +6.3 | +10.4 | +6.6 | +16.2 | +27.4 |
| g14_13 | +4.4 | +9.5 | +14.9 | +4.8 | +4.0 | +1.5 |
| g11_18 | +2.4 | +4.0 | +7.6 | +4.2 | +12.5 | +25.3 |
| g14_5 | +6.0 | +9.3 | +13.3 | +5.3 | +9.6 | +16.9 |
| skip_top30_by_power_1x_not_top50_50_5m | +0.8 | +1.6 | +3.1 | +1.1 | +4.0 | +11.1 |
| pledge_contest_delegators_skip20 | +0.5 | +1.7 | +3.8 | +1.6 | +5.1 | +9.8 |
| top_100_gated_1m | +1.1 | +2.0 | +3.5 | +0.0 | -0.0 | -0.2 |
| g16_6 | +2.5 | +4.2 | +6.7 | +0.7 | +2.0 | +4.6 |
| g20_6 | +3.0 | +7.3 | +12.6 | +2.9 | +1.7 | -0.5 |
| pledge_soft_cap_skip10 | +0.3 | +2.2 | +4.3 | +0.9 | +2.4 | +3.2 |
| pledge_backed_delegators | +0.7 | +2.5 | +4.7 | +1.0 | +0.4 | +1.7 |
| skip_top30_by_power_1x_not_top50_2m | +0.5 | +0.9 | +1.9 | +0.5 | +1.6 | +4.3 |
| skip_top30_1x_1m | +0.1 | +0.3 | +0.8 | +0.5 | +1.6 | +4.9 |
| skip_top30_1x_2m | +0.1 | +0.5 | +1.2 | +0.7 | +2.2 | +6.8 |
| pledge_contest_delegators_skip20_rate5 | +0.0 | +0.1 | +2.0 | +0.2 | +0.6 | +6.0 |
| pledge_contest_delegators_skip20_rate10 | +0.1 | +0.4 | +3.6 | +0.4 | +1.5 | +8.8 |
| middle_out_0m5 | +0.5 | +0.9 | +1.6 | +0.7 | +1.3 | +2.1 |
| middle_out_1m | +0.6 | +1.2 | +2.2 | +0.8 | +1.7 | +3.2 |
| pledge_soft_cap_capped_1m | +0.3 | +1.1 | +2.5 | +0.2 | -0.0 | -0.4 |
| g8_4 | +0.1 | +1.1 | +5.1 | +0.2 | +0.9 | +0.6 |
| g6_20 | +0.8 | +3.6 | +5.9 | +0.4 | -0.8 | +1.3 |

### Accepting a cost in decentralisation

10 unbeaten among the finalists that give up exactly this.

| scheme | rule | Participation | Decentralisation | Skin in the game | Reward sustainability | Sybil resistance |
|---|---|---|---|---|---|---|
| g8_13 | linear, gate 70%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 10M ADA | +6.7 ± 0.2 ▲ | -0.5 ± 0.3 ▼ | +0.48 ± 0.01 | 10.1M | 0% |
| proportional | linear; 10M ADA | +4.3 ± 0.1 ▲ | -3.3 ± 0.2 ▼ | -0.02 ± 0.01 | 10.1M | 0% |
| g18_14 | linear, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 20M ADA | +4.0 ± 0.1 ▲ | -1.2 ± 0.2 ▼ | +1.33 ± 0.01 ▲ | 20.3M | 0% |
| g6_9 | power^0.75, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | +3.5 ± 0.1 | -1.7 ± 0.2 ▼ | +1.86 ± 0.01 | 5.0M | 0% |
| g7_22 | linear, 50% equal, pay 100, min 0.20% of power, pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | +3.5 ± 0.1 | -1.6 ± 0.2 ▼ | +1.49 ± 0.01 | 4.4M | 0% |
| pledge_soft_cap_capped | linear, cap 5M, pledge soft cap 1x; 10M ADA | +3.5 ± 0.1 | -0.1 ± 0.2 ▼ | +1.04 ± 0.01 | 10.1M | 0% |
| pledge_contest_rate10 | linear, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | +3.3 ± 0.1 | -2.4 ± 0.2 ▼ | +2.18 ± 0.02 | 5.2M | 0% |
| pledge_contest_rate5 | linear, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year; 10M ADA | +2.8 ± 0.1 | -2.4 ± 0.2 ▼ | +2.04 ± 0.02 | 4.0M | 0% |
| pledge_contest_rate2 | linear, pay 100, pledge soft cap 1x, pot at most 2% of pledge a year; 10M ADA | +1.5 ± 0.1 | -1.7 ± 0.2 ▼ | +1.35 ± 0.02 | 1.5M | 0% |
| g20_14 | linear, skip top 100, min 100k, gate 70%, pledge soft cap 1x; 2M ADA | +0.6 ± 0.0 | -0.6 ± 0.3 ▼ | +0.97 ± 0.02 | 2.0M | 0% |

By response scenario:

| scheme | Participation (low) | Participation (central) | Participation (high) | Decentralisation (low) | Decentralisation (central) | Decentralisation (high) |
|---|---|---|---|---|---|---|
| g8_13 | +2.8 | +6.5 | +10.9 | +1.9 | -0.0 | -3.4 |
| proportional | +2.8 | +4.4 | +5.8 | -1.6 | -3.2 | -5.0 |
| g18_14 | +1.4 | +4.2 | +6.5 | +1.7 | -1.1 | -4.3 |
| g6_9 | +0.5 | +3.4 | +6.6 | +0.2 | -2.1 | -3.2 |
| g7_22 | +0.7 | +3.2 | +6.5 | -0.0 | -1.8 | -2.9 |
| pledge_soft_cap_capped | +0.8 | +3.7 | +5.9 | +0.1 | -1.0 | +0.7 |
| pledge_contest_rate10 | +0.3 | +3.3 | +6.3 | +0.3 | -2.7 | -4.7 |
| pledge_contest_rate5 | +0.3 | +2.0 | +6.1 | +0.2 | -2.6 | -4.8 |
| pledge_contest_rate2 | +0.1 | +0.3 | +3.9 | +0.2 | +0.3 | -5.6 |
| g20_14 | +0.1 | +0.4 | +1.2 | +0.3 | -1.1 | -0.9 |

### Accepting a cost in participation, decentralisation (needs another hard fork)

1 unbeaten among the finalists that give up exactly this.

| scheme | rule | Participation | Decentralisation | Skin in the game | Reward sustainability | Sybil resistance |
|---|---|---|---|---|---|---|
| pledge_hard_cap | linear, pledge hard cap 1000x; 10M ADA | -16.3 ± 0.2 ▼ | -6.6 ± 0.3 ▼ | +1.41 ± 0.03 ▲ | 10.1M | 0% |

By response scenario:

| scheme | Participation (low) | Participation (central) | Participation (high) | Decentralisation (low) | Decentralisation (central) | Decentralisation (high) |
|---|---|---|---|---|---|---|
| pledge_hard_cap | -19.7 | -16.6 | -12.6 | -12.7 | -3.5 | -3.7 |

### Where the named schemes end up

| scheme | gives up | unbeaten among designs giving up the same |
|---|---|---|
| skip_top30_by_power_1x_not_top50_5m | nothing | yes |
| skip_top30_by_power_1x_not_top50_50 | nothing | yes |
| skip_top50_by_power_1x_not_top70 | nothing | yes |
| skip_top30_by_power_1x_not_top70 | nothing | yes |
| skip_top30_by_power_1x_not_top50_50_5m | nothing | yes |
| pledge_contest_delegators_skip20 | nothing | yes |
| top_100_gated_1m | nothing | yes |
| pledge_soft_cap_skip10 | nothing | yes |
| pledge_backed_delegators | nothing | yes |
| skip_top30_by_power_1x_not_top50_2m | nothing | yes |
| skip_top30_1x_1m | nothing | yes |
| skip_top30_1x_2m | nothing | yes |
| pledge_contest_delegators_skip20_rate5 | nothing | yes |
| pledge_contest_delegators_skip20_rate10 | nothing | yes |
| middle_out_0m5 | nothing | yes |
| middle_out_1m | nothing | yes |
| pledge_soft_cap_capped_1m | nothing | yes |
| proportional | decentralisation | yes |
| pledge_contest_rate2 | decentralisation | yes |
| pledge_contest_rate5 | decentralisation | yes |
| pledge_contest_rate10 | decentralisation | yes |
| middle_out | nothing | no |
| skip_top30_by_power_1x_not_top50 | nothing | no |
| skip_top30_by_power_1x_not_top50_20m | nothing | no |
| skip_top30_by_power_1x_not_top50_50_20m | nothing | no |
| skip_top30_by_power_1x_not_top50_25_20m | nothing | no |
| skip_top20_by_power_1x_not_top50 | nothing | no |
| skip_top30_by_power_1x | nothing | no |
| skip_top30_flat_1x_not_top50 | nothing | no |
| skip_top30_by_power_1x_not_top50_hold3 | nothing | no |
| skip_top30_by_power_1x_not_top50_hold18 | nothing | no |
| skip_top30_by_power_1x_not_top50_hold36 | nothing | no |
| skip_top30_min_pledge_by_power_1x_not_top50 | nothing | no |
| middle_out_5m | nothing | no |
| equal | nothing | no |
| sqrt | decentralisation | no |
| capped | nothing | no |
| activity_gate | decentralisation | no |
| rationale_bonus | decentralisation | no |
| small_drep_floor | decentralisation | no |
| delegator_flat | decentralisation | no |
| delegator_passthrough_sqrt | decentralisation | no |
| pledge_soft_cap | decentralisation | no |
| pledge_hard_cap | participation, decentralisation | yes |
| top_m_equal | nothing | no |
| top_m_proportional | decentralisation | no |
| threshold_k | decentralisation | no |
| threshold_k_proportional | decentralisation | no |
| equal_plus_power | decentralisation | no |
| top_haircut | decentralisation | no |
| top_100_gated | nothing | no |
| delegators_first | decentralisation | no |
| delegator_count_sqrt | decentralisation | no |
| pledge_soft_cap_skip20 | nothing | no |
| skip_top20_delegators | nothing | no |
| delegators_not_top20 | decentralisation | no |
| top100_delegators_not_top20 | decentralisation | no |
| skip_top30_by_power_1x_not_top50_25 | nothing | no |
| skip_top30_1x_20m | nothing | no |
| middle_out_2m | nothing | no |
| capped_1m | nothing | no |
| top_m_equal_1m | nothing | no |
| exclude_k_pay_n | nothing | no |
| pledge_soft_cap_capped | decentralisation | yes |
| haircut_top20_delegators | nothing | no |
| small_drep_delegators | nothing | no |
| pledge_contest | decentralisation | no |
| pledge_contest_delegators | decentralisation | no |
| skip_top30_by_power_1x_not_top50_1m | nothing | no |
| skip_top30_by_power_1x_not_top50_50_1m | nothing | no |
| skip_top30_by_power_1x_not_top50_50_2m | nothing | no |
| skip_top30_by_power_1x_not_top50_25_1m | nothing | no |
| skip_top30_by_power_1x_not_top50_25_2m | nothing | no |
| skip_top30_by_power_1x_not_top50_25_5m | nothing | no |
| skip_top30_1x_5m | nothing | no |
| skip_top30_1x | nothing | no |
| skip_top30_by_power_1x_not_top50_rate5 | nothing | yes |
| skip_top30_by_power_1x_not_top50_rate10 | nothing | no |
| pledge_contest_delegators_rate5 | decentralisation | no |
| pledge_soft_cap_skip20_1m | nothing | no |
| pledge_soft_cap_skip10_1m | nothing | no |

The guardrails are judgement calls in `config.yaml`. Moving one and running `rss-gov report` regroups these tables without simulating anything.

![front](figures/front.png)

## Ranking by net benefit

One score per design: what its gains are worth at the values in `config.yaml` (`ranking`), minus its cost and what one actor could take by splitting into many DReps, in ADA a year, with the `central` reactions, over the programme (72 epochs, a year): pledge, delegation and registrations take time to move, and a programme worth trying is one worth keeping. An average over the reactions would mostly be what the strongest give. With the weakest reactions (`low`) a design may lose at most 50% of its yearly cost; designs that lose more are ranked after all that do not. The values are judgements, not measurements: 1M ADA a year for 1 point of participation, 1.25M for 1 more DRep holding two thirds of the power, 4.5M for 1 point of pledge backing; ADA lost to splitting counts 1× on top of the cost. Paying nothing scores 0. Every design is scored on the same holdout seeds; ± is the 95% interval.

*Over 36 epochs*: the same design over the programme's first six months with the `central` reactions, what an interim review would see, and its rank there. *Behind the best*: the most it falls short of the best design in any one scenario. *Pays off from*: the share of these values at which its gains cover its cost with the `central` reactions. *First*: how often it ranks first when every value moves by up to 50% either way. *Gives up*: the guardrail it crosses.

Designs that need only CIP-159 (97 designs: the experiment's and the search's finalists; 45 inside the floor), the top 15:

| rank | scheme | rule | net benefit, `central` | `low` | `high` | over 36 epochs | rank over 36 | behind the best | pays off from | first, values ±50% | gives up |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | g5_13 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 20M ADA | +8.6M ± 0.4M | -8.2M | +35.9M | +1.6M ± 0.5M | 3 | 8.9M | 0.70× | 70% |  |
| 2 | skip_top30_by_power_1x_not_top70 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 10M ADA | +6.5M ± 0.5M | -4.3M | +27.6M | +1.7M ± 0.5M | 2 | 8.3M | 0.61× | 6% |  |
| 3 | skip_top50_by_power_1x_not_top70 | linear, skip top 50, gate 70%, 80% to delegators (by counted power), not via top 70, pledge soft cap 1x; 10M ADA | +5.4M ± 0.5M | -4.2M | +28.3M | +0.8M ± 0.4M | 13 | 7.6M | 0.65× | 0% |  |
| 4 | skip_top30_by_power_1x_not_top50_20m | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 20M ADA | +4.3M ± 0.5M | -10.0M | +28.8M | -2.1M ± 0.4M | 51 | 10.7M | 0.83× | 0% |  |
| 5 | skip_top30_by_power_1x_not_top50_hold3 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 3 epochs; 10M ADA | +4.3M ± 0.5M | -4.6M | +23.1M | -0.4M ± 0.4M | 42 | 12.8M | 0.70× | 0% |  |
| 6 | skip_top30_by_power_1x_not_top50 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | +4.3M ± 0.5M | -4.7M | +23.5M | -0.3M ± 0.4M | 39 | 12.3M | 0.70× | 0% |  |
| 7 | skip_top20_by_power_1x_not_top50 | linear, skip top 20, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | +4.3M ± 0.4M | -4.6M | +20.1M | -0.0M ± 0.4M | 31 | 15.8M | 0.70× | 0% |  |
| 8 | skip_top30_by_power_1x_not_top50_hold18 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 18 epochs; 10M ADA | +3.6M ± 0.5M | -4.8M | +20.9M | -1.6M ± 0.4M | 49 | 15.0M | 0.74× | 0% |  |
| 9 | g15_19 | linear, skip top 20, gate 70%, pledge soft cap 1x; 2M ADA | +3.5M ± 0.3M | -0.7M | +15.5M | +2.0M ± 0.2M | 1 | 20.3M | 0.37× | 12% |  |
| 10 | skip_top30_by_power_1x_not_top50_5m | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | +2.8M ± 0.4M | -2.5M | +14.7M | -0.2M ± 0.3M | 38 | 21.1M | 0.64× | 0% |  |
| 11 | skip_top30_1x_2m | linear, skip top 30, gate 70%, pledge soft cap 1x; 2M ADA | +2.6M ± 0.3M | -0.7M | +15.2M | +1.3M ± 0.2M | 5 | 20.7M | 0.43× | 0% |  |
| 12 | skip_top30_by_power_1x_not_top50_25_2m | linear, skip top 30, gate 70%, 25% to delegators (by counted power), not via top 50, pledge soft cap 1x; 2M ADA | +2.6M ± 0.3M | -0.9M | +14.2M | +1.3M ± 0.2M | 7 | 21.6M | 0.44× | 0% |  |
| 13 | skip_top30_by_power_1x_not_top50_hold36 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 36 epochs; 10M ADA | +2.5M ± 0.5M | -4.8M | +19.0M | -2.4M ± 0.4M | 52 | 16.9M | 0.80× | 0% |  |
| 14 | skip_top30_by_power_1x_not_top50_50_2m | linear, skip top 30, gate 70%, 50% to delegators (by counted power), not via top 50, pledge soft cap 1x; 2M ADA | +2.4M ± 0.4M | -0.9M | +11.7M | +0.7M ± 0.3M | 18 | 24.2M | 0.46× | 0% |  |
| 15 | skip_top30_1x_1m | linear, skip top 30, gate 70%, pledge soft cap 1x; 1M ADA | +2.2M ± 0.3M | -0.2M | +10.1M | +1.2M ± 0.2M | 8 | 25.8M | 0.31× | 2% |  |
| 39 | paying nothing |  | +0.0M ± 0.0M | +0.0M | +0.0M | +0.0M ± 0.0M | 30 | 35.9M |  | 0% |  |

- Smallest shortfall in any scenario, inside the floor: `skip_top50_by_power_1x_not_top70`, never more than 7.6M ADA a year behind the best.
- Best over the first 36 epochs: `g15_19`, +2.0M ADA a year (rank 9 over 72).
- Best design that needs another hard fork: `middle_out_fee_10k`, +2.0M ADA a year.

## The leading designs, checked again

The 12 best designs inside the floor that need only CIP-159 and beat paying nothing, simulated again on 100 seeds no earlier step used, each over the programme as ranked: with each reaction strength and with the `central` reactions under other assumptions about behaviour (`hazard_cap_3` (hazard_cap 3), `max_yield_10` (max_yield_pp 10), `entry_cap_2` (entry_cap 2), `vote_cost_200` (vote_cost_ada 200), `leaving_2` (delegator_response 2)). Net benefit in ADA a year at the ranking's values, with the design's rank among these and paying nothing in brackets; *worst rank* is its lowest rank in any of these checks but `high`, which is the upside. A design that leads only in the model the search was tuned in falls here.

| scheme | `low` | `central` | `high` | `central@hazard_cap_3` | `central@max_yield_10` | `central@entry_cap_2` | `central@vote_cost_200` | `central@leaving_2` | worst rank |
|---|---|---|---|---|---|---|---|---|---|
| skip_top30_by_power_1x_not_top70 | -4.6M (6) | +6.5M (2) | +27.6M (4) | +6.5M (2) | +5.1M (2) | +6.7M (2) | +2.9M (2) | +40.9M (3) | 6 |
| skip_top50_by_power_1x_not_top70 | -4.9M (7) | +5.2M (3) | +27.9M (3) | +5.2M (3) | +3.8M (3) | +5.4M (3) | +2.4M (3) | +43.9M (2) | 7 |
| skip_top30_by_power_1x_not_top50 | -5.2M (8) | +3.9M (5) | +23.3M (5) | +3.9M (6) | +3.1M (6) | +4.4M (4) | +1.3M (6) | +33.9M (7) | 8 |
| skip_top20_by_power_1x_not_top50 | -5.2M (9) | +3.8M (7) | +19.9M (8) | +3.8M (7) | +3.2M (5) | +4.2M (6) | +1.6M (5) | +33.2M (8) | 9 |
| g15_19 | -0.9M (2) | +3.3M (8) | +15.3M (10) | +3.3M (8) | +3.3M (4) | +3.4M (9) | +1.6M (4) | +3.3M (11) | 11 |
| skip_top30_by_power_1x_not_top50_hold3 | -5.2M (11) | +4.0M (4) | +22.9M (6) | +4.0M (5) | +2.7M (7) | +4.3M (5) | +1.3M (7) | +34.3M (6) | 11 |
| skip_top30_by_power_1x_not_top50_25_2m | -1.0M (3) | +2.3M (10) | +13.9M (12) | +2.3M (10) | +2.3M (8) | +2.4M (12) | +0.9M (9) | +6.1M (10) | 12 |
| skip_top30_1x_2m | -1.1M (4) | +2.2M (11) | +15.3M (9) | +2.2M (11) | +2.2M (9) | +2.6M (10) | +0.7M (10) | +2.2M (12) | 12 |
| skip_top30_by_power_1x_not_top50_5m | -2.7M (5) | +2.2M (12) | +14.8M (11) | +2.2M (12) | +1.8M (11) | +2.4M (11) | +0.4M (11) | +24.2M (9) | 12 |
| skip_top30_by_power_1x_not_top50_hold18 | -5.2M (10) | +3.0M (9) | +20.9M (7) | +3.0M (9) | +1.6M (12) | +3.4M (8) | +1.1M (8) | +35.6M (5) | 12 |
| g5_13 | -8.5M (12) | +8.2M (1) | +35.8M (1) | +8.0M (1) | +5.4M (1) | +8.7M (1) | +3.4M (1) | +45.0M (1) | 12 |
| skip_top30_by_power_1x_not_top50_20m | -10.3M (13) | +3.8M (6) | +28.4M (2) | +4.2M (4) | +2.2M (10) | +4.1M (7) | +0.2M (12) | +37.0M (4) | 13 |

What the gains rest on: net benefit with only one reaction switched on at its central strength (voting, delegators chasing yield, DReps turning pay into reach, DReps adding pledge). A design whose gains rest on one reaction is only as sure as that reaction.

| scheme | `voting_only` | `yield_only` | `reinvest_only` | `pledge_only` |
|---|---|---|---|---|
| skip_top30_by_power_1x_not_top70 | -9.4M | -2.4M | -9.6M | -9.0M |
| skip_top50_by_power_1x_not_top70 | -9.7M | -1.7M | -9.6M | -9.3M |
| skip_top30_by_power_1x_not_top50 | -9.4M | -3.0M | -9.6M | -9.0M |
| skip_top20_by_power_1x_not_top50 | -9.4M | -3.0M | -9.2M | -8.7M |
| g15_19 | -1.3M | -2.0M | -1.1M | -0.6M |
| skip_top30_by_power_1x_not_top50_hold3 | -9.5M | -2.8M | -9.6M | -9.0M |
| skip_top30_by_power_1x_not_top50_25_2m | -1.5M | -1.8M | -1.5M | -0.8M |
| skip_top30_1x_2m | -1.3M | -2.0M | -1.4M | -0.8M |
| skip_top30_by_power_1x_not_top50_5m | -4.6M | -1.6M | -4.7M | -4.0M |
| skip_top30_by_power_1x_not_top50_hold18 | -9.6M | -2.9M | -9.6M | -9.1M |
| g5_13 | -19.6M | -3.9M | -19.4M | -19.1M |
| skip_top30_by_power_1x_not_top50_20m | -19.6M | -2.2M | -19.4M | -19.1M |

## How to read this

- The unpaid world is fitted to chain history and tested on held-out epochs. How people react to money is **assumed**: four response channels, each at low, central and high strength. A result that holds only in `high` is a hope, not a finding.
- Cost and the gain from splitting are exact for a given formula. The other axes are conditional on the response assumptions.
- Pledge comes from accounts linked to a DRep on chain (the funder of its registration, its declared payment address). That misses ADA the DRep holds elsewhere and can count ADA that is not the DRep's. A real programme needs signed declarations.
- A hard cap on voting power is simulated mechanically: delegators of a capped DRep are not modelled as moving away, so its cost in participation is an upper bound.
- Differences smaller than their ± are not differences.
- Only real-world data can measure the responses. `METHODS.md` describes how a programme could be set up to measure them.
