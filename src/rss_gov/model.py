"""A small stochastic model of DRep voting and delegation, vectorised over DReps and accounts.

One run is one possible future of `epochs` epochs under one reward scheme. Everything about
the unpaid world is fitted to chain history (`calibrate.py`). How strongly people react to
money is not knowable from history, so it enters as an explicit `Scenario`.

Runs with the same seed share their random draws across schemes (common random numbers),
so the difference between two schemes is much less noisy than either run alone.
"""

from collections import deque
from dataclasses import asdict, dataclass, replace

import numpy as np

from rss_gov import mechanisms
from rss_gov.metrics import effective_number, tau

NONE, ABSTAIN, NO_CONFIDENCE = -1, -2, -3  # account targets that are not a DRep slot
OTHERS = -4  # the owner of an account that is not a DRep's own
EPOCHS_PER_YEAR = mechanisms.ROUNDS_PER_YEAR
MOVE_BATCH = 100  # accounts that re-delegate before pass-through yields are recomputed
# Shares of its wealth a wealthy newcomer weighs self-delegating each epoch (0: stay out).
WHALE_GRID = np.concatenate([[0.0], np.geomspace(1 / 4096, 1.0, 25)])
WHALE_VOTE = 0.99  # it votes, with a rationale, on nearly every action: that is what pays
WHALE_SPLITS = (1, 2, 3, 5, 8, 13, 20)  # how many DReps it weighs running, up to its limit
WHALE_RETHINK = 6  # epochs between reconsidering how many DReps to run (about a month)


@dataclass
class Params:
    # Fitted to history by calibrate.py
    hazard_large: float  # per-epoch probability that a large account re-delegates
    hazard_small: float  # the same for accounts below `large_ada`
    theta: float  # a mover picks a DRep with weight (voting power + floor) ** theta ...
    beta_activity: float  # ... times exp(beta * the DRep's recent vote rate)
    abstain_large: float  # share of large-account moves that go to always-abstain
    abstain_small: float
    no_confidence_share: float
    sigma_balance: float  # per-epoch log-sd of an account balance
    drift_drep: float  # per-epoch log growth of balances delegated to DReps
    drift_abstain: float  # the same for always-abstain balances, ...
    entry_rate: float  # DRep registrations per epoch
    exit_rate: float  # DRep retirements per epoch
    half_life: float  # epochs; recency weighting of a DRep's vote history
    trend_abstain: float = 0.0  # ... plus this, the growth it starts with, which fades
    lapse_rate: float = 0.0  # per-epoch chance that a DRep with 1M ADA stops voting for good ...
    lapse_size: float = 0.0  # ... times (ADA in millions) ** -this: small DReps stop sooner ...
    lapse_top: float = np.inf  # ... times exp(-ADA / this): the very largest hardly ever do
    shock_drep: float = 0.0  # per-epoch log-sd of what moves all ADA delegated to DReps at once
    shock_abstain: float = 0.0  # the same for always-abstain
    # Conventions and assumptions (config.yaml)
    prior_strength: float = 2.0
    forecast_lag: int = 18  # epochs ahead that fitted vote rates must hold for
    large_ada: float = 100_000.0
    power_floor_ada: float = 1000.0
    activity_window: int = 12
    drep_activity: int = 20
    trend_half_life: float = 30.0  # epochs after which the growth of always-abstain has halved
    block_epochs: int = 10  # history's actions are replayed in stretches of this many epochs
    delegator_min_ada: float = 100.0
    vote_cost_ada: float = 50.0
    rationale_cost_ada: float = 100.0
    yield_seen_pp: float = 3.0  # yields up to this were measured; beyond, each point pulls less
    entry_cap: float = 8.0  # registrations rise to at most this multiple of the fitted rate
    hazard_cap: float = 10.0  # an account's re-delegation rate, likewise
    payout_fee_ada: float = 0.002  # cost of one payment: a CIP-159 direct deposit
    fee_halving_ada: float = 10_000.0  # each this much proposer fee halves the actions made

    @property
    def lapse(self):
        return self.lapse_rate, self.lapse_size, self.lapse_top

    def to_dict(self):
        return asdict(self)


