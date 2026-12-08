# RSS-Gov results

Chain data to epoch 666. Default programme: 5,000,000 ADA over 36 epochs. Regenerate with `rss-gov all`; method in `METHODS.md`. Interactive charts: `site/index.html` in this folder.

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
| proportional | linear; 5M ADA | 193 | 18,907 | 55% | 0% | 0% | 0% | 100% |  |
| equal | equal; 5M ADA | 193 | 1,030 | 5% | 88% | 87% | 12% | 100% |  |
| sqrt | power^0.5; 5M ADA | 193 | 7,445 | 28% | 5% | 5% | 15% | 100% |  |
| capped | linear, cap 20M; 5M ADA | 193 | 3,181 | 16% | 0% | 0% | 30% | 100% |  |
| middle_out | equal, skip top 10, pay 100; 5M ADA | 100 | 1,862 | 0% | 1% | 0% | 24% | 100% |  |
| activity_gate | linear, gate 70%; 5M ADA | 102 | 20,907 | 54% | 0% | 0% | 0% | 100% |  |
| rationale_bonus | power^0.5, rationale +100%; 5M ADA | 193 | 9,327 | 29% | 6% | 6% | 18% | 100% |  |
| small_drep_floor | power^0.5, min 100k, min 10 delegators; 5M ADA | 126 | 7,791 | 29% | 1% | 0% | 15% | 100% |  |
| delegator_flat | linear, 80% to delegators (flat); 5M ADA | 193 | 3,781 | 55% | 0% | 0% | 0% | 100% | 63,839 |
| delegator_passthrough_sqrt | power^0.5, 80% to delegators (passthrough); 5M ADA | 193 | 1,489 | 28% | 5% | 5% | 15% | 100% | 63,839 |
| pledge_soft_cap | linear, pledge soft cap 1000x; 5M ADA | 180 | 34,765 | 49% | 0% | 0% | 0% | 100% |  |
| pledge_hard_cap | linear, pledge hard cap 1000x; 5M ADA | 180 | 34,765 | 49% | 0% | 0% | 0% | 17% |  |
| top_m_equal | equal, pay 100; 5M ADA | 100 | 1,804 | 9% | 0% | 0% | 23% | 100% |  |
| top_m_proportional | linear, pay 100; 5M ADA | 100 | 19,006 | 55% | 0% | 0% | 0% | 100% |  |
| threshold_k | equal, award cap 1%, min 1.00% of power; 5M ADA | 21 | 1,389 | 43% | 0% | 0% | 4% | 100% |  |
| threshold_k_proportional | linear, min 1.00% of power; 5M ADA | 21 | 23,361 | 68% | 0% | 0% | 0% | 100% |  |
| equal_plus_power | linear, 50% equal; 5M ADA | 193 | 9,968 | 30% | 44% | 44% | 6% | 100% |  |
| exclude_k_pay_n | equal, 10 ADA per vote, skip top 10, pay 200 (roll-down); 5M ADA | 184 | 12 | 0% | 1% | 1% | 0% | 100% |  |
| top_haircut | linear, top 20 at 25%, min 10 delegators, gate 70%; 5M ADA | 80 | 12,619 | 33% | 0% | 0% | 19% | 100% |  |
| top_100_gated | equal, pay 100, gate 70%; 5M ADA | 100 | 1,435 | 6% | 8% | 7% | 19% | 100% |  |
| delegators_first | linear, award cap 10%, gate 70%, 90% to delegators (flat); 5M ADA | 102 | 1,389 | 50% | 0% | 0% | 1% | 100% | 47,097 |
| delegator_count_sqrt | delegators^0.5, award cap 5%; 5M ADA | 190 | 6,944 | 27% | 64% | 59% | 22% | 100% |  |
| pledge_soft_cap_skip20 | linear, skip top 20, pledge soft cap 1x; 5M ADA | 164 | 26,294 | 0% | 12% | 0% | 3% | 100% |  |
| pledge_soft_cap_skip10 | linear, skip top 10, pledge soft cap 2x; 5M ADA | 172 | 19,949 | 0% | 8% | 0% | 3% | 100% |  |
| pledge_soft_cap_capped | linear, cap 5M, pledge soft cap 1x; 5M ADA | 180 | 25,292 | 4% | 12% | 0% | 0% | 100% |  |
| pledge_backed_delegators | linear, cap 5M, 80% to delegators (passthrough), pledge soft cap 1x; 5M ADA | 180 | 5,058 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| skip_top20_delegators | linear, skip top 20, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 5M ADA | 84 | 4,683 | 0% | 3% | 0% | 34% | 100% | 8,433 |
| haircut_top20_delegators | linear, top 20 at 25%, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 5M ADA | 96 | 4,681 | 0% | 3% | 0% | 0% | 100% | 45,017 |
| small_drep_delegators | power^0.5, min 100k, min 10 delegators, 80% to delegators (passthrough), pledge soft cap 1x; 5M ADA | 115 | 2,016 | 6% | 18% | 9% | 8% | 100% | 60,161 |
| delegators_not_top20 | linear, 50% to delegators (flat), not via top 20; 5M ADA | 193 | 9,453 | 55% | 0% | 0% | 19% | 100% | 12,297 |
| top100_delegators_not_top20 | linear, pay 100, 50% to delegators (flat), not via top 20; 5M ADA | 100 | 9,503 | 55% | 0% | 0% | 20% | 100% | 10,553 |
| capped_1m | linear, cap 20M; 1M ADA | 193 | 636 | 16% | 0% | 0% | 30% | 100% |  |
| capped_2m5 | linear, cap 20M; 2.5M ADA | 193 | 1,591 | 16% | 0% | 0% | 30% | 100% |  |
| capped_10m | linear, cap 20M; 10M ADA | 193 | 6,362 | 16% | 0% | 0% | 30% | 100% |  |
| pledge_backed_delegators_2x | linear, cap 5M, 80% to delegators (passthrough), pledge soft cap 2x; 5M ADA | 180 | 3,804 | 5% | 8% | 0% | 0% | 100% | 60,816 |
| pledge_backed_delegators_5x | linear, cap 5M, 80% to delegators (passthrough), pledge soft cap 5x; 5M ADA | 180 | 3,098 | 6% | 4% | 0% | 0% | 100% | 60,816 |
| pledge_backed_delegators_uncapped | linear, 80% to delegators (passthrough), pledge soft cap 1x; 5M ADA | 180 | 5,058 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| pledge_backed_delegators_half | linear, cap 5M, 50% to delegators (passthrough), pledge soft cap 1x; 5M ADA | 180 | 12,646 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| skip_top10_delegators | linear, skip top 10, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 5M ADA | 91 | 4,680 | 0% | 3% | 0% | 23% | 100% | 14,134 |
| delegators_not_top10 | linear, 50% to delegators (flat), not via top 10; 5M ADA | 193 | 9,453 | 55% | 0% | 0% | 12% | 100% | 20,013 |
| delegators_not_top20_pledge | linear, 50% to delegators (flat), not via top 20, pledge soft cap 1000x; 5M ADA | 180 | 17,383 | 49% | 0% | 0% | 20% | 100% | 10,984 |
| skip_top20_delegators_min_pledge | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 5M ADA | 22 | 4,748 | 0% | 3% | 0% | 0% | 100% | 1,907 |
| top100_delegators_not_top20_min_pledge | linear, pay 100, min pledge 10k, 50% to delegators (flat), not via top 20; 5M ADA | 57 | 15,576 | 53% | 0% | 0% | 16% | 100% | 2,763 |
| pledge_soft_cap_skip20_min_pledge | linear, skip top 20, min pledge 10k, pledge soft cap 1x; 5M ADA | 54 | 26,554 | 0% | 12% | 0% | 3% | 100% |  |
| proportional_delegators_by_power | linear, 50% to delegators (by counted power); 5M ADA | 193 | 9,453 | 55% | 0% | 0% | 0% | 100% | 63,839 |
| proportional_delegators_sqrt | linear, 50% to delegators (sqrt per DRep); 5M ADA | 193 | 9,453 | 55% | 3% | 2% | 7% | 100% | 63,839 |
| proportional_delegators_equal | linear, 50% to delegators (equal per DRep); 5M ADA | 193 | 9,453 | 55% | 44% | 44% | 6% | 100% | 63,839 |
| sqrt_delegators_by_power | power^0.5, 50% to delegators (by counted power); 5M ADA | 193 | 3,723 | 28% | 3% | 2% | 7% | 100% | 63,839 |
| sqrt_delegators_sqrt | power^0.5, 50% to delegators (sqrt per DRep); 5M ADA | 193 | 3,723 | 28% | 5% | 5% | 15% | 100% | 63,839 |
| sqrt_delegators_equal | power^0.5, 50% to delegators (equal per DRep); 5M ADA | 193 | 3,723 | 28% | 47% | 46% | 14% | 100% | 63,839 |
| equal_delegators_by_power | equal, 50% to delegators (by counted power); 5M ADA | 193 | 515 | 5% | 44% | 44% | 6% | 100% | 63,839 |
| equal_delegators_sqrt | equal, 50% to delegators (sqrt per DRep); 5M ADA | 193 | 515 | 5% | 47% | 46% | 14% | 100% | 63,839 |
| equal_delegators_equal | equal, 50% to delegators (equal per DRep); 5M ADA | 193 | 515 | 5% | 88% | 87% | 12% | 100% | 63,839 |
| pledge_soft_cap_2x_delegators_flat | linear, 50% to delegators (flat), pledge soft cap 2x; 5M ADA | 180 | 9,509 | 5% | 4% | 0% | 0% | 100% | 60,816 |
| pledge_soft_cap_2x_delegators_by_power | linear, 50% to delegators (by counted power), pledge soft cap 2x; 5M ADA | 180 | 9,509 | 5% | 8% | 0% | 0% | 100% | 60,816 |
| skip_top20_delegators_by_power | linear, skip top 20, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 5M ADA | 84 | 4,683 | 0% | 13% | 0% | 0% | 100% | 8,433 |
| skip_top20_delegators_min_pledge_by_power | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 5M ADA | 22 | 4,748 | 0% | 13% | 0% | 0% | 100% | 1,907 |
| haircut_top20_delegators_by_power | linear, top 20 at 25%, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 5M ADA | 96 | 4,681 | 0% | 13% | 0% | 0% | 100% | 45,017 |
| delegators_not_top20_2x_flat | linear, 50% to delegators (flat), not via top 20, pledge soft cap 2x; 5M ADA | 180 | 9,509 | 5% | 4% | 0% | 20% | 100% | 10,984 |
| delegators_not_top20_2x_by_power | linear, 50% to delegators (by counted power), not via top 20, pledge soft cap 2x; 5M ADA | 180 | 9,509 | 5% | 8% | 0% | 2% | 100% | 10,984 |
| skip_top20_min_pledge_delegators_sqrt | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (sqrt per DRep), pledge soft cap 2x; 5M ADA | 22 | 4,748 | 0% | 35% | 26% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_delegators_equal | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (equal per DRep), pledge soft cap 2x; 5M ADA | 22 | 4,748 | 0% | 59% | 52% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_1x | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 20% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_5x | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 5x; 5M ADA | 22 | 4,857 | 0% | 6% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_10x | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 10x; 5M ADA | 22 | 5,988 | 0% | 4% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_half | linear, skip top 20, min pledge 10k, gate 70%, 50% to delegators (by counted power), pledge soft cap 2x; 5M ADA | 22 | 11,871 | 0% | 13% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_2m5 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 2.5M ADA | 22 | 2,374 | 0% | 13% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_10m | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 10M ADA | 22 | 9,497 | 0% | 13% | 0% | 0% | 100% | 1,907 |
| pledge_contest | linear, pay 100, pledge soft cap 1x; 5M ADA | 91 | 34,729 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_delegators | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 91 | 17,365 | 5% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_top25 | linear, pay 25, pledge soft cap 1x; 5M ADA | 22 | 80,727 | 39% | 0% | 0% | 0% | 100% |  |
| pledge_contest_top50 | linear, pay 50, pledge soft cap 1x; 5M ADA | 43 | 54,482 | 26% | 0% | 0% | 1% | 100% |  |
| pledge_contest_top50_2x | linear, pay 50, pledge soft cap 2x; 5M ADA | 43 | 54,482 | 26% | 0% | 0% | 1% | 100% |  |
| pledge_contest_top50_10x | linear, pay 50, pledge soft cap 10x; 5M ADA | 43 | 54,482 | 26% | 0% | 0% | 1% | 100% |  |
| top50_proportional | linear, pay 50; 5M ADA | 50 | 19,570 | 57% | 0% | 0% | 0% | 100% |  |
| pledge_contest_2x | linear, pay 100, pledge soft cap 2x; 5M ADA | 91 | 26,571 | 7% | 0% | 0% | 1% | 100% |  |
| pledge_contest_5x | linear, pay 100, pledge soft cap 5x; 5M ADA | 91 | 20,579 | 8% | 0% | 0% | 1% | 100% |  |
| pledge_contest_10x | linear, pay 100, pledge soft cap 10x; 5M ADA | 91 | 23,709 | 9% | 0% | 0% | 1% | 100% |  |
| pledge_contest_100x | linear, pay 100, pledge soft cap 100x; 5M ADA | 91 | 38,977 | 20% | 0% | 0% | 0% | 100% |  |
| pledge_contest_top200 | linear, pay 200, pledge soft cap 1x; 5M ADA | 180 | 25,292 | 4% | 12% | 0% | 0% | 100% |  |
| pledge_contest_top200_2x | linear, pay 200, pledge soft cap 2x; 5M ADA | 180 | 19,018 | 5% | 8% | 0% | 0% | 100% |  |
| pledge_contest_top200_10x | linear, pay 200, pledge soft cap 10x; 5M ADA | 180 | 19,489 | 8% | 3% | 0% | 0% | 100% |  |
| top200_proportional | linear, pay 200; 5M ADA | 193 | 18,907 | 55% | 0% | 0% | 0% | 100% |  |
| pledge_contest_top400 | linear, pay 400, pledge soft cap 1x; 5M ADA | 180 | 25,292 | 4% | 12% | 0% | 0% | 100% |  |
| pledge_contest_all | linear, pledge soft cap 1x; 5M ADA | 180 | 25,292 | 4% | 12% | 0% | 0% | 100% |  |
| pledge_contest_all_2x | linear, pledge soft cap 2x; 5M ADA | 180 | 19,018 | 5% | 8% | 0% | 0% | 100% |  |
| pledge_contest_all_10x | linear, pledge soft cap 10x; 5M ADA | 180 | 19,489 | 8% | 3% | 0% | 0% | 100% |  |
| top100_min_pledge | linear, pay 100, min pledge 10k; 5M ADA | 57 | 31,153 | 53% | 0% | 0% | 0% | 100% |  |
| pledge_contest_skip10 | linear, skip top 10, pay 100, pledge soft cap 1x; 5M ADA | 91 | 32,791 | 0% | 15% | 0% | 5% | 100% |  |
| pledge_contest_skip20 | linear, skip top 20, pay 100, pledge soft cap 1x; 5M ADA | 92 | 30,471 | 0% | 14% | 0% | 4% | 100% |  |
| pledge_contest_gate70 | linear, pay 100, gate 70%, pledge soft cap 1x; 5M ADA | 94 | 39,296 | 0% | 20% | 0% | 0% | 100% |  |
| pledge_contest_min10_delegators | linear, pay 100, min 10 delegators, pledge soft cap 1x; 5M ADA | 91 | 37,580 | 6% | 17% | 0% | 1% | 100% |  |
| pledge_contest_share | linear, min 0.50% of power, pledge soft cap 1x; 5M ADA | 27 | 79,359 | 38% | 0% | 0% | 0% | 100% |  |
| pledge_contest_cap1m | linear, cap 1M, pay 100, pledge soft cap 1x; 5M ADA | 91 | 32,519 | 6% | 0% | 0% | 2% | 100% |  |
| pledge_contest_cap5m | linear, cap 5M, pay 100, pledge soft cap 1x; 5M ADA | 91 | 34,729 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_sqrt | power^0.5, pay 100, pledge soft cap 1x; 5M ADA | 91 | 16,900 | 7% | 0% | 0% | 12% | 100% |  |
| pledge_contest_roll_down | linear, pay 100 (roll-down), pledge soft cap 1x; 5M ADA | 126 | 27,903 | 4% | 13% | 0% | 0% | 100% |  |
| pledge_contest_1m | linear, pay 100, pledge soft cap 1x; 1M ADA | 91 | 6,946 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_2m5 | linear, pay 100, pledge soft cap 1x; 2.5M ADA | 91 | 17,365 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_10m | linear, pay 100, pledge soft cap 1x; 10M ADA | 91 | 69,458 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_2m5_fee_10k | linear, pay 100, pledge soft cap 1x; 2.5M ADA + 10k ADA proposer fee | 91 | 20,266 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_delegators_20 | linear, pay 100, 20% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 91 | 27,783 | 5% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_delegators_80 | linear, pay 100, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 91 | 6,946 | 5% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_delegators_flat | linear, pay 100, 50% to delegators (flat), pledge soft cap 1x; 5M ADA | 91 | 17,365 | 5% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_delegators_not_top10 | linear, pay 100, 50% to delegators (by counted power), not via top 10, pledge soft cap 1x; 5M ADA | 91 | 17,365 | 5% | 0% | 0% | 3% | 100% | 16,788 |
| pledge_contest_delegators_not_top20 | linear, pay 100, 50% to delegators (by counted power), not via top 20, pledge soft cap 1x; 5M ADA | 91 | 17,365 | 5% | 0% | 0% | 3% | 100% | 9,359 |
| pledge_contest_delegators_skip20 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 92 | 15,235 | 0% | 14% | 0% | 4% | 100% | 9,791 |
| pledge_contest_delegators_top200 | linear, pay 200, 50% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 180 | 12,646 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| pledge_contest_delegators_all | linear, 50% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 180 | 12,646 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| pledge_contest_delegators_2x | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 2x; 5M ADA | 91 | 13,286 | 7% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_delegators_10x | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 10x; 5M ADA | 91 | 11,854 | 9% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_delegators_2m5 | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 2.5M ADA | 91 | 8,682 | 5% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_delegators_10m | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 10M ADA | 91 | 34,729 | 5% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_rate2 | linear, pay 100, pledge soft cap 1x, pot at most 2% of pledge a year; 5M ADA | 91 | 367 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_rate5 | linear, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | 91 | 917 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_rate10 | linear, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | 91 | 1,834 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_rate20 | linear, pay 100, pledge soft cap 1x, pot at most 20% of pledge a year; 5M ADA | 91 | 3,668 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_rate50 | linear, pay 100, pledge soft cap 1x, pot at most 50% of pledge a year; 5M ADA | 91 | 9,169 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_all_rate5 | linear, pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | 180 | 917 | 4% | 0% | 0% | 0% | 100% |  |
| pledge_contest_all_rate10 | linear, pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | 180 | 1,834 | 4% | 1% | 0% | 0% | 100% |  |
| pledge_contest_10m_rate10 | linear, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | 91 | 1,834 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_delegators_rate5 | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | 91 | 458 | 5% | 0% | 0% | 0% | 100% | 59,191 |
| pledge_contest_delegators_rate10 | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | 91 | 917 | 5% | 0% | 0% | 0% | 100% | 59,191 |
| skip_top20_min_pledge_by_power_1x_rate5 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | 22 | 157 | 0% | 0% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_1x_rate10 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | 22 | 313 | 0% | 1% | 0% | 0% | 100% | 1,907 |
| pledge_contest_delegators_all_20 | linear, 20% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 180 | 20,234 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| pledge_contest_delegators_all_20_2m5 | linear, 20% to delegators (by counted power), pledge soft cap 1x; 2.5M ADA | 180 | 10,117 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| pledge_contest_delegators_all_20_not_top20 | linear, 20% to delegators (by counted power), not via top 20, pledge soft cap 1x; 5M ADA | 180 | 20,234 | 4% | 12% | 0% | 1% | 100% | 10,984 |
| pledge_contest_delegators_all_skip20 | linear, skip top 20, 50% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 164 | 13,147 | 0% | 12% | 0% | 3% | 100% | 10,984 |
| pledge_contest_delegators_all_skip20_20 | linear, skip top 20, 20% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 164 | 21,035 | 0% | 12% | 0% | 3% | 100% | 10,984 |
| pledge_contest_delegators_skip20_20 | linear, skip top 20, pay 100, 20% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 92 | 24,377 | 0% | 14% | 0% | 4% | 100% | 9,791 |
| pledge_contest_delegators_skip20_2m5 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 2.5M ADA | 92 | 7,618 | 0% | 14% | 0% | 4% | 100% | 9,791 |
| pledge_contest_delegators_skip20_rate5 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | 92 | 458 | 0% | 0% | 0% | 0% | 100% | 9,791 |
| pledge_contest_delegators_skip20_rate10 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | 92 | 917 | 0% | 1% | 0% | 0% | 100% | 9,791 |
| skip_top20_min_pledge_by_power_1x_ycap1_5 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), delegator yield at most 1.5x flat, pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 5% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_1x_ycap2 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), delegator yield at most 2x flat, pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 5% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_1x_ycap3 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), delegator yield at most 3x flat, pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 5% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_1x_ycap5 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), delegator yield at most 5x flat, pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 6% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_flat_1x | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 4% | 0% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_sqrt_1x_ycap2 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (sqrt per DRep), delegator yield at most 2x flat, pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 5% | 0% | 0% | 100% | 1,907 |
| skip_top20_delegators_min_pledge_by_power_ycap2 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), delegator yield at most 2x flat, pledge soft cap 2x; 5M ADA | 22 | 4,748 | 0% | 4% | 0% | 0% | 100% | 1,907 |
| pledge_contest_delegators_ycap2 | linear, pay 100, 50% to delegators (by counted power), delegator yield at most 2x flat, pledge soft cap 1x; 5M ADA | 91 | 17,365 | 5% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_delegators_skip20_ycap2 | linear, skip top 20, pay 100, 50% to delegators (by counted power), delegator yield at most 2x flat, pledge soft cap 1x; 5M ADA | 92 | 15,235 | 0% | 7% | 0% | 13% | 100% | 9,791 |
| skip_top30_min_pledge_flat_1x | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 5% | 1% | 0% | 100% | 1,907 |
| skip_top50_min_pledge_flat_1x | linear, skip top 50, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 6% | 2% | 0% | 100% | 1,907 |
| skip_top70_min_pledge_flat_1x | linear, skip top 70, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 5% | 1% | 0% | 100% | 1,907 |
| skip_top100_min_pledge_flat_1x | linear, skip top 100, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 4% | 0% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_by_power_1x | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 22% | 2% | 0% | 100% | 1,907 |
| skip_top50_min_pledge_by_power_1x | linear, skip top 50, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 22% | 2% | 0% | 100% | 1,907 |
| skip_top70_min_pledge_by_power_1x | linear, skip top 70, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 22% | 1% | 0% | 100% | 1,907 |
| skip_top100_min_pledge_by_power_1x | linear, skip top 100, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 20% | 0% | 0% | 100% | 1,907 |
| skip_share88_min_pledge_flat_1x | linear, skip top 88% of power, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 6% | 2% | 0% | 100% | 1,907 |
| skip_share93_min_pledge_flat_1x | linear, skip top 93% of power, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 5% | 0% | 0% | 100% | 1,907 |
| skip_share93_min_pledge_by_power_1x | linear, skip top 93% of power, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 21% | 1% | 0% | 100% | 1,907 |
| skip_top20_min_pledge_by_power_1x_not_top50 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 22% | 2% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_flat_1x_not_top50 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 50, pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 6% | 2% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_by_power_1x_not_top50 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 22% | 2% | 0% | 100% | 1,907 |
| skip_top50_min_pledge_flat_1x_not_top70 | linear, skip top 50, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 70, pledge soft cap 1x; 5M ADA | 22 | 7,961 | 0% | 6% | 2% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_flat_1x_not_top50_hold1 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 50, pledge soft cap 1x, pledge held 1 epochs; 5M ADA | 22 | 7,961 | 0% | 6% | 2% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_flat_1x_not_top50_hold3 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 50, pledge soft cap 1x, pledge held 3 epochs; 5M ADA | 22 | 7,961 | 0% | 6% | 2% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_flat_1x_not_top50_hold18 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 50, pledge soft cap 1x, pledge held 18 epochs; 5M ADA | 22 | 7,961 | 0% | 6% | 2% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_flat_1x_not_top50_hold36 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 50, pledge soft cap 1x, pledge held 36 epochs; 5M ADA | 22 | 7,961 | 0% | 6% | 2% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_by_power_1x_not_top50_hold1 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 1 epochs; 5M ADA | 22 | 7,961 | 0% | 22% | 2% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_by_power_1x_not_top50_hold3 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 3 epochs; 5M ADA | 22 | 7,961 | 0% | 22% | 2% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_by_power_1x_not_top50_hold18 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 18 epochs; 5M ADA | 22 | 7,961 | 0% | 22% | 2% | 0% | 100% | 1,907 |
| skip_top30_min_pledge_by_power_1x_not_top50_hold36 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 36 epochs; 5M ADA | 22 | 7,961 | 0% | 22% | 2% | 0% | 100% | 1,907 |
| skip_top20_delegators_hold1 | linear, skip top 20, gate 70%, 80% to delegators (flat), pledge soft cap 2x, pledge held 1 epochs; 5M ADA | 84 | 4,683 | 0% | 3% | 0% | 34% | 100% | 8,433 |
| skip_top20_delegators_hold3 | linear, skip top 20, gate 70%, 80% to delegators (flat), pledge soft cap 2x, pledge held 3 epochs; 5M ADA | 84 | 4,683 | 0% | 3% | 0% | 34% | 100% | 8,433 |
| skip_top20_delegators_hold18 | linear, skip top 20, gate 70%, 80% to delegators (flat), pledge soft cap 2x, pledge held 18 epochs; 5M ADA | 84 | 4,683 | 0% | 3% | 0% | 34% | 100% | 8,433 |
| skip_top20_delegators_hold36 | linear, skip top 20, gate 70%, 80% to delegators (flat), pledge soft cap 2x, pledge held 36 epochs; 5M ADA | 84 | 4,683 | 0% | 3% | 0% | 34% | 100% | 8,433 |
| top100_delegators_not_top20_min_pledge_hold1 | linear, pay 100, min pledge 10k, 50% to delegators (flat), not via top 20, pledge held 1 epochs; 5M ADA | 57 | 15,576 | 53% | 0% | 0% | 16% | 100% | 2,763 |
| top100_delegators_not_top20_min_pledge_hold3 | linear, pay 100, min pledge 10k, 50% to delegators (flat), not via top 20, pledge held 3 epochs; 5M ADA | 57 | 15,576 | 53% | 0% | 0% | 16% | 100% | 2,763 |
| top100_delegators_not_top20_min_pledge_hold18 | linear, pay 100, min pledge 10k, 50% to delegators (flat), not via top 20, pledge held 18 epochs; 5M ADA | 57 | 15,576 | 53% | 0% | 0% | 16% | 100% | 2,763 |
| top100_delegators_not_top20_min_pledge_hold36 | linear, pay 100, min pledge 10k, 50% to delegators (flat), not via top 20, pledge held 36 epochs; 5M ADA | 57 | 15,576 | 53% | 0% | 0% | 16% | 100% | 2,763 |
| pledge_contest_delegators_skip20_hold1 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pledge held 1 epochs; 5M ADA | 92 | 15,235 | 0% | 14% | 0% | 4% | 100% | 9,791 |
| pledge_contest_delegators_skip20_hold3 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pledge held 3 epochs; 5M ADA | 92 | 15,235 | 0% | 14% | 0% | 4% | 100% | 9,791 |
| pledge_contest_delegators_skip20_hold18 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pledge held 18 epochs; 5M ADA | 92 | 15,235 | 0% | 14% | 0% | 4% | 100% | 9,791 |
| pledge_contest_delegators_skip20_hold36 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pledge held 36 epochs; 5M ADA | 92 | 15,235 | 0% | 14% | 0% | 4% | 100% | 9,791 |
| pledge_contest_rate5_hold1 | linear, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year, pledge held 1 epochs; 5M ADA | 91 | 917 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_rate5_hold3 | linear, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year, pledge held 3 epochs; 5M ADA | 91 | 917 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_rate5_hold18 | linear, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year, pledge held 18 epochs; 5M ADA | 91 | 917 | 5% | 0% | 0% | 0% | 100% |  |
| pledge_contest_rate5_hold36 | linear, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year, pledge held 36 epochs; 5M ADA | 91 | 917 | 5% | 0% | 0% | 0% | 100% |  |
| skip_top30_by_power_1x_not_top50 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | 79 | 8,822 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_hold3 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 3 epochs; 5M ADA | 79 | 8,822 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_hold18 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 18 epochs; 5M ADA | 79 | 8,822 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| skip_top30_by_power_1x_not_top50_hold36 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 36 epochs; 5M ADA | 79 | 8,822 | 0% | 22% | 0% | 0% | 100% | 4,362 |
| proportional_delegators_by_power_20 | linear, 20% to delegators (by counted power); 5M ADA | 193 | 15,125 | 55% | 0% | 0% | 0% | 100% | 63,839 |
| proportional_delegators_by_power_80 | linear, 80% to delegators (by counted power); 5M ADA | 193 | 3,781 | 55% | 0% | 0% | 0% | 100% | 63,839 |
| proportional_delegators_equal_20 | linear, 20% to delegators (equal per DRep); 5M ADA | 193 | 15,125 | 55% | 18% | 17% | 2% | 100% | 63,839 |
| proportional_delegators_equal_80 | linear, 80% to delegators (equal per DRep); 5M ADA | 193 | 3,781 | 55% | 70% | 70% | 10% | 100% | 63,839 |
| equal_plus_power_fee_25k | linear, 50% equal; 25k ADA proposer fee | 193 | 2,082 | 30% | 44% | 44% | 6% | 100% |  |
| proportional_fee_100k | linear; 100k ADA proposer fee | 193 | 15,798 | 55% | 0% | 0% | 0% | 100% |  |
| proportional_fee_50k | linear; 50k ADA proposer fee | 193 | 7,899 | 55% | 0% | 0% | 0% | 100% |  |
| proportional_fee_10k | linear; 10k ADA proposer fee | 193 | 1,580 | 55% | 0% | 0% | 0% | 100% |  |
| equal_fee_100k | equal; 100k ADA proposer fee | 193 | 861 | 5% | 88% | 87% | 12% | 100% |  |
| equal_fee_50k | equal; 50k ADA proposer fee | 193 | 430 | 5% | 88% | 87% | 12% | 100% |  |
| equal_fee_10k | equal; 10k ADA proposer fee | 193 | 86 | 5% | 88% | 87% | 12% | 100% |  |
| sqrt_fee_100k | power^0.5; 100k ADA proposer fee | 193 | 6,221 | 28% | 5% | 5% | 15% | 100% |  |
| sqrt_fee_50k | power^0.5; 50k ADA proposer fee | 193 | 3,110 | 28% | 5% | 5% | 15% | 100% |  |
| sqrt_fee_10k | power^0.5; 10k ADA proposer fee | 193 | 622 | 28% | 5% | 5% | 15% | 100% |  |
| capped_fee_100k | linear, cap 20M; 100k ADA proposer fee | 193 | 2,658 | 16% | 0% | 0% | 30% | 100% |  |
| capped_fee_50k | linear, cap 20M; 50k ADA proposer fee | 193 | 1,329 | 16% | 0% | 0% | 30% | 100% |  |
| capped_fee_10k | linear, cap 20M; 10k ADA proposer fee | 193 | 266 | 16% | 0% | 0% | 30% | 100% |  |
| middle_out_fee_100k | equal, skip top 10, pay 100; 100k ADA proposer fee | 100 | 1,556 | 0% | 1% | 0% | 24% | 100% |  |
| middle_out_fee_50k | equal, skip top 10, pay 100; 50k ADA proposer fee | 100 | 778 | 0% | 1% | 0% | 24% | 100% |  |
| middle_out_fee_10k | equal, skip top 10, pay 100; 10k ADA proposer fee | 100 | 156 | 0% | 1% | 0% | 24% | 100% |  |
| activity_gate_fee_100k | linear, gate 70%; 100k ADA proposer fee | 102 | 17,469 | 54% | 0% | 0% | 0% | 100% |  |
| activity_gate_fee_50k | linear, gate 70%; 50k ADA proposer fee | 102 | 8,735 | 54% | 0% | 0% | 0% | 100% |  |
| activity_gate_fee_10k | linear, gate 70%; 10k ADA proposer fee | 102 | 1,747 | 54% | 0% | 0% | 0% | 100% |  |
| rationale_bonus_fee_100k | power^0.5, rationale +100%; 100k ADA proposer fee | 193 | 7,793 | 29% | 6% | 6% | 18% | 100% |  |
| rationale_bonus_fee_50k | power^0.5, rationale +100%; 50k ADA proposer fee | 193 | 3,897 | 29% | 6% | 6% | 18% | 100% |  |
| rationale_bonus_fee_10k | power^0.5, rationale +100%; 10k ADA proposer fee | 193 | 779 | 29% | 6% | 6% | 18% | 100% |  |
| small_drep_floor_fee_100k | power^0.5, min 100k, min 10 delegators; 100k ADA proposer fee | 126 | 6,510 | 29% | 1% | 0% | 15% | 100% |  |
| small_drep_floor_fee_50k | power^0.5, min 100k, min 10 delegators; 50k ADA proposer fee | 126 | 3,255 | 29% | 1% | 0% | 15% | 100% |  |
| small_drep_floor_fee_10k | power^0.5, min 100k, min 10 delegators; 10k ADA proposer fee | 126 | 651 | 29% | 1% | 0% | 15% | 100% |  |
| delegator_flat_fee_100k | linear, 80% to delegators (flat); 100k ADA proposer fee | 193 | 3,160 | 55% | 0% | 0% | 0% | 100% | 63,839 |
| delegator_flat_fee_50k | linear, 80% to delegators (flat); 50k ADA proposer fee | 193 | 1,580 | 55% | 0% | 0% | 0% | 100% | 63,839 |
| delegator_flat_fee_10k | linear, 80% to delegators (flat); 10k ADA proposer fee | 193 | 316 | 55% | 0% | 0% | 0% | 100% | 63,839 |
| delegator_passthrough_sqrt_fee_100k | power^0.5, 80% to delegators (passthrough); 100k ADA proposer fee | 193 | 1,244 | 28% | 5% | 5% | 15% | 100% | 63,839 |
| delegator_passthrough_sqrt_fee_50k | power^0.5, 80% to delegators (passthrough); 50k ADA proposer fee | 193 | 622 | 28% | 5% | 5% | 15% | 100% | 63,839 |
| delegator_passthrough_sqrt_fee_10k | power^0.5, 80% to delegators (passthrough); 10k ADA proposer fee | 193 | 124 | 28% | 5% | 5% | 15% | 100% | 63,839 |
| pledge_soft_cap_fee_100k | linear, pledge soft cap 1000x; 100k ADA proposer fee | 180 | 29,048 | 49% | 0% | 0% | 0% | 100% |  |
| pledge_soft_cap_fee_50k | linear, pledge soft cap 1000x; 50k ADA proposer fee | 180 | 14,524 | 49% | 0% | 0% | 0% | 100% |  |
| pledge_soft_cap_fee_10k | linear, pledge soft cap 1000x; 10k ADA proposer fee | 180 | 2,905 | 49% | 0% | 0% | 0% | 100% |  |
| pledge_hard_cap_fee_100k | linear, pledge hard cap 1000x; 100k ADA proposer fee | 180 | 29,048 | 49% | 0% | 0% | 0% | 17% |  |
| pledge_hard_cap_fee_50k | linear, pledge hard cap 1000x; 50k ADA proposer fee | 180 | 14,524 | 49% | 0% | 0% | 0% | 17% |  |
| pledge_hard_cap_fee_10k | linear, pledge hard cap 1000x; 10k ADA proposer fee | 180 | 2,905 | 49% | 0% | 0% | 0% | 17% |  |
| top_m_equal_fee_100k | equal, pay 100; 100k ADA proposer fee | 100 | 1,507 | 9% | 0% | 0% | 23% | 100% |  |
| top_m_equal_fee_50k | equal, pay 100; 50k ADA proposer fee | 100 | 754 | 9% | 0% | 0% | 23% | 100% |  |
| top_m_equal_fee_10k | equal, pay 100; 10k ADA proposer fee | 100 | 151 | 9% | 0% | 0% | 23% | 100% |  |
| top_m_proportional_fee_100k | linear, pay 100; 100k ADA proposer fee | 100 | 15,881 | 55% | 0% | 0% | 0% | 100% |  |
| top_m_proportional_fee_50k | linear, pay 100; 50k ADA proposer fee | 100 | 7,940 | 55% | 0% | 0% | 0% | 100% |  |
| top_m_proportional_fee_10k | linear, pay 100; 10k ADA proposer fee | 100 | 1,588 | 55% | 0% | 0% | 0% | 100% |  |
| threshold_k_fee_100k | equal, award cap 1%, min 1.00% of power; 100k ADA proposer fee | 21 | 1,160 | 43% | 0% | 0% | 4% | 100% |  |
| threshold_k_fee_50k | equal, award cap 1%, min 1.00% of power; 50k ADA proposer fee | 21 | 580 | 43% | 0% | 0% | 4% | 100% |  |
| threshold_k_fee_10k | equal, award cap 1%, min 1.00% of power; 10k ADA proposer fee | 21 | 116 | 43% | 0% | 0% | 4% | 100% |  |
| threshold_k_proportional_fee_100k | linear, min 1.00% of power; 100k ADA proposer fee | 21 | 19,519 | 68% | 0% | 0% | 0% | 100% |  |
| threshold_k_proportional_fee_50k | linear, min 1.00% of power; 50k ADA proposer fee | 21 | 9,760 | 68% | 0% | 0% | 0% | 100% |  |
| threshold_k_proportional_fee_10k | linear, min 1.00% of power; 10k ADA proposer fee | 21 | 1,952 | 68% | 0% | 0% | 0% | 100% |  |
| equal_plus_power_fee_100k | linear, 50% equal; 100k ADA proposer fee | 193 | 8,329 | 30% | 44% | 44% | 6% | 100% |  |
| equal_plus_power_fee_50k | linear, 50% equal; 50k ADA proposer fee | 193 | 4,165 | 30% | 44% | 44% | 6% | 100% |  |
| equal_plus_power_fee_10k | linear, 50% equal; 10k ADA proposer fee | 193 | 833 | 30% | 44% | 44% | 6% | 100% |  |
| exclude_k_pay_n_fee_100k | equal, 10 ADA per vote, skip top 10, pay 200 (roll-down); 100k ADA proposer fee | 184 | 12 | 0% | 1% | 1% | 0% | 100% |  |
| exclude_k_pay_n_fee_50k | equal, 10 ADA per vote, skip top 10, pay 200 (roll-down); 50k ADA proposer fee | 184 | 12 | 0% | 2% | 2% | 0% | 100% |  |
| exclude_k_pay_n_fee_10k | equal, 10 ADA per vote, skip top 10, pay 200 (roll-down); 10k ADA proposer fee | 184 | 12 | 0% | 8% | 8% | 2% | 100% |  |
| top_haircut_fee_100k | linear, top 20 at 25%, min 10 delegators, gate 70%; 100k ADA proposer fee | 80 | 10,544 | 33% | 0% | 0% | 19% | 100% |  |
| top_haircut_fee_50k | linear, top 20 at 25%, min 10 delegators, gate 70%; 50k ADA proposer fee | 80 | 5,272 | 33% | 0% | 0% | 19% | 100% |  |
| top_haircut_fee_10k | linear, top 20 at 25%, min 10 delegators, gate 70%; 10k ADA proposer fee | 80 | 1,054 | 33% | 0% | 0% | 19% | 100% |  |
| top_100_gated_fee_100k | equal, pay 100, gate 70%; 100k ADA proposer fee | 100 | 1,199 | 6% | 8% | 7% | 19% | 100% |  |
| top_100_gated_fee_50k | equal, pay 100, gate 70%; 50k ADA proposer fee | 100 | 599 | 6% | 8% | 7% | 19% | 100% |  |
| top_100_gated_fee_10k | equal, pay 100, gate 70%; 10k ADA proposer fee | 100 | 120 | 6% | 8% | 7% | 19% | 100% |  |
| delegators_first_fee_100k | linear, award cap 10%, gate 70%, 90% to delegators (flat); 100k ADA proposer fee | 102 | 1,160 | 50% | 0% | 0% | 1% | 100% | 47,097 |
| delegators_first_fee_50k | linear, award cap 10%, gate 70%, 90% to delegators (flat); 50k ADA proposer fee | 102 | 580 | 50% | 0% | 0% | 1% | 100% | 47,097 |
| delegators_first_fee_10k | linear, award cap 10%, gate 70%, 90% to delegators (flat); 10k ADA proposer fee | 102 | 116 | 50% | 0% | 0% | 1% | 100% | 47,097 |
| delegator_count_sqrt_fee_100k | delegators^0.5, award cap 5%; 100k ADA proposer fee | 190 | 5,802 | 27% | 64% | 59% | 22% | 100% |  |
| delegator_count_sqrt_fee_50k | delegators^0.5, award cap 5%; 50k ADA proposer fee | 190 | 2,901 | 27% | 64% | 59% | 22% | 100% |  |
| delegator_count_sqrt_fee_10k | delegators^0.5, award cap 5%; 10k ADA proposer fee | 190 | 580 | 27% | 64% | 59% | 22% | 100% |  |
| pledge_soft_cap_skip20_fee_100k | linear, skip top 20, pledge soft cap 1x; 100k ADA proposer fee | 164 | 21,970 | 0% | 12% | 0% | 3% | 100% |  |
| pledge_soft_cap_skip20_fee_50k | linear, skip top 20, pledge soft cap 1x; 50k ADA proposer fee | 164 | 10,985 | 0% | 12% | 0% | 3% | 100% |  |
| pledge_soft_cap_skip20_fee_10k | linear, skip top 20, pledge soft cap 1x; 10k ADA proposer fee | 164 | 2,197 | 0% | 12% | 0% | 3% | 100% |  |
| pledge_soft_cap_skip10_fee_100k | linear, skip top 10, pledge soft cap 2x; 100k ADA proposer fee | 172 | 16,668 | 0% | 8% | 0% | 3% | 100% |  |
| pledge_soft_cap_skip10_fee_50k | linear, skip top 10, pledge soft cap 2x; 50k ADA proposer fee | 172 | 8,334 | 0% | 8% | 0% | 3% | 100% |  |
| pledge_soft_cap_skip10_fee_10k | linear, skip top 10, pledge soft cap 2x; 10k ADA proposer fee | 172 | 1,667 | 0% | 8% | 0% | 3% | 100% |  |
| pledge_soft_cap_capped_fee_100k | linear, cap 5M, pledge soft cap 1x; 100k ADA proposer fee | 180 | 21,133 | 4% | 12% | 0% | 0% | 100% |  |
| pledge_soft_cap_capped_fee_50k | linear, cap 5M, pledge soft cap 1x; 50k ADA proposer fee | 180 | 10,567 | 4% | 12% | 0% | 0% | 100% |  |
| pledge_soft_cap_capped_fee_10k | linear, cap 5M, pledge soft cap 1x; 10k ADA proposer fee | 180 | 2,113 | 4% | 12% | 0% | 0% | 100% |  |
| pledge_backed_delegators_fee_100k | linear, cap 5M, 80% to delegators (passthrough), pledge soft cap 1x; 100k ADA proposer fee | 180 | 4,227 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| pledge_backed_delegators_fee_50k | linear, cap 5M, 80% to delegators (passthrough), pledge soft cap 1x; 50k ADA proposer fee | 180 | 2,113 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| pledge_backed_delegators_fee_10k | linear, cap 5M, 80% to delegators (passthrough), pledge soft cap 1x; 10k ADA proposer fee | 180 | 423 | 4% | 12% | 0% | 0% | 100% | 60,816 |
| skip_top20_delegators_fee_100k | linear, skip top 20, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 100k ADA proposer fee | 84 | 3,913 | 0% | 3% | 0% | 34% | 100% | 8,433 |
| skip_top20_delegators_fee_50k | linear, skip top 20, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 50k ADA proposer fee | 84 | 1,956 | 0% | 3% | 0% | 34% | 100% | 8,433 |
| skip_top20_delegators_fee_10k | linear, skip top 20, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 10k ADA proposer fee | 84 | 391 | 0% | 3% | 0% | 34% | 100% | 8,433 |
| haircut_top20_delegators_fee_100k | linear, top 20 at 25%, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 100k ADA proposer fee | 96 | 3,912 | 0% | 3% | 0% | 0% | 100% | 45,017 |
| haircut_top20_delegators_fee_50k | linear, top 20 at 25%, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 50k ADA proposer fee | 96 | 1,956 | 0% | 3% | 0% | 0% | 100% | 45,017 |
| haircut_top20_delegators_fee_10k | linear, top 20 at 25%, gate 70%, 80% to delegators (flat), pledge soft cap 2x; 10k ADA proposer fee | 96 | 391 | 0% | 3% | 0% | 0% | 100% | 45,017 |
| small_drep_delegators_fee_100k | power^0.5, min 100k, min 10 delegators, 80% to delegators (passthrough), pledge soft cap 1x; 100k ADA proposer fee | 115 | 1,685 | 6% | 18% | 9% | 8% | 100% | 60,161 |
| small_drep_delegators_fee_50k | power^0.5, min 100k, min 10 delegators, 80% to delegators (passthrough), pledge soft cap 1x; 50k ADA proposer fee | 115 | 842 | 6% | 18% | 9% | 8% | 100% | 60,161 |
| small_drep_delegators_fee_10k | power^0.5, min 100k, min 10 delegators, 80% to delegators (passthrough), pledge soft cap 1x; 10k ADA proposer fee | 115 | 168 | 6% | 18% | 9% | 8% | 100% | 60,161 |
| delegators_not_top20_fee_100k | linear, 50% to delegators (flat), not via top 20; 100k ADA proposer fee | 193 | 7,899 | 55% | 0% | 0% | 19% | 100% | 12,297 |
| delegators_not_top20_fee_50k | linear, 50% to delegators (flat), not via top 20; 50k ADA proposer fee | 193 | 3,949 | 55% | 0% | 0% | 19% | 100% | 12,297 |
| delegators_not_top20_fee_10k | linear, 50% to delegators (flat), not via top 20; 10k ADA proposer fee | 193 | 790 | 55% | 0% | 0% | 19% | 100% | 12,297 |
| top100_delegators_not_top20_fee_100k | linear, pay 100, 50% to delegators (flat), not via top 20; 100k ADA proposer fee | 100 | 7,940 | 55% | 0% | 0% | 20% | 100% | 10,553 |
| top100_delegators_not_top20_fee_50k | linear, pay 100, 50% to delegators (flat), not via top 20; 50k ADA proposer fee | 100 | 3,970 | 55% | 0% | 0% | 20% | 100% | 10,553 |
| top100_delegators_not_top20_fee_10k | linear, pay 100, 50% to delegators (flat), not via top 20; 10k ADA proposer fee | 100 | 794 | 55% | 0% | 0% | 20% | 100% | 10,553 |
| pledge_contest_fee_100k | linear, pay 100, pledge soft cap 1x; 100k ADA proposer fee | 91 | 29,018 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_fee_50k | linear, pay 100, pledge soft cap 1x; 50k ADA proposer fee | 91 | 14,509 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_fee_10k | linear, pay 100, pledge soft cap 1x; 10k ADA proposer fee | 91 | 2,902 | 5% | 0% | 0% | 1% | 100% |  |
| pledge_contest_delegators_fee_100k | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 100k ADA proposer fee | 91 | 14,509 | 5% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_delegators_fee_50k | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 50k ADA proposer fee | 91 | 7,255 | 5% | 0% | 0% | 1% | 100% | 59,191 |
| pledge_contest_delegators_fee_10k | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 10k ADA proposer fee | 91 | 1,451 | 5% | 0% | 0% | 1% | 100% | 59,191 |

