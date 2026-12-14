# RSS-Gov results

Method R23.1 · Epoch 673 · 73 epochs per run. Treasury rules have annual ceilings of 1M, 2M, 5M, 10M, 20M ADA. Fee rules use a charge per action. Simulated expense includes delivery and may differ from available funding. See [the method](../METHODS.md) and [interactive results](site/index.html).

## The chain today

- 837 DReps hold voting power; 20 of them hold over 67% of it (effective number 29.7).
- 5.45B ADA is delegated to DReps, 10.60B to always-abstain and 0.12B to always-no-confidence.
- 162 governance actions have closed; 30,815 DRep ballots.
- Accounts that funded a DRep's registration or that it declares as its payment address hold 46.1M ADA in total, for 728 of 837 DReps. That backs **0.85%** of DRep voting power: the average vote is cast with about 118 times the voter's pledge.

## How designs are compared

Every design starts from the same chain snapshot, runs on the same random seeds, and pays only for explicit votes (Yes, No and Abstain count alike). Each is measured on five axes and ranked by one score, its net benefit.

| family | measure | better | meaningful change | what the number rests on | how a real programme would show it |
|---|---|---|---|---|---|
| Participation | Delegated ADA casting an explicit vote | higher | 1 points | simulated; rests on the voting and yield responses | on chain: votes and delegation each epoch |
| Decentralisation | DReps needed for over 67% of voting power | higher | 1 | simulated; rests on the yield and reinvestment responses | on chain: DRep voting power each epoch |
| Skin in the game | Delegated ADA backed by the DRep's pledge | higher | 0.2 points | starts from accounts linked on chain; changes rest on the pledge response | needs DReps to declare their accounts and sign for them |
| Reward sustainability | Cost per year (ADA), from a budget or from fees | lower | 0.5 M ADA a year | simulated payouts and delivery costs, within the available funding | the programme's own books |
| Sybil resistance | Largest extra group share in tested splits | lower | 2 % of the pay | largest extra group share among the splits tested today | indirectly: new look-alike DReps and delegation splits |

## Does the unpaid model reproduce history?

**Unpaid model meets average limits. Latest ballots 29.46% high and turnout 5.04 percentage points high.**

The unpaid model was reconstructed at 8 past dates (epochs 605–633) and forecast the next 40 epochs (40 runs). **The typical error is within its limit on every measure.** No DRep has been paid on mainnet, so this tests the model without rewards. How people react to pay cannot be tested yet: it is assumed, at three strengths.

| measure | typical error | if nothing changed | limit | result | last three, typical | worst signed error | worst start | mean signed error | inside 95% of runs | newest forecast |
|---|---|---|---|---|---|---|---|---|---|---|
| tau67 | 0.047 | 0.074 | 0.150 | pass | 0.093 | 0.149 | 633 | +0.027 | 6 of 8 | +0.1491 |
| effective_n | 0.026 | 0.024 | 0.150 | pass | 0.024 | -0.054 | 621 | +0.003 | 8 of 8 | +0.0198 |
| drep_power | 0.064 | 0.090 | 0.100 | pass | 0.066 | 0.097 | 613 | +0.064 | 4 of 8 | +0.0658 |
| abstain | 0.068 | 0.149 | 0.100 | pass | 0.072 | -0.084 | 633 | -0.068 | 8 of 8 | -0.0844 |
| dreps | 0.025 | 0.023 | 0.100 | pass | 0.039 | 0.079 | 633 | +0.007 | 6 of 8 | +0.0788 |
| turnover | 0.181 | 0.276 | 0.500 | pass | 0.081 | 0.488 | 605 | +0.120 | 5 of 8 | -0.0759 |
| turnout | 0.038 | 0.023 | 0.050 | pass | 0.036 | -0.062 | 621 | -0.026 | 7 of 8 | +0.0504 (over limit) |
| supported_ratified | 0.067 | 0.103 | 0.150 | pass | 0.067 | -0.126 | 621 | -0.041 | 8 of 8 | +0.1026 |
| ballots | 0.147 | 0.139 | 0.200 | pass | 0.164 | 0.295 | 633 | -0.073 | 4 of 8 | +0.2946 (over limit) |

Errors are relative, except turnout and supported_ratified (in shares). `if nothing changed` is the typical error of forecasting that each measure stays as it was. The chart is the newest forecast. The windows overlap and model choices drew on this history. Reconstruction uses today's account mix. Voting decay uses the full available history at each origin.

### Participation, second-half concentration and ballot eligibility

These do not affect the pass. Participation is a share of all delegated ADA casting explicit votes. Observations exclude stranded balances the model can retain. The second-half concentration error is relative. Historical ballots require positive closing power. The final row counts simulated ballots excluded by that convention. Positive errors mean overprediction.

| measure | typical error | no change | latest observed | latest simulated | latest error |
|---|---|---|---|---|---|
| Participation | 0.011 | 0.027 | 0.276 | 0.306 | 0.030 |
| DReps over 67%, second half | 0.081 | 0.095 | 20.450 | 24.471 | 0.197 |
| Zero-power ballots per action | 0.864 | 0.000 | 0.000 | 1.397 | 1.397 |

![validation](figures/validation.png)

## How much delegators chase yield: stake pools