@dataclass(frozen=True)
class Scenario:
    """How strongly behaviour reacts to rewards. All zero means rewards change nothing.

    Each field is a separate channel, so that a scheme's results can be traced to the
    assumption they depend on.
    """

    name: str = "no_response"
    # DReps vote more: logit shift in vote probability per log(1 + reward per vote / cost).
    drep_response: float = 0.0
    # Delegators chase yield: mover log-weight per percentage point of annual yield.
    delegator_response: float = 0.0
    # DReps turn awards into reach (staff, tooling, promotion): a DRep's weight among
    # movers is multiplied by (1 + award / upkeep) ** reinvest_response.
    reinvest_response: float = 0.0
    # DReps add pledge when a rule rewards it: the share of the missing pledge
    # that a DRep closes over the programme.
    pledge_response: float = 0.0
    # ...but under a pledge soft cap only while the extra award it brings is at least this
    # yearly return on the ADA added,
    pledge_min_return: float = 0.0
    # ...and only until its pledge is this multiple of the ADA in its linked accounts:
    # how much more it could buy (0: no limit).
    pledge_wealth_multiple: float = 0.0
    # Own ADA that cannot be traced on chain: a DRep's holdings are taken to be at least
    # this share of its voting power at the start.
    untraced_wealth_share: float = 0.0
    # A wealthy newcomer with this much ADA (0: none). Each epoch it self-delegates the part
    # of it that earns the most over its hurdle on that ADA and the cost of voting, and
    # votes on everything; while nothing pays, it stays out.
    whale_ada: float = 0.0
    # Its hurdle: the yearly return it wants on ADA it self-delegates (None: the same
    # pledge_min_return as DReps). ADA it already holds may cost it far less.
    whale_min_return: float | None = None
    # The most DReps it may run, splitting its ADA equally among those it uses.
    whale_identities: int = 1
    # Epochs after the programme that it expects to go on being paid for (0: it comes for the
    # programme only). Matters only where pledge must be held a while before it counts.
    whale_stays: int = 0
    # What-ifs about the delegators. Always-abstain accounts re-delegate no sooner because
    # DReps pay (when one does move, it still weighs the yields on offer).
    abstainers_indifferent: bool = False
    # Movers favour large DReps with this exponent instead of the fitted `theta` (None: the
    # fit). It changes governance without rewards too, so unpaid is simulated under it as well.
    size_pull: float | None = None
    # Disable only the direct reduction in stopping for paid DReps.
    direct_retention: bool = True
    # Pay that a rule locks as pledge (lock_above_ada) cannot be spent on reach, unless the DRep
    # spends other ADA in its place: the share of locked pay that buys reach all the same.
    lock_reach: float = 0.0


@dataclass
class World:
    """The starting state and the empirical pools a run resamples from."""

    epoch: int
    ids: list
    p: np.ndarray  # base probability of voting on an action
    q: np.ndarray  # probability that a vote carries a rationale
    last_active: np.ndarray  # epoch of the last vote or certificate
    pledge: np.ndarray  # the DRep's own ADA behind its votes: linked ADA delegated to itself
    holdings: np.ndarray  # ADA in the DRep's linked accounts, wherever delegated
    acct_ada: np.ndarray  # ADA represented by each account row (balance x weight)
    acct_count: np.ndarray  # accounts represented by each row
    acct_target: np.ndarray  # DRep slot, or NONE / ABSTAIN / NO_CONFIDENCE
    acct_owner: np.ndarray  # slot of the DRep whose own account it is, or OTHERS
    window: list  # recent epochs as (eligible, voted, rationale) count vectors
    closes: np.ndarray  # pool: actions closing in each past epoch, in order
    # pool rows, in that order: threshold (nan = info action), support, abstain share, salience, and whether
    # it is a motion of no confidence (1 or 0)
    actions: np.ndarray
    entrant_power: np.ndarray  # pool: first-epoch power of new DReps
    entrant_p: np.ndarray  # pool: vote propensity of recently registered DReps
    entrant_q: np.ndarray
    entrant_own: np.ndarray  # pool: pledge of new DReps, ADA
    exit_power: np.ndarray  # pool: power of DReps in their last epoch

    @property
    def action_rate(self):
        return float(max(self.closes.mean(), 0.05))


def yield_pull(yield_pp, params):
    """Points of yield as delegators feel them: every point in full up to `yield_seen_pp`, the
    most that stake pools offered; beyond it more yield always pulls more, but each point by
    less than the last (a logarithm that leaves at the same slope)."""
    seen = params.yield_seen_pp
    y = np.maximum(yield_pp, 0)
    return np.where(y <= seen, y, seen * (1 + np.log(np.maximum(y, seen) / seen)))


def proposals_made(scheme, params):
    """Share of governance actions still made under a proposer fee: it halves with every
    `fee_halving_ada` of fee. No proposer has faced a fee, so this is an assumption."""
    return 0.5 ** (scheme.fee_ada / params.fee_halving_ada)


def lapse_rates(power, rate, size, top):
    """Chance per epoch that a DRep with this much voting power stops voting for good."""
    small = (np.maximum(power, 1000.0) / 1e6) ** -size
    return np.minimum(rate * small * np.exp(-power / top), 1.0)


def logit(x):
    return np.log(x / (1 - x))


def expit(x):
    return 1 / (1 + np.exp(-x))