## Scorecard: named schemes at the same budget

100 seeds per scheme and scenario. Unpaid baseline: Delegated ADA casting an explicit vote 25.3 points; DReps needed for 2/3 of voting power 19.6; Voting power backed by the DRep's pledge 0.71 points. Cells are the change against unpaid in the `central` scenario ± 95%; the marks use all of `low`, `central`, `high`.

| scheme | Participation (points) | Decentralisation (DReps) | Skin in the game (points) | Reward sustainability (M ADA a year) | Sybil resistance (% of budget) |
|---|---|---|---|---|---|
| proportional | +4.4 ± 0.1 ▲ | -2.0 ± 0.2 ▼ | -0.01 ± 0.00 | 10.1M | 0% |
| equal | +3.5 ± 0.1 ▲ | +0.2 ± 0.2 | +0.01 ± 0.00 | 10.1M | 87% |
| sqrt | +4.6 ± 0.1 ▲ | -1.0 ± 0.2 ▽ | -0.00 ± 0.00 | 10.1M | 15% |
| capped | +4.5 ± 0.1 ▲ | -0.3 ± 0.2 | -0.00 ± 0.00 | 10.1M | 30% |
| middle_out | +2.6 ± 0.1 ▲ | +1.9 ± 0.3 △ | -0.00 ± 0.00 | 10.1M | 24% |
| activity_gate | +4.5 ± 0.1 ▲ | -2.1 ± 0.2 ▼ | -0.01 ± 0.00 | 10.1M | 0% |
| rationale_bonus | +4.5 ± 0.1 ▲ | -1.2 ± 0.2 ▽ | -0.00 ± 0.00 | 10.1M | 18% |
| small_drep_floor | +4.5 ± 0.1 ▲ | -1.3 ± 0.2 ▽ | -0.01 ± 0.00 | 10.1M | 15% |
| delegator_flat | +3.6 ± 0.1 ▲ | -1.9 ± 0.2 ▼ | -0.02 ± 0.00 | 10.1M | 0% |
| delegator_passthrough_sqrt | +3.5 ± 0.1 ▲ | -0.9 ± 0.2 ▽ | -0.01 ± 0.00 | 10.1M | 15% |
| pledge_soft_cap | +4.0 ± 0.1 ▲ | -1.8 ± 0.2 ▽ | +0.01 ± 0.00 | 10.1M | 0% |
| pledge_hard_cap | -17.1 ± 0.2 ▼ | -1.7 ± 0.3 ▼ | +1.47 ± 0.02 ▲ | 10.1M | 0% |
| top_m_equal | +4.3 ± 0.1 ▲ | -0.1 ± 0.2 | -0.01 ± 0.00 | 10.1M | 23% |
| top_m_proportional | +4.4 ± 0.1 ▲ | -2.1 ± 0.2 ▼ | -0.01 ± 0.00 | 10.1M | 0% |
| threshold_k | +3.5 ± 0.1 ▲ | -2.8 ± 0.2 ▼ | -0.01 ± 0.00 | 9.2M | 4% |
| threshold_k_proportional | +3.5 ± 0.1 ▲ | -3.3 ± 0.2 ▼ | -0.01 ± 0.00 | 10.1M | 0% |
| equal_plus_power | +4.3 ± 0.1 ▲ | -1.4 ± 0.2 ▽ | +0.00 ± 0.00 | 10.1M | 44% |
| exclude_k_pay_n | +0.2 ± 0.0 | +0.2 ± 0.1 | +0.00 ± 0.00 | 0.1M | 1% |
| top_haircut | +4.6 ± 0.1 ▲ | -1.3 ± 0.2 ▽ | -0.00 ± 0.00 | 10.1M | 19% |
| top_100_gated | +4.3 ± 0.1 ▲ | -0.2 ± 0.2 | -0.00 ± 0.00 | 10.1M | 19% |
| delegators_first | +3.2 ± 0.1 ▲ | -1.8 ± 0.2 ▼ | -0.02 ± 0.00 | 10.1M | 1% |
| delegator_count_sqrt | +4.2 ± 0.1 ▲ | -1.1 ± 0.2 ▽ | -0.00 ± 0.00 | 10.1M | 59% |
| pledge_soft_cap_skip20 | +1.4 ± 0.1 △ | +2.3 ± 0.2 △ | +0.57 ± 0.01 △ | 10.1M | 3% |
| pledge_soft_cap_skip10 | +2.2 ± 0.1 △ | +1.2 ± 0.2 △ | +0.50 ± 0.01 △ | 10.1M | 3% |
| pledge_soft_cap_capped | +3.7 ± 0.1 △ | -0.6 ± 0.2 | +0.60 ± 0.01 △ | 10.1M | 0% |
| pledge_backed_delegators | +2.2 ± 0.1 △ | +0.1 ± 0.2 △ | +0.41 ± 0.01 △ | 10.1M | 0% |
| skip_top20_delegators | +1.6 ± 0.1 △ | +2.4 ± 0.3 △ | +0.24 ± 0.01 △ | 10.1M | 34% |
| haircut_top20_delegators | +2.1 ± 0.1 △ | -0.6 ± 0.2 | +0.41 ± 0.01 △ | 10.1M | 0% |
| small_drep_delegators | +2.7 ± 0.1 △ | -0.3 ± 0.2 | +0.34 ± 0.01 △ | 10.1M | 9% |
| delegators_not_top20 | +4.3 ± 0.1 ▲ | -1.6 ± 0.2 ▽ | -0.02 ± 0.00 | 10.1M | 19% |
| top100_delegators_not_top20 | +4.3 ± 0.1 ▲ | -1.7 ± 0.2 ▽ | -0.02 ± 0.00 | 10.1M | 20% |
| pledge_contest | +4.0 ± 0.1 △ | -1.5 ± 0.2 ▽ | +0.75 ± 0.02 △ | 10.1M | 1% |
| pledge_contest_delegators | +3.5 ± 0.1 △ | -1.1 ± 0.2 ▽ | +0.82 ± 0.02 △ | 10.1M | 1% |

