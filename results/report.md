# RSS-Gov results

Chain data to epoch 673. Every rule runs at 1M, 2M, 5M, 10M, 20M ADA a year for 73 epochs. Regenerate with `rss-gov all`; method in `METHODS.md`. Interactive: `site/index.html` in this folder.

## The chain today

- 837 DReps hold voting power; 20 of them hold two thirds of it (effective number 29.7).
- 5.45B ADA is delegated to DReps, 10.60B to always-abstain and 0.12B to always-no-confidence.
- 162 governance actions have closed; 30,815 DRep ballots.
- Accounts that funded a DRep's registration or that it declares as its payment address hold 46.1M ADA in total, for 728 of 837 DReps. That backs **0.85%** of DRep voting power: the average vote is cast with about 118 times the voter's pledge.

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

The model was fitted on what was known at 8 past dates (epochs 605–633; at most 80 epochs of history each) and each time forecast the next 40 epochs (40 runs). **The typical error is within its limit on every measure.** No DRep has been paid on mainnet, so this tests the model without rewards. How people react to pay cannot be tested yet: it is assumed, at three strengths.

| measure | typical error | if nothing changed | limit | result | average error | inside 95% of runs | newest forecast |
|---|---|---|---|---|---|---|---|
| tau67 | 0.049 | 0.074 | 0.150 | pass | +0.026 | 6 of 8 | +0.144 |
| effective_n | 0.027 | 0.024 | 0.150 | pass | +0.003 | 8 of 8 | +0.008 |
| drep_power | 0.081 | 0.090 | 0.100 | pass | +0.081 | 6 of 8 | +0.066 |
| abstain | 0.025 | 0.149 | 0.100 | pass | -0.025 | 8 of 8 | -0.037 |
| dreps | 0.025 | 0.023 | 0.100 | pass | +0.012 | 6 of 8 | +0.082 |
| turnover | 0.190 | 0.276 | 0.500 | pass | +0.134 | 5 of 8 | -0.084 |
| turnout | 0.031 | 0.023 | 0.050 | pass | -0.019 | 8 of 8 | +0.049 |
| supported_ratified | 0.058 | 0.103 | 0.150 | pass | -0.040 | 8 of 8 | +0.071 |
| ballots | 0.121 | 0.139 | 0.200 | pass | -0.046 | 5 of 8 | +0.301 |

Errors are relative, except turnout and supported_ratified (in shares). `if nothing changed` is the typical error of forecasting that each measure stays as it was. The chart is the newest forecast.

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

521 designs, 403 with a big loss if weak; the top 25:

| rank | design | idea | `central` | `low` | `high` | big loss if weak | first 36 epochs | tied for first | behind the best | pays off from | first, values ±50% | needs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `by_power_skip30_1m` |  | +2.8M ± 0.3M | +0.6M | +7.0M |  | +1.1M |  | 17.9M | 0.40× | 25% | CIP-159 |
| 2 | `by_pledge_skip30_2m` |  | +2.6M ± 0.4M | -1.5M | +15.9M | yes | +0.4M | yes | 9.0M | 0.53× | 5% | CIP-159 |
| 3 | `by_pledge_skip30_1m` |  | +2.6M ± 0.4M | -0.2M | +11.1M |  | +1.1M | yes | 13.8M | 0.36× | 4% | CIP-159 |
| 4 | `proposer_fee_fee_10k` | Pay from a fee on each governance action instead (hard fork) | +2.6M ± 0.3M | +0.5M | +8.6M |  | +1.5M | yes | 16.4M | 0.17× | 19% | another hard fork |
| 5 | `by_pledge_skip30_d50_not70_5m` |  | +2.5M ± 0.4M | -4.5M | +20.7M | yes | -1.3M | yes | 5.3M | 0.74× | 19% | CIP-159 |
| 6 | `by_power_skip30_2m` |  | +2.5M ± 0.4M | -0.4M | +7.7M |  | +0.2M | yes | 17.3M | 0.60× | 4% | CIP-159 |
| 7 | `by_pledge_skip30_L2_1m` |  | +2.3M ± 0.4M | -0.4M | +10.8M |  | +0.9M |  | 14.2M | 0.40× | 0% | CIP-159 |
| 8 | `by_power_skip30_d50_not70_1m` |  | +2.2M ± 0.3M | +0.3M | +6.2M |  | +0.7M |  | 18.8M | 0.44× | 0% | CIP-159 |
| 9 | `by_pledge_skip30_d50_not70_2m` |  | +2.2M ± 0.4M | -1.2M | +12.4M |  | +0.2M |  | 12.5M | 0.56× | 0% | CIP-159 |
| 10 | `by_pledge_skip30_L2_2m` |  | +2.2M ± 0.4M | -1.8M | +14.3M | yes | +0.2M |  | 10.7M | 0.58× | 0% | CIP-159 |
| 11 | `middle_out_1m` | Skip the largest and pay the next ones the same | +2.1M ± 0.4M | +0.8M | +5.2M |  | +1.1M |  | 19.8M | 0.42× | 1% | CIP-159 |
| 12 | `equally_skip30_next100_1m` |  | +2.1M ± 0.3M | +0.5M | +6.3M |  | +0.4M |  | 18.7M | 0.47× | 0% | CIP-159 |
| 13 | `by_power_skip30_d50_not70_2m` |  | +2.1M ± 0.3M | -0.7M | +7.7M |  | +0.1M |  | 17.3M | 0.62× | 0% | CIP-159 |
| 14 | `min_pledge_5m` | A minimum pledge to be paid | +2.1M ± 0.4M | -4.1M | +14.0M | yes | -0.8M |  | 11.0M | 0.75× | 0% | CIP-159 |
| 15 | `equally_skip30_next100_2m` |  | +2.1M ± 0.4M | -0.8M | +8.0M |  | -0.5M |  | 17.0M | 0.64× | 0% | CIP-159 |
| 16 | `by_pledge_skip30_d50_not70_L2_2m` |  | +1.9M ± 0.4M | -1.6M | +12.3M | yes | +0.1M |  | 12.6M | 0.60× | 0% | CIP-159 |
| 17 | `by_pledge_skip30_d50_not70_L2_5m` |  | +1.9M ± 0.4M | -4.5M | +19.1M | yes | -1.7M |  | 5.9M | 0.79× | 0% | CIP-159 |
| 18 | `equally_skip10_next100_1m` |  | +1.9M ± 0.3M | +0.3M | +4.8M |  | +0.8M |  | 20.1M | 0.48× | 0% | CIP-159 |
| 19 | `by_pledge_skip30_d50_not70_1m` |  | +1.8M ± 0.3M | -0.1M | +7.5M |  | +0.6M |  | 17.4M | 0.44× | 0% | CIP-159 |
| 20 | `by_power_skip30_d50_1m` |  | +1.8M ± 0.4M | +0.1M | +5.5M |  | +0.4M |  | 19.5M | 0.51× | 0% | CIP-159 |
| 21 | `by_pledge_skip10_1m` |  | +1.8M ± 0.4M | -0.4M | +6.3M |  | +1.1M |  | 18.7M | 0.45× | 0% | CIP-159 |
| 22 | `by_power_skip30_d50_2m` |  | +1.7M ± 0.4M | -0.8M | +6.8M |  | -0.2M |  | 18.2M | 0.68× | 0% | CIP-159 |
| 23 | `by_pledge_skip30_d50_2m` |  | +1.7M ± 0.3M | -1.3M | +11.4M |  | -0.0M |  | 13.6M | 0.63× | 0% | CIP-159 |
| 24 | `proposer_fee_fee_5k` | Pay from a fee on each governance action instead (hard fork) | +1.7M ± 0.3M | +0.1M | +5.4M |  | +1.0M |  | 19.6M | 0.18× | 0% | another hard fork |
| 25 | `middle_out_2m` | Skip the largest and pay the next ones the same | +1.7M ± 0.4M | -0.5M | +5.7M |  | +0.3M |  | 19.3M | 0.64× | 0% | CIP-159 |
| 144 | paying nothing |  | +0.0M ± 0.0M | +0.0M | +0.0M |  | +0.0M |  | 25.0M |  | 0% |  |

## Every idea at every budget

Net benefit with the `central` reactions, ADA a year, of each idea tried so far, each proposal, the ten best rules of the grid and the grid rules the ideas change, at each budget; a rule paid by a proposer fee runs at each fee instead. *Best rank*: the rank of its best budget in the ranking above. An idea that leads nowhere stays here, so its trade-offs can be seen.

