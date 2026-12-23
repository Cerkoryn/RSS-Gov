# RSS-Gov results

Method R23.1 · Epoch 673 · 73 epochs per run. Treasury rules have annual ceilings of 1M, 2M, 5M, 10M, 20M ADA. Fee rules charge proposers per action and have zero direct Treasury cost. Total simulated payouts include delivery and may differ from available funding. See [the method](../METHODS.md) and [interactive results](site/index.html).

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
| Treasury cost | Direct cost to the Treasury per year (ADA) | lower | 0.5 M ADA a year | Treasury share of simulated payouts including delivery | the programme's own books |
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

One score per design: what its gains are worth at the values in `config.yaml` (`ranking`), minus direct Treasury cost and a penalty for the extra group share found by splitting into several DReps, in ADA a year, with the `central` reactions, over the programme (73 epochs). *Big loss if weak* marks a design that with the weakest reactions (`low`) loses more than 50% of its annual Treasury cost. For fee-only designs the loss limit is zero. A 95% interval touching the threshold is uncertain. *Capture raises score* marks a design whose net benefit rises in a `central` whale stress test while one newcomer takes at least 25% of payouts (mostly via its own pledge). Neither mark changes rank. Values are judgements, not measurements: 1M ADA a year for 1 point of participation, 1.25M for 1 more DRep holding over 67% of the power, 4.5M for 1 point of pledge backing. Each ADA paid from the Treasury counts as one ADA of cost. Proposer fees contribute zero direct Treasury cost. The Sybil penalty is 1 × split gain × total annual payouts including delivery, whoever pays. Paying nothing scores 0. ± is the 95% interval over the same seeds for every design.

*First 36 epochs*: the same runs read after their first 36 epochs, what an interim review would see. *Tied for first*: it falls short of the first by no more than the luck of both their runs (their ± combined), so which of the two is better is not known. *Behind the best*: the most it falls short of the best design in any one scenario. *Pays off from*: the share of these values at which its gains cover Treasury cost and the penalty with the `central` reactions. *First*: how often it ranks first when every value moves by up to 50% either way.

Of 743 designs, 405 show a big loss if weak, 225 are uncertain and 113 clear the threshold. The table shows the first 25 and paying nothing.

| rank | design | idea | `central` | `low` | `high` | big loss if weak | capture raises score | first 36 epochs | tied for first | behind the best | pays off from | first, values ±50% | needs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `budget_plus_fee_2m_fee_10k` | A budget with a proposer fee on top, half by voting power, half by pledge (hard fork) | +6.9M ± 0.5M | +1.5M | +19.2M | no | yes (35%) | +3.5M |  | 5.9M | 0.28× | 80% | another hard fork |
| 2 | `issue_66_2m_fee_10k` |  | +6.4M ± 0.4M | +1.9M | +16.6M | no | yes (34%) | +3.9M | yes | 8.6M | 0.28× | 9% | another hard fork |
| 3 | `budget_plus_fee_1m_fee_10k` | A budget with a proposer fee on top, half by voting power, half by pledge (hard fork) | +6.1M ± 0.4M | +2.2M | +15.3M | no | yes (32%) | +3.5M |  | 9.9M | 0.19× | 1% | another hard fork |
| 4 | `issue_66_1m_fee_10k` |  | +5.9M ± 0.4M | +2.2M | +13.2M | no | yes (31%) | +4.0M |  | 11.9M | 0.18× | 5% | another hard fork |
| 5 | `budget_plus_fee_5m_fee_10k` | A budget with a proposer fee on top, half by voting power, half by pledge (hard fork) | +5.9M ± 0.5M | -1.4M | +23.9M | no | yes (41%) | +1.1M |  | 3.9M | 0.53× | 4% | another hard fork |
| 6 | `issue_66_5m_fee_10k` |  | +5.4M ± 0.5M | -0.4M | +21.9M | no | yes (38%) | +1.9M |  | 3.2M | 0.54× | 0% | another hard fork |
| 7 | `issue_60_2m` |  | +4.7M ± 0.4M | +1.3M | +11.5M | no |  | +2.7M |  | 13.6M | 0.34× | 0% | CIP-159 |
| 8 | `issue_56_2m` |  | +4.5M ± 0.4M | +0.8M | +14.1M | no | yes (36%) | +2.5M |  | 11.1M | 0.35× | 0% | CIP-159 |
| 9 | `locked_three_pots_5m` | Largest 100 paid equally, by power and by pledge, locked above 50M ADA | +4.5M ± 0.4M (25% leaks +0.4M; lock fails -1.8M) | -0.8M | +15.5M | no | yes (28%) | +3.0M |  | 9.7M | 0.55× | 0% | CIP-159 |
| 10 | `locked_three_pots_2m` | Largest 100 paid equally, by power and by pledge, locked above 50M ADA | +4.4M ± 0.3M (25% leaks +1.7M; lock fails -0.3M) | +0.9M | +9.9M | no |  | +3.8M |  | 15.3M | 0.33× | 1% | CIP-159 |
| 11 | `issue_58_fee_10k` |  | +4.3M ± 0.4M | +2.1M | +8.0M | no |  | +3.0M |  | 17.2M | 0.02× | 0% | another hard fork |
| 12 | `power_plus_pledge_2m` | Half by voting power, half by pledge | +4.3M ± 0.4M | +0.6M | +15.1M | no | yes (37%) | +1.8M |  | 10.1M | 0.38× | 0% | CIP-159 |
| 13 | `issue_57_fee_10k` |  | +4.2M ± 0.4M | +2.5M | +8.3M | no |  | +3.1M |  | 16.9M | 0.03× | 0% | another hard fork |
| 14 | `locked_pay_2m` | Equal pay for the largest 100, locked as pledge above 50M ADA | +4.1M ± 0.3M (25% leaks +2.4M; lock fails +0.5M) | +1.1M | +9.4M | no |  | +2.8M |  | 15.8M | 0.38× | 0% | CIP-159 |
| 15 | `issue_59_fee_10k` |  | +4.1M ± 0.4M | +2.2M | +7.5M | no |  | +2.8M |  | 17.7M | 0.03× | 0% | another hard fork |
| 16 | `locked_pay_fee_fee_10k` | Equal pay for the largest 100 from a proposer fee, locked above 50M ADA (hard fork) | +4.1M ± 0.3M (25% leaks +3.2M; lock fails +2.1M) | +2.4M | +8.1M | no |  | +3.3M |  | 17.1M | 0.02× | 0% | another hard fork |
| 17 | `pledge_pot_grows_2m` | Half by voting power; the pledge half grows with pledge, up to 8% a year on it | +4.1M ± 0.4M | +0.5M | +14.4M | no | yes (37%) | +1.5M |  | 10.7M | 0.40× | 0% | CIP-159 |
| 18 | `issue_60_1m` |  | +4.0M ± 0.4M | +1.6M | +8.9M | no | yes (28%) | +2.5M |  | 16.3M | 0.23× | 0% | CIP-159 |
| 19 | `issue_38_2m` |  | +4.0M ± 0.4M | +0.4M | +14.1M | no | yes (47%) | +1.4M |  | 11.1M | 0.39× | 0% | CIP-159 |
| 20 | `locked_three_pots_1m` | Largest 100 paid equally, by power and by pledge, locked above 50M ADA | +3.9M ± 0.4M (25% leaks +1.9M; lock fails +0.3M) | +1.1M | +8.5M | no |  | +3.7M |  | 16.7M | 0.22× | 0% | CIP-159 |
| 21 | `issue_55_fee_10k` |  | +3.9M ± 0.3M | +1.7M | +7.8M | no | yes (26%) | +2.6M |  | 17.4M | 0.03× | 0% | another hard fork |
| 22 | `issue_60_5m` |  | +3.8M ± 0.5M | -1.4M | +16.8M | no | yes (35%) | +0.8M |  | 8.3M | 0.62× | 0% | CIP-159 |
| 23 | `base_pay_first_2m` | Base pay per vote for the 100 largest, then half by voting power, half by pledge | +3.7M ± 0.4M | +0.2M | +12.5M | no | yes (32%) | +1.9M |  | 12.7M | 0.41× | 0% | CIP-159 |
| 24 | `power_plus_pledge_1m` | Half by voting power, half by pledge | +3.7M ± 0.4M | +0.8M | +9.9M | no | yes (33%) | +1.9M |  | 15.3M | 0.26× | 0% | CIP-159 |
| 25 | `issue_64_2m` |  | +3.7M ± 0.4M | +0.3M | +11.4M | no | yes (31%) | +1.9M |  | 13.8M | 0.41× | 0% | CIP-159 |
| 347 | paying nothing |  | +0.0M ± 0.0M | +0.0M | +0.0M | no |  | +0.0M |  | 25.2M |  | 0% |  |