The same accounts choose stake pools, which have paid a yield for years. A sample of 11,995 accounts that delegate to DReps (or abstain), followed from epoch 473 to 673: 6,741 moves between pools. *Choice*: a conditional logit of the pool chosen on its expected yield to delegators and its stake (log-weight per point a year, the model's unit); *competitive* keeps only pools paying at least a point, *realised* uses the last 18 epochs' actual return. *Leaving*: how much faster an account leaves a pool per point it pays below the average. 95% intervals resample whole accounts.

| measure | moves or account-epochs | per point of yield a year |
|---|---|---|
| choice of pool (all, expected) | 6,428 | 0.66 (0.46 to 0.81) |
| choice of pool (all, competitive) | 5,655 | 1.72 (0.52 to 3.78) |
| choice of pool (all, realised) | 6,270 | 0.55 (0.40 to 0.77) |
| choice of pool (large, expected) | 2,493 | 0.80 (0.67 to 0.94) |
| choice of pool (small, expected) | 3,935 | 0.63 (0.49 to 0.81) |
| leaving a pool (all) | 1,814,409 | 2.74 (2.20 to 3.44) |
| leaving a pool (large) | 583,375 | 0.82 (0.65 to 1.06) |
| leaving a pool (small) | 1,231,034 | 3.10 (2.37 to 5.10) |

The scenarios assume 0.14 (`low`), 0.28 (`central`), 0.56 (`high`) for both. The pools chosen paid 0.3 to 2.8 points a year (10th to 90th percentile): the estimate holds at most within that range. Pools are chosen for yield and DReps mostly for other reasons, so for DReps these are an uncertain stand-in. The scenario settings remain anchored to the epoch 666 estimate. Refreshing the sample does not change them automatically.

## Ranking by net benefit

Official default ordering: `central`, 100 seeds. The matched paid-outreach comparison below uses a separate, common subset of seeds on both sides.

One score per design: what its gains are worth at the values in `config.yaml` (`ranking`), minus cost and a penalty for the extra group share found by splitting into several DReps, in ADA a year, with the `central` reactions, over the programme (73 epochs). *Big loss if weak* marks a design that with the weakest reactions (`low`) loses more than 50% of its yearly cost. A 95% interval touching the threshold is uncertain. The warning has no effect on rank. Values are judgements, not measurements: 1M ADA a year for 1 point of participation, 1.25M for 1 more DRep holding over 67% of the power, 4.5M for 1 point of pledge backing. Each ADA paid from the treasury counts as 1.2 ADA of cost, each ADA from a proposer fee as one (the mark counts every ADA as one); ADA lost to splitting counts 1× on top of the cost. Paying nothing scores 0; ± is the 95% interval over the same seeds for every design.

*First 36 epochs*: the same runs read after their first 36 epochs, what an interim review would see. *Tied for first*: it falls short of the first by no more than the luck of both their runs (their ± combined), so which of the two is better is not known. *Behind the best*: the most it falls short of the best design in any one scenario. *Pays off from*: the share of these values at which its gains cover its cost with the `central` reactions. *First*: how often it ranks first when every value moves by up to 50% either way.

Of 591 designs, 371 show a big loss if weak, 182 are uncertain and 38 clear the threshold. The table shows the first 25 and paying nothing.

| rank | design | idea | `central` | `low` | `high` | big loss if weak | first 36 epochs | tied for first | behind the best | pays off from | first, values ±50% | needs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `by_power_skip30_1m` |  | +2.8M ± 0.3M | +0.6M | +7.0M | no | +1.1M |  | 15.2M | 0.40× | 30% | CIP-159 |
| 2 | `by_pledge_skip30_1m` |  | +2.6M ± 0.4M | -0.2M | +11.1M | no | +1.1M | yes | 11.1M | 0.36× | 4% | CIP-159 |
| 3 | `by_pledge_skip30_2m` |  | +2.6M ± 0.4M | -1.5M | +15.9M | uncertain | +0.4M | yes | 6.3M | 0.53× | 14% | CIP-159 |
| 4 | `proposer_fee_fee_10k` | Pay from a fee on each governance action instead (hard fork) | +2.6M ± 0.3M | +0.5M | +8.6M | no | +1.5M | yes | 13.6M | 0.17× | 19% | another hard fork |
| 5 | `by_power_skip30_2m` |  | +2.5M ± 0.4M | -0.4M | +7.7M | no | +0.2M | yes | 14.5M | 0.60× | 14% | CIP-159 |
| 6 | `by_pledge_skip30_L2_1m` |  | +2.3M ± 0.4M | -0.4M | +10.8M | uncertain | +0.9M |  | 11.4M | 0.40× | 0% | CIP-159 |
| 7 | `by_power_skip30_d50_not70_1m` |  | +2.2M ± 0.3M | +0.3M | +6.2M | no | +0.7M |  | 16.0M | 0.44× | 0% | CIP-159 |
| 8 | `by_pledge_skip30_L2_2m` |  | +2.2M ± 0.4M | -1.8M | +14.3M | uncertain | +0.2M |  | 7.9M | 0.58× | 0% | CIP-159 |
| 9 | `middle_out_1m` | Skip the largest and pay the next ones the same | +2.1M ± 0.4M | +0.8M | +5.2M | no | +1.1M |  | 17.0M | 0.42× | 1% | CIP-159 |
| 10 | `equally_skip30_next100_1m` |  | +2.1M ± 0.3M | +0.5M | +6.3M | no | +0.4M |  | 15.9M | 0.47× | 0% | CIP-159 |
| 11 | `by_power_skip30_d50_not70_2m` |  | +2.1M ± 0.3M | -0.7M | +7.7M | no | +0.1M |  | 14.5M | 0.62× | 0% | CIP-159 |
| 12 | `equally_skip30_next100_2m` |  | +2.1M ± 0.4M | -0.8M | +8.0M | no | -0.5M |  | 14.3M | 0.64× | 0% | CIP-159 |
| 13 | `equally_skip10_next100_1m` |  | +1.9M ± 0.3M | +0.3M | +4.8M | no | +0.8M |  | 17.4M | 0.48× | 0% | CIP-159 |
| 14 | `by_pledge_skip30_d50_not70_2m` |  | +1.8M ± 0.4M | -1.6M | +12.0M | uncertain | -0.2M |  | 10.2M | 0.64× | 0% | CIP-159 |
| 15 | `by_power_skip30_d50_1m` |  | +1.8M ± 0.4M | +0.1M | +5.5M | no | +0.4M |  | 16.7M | 0.51× | 0% | CIP-159 |
| 16 | `by_pledge_skip10_1m` |  | +1.8M ± 0.4M | -0.4M | +6.3M | uncertain | +1.1M |  | 15.9M | 0.45× | 0% | CIP-159 |
| 17 | `by_power_skip30_d50_2m` |  | +1.7M ± 0.4M | -0.8M | +6.8M | no | -0.2M |  | 15.4M | 0.68× | 0% | CIP-159 |
| 18 | `by_pledge_skip30_d50_2m` |  | +1.7M ± 0.3M | -1.3M | +11.4M | uncertain | -0.0M |  | 10.8M | 0.64× | 0% | CIP-159 |
| 19 | `proposer_fee_fee_5k` | Pay from a fee on each governance action instead (hard fork) | +1.7M ± 0.3M | +0.1M | +5.4M | uncertain | +1.0M |  | 16.8M | 0.18× | 0% | another hard fork |
| 20 | `min_pledge_5m` | A minimum pledge to be paid | +1.7M ± 0.4M | -4.5M | +13.6M | yes | -1.2M |  | 8.6M | 0.80× | 0% | CIP-159 |
| 21 | `middle_out_2m` | Skip the largest and pay the next ones the same | +1.7M ± 0.4M | -0.5M | +5.7M | no | +0.3M |  | 16.5M | 0.64× | 0% | CIP-159 |
| 22 | `issue_26_fee_10k` |  | +1.6M ± 0.4M | +0.0M | +4.6M | uncertain | +1.2M |  | 17.6M | 0.27× | 0% | another hard fork |
| 23 | `equally_skip30_next100_d50_not70_1m` |  | +1.6M ± 0.3M | +0.2M | +5.1M | no | +0.2M |  | 17.1M | 0.54× | 0% | CIP-159 |
| 24 | `by_pledge_skip30_d50_1m` |  | +1.6M ± 0.3M | -0.3M | +7.2M | no | +0.4M |  | 15.0M | 0.48× | 0% | CIP-159 |
| 25 | `by_pledge_skip10_2m` |  | +1.6M ± 0.4M | -1.4M | +10.7M | uncertain | +0.6M |  | 11.5M | 0.64× | 5% | CIP-159 |
| 167 | paying nothing |  | +0.0M ± 0.0M | +0.0M | +0.0M | no | +0.0M |  | 22.2M |  | 0% |  |

## Leaders with and without paid outreach

**0 of the top 10 paid designs appear in both groups.** The default ranking assumes awards make a DRep more attractive to people changing delegation. We cannot observe how much DReps would spend or how many people they would reach. Both cases allow movers to prefer active DReps.

The table includes the top ten from either case among 591 paid designs. Both cases use the same 10 complete seeds, paired with unpaid within each case. Scores are in millions of ADA per year. The paired change removes paid outreach within each seed. The official central columns use 100 seeds and give the default ranking. Use only the matched columns to compare the two cases. The results site lets you sort all entries.

| design | matched seeds | central rank | central score | no paid outreach rank | no paid outreach score | paired change, off − on | official central rank | official central score |
|---|---|---|---|---|---|---|---|---|
| `middle_out_1m` | 10 | 1 | +3.24 ± 1.13 | 28 | +1.61 ± 0.81 | -1.63 ± 1.13 | 9 | +2.14 ± 0.38 |
| `by_power_skip30_d50_not70_1m` | 10 | 2 | +3.20 ± 1.02 | 48 | +1.32 ± 1.30 | -1.89 ± 1.50 | 7 | +2.24 ± 0.34 |
| `by_power_skip30_2m` | 10 | 3 | +3.08 ± 0.89 | 178 | +0.36 ± 1.16 | -2.72 ± 1.54 | 5 | +2.50 ± 0.43 |
| `by_power_skip30_1m` | 10 | 4 | +2.86 ± 0.66 | 17 | +1.76 ± 1.42 | -1.10 ± 1.49 | 1 | +2.83 ± 0.34 |
| `by_pledge_skip30_2m` | 10 | 5 | +2.68 ± 1.11 | 112 | +0.71 ± 1.03 | -1.97 ± 1.23 | 3 | +2.60 ± 0.36 |
| `equally_skip30_next100_2m` | 10 | 6 | +2.57 ± 0.89 | 250 | -0.39 ± 1.07 | -2.96 ± 1.49 | 12 | +2.06 ± 0.38 |
| `equally_skip30_next100_1m` | 10 | 7 | +2.56 ± 0.81 | 130 | +0.62 ± 0.96 | -1.95 ± 1.03 | 10 | +2.09 ± 0.34 |
| `equally_skip10_next100_1m` | 10 | 8 | +2.49 ± 1.05 | 42 | +1.39 ± 0.69 | -1.10 ± 1.06 | 13 | +1.93 ± 0.30 |
| `by_power_skip30_d50_1m` | 10 | 9 | +2.40 ± 1.12 | 59 | +1.19 ± 1.07 | -1.21 ± 1.19 | 15 | +1.78 ± 0.36 |
| `equally_skip30_next100_d50_not70_2m` | 10 | 10 | +2.38 ± 1.11 | 97 | +0.82 ± 0.92 | -1.55 ± 1.30 | 28 | +1.57 ± 0.37 |
| `by_pledge_1m` | 10 | 234 | -0.65 ± 0.86 | 1 | +2.70 ± 1.00 | +3.35 ± 0.66 | 240 | -0.98 ± 0.38 |
| `by_pledge_2m` | 10 | 214 | -0.39 ± 0.97 | 2 | +2.69 ± 0.80 | +3.08 ± 0.89 | 224 | -0.70 ± 0.35 |
| `by_pledge_L2_2m` | 10 | 225 | -0.58 ± 1.08 | 3 | +2.57 ± 0.85 | +3.15 ± 1.06 | 226 | -0.72 ± 0.37 |
| `by_pledge_L2_1m` | 10 | 260 | -1.11 ± 1.06 | 4 | +2.55 ± 0.82 | +3.66 ± 0.82 | 244 | -1.03 ± 0.36 |
| `issue_13_fee_10k` | 10 | 157 | +0.31 ± 1.22 | 5 | +2.51 ± 1.12 | +2.20 ± 0.81 | 176 | -0.10 ± 0.40 |
| `pledge_soft_cap_2m` | 10 | 192 | +0.02 ± 1.20 | 6 | +2.50 ± 0.97 | +2.48 ± 0.85 | 206 | -0.50 ± 0.35 |
| `top_m_equal_1m` | 10 | 58 | +1.35 ± 0.96 | 7 | +2.47 ± 0.77 | +1.12 ± 0.60 | 62 | +0.76 ± 0.35 |
| `top_100_gated_1m` | 10 | 45 | +1.51 ± 0.98 | 8 | +2.42 ± 1.09 | +0.91 ± 1.22 | 53 | +0.89 ± 0.32 |
| `pledge_soft_cap_1m` | 10 | 243 | -0.86 ± 1.30 | 9 | +2.37 ± 0.73 | +3.22 ± 1.30 | 225 | -0.70 ± 0.37 |
| `pledge_soft_cap_5m` | 10 | 254 | -1.01 ± 1.21 | 10 | +2.34 ± 1.23 | +3.34 ± 1.30 | 264 | -1.44 ± 0.35 |

Paying large DReps can reinforce their advantage in attracting delegation. Excluding them can redirect that advantage. The score values the number of DRep identities needed to exceed 67% of power, even if several have one owner. The 95% intervals cover simulation noise only. Uncertainty about outreach and selection among related designs remain. Neither case has an assigned probability. Consider promising families from both for further testing.

## Every idea at every budget

Net benefit with the `central` reactions, ADA a year, of each idea tried so far, each proposal, the ten best rules of the grid and the grid rules the ideas change, at each budget; a rule paid by a proposer fee runs at each fee instead. *Best rank*: the rank of its best budget in the ranking above. An idea that leads nowhere stays here, so its trade-offs can be seen.

| best rank | rule | idea | 1M a year | 2M a year | 5M a year | 10M a year | 20M a year | proposer fee, per action |
|---|---|---|---|---|---|---|---|---|
| 1 | `by_power_skip30` | grid | +2.8M | +2.5M | -1.1M | -8.5M | -25.4M |  |
| 2 | `by_pledge_skip30` | grid | +2.6M | +2.6M | -0.4M | -6.2M | -19.1M |  |
| 4 | `proposer_fee` | Pay from a fee on each governance action instead (hard fork) |  |  |  |  |  | 1K +0.7M · 5K +1.7M · 10K +2.6M |
| 6 | `by_pledge_skip30_L2` | grid | +2.3M | +2.2M | -0.6M | -6.6M | -19.9M |  |
| 7 | `by_power_skip30_d50_not70` | grid | +2.2M | +2.1M | +0.7M | -3.3M | -13.7M |  |
| 9 | `middle_out` | Skip the largest and pay the next ones the same | +2.1M | +1.7M | -1.1M | -7.6M | -21.7M |  |
| 10 | `equally_skip30_next100` | grid | +2.1M | +2.1M | -1.0M | -8.1M | -24.4M |  |
| 13 | `equally_skip10_next100` | grid | +1.9M | +1.3M | -2.2M | -10.0M | -27.0M |  |
| 14 | `by_pledge_skip30_d50_not70` | grid | +1.6M | +1.8M | +1.5M | -1.3M | -9.7M |  |
| 15 | `by_power_skip30_d50` | grid | +1.8M | +1.7M | -1.3M | -7.0M | -21.2M |  |
| 16 | `by_pledge_skip10` | grid | +1.8M | +1.6M | -0.8M | -6.9M | -20.6M |  |
| 18 | `by_pledge_skip30_d50` | grid | +1.6M | +1.7M | +0.8M | -2.6M | -11.7M |  |
| 20 | `min_pledge` | A minimum pledge to be paid | +1.2M | +1.3M | +1.7M | -0.2M | -6.2M |  |
| 22 | `issue_26` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.7M · 10K +1.6M |
| 34 | `issue_28` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.6M · 10K +1.4M |
| 35 | `issue_12` | grid |  |  |  |  |  | 1K +0.0M · 5K +0.8M · 10K +1.4M |
| 36 | `issue_25` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.7M · 10K +1.4M |
| 37 | `issue_18` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.7M · 10K +1.3M |
| 40 | `issue_24` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.8M · 10K +1.3M |
| 45 | `issue_27` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.2M · 10K +1.2M |
| 47 | `issue_17` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.4M · 10K +1.1M |
| 52 | `issue_20` | grid |  |  |  |  |  | 1K -0.0M · 5K -0.0M · 10K +0.9M |
| 53 | `top_100_gated` | Pay the largest 100 that vote often the same | +0.9M | -0.1M | -4.4M | -12.3M | -29.0M |  |
| 58 | `issue_19` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.3M · 10K +0.8M |
| 62 | `top_m_equal` | Pay the largest 100 the same | +0.8M | +0.0M | -3.4M | -10.2M | -24.4M |  |
| 65 | `issue_21` | grid |  |  |  |  |  | 1K +0.0M · 5K +0.2M · 10K +0.7M |
| 77 | `issue_9` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.6M · 10K +0.1M |
| 80 | `issue_10` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.1M · 10K +0.6M |
| 85 | `min_delegators` | Pay only DReps with at least 10 delegators | +0.5M | +0.3M | -0.4M | -3.5M | -12.7M |  |
| 86 | `issue_22` | grid |  |  |  |  |  | 1K -0.0M · 5K -0.0M · 10K +0.5M |
| 87 | `proposer_fee_delegators` | Pay DReps and delegators from a fee on each governance action (hard fork) |  |  |  |  |  | 1K +0.1M · 5K +0.4M · 10K +0.5M |
| 90 | `capped` | Count at most 20M ADA of any DRep's voting power | +0.5M | -0.5M | -4.1M | -10.9M | -25.8M |  |
| 91 | `delegator_even_yield` | One yield per ADA for delegators, whatever the pledge | +0.5M | +0.4M | +0.1M | -2.2M | -10.1M |  |
| 95 | `issue_23` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.1M · 10K +0.4M |
| 96 | `issue_29` | grid | +0.4M | -1.0M | -5.2M | -12.6M | -28.0M |  |
| 97 | `rationale` | Votes with a published rationale count double | +0.4M | +0.1M | -1.1M | -3.8M | -14.3M |  |
| 101 | `issue_8` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.4M · 10K -0.1M |
| 107 | `delegator_sqrt_pots` | Delegator pots grow with the square root of power | +0.3M | -0.1M | -0.7M | -3.4M | -13.3M |  |
| 110 | `issue_11` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.3M · 10K -0.0M |
| 113 | `delegator_yield_cap` | No DRep's delegators earn more than twice the even yield | +0.3M | -0.3M | -1.8M | -5.2M | -15.9M |  |
| 118 | `exclude_k_pay_n` | A fixed amount per vote for the next ranks down | +0.2M | +0.2M | +0.2M | +0.2M | +0.2M |  |
| 123 | `by_pledge_skip30_d80_not70` | grid | +0.2M | -0.2M | -0.9M | -3.9M | -14.4M |  |
| 124 | `issue_16` | grid |  |  |  |  |  | 1K +0.2M · 5K -0.2M · 10K -0.2M |
| 127 | `counted_cap` | Count at most 5M ADA of any DRep's voting power | +0.2M | -0.2M | -1.2M | -4.3M | -15.2M |  |
| 135 | `pot_grows_with_pledge` | The pot grows with the pledge behind paid votes | +0.1M | +0.1M | +0.1M | +0.1M | +0.1M |  |
| 143 | `issue_13` | grid |  |  |  |  |  | 1K +0.1M · 5K -0.3M · 10K -0.1M |
| 160 | `skipped_paid_quarter` | Pay the skipped DReps at a quarter of the rate | +0.0M | -0.7M | -4.3M | -9.4M | -22.4M |  |
| 162 | `issue_15` | grid |  |  |  |  |  | 1K -0.0M · 5K -0.1M · 10K +0.0M |
| 164 | `pledge_held` | Pledge counts only once held for three months | +0.0M | -0.5M | -2.1M | -5.3M | -15.6M |  |
| 187 | `no_vote_minimum` | No minimum vote rate | -0.2M | -0.5M | -1.6M | -3.7M | -11.3M |  |
| 207 | `pledge_soft_cap` | Proportional to pledge (L=1, no vote minimum) | -0.7M | -0.5M | -1.4M | -6.4M | -17.5M |  |
| 221 | `top_haircut` | Pay the largest DReps at a quarter of the rate | -0.6M | -1.8M | -5.4M | -12.1M | -26.0M |  |
| 224 | `equal` | Pay every DRep that votes the same | -0.7M | -2.0M | -8.0M | -18.7M | -41.2M |  |
| 238 | `issue_14` | grid | -1.0M | -1.6M | -3.4M | -7.7M | -19.0M |  |
| 244 | `small_drep_floor` | Pay only DReps with some following | -1.0M | -2.1M | -5.9M | -13.3M | -28.7M |  |
| 249 | `sqrt` | Pay by the square root of voting power | -1.1M | -2.4M | -7.1M | -15.8M | -34.2M |  |
| 263 | `threshold_k` | Equal pay for DReps holding 1%+ of voting power | -1.3M | -2.0M | -3.1M | -5.0M | -8.3M |  |
| 276 | `equal_plus_power` | Half equal pay, half proportional to voting power | -1.6M | -3.0M | -7.4M | -15.7M | -32.8M |  |
| 278 | `delegator_count_sqrt` | Pay by the number of delegators | -1.7M | -3.4M | -9.4M | -19.8M | -42.0M |  |
| 282 | `delegators_first` | Most of the money to delegators, one yield for all | -1.8M | -3.2M | -6.8M | -12.6M | -24.1M |  |
| 287 | `top_m_proportional` | Proportional to voting power, largest 100 | -1.9M | -3.0M | -6.0M | -11.5M | -23.0M |  |
| 289 | `proportional` | Proportional to voting power (no vote minimum) | -2.0M | -2.9M | -5.9M | -11.4M | -22.8M |  |
| 346 | `threshold_k_proportional` | Proportional to voting power, 1%+ threshold | -3.6M | -4.9M | -9.0M | -15.1M | -27.3M |  |
| 535 | `pledge_hard_cap` | Cap voting power itself at 1000 times pledge (hard fork) | -21.7M | -23.0M | -26.5M | -32.4M | -44.2M |  |

## What the gains rest on

Net benefit of the 15 leading designs with only one reaction switched on at its central strength (DReps voting more, delegators chasing yield, DReps turning pay into reach, DReps adding pledge), beside all four together. A design whose gains rest on one reaction is only as sure as that reaction. Every column is on the same 10 seeds, so the last differs a little from the ranking.

| design | `voting_only` | `yield_only` | `reinvest_only` | `pledge_only` | `central` |
|---|---|---|---|---|---|
| `by_power_skip30_1m` | +1.8M | -1.9M | +0.0M | -1.9M | +2.9M |
| `by_pledge_skip30_1m` | -0.3M | -1.5M | -1.0M | +0.1M | +2.3M |
| `by_pledge_skip30_2m` | -1.7M | -3.0M | -1.9M | -1.4M | +2.7M |
| `proposer_fee_fee_10k` | +0.4M | -0.3M | +0.2M | +0.6M | +2.4M |
| `by_power_skip30_2m` | +0.4M | -3.7M | -1.1M | -3.7M | +3.1M |
| `by_pledge_skip30_L2_1m` | -1.0M | -1.5M | -0.3M | -0.1M | +2.4M |
| `by_power_skip30_d50_not70_1m` | +0.8M | -0.7M | -0.3M | -1.7M | +3.2M |
| `by_pledge_skip30_L2_2m` | -2.1M | -3.0M | -2.0M | -1.6M | +2.4M |
| `middle_out_1m` | +1.6M | -1.5M | -0.5M | -1.5M | +3.2M |
| `equally_skip30_next100_1m` | +0.6M | -1.8M | -0.4M | -1.8M | +2.6M |
| `by_power_skip30_d50_not70_2m` | +0.1M | -2.1M | -1.6M | -3.5M | +2.3M |
| `equally_skip30_next100_2m` | -0.4M | -3.7M | -1.7M | -3.7M | +2.6M |
| `equally_skip10_next100_1m` | +1.4M | -1.8M | -0.7M | -1.8M | +2.5M |
| `by_pledge_skip30_d50_not70_2m` | -2.1M | -2.6M | -2.8M | -1.7M | +2.0M |
| `by_power_skip30_d50_1m` | +0.7M | -0.4M | -0.4M | -1.9M | +2.4M |

## Stress tests

Net benefit of the 15 leading designs, ADA a year, when one thing about the world is changed. The official ranking uses the central assumptions; these checks do not establish that its ordering survives other assumptions. The paid-outreach comparison above discovers leaders under both cases. In brackets: a newcomer's share of all that is paid; the ADA it pledges counts as skin in the game like any DRep's, since its value rides on how the newcomer votes. Columns of one table are on the same seeds; with so few, small differences can be luck.

On 20 seeds:

- `central_abstainers_stay` (`central` reactions): Always-abstain holders move no sooner because DReps pay.
- `central_size_pull` (`central` reactions): Delegators favour large DReps more (exponent 1.00, not 0.72).

| design | `central` | `central_abstainers_stay` | `central_size_pull` |
|---|---|---|---|
| `by_power_skip30_1m` | +2.5M | +2.5M | +1.7M |
| `by_pledge_skip30_1m` | +2.2M | +2.2M | +1.1M |
| `by_pledge_skip30_2m` | +1.9M | +1.9M | +1.0M |
| `proposer_fee_fee_10k` | +2.5M | +2.5M | +1.9M |
| `by_power_skip30_2m` | +2.5M | +2.5M | +1.3M |
| `by_pledge_skip30_L2_1m` | +2.1M | +2.1M | +1.2M |
| `by_power_skip30_d50_not70_1m` | +2.5M | +2.1M | +0.9M |
| `by_pledge_skip30_L2_2m` | +2.0M | +2.0M | +1.2M |
| `middle_out_1m` | +2.5M | +2.5M | +2.4M |
| `equally_skip30_next100_1m` | +2.4M | +2.4M | +0.9M |
| `by_power_skip30_d50_not70_2m` | +2.1M | +1.5M | +0.8M |
| `equally_skip30_next100_2m` | +2.0M | +2.0M | -0.2M |
| `equally_skip10_next100_1m` | +2.0M | +2.0M | +1.8M |
| `by_pledge_skip30_d50_not70_2m` | +1.8M | +1.1M | -0.2M |
| `by_power_skip30_d50_1m` | +2.1M | +1.9M | +0.9M |

On 10 seeds:

- `central_no_retention` (`central` reactions): Pay still encourages voting but no longer directly reduces stopping.
- `central_no_reach` (`central` reactions): Promotion has no effect. Delegators can still prefer active DReps.
- `central_whale` (`central` reactions): A newcomer with 100M ADA that wants 5% a year.
- `central_whale_split` (`central` reactions): A newcomer with 100M ADA that wants 1% a year, as up to 20 DReps, expecting 73 more epochs of pay after the programme.
- `central_poor` (`central` reactions): DReps can pledge up to 2× what they hold, only what can be traced.
- `central_rich` (`central` reactions): DReps can pledge up to 7× what they hold, at least 1.0% of their voting power.

| design | `central` | `central_no_retention` | `central_no_reach` | `central_whale` | `central_whale_split` | `central_poor` | `central_rich` |
|---|---|---|---|---|---|---|---|
| `by_power_skip30_1m` | +2.9M | +2.8M | +1.8M | +2.9M (0%) | +2.9M (0%) | +2.9M | +2.9M |
| `by_pledge_skip30_1m` | +2.3M | +2.1M | +1.2M | +1.9M (24%) | +2.7M (67%) | +0.6M | +4.0M |
| `by_pledge_skip30_2m` | +2.7M | +2.5M | +0.7M | +3.1M (34%) | +4.2M (71%) | -0.2M | +5.9M |
| `proposer_fee_fee_10k` | +2.4M | +2.8M | +1.7M | +2.5M (5%) | +3.4M (52%) | +1.5M | +3.5M |
| `by_power_skip30_2m` | +3.1M | +2.7M | +0.4M | +3.1M (0%) | +3.1M (0%) | +3.1M | +3.1M |
| `by_pledge_skip30_L2_1m` | +2.4M | +2.0M | +0.9M | +2.0M (14%) | +2.7M (57%) | +0.5M | +3.8M |
| `by_power_skip30_d50_not70_1m` | +3.2M | +2.2M | +1.3M | +3.2M (0%) | +3.2M (0%) | +3.2M | +3.2M |
| `by_pledge_skip30_L2_2m` | +2.4M | +1.9M | +0.1M | +2.5M (34%) | +3.7M (65%) | -0.5M | +6.4M |
| `middle_out_1m` | +3.2M | +2.1M | +1.6M | +3.2M (0%) | +3.2M (0%) | +3.2M | +3.2M |
| `equally_skip30_next100_1m` | +2.6M | +2.1M | +0.6M | +2.0M (1%) | +2.1M (22%) | +2.6M | +2.6M |
| `by_power_skip30_d50_not70_2m` | +2.3M | +1.7M | +0.8M | +2.3M (0%) | +2.5M (0%) | +2.3M | +2.3M |
| `equally_skip30_next100_2m` | +2.6M | +1.5M | -0.4M | +2.5M (1%) | +3.2M (20%) | +2.6M | +2.6M |
| `equally_skip10_next100_1m` | +2.5M | +1.4M | +1.4M | +2.6M (1%) | +2.6M (16%) | +2.5M | +2.5M |
| `by_pledge_skip30_d50_not70_2m` | +2.0M | +1.2M | +0.4M | +1.2M (18%) | +3.3M (63%) | +0.6M | +3.3M |
| `by_power_skip30_d50_1m` | +2.4M | +2.5M | +1.2M | +2.4M (0%) | +2.4M (0%) | +2.4M | +2.4M |

### What changes when one effect is removed?

Score change in M ADA per year against the central case on the same seeds, with a paired 95% Monte Carlo interval. Negative means the design loses value when the assumption is removed. These short tests screen for sensitivity.

| design | central_no_retention | central_no_reach |
|---|---|---|
| `by_power_skip30_1m` | -0.09 ± 0.69 | -1.10 ± 1.49 |
| `by_pledge_skip30_1m` | -0.20 ± 0.46 | -1.13 ± 1.46 |
| `by_pledge_skip30_2m` | -0.22 ± 0.90 | -1.97 ± 1.23 |
| `proposer_fee_fee_10k` | +0.46 ± 0.53 | -0.63 ± 0.70 |
| `by_power_skip30_2m` | -0.34 ± 0.67 | -2.72 ± 1.54 |
| `by_pledge_skip30_L2_1m` | -0.38 ± 0.88 | -1.46 ± 1.17 |
| `by_power_skip30_d50_not70_1m` | -1.05 ± 0.49 | -1.89 ± 1.50 |
| `by_pledge_skip30_L2_2m` | -0.48 ± 0.79 | -2.23 ± 1.32 |
| `middle_out_1m` | -1.12 ± 0.58 | -1.63 ± 1.13 |
| `equally_skip30_next100_1m` | -0.46 ± 0.73 | -1.95 ± 1.03 |
| `by_power_skip30_d50_not70_2m` | -0.52 ± 0.70 | -1.45 ± 1.22 |
| `equally_skip30_next100_2m` | -1.02 ± 0.91 | -2.96 ± 1.49 |
| `equally_skip10_next100_1m` | -1.04 ± 0.79 | -1.10 ± 1.06 |
| `by_pledge_skip30_d50_not70_2m` | -0.80 ± 1.17 | -1.58 ± 0.89 |
| `by_power_skip30_d50_1m` | +0.12 ± 1.16 | -1.21 ± 1.19 |

## What the leaders do to today's DReps

Exact arithmetic on the current snapshot, no behaviour change. *To 10 best paid*: their share of the DReps' pay. *Outsider's take*: the most of the pay an outsider could take with 89M ADA of its own, as much as the largest account holds, as one DRep or as several. *Insider group gain* includes all followers. *Operator gain* counts only the award and yield on traced self-stake. Each is the largest extra share found across all incumbents at 2, 5, 10 or 20 equal parts with full voting either way. The two maxima can come from different actors. *Delegators paid* counts delegating accounts paid anything at all, one CIP-159 deposit each. `results/static.csv` has every design.

| design | DReps paid | largest award / epoch | to 10 best paid | outsider's take | of which from splitting | insider group gain | operator gain | delegators paid |
|---|---|---|---|---|---|---|---|---|
| `by_power_skip30_1m` | 83 | 1,026 | 56% | 17% | 9% | 54.3% | 54.3% |  |
| `by_pledge_skip30_1m` | 77 | 3,392 | 91% | 98% | 2% | 24.1% | 24.1% |  |
| `by_pledge_skip30_2m` | 77 | 6,784 | 91% | 98% | 2% | 24.1% | 24.1% |  |
| `proposer_fee_fee_10k` | 77 | 1,424 | 91% | 98% | 2% | 24.1% | 24.1% |  |
| `by_power_skip30_2m` | 83 | 2,052 | 56% | 17% | 9% | 54.3% | 54.3% |  |
| `by_pledge_skip30_L2_1m` | 77 | 3,581 | 90% | 97% | 4% | 25.1% | 25.1% |  |
| `by_power_skip30_d50_not70_1m` | 83 | 513 | 56% | 33% | 28% | 45.2% | 27.1% | 3,161 |
| `by_pledge_skip30_L2_2m` | 77 | 7,162 | 90% | 97% | 4% | 25.1% | 25.1% |  |
| `middle_out_1m` | 100 | 201 | 15% | 26% | 25% | 26.7% | 26.7% |  |
| `equally_skip30_next100_1m` | 83 | 175 | 13% | 54% | 52% | 20.9% | 20.9% |  |
| `by_power_skip30_d50_not70_2m` | 83 | 1,026 | 56% | 33% | 28% | 45.2% | 27.1% | 3,161 |
| `equally_skip30_next100_2m` | 83 | 349 | 13% | 54% | 52% | 20.9% | 20.9% |  |
| `equally_skip10_next100_1m` | 95 | 152 | 11% | 52% | 50% | 21.1% | 21.1% |  |
| `by_pledge_skip30_d50_not70_2m` | 77 | 3,392 | 91% | 98% | 6% | 37.1% | 12.2% | 3,222 |
| `by_power_skip30_d50_1m` | 83 | 513 | 56% | 17% | 9% | 54.3% | 27.1% | 6,883 |

## Proposer fees and missing actions

A fee requires a ledger change. The model drops proposals at random and assigns no social value to the missing actions. A proposer's willingness to pay cannot tell us that value. The table divides positive central scores by the expected number deterred. At this average harm per missing action the score would reach zero. Zero means the design already scores at or below zero.

| design | expected actions forgone / year | break-even loss per action (ADA) |
|---|---|---|
| `proposer_fee_fee_10k` | 42.0 | 61,753 |
| `proposer_fee_fee_5k` | 24.6 | 69,115 |
| `issue_26_fee_10k` | 42.0 | 38,990 |
| `issue_28_fee_10k` | 42.0 | 33,904 |
| `issue_12_fee_10k` | 42.0 | 33,674 |
| `issue_25_fee_10k` | 42.0 | 33,002 |
| `issue_18_fee_10k` | 42.0 | 32,128 |
| `issue_24_fee_10k` | 42.0 | 31,640 |
| `issue_27_fee_10k` | 42.0 | 27,747 |
| `issue_17_fee_10k` | 42.0 | 27,273 |
| `issue_20_fee_10k` | 42.0 | 21,681 |
| `issue_19_fee_10k` | 42.0 | 18,943 |
| `issue_24_fee_5k` | 24.6 | 32,009 |
| `issue_12_fee_5k` | 24.6 | 31,707 |
| `proposer_fee_fee_1k` | 5.6 | 132,377 |
| `issue_21_fee_10k` | 42.0 | 17,532 |
| `issue_26_fee_5k` | 24.6 | 29,284 |
| `issue_18_fee_5k` | 24.6 | 28,764 |
| `issue_25_fee_5k` | 24.6 | 26,625 |
| `issue_9_fee_5k` | 24.6 | 25,611 |
| `issue_10_fee_10k` | 42.0 | 14,478 |
| `issue_28_fee_5k` | 24.6 | 23,483 |
| `issue_22_fee_10k` | 42.0 | 13,001 |
| `proposer_fee_delegators_fee_10k` | 42.0 | 12,978 |
| `issue_23_fee_10k` | 42.0 | 10,339 |
| `proposer_fee_delegators_fee_5k` | 24.6 | 16,245 |
| `issue_8_fee_5k` | 24.6 | 15,698 |
| `issue_17_fee_5k` | 24.6 | 14,445 |
| `issue_11_fee_5k` | 24.6 | 13,090 |
| `issue_19_fee_5k` | 24.6 | 11,349 |
| `issue_10_fee_1k` | 5.6 | 43,713 |
| `issue_8_fee_1k` | 5.6 | 42,514 |
| `issue_18_fee_1k` | 5.6 | 40,590 |
| `issue_16_fee_1k` | 5.6 | 38,985 |
| `issue_11_fee_1k` | 5.6 | 38,153 |
| `issue_27_fee_5k` | 24.6 | 7,867 |
| `issue_25_fee_1k` | 5.6 | 32,825 |
| `issue_19_fee_1k` | 5.6 | 31,552 |
| `issue_21_fee_5k` | 24.6 | 7,184 |
| `issue_10_fee_5k` | 24.6 | 5,364 |
| `issue_13_fee_1k` | 5.6 | 18,919 |
| `issue_9_fee_1k` | 5.6 | 17,673 |
| `proposer_fee_delegators_fee_1k` | 5.6 | 17,447 |
| `issue_28_fee_1k` | 5.6 | 16,224 |
| `issue_26_fee_1k` | 5.6 | 15,760 |
| `issue_23_fee_1k` | 5.6 | 12,410 |
| `issue_9_fee_10k` | 42.0 | 1,557 |
| `issue_24_fee_1k` | 5.6 | 10,028 |
| `issue_23_fee_5k` | 24.6 | 2,279 |
| `issue_17_fee_1k` | 5.6 | 9,582 |
| `issue_27_fee_1k` | 5.6 | 9,158 |
| `issue_15_fee_10k` | 42.0 | 488 |
| `issue_12_fee_1k` | 5.6 | 2,418 |
| `issue_21_fee_1k` | 5.6 | 78 |
| `issue_22_fee_1k` | 5.6 | 0 |
| `issue_11_fee_10k` | 42.0 | 0 |
| `issue_20_fee_5k` | 24.6 | 0 |
| `issue_20_fee_1k` | 5.6 | 0 |
| `issue_15_fee_1k` | 5.6 | 0 |
| `issue_22_fee_5k` | 24.6 | 0 |
| `issue_13_fee_10k` | 42.0 | 0 |
| `issue_8_fee_10k` | 42.0 | 0 |
| `issue_15_fee_5k` | 24.6 | 0 |
| `issue_16_fee_10k` | 42.0 | 0 |
| `issue_16_fee_5k` | 24.6 | 0 |
| `issue_13_fee_5k` | 24.6 | 0 |

## How to read this

- The unpaid world is fitted to chain history and tested on held-out epochs. How people react to money is **assumed**: four reactions, each at low, central and high strength. A result that holds only in `high` is a hope, not a finding.
- Spending is simulated. The split penalty uses a snapshot and a limited set of strategies. The score is a valuation under assumptions, not treasury income.
- Pledge comes from accounts linked to a DRep on chain (the funder of its registration, its declared payment address). That misses ADA the DRep holds elsewhere and can count ADA that is not the DRep's. A real programme needs signed declarations.
- A hard cap on voting power is simulated mechanically: delegators of a capped DRep are not modelled as moving away, so its cost in participation is an upper bound.
- Intervals describe simulation noise. They do not cover model uncertainty or selection among designs.
- Only real-world data can measure the reactions. `METHODS.md` describes how a programme could be set up to measure them.
