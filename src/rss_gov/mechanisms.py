"""Reward formulas. Each one sees only quantities computable from chain data.

Rewards are paid for explicit votes only (Yes, No or Abstain all count): a DRep's weight
is always proportional to the share of recently closed actions it voted on. A `Scheme` is
a point in one parametric family that covers proportional, equal, power-law, capped,
exclude-K/pay-N (middle-out, with or without roll-down), top-m and threshold-share,
fixed pay per vote, base pay before the rest, equal-plus-power and power-plus-pledge blends,
pay locked as pledge above a size,
activity-gated, rationale-bonus,
delegator-count, pledge-weighted and delegator-sharing designs; designs.py builds the
designs that are ranked from it and says each in words. Amounts are ADA (floats); a
programme would round at payout.
"""

from dataclasses import asdict, dataclass, fields, replace
from functools import lru_cache
import math

import numpy as np


@dataclass
class Round:
    """What a formula may read for one reward round, one entry per registered DRep."""

    power: np.ndarray  # delegated voting power, ADA
    activity: np.ndarray  # share of recently closed actions the DRep voted on, 0..1
    rationale: np.ndarray  # share of those votes that carried a rationale anchor, 0..1
    delegators: np.ndarray  # delegating accounts holding at least the counting minimum
    # The DRep's own ADA behind its votes, as far as it counts: with pledge_hold_epochs, only
    # what it has held long enough (the model keeps the history).
    pledge: np.ndarray
    actions: float = 1.0  # actions closing per round on average: a full vote rate in votes