## Designs that lock pay

These designs pay DReps above a size in ADA locked as their own pledge until the programme ends (`lock_above_ada`). The score assumes that locked pay attracts no delegators. No one has tested this, and a DRep could spend other ADA instead. So each design is also run on the same seeds with part of the locked pay, or all of it, attracting delegators as spendable pay does. A design that is only good while the lock holds is only as sure as the lock. The other tables of leaders take the lock to hold.

| rank | design | lock holds (the score) | 25% leaks | lock fails |
|---|---|---|---|---|
| 9 | `locked_three_pots_5m` | +4.5M ± 0.4M | +0.4M ± 0.3M | -1.8M ± 0.4M |
| 10 | `locked_three_pots_2m` | +4.4M ± 0.3M | +1.7M ± 0.3M | -0.3M ± 0.3M |
| 14 | `locked_pay_2m` | +4.1M ± 0.3M | +2.4M ± 0.4M | +0.5M ± 0.3M |
| 16 | `locked_pay_fee_fee_10k` | +4.1M ± 0.3M | +3.2M ± 0.4M | +2.1M ± 0.3M |
| 20 | `locked_three_pots_1m` | +3.9M ± 0.4M | +1.9M ± 0.3M | +0.3M ± 0.4M |
| 26 | `locked_pay_1m` | +3.7M ± 0.3M | +2.3M ± 0.3M | +1.0M ± 0.3M |
| 58 | `locked_pay_5m` | +2.6M ± 0.4M | -0.0M ± 0.3M | -2.0M ± 0.4M |
| 59 | `locked_pay_fee_fee_5k` | +2.6M ± 0.3M | +2.1M ± 0.3M | +1.3M ± 0.3M |
| 62 | `locked_three_pots_10m` | +2.5M ± 0.4M | -2.7M ± 0.4M | -4.9M ± 0.4M |
| 204 | `locked_pay_fee_fee_1k` | +0.8M ± 0.3M | +0.8M ± 0.3M | +0.4M ± 0.3M |
| 439 | `locked_pay_10m` | -1.5M ± 0.4M | -5.3M ± 0.4M | -7.5M ± 0.4M |
| 563 | `locked_three_pots_20m` | -5.6M ± 0.4M | -12.3M ± 0.4M | -14.4M ± 0.4M |
| 646 | `locked_pay_20m` | -11.7M ± 0.5M | -16.9M ± 0.4M | -19.1M ± 0.4M |

## Leaders with and without paid outreach

**4 of the top 10 paid designs appear in both groups.** The default ranking assumes awards make a DRep more attractive to people changing delegation. We cannot observe how much DReps would spend or how many people they would reach. Both cases allow movers to prefer active DReps.

The table includes the top ten from either case among 743 paid designs. Both cases use the same 10 complete seeds, paired with unpaid within each case. Scores are in millions of ADA per year. The paired change removes paid outreach within each seed. The official central columns use 100 seeds and give the default ranking. Use only the matched columns to compare the two cases. The results site lets you sort all entries.

| design | matched seeds | central rank | central score | no paid outreach rank | no paid outreach score | paired change, off − on | official central rank | official central score |
|---|---|---|---|---|---|---|---|---|
| `budget_plus_fee_2m_fee_10k` | 10 | 1 | +8.31 ± 0.94 | 14 | +3.03 ± 1.44 | -5.27 ± 0.78 | 1 | +6.91 ± 0.47 |
| `issue_66_2m_fee_10k` | 10 | 2 | +7.68 ± 0.91 | 3 | +3.82 ± 1.39 | -3.86 ± 1.48 | 2 | +6.38 ± 0.44 |
| `budget_plus_fee_5m_fee_10k` | 10 | 3 | +7.48 ± 1.52 | 368 | +0.01 ± 0.95 | -7.47 ± 1.31 | 5 | +5.87 ± 0.48 |
| `issue_66_1m_fee_10k` | 10 | 4 | +7.15 ± 1.48 | 2 | +4.10 ± 1.45 | -3.05 ± 1.24 | 4 | +5.93 ± 0.43 |
| `issue_66_5m_fee_10k` | 10 | 5 | +6.90 ± 1.76 | 81 | +1.93 ± 1.12 | -4.97 ± 1.86 | 6 | +5.38 ± 0.46 |
| `budget_plus_fee_1m_fee_10k` | 10 | 6 | +6.31 ± 1.22 | 25 | +2.88 ± 1.37 | -3.43 ± 1.16 | 3 | +6.13 ± 0.40 |
| `issue_60_2m` | 10 | 7 | +6.03 ± 1.21 | 4 | +3.79 ± 1.07 | -2.23 ± 1.57 | 7 | +4.74 ± 0.40 |
| `locked_three_pots_5m` | 10 | 8 | +5.42 ± 0.66 | 46 | +2.37 ± 1.37 | -3.04 ± 1.10 | 9 | +4.49 ± 0.38 (25% leaks +0.4M; lock fails -1.8M) |
| `issue_57_fee_10k` | 10 | 9 | +5.05 ± 0.84 | 8 | +3.46 ± 0.92 | -1.59 ± 0.88 | 13 | +4.20 ± 0.38 |
| `issue_59_fee_10k` | 10 | 10 | +5.03 ± 1.11 | 37 | +2.58 ± 1.26 | -2.46 ± 0.90 | 15 | +4.13 ± 0.35 |
| `issue_67_fee_10k` | 10 | 35 | +3.87 ± 1.44 | 1 | +4.15 ± 1.42 | +0.28 ± 0.81 | 31 | +3.50 ± 0.39 |
| `locked_three_pots_1m` | 10 | 20 | +4.36 ± 0.80 | 5 | +3.55 ± 0.94 | -0.81 ± 1.16 | 20 | +3.91 ± 0.39 (25% leaks +1.9M; lock fails +0.3M) |
| `issue_61_fee_10k` | 10 | 115 | +1.93 ± 0.94 | 6 | +3.52 ± 1.13 | +1.59 ± 0.81 | 92 | +1.90 ± 0.35 |
| `issue_45_fee_10k` | 10 | 137 | +1.67 ± 0.78 | 7 | +3.51 ± 1.39 | +1.84 ± 1.32 | 124 | +1.40 ± 0.39 |
| `pledge_soft_cap_5m` | 10 | 369 | -0.01 ± 1.21 | 9 | +3.34 ± 1.23 | +3.34 ± 1.30 | 387 | -0.44 ± 0.35 |
| `base_pay_first_2m` | 10 | 23 | +4.29 ± 0.78 | 10 | +3.26 ± 1.03 | -1.03 ± 1.02 | 23 | +3.74 ± 0.38 |