![scorecard](figures/scorecard.png)

### Which assumption each result rests on

Each column switches on one response channel at its central strength and leaves the others off. A scheme whose result comes from one channel stands or falls with that assumption. With every channel off, paying changes nothing (a hard cap on voting power excepted).

Participation: change in Delegated ADA casting an explicit vote (points)

| scheme | voting only | yield only | reinvest only | pledge only | central |
|---|---|---|---|---|---|
| proportional | +4.3 | +0.0 | +0.2 | +0.0 | +4.4 |
| equal | +3.4 | +0.0 | +0.2 | +0.0 | +3.5 |
| sqrt | +4.4 | +0.0 | +0.2 | +0.0 | +4.6 |
| capped | +4.4 | +0.0 | +0.2 | +0.0 | +4.5 |
| middle_out | +2.5 | +0.0 | +0.1 | +0.0 | +2.6 |
| activity_gate | +4.3 | +0.0 | +0.4 | +0.0 | +4.5 |
| rationale_bonus | +4.4 | +0.0 | +0.2 | +0.0 | +4.5 |
| small_drep_floor | +4.4 | +0.0 | +0.2 | +0.0 | +4.5 |
| delegator_flat | +3.1 | +0.3 | +0.2 | +0.0 | +3.6 |
| delegator_passthrough_sqrt | +3.1 | +0.2 | +0.2 | +0.0 | +3.5 |
| pledge_soft_cap | +2.1 | +0.0 | -0.0 | +0.0 | +4.0 |
| pledge_hard_cap | -20.3 | -21.6 | -21.1 | -18.8 | -17.1 |
| top_m_equal | +4.2 | +0.0 | +0.2 | +0.0 | +4.3 |
| top_m_proportional | +4.3 | +0.0 | +0.2 | +0.0 | +4.4 |
| threshold_k | +3.3 | +0.0 | +0.2 | +0.0 | +3.5 |
| threshold_k_proportional | +3.3 | +0.0 | +0.3 | +0.0 | +3.5 |
| equal_plus_power | +4.2 | +0.0 | +0.2 | +0.0 | +4.3 |
| exclude_k_pay_n | +0.2 | +0.0 | +0.0 | +0.0 | +0.2 |
| top_haircut | +4.5 | +0.0 | +0.3 | +0.0 | +4.6 |
| top_100_gated | +4.1 | +0.0 | +0.3 | +0.0 | +4.3 |
| delegators_first | +2.7 | +0.4 | +0.2 | +0.0 | +3.2 |
| delegator_count_sqrt | +4.1 | +0.0 | +0.2 | +0.0 | +4.2 |
| pledge_soft_cap_skip20 | +0.4 | +0.0 | -0.0 | +0.1 | +1.4 |
| pledge_soft_cap_skip10 | +0.5 | +0.0 | -0.0 | +0.1 | +2.2 |
| pledge_soft_cap_capped | +1.2 | +0.0 | -0.0 | +0.1 | +3.7 |
| pledge_backed_delegators | +0.8 | +0.2 | -0.1 | +0.1 | +2.2 |
| skip_top20_delegators | +0.3 | +0.9 | +0.0 | +0.0 | +1.6 |
| haircut_top20_delegators | +0.7 | +0.4 | -0.0 | +0.1 | +2.1 |
| small_drep_delegators | +1.3 | +0.2 | -0.0 | +0.1 | +2.7 |
| delegators_not_top20 | +3.8 | +0.4 | +0.2 | +0.0 | +4.3 |
| top100_delegators_not_top20 | +3.8 | +0.4 | +0.2 | +0.0 | +4.3 |
| pledge_contest | +1.2 | +0.0 | -0.0 | +0.1 | +4.0 |
| pledge_contest_delegators | +1.0 | +0.2 | -0.0 | +0.1 | +3.5 |

