# RSS-Gov results

Chain data to epoch 666. Every rule runs at 1M, 2M, 5M, 10M, 20M ADA a year for 72 epochs. Regenerate with `rss-gov all`; method in `METHODS.md`. Interactive: `site/index.html` in this folder.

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
| Skin in the game | Voting power backed by the DRep's pledge | higher | 0.2 points | starts from accounts linked on chain; changes rest on the pledge response | needs DReps to declare their accounts and sign for them |
| Reward sustainability | Cost per year (ADA), from a budget or from fees | lower | 0.5 M ADA a year | accounting; exact for a budget, follows the number of actions for a fee | the programme's own books |
| Sybil resistance | Share of the budget gained by splitting one identity | lower | 2 % of budget | exact property of the formula on today's DReps | indirectly: new look-alike DReps and delegation splits |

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

The scenarios assume 0.14 (`low`), 0.28 (`central`), 0.56 (`high`) for both. The pools chosen paid 0.0 to 2.8 points a year (10th to 90th percentile): the estimate holds within that range. Pool delegation is chosen for yield, DRep delegation mostly for other reasons, so for DReps these are likely upper bounds. The scenarios follow the choice of pool (`high` at it, `central` half, `low` a quarter; METHODS.md).

## Ranking by net benefit

One score per design: what its gains are worth at the values in `config.yaml` (`ranking`), minus its cost and what one actor could take by splitting into many DReps, in ADA a year, with the `central` reactions, over the programme (72 epochs). With the weakest reactions (`low`) a design may lose at most 50% of its yearly cost; designs that lose more are ranked after all that do not. The values are judgements, not measurements: 1M ADA a year for 1 point of participation, 1.25M for 1 more DRep holding two thirds of the power, 4.5M for 1 point of pledge backing. Each ADA paid from the treasury counts as 1.2 ADA of cost, each ADA from a proposer fee as one (the floor counts every ADA as one); ADA lost to splitting counts 1× on top of the cost. Paying nothing scores 0; ± is the 95% interval over the same seeds for every design.

*First 36 epochs*: the same runs read after their first 36 epochs, what an interim review would see. *Behind the best*: the most it falls short of the best design in any one scenario. *Pays off from*: the share of these values at which its gains cover its cost with the `central` reactions. *First*: how often it ranks first when every value moves by up to 50% either way.

631 designs, 108 inside the floor; the top 25:

| rank | design | idea | `central` | `low` | `high` | first 36 epochs | behind the best | pays off from | first, values ±50% | needs |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `pay_at_least_10m` | Pay at least 60 DReps however many are skipped | +5.4M ± 0.5M | -6.0M | +25.5M | -0.1M | 7.8M | 0.69× | 33% | CIP-159 |
| 2 | `by_pledge_skip30_d80_not70_10m` |  | +5.3M ± 0.5M | -5.9M | +25.5M | -0.1M | 7.8M | 0.70× | 1% | CIP-159 |
| 3 | `rationale_10m` | Votes with a published rationale count double | +5.2M ± 0.5M | -6.2M | +24.1M | -0.2M | 9.3M | 0.70× | 0% | CIP-159 |
| 4 | `skip_by_share_10m` | Skip the largest by the share of power they hold | +5.0M ± 0.5M | -6.1M | +27.3M | -0.6M | 6.2M | 0.71× | 0% | CIP-159 |
| 5 | `by_pledge_skip30_d80_not70_20m` |  | +4.7M ± 0.5M | -11.7M | +31.9M | -2.9M | 11.8M | 0.84× | 11% | CIP-159 |
| 6 | `pay_at_least_20m` | Pay at least 60 DReps however many are skipped | +4.7M ± 0.5M | -11.7M | +31.9M | -2.9M | 11.8M | 0.84× | 0% | CIP-159 |
| 7 | `skip_by_share_20m` | Skip the largest by the share of power they hold | +4.6M ± 0.5M | -11.8M | +33.4M | -3.3M | 11.9M | 0.84× | 32% | CIP-159 |
| 8 | `rationale_20m` | Votes with a published rationale count double | +4.6M ± 0.5M | -11.9M | +31.1M | -2.9M | 12.0M | 0.84× | 0% | CIP-159 |
| 9 | `by_pledge_skip30_next100_d80_not70_10m` |  | +4.4M ± 0.5M | -6.3M | +24.2M | -0.7M | 9.2M | 0.73× | 0% | CIP-159 |
| 10 | `pledge_twice_10m` | Count voting power up to twice the pledge | +4.3M ± 0.5M | -6.1M | +25.3M | -1.2M | 8.0M | 0.74× | 0% | CIP-159 |
| 11 | `pledge_held_20m` | Pledge counts only once held for three months | +4.2M ± 0.5M | -12.6M | +31.6M | -2.6M | 12.7M | 0.85× | 0% | CIP-159 |
| 12 | `pledge_twice_20m` | Count voting power up to twice the pledge | +4.1M ± 0.5M | -12.2M | +30.0M | -3.6M | 12.3M | 0.86× | 0% | CIP-159 |
| 13 | `counted_cap_10m` | Count at most 5M ADA of any DRep's voting power | +4.0M ± 0.5M | -6.3M | +23.5M | -1.3M | 9.9M | 0.75× | 0% | CIP-159 |
| 14 | `by_pledge_skip30_d50_not70_5m` |  | +3.4M ± 0.5M | -3.3M | +22.9M | -0.3M | 10.5M | 0.64× | 0% | CIP-159 |
| 15 | `pledge_held_10m` | Pledge counts only once held for three months | +3.4M ± 0.5M | -6.7M | +23.0M | -1.1M | 10.4M | 0.78× | 0% | CIP-159 |
| 16 | `counted_cap_20m` | Count at most 5M ADA of any DRep's voting power | +3.4M ± 0.5M | -12.2M | +27.5M | -4.5M | 12.3M | 0.88× | 0% | CIP-159 |
| 17 | `by_pledge_skip30_next100_d50_not70_5m` |  | +3.2M ± 0.5M | -3.5M | +22.2M | -0.3M | 11.2M | 0.65× | 0% | CIP-159 |
| 18 | `pay_at_least_5m` | Pay at least 60 DReps however many are skipped | +3.0M ± 0.4M | -3.2M | +16.4M | -0.0M | 17.0M | 0.67× | 0% | CIP-159 |
| 19 | `by_pledge_skip30_d80_not70_5m` |  | +3.0M ± 0.4M | -3.1M | +16.4M | -0.0M | 16.9M | 0.67× | 0% | CIP-159 |
| 20 | `skip_by_share_5m` | Skip the largest by the share of power they hold | +3.0M ± 0.5M | -3.1M | +17.3M | -0.0M | 16.1M | 0.67× | 0% | CIP-159 |
| 21 | `rationale_5m` | Votes with a published rationale count double | +2.7M ± 0.4M | -3.1M | +15.7M | -0.2M | 17.6M | 0.69× | 0% | CIP-159 |
| 22 | `by_pledge_skip10_d50_not70_5m` |  | +2.7M ± 0.4M | -3.4M | +13.7M | -0.1M | 19.7M | 0.69× | 3% | CIP-159 |
| 23 | `counted_cap_5m` | Count at most 5M ADA of any DRep's voting power | +2.7M ± 0.4M | -3.3M | +15.7M | -0.4M | 17.7M | 0.69× | 0% | CIP-159 |
| 24 | `by_pledge_skip30_next100_d80_not70_20m` |  | +2.7M ± 0.5M | -12.4M | +27.5M | -4.2M | 12.5M | 0.90× | 0% | CIP-159 |
| 25 | `pledge_twice_5m` | Count voting power up to twice the pledge | +2.6M ± 0.5M | -3.2M | +16.1M | -0.4M | 17.2M | 0.70× | 0% | CIP-159 |
| 90 | paying nothing |  | +0.0M ± 0.0M | +0.0M | +0.0M | +0.0M | 33.4M |  | 0% |  |

## Every idea at every budget

Net benefit with the `central` reactions, ADA a year, of each idea tried so far, each proposal, the ten best rules of the grid and the grid rules the ideas change, at each budget; a rule paid by a proposer fee runs at each fee instead. *Best rank*: the rank of its best budget in the ranking above. An idea that leads nowhere stays here, so its trade-offs can be seen.