@dataclass(frozen=True)
class Scheme:
    name: str = "unpaid"
    budget_ada: float = 0.0  # whole programme, spread evenly over its epochs
    fee_ada: float = 0.0  # added to the pot by each governance action that closes
    fee_tops_up: bool = False  # the fee comes on top of a budget (designs.py: at every budget)
    alpha: float = 1.0  # weight grows as counted_power ** alpha (0 = equal, 1 = proportional)
    cap_ada: float = math.inf  # voting power counted for rewards is at most this
    k_exclude: int = 0  # the K largest DReps are weighted by top_weight (0: paid nothing)
    # Instead of a number, the largest DReps that together hold at most this share of DRep
    # voting power, counted again each round (0 = off).
    skip_share: float = 0.0
    top_weight: float = 0.0  # weight of the K largest relative to everyone else
    n_pay: int = 0  # after the K largest, only the next N eligible ranks are paid (0 = all)
    # A design that skips the largest always pays at least as many DReps as it skips, where
    # that many qualify (see _places); this raises that floor further (0: as many as skipped).
    min_paid: int = 0
    roll_down: bool = False  # a rank's slot passes down when a DRep above does not vote
    min_power_ada: float = 0.0
    min_share: float = 0.0  # minimum share of all DRep voting power (1/k: Threshold(k))
    min_delegators: int = 0
    min_pledge_ada: float = 0.0  # a DRep needs at least this much pledge to be paid
    activity_gate: float = 0.0  # minimum recent vote rate to qualify
    rationale_bonus: float = 0.0  # weight multiplied by 1 + bonus * rationale share
    basis: str = "power"  # what alpha applies to: "power" or "delegators" (their count)
    equal_share: float = 0.0  # fraction of the DReps' pot split equally, the rest by weight
    power_share: float = 0.0  # fraction split by voting power without the pledge soft cap
    per_vote_ada: float = 0.0  # fixed pay per vote (0: the pot is always split in full)
    # Base pay: before anything else, the base_n_pay largest DReps that qualify (0 = all), the
    # skipped ones too, get this much a vote, from at most base_max_share of the pot (scaled
    # down if that is not enough). The rest of the rule splits what is left.
    base_per_vote_ada: float = 0.0
    base_n_pay: int = 0
    base_max_share: float = 1.0
    max_award_share: float = 0.0  # no DRep gets more than this share of the DReps' pot
    redistribute_cap: bool = False  # share excess above max_award_share among other paid DReps
    delegator_share: float = 0.0  # fraction of the budget paid to delegators
    # How the delegators' part is split across DReps; each DRep's delegators then share it per
    # ADA delegated. "passthrough": by the DRep's award; "flat": the same yield per ADA through
    # every paid DRep; "per_drep": by counted power ** delegator_alpha, times the vote rate.
    delegator_mode: str = "passthrough"
    delegator_alpha: float = 1.0  # per_drep only: 1 = by counted power, 0 = equal per DRep
    # Delegators of the K largest DReps are not paid (the DReps can be), but delegators are
    # always paid through at least K DReps, where that many are paid (see allocate).
    delegator_k_exclude: int = 0
    # No DRep's delegators earn more than this multiple of the flat yield (0 = off); the excess
    # goes to the other delegators. 1 is the flat yield; larger leaves pots per DRep alone.
    delegator_yield_cap: float = 0.0
    # Counted power is at most leverage * pledge (0 = off): a pledge soft cap.
    pledge_leverage: float = 0.0
    hard_cap: bool = False  # also cap voting power at leverage * pledge
    # A pot that grows with pledge (0 = off): each round pays at most this yearly rate on the
    # pledge behind paid votes; the rest of the budget stays unspent.
    pledge_rate: float = 0.0
    # The same for the pledge pot alone, beside an equal or a power pot (0 = off): those are
    # paid in full, and what the pledge pot does not pay stays unspent.
    pledge_pot_rate: float = 0.0
    # Pledge counts for pay only as far as the DRep held it through the last N epochs: the
    # least it held at any of them (0: from the next round). ADA taken out stops counting at
    # once; ADA added waits N epochs. Pledge in place when the programme starts counts.
    pledge_hold_epochs: int = 0
    # A DRep with more voting power than this is paid in locked ADA (0 = off): its award becomes
    # pledge, delegated to itself, that it cannot spend or move until the programme ends. The
    # split of the money is the same.
    lock_above_ada: float = 0.0

    def __post_init__(self):
        if self.delegator_mode not in {"passthrough", "flat", "per_drep"}:
            raise ValueError("delegator_mode must be 'passthrough', 'flat' or 'per_drep'")
        if not 0 <= self.delegator_alpha <= 1:
            raise ValueError("delegator_alpha must be in [0, 1]")
        if not 0 <= self.delegator_share <= 1:
            raise ValueError("delegator_share must be in [0, 1]")
        if self.alpha < 0 or self.rationale_bonus < 0:
            raise ValueError("alpha and rationale_bonus must be non-negative")
        if self.basis not in {"power", "delegators"}:
            raise ValueError("basis must be 'power' or 'delegators'")
        if 0 < self.pledge_leverage < 1:
            raise ValueError("pledge_leverage is 0 (off) or at least 1")
        if self.hard_cap and self.pledge_leverage <= 0:
            raise ValueError("a hard cap needs pledge_leverage > 0")
        if self.roll_down and not self.n_pay:
            raise ValueError("roll_down needs n_pay > 0")
        if self.per_vote_ada and (self.alpha != 0 or self.delegator_share):
            raise ValueError("pay per vote is the same for every DRep: alpha 0, no delegator share")
        if self.per_vote_ada and self.equal_share:
            raise ValueError("fixed pay per vote requires equal_share 0: no separate equal pot")
        if self.power_share > 0:
            if self.pledge_leverage <= 0 or self.hard_cap:
                raise ValueError("power_share needs a pledge soft cap (pledge_leverage > 0)")
            if self.alpha == 0 or self.basis != "power":
                raise ValueError("power_share requires alpha above 0 and basis power")
            if self.equal_share + self.power_share >= 1 - 1e-9:
                raise ValueError("equal_share and power_share must leave a share for pledge")
            if self.delegator_share >= 1 - 1e-9 and self.delegator_mode != "passthrough":
                raise ValueError("power_share requires passthrough when all pay goes to delegators")
        if self.per_vote_ada and self.rationale_bonus:
            raise ValueError("fixed pay per vote requires rationale_bonus 0: no rationale bonus")
        if self.redistribute_cap and not self.max_award_share:
            raise ValueError("redistribute_cap needs max_award_share > 0")
        if self.redistribute_cap and self.per_vote_ada:
            raise ValueError("fixed pay per vote cannot redistribute cap excess")
        if self.pledge_pot_rate > 0:
            if self.pledge_leverage <= 0 or self.hard_cap or self.alpha == 0:
                raise ValueError("pledge_pot_rate needs a pledge soft cap and alpha above 0")
            if self.basis != "power" or self.pledge_rate:
                raise ValueError("pledge_pot_rate requires basis power and pledge_rate 0")
            if not 0 < self.equal_share + self.power_share < 1 - 1e-9:
                raise ValueError("pledge_pot_rate needs an equal or a power pot beside pledge's")
        if self.base_per_vote_ada and (self.per_vote_ada or self.rationale_bonus):
            raise ValueError("base_per_vote_ada requires per_vote_ada 0 and rationale_bonus 0")
        if self.base_n_pay < 0 or not 0 < self.base_max_share <= 1:
            raise ValueError("base_n_pay is at least 0 and base_max_share above 0, at most 1")
        if self.fee_tops_up and not self.fee_ada:
            raise ValueError("fee_tops_up needs a proposer fee (fee_ada)")
        shares = (
            self.min_share,
            self.top_weight,
            self.equal_share,
            self.power_share,
            self.max_award_share,
        )
        if not all(0 <= x <= 1 for x in shares):
            raise ValueError(
                "min_share, top_weight, equal_share, power_share and max_award_share are in [0, 1]"
            )
        amounts = (
            self.budget_ada,
            self.fee_ada,
            self.cap_ada,
            self.min_power_ada,
            self.min_pledge_ada,
            self.pledge_leverage,
            self.pledge_rate,
            self.pledge_pot_rate,
            self.base_per_vote_ada,
            self.lock_above_ada,
        )
        if min(*amounts, self.per_vote_ada) < 0:
            raise ValueError("amounts must be non-negative")
        if self.delegator_k_exclude < 0:
            raise ValueError("delegator_k_exclude must be non-negative")
        if self.min_paid < 0:
            raise ValueError("min_paid must be non-negative")
        if self.pledge_hold_epochs < 0:
            raise ValueError("pledge_hold_epochs must be non-negative")
        if not 0 <= self.skip_share < 1:
            raise ValueError("skip_share is a share of voting power below 1")
        if self.skip_share and self.k_exclude:
            raise ValueError("skip by number (k_exclude) or by share (skip_share), not both")
        if self.delegator_yield_cap and self.delegator_yield_cap < 1:
            raise ValueError("delegator_yield_cap is 0 (off) or at least 1")

    @property
    def paid(self):
        return self.budget_ada > 0 or self.fee_ada > 0

    @property
    def reads_pledge(self):
        return self.pledge_leverage > 0 or self.min_pledge_ada > 0 or self.pledge_rate > 0

    @property
    def pledge_wait(self):
        """Epochs added pledge waits before it counts: none where nothing reads pledge."""
        return self.pledge_hold_epochs if self.reads_pledge else 0

    def income(self, epochs, actions):
        """ADA added to the pot in an epoch in which `actions` governance actions close."""
        return self.budget_ada / epochs + self.fee_ada * actions

    def feasibility(self):
        """What it would take to run this on Cardano, independent of any simulation."""
        inputs = ["DRep voting power per epoch", "DRep votes per governance action"]
        notes = []
        if self.rationale_bonus > 0:
            inputs.append("vote rationale anchors")
            notes.append("An anchor proves a rationale exists, not that it is good.")
        if self.min_delegators > 0 or self.delegator_share > 0 or self.basis == "delegators":
            inputs.append("per-account DRep delegation and balance per epoch")
        if self.basis == "delegators":
            notes.append("Accounts are cheap to create: paying by their number invites fake ones.")
        if self.delegator_share > 0:
            notes.append(
                "Pays every delegating account, however little: one CIP-159 direct deposit each."
            )
        if self.reads_pledge:
            inputs.append("DRep pledge accounts (signed declaration, checked on chain)")
            notes.append("Pledge is not a ledger concept: DReps must declare their accounts.")
        if self.pledge_wait:
            notes.append(
                "Pledge counts once held for a time: each declared account's balance and "
                "delegation at every epoch boundary, which the chain keeps."
            )
        if self.lock_above_ada > 0:
            notes.append(
                "Locked pay goes to a time-locked script address that carries the DRep's own stake "
                "key. The DRep can still spend other ADA it would have kept."
            )
        if self.hard_cap:
            notes.append(
                "Capping voting power changes ratification rules: needs a hard fork, and a change "
                "to the Constitution, which gives a DRep the voting power delegated to it."
            )
        if self.fee_ada > 0:
            notes.append(
                "Today every governance action deposit is returned: keeping part of it as a fee "
                "changes the ledger's rules and needs a hard fork."
            )
        if not self.paid:
            inputs, notes = [], []
        fork = self.hard_cap or self.fee_ada > 0
        return dict(
            requires_hard_fork=fork,
            pilot_testable=not fork,
            inputs=inputs,
            notes=notes,
        )

    def to_dict(self):
        d = asdict(self)
        d["cap_ada"] = None if math.isinf(self.cap_ada) else self.cap_ada
        return d