Paying large DReps can reinforce their advantage in attracting delegation. Excluding them can redirect that advantage. The score values the number of DRep identities needed to exceed 67% of power, even if several have one owner. The 95% intervals cover simulation noise only. Uncertainty about outreach and selection among related designs remain. Neither case has an assigned probability. Consider promising families from both for further testing.

## Every idea at every budget

Net benefit with the `central` reactions, ADA a year, of each idea tried so far, each proposal, the ten best rules of the grid and the grid rules the ideas change, at each budget; a rule paid by a proposer fee runs at each fee instead, and one paid by both at each budget with one fee on top (`1M + 10K`). *Best rank*: the rank of its best budget in the ranking above. An idea that leads nowhere stays here, so its trade-offs can be seen.

| best rank | rule | idea | 1M a year | 2M a year | 5M a year | 10M a year | 20M a year | proposer fee, per action |
|---|---|---|---|---|---|---|---|---|
| 1 | `budget_plus_fee` | A budget with a proposer fee on top, half by voting power, half by pledge (hard fork) |  |  |  |  |  | 1M + 10K +6.1M · 2M + 10K +6.9M · 5M + 10K +5.9M · 10M + 10K +0.8M · 20M + 10K -10.1M |
| 2 | `issue_66` | grid |  |  |  |  |  | 1M + 10K +5.9M · 2M + 10K +6.4M · 5M + 10K +5.4M · 10M + 10K +1.0M · 20M + 10K -10.0M |
| 7 | `issue_60` | grid | +4.0M | +4.7M | +3.8M | -0.4M | -10.6M |  |
| 8 | `issue_56` | grid | +3.7M | +4.5M | +3.7M | -0.6M | -11.2M |  |
| 9 | `locked_three_pots` | Largest 100 paid equally, by power and by pledge, locked above 50M ADA | +3.9M (25% leaks +1.9M; lock fails +0.3M) | +4.4M (25% leaks +1.7M; lock fails -0.3M) | +4.5M (25% leaks +0.4M; lock fails -1.8M) | +2.5M (25% leaks -2.7M; lock fails -4.9M) | -5.6M (25% leaks -12.3M; lock fails -14.4M) |  |
| 11 | `issue_58` | grid |  |  |  |  |  | 1K +1.1M · 5K +3.0M · 10K +4.3M |
| 12 | `power_plus_pledge` | Half by voting power, half by pledge | +3.7M | +4.3M | +3.5M | -1.2M | -12.2M |  |
| 13 | `issue_57` | grid |  |  |  |  |  | 1K +1.2M · 5K +3.1M · 10K +4.2M |
| 14 | `locked_pay` | Equal pay for the largest 100, locked as pledge above 50M ADA | +3.7M (25% leaks +2.3M; lock fails +1.0M) | +4.1M (25% leaks +2.4M; lock fails +0.5M) | +2.6M (25% leaks -0.0M; lock fails -2.0M) | -1.5M (25% leaks -5.3M; lock fails -7.5M) | -11.7M (25% leaks -16.9M; lock fails -19.1M) |  |
| 15 | `issue_59` | grid |  |  |  |  |  | 1K +1.0M · 5K +2.9M · 10K +4.1M |
| 16 | `locked_pay_fee` | Equal pay for the largest 100 from a proposer fee, locked above 50M ADA (hard fork) |  |  |  |  |  | 1K +0.8M (25% leaks +0.8M; lock fails +0.4M) · 5K +2.6M (25% leaks +2.1M; lock fails +1.3M) · 10K +4.1M (25% leaks +3.2M; lock fails +2.1M) |
| 17 | `pledge_pot_grows` | Half by voting power; the pledge half grows with pledge, up to 8% a year on it | +3.5M | +4.1M | +3.6M | +1.0M | -5.0M |  |
| 19 | `issue_38` | grid | +3.0M | +4.0M | +3.4M | -0.9M | -11.6M |  |
| 21 | `issue_55` | grid |  |  |  |  |  | 1K +0.9M · 5K +2.6M · 10K +3.9M |
| 23 | `base_pay_first` | Base pay per vote for the 100 largest, then half by voting power, half by pledge | +3.0M | +3.7M | +3.0M | -1.7M | -12.4M |  |
| 25 | `issue_64` | grid | +2.9M | +3.7M | +3.3M | +0.8M | -4.9M |  |
| 30 | `issue_65` | grid | +2.9M | +3.5M | +3.5M | -0.5M | -10.9M |  |
| 31 | `issue_67` | grid |  |  |  |  |  | 1K +0.3M · 5K +2.2M · 10K +3.5M |
| 34 | `issue_50` | grid | +3.0M | +3.5M | +1.6M | -3.1M | -13.6M |  |
| 38 | `issue_47` | grid |  |  |  |  |  | 1K +0.7M · 5K +2.2M · 10K +3.3M |
| 39 | `by_power_skip30` | grid | +3.1M | +3.1M | +0.4M | -5.4M | -19.2M |  |
| 41 | `by_pledge_skip30` | grid | +2.8M | +3.1M | +0.9M | -3.7M | -14.2M |  |
| 45 | `proposer_fee` | Pay from a fee on each governance action instead (hard fork) |  |  |  |  |  | 1K +0.8M · 5K +2.0M · 10K +3.0M |
| 51 | `by_pledge_skip30_d50_not70` | grid | +1.9M | +2.4M | +2.9M | +1.5M | -4.2M |  |
| 54 | `min_pledge` | A minimum pledge to be paid | +1.4M | +1.8M | +2.8M | +2.0M | -1.7M |  |
| 55 | `by_power_skip30_d50_not70` | grid | +2.5M | +2.7M | +2.1M | -0.4M | -7.9M |  |
| 56 | `equally_skip30_next100` | grid | +2.4M | +2.7M | +0.5M | -5.1M | -18.3M |  |
| 57 | `by_pledge_skip30_L2` | grid | +2.5M | +2.7M | +0.7M | -4.1M | -14.9M |  |
| 64 | `issue_48` | grid |  |  |  |  |  | 1K +0.6M · 5K +1.5M · 10K +2.4M |
| 66 | `middle_out` | Skip the largest and pay the next ones the same | +2.4M | +2.2M | +0.2M | -5.0M | -16.6M |  |
| 68 | `by_power_skip30_d50` | grid | +2.1M | +2.4M | +0.3M | -3.9M | -15.0M |  |
| 69 | `by_pledge_skip30_d50_not70_L2` | grid | +1.7M | +2.1M | +2.3M | +0.9M | -5.0M |  |
| 70 | `issue_68` | grid |  |  |  |  |  | 1K +0.3M · 5K +1.2M · 10K +2.2M |
| 71 | `equally_skip30_next100_d50_not70` | grid | +1.9M | +2.2M | +2.2M | +0.4M | -7.0M |  |
| 72 | `equally_skip10_next100` | grid | +2.2M | +1.9M | -0.7M | -7.0M | -21.0M |  |
| 83 | `issue_34` | grid |  |  |  |  |  | 1K +0.4M · 5K +1.0M · 10K +2.1M |
| 84 | `issue_31` | grid |  |  |  |  |  | 1K +0.1M · 5K +1.1M · 10K +2.1M |
| 85 | `issue_26` | grid |  |  |  |  |  | 1K +0.2M · 5K +1.0M · 10K +2.1M |
| 91 | `issue_33` | grid |  |  |  |  |  | 1K +0.2M · 5K +1.1M · 10K +1.9M |
| 92 | `issue_61` | grid |  |  |  |  |  | 1K +0.5M · 5K +1.1M · 10K +1.9M |
| 95 | `issue_30` | grid |  |  |  |  |  | 1K -0.0M · 5K +0.7M · 10K +1.9M |
| 98 | `issue_28` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.9M · 10K +1.9M |
| 99 | `issue_12` | grid |  |  |  |  |  | 1K +0.1M · 5K +1.1M · 10K +1.8M |
| 101 | `issue_25` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.9M · 10K +1.8M |
| 102 | `issue_18` | grid |  |  |  |  |  | 1K +0.3M · 5K +1.0M · 10K +1.8M |
| 105 | `issue_32` | grid |  |  |  |  |  | 1K +0.3M · 5K +0.8M · 10K +1.8M |
| 107 | `issue_44` | grid |  |  |  |  |  | 1K +0.4M · 5K +1.0M · 10K +1.7M |
| 108 | `issue_24` | grid |  |  |  |  |  | 1K +0.1M · 5K +1.0M · 10K +1.6M |
| 109 | `delegator_even_yield` | One yield per ADA for delegators, whatever the pledge | +0.8M | +1.0M | +1.6M | +0.8M | -4.1M |  |
| 110 | `issue_63` | grid | +1.6M | +1.5M | +0.9M | -2.1M | -9.9M |  |
| 120 | `issue_27` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.4M · 10K +1.5M |
| 122 | `issue_17` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.6M · 10K +1.5M |
| 124 | `issue_45` | grid |  |  |  |  |  | 1K +0.5M · 5K +0.9M · 10K +1.4M |
| 130 | `issue_20` | grid |  |  |  |  |  | 1K +0.0M · 5K +0.2M · 10K +1.3M |
| 133 | `issue_19` | grid |  |  |  |  |  | 1K +0.3M · 5K +0.6M · 10K +1.2M |
| 136 | `top_100_gated` | Pay the largest 100 that vote often the same | +1.2M | +0.4M | -2.9M | -9.4M | -23.2M |  |
| 137 | `issue_37` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.7M · 10K +1.2M |
| 148 | `issue_21` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.4M · 10K +1.1M |
| 151 | `issue_10` | grid |  |  |  |  |  | 1K +0.3M · 5K +0.4M · 10K +1.0M |
| 155 | `issue_62` | grid | +1.0M | +0.9M | -0.0M | -3.3M | -11.4M |  |
| 162 | `top_m_equal` | Pay the largest 100 the same | +1.0M | +0.5M | -2.2M | -7.7M | -19.4M |  |
| 167 | `issue_35` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.2M · 10K +1.0M |
| 169 | `proposer_fee_delegators` | Pay DReps and delegators from a fee on each governance action (hard fork) |  |  |  |  |  | 1K +0.2M · 5K +0.7M · 10K +1.0M |
| 177 | `issue_9` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.9M · 10K +0.5M |
| 179 | `min_delegators` | Pay only DReps with at least 10 delegators | +0.8M | +0.8M | +0.9M | -0.9M | -7.4M |  |
| 183 | `issue_22` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.2M · 10K +0.9M |
| 184 | `issue_42` | grid |  |  |  |  |  | 1K -0.0M · 5K +0.5M · 10K +0.9M |
| 187 | `delegator_sqrt_pots` | Delegator pots grow with the square root of power | +0.6M | +0.5M | +0.9M | -0.3M | -7.2M |  |
| 196 | `issue_52` | grid |  |  |  |  |  | 1K +0.2M · 5K +0.8M · 10K +0.6M |
| 199 | `issue_23` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.3M · 10K +0.8M |
| 207 | `capped` | Count at most 20M ADA of any DRep's voting power | +0.8M | +0.1M | -2.8M | -8.3M | -20.6M |  |
| 209 | `rationale` | Votes with a published rationale count double | +0.7M | +0.7M | +0.4M | -0.6M | -7.9M |  |
| 210 | `issue_29` | grid | +0.7M | -0.4M | -3.8M | -9.7M | -22.1M |  |
| 215 | `issue_8` | grid |  |  |  |  |  | 1K +0.3M · 5K +0.7M · 10K +0.3M |
| 216 | `issue_43` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.3M · 10K +0.7M |
| 220 | `by_pledge_skip30_d80_not70` | grid | +0.5M | +0.5M | +0.7M | -0.7M | -8.0M |  |
| 223 | `delegator_yield_cap` | No DRep's delegators earn more than twice the even yield | +0.6M | +0.3M | -0.1M | -2.0M | -9.4M |  |
| 224 | `issue_11` | grid |  |  |  |  |  | 1K +0.3M · 5K +0.6M · 10K +0.4M |
| 227 | `issue_46` | grid |  |  |  |  |  | 1K +0.1M · 5K +0.2M · 10K +0.6M |
| 236 | `counted_cap` | Count at most 5M ADA of any DRep's voting power | +0.5M | +0.4M | +0.4M | -1.1M | -8.8M |  |
| 247 | `issue_15` | grid |  |  |  |  |  | 1K +0.0M · 5K +0.2M · 10K +0.4M |
| 260 | `issue_51` | grid |  |  |  |  |  | 1K +0.4M · 5K -0.1M · 10K -0.2M |
| 269 | `skipped_paid_quarter` | Pay the skipped DReps at a quarter of the rate | +0.4M | -0.1M | -2.7M | -6.3M | -16.0M |  |
| 274 | `issue_13` | grid |  |  |  |  |  | 1K +0.2M · 5K -0.0M · 10K +0.3M |
| 275 | `pledge_held` | Pledge counts only once held for three months | +0.3M | +0.2M | -0.5M | -2.2M | -9.2M |  |
| 283 | `issue_16` | grid |  |  |  |  |  | 1K +0.3M · 5K +0.1M · 10K +0.3M |
| 289 | `exclude_k_pay_n` | A fixed amount per vote for the next ranks down | +0.3M | +0.3M | +0.3M | +0.3M | +0.3M |  |
| 305 | `pot_grows_with_pledge` | The pot grows with the pledge behind paid votes | +0.2M | +0.2M | +0.2M | +0.2M | +0.2M |  |
| 330 | `no_vote_minimum` | No minimum vote rate | +0.1M | +0.1M | -0.1M | -0.7M | -5.4M |  |
| 356 | `pledge_soft_cap` | Proportional to pledge (L=1, no vote minimum) | -0.5M | -0.1M | -0.4M | -4.4M | -13.5M |  |
| 369 | `equal` | Pay every DRep that votes the same | -0.3M | -1.3M | -6.0M | -14.8M | -33.3M |  |
| 386 | `top_haircut` | Pay the largest DReps at a quarter of the rate | -0.4M | -1.3M | -4.2M | -9.7M | -21.2M |  |
| 390 | `issue_36` | grid | -0.5M | -1.6M | -6.3M | -15.4M | -34.0M |  |
| 404 | `issue_14` | grid | -0.7M | -1.2M | -2.3M | -5.4M | -14.4M |  |
| 405 | `small_drep_floor` | Pay only DReps with some following | -0.7M | -1.5M | -4.6M | -10.7M | -23.4M |  |
| 409 | `sqrt` | Pay by the square root of voting power | -0.8M | -1.8M | -5.5M | -12.6M | -27.9M |  |
| 429 | `threshold_k` | Equal pay for DReps holding 1%+ of voting power | -1.3M | -1.8M | -2.8M | -4.4M | -7.2M |  |
| 434 | `delegator_count_sqrt` | Pay by the number of delegators | -1.3M | -2.6M | -7.5M | -16.0M | -34.4M |  |
| 435 | `equal_plus_power` | Half equal pay, half proportional to voting power | -1.3M | -2.4M | -5.9M | -12.7M | -26.9M |  |
| 442 | `delegators_first` | Most of the money to delegators, one yield for all | -1.6M | -2.8M | -5.8M | -10.6M | -20.1M |  |
| 450 | `top_m_proportional` | Proportional to voting power, largest 100 | -1.7M | -2.6M | -5.0M | -9.5M | -19.0M |  |
| 452 | `proportional` | Proportional to voting power (no vote minimum) | -1.8M | -2.5M | -4.9M | -9.4M | -18.8M |  |
| 510 | `threshold_k_proportional` | Proportional to voting power, 1%+ threshold | -3.4M | -4.5M | -8.0M | -13.1M | -23.3M |  |
| 720 | `pledge_hard_cap` | Cap voting power itself at 1000 times pledge (hard fork) | -21.5M | -22.6M | -25.5M | -30.4M | -40.2M |  |

