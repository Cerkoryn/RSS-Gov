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
- **Higher-precision stress tests**: Run `central_no_reach` and `central_whale_split` on more than 10 seeds for shortlisted candidates, plus reserved fresh-seed confirmation before any pilot shortlist.
- **Split-exposure curves** ([#5](https://github.com/Cerkoryn/RSS-Gov/issues/5)): For shortlisted Phase 2 candidates, plot Sybil split exposure as a curve against the number of identities allowed (rather than only fixed 2–20 and 75 snapshots).
- **Crowding-out sensitivity** ([#5](https://github.com/Cerkoryn/RSS-Gov/issues/5)): Decide whether to model a non-monotonic / crowding-out DRep response channel at small per-vote awards once shortlist candidates are narrowed.

## Pilot design, governance & UI (Phase 2)

- **Multi-body governance scope**: Separately model and evaluate SPO and Constitutional Committee reward designs and ratification/NCL interactions (explicitly outside Phase 1's DRep/delegator scope).
- **Operational pilot architecture**: Delivery costs and UX of non-CIP-159 vs. CIP-159 payouts, signed pledge-declaration registry (anti-double-pledging and custodial/borrowed-ADA rules), multisig custody, audit/oversight budget, and spillover-aware randomized cohort sizing.
- **Community poll divergence** ([#5](https://github.com/Cerkoryn/RSS-Gov/issues/5)): Once poll participation matures beyond early self-selected wallets, consider analyzing how DRep approvals diverge from ADA-holder approvals on designs that skip the largest DReps (who hold >67% of Treasury ratification power).