def scheme(**kwargs):
    if kwargs.get("cap_ada") is None:
        kwargs.pop("cap_ada", None)
    unknown = set(kwargs) - {f.name for f in fields(Scheme)}
    if unknown:
        raise ValueError(f"unknown scheme fields: {sorted(unknown)}")
    return Scheme(**kwargs)


ROUNDS_PER_YEAR = 73  # one reward round per five-day epoch


def _pledge_behind(s, r, keep=None):
    """Each DRep's pledge behind paid votes: pledge (at most its voting power) times its
    vote rate and what its rank keeps. Zero for a DRep that is not paid."""
    keep = _kept(s, r) if keep is None else keep
    return keep * r.activity * np.minimum(r.pledge, r.power)


def spendable(s, pot, behind):
    """The part of the round's pot that may be paid, `behind` being all the pledge behind paid
    votes: `pledge_rate` holds the pot, and `pledge_pot_rate` the pledge pot in it, to that
    yearly rate on it. The rest stays unspent."""
    if s.pledge_rate > 0:
        return np.minimum(pot, s.pledge_rate * behind / ROUNDS_PER_YEAR)
    if s.pledge_pot_rate > 0:
        fixed = pot * (s.equal_share + s.power_share)
        return fixed + np.minimum(pot - fixed, s.pledge_pot_rate * behind / ROUNDS_PER_YEAR)
    return pot


