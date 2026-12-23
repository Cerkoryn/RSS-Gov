// The exact checks of a rule on today's DReps, run in the browser: a line-by-line port of
// weights/allocate in mechanisms.py and analyse in static.py, and the rule in words
// (designs.sentence). No simulation and no assumptions about behaviour. tests/test_checks.py
// and tests/test_designs.py run both and require the same answers, so change them together.
const Checks = (() => {
  const NEWCOMER_SPLITS = [2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000];
  const INCUMBENT_SPLITS = [2, 5, 10, 20];
  const sum = (a) => { let t = 0; for (const v of a) t += v; return t; };
  // largest voting power first; equal powers keep their order, as numpy's stable argsort
  const byPower = (power) => [...power.keys()].sort((i, j) => power[j] - power[i] || i - j);

  function fixedPayError(s) {
    if (!s.per_vote_ada) return null;
    if (s.alpha !== 0 || s.delegator_share) return "Fixed pay per vote is the same for every DRep: set how pay grows with voting power to 0 and pay nothing to delegators.";
    if (s.equal_share) return "Fixed pay per vote needs equal_share set to 0: it cannot use a separate equal pot.";
    if (s.rationale_bonus) return "Fixed pay per vote needs rationale_bonus set to 0: it cannot use a rationale bonus.";
    if (s.redistribute_cap) return "Fixed pay per vote cannot redistribute cap excess: turn off cap redistribution.";
    return null;
  }

  // A pot by voting power beside the pledge pot means something only next to a pledge soft
  // cap: mechanisms.Scheme refuses it elsewhere, and the form switches it off.
  const powerPot = (s) => s.pledge_leverage > 0 && !s.hard_cap && s.alpha > 0 && s.basis === "power";
  // The same for a pledge pot that grows on its own (it needs another pot beside it), and for
  // base pay beside other pay for votes.
  const pledgePot = (s) => {
    const others = s.equal_share + (s.power_share || 0);
    return powerPot(s) && !s.pledge_rate && others > 0 && others < 1 - 1e-9;
  };
  const basePot = (s) => !s.per_vote_ada && !s.rationale_bonus;

  function eligible(s, r) {
    const n = r.power.length, ok = new Array(n);
    const floor = s.min_share ? s.min_share * sum(r.power) : 0;
    for (let i = 0; i < n; i++) {
      ok[i] = r.activity[i] > 0 && r.activity[i] >= s.activity_gate && r.power[i] >= s.min_power_ada && r.delegators[i] >= s.min_delegators && r.pledge[i] >= (s.min_pledge_ada || 0);
      if (s.min_share && !(r.power[i] >= floor)) ok[i] = false;
    }
    return ok;
  }

  // How many of the largest are skipped: K, or as many as hold at most skip_share of all
  // DRep voting power together (order is largest first).
  function skipped(s, r, order) {
    if (!s.skip_share) return s.k_exclude || 0;
    const line = s.skip_share * sum(r.power);
    let held = 0, k = 0;
    for (const i of order) { held += r.power[i]; if (held <= line) k++; else break; }
    return k;
  }

  // What a DRep's rank lets it keep: top_weight for the K largest, 1 for the next N; with
  // roll-down, the share of a slot left after the DReps above are expected to vote.
  function ranked(s, r, ok, expected) {
    const keep = ok.map((v) => (v ? 1 : 0));
    if (!(s.k_exclude || s.skip_share || s.n_pay)) return keep;
    const order = byPower(r.power);
    const k = skipped(s, r, order);
    const top = order.slice(0, k);
    for (const i of top) keep[i] *= s.top_weight || 0;
    let rest = order.slice(k).filter((i) => ok[i]);
    // never fewer paid than left out: at least as many as are skipped (or min_paid, if more)
    const floor = Math.max(s.min_paid || 0, s.top_weight ? 0 : k);
    const short = floor - rest.length;
    if (short > 0) {
      // too few qualify below the K largest: the smallest that do among them come back
      const among = top.filter((i) => ok[i]);
      const back = among.slice(Math.max(among.length - short, 0));
      for (const i of back) keep[i] = 1;
      rest = [...back, ...rest];
    }
    const nPay = s.n_pay ? Math.max(s.n_pay, floor) : 0; // "pay at most N" yields to the floor
    if (s.roll_down) {
      let above = 0;
      for (const i of rest) { keep[i] = Math.min(Math.max(nPay - above, 0), 1); above += expected[i]; }
    } else if (nPay) {
      for (const i of rest.slice(nPay)) keep[i] = 0;
    }
    return keep;
  }

  // Voting power counted for rewards: at most the cap, and at most leverage x pledge.
  function counted(s, r, i) {
    const cap = s.cap_ada === null || s.cap_ada === undefined ? Infinity : s.cap_ada;
    let size = Math.min(r.power[i], cap);
    if (s.pledge_leverage > 0) size = Math.min(size, s.pledge_leverage * r.pledge[i]);
    return size;
  }

  // With pledge_rate, the round pays at most that yearly rate on the pledge behind paid
  // votes (pledge at most voting power, times vote rate and rank keep), and with
  // pledge_pot_rate the pledge pot alone; mechanisms.spendable.
  const ROUNDS_PER_YEAR = 73;
  function spendable(s, r, pot) {
    if (!(s.pledge_rate > 0 || s.pledge_pot_rate > 0)) return pot;
    const ok = eligible(s, r);
    const keep = ranked(s, r, ok, r.activity.map((a, i) => (ok[i] ? a : 0)));
    let behind = 0;
    for (let i = 0; i < r.power.length; i++) behind += keep[i] * r.activity[i] * Math.min(r.pledge[i], r.power[i]);
    if (s.pledge_rate > 0) return Math.min(pot, (s.pledge_rate * behind) / ROUNDS_PER_YEAR);
    const fixed = pot * (s.equal_share + (s.power_share || 0));
    return fixed + Math.min(pot - fixed, (s.pledge_pot_rate * behind) / ROUNDS_PER_YEAR);
  }

  // Reward weights as [fraction of the DReps' pot, weights]; zero means not paid.
  function parts(s, r, expected) {
    const n = r.power.length, ok = eligible(s, r);
    if (!expected) expected = r.activity.map((a, i) => (ok[i] ? a : 0));
    const keep = ranked(s, r, ok, expected);
    const votes = new Float64Array(n), w = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      votes[i] = keep[i] * r.activity[i] * (1 + s.rationale_bonus * r.rationale[i]);
      const size = s.basis === "delegators" ? r.delegators[i] : counted(s, r, i);
      w[i] = votes[i] * (s.alpha === 0 ? 1 : Math.pow(size, s.alpha));
    }
    const out = s.equal_share ? [[s.equal_share, votes]] : [];
    if (s.power_share) {
      const plain = votes.map((v, i) => v * Math.pow(Math.min(r.power[i], s.cap_ada ?? Infinity), s.alpha));
      out.push([s.power_share, plain]);
    }
    out.push([1 - s.equal_share - (s.power_share || 0), w]);
    return out;
  }

  function weights(s, r) { const p = parts(s, r); return p[p.length - 1][1]; }

  function capAwards(award, cap, pot) {
    const n = award.length;
    if (pot <= 0 || sum(award) <= 0) return award;
    const held = new Uint8Array(n);
    let heldCount = 0;
    for (;;) {
      let any = false;
      for (let i = 0; i < n; i++) {
        if (!held[i] && award[i] > cap * (1 + 1e-12)) {
          held[i] = 1;
          heldCount++;
          any = true;
        }
      }
      if (!any) return award;
      let restSum = 0;
      for (let i = 0; i < n; i++) {
        if (held[i]) award[i] = cap;
        else if (award[i] > 0) restSum += award[i];
      }
      const free = pot - heldCount * cap;
      if (restSum <= 0 || free <= 0) return award;
      const scale = free / restSum;
      for (let i = 0; i < n; i++) if (!held[i] && award[i] > 0) award[i] *= scale;
    }
  }

  // Each part splits its fraction of `reps` by weight over its total (one per DRep, or one
  // for all); pay per vote sets the rate unless the pot cannot cover it; caps stay unspent
  // unless `redistribute_cap` shares the excess among the remaining uncapped paid DReps.
  function awards(s, ps, totals, reps, actions) {
    const n = ps[0][1].length, award = new Float64Array(n);
    ps.forEach(([fraction, w], p) => {
      for (let i = 0; i < n; i++) {
        const total = typeof totals[p] === "number" ? totals[p] : totals[p][i];
        let rate = total > 0 ? (fraction * reps) / total : 0;
        if (s.per_vote_ada) rate = Math.min(rate, s.per_vote_ada * actions);
        award[i] += w[i] * rate;
      }
    });
    if (s.max_award_share) {
      const cap = s.max_award_share * reps;
      if (s.redistribute_cap) return capAwards(award, cap, reps);
      for (let i = 0; i < n; i++) award[i] = Math.min(award[i], cap);
    }
    return award;
  }

  // One round's pot: [DRep awards, delegator yield per ADA delegated].
  function allocate(s, r, pot) {
    const bad = fixedPayError(s);
    if (bad) throw new Error(bad);
    const n = r.power.length;
    if (s.base_per_vote_ada) {
      // base pay first, as a fixed pay per vote; the rest of the rule splits what is left
      const base = {
        ...s, base_per_vote_ada: 0, per_vote_ada: s.base_per_vote_ada, n_pay: s.base_n_pay, alpha: 0,
        k_exclude: 0, skip_share: 0, top_weight: 0, min_paid: 0, roll_down: false, equal_share: 0, power_share: 0,
        max_award_share: 0, redistribute_cap: false, delegator_share: 0, pledge_rate: 0, pledge_pot_rate: 0,
      };
      const [first] = allocate(base, r, s.base_max_share * pot);
      const [award, yields] = allocate({ ...s, base_per_vote_ada: 0 }, r, pot - sum(first));
      return [award.map((v, i) => v + first[i]), yields];
    }
    const zero = [new Float64Array(n), new Float64Array(n)];
    const wholePot = pot;
    pot = spendable(s, r, pot);
    if (pot <= 0) return zero;
    const ps = parts(s, r);
    if (s.pledge_pot_rate > 0) { // the pledge pot, the last part, gives up all that is not paid
      let left = 1;
      ps.forEach((p, i) => { p[0] = i < ps.length - 1 ? (p[0] * wholePot) / pot : Math.max(left, 0); left -= p[0]; });
    }
    // who is paid follows from the rule as if the DReps' part were the whole pot, so that a
    // rule can give all of it to delegators
    const whole = awards(s, ps, ps.map(([, w]) => sum(w)), pot, r.actions ?? 1);
    if (sum(whole) <= 0) return zero;
    const award = whole.map((v) => v * (1 - s.delegator_share));
    const yields = new Float64Array(n);
    const delegatorPot = pot * s.delegator_share;
    if (delegatorPot > 0) {
      // not through the K largest DReps (delegator_k_exclude): their part goes to the others;
      // but through at least K where that many are paid: the smallest paid among them come back
      const ok = (i) => whole[i] > 0 && r.power[i] > 0;
      const k = s.delegator_k_exclude || 0;
      const order = byPower(r.power);
      const among = order.slice(0, k).filter(ok);
      const short = k - order.slice(k).filter(ok).length;
      const skipped = new Set(short > 0 ? among.slice(0, Math.max(among.length - short, 0)) : among);
      const paid = [...award.keys()].filter((i) => ok(i) && !skipped.has(i));
      if (s.delegator_mode === "flat") {
        const base = sum(paid.map((i) => r.power[i] * r.activity[i]));
        if (base > 0) for (const i of paid) yields[i] = (delegatorPot * r.activity[i]) / base;
      } else if (s.delegator_mode === "per_drep") {
        // a pot per DRep by counted power ** delegator_alpha and vote rate, shared per ADA
        const b = s.delegator_alpha ?? 1;
        const w = paid.map((i) => (b ? Math.pow(counted(s, r, i), b) : counted(s, r, i) > 0 ? 1 : 0) * r.activity[i]);
        const total = sum(w);
        if (total > 0) paid.forEach((i, j) => { yields[i] = (delegatorPot * w[j]) / total / r.power[i]; });
      } else {
        const shared = sum(paid.map((i) => whole[i]));
        if (shared > 0) for (const i of paid) yields[i] = (delegatorPot * whole[i]) / shared / r.power[i];
      }
      if (s.delegator_yield_cap && s.delegator_mode !== "flat") capYields(yields, paid, r, delegatorPot, s.delegator_yield_cap);
    }
    return [award, yields];
  }

  // No paid DRep's delegators above k times the flat yield at its vote rate; what that frees
  // goes to the others by their pots, until none is above the line (delegator_yield_cap).
  function capYields(yields, paid, r, pot, k) {
    const base = sum(paid.map((i) => r.power[i] * r.activity[i]));
    if (base <= 0 || sum(paid.map((i) => yields[i] * r.power[i])) <= 0) return;
    const line = (i) => (k * pot * r.activity[i]) / base;
    const held = new Set();
    for (;;) {
      const over = paid.filter((i) => !held.has(i) && yields[i] > line(i) * (1 + 1e-12));
      if (!over.length) return;
      for (const i of over) held.add(i);
      for (const i of held) yields[i] = line(i);
      const rest = paid.filter((i) => !held.has(i));
      const pots = sum(rest.map((i) => yields[i] * r.power[i]));
      const free = pot - sum([...held].map((i) => line(i) * r.power[i]));
      if (pots <= 0 || free <= 0) return;
      for (const i of rest) yields[i] = (free * yields[i] * r.power[i]) / pots / r.power[i];
    }
  }

  // Share of what is paid going to the DReps `rows` and their delegators.
  function take(s, r, pot, rows) {
    const [award, yields] = allocate(s, r, pot);
    const received = award.map((v, i) => v + yields[i] * r.power[i]);
    return sum(rows.map((i) => received[i])) / Math.max(sum(received), 1e-9);
  }
  const range = (from, to) => Array.from({ length: to - from }, (_, k) => from + k);

  // The round with DRep `drop` removed (or nobody) and `copies` identical DReps added.
  function withCopies(r, drop, add, copies) {
    const out = {};
    for (const k of ["power", "activity", "rationale", "delegators", "pledge"]) {
      const kept = drop === null ? [...r[k]] : r[k].filter((_, i) => i !== drop);
      for (let c = 0; c < copies; c++) kept.push(add[k]);
      out[k] = kept;
    }
    out.actions = r.actions;
    return out;
  }

  // An outsider with the ADA of the largest account, as one DRep (which may hold part of it
  // back: all of it is tried, and as much as each existing DRep holds) or as several.
  function newcomerSplit(s, r, pot, t) {
    const n = r.power.length, most = t.outsider - t.deposit;
    const floor = Math.max(s.min_power_ada, s.min_delegators * t.delegator_min, s.min_pledge_ada || 0, 1);
    const taken = (each, m) => take(s, withCopies(r, null, { power: each, activity: 1, rationale: 1, delegators: Math.floor(each / t.delegator_min), pledge: each }, m), pot, range(n, n + m));
    let single = 0;
    for (const x of new Set([most, ...r.power])) if (x <= most && x >= floor) single = Math.max(single, taken(x, 1));
    let best = single, bestM = 1;
    for (const m of NEWCOMER_SPLITS) {
      const each = t.outsider / m - t.deposit;
      if (each < floor) break;
      const share = taken(each, m);
      if (share > best + 1e-12) { best = share; bestM = m; } // in a tie, the fewest DReps
    }
    return [best, bestM, single];
  }

  // Group receipts include every following delegator; operator receipts include only
  // awards and yield on traced self-stake. Their total-pay denominator is identical.
  function receipts(s, r, pot, m) {
    const [a, y] = allocate(s, r, pot), n = r.power.length;
    let group = 0, operator = 0, total = 0;
    for (let i = 0; i < n; i++) {
      const g = a[i] + y[i] * r.power[i];
      total += g;
      if (i >= n - m) { group += g; operator += a[i] + y[i] * Math.min(r.pledge[i], r.power[i]); }
    }
    return [[group, operator], Math.max(total, 1e-9)];
  }

  function diagnosticDefaults() {
    const out = {};
    for (const k of ["incumbent", "operator", "self_move", "self_shed", "split75"]) {
      out[k + "_extra"] = 0; out[k + "_rank"] = null; out[k + "_parts"] = 1;
    }
    for (const k of ["incumbent", "operator", "self_move", "self_shed"]) out[k + "_cash_gain_ada"] = 0;
    out.self_move_base_share = 0; out.self_move_split_share = 0;
    return out;
  }

  function incumbentDiagnostics(s, r, pot, deposit) {
    const out = diagnosticDefaults();
    const cashGain = (x) => x > Math.max(pot, 1) * 1e-12 ? x : 0;
    const record = (key, x, rank, m) => {
      if (x <= out[key + "_extra"] + 1e-12) return false;
      out[key + "_extra"] = x; out[key + "_rank"] = rank + 1; out[key + "_parts"] = m;
      return true;
    };
    const order = byPower(r.power);
    for (let rank = 0; rank < order.length; rank++) {
      const i = order[rank], power = r.power[i], own = r.pledge[i], accts = r.delegators[i];
      const parts = (m) => withCopies(r, i, { power: power / m, activity: 1, rationale: 1, delegators: accts / m, pledge: own / m }, m);
      const whole = parts(1), [base, total] = receipts(s, whole, pot, 1);
      for (const m of [...INCUMBENT_SPLITS, 75]) {
        const [cash, spend] = receipts(s, parts(m), pot, m);
        if (m === 75) { record("split75", cash[0] / spend - base[0] / total, rank, m); continue; }
        ["incumbent", "operator"].forEach((key, j) => {
          record(key, cash[j] / spend - base[j] / total, rank, m);
          out[key + "_cash_gain_ada"] = Math.max(out[key + "_cash_gain_ada"], cashGain(cash[j] - base[j]));
        });
      }
      if (own > deposit && power > own && !s.min_delegators && s.basis !== "delegators") {
        const both = withCopies(whole, null, { power: own - deposit, activity: 1, rationale: 1, delegators: 1, pledge: own - deposit }, 1);
        both.power[both.power.length - 2] = power - own; both.pledge[both.pledge.length - 2] = 0;
        const [cash, spend] = receipts(s, both, pot, 2);
        if (record("self_move", cash[1] / spend - base[1] / total, rank, 2)) {
          out.self_move_base_share = base[1] / total; out.self_move_split_share = cash[1] / spend;
        }
        out.self_move_cash_gain_ada = Math.max(out.self_move_cash_gain_ada, cashGain(cash[1] - base[1]));
        const shed = withCopies(r, i, { power: own, activity: 1, rationale: 1, delegators: 1, pledge: own }, 1);
        const [shedCash, shedSpend] = receipts(s, shed, pot, 1);
        record("self_shed", shedCash[1] / shedSpend - base[1] / total, rank, 1);
        out.self_shed_cash_gain_ada = Math.max(out.self_shed_cash_gain_ada, cashGain(shedCash[1] - base[1]));
      }
    }
    return out;
  }

  // Delegating accounts that would be paid anything at all.
  function paidDelegators(yields, accounts) {
    let paid = 0, k = 0;
    accounts.per_drep.forEach((rows, d) => {
      for (let j = 0; j < rows; j++, k++) if (yields[d] * accounts.unit[k] > 0) paid += accounts.palette[accounts.count[k]];
    });
    return paid;
  }

  function normalized(s) {
    const out = { ...s, name: "", budget_ada: 0, fee_ada: !!s.fee_ada };
    if (!s.delegator_share) Object.assign(out, { delegator_mode: "passthrough", delegator_alpha: 1, delegator_k_exclude: 0, delegator_yield_cap: 0 });
    else if (s.delegator_mode !== "per_drep") out.delegator_alpha = 1;
    if (s.delegator_mode === "flat") out.delegator_yield_cap = 0;
    if (!s.pledge_leverage) out.hard_cap = false;
    if (!(s.pledge_leverage || s.min_pledge_ada || s.pledge_rate)) out.pledge_hold_epochs = 0;
    if (!s.n_pay) out.roll_down = false;
    if (!s.max_award_share) out.redistribute_cap = false;
    if (!(s.k_exclude || s.skip_share)) out.top_weight = 0;
    if (!(s.k_exclude || s.skip_share || s.n_pay)) out.min_paid = 0;
    if (!powerPot(s)) out.power_share = 0;
    if (!pledgePot(s)) out.pledge_pot_rate = 0;
    if (!s.base_per_vote_ada) Object.assign(out, { base_n_pay: 0, base_max_share: 1 });
    return out;
  }

  const isPaid = (s) => s.budget_ada > 0 || s.fee_ada > 0; // Scheme.paid

  // What it would take to run the rule on Cardano: Scheme.feasibility() in mechanisms.py.
  function notes(s) {
    if (!isPaid(s)) return [];
    const out = [];
    if (s.rationale_bonus > 0) out.push("An anchor proves a rationale exists, not that it is good.");
    if (s.basis === "delegators") out.push("Accounts are cheap to create: paying by their number invites fake ones.");
    if (s.delegator_share > 0) out.push("Pays every delegating account, however little: one CIP-159 direct deposit each.");
    const readsPledge = s.pledge_leverage > 0 || s.min_pledge_ada > 0 || s.pledge_rate > 0;
    if (readsPledge) out.push("Pledge is not a ledger concept: DReps must declare their accounts.");
    if (readsPledge && s.pledge_hold_epochs > 0) out.push("Pledge counts once held for a time: each declared account's balance and delegation at every epoch boundary, which the chain keeps.");
    if (s.lock_above_ada > 0) out.push("Locked pay goes to a time-locked script address that carries the DRep's own stake key. The DRep can still spend other ADA it would have kept.");
    if (s.hard_cap) out.push("Capping voting power changes ratification rules: needs a hard fork, and a change to the Constitution, which gives a DRep the voting power delegated to it.");
    if (s.fee_ada > 0) out.push("Today every governance action deposit is returned: keeping part of it as a fee changes the ledger's rules and needs a hard fork.");
    return out;
  }

  // The facts static.analyse gives for one rule. `accounts` is needed only when the rule
  // pays delegators; without it the delegator facts are null.
  // Today's pace of closing actions, less those a fee puts off (model.proposals_made).
  const actions = (s, t) => t.actions * 0.5 ** ((s.fee_ada || 0) / t.fee_halving);

  function analyse(s, t, accounts, options = {}) {
    const r = { ...t, actions: actions(s, t) };
    const power = s.hard_cap ? r.power.map((v, i) => Math.min(v, s.pledge_leverage * r.pledge[i])) : r.power;
    const row = {
      ...diagnosticDefaults(),
      reference_spend_ada: 0, annual_budget_ceiling_ada: 0, annual_snapshot_cost_ada: 0,
      incumbent_cash_gain_share: null, operator_cash_gain_share: null, self_move_cash_gain_share: null, self_shed_cash_gain_share: null,
      paid_dreps: 0, max_award: null, top10_award_share: null, power_kept: sum(power) / sum(r.power),
      newcomer_capture: 0, newcomer_extra: 0, newcomer_identities: null, incumbent_extra: 0, incumbent_rank: null,
      split_gain: 0, paid_delegators: null, fee_share: 0,
    };
    if (!isPaid(s)) return row;
    // Scheme.income: a fee per action is counted at that pace.
    const pot = s.budget_ada / t.epochs + (s.fee_ada || 0) * r.actions;
    const [award, yields] = allocate(s, r, pot);
    const paid = [...award].filter((v) => v > 0);
    const split = options.splits !== false;
    const [best, identities, single] = split ? newcomerSplit(s, r, pot, t) : [0, null, 0];
    const diagnostics = split ? incumbentDiagnostics(s, r, pot, t.deposit) : {};
    Object.assign(row, diagnostics);
    const extra = diagnostics.incumbent_extra || 0;
    Object.assign(row, {
      paid_dreps: paid.length,
      max_award: paid.length ? Math.max(...paid) : 0,
      top10_award_share: sum([...award].sort((a, b) => b - a).slice(0, 10)) / Math.max(sum(award), 1e-9),
      newcomer_capture: best, newcomer_identities: identities, newcomer_extra: best - single,
      incumbent_extra: extra,
      split_gain: Math.max(best - single, extra), splits_computed: split,
      reference_spend_ada: sum(award.map((v, i) => v + yields[i] * r.power[i])),
      annual_budget_ceiling_ada: pot * ROUNDS_PER_YEAR,
      annual_snapshot_cost_ada: sum(award.map((v, i) => v + yields[i] * r.power[i])) * ROUNDS_PER_YEAR,
      fee_share: (s.fee_ada || 0) * r.actions / pot,
    });
    if (split && row.reference_spend_ada > 0) for (const k of ["incumbent", "operator", "self_move", "self_shed"]) row[k + "_cash_gain_share"] = row[k + "_cash_gain_ada"] / row.reference_spend_ada;
    if (s.delegator_share > 0 && accounts) row.paid_delegators = paidDelegators(yields, accounts);
    else if (!(s.delegator_share > 0)) row.paid_delegators = 0;
    return row;
  }

  // The rule in plain words: a line-by-line port of designs.sentence, which
  // tests/test_designs.py keeps equal. `s` holds every setting.
  const g6 = (x) => String(+Number(x).toPrecision(6));
  const wPct = (x) => g6(Math.round(x * 10000) / 100) + "%";
  const wAda = (x) => (x >= 1e6 ? g6(x / 1e6) + "M" : x >= 1e3 ? g6(x / 1e3) + "k" : g6(x)) + " ADA";
  const wTimes = (x) => (x === 1 ? "" : x === 2 ? "twice " : g6(x) + " times ");
  const capped = (v) => v !== null && v !== undefined && Number.isFinite(v);
  function wSize(s, pledge = true) {
    let what = s.basis === "delegators" ? "the number of delegators" : "voting power";
    if (s.basis === "power") {
      const limits = [];
      if (s.pledge_leverage && pledge) limits.push(`up to ${wTimes(s.pledge_leverage)}each DRep's pledge`);
      if (capped(s.cap_ada)) limits.push(`up to ${wAda(s.cap_ada)}`);
      if (limits.length) what += " counted " + limits.join(" and ");
    }
    return what;
  }
  const wBy = (alpha, size) => (alpha === 0 ? "equally" : alpha === 1 ? `by ${size}` : alpha === 0.5 ? `by the square root of ${size}` : `by ${size} to the power ${g6(alpha)}`);
  function sentence(s, period = "a year") {
    if (!(s.budget_ada > 0 || s.fee_ada > 0)) return "Pays nothing.";
    const money = s.budget_ada ? [`${wAda(s.budget_ada)} ${period}`] : [];
    if (s.fee_ada) money.push(`a ${wAda(s.fee_ada)} fee kept from each governance action that closes`);
    const out = ["Pays " + money.join(" plus ") + "."];
    const votes = s.activity_gate ? `voted on at least ${wPct(s.activity_gate)} of recent actions` : "vote";
    const needs = [];
    if (s.min_power_ada) needs.push(`${wAda(s.min_power_ada)} of voting power`);
    if (s.min_share) needs.push(`${wPct(s.min_share)} of all DRep voting power`);
    if (s.min_delegators) needs.push(`${s.min_delegators} delegators`);
    if (s.min_pledge_ada) needs.push(`${wAda(s.min_pledge_ada)} of pledge`);
    out.push(needs.length ? `DReps qualify if they ${votes} and have at least ${needs.join(" and ")}.` : `DReps that ${votes} qualify.`);
    if (s.base_per_vote_ada) {
      const who = s.base_n_pay ? `the ${s.base_n_pay} largest of them get` : "each of them gets";
      const most = s.base_max_share < 1 ? `, from at most ${wPct(s.base_max_share)} of the money` : "";
      out.push(`First, ${who} ${wAda(s.base_per_vote_ada)} a vote${most}.`, "What is left is paid as follows.");
    }
    const ranks = [];
    if (s.skip_share) ranks.push(`The largest DReps that together hold up to ${wPct(s.skip_share)} of voting power`);
    else if (s.k_exclude) ranks.push(`The ${s.k_exclude} largest DReps`);
    if (ranks.length) {
      ranks[0] += s.top_weight ? ` are paid at ${wPct(s.top_weight)} of the rate` : " are not paid";
      if (s.min_paid > s.k_exclude) ranks[0] += `, but at least ${s.min_paid} DReps are paid`;
    }
    if (s.n_pay) {
      ranks.push(ranks.length ? `of the others, only the ${s.n_pay} largest are paid` : `Only the ${s.n_pay} largest of them are paid`);
      if (s.roll_down) ranks[ranks.length - 1] += ", a place passing down whenever a DRep above does not vote";
    }
    if (ranks.length) out.push(ranks.join("; ") + ".");
    const reps = s.delegator_share ? `${wPct(1 - s.delegator_share)} goes to DReps` : "All of it goes to DReps";
    let how = "split " + wBy(s.alpha, wSize(s));
    const pots = s.equal_share ? [`${wPct(s.equal_share)} of it split equally`] : [];
    if (s.power_share) {
      const plain = wBy(s.alpha, wSize(s, false));
      pots.push(`${wPct(s.power_share)} ` + (pots.length ? plain : `of it split ${plain}`));
    }
    if (pots.length) how = pots.join(", ") + ` and the rest ${wBy(s.alpha, wSize(s))}`;
    const extras = [];
    if (s.rationale_bonus) extras.push(`a vote with a published rationale counting ${g6(1 + s.rationale_bonus)} times`);
    if (s.per_vote_ada) extras.push(`at most ${wAda(s.per_vote_ada)} a vote`);
    if (s.max_award_share) {
      let cap = `no DRep getting more than ${wPct(s.max_award_share)} of it`;
      if (s.redistribute_cap) cap += " (excess shared among the rest)";
      extras.push(cap);
    }
    out.push(`${reps}, ${how}` + extras.map((x) => ", " + x).join("") + ".");
    if (s.delegator_share) {
      if (s.delegator_mode === "flat") how = "at the same yield per ADA through every paid DRep";
      else if (s.delegator_mode === "passthrough") how = "through each paid DRep in proportion to its own pay";
      else if (s.delegator_alpha === s.alpha && s.basis === "power" && !s.equal_share && !s.power_share) how = "split across the paid DReps the same way";
      else how = "split across the paid DReps " + wBy(s.delegator_alpha, wSize({ ...s, basis: "power" }));
      let line = `${wPct(s.delegator_share)} goes to their delegators, ${how}`;
      if (s.delegator_k_exclude) line += `, but not through the ${s.delegator_k_exclude} largest`;
      if (s.delegator_yield_cap && s.delegator_mode !== "flat") line += `, no DRep's delegators earning more than ${g6(s.delegator_yield_cap)} times the even yield`;
      out.push(line + ".");
    }
    if (s.pledge_rate) out.push(`Each round pays at most ${wPct(s.pledge_rate)} a year of the pledge behind paid votes; the rest is not spent.`);
    if (s.pledge_pot_rate) out.push(`The part split by pledge pays at most ${wPct(s.pledge_pot_rate)} a year of the pledge behind paid votes; what it does not pay is not spent.`);
    const readsPledge = s.pledge_leverage > 0 || s.min_pledge_ada > 0 || s.pledge_rate > 0;
    if (readsPledge && s.pledge_hold_epochs) out.push(`Pledge counts once held for ${s.pledge_hold_epochs} epochs.`);
    if (s.lock_above_ada) out.push(`A DRep with more than ${wAda(s.lock_above_ada)} of voting power gets its pay locked as its own pledge until the programme ends.`);
    if (s.hard_cap) out.push(`Voting power itself is capped at ${wTimes(s.pledge_leverage)}pledge.`);
    return out.join(" ");
  }

  return { weights, allocate, analyse, notes, sentence, actions, normalized, fixedPayError, powerPot, pledgePot, basePot };
})();
if (typeof module !== "undefined") module.exports = Checks;

// The proposal page starts this same file as a worker for requested exhaustive checks.
if (typeof WorkerGlobalScope !== "undefined" && self instanceof WorkerGlobalScope) {
  self.onmessage = ({ data }) => {
    try { self.postMessage({ id: data.id, checks: Checks.analyse(data.scheme, data.today, data.accounts) }); }
    catch (error) { self.postMessage({ id: data.id, error: error.message }); }
  };
}
