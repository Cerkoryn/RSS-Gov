"""Fit the unpaid model to chain history and diagnose historical forecast errors.

Nothing here knows about reward schemes. The output is a `Params` for the behaviour of
DReps and delegators as observed so far, plus a validation report: fitted on what was known
at several past dates, the model must forecast what actually happened after each of them.
These overlapping development checks reuse today's account cross-section; a frozen
forecast scored on later observations is the prospective check.
"""

import itertools
import multiprocessing
from dataclasses import replace

import numpy as np
import pandas as pd

from rss_gov import mechanisms, model
from rss_gov.dataset import ABSTAIN, NO_CONFIDENCE

FIRST_VOTING_EPOCH = 540  # DRep votes started counting with the Plomin hard fork (epoch 537)
FIRST_FIT_EPOCH = 561  # from here on votes can be forecast `forecast_lag` epochs ahead, and the
# rush of DReps registering for that hard fork is over: dynamics and empirical pools start here.
# Vote features and rare-event lapse estimation deliberately retain earlier observations.
LAPSE_LAGS = (20, 40)  # epochs ahead over which DReps that stop voting are counted
LAPSE_RATES = np.concatenate([[0.0], np.geomspace(0.0005, 0.03, 19)])  # tried, at 1M ADA
LAPSE_SIZES = np.arange(0, 0.51, 0.1)  # tried: how much slower larger DReps stop
LAPSE_TOPS = (3e7, 1e8, 3e8, 1e9)  # tried: the ADA above which hardly any stops
TREND_BLOCK = 10  # epochs: the steps in which the swings of a total are measured
AHEAD_EPOCHS = 40  # epochs the unpaid model is run ahead to set it
POOL_EPOCHS = 80  # how far back the empirical pools for actions and DRep entry/exit reach
FIT_SEED_START = 0
CHECK_SEED_START = 2000  # independent of fitting, design screening and confirmation


# ---------------------------------------------------------------- voting behaviour


def _vote_weights(actions, until, half_life):
    """How much each past action counts, and the mean age of the votes so weighted."""
    age = until - actions.close.values
    weight = 0.5 ** (age / half_life)
    return weight, float((age * weight).sum() / weight.sum()) if len(age) else 0.0


def propensity(data, votes_until, power_epoch, half_life, strength, lapse=(0.0,), lag=0):
    """Each DRep's probability of voting on an action, from votes on actions closed so far.

    A recency-weighted vote rate, shrunk toward the rate of DReps of similar size. With
    `lapse` (see fit_lapses) it is faded by the share of such DReps that has stopped voting
    since those votes, whose mean age is counted, and over `lag` more epochs. Returns
    (vote probability, rationale probability) aligned with `data.power.columns`.
    """
    actions = data.closed(FIRST_VOTING_EPOCH, votes_until)
    eligible, voted, rationale = data.ballots(actions)
    weight, age = _vote_weights(actions, votes_until, half_life)
    n, v, r = eligible @ weight, voted @ weight, rationale @ weight
    power = data.power.loc[power_epoch].values
    overall = v.sum() / max(n.sum(), 1e-9)
    prior = np.full(len(power), overall)
    held = np.flatnonzero(power > 0)
    decile = power[held].argsort().argsort() * 10 // max(len(held), 1)
    for k in range(10):
        members = held[decile == k]
        if n[members].sum() > 0:
            prior[members] = v[members].sum() / n[members].sum()
    p = (strength * prior + v) / (strength + n)
    q = (strength * r.sum() / max(v.sum(), 1e-9) + r) / (strength + v)
    if lapse[0]:
        p = p * fade(power, age + lag, *lapse)
    return np.clip(p, 0.002, 0.998), np.clip(q, 0.002, 0.998)


def fade(power, lag, *lapse):
    """Share of DReps of this voting power that have not stopped voting `lag` epochs on."""
    return (1 - model.lapse_rates(power, *lapse)) ** lag


def lapse_targets(data, last, lag):
    """All closed-action targets with an origin at/after FIRST_VOTING_EPOCH.

    Retain all available origins to estimate rare decay events; the 561/80-epoch limit
    applies to other fit components. This is the R22 estimation period, made explicit.
    """
    return data.closed(FIRST_VOTING_EPOCH + lag, last)


