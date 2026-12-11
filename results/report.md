# RSS-Gov results

Chain data to epoch 666. Every rule runs at 1M, 2M, 5M, 10M, 20M ADA a year for 73 epochs. Regenerate with `rss-gov all`; method in `METHODS.md`. Interactive: `site/index.html` in this folder.

## The chain today

- 848 DReps hold voting power; 20 of them hold two thirds of it (effective number 30.0).
- 5.42B ADA is delegated to DReps, 10.49B to always-abstain and 0.13B to always-no-confidence.
- 158 governance actions have closed; 30,299 DRep ballots.
- Accounts that funded a DRep's registration or that it declares as its payment address hold 46.3M ADA in total, for 748 of 848 DReps. That backs **0.85%** of DRep voting power: the average vote is cast with about 117 times the voter's pledge.

## How designs are compared

Every design starts from the same chain snapshot, runs on the same random seeds, and pays only for explicit votes (Yes, No and Abstain count alike). Each is measured on five axes and ranked by one score, its net benefit.

| family | measure | better | meaningful change | what the number rests on | how a real programme would show it |
|---|---|---|---|---|---|
| Participation | Delegated ADA casting an explicit vote | higher | 1 points | simulated; rests on the voting and yield responses | on chain: votes and delegation each epoch |
| Decentralisation | DReps needed for 2/3 of voting power | higher | 1 | simulated; rests on the yield and reinvestment responses | on chain: DRep voting power each epoch |
| Skin in the game | Delegated ADA backed by the DRep's pledge | higher | 0.2 points | starts from accounts linked on chain; changes rest on the pledge response | needs DReps to declare their accounts and sign for them |
| Reward sustainability | Cost per year (ADA), from a budget or from fees | lower | 0.5 M ADA a year | accounting; exact for a budget, follows the number of actions for a fee | the programme's own books |
| Sybil resistance | Share of the pay gained by splitting one identity | lower | 2 % of the pay | exact property of the formula on today's DReps | indirectly: new look-alike DReps and delegation splits |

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

The scenarios assume 0.14 (`low`), 0.28 (`central`), 0.56 (`high`) for both. The pools chosen paid 0.0 to 2.8 points a year (10th to 90th percentile): the estimate holds at most within that range. Pools are chosen for yield and DReps mostly for other reasons, so for DReps these are an uncertain stand-in. The scenarios follow the choice of pool (`high` at it, `central` half, `low` a quarter; METHODS.md).

## Ranking by net benefit

One score per design: what its gains are worth at the values in `config.yaml` (`ranking`), minus its cost and what one actor could take by splitting into many DReps, in ADA a year, with the `central` reactions, over the programme (73 epochs). *Big loss if weak* marks a design that with the weakest reactions (`low`) loses more than 50% of its yearly cost; the mark does not change its rank. The values are judgements, not measurements: 1M ADA a year for 1 point of participation, 1.25M for 1 more DRep holding two thirds of the power, 4.5M for 1 point of pledge backing. Each ADA paid from the treasury counts as 1.2 ADA of cost, each ADA from a proposer fee as one (the mark counts every ADA as one); ADA lost to splitting counts 1× on top of the cost. Paying nothing scores 0; ± is the 95% interval over the same seeds for every design.

*First 36 epochs*: the same runs read after their first 36 epochs, what an interim review would see. *Tied for first*: it falls short of the first by no more than the luck of both their runs (their ± combined), so which of the two is better is not known. *Behind the best*: the most it falls short of the best design in any one scenario. *Pays off from*: the share of these values at which its gains cover its cost with the `central` reactions. *First*: how often it ranks first when every value moves by up to 50% either way.

857 designs, 786 with a big loss if weak; the top 25:

| rank | design | idea | `central` | `low` | `high` | big loss if weak | first 36 epochs | tied for first | behind the best | pays off from | first, values ±50% | needs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `by_pledge_skip30_d50_not70_5m` |  | +2.3M ± 0.4M | -4.4M | +21.5M | yes | -1.2M |  | 7.3M | 0.74× | 29% | CIP-159 |
| 2 | `by_power_skip30_next100_1m` |  | +2.2M ± 0.4M | +0.1M | +6.6M |  | +0.8M | yes | 22.3M | 0.45× | 23% | CIP-159 |
| 3 | `by_power_skip30_1m` |  | +2.2M ± 0.4M | +0.1M | +6.5M |  | +0.8M | yes | 22.4M | 0.46× | 0% | CIP-159 |
| 4 | `by_pledge_skip30_next100_d50_not70_5m` |  | +2.2M ± 0.4M | -4.5M | +21.4M | yes | -1.4M | yes | 7.5M | 0.76× | 0% | CIP-159 |
| 5 | `by_pledge_skip30_2m` |  | +1.9M ± 0.3M | -1.6M | +14.6M | yes | +0.4M | yes | 14.2M | 0.57× | 2% | CIP-159 |
| 6 | `by_pledge_skip30_next100_1m` |  | +1.8M ± 0.3M | -0.6M | +9.6M |  | +1.0M | yes | 19.2M | 0.41× | 1% | CIP-159 |
| 7 | `by_pledge_skip30_1m` |  | +1.8M ± 0.3M | -0.6M | +9.5M |  | +1.0M | yes | 19.3M | 0.41× | 0% | CIP-159 |
| 8 | `by_pledge_skip10_next100_2m` |  | +1.8M ± 0.4M | -1.3M | +9.8M |  | +0.8M | yes | 19.0M | 0.58× | 9% | CIP-159 |
| 9 | `by_pledge_skip30_next100_L2_1m` |  | +1.8M ± 0.3M | -0.6M | +9.7M |  | +0.9M |  | 19.1M | 0.42× | 0% | CIP-159 |
| 10 | `by_pledge_skip10_2m` |  | +1.8M ± 0.4M | -1.2M | +9.9M |  | +0.8M | yes | 18.9M | 0.58× | 13% | CIP-159 |
| 11 | `by_pledge_skip30_L2_1m` |  | +1.8M ± 0.3M | -0.5M | +9.7M |  | +0.9M |  | 19.1M | 0.42× | 0% | CIP-159 |
| 12 | `by_pledge_skip30_next100_2m` |  | +1.7M ± 0.3M | -1.5M | +14.7M | yes | +0.4M |  | 14.1M | 0.59× | 0% | CIP-159 |
| 13 | `proposer_fee_L2_fee_10k` | Pay from a fee on each governance action instead (hard fork) | +1.7M ± 0.4M | +0.0M | +6.2M |  | +1.1M |  | 22.6M | 0.21× | 1% | another hard fork |
| 14 | `proposer_fee_fee_10k` | Pay from a fee on each governance action instead (hard fork) | +1.7M ± 0.3M | +0.1M | +6.1M |  | +1.2M |  | 22.7M | 0.21× | 4% | another hard fork |
| 15 | `by_pledge_skip30_d50_not70_2m` |  | +1.7M ± 0.4M | -1.6M | +11.2M | yes | +0.2M |  | 17.6M | 0.61× | 0% | CIP-159 |
| 16 | `by_pledge_skip30_L2_2m` |  | +1.6M ± 0.3M | -1.6M | +13.5M | yes | +0.2M |  | 15.3M | 0.61× | 0% | CIP-159 |
| 17 | `by_pledge_skip30_next100_L2_2m` |  | +1.6M ± 0.3M | -1.6M | +13.2M | yes | +0.2M |  | 15.7M | 0.61× | 0% | CIP-159 |
| 18 | `by_pledge_skip30_next100_d50_not70_2m` |  | +1.6M ± 0.4M | -1.6M | +11.2M | yes | +0.2M |  | 17.7M | 0.62× | 0% | CIP-159 |
| 19 | `by_pledge_skip10_L2_2m` |  | +1.6M ± 0.4M | -1.2M | +10.3M |  | +0.5M |  | 18.6M | 0.60× | 0% | CIP-159 |
| 20 | `by_pledge_skip10_next100_L2_2m` |  | +1.6M ± 0.4M | -1.3M | +10.0M |  | +0.5M |  | 18.9M | 0.61× | 0% | CIP-159 |
| 21 | `by_power_skip30_2m` |  | +1.6M ± 0.4M | -1.1M | +7.1M |  | -0.0M |  | 21.8M | 0.70× | 0% | CIP-159 |
| 22 | `by_pledge_skip30_next100_d50_not70_L2_2m` |  | +1.6M ± 0.4M | -1.7M | +11.1M | yes | -0.0M |  | 17.7M | 0.64× | 0% | CIP-159 |
| 23 | `by_power_skip30_next100_2m` |  | +1.6M ± 0.4M | -1.1M | +7.1M |  | -0.0M |  | 21.7M | 0.70× | 0% | CIP-159 |
| 24 | `by_power_skip30_d50_not70_2m` |  | +1.5M ± 0.4M | -1.0M | +7.4M |  | -0.2M |  | 21.4M | 0.69× | 0% | CIP-159 |
| 25 | `by_power_skip30_next100_d50_not70_1m` |  | +1.5M ± 0.3M | -0.2M | +5.4M |  | +0.4M |  | 23.5M | 0.53× | 0% | CIP-159 |
| 164 | paying nothing |  | +0.0M ± 0.0M | +0.0M | +0.0M |  | +0.0M |  | 28.8M |  | 0% |  |