| best rank | rule | idea | 1M a year | 2M a year | 5M a year | 10M a year | 20M a year | proposer fee, per action |
|---|---|---|---|---|---|---|---|---|
| 1 | `pay_at_least` | Pay at least 60 DReps however many are skipped | +0.4M | +0.9M | +3.0M | +5.4M | +4.7M |  |
| 2 | `by_pledge_skip30_d80_not70` | grid | +0.4M | +0.9M | +3.0M | +5.3M | +4.7M |  |
| 3 | `rationale` | Votes with a published rationale count double | +0.4M | +1.0M | +2.7M | +5.2M | +4.6M |  |
| 4 | `skip_by_share` | Skip the largest by the share of power they hold | +0.2M | +1.1M | +3.0M | +5.0M | +4.6M |  |
| 9 | `by_pledge_skip30_next100_d80_not70` | grid | +0.2M | +0.8M | +2.6M | +4.4M | +2.7M |  |
| 10 | `pledge_twice` | Count voting power up to twice the pledge | +0.4M | +0.8M | +2.6M | +4.3M | +4.1M |  |
| 11 | `pledge_held` | Pledge counts only once held for three months | +0.1M | +0.5M | +1.7M | +3.4M | +4.2M |  |
| 13 | `counted_cap` | Count at most 5M ADA of any DRep's voting power | +0.2M | +0.7M | +2.7M | +4.0M | +3.4M |  |
| 14 | `by_pledge_skip30_d50_not70` | grid | +0.9M | +1.9M | +3.4M | +3.8M | +1.3M |  |
| 17 | `by_pledge_skip30_next100_d50_not70` | grid | +1.0M | +1.9M | +3.2M | +2.9M | -0.2M |  |
| 22 | `by_pledge_skip10_d50_not70` | grid | +0.8M | +1.3M | +2.7M | +1.5M | -3.2M |  |
| 27 | `by_power_skip30` | grid | +2.1M | +1.5M | -2.0M | -9.5M | -26.1M |  |
| 28 | `by_pledge_skip10` | grid | +1.3M | +2.1M | -0.1M | -5.6M | -16.5M |  |
| 29 | `by_power_skip30_next100` | grid | +2.1M | +1.5M | -1.9M | -9.6M | -26.3M |  |
| 31 | `by_pledge_skip10_d80_not70` | grid | +0.2M | +0.9M | +1.5M | +1.8M | +0.4M |  |
| 33 | `by_pledge_skip30_next100` | grid | +1.7M | +2.0M | -0.3M | -4.7M | -15.6M |  |
| 34 | `middle_out` | Skip the largest and pay the next ones the same | +1.7M | +1.4M | -1.8M | -8.1M | -22.2M |  |
| 39 | `proposer_fee` | Pay from a fee on each governance action instead (hard fork) |  |  |  |  |  | 1K +0.1M · 5K +1.1M · 10K +1.5M |
| 61 | `skipped_paid_quarter` | Pay the skipped DReps at a quarter of the rate | +0.3M | +0.8M | +0.2M | +0.8M | -1.5M |  |
| 72 | `top_m_equal` | Pay the largest 100 the same | +0.5M | -0.3M | -4.2M | -11.1M | -25.5M |  |
| 73 | `top_100_gated` | Pay the largest 100 that vote often the same | +0.4M | -0.6M | -4.2M | -10.7M | -24.7M |  |
| 78 | `capped` | Count at most 20M ADA of any DRep's voting power | +0.3M | -0.7M | -4.7M | -11.9M | -27.1M |  |
| 79 | `exclude_k_pay_n` | A fixed amount per vote for the next ranks down | +0.2M | +0.2M | +0.2M | +0.2M | +0.2M |  |
| 84 | `proposer_fee_delegators` | Pay DReps and delegators from a fee on each governance action (hard fork) |  |  |  |  |  | 1K +0.0M · 5K +0.2M · 10K +0.3M |
| 91 | `pot_grows_with_pledge` | The pot grows with the pledge behind paid votes | -0.0M | -0.0M | -0.0M | -0.0M | -0.0M |  |
| 115 | `by_pledge_skip30` | grid | +1.8M | +1.9M | -0.0M | -4.6M | -15.4M |  |
| 123 | `delegator_yield_cap` | No DRep's delegators earn more than twice the even yield | -0.1M | -0.0M | +0.7M | +1.2M | -2.2M |  |
| 154 | `min_delegators` | Pay only DReps with at least 10 delegators | +0.1M | -0.1M | +0.3M | -0.6M | -5.2M |  |
| 170 | `min_pledge` | A minimum pledge to be paid | -0.1M | +0.1M | +0.1M | -0.2M | -4.4M |  |
| 173 | `delegator_even_yield` | One yield per ADA for delegators | -0.2M | -0.1M | +0.1M | -0.1M | -5.7M |  |
| 179 | `no_vote_minimum` | No minimum vote rate | -0.3M | -0.3M | -0.5M | +0.0M | -1.3M |  |
| 216 | `delegator_sqrt_pots` | Delegator pots grow with the square root of power | -0.4M | -0.5M | -1.0M | -2.8M | -9.6M |  |
| 229 | `pledge_contest` | The largest 100 compete with their pledge | -0.9M | -0.5M | -2.3M | -8.0M | -19.7M |  |
| 241 | `sqrt` | Pay by the square root of voting power | -0.6M | -1.5M | -5.1M | -11.6M | -25.0M |  |
| 248 | `top_haircut` | Pay the largest DReps at a quarter of the rate | -0.7M | -2.0M | -5.8M | -12.7M | -26.6M |  |
| 252 | `equal` | Pay every DRep that votes the same | -0.9M | -2.6M | -8.4M | -19.1M | -41.1M |  |
| 253 | `rationale_bonus` | Pay more for votes with a published rationale | -0.9M | -1.8M | -5.5M | -11.9M | -25.8M |  |
| 254 | `small_drep_floor` | Pay only DReps with some following | -0.9M | -1.8M | -5.5M | -12.2M | -25.8M |  |
| 270 | `delegator_passthrough_sqrt` | Each DRep shares its pay with its delegators | -1.3M | -2.3M | -6.0M | -12.4M | -25.0M |  |
| 286 | `delegator_count_sqrt` | Pay by the number of delegators | -1.6M | -3.1M | -8.3M | -17.6M | -36.3M |  |
| 290 | `top_m_proportional` | Pay the largest 100 by voting power | -1.7M | -2.8M | -6.1M | -11.8M | -23.5M |  |
| 291 | `equal_plus_power` | Half the money split equally and half by power | -1.7M | -3.2M | -7.9M | -16.0M | -33.0M |  |
| 292 | `delegators_first` | Most of the money to delegators | -1.7M | -3.2M | -6.7M | -13.0M | -24.6M |  |
| 296 | `proportional` | Pay by voting power | -1.8M | -2.8M | -6.1M | -11.7M | -23.4M |  |
| 301 | `pledge_soft_cap` | Count voting power only up to 1000 times the DRep's pledge | -1.8M | -2.9M | -6.1M | -11.8M | -23.6M |  |
| 303 | `delegator_flat` | Pay delegators one yield per ADA through every voting DRep | -1.8M | -3.0M | -6.7M | -12.6M | -24.0M |  |
| 319 | `threshold_k` | Pay only DReps holding 1% of voting power | -2.1M | -3.7M | -7.4M | -13.6M | -25.9M |  |
| 354 | `threshold_k_proportional` | Pay only DReps holding 1% of voting power | -3.2M | -4.6M | -8.6M | -14.9M | -27.2M |  |
| 545 | `pledge_hard_cap` | Cap voting power itself at 1000 times pledge (hard fork) | -16.6M | -18.0M | -21.5M | -27.7M | -39.7M |  |