def lapse_period(data, last):
    rows = []
    for lag in LAPSE_LAGS:
        actions = lapse_targets(data, last, lag)
        rows.append(
            dict(
                lag=lag,
                actions=len(actions),
                origin_floor=FIRST_VOTING_EPOCH,
                earliest_origin=int(actions.close.min() - lag) if len(actions) else None,
                latest_origin=int(actions.close.max() - lag) if len(actions) else None,
            )
        )
    return dict(policy="all_available_closed_action_origins", through=last, by_lag=rows)


def fit_lapses(data, last, half_life, strength):
    """How fast DReps stop voting, by size: the rate at which forecasts made LAPSE_LAGS epochs
    ahead must fade to match the votes cast. Net of the DReps that come back."""
    p, power, lags, voted = [], [], [], []
    for lag in LAPSE_LAGS:
        for epoch in lapse_targets(data, last, lag).close.unique().astype(int):
            rate, _ = propensity(data, epoch - lag, epoch - lag, half_life, strength)
            before = data.closed(FIRST_VOTING_EPOCH, epoch - lag)
            age = _vote_weights(before, epoch - lag, half_life)[1]
            eligible, votes, _ = data.ballots(data.closed(epoch, epoch))
            then = data.power.loc[epoch - lag].values
            for j in range(eligible.shape[1]):
                m = eligible[:, j] & (then > 0)
                p.append(rate[m]), power.append(then[m]), voted.append(votes[m, j])
                lags.append(np.full(m.sum(), lag + age))
    p, power, voted, lags = map(np.concatenate, (p, power, voted, lags))

    def log_likelihood(*lapse):
        f = np.clip(p * fade(power, lags, *lapse), 1e-4, 1 - 1e-4)
        return np.where(voted, np.log(f), np.log(1 - f)).sum()

    tried = itertools.product(LAPSE_RATES, LAPSE_SIZES, LAPSE_TOPS)
    best = max(tried, key=lambda lapse: log_likelihood(*lapse))
    return dict(zip(("lapse_rate", "lapse_size", "lapse_top"), map(float, best)))


def ahead(data, first, last, half_life, strength, lag, lapse=(0.0,)):
    """Predict every action closing in (first, last] from votes cast `lag` epochs earlier.

    The lag is the distance the model has to forecast over: vote rates fitted today are
    applied to actions that close during the programme. `salience` is the common logit
    shift that reconciles the forecast with the turnout the action really drew; it carries
    both how much attention the action got and how far vote rates wandered over the lag.
    """
    key = ("ahead", first, last, half_life, strength, lag, lapse)
    if key in data.cache:
        return data.cache[key]
    rows = []
    for epoch in sorted(data.closed(first + 1, last).close.unique().astype(int)):
        p, _ = propensity(data, epoch - lag, epoch, half_life, strength, lapse, lag)
        actions = data.closed(epoch, epoch)
        eligible, voted, _ = data.ballots(actions)
        power = data.power.loc[epoch].values
        for j, proposal_id in enumerate(actions.proposal_id):
            e, v = eligible[:, j], voted[:, j]
            actual = power[v].sum() / power[e].sum()
            rows.append(
                dict(
                    proposal_id=proposal_id,
                    epoch=epoch,
                    log_loss=-np.mean(np.where(v[e], np.log(p[e]), np.log(1 - p[e]))),
                    predicted=float((power[e] * p[e]).sum() / power[e].sum()),
                    actual=float(actual),
                    salience=_salience(p[e], power[e], actual),
                )
            )
    data.cache[key] = pd.DataFrame(rows)
    return data.cache[key]