## What the gains rest on

Net benefit of the 15 leading designs with only one reaction switched on at its central strength (DReps voting more, delegators chasing yield, DReps turning pay into reach, DReps adding pledge), beside all four together. A design whose gains rest on one reaction is only as sure as that reaction. Every column is on the same 10 seeds, so the last differs a little from the ranking.

| design | `voting_only` | `yield_only` | `reinvest_only` | `pledge_only` | `central` |
|---|---|---|---|---|---|
| `budget_plus_fee_2m_fee_10k` | +1.4M | -2.5M | +0.4M | -0.9M | +8.3M |
| `issue_66_2m_fee_10k` | +2.4M | -2.3M | +0.4M | -1.2M | +7.7M |
| `budget_plus_fee_1m_fee_10k` | +1.8M | -1.2M | +1.0M | +0.3M | +6.3M |
| `issue_66_1m_fee_10k` | +2.5M | -1.1M | +1.2M | -0.1M | +7.1M |
| `budget_plus_fee_5m_fee_10k` | -1.6M | -6.4M | -2.7M | -4.7M | +7.5M |
| `issue_66_5m_fee_10k` | -0.7M | -6.0M | -2.1M | -4.8M | +6.9M |
| `issue_60_2m` | +1.9M | -2.4M | -0.8M | -0.5M | +6.0M |
| `issue_56_2m` | +1.5M | -2.5M | -0.0M | -0.9M | +5.0M |
| `locked_three_pots_5m` | +0.1M | -5.3M | -1.9M | -3.0M | +5.4M |
| `locked_three_pots_2m` | +1.4M | -2.1M | +0.2M | -0.8M | +4.9M |
| `issue_58_fee_10k` | +2.4M | +0.1M | +2.1M | +0.3M | +4.1M |
| `power_plus_pledge_2m` | +1.3M | -2.6M | -1.1M | -1.0M | +3.5M |
| `issue_57_fee_10k` | +2.5M | +0.1M | +1.9M | +0.3M | +5.1M |
| `locked_pay_2m` | +2.0M | -2.4M | +0.7M | -2.4M | +4.8M |
| `issue_59_fee_10k` | +2.6M | +0.1M | +1.6M | +0.1M | +5.0M |