Decentralisation: change in DReps needed for 2/3 of voting power (DReps)

| scheme | voting only | yield only | reinvest only | pledge only | central |
|---|---|---|---|---|---|
| proportional | +0.1 | +0.0 | -2.2 | +0.0 | -2.0 |
| equal | +0.3 | +0.0 | -0.3 | +0.0 | +0.2 |
| sqrt | +0.3 | +0.0 | -1.4 | +0.0 | -1.0 |
| capped | +0.3 | +0.0 | -0.8 | +0.0 | -0.3 |
| middle_out | +0.7 | +0.0 | +1.2 | +0.0 | +1.9 |
| activity_gate | +0.1 | +0.0 | -2.3 | +0.0 | -2.1 |
| rationale_bonus | +0.2 | +0.0 | -1.4 | +0.0 | -1.2 |
| small_drep_floor | +0.1 | +0.0 | -1.5 | +0.0 | -1.3 |
| delegator_flat | -0.1 | -0.3 | -1.9 | +0.0 | -1.9 |
| delegator_passthrough_sqrt | +0.2 | +0.0 | -1.2 | +0.0 | -0.9 |
| pledge_soft_cap | +0.1 | +0.0 | -0.8 | -0.0 | -1.8 |
| pledge_hard_cap | -12.9 | -12.9 | -14.1 | +0.0 | -1.7 |
| top_m_equal | +0.3 | +0.0 | -0.6 | +0.0 | -0.1 |
| top_m_proportional | +0.1 | +0.0 | -2.3 | +0.0 | -2.1 |
| threshold_k | -0.3 | +0.0 | -2.6 | +0.0 | -2.8 |
| threshold_k_proportional | -0.4 | +0.0 | -3.2 | +0.0 | -3.3 |
| equal_plus_power | +0.2 | +0.0 | -1.7 | +0.0 | -1.4 |
| exclude_k_pay_n | +0.1 | +0.0 | +0.1 | +0.0 | +0.2 |
| top_haircut | +0.0 | +0.0 | -1.6 | +0.0 | -1.3 |
| top_100_gated | +0.3 | +0.0 | -0.8 | +0.0 | -0.2 |
| delegators_first | -0.1 | -0.2 | -1.5 | +0.0 | -1.8 |
| delegator_count_sqrt | +0.1 | +0.0 | -1.4 | +0.0 | -1.1 |
| pledge_soft_cap_skip20 | +0.3 | +0.0 | +0.8 | +0.2 | +2.3 |
| pledge_soft_cap_skip10 | +0.3 | +0.0 | +0.7 | +0.2 | +1.2 |
| pledge_soft_cap_capped | +0.1 | +0.0 | -0.2 | +0.2 | -0.6 |
| pledge_backed_delegators | +0.1 | +0.8 | -0.0 | +0.1 | +0.1 |
| skip_top20_delegators | +0.2 | +1.0 | +0.4 | +0.1 | +2.4 |
| haircut_top20_delegators | +0.1 | -0.3 | +0.3 | +0.1 | -0.6 |
| small_drep_delegators | +0.0 | +0.7 | -0.1 | +0.0 | -0.3 |
| delegators_not_top20 | -0.0 | +0.4 | -2.2 | +0.0 | -1.6 |
| top100_delegators_not_top20 | +0.0 | +0.4 | -2.2 | +0.0 | -1.7 |
| pledge_contest | -0.0 | +0.0 | -0.4 | +0.1 | -1.5 |
| pledge_contest_delegators | +0.0 | +0.5 | -0.4 | +0.2 | -1.1 |

Skin in the game: change in Voting power backed by the DRep's pledge (points)

| scheme | voting only | yield only | reinvest only | pledge only | central |
|---|---|---|---|---|---|
| proportional | -0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| equal | +0.01 | +0.00 | -0.00 | +0.00 | +0.01 |
| sqrt | +0.00 | +0.00 | -0.00 | +0.00 | -0.00 |
| capped | -0.00 | +0.00 | -0.00 | +0.00 | -0.00 |
| middle_out | +0.00 | +0.00 | -0.00 | +0.00 | -0.00 |
| activity_gate | -0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| rationale_bonus | -0.00 | +0.00 | -0.00 | +0.00 | -0.00 |
| small_drep_floor | -0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| delegator_flat | -0.00 | -0.01 | -0.00 | +0.00 | -0.02 |
| delegator_passthrough_sqrt | -0.00 | -0.00 | -0.00 | +0.00 | -0.01 |
| pledge_soft_cap | +0.00 | +0.00 | -0.00 | +0.02 | +0.01 |
| pledge_hard_cap | +3.41 | +3.51 | +2.93 | +1.52 | +1.47 |
| top_m_equal | -0.00 | +0.00 | -0.00 | +0.00 | -0.01 |
| top_m_proportional | -0.01 | +0.00 | -0.01 | +0.00 | -0.01 |
| threshold_k | -0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| threshold_k_proportional | -0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| equal_plus_power | +0.01 | +0.00 | -0.00 | +0.00 | +0.00 |
| exclude_k_pay_n | -0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| top_haircut | -0.00 | +0.00 | -0.01 | +0.00 | -0.00 |
| top_100_gated | +0.00 | +0.00 | -0.00 | +0.00 | -0.00 |
| delegators_first | -0.00 | -0.02 | -0.00 | +0.00 | -0.02 |
| delegator_count_sqrt | +0.00 | +0.00 | -0.01 | +0.00 | -0.00 |
| pledge_soft_cap_skip20 | +0.01 | +0.00 | +0.00 | +0.50 | +0.57 |
| pledge_soft_cap_skip10 | +0.01 | +0.00 | +0.01 | +0.45 | +0.50 |
| pledge_soft_cap_capped | +0.01 | +0.00 | +0.00 | +0.57 | +0.60 |
| pledge_backed_delegators | +0.01 | +0.03 | +0.00 | +0.42 | +0.41 |
| skip_top20_delegators | +0.01 | -0.05 | -0.00 | +0.22 | +0.24 |
| haircut_top20_delegators | +0.01 | -0.02 | +0.00 | +0.39 | +0.41 |
| small_drep_delegators | +0.00 | +0.00 | -0.00 | +0.35 | +0.34 |
| delegators_not_top20 | -0.01 | -0.02 | -0.01 | +0.00 | -0.02 |
| top100_delegators_not_top20 | -0.00 | -0.02 | -0.01 | +0.00 | -0.02 |
| pledge_contest | +0.00 | +0.00 | +0.00 | +0.72 | +0.75 |
| pledge_contest_delegators | +0.00 | +0.01 | +0.00 | +0.69 | +0.82 |

### Stress tests

Scenarios outside the ranking, each the reactions of a ranked scenario (named first) with one thing changed.

