"""How much delegators chase yield, measured where they have been paid one: stake pools.

The accounts that delegate to DReps also choose a stake pool, and pools have paid a yield
for years. Two measurements, in the model's own units (`model._move`):

- **choice**: when an account moves to a pool, how much more likely it is to pick one that
  pays a point more a year, holding pool size fixed. A conditional logit of the pool chosen
  on the pool's expected yield (points a year) and log stake; the yield coefficient is
  the log-weight per point, as `delegator_response` is in the model.
- **leaving**: how much faster an account leaves a pool that pays less than a typical one.
  The per-epoch move rate is fitted as h x (1 + r x gap), gap the points by which the pool
  pays less than the stake-weighted average; r is what the model sets to `delegator_response`.

A pool's expected yield is what its parameters pay a delegator, before luck: the gross
yield per ADA of the epoch's pools, less the fixed fee and the margin, and diluted above
saturation. Delegators see these on every wallet. Realised returns are noisy for small
pools, so they are used only as a check.

Pool delegation is chosen for yield, and DRep delegation mostly for other reasons, so these
are an uncertain stand-in for DReps, not a bound. Pool yields also differ by less than a point among most
pools, and a reward scheme can pay several: the fit is read only within the range it saw.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

EPOCHS_PER_YEAR = 73
LAG = 2  # a delegation made in epoch t is in the stake snapshot of epoch t + 2
TRAIL = 18  # epochs of realised return the check averages
ALTERNATIVES = 200  # pools drawn at random beside the chosen one (consistent for a logit)
BOOTSTRAPS = 200
MAX_ROS = 50.0  # points a year; only outliers of near-empty pools pass it
FLOOR_ADA = 1000.0  # as power_floor_ada: keeps an empty pool choosable
GRID = np.arange(0, 5.001, 0.1)  # values of r tried for the leaving rate, then refined


def load(folder):
    tables = Path(folder) / "tables"
    if not (tables / "pool_history.parquet").exists():
        return None
    pools = pd.read_parquet(tables / "pool_history.parquet")
    accounts = pd.read_parquet(tables / "account_pools.parquet")
    manifest = json.loads((Path(folder) / "manifest.json").read_text())
    return pools, accounts, manifest


def pool_yields(pools):
    """Per pool and epoch: stake (ADA), expected and realised yield to delegators (points a year)."""
    p = pools.copy()
    p["stake"] = p.active_stake / 1e6
    gross = (p.pool_fees + p.deleg_rewards) / 1e6
    p["fixed"] = p.fixed_cost / 1e6
    by_epoch = p.assign(gross=gross).groupby("epoch_no")
    rate = by_epoch.gross.sum() / by_epoch.stake.sum()  # gross yield per ADA staked, per epoch
    has = p.saturation_pct > 0
    saturation = (p.stake[has] / (p.saturation_pct[has] / 100)).groupby(p.epoch_no[has]).median()
    # rewards of the latest epochs are not yet known: carry the last known rate forward
    known = rate[rate > 0]
    rate = rate.where(rate > 0).ffill().fillna(known.iloc[-1] if len(known) else 0.0)
    g = p.epoch_no.map(rate).to_numpy()
    sat = p.epoch_no.map(saturation).to_numpy()
    stake = np.maximum(p.stake.to_numpy(), 1e-9)
    member = np.maximum(g * np.minimum(stake, sat) - p.fixed.to_numpy(), 0) * (1 - p.margin)
    p["expected"] = np.where(p.stake > 0, member / stake, 0.0) * EPOCHS_PER_YEAR * 100
    p = p.sort_values(["pool_id", "epoch_no"])
    # a block in a near-empty pool reads as millions of points a year: cap at MAX_ROS
    p["ros"] = p.epoch_ros.clip(0, MAX_ROS)
    p["realised"] = p.groupby("pool_id").ros.transform(
        lambda x: x.shift(LAG).rolling(TRAIL, min_periods=6).mean()
    )
    return p[["pool_id", "epoch_no", "stake", "expected", "realised"]]


def events(accounts, first):
    """Moves between pools: (account, decision epoch, pool left, pool chosen, weight)."""
    a = accounts.sort_values(["stake_address", "epoch_no"])
    prev = a.groupby("stake_address").shift(1)
    stayed = prev.epoch_no == a.epoch_no - 1
    moved = stayed & (prev.pool_id != a.pool_id)
    decide = a.epoch_no - LAG
    panel = pd.DataFrame(
        dict(
            account=a.stake_address,
            epoch=decide,
            pool=prev.pool_id,  # where it was while deciding
            moved=moved,
            chosen=a.pool_id,
            weight=a.weight,
            stratum=a.stratum,
        )
    )[stayed & (decide >= first)]
    return panel.reset_index(drop=True)


def _logit(x, w, iters=50):
    """Conditional logit by Newton's method: x is events x alternatives x features, the chosen
    alternative first in each row. Returns the coefficients."""
    b = np.zeros(x.shape[2])
    for _ in range(iters):
        u = x @ b
        u -= u.max(axis=1, keepdims=True)
        p = np.exp(u)
        p /= p.sum(axis=1, keepdims=True)
        mean = np.einsum("ea,eaf->ef", p, x)
        grad = (w[:, None] * (x[:, 0] - mean)).sum(axis=0)
        centred = x - mean[:, None, :]
        hess = -np.einsum("e,ea,eaf,eag->fg", w, p, centred, centred)
        step = np.linalg.solve(hess, grad)
        b -= step
        if np.abs(step).max() < 1e-9:
            break
    return b


def choice_design(panel, yields, rng, feature="expected", competitive=False):
    """The chosen pool and ALTERNATIVES others for each move: features (yield, log stake)."""
    table = yields.dropna(subset=[feature]) if feature == "realised" else yields
    table = table[table.stake > 0]
    if competitive:  # only pools paying at least a point: differences among real choices
        table = table[table[feature] >= 1.0]
    by_epoch = {e: g for e, g in table.groupby("epoch_no")}
    moves = panel[panel.moved]
    xs, ws, accounts = [], [], []
    for row in moves.itertuples():
        pools = by_epoch.get(row.epoch)
        if pools is None:
            continue
        hit = pools.pool_id.to_numpy() == row.chosen
        if not hit.any():
            continue  # a pool too new to have a snapshot, or outside the set
        others = np.flatnonzero(~hit & (pools.pool_id.to_numpy() != row.pool))
        pick = rng.choice(others, min(ALTERNATIVES, len(others)), replace=False)
        rows = np.concatenate([np.flatnonzero(hit)[:1], pick])
        if len(rows) < ALTERNATIVES + 1:
            continue
        sub = pools.iloc[rows]
        xs.append(np.column_stack([sub[feature], np.log(sub.stake + FLOOR_ADA)]))
        ws.append(row.weight)
        accounts.append(row.account)
    return np.array(xs), np.array(ws), np.array(accounts)


def leaving_design(panel, yields):
    """Per account-epoch while in a pool: moved or not, and the points its pool pays below
    the stake-weighted average."""
    y = yields.set_index(["pool_id", "epoch_no"])
    reference = yields.groupby("epoch_no").apply(
        lambda g: np.average(g.expected, weights=g.stake) if g.stake.sum() > 0 else 0.0
    )
    own = y.expected.reindex(pd.MultiIndex.from_arrays([panel.pool, panel.epoch])).to_numpy()
    keep = ~np.isnan(own)
    gap = np.maximum(panel.epoch.map(reference).to_numpy() - own, 0)
    return (
        panel.moved.to_numpy()[keep].astype(float),
        gap[keep],
        panel.weight.to_numpy()[keep],
        panel.account.to_numpy()[keep],
    )


def _leaving_fit(moved, gap, w, cap=10.0):
    """r and h of the rate h x min(cap, 1 + r x gap), by profile likelihood: a coarse grid of
    r, then a fine one around the best."""

    def ll(r):
        f = np.minimum(cap, 1 + r * gap)
        h = (w * moved).sum() / (w * f).sum()
        p = np.clip(h * f, 1e-12, 1 - 1e-12)
        return (w * (moved * np.log(p) + (1 - moved) * np.log(1 - p))).sum(), h

    best = max(GRID, key=lambda r: ll(r)[0])
    fine = np.clip(np.arange(best - 0.1, best + 0.1001, 0.005), 0, None)
    r = float(max(fine, key=lambda r: ll(r)[0]))
    return r, float(ll(r)[1])


def _clusters(accounts):
    """Row indices per account, for a bootstrap that resamples whole accounts."""
    codes, index = np.unique(accounts, return_inverse=True)
    order = np.argsort(index, kind="stable")
    bounds = np.searchsorted(index[order], np.arange(len(codes) + 1))
    return [order[bounds[i] : bounds[i + 1]] for i in range(len(codes))]


def _boot(fit, n_rows, groups, rng, draws=BOOTSTRAPS):
    values = []
    for _ in range(draws):
        pick = rng.integers(0, len(groups), len(groups))
        rows = np.concatenate([groups[i] for i in pick]) if len(groups) else np.arange(n_rows)
        values.append(fit(rows))
    return np.quantile(np.array(values), [0.025, 0.975], axis=0)


def estimate(folder, log=print):
    loaded = load(folder)
    if loaded is None:
        return None
    pools, accounts, manifest = loaded
    first = manifest["first_epoch"] + 20  # pools have a trailing history from here on
    yields = pool_yields(pools)
    panel = events(accounts, first)
    rng = np.random.default_rng(0)
    out = dict(
        tip_epoch=manifest["tip"]["epoch_no"],
        first_epoch=int(first),
        accounts=int(accounts.stake_address.nunique()),
        account_epochs=int(len(panel)),
        moves=int(panel.moved.sum()),
        pools=int(yields.pool_id.nunique()),
        spread=dict(  # how far yields differ among the pools chosen: the fit's range
            zip(
                ("p10", "p50", "p90"),
                np.quantile(
                    yields.merge(
                        panel[panel.moved],
                        left_on=["pool_id", "epoch_no"],
                        right_on=["chosen", "epoch"],
                    ).expected,
                    [0.1, 0.5, 0.9],
                ).tolist(),
            )
        ),
        choice={},
        leaving={},
    )
    for label, part in (("all", panel), *panel.groupby("stratum")):
        for variant, kwargs in (
            ("expected", {}),
            ("competitive", dict(competitive=True)),
            ("realised", dict(feature="realised")),
        ):
            if label != "all" and variant != "expected":
                continue
            x, w, acc = choice_design(part, yields, rng, **kwargs)
            if len(x) < 30:
                continue
            b = _logit(x, w)
            groups = _clusters(acc)
            ci = _boot(lambda rows: _logit(x[rows], w[rows]), len(x), groups, rng)
            out["choice"][f"{label}_{variant}"] = dict(
                moves=int(len(x)),
                per_point=float(b[0]),
                per_point_ci=ci[:, 0].tolist(),
                log_stake=float(b[1]),
                log_stake_ci=ci[:, 1].tolist(),
            )
            log(
                f"choice {label} {variant}: {b[0]:.3f} per point (95% {ci[0, 0]:.3f}..{ci[1, 0]:.3f}), "
                f"log stake {b[1]:.3f}, {len(x)} moves"
            )
        moved, gap, w, acc = leaving_design(part, yields)
        r, h = _leaving_fit(moved, gap, w)
        groups = _clusters(acc)
        ci = _boot(
            lambda rows: _leaving_fit(moved[rows], gap[rows], w[rows]), len(moved), groups, rng, 50
        )
        out["leaving"][label] = dict(
            account_epochs=int(len(moved)),
            per_point=r,
            per_point_ci=ci[:, 0].tolist(),
            base_rate=h,
            gap_mean=float(np.average(gap, weights=w)),
            share_below=float(np.average(gap > 0.25, weights=w)),
        )
        log(f"leaving {label}: r {r:.3f} (95% {ci[0, 0]:.3f}..{ci[1, 0]:.3f}), base rate {h:.4f}")
    return out


def run(study, log=print):
    folder = study.config.get("pools")
    result = estimate(folder, log) if folder else None
    if result is None:
        log("no stake-pool data: run `rss-gov data pools` first")
        return None
    path = study.results / "yield_chasing.json"
    path.write_text(json.dumps(result, indent=1, default=float))
    log(f"wrote {path}")
    return result
