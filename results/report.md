# RSS-Gov results

Method R23.2 · Epoch 673 · 73 epochs per run. Treasury rules have annual ceilings of 1M, 2M, 5M, 10M, 20M ADA. Rules paid only by a fee charge proposers per action and have zero direct Treasury cost. Rules with a fee on top of a budget draw on both the Treasury and proposers. Total simulated payouts include delivery and may differ from available funding. See [the method](../METHODS.md) and [interactive results](site/index.html).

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
| Treasury cost | Direct cost to the Treasury per year (ADA) | lower | 0.5 M ADA a year | what the Treasury pays in the simulated runs, delivery included | the programme's own books |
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

One score per design: what its gains are worth at the values in `config.yaml` (`ranking`), minus direct Treasury cost, a penalty for the extra group share found by splitting into several DReps and a cost for each governance action a proposer fee is expected to put off, in ADA a year, with the `central` reactions, over the programme (73 epochs). *Big loss if weak* marks a design that with the weakest reactions (`low`) loses more than 50% of its annual Treasury cost. For fee-only designs the loss limit is zero. A 95% interval touching the threshold is uncertain. *Capture raises score* marks a design whose net benefit rises in a `central` whale stress test while one newcomer takes at least 25% of payouts (mostly via its own pledge). A share without *yes* means that it takes that much and the net benefit does not rise. Neither mark changes rank. Values are judgements, not measurements: 1M ADA a year for 1 point of participation, 1.25M for 1 more DRep holding over 67% of the power, 4.5M for 1 point of pledge backing. Each ADA paid from the Treasury counts as one ADA of cost. Proposer fees contribute zero direct Treasury cost. The Sybil penalty is 1 × split gain × total annual payouts including delivery, whoever pays. Each governance action put off costs 50,000 ADA, a stated default like the other values (Phase 2 will test a range). Paying nothing scores 0. ± is the 95% interval over the same seeds for every design.

*First 36 epochs*: the same runs read after their first 36 epochs, what an interim review would see. *Behind the best*: the most it falls short of the best design in any one scenario. *Pays off from*: the share of these values at which its gains cover its costs with the `central` reactions. *First*: how often it ranks first when every value, costs included, moves by up to 50% either way.

Of 778 designs, 491 show a big loss if weak, 193 are uncertain and 94 clear the threshold. The table shows the first 25 and paying nothing.

| rank | design | idea | `central` | `low` | `high` | big loss if weak | capture raises score | first 36 epochs | behind the best | pays off from | first, values ±50% | needs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `issue_75_10m` |  | +5.3M ± 0.4M | +1.3M | +19.9M | no | 51% | +2.9M | 5.3M | 0.38× | 85% | CIP-159 |
| 2 | `issue_75_20m` |  | +5.3M ± 0.4M | +1.3M | +14.4M | no | 50% | +2.9M | 10.8M | 0.38× | 0% | CIP-159 |
| 3 | `issue_75_5m` |  | +5.3M ± 0.4M | +1.3M | +21.7M | no | yes (47%) | +2.9M | 3.5M | 0.38× | 0% | CIP-159 |
| 4 | `issue_74_10m` |  | +5.0M ± 0.4M | +1.3M | +18.7M | no | 49% | +2.8M | 6.5M | 0.40× | 0% | CIP-159 |
| 5 | `issue_74_20m` |  | +5.0M ± 0.4M | +1.3M | +13.0M | no | 49% | +2.8M | 12.2M | 0.40× | 0% | CIP-159 |
| 6 | `issue_74_5m` |  | +5.0M ± 0.4M | +1.3M | +21.2M | no | yes (42%) | +2.8M | 4.0M | 0.40× | 0% | CIP-159 |
| 7 | `issue_75_2m` |  | +4.9M ± 0.4M | +1.3M | +14.7M | no | yes (40%) | +3.0M | 10.5M | 0.33× | 4% | CIP-159 |
| 8 | `issue_73_10m` |  | +4.8M ± 0.4M | +1.2M | +18.6M | no | 51% | +3.0M | 6.6M | 0.37× | 0% | CIP-159 |
| 9 | `issue_73_20m` |  | +4.8M ± 0.4M | +1.2M | +13.8M | no | 50% | +3.0M | 11.4M | 0.37× | 0% | CIP-159 |
| 10 | `issue_73_5m` |  | +4.8M ± 0.4M | +1.2M | +20.8M | no | yes (44%) | +3.0M | 4.4M | 0.37× | 0% | CIP-159 |
| 11 | `issue_69_2m` |  | +4.8M ± 0.4M | +1.1M | +14.5M | no | yes (33%) | +2.9M | 10.7M | 0.34× | 0% | CIP-159 |
| 12 | `issue_72_10m` |  | +4.8M ± 0.4M | +1.2M | +20.4M | no | yes (47%) | +2.9M | 4.8M | 0.46× | 0% | CIP-159 |
| 13 | `issue_72_20m` |  | +4.8M ± 0.4M | +1.2M | +11.3M | no | yes (26%) | +2.9M | 13.9M | 0.46× | 0% | CIP-159 |
| 14 | `issue_72_5m` |  | +4.8M ± 0.4M | +1.2M | +19.9M | no | yes (40%) | +2.9M | 5.3M | 0.46× | 0% | CIP-159 |
| 15 | `issue_73_2m` |  | +4.7M ± 0.4M | +1.2M | +14.9M | no | yes (38%) | +3.0M | 10.3M | 0.34× | 0% | CIP-159 |
| 16 | `issue_60_2m` |  | +4.7M ± 0.4M | +1.3M | +11.5M | no | 33% | +2.7M | 13.6M | 0.34× | 2% | CIP-159 |
| 17 | `issue_74_2m` |  | +4.7M ± 0.4M | +1.3M | +14.4M | no | yes (36%) | +2.9M | 10.8M | 0.34× | 0% | CIP-159 |
| 18 | `issue_72_2m` |  | +4.7M ± 0.4M | +1.2M | +13.0M | no | yes (30%) | +3.1M | 12.2M | 0.34× | 0% | CIP-159 |
| 19 | `issue_70_2m` |  | +4.6M ± 0.4M | +1.2M | +13.9M | no | yes (30%) | +3.1M | 11.3M | 0.35× | 0% | CIP-159 |
| 20 | `issue_71_2m` |  | +4.6M ± 0.4M | +1.3M | +15.1M | no | yes (38%) | +3.3M | 10.1M | 0.35× | 2% | CIP-159 |
| 21 | `issue_56_2m` |  | +4.5M ± 0.4M | +0.8M | +14.1M | no | yes (36%) | +2.5M | 11.1M | 0.35× | 0% | CIP-159 |
| 22 | `power_plus_pledge_2m` | Half by voting power, half by pledge | +4.3M ± 0.4M | +0.6M | +15.1M | no | yes (37%) | +1.8M | 10.1M | 0.38× | 0% | CIP-159 |
| 23 | `issue_73_1m` |  | +4.2M ± 0.4M | +1.2M | +10.8M | no | yes (30%) | +3.1M | 14.4M | 0.23× | 2% | CIP-159 |
| 24 | `issue_69_1m` |  | +4.2M ± 0.4M | +1.6M | +9.7M | no |  | +2.9M | 15.5M | 0.23× | 0% | CIP-159 |
| 25 | `pledge_pot_grows_2m` | Half by voting power; the pledge half grows with pledge, up to 8% a year on it | +4.1M ± 0.4M | +0.5M | +14.4M | no | yes (37%) | +1.5M | 10.7M | 0.40× | 0% | CIP-159 |
| 283 | paying nothing |  | +0.0M ± 0.0M | +0.0M | +0.0M | no |  | +0.0M | 25.2M |  | 0% |  |

## Designs that lock pay