def _salience(p, power, turnout):
    """The common logit shift that makes expected power-weighted turnout match the action."""
    lo, hi, base = -8.0, 8.0, model.logit(p)
    for _ in range(40):
        mid = (lo + hi) / 2
        if (power * model.expit(base + mid)).sum() / power.sum() < turnout:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def fit_voting(data, first, last, half_life, strength, lag):
    lapses = fit_lapses(data, last, half_life, strength)
    scored = ahead(data, first, last, half_life, strength, lag, tuple(lapses.values()))
    return dict(
        **lapses,
        salience_sd=float(scored.salience.std()),
        log_loss=float(scored.log_loss.mean()),
        turnout_bias=float((scored.predicted - scored.actual).mean()),
        actions=len(scored),
        lapse_period=lapse_period(data, last),
    )


# ---------------------------------------------------------------- delegation behaviour


def fit_delegation(data, start, end, large_ada, floor_ada, half_life, strength):
    """Move rates and destination choice from accounts that (re)delegated in (start, end].

    The account table is a cross-section at the tip: each row carries the epoch of its
    current delegation. Under a constant move rate h, the share of delegations no older
    than k epochs is 1 - (1 - h) ** k. First-time delegations count as moves, so this
    leans high. A DRep's own accounts are left out: they come and go with the DRep.
    """
    g = data.delegators
    g = g[(g.delegated_epoch <= end) & ~g.own]
    moved = g.delegated_epoch > start
    large = g.amount >= large_ada
    span = end - start
    out = {}
    for label, cls in (("large", large), ("small", ~large)):
        share = g.weight[cls & moved].sum() / g.weight[cls].sum()
        out[f"hazard_{label}"] = float(1 - (1 - share) ** (1 / span))
        movers = g[cls & moved]
        out[f"abstain_{label}"] = float(
            movers.weight[movers.drep_id == ABSTAIN].sum() / movers.weight.sum()
        )
    movers = g[moved]
    out["no_confidence_share"] = float(
        movers.weight[movers.drep_id == NO_CONFIDENCE].sum() / movers.weight.sum()
    )

    # Which DRep a large mover picked, against each DRep's size and vote rate at `start`.
    power = data.power.loc[start]
    p, _ = propensity(data, start, start, half_life, strength)
    held = power.values > 0
    x = np.log(power.values[held] + floor_ada)
    a = p[held]
    picks = g[moved & large]
    count = picks.groupby("drep_id").weight.sum().reindex(power.index[held]).fillna(0).values

    def log_likelihood(theta, beta):
        u = theta * x + beta * a
        return (count * u).sum() - count.sum() * (u.max() + np.log(np.exp(u - u.max()).sum()))

    grid = [
        (log_likelihood(t, b), t, b)
        for t in np.arange(0, 1.51, 0.05)
        for b in np.arange(0, 5.1, 0.25)
    ]
    _, theta, beta = max(grid)
    out.update(theta=float(theta), beta_activity=float(beta), choices=int(count.sum()))
    return out


def churn(data, epoch):
    """Recent DRep arrivals and retirements: rates per epoch and the sizes involved. A DRep
    that only lost its last delegator has not retired: the model empties those by itself."""
    lo = min(max(FIRST_FIT_EPOCH, epoch - POOL_EPOCHS), epoch - 1)
    held = data.power.loc[:epoch] > 0
    first = held.idxmax()
    last = held[::-1].idxmax()
    ever = held.any()
    entered = ever & (first > lo)
    latest = data.updates[data.updates.epoch_no <= epoch].groupby("drep_id").action.last()
    retired = latest.reindex(held.columns) == "deregistered"
    left = ever & (last >= lo) & (last < epoch) & retired
    lookup = data.power.values
    rows = data.power.index.get_indexer
    cols = np.arange(data.power.shape[1])
    entry_power = lookup[rows(first[entered]), cols[entered.values]]
    exit_power = lookup[rows(last[left]), cols[left.values]]
    span = epoch - lo
    return dict(
        entry_rate=float(entered.sum() / span),
        exit_rate=float(left.sum() / span),
        entered=entered.values,
        entry_power=entry_power,
        exit_power=exit_power,
    )


# ---------------------------------------------------------------- starting state