## Every idea at every budget

Net benefit with the `central` reactions, ADA a year, of each idea tried so far, each proposal, the ten best rules of the grid and the grid rules the ideas change, at each budget; a rule paid by a proposer fee runs at each fee instead. *Best rank*: the rank of its best budget in the ranking above. An idea that leads nowhere stays here, so its trade-offs can be seen.

| best rank | rule | idea | 1M a year | 2M a year | 5M a year | 10M a year | 20M a year | proposer fee, per action |
|---|---|---|---|---|---|---|---|---|
| 1 | `by_pledge_skip30_d50_not70` | grid | +1.0M | +1.7M | +2.3M | +0.8M | -4.3M |  |
| 2 | `by_power_skip30_next100` | grid | +2.2M | +1.6M | -1.7M | -9.2M | -25.8M |  |
| 3 | `by_power_skip30` | grid | +2.2M | +1.6M | -1.5M | -9.1M | -25.5M |  |
| 4 | `by_pledge_skip30_next100_d50_not70` | grid | +0.9M | +1.6M | +2.2M | +0.8M | -5.3M |  |
| 5 | `by_pledge_skip30` | grid | +1.8M | +1.9M | -0.1M | -5.0M | -15.7M |  |
| 6 | `by_pledge_skip30_next100` | grid | +1.8M | +1.7M | -0.1M | -4.9M | -15.8M |  |
| 8 | `by_pledge_skip10_next100` | grid | +1.3M | +1.8M | -0.5M | -5.7M | -17.2M |  |
| 9 | `by_pledge_skip30_next100_L2` | grid | +1.8M | +1.6M | -0.8M | -5.5M | -17.2M |  |
| 10 | `by_pledge_skip10` | grid | +1.3M | +1.8M | -0.4M | -5.6M | -16.6M |  |
| 11 | `by_pledge_skip30_L2` | grid | +1.8M | +1.6M | -0.6M | -5.4M | -16.9M |  |
| 13 | `proposer_fee_L2` | Pay from a fee on each governance action instead (hard fork) |  |  |  |  |  | 1K +0.3M · 5K +1.2M · 10K +1.7M |
| 14 | `proposer_fee` | Pay from a fee on each governance action instead (hard fork) |  |  |  |  |  | 1K +0.2M · 5K +1.1M · 10K +1.7M |
| 28 | `middle_out` | Skip the largest and pay the next ones the same | +1.4M | +1.1M | -2.3M | -8.9M | -23.7M |  |
| 38 | `skip_by_share` | Skip the largest by the share of power they hold | +0.0M | +0.4M | +1.1M | +0.9M | -3.8M |  |
| 39 | `pay_at_least` | Pay at least 60 DReps however many are skipped | +0.2M | +0.5M | +1.1M | +1.1M | -3.5M |  |
| 41 | `by_pledge_skip30_d80_not70` | grid | +0.2M | +0.5M | +1.0M | +1.1M | -3.5M |  |
| 47 | `rationale` | Votes with a published rationale count double | +0.3M | +0.5M | +1.0M | +1.1M | -3.3M |  |
| 65 | `pay_at_least_L2` | Pay at least 60 DReps however many are skipped | +0.1M | +0.1M | +0.8M | -0.1M | -5.2M |  |
| 67 | `by_pledge_skip30_d80_not70_L2` | grid | +0.0M | +0.1M | +0.8M | -0.1M | -5.2M |  |
| 72 | `skip_by_share_L2` | Skip the largest by the share of power they hold | +0.2M | +0.3M | +0.7M | -0.2M | -5.6M |  |
| 85 | `rationale_L2` | Votes with a published rationale count double | +0.2M | +0.4M | +0.5M | +0.0M | -4.9M |  |
| 93 | `min_pledge` | A minimum pledge to be paid | -0.1M | +0.5M | +0.4M | -0.8M | -6.8M |  |
| 108 | `top_m_equal` | Pay the largest 100 the same | +0.3M | -0.5M | -4.1M | -11.0M | -25.0M |  |
| 113 | `proposer_fee_delegators` | Pay DReps and delegators from a fee on each governance action (hard fork) |  |  |  |  |  | 1K +0.2M · 5K +0.3M · 10K +0.2M |
| 114 | `capped` | Count at most 20M ADA of any DRep's voting power | +0.2M | -0.8M | -4.7M | -11.8M | -26.7M |  |
| 116 | `exclude_k_pay_n` | A fixed amount per vote for the next ranks down | +0.2M | +0.2M | +0.2M | +0.2M | +0.2M |  |
| 121 | `min_pledge_L2` | A minimum pledge to be paid | +0.1M | +0.2M | +0.1M | -2.1M | -7.9M |  |
| 122 | `proposer_fee_delegators_L2` | Pay DReps and delegators from a fee on each governance action (hard fork) |  |  |  |  |  | 1K +0.2M · 5K +0.2M · 10K +0.0M |
| 125 | `skipped_paid_quarter` | Pay the skipped DReps at a quarter of the rate | +0.0M | +0.2M | -1.5M | -3.7M | -10.8M |  |
| 136 | `min_delegators` | Pay only DReps with at least 10 delegators | +0.0M | +0.2M | -0.1M | -2.0M | -7.6M |  |
| 139 | `pledge_held` | Pledge counts only once held for three months | -0.2M | +0.1M | -0.3M | -0.8M | -4.9M |  |
| 156 | `min_delegators_L2` | Pay only DReps with at least 10 delegators | -0.2M | +0.0M | -0.5M | -2.7M | -8.6M |  |
| 165 | `pot_grows_with_pledge` | The pot grows with the pledge behind paid votes | -0.0M | -0.0M | -0.0M | -0.0M | -0.0M |  |
| 170 | `pot_grows_with_pledge_L2` | The pot grows with the pledge behind paid votes | -0.0M | -0.0M | -0.0M | -0.0M | -0.0M |  |
| 176 | `pledge_held_L2` | Pledge counts only once held for three months | -0.3M | -0.0M | -0.6M | -1.9M | -6.6M |  |
| 178 | `skipped_paid_quarter_L2` | Pay the skipped DReps at a quarter of the rate | -0.1M | -0.1M | -1.2M | -4.7M | -13.2M |  |
| 188 | `delegator_even_yield` | One yield per ADA for delegators | -0.1M | -0.1M | -0.1M | -1.1M | -7.3M |  |
| 190 | `delegator_even_yield_L2` | One yield per ADA for delegators | -0.2M | -0.1M | -0.1M | -1.2M | -7.7M |  |
| 199 | `top_100_gated` | Pay the largest 100 that vote often the same | -0.1M | -1.0M | -5.4M | -13.2M | -30.1M |  |
| 226 | `delegator_sqrt_pots` | Delegator pots grow with the square root of power | -0.4M | -0.8M | -1.7M | -4.8M | -14.3M |  |
| 227 | `delegator_yield_cap_L2` | No DRep's delegators earn more than twice the even yield | -0.4M | -0.8M | -2.1M | -5.8M | -16.6M |  |
| 230 | `counted_cap_L2` | Count at most 5M ADA of any DRep's voting power | -0.4M | -0.6M | -1.5M | -4.7M | -13.6M |  |
| 231 | `counted_cap` | Count at most 5M ADA of any DRep's voting power | -0.4M | -0.4M | -0.6M | -2.9M | -10.6M |  |
| 239 | `delegator_sqrt_pots_L2` | Delegator pots grow with the square root of power | -0.5M | -0.7M | -2.2M | -5.7M | -16.0M |  |
| 252 | `delegator_yield_cap` | No DRep's delegators earn more than twice the even yield | -0.5M | -0.9M | -2.3M | -5.6M | -16.3M |  |
| 269 | `no_vote_minimum` | No minimum vote rate | -0.7M | -1.4M | -3.0M | -5.6M | -12.7M |  |
| 298 | `pledge_soft_cap_L2` | Count voting power only up to L times the DRep's pledge | -1.1M | -0.9M | -3.1M | -8.3M | -19.6M |  |
| 300 | `top_haircut` | Pay the largest DReps at a quarter of the rate | -0.9M | -2.0M | -5.7M | -12.6M | -26.4M |  |
| 301 | `no_vote_minimum_L2` | No minimum vote rate | -0.9M | -1.6M | -3.5M | -6.6M | -15.7M |  |
| 304 | `threshold_k` | Pay only DReps holding 1% of voting power | -1.0M | -1.5M | -2.7M | -4.5M | -8.0M |  |
| 318 | `pledge_contest` | The largest 100 compete with their pledge | -1.1M | -1.1M | -2.7M | -8.3M | -19.8M |  |
| 321 | `pledge_soft_cap` | Count voting power only up to L times the DRep's pledge | -1.1M | -1.2M | -2.4M | -7.5M | -18.6M |  |
| 326 | `pledge_contest_L2` | The largest 100 compete with their pledge | -1.2M | -1.1M | -3.4M | -8.7M | -20.4M |  |
| 328 | `equal` | Pay every DRep that votes the same | -1.1M | -3.0M | -8.9M | -20.0M | -42.7M |  |
| 345 | `small_drep_floor` | Pay only DReps with some following | -1.3M | -2.4M | -6.5M | -13.9M | -29.3M |  |
| 358 | `sqrt` | Pay by the square root of voting power | -1.5M | -2.8M | -7.8M | -16.8M | -35.0M |  |
| 365 | `rationale_bonus` | Pay more for votes with a published rationale | -1.7M | -3.2M | -8.3M | -17.6M | -36.6M |  |
| 370 | `delegators_first` | Most of the money to delegators | -1.8M | -3.3M | -6.9M | -12.7M | -24.3M |  |
| 385 | `delegator_flat` | Pay delegators one yield per ADA through every voting DRep | -2.0M | -3.4M | -6.9M | -12.6M | -23.8M |  |
| 389 | `delegator_passthrough_sqrt` | Each DRep shares its pay with its delegators | -2.0M | -3.7M | -8.8M | -17.6M | -35.6M |  |
| 390 | `delegator_count_sqrt` | Pay by the number of delegators | -2.1M | -3.8M | -10.0M | -20.8M | -42.9M |  |
| 395 | `equal_plus_power` | Half the money split equally and half by power | -2.1M | -3.6M | -8.4M | -16.8M | -33.8M |  |
| 408 | `top_m_proportional` | Pay the largest 100 by voting power | -2.2M | -3.3M | -6.5M | -12.1M | -23.6M |  |
| 412 | `proportional` | Pay by voting power | -2.3M | -3.2M | -6.4M | -12.0M | -23.5M |  |
| 470 | `threshold_k_proportional` | Pay only DReps holding 1% of voting power | -3.4M | -5.0M | -8.7M | -15.0M | -27.0M |  |
| 792 | `pledge_hard_cap` | Cap voting power itself at 1000 times pledge (hard fork) | -22.4M | -23.7M | -27.4M | -33.5M | -45.0M |  |