| best rank | rule | idea | 1M a year | 2M a year | 5M a year | 10M a year | 20M a year | proposer fee, per action |
|---|---|---|---|---|---|---|---|---|
| 1 | `by_power_skip30` | grid | +2.8M | +2.5M | -1.1M | -8.5M | -25.4M |  |
| 2 | `by_pledge_skip30` | grid | +2.6M | +2.6M | -0.4M | -6.1M | -19.1M |  |
| 4 | `proposer_fee` | Pay from a fee on each governance action instead (hard fork) |  |  |  |  |  | 1K +0.7M · 5K +1.7M · 10K +2.6M |
| 5 | `by_pledge_skip30_d50_not70` | grid | +1.8M | +2.2M | +2.5M | +0.8M | -5.6M |  |
| 7 | `by_pledge_skip30_L2` | grid | +2.3M | +2.2M | -0.5M | -6.6M | -19.9M |  |
| 8 | `by_power_skip30_d50_not70` | grid | +2.2M | +2.1M | +0.7M | -3.3M | -13.7M |  |
| 11 | `middle_out` | Skip the largest and pay the next ones the same | +2.1M | +1.7M | -1.1M | -7.6M | -21.7M |  |
| 12 | `equally_skip30_next100` | grid | +2.1M | +2.1M | -1.0M | -8.1M | -24.4M |  |
| 14 | `min_pledge` | A minimum pledge to be paid | +1.2M | +1.5M | +2.1M | +0.5M | -4.7M |  |
| 16 | `by_pledge_skip30_d50_not70_L2` | grid | +1.7M | +1.9M | +1.9M | +0.2M | -6.5M |  |
| 18 | `equally_skip10_next100` | grid | +1.9M | +1.3M | -2.2M | -10.0M | -27.0M |  |
| 20 | `by_power_skip30_d50` | grid | +1.8M | +1.7M | -1.3M | -7.0M | -21.2M |  |
| 21 | `by_pledge_skip10` | grid | +1.8M | +1.6M | -0.8M | -6.9M | -20.6M |  |
| 31 | `by_pledge_skip30_d80_not70` | grid | +0.7M | +0.8M | +1.6M | +1.1M | -4.4M |  |
| 41 | `rationale` | Votes with a published rationale count double | +0.9M | +1.0M | +1.2M | +0.9M | -4.8M |  |
| 49 | `counted_cap` | Count at most 5M ADA of any DRep's voting power | +0.6M | +0.7M | +1.0M | +0.1M | -6.4M |  |
| 55 | `top_100_gated` | Pay the largest 100 that vote often the same | +0.9M | -0.1M | -4.4M | -12.3M | -29.0M |  |
| 67 | `top_m_equal` | Pay the largest 100 the same | +0.8M | +0.0M | -3.4M | -10.2M | -24.4M |  |
| 69 | `proposer_fee_delegators` | Pay DReps and delegators from a fee on each governance action (hard fork) |  |  |  |  |  | 1K +0.1M · 5K +0.5M · 10K +0.7M |
| 82 | `skipped_paid_quarter` | Pay the skipped DReps at a quarter of the rate | +0.6M | +0.3M | -1.7M | -4.2M | -12.0M |  |
| 85 | `min_delegators` | Pay only DReps with at least 10 delegators | +0.5M | +0.3M | -0.4M | -3.5M | -12.7M |  |
| 90 | `pledge_held` | Pledge counts only once held for three months | +0.5M | +0.5M | +0.4M | -0.3M | -5.6M |  |
| 92 | `capped` | Count at most 20M ADA of any DRep's voting power | +0.5M | -0.5M | -4.1M | -10.9M | -25.8M |  |
| 93 | `delegator_even_yield` | One yield per ADA for delegators | +0.5M | +0.4M | +0.1M | -2.2M | -10.1M |  |
| 95 | `delegator_sqrt_pots` | Delegator pots grow with the square root of power | +0.4M | +0.1M | -0.1M | -2.3M | -11.2M |  |
| 108 | `delegator_yield_cap` | No DRep's delegators earn more than twice the even yield | +0.3M | -0.3M | -1.8M | -5.2M | -15.9M |  |
| 110 | `pot_grows_with_pledge` | The pot grows with the pledge behind paid votes | +0.2M | +0.2M | +0.2M | +0.2M | +0.2M |  |
| 115 | `exclude_k_pay_n` | A fixed amount per vote for the next ranks down | +0.2M | +0.2M | +0.2M | +0.2M | +0.2M |  |
| 132 | `no_vote_minimum` | No minimum vote rate | +0.1M | +0.1M | -0.2M | -0.8M | -5.6M |  |
| 166 | `pledge_soft_cap` | Count voting power only up to L times the DRep's pledge | -0.7M | -0.5M | -1.4M | -6.4M | -17.5M |  |
| 179 | `top_haircut` | Pay the largest DReps at a quarter of the rate | -0.6M | -1.8M | -5.4M | -12.1M | -26.0M |  |
| 181 | `equal` | Pay every DRep that votes the same | -0.7M | -2.0M | -8.0M | -18.7M | -41.2M |  |
| 196 | `small_drep_floor` | Pay only DReps with some following | -1.0M | -2.1M | -5.9M | -13.3M | -28.7M |  |
| 200 | `sqrt` | Pay by the square root of voting power | -1.1M | -2.4M | -7.1M | -15.8M | -34.2M |  |
| 214 | `threshold_k` | Pay only DReps holding 1% of voting power | -1.3M | -2.0M | -3.1M | -5.0M | -8.3M |  |
| 224 | `equal_plus_power` | Half the money split equally and half by power | -1.6M | -3.0M | -7.4M | -15.7M | -32.8M |  |
| 226 | `delegator_count_sqrt` | Pay by the number of delegators | -1.7M | -3.4M | -9.4M | -19.8M | -42.0M |  |
| 230 | `delegators_first` | Most of the money to delegators | -1.8M | -3.2M | -6.8M | -12.6M | -24.1M |  |
| 234 | `top_m_proportional` | Pay the largest 100 by voting power | -1.9M | -3.0M | -6.0M | -11.5M | -23.0M |  |
| 236 | `proportional` | Pay by voting power | -2.0M | -2.9M | -5.9M | -11.4M | -22.8M |  |
| 295 | `threshold_k_proportional` | Pay only DReps holding 1% of voting power | -3.6M | -4.9M | -9.0M | -15.1M | -27.3M |  |
| 471 | `pledge_hard_cap` | Cap voting power itself at 1000 times pledge (hard fork) | -21.7M | -23.0M | -26.5M | -32.4M | -44.2M |  |