These designs pay DReps above a size in ADA locked as their own pledge until the programme ends (`lock_above_ada`), which is meant to keep that pay from attracting delegators. No one has tested this, and a DRep could spend other ADA instead. So the score assumes that 25% of the locked pay attracts delegators as spendable pay does. That share is an assumption too. Beside it, on the same seeds, stand a lock that holds in full and one that fails: a design that is only good while the lock holds is only as sure as the lock. With weak and strong reactions, over the first months, and in the tables of single reactions and stress tests, these designs were only run with a lock that holds.

| rank | design | lock holds | 25% leaks (the score) | lock fails |
|---|---|---|---|---|
| 1 | `issue_75_10m` | +5.2M ± 0.4M | +5.3M ± 0.4M | +4.3M ± 0.4M |
| 2 | `issue_75_20m` | +5.2M ± 0.4M | +5.3M ± 0.4M | +4.3M ± 0.4M |
| 3 | `issue_75_5m` | +5.2M ± 0.4M | +5.3M ± 0.4M | +4.3M ± 0.4M |
| 4 | `issue_74_10m` | +5.2M ± 0.4M | +5.0M ± 0.4M | +4.3M ± 0.4M |
| 5 | `issue_74_20m` | +5.2M ± 0.4M | +5.0M ± 0.4M | +4.3M ± 0.4M |
| 6 | `issue_74_5m` | +5.2M ± 0.4M | +5.0M ± 0.4M | +4.3M ± 0.4M |
| 7 | `issue_75_2m` | +5.0M ± 0.4M | +4.9M ± 0.4M | +4.1M ± 0.4M |
| 8 | `issue_73_10m` | +5.1M ± 0.4M | +4.8M ± 0.4M | +4.3M ± 0.4M |
| 9 | `issue_73_20m` | +5.1M ± 0.4M | +4.8M ± 0.4M | +4.3M ± 0.4M |
| 10 | `issue_73_5m` | +5.1M ± 0.4M | +4.8M ± 0.4M | +4.3M ± 0.4M |
| 11 | `issue_69_2m` | +5.1M ± 0.4M | +4.8M ± 0.4M | +4.4M ± 0.4M |
| 12 | `issue_72_10m` | +5.2M ± 0.4M | +4.8M ± 0.4M | +4.2M ± 0.4M |
| 13 | `issue_72_20m` | +5.2M ± 0.4M | +4.8M ± 0.4M | +4.2M ± 0.4M |
| 14 | `issue_72_5m` | +5.2M ± 0.4M | +4.8M ± 0.4M | +4.2M ± 0.4M |
| 15 | `issue_73_2m` | +5.1M ± 0.4M | +4.7M ± 0.4M | +4.3M ± 0.4M |
| 17 | `issue_74_2m` | +5.0M ± 0.4M | +4.7M ± 0.4M | +4.2M ± 0.4M |
| 18 | `issue_72_2m` | +4.8M ± 0.4M | +4.7M ± 0.4M | +4.0M ± 0.4M |
| 19 | `issue_70_2m` | +5.1M ± 0.4M | +4.6M ± 0.4M | +3.9M ± 0.4M |
| 20 | `issue_71_2m` | +4.9M ± 0.4M | +4.6M ± 0.4M | +3.7M ± 0.3M |
| 23 | `issue_73_1m` | +4.4M ± 0.4M | +4.2M ± 0.4M | +3.6M ± 0.3M |
| 24 | `issue_69_1m` | +4.5M ± 0.4M | +4.2M ± 0.4M | +3.2M ± 0.3M |
| 26 | `issue_71_1m` | +4.3M ± 0.4M | +4.1M ± 0.4M | +3.6M ± 0.4M |
| 28 | `issue_70_5m` | +4.5M ± 0.4M | +4.0M ± 0.5M | +3.3M ± 0.4M |
| 30 | `issue_69_5m` | +4.1M ± 0.4M | +3.9M ± 0.5M | +3.3M ± 0.4M |
| 31 | `issue_72_1m` | +4.1M ± 0.4M | +3.9M ± 0.4M | +3.3M ± 0.4M |
| 33 | `issue_74_1m` | +4.0M ± 0.4M | +3.8M ± 0.4M | +3.2M ± 0.4M |
| 34 | `issue_70_1m` | +4.1M ± 0.4M | +3.8M ± 0.4M | +3.1M ± 0.4M |
| 36 | `issue_75_1m` | +4.1M ± 0.4M | +3.7M ± 0.4M | +3.1M ± 0.4M |
| 43 | `issue_71_5m` | +4.2M ± 0.5M | +3.6M ± 0.4M | +2.1M ± 0.4M |
| 75 | `locked_pay_2m` | +4.1M ± 0.3M | +2.4M ± 0.4M | +0.5M ± 0.3M |
| 79 | `locked_pay_1m` | +3.7M ± 0.3M | +2.3M ± 0.3M | +1.0M ± 0.3M |
| 94 | `locked_three_pots_1m` | +3.9M ± 0.4M | +1.9M ± 0.3M | +0.3M ± 0.4M |
| 103 | `locked_three_pots_2m` | +4.4M ± 0.3M | +1.7M ± 0.3M | -0.3M ± 0.3M |
| 143 | `locked_pay_fee_fee_10k` | +1.4M ± 0.4M | +1.0M ± 0.4M | +0.1M ± 0.4M |
| 173 | `locked_pay_fee_fee_5k` | +1.2M ± 0.3M | +0.8M ± 0.3M | +0.0M ± 0.3M |
| 200 | `locked_pay_fee_fee_1k` | +0.6M ± 0.3M | +0.5M ± 0.3M | +0.2M ± 0.3M |
| 219 | `locked_three_pots_5m` | +4.5M ± 0.4M | +0.4M ± 0.3M | -1.8M ± 0.4M |
| 286 | `locked_pay_5m` | +2.6M ± 0.4M | -0.0M ± 0.3M | -2.0M ± 0.4M |
| 381 | `issue_70_10m` | -0.1M ± 0.5M | -0.6M ± 0.5M | -1.0M ± 0.4M |
| 385 | `issue_69_10m` | -0.5M ± 0.4M | -0.6M ± 0.4M | -1.4M ± 0.4M |
| 415 | `issue_71_10m` | +0.6M ± 0.4M | -0.9M ± 0.4M | -2.6M ± 0.4M |
| 522 | `locked_three_pots_10m` | +2.5M ± 0.4M | -2.7M ± 0.4M | -4.9M ± 0.4M |
| 584 | `locked_pay_10m` | -1.5M ± 0.4M | -5.3M ± 0.4M | -7.5M ± 0.4M |
| 670 | `issue_70_20m` | -10.8M ± 0.5M | -11.2M ± 0.5M | -11.7M ± 0.5M |
| 673 | `issue_69_20m` | -10.8M ± 0.5M | -11.4M ± 0.5M | -12.1M ± 0.5M |
| 677 | `issue_71_20m` | -9.3M ± 0.4M | -11.9M ± 0.4M | -13.6M ± 0.4M |
| 682 | `locked_three_pots_20m` | -5.6M ± 0.4M | -12.3M ± 0.4M | -14.4M ± 0.4M |
| 726 | `locked_pay_20m` | -11.7M ± 0.5M | -16.9M ± 0.4M | -19.1M ± 0.4M |

## Leaders with and without paid outreach

**2 of the top 10 paid designs appear in both groups.** The default ranking assumes awards make a DRep more attractive to people changing delegation. We cannot observe how much DReps would spend or how many people they would reach. Both cases allow movers to prefer active DReps.

The table includes the top ten from either case among 778 paid designs. Both cases use the same 10 complete seeds, paired with unpaid within each case. Scores are in millions of ADA per year. The paired change removes paid outreach within each seed. The official central columns use 100 seeds and give the default ranking. Use only the matched columns to compare the two cases. The results site lets you sort all entries.