def _limited(s):
    return s.pledge_rate > 0 or s.pledge_pot_rate > 0


def _refit(s, parts, pot, paid):
    """`parts` as fractions of what is `paid` of the pot: with `pledge_pot_rate` the pledge pot,
    the last part, gives up all that is not."""
    if not s.pledge_pot_rate:
        return parts
    scale = pot / np.maximum(paid, 1e-300)
    others = [(fraction * scale, w) for fraction, w in parts[:-1]]
    return [*others, (np.maximum(1 - sum(f for f, _ in others), 0.0), parts[-1][1])]


def locked(s, power):
    """Which DReps, by voting power, are paid in locked ADA."""
    return power > (s.lock_above_ada or math.inf)


def counted_power(s, r):
    power = np.minimum(r.power, s.cap_ada)
    if s.pledge_leverage > 0:
        power = np.minimum(power, s.pledge_leverage * r.pledge)
    return power


def eligible(s, r):
    """Who qualifies at all; ranks and weights come after."""
    ok = (
        (r.activity > 0)
        & (r.activity >= s.activity_gate)
        & (r.power >= s.min_power_ada)
        & (r.delegators >= s.min_delegators)
        & (r.pledge >= s.min_pledge_ada)
    )
    if s.min_share:
        ok &= r.power >= s.min_share * r.power.sum()
    return ok


