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
| proportional | +4.4 ± 0.1 ▲ | -2.1 ± 0.2 ▼ | -0.01 ± 0.00 | 10.1M | 0% |
| equal | +3.5 ± 0.1 ▲ | +0.2 ± 0.2 | +0.01 ± 0.00 | 10.1M | 87% |
| sqrt | +4.6 ± 0.1 ▲ | -1.2 ± 0.2 ▽ | -0.00 ± 0.00 | 10.1M | 15% |
| capped | +4.5 ± 0.1 ▲ | -0.5 ± 0.2 | -0.00 ± 0.00 | 10.1M | 30% |
| middle_out | +2.6 ± 0.1 ▲ | +1.8 ± 0.3 △ | -0.00 ± 0.00 | 10.1M | 24% |
| activity_gate | +4.5 ± 0.1 ▲ | -2.2 ± 0.2 ▼ | -0.01 ± 0.00 | 10.1M | 0% |
| rationale_bonus | +4.5 ± 0.1 ▲ | -1.3 ± 0.2 ▽ | -0.00 ± 0.00 | 10.1M | 18% |
| small_drep_floor | +4.5 ± 0.1 ▲ | -1.3 ± 0.2 ▽ | -0.01 ± 0.00 | 10.1M | 15% |
| delegator_flat | +4.4 ± 0.1 ▲ | -2.5 ± 0.3 ▼ | -0.05 ± 0.00 | 10.1M | 0% |
| delegator_passthrough_sqrt | +4.1 ± 0.1 ▲ | -0.9 ± 0.3 ▽ | -0.02 ± 0.01 | 10.1M | 15% |
| pledge_soft_cap | +4.0 ± 0.1 ▲ | -1.8 ± 0.2 ▽ | +0.01 ± 0.00 | 10.1M | 0% |
| pledge_hard_cap | -17.1 ± 0.2 ▼ | -1.8 ± 0.2 ▼ | +1.47 ± 0.02 ▲ | 10.1M | 0% |
| top_m_equal | +4.3 ± 0.1 ▲ | -0.3 ± 0.1 | -0.00 ± 0.00 | 10.1M | 23% |
| top_m_proportional | +4.4 ± 0.1 ▲ | -2.1 ± 0.2 ▼ | -0.01 ± 0.00 | 10.1M | 0% |
| threshold_k | +3.5 ± 0.1 ▲ | -2.8 ± 0.2 ▼ | -0.01 ± 0.00 | 9.2M | 4% |
| threshold_k_proportional | +3.5 ± 0.1 ▲ | -3.3 ± 0.2 ▼ | -0.01 ± 0.00 | 10.1M | 0% |
| equal_plus_power | +4.3 ± 0.1 ▲ | -1.5 ± 0.2 ▽ | +0.00 ± 0.00 | 10.1M | 44% |
| exclude_k_pay_n | +0.2 ± 0.0 | +0.2 ± 0.1 | +0.00 ± 0.00 | 0.1M | 1% |
| top_haircut | +4.6 ± 0.1 ▲ | -1.3 ± 0.2 ▽ | -0.00 ± 0.00 | 10.1M | 19% |
| top_100_gated | +4.3 ± 0.1 ▲ | -0.4 ± 0.2 | -0.00 ± 0.00 | 10.1M | 19% |
| delegators_first | +4.2 ± 0.1 ▲ | -2.4 ± 0.3 ▼ | -0.06 ± 0.00 | 10.1M | 1% |
| delegator_count_sqrt | +4.2 ± 0.1 ▲ | -1.1 ± 0.2 ▽ | -0.00 ± 0.00 | 10.1M | 59% |
| pledge_soft_cap_skip20 | +1.4 ± 0.0 △ | +2.3 ± 0.2 △ | +0.56 ± 0.01 △ | 10.1M | 3% |
| pledge_soft_cap_skip10 | +2.2 ± 0.1 △ | +1.2 ± 0.2 △ | +0.50 ± 0.01 △ | 10.1M | 3% |
| pledge_soft_cap_capped | +3.7 ± 0.1 △ | -0.7 ± 0.2 | +0.60 ± 0.01 △ | 10.1M | 0% |
| pledge_backed_delegators | +2.9 ± 0.1 △ | +2.2 ± 0.3 ▲ | +0.39 ± 0.01 △ | 10.1M | 0% |
| skip_top20_delegators | +3.9 ± 0.2 ▲ | +5.4 ± 0.3 ▲ | +0.18 ± 0.01 △ | 10.1M | 34% |
| haircut_top20_delegators | +3.0 ± 0.1 ▲ | -1.0 ± 0.3 ▽ | +0.36 ± 0.01 △ | 10.1M | 0% |
| small_drep_delegators | +3.4 ± 0.1 ▲ | +0.7 ± 0.2 △ | +0.30 ± 0.01 △ | 10.1M | 9% |
| delegators_not_top20 | +5.1 ± 0.1 ▲ | -0.6 ± 0.3 | -0.06 ± 0.00 | 10.1M | 19% |
| top100_delegators_not_top20 | +5.2 ± 0.1 ▲ | -0.8 ± 0.3 | -0.06 ± 0.01 | 10.1M | 20% |
| pledge_contest | +4.0 ± 0.1 △ | -1.6 ± 0.2 ▽ | +0.75 ± 0.02 △ | 10.1M | 1% |
| pledge_contest_delegators | +4.0 ± 0.1 ▲ | -0.3 ± 0.2 ▽ | +0.96 ± 0.01 △ | 10.1M | 1% |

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
| delegator_flat | +3.1 | +1.0 | +0.2 | +0.0 | +4.4 |
| delegator_passthrough_sqrt | +3.1 | +0.8 | +0.2 | +0.0 | +4.1 |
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
| delegators_first | +2.7 | +1.4 | +0.2 | +0.0 | +4.2 |
| delegator_count_sqrt | +4.1 | +0.0 | +0.2 | +0.0 | +4.2 |
| pledge_soft_cap_skip20 | +0.4 | +0.0 | -0.0 | +0.1 | +1.4 |
| pledge_soft_cap_skip10 | +0.5 | +0.0 | -0.0 | +0.1 | +2.2 |
| pledge_soft_cap_capped | +1.2 | +0.0 | -0.0 | +0.1 | +3.7 |
| pledge_backed_delegators | +0.8 | +0.7 | -0.1 | +0.1 | +2.9 |
| skip_top20_delegators | +0.3 | +3.3 | +0.0 | +0.0 | +3.9 |
| haircut_top20_delegators | +0.7 | +1.3 | -0.0 | +0.1 | +3.0 |
| small_drep_delegators | +1.3 | +0.9 | -0.0 | +0.1 | +3.4 |
| delegators_not_top20 | +3.8 | +1.1 | +0.2 | +0.0 | +5.1 |
| top100_delegators_not_top20 | +3.8 | +1.2 | +0.2 | +0.0 | +5.2 |
| pledge_contest | +1.2 | +0.0 | -0.0 | +0.1 | +4.0 |
| pledge_contest_delegators | +1.0 | +0.6 | -0.0 | +0.1 | +4.0 |

Decentralisation: change in DReps needed for 2/3 of voting power (DReps)

| scheme | voting only | yield only | reinvest only | pledge only | central |
|---|---|---|---|---|---|
| proportional | -0.0 | +0.0 | -2.2 | +0.0 | -2.1 |
| equal | +0.3 | +0.0 | -0.3 | +0.0 | +0.2 |
| sqrt | +0.2 | +0.0 | -1.4 | +0.0 | -1.2 |
| capped | +0.2 | +0.0 | -0.8 | +0.0 | -0.5 |
| middle_out | +0.5 | +0.0 | +1.2 | +0.0 | +1.8 |
| activity_gate | +0.0 | +0.0 | -2.3 | +0.0 | -2.2 |
| rationale_bonus | +0.1 | +0.0 | -1.4 | +0.0 | -1.3 |
| small_drep_floor | +0.1 | +0.0 | -1.5 | +0.0 | -1.3 |
| delegator_flat | -0.1 | -0.7 | -1.9 | +0.0 | -2.5 |
| delegator_passthrough_sqrt | +0.1 | +0.3 | -1.2 | +0.0 | -0.9 |
| pledge_soft_cap | +0.0 | +0.0 | -0.8 | -0.0 | -1.8 |
| pledge_hard_cap | -13.0 | -12.9 | -14.1 | +0.0 | -1.8 |
| top_m_equal | +0.1 | +0.0 | -0.6 | +0.0 | -0.3 |
| top_m_proportional | -0.0 | +0.0 | -2.3 | +0.0 | -2.1 |
| threshold_k | -0.3 | +0.0 | -2.6 | +0.0 | -2.8 |
| threshold_k_proportional | -0.4 | +0.0 | -3.2 | +0.0 | -3.3 |
| equal_plus_power | +0.2 | +0.0 | -1.7 | +0.0 | -1.5 |
| exclude_k_pay_n | +0.1 | +0.0 | +0.1 | +0.0 | +0.2 |
| top_haircut | +0.0 | +0.0 | -1.6 | +0.0 | -1.3 |
| top_100_gated | +0.2 | +0.0 | -0.8 | +0.0 | -0.4 |
| delegators_first | -0.1 | -0.7 | -1.5 | +0.0 | -2.4 |
| delegator_count_sqrt | +0.1 | +0.0 | -1.4 | +0.0 | -1.1 |
| pledge_soft_cap_skip20 | +0.2 | +0.0 | +0.8 | +0.2 | +2.3 |
| pledge_soft_cap_skip10 | +0.3 | +0.0 | +0.7 | +0.2 | +1.2 |
| pledge_soft_cap_capped | +0.0 | +0.0 | -0.2 | +0.2 | -0.7 |
| pledge_backed_delegators | +0.1 | +3.3 | -0.0 | +0.1 | +2.2 |
| skip_top20_delegators | +0.2 | +4.2 | +0.4 | +0.1 | +5.4 |
| haircut_top20_delegators | +0.1 | -0.5 | +0.3 | +0.1 | -1.0 |
| small_drep_delegators | +0.0 | +3.2 | -0.1 | +0.0 | +0.7 |
| delegators_not_top20 | -0.1 | +2.0 | -2.2 | +0.0 | -0.6 |
| top100_delegators_not_top20 | -0.0 | +1.9 | -2.2 | +0.0 | -0.8 |
| pledge_contest | -0.0 | +0.0 | -0.4 | +0.1 | -1.6 |
| pledge_contest_delegators | -0.0 | +1.7 | -0.4 | +0.2 | -0.3 |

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
| delegator_flat | -0.00 | -0.04 | -0.00 | +0.00 | -0.05 |
| delegator_passthrough_sqrt | -0.00 | -0.02 | -0.00 | +0.00 | -0.02 |
| pledge_soft_cap | +0.00 | +0.00 | -0.00 | +0.02 | +0.01 |
| pledge_hard_cap | +3.44 | +3.51 | +2.93 | +1.52 | +1.47 |
| top_m_equal | +0.00 | +0.00 | -0.00 | +0.00 | -0.00 |
| top_m_proportional | -0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| threshold_k | -0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| threshold_k_proportional | -0.00 | +0.00 | -0.01 | +0.00 | -0.01 |
| equal_plus_power | +0.01 | +0.00 | -0.00 | +0.00 | +0.00 |
| exclude_k_pay_n | -0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| top_haircut | -0.00 | +0.00 | -0.01 | +0.00 | -0.00 |
| top_100_gated | +0.00 | +0.00 | -0.00 | +0.00 | -0.00 |
| delegators_first | -0.00 | -0.06 | -0.00 | +0.00 | -0.06 |
| delegator_count_sqrt | +0.00 | +0.00 | -0.01 | +0.00 | -0.00 |
| pledge_soft_cap_skip20 | +0.00 | +0.00 | +0.00 | +0.50 | +0.56 |
| pledge_soft_cap_skip10 | +0.00 | +0.00 | +0.01 | +0.45 | +0.50 |
| pledge_soft_cap_capped | +0.00 | +0.00 | +0.00 | +0.57 | +0.60 |
| pledge_backed_delegators | +0.00 | +0.02 | +0.00 | +0.42 | +0.39 |
| skip_top20_delegators | +0.00 | -0.13 | -0.00 | +0.22 | +0.18 |
| haircut_top20_delegators | +0.00 | -0.05 | +0.00 | +0.39 | +0.36 |
| small_drep_delegators | +0.00 | -0.03 | -0.00 | +0.35 | +0.30 |
| delegators_not_top20 | -0.00 | -0.05 | -0.01 | +0.00 | -0.06 |
| top100_delegators_not_top20 | -0.00 | -0.06 | -0.01 | +0.00 | -0.06 |
| pledge_contest | +0.00 | +0.00 | +0.00 | +0.72 | +0.75 |
| pledge_contest_delegators | +0.00 | -0.01 | +0.00 | +0.69 | +0.96 |