| design | matched seeds | central rank | central score | no paid outreach rank | no paid outreach score | paired change, off − on | official central rank | official central score |
|---|---|---|---|---|---|---|---|---|
| `issue_60_2m` | 10 | 1 | +6.03 ± 1.21 | 5 | +3.79 ± 1.07 | -2.23 ± 1.57 | 16 | +4.74 ± 0.40 |
| `issue_69_2m` | 10 | 2 | +5.85 ± 1.08 | 25 | +3.06 ± 0.97 | -2.79 ± 1.25 | 11 | +4.84 ± 0.39 |
| `issue_75_10m` | 10 | 3 | +5.69 ± 0.89 | 15 | +3.38 ± 1.23 | -2.31 ± 0.94 | 1 | +5.27 ± 0.39 |
| `issue_75_20m` | 10 | 4 | +5.69 ± 0.89 | 16 | +3.38 ± 1.23 | -2.31 ± 0.94 | 2 | +5.27 ± 0.39 |
| `issue_75_5m` | 10 | 5 | +5.69 ± 0.89 | 17 | +3.38 ± 1.23 | -2.31 ± 0.94 | 3 | +5.27 ± 0.39 |
| `issue_70_2m` | 10 | 6 | +5.41 ± 1.07 | 23 | +3.12 ± 1.01 | -2.28 ± 1.05 | 19 | +4.65 ± 0.38 |
| `issue_75_2m` | 10 | 7 | +5.34 ± 1.03 | 10 | +3.55 ± 1.07 | -1.79 ± 1.01 | 7 | +4.92 ± 0.40 |
| `issue_74_10m` | 10 | 8 | +5.33 ± 0.73 | 35 | +2.89 ± 1.12 | -2.44 ± 0.92 | 4 | +5.03 ± 0.40 |
| `issue_74_20m` | 10 | 9 | +5.33 ± 0.73 | 36 | +2.89 ± 1.12 | -2.44 ± 0.92 | 5 | +5.03 ± 0.40 |
| `issue_74_5m` | 10 | 10 | +5.33 ± 0.73 | 37 | +2.89 ± 1.12 | -2.44 ± 0.92 | 6 | +5.03 ± 0.40 |
| `issue_71_1m` | 10 | 31 | +4.40 ± 0.93 | 1 | +4.62 ± 0.95 | +0.22 ± 1.07 | 26 | +4.08 ± 0.39 |
| `issue_72_1m` | 10 | 40 | +4.12 ± 0.71 | 2 | +4.10 ± 1.11 | -0.02 ± 0.94 | 31 | +3.86 ± 0.38 |
| `issue_71_2m` | 10 | 13 | +5.07 ± 0.89 | 3 | +3.87 ± 1.14 | -1.20 ± 1.32 | 20 | +4.62 ± 0.35 |
| `issue_70_1m` | 10 | 33 | +4.38 ± 0.69 | 4 | +3.79 ± 0.88 | -0.58 ± 0.78 | 34 | +3.75 ± 0.36 |
| `issue_73_1m` | 10 | 22 | +4.81 ± 0.79 | 6 | +3.75 ± 1.21 | -1.06 ± 1.27 | 23 | +4.21 ± 0.37 |
| `issue_73_2m` | 10 | 21 | +4.87 ± 0.89 | 7 | +3.73 ± 1.24 | -1.13 ± 1.36 | 15 | +4.74 ± 0.38 |
| `issue_74_1m` | 10 | 20 | +4.87 ± 0.79 | 8 | +3.57 ± 0.75 | -1.30 ± 1.00 | 33 | +3.78 ± 0.37 |
| `locked_three_pots_1m` | 10 | 86 | +2.56 ± 0.78 | 9 | +3.55 ± 0.94 | +0.99 ± 1.00 | 94 | +1.94 ± 0.32 |

Paying large DReps can reinforce their advantage in attracting delegation. Excluding them can redirect that advantage. The score values the number of DRep identities needed to exceed 67% of power, even if several have one owner. The 95% intervals cover simulation noise only. Uncertainty about outreach and selection among related designs remain. Neither case has an assigned probability. Consider promising families from both for further testing.

## Every idea at every budget

Net benefit with the `central` reactions, ADA a year, of each idea tried so far, each proposal, the ten best rules of the grid and the grid rules the ideas change, at each budget; a rule paid by a proposer fee runs at each fee instead, and one paid by both at each budget with one fee on top (`1M + 10K`). *Best rank*: the rank of its best budget in the ranking above. An idea that leads nowhere stays here, so its trade-offs can be seen.