def build_world(data, epoch, params):
    """The observed state at `epoch`, from what was recorded by then where history has it.

    DRep totals, votes and registrations are the real values for that epoch. Two things
    are only known at the tip: how a DRep's total splits into accounts (for earlier epochs
    today's split is rescaled to the DRep's total at the time), and the ADA in the accounts
    linked to each DRep (its pledge and holdings are today's balances).
    """
    power = data.power.loc[epoch]
    held = power.values > 0
    ids = list(power.index[held])
    p_all, q_all = propensity(
        data, epoch, epoch, params.half_life, params.prior_strength, params.lapse
    )

    seen = pd.concat(
        [
            data.votes[data.votes.epoch_no <= epoch].groupby("voter_id").epoch_no.max(),
            data.updates[data.updates.epoch_no <= epoch].groupby("drep_id").epoch_no.max(),
        ],
        axis=1,
    ).max(axis=1)
    last_active = seen.reindex(ids).fillna(epoch - 1000).values.astype(float)

    wanted = dict(zip(ids, power.values[held]))
    wanted[ABSTAIN] = float(data.special.loc[epoch, ABSTAIN])
    wanted[NO_CONFIDENCE] = float(data.special.loc[epoch, NO_CONFIDENCE])
    code = {d: i for i, d in enumerate(ids)}
    code[ABSTAIN], code[NO_CONFIDENCE] = model.ABSTAIN, model.NO_CONFIDENCE
    pledge = np.zeros(len(ids))
    balance, count, target, owner = [np.zeros(0)] * 4
    covered = set()
    if data.delegators is not None:
        g = data.delegators[data.delegators.drep_id.isin(code.keys())]
        effective = g.amount * g.weight
        scale = g.drep_id.map(wanted) / effective.groupby(g.drep_id).transform("sum")
        balance = (effective * scale).values
        count = g.weight.values
        target = g.drep_id.map(code).values
        mine = g.own.values
        covered = set(g.drep_id)
        if data.own is None:  # no linked accounts: the earliest delegator stands in
            first = g.assign(balance=g.amount * scale)
            first = first[~first.drep_id.isin([ABSTAIN, NO_CONFIDENCE])]
            first = first.sort_values(["delegated_epoch", "balance"], ascending=[True, False])
            first = first.drop_duplicates("drep_id")
            pledge[first.drep_id.map(code).values] = first.balance.values
            mine = g.index.isin(first.index)
        owner = np.where(mine, target, model.OTHERS)
    holdings = pledge.copy()
    if data.own is not None:
        holdings = data.own.reindex(ids).fillna(0.0).values
        pledge = data.pledged.reindex(ids).fillna(0.0).values
    pledge = np.minimum(pledge, power.values[held])  # the pledge is part of the voting power
    alone = [d for d in wanted if d not in covered and wanted[d] > 0]
    balance = np.concatenate([balance, [wanted[d] for d in alone]])
    count = np.concatenate([count, np.ones(len(alone))])
    target = np.concatenate([target, [code[d] for d in alone]]).astype(int)
    owner = np.concatenate([owner, np.full(len(alone), model.OTHERS)]).astype(int)

    window = []
    for e in range(epoch - params.activity_window + 1, epoch + 1):
        actions = data.closed(e, e) if e in data.power.index else data.proposals.iloc[:0]
        if len(actions):
            eligible, voted, rationale = data.ballots(actions)
            window.append(
                tuple(m.sum(axis=1)[held].astype(float) for m in (eligible, voted, rationale))
            )
        else:
            window.append(tuple(np.zeros(len(ids)) for _ in range(3)))

    # Past actions are replayed whole and in order, so that support, abstentions, attention and
    # how many close at once stay linked.
    lo = max(FIRST_FIT_EPOCH, epoch - POOL_EPOCHS)
    scored = ahead(
        data,
        lo,
        epoch,
        params.half_life,
        params.prior_strength,
        params.forecast_lag,
        params.lapse,
    )
    pool = data.closed(lo, epoch).merge(scored[["proposal_id", "salience"]], on="proposal_id")
    pool = pool.dropna(subset=["support"]).sort_values("close", kind="stable")
    closes = pool.groupby("close").size().reindex(range(lo + 1, epoch + 1), fill_value=0).values
    actions = np.column_stack(
        [
            pool.threshold,
            pool.support,
            pool.abstain_share.fillna(0),
            pool.salience,
            pool.proposal_type == "NoConfidence",
        ]
    )
    moves = churn(data, epoch)
    entrants = moves["entered"] if moves["entered"].any() else held
    # A new DRep's pledge is drawn from what recent arrivals (or everyone) have voting for
    # them, in ADA: large arrivals are mostly delegated to, not self-funded.
    arrived = moves["entered"][held]
    entrant_own = pledge[arrived] if arrived.any() else pledge
    return model.World(
        epoch=epoch,
        ids=ids,
        p=p_all[held],
        q=q_all[held],
        last_active=last_active,
        pledge=pledge,
        holdings=holdings,
        acct_ada=balance,
        acct_count=count,
        acct_target=target,
        acct_owner=owner,
        window=window,
        closes=closes,
        actions=actions,
        entrant_power=moves["entry_power"] if len(moves["entry_power"]) else np.array([1000.0]),
        entrant_p=p_all[entrants],
        entrant_q=q_all[entrants],
        entrant_own=entrant_own,
        exit_power=moves["exit_power"] if len(moves["exit_power"]) else np.array([1000.0]),
    )