## Stress tests

Net benefit of the 15 leading designs, ADA a year, when one thing about the world is changed. The official ranking uses the central assumptions; these checks do not establish that its ordering survives other assumptions. The paid-outreach comparison above discovers leaders under both cases. In brackets: a newcomer's share of all that is paid; the ADA it pledges counts as skin in the game like any DRep's, since its value rides on how the newcomer votes. Columns of one table are on the same seeds; with so few, small differences can be luck.

On 20 seeds:

- `central_abstainers_stay` (`central` reactions): Always-abstain holders move no sooner because DReps pay.
- `central_size_pull` (`central` reactions): Delegators favour large DReps more (exponent 1.00, not 0.72).

| design | `central` | `central_abstainers_stay` | `central_size_pull` |
|---|---|---|---|
| `budget_plus_fee_2m_fee_10k` | +7.7M | +7.7M | +5.5M |
| `issue_66_2m_fee_10k` | +6.6M | +6.6M | +6.9M |
| `budget_plus_fee_1m_fee_10k` | +6.3M | +6.3M | +5.3M |
| `issue_66_1m_fee_10k` | +6.6M | +6.6M | +6.7M |
| `budget_plus_fee_5m_fee_10k` | +6.6M | +6.6M | +3.5M |
| `issue_66_5m_fee_10k` | +5.8M | +5.8M | +5.8M |
| `issue_60_2m` | +4.9M | +4.9M | +4.1M |
| `issue_56_2m` | +4.7M | +4.7M | +4.8M |
| `locked_three_pots_5m` | +4.9M | +4.9M | +4.1M |
| `locked_three_pots_2m` | +4.4M | +4.4M | +4.3M |
| `issue_58_fee_10k` | +4.4M | +4.4M | +3.9M |
| `power_plus_pledge_2m` | +3.6M | +3.6M | +3.5M |
| `issue_57_fee_10k` | +4.8M | +4.8M | +4.6M |
| `locked_pay_2m` | +4.3M | +4.3M | +3.2M |
| `issue_59_fee_10k` | +4.6M | +4.6M | +4.0M |

On 10 seeds:

- `central_no_retention` (`central` reactions): Pay still encourages voting but no longer directly reduces stopping.
- `central_no_reach` (`central` reactions): Promotion has no effect. Delegators can still prefer active DReps.
- `central_whale` (`central` reactions): A newcomer with 100M ADA that wants 5% a year.
- `central_whale_split` (`central` reactions): A newcomer with 100M ADA that wants 1% a year, as up to 20 DReps, expecting 73 more epochs of pay after the programme.
- `central_poor` (`central` reactions): DReps can pledge up to 2× what they hold, only what can be traced.
- `central_rich` (`central` reactions): DReps can pledge up to 7× what they hold, at least 1.0% of their voting power.