| best rank | rule | idea | 1M a year | 2M a year | 5M a year | 10M a year | 20M a year | proposer fee, per action |
|---|---|---|---|---|---|---|---|---|
| 1 | `issue_75` | proposal | +3.7M | +4.9M | +5.3M | +5.3M | +5.3M |  |
| 4 | `issue_74` | proposal | +3.8M | +4.7M | +5.0M | +5.0M | +5.0M |  |
| 8 | `issue_73` | proposal | +4.2M | +4.7M | +4.8M | +4.8M | +4.8M |  |
| 11 | `issue_69` | proposal | +4.2M | +4.8M | +3.9M | -0.6M | -11.4M |  |
| 12 | `issue_72` | proposal | +3.9M | +4.7M | +4.8M | +4.8M | +4.8M |  |
| 16 | `issue_60` | proposal | +4.0M | +4.7M | +3.8M | -0.4M | -10.6M |  |
| 19 | `issue_70` | proposal | +3.8M | +4.6M | +4.0M | -0.6M | -11.2M |  |
| 20 | `issue_71` | proposal | +4.1M | +4.6M | +3.6M | -0.9M | -11.9M |  |
| 21 | `issue_56` | proposal | +3.7M | +4.5M | +3.7M | -0.6M | -11.2M |  |
| 22 | `power_plus_pledge` | Half by voting power, half by pledge | +3.7M | +4.3M | +3.5M | -1.2M | -12.2M |  |
| 25 | `pledge_pot_grows` | Half by voting power; the pledge half grows with pledge, up to 8% a year on it | +3.5M | +4.1M | +3.6M | +1.0M | -5.0M |  |
| 29 | `issue_38` | proposal | +3.0M | +4.0M | +3.4M | -0.9M | -11.6M |  |
| 35 | `base_pay_first` | Base pay per vote for the 100 largest, then half by voting power, half by pledge | +3.0M | +3.7M | +3.0M | -1.7M | -12.4M |  |
| 38 | `issue_64` | proposal | +2.9M | +3.7M | +3.3M | +0.8M | -4.9M |  |
| 40 | `issue_66` | proposal |  |  |  |  |  | 1M + 10K +3.3M · 2M + 10K +3.7M · 5M + 10K +2.5M · 10M + 10K -2.1M · 20M + 10K -12.6M |
| 44 | `issue_65` | proposal | +2.9M | +3.5M | +3.5M | -0.5M | -10.9M |  |
| 45 | `budget_plus_fee` | A budget with a proposer fee on top, half by voting power, half by pledge (hard fork) |  |  |  |  |  | 1M + 10K +3.0M · 2M + 10K +3.5M · 5M + 10K +2.4M · 10M + 10K -2.3M · 20M + 10K -13.5M |
| 48 | `issue_50` | proposal | +3.0M | +3.5M | +1.6M | -3.1M | -13.6M |  |
| 53 | `by_power_skip30` | grid | +3.1M | +3.1M | +0.4M | -5.4M | -19.2M |  |
| 55 | `by_pledge_skip30` | grid | +2.8M | +3.1M | +0.9M | -3.7M | -14.2M |  |
| 63 | `by_pledge_skip30_d50_not70` | grid | +1.9M | +2.4M | +2.9M | +1.5M | -4.2M |  |
| 65 | `min_pledge` | A minimum pledge to be paid | +1.4M | +1.8M | +2.8M | +2.0M | -1.7M |  |
| 66 | `by_power_skip30_d50_not70` | grid | +2.5M | +2.7M | +2.1M | -0.4M | -7.9M |  |
| 67 | `equally_skip30_next100` | grid | +2.4M | +2.7M | +0.5M | -5.1M | -18.3M |  |
| 68 | `by_pledge_skip30_L2` | grid | +2.5M | +2.7M | +0.7M | -4.1M | -14.9M |  |
| 74 | `middle_out` | Skip the largest and pay the next ones the same | +2.4M | +2.2M | +0.2M | -5.0M | -16.6M |  |
| 75 | `locked_pay` | Equal pay for the largest 100, locked as pledge above 50M ADA | +2.3M | +2.4M | -0.0M | -5.3M | -16.9M |  |
| 77 | `by_power_skip30_d50` | grid | +2.1M | +2.4M | +0.3M | -3.9M | -15.0M |  |
| 78 | `by_pledge_skip30_d50_not70_L2` | grid | +1.7M | +2.1M | +2.3M | +0.9M | -5.0M |  |
| 80 | `equally_skip30_next100_d50_not70` | grid | +1.9M | +2.2M | +2.2M | +0.4M | -7.0M |  |
| 81 | `equally_skip10_next100` | grid | +2.2M | +1.9M | -0.7M | -7.0M | -21.0M |  |
| 94 | `locked_three_pots` | Largest 100 paid equally, by power and by pledge, locked above 50M ADA | +1.9M | +1.7M | +0.4M | -2.7M | -12.3M |  |
| 102 | `issue_57` | proposal |  |  |  |  |  | 1K +0.8M · 5K +1.7M · 10K +1.6M |
| 105 | `delegator_even_yield` | One yield per ADA for delegators, whatever the pledge | +0.8M | +1.0M | +1.6M | +0.8M | -4.1M |  |
| 106 | `issue_63` | proposal | +1.6M | +1.5M | +0.9M | -2.1M | -9.9M |  |
| 115 | `issue_59` | proposal |  |  |  |  |  | 1K +0.6M · 5K +1.3M · 10K +1.5M |
| 117 | `issue_58` | proposal |  |  |  |  |  | 1K +0.9M · 5K +1.4M · 10K +1.5M |
| 124 | `issue_55` | proposal |  |  |  |  |  | 1K +0.5M · 5K +1.2M · 10K +1.3M |
| 130 | `top_100_gated` | Pay the largest 100 that vote often the same | +1.2M | +0.4M | -2.9M | -9.4M | -23.2M |  |
| 133 | `issue_67` | proposal |  |  |  |  |  | 1K +0.0M · 5K +0.9M · 10K +1.1M |
| 142 | `issue_62` | proposal | +1.0M | +0.9M | -0.0M | -3.3M | -11.4M |  |
| 143 | `locked_pay_fee` | Equal pay for the largest 100 from a proposer fee, locked above 50M ADA (hard fork) |  |  |  |  |  | 1K +0.5M · 5K +0.8M · 10K +1.0M |
| 149 | `top_m_equal` | Pay the largest 100 the same | +1.0M | +0.5M | -2.2M | -7.7M | -19.4M |  |
| 157 | `min_delegators` | Pay only DReps with at least 10 delegators | +0.8M | +0.8M | +0.9M | -0.9M | -7.4M |  |
| 161 | `delegator_sqrt_pots` | Delegator pots grow with the square root of power | +0.6M | +0.5M | +0.9M | -0.3M | -7.2M |  |
| 166 | `issue_47` | proposal |  |  |  |  |  | 1K +0.4M · 5K +0.8M · 10K +0.7M |
| 179 | `capped` | Count at most 20M ADA of any DRep's voting power | +0.8M | +0.1M | -2.8M | -8.3M | -20.6M |  |
| 181 | `rationale` | Votes with a published rationale count double | +0.7M | +0.7M | +0.4M | -0.6M | -7.9M |  |
| 182 | `issue_29` | proposal | +0.7M | -0.4M | -3.8M | -9.7M | -22.1M |  |
| 186 | `by_pledge_skip30_d80_not70` | grid | +0.5M | +0.5M | +0.7M | -0.7M | -8.0M |  |
| 190 | `delegator_yield_cap` | No DRep's delegators earn more than twice the even yield | +0.6M | +0.3M | -0.1M | -2.0M | -9.4M |  |
| 194 | `proposer_fee` | Pay from a fee on each governance action instead (hard fork) |  |  |  |  |  | 1K +0.5M · 5K +0.6M · 10K +0.3M |
| 199 | `counted_cap` | Count at most 5M ADA of any DRep's voting power | +0.5M | +0.4M | +0.4M | -1.1M | -8.8M |  |
| 225 | `skipped_paid_quarter` | Pay the skipped DReps at a quarter of the rate | +0.4M | -0.1M | -2.7M | -6.3M | -16.0M |  |
| 230 | `issue_48` | proposal |  |  |  |  |  | 1K +0.2M · 5K +0.3M · 10K +0.1M |
| 231 | `pledge_held` | Pledge counts only once held for three months | +0.3M | +0.2M | -0.5M | -2.2M | -9.2M |  |
| 235 | `exclude_k_pay_n` | A fixed amount per vote for the next ranks down | +0.3M | +0.3M | +0.3M | +0.3M | +0.3M |  |
| 244 | `issue_61` | proposal |  |  |  |  |  | 1K +0.2M · 5K +0.1M · 10K +0.1M |
| 246 | `issue_68` | proposal |  |  |  |  |  | 1K +0.2M · 5K +0.0M · 10K +0.0M |
| 248 | `pot_grows_with_pledge` | The pot grows with the pledge behind paid votes | +0.2M | +0.2M | +0.2M | +0.2M | +0.2M |  |
| 254 | `issue_45` | proposal |  |  |  |  |  | 1K +0.2M · 5K -0.5M · 10K -0.6M |
| 255 | `issue_51` | proposal |  |  |  |  |  | 1K +0.2M · 5K -1.0M · 10K -1.6M |
| 260 | `issue_18` | proposal |  |  |  |  |  | 1K +0.1M · 5K -0.2M · 10K -0.5M |
| 261 | `issue_34` | proposal |  |  |  |  |  | 1K +0.1M · 5K +0.1M · 10K -0.3M |
| 265 | `no_vote_minimum` | No minimum vote rate | +0.1M | +0.1M | -0.1M | -0.7M | -5.4M |  |
| 267 | `issue_37` | proposal |  |  |  |  |  | 1K +0.1M · 5K -0.6M · 10K -0.7M |
| 271 | `issue_9` | proposal |  |  |  |  |  | 1K +0.1M · 5K -0.3M · 10K -1.2M |
| 272 | `issue_16` | proposal |  |  |  |  |  | 1K +0.1M · 5K -0.8M · 10K -1.5M |
| 277 | `issue_10` | proposal |  |  |  |  |  | 1K +0.0M · 5K -0.8M · 10K -0.9M |
| 278 | `issue_44` | proposal |  |  |  |  |  | 1K +0.0M · 5K -0.2M · 10K -0.2M |
| 281 | `issue_31` | proposal |  |  |  |  |  | 1K -0.1M · 5K +0.0M · 10K -0.4M |
| 284 | `issue_52` | proposal |  |  |  |  |  | 1K -0.0M · 5K -0.3M · 10K -1.0M |
| 288 | `issue_13` | proposal |  |  |  |  |  | 1K -0.0M · 5K -0.9M · 10K -1.2M |
| 289 | `issue_8` | proposal |  |  |  |  |  | 1K -0.0M · 5K -0.5M · 10K -1.3M |
| 290 | `issue_11` | proposal |  |  |  |  |  | 1K -0.0M · 5K -0.6M · 10K -1.3M |
| 292 | `issue_32` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.3M · 10K -0.5M |
| 293 | `issue_21` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.9M · 10K -1.1M |
| 294 | `issue_27` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.8M · 10K -1.1M |
| 295 | `issue_19` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.6M · 10K -0.7M |
| 296 | `issue_33` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.1M · 10K -0.5M |
| 297 | `issue_35` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.8M · 10K -1.1M |
| 300 | `issue_15` | proposal |  |  |  |  |  | 1K -0.1M · 5K -1.0M · 10K -1.7M |
| 301 | `issue_26` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.2M · 10K -0.3M |
| 302 | `pledge_soft_cap` | Proportional to pledge (L=1, no vote minimum) | -0.5M | -0.1M | -0.4M | -4.4M | -13.5M |  |
| 303 | `issue_12` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.4M · 10K -0.5M |
| 305 | `issue_25` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.3M · 10K -0.4M |
| 307 | `issue_23` | proposal |  |  |  |  |  | 1K -0.1M · 5K -1.0M · 10K -1.2M |
| 310 | `issue_28` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.6M · 10K -0.5M |
| 311 | `issue_17` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.8M · 10K -0.9M |
| 315 | `issue_42` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.5M · 10K -0.9M |
| 316 | `issue_30` | proposal |  |  |  |  |  | 1K -0.1M · 5K -0.4M · 10K -0.5M |
| 319 | `proposer_fee_delegators` | Pay DReps and delegators from a fee on each governance action (hard fork) |  |  |  |  |  | 1K -0.2M · 5K -0.9M · 10K -1.1M |
| 320 | `issue_43` | proposal |  |  |  |  |  | 1K -0.2M · 5K -0.8M · 10K -1.2M |
| 321 | `issue_20` | proposal |  |  |  |  |  | 1K -0.2M · 5K -1.0M · 10K -1.0M |
| 325 | `issue_24` | proposal |  |  |  |  |  | 1K -0.2M · 5K -0.4M · 10K -0.4M |
| 329 | `issue_22` | proposal |  |  |  |  |  | 1K -0.2M · 5K -1.2M · 10K -1.2M |
| 330 | `issue_46` | proposal |  |  |  |  |  | 1K -0.2M · 5K -0.8M · 10K -1.0M |
| 332 | `equal` | Pay every DRep that votes the same | -0.3M | -1.3M | -6.0M | -14.8M | -33.3M |  |
| 358 | `top_haircut` | Pay the largest DReps at a quarter of the rate | -0.4M | -1.3M | -4.2M | -9.7M | -21.2M |  |
| 369 | `issue_36` | proposal | -0.5M | -1.6M | -6.3M | -15.4M | -34.0M |  |
| 395 | `issue_14` | proposal | -0.7M | -1.2M | -2.3M | -5.4M | -14.4M |  |
| 398 | `small_drep_floor` | Pay only DReps with some following | -0.7M | -1.5M | -4.6M | -10.7M | -23.4M |  |
| 406 | `sqrt` | Pay by the square root of voting power | -0.8M | -1.8M | -5.5M | -12.6M | -27.9M |  |
| 454 | `threshold_k` | Equal pay for DReps holding 1%+ of voting power | -1.3M | -1.8M | -2.8M | -4.4M | -7.2M |  |
| 459 | `delegator_count_sqrt` | Pay by the number of delegators | -1.3M | -2.6M | -7.5M | -16.0M | -34.4M |  |
| 461 | `equal_plus_power` | Half equal pay, half proportional to voting power | -1.3M | -2.4M | -5.9M | -12.7M | -26.9M |  |
| 468 | `delegators_first` | Most of the money to delegators, one yield for all | -1.6M | -2.8M | -5.8M | -10.6M | -20.1M |  |
| 478 | `top_m_proportional` | Proportional to voting power, largest 100 | -1.7M | -2.6M | -5.0M | -9.5M | -19.0M |  |
| 480 | `proportional` | Proportional to voting power (no vote minimum) | -1.8M | -2.5M | -4.9M | -9.4M | -18.8M |  |
| 541 | `threshold_k_proportional` | Proportional to voting power, 1%+ threshold | -3.4M | -4.5M | -8.0M | -13.1M | -23.3M |  |
| 755 | `pledge_hard_cap` | Cap voting power itself at 1000 times pledge (hard fork) | -21.5M | -22.6M | -25.5M | -30.4M | -40.2M |  |