# ---------------------------------------------------------------- simulated moments


def trace(world, params, epochs, seed):
    """One unpaid run as a per-epoch table, with the turnover of DRep power shares."""
    series, actions = model.run(
        world, params, mechanisms.Scheme(), epochs=epochs, seed=seed, trace=True
    )
    before = dict(zip(range(len(world.p)), _initial_shares(world)))
    turnover = []
    for row in series:
        now = row.pop("shares")
        keys = set(before) | set(now)
        turnover.append(sum(abs(now.get(k, 0) - before.get(k, 0)) for k in keys) / 2)
        before = now
    frame = pd.DataFrame(series).set_index("epoch")
    frame["turnover"] = turnover
    return frame, pd.DataFrame(actions)


def _initial_shares(world):
    power = np.bincount(
        world.acct_target[world.acct_target >= 0],
        weights=world.acct_ada[world.acct_target >= 0],
        minlength=len(world.p),
    )
    return power / power.sum()


def swing(total):
    """Log-sd per epoch of what moves a total, from its steps over TREND_BLOCK epochs (which
    overlap, so their spread is scaled up for how few of them are independent)."""
    x = np.log(total.values)
    steps = x[TREND_BLOCK:] - x[:-TREND_BLOCK]
    return float(np.sqrt(steps.var() / (1 - TREND_BLOCK / (len(x) - 1)) / TREND_BLOCK))


def fit_dynamics(data, params, start, end, seeds, rounds=10):
    """Fit what the account cross-section cannot pin down: how the whole goes on from `end`.

    The unpaid model is started from the observed state at `end` and set so that, on average,
    - the ADA delegated to DReps stays level, and always-abstain goes on growing at the pace of
      (start, end], which halves every `trend_half_life` epochs (balance drift), each total
      swinging as much as it has (shared shocks),
    - the effective number of DReps stays level (`theta`, how much movers favour large DReps),
    - the shares of DRep power turn over as fast as they have (balance volatility).
    Level or fading growth is what has forecast best from past start dates (METHODS.md). The
    cross-section estimate of theta is kept only as a diagnostic: real inflows are lumpier
    than any size rule, so a size rule fitted to individual choices lets concentration drift.
    """
    span = AHEAD_EPOCHS
    observed = data.series().loc[start:end]
    now = observed.iloc[-1]
    growth = dict(drep_power=0.0, effective_n=0.0)
    pace = float(np.log(now.abstain / observed.abstain.iloc[0]) / (len(observed) - 1))
    growth["abstain"] = pace * np.mean(0.5 ** (np.arange(span) / params.trend_half_life))
    swings = {c: swing(observed[c]) for c in ("drep_power", "abstain")}
    params = replace(params, trend_abstain=pace)
    low, high = 0.0, 1.6
    for _ in range(rounds):
        params.theta = (low + high) / 2
        world = build_world(data, end, params)
        runs = [
            trace(world, params, span, seed)[0]
            for seed in range(FIT_SEED_START, FIT_SEED_START + seeds)
        ]
        change = {
            c: np.log([r[c].iloc[-1] / now[c] for r in runs]) / span - g for c, g in growth.items()
        }
        if change["effective_n"].mean() > 0:
            low = params.theta  # too dispersed: movers must favour large DReps more
        else:
            high = params.theta
        params.drift_drep -= float(change["drep_power"].mean())
        params.drift_abstain -= float(change["abstain"].mean())
        for c, name in (("drep_power", "shock_drep"), ("abstain", "shock_abstain")):
            own = change[c].var(ddof=1) * span - getattr(params, name) ** 2  # from the accounts
            setattr(params, name, float(np.sqrt(max(0.0, swings[c] ** 2 - max(own, 0.0)))))
        ratio = observed.turnover.iloc[1:].mean() / np.mean([r.turnover.mean() for r in runs])
        params.sigma_balance = float(np.clip(params.sigma_balance * np.clip(ratio, 0.5, 2), 0, 0.3))
    params.theta = float((low + high) / 2)
    return params