| design | `central` | `central_no_retention` | `central_no_reach` | `central_whale` | `central_whale_split` | `central_poor` | `central_rich` |
|---|---|---|---|---|---|---|---|
| `budget_plus_fee_2m_fee_10k` | +8.3M | +6.4M | +3.0M | +7.8M (11%) | +8.5M (35%) | +6.2M | +9.2M |
| `issue_66_2m_fee_10k` | +7.7M | +7.2M | +3.8M | +8.3M (7%) | +7.8M (34%) | +6.2M | +9.0M |
| `budget_plus_fee_1m_fee_10k` | +6.3M | +5.4M | +2.9M | +6.7M (6%) | +6.9M (32%) | +6.0M | +7.3M |
| `issue_66_1m_fee_10k` | +7.1M | +6.3M | +4.1M | +7.0M (3%) | +7.8M (31%) | +5.3M | +8.2M |
| `budget_plus_fee_5m_fee_10k` | +7.5M | +5.7M | +0.0M | +7.0M (18%) | +9.2M (41%) | +4.9M | +10.9M |
| `issue_66_5m_fee_10k` | +6.9M | +5.6M | +1.9M | +7.4M (17%) | +8.6M (38%) | +4.3M | +10.3M |
| `issue_60_2m` | +6.0M | +5.1M | +3.8M | +5.7M (4%) | +4.8M (33%) | +4.4M | +6.2M |
| `issue_56_2m` | +5.0M | +4.7M | +2.8M | +5.3M (8%) | +6.3M (36%) | +4.3M | +6.2M |
| `locked_three_pots_5m` | +5.4M | +4.1M | +2.4M | +5.4M (3%) | +7.8M (28%) | +3.3M | +5.6M |
| `locked_three_pots_2m` | +4.9M | +4.6M | +2.8M | +4.7M (0%) | +6.5M (19%) | +4.0M | +4.9M |
| `issue_58_fee_10k` | +4.1M | +4.4M | +3.0M | +4.3M (0%) | +5.2M (9%) | +4.3M | +4.4M |
| `power_plus_pledge_2m` | +3.5M | +4.4M | +2.2M | +4.1M (11%) | +5.1M (37%) | +3.2M | +6.2M |
| `issue_57_fee_10k` | +5.1M | +4.1M | +3.5M | +4.9M (0%) | +5.3M (12%) | +3.7M | +4.7M |
| `locked_pay_2m` | +4.8M | +3.6M | +1.8M | +4.8M (0%) | +4.9M (1%) | +4.8M | +4.8M |
| `issue_59_fee_10k` | +5.0M | +4.5M | +2.6M | +5.0M (0%) | +4.9M (0%) | +5.0M | +5.0M |

### What changes when one effect is removed?

Score change in M ADA per year against the central case on the same seeds, with a paired 95% Monte Carlo interval. Negative means the design loses value when the assumption is removed. These short tests screen for sensitivity.

| design | central_no_retention | central_no_reach |
|---|---|---|
| `budget_plus_fee_2m_fee_10k` | -1.86 ± 0.96 | -5.27 ± 0.78 |
| `issue_66_2m_fee_10k` | -0.50 ± 1.03 | -3.86 ± 1.48 |
| `budget_plus_fee_1m_fee_10k` | -0.89 ± 0.66 | -3.43 ± 1.16 |
| `issue_66_1m_fee_10k` | -0.88 ± 0.77 | -3.05 ± 1.24 |
| `budget_plus_fee_5m_fee_10k` | -1.74 ± 1.31 | -7.47 ± 1.31 |
| `issue_66_5m_fee_10k` | -1.26 ± 1.08 | -4.97 ± 1.86 |
| `issue_60_2m` | -0.88 ± 0.67 | -2.23 ± 1.57 |
| `issue_56_2m` | -0.31 ± 0.99 | -2.18 ± 1.11 |
| `locked_three_pots_5m` | -1.30 ± 0.91 | -3.04 ± 1.10 |
| `locked_three_pots_2m` | -0.28 ± 0.89 | -2.03 ± 0.89 |
| `issue_58_fee_10k` | +0.27 ± 0.76 | -1.15 ± 0.89 |
| `power_plus_pledge_2m` | +0.89 ± 1.21 | -1.32 ± 1.13 |
| `issue_57_fee_10k` | -0.94 ± 0.58 | -1.59 ± 0.88 |
| `locked_pay_2m` | -1.16 ± 0.90 | -3.01 ± 0.79 |
| `issue_59_fee_10k` | -0.58 ± 0.90 | -2.46 ± 0.90 |

## What the leaders do to today's DReps

Exact arithmetic on the current snapshot, no behaviour change. *To 10 best paid*: their share of the DReps' pay. *Outsider's take*: the most of the pay an outsider could take with 89M ADA of its own, as much as the largest account holds, as one DRep or across 2 to 5,000 equal DReps. *Insider group gain* includes all followers. *Operator gain* counts only the award and yield on traced self-stake. Each is the largest extra share found across all incumbents at 2, 5, 10 or 20 equal parts with full voting either way (allowing more identities can raise it; 75-part sensitivity is in `results/static.csv`). The two maxima can come from different actors. *Delegators paid* counts delegating accounts paid anything at all, one CIP-159 deposit each. `results/static.csv` has every design.

| design | DReps paid | largest award / epoch | to 10 best paid | outsider's take | of which from splitting | insider group gain | operator gain | delegators paid |
|---|---|---|---|---|---|---|---|---|
| `budget_plus_fee_2m_fee_10k` | 83 | 4,298 | 51% | 57% | 6% | 29.5% | 29.5% |  |
| `issue_66_2m_fee_10k` | 89 | 4,241 | 52% | 54% | 1% | 22.0% | 22.0% |  |
| `budget_plus_fee_1m_fee_10k` | 83 | 2,522 | 51% | 57% | 6% | 29.5% | 29.5% |  |
| `issue_66_1m_fee_10k` | 89 | 2,488 | 52% | 54% | 1% | 22.0% | 22.0% |  |
| `budget_plus_fee_5m_fee_10k` | 83 | 9,627 | 51% | 57% | 6% | 29.5% | 29.5% |  |
| `issue_66_5m_fee_10k` | 89 | 9,498 | 52% | 54% | 1% | 22.0% | 22.0% |  |
| `issue_60_2m` | 89 | 2,454 | 39% | 54% | 18% | 21.7% | 21.7% |  |
| `issue_56_2m` | 90 | 3,434 | 53% | 54% | 1% | 24.4% | 24.4% |  |
| `locked_three_pots_5m` | 100 | 5,081 | 41% | 42% | 8% | 9.5% | 9.5% |  |
| `locked_three_pots_2m` | 100 | 2,033 | 41% | 42% | 8% | 9.5% | 9.5% |  |
| `issue_58_fee_10k` | 89 | 515 | 39% | 54% | 18% | 21.7% | 21.7% |  |
| `power_plus_pledge_2m` | 83 | 3,553 | 51% | 57% | 6% | 29.5% | 29.5% |  |
| `issue_57_fee_10k` | 89 | 652 | 48% | 46% | 1% | 25.2% | 25.2% |  |
| `locked_pay_2m` | 100 | 395 | 14% | 26% | 24% | 24.2% | 24.2% |  |
| `issue_59_fee_10k` | 100 | 258 | 29% | 20% | 15% | 31.9% | 31.9% |  |

## Proposer fees and missing actions

Proposers fund these payouts, or their part of them where a budget pays the rest. What they pay costs the Treasury nothing directly. Beside a budget, a fee also raises the score by spreading the budget over fewer votes. A fee requires a ledger change. In the model, higher fees deter more proposals. Lower fees allow more governance actions but leave a smaller reward pot. Proposers could include fees in withdrawal requests. Ratified Treasury Withdrawals accounted for 70 of 167 actions at epoch 673 (42%). The score excludes this possible pass-through and the value of deterred proposals, including non-Treasury actions. The table divides positive central scores by the expected number deterred. At this average harm per missing action the score would reach zero. Zero means the design already scores at or below zero.