## What the gains rest on

Net benefit of the 15 leading designs with only one reaction switched on at its central strength (DReps voting more, delegators chasing yield, DReps turning pay into reach, DReps adding pledge), beside all four together. A design whose gains rest on one reaction is only as sure as that reaction. Every column is on the same 10 seeds, so the last differs a little from the ranking.

| design | `voting_only` | `yield_only` | `reinvest_only` | `pledge_only` | `central` |
|---|---|---|---|---|---|
| `issue_75_10m` | +2.4M | -0.5M | +0.7M | +0.2M | +5.3M |
| `issue_75_20m` | +2.4M | -0.5M | +0.7M | +0.2M | +5.3M |
| `issue_75_5m` | +2.4M | -0.5M | +0.7M | +0.2M | +5.3M |
| `issue_74_10m` | +1.7M | -0.5M | +0.1M | +0.1M | +5.8M |
| `issue_74_20m` | +1.7M | -0.5M | +0.1M | +0.1M | +5.8M |
| `issue_74_5m` | +1.7M | -0.5M | +0.1M | +0.1M | +5.8M |
| `issue_75_2m` | +2.4M | -0.5M | +0.7M | +0.2M | +5.4M |
| `issue_73_10m` | +2.2M | -0.4M | +0.6M | +0.4M | +5.5M |
| `issue_73_20m` | +2.2M | -0.4M | +0.6M | +0.4M | +5.5M |
| `issue_73_5m` | +2.2M | -0.4M | +0.6M | +0.4M | +5.5M |
| `issue_69_2m` | +2.0M | -2.4M | -0.6M | -0.9M | +4.8M |
| `issue_72_10m` | +2.3M | -0.7M | +0.6M | +0.2M | +5.2M |
| `issue_72_20m` | +2.3M | -0.7M | +0.6M | +0.2M | +5.2M |
| `issue_72_5m` | +2.3M | -0.7M | +0.6M | +0.2M | +5.2M |
| `issue_73_2m` | +2.2M | -0.4M | +0.6M | +0.4M | +5.7M |

## Stress tests

Net benefit of the 15 leading designs, ADA a year, when one thing about the world is changed. The official ranking uses the central assumptions; these checks do not establish that its ordering survives other assumptions. The paid-outreach comparison above discovers leaders under both cases. In brackets: a newcomer's share of all that is paid; the ADA it pledges counts as skin in the game like any DRep's, since its value rides on how the newcomer votes. Columns of one table are on the same seeds; with so few, small differences can be luck.

On 20 seeds:

- `central_abstainers_stay` (`central` reactions): Always-abstain holders move no sooner because DReps pay.
- `central_size_pull` (`central` reactions): Delegators favour large DReps more (exponent 1.00, not 0.72).

| design | `central` | `central_abstainers_stay` | `central_size_pull` |
|---|---|---|---|
| `issue_75_10m` | +4.5M | +4.5M | +4.7M |
| `issue_75_20m` | +4.5M | +4.5M | +4.7M |
| `issue_75_5m` | +4.5M | +4.5M | +4.7M |
| `issue_74_10m` | +5.2M | +5.2M | +5.0M |
| `issue_74_20m` | +5.2M | +5.2M | +5.0M |
| `issue_74_5m` | +5.2M | +5.2M | +5.0M |
| `issue_75_2m` | +4.6M | +4.6M | +4.7M |
| `issue_73_10m` | +4.8M | +4.8M | +5.3M |
| `issue_73_20m` | +4.8M | +4.8M | +5.3M |
| `issue_73_5m` | +4.8M | +4.8M | +5.3M |
| `issue_69_2m` | +4.9M | +4.9M | +4.0M |
| `issue_72_10m` | +5.3M | +5.3M | +5.3M |
| `issue_72_20m` | +5.3M | +5.3M | +5.3M |
| `issue_72_5m` | +5.3M | +5.3M | +5.3M |
| `issue_73_2m` | +4.8M | +4.8M | +5.4M |

On 10 seeds:

- `central_no_retention` (`central` reactions): Pay still encourages voting but no longer directly reduces stopping.
- `central_no_reach` (`central` reactions): Promotion has no effect. Delegators can still prefer active DReps.
- `central_whale` (`central` reactions): A newcomer with 100M ADA that wants 5% a year.
- `central_whale_split` (`central` reactions): A newcomer with 100M ADA that wants 1% a year, as up to 20 DReps, expecting 73 more epochs of pay after the programme.
- `central_poor` (`central` reactions): DReps can pledge up to 2× what they hold, only what can be traced.
- `central_rich` (`central` reactions): DReps can pledge up to 7× what they hold, at least 1.0% of their voting power.

| design | `central` | `central_no_retention` | `central_no_reach` | `central_whale` | `central_whale_split` | `central_poor` | `central_rich` |
|---|---|---|---|---|---|---|---|
| `issue_75_10m` | +5.3M | +4.8M | +3.4M | +6.1M (22%) | +4.5M (51%) | +5.0M | +9.9M |
| `issue_75_20m` | +5.3M | +4.8M | +3.4M | +6.1M (22%) | -0.8M (50%) | +5.0M | +9.7M |
| `issue_75_5m` | +5.3M | +4.8M | +3.4M | +6.9M (20%) | +6.2M (47%) | +5.0M | +9.8M |
| `issue_74_10m` | +5.8M | +5.2M | +2.9M | +5.9M (22%) | +4.9M (49%) | +4.9M | +9.3M |
| `issue_74_20m` | +5.8M | +5.2M | +2.9M | +5.9M (22%) | -1.0M (49%) | +4.9M | +9.2M |
| `issue_74_5m` | +5.8M | +5.2M | +2.9M | +6.4M (22%) | +6.8M (42%) | +4.9M | +9.3M |
| `issue_75_2m` | +5.4M | +4.8M | +3.5M | +6.3M (10%) | +6.1M (40%) | +5.0M | +6.5M |
| `issue_73_10m` | +5.5M | +4.6M | +3.5M | +5.5M (25%) | +4.3M (51%) | +4.5M | +9.4M |
| `issue_73_20m` | +5.5M | +4.6M | +3.5M | +5.5M (25%) | -0.9M (50%) | +4.5M | +9.4M |
| `issue_73_5m` | +5.5M | +4.6M | +3.5M | +6.1M (24%) | +6.9M (44%) | +4.5M | +9.3M |
| `issue_69_2m` | +4.8M | +4.6M | +3.1M | +6.4M (8%) | +6.9M (33%) | +4.7M | +6.6M |
| `issue_72_10m` | +5.2M | +4.6M | +3.0M | +5.5M (25%) | +6.1M (47%) | +4.5M | +9.0M |
| `issue_72_20m` | +5.2M | +4.6M | +3.0M | +5.5M (26%) | -1.8M (47%) | +4.5M | +8.2M |
| `issue_72_5m` | +5.2M | +4.6M | +3.0M | +5.8M (20%) | +7.4M (40%) | +4.5M | +8.6M |
| `issue_73_2m` | +5.7M | +4.6M | +3.7M | +5.6M (15%) | +6.3M (38%) | +4.5M | +6.7M |

### What changes when one effect is removed?

Score change in M ADA per year against the central case on the same seeds, with a paired 95% Monte Carlo interval. Negative means the design loses value when the assumption is removed. These short tests screen for sensitivity.

| design | central_no_retention | central_no_reach |
|---|---|---|
| `issue_75_10m` | -0.46 ± 1.31 | -1.90 ± 1.25 |
| `issue_75_20m` | -0.46 ± 1.31 | -1.90 ± 1.25 |
| `issue_75_5m` | -0.46 ± 1.31 | -1.90 ± 1.25 |
| `issue_74_10m` | -0.60 ± 0.96 | -2.87 ± 1.05 |
| `issue_74_20m` | -0.60 ± 0.96 | -2.87 ± 1.05 |
| `issue_74_5m` | -0.60 ± 0.96 | -2.87 ± 1.05 |
| `issue_75_2m` | -0.53 ± 1.23 | -1.83 ± 1.29 |
| `issue_73_10m` | -0.91 ± 0.68 | -2.03 ± 1.40 |
| `issue_73_20m` | -0.91 ± 0.68 | -2.03 ± 1.40 |
| `issue_73_5m` | -0.91 ± 0.68 | -2.03 ± 1.40 |
| `issue_69_2m` | -0.25 ± 0.77 | -1.78 ± 1.22 |
| `issue_72_10m` | -0.64 ± 1.02 | -2.18 ± 0.96 |
| `issue_72_20m` | -0.64 ± 1.02 | -2.18 ± 0.96 |
| `issue_72_5m` | -0.64 ± 1.02 | -2.18 ± 0.96 |
| `issue_73_2m` | -1.04 ± 0.66 | -1.93 ± 1.42 |

## What the leaders do to today's DReps

Exact arithmetic on the current snapshot, no behaviour change. *To 10 best paid*: their share of the DReps' pay. *Outsider's take*: the most of the pay an outsider could take with 89M ADA of its own, as much as the largest account holds, as one DRep or across 2 to 5,000 equal DReps. *Insider group gain* includes all followers. *Operator gain* counts only the award and yield on traced self-stake. Each is the largest extra share found across all incumbents at 2, 5, 10 or 20 equal parts with full voting either way (allowing more identities can raise it; 75-part sensitivity is in `results/static.csv`). The two maxima can come from different actors. *Delegators paid* counts delegating accounts paid anything at all, one CIP-159 deposit each. `results/static.csv` has every design.

| design | DReps paid | largest award / epoch | to 10 best paid | outsider's take | of which from splitting | insider group gain | operator gain | delegators paid |
|---|---|---|---|---|---|---|---|---|
| `issue_75_10m` | 102 | 433 | 38% | 63% | 13% | 20.3% | 20.3% |  |
| `issue_75_20m` | 102 | 433 | 38% | 63% | 13% | 20.3% | 20.3% |  |
| `issue_75_5m` | 102 | 433 | 38% | 62% | 12% | 20.3% | 20.3% |  |
| `issue_74_10m` | 102 | 432 | 40% | 55% | 4% | 23.8% | 23.8% |  |
| `issue_74_20m` | 102 | 432 | 40% | 55% | 4% | 23.8% | 23.8% |  |
| `issue_74_5m` | 102 | 432 | 40% | 55% | 3% | 23.8% | 23.8% |  |
| `issue_75_2m` | 102 | 433 | 38% | 61% | 12% | 20.3% | 20.3% |  |
| `issue_73_10m` | 102 | 432 | 40% | 55% | 4% | 23.8% | 23.8% |  |
| `issue_73_20m` | 102 | 432 | 40% | 55% | 4% | 23.8% | 23.8% |  |
| `issue_73_5m` | 102 | 432 | 40% | 55% | 3% | 23.8% | 23.8% |  |
| `issue_69_2m` | 102 | 2,828 | 42% | 54% | 12% | 25.1% | 25.1% |  |
| `issue_72_10m` | 102 | 593 | 29% | 54% | 3% | 20.9% | 20.9% |  |
| `issue_72_20m` | 102 | 593 | 29% | 54% | 3% | 20.9% | 20.9% |  |
| `issue_72_5m` | 102 | 593 | 29% | 54% | 5% | 20.9% | 20.9% |  |
| `issue_73_2m` | 102 | 432 | 40% | 53% | 3% | 23.8% | 23.8% |  |

## Proposer fees and missing actions

Proposers fund these payouts, or their part of them where a budget pays the rest. What they pay costs the Treasury nothing directly. Beside a budget, a fee also raises the score by spreading the budget over fewer votes. A fee requires a ledger change. In the model, higher fees deter more proposals. Lower fees allow more governance actions but leave a smaller reward pot. Proposers could include fees in withdrawal requests. Ratified Treasury Withdrawals accounted for 70 of 167 actions at epoch 673 (42%). The score excludes this possible pass-through. It counts 50,000 ADA lost for each action expected to be put off, whatever its kind, a stated default and not an estimate. The break-even loss is the average harm per missing action at which the central score would be zero: below the default, the design scores below zero, and zero means that it would even if deterring actions did no harm.