def _places(s, r, ok, expected):
    """What a DRep's rank lets it keep if it qualifies, with the others as they are: top_weight
    for the K largest, 1 for the next N. `ok` says who qualifies now.

    With roll-down, an action pays the first N voters below the K largest, so a rank keeps
    the share of a slot left after the DReps above it are expected to vote (`expected`
    holds their chances; close to what per-action roll-down pays on average).

    Returns the DReps from the largest down, how many of them are skipped, and what each
    place `at` in that order keeps, were one more DRep to qualify that takes `above` of a
    slot above it, is one of the skipped `behind` it, or is `more` below the skipped.
    """
    order = np.argsort(-r.power, kind="stable")
    k = skipped(s, r, order)
    below = np.arange(len(order)) >= k
    top, rest = ok[order] & ~below, ok[order] & below
    # Never fewer paid than left out: when the skipped are paid nothing, at least as many
    # DReps as are skipped are paid (or min_paid, if more), as far as that many qualify. If
    # too few do below the K largest, the smallest that qualify among them come back.
    floor = max(s.min_paid, 0 if s.top_weight else k)
    smaller = top.sum() - np.cumsum(top)  # qualifying DReps of the K largest ranked below it
    back = floor - rest.sum()
    taken = rest * (expected[order] if s.roll_down else 1.0)
    taken = np.cumsum(taken) - taken

    def keeps(at=slice(None), above=0.0, behind=0, more=0):
        share = 1.0
        if s.n_pay:  # "pay at most N" yields to the floor, so whoever comes back has a place
            share = np.clip(max(s.n_pay, floor) - taken[at] - above, 0.0, 1.0)
        return np.where(below[at] | (smaller[at] + behind < back - more), share, s.top_weight)

    return order, k, keeps


def _by_rank(s):
    return bool(s.k_exclude or s.skip_share or s.n_pay)


def _kept(s, r):
    """What each DRep's rank lets it keep; zero for one that does not qualify."""
    ok = eligible(s, r)
    if not _by_rank(s):
        return ok * 1.0
    order, _, keeps = _places(s, r, ok, r.activity * ok)
    keep = np.empty(len(ok))
    keep[order] = keeps()
    return keep * ok


def _alone(s, r, changed):
    """What each DRep's rank would let it keep if it alone changed to what `changed` says, and
    a function that sums over the others in that case: given a value per DRep, the sum of
    what each other DRep's rank keeps of it. A DRep that takes a place moves someone out of
    it, who then no longer counts. The third value lists what the others keep instead of
    summing: for DReps `i`, a row each with an entry per DRep of `j`, zero for itself."""
    ok, then = eligible(s, r), eligible(s, changed)
    if not _by_rank(s):
        return (
            then * 1.0,
            lambda value: (ok * value).sum() - ok * value,
            lambda i, j: ok[j] * (i[:, None] != j),
        )
    order, k, keeps = _places(s, r, ok, r.activity * ok)
    places = keeps()
    rank = np.empty(len(ok))
    rank[order] = places
    now, keep = rank * ok, rank * then
    # Who would take more of a slot than now, and the places that could change hands for it.
    votes = (changed.activity, r.activity) if s.roll_down else (1.0, 1.0)
    takes = (then * votes[0] - ok * votes[1])[order]
    who = np.flatnonzero((keep[order] > 0) & (takes > 0))[:, None]
    loses = (keeps(above=1.0, more=1) < places) | (keeps(behind=1) < places)
    at = np.flatnonzero(loses & ok[order])
    new, low = ~ok[order][who], who >= k
    moved = -places[at] + keeps(
        at, above=takes[who] * (low & (at > who)), behind=new & ~low & (at < who), more=new & low
    )

    def others(value):
        total = (now * value).sum() - now * value
        total[order[who[:, 0]]] += moved @ value[order[at]]
        return total

    def each(i, j):
        change = np.zeros((len(ok), len(ok)))
        change[np.ix_(order[who[:, 0]], order[at])] = moved
        return (now[j] + change[np.ix_(i, j)]) * (i[:, None] != j)

    return keep, others, each


