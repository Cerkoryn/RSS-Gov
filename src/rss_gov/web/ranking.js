// Net benefit in ADA a year, recomputed in the browser when a visitor changes what an
// improvement is worth: a line-by-line port of ranking.py. tests/test_ranking.py runs both
// on the same numbers and requires the same answers, so change the two together.
// A design d is { m: mean change per scenario over the programme [gains..., Treasury cost, all
// that is paid], c: covariance of those means in each scenario (upper triangle, row by row), s:
// share of the pay one actor gains by splitting, f: what the governance actions its fee puts off
// are worth, ADA a year, and, where it was run over the first six months, p and pc: the same for
// that run with the score's reactions; and, for a design that locks pay, lock: its m and c with a
// lock that holds and one that fails (ranking.lock_inputs) }.
// Cost is what the Treasury pays. The split penalty uses the full payout.
// rule: { score: scenario the score is read in, floor: scenario of the floor, share: the most
// of its Treasury cost a design may lose there }.
const Ranking = (() => {
  // what one unit of each column is worth: the gains at k times their value, then the Treasury's
  // cost, then all that is paid, of which splitting could take a share
  const weights = (d, value, loss, k = 1) => [...value.map((v) => k * v), -1, -loss * d.s];

  // element (i, j) of a symmetric n x n matrix stored as its upper triangle, row by row
  const at = (c, n, i, j) => {
    if (i > j) [i, j] = [j, i];
    return c[i * n - (i * (i - 1)) / 2 + (j - i)];
  };

  // net benefit in each scenario, and the 95% half-interval of each
  function score(d, value, loss, k = 1, m = d.m, c = d.c) {
    const g = weights(d, value, loss, k), n = g.length;
    const by = m.map((row) => row.reduce((t, x, j) => t + x * g[j], 0) - (d.f ?? 0));
    const half = by.map((_, s) => {
      let v = 0;
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) v += g[i] * g[j] * at(c[s], n, i, j);
      return 1.96 * Math.sqrt(Math.max(v, 0));
    });
    return { by, half };
  }

  // Signed plain-ADA distance to the warning line on each seed, including cost covariance.
  function floorMargin(d, value, loss, rule) {
    const g = weights(d, value, loss), n = g.length, s = rule.floor;
    g[value.length] += rule.share; // the Treasury's cost
    const margin = d.m[s].reduce((sum, x, i) => sum + x * g[i], 0) - (d.f ?? 0);
    let variance = 0;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) variance += g[i] * g[j] * at(d.c[s], n, i, j);
    const half = 1.96 * Math.sqrt(Math.max(variance, 0));
    return { floorMargin: margin, floorCi: half, floorState: margin + half < 0 ? "below" : margin - half > 0 ? "above" : "overlap" };
  }

  // the same random draws every time, so the shares do not flicker as the page redraws
  function draws(n, shake, seed = 1) {
    let a = seed >>> 0;
    const next = () => {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    return Array.from({ length: n }, () => [0, 0, 0, 0, 0].map(() => 1 - shake + 2 * shake * next()));
  }

  // Every design ranked by net benefit in the score's scenario, paying nothing (name null) as
  // a row at zero.
  // floorState: below, overlap or above the warning line at floorMargin ± floorCi (plain ADA).
  // floor: legacy point-estimate check. short, shortCi: net benefit over the first six months, if run.
  // lock: for a design that locks pay, net benefit { by, half } if the lock holds or fails.
  // behind: the most it falls short of the best design in any one scenario.
  // worthFrom: the share of the stated values at which its gains pay for its cost.
  // first: how often it ranks first when every value, the loss and f move by up to `shake` either
  // way, each by itself.
  function table(designs, value, loss, shake, rule, n = 2000) {
    const names = Object.keys(designs).sort();
    const rows = names.map((name) => {
      const d = designs[name], { by, half } = score(d, value, loss);
      const row = { name, by, score: by[rule.score], ci: half[rule.score], short: null, shortCi: null };
      Object.assign(row, floorMargin(d, value, loss, rule));
      row.floor = row.floorMargin >= 0; // legacy point estimate; warnings use floorState
      if (d.p) {
        const p = score(d, value, loss, 1, [d.p], d.pc);
        row.short = p.by[0];
        row.shortCi = p.half[0];
      }
      if (d.lock) row.lock = score(d, value, loss, 1, d.lock.m, d.lock.c);
      return row;
    });
    const S = names.length ? designs[names[0]].m.length : 3;
    rows.push({ name: null, by: new Array(S).fill(0), score: 0, ci: 0, floor: true, floorState: "above", floorMargin: 0, floorCi: 0, short: 0, shortCi: 0 });
    const best = [...Array(S).keys()].map((s) => Math.max(...rows.map((r) => r.by[s])));
    const means = [...names.map((nm) => designs[nm].m), [...Array(S)].map(() => [0, 0, 0, 0, 0])];
    const split = [...names.map((nm) => designs[nm].s), 0];
    const forgone = [...names.map((nm) => designs[nm].f ?? 0), 0];
    const first = new Array(rows.length).fill(0);
    for (const f of draws(n, shake)) {
      let top = 0, topScore = -Infinity;
      means.forEach((m, i) => {
        const a = m[rule.score];
        const gains = a[0] * value[0] * f[0] + a[1] * value[1] * f[1] + a[2] * value[2] * f[2];
        const net = gains - (a[3] + loss * a[4] * split[i] * f[3] + forgone[i] * f[4]);
        if (net > topScore) { topScore = net; top = i; }
      });
      first[top]++;
    }
    rows.forEach((r, i) => {
      const a = means[i][rule.score], gains = a[0] * value[0] + a[1] * value[1] + a[2] * value[2];
      r.behind = Math.max(...r.by.map((v, s) => best[s] - v));
      r.worthFrom = r.name === null ? null : gains > 0 ? (a[3] + loss * a[4] * split[i] + forgone[i]) / gains : Infinity;
      r.first = first[i] / n;
    });
    // equal scores (two rules that pay the same) are put in order of name, as in ranking.py
    const key = (r) => r.name ?? "";
    rows.sort((p, q) => (q.score - p.score) || (key(p) < key(q) ? -1 : key(p) > key(q) ? 1 : 0));
    return rows;
  }

  // The last row contains the within-seed difference. Its covariance includes
  // correlation between the two simulations, even when both levels are noisy. Both put off the
  // same actions, so that cost is not in the difference.
  function outreach(designs, value, loss) {
    const rows = [];
    for (const [name, d] of Object.entries(designs)) {
      const p = d.outreach;
      if (!p || !p.m.flat().every(Number.isFinite)) continue;
      const { by, half } = score(d, value, loss, 1, p.m, p.c);
      by[2] += d.f ?? 0;
      rows.push({ name, by, n: p.n, rank: [],
        half: half.map((h, i) => p.n > 1 && p.c[i].every(Number.isFinite) ? h : null) });
    }
    for (const i of [0, 1]) {
      rows.sort((a, b) => b.by[i] - a.by[i] || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0));
      rows.forEach((r, j) => { r.rank[i] = j + 1; });
    }
    return Object.fromEntries(rows.map((r) => [r.name, r]));
  }

  return { score, table, floorMargin, outreach };
})();
if (typeof module !== "undefined") module.exports = Ranking;