def fit(data, start, end, conventions, seeds=12, log=print):
    """Fit recent dynamics on (start, end]; retain older vote features and lapse origins."""
    c = conventions
    voting = fit_voting(
        data, start, end, c["half_life"], c["prior_strength"], int(c["forecast_lag"])
    )
    log(
        f"  voting: at 1M ADA {voting['lapse_rate']:.2%} of DReps stop per epoch, "
        f"salience sd {voting['salience_sd']:.2f}"
    )
    delegation = fit_delegation(
        data, start, end, c["large_ada"], c["power_floor_ada"], c["half_life"], c["prior_strength"]
    )
    log(
        f"  delegation: move rate {delegation['hazard_large']:.4f} large / "
        f"{delegation['hazard_small']:.4f} small, cross-section theta "
        f"{delegation['theta']:.2f}, activity {delegation['beta_activity']:.2f}"
    )
    known = {**c, **voting, **delegation, **churn(data, end)}
    fields = model.Params.__dataclass_fields__
    start_at = dict(sigma_balance=0.01, drift_drep=0.0, drift_abstain=-0.004)
    params = model.Params(**start_at, **{k: v for k, v in known.items() if k in fields})
    params = fit_dynamics(data, params, start, end, seeds)
    delegation["theta_cross_section"] = delegation.pop("theta")
    log(
        f"  dynamics: theta {params.theta:.2f}, balance sd {params.sigma_balance:.4f}, drift "
        f"{params.drift_drep:+.5f} DRep / {params.drift_abstain:+.5f} abstain, shared swings "
        f"{params.shock_drep:.4f} / {params.shock_abstain:.4f}"
    )
    return params, dict(voting=voting, delegation=delegation)


# ---------------------------------------------------------------- validation

SERIES = ["tau67", "effective_n", "drep_power", "abstain", "dreps", "turnover"]
MEANS = ("tau67", "effective_n", "turnover")  # compared on average; the others at the end
ABSOLUTE = ("turnout", "supported_ratified", "participation")  # errors in share points


