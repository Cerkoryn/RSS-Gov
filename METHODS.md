# How RSS-Gov works

RSS-Gov compares Cardano governance reward designs against a simulated year of unpaid governance. Phase 1 explores a wide range of ideas so voters can weigh trade-offs before any shortlist, treasury-funded mainnet pilot or future protocol change.

**How to use this page.** Voters and DReps can read **In short** and **How a simulation works** for the full picture without formulas. Researchers and auditors can jump straight to the technical sections: [The axes](#the-axes), [Data](#data), [Tier A](#tier-a-static-analysis-staticpy), [Tier B](#tier-b-the-model-modelpy), [Validation gate](#validation-gate), [Response assumptions](#what-is-assumed-four-response-channels) and [Ranking by net benefit](#ranking-by-net-benefit-rankingpy).

## In short

A **rule** sets who gets paid and how much. A **design** pairs a rule with a treasury budget or a proposer fee per governance action, and every rule is tested across every standard funding level. Only explicit votes qualify (Yes, No and Abstain count equally). The model cannot judge vote quality.

- **Why there is no free lunch.** Every reward rule trades something off. Paying in proportion to voting power can concentrate power if rewards fund promotion. Paying everyone equally invites fake identities (Sybil attacks). Paying delegators can mobilise idle ADA but spreads budgets thinly. Ignoring a DRep’s own pledge rewards voting power with nothing at risk.
- **What is measured from chain data.** Cardano’s history tells us how often Delegate Representatives (DReps) vote or stop voting and how delegation moves without rewards. We [test the unpaid model against eight historical periods](#validation-gate).
- **What is assumed about behaviour.** The historical data cover unpaid DReps, so we have to make assumptions about how people might respond to rewards. DReps might vote more, spend rewards on promotion or pledge more ADA. Delegators might move for yield, and proposer fees might deter governance actions. We test [weak, medium and strong responses](#what-is-assumed-four-response-channels), plus each response on its own.
- **How to read a result.** Paid and unpaid simulations share the exact same random events, and we average the paired differences. A rise from 20% to 23% is **+3 percentage points** (pp). The `±` 95% interval measures simulation noise only. It cannot tell us how people will actually respond. Check whether a gain holds under weak responses and what it gives up on the other measures.

### The five measures at a glance

| Measure | What counts | Better |
|---|---|---|
| Participation | Share of all delegated ADA represented by an explicit vote, averaged over closing actions | Higher |
| Decentralisation | Fewest DReps who together hold over 67% of voting power. Multiple identities could share an owner. | Higher |
| Skin in the game | Share of delegation backed by each DRep’s own ADA. We estimate ownership from linked accounts, so this measure is provisional. | Higher |
| Treasury cost | Annual payouts and delivery paid directly by the Treasury. Proposer fees cost the Treasury 0 ADA directly. | Lower |
| Sybil risk | Largest extra share of all pay that a group could receive by splitting into several identities in the snapshot tests | Lower |

The [calculation for each measure](#how-the-five-measures-are-taken) explains the
denominators and time windows. Sybil risk measures an incentive. A group’s extra
receipts can include money going to its delegators. The test estimates neither
an operator’s personal profit nor the chance that anyone will split.

### Community approvals

**Which designs deserve more research?** Open any paid design and support as
many as you like. Each gets your full weight for that role. This voluntary poll
is a guide to interest. It cannot change scores, select a shortlist, authorize
spending or cast a Cardano governance vote. Only positive choices are counted.
Unpaid governance remains the comparison case. Zero approvals do not imply opposition.

No wallet is needed to explore or contribute. To participate, connect a mainnet
wallet and sign a free message. No ADA moves. Under **My approvals** you can
review or remove choices, including retired designs, or clear a role.

- **Holder ADA** counts balances and available rewards linked to the signing
  stake key. ADA without a stake key is excluded.
- **DRep voting power** counts the full voting power of an active registered
  DRep. This requires a wallet that supports CIP-95 signing.

In **Each measure**, turn on the community poll to see weights and distinct
approving keys. One person can have multiple keys. Roles can overlap and each
key can support several budgets. Do not add totals across designs or roles.
The sample is self-selected and has no participation denominator. It cannot
establish wider community support. Koios balances and delegation power are
refreshed at tally time. Public totals can lag by five minutes.

Approvals follow the named rule and funding level across model updates, even
when projected outcomes or your ranking weights change. A changed rule or
funding level needs fresh approval.

The polling service receives your stake or DRep identifier. The operator can
see your choices. Only aggregates are public, but a distinctive balance can
reveal a choice. There is no independent public audit. Clearing choices leaves
the identifier and revision to prevent replay. Checking a key can reveal its
weight and revision. Viewing saved choices requires a signature.

### Reading the frontier

Pick any two measures. A design sits on the **Pareto frontier** when no other option beats it on one measure without doing worse on the other. For example, a rule costing 1M ADA that raises participation by 3 points beats a 2M rule with the same 3-point gain, whereas a 2M rule gaining 4 points offers a trade-off. Always compare against every visible design, including unpaid governance, to see what sits on the frontier.

The chart plots the paired point estimates from the ranking before weighting (kept to ten significant digits, so amounts that look identical after rounding can differ by a fraction of an ADA in delivery fees). Ties remain on the frontier together. Lines connect tested designs only and make no prediction about the gaps between them. Filters recalculate the frontier for the visible set, while zooming only changes the visible range. Because even tiny differences can shift the line, check the 95% intervals and all five measures before reading too much into a small lead.

When dated community proposals are present, you can compare the current frontier against the frontier formed before a chosen submission under the same method, filters and response scenario. A new submission can extend the frontier without displacing an earlier point. This isolates additions to the design set and does not reconstruct older model versions.

**Net benefit** puts an ADA value on gains in participation, decentralisation and skin in the game, then subtracts direct Treasury spending and a Sybil penalty based on total payouts, including those funded by proposers. A proposer fee deters some proposals, and the score subtracts a stated default of 50,000 ADA for each. The [ranking](#ranking-by-net-benefit-rankingpy) uses the medium response. Adjusting the weights reorders designs immediately without rerunning simulations. Filters hide rows without changing ranks.

## The question

Which governance gains justify the costs, concentration risks and Sybil risks of paying rewards? To keep facts separate from assumptions, RSS-Gov divides evidence into three tiers:

| Tier | Question | Depends on |
|---|---|---|
| A. Static | Who would this rule pay today, what does it cost, and how gameable is it? | Chain data only |
| B. Model | What happens if DReps and delegators respond with a given strength? | Chain data + assumed response strengths |
| C. Real world | How strongly do people actually respond on mainnet? | A real pilot set up as an experiment |

Tier A results are exact facts about a formula on today’s chain. Tier B results are conditional forecasts. Only Tier C, a real pilot, can turn them into empirical findings.

## How a simulation works

This section explains in plain terms what happens inside one simulated programme. The
sections after it give the formulas and where each number comes from.

### One run

A run is one possible year of Cardano governance (73 epochs of five days) under one
reward rule. It starts from the chain as it is today: every DRep with voting power, its
voting record and pledge, and the accounts delegating to it. Large accounts are copied
one by one and small ones as weighted samples, so that a few tens of thousands of rows
stand for every delegating account. The run then plays the epochs forward one at a time,
in six steps:

<!--FIGURE:epoch-->

*The legend shows which parts copy unpaid governance history, which part is
the reward rule under test, and which parts are assumed responses to rewards. With every
response switched off, a paid run is identical to an unpaid one, except that a proposer fee
still puts proposals off and [locked pay](#every-setting-mechanismspy) still becomes pledge.*

### How DReps behave

**Without rewards**, everything a DRep does copies its own history:

- **Voting.** Each DRep has its own chance of voting on an action, learned from its record.
  Recent votes count more than old ones, and a DRep with a short record is pulled toward
  the typical rate of DReps of its size. The actions are real past ones, replayed in
  stretches of ten epochs picked at random, so busy and quiet times come as they did. Each
  keeps the attention it drew: on a busy action every DRep is more likely to vote. Whether a
  DRep votes is then a weighted coin toss. Votes split into Yes, No and Abstain in the
  proportions the real action got; the model does not try to predict what DReps think of a
  proposal.
- **Stopping.** The model approximates declining participation by having some DReps
  stop permanently while remaining registered. Smaller DReps are more likely to stop.
  The fit measures the net decline in voting, including returns and changes in the mix
  of actions. It cannot identify who quits permanently.

- **Vote rate.** Rules pay by a DRep's *vote rate*: the share of the actions closed in the
  last 12 epochs that it voted on. A DRep that stops voting earns nothing within 12 epochs.
- **Coming and going.** New DReps register at the historical rate. Each starts with a
  delegation, voting habits and pledge drawn from those of real recent newcomers; the
  delegation is new ADA, not taken from another DRep. DReps retire (deregister) at the
  historical rate; the one that retires is the one closest in size to a DRep that really
  retired. Its delegators are left undelegated until they choose again.

**With rewards**, a DRep can respond in the ways below, each only when its response strength
is above zero. Every response is worked out afresh each epoch from what the rule pays at
that moment; none builds up on its own.

- **Voting more** (`drep_response`). A DRep uses the average award per vote
  at full participation. A single extra vote may earn nothing if the DRep is still
  below a threshold. The model assumes an immediate response to that prospect. The higher that is
  next to the effort of a vote, put at 50 ADA, the more its chance of voting rises. For
  example, at the central strength a DRep that votes on half of the actions votes on
  about 59% when a vote pays 50 ADA, and about 76% when it pays 450 ADA. Doubling the pay
  does not double the effect. A DRep the rule would not pay, because it is too small or
  among the largest that are skipped, sees no gain and does not change. Where a rule pays a
  fixed number of places, a DRep that would take one also counts the DRep it moves out as gone.
  The same pull keeps DReps from stopping: what raises the odds that a DRep votes lowers the
  probability that it stops by the inverse odds multiplier. A separate stress test removes this link.
- **Writing rationales** (the same strength). The same reaction, for rules that pay extra for a rationale, with
  the effort of a rationale put at 100 ADA.
- **Registering** (the same strength). Each would-be DRep, with its own size and its own
  ADA as pledge (drawn from those who registered recently), weighs what it would be paid
  next to the effort of voting on everything; the better paid, the more likely it
  registers, up to eight times the historical rate. A rule that pays only DReps with a
  minimum pledge thus draws more of those who have it, and none of the others.
  Where pledge must be held a while, a newcomer's own ADA waits too: it is paid as with no
  pledge during the wait and in full after it, averaged over the rounds left.
- **Attracting delegators** (`reinvest_response`). A DRep can spend rewards on ads, tools or
  staff, which makes it more visible to delegators who are choosing. At the central
  strength, an award equal to the cost of voting on everything makes it 15% more likely to
  be chosen. Under a rule that pays by voting power this helps the largest DReps most,
  which is how a rule can concentrate power.
- **Adding pledge** (`pledge_response`), under rules that count pledge: see below.

### How delegators behave

**Without rewards**:

- **Balances drift.** Each account grows or shrinks a little every epoch. All ADA delegated
  to DReps also swings together, and so does all ADA with always-abstain, as much as they have
  on chain. On average the total delegated to DReps stays level, and always-abstain goes on
  growing, at a pace that fades.
- **Most accounts never move.** In each epoch an account re-delegates with a small
  probability, learned from how long today's delegations have lasted. Accounts of 100,000
  ADA or more have their own rate. A DRep's own accounts stay with it until it retires.
- **Where movers go.** A mover chooses always-abstain, no-confidence or a DRep, in the
  proportions recent movers chose them. Among DReps it favours large ones and active ones,
  with strengths fitted to history so that the spread of voting power keeps to its real
  path. Because movers favour DReps that vote, a DRep that votes more because it is paid
  also gains delegation. That link is fitted, not assumed.

**With rewards** (`delegator_response`), only when a rule pays delegators, they chase
yield in two ways. An account earning less than a typical paying DRep offers becomes more
likely to move: at the central strength, about 1.3 times as likely when the gap is one point
a year, and never more than ten times. And a mover favours DReps that pay more: at the central
strength one point of yield a year makes a DRep about 1.3 times as likely to be chosen.
Yields are felt in full up to 3 points a year, about the most stake pools have offered. Beyond
that more yield always pulls more, but each further point by less than the last: at the
central strength a DRep offering 3 points is 2.3 times as likely to be chosen as one offering
none, one offering 10 points 6.4 times and one offering 50 points 25 times. When a DRep shares
a fixed award with its delegators, each newcomer lowers the yield for the next, so movers are
taken in small batches and the yields are updated in between.

In frozen R23.1, the reference yield that makes accounts more likely to move is the average
yield among *paying* DReps only, weighted by their own voting power. For rules that pay
delegators through a narrow set of small DReps, this can overstate how much ADA leaves
always-abstain even when most movers land on non-paying DReps; check the
`central_abstainers_stay` stress test for sensitivity.

Delegators do not react to what a DRep itself is paid, except through the reach the DRep
buys with it.

### Pledge

Two words are used throughout. A DRep's *voting power* is all the ADA delegated to it,
its own included. Its *pledge* is the part of that ADA it owns itself. The word is
borrowed from stake pools, where an operator's pledge is the ADA it puts into its own pool;
"stake" is kept for stake pools.

The ledger has no idea of a DRep's pledge, so the simulation uses what can be traced on
chain: the accounts that paid for the DRep's registration and that it names in its
metadata. Of the ADA in those accounts:

- the part **delegated to the DRep itself** is its *pledge*. It stands behind the DRep's
  votes and is part of its voting power like any other delegated ADA;
- the whole balance, wherever it is delegated, is the DRep's *holdings*: a measure of
  what it could afford, used only to limit top-ups;
- ADA that **others** delegate to the DRep is voting power and is never counted as
  pledge.

New DReps get the pledge of a real recent newcomer, no more than their voting power, and
their holdings are taken to be that pledge.

**What the chain cannot show.** For most small DReps the trace works: many delegate their
own wallet to themselves, and it makes up most of their voting power. For most of the
largest it does not. Their linked accounts are usually a small operating wallet holding a
few hundred ADA or less, and following every registration, update and vote transaction
leads back to the same wallet. Several of the largest DReps are organisations (wallets,
staking providers, ecosystem companies) whose own ADA sits in accounts nothing on chain
ties to them. A DRep's large delegators cannot be attributed either: the same account
sizes recur across DReps (delegation programmes), and staking providers delegate their
clients' ADA. Two other ways of estimating were tried and rejected. A line fitted through
pledge against voting power explains little of the spread, predicts very different things
depending on which way it is fitted, and is fitted on the same small wallets, so it
inherits their bias; stake pools, whose pledge the ledger enforces, show the same weak
link between own ADA and size. A larger `pledge_wealth_multiple` only scales the traced
balances, so it helps the few DReps whose real wallets were found and leaves the rest
with almost nothing.

So what DReps own beyond what can be traced is an assumption, `untraced_wealth_share`:
a DRep's holdings are taken to be at least that share of its voting power at the start,
0 at low (only what can be traced), 0.1% at central and 1% at high. At 0.1% a DRep with
100M ADA of voting power is taken to own at least 100,000 ADA; at 1% the limit on top-ups hardly binds any more, so the high scenario
is close to no limit at all. Only holdings change: a DRep's starting pledge, and so
today's backing, stay at what can be traced, a floor. In a pilot DReps would declare
their accounts, and own ADA revealed that way would show up as added pledge.

What depends on it: with more untraced wealth, large DReps can add pledge under rules
tied to it, so those rules raise backing more and spread voting power less, and a pledge
hard cap takes far less voting power away. Designs that pay no attention to pledge are
unaffected.

A rule can use pledge in three ways. A *minimum pledge* (`min_pledge_ada`) pays only DReps
with at least that much, and their delegators. Or, set by the *pledge leverage* L, the
same L as [CIP-50](https://cips.cardano.org/cip/CIP-0050) proposes for stake pools:

- **A pledge soft cap**, for pay. Only up to L times its pledge counts toward the DRep's
  reward. With L = 2, a DRep with 10M ADA of voting power and 1M of pledge is paid as if
  it had 2M. It still votes with all 10M. Rewards are shares of the pot, so what one DRep
  does not count goes to the others: the pot is paid in full, and DReps compete for it with
  their pledge. A lone pledged DRep among the paid would take all of it. Pledge is part of
  voting power, so with L = 1 every DRep is simply paid by its pledge.
- **A pledge hard cap** on voting power itself: that DRep would vote with 2M. This needs a
  change to the ledger.

Every grid rule with a soft cap runs at each L in `designs.L` (1 and 2), each its own rule.
Ideas run at the first only: until R21 they ran at both, and what an idea changed was nearly
the same at either. A proposal sets its own L, from 1 to 10,000, the range CIP-50 allows; there, stake above L times the pledge earns no rewards, a
second soft cap beside the one set by k. A larger L counts more of the ADA delegators bring
and makes the DRep's own ADA matter less.

Traced pledge is a small part of today's voting power (*Pledge*, above). Under a soft cap at a
small L, most voting power is therefore not counted for pay; under a hard cap it would not
vote at all. So the one idea with a hard cap runs at an L of its own, 1,000.

A pot can also *grow with pledge* (`pledge_rate`): each epoch it pays at most this yearly
rate on all the pledge of the paid DReps that vote (each counted up to its voting power,
weighted by its vote rate), up to the budget, which becomes a ceiling; the rest is not
spent. Below the ceiling, every unit of pledge earns the same yield, the rate: it is not a
contest, and anyone whose return on ADA is below the rate adds as much as they can. At the
ceiling it is the contest again.

`pledge_pot_rate` does the same for the pledge pot alone, in a rule that also has an equal or
a voting power pot (`equal_share`, `power_share`). Those are paid in full from the first
round; only the pledge pot starts small and grows. What it does not pay is not spent, and
does not enlarge the other pots later. The exception is a rule paid by a proposer fee alone:
its money comes in lumps, which a yearly rate would cut off in the rounds they arrive, so what
the pledge pot leaves waits for the next round.

A rule can also make pledge wait before it counts (`pledge_hold_epochs`, N). Each of the
rules above then counts only the pledge the DRep held at every one of the last N epoch
boundaries as well as now: the least it held over that time. ADA added waits N epochs, ADA
taken out stops counting at once, and ADA moved from one DRep to another starts again. The
clock runs from when the ADA is delegated to the DRep itself, not from when it was first
held, so ADA long held elsewhere still waits. Pledge in place when the programme starts
counts at once: the chain shows how long it has been there. With no wait, pledge added in
an epoch counts from the next round. A pilot would check it from each declared account's
balance and delegation at every epoch boundary. Only pledge waits: the delegator yield on
ADA, a DRep's own included, never does, nor voting power (a hard cap uses the pledge the
DRep has now). One round cannot show a wait, so the facts of a single round (*What each
formula does to today's DReps*, Sybil risk) are those once it is over.

### Topping up pledge

Under such a rule a DRep may add pledge, when `pledge_response` is above zero. It decides
once an epoch:

<!--FIGURE:top-up-->

1. **What is missing.** The pledge it needs so that all of its voting power counts, or
   under a cap on counted power all of the capped amount, minus what it has. If nothing is missing,
   it adds nothing.
2. **This epoch's step.** A small share of the gap, sized so that if nothing else changed
   the DRep would close `pledge_response` of it over the programme: a quarter at the
   central strength.
3. **What it can afford.** Its pledge can grow to at most `pledge_wealth_multiple` times
   its holdings. Surveys of crypto owners find crypto is on average about a fifth of their
   financial wealth, more than half of it for about a fifth of owners, and under 15% for
   most; hence 5 times at the central strength, 2 at low and 7 at high. Holdings are what
   its linked accounts hold, or `untraced_wealth_share` of its voting power if that is
   more (see *What the chain cannot show*); at low, a DRep with no linked accounts adds
   nothing.
4. **Whether it pays.** The extra reward a year the step would bring, with everyone else as
   they are, must be at least `pledge_min_return` of the ADA added: 5% at the central
   strength. Under a rule that pays everyone the same, pledge earns nothing and nobody
   adds any. Under a hard cap the test is skipped: the DRep adds pledge to keep its voting
   power, whatever it earns. Where pledge must be held a while, the extra reward is what the
   step brings once all the DRep's pledge counts, for the share of the rounds left that
   come after the wait: ADA added with 30 rounds left and an 18-epoch wait is paid for 12
   of them, and must earn its minimum return over all 30.
5. **Taking it back.** A DRep that adds nothing in an epoch takes back some of the pledge
   it added during the programme, at the same pace (a quarter of it over the programme at
   the central strength), while that part earns less than `pledge_min_return` a year: when
   others' pledge or a newcomer dilutes its share, or its delegators leave. It never takes
   back the pledge it started with, and under a hard cap it keeps all of it. With a wait,
   it weighs what that part earns once it counts.

**Accounting limitation.** Opening pledge stays fixed while linked account balances
drift. Backing is capped by delegated power, which need not equal current self-stake.
The top-up decision estimates the reward change through pledge at current power,
though actual top-ups also change power. Incumbent voting incentives count direct
awards only. The wealthy newcomer also considers yield on its own stake. These
simplifications matter most around eligibility boundaries and for high delegator shares.

ADA a DRep adds counts as its pledge from then on and joins its voting power, so it
votes. The model treats it as new ADA brought into governance, not taken from another
DRep, and it leaves with the DRep if the DRep retires.

Under frozen R23.1, a minimum pledge (`min_pledge_ada`) triggers top-ups only when the rule
also has a pledge soft cap (`pledge_leverage` > 0): a DRep below the minimum tops up over it
whenever its single-epoch top-up step covers the shortfall and clears the return hurdle
(within its wealth limit). Smaller DReps whose one-epoch step falls short, and rules with
`min_pledge_ada` but no `pledge_leverage`, do not trigger top-ups.

### How the five measures are taken

Four of the five measures come out of each run. The fifth, splitting exposure, uses a fixed set of snapshot comparisons.

1. **Participation.** On every action that closes during the run: the voting power of the
   DReps who voted on it (Yes, No or Abstain alike), divided by all delegated ADA: to DReps
   (including pledge they added), to always-abstain or to no-confidence, or left behind
   by a DRep that retired. It is averaged over all the actions in the run. Because
   always-abstain is in the denominator, moving ADA from it to a DRep that votes raises
   participation, while a DRep that already votes always cannot.
2. **Decentralisation.** At the end of each epoch, DReps are lined up from the largest
   down, and the measure is how many it takes to hold over 67% of all DRep voting power
   (after any hard cap). It is averaged over the second half of the programme, when
   rewards have had time to move delegation. We use 67% because it is the
   [DRep threshold for treasury withdrawals](https://developers.cardano.org/docs/governance/cardano-governance/governance-actions/).
   An actual vote uses active voting stake and also requires Constitutional Committee
   approval. Our count measures concentration and cannot predict how DReps will vote.
3. **Skin in the game.** At the end of each epoch: for each DRep, the part of the ADA
   delegated to it (before any hard cap) covered by its pledge, including any top-ups; summed
   over DReps and divided by all ADA delegated to them. A DRep with more pledge than
   delegated ADA does not make up for another's shortfall. It is averaged over the second
   half of the programme.
4. **Treasury cost.** Each run records annual payouts to DReps and delegators plus about
   0.002 ADA per payment (`payout_fee_ada`) as `annual_cost_ada`. Each recipient gets one
   payment for the programme (see *How payments are made*). The cost axis counts only the
   Treasury's part, `treasury_cost_ada`, added up round by round in the same run. Unspent
   budget and proposer fees add no direct cost.
5. **Sybil risk.** The largest extra share going to a group in the tested splits, computed from the rule and today's chain without a
   simulation: see [Tier A](#tier-a-static-analysis-staticpy).

### From runs to results

Each rule is run many times. Run number 1 of every rule, and of unpaid governance, sees the
same random events: the same actions closing in the same epochs, the same would-be newcomers, the
same coin tosses for who moves and who votes. Any difference between a rule’s run and the
paired unpaid run is therefore due to the rule. A result is the average
of those differences over all runs, with a 95% interval, computed three times:
with weak, medium (`central`) and strong responses. A result that holds across all three does not depend on how strongly people respond.

## The axes

One measure per objective family. Decision quality (and "harmful proposals") is left out:
it cannot be observed on chain, and any label for it would be invented. Proposal
completion is left out as an axis too: too few actions close during one programme to tell
schemes apart on it. The model still simulates ratification, which is checked against
history and reported as `supported_ratified` in the run tables.

| Family | Measure (`config.yaml` name) | Better | Tier |
|---|---|---|---|
| Participation | Share of all delegated ADA, including always-abstain and no-confidence, that casts an explicit vote on an action (`participation`) | higher | B |
| Decentralisation | DReps needed to hold over 67% of DRep voting power (`tau67`) | higher | B |
| Skin in the game | Share of the ADA delegated to DReps that is backed by the DRep's pledge: Σ min(delegated, pledge) / Σ delegated (`backing`) | higher | B, from an on-chain start |
| Treasury cost | Annual direct Treasury spending, including delivery (`treasury_cost_ada`) | lower | B |
| Sybil resistance | Largest extra group share in the tested splits (`split_gain`) | lower | A |

Notes on the choices:

- **Participation** is measured against all delegated ADA, not only ADA already with
  DReps. A scheme that moves ADA out of always-abstain into a voting DRep therefore
  scores, and one that only makes existing DReps vote more scores less than its turnout
  suggests. Turnout among DReps is still reported.
- **Skin in the game** is the reciprocal of leverage. One DRep's surplus cannot cover
  another's shortfall. Today it is under 1%: see the data section for why that number is a
  proxy. It is a share of the ADA delegated, which is the same as voting power unless a pledge
  hard cap limits that. As a share of voting power it would rise under a hard cap with no
  pledge added (to 100% at L = 1), only because the rest of the voting power was taken away.
- **Treasury cost** measures the draw on the shared budget. Each Treasury ADA counts
  as 1 ADA. Fee-only designs and unpaid governance sit at zero on this axis, even when
  proposers fund substantial payouts. The site shows these payouts separately with their
  95% intervals. The stored run and summary columns retain total payouts and delivery.
  For the cost axis and frontier we apply the Treasury share to the paired mean and its
  interval and assess the meaningful difference on this basis.
- **Sybil resistance** is a measured quantity, not a pass/fail gate. It comes from
  fixed tests on the snapshot. The ranking counts what splitting could take as lost.

Each axis has a `meaningful` difference in `config.yaml`: the smallest change worth acting
on. A change smaller than that counts as "same as unpaid" even if it is statistically
clear, and a change larger than that counts only if its 95% interval excludes zero.

## Data

`rss-gov data pull` reads the public Koios API and stores parquet tables under `data/`:
governance actions and their official tallies, every vote, each DRep's voting power in
every epoch since epoch 508, DRep certificates, protocol parameters, treasury totals, and
the accounts currently delegating to each DRep and to the two predefined options.

Two delegator lists are too long to page through (always-abstain has about 200,000
accounts). For lists over 5,000 accounts, every account of at least 100,000 ADA is fetched
exactly and the rest are represented by evenly spaced sample pages with a weight. Accounts
of at least 100,000 ADA hold about 90% of delegated ADA.

**A DRep's pledge** is not a ledger concept. Two clues are on chain and both are
downloaded: the account that funded the DRep's registration transaction, and the
payment address the DRep declares in its metadata. The current balance of those accounts,
each counted once, is what the DRep is known to hold. Only the part delegated to the DRep
itself counts as its pledge: own ADA delegated elsewhere is not behind its votes, and
ADA others delegate to it is never counted as pledge. This is a proxy with errors in both
directions: a DRep can hold ADA in
accounts never linked to it, a registration can be paid for by someone else, and a
declared address proves nothing about control. It is good enough to show the order of
magnitude (most large DReps vote with thousands of times their pledge) and not good
enough to pay on. A programme that rewards pledge needs accounts declared and signed
for by the DRep key.

Raw pages are cached, so a pull can be rebuilt offline; `manifest.json` records a hash per
table and `calibration.json` copies those hashes.

## The building blocks

Every design is a rule and a budget. A rule is built from a few blocks, each a choice
that can be said in a few words, and the site writes every rule out as one sentence made
of them:

> Pays 5M ADA a year. DReps that voted on at least 70% of recent actions qualify. The 30
> largest DReps are not paid. 20% goes to DReps, split by voting power counted up to each
> DRep's pledge. 80% goes to their delegators, split across the paid DReps the same way,
> but not through the 70 largest.

Rules come from three places, treated alike (`designs.py`). **The grid** is every
combination of the blocks under `designs.grid` in `config.yaml`:

| Block | Choices |
|---|---|
| Who qualifies | DReps that voted on at least 70% of the actions closed in the last 12 epochs |
| Skip the largest | none, or the 10 or 30 largest DReps are not paid |
| Pay only the next | all the others, or, where the split is equal, only the next 100 |
| How the DReps' money is split | equally, by voting power, or by voting power counted up to L times the DRep's pledge |
| Share to delegators | none, half or 80%, split across the paid DReps the same way as the DReps' money |
| Not through the largest | delegators of every paid DRep, or not those of the 70 largest |

A limit on how many are paid is tried only under an equal split. Under the other two, the
DReps it would leave out get next to nothing anyway.

A grid rule's name lists its blocks: `by_pledge_skip30_d80_not70` is split by pledge, the
30 largest skipped, 80% to delegators, not through the 70 largest; `_L2` after them means
L = 2, and none means L = 1. Beside the grid:

- **Ideas**: one rule for each distinct idea tried so far, under `designs.ideas`, whether it led
  anywhere or not, so that anyone can see the trade-off it makes. Some are the shapes
  anyone would think of first (pay by voting power, pay every DRep the same), some are the
  published proposals in the table below, and some change one block in a grid rule, or
  add one setting to it (`base`), so that what that one change does is plain.
  `LESSONS.md` says where the ideas led.
- **Proposals**: rules people submitted (see *Proposing a rule, or a new block*).

Every rule runs at every budget in `designs.budgets_ada`, 1M to 20M ADA a year, spread
evenly over the programme, so no idea is judged at a budget that suits another. A design is
named after its rule and budget (`by_pledge_skip30_d80_not70_5m`). A rule paid by a
proposer fee runs at every fee in `designs.fees_ada` instead, on the fee alone, whether it
is an idea or a proposal; one paid by both (`fee_tops_up`) runs at every budget with the fee
`designs.top_up_fee_ada` on top. A grid rule with a pledge soft cap runs at every L in `designs.L`
as well, each its own rule; an idea with one at the first. Two rules with the same settings
are run once, under the first name: ideas before the grid, the grid before proposals. An idea
that does what another listed rule does is not listed either: delegators sharing in their
DRep's own pay (`passthrough`) is what the grid's delegator block already does, and ideas that
changed nothing beyond luck until R21 were taken off the list (`LESSONS.md` names them).

### Every setting (`mechanisms.py`)

The blocks are settings of one family of rules. The family has more settings than the grid
uses; ideas and proposals may use any of them.

**Only explicit votes are paid.** Yes, No and Abstain count alike; not voting earns
nothing; nothing is paid for merely being registered or holding delegation. Each epoch a
DRep's weight is

    eligible × rank × size^alpha × vote rate × (1 + bonus × rationale share)

where `vote rate` is the share of actions closed in the last 12 epochs that the DRep voted
on, and `size` is its voting power, limited by `cap_ada` and by L × pledge (`pledge_leverage`), or,
with `basis: delegators`, its number of delegating accounts. Weight is linear in the vote
rate, so every vote earns the same increment.

- `eligible` applies a minimum voting power in ADA, a minimum share of all DRep voting
  power (`min_share`), a minimum number of delegators, a minimum pledge
  (`min_pledge_ada`) and a minimum vote rate.
- `rank` handles "skip the K largest, pay the next N". The K largest are weighted by
  `top_weight` (0 skips them; 0.25 pays them a quarter). With `roll_down`, a place among
  the N passes down when a DRep above does not vote: a DRep keeps the part of a place left
  after the DReps ranked above it are expected to vote (their vote rates), which is
  close to what paying the first N voters on each action would come to.
  `skip_share` skips instead the largest DReps that together hold at most that share of
  all DRep voting power, counted again each round, so more are skipped as power spreads.
  A design never pays fewer DReps than it leaves out: when the K largest are skipped
  (`top_weight` 0), at least K DReps are paid, as far as that many qualify. If fewer than K
  qualify below the line, the smallest that qualify among the K are paid in full too (with
  `skip_share`, as many as are skipped that round), and a limit of N paid gives way to it.
  `min_paid` raises the floor above the number skipped.

The weights split the DReps' pot. `equal_share` splits that fraction of it by vote rate
alone, and the rest by the full weight. Beside a pledge soft cap (`pledge_leverage` > 0, no
hard cap, `alpha` > 0, `basis: power`), `power_share` splits that fraction of the DReps' pot
by voting power (still subject to `cap_ada`, `alpha` and vote rate) without the pledge soft
cap, leaving a positive remainder (`equal_share + power_share < 1`) split by pledge: two pots
in one rule, one for voting and reach and one for skin in the game. A DRep adds pledge for
the extra award from the pledge pot (though a minimum pledge or `pledge_rate` can still
motivate top-ups across both pots).

*Base pay* (`base_per_vote_ada`) comes before all of this. The `base_n_pay` largest DReps that
qualify (0: all) first get that much for each vote, whatever their size. DReps the rule skips
as too large get it too. It takes at most `base_max_share` of the pot: if the votes would cost
more, every base payment is scaled down. The rest of the rule then splits what is left, as if
that were the pot; delegators share only that. The vote-rate gate and the other conditions
under *eligible* apply to both. Base pay cannot be combined with `per_vote_ada` or a rationale
bonus. A DRep weighing one more vote counts what its base pay leaves for the rest.

Two settings stop the pot being spent in full; the unspent ADA is never paid:

- `per_vote_ada` pays a fixed amount per vote instead of a share. Votes are the vote rate
  times the actions closing per epoch on average. If the votes would cost more than the
  pot, every payment is scaled down. The rate is a ceiling. It requires `alpha`,
  `delegator_share`, `equal_share` and `rationale_bonus` all to be zero. A second
  equal pot or a bonus could otherwise exceed the promised amount.
- `max_award_share` limits any one DRep to that share of the DReps' pot. By default the excess
  is not handed to the others; setting `redistribute_cap` shares it proportionally among the
  remaining uncapped paid DReps until none exceeds the cap (or every paid DRep is at it).
  What a DRep expects from voting or adding pledge is worked out the same way, with the
  excess shared out again as it would be if that DRep alone changed.

**Locking pay.** With `lock_above_ada`, a DRep with more voting power than this is paid just as
much, but in ADA that is locked as its own pledge until the programme ends. The aim is to pay
the largest DReps without paying for their promotion. After each round the locked ADA joins
the DRep's pledge and its voting power. The DRep can neither spend it nor take it back. The
size is counted again every round, so a DRep that grows past the line is paid in locked ADA from
then on.

Such pay would go to a time-locked script address that carries the DRep's own stake key. The
ADA then stays delegated to the DRep, needs no declared account and no ledger change, and
opens on a set date. A programme would have to check on chain that the stake key still
delegates to the DRep. Each payment is an ordinary output, not a direct deposit. Few DReps
are above the line, so the model charges the same delivery cost for all.

Two things the lock cannot do. It cannot stop a DRep from spending other ADA that it would
otherwise have kept, which is why the score assumes that
[a quarter of the lock leaks](#what-is-assumed-four-response-channels). And it cannot stop a DRep
above the line from splitting into several below it to be paid in spendable ADA. The Sybil test
counts pay the same whether it is locked or not, so the score does not charge for that. What
DReps do with the ADA once it opens is not modelled.

A share of the pot can go to delegators, always through a DRep that is paid and voted.
Delegators are paid per ADA they delegate: a DRep's delegators always share its part in
proportion to their ADA. Paying every delegating account the same would pay anyone who
splits a wallet into many accounts, which costs only a refundable deposit. What differs
is how the delegators' part is split across DReps (`delegator_mode`):

- `passthrough` follows the DRep rule: each DRep's delegators share a part in proportion
  to the DRep's own award. Under proportional pay every ADA then earns the same; under
  equal pay, an ADA delegated to a small DRep earns far more than one delegated to a
  large DRep.
- `flat` pays one yield per ADA, times the DRep's vote rate, through every paid DRep,
  whatever its size. A pledge soft cap then decides only whether a DRep's delegators are
  paid at all, not how much: they are paid on every ADA they delegate.
- `per_drep` sets the split across DReps independently of the DRep rule: each paid DRep's
  delegators get a pot in proportion to its counted voting power (after any cap and
  pledge soft cap) to the power `delegator_alpha`, times its vote rate. At 1 every counted
  ADA earns the same; at 0 every DRep's delegators get the same pot; 0.5 is in between.

Delegating to always-abstain or to a DRep that does not vote earns nothing.
`delegator_k_exclude` pays nothing to the delegators of the K DReps with the most voting
power, though those DReps can still be paid themselves; the delegators' part is shared
among the delegators of the other paid DReps. As with skipping DReps, delegators are always
paid through at least K DReps, as far as that many are paid: when fewer are paid outside
the K largest, the delegators of the smallest paid among them are paid too. `delegator_yield_cap` k holds every paid
DRep's delegator yield to k times the flat yield at its vote rate (what `flat` would pay
it), and shares what that frees among the other DReps' delegators by their pots, until
none is above the line: at 1 it is the flat yield, and large k changes nothing.

**How payments are made.** Payments go straight into reward accounts as direct deposits,
which [CIP-159](https://cips.cardano.org/cip/CIP-159) adds to the ledger: no transaction
output, so no minimum amount, and nothing for a recipient to claim. CIP-159 comes with a
hard fork; every design here assumes it is live, and every recipient is paid however
little it earned. `pilot_testable` marks the designs that need no ledger change beyond it. Payments are scripted in batches; each
deposit adds about 40 bytes to a transaction, about 0.002 ADA in fees.

`pledge_leverage` ties the voting power that counts for rewards to L times the DRep's pledge: a
pledge soft cap. It is 0 (off) or an L of at least 1; `true` in `config.yaml` means each L in
`designs.L`. With `hard_cap` it limits *voting power* itself: a pledge hard cap. That changes
ratification and needs a hard fork, and an amendment too: the
[Constitution](https://github.com/IntersectMBO/cardano-constitution) gives DReps "voting power
equal to the number of lovelace delegated to them" (Article II, Section 4). Such schemes are
simulated and flagged `pilot_testable: false`.

**What the Constitution asks of paid governance.** The same section says that DReps must
publicly disclose any compensation they receive, and that a DRep "shall not offer or provide
compensation to an ada owner in exchange for being appointed as a DRep". Here the programme
pays delegators, not their DRep, but whether a design that pays them keeps to that clause
is for the Constitutional Committee to judge, not for a simulation. Section 7 asks every
treasury withdrawal to name its administrators, pay for independent audits, say when money is
returned, and stay within the net change limit; none of that is costed here.

### Paying from a proposer fee

`fee_ada`, the *proposer fee*, funds the pot from governance actions instead of a budget:
each action that closes adds that much, as if that part of its proposer's deposit were kept
as a fee rather than returned ([CIP PR #1117](https://github.com/cardano-foundation/CIPs/pull/1117)
proposes this). Today every deposit is returned, so a fee needs a ledger change and such
designs are flagged `pilot_testable: false`. A rule says only whether a fee pays it
(`fee_ada: true`), as it sets no budget; each design sets the fee.

The money arrives in lumps: many epochs close no action, and a busy one closes many at once.
Total payouts therefore vary with the number of actions in each run.
Behaviour follows the steady flow, the fee times the average number of actions closing
per epoch (less those the fee puts off, below), because that is what a DRep or delegator can count on; reacting to each lump
would make a fee look worse only because the model's actors look one epoch ahead. At the
same expected money a fee therefore buys the same reactions as a budget, with payouts that
move with the number of actions.

Each lump is paid for the actions that brought it. Where a rule on a fee alone pays by the vote
(`per_vote_ada`, `base_per_vote_ada`), a round pays for the actions that closed in it, not for
the average number. If no action closed but money is left from earlier rounds, that money is
paid at the average number.

**Fewer proposals.** A fee makes proposing dearer, so fewer proposals are made. No proposer
has paid one (today the whole deposit is returned, and it has not changed since governance
began), so how many are put off is assumed: every 10,000 ADA of fee halves the number of
governance actions (`assumptions.fee_halving_ada`). A fee of 1,000 ADA puts off about 7% of
them, 5,000 ADA about 29% and 10,000 ADA half. In each run, each action history brings is
made or not by that chance. Fewer actions bring in less money and leave DReps fewer to vote
on: each vote earns what it did, and voting on all of them takes less effort. An ADA of pay
does not buy more promotion or draw in more newcomers for that: both are measured against
the effort of voting on the usual number of actions. Which proposals are put off is left to chance; in practice those worth least to their proposers
would go first.

Across the tested fee levels, higher fees deter more proposals and leave fewer governance
actions to vote on. Lower fees allow more proposals but raise a smaller reward pot.

To compare the two sources, two rules are also paid by a proposer fee and no budget: one
that pays DReps only (the idea `proposer_fee`) and one that pays DReps and their delegators
(`proposer_fee_delegators`). Like every rule paid by a fee, each runs at every fee in
`designs.fees_ada`: 1,000, 5,000 and 10,000 ADA per action, 1% to 10% of today's 100,000
ADA deposit. At the past pace of about 85 actions a year,
less those put off, these bring in roughly 0.08M, 0.3M and 0.43M ADA a year, all below the
smallest budget. The site and the report set them beside the same rules paid from a budget.

**A fee on top of a budget.** With `fee_tops_up` the two are added: each design has a budget
and the same fee, `designs.top_up_fee_ada`, on top. Budget and fees mix in one pot, so each
payout is the Treasury's in proportion to the budget money in the pot at that round, and the
Treasury never pays more than the budget and its delivery. The fee puts off as many proposals
as it would alone, and the budget is then spread over fewer actions, so each vote earns more.
That alone raises the gains: a lead over the same budget without a fee is not the worth of the
fee's money. `LESSONS.md` (C23) takes the two apart.

**Who pays.** Proposers fund the pot directly, so a pot paid by fees alone costs the Treasury
nothing. A fee can still have indirect costs. At epoch 673, 70 of 167 historical actions (about 42%)
were ratified Treasury Withdrawals. Proposers could include the fee in their requests,
passing it back to the Treasury if approved. The model excludes this possibility, and
the voting effort saved.

**What a forgone proposal costs.** A proposer may be unwilling to pay for an action that
benefits many others, so a fee can discourage valuable actions. The score subtracts
`ranking.forgone_action_ada`, 50,000 ADA, for each action that the fee is expected to put off
in a year, at the historical rate of actions. This is a stated default, not an estimate:
nobody knows what the missing actions would have been worth, and some would have been worth
nothing. It is the same for every action and every reaction. Phase 2 will test a range of
values and treat Treasury Withdrawals apart from other actions.

The report and site also show the expected number put off per year, and the loss per missing
action at which the score would be zero. A fee needs a ledger change even if its score is high.

### Published proposals

Each is the closest rule the settings can express, not an exact copy.

| Idea | Rule | Source |
|---|---|---|
| `middle_out` | equal pay, skip the 10 largest, pay the next 100 | [ExcludeKPayN](https://github.com/Cerkoryn/ExcludeKPayN/blob/main/paper.md) |
| `exclude_k_pay_n` | 10 ADA per vote, skip 10, pay the next 200 with roll-down | ExcludeKPayN, per-proposal form |
| `top_m_equal`, `top_m_proportional` | the 100 largest, equal or by voting power | [IO Research, Reward Schemes for DReps in Voltaire](https://docs.google.com/document/d/1_uadn9Ord3mAYQGWHQySR73CQciVk2YNc5rt8npJ6Aw), variants 1a and 2a |
| `threshold_k` | DReps with at least 1/k of all voting power (k = 100) get 1/k of the pot each; the rest is not spent | [Birmpas et al., FC 2025](https://arxiv.org/abs/2406.10525) Threshold(k); IO Research variant 1b |
| `threshold_k_proportional` | the same DReps, paid by voting power | Birmpas et al. variant 2; IO Research variant 2b |
| `equal_plus_power` | half equal, half by voting power | [CIP PR #1117](https://github.com/cardano-foundation/CIPs/pull/1117) hybrid split |
| `top_haircut` | proportional, 70% vote rate and 10 delegators to qualify, the 20 largest at 25% | [Cardano forum: DAO incentive models](https://forum.cardano.org/t/lessons-in-decentralized-governance-what-cardano-can-learn-from-dao-incentive-models/154264), DRep side of experiment 1 |
| `top_100_gated` | the 100 largest with a 70% vote rate, equal pay | Optimism's top-100 participation rewards ([DAOstar survey](https://forum.scroll.io/t/delegate-incentive-programs-daostar-research/470)) |
| `delegators_first` | 90% to delegators of DReps voting 70%, flat; DReps by voting power, at most 10% of their part each | ENS-style split (same forum post) |
| `delegator_count_sqrt` | square root of the number of delegators, at most 5% each | the same forum post, experiment 4 |
| `pledge_soft_cap`, `pledge_hard_cap` | by voting power counted up to L times the pledge (soft), or limited to 1,000 times it (hard) | pledge in stake-pool rewards ([Brünjes et al.](https://arxiv.org/abs/1807.11218)); L as in [CIP-50](https://cips.cardano.org/cip/CIP-0050) |

### What the settings cannot express

- **Pay that depends on how a DRep voted**: rewarding the winning side
  ([Beccuti & Schneider](https://arxiv.org/abs/2610.07959)), prediction-market accuracy
  scores, penalties for the losing side. The model draws vote direction from history and
  has no "correct" outcome, so this would reward conformity, not judgement.
- **Judged quality**: peer-review juries, retroactive rewards, rubric scores, delegator
  ratings. None is computable from the chain; a rationale anchor is the closest.
- **Linking DReps run by one operator**: the chain has no identity.
- **Delegator mechanics**: time-weighted balances, one-time bonuses for leaving
  always-abstain or a large DRep, matching new delegation, caps per delegator, and a pool
  that grows with participation. Each needs a response assumption with no data behind it.
  Equal pay per delegating account is left out on purpose: it pays for splitting wallets.
- **Separate conditions for base pay and the rest** (IO Research variant 3 in full): base pay
  can go to more DReps than the rest of a rule pays, but both share one set of conditions.

Pay per action is approximated per epoch: `roll_down` uses expected votes, and
`per_vote_ada` uses the average number of actions per epoch.

## Tier A: static analysis (`static.py`)

The rule is applied to today's real DReps with no behaviour change. Reported: how many
are paid, the size of awards, the share of them going to the ten best paid, how many
delegating accounts would be paid, the voting power a hard cap would leave, and two
splitting measures. A proposer fee is counted at the average pace of
closing actions in history, less the proposals it puts off; `fee_share` is the share of the
money it brings in.

**An outsider splitting.** Someone brings as much ADA of its own as the largest account that
delegates today holds, and poses as several DReps instead of running one. It spreads the ADA
equally over 2 to 5,000 fake DReps, each paying its deposit, voting on everything, attaching a
rationale to every vote, holding its ADA in as many minimum-size accounts as the rule demands,
and counting it as pledge. Reported: the most it could take of the pay, and how much of that
exceeds the most it could take with one honest DRep. Only the excess is a Sybil gain. The ADA is
the outsider's own, and at stake however it is spread, so what it would earn as one DRep is the
reward for taking part.

One honest DRep need not put in all the ADA its owner has. A limit by rank is a cliff: a DRep
just large enough to be among the largest is paid nothing, and one just below them is paid in
full. An owner above the cliff would hold some ADA back and be paid, so that is what splitting is
compared with: the best of putting in all of it, or as much as any existing DRep holds (the most
that still ranks below that DRep).

The size is read from the chain, not chosen, and the gain changes gradually with it. Two limits:
one owner may have several accounts, and a large account may hold ADA that belongs to many.

**An insider splitting.** Try every incumbent, ordered by voting power, at 2, 5, 10
and 20 equal identities. Each votes on everything with a rationale both whole and split.
Others keep their observed activity. Power, traced pledge and delegators follow in equal
parts. This assumes cooperation, no loss of stake to extra deposits and the ability to
sustain that effort across identities. The comparison describes hypothetical positions
in the snapshot. It says nothing about the intentions of individual DReps.

**Who gains.** The score uses `split_gain`, the larger of the outsider's extra share and
the largest extra group share found across incumbents. Group receipts include the
operator award and the payouts to **all** following delegators. The separate
`operator_extra` uses only the award and yield on traced self-stake. Both compare
fractions of total payouts in each strategy, so when a rule underspends the denominator
may also change. The cash diagnostics instead maximise the difference in ADA per round
before dividing by a common reference, today's unmodified payout. Their maximising
positions can differ. A zero reference has no defined cash share.

**Other strategies.** The unranked 75-way comparison illustrates sensitivity to the
number of identities. Where account counts do not affect pay, another check moves
only traced self-stake to a second identity after its deposit and leaves outside stake
on the original identity. The one-identity comparison sheds all outside delegation
instead. Each compares operator receipts with the same whole position at full effort.
Their maxima need not coincide. Shedding delegation may be infeasible. Neither result
isolates a pure identity premium. These tests leave out unequal splits, additional
untraced wealth and responses by other people.

## Tier B: the model (`model.py`)

A run follows the six steps in [How a simulation works](#how-a-simulation-works).
State: every DRep with voting power, and about 64,000 account rows that stand for the
270,000 delegating accounts. Details not given there:

- The reward round uses what the chain shows at the start of the epoch, before that
  epoch's moves and votes. A round pays nobody while no action has closed in the last 12
  epochs, as there is then no recent vote to pay for: its money waits for the next vote.
  Other money a round does not pay out, because nobody qualifies or a pay
  per vote or a rate on pledge does not need it, carries over to the next. What
  `max_award_share` holds back does not: the limit is a share of the pot, which would grow until
  everything was paid after all.
- A mover picks always-abstain, no-confidence, or a DRep with weight
  `(voting power + floor)^theta × exp(beta × vote rate)`, times the reactions in the table below.
- Past actions are replayed whole (threshold, support among voters, abstention share and the
  attention drawn), in stretches of `block_epochs` (10) epochs that may start anywhere, so the
  links between those, and how many close at once, stay as observed. A DRep votes with its own
  fitted probability, shifted on the log-odds scale by the action's attention.
- A DRep with ADA `x` stops voting for good with chance
  `rate × (x / 1M)^-size × exp(-x / top)` per epoch. Pay multiplies that by `exp(-shift)`, with
  `shift` what the pay adds to its log-odds of voting. Nobody has been paid to stay either, so
  this is assumed along with `drep_response`.
- Ratification follows the ledger rule for DReps: yes power over active power, with
  non-voters counted as no, abstain votes and inactive DReps removed, and no-confidence
  ADA counted as yes on a motion of no confidence and as no on everything else. On history
  this rule alone reproduces 122 of 123 outcomes.

SPOs and the Constitutional Committee are not modelled. The scope is DReps and their
delegators.

### What is fitted, and from what (`calibrate.py`)

| Parameter | Source |
|---|---|
| Each DRep's vote probability | Its own vote history, a vote counting half after 10 epochs (`half_life`), shrunk toward DReps of similar size, and faded by how many such DReps have since stopped voting |
| How soon DReps stop voting, by size | Maximum likelihood: how much vote rates must fade to match the votes cast 20 and 40 epochs later |
| Attention per action | The logit shift that reconciles the vote rates of 18 epochs earlier with the action's real turnout |
| Re-delegation rate, large and small accounts | Age of current delegations in the account table, DReps' own accounts left out |
| Share of moves to abstain / no-confidence | Where recent movers went |
| Preference for active DReps (`beta`) | Maximum likelihood on where large recent movers went |
| Preference for large DReps (`theta`) | Simulated: the value that keeps the effective number of DReps level on average |
| Balance drift | Simulated: ADA delegated to DReps level on average; always-abstain growing at its recent pace, which halves every 30 epochs (`trend_half_life`) |
| Balance swings | How much each total has moved in steps of ten epochs, and the turnover of DRep power shares |
| DRep arrivals and retirements | Counts and sizes; a DRep that only lost its last delegator has not retired, since the model empties those by itself |

The recent dynamics window begins after the later of epoch 561 and the cutoff minus
`window_epochs` (80). This avoids the registration rush. The empirical replay pools
have their own 80-epoch limit. Voting features use earlier closed actions back to epoch
540. For voting decay we deliberately retain all available origins from 540, with
targets closed by the cutoff at lags of 20 and 40 epochs. The extra history helps
estimate infrequent losses among large DReps, at the risk of mixing earlier and later
behaviour. The calibration records the earliest and latest origin and target count by
lag. Restricting this fit to the recent window at epoch 673 changes the rate parameter
from 0.00486 to 0.00309. Both versions met the average limits in the R22 review.
This is a substantive modelling choice that the history check alone cannot settle.

Four of these choices are about how to carry the past forward, and each was made by what
forecast best from many past dates:

- *Level, not trend*, for the ADA delegated to DReps and for concentration. Their rises and
  falls over 40 to 80 epochs did not last, and a model that carried them on missed by more than
  one that assumed no change. Always-abstain is the exception: it has kept growing, ever more
  slowly.
- *DReps stop voting.* Without this the model expects too many votes, and more so the further
  ahead it looks: a DRep's vote rate is a fair guess for the next few epochs, not for a year.
- *Stretches of past actions* rather than single ones: contested times last for weeks.
- *DReps' own accounts stay.* They rarely move on chain. When the model let them, it emptied
  small DReps that have one delegator, themselves, several times faster than happens.

`theta` is not taken from individual movers' choices, though those are close to it (0.6 to 0.9
over the dates tried) and are kept as a diagnostic. Real inflows are lumpier than a size rule
(the five most-chosen DReps take 40–60% of moving accounts), so a rule fitted to choices alone
lets concentration drift, while over 67% of the power has stayed with 20 to 28 DReps.

### Validation gate

The whole procedure above is repeated as if it were an earlier date, eight times
(`test_starts`), four epochs apart, the last one 40 epochs before the newest data. Each time it
reconstructs the population and runs 40 paths without
rewards over the next 40 epochs (`test_epochs`). The *typical error* of a measure is the
average size of its miss over the eight dates, so misses in opposite directions do not cancel.
The check passes when it is within the tolerance in `config.yaml` on every measure: the DReps
holding over 67%, the effective number of DReps, the ADA with DReps and with always-abstain,
the number of DReps, share turnover, turnout, ballots per action, and the share of supported
actions that are ratified. Beside it stands the typical error of *no change*, which takes every
measure to stay as it was. `rss-gov calibrate` prints the table; every later command warns if
the check failed.

Until R21 the check had one start date. A single date can pass by luck, or fail on one event:
the model then in use passed with data to epoch 666, failed with data to 673, and on the newer
data failed from all 31 dates tried. The tolerances are unchanged. Averaging across eight dates
tests typical accuracy rather than a single period.

What this test does and does not show:

- It tests the model *without* rewards, all that history can test. Whether people would react
  to pay as assumed, nobody can check before a real programme.
- The eight periods overlap, so they are far fewer than eight independent tests. One event that
  nobody could foresee, such as a much contested vote, moves several at once, and a single date
  can be over a tolerance while the typical error is not. The report and the site show the
  newest forecast by itself.
- Most of these quantities move little in 40 epochs, so assuming no change is hard to beat. The
  model is of use where it does as well as that, because it also says what moves.
- The bands use pointwise quantiles of 40 paths. Their tails are imprecise. Intervals
  beside a design quantify simulation noise under fixed assumptions.
- The eight windows at epoch 673 cover only 68 distinct epochs. Model choices used this
  history. A later rolling check still overlaps it. The calibration saves signed errors,
  the most recent three dates' mean absolute error and the worst miss. Extra diagnostics
  compare participation and the second-half count holding over 67% of power with the
  measures used for scoring. Observations omit any stranded balances. Simulated ballot
  counts can include registered voters without power, whose contribution is shown
  separately. These diagnostics have no new pass threshold.
- The account table exists only for today. Earlier DRep totals are divided using today's
  account mix. The fraction of weighted ADA with a later delegation date measures
  exposure to future information. It does not measure the resulting bias.
- The fitting streams start at 0, as do the original design runs. Historical checks now
  start at 2000, separate from both. The previous confirmation streams 1000–1099 have
  already been examined. Use previously unused streams for any new confirmation.

### Prospective forecast

At epoch 673 we froze 40 unpaid paths (seeds 3000–3039) through epoch 746, with the
input snapshot, source, fitted parameters, tolerances and definitions. The first
40-epoch checkpoint ends at 713. Earlier prefixes are diagnostics. Each new observation
is compared to the original paths without refitting. This is a single forecast and
cannot by itself establish a typical error across dates.

The [R23 archive and scoring instructions](https://github.com/Cerkoryn/RSS-Gov/tree/55dae37663bae8ae9189050bfab1f94818c29da6/forecasts/epoch-673-r23)
identify the saved paths and the scorer that leaves action measures ungraded when
no actions close. The SHA-256 digest of the original `freeze.json` is
`ec9ca5f6722de82628429da07830d6bf5523855e2cefed1bff344e1b8f597ea7`.
GitHub [recorded the public push](https://github.com/Cerkoryn/RSS-Gov/actions/runs/48922415539)
on 12 December 2026 at 02:59:08 UTC. Verify the archive and use the source in `../unpaid-forecast-673-r23/source`.
Score each prefix against the frozen no-change baseline and preserve its observation
manifest. The 40- and 73-epoch checks overlap. A miss at 713 calls for diagnosis
and a warning on affected conclusions while preserving the original paths to 746.

### What is assumed: four response channels

Each trade-off has its own channel, so a result can be traced to the assumption it rests
on. With every channel at zero, paying changes nothing (the tests check this), apart from pay
that the rule itself locks as pledge.

| Channel | What it does | Trade-off it drives |
|---|---|---|
| `drep_response` | A DRep's log-odds of voting rise by `response × log(1 + average award per vote at full activity / vote cost)`, and its stopping probability falls by the inverse odds multiplier. The same strength scales rationale publishing and new registrations. | Participation |
| `delegator_response` | A mover's log-weight for a DRep rises by `response` per point of annual yield; accounts earning less than the reference yield—in frozen R23.1, the average yield among *paying* DReps only, weighted by their own voting power—become more likely to move. Yield falls as delegation arrives. For rules that pay delegators through a narrow set of small DReps, this paying-only reference can overstate ADA leaving always-abstain even when most movers land on non-paying DReps (check `central_abstainers_stay`). | Mobilising idle ADA; where it goes |
| `reinvest_response` | A DRep's pull on movers is multiplied by `(1 + award / upkeep)^response`, where upkeep is the cost of voting on history's average number of actions: awards pay for reach. Under a power-proportional rule this adds about `response` to the exponent with which movers already favour large DReps. | Concentration under proportional pay |
| `pledge_response` | Under a rule that ties rewards or voting power to pledge, a DRep closes this share of its missing pledge over the programme. Under a pledge soft cap, only the pledge that would count for rewards is missing (no more than any cap on counted power allows), and a DRep adds each part only while the extra award it brings is at least `pledge_min_return` a year on that ADA. Under a pledge hard cap a DRep adds it to keep its voting power, whatever it earns. Either way its pledge grows to at most `pledge_wealth_multiple` times its holdings (the ADA in its linked accounts, or `untraced_wealth_share` of its voting power if more), a bound on what it could buy, and the ADA it adds joins its voting power. Under a soft cap it takes added pledge back at the same pace once it earns less than that return. | Skin in the game |

`low`, `central` and `high` move all four together. `voting_only`, `yield_only`,
`reinvest_only` and `pledge_only` switch on one channel at its central value; the report
uses them to show which assumption each result depends on. A scheme's score for ranking is
its net benefit with `central` (see *Ranking by net benefit*). The central values are guesses. A design is credible only if
its verdicts hold from `low` to `high`.

**Stake-pool benchmark for `delegator_response`.** The strength of yield-chasing can be
checked against the one place where Cardano delegators have long earned yield: stake pools
(`rss-gov data pools`, then `rss-gov chasing`). The same accounts choose both a pool and a
DRep. A sample of DRep-delegating accounts (4,000 of at least 100,000 ADA and 8,000 smaller,
weighted back to the account table) is followed over the 200 epochs before the data's tip:

- *Choice*: each move to a pool is modelled as a conditional logit among that epoch's pools
  (the chosen pool plus 200 drawn at random, leaving the logit coefficients unbiased) on the
  pool's expected annual yield to delegators (in percentage points) and the log of its stake.
  The yield coefficient is in the model's unit (log-weight per percentage point). Expected yield
  is what pool parameters pay before luck (gross reward per ADA staked, less fixed fee and
  margin, diluted above saturation). Checks also test realised 18-epoch returns and pools
  paying at least 1%.
- *Leaving*: the per-epoch rate at which an account leaves its pool is fitted as
  `h × min(10, 1 + r × gap)`, where `gap` is the percentage points by which the pool pays
  less than the stake-weighted average, matching the model's move rate. Both intervals
  resample whole accounts.

**Limits and high-yield extrapolation.** How far pool behaviour carries over to DReps is
unknown. Pools are chosen mainly for yield while DReps are chosen for representation (which
points to a weaker response), yet pool delegators leave low-paying pools more readily than
their choices alone suggest (which points to a stronger one). Pool yields also cluster within
less than one percentage point of each other, whereas rules that pay delegators of small
DReps can offer far higher yields where nothing has been observed. Above `yield_seen_pp` (3
percentage points, the rough upper range of pool yields), the model does not extrapolate
linearly: a yield `y` above 3 is felt as `3 × (1 + log(y / 3))`, which continues smoothly
without a jump or kink while tapering off (a linear rule would make a 50-point DRep over a
million times more likely to be chosen).

**Setting the scenario strengths.** The scenarios retain the epoch 666 choice estimate as
their anchor: `high` is set to the pool choice estimate, `central` to half of it and `low` to
a quarter (had the estimate been 2 or more, the earlier 0.5, 1 and 2 would have stood). The
model applies one strength to both choosing and leaving. Because pool delegators leave
low-yielding pools faster than their choices alone imply, this strength is likely conservative
for leaving.

Two response caps are also assumptions under `assumptions`: rewards raise an account's
re-delegation rate by at most `hazard_cap` (10×) and DRep registration rates by at most
`entry_cap` (8×). The runs do not vary them. Earlier rounds that did are in `LESSONS-HISTORY.md`.

**Stress tests.** Eight stress tests run for every design outside the default score (the
no-outreach case also gets a separate matched ranking for comparison). Each takes `central`
responses and changes one assumption:

- `central_abstainers_stay` (`more_seeds`, 20 runs): always-abstain accounts re-delegate no
  sooner because DReps pay. Under `central` they do, like any account earning less than it
  could. Because always-abstain holds more ADA than all DReps combined, much of what
  delegator rewards move comes from it. Stake-pool moves suggest always-abstain accounts
  follow pool yields at least as closely as DRep delegators (a one-off check outside the
  pipeline), but someone may still choose to abstain regardless of governance rewards.
- `central_size_pull` (`more_seeds`, 20 runs): movers favour large DReps in proportion to
  their size (`theta` = 1), above every value fitted in the historical checks. Because this
  also alters unpaid governance, unpaid runs are simulated under it for paired comparison.
- `central_no_retention` (10 runs): keeps voting and registration responses on, but removes
  the direct multiplier that reduces DRep stopping.
- `central_no_reach` (10 runs): assumes promotion funded by rewards attracts no extra
  delegators (delegators can still prefer active DReps). For both `central_no_retention` and
  `central_no_reach`, net benefit is compared against `central` on the exact same ten seeds to
  estimate the paired mean change and 95% interval.
- `central_poor` and `central_rich` (10 runs each): change only what DReps can afford to add
  as pledge, down to `low`’s bound (traced holdings only, 2×) or up to `high`’s bound (1% of
  voting power, 7×).
- `central_whale` (10 runs): adds a *wealthy newcomer* with `whale_ada` (100M ADA) of its
  own. Each epoch it evaluates self-delegating 0 or 25 amounts (from 1/4096 to 100%) and picks
  the one earning the most above `whale_min_return` (5%/yr) plus voting costs, reading awards
  off the current epoch's state. It votes on nearly every action with a rationale, holds enough
  accounts for any delegator floor, and counts its self-delegated ADA as pledge (which also
  counts toward skin in the game, so a design can score higher with the newcomer even when it
  captures most of the rewards. Check `whale_take` and `whale_power`).
- `central_whale_split` (10 runs): the same newcomer in a worst-case setting. It requires only
  a 1% hurdle (self-delegating ADA it already holds locks nothing) and may split equally across
  up to `whale_identities` (20) DReps (evaluating 1, 2, 3, 5, 8, 13 or 20 every six epochs,
  with all its identities counted as one in concentration metrics). Where a pledge holding
  wait applies, the newcomer looks ahead over the remaining programme plus a year after it
  (`whale_stays`), and runs all `whale_identities` from the start as an upper bound on capture
  (because splitting later would restart the wait). Without a wait, `whale_stays` has no
  effect.

**If a lock on pay leaks.** A rule can pay large DReps in ADA locked as their pledge
([Locking pay](#every-setting-mechanismspy)). The lock is meant to keep that pay from buying
reach, but nobody has tested whether it would. So a design that locks pay also runs in two more
cases (`ranking.lock_cases`), with the `central` reactions and the same 100 seeds:

- `lock_leaks`: a quarter of the locked pay buys reach all the same (`lock_reach`), as if the DRep
  spent that much other ADA in its place. **Its score is read here** (`ranking.lock_score`);
- `lock_fails`: all of it does. The lock then only adds pledge.

Its `central` runs, where the lock holds in full, and `lock_fails` are shown in the report's
*Designs that lock pay* table and in the design's details on the site. Neither changes its rank.
Its other readings (`low`, `high`, the first six months, each reaction alone and the stress
tests) still take the lock to hold. All cases also assume that a locked ADA is worth less to the
DRep than a spendable one, by `pledge_min_return` (5% at the central strength), when it weighs
voting, registering or adding pledge. For any other design the cases would equal `central`, so
they are not run.

Not modelled: delegators leaving a DRep whose voting power is capped, vote buying,
collusion, changes in vote *direction* or quality, and price effects. Every rule also pays
piecework per vote (weight multiplies by vote rate), and the DRep response rises monotonically
with pay. Intrinsic-motivation crowding-out—where small payments turn a civic duty into a
low-paid chore and reduce genuine effort or substitute blanket Abstain votes for considered
ones—is not modelled; modest budgets (1M–2M ADA a year) are where economic research on weak
incentives and crowding-out disagrees most sharply, so only a real pilot can test which
dominates.

A DRep reacts to the average award per vote at full activity at its current size. It does not campaign
for delegation to reach a threshold. Rules that pay only above a size (`threshold_k`,
top-m) are therefore judged without the climb they are meant to cause, beyond what movers
already give DReps that vote more. For a minimum pledge (`min_pledge_ada`), frozen R23.1
triggers top-ups only when the rule also has a pledge soft cap (`pledge_leverage` > 0) and a
DRep's single-epoch top-up step covers the shortfall and clears the return hurdle within its
wealth limit; smaller DReps whose one-epoch step falls short, and rules with `min_pledge_ada`
but no `pledge_leverage`, do not top up to cross the minimum.

## Comparing designs fairly (`experiment.py`)

1. **Same start.** Every design starts from the same chain snapshot.
2. **Same money.** Every rule runs at every budget or fee over the same programme. Treasury cost is an
   axis and is counted in the score, so a cheap design is not penalised for buying less,
   and a rule is not judged at a budget that happens to suit it.
3. **Same luck.** All designs share seeds, and every random draw about the outside world
   (which actions arrive, who would register, which accounts move) is common across
   designs within a seed. Effects are mean paired differences from unpaid with a 95%
   interval across seeds.
4. **Same runs.** Every design gets `designs.seeds` (100) runs in `central`, 40 each in `low` and `high`, 20 in two of the stress tests (`designs.more_seeds`)
   and `designs.check_seeds` (10) in every other scenario, each reaction alone among them. The
   first six months are read from the same runs. No design gets more runs, other seeds or a
   second look. The score is read from the 100 `central` runs. A design that locks pay is run on
   the same 100 seeds with a lock that leaks, and scored there instead (`ranking.lock_score`).
5. **Same yardstick.** Each axis gets a verdict against unpaid: better, worse, or no
   meaningful difference. Verdicts are computed per scenario, and a verdict counts as
   solid only when it holds in `low`, `central` and `high`.

Designs that need a hard fork are compared the same way and marked. They cannot be tried without a ledger change, so for them tiers A and B are all the
evidence there will be before one.

**Enumerated, not searched.** Designs are listed, not searched for. A search over noisy
simulations always finds something, and what it finds needs fresh seeds to be judged.
Every combination of a few plain blocks, run on the same seeds, needs neither, and every
design it yields reads as one sentence. Earlier rounds searched; `LESSONS-HISTORY.md`
keeps what the search found.

**Stored runs.** A design's runs are kept under a key: a hash of everything they depend on
(the calibration, the scenarios and assumptions, the programme, the scoring scenario
that determines the seed schedule and short horizon, the seeds, and the rule's
settings, but not its name; how a fee puts proposals off counts only for designs with a
fee, and the lock cases only for designs that lock pay). `rss-gov run` simulates only designs that have no runs under
their current key and drops designs no longer listed. A proposal costs only its own runs,
a renamed design keeps its runs, a changed one is run again, and new chain data runs
everything again. The runs are in git (`results/runs.parquet`, `results/summary.parquet`),
so GitHub's runners reuse them.

## Ranking by net benefit (`ranking.py`)

Only one design can be tried at a time, so designs are put in order by one score: their
*net benefit*, in ADA a year.

    net benefit = Σ value of a unit × change, over participation, decentralisation
                  and skin in the game
                  − direct Treasury cost
                  − sybil_loss × split gain × total annual payouts including delivery
                  − forgone_action_ada × actions a proposer fee puts off in a year

- The changes are differences from unpaid, as everywhere else. Each unit of participation,
  decentralisation and skin in the game is worth a stated number of ADA a year, set under
  `ranking` in `config.yaml`.
- *Direct Treasury cost* is `treasury_cost_ada`, read from each run. Each Treasury ADA
  counts once. Proposer fees contribute zero direct Treasury cost.
- *Forgone actions* cost `ranking.forgone_action_ada` each, a stated default. Only designs
  with a proposer fee have any. See *Paying from a proposer fee* for how they are counted and
  for the indirect effects outside the score.
- The largest extra group share found in the tested splits (`split_gain`) applies to
  the **full** `annual_cost_ada`, even when proposers pay everything. Each ADA that
  splitting could redirect carries a penalty of `sybil_loss` ADA. Using the same
  payout on each paired seed preserves its covariance with the gains.
- Paying nothing scores 0, so a design with a negative score is not worth its cost at those
  values.
- Every design is run over the programme, 73 epochs (a year), and read over that
  year. Pledge, delegation and registrations take time to move, so six months shows mostly
  the start of what a design does, and a programme worth trying is one worth keeping.
- The score is the net benefit with the `central` reactions (`ranking.score`). A mean over
  `low`, `central` and `high` would mostly be what `high` gives: the gains grow with the
  reactions, so a design that pays off only with strong reactions would lead.
- *Large loss with a weak response* checks a separate margin on every weak-response seed:
  `net_benefit + 0.5 × treasury_cost >= 0`. The allowed loss is 50% of direct
  Treasury cost (`ranking.floor.cost_share`). A fee-only design has no allowance,
  so its weak net benefit after the full split penalty is compared with zero.
  The mean margin ± 1.96 standard errors accounts for covariance
  between cost and gains: a wholly negative interval triggers a warning, a wholly positive
  interval clears it, and an interval crossing zero is marked uncertain. Moving the ranking
  sliders updates the interval live, and none of the three states changes rank. Forty weak
  runs act as a screen rather than a definitive test.
- *Score rises under capture*: marks a design whose net benefit rises in a medium-response
  wealthy-newcomer stress test while one actor takes 25% or more of payouts (mostly because
  the newcomer's self-delegated ADA adds pledge backing). Like the weak-response check, it is
  shown for context and does not change rank.

- *If the lock leaks*: a design that locks pay is ranked with a lock that leaks a quarter. The
  report's *Designs that lock pay* table and the design's details also give its net benefit with
  a lock that holds and with one that does nothing. If the last is far lower, the design is only
  as good as its lock.
- *Over six months*: the net benefit over the programme's first 36 epochs
  (`ranking.short_epochs`) of the same runs, with the `central` reactions, is reported
  beside the score: what an interim review would see. The two can put designs in
  different orders (`LESSONS.md`).

What a gain is worth is a judgement, not a measurement. The starting values give each
axis's plausible range the same worth as the whole cost range, 25M ADA a year: 1M ADA a
year for one point of participation, 1.25M for one more DRep among those holding over 67% of the power, 4.5M for one point of delegated ADA backed by pledge. That makes no
axis count for more than another to begin with. It is not a claim about what Cardano
should pay, and the results page lets anyone set their own values and see the order change.

Values are stated in each axis's own units against ADA, rather than as abstract importance
weights, for three reasons. Cost is already in ADA, so the score reads as "worth its cost
or not". Paying nothing is exactly zero. And weights given on importance scales are
known to be applied without enough regard to the range of each measure
([Fischer 1995](https://doi.org/10.1006/obhd.1995.1048)); a price per unit has no range to
forget. The same form, *net monetary benefit*, is used in health economics to choose one
treatment among several ([Stinnett and Mullahy 1998](https://doi.org/10.1177/0272989X98018002S09)).

A design that is worse than paying nothing on participation, decentralisation or skin in
the game under some reaction is ranked like any other, and the site shows it. No other
penalty is added.

Every design is scored on the same runs, so differences are paired and the 95% interval
comes from the spread across seeds. Small gaps between designs are not differences: new seeds
can reorder the leaders. Three checks show how firm the order is:

- *Behind the best* (regret): in each of `low`, `central` and `high`, how far a design
  falls short of the best design for that scenario; the largest of those. A design with little regret is a safe
  choice whichever reaction turns out to be right
  ([Savage's minimax regret](https://doi.org/10.1080/01621459.1951.10500768)). Ranking by
  the worst scenario alone is not used: it favours paying nothing whenever the weakest
  reaction makes every paid design a net cost.
- *Shaken values*: every value, `sybil_loss` and `forgone_action_ada` is moved at random by up
  to 50% either way, 2,000 times, and the share of draws in which each design ranks first is
  reported. When the site's filters hide designs, it is counted among those left. This is in the spirit of stochastic multicriteria acceptability analysis
  ([Lahdelma and Salminen 2001](https://doi.org/10.1287/opre.49.3.444.11220)).
- *Scaled values*: every gain's value is multiplied by the same factor. A design's net
  benefit is then a straight line in that factor; where it crosses zero is the share of the
  stated values at which the design *pays off*. With positive gains and no costs to pay for,
  that share is zero. The results page draws the lines of the
  leading designs so that one can see where the leader changes.

Each design also shows its net benefit with each reaction alone (`voting_only` and the
others), on its `check_seeds` runs: which reactions its gains rest on, and so which a real
programme would have to measure to confirm them.

## Proposing a rule, or a new block

Anyone can propose a rule on the **Contribute** page (manually or with an AI agent brief) or
as a YAML file. The manual builder starts from the core building blocks and folds advanced
settings underneath. As you adjust settings, it writes the rule out as a plain sentence and
runs exact snapshot checks in the browser (using the same formulas as `static.py`, verified by
tests). A proposal sets no budget: like every rule, it runs at every budget, or at every fee if
funded by proposer fees. It can set its own pledge leverage `L`, so any pledge-based idea can
be tried at another `L`. Duplicate rules are rejected with the name they are already listed under.

A proposal submitted as a GitHub issue is simulated and published as soon as it arrives,
with no human step, up to 20 a day per person (maintainers are unlimited). `rss-gov run` simulates only the new
rule, on the same runs every other design has, so it is ranked with them on equal footing
and nothing about it is judged differently. Every proposal is kept in `results/proposals/`
and listed on the results page. The site calls it by its issue's number, says its rule in
words and links to the issue for the idea behind it rather than repeating the issue's text.

An idea the settings cannot express needs a new one: a change to `mechanisms.py`, and to
`web/checks.js`, which mirrors it, proposed as a pull request by a person or an AI agent.
`program.md` says what such a change needs. Once it is merged, the setting is on the form
and one rule that uses it is listed among the ideas.

Every design is ranked on the same seeds. The top of a long list ranked on the same luck
is flattered by that luck (the winner's curse), and more so the longer the list. The
interval beside each score and the checks under *Ranking by net benefit* show how firm the
order is; before any design is acted on, it should be run again on seeds no ranking has
used.

## Tier C: measuring real reactions

A possible pilot would need a separate treasury withdrawal vote. If approved, a
multisig could distribute rewards for a limited period. The simulations assume
direct deposits, so a pilot would need to check its own delivery costs and which
payments are practical before choosing a rule.

Only a real programme can measure the responses the model has to assume. Each
measure requires different evidence.

| Axis | In a real programme |
|---|---|
| Participation | Directly observable: votes and delegation each epoch. Measures `drep_response` and `delegator_response`. |
| Decentralisation | Observable, but slow: delegation moves by under 1% an epoch. Expect a direction, not a settled level. Measures `reinvest_response`. |
| Skin in the game | Only if the programme collects signed account declarations. A pledge soft cap can be tried; that also measures `pledge_response`. |
| Treasury cost | Measured from Treasury-funded payouts and delivery charges. |
| Sybil resistance | Not directly. Watch for new DReps near the minimum voting power with identical votes, and for large DReps' delegation splitting across new DReps. |

- **Pre-register** the eligible population, primary effect of being offered eligibility,
  time window, safety outcomes and stopping rules. The three bundled scenarios cannot
  separately identify each response.
- **Randomise** a staggered offer within strata of baseline activity, power and pledge.
  Give each cohort a fixed pot. Mobile delegators and displaced ranks can affect both
  cohorts, so simulate spillovers, nonreceipt, attrition and common action shocks before
  sizing the study. Eligibility alone does not guarantee payment.
- **Measure** who receives rewards, repeated voting, stopping and returns, changes in
  delegation, prior and newly acquired pledge, concentration by credible ownership
  groups, administrative costs and a sample of rationale quality. Participation includes
  explicit abstentions. It cannot establish better decisions. To watch for box-ticking or
  crowding-out, compare offered and unoffered cohorts on explicit Abstain share, votes
  bunched near action close, vote rates clustering just above the activity gate, repeated
  or boilerplate rationale text, and vote uniformity.

Rules that need a hard fork cannot be tried this way. A soft version of the same rule
(a pledge soft cap instead of a hard one) can, and it measures the response a
hard cap would rely on.