## What the gains rest on

Net benefit of the 15 leading designs with only one reaction switched on at its central strength (DReps voting more, delegators chasing yield, DReps turning pay into reach, DReps adding pledge), beside all four together. A design whose gains rest on one reaction is only as sure as that reaction. Every column is on the same 10 seeds, so the last differs a little from the ranking.

| design | `voting_only` | `yield_only` | `reinvest_only` | `pledge_only` | `central` |
|---|---|---|---|---|---|
| `by_pledge_skip30_d50_not70_5m` | -6.4M | -5.7M | -5.7M | -5.7M | +2.4M |
| `by_power_skip30_next100_1m` | -0.8M | -1.8M | +0.1M | -1.8M | +2.1M |
| `by_power_skip30_1m` | -0.7M | -1.8M | +0.1M | -1.8M | +2.0M |
| `by_pledge_skip30_next100_d50_not70_5m` | -6.4M | -5.9M | -5.8M | -5.8M | +2.7M |
| `by_pledge_skip30_2m` | -2.0M | -2.5M | -2.0M | -1.6M | +2.1M |
| `by_pledge_skip30_next100_1m` | -1.2M | -1.3M | -1.2M | -0.2M | +2.2M |
| `by_pledge_skip30_1m` | -1.2M | -1.3M | -1.2M | -0.2M | +2.2M |
| `by_pledge_skip10_next100_2m` | -2.0M | -2.5M | -1.8M | -0.6M | +1.5M |
| `by_pledge_skip30_next100_L2_1m` | -1.2M | -1.3M | -1.4M | -0.6M | +2.4M |
| `by_pledge_skip10_2m` | -1.8M | -2.4M | -2.0M | -0.9M | +1.3M |
| `by_pledge_skip30_L2_1m` | -1.0M | -1.3M | -1.4M | -0.6M | +2.4M |
| `by_pledge_skip30_next100_2m` | -2.0M | -2.5M | -2.0M | -1.7M | +2.0M |
| `proposer_fee_L2_fee_10k` | -0.2M | -0.9M | -0.8M | -0.3M | +1.4M |
| `proposer_fee_fee_10k` | -0.1M | -0.9M | -0.6M | -0.2M | +2.0M |
| `by_pledge_skip30_d50_not70_2m` | -2.6M | -2.4M | -2.6M | -1.6M | +1.2M |