A wealthy newcomer self-delegates each epoch the part of its ADA that earns the most over the return it wants on that ADA and the cost of voting on everything: `central_whale` 100M ADA wanting 5% a year (1% of the pay or more under 146 of 290 paid designs); `central_whale_idle` 100M ADA wanting 1% a year (1% of the pay or more under 182 of 290 paid designs); `central_whale_split` 100M ADA wanting 1% a year, over as many as 20 DReps (1% of the pay or more under 209 of 290 paid designs); `central_whale_stays` 100M ADA wanting 1% a year, over as many as 20 DReps, expecting 73 more epochs of pay after the programme (1% of the pay or more under 209 of 290 paid designs); `low_whale_split` 100M ADA wanting 1% a year, over as many as 20 DReps (1% of the pay or more under 210 of 290 paid designs). Cells are its share of all that is paid, with the ADA it self-delegates and the DReps it runs, and the share of all voting power its DReps hold, with what others delegate to them; the last columns are the change against unpaid in DReps holding two thirds of the voting power without the newcomer and with it, counting its DReps as one. The 25 designs with the highest net benefit in `central` (from these runs, at the ranking's values; fee variants left out):

| scheme | net benefit, `central` | `central_whale` | `central_whale_idle` | `central_whale_split` | `central_whale_stays` | `low_whale_split` | DReps holding ⅔: `central` → `central_whale_split` | DReps holding ⅔: `central` → `central_whale_stays` | DReps holding ⅔: `low` → `low_whale_split` |
|---|---|---|---|---|---|---|---|---|---|
| pledge_contest_1m | +0.7M | 9% (2M; 0% of power) | 61% (50M; 2% of power) | 61% (50M in 8; 2% of power) | 61% (50M in 8; 2% of power) | 75% (36M in 8; 1% of power) | -1.4 → -0.7 | -1.4 → -0.7 | -0.0 → +0.4 |
| pledge_contest_delegators_skip20_rate10 | +0.4M | 40% (10M; 2% of power) | 40% (10M; 2% of power) | 72% (99M in 15; 6% of power) | 72% (99M in 15; 6% of power) | 83% (99M in 12; 4% of power) | +0.8 → -0.3 | +0.8 → -0.3 | +0.1 → +0.0 |
| pledge_contest_10m_rate10 | +0.3M | 70% (100M; 3% of power) | 70% (100M; 3% of power) | 70% (100M in 1; 3% of power) | 70% (100M in 1; 3% of power) | 91% (100M in 1; 3% of power) | -1.5 → -1.3 | -1.5 → -1.3 | +0.0 → +0.2 |
| pledge_contest_rate10 | +0.3M | 64% (67M; 3% of power) | 71% (100M; 3% of power) | 72% (100M in 15; 3% of power) | 72% (100M in 15; 3% of power) | 91% (100M in 9; 3% of power) | -1.5 → -1.1 | -1.5 → -1.1 | +0.0 → +0.1 |
| exclude_k_pay_n | +0.3M | 0% (0M; 0% of power) | 0% (0M; 0% of power) | 0% (0M in 0; 0% of power) | 0% (0M in 0; 0% of power) | 0% (0M in 0; 0% of power) | +0.2 → +0.1 | +0.2 → +0.1 | -0.0 → +0.0 |
| pledge_contest_rate5 | +0.2M | 0% (0M; 0% of power) | 78% (100M; 4% of power) | 78% (100M in 1; 4% of power) | 78% (100M in 1; 4% of power) | 92% (100M in 1; 3% of power) | -1.5 → -1.3 | -1.5 → -1.3 | +0.0 → +0.1 |
| pledge_contest_rate2 | +0.2M | 0% (0M; 0% of power) | 91% (100M; 4% of power) | 91% (100M in 1; 4% of power) | 91% (100M in 1; 4% of power) | 92% (100M in 1; 3% of power) | +0.0 → -0.2 | +0.0 → -0.2 | +0.1 → +0.2 |
| pledge_contest_delegators_skip20_2m5 | +0.1M | 26% (12M; 1% of power) | 27% (13M; 2% of power) | 67% (89M in 11; 4% of power) | 67% (89M in 11; 4% of power) | 74% (67M in 10; 2% of power) | +1.8 → +0.8 | +1.8 → +0.8 | +0.6 → +0.5 |
| pledge_contest_rate5_hold1 | +0.1M | 0% (0M; 0% of power) | 90% (100M; 5% of power) | 92% (100M in 20; 4% of power) | 92% (100M in 20; 4% of power) | 93% (100M in 20; 3% of power) | +0.1 → -0.2 | +0.1 → -0.2 | +0.0 → -0.0 |
| pledge_contest_rate5_hold3 | +0.1M | 0% (0M; 0% of power) | 90% (100M; 4% of power) | 92% (100M in 20; 4% of power) | 92% (100M in 20; 4% of power) | 93% (100M in 20; 3% of power) | +0.1 → -0.2 | +0.1 → -0.2 | +0.0 → +0.0 |
| pledge_contest_rate5_hold18 | +0.1M | 0% (0M; 0% of power) | 82% (100M; 3% of power) | 83% (97M in 19; 3% of power) | 86% (100M in 20; 3% of power) | 85% (97M in 19; 3% of power) | +0.1 → +0.2 | +0.1 → +0.2 | +0.0 → +0.2 |
| pledge_contest_rate5_hold36 | +0.1M | 0% (0M; 0% of power) | 0% (0M; 0% of power) | 0% (0M in 0; 0% of power) | 0% (100M in 20; 3% of power) | 0% (0M in 0; 0% of power) | +0.1 → -0.0 | +0.1 → +0.2 | +0.0 → -0.0 |
| pledge_contest_all_rate5 | +0.0M | 0% (0M; 0% of power) | 74% (100M; 4% of power) | 74% (100M in 1; 4% of power) | 74% (100M in 1; 4% of power) | 87% (100M in 1; 3% of power) | -1.4 → -1.3 | -1.4 → -1.3 | +0.1 → +0.1 |
| capped_1m | -0.0M | 0% (0M; 0% of power) | 0% (0M; 0% of power) | 0% (0M in 0; 0% of power) | 0% (0M in 0; 0% of power) | 0% (0M in 0; 0% of power) | -0.4 → -0.3 | -0.4 → -0.3 | -0.2 → -0.2 |
| skip_top20_min_pledge_by_power_1x_rate5 | -0.0M | 0% (0M; 0% of power) | 50% (15M; 2% of power) | 71% (98M in 13; 5% of power) | 71% (98M in 13; 5% of power) | 81% (98M in 10; 3% of power) | +0.1 → -0.3 | +0.1 → -0.3 | +0.0 → +0.1 |
| pledge_contest_delegators_rate5 | -0.1M | 0% (0M; 0% of power) | 68% (100M; 6% of power) | 81% (100M in 9; 5% of power) | 81% (100M in 9; 5% of power) | 86% (100M in 8; 3% of power) | +0.0 → -0.3 | +0.0 → -0.3 | +0.1 → +0.2 |
| pledge_contest_delegators_skip20_rate5 | -0.2M | 0% (0M; 0% of power) | 57% (17M; 1% of power) | 80% (99M in 12; 5% of power) | 80% (99M in 12; 5% of power) | 85% (99M in 11; 3% of power) | +0.2 → -0.1 | +0.2 → -0.1 | +0.0 → +0.1 |
| pledge_contest_all_rate10 | -0.2M | 54% (51M; 2% of power) | 67% (100M; 3% of power) | 67% (100M in 1; 3% of power) | 67% (100M in 1; 3% of power) | 86% (100M in 1; 3% of power) | -1.4 → -1.1 | -1.4 → -1.1 | +0.1 → +0.2 |
| pledge_contest_2m5 | -0.3M | 36% (24M; 1% of power) | 74% (100M; 4% of power) | 74% (100M in 15; 3% of power) | 74% (100M in 15; 3% of power) | 83% (63M in 12; 2% of power) | -1.4 → -1.1 | -1.4 → -1.1 | -0.1 → +0.3 |
| skip_top30_by_power_1x_not_top50 | -0.3M | 4% (3M; 1% of power) | 4% (5M; 1% of power) | 47% (97M in 16; 9% of power) | 47% (97M in 16; 9% of power) | 66% (97M in 14; 5% of power) | +4.6 → +0.3 | +4.6 → +0.3 | +1.6 → +0.2 |
| skip_top20_min_pledge_by_power_1x_rate10 | -0.3M | 34% (5M; 1% of power) | 34% (7M; 2% of power) | 58% (99M in 15; 9% of power) | 58% (99M in 15; 9% of power) | 75% (98M in 11; 4% of power) | +0.2 → -1.1 | +0.2 → -1.1 | -0.0 → -0.2 |
| pledge_contest_delegators_all_20_2m5 | -0.4M | 30% (21M; 1% of power) | 65% (100M; 4% of power) | 66% (100M in 9; 3% of power) | 66% (100M in 9; 3% of power) | 74% (71M in 8; 2% of power) | -1.3 → -1.1 | -1.3 → -1.1 | +0.0 → +0.3 |
| skip_top30_by_power_1x_not_top50_hold3 | -0.5M | 3% (2M; 1% of power) | 4% (5M; 1% of power) | 47% (100M in 20; 8% of power) | 47% (100M in 20; 8% of power) | 63% (100M in 20; 4% of power) | +4.7 → +0.4 | +4.7 → +0.4 | +1.6 → +0.1 |
| skip_top30_min_pledge_by_power_1x_not_top50_hold1 | -0.6M | 4% (3M; 1% of power) | 4% (4M; 1% of power) | 48% (100M in 20; 8% of power) | 48% (100M in 20; 8% of power) | 64% (100M in 20; 5% of power) | +4.6 → -0.4 | +4.6 → -0.4 | +1.2 → -0.0 |
| skip_top30_min_pledge_by_power_1x_not_top50 | -0.7M | 4% (3M; 1% of power) | 4% (5M; 1% of power) | 46% (93M in 14; 9% of power) | 46% (93M in 14; 9% of power) | 64% (93M in 10; 4% of power) | +4.5 → +0.2 | +4.5 → +0.2 | +1.2 → +0.2 |

What DReps can afford to add as pledge: `central_poor` up to 2× their holdings, only what can be traced; `central` up to 5× their holdings, taken as at least 0.1% of their voting power; `central_rich` up to 7× their holdings, taken as at least 1.0% of their voting power. Change in skin in the game against unpaid (points), for the 25 paid designs that raise it most in `central` (fee variants left out):

| scheme | `central_poor` | `central` | `central_rich` |
|---|---|---|---|
| pledge_hard_cap | +2.62 | +1.47 | +1.47 |
| pledge_contest_delegators_10m | +0.30 | +0.93 | +3.29 |
| pledge_contest_delegators_all_20_not_top20 | +0.32 | +0.87 | +2.57 |
| pledge_contest_delegators_all | +0.35 | +0.87 | +1.55 |
| pledge_contest_delegators_all_20 | +0.31 | +0.86 | +2.58 |
| pledge_contest_delegators_top200 | +0.33 | +0.85 | +1.57 |
| pledge_contest_delegators_not_top20 | +0.27 | +0.85 | +1.60 |
| pledge_contest_delegators_not_top10 | +0.27 | +0.85 | +1.62 |
| pledge_contest_top400 | +0.26 | +0.84 | +3.25 |
| pledge_contest_all | +0.26 | +0.84 | +3.25 |
| pledge_contest_top200 | +0.24 | +0.82 | +3.29 |
| pledge_contest_delegators | +0.27 | +0.82 | +1.63 |
| pledge_contest_roll_down | +0.22 | +0.81 | +3.32 |
| pledge_contest_delegators_20 | +0.22 | +0.78 | +2.68 |
| pledge_contest_all_rate10 | +0.20 | +0.76 | +3.52 |
| pledge_contest_min10_delegators | +0.18 | +0.75 | +3.37 |
| pledge_contest_10m | +0.17 | +0.75 | +5.63 |
| pledge_contest | +0.17 | +0.75 | +3.37 |
| pledge_contest_rate50 | +0.17 | +0.74 | +3.38 |
| pledge_contest_rate20 | +0.16 | +0.74 | +3.38 |
| pledge_contest_delegators_all_20_2m5 | +0.25 | +0.74 | +1.22 |
| pledge_contest_2m5_fee_10k | +0.17 | +0.73 | +1.95 |
| pledge_contest_2m5 | +0.17 | +0.72 | +1.66 |
| pledge_contest_delegators_ycap2 | +0.17 | +0.71 | +1.64 |
| pledge_contest_delegators_flat | +0.16 | +0.70 | +1.64 |

### Variations of named designs

Named designs with a setting changed, `central` scenario; compare each with its named design in the scorecard. The response to a reward is assumed to grow with its logarithm, so a bigger budget buys less than proportionally more.

| scheme | varies | cost a year | cost ÷ treasury | Participation | Decentralisation | ADA a year per point of participation |
|---|---|---|---|---|---|---|
| capped_1m | `capped`: 1M ADA | 2.0M | 0.15% | +3.1 ± 0.1 | -0.4 ± 0.2 | 646,332 |
| capped_2m5 | `capped`: 2.5M ADA | 5.1M | 0.36% | +4.0 ± 0.1 | -0.4 ± 0.1 | 1,279,533 |
| capped_10m | `capped`: 10M ADA | 20.3M | 1.45% | +5.0 ± 0.1 | -0.3 ± 0.2 | 4,042,618 |
| pledge_backed_delegators_2x | `pledge_backed_delegators`: pledge soft cap 2× | 10.1M | 0.73% | +2.4 ± 0.1 | +0.4 ± 0.2 | 4,232,084 |
| pledge_backed_delegators_5x | `pledge_backed_delegators`: pledge soft cap 5× | 10.1M | 0.73% | +2.5 ± 0.1 | +0.6 ± 0.2 | 4,130,348 |
| pledge_backed_delegators_uncapped | `pledge_backed_delegators`: no cap | 10.1M | 0.73% | +2.5 ± 0.1 | -0.9 ± 0.2 | 4,004,191 |
| pledge_backed_delegators_half | `pledge_backed_delegators`: 50% to delegators | 10.1M | 0.73% | +3.3 ± 0.1 | -0.2 ± 0.2 | 3,100,797 |
| skip_top10_delegators | `skip_top20_delegators`: skip 10 | 10.1M | 0.73% | +1.7 ± 0.1 | +0.6 ± 0.3 | 5,855,166 |
| delegators_not_top10 | `delegators_not_top20`: delegators not via top 10 | 10.1M | 0.73% | +4.2 ± 0.1 | -1.8 ± 0.2 | 2,396,994 |
| delegators_not_top20_pledge | `delegators_not_top20`: pledge soft cap 1000× | 10.1M | 0.73% | +3.8 ± 0.1 | -1.4 ± 0.2 | 2,641,806 |
| skip_top20_delegators_min_pledge | `skip_top20_delegators`: ≥10k ADA pledge | 10.1M | 0.73% | +1.8 ± 0.1 | +2.4 ± 0.3 | 5,637,158 |
| top100_delegators_not_top20_min_pledge | `top100_delegators_not_top20`: ≥10k ADA pledge | 10.1M | 0.73% | +2.7 ± 0.1 | -0.4 ± 0.3 | 3,718,148 |
| pledge_soft_cap_skip20_min_pledge | `pledge_soft_cap_skip20`: ≥10k ADA pledge | 10.1M | 0.73% | +1.4 ± 0.1 | +2.3 ± 0.2 | 7,354,267 |
| proportional_delegators_by_power | `proportional`: 50% to delegators, delegator pots by counted power, delegator pots by counted power | 10.1M | 0.73% | +4.1 ± 0.1 | -2.0 ± 0.2 | 2,444,531 |
| proportional_delegators_sqrt | `proportional`: 50% to delegators, delegator pots by counted power, delegator pots by √power | 10.1M | 0.73% | +4.1 ± 0.1 | -1.9 ± 0.2 | 2,464,121 |
| proportional_delegators_equal | `proportional`: 50% to delegators, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +4.1 ± 0.1 | -1.7 ± 0.2 | 2,479,928 |
| sqrt_delegators_by_power | `sqrt`: 50% to delegators, delegator pots by counted power, delegator pots by counted power | 10.1M | 0.73% | +4.2 ± 0.1 | -1.1 ± 0.2 | 2,402,072 |
| sqrt_delegators_sqrt | `sqrt`: 50% to delegators, delegator pots by counted power, delegator pots by √power | 10.1M | 0.73% | +4.2 ± 0.1 | -1.1 ± 0.2 | 2,415,935 |
| sqrt_delegators_equal | `sqrt`: 50% to delegators, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +4.2 ± 0.1 | -0.8 ± 0.2 | 2,433,724 |
| equal_delegators_by_power | `equal`: 50% to delegators, delegator pots by counted power, delegator pots by counted power | 10.1M | 0.73% | +3.0 ± 0.1 | -0.0 ± 0.2 | 3,360,423 |
| equal_delegators_sqrt | `equal`: 50% to delegators, delegator pots by counted power, delegator pots by √power | 10.1M | 0.73% | +3.0 ± 0.1 | +0.1 ± 0.2 | 3,387,967 |
| equal_delegators_equal | `equal`: 50% to delegators, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +3.0 ± 0.1 | +0.6 ± 0.2 | 3,410,851 |
| pledge_soft_cap_2x_delegators_flat | `pledge_soft_cap`: pledge soft cap 2×, 50% to delegators, flat delegators | 10.1M | 0.73% | +3.5 ± 0.1 | -1.7 ± 0.2 | 2,858,196 |
| pledge_soft_cap_2x_delegators_by_power | `pledge_soft_cap`: pledge soft cap 2×, 50% to delegators, delegator pots by counted power | 10.1M | 0.73% | +3.5 ± 0.1 | -1.1 ± 0.2 | 2,910,223 |
| skip_top20_delegators_by_power | `skip_top20_delegators`: delegator pots by counted power | 10.1M | 0.73% | +1.6 ± 0.1 | +3.0 ± 0.2 | 6,417,032 |
| skip_top20_delegators_min_pledge_by_power | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power | 10.1M | 0.73% | +1.8 ± 0.1 | +3.0 ± 0.2 | 5,760,414 |
| haircut_top20_delegators_by_power | `haircut_top20_delegators`: delegator pots by counted power | 10.1M | 0.73% | +2.0 ± 0.1 | +0.6 ± 0.2 | 4,951,859 |
| delegators_not_top20_2x_flat | `delegators_not_top20`: pledge soft cap 2× | 10.1M | 0.73% | +3.7 ± 0.1 | -1.2 ± 0.2 | 2,745,961 |
| delegators_not_top20_2x_by_power | `delegators_not_top20`: pledge soft cap 2×, delegator pots by counted power | 10.1M | 0.73% | +3.6 ± 0.1 | -1.0 ± 0.2 | 2,790,797 |
| skip_top20_min_pledge_delegators_sqrt | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, delegator pots by √power | 10.1M | 0.73% | +1.7 ± 0.1 | +2.8 ± 0.3 | 5,995,743 |
| skip_top20_min_pledge_delegators_equal | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +1.7 ± 0.1 | +2.7 ± 0.3 | 6,119,289 |
| skip_top20_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1× | 10.1M | 0.73% | +1.7 ± 0.1 | +3.2 ± 0.3 | 5,923,855 |
| skip_top20_min_pledge_by_power_5x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 5× | 10.1M | 0.73% | +1.8 ± 0.1 | +3.1 ± 0.3 | 5,673,391 |
| skip_top20_min_pledge_by_power_10x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 10× | 10.1M | 0.73% | +1.8 ± 0.1 | +2.8 ± 0.3 | 5,704,655 |
| skip_top20_min_pledge_by_power_half | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, 50% to delegators | 10.1M | 0.73% | +1.6 ± 0.1 | +3.1 ± 0.3 | 6,521,892 |
| skip_top20_min_pledge_by_power_2m5 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, 2.5M ADA | 5.1M | 0.36% | +1.0 ± 0.1 | +1.7 ± 0.2 | 5,018,917 |
| skip_top20_min_pledge_by_power_10m | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, 10M ADA | 20.3M | 1.45% | +2.9 ± 0.1 | +5.5 ± 0.3 | 6,931,549 |
| pledge_contest_top25 | `pledge_contest`: pay 25 | 10.1M | 0.73% | +3.5 ± 0.1 | -3.1 ± 0.2 | 2,903,714 |
| pledge_contest_top50 | `pledge_contest`: pay 50 | 10.1M | 0.73% | +4.0 ± 0.1 | -2.0 ± 0.2 | 2,551,725 |
| pledge_contest_top50_2x | `pledge_contest`: pay 50, pledge soft cap 2× | 10.1M | 0.73% | +4.0 ± 0.1 | -2.0 ± 0.2 | 2,522,024 |
| pledge_contest_top50_10x | `pledge_contest`: pay 50, pledge soft cap 10× | 10.1M | 0.73% | +4.0 ± 0.1 | -2.1 ± 0.2 | 2,520,879 |
| top50_proportional | `top_m_proportional`: pay 50 | 10.1M | 0.73% | +4.2 ± 0.1 | -2.3 ± 0.2 | 2,387,836 |
| pledge_contest_2x | `pledge_contest`: pledge soft cap 2× | 10.1M | 0.73% | +4.1 ± 0.1 | -1.6 ± 0.2 | 2,501,797 |
| pledge_contest_5x | `pledge_contest`: pledge soft cap 5× | 10.1M | 0.73% | +4.1 ± 0.1 | -1.7 ± 0.2 | 2,470,480 |
| pledge_contest_10x | `pledge_contest`: pledge soft cap 10× | 10.1M | 0.73% | +4.1 ± 0.1 | -1.8 ± 0.2 | 2,448,100 |
| pledge_contest_100x | `pledge_contest`: pledge soft cap 100× | 10.1M | 0.73% | +4.1 ± 0.1 | -1.9 ± 0.2 | 2,475,279 |
| pledge_contest_top200 | `pledge_contest`: pay 200 | 10.1M | 0.73% | +3.9 ± 0.1 | -1.4 ± 0.2 | 2,606,848 |
| pledge_contest_top200_2x | `pledge_contest`: pay 200, pledge soft cap 2× | 10.1M | 0.73% | +4.0 ± 0.1 | -1.6 ± 0.2 | 2,539,231 |
| pledge_contest_top200_10x | `pledge_contest`: pay 200, pledge soft cap 10× | 10.1M | 0.73% | +4.2 ± 0.1 | -1.6 ± 0.2 | 2,440,734 |
| top200_proportional | `top_m_proportional`: pay 200 | 10.1M | 0.73% | +4.4 ± 0.1 | -2.0 ± 0.2 | 2,280,628 |
| pledge_contest_top400 | `pledge_contest`: pay 400 | 10.1M | 0.73% | +3.9 ± 0.1 | -1.4 ± 0.2 | 2,629,414 |
| pledge_contest_all | `pledge_contest`: pay all | 10.1M | 0.73% | +3.9 ± 0.1 | -1.4 ± 0.2 | 2,632,092 |
| pledge_contest_all_2x | `pledge_contest`: pay all, pledge soft cap 2× | 10.1M | 0.73% | +4.0 ± 0.1 | -1.6 ± 0.2 | 2,555,333 |
| pledge_contest_all_10x | `pledge_contest`: pay all, pledge soft cap 10× | 10.1M | 0.73% | +4.2 ± 0.1 | -1.7 ± 0.2 | 2,439,783 |
| top100_min_pledge | `top_m_proportional`: ≥10k ADA pledge | 10.1M | 0.73% | +1.7 ± 0.1 | -1.2 ± 0.3 | 6,023,929 |
| pledge_contest_skip10 | `pledge_contest`: skip 10 | 10.1M | 0.73% | +2.2 ± 0.1 | +1.2 ± 0.2 | 4,703,129 |
| pledge_contest_skip20 | `pledge_contest`: skip 20 | 10.1M | 0.73% | +1.5 ± 0.1 | +2.4 ± 0.2 | 6,759,507 |
| pledge_contest_gate70 | `pledge_contest`: gate 70% | 10.1M | 0.73% | +3.3 ± 0.1 | -1.7 ± 0.2 | 3,092,644 |
| pledge_contest_min10_delegators | `pledge_contest`: 10+ delegators | 10.1M | 0.73% | +3.9 ± 0.1 | -1.5 ± 0.2 | 2,572,910 |
| pledge_contest_share | `pledge_contest`: pay all, ≥0.5% of power | 10.1M | 0.73% | +3.8 ± 0.1 | -2.4 ± 0.2 | 2,643,100 |
| pledge_contest_cap1m | `pledge_contest`: cap 1M | 10.1M | 0.73% | +3.9 ± 0.1 | -0.4 ± 0.2 | 2,605,002 |
| pledge_contest_cap5m | `pledge_contest`: cap 5M | 10.1M | 0.73% | +3.9 ± 0.1 | -0.9 ± 0.2 | 2,574,837 |
| pledge_contest_sqrt | `pledge_contest`: α 0.5 | 10.1M | 0.73% | +4.4 ± 0.1 | -1.0 ± 0.2 | 2,328,591 |
| pledge_contest_roll_down | `pledge_contest`: roll-down | 10.1M | 0.73% | +3.9 ± 0.1 | -1.4 ± 0.2 | 2,596,355 |
| pledge_contest_1m | `pledge_contest`: 1M ADA | 2.0M | 0.15% | +2.3 ± 0.1 | -1.4 ± 0.2 | 864,286 |
| pledge_contest_2m5 | `pledge_contest`: 2.5M ADA | 5.1M | 0.36% | +3.3 ± 0.1 | -1.4 ± 0.2 | 1,516,140 |
| pledge_contest_10m | `pledge_contest`: 10M ADA | 20.3M | 1.45% | +4.4 ± 0.1 | -1.5 ± 0.2 | 4,566,955 |
| pledge_contest_2m5_fee_10k | `pledge_contest`: 2.5M ADA, 10k ADA proposer fee | 5.9M | 0.43% | +3.5 ± 0.1 | -1.5 ± 0.2 | 1,683,478 |
| pledge_contest_delegators_20 | `pledge_contest_delegators`: 20% to delegators | 10.1M | 0.73% | +3.8 ± 0.1 | -1.4 ± 0.2 | 2,645,449 |
| pledge_contest_delegators_80 | `pledge_contest_delegators`: 80% to delegators | 10.1M | 0.73% | +2.6 ± 0.1 | -0.9 ± 0.2 | 3,888,957 |
| pledge_contest_delegators_flat | `pledge_contest_delegators`: flat delegators | 10.1M | 0.73% | +3.6 ± 0.1 | -1.7 ± 0.2 | 2,843,854 |
| pledge_contest_delegators_not_top10 | `pledge_contest_delegators`: delegators not via top 10 | 10.1M | 0.73% | +3.6 ± 0.1 | -0.9 ± 0.2 | 2,802,731 |
| pledge_contest_delegators_not_top20 | `pledge_contest_delegators`: delegators not via top 20 | 10.1M | 0.73% | +3.7 ± 0.1 | -0.8 ± 0.2 | 2,756,245 |
| pledge_contest_delegators_skip20 | `pledge_contest_delegators`: skip 20 | 10.1M | 0.73% | +1.5 ± 0.1 | +2.9 ± 0.3 | 6,620,391 |
| pledge_contest_delegators_top200 | `pledge_contest_delegators`: pay 200 | 10.1M | 0.73% | +3.4 ± 0.1 | -1.0 ± 0.2 | 2,976,540 |
| pledge_contest_delegators_all | `pledge_contest_delegators`: pay all | 10.1M | 0.73% | +3.4 ± 0.1 | -0.9 ± 0.2 | 3,012,816 |
| pledge_contest_delegators_2x | `pledge_contest_delegators`: pledge soft cap 2× | 10.1M | 0.73% | +3.6 ± 0.1 | -1.3 ± 0.2 | 2,809,433 |
| pledge_contest_delegators_10x | `pledge_contest_delegators`: pledge soft cap 10× | 10.1M | 0.73% | +3.8 ± 0.1 | -1.7 ± 0.2 | 2,651,812 |
| pledge_contest_delegators_2m5 | `pledge_contest_delegators`: 2.5M ADA | 5.1M | 0.36% | +2.7 ± 0.1 | -1.3 ± 0.2 | 1,901,500 |
| pledge_contest_delegators_10m | `pledge_contest_delegators`: 10M ADA | 20.3M | 1.45% | +4.3 ± 0.1 | -0.7 ± 0.2 | 4,714,335 |
| pledge_contest_rate2 | `pledge_contest`: pot ≤ 2% of pledge a year | 0.2M | 0.01% | +0.3 ± 0.1 | +0.0 ± 0.1 | 594,693 |
| pledge_contest_rate5 | `pledge_contest`: pot ≤ 5% of pledge a year | 1.4M | 0.10% | +1.7 ± 0.1 | -1.5 ± 0.2 | 778,362 |
| pledge_contest_rate10 | `pledge_contest`: pot ≤ 10% of pledge a year | 4.0M | 0.29% | +3.0 ± 0.1 | -1.5 ± 0.2 | 1,325,942 |
| pledge_contest_rate20 | `pledge_contest`: pot ≤ 20% of pledge a year | 8.6M | 0.61% | +3.8 ± 0.1 | -1.6 ± 0.2 | 2,271,670 |
| pledge_contest_rate50 | `pledge_contest`: pot ≤ 50% of pledge a year | 10.1M | 0.73% | +4.0 ± 0.1 | -1.5 ± 0.2 | 2,553,473 |
| pledge_contest_all_rate5 | `pledge_contest`: pay all, pot ≤ 5% of pledge a year | 1.7M | 0.12% | +1.8 ± 0.1 | -1.4 ± 0.2 | 973,435 |
| pledge_contest_all_rate10 | `pledge_contest`: pay all, pot ≤ 10% of pledge a year | 5.0M | 0.36% | +3.1 ± 0.1 | -1.4 ± 0.2 | 1,608,209 |
| pledge_contest_10m_rate10 | `pledge_contest`: 10M ADA, pot ≤ 10% of pledge a year | 4.0M | 0.29% | +3.0 ± 0.1 | -1.5 ± 0.2 | 1,325,942 |
| pledge_contest_delegators_rate5 | `pledge_contest_delegators`: pot ≤ 5% of pledge a year | 0.5M | 0.03% | +0.4 ± 0.1 | +0.0 ± 0.2 | 1,299,019 |
| pledge_contest_delegators_rate10 | `pledge_contest_delegators`: pot ≤ 10% of pledge a year | 2.7M | 0.19% | +1.8 ± 0.1 | -1.4 ± 0.2 | 1,551,410 |
| skip_top20_min_pledge_by_power_1x_rate5 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, pot ≤ 5% of pledge a year | 0.4M | 0.03% | +0.2 ± 0.0 | +0.1 ± 0.1 | 2,315,679 |
| skip_top20_min_pledge_by_power_1x_rate10 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, pot ≤ 10% of pledge a year | 0.9M | 0.06% | +0.3 ± 0.1 | +0.2 ± 0.2 | 2,726,023 |
| pledge_contest_delegators_all_20 | `pledge_contest_delegators`: pay all, 20% to delegators | 10.1M | 0.73% | +3.7 ± 0.1 | -1.3 ± 0.2 | 2,730,325 |
| pledge_contest_delegators_all_20_2m5 | `pledge_contest_delegators`: pay all, 20% to delegators, 2.5M ADA | 5.1M | 0.36% | +3.0 ± 0.1 | -1.3 ± 0.2 | 1,697,775 |
| pledge_contest_delegators_all_20_not_top20 | `pledge_contest_delegators`: pay all, 20% to delegators, delegators not via top 20 | 10.1M | 0.73% | +3.8 ± 0.1 | -1.2 ± 0.2 | 2,675,967 |
| pledge_contest_delegators_all_skip20 | `pledge_contest_delegators`: pay all, skip 20 | 10.1M | 0.73% | +1.4 ± 0.1 | +2.8 ± 0.2 | 7,167,262 |
| pledge_contest_delegators_all_skip20_20 | `pledge_contest_delegators`: pay all, skip 20, 20% to delegators | 10.1M | 0.73% | +1.5 ± 0.1 | +2.5 ± 0.3 | 6,989,646 |
| pledge_contest_delegators_skip20_20 | `pledge_contest_delegators`: skip 20, 20% to delegators | 10.1M | 0.73% | +1.5 ± 0.1 | +2.6 ± 0.2 | 6,575,010 |
| pledge_contest_delegators_skip20_2m5 | `pledge_contest_delegators`: skip 20, 2.5M ADA | 5.1M | 0.36% | +1.0 ± 0.1 | +1.8 ± 0.2 | 5,056,794 |
| pledge_contest_delegators_skip20_rate5 | `pledge_contest_delegators`: skip 20, pot ≤ 5% of pledge a year | 0.5M | 0.04% | +0.1 ± 0.0 | +0.2 ± 0.1 | 3,662,308 |
| pledge_contest_delegators_skip20_rate10 | `pledge_contest_delegators`: skip 20, pot ≤ 10% of pledge a year | 1.6M | 0.11% | +0.4 ± 0.1 | +0.8 ± 0.2 | 4,370,328 |
| skip_top20_min_pledge_by_power_1x_ycap1_5 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegator yield ≤ 1.5× flat | 10.1M | 0.73% | +1.6 ± 0.1 | +2.1 ± 0.3 | 6,238,796 |
| skip_top20_min_pledge_by_power_1x_ycap2 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegator yield ≤ 2× flat | 10.1M | 0.73% | +1.6 ± 0.1 | +2.3 ± 0.3 | 6,333,731 |
| skip_top20_min_pledge_by_power_1x_ycap3 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegator yield ≤ 3× flat | 10.1M | 0.73% | +1.7 ± 0.1 | +2.4 ± 0.3 | 6,134,630 |
| skip_top20_min_pledge_by_power_1x_ycap5 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegator yield ≤ 5× flat | 10.1M | 0.73% | +1.7 ± 0.1 | +2.4 ± 0.3 | 6,117,220 |
| skip_top20_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1× | 10.1M | 0.73% | +1.7 ± 0.1 | +2.4 ± 0.3 | 5,825,773 |
| skip_top20_min_pledge_sqrt_1x_ycap2 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegator pots by √power, delegator yield ≤ 2× flat | 10.1M | 0.73% | +1.6 ± 0.1 | +2.2 ± 0.3 | 6,432,400 |
| skip_top20_delegators_min_pledge_by_power_ycap2 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, delegator yield ≤ 2× flat | 10.1M | 0.73% | +1.7 ± 0.1 | +2.2 ± 0.3 | 6,128,336 |
| pledge_contest_delegators_ycap2 | `pledge_contest_delegators`: delegator yield ≤ 2× flat | 10.1M | 0.73% | +3.6 ± 0.1 | -1.7 ± 0.2 | 2,851,059 |
| pledge_contest_delegators_skip20_ycap2 | `pledge_contest_delegators`: skip 20, delegator yield ≤ 2× flat | 10.1M | 0.73% | +1.5 ± 0.1 | +2.5 ± 0.2 | 6,638,226 |
| skip_top30_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 30 | 10.1M | 0.73% | +1.8 ± 0.1 | +3.1 ± 0.3 | 5,531,914 |
| skip_top50_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 50 | 10.1M | 0.73% | +2.2 ± 0.1 | +3.9 ± 0.3 | 4,662,386 |
| skip_top70_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 70 | 10.1M | 0.73% | +1.1 ± 0.1 | +0.9 ± 0.3 | 8,906,015 |
| skip_top100_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 100 | 10.1M | 0.73% | +0.9 ± 0.1 | -1.3 ± 0.2 | 11,434,197 |
| skip_top30_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 30 | 10.1M | 0.73% | +1.8 ± 0.1 | +3.7 ± 0.3 | 5,589,533 |
| skip_top50_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 50 | 10.1M | 0.73% | +1.9 ± 0.1 | +4.2 ± 0.3 | 5,233,489 |
| skip_top70_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 70 | 10.1M | 0.73% | +1.1 ± 0.1 | +1.6 ± 0.3 | 9,020,537 |
| skip_top100_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 100 | 10.1M | 0.73% | +0.9 ± 0.1 | -0.7 ± 0.2 | 11,589,690 |
| skip_share88_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 0, skip the largest 88% of power | 10.1M | 0.73% | +2.1 ± 0.1 | +3.7 ± 0.3 | 4,746,692 |
| skip_share93_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 0, skip the largest 93% of power | 10.1M | 0.73% | +1.3 ± 0.1 | +1.4 ± 0.3 | 7,929,549 |
| skip_share93_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, delegator pots by counted power, skip 0, skip the largest 93% of power | 10.1M | 0.73% | +1.1 ± 0.1 | +1.7 ± 0.3 | 9,465,829 |
| skip_top20_min_pledge_by_power_1x_not_top50 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegators not via top 50 | 10.1M | 0.73% | +2.4 ± 0.1 | +4.3 ± 0.3 | 4,259,041 |
| skip_top30_min_pledge_flat_1x_not_top50 | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 30, delegators not via top 50 | 10.1M | 0.73% | +2.4 ± 0.1 | +4.0 ± 0.3 | 4,263,505 |
| skip_top30_min_pledge_by_power_1x_not_top50 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50 | 10.1M | 0.73% | +2.2 ± 0.1 | +4.5 ± 0.3 | 4,591,800 |
| skip_top50_min_pledge_flat_1x_not_top70 | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 50, delegators not via top 70 | 10.1M | 0.73% | +2.2 ± 0.1 | +3.9 ± 0.3 | 4,657,373 |
| skip_top30_min_pledge_flat_1x_not_top50_hold1 | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 1 epochs | 10.1M | 0.73% | +2.5 ± 0.1 | +3.9 ± 0.3 | 4,009,218 |
| skip_top30_min_pledge_flat_1x_not_top50_hold3 | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 3 epochs | 10.1M | 0.73% | +2.7 ± 0.1 | +4.1 ± 0.3 | 3,767,980 |
| skip_top30_min_pledge_flat_1x_not_top50_hold18 | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 18 epochs | 10.1M | 0.73% | +2.9 ± 0.1 | +3.9 ± 0.3 | 3,550,255 |
| skip_top30_min_pledge_flat_1x_not_top50_hold36 | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 36 epochs | 10.1M | 0.73% | +2.8 ± 0.2 | +3.4 ± 0.3 | 3,586,725 |
| skip_top30_min_pledge_by_power_1x_not_top50_hold1 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 1 epochs | 10.1M | 0.73% | +2.2 ± 0.1 | +4.6 ± 0.3 | 4,515,243 |
| skip_top30_min_pledge_by_power_1x_not_top50_hold3 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 3 epochs | 10.1M | 0.73% | +2.3 ± 0.1 | +4.5 ± 0.3 | 4,323,879 |
| skip_top30_min_pledge_by_power_1x_not_top50_hold18 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 18 epochs | 10.1M | 0.73% | +2.3 ± 0.1 | +4.5 ± 0.3 | 4,347,821 |
| skip_top30_min_pledge_by_power_1x_not_top50_hold36 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 36 epochs | 10.1M | 0.73% | +2.3 ± 0.1 | +4.4 ± 0.3 | 4,490,799 |
| skip_top20_delegators_hold1 | `skip_top20_delegators`: pledge held 1 epochs | 10.1M | 0.73% | +1.6 ± 0.1 | +2.3 ± 0.3 | 6,526,555 |
| skip_top20_delegators_hold3 | `skip_top20_delegators`: pledge held 3 epochs | 10.1M | 0.73% | +1.6 ± 0.1 | +2.2 ± 0.3 | 6,508,318 |
| skip_top20_delegators_hold18 | `skip_top20_delegators`: pledge held 18 epochs | 10.1M | 0.73% | +1.3 ± 0.1 | +1.9 ± 0.3 | 7,711,286 |
| skip_top20_delegators_hold36 | `skip_top20_delegators`: pledge held 36 epochs | 10.1M | 0.73% | +1.2 ± 0.1 | +1.7 ± 0.3 | 8,621,257 |
| top100_delegators_not_top20_min_pledge_hold1 | `top100_delegators_not_top20`: ≥10k ADA pledge, pledge held 1 epochs | 10.1M | 0.73% | +2.7 ± 0.1 | -0.4 ± 0.3 | 3,719,292 |
| top100_delegators_not_top20_min_pledge_hold3 | `top100_delegators_not_top20`: ≥10k ADA pledge, pledge held 3 epochs | 10.1M | 0.73% | +2.7 ± 0.1 | -0.5 ± 0.3 | 3,715,417 |
| top100_delegators_not_top20_min_pledge_hold18 | `top100_delegators_not_top20`: ≥10k ADA pledge, pledge held 18 epochs | 10.1M | 0.73% | +2.7 ± 0.1 | -0.5 ± 0.3 | 3,720,347 |
| top100_delegators_not_top20_min_pledge_hold36 | `top100_delegators_not_top20`: ≥10k ADA pledge, pledge held 36 epochs | 10.1M | 0.73% | +2.7 ± 0.1 | -0.5 ± 0.3 | 3,725,757 |
| pledge_contest_delegators_skip20_hold1 | `pledge_contest_delegators`: skip 20, pledge held 1 epochs | 10.1M | 0.73% | +1.5 ± 0.1 | +2.9 ± 0.2 | 6,786,063 |
| pledge_contest_delegators_skip20_hold3 | `pledge_contest_delegators`: skip 20, pledge held 3 epochs | 10.1M | 0.73% | +1.5 ± 0.1 | +2.8 ± 0.2 | 6,884,268 |
| pledge_contest_delegators_skip20_hold18 | `pledge_contest_delegators`: skip 20, pledge held 18 epochs | 10.1M | 0.73% | +1.0 ± 0.1 | +2.3 ± 0.2 | 9,942,757 |
| pledge_contest_delegators_skip20_hold36 | `pledge_contest_delegators`: skip 20, pledge held 36 epochs | 10.1M | 0.73% | +0.7 ± 0.1 | +2.0 ± 0.2 | 13,821,540 |
| pledge_contest_rate5_hold1 | `pledge_contest`: pot ≤ 5% of pledge a year, pledge held 1 epochs | 0.5M | 0.04% | +0.5 ± 0.0 | +0.1 ± 0.2 | 1,031,877 |
| pledge_contest_rate5_hold3 | `pledge_contest`: pot ≤ 5% of pledge a year, pledge held 3 epochs | 0.5M | 0.04% | +0.5 ± 0.0 | +0.1 ± 0.2 | 1,031,388 |
| pledge_contest_rate5_hold18 | `pledge_contest`: pot ≤ 5% of pledge a year, pledge held 18 epochs | 0.5M | 0.04% | +0.5 ± 0.0 | +0.1 ± 0.2 | 1,029,626 |
| pledge_contest_rate5_hold36 | `pledge_contest`: pot ≤ 5% of pledge a year, pledge held 36 epochs | 0.5M | 0.04% | +0.5 ± 0.0 | +0.1 ± 0.2 | 1,037,026 |
| skip_top30_by_power_1x_not_top50 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50 | 10.1M | 0.73% | +2.3 ± 0.1 | +4.6 ± 0.3 | 4,453,281 |
| skip_top30_by_power_1x_not_top50_hold3 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 3 epochs | 10.1M | 0.73% | +2.3 ± 0.1 | +4.7 ± 0.3 | 4,314,601 |
| skip_top30_by_power_1x_not_top50_hold18 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 18 epochs | 10.1M | 0.73% | +2.3 ± 0.1 | +4.7 ± 0.3 | 4,453,939 |
| skip_top30_by_power_1x_not_top50_hold36 | `skip_top20_delegators`: delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50, pledge held 36 epochs | 10.1M | 0.73% | +2.2 ± 0.1 | +4.7 ± 0.3 | 4,634,898 |
| proportional_delegators_by_power_20 | `proportional`: 20% to delegators, delegator pots by counted power | 10.1M | 0.73% | +4.4 ± 0.1 | -2.0 ± 0.2 | 2,319,455 |
| proportional_delegators_by_power_80 | `proportional`: 80% to delegators, delegator pots by counted power | 10.1M | 0.73% | +3.5 ± 0.1 | -2.0 ± 0.2 | 2,858,819 |
| proportional_delegators_equal_20 | `proportional`: 20% to delegators, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +4.3 ± 0.1 | -1.9 ± 0.2 | 2,331,577 |
| proportional_delegators_equal_80 | `proportional`: 80% to delegators, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +3.5 ± 0.1 | -1.4 ± 0.2 | 2,895,861 |
| equal_plus_power_fee_25k | `equal_plus_power`: no budget, 25k ADA proposer fee | 2.2M | 0.16% | +3.1 ± 0.1 | -1.3 ± 0.2 | 704,137 |

### Paid from a budget or by a proposer fee

Each named design with its budget, and the same rule with no budget, paid instead by a proposer fee kept from every governance action that closes; `central` scenario, change against unpaid. Simulated DReps react to the fee's average flow, so a fee differs from a budget by how much money it brings, how its cost varies with the number of actions, and the hard fork it needs. Median cost a year: 5M budget 10.1M, 100k proposer fee 8.7M, 50k proposer fee 4.3M, 10k proposer fee 0.9M.

Participation: change in Delegated ADA casting an explicit vote (points)

| scheme | 5M budget | 100k proposer fee | 50k proposer fee | 10k proposer fee |
|---|---|---|---|---|
| proportional | +4.4 | +4.3 | +3.8 | +2.6 |
| equal | +3.5 | +3.3 | +2.7 | +1.3 |
| sqrt | +4.6 | +4.5 | +3.9 | +2.4 |
| capped | +4.5 | +4.4 | +3.8 | +2.3 |
| middle_out | +2.6 | +2.5 | +2.1 | +1.2 |
| activity_gate | +4.5 | +4.4 | +3.9 | +2.7 |
| rationale_bonus | +4.5 | +4.4 | +3.8 | +2.4 |
| small_drep_floor | +4.5 | +4.4 | +3.9 | +2.5 |
| delegator_flat | +3.6 | +3.4 | +2.7 | +1.3 |
| delegator_passthrough_sqrt | +3.5 | +3.3 | +2.5 | +1.1 |
| pledge_soft_cap | +4.0 | +3.9 | +3.4 | +2.2 |
| pledge_hard_cap | -17.1 | -17.1 | -17.2 | -17.7 |
| top_m_equal | +4.3 | +4.2 | +3.6 | +2.1 |
| top_m_proportional | +4.4 | +4.3 | +3.8 | +2.6 |
| threshold_k | +3.5 | +3.4 | +3.1 | +2.1 |
| threshold_k_proportional | +3.5 | +3.5 | +3.2 | +2.4 |
| equal_plus_power | +4.3 | +4.2 | +3.7 | +2.2 |
| exclude_k_pay_n | +0.2 | +0.2 | +0.2 | +0.2 |
| top_haircut | +4.6 | +4.5 | +4.0 | +2.7 |
| top_100_gated | +4.3 | +4.1 | +3.5 | +1.9 |
| delegators_first | +3.2 | +3.0 | +2.3 | +1.0 |
| delegator_count_sqrt | +4.2 | +4.1 | +3.5 | +2.1 |
| pledge_soft_cap_skip20 | +1.4 | +1.3 | +1.0 | +0.4 |
| pledge_soft_cap_skip10 | +2.2 | +2.1 | +1.6 | +0.7 |
| pledge_soft_cap_capped | +3.7 | +3.6 | +2.9 | +0.9 |
| pledge_backed_delegators | +2.2 | +1.9 | +1.1 | +0.3 |
| skip_top20_delegators | +1.6 | +1.4 | +0.8 | +0.2 |
| haircut_top20_delegators | +2.1 | +1.9 | +1.4 | +0.3 |
| small_drep_delegators | +2.7 | +2.4 | +1.6 | +0.4 |
| delegators_not_top20 | +4.3 | +4.1 | +3.5 | +2.0 |
| top100_delegators_not_top20 | +4.3 | +4.1 | +3.5 | +2.0 |
| pledge_contest | +4.0 | +3.8 | +3.2 | +1.7 |
| pledge_contest_delegators | +3.5 | +3.3 | +2.5 | +1.1 |

Decentralisation: change in DReps needed for 2/3 of voting power (DReps)

| scheme | 5M budget | 100k proposer fee | 50k proposer fee | 10k proposer fee |
|---|---|---|---|---|
| proportional | -2.0 | -2.0 | -2.1 | -1.7 |
| equal | +0.2 | +0.1 | -0.0 | -0.0 |
| sqrt | -1.0 | -1.1 | -1.0 | -0.9 |
| capped | -0.3 | -0.3 | -0.4 | -0.4 |
| middle_out | +1.9 | +1.7 | +1.5 | +0.7 |
| activity_gate | -2.1 | -2.1 | -2.0 | -1.7 |
| rationale_bonus | -1.2 | -1.2 | -1.1 | -1.0 |
| small_drep_floor | -1.3 | -1.2 | -1.2 | -0.9 |
| delegator_flat | -1.9 | -1.9 | -1.7 | -1.0 |
| delegator_passthrough_sqrt | -0.9 | -0.8 | -0.9 | -0.4 |
| pledge_soft_cap | -1.8 | -1.8 | -1.8 | -1.4 |
| pledge_hard_cap | -1.7 | -1.8 | -1.8 | -1.4 |
| top_m_equal | -0.1 | -0.2 | -0.3 | -0.3 |
| top_m_proportional | -2.1 | -2.0 | -2.1 | -1.7 |
| threshold_k | -2.8 | -2.6 | -2.5 | -1.6 |
| threshold_k_proportional | -3.3 | -3.3 | -3.0 | -2.2 |
| equal_plus_power | -1.4 | -1.4 | -1.4 | -1.1 |
| exclude_k_pay_n | +0.2 | +0.2 | +0.2 | +0.2 |
| top_haircut | -1.3 | -1.3 | -1.2 | -0.9 |
| top_100_gated | -0.2 | -0.3 | -0.3 | -0.2 |
| delegators_first | -1.8 | -1.8 | -1.5 | -0.6 |
| delegator_count_sqrt | -1.1 | -1.1 | -1.1 | -0.8 |
| pledge_soft_cap_skip20 | +2.3 | +2.1 | +1.8 | +0.7 |
| pledge_soft_cap_skip10 | +1.2 | +1.1 | +0.7 | +0.1 |
| pledge_soft_cap_capped | -0.6 | -0.7 | -0.7 | +0.0 |
| pledge_backed_delegators | +0.1 | +0.1 | +0.3 | +0.0 |
| skip_top20_delegators | +2.4 | +2.2 | +1.2 | +0.3 |
| haircut_top20_delegators | -0.6 | -0.4 | -0.5 | +0.2 |
| small_drep_delegators | -0.3 | -0.4 | -0.7 | +0.1 |
| delegators_not_top20 | -1.6 | -1.6 | -1.8 | -1.4 |
| top100_delegators_not_top20 | -1.7 | -1.7 | -1.8 | -1.4 |
| pledge_contest | -1.5 | -1.6 | -1.4 | -1.2 |
| pledge_contest_delegators | -1.1 | -1.1 | -1.3 | -0.9 |

Skin in the game: change in Voting power backed by the DRep's pledge (points)

| scheme | 5M budget | 100k proposer fee | 50k proposer fee | 10k proposer fee |
|---|---|---|---|---|
| proportional | -0.01 | -0.01 | -0.01 | -0.00 |
| equal | +0.01 | +0.01 | +0.01 | +0.00 |
| sqrt | -0.00 | -0.00 | -0.00 | -0.00 |
| capped | -0.00 | -0.00 | -0.00 | -0.00 |
| middle_out | -0.00 | -0.00 | -0.00 | -0.00 |
| activity_gate | -0.01 | -0.01 | -0.00 | -0.01 |
| rationale_bonus | -0.00 | -0.00 | -0.00 | -0.00 |
| small_drep_floor | -0.01 | -0.00 | -0.00 | -0.00 |
| delegator_flat | -0.02 | -0.01 | -0.01 | -0.00 |
| delegator_passthrough_sqrt | -0.01 | -0.00 | -0.00 | -0.00 |
| pledge_soft_cap | +0.01 | +0.01 | +0.01 | +0.02 |
| pledge_hard_cap | +1.47 | +1.46 | +1.46 | +1.48 |
| top_m_equal | -0.01 | -0.00 | -0.01 | -0.00 |
| top_m_proportional | -0.01 | -0.01 | -0.01 | -0.00 |
| threshold_k | -0.01 | -0.01 | -0.00 | -0.00 |
| threshold_k_proportional | -0.01 | -0.01 | -0.01 | -0.00 |
| equal_plus_power | +0.00 | +0.00 | +0.00 | -0.00 |
| exclude_k_pay_n | +0.00 | +0.00 | +0.00 | +0.00 |
| top_haircut | -0.00 | -0.00 | -0.00 | -0.00 |
| top_100_gated | -0.00 | -0.00 | -0.00 | -0.00 |
| delegators_first | -0.02 | -0.02 | -0.01 | -0.00 |
| delegator_count_sqrt | -0.00 | -0.00 | -0.00 | -0.00 |
| pledge_soft_cap_skip20 | +0.57 | +0.56 | +0.51 | +0.09 |
| pledge_soft_cap_skip10 | +0.50 | +0.49 | +0.45 | +0.13 |
| pledge_soft_cap_capped | +0.60 | +0.59 | +0.54 | +0.09 |
| pledge_backed_delegators | +0.41 | +0.31 | +0.11 | +0.01 |
| skip_top20_delegators | +0.24 | +0.24 | +0.14 | +0.00 |
| haircut_top20_delegators | +0.41 | +0.38 | +0.26 | +0.01 |
| small_drep_delegators | +0.34 | +0.31 | +0.22 | +0.01 |
| delegators_not_top20 | -0.02 | -0.02 | -0.01 | -0.01 |
| top100_delegators_not_top20 | -0.02 | -0.02 | -0.01 | -0.01 |
| pledge_contest | +0.75 | +0.74 | +0.70 | +0.29 |
| pledge_contest_delegators | +0.82 | +0.78 | +0.51 | +0.24 |

## Search over the scheme family

543 designs simulated over 20 generations, with the budget as one of the searched parameters. The finalists were re-run on 100 seeds the search never saw; all numbers here are from those seeds, averaged over `low`, `central`, `high`. Marks: ▲ better than unpaid in every scenario, ▼ worse in at least one.

- 28 of 204 finalists are unbeaten: no other design is at least as good on all 5 axes.
- Guardrail: no axis other than cost and Sybil resistance may be worse than unpaid in any scenario; those two are exact trade-offs, weighed on the front like the others. **101 of 204 finalists stay inside it.**
- Hypervolume of the front (progress measure, in the units of `axes.scale`): **0.06486** (95% 0.06384–0.06614); unpaid alone 0.00455. The search adds **0.00795** over the named schemes (95% 0.00768–0.00812).

### Shortlist: inside every guardrail and unbeaten

| scheme | rule | Participation | Decentralisation | Skin in the game | Reward sustainability | Sybil resistance |
|---|---|---|---|---|---|---|
| skip_top20_min_pledge_by_power_1x | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | +2.2 ± 0.1 ▲ | +3.8 ± 0.2 ▲ | +0.75 ± 0.01 | 10.1M | 0% |
| skip_top20_min_pledge_by_power_10m | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 10M ADA | +3.6 ± 0.1 ▲ | +6.0 ± 0.2 ▲ | +0.88 ± 0.01 | 20.3M | 0% |
| skip_top30_min_pledge_flat_1x_not_top50_hold1 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 50, pledge soft cap 1x, pledge held 1 epochs; 5M ADA | +3.2 ± 0.1 ▲ | +6.1 ± 0.3 ▲ | +0.51 ± 0.01 | 10.1M | 2% |
| g7_14 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | +4.4 ± 0.2 ▲ | +10.8 ± 0.3 ▲ | +0.91 ± 0.02 | 20.3M | 0% |
| g7_0 | equal, 25% equal, cap 50M, top 100 at 50%, min 100k, gate 75%, 80% to delegators (passthrough), not via top 50; 10M ADA | +6.2 ± 0.2 ▲ | +6.0 ± 0.3 ▲ | -0.12 ± 0.01 | 20.3M | 27% |
| capped_1m | linear, cap 20M; 1M ADA | +3.3 ± 0.1 ▲ | -0.2 ± 0.2 | -0.00 ± 0.00 | 2.0M | 30% |
| capped_2m5 | linear, cap 20M; 2.5M ADA | +4.0 ± 0.1 ▲ | -0.2 ± 0.2 | -0.01 ± 0.00 | 5.1M | 30% |
| g19_13 | delegators^0.75, 50% equal, cap 2M, top 10 at 25%, pay 50 (roll-down), min 10k, gate 50%, rationale +100%, pot at most 20% of pledge a year; 5M ADA | +2.2 ± 0.1 ▲ | -0.3 ± 0.2 | -0.00 ± 0.00 | 1.0M | 1% |
| pledge_backed_delegators_half | linear, cap 5M, 50% to delegators (passthrough), pledge soft cap 1x; 5M ADA | +3.2 ± 0.1 | +0.4 ± 0.2 | +1.04 ± 0.01 | 10.1M | 0% |
| skip_top20_min_pledge_by_power_2m5 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 2.5M ADA | +1.3 ± 0.1 | +2.2 ± 0.2 | +0.32 ± 0.01 | 5.1M | 0% |
| pledge_contest_skip10 | linear, skip top 10, pay 100, pledge soft cap 1x; 5M ADA | +2.2 ± 0.1 | +1.1 ± 0.2 | +1.51 ± 0.02 | 10.1M | 5% |
| skip_top20_min_pledge_by_power_1x_rate10 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +0.6 ± 0.1 | +1.2 ± 0.2 | +0.27 ± 0.01 | 1.9M | 0% |
| pledge_contest_delegators_skip20_rate5 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | +0.6 ± 0.0 | +1.3 ± 0.1 | +0.59 ± 0.01 | 1.5M | 0% |
| pledge_contest_delegators_skip20_rate10 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +1.1 ± 0.0 | +2.3 ± 0.1 | +0.91 ± 0.01 | 4.2M | 0% |
| g2_22 | linear, skip top 20, 50% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | +2.1 ± 0.1 | +4.1 ± 0.2 | +1.32 ± 0.01 | 10.1M | 3% |
| g13_5 | linear, skip top 10, pay 100, pledge soft cap 1x, pot at most 20% of pledge a year; 5M ADA | +2.0 ± 0.1 | +1.0 ± 0.2 | +1.49 ± 0.02 | 6.4M | 0% |
| pledge_contest_sqrt | power^0.5, pay 100, pledge soft cap 1x; 5M ADA | +4.1 ± 0.1 ▲ | -0.5 ± 0.2 | +1.41 ± 0.01 | 10.1M | 12% |

By response scenario:

| scheme | Participation (low) | Participation (central) | Participation (high) | Decentralisation (low) | Decentralisation (central) | Decentralisation (high) |
|---|---|---|---|---|---|---|
| skip_top20_min_pledge_by_power_1x | +1.3 | +1.7 | +3.5 | +1.2 | +3.3 | +6.8 |
| skip_top20_min_pledge_by_power_10m | +2.1 | +3.0 | +5.8 | +2.8 | +5.6 | +9.5 |
| skip_top30_min_pledge_flat_1x_not_top50_hold1 | +1.5 | +2.6 | +5.6 | +1.3 | +4.1 | +13.0 |
| g7_14 | +2.1 | +3.9 | +7.2 | +3.7 | +9.7 | +18.9 |
| g7_0 | +3.6 | +5.9 | +9.0 | +1.6 | +4.6 | +11.9 |
| capped_1m | +1.8 | +3.1 | +4.8 | -0.2 | -0.2 | -0.3 |
| capped_2m5 | +2.3 | +3.9 | +5.7 | -0.2 | -0.3 | -0.3 |
| g19_13 | +1.2 | +2.1 | +3.5 | -0.1 | -0.3 | -0.6 |
| pledge_backed_delegators_half | +0.8 | +3.3 | +5.5 | +0.3 | -0.3 | +1.3 |
| skip_top20_min_pledge_by_power_2m5 | +0.7 | +1.0 | +2.1 | +0.5 | +1.8 | +4.3 |
| pledge_contest_skip10 | +0.4 | +2.1 | +4.0 | +0.5 | +1.0 | +1.9 |
| skip_top20_min_pledge_by_power_1x_rate10 | +0.2 | +0.3 | +1.4 | +0.1 | +0.4 | +3.1 |
| pledge_contest_delegators_skip20_rate5 | +0.1 | +0.1 | +1.6 | +0.1 | +0.3 | +3.5 |
| pledge_contest_delegators_skip20_rate10 | +0.1 | +0.4 | +2.9 | +0.3 | +0.8 | +6.0 |
| g2_22 | +0.6 | +1.8 | +3.9 | +0.7 | +3.3 | +8.2 |
| g13_5 | +0.2 | +1.9 | +4.0 | +0.5 | +0.9 | +1.8 |
| pledge_contest_sqrt | +1.6 | +4.3 | +6.3 | -0.0 | -0.9 | -0.7 |

### Accepting a cost in decentralisation

12 unbeaten among the finalists that give up exactly this; the 10 that are hardest to game by splitting are shown.

| scheme | rule | Participation | Decentralisation | Skin in the game | Reward sustainability | Sybil resistance |
|---|---|---|---|---|---|---|
| activity_gate | linear, gate 70%; 5M ADA | +4.4 ± 0.1 ▲ | -2.1 ± 0.2 ▼ | -0.01 ± 0.00 | 10.1M | 0% |
| g1_1 | linear, 50% equal, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +3.6 ± 0.1 | -0.9 ± 0.2 ▼ | +1.52 ± 0.01 | 4.7M | 0% |
| pledge_contest_10m_rate10 | linear, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | +3.4 ± 0.1 | -1.5 ± 0.2 ▼ | +2.30 ± 0.02 | 8.5M | 0% |
| pledge_contest_rate10 | linear, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +3.2 ± 0.1 | -1.6 ± 0.2 ▼ | +2.23 ± 0.02 | 5.1M | 0% |
| pledge_contest_all_rate5 | linear, pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | +2.6 ± 0.1 | -1.6 ± 0.2 ▼ | +2.13 ± 0.02 | 4.2M | 0% |
| pledge_contest_rate5_hold3 | linear, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year, pledge held 3 epochs; 5M ADA | +2.1 ± 0.1 | -1.0 ± 0.2 ▼ | +1.95 ± 0.01 | 3.7M | 0% |
| pledge_contest_rate2 | linear, pay 100, pledge soft cap 1x, pot at most 2% of pledge a year; 5M ADA | +1.3 ± 0.1 | -1.2 ± 0.1 ▼ | +1.32 ± 0.02 | 1.5M | 0% |
| pledge_contest_rate5_hold18 | linear, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year, pledge held 18 epochs; 5M ADA | +1.1 ± 0.1 | -0.5 ± 0.2 ▼ | +1.10 ± 0.02 | 1.9M | 0% |
| pledge_contest_delegators_10m | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 1x; 10M ADA | +4.1 ± 0.1 ▲ | -0.9 ± 0.2 ▼ | +2.36 ± 0.02 | 20.3M | 1% |
| pledge_contest_1m | linear, pay 100, pledge soft cap 1x; 1M ADA | +2.2 ± 0.1 | -1.5 ± 0.2 ▼ | +0.72 ± 0.01 | 2.0M | 1% |

By response scenario:

| scheme | Participation (low) | Participation (central) | Participation (high) | Decentralisation (low) | Decentralisation (central) | Decentralisation (high) |
|---|---|---|---|---|---|---|
| activity_gate | +2.9 | +4.5 | +5.9 | -1.1 | -1.9 | -3.2 |
| g1_1 | +1.0 | +3.2 | +6.7 | -0.0 | -0.8 | -1.8 |
| pledge_contest_10m_rate10 | +0.4 | +3.1 | +6.7 | -0.0 | -1.5 | -3.1 |
| pledge_contest_rate10 | +0.4 | +3.1 | +6.1 | -0.0 | -1.5 | -3.2 |
| pledge_contest_all_rate5 | +0.3 | +1.8 | +5.8 | +0.0 | -1.4 | -3.3 |
| pledge_contest_rate5_hold3 | +0.3 | +0.5 | +5.4 | -0.0 | -0.0 | -2.9 |
| pledge_contest_rate2 | +0.2 | +0.3 | +3.4 | +0.0 | +0.1 | -3.8 |
| pledge_contest_rate5_hold18 | +0.3 | +0.5 | +2.5 | -0.0 | -0.0 | -1.5 |
| pledge_contest_delegators_10m | +1.1 | +4.3 | +6.8 | +0.7 | -0.7 | -2.9 |
| pledge_contest_1m | +0.6 | +2.3 | +3.6 | -0.1 | -1.4 | -3.0 |

### Accepting a cost in participation, decentralisation (needs another hard fork)

1 unbeaten among the finalists that give up exactly this.

| scheme | rule | Participation | Decentralisation | Skin in the game | Reward sustainability | Sybil resistance |
|---|---|---|---|---|---|---|
| pledge_hard_cap | linear, pledge hard cap 1000x; 5M ADA | -16.7 ± 0.2 ▼ | -5.2 ± 0.3 ▼ | +1.78 ± 0.03 ▲ | 10.1M | 0% |

By response scenario:

| scheme | Participation (low) | Participation (central) | Participation (high) | Decentralisation (low) | Decentralisation (central) | Decentralisation (high) |
|---|---|---|---|---|---|---|
| pledge_hard_cap | -20.3 | -17.0 | -12.8 | -12.7 | -1.7 | -1.3 |

### Where the named schemes end up

| scheme | gives up | unbeaten among designs giving up the same |
|---|---|---|
| skip_top20_min_pledge_by_power_1x | nothing | yes |
| skip_top20_min_pledge_by_power_10m | nothing | yes |
| skip_top30_min_pledge_flat_1x_not_top50_hold1 | nothing | yes |
| capped_1m | nothing | yes |
| capped_2m5 | nothing | yes |
| pledge_backed_delegators_half | nothing | yes |
| skip_top20_min_pledge_by_power_2m5 | nothing | yes |
| pledge_contest_skip10 | nothing | yes |
| skip_top20_min_pledge_by_power_1x_rate10 | nothing | yes |
| pledge_contest_delegators_skip20_rate5 | nothing | yes |
| pledge_contest_delegators_skip20_rate10 | nothing | yes |
| pledge_contest_sqrt | nothing | yes |
| activity_gate | decentralisation | yes |
| sqrt_delegators_by_power | decentralisation | yes |
| pledge_contest_delegators_10m | decentralisation | yes |
| pledge_contest_1m | decentralisation | yes |
| pledge_contest_rate2 | decentralisation | yes |
| pledge_contest_rate10 | decentralisation | yes |
| pledge_contest_all_rate5 | decentralisation | yes |
| pledge_contest_10m_rate10 | decentralisation | yes |
| pledge_contest_rate5_hold3 | decentralisation | yes |
| pledge_contest_rate5_hold18 | decentralisation | yes |
| middle_out | nothing | no |
| skip_top20_delegators_min_pledge_by_power | nothing | no |
| skip_top20_min_pledge_delegators_sqrt | nothing | no |
| skip_top20_min_pledge_by_power_5x | nothing | no |
| skip_top20_min_pledge_by_power_10x | nothing | no |
| skip_top20_min_pledge_flat_1x | nothing | no |
| skip_top30_min_pledge_flat_1x | nothing | no |
| skip_top30_min_pledge_by_power_1x | nothing | no |
| skip_top20_min_pledge_by_power_1x_not_top50 | nothing | no |
| skip_top30_min_pledge_flat_1x_not_top50 | nothing | no |
| skip_top30_min_pledge_by_power_1x_not_top50 | nothing | no |
| skip_top30_min_pledge_flat_1x_not_top50_hold3 | nothing | no |
| skip_top30_min_pledge_by_power_1x_not_top50_hold1 | nothing | no |
| skip_top30_min_pledge_by_power_1x_not_top50_hold3 | nothing | no |
| skip_top30_min_pledge_by_power_1x_not_top50_hold18 | nothing | no |
| skip_top30_min_pledge_by_power_1x_not_top50_hold36 | nothing | no |
| skip_top30_by_power_1x_not_top50 | nothing | no |
| skip_top30_by_power_1x_not_top50_hold3 | nothing | no |
| skip_top30_by_power_1x_not_top50_hold18 | nothing | no |
| skip_top30_by_power_1x_not_top50_hold36 | nothing | no |
| proportional | decentralisation | no |
| equal | nothing | no |
| sqrt | decentralisation | no |
| capped | nothing | no |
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
| delegators_not_top20 | decentralisation | no |
| top100_delegators_not_top20 | decentralisation | no |
| capped_10m | nothing | no |
| delegators_not_top10 | decentralisation | no |
| delegators_not_top20_pledge | decentralisation | no |
| skip_top20_delegators_min_pledge | nothing | no |
| top100_delegators_not_top20_min_pledge | decentralisation | no |
| proportional_delegators_by_power | decentralisation | no |
| proportional_delegators_sqrt | decentralisation | no |
| proportional_delegators_equal | decentralisation | no |
| sqrt_delegators_sqrt | decentralisation | no |
| sqrt_delegators_equal | nothing | no |
| equal_delegators_by_power | nothing | no |
| equal_delegators_sqrt | nothing | no |
| equal_delegators_equal | nothing | no |
| skip_top20_delegators_by_power | nothing | no |
| skip_top20_min_pledge_delegators_equal | nothing | no |
| pledge_contest_top25 | decentralisation | no |
| pledge_contest_top50 | decentralisation | no |
| pledge_contest_top50_2x | decentralisation | no |
| pledge_contest_top50_10x | decentralisation | no |
| top50_proportional | decentralisation | no |
| pledge_contest_5x | decentralisation | no |
| pledge_contest_10x | decentralisation | no |
| pledge_contest_100x | decentralisation | no |
| pledge_contest_top200_10x | decentralisation | no |
| top200_proportional | decentralisation | no |
| pledge_contest_all_10x | decentralisation | no |
| top100_min_pledge | decentralisation | no |
| pledge_contest_share | decentralisation | no |
| pledge_contest_cap1m | nothing | no |
| pledge_contest_10m | decentralisation | no |
| skip_top20_min_pledge_by_power_1x_ycap1_5 | nothing | no |
| skip_top20_min_pledge_by_power_1x_ycap2 | nothing | no |
| skip_top20_min_pledge_by_power_1x_ycap3 | nothing | no |
| skip_top20_min_pledge_by_power_1x_ycap5 | nothing | no |
| skip_top20_min_pledge_sqrt_1x_ycap2 | nothing | no |
| skip_top20_delegators_min_pledge_by_power_ycap2 | nothing | no |
| skip_top30_min_pledge_flat_1x_not_top50_hold18 | nothing | no |
| skip_top30_min_pledge_flat_1x_not_top50_hold36 | nothing | no |
| top100_delegators_not_top20_min_pledge_hold1 | decentralisation | no |
| top100_delegators_not_top20_min_pledge_hold3 | decentralisation | no |
| top100_delegators_not_top20_min_pledge_hold18 | decentralisation | no |
| top100_delegators_not_top20_min_pledge_hold36 | decentralisation | no |
| proportional_delegators_by_power_20 | decentralisation | no |
| proportional_delegators_by_power_80 | decentralisation | no |
| proportional_delegators_equal_20 | decentralisation | no |
| proportional_delegators_equal_80 | decentralisation | no |
| exclude_k_pay_n | nothing | no |
| pledge_soft_cap_skip20 | nothing | no |
| pledge_soft_cap_skip10 | nothing | no |
| pledge_soft_cap_capped | nothing | no |
| pledge_backed_delegators | nothing | no |
| skip_top20_delegators | nothing | no |
| haircut_top20_delegators | nothing | no |
| small_drep_delegators | nothing | no |
| pledge_backed_delegators_2x | nothing | no |
| pledge_backed_delegators_5x | nothing | no |
| pledge_backed_delegators_uncapped | decentralisation | no |
| skip_top10_delegators | nothing | no |
| pledge_soft_cap_skip20_min_pledge | nothing | no |
| pledge_soft_cap_2x_delegators_flat | decentralisation | no |
| pledge_soft_cap_2x_delegators_by_power | decentralisation | no |
| haircut_top20_delegators_by_power | nothing | no |
| delegators_not_top20_2x_flat | decentralisation | no |
| delegators_not_top20_2x_by_power | decentralisation | no |
| skip_top20_min_pledge_by_power_half | nothing | no |
| pledge_contest | decentralisation | no |
| pledge_contest_delegators | decentralisation | no |
| pledge_contest_2x | decentralisation | no |
| pledge_contest_top200 | decentralisation | no |
| pledge_contest_top200_2x | decentralisation | no |
| pledge_contest_top400 | decentralisation | no |
| pledge_contest_all | decentralisation | no |
| pledge_contest_all_2x | decentralisation | no |
| pledge_contest_skip20 | nothing | no |
| pledge_contest_gate70 | decentralisation | no |
| pledge_contest_min10_delegators | decentralisation | no |
| pledge_contest_cap5m | nothing | no |
| pledge_contest_roll_down | decentralisation | no |
| pledge_contest_2m5 | decentralisation | no |
| pledge_contest_delegators_20 | decentralisation | no |
| pledge_contest_delegators_80 | decentralisation | no |
| pledge_contest_delegators_flat | decentralisation | no |
| pledge_contest_delegators_not_top10 | decentralisation | no |
| pledge_contest_delegators_not_top20 | decentralisation | no |
| pledge_contest_delegators_skip20 | nothing | no |
| pledge_contest_delegators_top200 | decentralisation | no |
| pledge_contest_delegators_all | decentralisation | no |
| pledge_contest_delegators_2x | decentralisation | no |
| pledge_contest_delegators_10x | decentralisation | no |
| pledge_contest_delegators_2m5 | decentralisation | no |
| pledge_contest_rate5 | decentralisation | no |
| pledge_contest_rate20 | decentralisation | no |
| pledge_contest_rate50 | decentralisation | no |
| pledge_contest_all_rate10 | decentralisation | no |
| pledge_contest_delegators_rate5 | decentralisation | no |
| pledge_contest_delegators_rate10 | decentralisation | no |
| skip_top20_min_pledge_by_power_1x_rate5 | nothing | yes |
| pledge_contest_delegators_all_20 | decentralisation | no |
| pledge_contest_delegators_all_20_2m5 | decentralisation | no |
| pledge_contest_delegators_all_20_not_top20 | decentralisation | no |
| pledge_contest_delegators_all_skip20 | nothing | no |
| pledge_contest_delegators_all_skip20_20 | nothing | no |
| pledge_contest_delegators_skip20_20 | nothing | no |
| pledge_contest_delegators_skip20_2m5 | nothing | no |
| pledge_contest_delegators_ycap2 | decentralisation | no |
| pledge_contest_delegators_skip20_ycap2 | nothing | no |
| skip_top50_min_pledge_flat_1x | nothing | no |
| skip_top70_min_pledge_flat_1x | nothing | no |
| skip_top100_min_pledge_flat_1x | decentralisation | no |
| skip_top50_min_pledge_by_power_1x | nothing | no |
| skip_top70_min_pledge_by_power_1x | nothing | no |
| skip_top100_min_pledge_by_power_1x | decentralisation | no |
| skip_share88_min_pledge_flat_1x | nothing | no |
| skip_share93_min_pledge_flat_1x | nothing | no |
| skip_share93_min_pledge_by_power_1x | nothing | no |
| skip_top50_min_pledge_flat_1x_not_top70 | nothing | no |
| skip_top20_delegators_hold1 | nothing | no |
| skip_top20_delegators_hold3 | nothing | no |
| skip_top20_delegators_hold18 | nothing | no |
| skip_top20_delegators_hold36 | nothing | no |
| pledge_contest_delegators_skip20_hold1 | nothing | no |
| pledge_contest_delegators_skip20_hold3 | nothing | no |
| pledge_contest_delegators_skip20_hold18 | nothing | no |
| pledge_contest_delegators_skip20_hold36 | nothing | no |
| pledge_contest_rate5_hold1 | decentralisation | no |
| pledge_contest_rate5_hold36 | nothing | no |

The guardrails are judgement calls in `config.yaml`. Moving one and running `rss-gov report` regroups these tables without simulating anything.

![front](figures/front.png)

## Ranking by net benefit

One score per design: what its gains are worth at the values in `config.yaml` (`ranking`), minus its cost and what one actor could take by splitting into many DReps, in ADA a year, with the `central` reactions, over 72 epochs (a year) of paying at the programme's rate: pledge, delegation and registrations take time to move, and a programme worth trying is one worth keeping. An average over the reactions would mostly be what the strongest give. With the weakest reactions (`low`) a design may lose at most 50% of its yearly cost; designs that lose more are ranked after all that do not. The values are judgements, not measurements: 1M ADA a year for 1 point of participation, 1.25M for 1 more DRep holding two thirds of the power, 4.5M for 1 point of pledge backing; ADA lost to splitting counts 1× on top of the cost. Paying nothing scores 0. Every design is scored on the same holdout seeds; ± is the 95% interval.

*Over 36 epochs*: the same design over the programme's six months with the `central` reactions, what a first programme would show by its end, and its rank there. *Behind the best*: the most it falls short of the best design in any one scenario. *Pays off from*: the share of these values at which its gains cover its cost with the `central` reactions. *First*: how often it ranks first when every value moves by up to 50% either way. *Gives up*: the guardrail it crosses.

Designs that need only CIP-159 (207 designs: the experiment's and the search's finalists; 30 inside the floor), the top 15:

| rank | scheme | rule | net benefit, `central` | `low` | `high` | over 36 epochs | rank over 36 | behind the best | pays off from | first, values ±50% | gives up |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | g7_14 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | +4.3M ± 0.5M | -10.0M | +28.8M | -2.1M ± 0.4M | 47 | 10.2M | 0.83× | 48% |  |
| 2 | skip_top30_by_power_1x_not_top50_hold3 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 3 epochs; 5M ADA | +4.3M ± 0.5M | -4.6M | +23.1M | -0.4M ± 0.4M | 27 | 5.7M | 0.70× | 6% |  |
| 3 | skip_top30_by_power_1x_not_top50 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | +4.3M ± 0.5M | -4.7M | +23.5M | -0.3M ± 0.4M | 24 | 5.3M | 0.70× | 8% |  |
| 4 | skip_top30_by_power_1x_not_top50_hold18 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 18 epochs; 5M ADA | +3.6M ± 0.5M | -4.8M | +20.9M | -1.6M ± 0.4M | 43 | 7.9M | 0.74× | 0% |  |
| 5 | g12_9 | linear, skip top 30, gate 70%, 25% to delegators (by counted power), not via top 50, pledge soft cap 1x; 1M ADA | +2.6M ± 0.3M | -0.9M | +14.2M | +1.3M ± 0.2M | 1 | 14.6M | 0.44× | 9% |  |
| 6 | skip_top30_by_power_1x_not_top50_hold36 | linear, skip top 30, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x, pledge held 36 epochs; 5M ADA | +2.5M ± 0.5M | -4.8M | +19.0M | -2.4M ± 0.4M | 52 | 9.8M | 0.80× | 0% |  |
| 7 | pledge_contest_delegators_skip20_rate10 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +1.4M ± 0.3M | -0.3M | +17.9M | +0.4M ± 0.2M | 5 | 10.9M | 0.52× | 7% |  |
| 8 | skip_top20_min_pledge_by_power_2m5 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 2.5M ADA | +1.2M ± 0.4M | -2.5M | +9.9M | -1.0M ± 0.3M | 34 | 18.9M | 0.81× | 0% |  |
| 9 | g19_13 | delegators^0.75, 50% equal, cap 2M, top 10 at 25%, pay 50 (roll-down), min 10k, gate 50%, rationale +100%, pot at most 20% of pledge a year; 5M ADA | +0.9M ± 0.3M | +0.0M | +1.7M | +0.7M ± 0.2M | 4 | 27.1M | 0.54× | 9% |  |
| 10 | pledge_contest_rate2 | linear, pay 100, pledge soft cap 1x, pot at most 2% of pledge a year; 5M ADA | +0.5M ± 0.3M | +0.2M | +10.9M | +0.2M ± 0.2M | 9 | 17.9M | 0.28× | 3% | decentralisation |
| 11 | g13_5 | linear, skip top 10, pay 100, pledge soft cap 1x, pot at most 20% of pledge a year; 5M ADA | +0.5M ± 0.4M | -1.1M | +17.4M | -1.0M ± 0.3M | 33 | 11.4M | 0.93× | 0% |  |
| 12 | skip_top20_min_pledge_by_power_1x_rate5 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | +0.5M ± 0.3M | -0.0M | +1.1M | -0.0M ± 0.2M | 17 | 27.7M | 0.45× | 0% |  |
| 13 | pledge_contest_delegators_skip20_rate5 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | +0.4M ± 0.2M | -0.2M | +15.0M | -0.0M ± 0.2M | 20 | 13.8M | 0.53× | 0% |  |
| 14 | skip_top20_min_pledge_by_power_1x_rate10 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +0.4M ± 0.3M | -0.2M | +8.3M | -0.1M ± 0.2M | 23 | 20.5M | 0.71× | 0% |  |
| 15 | g1_1 | linear, 50% equal, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +0.3M ± 0.3M | -0.0M | +11.1M | +1.1M ± 0.2M | 2 | 17.7M | 0.92× | 10% | decentralisation |
| 22 | paying nothing |  | +0.0M ± 0.0M | +0.0M | +0.0M | +0.0M ± 0.0M | 14 | 28.8M |  | 0% |  |

- Smallest shortfall in any scenario, inside the floor: `skip_top30_by_power_1x_not_top50`, never more than 5.3M ADA a year behind the best.
- Best over the programme's 36 epochs: `g12_9`, +1.3M ADA a year (rank 5 over a year).
- Best design that needs another hard fork: `middle_out_fee_10k`, +2.0M ADA a year.

## The leading designs, checked again

The 12 best designs inside the floor that need only CIP-159 and beat paying nothing, simulated again on 100 seeds no earlier step used, each over a year as ranked: with each reaction strength and with the `central` reactions under other assumptions about behaviour (`hazard_cap_3` (hazard_cap 3), `max_yield_10` (max_yield_pp 10), `entry_cap_2` (entry_cap 2), `vote_cost_200` (vote_cost_ada 200), `leaving_2` (delegator_response 2)). Net benefit in ADA a year at the ranking's values, with the design's rank among these and paying nothing in brackets; *worst rank* is its lowest rank in any of these checks but `high`, which is the upside. A design that leads only in the model the search was tuned in falls here.

| scheme | `low` | `central` | `high` | `central@hazard_cap_3` | `central@max_yield_10` | `central@entry_cap_2` | `central@vote_cost_200` | `central@leaving_2` | worst rank |
|---|---|---|---|---|---|---|---|---|---|
| g12_9 | -1.0M (6) | +2.3M (5) | +13.9M (8) | +2.3M (5) | +2.3M (3) | +2.4M (5) | +0.9M (4) | +6.1M (7) | 7 |
| pledge_contest_delegators_skip20_rate10 | -0.5M (5) | +1.1M (7) | +17.9M (6) | +1.1M (7) | +1.1M (6) | +1.3M (7) | +0.3M (6) | +3.3M (8) | 8 |
| skip_top30_by_power_1x_not_top50 | -5.2M (9) | +3.9M (2) | +23.3M (2) | +3.9M (3) | +3.1M (1) | +4.4M (1) | +1.3M (1) | +33.9M (5) | 9 |
| skip_top30_by_power_1x_not_top50_hold18 | -5.2M (10) | +3.0M (4) | +20.9M (4) | +3.0M (4) | +1.6M (5) | +3.4M (4) | +1.1M (3) | +35.6M (2) | 10 |
| skip_top20_min_pledge_by_power_1x_rate5 | -0.1M (3) | +0.3M (9) | +0.8M (12) | +0.3M (9) | +0.2M (9) | +0.1M (11) | -0.0M (9) | +1.5M (9) | 11 |
| g19_13 | -0.2M (4) | +0.2M (10) | +1.3M (11) | +0.2M (10) | +0.2M (10) | +0.5M (9) | -0.4M (11) | +0.2M (10) | 11 |
| skip_top30_by_power_1x_not_top50_hold3 | -5.2M (11) | +4.0M (1) | +22.9M (3) | +4.0M (2) | +2.7M (2) | +4.3M (2) | +1.3M (2) | +34.3M (4) | 11 |
| skip_top20_min_pledge_by_power_2m5 | -2.9M (8) | +0.7M (8) | +9.5M (10) | +0.7M (8) | +0.5M (7) | +0.7M (8) | -0.9M (12) | +11.7M (6) | 12 |
| skip_top30_by_power_1x_not_top50_hold36 | -5.3M (12) | +2.1M (6) | +18.7M (5) | +2.1M (6) | +0.2M (8) | +2.2M (6) | +0.5M (5) | +34.9M (3) | 12 |
| pledge_contest_rate2 | -0.0M (2) | +0.1M (11) | +10.5M (9) | +0.1M (11) | +0.1M (11) | -0.3M (13) | -0.0M (10) | +0.1M (11) | 13 |
| g13_5 | -1.2M (7) | -0.2M (13) | +17.0M (7) | -0.2M (13) | -0.2M (13) | +0.2M (10) | -1.1M (13) | -0.2M (13) | 13 |
| g7_14 | -10.3M (13) | +3.8M (3) | +28.4M (1) | +4.2M (1) | +2.2M (4) | +4.1M (3) | +0.2M (7) | +37.0M (1) | 13 |

What the gains rest on: net benefit with only one reaction switched on at its central strength (voting, delegators chasing yield, DReps turning pay into reach, DReps adding pledge). A design whose gains rest on one reaction is only as sure as that reaction.

| scheme | `voting_only` | `yield_only` | `reinvest_only` | `pledge_only` |
|---|---|---|---|---|
| g12_9 | -1.5M | -1.8M | -1.5M | -0.8M |
| pledge_contest_delegators_skip20_rate10 | -0.9M | -0.7M | -0.3M | -0.5M |
| skip_top30_by_power_1x_not_top50 | -9.4M | -3.0M | -9.6M | -9.0M |
| skip_top30_by_power_1x_not_top50_hold18 | -9.6M | -2.9M | -9.6M | -9.1M |
| skip_top20_min_pledge_by_power_1x_rate5 | -0.1M | -0.2M | -0.0M | -0.2M |
| g19_13 | +1.0M | -1.0M | -1.9M | -1.0M |
| skip_top30_by_power_1x_not_top50_hold3 | -9.5M | -2.8M | -9.6M | -9.0M |
| skip_top20_min_pledge_by_power_2m5 | -4.5M | -2.1M | -4.5M | -3.9M |
| skip_top30_by_power_1x_not_top50_hold36 | -9.6M | -3.0M | -9.6M | -9.4M |
| pledge_contest_rate2 | +0.1M | -0.1M | -0.2M | -0.1M |
| g13_5 | -1.7M | -1.4M | -1.0M | -1.8M |
| g7_14 | -19.6M | -2.2M | -19.4M | -19.1M |

## How to read this

- The unpaid world is fitted to chain history and tested on held-out epochs. How people react to money is **assumed**: four response channels, each at low, central and high strength. A result that holds only in `high` is a hope, not a finding.
- Cost and the gain from splitting are exact for a given formula. The other axes are conditional on the response assumptions.
- Pledge comes from accounts linked to a DRep on chain (the funder of its registration, its declared payment address). That misses ADA the DRep holds elsewhere and can count ADA that is not the DRep's. A real programme needs signed declarations.
- A hard cap on voting power is simulated mechanically: delegators of a capped DRep are not modelled as moving away, so its cost in participation is an upper bound.
- Differences smaller than their ± are not differences.
- Only real-world data can measure the responses. `METHODS.md` describes how a programme could be set up to measure them.