| design | paid by proposers incl. delivery (ADA/year, 95% interval) | expected actions forgone / year | break-even loss per action (ADA) |
|---|---|---|---|
| `budget_plus_fee_2m_fee_10k` | 421,424 ± 4,495 | 42.0 | 164,612 |
| `issue_66_2m_fee_10k` | 421,424 ± 4,495 | 42.0 | 152,005 |
| `budget_plus_fee_1m_fee_10k` | 422,603 ± 7,661 | 42.0 | 145,960 |
| `issue_66_1m_fee_10k` | 422,603 ± 7,661 | 42.0 | 141,195 |
| `budget_plus_fee_5m_fee_10k` | 420,497 ± 2,007 | 42.0 | 139,871 |
| `issue_66_5m_fee_10k` | 420,497 ± 2,007 | 42.0 | 128,275 |
| `issue_58_fee_10k` | 429,400 ± 25,911 | 42.0 | 102,328 |
| `issue_57_fee_10k` | 429,400 ± 25,911 | 42.0 | 99,946 |
| `issue_59_fee_10k` | 429,400 ± 25,911 | 42.0 | 98,496 |
| `locked_pay_fee_fee_10k` | 429,400 ± 25,911 | 42.0 | 98,342 |
| `issue_55_fee_10k` | 429,400 ± 25,911 | 42.0 | 92,297 |
| `issue_67_fee_10k` | 429,400 ± 25,911 | 42.0 | 83,321 |
| `issue_47_fee_10k` | 429,400 ± 25,911 | 42.0 | 77,504 |
| `issue_57_fee_5k` | 304,900 ± 17,413 | 24.6 | 124,524 |
| `issue_58_fee_5k` | 304,900 ± 17,413 | 24.6 | 123,522 |
| `proposer_fee_fee_10k` | 429,400 ± 25,911 | 42.0 | 71,983 |
| `issue_59_fee_5k` | 304,900 ± 17,413 | 24.6 | 116,997 |
| `locked_pay_fee_fee_5k` | 304,900 ± 17,413 | 24.6 | 106,445 |
| `issue_55_fee_5k` | 304,900 ± 17,413 | 24.6 | 105,395 |
| `issue_48_fee_10k` | 429,400 ± 25,911 | 42.0 | 57,120 |
| `issue_68_fee_10k` | 429,401 ± 25,911 | 42.0 | 53,429 |
| `issue_47_fee_5k` | 304,900 ± 17,413 | 24.6 | 89,512 |
| `issue_67_fee_5k` | 304,900 ± 17,413 | 24.6 | 88,006 |
| `issue_34_fee_10k` | 429,460 ± 25,911 | 42.0 | 49,570 |
| `issue_31_fee_10k` | 428,995 ± 25,936 | 42.0 | 49,342 |
| `issue_26_fee_10k` | 429,444 ± 25,919 | 42.0 | 49,034 |
| `proposer_fee_fee_5k` | 304,900 ± 17,413 | 24.6 | 81,515 |
| `issue_33_fee_10k` | 428,991 ± 25,939 | 42.0 | 45,491 |
| `issue_61_fee_10k` | 429,400 ± 25,911 | 42.0 | 45,212 |
| `issue_30_fee_10k` | 429,417 ± 25,924 | 42.0 | 44,751 |
| `issue_28_fee_10k` | 429,471 ± 25,911 | 42.0 | 44,135 |
| `issue_12_fee_10k` | 429,468 ± 25,911 | 42.0 | 43,906 |
| `issue_25_fee_10k` | 429,465 ± 25,911 | 42.0 | 43,347 |
| `issue_18_fee_10k` | 429,465 ± 25,911 | 42.0 | 42,359 |
| `issue_32_fee_10k` | 426,321 ± 26,033 | 42.0 | 41,790 |
| `issue_44_fee_10k` | 429,400 ± 25,911 | 42.0 | 40,187 |
| `issue_24_fee_10k` | 314,492 ± 18,273 | 42.0 | 39,132 |
| `issue_48_fee_5k` | 304,900 ± 17,413 | 24.6 | 62,002 |
| `issue_27_fee_10k` | 344,771 ± 20,317 | 42.0 | 35,961 |
| `issue_17_fee_10k` | 344,773 ± 20,345 | 42.0 | 35,487 |
| `issue_45_fee_10k` | 429,400 ± 25,911 | 42.0 | 33,436 |
| `issue_20_fee_10k` | 364,484 ± 21,882 | 42.0 | 30,364 |
| `issue_19_fee_10k` | 429,461 ± 25,911 | 42.0 | 29,174 |
| `issue_57_fee_1k` | 80,850 ± 4,432 | 5.6 | 215,418 |
| `issue_68_fee_5k` | 304,901 ± 17,413 | 24.6 | 49,075 |
| `issue_37_fee_10k` | 429,400 ± 25,911 | 42.0 | 27,871 |
| `issue_58_fee_1k` | 80,850 ± 4,432 | 5.6 | 203,706 |
| `issue_33_fee_5k` | 304,431 ± 17,432 | 24.6 | 44,567 |
| `issue_31_fee_5k` | 304,422 ± 17,432 | 24.6 | 44,484 |
| `issue_12_fee_5k` | 304,967 ± 17,413 | 24.6 | 44,110 |
| `issue_61_fee_5k` | 304,900 ± 17,413 | 24.6 | 43,493 |
| `issue_21_fee_10k` | 314,979 ± 18,639 | 42.0 | 25,036 |
| `issue_66_10m_fee_10k` | 420,139 ± 1,044 | 42.0 | 24,747 |
| `issue_10_fee_10k` | 429,469 ± 25,911 | 42.0 | 24,709 |
| `issue_18_fee_5k` | 304,964 ± 17,413 | 24.6 | 41,166 |
| `issue_24_fee_5k` | 208,301 ± 11,540 | 24.6 | 40,480 |
| `issue_59_fee_1k` | 80,850 ± 4,432 | 5.6 | 176,988 |
| `issue_34_fee_5k` | 304,958 ± 17,413 | 24.6 | 40,120 |
| `issue_35_fee_10k` | 429,401 ± 25,911 | 42.0 | 23,419 |
| `proposer_fee_delegators_fee_10k` | 429,466 ± 25,910 | 42.0 | 23,209 |
| `issue_44_fee_5k` | 304,900 ± 17,413 | 24.6 | 39,562 |
| `issue_26_fee_5k` | 304,956 ± 17,416 | 24.6 | 38,758 |
| `issue_25_fee_5k` | 304,963 ± 17,413 | 24.6 | 38,624 |
| `issue_9_fee_5k` | 304,958 ± 17,413 | 24.6 | 38,014 |
| `issue_55_fee_1k` | 80,850 ± 4,432 | 5.6 | 165,236 |
| `issue_45_fee_5k` | 304,880 ± 17,416 | 24.6 | 36,241 |
| `issue_22_fee_10k` | 338,682 ± 20,481 | 42.0 | 21,069 |
| `issue_42_fee_10k` | 429,400 ± 25,911 | 42.0 | 21,032 |
| `issue_28_fee_5k` | 304,970 ± 17,413 | 24.6 | 35,886 |
| `proposer_fee_fee_1k` | 80,850 ± 4,432 | 5.6 | 146,758 |
| `issue_52_fee_5k` | 304,958 ± 17,413 | 24.6 | 33,208 |
| `issue_23_fee_10k` | 369,026 ± 22,439 | 42.0 | 19,130 |
| `issue_32_fee_5k` | 302,018 ± 17,549 | 24.6 | 32,573 |
| `locked_pay_fee_fee_1k` | 80,850 ± 4,432 | 5.6 | 139,270 |
| `budget_plus_fee_10m_fee_10k` | 420,139 ± 1,044 | 42.0 | 18,183 |
| `proposer_fee_delegators_fee_5k` | 304,975 ± 17,411 | 24.6 | 28,649 |
| `issue_8_fee_5k` | 304,964 ± 17,413 | 24.6 | 28,101 |
| `issue_43_fee_10k` | 429,400 ± 25,911 | 42.0 | 16,394 |
| `issue_47_fee_1k` | 80,850 ± 4,432 | 5.6 | 121,707 |
| `issue_37_fee_5k` | 304,900 ± 17,413 | 24.6 | 27,641 |
| `issue_30_fee_5k` | 304,934 ± 17,419 | 24.6 | 27,436 |
| `issue_11_fee_5k` | 304,963 ± 17,413 | 24.6 | 25,493 |
| `issue_48_fee_1k` | 80,850 ± 4,432 | 5.6 | 109,393 |
| `issue_52_fee_10k` | 429,459 ± 25,911 | 42.0 | 14,509 |
| `issue_46_fee_10k` | 429,462 ± 25,911 | 42.0 | 14,253 |
| `issue_17_fee_5k` | 238,415 ± 13,423 | 24.6 | 24,142 |
| `issue_19_fee_5k` | 304,960 ± 17,413 | 24.6 | 23,751 |
| `issue_42_fee_5k` | 304,878 ± 17,417 | 24.6 | 22,006 |
| `issue_9_fee_10k` | 429,458 ± 25,911 | 42.0 | 11,788 |
| `issue_61_fee_1k` | 80,850 ± 4,432 | 5.6 | 86,076 |
| `issue_45_fee_1k` | 80,850 ± 4,432 | 5.6 | 82,787 |
| `issue_15_fee_10k` | 429,461 ± 25,911 | 42.0 | 10,720 |
| `issue_10_fee_5k` | 304,967 ± 17,413 | 24.6 | 17,767 |
| `issue_27_fee_5k` | 238,010 ± 13,290 | 24.6 | 17,547 |
| `issue_11_fee_10k` | 429,460 ± 25,911 | 42.0 | 10,057 |
| `issue_44_fee_1k` | 80,850 ± 4,432 | 5.6 | 73,210 |
| `issue_51_fee_1k` | 80,850 ± 4,432 | 5.6 | 71,342 |
| `issue_21_fee_5k` | 216,217 ± 12,058 | 24.6 | 15,977 |
| `issue_34_fee_1k` | 80,905 ± 4,432 | 5.6 | 69,726 |
| `issue_13_fee_10k` | 429,400 ± 25,911 | 42.0 | 7,932 |
| `issue_10_fee_1k` | 80,917 ± 4,432 | 5.6 | 58,106 |
| `issue_8_fee_1k` | 80,910 ± 4,432 | 5.6 | 56,906 |
| `issue_8_fee_10k` | 429,460 ± 25,911 | 42.0 | 7,605 |
| `issue_23_fee_5k` | 259,671 ± 15,003 | 24.6 | 12,840 |
| `issue_68_fee_1k` | 80,851 ± 4,432 | 5.6 | 55,344 |
| `issue_18_fee_1k` | 80,910 ± 4,432 | 5.6 | 54,982 |
| `issue_16_fee_1k` | 80,910 ± 4,432 | 5.6 | 53,377 |
| `issue_11_fee_1k` | 80,910 ± 4,432 | 5.6 | 52,545 |
| `issue_67_fee_1k` | 80,850 ± 4,432 | 5.6 | 48,408 |
| `issue_43_fee_5k` | 304,888 ± 17,415 | 24.6 | 10,843 |
| `issue_16_fee_10k` | 429,458 ± 25,911 | 42.0 | 6,255 |
| `issue_19_fee_1k` | 80,910 ± 4,432 | 5.6 | 45,944 |
| `issue_32_fee_1k` | 79,540 ± 4,504 | 5.6 | 45,178 |
| `issue_25_fee_1k` | 80,910 ± 4,432 | 5.6 | 44,454 |
| `issue_20_fee_5k` | 251,839 ± 14,299 | 24.6 | 9,234 |
| `issue_33_fee_1k` | 80,670 ± 4,446 | 5.6 | 37,125 |
| `issue_52_fee_1k` | 80,909 ± 4,432 | 5.6 | 36,745 |
| `issue_35_fee_5k` | 304,901 ± 17,413 | 24.6 | 7,836 |
| `issue_13_fee_1k` | 80,850 ± 4,432 | 5.6 | 33,300 |
| `issue_22_fee_5k` | 234,863 ± 13,282 | 24.6 | 7,572 |
| `issue_37_fee_1k` | 80,850 ± 4,432 | 5.6 | 32,209 |
| `issue_9_fee_1k` | 80,909 ± 4,432 | 5.6 | 32,065 |
| `proposer_fee_delegators_fee_1k` | 80,930 ± 4,430 | 5.6 | 31,842 |
| `issue_15_fee_5k` | 304,960 ± 17,413 | 24.6 | 7,181 |
| `issue_28_fee_1k` | 80,917 ± 4,432 | 5.6 | 30,617 |
| `issue_46_fee_5k` | 304,943 ± 17,416 | 24.6 | 6,905 |
| `issue_26_fee_1k` | 80,910 ± 4,432 | 5.6 | 29,602 |
| `issue_23_fee_1k` | 68,926 ± 3,789 | 5.6 | 24,671 |
| `issue_31_fee_1k` | 80,666 ± 4,446 | 5.6 | 24,366 |
| `issue_43_fee_1k` | 80,849 ± 4,432 | 5.6 | 23,088 |
| `issue_17_fee_1k` | 59,881 ± 3,186 | 5.6 | 20,233 |
| `issue_27_fee_1k` | 59,784 ± 3,183 | 5.6 | 19,792 |
| `issue_24_fee_1k` | 47,073 ± 2,426 | 5.6 | 18,402 |
| `issue_12_fee_1k` | 80,912 ± 4,432 | 5.6 | 16,810 |
| `issue_35_fee_1k` | 80,851 ± 4,432 | 5.6 | 14,299 |
| `issue_16_fee_5k` | 304,959 ± 17,413 | 24.6 | 3,070 |
| `issue_46_fee_1k` | 80,908 ± 4,432 | 5.6 | 10,817 |
| `issue_22_fee_1k` | 62,317 ± 3,354 | 5.6 | 10,419 |
| `issue_21_fee_1k` | 55,011 ± 2,926 | 5.6 | 9,863 |
| `issue_20_fee_1k` | 67,017 ± 3,625 | 5.6 | 7,425 |
| `issue_15_fee_1k` | 80,910 ± 4,432 | 5.6 | 6,408 |
| `issue_42_fee_1k` | 80,850 ± 4,432 | 5.6 | 0 |
| `issue_13_fee_5k` | 304,900 ± 17,413 | 24.6 | 0 |
| `issue_30_fee_1k` | 80,910 ± 4,432 | 5.6 | 0 |
| `issue_51_fee_5k` | 304,900 ± 17,413 | 24.6 | 0 |
| `issue_51_fee_10k` | 429,400 ± 25,911 | 42.0 | 0 |
| `issue_66_20m_fee_10k` | 419,948 ± 533 | 42.0 | 0 |
| `budget_plus_fee_20m_fee_10k` | 419,948 ± 533 | 42.0 | 0 |

## How to read this

- The unpaid world is fitted to chain history and tested on held-out epochs. How people react to money is **assumed**: four reactions, each at low, central and high strength. A result that holds only in `high` is a hope, not a finding.
- Spending is simulated. The split penalty uses a snapshot and a limited set of strategies. The score is a valuation under assumptions, not treasury income.
- Pledge comes from accounts linked to a DRep on chain (the funder of its registration, its declared payment address). That misses ADA the DRep holds elsewhere and can count ADA that is not the DRep's. A real programme needs signed declarations.
- A hard cap on voting power is simulated mechanically: delegators of a capped DRep are not modelled as moving away, so its cost in participation is an upper bound.
- Intervals describe simulation noise. They do not cover model uncertainty or selection among designs.
- Only real-world data can measure the reactions. `METHODS.md` describes how a programme could be set up to measure them.