## Stress tests

Net benefit of the 15 leading designs, ADA a year, when one thing about the world is changed. None of it moves the ranking. In brackets: a newcomer's share of all that is paid; the ADA it pledges counts as skin in the game like any DRep's, since its value rides on how the newcomer votes. Columns of one table are on the same seeds; with so few, small differences can be luck.

On 40 seeds:

- `central_abstainers_stay` (`central` reactions): Always-abstain holders move no sooner because DReps pay.
- `central_size_pull` (`central` reactions): Delegators favour large DReps more (exponent 0.98, not 0.84).

| design | `central` | `central_abstainers_stay` | `central_size_pull` |
|---|---|---|---|
| `by_pledge_skip30_d50_not70_5m` | +2.7M | -0.2M | +0.4M |
| `by_power_skip30_next100_1m` | +2.2M | +2.2M | +1.7M |
| `by_power_skip30_1m` | +2.2M | +2.2M | +1.7M |
| `by_pledge_skip30_next100_d50_not70_5m` | +2.6M | -0.0M | +0.3M |
| `by_pledge_skip30_2m` | +2.0M | +2.0M | +1.5M |
| `by_pledge_skip30_next100_1m` | +1.9M | +1.9M | +1.2M |
| `by_pledge_skip30_1m` | +1.9M | +1.9M | +1.2M |
| `by_pledge_skip10_next100_2m` | +2.0M | +2.0M | +2.8M |
| `by_pledge_skip30_next100_L2_1m` | +1.8M | +1.8M | +1.2M |
| `by_pledge_skip10_2m` | +1.9M | +1.9M | +2.9M |
| `by_pledge_skip30_L2_1m` | +1.8M | +1.8M | +1.2M |
| `by_pledge_skip30_next100_2m` | +1.8M | +1.8M | +1.4M |
| `proposer_fee_L2_fee_10k` | +1.7M | +1.7M | +1.7M |
| `proposer_fee_fee_10k` | +1.8M | +1.8M | +1.4M |
| `by_pledge_skip30_d50_not70_2m` | +1.7M | +0.7M | +0.5M |