## What the gains rest on

Net benefit of the 15 leading designs with only one reaction switched on at its central strength (DReps voting more, delegators chasing yield, DReps turning pay into reach, DReps adding pledge), beside all four together. A design whose gains rest on one reaction is only as sure as that reaction (10 seeds each).

| design | `voting_only` | `yield_only` | `reinvest_only` | `pledge_only` | `central` |
|---|---|---|---|---|---|
| `pay_at_least_10m` | -9.8M | -1.3M | -9.8M | -8.9M | +7.4M |
| `by_pledge_skip30_d80_not70_10m` | -9.8M | -1.1M | -9.9M | -8.8M | +7.3M |
| `rationale_10m` | -9.6M | -1.1M | -9.7M | -8.8M | +7.2M |
| `skip_by_share_10m` | -10.3M | -1.5M | -9.6M | -8.8M | +7.0M |
| `by_pledge_skip30_d80_not70_20m` | -19.9M | -3.0M | -19.6M | -19.0M | +8.8M |
| `pay_at_least_20m` | -19.9M | -2.9M | -19.5M | -19.1M | +8.7M |
| `skip_by_share_20m` | -19.9M | -1.3M | -19.8M | -19.0M | +8.7M |
| `rationale_20m` | -19.8M | -3.0M | -19.2M | -19.0M | +8.6M |
| `by_pledge_skip30_next100_d80_not70_10m` | -9.9M | -1.4M | -9.9M | -8.8M | +6.5M |
| `pledge_twice_10m` | -9.9M | -1.5M | -9.5M | -9.2M | +6.3M |
| `pledge_held_20m` | -19.9M | -3.4M | -19.4M | -19.0M | +8.3M |
| `pledge_twice_20m` | -19.7M | -1.7M | -19.7M | -19.4M | +8.2M |
| `counted_cap_10m` | -9.8M | -1.1M | -9.9M | -8.9M | +6.0M |
| `by_pledge_skip30_d50_not70_5m` | -4.6M | -3.3M | -4.5M | -3.7M | +4.4M |
| `pledge_held_10m` | -9.8M | -1.9M | -9.7M | -9.0M | +5.4M |