## What the gains rest on

Net benefit of the 15 leading designs with only one reaction switched on at its central strength (DReps voting more, delegators chasing yield, DReps turning pay into reach, DReps adding pledge), beside all four together. A design whose gains rest on one reaction is only as sure as that reaction. Every column is on the same 10 seeds, so the last differs a little from the ranking.

| design | `voting_only` | `yield_only` | `reinvest_only` | `pledge_only` | `central` |
|---|---|---|---|---|---|
| `by_power_skip30_1m` | +1.8M | -1.9M | +0.0M | -1.9M | +2.9M |
| `by_pledge_skip30_2m` | -1.7M | -3.0M | -1.9M | -1.4M | +2.7M |
| `by_pledge_skip30_1m` | -0.3M | -1.5M | -1.0M | +0.1M | +2.3M |
| `proposer_fee_fee_10k` | +0.4M | -0.3M | +0.2M | +0.6M | +2.4M |
| `by_pledge_skip30_d50_not70_5m` | -5.9M | -5.2M | -5.7M | -5.7M | +2.3M |
| `by_power_skip30_2m` | +0.4M | -3.7M | -1.1M | -3.7M | +3.1M |
| `by_pledge_skip30_L2_1m` | -1.0M | -1.5M | -0.3M | -0.1M | +2.4M |
| `by_power_skip30_d50_not70_1m` | +0.8M | -0.7M | -0.3M | -1.7M | +3.2M |
| `by_pledge_skip30_d50_not70_2m` | -1.7M | -2.2M | -2.4M | -1.3M | +2.4M |
| `by_pledge_skip30_L2_2m` | -2.0M | -3.0M | -2.0M | -1.6M | +2.4M |
| `middle_out_1m` | +1.6M | -1.5M | -0.5M | -1.5M | +3.2M |
| `equally_skip30_next100_1m` | +0.6M | -1.8M | -0.4M | -1.8M | +2.6M |
| `by_power_skip30_d50_not70_2m` | +0.1M | -2.1M | -1.6M | -3.5M | +2.3M |
| `min_pledge_5m` | -4.6M | -4.5M | -6.6M | -4.1M | +2.0M |
| `equally_skip30_next100_2m` | -0.4M | -3.7M | -1.7M | -3.7M | +2.6M |