| design | paid by proposers incl. delivery (ADA/year, 95% interval) | expected actions forgone / year | break-even loss per action (ADA) |
|---|---|---|---|
| `issue_66_2m_fee_10k` | 429,400 ± 25,911 | 42.0 | 137,473 |
| `budget_plus_fee_2m_fee_10k` | 429,400 ± 25,911 | 42.0 | 134,450 |
| `issue_66_1m_fee_10k` | 429,400 ± 25,911 | 42.0 | 129,312 |
| `budget_plus_fee_1m_fee_10k` | 429,400 ± 25,911 | 42.0 | 121,243 |
| `issue_66_5m_fee_10k` | 429,400 ± 25,911 | 42.0 | 109,795 |
| `budget_plus_fee_5m_fee_10k` | 429,400 ± 25,911 | 42.0 | 107,137 |
| `issue_57_fee_5k` | 304,900 ± 17,413 | 24.6 | 120,934 |
| `issue_57_fee_10k` | 429,400 ± 25,911 | 42.0 | 87,568 |
| `issue_59_fee_10k` | 429,400 ± 25,911 | 42.0 | 86,154 |
| `issue_58_fee_10k` | 429,400 ± 25,911 | 42.0 | 85,954 |
| `issue_58_fee_5k` | 304,900 ± 17,413 | 24.6 | 108,101 |
| `issue_55_fee_10k` | 429,400 ± 25,911 | 42.0 | 81,636 |
| `issue_59_fee_5k` | 304,900 ± 17,413 | 24.6 | 102,454 |
| `issue_55_fee_5k` | 304,900 ± 17,413 | 24.6 | 97,448 |
| `issue_67_fee_10k` | 429,400 ± 25,911 | 42.0 | 77,120 |
| `locked_pay_fee_fee_10k` | 429,400 ± 25,911 | 42.0 | 74,269 |
| `issue_67_fee_5k` | 304,900 ± 17,413 | 24.6 | 87,234 |
| `issue_58_fee_1k` | 80,850 ± 4,432 | 5.6 | 201,585 |
| `issue_47_fee_5k` | 304,900 ± 17,413 | 24.6 | 84,283 |
| `locked_pay_fee_fee_5k` | 304,900 ± 17,413 | 24.6 | 82,744 |
| `issue_57_fee_1k` | 80,850 ± 4,432 | 5.6 | 186,588 |
| `issue_47_fee_10k` | 429,400 ± 25,911 | 42.0 | 65,663 |
| `issue_59_fee_1k` | 80,850 ± 4,432 | 5.6 | 151,139 |
| `proposer_fee_fee_5k` | 304,900 ± 17,413 | 24.6 | 72,437 |
| `proposer_fee_fee_1k` | 80,850 ± 4,432 | 5.6 | 144,387 |
| `locked_pay_fee_fee_1k` | 80,850 ± 4,432 | 5.6 | 140,880 |
| `issue_55_fee_1k` | 80,850 ± 4,432 | 5.6 | 139,311 |
| `issue_47_fee_1k` | 80,850 ± 4,432 | 5.6 | 120,557 |
| `issue_48_fee_5k` | 304,900 ± 17,413 | 24.6 | 63,537 |
| `proposer_fee_fee_10k` | 429,400 ± 25,911 | 42.0 | 57,183 |
| `issue_48_fee_1k` | 80,850 ± 4,432 | 5.6 | 89,496 |
| `issue_61_fee_1k` | 80,850 ± 4,432 | 5.6 | 88,290 |
| `issue_68_fee_1k` | 80,851 ± 4,432 | 5.6 | 86,956 |
| `issue_45_fee_1k` | 80,850 ± 4,432 | 5.6 | 82,603 |
| `issue_51_fee_1k` | 80,850 ± 4,432 | 5.6 | 81,834 |
| `issue_18_fee_1k` | 80,910 ± 4,432 | 5.6 | 72,314 |
| `issue_34_fee_5k` | 304,958 ± 17,413 | 24.6 | 54,822 |
| `issue_61_fee_5k` | 304,900 ± 17,413 | 24.6 | 54,756 |
| `issue_61_fee_10k` | 429,400 ± 25,911 | 42.0 | 52,733 |
| `issue_34_fee_1k` | 80,906 ± 4,432 | 5.6 | 69,526 |
| `issue_37_fee_1k` | 80,850 ± 4,432 | 5.6 | 67,578 |
| `issue_48_fee_10k` | 429,400 ± 25,911 | 42.0 | 51,826 |
| `issue_9_fee_1k` | 80,909 ± 4,432 | 5.6 | 61,923 |
| `issue_16_fee_1k` | 80,910 ± 4,432 | 5.6 | 60,710 |
| `issue_68_fee_10k` | 429,401 ± 25,911 | 42.0 | 50,972 |
| `issue_68_fee_5k` | 304,901 ± 17,413 | 24.6 | 51,550 |
| `issue_10_fee_1k` | 80,917 ± 4,432 | 5.6 | 56,237 |
| `issue_44_fee_1k` | 80,850 ± 4,432 | 5.6 | 56,091 |
| `issue_67_fee_1k` | 80,850 ± 4,432 | 5.6 | 54,301 |
| `issue_31_fee_5k` | 304,407 ± 17,429 | 24.6 | 50,401 |
| `issue_52_fee_1k` | 80,910 ± 4,432 | 5.6 | 48,039 |
| `issue_13_fee_1k` | 80,850 ± 4,432 | 5.6 | 42,893 |
| `issue_8_fee_1k` | 80,909 ± 4,432 | 5.6 | 41,491 |
| `issue_11_fee_1k` | 80,910 ± 4,432 | 5.6 | 41,433 |
| `issue_32_fee_1k` | 79,539 ± 4,504 | 5.6 | 37,220 |
| `issue_21_fee_1k` | 55,009 ± 2,930 | 5.6 | 36,559 |
| `issue_27_fee_1k` | 59,742 ± 3,175 | 5.6 | 36,442 |
| `issue_19_fee_1k` | 80,909 ± 4,432 | 5.6 | 36,159 |
| `issue_33_fee_1k` | 80,663 ± 4,446 | 5.6 | 36,113 |
| `issue_35_fee_1k` | 80,851 ± 4,432 | 5.6 | 35,610 |
| `issue_15_fee_1k` | 80,910 ± 4,432 | 5.6 | 34,345 |
| `issue_26_fee_1k` | 80,910 ± 4,432 | 5.6 | 33,467 |
| `issue_12_fee_1k` | 80,912 ± 4,432 | 5.6 | 32,221 |
| `issue_25_fee_1k` | 80,909 ± 4,432 | 5.6 | 31,310 |
| `issue_33_fee_5k` | 304,432 ± 17,431 | 24.6 | 45,091 |
| `issue_23_fee_1k` | 68,934 ± 3,778 | 5.6 | 27,899 |
| `issue_28_fee_1k` | 80,918 ± 4,432 | 5.6 | 27,063 |
| `issue_17_fee_1k` | 59,781 ± 3,174 | 5.6 | 26,239 |
| `issue_31_fee_1k` | 80,667 ± 4,446 | 5.6 | 24,022 |
| `issue_42_fee_1k` | 80,850 ± 4,432 | 5.6 | 23,703 |
| `issue_30_fee_1k` | 80,910 ± 4,432 | 5.6 | 23,621 |
| `issue_26_fee_5k` | 304,963 ± 17,413 | 24.6 | 43,804 |
| `issue_18_fee_5k` | 304,964 ± 17,413 | 24.6 | 43,787 |
| `proposer_fee_delegators_fee_1k` | 80,929 ± 4,429 | 5.6 | 20,194 |
| `issue_43_fee_1k` | 80,849 ± 4,432 | 5.6 | 16,135 |
| `issue_20_fee_1k` | 67,083 ± 3,624 | 5.6 | 15,750 |
| `issue_44_fee_10k` | 429,400 ± 25,911 | 42.0 | 45,276 |
| `issue_24_fee_1k` | 47,111 ± 2,447 | 5.6 | 10,900 |
| `issue_44_fee_5k` | 304,900 ± 17,413 | 24.6 | 41,000 |
| `issue_22_fee_1k` | 62,382 ± 3,373 | 5.6 | 8,625 |
| `issue_46_fee_1k` | 80,908 ± 4,432 | 5.6 | 7,299 |
| `issue_25_fee_5k` | 304,963 ± 17,413 | 24.6 | 38,194 |
| `issue_26_fee_10k` | 429,464 ± 25,911 | 42.0 | 43,041 |
| `issue_9_fee_5k` | 304,958 ± 17,413 | 24.6 | 37,423 |
| `issue_32_fee_5k` | 302,055 ± 17,543 | 24.6 | 37,361 |
| `issue_52_fee_5k` | 304,959 ± 17,413 | 24.6 | 37,300 |
| `issue_34_fee_10k` | 429,460 ± 25,911 | 42.0 | 42,412 |
| `issue_24_fee_5k` | 208,945 ± 11,703 | 24.6 | 35,728 |
| `issue_25_fee_10k` | 429,465 ± 25,911 | 42.0 | 41,289 |
| `issue_24_fee_10k` | 319,660 ± 18,603 | 42.0 | 41,086 |
| `issue_12_fee_5k` | 304,966 ± 17,413 | 24.6 | 32,826 |
| `issue_30_fee_5k` | 304,947 ± 17,414 | 24.6 | 32,398 |
| `issue_31_fee_10k` | 429,014 ± 25,933 | 42.0 | 39,504 |
| `issue_18_fee_10k` | 429,465 ± 25,911 | 42.0 | 39,005 |
| `issue_32_fee_10k` | 426,353 ± 26,020 | 42.0 | 38,649 |
| `issue_28_fee_10k` | 429,471 ± 25,911 | 42.0 | 38,518 |
| `issue_42_fee_5k` | 304,878 ± 17,417 | 24.6 | 30,074 |
| `issue_45_fee_5k` | 304,885 ± 17,416 | 24.6 | 29,224 |
| `issue_12_fee_10k` | 429,467 ± 25,911 | 42.0 | 37,612 |
| `issue_30_fee_10k` | 429,447 ± 25,914 | 42.0 | 37,536 |
| `issue_8_fee_5k` | 304,963 ± 17,413 | 24.6 | 28,315 |
| `issue_33_fee_10k` | 428,980 ± 25,938 | 42.0 | 37,081 |
| `issue_45_fee_10k` | 429,400 ± 25,911 | 42.0 | 36,204 |
| `issue_11_fee_5k` | 304,963 ± 17,413 | 24.6 | 26,240 |
| `issue_28_fee_5k` | 304,970 ± 17,413 | 24.6 | 25,739 |
| `issue_19_fee_5k` | 304,960 ± 17,413 | 24.6 | 25,023 |
| `issue_37_fee_5k` | 304,900 ± 17,413 | 24.6 | 24,324 |
| `issue_37_fee_10k` | 429,400 ± 25,911 | 42.0 | 32,766 |
| `issue_19_fee_10k` | 429,460 ± 25,911 | 42.0 | 32,715 |
| `issue_17_fee_5k` | 237,958 ± 13,279 | 24.6 | 19,111 |
| `issue_43_fee_5k` | 304,885 ± 17,416 | 24.6 | 18,716 |
| `issue_35_fee_5k` | 304,901 ± 17,413 | 24.6 | 18,245 |
| `issue_46_fee_5k` | 304,942 ± 17,416 | 24.6 | 18,206 |
| `issue_10_fee_5k` | 304,967 ± 17,413 | 24.6 | 16,950 |
| `issue_27_fee_5k` | 238,299 ± 13,325 | 24.6 | 16,834 |
| `issue_16_fee_5k` | 304,960 ± 17,413 | 24.6 | 16,521 |
| `issue_10_fee_10k` | 429,469 ± 25,911 | 42.0 | 29,229 |
| `issue_42_fee_10k` | 429,400 ± 25,911 | 42.0 | 29,221 |
| `proposer_fee_delegators_fee_5k` | 304,974 ± 17,411 | 24.6 | 13,909 |
| `issue_13_fee_5k` | 304,900 ± 17,413 | 24.6 | 13,619 |
| `issue_21_fee_5k` | 216,121 ± 12,101 | 24.6 | 13,378 |
| `issue_17_fee_10k` | 346,403 ± 20,175 | 42.0 | 28,149 |
| `issue_20_fee_5k` | 251,968 ± 14,292 | 24.6 | 9,676 |
| `issue_23_fee_5k` | 259,577 ± 14,917 | 24.6 | 8,991 |
| `issue_51_fee_5k` | 304,900 ± 17,413 | 24.6 | 8,955 |
| `issue_46_fee_10k` | 429,462 ± 25,911 | 42.0 | 25,567 |
| `issue_52_fee_10k` | 429,459 ± 25,911 | 42.0 | 25,402 |
| `issue_20_fee_10k` | 365,486 ± 21,723 | 42.0 | 25,251 |
| `issue_15_fee_5k` | 304,960 ± 17,413 | 24.6 | 7,406 |
| `issue_27_fee_10k` | 346,750 ± 20,286 | 42.0 | 24,330 |
| `issue_21_fee_10k` | 317,781 ± 18,824 | 42.0 | 23,955 |
| `issue_35_fee_10k` | 429,401 ± 25,911 | 42.0 | 23,700 |
| `proposer_fee_delegators_fee_10k` | 429,465 ± 25,910 | 42.0 | 22,622 |
| `issue_9_fee_10k` | 429,458 ± 25,911 | 42.0 | 22,359 |
| `issue_43_fee_10k` | 429,400 ± 25,911 | 42.0 | 22,227 |
| `issue_22_fee_5k` | 235,037 ± 13,345 | 24.6 | 1,375 |
| `issue_13_fee_10k` | 429,400 ± 25,911 | 42.0 | 21,459 |
| `issue_23_fee_10k` | 370,398 ± 22,418 | 42.0 | 21,303 |
| `issue_22_fee_10k` | 339,791 ± 20,285 | 42.0 | 20,811 |
| `issue_11_fee_10k` | 429,461 ± 25,911 | 42.0 | 19,810 |
| `issue_8_fee_10k` | 429,461 ± 25,911 | 42.0 | 18,420 |
| `issue_16_fee_10k` | 429,458 ± 25,911 | 42.0 | 13,358 |
| `issue_51_fee_10k` | 429,400 ± 25,911 | 42.0 | 12,284 |
| `issue_15_fee_10k` | 429,461 ± 25,911 | 42.0 | 9,553 |
| `issue_66_10m_fee_10k` | 429,400 ± 25,911 | 42.0 | 1,127 |
| `budget_plus_fee_10m_fee_10k` | 429,400 ± 25,911 | 42.0 | 0 |
| `issue_66_20m_fee_10k` | 429,400 ± 25,911 | 42.0 | 0 |
| `budget_plus_fee_20m_fee_10k` | 429,400 ± 25,911 | 42.0 | 0 |

## How to read this

- The unpaid world is fitted to chain history and tested on held-out epochs. How people react to money is **assumed**: four reactions, each at low, central and high strength. A result that holds only in `high` is a hope, not a finding.
- Spending is simulated. The split penalty uses a snapshot and a limited set of strategies. The score is a valuation under assumptions, not treasury income.
- Pledge comes from accounts linked to a DRep on chain (the funder of its registration, its declared payment address). That misses ADA the DRep holds elsewhere and can count ADA that is not the DRep's. A real programme needs signed declarations.
- A hard cap on voting power is simulated mechanically: delegators of a capped DRep are not modelled as moving away, so its cost in participation is an upper bound.
- Intervals describe simulation noise. They do not cover model uncertainty or selection among designs.
- Only real-world data can measure the reactions. `METHODS.md` describes how a programme could be set up to measure them.