def happened(data, first, last):
    """What history shows over (first, last], on every measure of the check."""
    series = data.series().loc[first + 1 : last]
    actions = data.closed(first + 1, last)
    eligible, voted, _ = data.ballots(actions)
    power = data.power.loc[actions.close.astype(int)].values.T
    totals = data.series().loc[actions.close.astype(int)]
    all_delegated = totals.drep_power.values + totals.abstain.values + totals.no_confidence.values
    supported = actions[actions.support >= actions.threshold]
    return dict(
        {c: series[c].mean() if c in MEANS else series[c].iloc[-1] for c in SERIES},
        turnout=((power * voted).sum(axis=0) / (power * eligible).sum(axis=0)).mean()
        if len(actions)
        else np.nan,
        supported_ratified=(supported.outcome == "ratified").mean(),
        ballots=voted.sum(axis=0).mean() if len(actions) else np.nan,
        participation=((power * voted).sum(axis=0) / all_delegated).mean()
        if len(actions)
        else np.nan,
        tau67_second_half=series.tau67.iloc[len(series) // 2 :].mean(),
    )


def _as_happened(run):
    """The same measures of one simulated run (NaN: it had no action to measure)."""
    series, actions = run
    out = {c: series[c].mean() if c in MEANS else series[c].iloc[-1] for c in SERIES}
    out["tau67_second_half"] = series.tau67.iloc[len(series) // 2 :].mean()
    if not len(actions):
        return out
    supported = actions[actions.binding & actions.supported]
    return out | dict(
        turnout=actions.turnout.mean(),
        supported_ratified=supported.ratified.mean(),
        ballots=actions.ballots.mean(),
        participation=actions.participation.mean(),
        zero_power_ballots=actions.zero_power_ballots.mean()
        if "zero_power_ballots" in actions
        else 0.0,
    )


def ballot_context(data, start, end):
    """Observed attendance and action mix, to diagnose a ballot miss before retuning."""
    actions = data.closed(start + 1, end).copy()
    _, voted, _ = data.ballots(actions)
    power = data.power.loc[actions.close.astype(int)].values.T
    actions["ballots"] = voted.sum(axis=0)
    actions["half"] = np.where(actions.close <= start + (end - start) // 2, "first", "second")
    result = dict(start=start, end=end)
    for name, columns in (
        ("by_type", ["proposal_type"]),
        ("by_batch", ["close"]),
        ("by_half", ["half"]),
    ):
        result[name] = (
            actions.groupby(columns)
            .ballots.agg(actions="size", ballots="mean")
            .reset_index()
            .to_dict("records")
        )
    result["by_drep_power"] = [
        dict(size=label, eligible=int(mask.sum()), ballots=int((voted & mask).sum()))
        for label, mask in (
            ("0_to_1M", (power > 0) & (power < 1e6)),
            ("1M_to_30M", (power >= 1e6) & (power < 3e7)),
            ("30M_plus", power >= 3e7),
        )
    ]
    return result


def validate(data, params, start, end, seeds, seed_start=CHECK_SEED_START):
    """Start from the observed state at `start` and compare with what happened by `end`.

    Returns one row per measure, with the error of the model and of a forecast that nothing
    changes (each measure stays as it was), and the simulated bands per epoch.
    """
    world = build_world(data, start, params)
    runs = [
        trace(world, params, end - start, seed) for seed in range(seed_start, seed_start + seeds)
    ]
    simulated = pd.DataFrame([_as_happened(r) for r in runs])
    observed = happened(data, start, end)
    # Historical eligibility already excludes zero closing power; this is the model's
    # extra ballot count, measured before any change to the stopping fit.
    observed["zero_power_ballots"] = 0.0
    before = happened(data, 2 * start - end, start)
    before["zero_power_ballots"] = 0.0
    before |= data.series().loc[start, ["tau67", "effective_n"]]

    def error(metric, value):
        gap = value - observed[metric]
        if metric == "zero_power_ballots":
            return float(gap)
        return float(gap if metric in ABSOLUTE else gap / observed[metric])

    rows = [
        dict(
            metric=m,
            observed=float(observed[m]),
            simulated=float(simulated[m].mean()),
            low=float(simulated[m].quantile(0.025)),
            high=float(simulated[m].quantile(0.975)),
            error=error(m, simulated[m].mean()),
            no_change=error(m, before[m]),
        )
        for m in observed
    ]
    history = data.series().loc[start + 1 : end]
    bands = pd.DataFrame(index=history.index)
    for c in SERIES:
        paths = np.stack([r[0][c].values for r in runs])
        bands[f"{c}_observed"] = history[c].values
        bands[f"{c}_mean"] = paths.mean(axis=0)
        bands[f"{c}_low"], bands[f"{c}_high"] = np.quantile(paths, (0.025, 0.975), axis=0)
    return pd.DataFrame(rows), bands


def _test(data, config, start):
    """Fit on what was known at `start` and forecast the epochs after it."""
    c = config["calibration"]
    settings = {**config["conventions"], **config["assumptions"]}
    begin = max(FIRST_FIT_EPOCH, start - int(c["window_epochs"]))
    params, _ = fit(data, begin, start, settings, int(c["fit_seeds"]), lambda *_: None)
    rows, bands = validate(
        data,
        params,
        start,
        start + int(c["test_epochs"]),
        int(c["test_seeds"]),
        int(c.get("test_seed_start", CHECK_SEED_START)),
    )
    return rows.assign(start=start), bands


def verdict(rows, tolerances):
    """Per measure, the typical error over the start dates and whether it is small enough."""
    out = []
    for metric, limit in tolerances.items():
        r = rows[rows.metric == metric].sort_values("start")
        latest = r.iloc[-1]
        out.append(
            dict(
                metric=metric,
                kind="count"
                if metric == "zero_power_ballots"
                else "absolute"
                if metric in ABSOLUTE
                else "relative",
                error=float(r.error.abs().mean()),
                bias=float(r.error.mean()),
                no_change=float(r.no_change.abs().mean()),
                inside=int(((r.low <= r.observed) & (r.observed <= r.high)).sum()),
                tolerance=limit,
                passed=bool(r.error.abs().mean() <= limit) if limit is not None else None,
                latest={k: latest[k] for k in ("observed", "simulated", "low", "high", "error")},
                recent_three_error=float(r.tail(3).error.abs().mean()),
                worst_start=int(r.loc[r.error.abs().idxmax(), "start"]),
                worst_error=float(r.loc[r.error.abs().idxmax(), "error"]),
            )
        )
    return out


def run(data, config, log=print, processes=None):
    """Test the way of fitting from several past dates, then fit to all history for use."""
    c, tip = config["calibration"], data.tip_epoch
    ahead_by, every = int(c["test_epochs"]), int(c["test_every"])
    starts = [tip - ahead_by - every * k for k in reversed(range(int(c["test_starts"])))]
    log(f"fit at epochs {', '.join(map(str, starts))}, each time forecasting {ahead_by} epochs")
    with multiprocessing.get_context("fork").Pool(processes) as pool:
        tests = pool.starmap(_test, [(data, config, start) for start in starts], chunksize=1)
    origins = pd.concat([rows for rows, _ in tests], ignore_index=True)
    checks = verdict(origins, c["tolerances"])
    for r in checks:
        log(
            f"  {'ok  ' if r['passed'] else 'FAIL'} {r['metric']:<18} typical error "
            f"{r['error']:.3f} (limit {r['tolerance']}, bias {r['bias']:+.3f}, no change "
            f"{r['no_change']:.3f}), inside 95% of runs {r['inside']}/{len(starts)}, "
            f"latest {r['latest']['error']:+.3f}"
        )
    diagnostics = verdict(
        origins, {"participation": None, "tau67_second_half": None, "zero_power_ballots": None}
    )
    exposure = []
    if data.delegators is not None:
        g = data.delegators
        amount = g.amount * g.weight
        for start in starts:
            exposure.append(
                dict(
                    start=start,
                    later_delegation_ada_share=float(
                        amount[g.delegated_epoch > start].sum() / amount.sum()
                    ),
                )
            )
    begin = max(FIRST_FIT_EPOCH, tip - int(c["window_epochs"]))
    log(f"fit on epochs {begin + 1}..{tip} for forward use")
    settings = {**config["conventions"], **config["assumptions"]}
    params, detail = fit(data, begin, tip, settings, int(c["fit_seeds"]), log)
    result = dict(
        tip_epoch=tip,
        params=params.to_dict(),
        detail=detail,
        validation=dict(
            starts=starts,
            epochs=ahead_by,
            window=int(c["window_epochs"]),
            seeds=int(c["test_seeds"]),
            seed_start=int(c.get("test_seed_start", CHECK_SEED_START)),
            fit_seed_start=FIT_SEED_START,
            passed=all(r["passed"] for r in checks),
            checks=checks,
            origins=origins.to_dict("records"),
            diagnostics=diagnostics,
            reconstruction_exposure=exposure,
            ballot_context=[ballot_context(data, start, start + ahead_by) for start in starts[-2:]],
        ),
    )
    return result, tests[-1][1]