## Stress tests

Net benefit of the 15 leading designs, ADA a year, when one thing about the world is changed. None of it moves the ranking. In brackets: a newcomer's share of all that is paid; the ADA it pledges counts as skin in the game like any DRep's, since its value rides on how the newcomer votes. Columns of one table are on the same seeds; with so few, small differences can be luck.

On 20 seeds:

- `central_abstainers_stay` (`central` reactions): Always-abstain holders move no sooner because DReps pay.
- `central_size_pull` (`central` reactions): Delegators favour large DReps more (exponent 1.00, not 0.72).

| design | `central` | `central_abstainers_stay` | `central_size_pull` |
|---|---|---|---|
| `by_power_skip30_1m` | +2.5M | +2.5M | +1.7M |
| `by_pledge_skip30_2m` | +1.9M | +1.9M | +1.0M |
| `by_pledge_skip30_1m` | +2.2M | +2.2M | +1.1M |
| `proposer_fee_fee_10k` | +2.5M | +2.5M | +1.9M |
| `by_pledge_skip30_d50_not70_5m` | +2.4M | +1.0M | -1.1M |
| `by_power_skip30_2m` | +2.5M | +2.5M | +1.3M |
| `by_pledge_skip30_L2_1m` | +2.1M | +2.1M | +1.2M |
| `by_power_skip30_d50_not70_1m` | +2.5M | +2.1M | +0.9M |
| `by_pledge_skip30_d50_not70_2m` | +2.2M | +1.5M | +0.2M |
| `by_pledge_skip30_L2_2m` | +2.0M | +2.0M | +1.2M |
| `middle_out_1m` | +2.5M | +2.5M | +2.4M |
| `equally_skip30_next100_1m` | +2.4M | +2.4M | +0.9M |
| `by_power_skip30_d50_not70_2m` | +2.1M | +1.5M | +0.8M |
| `min_pledge_5m` | +1.6M | +0.2M | -0.8M |
| `equally_skip30_next100_2m` | +2.0M | +2.0M | -0.2M |

On 10 seeds:

- `central_whale` (`central` reactions): A newcomer with 100M ADA that wants 5% a year.
- `central_whale_split` (`central` reactions): A newcomer with 100M ADA that wants 1% a year, as up to 20 DReps, expecting 73 more epochs of pay after the programme.
- `central_poor` (`central` reactions): DReps can pledge up to 2× what they hold, only what can be traced.
- `central_rich` (`central` reactions): DReps can pledge up to 7× what they hold, at least 1.0% of their voting power.

| design | `central` | `central_whale` | `central_whale_split` | `central_poor` | `central_rich` |
|---|---|---|---|---|---|
| `by_power_skip30_1m` | +2.9M | +2.9M (0%) | +2.9M (0%) | +2.9M | +2.9M |
| `by_pledge_skip30_2m` | +2.7M | +3.1M (34%) | +4.2M (71%) | -0.2M | +5.9M |
| `by_pledge_skip30_1m` | +2.3M | +1.9M (24%) | +2.7M (67%) | +0.6M | +4.0M |
| `proposer_fee_fee_10k` | +2.4M | +2.5M (5%) | +3.4M (52%) | +1.5M | +3.5M |
| `by_pledge_skip30_d50_not70_5m` | +2.3M | +3.2M (7%) | +2.3M (63%) | -0.8M | +6.4M |
| `by_power_skip30_2m` | +3.1M | +3.1M (0%) | +3.1M (0%) | +3.1M | +3.1M |
| `by_pledge_skip30_L2_1m` | +2.4M | +2.0M (14%) | +2.7M (57%) | +0.5M | +3.8M |
| `by_power_skip30_d50_not70_1m` | +3.2M | +3.2M (0%) | +3.2M (0%) | +3.2M | +3.2M |
| `by_pledge_skip30_d50_not70_2m` | +2.4M | +1.6M (18%) | +3.7M (63%) | +1.0M | +3.7M |
| `by_pledge_skip30_L2_2m` | +2.4M | +2.5M (34%) | +3.7M (65%) | -0.5M | +6.4M |
| `middle_out_1m` | +3.2M | +3.2M (0%) | +3.2M (0%) | +3.2M | +3.2M |
| `equally_skip30_next100_1m` | +2.6M | +2.0M (1%) | +2.1M (22%) | +2.6M | +2.6M |
| `by_power_skip30_d50_not70_2m` | +2.3M | +2.3M (0%) | +2.5M (0%) | +2.3M | +2.3M |
| `min_pledge_5m` | +2.0M | +3.5M (5%) | +4.1M (51%) | -0.7M | +3.1M |
| `equally_skip30_next100_2m` | +2.6M | +2.5M (1%) | +3.2M (20%) | +2.6M | +2.6M |