def rules_version(s):
    """What a design's key (experiment.py) records of this code. Bump when a change to the
    rules, or to what the model returns, changes what existing designs give, so that their
    kept runs are not reused: 6 for all; 7 for redistribute_cap; 8 for a proposer fee."""
    return 8 if s.fee_ada > 0 else 7 if s.redistribute_cap else 6


def skipped(s, r, order):
    """How many of the largest are skipped: K, or as many as hold at most `skip_share` of
    all DRep voting power together (`order` is largest first)."""
    if not s.skip_share:
        return s.k_exclude
    return int((np.cumsum(r.power[order]) <= s.skip_share * r.power.sum()).sum())


def _parts(s, r, keep=None):
    """Reward weights as (fraction of the DReps' pot, weights); zero means not paid.

    Weight is linear in the vote rate, so every explicit vote earns the same increment
    and a DRep that has not voted earns nothing.
    """
    keep = _kept(s, r) if keep is None else keep
    votes = keep * r.activity * (1 + s.rationale_bonus * r.rationale)
    size = r.delegators if s.basis == "delegators" else counted_power(s, r)
    base = np.ones_like(r.power) if s.alpha == 0 else np.power(size, s.alpha)
    parts = [(s.equal_share, votes)] if s.equal_share else []
    if s.power_share:  # the same weight without the pledge soft cap
        plain = np.power(np.minimum(r.power, s.cap_ada), s.alpha)
        parts.append((s.power_share, votes * plain))
    parts.append((1 - s.equal_share - s.power_share, votes * base))
    return parts


def weights(s, r):
    """Unnormalised reward weights of the main part; zero means not paid this round."""
    return _parts(s, r)[-1][1]


def _cap_awards(award, cap, pot):
    """Hold every DRep to `cap` and share what that frees among the other paid DReps in
    proportion to their uncapped awards, until none is above the cap (or all are at it).
    Given rows of awards, each row on its own."""
    held = np.zeros(award.shape, bool)
    while True:
        over = ~held & (award > cap * (1 + 1e-12))
        again = over.any(axis=-1, keepdims=True)
        if not again.any():
            return award
        held |= over
        rest = np.where(held, 0.0, award).sum(axis=-1, keepdims=True)
        free = np.maximum(pot - held.sum(axis=-1, keepdims=True) * cap, 0.0)
        scale = np.divide(free, rest, out=np.zeros_like(rest), where=rest > 0)
        award = np.where(again, np.where(held, cap, award * scale), award)


def _awards(s, parts, totals, reps, actions):
    """Each part splits its fraction of the DReps' pot `reps` by weight over `totals`.

    Pay per vote sets the rate instead, scaled down only when the pot cannot cover it;
    what is not paid stays in the pot. A cap per DRep stays unspent unless `redistribute_cap`
    shares the excess among the remaining uncapped paid DReps.
    """
    award = 0.0
    for (fraction, w), total in zip(parts, totals):
        with np.errstate(divide="ignore", invalid="ignore"):
            rate = np.where(total > 0, fraction * reps / total, 0.0)
        if s.per_vote_ada:
            rate = np.minimum(rate, s.per_vote_ada * actions)
        award = award + w * rate
    if s.max_award_share:
        cap = s.max_award_share * reps
        if s.redistribute_cap:
            award = _cap_awards(np.zeros(len(parts[0][1])) + award, cap, reps)
        else:
            award = np.minimum(award, cap)
    return award


