# Phase 2 Notes & Backlog

Working scratchpad for ideas, methodology upgrades, and pilot design items deferred beyond the frozen Phase 1 (R23.1) screen. Keep entries short and link to the originating issue or review.

## New building blocks & rule ideas

- **Stipend form (gate without piecework)** ([#5](https://github.com/Cerkoryn/RSS-Gov/issues/5)): `activity_gate` decides who qualifies, then qualifying DReps receive a flat share rather than multiplying weight by `r.activity`. Directly tests whether dropping per-vote piecework reduces box-ticking / blanket Abstain incentives.
- **Off-chain / pilot-only mechanics** ([#5](https://github.com/Cerkoryn/RSS-Gov/issues/5)): Award lotteries among qualifying DReps, and sampled peer review of rationales feeding coarse quality bands. Not expressible as pure on-chain formulas; evaluate for pilot design.

## Methodology & next full-rerun improvements

- **Separate yield choosing vs. leaving elasticities** (Council R4/R5): Split `delegator_response` into independent destination-choice and departure-hazard parameters, since stake-pool estimates differ sharply (`0.66` choice vs. `2.74` leaving) and disabling leaving acceleration alone flips 5M delegator-sharing rules negative.
- **Delegator leaving reference yield** ([#41](https://github.com/Cerkoryn/RSS-Gov/issues/41)): Separate from choosing-vs-leaving elasticities — replace the paying-only average yield reference in `model._move` with an account-level expected destination yield (optimized to skip zero-ADA rows and scalarize `flat` to avoid the ~8.5x slowdown), decide explicitly whether `always-abstain`/`no-confidence` enter the denominator, and test against the `chasing.py` stake-pool sample.
- **Unified minimum-pledge buy-in** ([#53](https://github.com/Cerkoryn/RSS-Gov/issues/53)): Apply minimum-pledge top-ups consistently to *any* rule with `min_pledge_ada > 0` (with or without `pledge_leverage`), governed by affordability (`pledge_wealth_multiple * holdings`) and `pledge_min_return` rather than the incidental single-epoch `top_up` pace.
- **Account-backed pledge & owner-balance conservation** (Council R4/R5): Track pledge directly on movable accounts, account for Day-1 declared-pledge revelation vs. newly acquired pledge, and reconcile entrant stake minting and eligibility timing.
- **Voting cost vs. outreach scale**: Decouple `vote_cost_ada`, which today sets both the effort of a vote and how far an ADA of pay goes in reach and newcomers. Give outreach its own scale, sweep both, and bound or ground the delegation redirected per ADA spent.
- **Gate-aware `vote_value`**: Replace the jump to `activity = 1.0` with the gate transitions a DRep can still reach, or a finite-horizon payoff, so that a DRep far below an `activity_gate` does not react as if it could pass it at once.
- **Deterred-proposal harm**: Sweep `forgone_action_ada` beyond Phase 1's 50K default. Let proposers differ in how a fee deters them, separate commercial Treasury Withdrawals from public-good actions, and model fees passed through to the Treasury in withdrawal requests.
- **Pledge farming and borrowing**: Model arbitrage on pledge pay with borrow costs of 3%–6% and custodial ADA declared as pledge on day 1. Test `pledge_pot_rate <= 0.05` with `pledge_hold_epochs >= 18`.
- **Locked-pay leak range and escape**: Vary `lock_reach` beyond the 25% default, read the other scenarios and stress tests with a leak too, price the incentive to split into liquid-paid DReps below the line, and check who controls the CIP-1694 stake validator that holds locked ADA.
- **Ratification-coalition feasibility**: Flag rules that leave more than 33% of active stake unpaid, since those DReps can block the withdrawal that would fund the rule.
- **Regime check and fresh-seed confirmation**: Re-check the model on data after epoch 713. Confirm any shortlist on at least 100 fresh seeds kept out of the screen, and run `central_no_reach` on at least 40 seeds (and `central_whale_split` on more than 10) to remove the bias of picking leaders by 10-seed luck.
- **Split-exposure curves** ([#5](https://github.com/Cerkoryn/RSS-Gov/issues/5)): For shortlisted Phase 2 candidates, plot Sybil split exposure as a curve against the number of identities allowed (rather than only fixed 2–20 and 75 snapshots).
- **Crowding-out sensitivity** ([#5](https://github.com/Cerkoryn/RSS-Gov/issues/5)): Decide whether to model a non-monotonic / crowding-out DRep response channel at small per-vote awards once shortlist candidates are narrowed.

## Pilot design, governance & UI (Phase 2)

- **Multi-body governance scope**: Separately model and evaluate SPO and Constitutional Committee reward designs and ratification/NCL interactions (explicitly outside Phase 1's DRep/delegator scope).
- **Operational pilot architecture**: Delivery costs and UX of non-CIP-159 vs. CIP-159 payouts, signed pledge-declaration registry (anti-double-pledging and custodial/borrowed-ADA rules), multisig custody, audit/oversight budget, and spillover-aware randomized cohort sizing.
- **Community poll divergence** ([#5](https://github.com/Cerkoryn/RSS-Gov/issues/5)): Once poll participation matures beyond early self-selected wallets, consider analyzing how DRep approvals diverge from ADA-holder approvals on designs that skip the largest DReps (who hold >67% of Treasury ratification power).