## Stress tests

Net benefit of the 15 leading designs, ADA a year, when one thing about the world is changed: `central_whale` (central reactions): a newcomer with 100M ADA wanting 5% a year; `central_whale_idle` (central reactions): a newcomer with 100M ADA wanting 1% a year; `central_whale_split` (central reactions): a newcomer with 100M ADA wanting 1% a year, as up to 20 DReps; `central_whale_stays` (central reactions): a newcomer with 100M ADA wanting 1% a year, as up to 20 DReps, expecting 73 more epochs of pay after; `central_poor` (central reactions): DReps can pledge up to 2× their holdings; `central_rich` (central reactions): DReps can pledge up to 7× their holdings; `low_whale_split` (low reactions): a newcomer with 100M ADA wanting 1% a year, as up to 20 DReps. In brackets: the newcomer's share of all that is paid.

| design | `central_whale` | `central_whale_idle` | `central_whale_split` | `central_whale_stays` | `central_poor` | `central_rich` | `low_whale_split` |
|---|---|---|---|---|---|---|---|
| `pay_at_least_10m` | +6.8M (3%) | +6.4M (3%) | -0.0M (29%) | -0.0M (29%) | +5.3M | +8.9M | -1.2M (54%) |
| `by_pledge_skip30_d80_not70_10m` | +6.8M (3%) | +6.4M (3%) | -0.0M (29%) | -0.0M (29%) | +5.3M | +8.9M | -1.2M (54%) |
| `rationale_10m` | +6.5M (4%) | +6.9M (4%) | -1.8M (29%) | -1.8M (29%) | +5.4M | +7.9M | -0.8M (56%) |
| `skip_by_share_10m` | +7.9M (2%) | +7.7M (3%) | -0.0M (28%) | -0.0M (28%) | +5.8M | +8.3M | -1.1M (53%) |
| `by_pledge_skip30_d80_not70_20m` | +9.8M (2%) | +9.8M (2%) | -2.2M (20%) | -2.2M (20%) | +10.6M | +12.2M | -11.0M (33%) |
| `pay_at_least_20m` | +9.8M (2%) | +9.8M (2%) | -2.2M (20%) | -2.2M (20%) | +10.6M | +12.2M | -11.0M (33%) |
| `skip_by_share_20m` | +9.3M (1%) | +9.3M (1%) | -1.2M (17%) | -1.2M (17%) | +9.9M | +12.3M | -11.3M (33%) |
| `rationale_20m` | +9.3M (2%) | +9.3M (2%) | -3.8M (21%) | -3.8M (21%) | +10.3M | +11.1M | -11.8M (34%) |
| `by_pledge_skip30_next100_d80_not70_10m` | +7.3M (2%) | +7.4M (3%) | -0.4M (31%) | -0.4M (31%) | +5.9M | +7.8M | -0.7M (56%) |
| `pledge_twice_10m` | +7.5M (3%) | +7.0M (3%) | -0.8M (30%) | -0.8M (30%) | +4.7M | +7.9M | -1.2M (55%) |
| `pledge_held_20m` | +9.8M (1%) | +8.9M (1%) | -3.8M (20%) | -2.8M (20%) | +8.2M | +10.1M | -7.9M (34%) |
| `pledge_twice_20m` | +8.9M (1%) | +8.8M (1%) | -2.7M (20%) | -2.7M (20%) | +10.0M | +12.3M | -11.4M (35%) |
| `counted_cap_10m` | +7.9M (3%) | +7.9M (3%) | -1.7M (28%) | -1.7M (28%) | +6.1M | +7.3M | -1.2M (55%) |
| `by_pledge_skip30_d50_not70_5m` | +4.6M (9%) | +4.2M (9%) | +4.9M (64%) | +4.9M (64%) | +1.6M | +7.3M | +3.6M (72%) |
| `pledge_held_10m` | +6.5M (2%) | +6.8M (3%) | +3.3M (31%) | +3.0M (30%) | +5.6M | +6.3M | +0.6M (46%) |