def replay(world, params, rng, epochs):
    """The actions to vote on: past ones, in stretches of `block_epochs` starting anywhere, so
    that busy times and contested times stay together. Returns (closings per epoch, rows)."""
    size = len(world.closes)
    starts = rng.integers(0, size, -(-epochs // params.block_epochs))
    past = (starts[:, None] + np.arange(params.block_epochs)).ravel()[:epochs] % size
    closing = world.closes[past].astype(int)
    first = (np.cumsum(world.closes) - world.closes).astype(int)[past]
    rows = [np.arange(at, at + n) for at, n in zip(first, closing)]
    return closing, world.actions[np.concatenate(rows).astype(int)]


def run(world, params, scheme, scenario=Scenario(), epochs=36, seed=0, trace=False, interim=0):
    """Simulate one future. Returns summary metrics, or the per-epoch trace on request.

    With `interim`, also the ranked measures over the first `interim` epochs of the same
    run, prefixed `short_`: what a review part-way through the programme would see.
    """
    if scenario.size_pull is not None:
        params = replace(params, theta=scenario.size_pull)
    streams = np.random.SeedSequence(seed).spawn(9)
    r_action, r_vote, r_move, r_balance, r_entry, r_fee, r_whale, r_lapse, r_shock = map(
        np.random.default_rng, streams
    )

    # Everything random about the outside world is drawn up front, identically per seed.
    n_closing, drawn = replay(world, params, r_action, epochs)
    # A proposer fee puts some proposals off: each action history would bring is made or not.
    made = proposals_made(scheme, params)
    if made < 1:
        kept = r_fee.random(len(drawn)) < made
        n_closing = np.bincount(np.repeat(np.arange(epochs), n_closing)[kept], minlength=epochs)
        drawn = drawn[kept]
    action_rate = world.action_rate * made  # actions closing per epoch on average
    n_candidates = r_entry.poisson(params.entry_rate * params.entry_cap, epochs)
    n_new = int(n_candidates.sum())
    marks = r_entry.random(n_new)
    new_power = r_entry.choice(world.entrant_power, n_new)
    pick = r_entry.integers(0, len(world.entrant_p), n_new)
    n_exits = r_entry.poisson(params.exit_rate, epochs)
    exit_power = r_entry.choice(world.exit_power, max(1, int(n_exits.sum())))
    new_own = np.minimum(new_power, r_entry.choice(world.entrant_own, n_new))

    n0, a0 = len(world.p), len(world.acct_ada)
    # The wealthy newcomer's slots are the last ones; it has no account rows.
    whale = scenario.whale_identities if scenario.whale_ada > 0 else 0
    if scenario.whale_ada > 0 and not 1 <= whale <= max(WHALE_SPLITS):
        raise ValueError(f"whale_identities must be 1 to {max(WHALE_SPLITS)}")
    hurdle = (
        scenario.pledge_min_return
        if scenario.whale_min_return is None
        else scenario.whale_min_return
    )
    # A new DRep brings two accounts: its own, then the rest of what it starts with.
    D, A = n0 + n_new + whale, a0 + 2 * n_new
    ws = np.arange(D - whale, D)
    registered = np.zeros(D, bool)
    registered[:n0] = True
    sure = np.full(whale, WHALE_VOTE)
    base_p = logit(np.concatenate([world.p, world.entrant_p[pick], sure]))
    base_q = logit(np.concatenate([world.q, world.entrant_q[pick], sure]))
    last_active = np.concatenate([world.last_active, np.zeros(n_new + whale)])
    pledge = np.concatenate([world.pledge, new_own, np.zeros(whale)])
    holdings = np.concatenate([world.holdings, new_own, np.zeros(whale)])
    if scenario.untraced_wealth_share > 0:
        start = np.concatenate(
            [_by_drep(world.acct_target, world.acct_ada, n0), new_power, np.zeros(whale)]
        )
        holdings = np.maximum(holdings, scenario.untraced_wealth_share * start)
    added = np.zeros(D)  # pledge added during the programme; it votes with the DRep
    locked = np.zeros(D)  # the part of it that is locked pay, which cannot be taken back
    lapsed = np.zeros(D, bool)  # stopped voting for good
    # With a holding period, the pledge of each slot at the last `hold` rounds: pledge in
    # place at the start counts as held (the chain shows how long it was there); a DRep
    # that registers later starts from nothing.
    hold = scheme.pledge_wait
    held_before = deque([np.where(registered, pledge, 0.0)] * hold, maxlen=hold or 1)
    acct_ada = np.concatenate([world.acct_ada, np.zeros(2 * n_new)])
    acct_count = np.concatenate([world.acct_count, np.zeros(2 * n_new)])
    target = np.concatenate([world.acct_target, np.full(2 * n_new, NONE)])
    new_owner = np.column_stack([n0 + np.arange(n_new), np.full(n_new, OTHERS)]).ravel()
    owner = np.concatenate([world.acct_owner, new_owner])
    window = deque(
        (tuple(np.pad(x, (0, n_new + whale)) for x in row) for row in world.window),
        maxlen=params.activity_window,
    )
    activity, rationale_share = _activity(window, np.zeros(D), np.zeros(D))

    fee_only = scheme.fee_ada > 0 and scheme.budget_ada == 0
    carry = share = 0.0  # unpaid money of earlier rounds; the Treasury's share of the pot
    entry_multiplier = np.ones(n_new)  # how much more likely each candidate is to register
    series, actions = [], []
    spent = from_treasury = paid = top10 = rounds = entrants = whale_paid = 0.0
    whale_k = 1  # how many DReps the newcomer runs with its ADA
    drep_total, acct_total = np.zeros(D), np.zeros(A)  # ADA earned over the programme
    so_far = None  # (spent, from_treasury, payments) at the interim
    top_up = 1 - (1 - scenario.pledge_response) ** (1 / epochs)
    action_i = candidate_i = exit_i = 0

    for t in range(epochs):
        epoch = world.epoch + 1 + t

        # 1. Balances drift and wobble.
        sd = np.array([params.shock_drep, params.shock_abstain])
        both = (
            [params.drift_drep, params.drift_abstain] + sd * r_shock.standard_normal(2) - sd**2 / 2
        )
        both[1] += params.trend_abstain * 0.5 ** (t / params.trend_half_life)
        drift = np.where(target == ABSTAIN, both[1], both[0])
        acct_ada = acct_ada * np.exp(
            drift
            + params.sigma_balance * r_balance.standard_normal(A)
            - 0.5 * params.sigma_balance**2
        )

        # 2. Registrations (thinned from a fixed candidate list) and retirements.
        for _ in range(n_candidates[t]):
            if marks[candidate_i] < entry_multiplier[candidate_i] / params.entry_cap:
                slot, account = n0 + candidate_i, a0 + 2 * candidate_i
                registered[slot] = True
                last_active[slot] = epoch
                own = new_own[candidate_i]
                brought = np.array([own, new_power[candidate_i] - own])
                acct_ada[account : account + 2] = brought
                acct_count[account : account + 2] = brought > 0
                target[account : account + 2] = slot
                entrants += 1
            candidate_i += 1
        delegated = _by_drep(target, acct_ada, D) + added
        for _ in range(n_exits[t]):
            live = np.flatnonzero(registered)
            gap = np.abs(np.log1p(delegated[live]) - np.log1p(exit_power[exit_i]))
            gone = live[np.argmin(gap)]
            registered[gone] = False
            target[target == gone] = NONE
            delegated[gone] = added[gone] = locked[gone] = 0.0
            exit_i += 1
        live = np.flatnonzero(registered)

        # 3. The reward round, computed from what the chain shows at the start of the epoch.
        # A fee per action arrives with the actions that close, in lumps; behaviour (step 4)
        # follows the steady flow a DRep can count on: the fee times the average closings.
        pot = scheme.income(epochs, n_closing[t]) + carry
        seen = scheme.income(epochs, action_rate) + carry if scheme.fee_ada else pot
        # Budget and fees mix in the pot: whatever leaves it, now or after being carried over, is
        # the Treasury's in proportion to the budget money in it.
        share = (scheme.budget_ada / epochs + share * carry) / pot if pot > 0 else 0.0
        delegators = np.zeros(len(live))  # read only through min_delegators or basis
        held_pledge = pledge  # the pledge the rules may count
        if hold:
            now = np.where(registered, pledge, 0.0)
            held_pledge = np.minimum(now, np.min(held_before, axis=0))
            held_before.append(now)
        if scheme.min_delegators > 0 or scheme.basis == "delegators":
            counted = acct_count * (acct_ada >= params.delegator_min_ada * acct_count)
            delegators = _by_drep(target, counted, D)[live]
            mine = ws[registered[ws]]  # the last live slots
            if len(mine):  # its own ADA, in as many accounts as it likes
                delegators[-len(mine) :] += np.maximum(added[mine] / params.delegator_min_ada, 1)
        rnd = mechanisms.Round(
            power=delegated[live],
            activity=activity[live],
            rationale=rationale_share[live],
            delegators=delegators,
            pledge=held_pledge[live],
            actions=action_rate,
        )
        # A fee alone pays a lump for the actions that brought it: pay per vote counts those.
        # While no action closed in the whole window there is no recent vote to pay for: the pot
        # waits.
        due = replace(rnd, actions=float(n_closing[t] or action_rate)) if fee_only else rnd
        recent = any(row[0].any() for row in window)
        award, yields = mechanisms.allocate(scheme, due, pot if recent else 0.0)
        received = award + yields * rnd.power
        # What a limit per DRep or on the pledge pot holds back stays unspent: carried over, it
        # would raise the limit, a share of the pot, or the other pots, until all was paid. But
        # a yearly rate on pledge cannot be held against one lump of fees: what is over waits.
        limit = scheme.max_award_share > 0 or (scheme.pledge_pot_rate > 0 and not fee_only)
        held_back = limit and received.sum() > 0
        carry = 0.0 if held_back else pot - received.sum()
        mine = ws[registered[ws]]  # the last live slots: awards, and yield on its own ADA
        if len(mine):
            whale_paid += (award[-len(mine) :] + yields[-len(mine) :] * added[mine]).sum()
        drep_total[live] += award
        # Pay above the lock line joins the DRep's pledge once this round is over. A locked ADA is
        # worth less to it by the yearly return it wants on ADA it cannot use. (The wealthy
        # newcomer sets its pledge anew each epoch, so its locked pay is not added to it.)
        in_lock = mechanisms.locked(scheme, rnd.power)
        lock = award * (in_lock & (live < D - whale))
        worth = 1 - scenario.pledge_min_return * in_lock
        if scheme.delegator_share > 0:  # otherwise every yield is zero
            held = target >= 0
            yield_by_slot = np.zeros(D)
            yield_by_slot[live] = yields
            acct_total[held] += yield_by_slot[target[held]] * acct_ada[held]
        if received.sum() > 0:
            spent += received.sum()
            from_treasury += share * received.sum()
            paid += (received > 0).sum()
            top10 += np.sort(received)[-10:].sum() / received.sum()
            rounds += 1
        if scheme.fee_ada or not recent:
            award, yields = mechanisms.allocate(scheme, rnd, seen)

        # 4. DReps respond to what one more vote is worth to them.
        shift, shift_rationale = np.zeros(D), np.zeros(D)
        reach = np.ones(D)
        upkeep = params.vote_cost_ada * action_rate  # voting on everything, per epoch
        # Pay buys reach, and draws newcomers, against the upkeep at history's pace: proposals a
        # fee puts off do not make an ADA go further.
        usual_upkeep = params.vote_cost_ada * world.action_rate
        left = epochs - 1 - t  # rounds still to come
        # Pledge added now first counts `hold` rounds after the next: a DRep looks at what it
        # earns once all its pledge counts, in the share of the rounds left after the wait.
        ahead = replace(rnd, pledge=pledge[live]) if hold else rnd
        after_wait = max(left - hold, 0) / left if left > 0 else 0.0
        if seen > 0 and scenario.reinvest_response > 0:
            spent_on_reach = award * np.where(in_lock, scenario.lock_reach, 1.0)
            reach[live] = np.power(1 + spent_on_reach / usual_upkeep, scenario.reinvest_response)
        if seen > 0 and scheme.pledge_leverage > 0 and top_up > 0:
            # DReps whose voting power is capped by their pledge add some of what is
            # missing. Under a pledge soft cap, only what counts for rewards is missing, and a
            # DRep adds it only while the extra award pays the minimum return on it. Either
            # way it adds no more than it could buy, and the ADA added votes with it.
            wanted = (
                delegated[live] if scheme.hard_cap else np.minimum(delegated[live], scheme.cap_ada)
            )
            step = top_up * np.maximum(wanted / scheme.pledge_leverage - pledge[live], 0)
            if scenario.pledge_wealth_multiple > 0:
                room = scenario.pledge_wealth_multiple * holdings[live] - pledge[live]
                step = np.minimum(step, np.maximum(room, 0))
            gain = mechanisms.pledge_gain(scheme, ahead, seen, step) * worth * EPOCHS_PER_YEAR
            if hold:
                gain = gain * after_wait
            pays = (gain > 0) & (gain >= scenario.pledge_min_return * step)
            step = step * (pays | scheme.hard_cap)
            if not scheme.hard_cap:
                # A DRep that adds nothing takes back some of what it added, at the same
                # pace, while that part earns less than the minimum return on it.
                free = added[live] - locked[live]
                out = top_up * free * (step == 0) * (live < D - whale)
                if out.any():
                    loss = -mechanisms.pledge_gain(scheme, ahead, seen, -out) * EPOCHS_PER_YEAR
                    loss = loss * worth
                    step = step - out * (loss < scenario.pledge_min_return * out)
            pledge[live] += step
            added[live] += step
            delegated[live] += step
        for ada in (pledge, added, locked, delegated):
            ada[live] += lock
        if whale and seen > 0:
            # The wealthy newcomer re-weighs how much of its ADA to self-delegate, and now
            # and then over how many DReps to split it. Its DReps keep their delegators.
            # With a holding period it looks ahead over the rounds it expects to be paid for:
            # ADA a DRep of its own did not hold through the wait counts only after it.
            others = _without_last(rnd, int(registered[ws].sum()))
            from_others = delegated[ws] - added[ws]
            horizon = left + scenario.whale_stays
            past = np.array(held_before)[:, ws] if hold else None  # oldest round first
            counts = (
                [k for k in WHALE_SPLITS if k <= whale] if t % WHALE_RETHINK == 0 else [whale_k]
            )
            if hold:  # splitting later would start the wait again: it splits at once, fully
                counts = [whale]
            best, best_k, best_net = 0.0, whale_k, 0.0
            for k in counts:
                used = registered[ws] | (np.arange(whale) < k)
                for own in scenario.whale_ada * WHALE_GRID[1:]:
                    each = np.where(np.arange(whale) < k, own / k, 0.0)[used]
                    earned = _entrant_take(
                        scheme,
                        others,
                        seen,
                        from_others[used] + each,
                        each,
                        params.delegator_min_ada,
                    )
                    below = past[:, used] < each if hold else None
                    if hold and below.any():
                        # Each DRep waits until the last round in which it held less has left
                        # the window; meanwhile it counts at most the least it held.
                        last = hold - below[::-1].argmax(axis=0)
                        wait = min(int(last[below.any(axis=0)].max()), horizon)
                        waiting = _entrant_take(
                            scheme,
                            others,
                            seen,
                            from_others[used] + each,
                            each,
                            params.delegator_min_ada,
                            pledge=np.minimum(each, past[:, used].min(axis=0)),
                        )
                        earned = (
                            (wait * waiting + (horizon - wait) * earned) / horizon
                            if horizon > 0
                            else waiting
                        )
                    net = (earned - upkeep * used.sum()) * EPOCHS_PER_YEAR - hurdle * own
                    if net > best_net:
                        best, best_k, best_net = own, k, net
            whale_k = best_k
            each = np.where(np.arange(whale) < whale_k, best / whale_k, 0.0) * (best > 0)
            new = ws[(each > 0) & ~registered[ws]]
            registered[new] = True
            last_active[new] = epoch
            entrants += len(new)
            delegated[ws] += each - added[ws]
            pledge[ws] = added[ws] = each  # they take part in the round from the next epoch
        if seen > 0 and scenario.drep_response > 0:
            value = mechanisms.vote_value(scheme, rnd, seen) * worth
            shift[live] = scenario.drep_response * np.log1p(value / params.vote_cost_ada)
            if scheme.rationale_bonus > 0:
                extra = value * scheme.rationale_bonus / (1 + scheme.rationale_bonus)
                shift_rationale[live] = scenario.drep_response * np.log1p(
                    extra / params.rationale_cost_ada
                )
            # Next epoch's candidates weigh registering by what each would earn, voting on
            # everything with its own ADA as pledge.
            soon = slice(candidate_i, candidate_i + (n_candidates[t + 1] if left > 0 else 0))
            power, own = new_power[soon], new_own[soon]
            newcomer = _candidate_awards(scheme, rnd, seen, power, own)
            if hold:  # its own ADA counts only after the wait
                waiting = _candidate_awards(scheme, rnd, seen, power, np.zeros(len(own)))
                newcomer = after_wait * newcomer + (1 - after_wait) * waiting
            newcomer = newcomer * (
                1 - scenario.pledge_min_return * mechanisms.locked(scheme, power)
            )
            entry_multiplier[soon] = np.minimum(
                params.entry_cap, 1 + scenario.drep_response * np.log1p(newcomer / usual_upkeep)
            )

        # Some DReps stop voting for good. What raises the log-odds that a DRep votes lowers
        # the odds that it stops by as much. The newcomer is there for the pay.
        lapses = lapse_rates(delegated[: D - whale], *params.lapse)
        if scenario.direct_retention:
            lapses *= np.exp(-shift[: D - whale])
        lapsed[: D - whale] |= registered[: D - whale] & (r_lapse.random(D - whale) < lapses)

        # 5. Accounts re-delegate.
        yield_pp = np.zeros(D)
        yield_pp[live] = yields * EPOCHS_PER_YEAR * 100
        target = _move(
            params,
            scheme,
            scenario,
            r_move,
            target,
            owner,
            acct_ada,
            acct_count,
            delegated,
            registered,
            activity,
            yield_pp,
            reach,
        )
        delegated = _by_drep(target, acct_ada, D) + added
        power = np.where(registered, mechanisms.voting_power(scheme, delegated, pledge), 0.0)
        everything = acct_ada.sum() + added.sum()  # all delegated ADA, pledge top-ups included

        # 6. Actions closing this epoch are voted on.
        eligible = registered.astype(float)
        voted_n, rationale_n = np.zeros(D), np.zeros(D)
        no_confidence = acct_ada[target == NO_CONFIDENCE].sum()
        for _ in range(n_closing[t]):
            threshold, support, abstain, salience, motion = drawn[action_i]
            # the newcomer's draws are its own, so that everyone else's luck is as without it
            draws = [r_vote.random((3, D - whale)), r_whale.random((3, whale))]
            u_vote, u_rationale, u_choice = np.hstack(draws)
            votes = registered & ~lapsed & (u_vote < expit(base_p + shift + salience))
            with_rationale = votes & (u_rationale < expit(base_q + shift_rationale))
            abstains = votes & (u_choice < abstain)
            yes = votes & ~abstains & (u_choice < abstain + (1 - abstain) * support)
            active = registered & ((epoch - last_active <= params.drep_activity) | votes)
            denominator = power[active & ~abstains].sum() + no_confidence
            ratified = bool(
                not np.isnan(threshold)
                and denominator > 0
                and (power[yes].sum() + motion * no_confidence) / denominator >= threshold
            )
            actions.append(
                dict(
                    epoch=epoch,
                    turnout=power[votes].sum() / max(power.sum(), 1e-9),
                    participation=power[votes].sum() / everything,
                    turnout_active=power[votes].sum() / max(power[active].sum(), 1e-9),
                    ballots=int(votes.sum()),
                    rationales=int(with_rationale.sum()),
                    binding=not np.isnan(threshold),
                    supported=bool(support >= threshold),
                    ratified=ratified,
                )
            )
            if trace:
                actions[-1]["zero_power_ballots"] = int((votes & (power <= 0)).sum())
            last_active[votes] = epoch
            voted_n += votes
            rationale_n += with_rationale
            action_i += 1
        window.append((eligible * n_closing[t], voted_n, rationale_n))
        activity, rationale_share = _activity(window, activity, rationale_share)

        # 7. Where things stand at the end of the epoch.
        live_power = power[registered]
        actors = live_power  # concentration counts the newcomer's DReps as one
        if whale and registered[ws].any():
            own_slots = registered.copy()
            own_slots[ws] = False
            actors = np.append(power[own_slots], power[ws[registered[ws]]].sum())
        series.append(
            dict(
                epoch=epoch,
                dreps=int((live_power > 0).sum()),
                drep_power=live_power.sum(),
                tau50=tau(actors, 0.5),
                tau67=tau(actors, 0.67),
                effective_n=effective_number(actors),
                abstain=acct_ada[target == ABSTAIN].sum(),
                no_confidence=no_confidence,
                represented_share=power[registered & (activity >= 0.5)].sum() / everything,
                # of the ADA delegated, so a hard cap taking voting power away adds no backing
                backing=np.minimum(delegated, pledge)[registered].sum()
                / delegated[registered].sum(),
                voting_dreps=int((registered & (activity >= 0.5)).sum()),
                whale_pledge=float(added[ws].sum()),
                whale_dreps=int((added[ws] > 0).sum()),
                whale_power=float(power[ws[registered[ws]]].sum() / max(live_power.sum(), 1e-9)),
                shares=None,
            )
        )
        if trace:
            series[-1]["shares"] = dict(
                zip(np.flatnonzero(registered), live_power / live_power.sum())
            )
        if t + 1 == interim:
            so_far = (spent, from_treasury, _payments(drep_total, acct_total, acct_count))

    if trace:
        return series, actions
    for row in series:
        row.pop("shares")
    late = series[epochs // 2 :]

    def late_mean(key, rows=late):
        return float(np.mean([row[key] for row in rows]))

    def action_mean(key, where=lambda a: True):
        values = [a[key] for a in actions if where(a)]
        return float(np.mean(values)) if values else np.nan

    def costs(spent, from_treasury, payments, epochs):
        """A year's payouts with delivery, and the Treasury's part: delivery splits as the pay."""
        total = float((spent + payments * params.payout_fee_ada) * EPOCHS_PER_YEAR / epochs)
        return total, total * float(from_treasury / spent) if spent > 0 else 0.0

    ballots = sum(a["ballots"] for a in actions)
    payments = _payments(drep_total, acct_total, acct_count)
    annual_cost, treasury_cost = costs(spent, from_treasury, payments, epochs)
    short = {}
    if so_far is not None:
        last = world.epoch + interim
        short_cost, short_treasury = costs(*so_far, interim)
        short = dict(
            short_participation=action_mean("participation", lambda a: a["epoch"] <= last),
            short_backing=late_mean("backing", series[interim // 2 : interim]),
            short_annual_cost_ada=short_cost,
            short_treasury_cost_ada=short_treasury,
            short_tau67=late_mean("tau67", series[interim // 2 : interim]),
        )
    return dict(
        participation=action_mean("participation"),
        backing=late_mean("backing"),
        annual_cost_ada=annual_cost,
        treasury_cost_ada=treasury_cost,
        payments=float(payments),
        turnout=action_mean("turnout"),
        turnout_active=action_mean("turnout_active"),
        tau67=late_mean("tau67"),
        tau50=late_mean("tau50"),
        effective_n=late_mean("effective_n"),
        represented_share=late_mean("represented_share"),
        supported_ratified=action_mean("ratified", lambda a: a["binding"] and a["supported"]),
        ratified_share=action_mean("ratified", lambda a: a["binding"]),
        rationale_rate=sum(a["rationales"] for a in actions) / max(ballots, 1),
        ballots_per_action=ballots / max(len(actions), 1),
        ballots=float(ballots),
        voting_dreps=late_mean("voting_dreps"),
        dreps=late_mean("dreps"),
        drep_power=late_mean("drep_power"),
        abstain=late_mean("abstain"),
        entrants=float(entrants),
        spent_ada=float(spent),
        paid_per_round=paid / max(rounds, 1),
        top10_reward_share=top10 / rounds if rounds else np.nan,
        whale_take=whale_paid / spent if spent > 0 else 0.0,
        whale_pledge=late_mean("whale_pledge"),
        whale_dreps=late_mean("whale_dreps"),
        whale_power=late_mean("whale_power"),
        **short,
    )


def _payments(drep_total, acct_total, acct_count):
    """Delivery: one CIP-159 direct deposit per recipient of anything at all, however small."""
    return (drep_total > 0).sum() + acct_count[acct_total > 0].sum()


def _by_drep(target, values, size):
    """Sum per DRep slot. The codes below zero are shifted into bins of their own and dropped,
    which sums every slot in the same order as selecting its rows first, without the copy."""
    shift = -NO_CONFIDENCE  # the lowest code
    return np.bincount(target + shift, weights=values, minlength=size + shift)[shift:]


def _activity(window, activity, rationale_share):
    """Vote rate over the window. DReps with no closed action in it keep their last value."""
    if not window:
        return activity, rationale_share
    eligible = sum(row[0] for row in window)
    voted = sum(row[1] for row in window)
    with_rationale = sum(row[2] for row in window)
    seen = eligible > 0
    activity = np.where(seen, voted / np.maximum(eligible, 1), activity)
    rationale_share = np.where(voted > 0, with_rationale / np.maximum(voted, 1), rationale_share)
    return np.minimum(activity, 1.0), rationale_share


def _without_last(rnd, n):
    if n == 0:
        return rnd
    return mechanisms.Round(
        power=rnd.power[:-n],
        activity=rnd.activity[:-n],
        rationale=rnd.rationale[:-n],
        delegators=rnd.delegators[:-n],
        pledge=rnd.pledge[:-n],
        actions=rnd.actions,
    )


def _entrant_take(scheme, rnd, pot, power, own, account_ada, pledge=None):
    """What more DReps that vote on everything, with a rationale, earn together per round:
    their awards and the delegator yield on their own ADA. Each holds its `own` ADA itself,
    in as many accounts as it likes, so a delegator minimum does not stop it. `pledge` is
    the part of it that counts as pledge (all of it unless given)."""
    power, own = np.atleast_1d(power), np.atleast_1d(own)
    pledge = own if pledge is None else np.atleast_1d(pledge)
    n = len(power)
    plus = mechanisms.Round(
        power=np.append(rnd.power, power),
        activity=np.append(rnd.activity, np.ones(n)),
        rationale=np.append(rnd.rationale, np.ones(n)),
        delegators=np.append(rnd.delegators, np.maximum(own / account_ada, 1.0)),
        pledge=np.append(rnd.pledge, pledge),
        actions=rnd.actions,
    )
    award, yields = mechanisms.allocate(scheme, plus, pot)
    return float((award[-n:] + yields[-n:] * own).sum())


def _candidate_awards(scheme, rnd, pot, power, own):
    """Per-epoch award of each would-be DRep, were they all to register and vote on everything."""
    n = len(power)
    if n == 0:
        return np.zeros(0)
    plus = mechanisms.Round(
        power=np.append(rnd.power, power),
        activity=np.append(rnd.activity, np.ones(n)),
        rationale=np.append(rnd.rationale, np.zeros(n)),
        delegators=np.append(rnd.delegators, np.ones(n)),
        pledge=np.append(rnd.pledge, own),
        actions=rnd.actions,
    )
    return mechanisms.allocate(scheme, plus, pot)[0][-n:]


def _move(
    params,
    scheme,
    scenario,
    rng,
    target,
    owner,
    acct_ada,
    acct_count,
    delegated,
    registered,
    activity,
    yield_pp,
    reach,
):
    """Each account re-delegates with a small probability and picks a new destination.

    Large and small accounts have their own fitted move rate and always-abstain share. A DRep's
    own accounts stay with it until it retires.
    """
    u_move, u_pick = rng.random((2, len(target)))
    unit = acct_ada / np.maximum(acct_count, 1)  # balance of one account in the row
    large = unit >= params.large_ada
    hazard = np.where(large, params.hazard_large, params.hazard_small)
    paying = yield_pp > 0
    responsive = scenario.delegator_response > 0 and paying.any()
    if responsive:
        # A typical paying DRep's yield, against what the account earns where it is now: the
        # same for all accounts with one target (the last three entries: those without a DRep).
        reference = np.average(yield_pp[paying], weights=delegated[paying] + 1e-9)
        gain = yield_pull(reference - np.append(yield_pp, np.zeros(-NO_CONFIDENCE)), params)
        if scenario.abstainers_indifferent:
            gain[ABSTAIN] = 0.0
        more = np.minimum(params.hazard_cap, 1 + scenario.delegator_response * gain)
        hazard = hazard * more[target]
    moving = (u_move < hazard) & (acct_ada > 0) & (target != owner)
    if not moving.any():
        return target

    live = np.flatnonzero(registered)
    base = (
        np.power(delegated[live] + params.power_floor_ada, params.theta)
        * np.exp(params.beta_activity * activity[live])
        * reach[live]
    )
    base = base / base.sum()
    codes = np.concatenate([[ABSTAIN, NO_CONFIDENCE], live])
    target = target.copy()

    if not (responsive and scheme.delegator_mode != "flat"):
        # Every mover of a size class faces the same odds. Under a flat delegator yield
        # the paying DReps are simply more attractive by a common factor.
        if responsive:
            base = base * np.exp(scenario.delegator_response * yield_pull(yield_pp[live], params))
        for is_large in (True, False):
            movers = np.flatnonzero(moving & (large == is_large))
            share = params.abstain_large if is_large else params.abstain_small
            special = np.array([share, params.no_confidence_share])
            cdf = np.cumsum(np.concatenate([special, (1 - special.sum()) * base]))
            choice = np.searchsorted(cdf / cdf[-1], u_pick[movers], side="right")
            target[movers] = codes[np.minimum(choice, len(codes) - 1)]
        return target

    # Pass-through or per-DRep yield: a DRep's delegator award is shared by everyone
    # delegating to it, so each arrival lowers the yield for the next. Movers are taken in small random
    # batches and the DRep totals are updated between batches.
    movers = np.flatnonzero(moving)
    movers = movers[np.argsort(u_move[movers] / hazard[movers])]
    abstain = np.where(large, params.abstain_large, params.abstain_small)
    position = np.full(len(registered), -1)
    position[live] = np.arange(len(live))
    power_now = delegated[live].copy()
    pool = yield_pp[live] * power_now  # annual percentage points x ADA on each DRep
    pays = np.flatnonzero(pool > 0)  # elsewhere nothing is offered and the odds stay as they are
    below = np.cumsum(base)
    none = params.no_confidence_share
    for chunk in np.array_split(movers, max(1, len(movers) // MOVE_BATCH)):
        # Each mover's odds, added up in order: always-abstain, no confidence, the DReps. Yields
        # add to those of the paying DReps only, so only these are added up per mover.
        offered = pool[pays] / (power_now[pays] + unit[chunk][:, None])
        boost = np.exp(scenario.delegator_response * yield_pull(offered, params))
        added = np.cumsum(base[pays] * (boost - 1), axis=1)
        rest = 1 - abstain[chunk] - none
        drawn = u_pick[chunk] * (abstain[chunk] + none + rest * (below[-1] + added[:, -1]))
        point = (drawn - abstain[chunk] - none) / rest  # where the draw falls among the DReps
        passed = (below[pays] + added < point[:, None]).sum(axis=1)
        so_far = np.where(passed > 0, added[np.arange(len(chunk)), passed - 1], 0.0)
        pick = np.searchsorted(below, point - so_far)
        pick = np.minimum(pick, np.append(pays, len(live) - 1)[passed])
        choice = np.where(drawn > abstain[chunk] + none, pick + 2, drawn > abstain[chunk])
        left = position[np.maximum(target[chunk], 0)]
        left = np.where(target[chunk] >= 0, left, -1)
        np.subtract.at(power_now, left[left >= 0], acct_ada[chunk][left >= 0])
        joined = choice >= 2
        np.add.at(power_now, choice[joined] - 2, acct_ada[chunk][joined])
        target[chunk] = codes[choice]
    return target