## What the leaders do to today's DReps

Exact arithmetic on the current snapshot, no behaviour change. *To 10 best paid*: their share of the DReps' pay. *Outsider's take*: the most of the pay an outsider could take with 89M ADA of its own, as much as the largest account holds, as one DRep or as several; the next column is how much of that comes from being several. *Insider split gain*: the most any existing DRep adds by splitting into 2–20 DReps with its delegators and traced pledge following. *Delegators paid*: delegating accounts paid anything at all, one CIP-159 deposit each. `results/static.csv` has every design.

| design | DReps paid | largest award / epoch | to 10 best paid | outsider's take | of which from splitting | insider split gain | delegators paid |
|---|---|---|---|---|---|---|---|
| `by_power_skip30_1m` | 83 | 1,026 | 56% | 17% | 9% | 54% |  |
| `by_pledge_skip30_2m` | 77 | 6,784 | 91% | 98% | 2% | 24% |  |
| `by_pledge_skip30_1m` | 77 | 3,392 | 91% | 98% | 2% | 24% |  |
| `proposer_fee_fee_10k` | 77 | 1,424 | 91% | 98% | 2% | 24% |  |
| `by_pledge_skip30_d50_not70_5m` | 77 | 8,481 | 91% | 98% | 6% | 20% | 3,222 |
| `by_power_skip30_2m` | 83 | 2,052 | 56% | 17% | 9% | 54% |  |
| `by_pledge_skip30_L2_1m` | 77 | 3,581 | 90% | 97% | 4% | 25% |  |
| `by_power_skip30_d50_not70_1m` | 83 | 513 | 56% | 33% | 28% | 45% | 3,161 |
| `by_pledge_skip30_d50_not70_2m` | 77 | 3,392 | 91% | 98% | 6% | 20% | 3,222 |
| `by_pledge_skip30_L2_2m` | 77 | 7,162 | 90% | 97% | 4% | 25% |  |
| `middle_out_1m` | 100 | 201 | 15% | 26% | 25% | 27% |  |
| `equally_skip30_next100_1m` | 83 | 175 | 13% | 54% | 52% | 21% |  |
| `by_power_skip30_d50_not70_2m` | 83 | 1,026 | 56% | 33% | 28% | 45% | 3,161 |
| `min_pledge_5m` | 21 | 2,319 | 89% | 98% | 1% | 4% | 13,054 |
| `equally_skip30_next100_2m` | 83 | 349 | 13% | 54% | 52% | 21% |  |

## How to read this

- The unpaid world is fitted to chain history and tested on held-out epochs. How people react to money is **assumed**: four reactions, each at low, central and high strength. A result that holds only in `high` is a hope, not a finding.
- Cost and the gain from splitting are exact for a given formula. The other axes are conditional on the assumed reactions.
- Pledge comes from accounts linked to a DRep on chain (the funder of its registration, its declared payment address). That misses ADA the DRep holds elsewhere and can count ADA that is not the DRep's. A real programme needs signed declarations.
- A hard cap on voting power is simulated mechanically: delegators of a capped DRep are not modelled as moving away, so its cost in participation is an upper bound.
- Differences smaller than their ± are not differences.
- Only real-world data can measure the reactions. `METHODS.md` describes how a programme could be set up to measure them.