@lru_cache(maxsize=64)
def _base_pay(s):
    """A rule with base pay as two: the base, a fixed pay per vote, and the rest of the rule."""
    base = Scheme(
        alpha=0.0,
        per_vote_ada=s.base_per_vote_ada,
        n_pay=s.base_n_pay,
        min_power_ada=s.min_power_ada,
        min_share=s.min_share,
        min_delegators=s.min_delegators,
        min_pledge_ada=s.min_pledge_ada,
        activity_gate=s.activity_gate,
    )
    return base, replace(s, base_per_vote_ada=0.0)


def allocate(s, r, pot):
    """Split one round's pot. Returns (DRep awards, delegator yield per ADA delegated).

    Base pay comes first and is the DReps' own; all below is about what it leaves.

    Delegators are paid only through a DRep that is paid, and not through the K largest
    with `delegator_k_exclude`: their part goes to the other delegators. As when DReps are
    skipped, they are paid through at least K DReps where that many are paid: if fewer are
    paid below the K largest, the smallest paid among them count again. `passthrough`
    shares each DRep's own award with its delegators; `flat` pays one yield per ADA and per
    unit of the DRep's vote rate, whatever the DRep's size or pledge; `per_drep` gives each
    DRep's delegators a pot by its counted power (capped, pledge-limited) ** delegator_alpha
    times its vote rate. Within a DRep, delegators always share per ADA delegated.
    """
    n = len(r.power)
    if s.base_per_vote_ada:
        base, rest = _base_pay(s)
        first, _ = allocate(base, r, s.base_max_share * pot)
        award, yields = allocate(rest, r, pot - first.sum())
        return first + award, yields
    whole_pot = pot
    if _limited(s):
        pot = spendable(s, pot, float(_pledge_behind(s, r).sum()))
    if pot <= 0:
        return np.zeros(n), np.zeros(n)
    parts = _refit(s, _parts(s, r), whole_pot, pot)
    # Who is paid follows from the rule as if the DReps' part were the whole pot, so that a
    # rule can give all of it to delegators.
    whole = np.zeros(n) + _awards(s, parts, [w.sum() for _, w in parts], pot, r.actions)
    if whole.sum() <= 0:
        return np.zeros(n), np.zeros(n)
    rep = whole * (1 - s.delegator_share)
    delegator_pot = pot * s.delegator_share
    yields = np.zeros(n)
    if delegator_pot > 0:
        paid = (whole > 0) & (r.power > 0)
        if s.delegator_k_exclude:
            k = s.delegator_k_exclude
            order = np.argsort(-r.power, kind="stable")
            among = order[:k][paid[order[:k]]]
            short = k - int(paid[order[k:]].sum())
            paid[order[:k]] = False
            if short > 0:
                paid[among[max(len(among) - short, 0) :]] = True
        if s.delegator_mode == "flat":
            base = (r.power[paid] * r.activity[paid]).sum()
            if base > 0:
                yields[paid] = delegator_pot * r.activity[paid] / base
        elif s.delegator_mode == "per_drep":
            size = counted_power(s, r)[paid]
            w = np.power(size, s.delegator_alpha) if s.delegator_alpha else (size > 0) * 1.0
            w = w * r.activity[paid]
            if w.sum() > 0:
                yields[paid] = delegator_pot * w / w.sum() / r.power[paid]
        elif whole[paid].sum() > 0:
            yields[paid] = delegator_pot * whole[paid] / whole[paid].sum() / r.power[paid]
        if s.delegator_yield_cap and s.delegator_mode != "flat":
            yields = _cap_yields(yields, paid, r, delegator_pot, s.delegator_yield_cap)
    return rep, yields