## What the leaders do to today's DReps

Exact arithmetic on the current snapshot, no behaviour change. *Outsider's take*: the share of the pay an outsider gets by bringing 1,000,000 ADA and voting on everything, as as many DReps as pays best; the next column is how much of that comes from splitting. *Insider split gain*: the most any existing DRep adds by splitting into 2–20 DReps with its delegators following (an upper bound). *Delegators paid*: delegating accounts paid anything at all, one CIP-159 deposit each. `results/static.csv` has every design.

| design | DReps paid | largest award / epoch | to 10 largest | outsider's take | of which from splitting | insider split gain | delegators paid |
|---|---|---|---|---|---|---|---|
| `pay_at_least_10m` | 79 | 8,822 | 0% | 23% | 0% | 0% | 3,927 |
| `by_pledge_skip30_d80_not70_10m` | 79 | 8,822 | 0% | 23% | 0% | 0% | 3,927 |
| `rationale_10m` | 79 | 7,621 | 0% | 25% | 0% | 0% | 3,927 |
| `skip_by_share_10m` | 79 | 8,822 | 0% | 23% | 0% | 0% | 3,927 |
| `by_pledge_skip30_d80_not70_20m` | 79 | 17,644 | 0% | 23% | 0% | 0% | 3,927 |
| `pay_at_least_20m` | 79 | 17,644 | 0% | 23% | 0% | 0% | 3,927 |
| `skip_by_share_20m` | 79 | 17,644 | 0% | 23% | 0% | 0% | 3,927 |
| `rationale_20m` | 79 | 15,242 | 0% | 25% | 0% | 0% | 3,927 |
| `by_pledge_skip30_next100_d80_not70_10m` | 79 | 8,822 | 0% | 23% | 0% | 0% | 3,927 |
| `pledge_twice_10m` | 79 | 5,375 | 0% | 15% | 0% | 0% | 3,927 |
| `pledge_held_20m` | 79 | 17,644 | 0% | 23% | 0% | 0% | 3,927 |
| `pledge_twice_20m` | 79 | 10,750 | 0% | 15% | 0% | 0% | 3,927 |
| `counted_cap_10m` | 79 | 8,822 | 0% | 23% | 0% | 0% | 3,927 |
| `by_pledge_skip30_d50_not70_5m` | 79 | 11,028 | 0% | 22% | 0% | 0% | 3,927 |
| `pledge_held_10m` | 79 | 8,822 | 0% | 23% | 0% | 0% | 3,927 |

## How to read this

- The unpaid world is fitted to chain history and tested on held-out epochs. How people react to money is **assumed**: four reactions, each at low, central and high strength. A result that holds only in `high` is a hope, not a finding.
- Cost and the gain from splitting are exact for a given formula. The other axes are conditional on the assumed reactions.
- Pledge comes from accounts linked to a DRep on chain (the funder of its registration, its declared payment address). That misses ADA the DRep holds elsewhere and can count ADA that is not the DRep's. A real programme needs signed declarations.
- A hard cap on voting power is simulated mechanically: delegators of a capped DRep are not modelled as moving away, so its cost in participation is an upper bound.
- Differences smaller than their ± are not differences.
- Only real-world data can measure the reactions. `METHODS.md` describes how a programme could be set up to measure them.