On 10 seeds:

- `central_whale` (`central` reactions): A newcomer with 100M ADA that wants 5% a year.
- `central_whale_idle` (`central` reactions): A newcomer with 100M ADA that wants 1% a year.
- `central_whale_split` (`central` reactions): A newcomer with 100M ADA that wants 1% a year, as up to 20 DReps.
- `central_whale_stays` (`central` reactions): A newcomer with 100M ADA that wants 1% a year, as up to 20 DReps, expecting 73 more epochs of pay after the programme.
- `central_poor` (`central` reactions): DReps can pledge up to 2× what they hold, only what can be traced.
- `central_rich` (`central` reactions): DReps can pledge up to 7× what they hold, at least 1.0% of their voting power.
- `low_whale_split` (`low` reactions): A newcomer with 100M ADA that wants 1% a year, as up to 20 DReps.

| design | `central` | `low` | `central_whale` | `central_whale_idle` | `central_whale_split` | `central_whale_stays` | `central_poor` | `central_rich` | `low_whale_split` |
|---|---|---|---|---|---|---|---|---|---|
| `by_pledge_skip30_d50_not70_5m` | +2.4M | -4.6M | +1.5M (11%) | +1.8M (9%) | +1.4M (65%) | +1.4M (65%) | -0.9M | +5.6M | -0.3M (73%) |
| `by_power_skip30_next100_1m` | +2.1M | +0.2M | +2.1M (0%) | +2.1M (0%) | +2.1M (0%) | +2.1M (0%) | +2.1M | +2.1M | +0.2M (0%) |
| `by_power_skip30_1m` | +2.0M | +0.2M | +2.0M (0%) | +2.0M (0%) | +2.0M (0%) | +2.0M (0%) | +2.0M | +2.0M | +0.2M (0%) |
| `by_pledge_skip30_next100_d50_not70_5m` | +2.7M | -4.2M | +0.9M (11%) | +2.0M (10%) | +1.8M (67%) | +1.8M (67%) | -0.6M | +5.7M | +0.0M (74%) |
| `by_pledge_skip30_2m` | +2.1M | -1.5M | +2.0M (27%) | +1.3M (31%) | +2.6M (68%) | +2.6M (68%) | -0.6M | +5.0M | +0.5M (73%) |
| `by_pledge_skip30_next100_1m` | +2.2M | -0.8M | +1.8M (12%) | +1.7M (33%) | +1.9M (61%) | +1.9M (61%) | +0.2M | +2.4M | +0.6M (70%) |
| `by_pledge_skip30_1m` | +2.2M | -0.9M | +2.0M (13%) | +1.7M (33%) | +2.0M (61%) | +2.0M (61%) | +0.5M | +2.6M | +0.7M (69%) |
| `by_pledge_skip10_next100_2m` | +1.5M | -1.5M | +1.5M (20%) | +1.9M (48%) | +3.4M (64%) | +3.4M (64%) | +0.4M | +2.5M | +0.4M (76%) |
| `by_pledge_skip30_next100_L2_1m` | +2.4M | -0.9M | +1.9M (5%) | +2.0M (34%) | +2.3M (53%) | +2.3M (53%) | +0.1M | +2.6M | +0.2M (63%) |
| `by_pledge_skip10_2m` | +1.3M | -0.9M | +1.5M (19%) | +2.1M (49%) | +3.3M (63%) | +3.3M (63%) | +0.9M | +2.6M | +0.6M (76%) |
| `by_pledge_skip30_L2_1m` | +2.4M | -0.9M | +2.0M (5%) | +2.1M (34%) | +2.4M (53%) | +2.4M (53%) | +0.4M | +2.6M | +0.2M (63%) |
| `by_pledge_skip30_next100_2m` | +2.0M | -1.5M | +1.8M (27%) | +1.3M (31%) | +2.6M (68%) | +2.6M (68%) | -0.5M | +4.7M | +0.5M (73%) |
| `proposer_fee_L2_fee_10k` | +1.4M | -0.1M | +1.4M (0%) | +1.2M (31%) | +1.4M (36%) | +1.4M (36%) | +0.4M | +1.1M | +0.0M (47%) |
| `proposer_fee_fee_10k` | +2.0M | +0.1M | +1.7M (1%) | +1.3M (37%) | +1.3M (45%) | +1.3M (45%) | +0.7M | +1.6M | +0.1M (54%) |
| `by_pledge_skip30_d50_not70_2m` | +1.2M | -2.3M | +0.9M (12%) | +0.7M (18%) | +2.5M (63%) | +2.5M (63%) | -0.0M | +2.2M | +0.8M (70%) |