### Stress tests

Scenarios outside the ranking, each the reactions of a ranked scenario (named first) with one thing changed.

A wealthy newcomer self-delegates each epoch the part of its ADA that earns the most over the return it wants on that ADA and the cost of voting on everything: `central_whale` 100M ADA wanting 5% a year (1% of the pay or more under 127 of 262 paid designs); `central_whale_idle` 100M ADA wanting 1% a year (1% of the pay or more under 161 of 262 paid designs); `central_whale_split` 100M ADA wanting 1% a year, over as many as 20 DReps (1% of the pay or more under 188 of 262 paid designs); `low_whale_split` 100M ADA wanting 1% a year, over as many as 20 DReps (1% of the pay or more under 188 of 262 paid designs). Cells are its share of all that is paid, with the ADA it self-delegates and the DReps it runs, and the share of all voting power its DReps hold, with what others delegate to them; the last columns are the change against unpaid in DReps holding two thirds of the voting power without the newcomer and with it, counting its DReps as one. The 25 designs with the highest net benefit in `central` (from these runs, at the ranking's values; fee variants left out):

| scheme | net benefit, `central` | `central_whale` | `central_whale_idle` | `central_whale_split` | `low_whale_split` | DReps holding ⅔: `central` → `central_whale_split` | DReps holding ⅔: `low` → `low_whale_split` |
|---|---|---|---|---|---|---|---|
| skip_top30_min_pledge_flat_1x_not_top50 | +13.7M | 4% (3M; 1% of power) | 6% (10M; 1% of power) | 23% (62M in 14; 12% of power) | 32% (93M in 14; 9% of power) | +12.9 → +5.5 | +4.2 → +0.9 |
| skip_top50_min_pledge_by_power_1x | +13.5M | 2% (0M; 2% of power) | 2% (0M; 3% of power) | 20% (59M in 14; 18% of power) | 48% (100M in 10; 12% of power) | +14.4 → +2.3 | +2.9 → -1.1 |
| skip_top50_min_pledge_flat_1x_not_top70 | +13.4M | 3% (2M; 1% of power) | 3% (4M; 1% of power) | 21% (72M in 17; 10% of power) | 27% (80M in 10; 5% of power) | +13.2 → +7.3 | +0.9 → +0.7 |
| skip_top50_min_pledge_flat_1x | +13.4M | 3% (2M; 1% of power) | 3% (4M; 1% of power) | 21% (71M in 17; 9% of power) | 27% (80M in 10; 5% of power) | +13.2 → +7.4 | +0.9 → +0.7 |
| skip_top30_min_pledge_by_power_1x_not_top50 | +13.3M | 2% (0M; 2% of power) | 2% (0M; 2% of power) | 22% (61M in 14; 22% of power) | 36% (88M in 10; 12% of power) | +13.5 → -0.3 | +4.8 → -0.1 |
| skip_top20_min_pledge_by_power_1x_not_top50 | +11.8M | 2% (1M; 2% of power) | 3% (2M; 2% of power) | 24% (76M in 13; 19% of power) | 36% (94M in 12; 10% of power) | +11.9 → +1.1 | +4.2 → +0.5 |
| skip_share88_min_pledge_flat_1x | +10.7M | 5% (4M; 1% of power) | 5% (9M; 1% of power) | 20% (60M in 18; 9% of power) | 26% (68M in 10; 5% of power) | +11.3 → +6.3 | +0.9 → +0.8 |
| skip_top30_min_pledge_by_power_1x | +9.1M | 2% (0M; 2% of power) | 2% (0M; 2% of power) | 24% (81M in 13; 18% of power) | 36% (87M in 10; 12% of power) | +10.7 → +0.9 | +4.8 → -0.1 |
| skip_top30_min_pledge_flat_1x | +8.1M | 5% (5M; 1% of power) | 5% (6M; 1% of power) | 21% (65M in 15; 7% of power) | 32% (93M in 14; 9% of power) | +9.2 → +6.0 | +4.2 → +1.0 |
| skip_top20_min_pledge_by_power_1x | +5.0M | 2% (1M; 2% of power) | 3% (1M; 2% of power) | 26% (95M in 13; 15% of power) | 37% (95M in 13; 10% of power) | +7.1 → +1.4 | +4.2 → +0.5 |
| skip_top20_delegators_min_pledge_by_power | +4.5M | 2% (1M; 2% of power) | 3% (1M; 2% of power) | 27% (96M in 14; 15% of power) | 38% (95M in 13; 10% of power) | +7.1 → +1.3 | +4.2 → +0.8 |
| skip_top20_min_pledge_by_power_1x_ycap5 | +4.1M | 2% (1M; 2% of power) | 2% (2M; 2% of power) | 28% (94M in 13; 13% of power) | 39% (94M in 13; 10% of power) | +6.6 → +1.2 | +3.9 → +0.4 |
| skip_top20_delegators_by_power | +4.0M | 2% (1M; 2% of power) | 2% (1M; 2% of power) | 27% (96M in 13; 15% of power) | 40% (94M in 13; 9% of power) | +7.1 → +0.8 | +3.8 → +0.4 |
| skip_top20_min_pledge_flat_1x | +4.0M | 6% (7M; 1% of power) | 8% (15M; 2% of power) | 18% (64M in 11; 5% of power) | 30% (96M in 14; 7% of power) | +6.2 → +5.3 | +3.9 → +1.6 |
| skip_top20_min_pledge_by_power_5x | +3.9M | 2% (1M; 2% of power) | 2% (1M; 2% of power) | 28% (94M in 16; 16% of power) | 40% (94M in 13; 10% of power) | +7.0 → +0.5 | +4.4 → -0.1 |
| skip_top20_delegators_min_pledge | +3.6M | 5% (6M; 1% of power) | 8% (12M; 2% of power) | 17% (57M in 8; 4% of power) | 29% (93M in 12; 6% of power) | +6.1 → +5.2 | +3.9 → +1.8 |
| skip_top20_min_pledge_by_power_10x | +3.6M | 2% (1M; 2% of power) | 2% (1M; 2% of power) | 26% (95M in 15; 13% of power) | 37% (97M in 13; 9% of power) | +7.1 → +1.5 | +4.3 → +0.4 |
| skip_top20_min_pledge_by_power_1x_ycap3 | +3.5M | 4% (2M; 2% of power) | 3% (3M; 2% of power) | 29% (99M in 17; 11% of power) | 42% (97M in 12; 10% of power) | +6.3 → +1.6 | +3.8 → -0.3 |
| skip_top20_min_pledge_by_power_2m5 | +3.2M | 3% (1M; 2% of power) | 3% (2M; 2% of power) | 36% (84M in 14; 9% of power) | 50% (82M in 12; 6% of power) | +4.1 → +0.8 | +2.1 → +0.4 |
| skip_top20_min_pledge_delegators_sqrt | +2.7M | 3% (3M; 2% of power) | 4% (4M; 2% of power) | 30% (93M in 15; 14% of power) | 42% (93M in 13; 9% of power) | +7.9 → +0.7 | +4.6 → -0.0 |
| skip_top20_min_pledge_sqrt_1x_ycap2 | +2.7M | 6% (5M; 2% of power) | 5% (4M; 2% of power) | 26% (99M in 18; 8% of power) | 39% (99M in 13; 8% of power) | +5.9 → +2.7 | +3.6 → +0.3 |
| pledge_contest_delegators_skip20_2m5 | +2.5M | 7% (3M; 2% of power) | 8% (4M; 2% of power) | 56% (94M in 14; 7% of power) | 67% (76M in 10; 4% of power) | +3.1 → +0.3 | +1.1 → +0.3 |
| skip_top20_min_pledge_by_power_half | +2.5M | 3% (2M; 2% of power) | 4% (2M; 2% of power) | 43% (94M in 14; 11% of power) | 57% (97M in 13; 7% of power) | +6.0 → +1.4 | +3.0 → +0.5 |
| skip_top20_min_pledge_by_power_10m | +2.4M | 2% (0M; 3% of power) | 2% (0M; 3% of power) | 21% (94M in 15; 23% of power) | 28% (94M in 13; 19% of power) | +11.1 → +1.1 | +7.8 → -0.3 |
| skip_share93_min_pledge_flat_1x | +2.4M | 6% (8M; 1% of power) | 11% (26M; 2% of power) | 18% (52M in 20; 5% of power) | 25% (69M in 1; 4% of power) | +5.2 → +4.1 | +0.9 → +0.6 |

What DReps can afford to add as pledge: `central_poor` up to 2× their holdings, only what can be traced; `central` up to 5× their holdings, taken as at least 0.1% of their voting power; `central_rich` up to 7× their holdings, taken as at least 1.0% of their voting power. Change in skin in the game against unpaid (points), for the 25 paid designs that raise it most in `central` (fee variants left out):

| scheme | `central_poor` | `central` | `central_rich` |
|---|---|---|---|
| pledge_hard_cap | +2.63 | +1.47 | +1.47 |
| pledge_contest_delegators_10m | +0.25 | +1.17 | +3.14 |
| pledge_contest_delegators_not_top10 | +0.27 | +1.01 | +1.55 |
| pledge_contest_delegators_all_20_not_top20 | +0.41 | +1.01 | +2.53 |
| pledge_contest_delegators_all | +0.44 | +1.00 | +1.51 |
| pledge_contest_delegators_not_top20 | +0.26 | +1.00 | +1.50 |
| pledge_contest_delegators_top200 | +0.41 | +0.99 | +1.53 |
| pledge_contest_delegators_all_20 | +0.40 | +0.97 | +2.55 |
| pledge_contest_delegators | +0.29 | +0.96 | +1.57 |
| pledge_contest_delegators_20 | +0.29 | +0.91 | +2.64 |
| pledge_contest_delegators_all_skip20 | +0.44 | +0.85 | +1.66 |
| delegators_not_top20_2x_by_power | +0.36 | +0.85 | +1.45 |
| pledge_contest_top400 | +0.25 | +0.83 | +3.25 |
| pledge_contest_all | +0.25 | +0.83 | +3.25 |
| pledge_contest_top200 | +0.24 | +0.82 | +3.29 |
| pledge_contest_roll_down | +0.22 | +0.80 | +3.32 |
| pledge_contest_delegators_all_20_2m5 | +0.30 | +0.78 | +1.22 |
| pledge_soft_cap_2x_delegators_by_power | +0.35 | +0.77 | +1.51 |
| pledge_contest_delegators_all_skip20_20 | +0.39 | +0.77 | +2.19 |
| pledge_contest_delegators_skip20 | +0.29 | +0.76 | +1.71 |
| pledge_contest_min10_delegators | +0.18 | +0.75 | +3.37 |
| pledge_contest_all_rate10 | +0.19 | +0.75 | +3.52 |
| pledge_contest_10m | +0.17 | +0.75 | +5.63 |
| pledge_contest | +0.18 | +0.75 | +3.37 |
| pledge_contest_rate50 | +0.17 | +0.75 | +3.38 |

### Variations of named designs

Named designs with a setting changed, `central` scenario; compare each with its named design in the scorecard. The response to a reward is assumed to grow with its logarithm, so a bigger budget buys less than proportionally more.

| scheme | varies | cost a year | cost ÷ treasury | Participation | Decentralisation | ADA a year per point of participation |
|---|---|---|---|---|---|---|
| capped_1m | `capped`: 1M ADA | 2.0M | 0.15% | +3.1 ± 0.1 | -0.5 ± 0.1 | 644,895 |
| capped_2m5 | `capped`: 2.5M ADA | 5.1M | 0.36% | +4.0 ± 0.1 | -0.5 ± 0.1 | 1,278,335 |
| capped_10m | `capped`: 10M ADA | 20.3M | 1.45% | +5.0 ± 0.1 | -0.5 ± 0.2 | 4,047,060 |
| pledge_backed_delegators_2x | `pledge_backed_delegators`: pledge soft cap 2× | 10.1M | 0.73% | +3.0 ± 0.1 | +2.7 ± 0.3 | 3,345,249 |
| pledge_backed_delegators_5x | `pledge_backed_delegators`: pledge soft cap 5× | 10.1M | 0.73% | +3.1 ± 0.1 | +3.1 ± 0.3 | 3,230,838 |
| pledge_backed_delegators_uncapped | `pledge_backed_delegators`: no cap | 10.1M | 0.73% | +3.2 ± 0.1 | +0.4 ± 0.2 | 3,168,446 |
| pledge_backed_delegators_half | `pledge_backed_delegators`: 50% to delegators | 10.1M | 0.73% | +3.7 ± 0.1 | +1.1 ± 0.2 | 2,757,003 |
| skip_top10_delegators | `skip_top20_delegators`: skip 10 | 10.1M | 0.73% | +3.3 ± 0.1 | +1.2 ± 0.3 | 3,051,650 |
| delegators_not_top10 | `delegators_not_top20`: delegators not via top 10 | 10.1M | 0.73% | +4.9 ± 0.1 | -1.6 ± 0.2 | 2,088,185 |
| delegators_not_top20_pledge | `delegators_not_top20`: pledge soft cap 1000× | 10.1M | 0.73% | +4.7 ± 0.1 | -0.0 ± 0.2 | 2,161,763 |
| skip_top20_delegators_min_pledge | `skip_top20_delegators`: ≥10k ADA pledge | 10.1M | 0.73% | +5.2 ± 0.2 | +6.1 ± 0.3 | 1,954,330 |
| top100_delegators_not_top20_min_pledge | `top100_delegators_not_top20`: ≥10k ADA pledge | 10.1M | 0.73% | +6.2 ± 0.2 | +2.3 ± 0.2 | 1,627,879 |
| pledge_soft_cap_skip20_min_pledge | `pledge_soft_cap_skip20`: ≥10k ADA pledge | 10.1M | 0.73% | +1.4 ± 0.1 | +2.3 ± 0.2 | 7,333,648 |
| proportional_delegators_by_power | `proportional`: 50% to delegators, delegator pots by counted power, delegator pots by counted power | 10.1M | 0.73% | +4.6 ± 0.1 | -2.4 ± 0.2 | 2,212,781 |
| proportional_delegators_sqrt | `proportional`: 50% to delegators, delegator pots by counted power, delegator pots by √power | 10.1M | 0.73% | +4.5 ± 0.1 | -1.9 ± 0.2 | 2,247,509 |
| proportional_delegators_equal | `proportional`: 50% to delegators, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +4.4 ± 0.1 | -0.6 ± 0.2 | 2,315,735 |
| sqrt_delegators_by_power | `sqrt`: 50% to delegators, delegator pots by counted power, delegator pots by counted power | 10.1M | 0.73% | +4.7 ± 0.1 | -1.4 ± 0.2 | 2,179,121 |
| sqrt_delegators_sqrt | `sqrt`: 50% to delegators, delegator pots by counted power, delegator pots by √power | 10.1M | 0.73% | +4.6 ± 0.1 | -1.1 ± 0.2 | 2,224,519 |
| sqrt_delegators_equal | `sqrt`: 50% to delegators, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +4.4 ± 0.1 | +0.4 ± 0.2 | 2,280,677 |
| equal_delegators_by_power | `equal`: 50% to delegators, delegator pots by counted power, delegator pots by counted power | 10.1M | 0.73% | +3.5 ± 0.1 | -0.4 ± 0.3 | 2,937,922 |
| equal_delegators_sqrt | `equal`: 50% to delegators, delegator pots by counted power, delegator pots by √power | 10.1M | 0.73% | +3.4 ± 0.1 | +0.3 ± 0.2 | 3,014,783 |
| equal_delegators_equal | `equal`: 50% to delegators, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +3.3 ± 0.1 | +2.4 ± 0.2 | 3,086,644 |
| pledge_soft_cap_2x_delegators_flat | `pledge_soft_cap`: pledge soft cap 2×, 50% to delegators, flat delegators | 10.1M | 0.73% | +4.0 ± 0.1 | -1.8 ± 0.2 | 2,527,317 |
| pledge_soft_cap_2x_delegators_by_power | `pledge_soft_cap`: pledge soft cap 2×, 50% to delegators, delegator pots by counted power | 10.1M | 0.73% | +3.9 ± 0.1 | -0.4 ± 0.2 | 2,577,812 |
| skip_top20_delegators_by_power | `skip_top20_delegators`: delegator pots by counted power | 10.1M | 0.73% | +3.7 ± 0.2 | +7.1 ± 0.3 | 2,714,999 |
| skip_top20_delegators_min_pledge_by_power | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power | 10.1M | 0.73% | +4.2 ± 0.2 | +7.1 ± 0.3 | 2,398,101 |
| haircut_top20_delegators_by_power | `haircut_top20_delegators`: delegator pots by counted power | 10.1M | 0.73% | +3.1 ± 0.1 | +2.0 ± 0.3 | 3,264,135 |
| delegators_not_top20_2x_flat | `delegators_not_top20`: pledge soft cap 2× | 10.1M | 0.73% | +4.6 ± 0.1 | -0.1 ± 0.2 | 2,221,197 |
| delegators_not_top20_2x_by_power | `delegators_not_top20`: pledge soft cap 2×, delegator pots by counted power | 10.1M | 0.73% | +4.4 ± 0.1 | +1.0 ± 0.3 | 2,284,972 |
| skip_top20_min_pledge_delegators_sqrt | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, delegator pots by √power | 10.1M | 0.73% | +4.0 ± 0.1 | +7.9 ± 0.3 | 2,540,454 |
| skip_top20_min_pledge_delegators_equal | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +3.9 ± 0.1 | +8.2 ± 0.3 | 2,627,563 |
| skip_top20_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1× | 10.1M | 0.73% | +4.3 ± 0.2 | +7.1 ± 0.3 | 2,368,235 |
| skip_top20_min_pledge_by_power_5x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 5× | 10.1M | 0.73% | +4.3 ± 0.2 | +7.0 ± 0.3 | 2,345,262 |
| skip_top20_min_pledge_by_power_10x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 10× | 10.1M | 0.73% | +4.4 ± 0.2 | +7.1 ± 0.3 | 2,309,454 |
| skip_top20_min_pledge_by_power_half | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, 50% to delegators | 10.1M | 0.73% | +3.2 ± 0.1 | +6.0 ± 0.3 | 3,146,057 |
| skip_top20_min_pledge_by_power_2m5 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, 2.5M ADA | 5.1M | 0.36% | +2.3 ± 0.1 | +4.1 ± 0.3 | 2,166,794 |
| skip_top20_min_pledge_by_power_10m | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, 10M ADA | 20.3M | 1.45% | +7.4 ± 0.2 | +11.1 ± 0.3 | 2,741,699 |
| pledge_contest_top25 | `pledge_contest`: pay 25 | 10.1M | 0.73% | +3.5 ± 0.1 | -3.1 ± 0.2 | 2,903,714 |
| pledge_contest_top50 | `pledge_contest`: pay 50 | 10.1M | 0.73% | +4.0 ± 0.1 | -2.0 ± 0.2 | 2,548,967 |
| pledge_contest_top50_2x | `pledge_contest`: pay 50, pledge soft cap 2× | 10.1M | 0.73% | +4.0 ± 0.1 | -2.1 ± 0.2 | 2,523,461 |
| pledge_contest_top50_10x | `pledge_contest`: pay 50, pledge soft cap 10× | 10.1M | 0.73% | +4.0 ± 0.1 | -2.1 ± 0.2 | 2,523,281 |
| top50_proportional | `top_m_proportional`: pay 50 | 10.1M | 0.73% | +4.2 ± 0.1 | -2.4 ± 0.2 | 2,386,544 |
| pledge_contest_2x | `pledge_contest`: pledge soft cap 2× | 10.1M | 0.73% | +4.1 ± 0.1 | -1.7 ± 0.2 | 2,500,880 |
| pledge_contest_5x | `pledge_contest`: pledge soft cap 5× | 10.1M | 0.73% | +4.1 ± 0.1 | -1.7 ± 0.2 | 2,470,755 |
| pledge_contest_10x | `pledge_contest`: pledge soft cap 10× | 10.1M | 0.73% | +4.1 ± 0.1 | -1.8 ± 0.2 | 2,448,381 |
| pledge_contest_100x | `pledge_contest`: pledge soft cap 100× | 10.1M | 0.73% | +4.1 ± 0.1 | -1.9 ± 0.2 | 2,475,211 |
| pledge_contest_top200 | `pledge_contest`: pay 200 | 10.1M | 0.73% | +3.9 ± 0.1 | -1.4 ± 0.2 | 2,608,964 |
| pledge_contest_top200_2x | `pledge_contest`: pay 200, pledge soft cap 2× | 10.1M | 0.73% | +4.0 ± 0.1 | -1.6 ± 0.2 | 2,538,722 |
| pledge_contest_top200_10x | `pledge_contest`: pay 200, pledge soft cap 10× | 10.1M | 0.73% | +4.2 ± 0.1 | -1.7 ± 0.2 | 2,438,287 |
| top200_proportional | `top_m_proportional`: pay 200 | 10.1M | 0.73% | +4.4 ± 0.1 | -2.1 ± 0.2 | 2,281,567 |
| pledge_contest_top400 | `pledge_contest`: pay 400 | 10.1M | 0.73% | +3.9 ± 0.1 | -1.4 ± 0.2 | 2,622,563 |
| pledge_contest_all | `pledge_contest`: pay all | 10.1M | 0.73% | +3.9 ± 0.1 | -1.4 ± 0.2 | 2,624,789 |
| pledge_contest_all_2x | `pledge_contest`: pay all, pledge soft cap 2× | 10.1M | 0.73% | +4.0 ± 0.1 | -1.6 ± 0.2 | 2,556,850 |
| pledge_contest_all_10x | `pledge_contest`: pay all, pledge soft cap 10× | 10.1M | 0.73% | +4.2 ± 0.1 | -1.7 ± 0.2 | 2,440,658 |
| top100_min_pledge | `top_m_proportional`: ≥10k ADA pledge | 10.1M | 0.73% | +1.7 ± 0.1 | -1.2 ± 0.3 | 6,032,468 |
| pledge_contest_skip10 | `pledge_contest`: skip 10 | 10.1M | 0.73% | +2.2 ± 0.1 | +1.1 ± 0.2 | 4,709,811 |
| pledge_contest_skip20 | `pledge_contest`: skip 20 | 10.1M | 0.73% | +1.5 ± 0.1 | +2.4 ± 0.2 | 6,745,654 |
| pledge_contest_gate70 | `pledge_contest`: gate 70% | 10.1M | 0.73% | +3.3 ± 0.1 | -1.7 ± 0.2 | 3,090,200 |
| pledge_contest_min10_delegators | `pledge_contest`: 10+ delegators | 10.1M | 0.73% | +3.9 ± 0.1 | -1.5 ± 0.2 | 2,572,910 |
| pledge_contest_share | `pledge_contest`: pay all, ≥0.5% of power | 10.1M | 0.73% | +3.8 ± 0.1 | -2.4 ± 0.2 | 2,644,630 |
| pledge_contest_cap1m | `pledge_contest`: cap 1M | 10.1M | 0.73% | +3.9 ± 0.1 | -0.4 ± 0.2 | 2,607,238 |
| pledge_contest_cap5m | `pledge_contest`: cap 5M | 10.1M | 0.73% | +3.9 ± 0.1 | -0.9 ± 0.2 | 2,572,708 |
| pledge_contest_sqrt | `pledge_contest`: α 0.5 | 10.1M | 0.73% | +4.4 ± 0.1 | -1.0 ± 0.2 | 2,325,261 |
| pledge_contest_roll_down | `pledge_contest`: roll-down | 10.1M | 0.73% | +3.9 ± 0.1 | -1.4 ± 0.2 | 2,595,030 |
| pledge_contest_1m | `pledge_contest`: 1M ADA | 2.0M | 0.15% | +2.3 ± 0.1 | -1.4 ± 0.2 | 863,168 |
| pledge_contest_2m5 | `pledge_contest`: 2.5M ADA | 5.1M | 0.36% | +3.3 ± 0.1 | -1.4 ± 0.2 | 1,514,601 |
| pledge_contest_10m | `pledge_contest`: 10M ADA | 20.3M | 1.45% | +4.4 ± 0.1 | -1.5 ± 0.2 | 4,565,445 |
| pledge_contest_2m5_fee_10k | `pledge_contest`: 2.5M ADA, 10k ADA proposer fee | 5.9M | 0.43% | +3.5 ± 0.1 | -1.5 ± 0.2 | 1,683,020 |
| pledge_contest_delegators_20 | `pledge_contest_delegators`: 20% to delegators | 10.1M | 0.73% | +4.0 ± 0.1 | -0.9 ± 0.2 | 2,514,505 |
| pledge_contest_delegators_80 | `pledge_contest_delegators`: 80% to delegators | 10.1M | 0.73% | +3.5 ± 0.1 | -0.1 ± 0.2 | 2,920,759 |
| pledge_contest_delegators_flat | `pledge_contest_delegators`: flat delegators | 10.1M | 0.73% | +4.1 ± 0.1 | -1.9 ± 0.2 | 2,496,298 |
| pledge_contest_delegators_not_top10 | `pledge_contest_delegators`: delegators not via top 10 | 10.1M | 0.73% | +4.3 ± 0.1 | +0.3 ± 0.3 | 2,358,366 |
| pledge_contest_delegators_not_top20 | `pledge_contest_delegators`: delegators not via top 20 | 10.1M | 0.73% | +4.7 ± 0.1 | +1.0 ± 0.2 | 2,170,107 |
| pledge_contest_delegators_skip20 | `pledge_contest_delegators`: skip 20 | 10.1M | 0.73% | +2.4 ± 0.1 | +5.4 ± 0.3 | 4,151,046 |
| pledge_contest_delegators_top200 | `pledge_contest_delegators`: pay 200 | 10.1M | 0.73% | +3.8 ± 0.1 | -0.1 ± 0.2 | 2,648,990 |
| pledge_contest_delegators_all | `pledge_contest_delegators`: pay all | 10.1M | 0.73% | +3.8 ± 0.1 | -0.1 ± 0.2 | 2,679,755 |
| pledge_contest_delegators_2x | `pledge_contest_delegators`: pledge soft cap 2× | 10.1M | 0.73% | +4.1 ± 0.1 | -0.5 ± 0.2 | 2,475,131 |
| pledge_contest_delegators_10x | `pledge_contest_delegators`: pledge soft cap 10× | 10.1M | 0.73% | +4.3 ± 0.1 | -1.2 ± 0.2 | 2,333,779 |
| pledge_contest_delegators_2m5 | `pledge_contest_delegators`: 2.5M ADA | 5.1M | 0.36% | +2.9 ± 0.1 | -1.0 ± 0.2 | 1,762,972 |
| pledge_contest_delegators_10m | `pledge_contest_delegators`: 10M ADA | 20.3M | 1.45% | +5.4 ± 0.1 | +0.1 ± 0.3 | 3,781,453 |
| pledge_contest_rate2 | `pledge_contest`: pot ≤ 2% of pledge a year | 0.2M | 0.01% | +0.3 ± 0.1 | +0.0 ± 0.1 | 601,853 |
| pledge_contest_rate5 | `pledge_contest`: pot ≤ 5% of pledge a year | 1.4M | 0.10% | +1.7 ± 0.1 | -1.5 ± 0.2 | 778,170 |
| pledge_contest_rate10 | `pledge_contest`: pot ≤ 10% of pledge a year | 4.0M | 0.29% | +3.0 ± 0.1 | -1.5 ± 0.2 | 1,327,325 |
| pledge_contest_rate20 | `pledge_contest`: pot ≤ 20% of pledge a year | 8.6M | 0.61% | +3.8 ± 0.1 | -1.6 ± 0.2 | 2,267,047 |
| pledge_contest_rate50 | `pledge_contest`: pot ≤ 50% of pledge a year | 10.1M | 0.73% | +4.0 ± 0.1 | -1.5 ± 0.2 | 2,554,436 |
| pledge_contest_all_rate5 | `pledge_contest`: pay all, pot ≤ 5% of pledge a year | 1.7M | 0.12% | +1.8 ± 0.1 | -1.4 ± 0.2 | 967,414 |
| pledge_contest_all_rate10 | `pledge_contest`: pay all, pot ≤ 10% of pledge a year | 5.0M | 0.36% | +3.1 ± 0.1 | -1.4 ± 0.2 | 1,608,268 |
| pledge_contest_10m_rate10 | `pledge_contest`: 10M ADA, pot ≤ 10% of pledge a year | 4.0M | 0.29% | +3.0 ± 0.1 | -1.5 ± 0.2 | 1,327,325 |
| pledge_contest_delegators_rate5 | `pledge_contest_delegators`: pot ≤ 5% of pledge a year | 0.5M | 0.03% | +0.4 ± 0.1 | -0.0 ± 0.2 | 1,170,171 |
| pledge_contest_delegators_rate10 | `pledge_contest_delegators`: pot ≤ 10% of pledge a year | 2.8M | 0.20% | +1.9 ± 0.1 | -1.3 ± 0.2 | 1,469,759 |
| skip_top20_min_pledge_by_power_1x_rate5 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, pot ≤ 5% of pledge a year | 0.4M | 0.03% | +0.4 ± 0.1 | +0.2 ± 0.2 | 1,029,461 |
| skip_top20_min_pledge_by_power_1x_rate10 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, pot ≤ 10% of pledge a year | 0.8M | 0.06% | +0.7 ± 0.1 | +0.6 ± 0.2 | 1,134,322 |
| pledge_contest_delegators_all_20 | `pledge_contest_delegators`: pay all, 20% to delegators | 10.1M | 0.73% | +3.9 ± 0.1 | -0.8 ± 0.2 | 2,608,715 |
| pledge_contest_delegators_all_20_2m5 | `pledge_contest_delegators`: pay all, 20% to delegators, 2.5M ADA | 5.1M | 0.36% | +3.1 ± 0.1 | -1.1 ± 0.2 | 1,656,899 |
| pledge_contest_delegators_all_20_not_top20 | `pledge_contest_delegators`: pay all, 20% to delegators, delegators not via top 20 | 10.1M | 0.73% | +4.1 ± 0.1 | -0.4 ± 0.2 | 2,456,440 |
| pledge_contest_delegators_all_skip20 | `pledge_contest_delegators`: pay all, skip 20 | 10.1M | 0.73% | +2.2 ± 0.1 | +5.3 ± 0.3 | 4,550,881 |
| pledge_contest_delegators_all_skip20_20 | `pledge_contest_delegators`: pay all, skip 20, 20% to delegators | 10.1M | 0.73% | +1.8 ± 0.1 | +3.7 ± 0.3 | 5,541,891 |
| pledge_contest_delegators_skip20_20 | `pledge_contest_delegators`: skip 20, 20% to delegators | 10.1M | 0.73% | +1.9 ± 0.1 | +3.8 ± 0.3 | 5,330,174 |
| pledge_contest_delegators_skip20_2m5 | `pledge_contest_delegators`: skip 20, 2.5M ADA | 5.1M | 0.36% | +1.5 ± 0.1 | +3.1 ± 0.2 | 3,399,731 |
| pledge_contest_delegators_skip20_rate5 | `pledge_contest_delegators`: skip 20, pot ≤ 5% of pledge a year | 0.5M | 0.04% | +0.2 ± 0.1 | +0.3 ± 0.1 | 2,890,284 |
| pledge_contest_delegators_skip20_rate10 | `pledge_contest_delegators`: skip 20, pot ≤ 10% of pledge a year | 1.6M | 0.12% | +0.5 ± 0.1 | +0.9 ± 0.2 | 2,962,149 |
| skip_top20_min_pledge_by_power_1x_ycap1_5 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegator yield ≤ 1.5× flat | 10.1M | 0.73% | +4.1 ± 0.2 | +5.2 ± 0.3 | 2,460,189 |
| skip_top20_min_pledge_by_power_1x_ycap2 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegator yield ≤ 2× flat | 10.1M | 0.73% | +4.2 ± 0.2 | +5.3 ± 0.3 | 2,388,388 |
| skip_top20_min_pledge_by_power_1x_ycap3 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegator yield ≤ 3× flat | 10.1M | 0.73% | +4.4 ± 0.2 | +6.3 ± 0.3 | 2,308,793 |
| skip_top20_min_pledge_by_power_1x_ycap5 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegator yield ≤ 5× flat | 10.1M | 0.73% | +4.4 ± 0.2 | +6.6 ± 0.3 | 2,303,151 |
| skip_top20_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1× | 10.1M | 0.73% | +5.2 ± 0.2 | +6.2 ± 0.3 | 1,964,525 |
| skip_top20_min_pledge_sqrt_1x_ycap2 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegator pots by √power, delegator yield ≤ 2× flat | 10.1M | 0.73% | +4.1 ± 0.1 | +5.9 ± 0.3 | 2,446,460 |
| skip_top20_delegators_min_pledge_by_power_ycap2 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, delegator yield ≤ 2× flat | 10.1M | 0.73% | +4.3 ± 0.1 | +5.3 ± 0.3 | 2,366,473 |
| pledge_contest_delegators_ycap2 | `pledge_contest_delegators`: delegator yield ≤ 2× flat | 10.1M | 0.73% | +4.0 ± 0.1 | -1.9 ± 0.2 | 2,530,628 |
| pledge_contest_delegators_skip20_ycap2 | `pledge_contest_delegators`: skip 20, delegator yield ≤ 2× flat | 10.1M | 0.73% | +2.4 ± 0.1 | +4.1 ± 0.3 | 4,297,278 |
| skip_top30_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 30 | 10.1M | 0.73% | +5.9 ± 0.2 | +9.2 ± 0.3 | 1,711,716 |
| skip_top50_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 50 | 10.1M | 0.73% | +6.7 ± 0.2 | +13.2 ± 0.4 | 1,506,450 |
| skip_top70_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 70 | 10.1M | 0.73% | +4.0 ± 0.2 | +3.6 ± 0.4 | 2,513,589 |
| skip_top100_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 100 | 10.1M | 0.73% | +3.2 ± 0.1 | -0.2 ± 0.3 | 3,172,484 |
| skip_top30_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 30 | 10.1M | 0.73% | +4.6 ± 0.2 | +10.7 ± 0.3 | 2,205,743 |
| skip_top50_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 50 | 10.1M | 0.73% | +5.0 ± 0.2 | +14.4 ± 0.4 | 2,012,590 |
| skip_top70_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 70 | 10.1M | 0.73% | +2.9 ± 0.1 | +5.4 ± 0.5 | 3,452,794 |
| skip_top100_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 100 | 10.1M | 0.73% | +2.3 ± 0.1 | +1.1 ± 0.3 | 4,360,900 |
| skip_share88_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 0, skip the largest 88% of power | 10.1M | 0.73% | +6.1 ± 0.2 | +11.3 ± 0.4 | 1,666,600 |
| skip_share93_min_pledge_flat_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 0, skip the largest 93% of power | 10.1M | 0.73% | +4.3 ± 0.2 | +5.2 ± 0.4 | 2,353,364 |
| skip_share93_min_pledge_by_power_1x | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, delegator pots by counted power, skip 0, skip the largest 93% of power | 10.1M | 0.73% | +2.8 ± 0.1 | +3.9 ± 0.4 | 3,670,822 |
| skip_top20_min_pledge_by_power_1x_not_top50 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, delegators not via top 50 | 10.1M | 0.73% | +5.6 ± 0.2 | +11.9 ± 0.4 | 1,803,666 |
| skip_top30_min_pledge_flat_1x_not_top50 | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 30, delegators not via top 50 | 10.1M | 0.73% | +7.1 ± 0.2 | +12.9 ± 0.4 | 1,437,199 |
| skip_top30_min_pledge_by_power_1x_not_top50 | `skip_top20_delegators`: ≥10k ADA pledge, delegator pots by counted power, pledge soft cap 1×, skip 30, delegators not via top 50 | 10.1M | 0.73% | +5.4 ± 0.2 | +13.5 ± 0.4 | 1,871,734 |
| skip_top50_min_pledge_flat_1x_not_top70 | `skip_top20_delegators`: ≥10k ADA pledge, pledge soft cap 1×, skip 50, delegators not via top 70 | 10.1M | 0.73% | +6.7 ± 0.2 | +13.2 ± 0.4 | 1,504,761 |
| proportional_delegators_by_power_20 | `proportional`: 20% to delegators, delegator pots by counted power | 10.1M | 0.73% | +4.6 ± 0.1 | -2.3 ± 0.2 | 2,222,857 |
| proportional_delegators_by_power_80 | `proportional`: 80% to delegators, delegator pots by counted power | 10.1M | 0.73% | +4.3 ± 0.1 | -2.5 ± 0.2 | 2,372,847 |
| proportional_delegators_equal_20 | `proportional`: 20% to delegators, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +4.5 ± 0.1 | -1.6 ± 0.2 | 2,265,322 |
| proportional_delegators_equal_80 | `proportional`: 80% to delegators, delegator pots by counted power, an equal delegator pot per DRep | 10.1M | 0.73% | +3.9 ± 0.1 | +0.7 ± 0.2 | 2,600,778 |
| equal_plus_power_fee_25k | `equal_plus_power`: no budget, 25k ADA proposer fee | 2.2M | 0.16% | +3.1 ± 0.1 | -1.3 ± 0.2 | 704,272 |

### Paid from a budget or by a proposer fee

Each named design with its budget, and the same rule with no budget, paid instead by a proposer fee kept from every governance action that closes; `central` scenario, change against unpaid. Simulated DReps react to the fee's average flow, so a fee differs from a budget by how much money it brings, how its cost varies with the number of actions, and the hard fork it needs. Median cost a year: 5M budget 10.1M, 100k proposer fee 8.7M, 50k proposer fee 4.3M, 10k proposer fee 0.9M.

Participation: change in Delegated ADA casting an explicit vote (points)

| scheme | 5M budget | 100k proposer fee | 50k proposer fee | 10k proposer fee |
|---|---|---|---|---|
| proportional | +4.4 | +4.3 | +3.9 | +2.6 |
| equal | +3.5 | +3.3 | +2.7 | +1.3 |
| sqrt | +4.6 | +4.4 | +3.9 | +2.4 |
| capped | +4.5 | +4.4 | +3.8 | +2.3 |
| middle_out | +2.6 | +2.5 | +2.1 | +1.2 |
| activity_gate | +4.5 | +4.4 | +3.9 | +2.7 |
| rationale_bonus | +4.5 | +4.4 | +3.8 | +2.4 |
| small_drep_floor | +4.5 | +4.4 | +3.9 | +2.5 |
| delegator_flat | +4.4 | +4.0 | +3.0 | +1.4 |
| delegator_passthrough_sqrt | +4.1 | +3.8 | +2.8 | +1.1 |
| pledge_soft_cap | +4.0 | +3.9 | +3.4 | +2.2 |
| pledge_hard_cap | -17.1 | -17.1 | -17.3 | -17.7 |
| top_m_equal | +4.3 | +4.2 | +3.6 | +2.1 |
| top_m_proportional | +4.4 | +4.3 | +3.8 | +2.6 |
| threshold_k | +3.5 | +3.4 | +3.1 | +2.1 |
| threshold_k_proportional | +3.5 | +3.5 | +3.2 | +2.4 |
| equal_plus_power | +4.3 | +4.2 | +3.7 | +2.2 |
| exclude_k_pay_n | +0.2 | +0.2 | +0.2 | +0.2 |
| top_haircut | +4.6 | +4.5 | +4.0 | +2.7 |
| top_100_gated | +4.3 | +4.1 | +3.5 | +1.9 |
| delegators_first | +4.2 | +3.8 | +2.7 | +1.1 |
| delegator_count_sqrt | +4.2 | +4.1 | +3.5 | +2.1 |
| pledge_soft_cap_skip20 | +1.4 | +1.3 | +1.0 | +0.4 |
| pledge_soft_cap_skip10 | +2.2 | +2.1 | +1.6 | +0.7 |
| pledge_soft_cap_capped | +3.7 | +3.6 | +2.9 | +0.9 |
| pledge_backed_delegators | +2.9 | +2.5 | +1.4 | +0.3 |
| skip_top20_delegators | +3.9 | +3.3 | +1.7 | +0.4 |
| haircut_top20_delegators | +3.0 | +2.6 | +1.8 | +0.3 |
| small_drep_delegators | +3.4 | +3.0 | +1.9 | +0.4 |
| delegators_not_top20 | +5.1 | +4.8 | +3.8 | +2.1 |
| top100_delegators_not_top20 | +5.2 | +4.9 | +3.8 | +2.1 |
| pledge_contest | +4.0 | +3.8 | +3.2 | +1.7 |
| pledge_contest_delegators | +4.0 | +3.7 | +2.6 | +1.2 |

Decentralisation: change in DReps needed for 2/3 of voting power (DReps)

| scheme | 5M budget | 100k proposer fee | 50k proposer fee | 10k proposer fee |
|---|---|---|---|---|
| proportional | -2.1 | -2.1 | -2.1 | -1.7 |
| equal | +0.2 | +0.0 | -0.0 | -0.0 |
| sqrt | -1.2 | -1.2 | -1.2 | -0.9 |
| capped | -0.5 | -0.4 | -0.5 | -0.4 |
| middle_out | +1.8 | +1.7 | +1.4 | +0.6 |
| activity_gate | -2.2 | -2.2 | -2.1 | -1.8 |
| rationale_bonus | -1.3 | -1.3 | -1.2 | -1.1 |
| small_drep_floor | -1.3 | -1.2 | -1.2 | -0.9 |
| delegator_flat | -2.5 | -2.3 | -1.8 | -0.9 |
| delegator_passthrough_sqrt | -0.9 | -1.0 | -0.8 | -0.5 |
| pledge_soft_cap | -1.8 | -1.9 | -1.9 | -1.5 |
| pledge_hard_cap | -1.8 | -1.9 | -1.8 | -1.4 |
| top_m_equal | -0.3 | -0.3 | -0.4 | -0.3 |
| top_m_proportional | -2.1 | -2.1 | -2.2 | -1.7 |
| threshold_k | -2.8 | -2.6 | -2.5 | -1.6 |
| threshold_k_proportional | -3.3 | -3.3 | -3.0 | -2.2 |
| equal_plus_power | -1.5 | -1.4 | -1.5 | -1.1 |
| exclude_k_pay_n | +0.2 | +0.2 | +0.2 | +0.2 |
| top_haircut | -1.3 | -1.3 | -1.2 | -0.9 |
| top_100_gated | -0.4 | -0.4 | -0.4 | -0.3 |
| delegators_first | -2.4 | -2.4 | -1.8 | -0.6 |
| delegator_count_sqrt | -1.1 | -1.1 | -1.1 | -0.8 |
| pledge_soft_cap_skip20 | +2.3 | +2.0 | +1.7 | +0.7 |
| pledge_soft_cap_skip10 | +1.2 | +1.1 | +0.7 | +0.2 |
| pledge_soft_cap_capped | -0.7 | -0.7 | -0.7 | +0.0 |
| pledge_backed_delegators | +2.2 | +1.9 | +1.4 | +0.2 |
| skip_top20_delegators | +5.4 | +4.7 | +2.5 | +0.5 |
| haircut_top20_delegators | -1.0 | -0.8 | -0.7 | +0.1 |
| small_drep_delegators | +0.7 | +0.4 | -0.2 | +0.2 |
| delegators_not_top20 | -0.6 | -0.9 | -1.3 | -1.4 |
| top100_delegators_not_top20 | -0.8 | -1.0 | -1.4 | -1.4 |
| pledge_contest | -1.6 | -1.6 | -1.5 | -1.2 |
| pledge_contest_delegators | -0.3 | -0.5 | -0.9 | -0.9 |

Skin in the game: change in Voting power backed by the DRep's pledge (points)

| scheme | 5M budget | 100k proposer fee | 50k proposer fee | 10k proposer fee |
|---|---|---|---|---|
| proportional | -0.01 | -0.01 | -0.00 | -0.00 |
| equal | +0.01 | +0.01 | +0.01 | +0.00 |
| sqrt | -0.00 | -0.00 | -0.00 | -0.00 |
| capped | -0.00 | -0.00 | -0.00 | -0.00 |
| middle_out | -0.00 | -0.00 | -0.00 | +0.00 |
| activity_gate | -0.01 | -0.00 | -0.00 | -0.01 |
| rationale_bonus | -0.00 | -0.00 | -0.00 | -0.00 |
| small_drep_floor | -0.01 | -0.00 | -0.00 | -0.00 |
| delegator_flat | -0.05 | -0.04 | -0.02 | -0.00 |
| delegator_passthrough_sqrt | -0.02 | -0.01 | -0.01 | -0.00 |
| pledge_soft_cap | +0.01 | +0.01 | +0.01 | +0.02 |
| pledge_hard_cap | +1.47 | +1.46 | +1.46 | +1.48 |
| top_m_equal | -0.00 | -0.00 | -0.00 | -0.00 |
| top_m_proportional | -0.01 | -0.01 | -0.00 | -0.00 |
| threshold_k | -0.01 | -0.01 | -0.00 | -0.00 |
| threshold_k_proportional | -0.01 | -0.01 | -0.01 | -0.00 |
| equal_plus_power | +0.00 | +0.00 | +0.00 | -0.00 |
| exclude_k_pay_n | +0.00 | +0.00 | +0.00 | +0.00 |
| top_haircut | -0.00 | -0.00 | -0.00 | -0.00 |
| top_100_gated | -0.00 | -0.00 | -0.00 | -0.00 |
| delegators_first | -0.06 | -0.05 | -0.03 | -0.00 |
| delegator_count_sqrt | -0.00 | -0.00 | -0.00 | -0.00 |
| pledge_soft_cap_skip20 | +0.56 | +0.55 | +0.50 | +0.09 |
| pledge_soft_cap_skip10 | +0.50 | +0.49 | +0.45 | +0.13 |
| pledge_soft_cap_capped | +0.60 | +0.58 | +0.53 | +0.08 |
| pledge_backed_delegators | +0.39 | +0.30 | +0.12 | +0.03 |
| skip_top20_delegators | +0.18 | +0.18 | +0.11 | -0.00 |
| haircut_top20_delegators | +0.36 | +0.33 | +0.24 | +0.00 |
| small_drep_delegators | +0.30 | +0.28 | +0.22 | +0.02 |
| delegators_not_top20 | -0.06 | -0.05 | -0.03 | -0.01 |
| top100_delegators_not_top20 | -0.06 | -0.05 | -0.03 | -0.01 |
| pledge_contest | +0.75 | +0.74 | +0.71 | +0.29 |
| pledge_contest_delegators | +0.96 | +0.89 | +0.51 | +0.25 |

## Search over the scheme family

363 designs simulated over 10 generations, with the budget as one of the searched parameters. The finalists were re-run on 100 seeds the search never saw; all numbers here are from those seeds, averaged over `low`, `central`, `high`. Marks: ▲ better than unpaid in every scenario, ▼ worse in at least one.

- 35 of 173 finalists are unbeaten: no other design is at least as good on all 5 axes.
- Guardrail: no axis other than cost and Sybil resistance may be worse than unpaid in any scenario; those two are exact trade-offs, weighed on the front like the others. **87 of 173 finalists stay inside it.**
- Hypervolume of the front (progress measure, in the units of `axes.scale`): **0.11577** (95% 0.11432–0.11762); unpaid alone 0.00455. The search adds **0.01116** over the named schemes (95% 0.01050–0.01174).

### Shortlist: inside every guardrail and unbeaten

| scheme | rule | Participation | Decentralisation | Skin in the game | Reward sustainability | Sybil resistance |
|---|---|---|---|---|---|---|
| pledge_backed_delegators_half | linear, cap 5M, 50% to delegators (passthrough), pledge soft cap 1x; 5M ADA | +3.7 ± 0.1 ▲ | +2.1 ± 0.2 ▲ | +1.08 ± 0.01 | 10.1M | 0% |
| skip_top20_min_pledge_by_power_1x | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | +5.2 ± 0.2 ▲ | +7.4 ± 0.3 ▲ | +0.71 ± 0.01 | 10.1M | 0% |
| skip_top20_min_pledge_by_power_2m5 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 2.5M ADA | +3.0 ± 0.1 ▲ | +4.9 ± 0.2 ▲ | +0.29 ± 0.01 | 5.1M | 0% |
| skip_top20_min_pledge_by_power_10m | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 10M ADA | +8.6 ± 0.2 ▲ | +11.2 ± 0.3 ▲ | +0.81 ± 0.01 | 20.3M | 0% |
| skip_top20_min_pledge_flat_1x | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | +6.4 ± 0.2 ▲ | +6.5 ± 0.3 ▲ | +0.58 ± 0.01 | 10.1M | 0% |
| skip_top30_min_pledge_flat_1x | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | +7.0 ± 0.2 ▲ | +9.7 ± 0.2 ▲ | +0.56 ± 0.01 | 10.1M | 1% |
| skip_top50_min_pledge_by_power_1x | linear, skip top 50, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | +5.7 ± 0.2 ▲ | +14.6 ± 0.3 ▲ | +0.47 ± 0.01 | 10.1M | 2% |
| skip_top20_min_pledge_by_power_1x_not_top50 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | +6.8 ± 0.2 ▲ | +12.3 ± 0.3 ▲ | +0.54 ± 0.01 | 10.1M | 2% |
| skip_top30_min_pledge_flat_1x_not_top50 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 50, pledge soft cap 1x; 5M ADA | +8.4 ± 0.2 ▲ | +13.3 ± 0.3 ▲ | +0.47 ± 0.01 | 10.1M | 2% |
| skip_top30_min_pledge_by_power_1x_not_top50 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | +6.5 ± 0.2 ▲ | +13.7 ± 0.3 ▲ | +0.58 ± 0.01 | 10.1M | 2% |
| g5_7 | linear, skip top 20, gate 50%, 50% to delegators (by counted power), pledge soft cap 1x; 5M ADA | +3.0 ± 0.1 ▲ | +6.1 ± 0.2 ▲ | +1.35 ± 0.02 | 10.1M | 0% |
| g7_20 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | +10.5 ± 0.2 ▲ | +19.5 ± 0.3 ▲ | +0.74 ± 0.02 | 20.3M | 2% |
| g9_6 | linear, skip top 30, pay 100, min pledge 10k, 50% to delegators (by counted power), pledge soft cap 1x; 5M ADA | +3.5 ± 0.1 ▲ | +8.5 ± 0.3 ▲ | +1.14 ± 0.01 | 10.1M | 3% |
| g5_1 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 30, pledge soft cap 2x; 2.5M ADA | +3.5 ± 0.1 ▲ | +5.9 ± 0.2 ▲ | +0.26 ± 0.01 | 5.1M | 1% |
| g8_13 | power^0.5, cap 50M, skip top 50, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 70, pledge soft cap 1x; 5M ADA | +8.1 ± 0.2 ▲ | +15.4 ± 0.3 ▲ | +0.11 ± 0.01 | 10.1M | 10% |
| g5_6 | linear, skip top 10, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 2x; 10M ADA | +7.9 ± 0.2 ▲ | +4.9 ± 0.3 ▲ | +1.10 ± 0.01 | 20.3M | 0% |
| capped_1m | linear, cap 20M; 1M ADA | +3.3 ± 0.1 ▲ | -0.4 ± 0.2 | -0.00 ± 0.00 | 2.0M | 30% |
| capped_2m5 | linear, cap 20M; 2.5M ADA | +4.0 ± 0.1 ▲ | -0.4 ± 0.2 | -0.00 ± 0.00 | 5.1M | 30% |
| delegators_not_top20_2x_by_power | linear, 50% to delegators (by counted power), not via top 20, pledge soft cap 2x; 5M ADA | +4.4 ± 0.1 ▲ | +0.7 ± 0.2 | +1.52 ± 0.01 | 10.1M | 2% |
| g10_16 | linear, 50% to delegators (by counted power), not via top 70, pledge soft cap 2x; 5M ADA | +6.5 ± 0.2 ▲ | +1.9 ± 0.3 | +1.32 ± 0.01 | 10.1M | 1% |
| pledge_contest_skip10 | linear, skip top 10, pay 100, pledge soft cap 1x; 5M ADA | +2.2 ± 0.1 | +1.1 ± 0.2 | +1.51 ± 0.02 | 10.1M | 5% |
| skip_top20_min_pledge_by_power_1x_rate10 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +1.4 ± 0.1 | +2.1 ± 0.2 | +0.25 ± 0.01 | 1.8M | 0% |
| pledge_contest_delegators_skip20_rate10 | linear, skip top 20, pay 100, 50% to delegators (by counted power), pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +1.7 ± 0.1 | +3.4 ± 0.2 | +1.02 ± 0.01 | 4.3M | 0% |
| g4_6 | linear, skip top 10, pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +1.9 ± 0.1 | +0.9 ± 0.2 | +1.52 ± 0.02 | 5.1M | 0% |
| g2_0 | linear, skip top 80% of power, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | +0.5 ± 0.0 | +1.8 ± 0.1 | +0.52 ± 0.01 | 1.4M | 0% |

By response scenario:

| scheme | Participation (low) | Participation (central) | Participation (high) | Decentralisation (low) | Decentralisation (central) | Decentralisation (high) |
|---|---|---|---|---|---|---|
| pledge_backed_delegators_half | +1.0 | +3.7 | +6.3 | +1.4 | +1.2 | +3.7 |
| skip_top20_min_pledge_by_power_1x | +3.2 | +4.2 | +8.2 | +4.5 | +7.4 | +10.3 |
| skip_top20_min_pledge_by_power_2m5 | +1.9 | +2.4 | +4.6 | +2.2 | +4.3 | +8.3 |
| skip_top20_min_pledge_by_power_10m | +5.4 | +7.4 | +12.8 | +8.0 | +11.4 | +14.1 |
| skip_top20_min_pledge_flat_1x | +4.0 | +5.0 | +10.1 | +4.0 | +6.3 | +9.3 |
| skip_top30_min_pledge_flat_1x | +3.9 | +5.9 | +11.3 | +4.0 | +9.5 | +15.5 |
| skip_top50_min_pledge_by_power_1x | +2.3 | +5.0 | +9.8 | +3.1 | +14.0 | +26.9 |
| skip_top20_min_pledge_by_power_1x_not_top50 | +3.3 | +5.7 | +11.5 | +4.5 | +12.0 | +20.3 |
| skip_top30_min_pledge_flat_1x_not_top50 | +3.9 | +7.0 | +14.3 | +4.0 | +13.2 | +22.8 |
| skip_top30_min_pledge_by_power_1x_not_top50 | +3.2 | +5.5 | +10.8 | +4.9 | +13.4 | +22.9 |
| g5_7 | +1.1 | +2.6 | +5.3 | +2.6 | +5.9 | +9.9 |
| g7_20 | +5.2 | +9.1 | +17.1 | +8.8 | +21.1 | +28.7 |
| g9_6 | +1.8 | +2.8 | +5.8 | +2.6 | +7.6 | +15.4 |
| g5_1 | +2.1 | +2.8 | +5.4 | +2.5 | +5.3 | +9.9 |
| g8_13 | +2.5 | +7.2 | +14.6 | +1.4 | +14.6 | +30.3 |
| g5_6 | +4.8 | +6.8 | +12.0 | +4.3 | +5.2 | +5.1 |
| capped_1m | +1.8 | +3.1 | +4.8 | -0.3 | -0.3 | -0.5 |
| capped_2m5 | +2.4 | +3.9 | +5.7 | -0.2 | -0.4 | -0.5 |
| delegators_not_top20_2x_by_power | +1.4 | +4.5 | +7.2 | +1.6 | +0.9 | -0.3 |
| g10_16 | +2.4 | +6.4 | +10.6 | +2.5 | +2.3 | +0.8 |
| pledge_contest_skip10 | +0.4 | +2.1 | +4.0 | +0.5 | +1.0 | +1.8 |
| skip_top20_min_pledge_by_power_1x_rate10 | +0.4 | +0.8 | +3.1 | +0.1 | +0.5 | +5.6 |
| pledge_contest_delegators_skip20_rate10 | +0.1 | +0.5 | +4.5 | +0.3 | +1.2 | +8.8 |
| g4_6 | +0.2 | +1.4 | +4.0 | +0.2 | +0.7 | +1.8 |
| g2_0 | +0.1 | +0.2 | +1.2 | +0.1 | +0.6 | +4.7 |

### Accepting a cost in decentralisation

15 unbeaten among the finalists that give up exactly this; the 10 that are hardest to game by splitting are shown.

| scheme | rule | Participation | Decentralisation | Skin in the game | Reward sustainability | Sybil resistance |
|---|---|---|---|---|---|---|
| g7_22 | linear, pay 100, min pledge 10k, 50% to delegators (by counted power), pledge soft cap 1x; 10M ADA | +5.6 ± 0.1 ▲ | +0.2 ± 0.2 ▼ | +2.40 ± 0.02 ▲ | 20.3M | 0% |
| proportional | linear; 5M ADA | +4.4 ± 0.1 ▲ | -2.2 ± 0.2 ▼ | -0.01 ± 0.00 | 10.1M | 0% |
| pledge_contest_delegators_all | linear, 50% to delegators (by counted power), pledge soft cap 1x; 5M ADA | +3.6 ± 0.1 ▲ | -0.5 ± 0.2 ▼ | +1.65 ± 0.01 ▲ | 10.1M | 0% |
| pledge_contest_10m_rate10 | linear, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 10M ADA | +3.4 ± 0.1 | -1.6 ± 0.2 ▼ | +2.30 ± 0.02 | 8.5M | 0% |
| pledge_contest_rate10 | linear, pay 100, pledge soft cap 1x, pot at most 10% of pledge a year; 5M ADA | +3.2 ± 0.1 | -1.6 ± 0.2 ▼ | +2.23 ± 0.02 | 5.1M | 0% |
| pledge_contest_all_rate5 | linear, pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | +2.7 ± 0.1 | -1.6 ± 0.2 ▼ | +2.12 ± 0.02 | 4.2M | 0% |
| pledge_contest_rate5 | linear, pay 100, pledge soft cap 1x, pot at most 5% of pledge a year; 5M ADA | +2.6 ± 0.1 | -1.6 ± 0.2 ▼ | +2.09 ± 0.02 | 4.0M | 0% |
| g2_20 | linear, pay 100, min 10 delegators, pledge soft cap 1x, pot at most 2% of pledge a year; 5M ADA | +1.3 ± 0.1 | -1.2 ± 0.1 ▼ | +1.33 ± 0.02 | 1.5M | 0% |
| pledge_contest_delegators_10x | linear, pay 100, 50% to delegators (by counted power), pledge soft cap 10x; 5M ADA | +4.1 ± 0.1 ▲ | -1.2 ± 0.2 ▼ | +1.26 ± 0.01 | 10.1M | 1% |
| pledge_contest_delegators_all_20_not_top20 | linear, 20% to delegators (by counted power), not via top 20, pledge soft cap 1x; 5M ADA | +3.9 ± 0.1 ▲ | -0.7 ± 0.2 ▼ | +2.28 ± 0.02 | 10.1M | 1% |

By response scenario:

| scheme | Participation (low) | Participation (central) | Participation (high) | Decentralisation (low) | Decentralisation (central) | Decentralisation (high) |
|---|---|---|---|---|---|---|
| g7_22 | +2.2 | +5.5 | +9.2 | +2.6 | +0.5 | -2.6 |
| proportional | +2.8 | +4.4 | +5.9 | -1.1 | -2.1 | -3.3 |
| pledge_contest_delegators_all | +1.1 | +3.8 | +6.0 | +1.4 | -0.2 | -2.8 |
| pledge_contest_10m_rate10 | +0.4 | +3.1 | +6.7 | -0.1 | -1.6 | -3.1 |
| pledge_contest_rate10 | +0.4 | +3.1 | +6.1 | -0.1 | -1.6 | -3.2 |
| pledge_contest_all_rate5 | +0.3 | +1.8 | +5.8 | -0.0 | -1.4 | -3.3 |
| pledge_contest_rate5 | +0.3 | +1.8 | +5.8 | -0.0 | -1.4 | -3.3 |
| g2_20 | +0.2 | +0.3 | +3.4 | -0.0 | +0.1 | -3.7 |
| pledge_contest_delegators_10x | +1.3 | +4.3 | +6.8 | +0.7 | -1.2 | -3.1 |
| pledge_contest_delegators_all_20_not_top20 | +1.1 | +4.1 | +6.5 | +0.7 | -0.6 | -2.2 |

### Accepting a cost in skin in the game

1 unbeaten among the finalists that give up exactly this.

| scheme | rule | Participation | Decentralisation | Skin in the game | Reward sustainability | Sybil resistance |
|---|---|---|---|---|---|---|
| top100_delegators_not_top20_min_pledge | linear, pay 100, min pledge 10k, 50% to delegators (flat), not via top 20; 5M ADA | +7.3 ± 0.2 ▲ | +1.5 ± 0.2 ▲ | -0.17 ± 0.01 ▼ | 10.1M | 16% |

By response scenario:

| scheme | Participation (low) | Participation (central) | Participation (high) | Decentralisation (low) | Decentralisation (central) | Decentralisation (high) |
|---|---|---|---|---|---|---|
| top100_delegators_not_top20_min_pledge | +3.0 | +6.1 | +12.7 | +1.1 | +2.2 | +1.3 |

### Accepting a cost in participation, decentralisation (needs another hard fork)

1 unbeaten among the finalists that give up exactly this.

| scheme | rule | Participation | Decentralisation | Skin in the game | Reward sustainability | Sybil resistance |
|---|---|---|---|---|---|---|
| pledge_hard_cap | linear, pledge hard cap 1000x; 5M ADA | -16.7 ± 0.2 ▼ | -5.4 ± 0.3 ▼ | +1.78 ± 0.03 ▲ | 10.1M | 0% |

By response scenario:

| scheme | Participation (low) | Participation (central) | Participation (high) | Decentralisation (low) | Decentralisation (central) | Decentralisation (high) |
|---|---|---|---|---|---|---|
| pledge_hard_cap | -20.3 | -17.0 | -12.8 | -12.8 | -1.8 | -1.5 |

### Where the named schemes end up

| scheme | gives up | unbeaten among designs giving up the same |
|---|---|---|
| pledge_backed_delegators_half | nothing | yes |
| skip_top20_min_pledge_by_power_1x | nothing | yes |
| skip_top20_min_pledge_by_power_2m5 | nothing | yes |
| skip_top20_min_pledge_by_power_10m | nothing | yes |
| skip_top20_min_pledge_flat_1x | nothing | yes |
| skip_top30_min_pledge_flat_1x | nothing | yes |
| skip_top50_min_pledge_by_power_1x | nothing | yes |
| skip_top20_min_pledge_by_power_1x_not_top50 | nothing | yes |
| skip_top30_min_pledge_flat_1x_not_top50 | nothing | yes |
| skip_top30_min_pledge_by_power_1x_not_top50 | nothing | yes |
| capped_1m | nothing | yes |
| capped_2m5 | nothing | yes |
| delegators_not_top20_2x_by_power | nothing | yes |
| pledge_contest_skip10 | nothing | yes |
| skip_top20_min_pledge_by_power_1x_rate10 | nothing | yes |
| pledge_contest_delegators_skip20_rate10 | nothing | yes |
| pledge_contest_delegators_all | decentralisation | yes |
| pledge_contest_delegators_all_20_not_top20 | decentralisation | yes |
| pledge_contest_1m | decentralisation | yes |
| pledge_contest_delegators_2m5 | decentralisation | yes |
| pledge_contest_rate5 | decentralisation | yes |
| pledge_contest_rate10 | decentralisation | yes |
| pledge_contest_all_rate5 | decentralisation | yes |
| pledge_contest_10m_rate10 | decentralisation | yes |
| pledge_backed_delegators | nothing | no |
| skip_top20_delegators | nothing | no |
| pledge_backed_delegators_2x | nothing | no |
| pledge_backed_delegators_5x | nothing | no |
| skip_top20_delegators_min_pledge | nothing | no |
| top100_delegators_not_top20_min_pledge | skin in the game | yes |
| equal_delegators_equal | nothing | no |
| skip_top20_delegators_by_power | nothing | no |
| skip_top20_delegators_min_pledge_by_power | nothing | no |
| haircut_top20_delegators_by_power | nothing | no |
| skip_top20_min_pledge_delegators_sqrt | nothing | no |
| skip_top20_min_pledge_delegators_equal | nothing | no |
| skip_top20_min_pledge_by_power_5x | nothing | no |
| skip_top20_min_pledge_by_power_10x | nothing | no |
| skip_top20_min_pledge_by_power_half | nothing | no |
| pledge_contest_delegators_top200 | decentralisation | no |
| pledge_contest_delegators_10m | decentralisation | no |
| skip_top20_min_pledge_by_power_1x_ycap1_5 | nothing | no |
| skip_top20_min_pledge_by_power_1x_ycap2 | nothing | no |
| skip_top20_min_pledge_by_power_1x_ycap3 | nothing | no |
| skip_top20_min_pledge_by_power_1x_ycap5 | nothing | no |
| skip_top20_min_pledge_sqrt_1x_ycap2 | nothing | no |
| skip_top20_delegators_min_pledge_by_power_ycap2 | nothing | no |
| skip_top50_min_pledge_flat_1x | nothing | no |
| skip_top30_min_pledge_by_power_1x | nothing | no |
| skip_top70_min_pledge_by_power_1x | nothing | no |
| skip_share88_min_pledge_flat_1x | nothing | no |
| skip_share93_min_pledge_by_power_1x | nothing | no |
| skip_top50_min_pledge_flat_1x_not_top70 | nothing | no |
| proportional | decentralisation | yes |
| equal | nothing | no |
| sqrt | decentralisation | no |
| capped | nothing | no |
| middle_out | nothing | no |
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
| haircut_top20_delegators | decentralisation | no |
| small_drep_delegators | nothing | no |
| delegators_not_top20 | decentralisation | yes |
| top100_delegators_not_top20 | decentralisation | no |
| capped_10m | nothing | no |
| pledge_backed_delegators_uncapped | decentralisation | no |
| skip_top10_delegators | nothing | no |
| delegators_not_top10 | decentralisation | yes |
| delegators_not_top20_pledge | nothing | no |
| proportional_delegators_by_power | decentralisation | no |
| proportional_delegators_sqrt | decentralisation | no |
| proportional_delegators_equal | decentralisation | no |
| sqrt_delegators_by_power | decentralisation | no |
| sqrt_delegators_sqrt | decentralisation | no |
| sqrt_delegators_equal | nothing | no |
| equal_delegators_by_power | nothing | no |
| equal_delegators_sqrt | nothing | no |
| pledge_soft_cap_2x_delegators_flat | decentralisation | no |
| pledge_soft_cap_2x_delegators_by_power | decentralisation | no |
| delegators_not_top20_2x_flat | nothing | no |
| pledge_contest_delegators | decentralisation | no |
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
| pledge_contest_sqrt | nothing | no |
| pledge_contest_10m | decentralisation | no |
| pledge_contest_delegators_20 | decentralisation | no |
| pledge_contest_delegators_80 | decentralisation | no |
| pledge_contest_delegators_flat | decentralisation | no |
| pledge_contest_delegators_not_top10 | decentralisation | yes |
| pledge_contest_delegators_not_top20 | nothing | no |
| pledge_contest_delegators_skip20 | nothing | no |
| pledge_contest_delegators_2x | decentralisation | no |
| pledge_contest_delegators_10x | decentralisation | yes |
| pledge_contest_delegators_all_skip20 | nothing | no |
| pledge_contest_delegators_all_skip20_20 | nothing | no |
| pledge_contest_delegators_skip20_20 | nothing | no |
| pledge_contest_delegators_skip20_2m5 | nothing | no |
| pledge_contest_delegators_ycap2 | decentralisation | no |
| pledge_contest_delegators_skip20_ycap2 | nothing | no |
| skip_top70_min_pledge_flat_1x | nothing | no |
| skip_top100_min_pledge_flat_1x | nothing | no |
| skip_top100_min_pledge_by_power_1x | nothing | no |
| skip_share93_min_pledge_flat_1x | nothing | no |
| proportional_delegators_by_power_20 | decentralisation | no |
| proportional_delegators_by_power_80 | decentralisation | no |
| proportional_delegators_equal_20 | decentralisation | no |
| proportional_delegators_equal_80 | nothing | no |
| exclude_k_pay_n | nothing | no |
| pledge_soft_cap_skip20 | nothing | no |
| pledge_soft_cap_skip10 | nothing | no |
| pledge_soft_cap_capped | nothing | no |
| pledge_soft_cap_skip20_min_pledge | nothing | no |
| pledge_contest | decentralisation | no |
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
| pledge_contest_rate2 | decentralisation | no |
| pledge_contest_rate20 | decentralisation | no |
| pledge_contest_rate50 | decentralisation | no |
| pledge_contest_all_rate10 | decentralisation | no |
| pledge_contest_delegators_rate5 | decentralisation | no |
| pledge_contest_delegators_rate10 | decentralisation | no |
| skip_top20_min_pledge_by_power_1x_rate5 | nothing | yes |
| pledge_contest_delegators_all_20 | decentralisation | no |
| pledge_contest_delegators_all_20_2m5 | decentralisation | no |
| pledge_contest_delegators_skip20_rate5 | nothing | no |

The guardrails are judgement calls in `config.yaml`. Moving one and running `rss-gov report` regroups these tables without simulating anything.

![front](figures/front.png)

## Ranking by net benefit

One score per design: what its gains are worth at the values in `config.yaml` (`ranking`), minus its cost and what one actor could take by splitting into many DReps, in ADA a year, averaged over `low`, `central`, `high`. The values are judgements, not measurements: 1M ADA a year for 1 point of participation, 1.25M for 1 more DRep holding two thirds of the power, 4.5M for 1 point of pledge backing; ADA lost to splitting counts 1× on top of the cost. Paying nothing scores 0. Every design is scored on the same holdout seeds; ± is the 95% interval.

*Behind the best*: the most it falls short of the best design in any one scenario. *Pays off from*: the share of these values at which its gains cover its cost. *First*: how often it ranks first when every value moves by up to 50% either way. *Gives up*: the guardrail it crosses.

Designs that need only CIP-159 (172 designs: the experiment's and the search's finalists), the top 15:

| rank | scheme | rule | net benefit | low | central | high | behind the best | pays off from | first, values ±50% | gives up |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | g7_20 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 10M ADA | +17.5M ± 0.5M | -4.9M | +15.8M | +41.4M | 5.0M | 0.54× | 54% |  |
| 2 | skip_top30_min_pledge_flat_1x_not_top50 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 50, pledge soft cap 1x; 5M ADA | +16.9M ± 0.4M | -1.7M | +13.9M | +38.3M | 5.1M | 0.38× | 33% |  |
| 3 | g8_13 | power^0.5, cap 50M, skip top 50, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 70, pledge soft cap 1x; 5M ADA | +16.7M ± 0.4M | -7.2M | +14.2M | +43.2M | 7.3M | 0.40× | 9% |  |
| 4 | skip_top50_min_pledge_flat_1x_not_top70 | linear, skip top 50, min pledge 10k, gate 70%, 80% to delegators (flat), not via top 70, pledge soft cap 1x; 5M ADA | +16.6M ± 0.5M | -6.7M | +13.1M | +43.5M | 6.8M | 0.38× | 0% |  |
| 5 | skip_top30_min_pledge_by_power_1x_not_top50 | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | +15.9M ± 0.4M | -1.1M | +13.2M | +35.7M | 7.8M | 0.39× | 1% |  |
| 6 | skip_top50_min_pledge_flat_1x | linear, skip top 50, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | +15.8M ± 0.4M | -6.7M | +13.1M | +41.0M | 6.8M | 0.39× | 0% |  |
| 7 | skip_top50_min_pledge_by_power_1x | linear, skip top 50, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | +15.7M ± 0.4M | -4.2M | +12.9M | +38.5M | 5.0M | 0.40× | 0% |  |
| 8 | skip_share88_min_pledge_flat_1x | linear, skip top 88% of power, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | +15.0M ± 0.5M | -6.7M | +10.8M | +40.9M | 6.8M | 0.41× | 0% |  |
| 9 | skip_top20_min_pledge_by_power_1x_not_top50 | linear, skip top 20, min pledge 10k, gate 70%, 80% to delegators (by counted power), not via top 50, pledge soft cap 1x; 5M ADA | +14.3M ± 0.3M | -1.5M | +11.9M | +32.5M | 11.0M | 0.42× | 0% |  |
| 10 | skip_top30_min_pledge_by_power_1x | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | +11.7M ± 0.3M | -1.1M | +9.2M | +27.0M | 16.5M | 0.47× | 0% |  |
| 11 | skip_top30_min_pledge_flat_1x | linear, skip top 30, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | +11.4M ± 0.3M | -1.6M | +8.4M | +27.4M | 16.0M | 0.47× | 0% |  |
| 12 | skip_top70_min_pledge_by_power_1x | linear, skip top 70, min pledge 10k, gate 70%, 80% to delegators (by counted power), pledge soft cap 1x; 5M ADA | +10.6M ± 0.6M | -4.3M | +1.9M | +34.3M | 13.9M | 0.49× | 0% |  |
| 13 | skip_top70_min_pledge_flat_1x | linear, skip top 70, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | +9.7M ± 0.7M | -6.7M | +0.7M | +35.0M | 15.1M | 0.51× | 0% |  |
| 14 | skip_share93_min_pledge_flat_1x | linear, skip top 93% of power, min pledge 10k, gate 70%, 80% to delegators (flat), pledge soft cap 1x; 5M ADA | +9.6M ± 0.5M | -6.7M | +2.7M | +32.8M | 13.1M | 0.51× | 0% |  |
| 15 | g9_6 | linear, skip top 30, pay 100, min pledge 10k, 50% to delegators (by counted power), pledge soft cap 1x; 5M ADA | +8.8M ± 0.3M | -4.7M | +4.8M | +26.4M | 17.1M | 0.54× | 0% |  |
| 97 | paying nothing |  | +0.0M ± 0.0M | +0.0M | +0.0M | +0.0M | 43.5M |  | 0% |  |

- Smallest shortfall in any scenario: `g7_20`, never more than 5.0M ADA a year behind the best.
- Best design that needs another hard fork: `pledge_soft_cap_skip20_fee_50k`, +4.6M ADA a year.

## How to read this

- The unpaid world is fitted to chain history and tested on held-out epochs. How people react to money is **assumed**: four response channels, each at low, central and high strength. A result that holds only in `high` is a hope, not a finding.
- Cost and the gain from splitting are exact for a given formula. The other axes are conditional on the response assumptions.
- Pledge comes from accounts linked to a DRep on chain (the funder of its registration, its declared payment address). That misses ADA the DRep holds elsewhere and can count ADA that is not the DRep's. A real programme needs signed declarations.
- A hard cap on voting power is simulated mechanically: delegators of a capped DRep are not modelled as moving away, so its cost in participation is an upper bound.
- Differences smaller than their ± are not differences.
- Only real-world data can measure the responses. `METHODS.md` describes how a programme could be set up to measure them.