def _cap_yields(yields, paid, r, pot, k):
    """Hold every paid DRep's delegator yield to k times the flat yield at its vote rate, and
    share what that frees among the others by their pots, until none is above the line."""
    base = (r.power[paid] * r.activity[paid]).sum()
    if base <= 0 or (yields[paid] * r.power[paid]).sum() <= 0:
        return yields
    yields = yields.copy()
    line = k * pot * r.activity / base
    held = np.zeros(len(yields), bool)
    while True:
        over = paid & ~held & (yields > line * (1 + 1e-12))
        if not over.any():
            return yields
        held |= over
        yields[held] = line[held]
        rest = paid & ~held
        pots = yields[rest] * r.power[rest]
        free = pot - (line[held] * r.power[held]).sum()
        if pots.sum() <= 0 or free <= 0:
            return yields
        yields[rest] = free * pots / pots.sum() / r.power[rest]


def vote_value(s, r, pot):
    """Each DRep's reward for one more vote: its award at a full vote rate, per vote.

    Each is taken alone: the others keep their current activity, so a DRep that does not
    vote now takes nobody's place in another's reckoning, but whoever it would move out of a
    paid place itself is gone from the total.
    """
    if pot <= 0:
        return np.zeros(len(r.power))
    everyone = replace(r, activity=np.ones_like(r.activity))
    return _award_alone(s, r, pot, everyone) / max(r.actions, 1e-9)


def pledge_gain(s, r, pot, extra):
    """Each DRep's gain in award per round from adding `extra` pledge.

    Each is taken alone, as in `vote_value`.
    """
    if pot <= 0:
        return np.zeros(len(r.power))
    then = _award_alone(s, r, pot, replace(r, pledge=r.pledge + extra))
    if s.base_per_vote_ada:
        return then - allocate(s, r, pot)[0]
    paid = spendable(s, pot, float(_pledge_behind(s, r).sum())) if _limited(s) else pot
    now = _refit(s, _parts(s, r), pot, paid)
    reps = paid * (1 - s.delegator_share)
    return then - _awards(s, now, [w.sum() for _, w in now], reps, r.actions)


def _award_alone(s, r, pot, changed):
    """Each DRep's award if it alone changed to what `changed` says. `pot` may be one per DRep."""
    if s.base_per_vote_ada:
        base, rest = _base_pay(s)
        most = s.base_max_share * pot
        kept, voting, _ = _alone(base, r, changed)
        votes = (voting(r.activity) + kept * changed.activity) * r.actions
        left = pot - np.minimum(most, s.base_per_vote_ada * votes)
        return _award_alone(base, r, most, changed) + _award_alone(rest, r, left, changed)
    keep, others, each = _alone(s, r, changed)
    everyone = np.ones(len(r.power))
    paid = pot
    if _limited(s):
        behind = others(_pledge_behind(s, r, everyone)) + _pledge_behind(s, changed, keep)
        paid = spendable(s, pot, behind)
    mine = _refit(s, _parts(s, changed, keep), pot, paid)
    unit = _parts(s, r, everyone)  # what a DRep weighs if its rank keeps it whole
    totals = [others(w) + w_mine for (_, w_mine), (_, w) in zip(mine, unit)]
    reps = paid * (1 - s.delegator_share)
    if not s.redistribute_cap:
        return np.zeros(len(r.power)) + _awards(s, mine, totals, reps, r.actions)
    # What the others give up above the cap depends on who else is at it: each DRep's own case
    # is a row with everyone's share, the cap shared out in it as in any round.
    plain = replace(s, max_award_share=0.0, redistribute_cap=False)
    share = everyone * _awards(plain, mine, totals, 1.0, r.actions)
    i, j = np.flatnonzero(share > 0), np.flatnonzero(_kept(s, r))
    rates = 0.0
    for (fraction, _), (_, w), total in zip(mine, unit, totals):
        fraction, total = (fraction * everyone)[i, None], total[i, None]
        rates += w[j] * np.divide(fraction, total, out=np.zeros_like(total), where=total > 0)
    rows = np.column_stack([each(i, j) * rates, share[i]])
    share[i] = _cap_awards(rows, s.max_award_share, 1.0)[:, -1]
    return share * reps


def voting_power(s, power, pledge):
    """Power used for ratification and concentration. Only a hard cap changes it."""
    return np.minimum(power, s.pledge_leverage * pledge) if s.hard_cap else power