## What the leaders do to today's DReps

Exact arithmetic on the current snapshot, no behaviour change. *To 10 best paid*: their share of the DReps' pay. *Outsider's take*: the most of the pay an outsider could take with 91M ADA of its own, as much as the largest account holds, as one DRep or as several; the next column is how much of that comes from being several. *Insider split gain*: the most any existing DRep adds by splitting into 2–20 DReps with its delegators and traced pledge following. *Delegators paid*: delegating accounts paid anything at all, one CIP-159 deposit each. `results/static.csv` has every design.

| design | DReps paid | largest award / epoch | to 10 best paid | outsider's take | of which from splitting | insider split gain | delegators paid |
|---|---|---|---|---|---|---|---|
| `by_pledge_skip30_d50_not70_5m` | 79 | 10,876 | 89% | 96% | 11% | 0% | 3,927 |
| `by_power_skip30_next100_1m` | 83 | 994 | 54% | 16% | 8% | 51% |  |
| `by_power_skip30_1m` | 83 | 994 | 54% | 16% | 8% | 51% |  |
| `by_pledge_skip30_next100_d50_not70_5m` | 79 | 10,876 | 89% | 97% | 11% | 0% | 3,927 |
| `by_pledge_skip30_2m` | 79 | 8,701 | 89% | 96% | 4% | 0% |  |
| `by_pledge_skip30_next100_1m` | 79 | 4,351 | 89% | 97% | 5% | 0% |  |
| `by_pledge_skip30_1m` | 79 | 4,351 | 89% | 96% | 4% | 0% |  |
| `by_pledge_skip10_next100_2m` | 91 | 7,756 | 87% | 98% | 2% | 0% |  |
| `by_pledge_skip30_next100_L2_1m` | 79 | 2,651 | 89% | 95% | 7% | 0% |  |
| `by_pledge_skip10_2m` | 91 | 7,756 | 87% | 96% | 0% | 0% |  |
| `by_pledge_skip30_L2_1m` | 79 | 2,651 | 89% | 94% | 7% | 0% |  |
| `by_pledge_skip30_next100_2m` | 79 | 8,701 | 89% | 97% | 5% | 0% |  |
| `proposer_fee_L2_fee_10k` | 79 | 1,123 | 89% | 94% | 7% | 0% |  |
| `proposer_fee_fee_10k` | 79 | 1,843 | 89% | 96% | 4% | 0% |  |
| `by_pledge_skip30_d50_not70_2m` | 79 | 4,351 | 89% | 96% | 11% | 0% | 3,927 |

## How to read this

- The unpaid world is fitted to chain history and tested on held-out epochs. How people react to money is **assumed**: four reactions, each at low, central and high strength. A result that holds only in `high` is a hope, not a finding.
- Cost and the gain from splitting are exact for a given formula. The other axes are conditional on the assumed reactions.
- Pledge comes from accounts linked to a DRep on chain (the funder of its registration, its declared payment address). That misses ADA the DRep holds elsewhere and can count ADA that is not the DRep's. A real programme needs signed declarations.
- A hard cap on voting power is simulated mechanically: delegators of a capped DRep are not modelled as moving away, so its cost in participation is an upper bound.
- Differences smaller than their ± are not differences.
- Only real-world data can measure the reactions. `METHODS.md` describes how a programme could be set up to measure them.
