// Net benefit in ADA a year, recomputed in the browser when a visitor changes what an
// improvement is worth: a line-by-line port of ranking.py. tests/test_ranking.py runs both
// on the same numbers and requires the same answers, so change the two together.
// A design d is { m: mean change per scenario over the programme [gains..., cost], c:
// covariance of those means (upper triangle, row by row), s: share of the budget one actor
// gains by splitting, t: share of its pay from the treasury, and, where it was run over the
// first six months, p and pc: the same for that run with the score's reactions }.
// treasury: what an ADA from the treasury counts as; an ADA from a proposer fee counts as one.
// rule: { score: scenario the score is read in, floor: scenario of the floor, share: the most
// of its cost a design may lose there }.
const Ranking = (() => {
  // ADA of cost one ADA paid out counts as: `treasury` for the treasury's share, one for a fee's
  const costWeight = (d, treasury) => 1 + (treasury - 1) * (d.t ?? 1);
  // what one unit of each column is worth: the gains at k times their value, then cost
  const weights = (d, value, loss, k = 1, treasury = 1) => [...value.map((v) => k * v), -costWeight(d, treasury) * (1 + loss * d.s)];

  // element (i, j) of a symmetric n x n matrix stored as its upper triangle, row by row
  const at = (c, n, i, j) => {
    if (i > j) [i, j] = [j, i];
    return c[i * n - (i * (i - 1)) / 2 + (j - i)];
  };

  // net benefit in each scenario, and the 95% half-interval of each
  function score(d, value, loss, k = 1, m = d.m, c = d.c, treasury = 1) {
    const g = weights(d, value, loss, k, treasury), S = m.length, n = g.length;
    const by = m.map((row) => row.reduce((t, x, j) => t + x * g[j], 0));
    const half = by.map((_, s) => {
      let v = 0;
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) v += g[i] * g[j] * at(c, S * n, s * n + i, s * n + j);
      return 1.96 * Math.sqrt(Math.max(v, 0));
    });
    return { by, half };
  }

  const inside = (by, cost, rule) => by[rule.floor] >= -rule.share * cost[rule.floor];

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
    return Array.from({ length: n }, () => [0, 0, 0, 0].map(() => 1 - shake + 2 * shake * next()));
  }

  // Every design ranked, paying nothing (name null) as a row at zero: first those inside the
  // floor, by net benefit in the score's scenario, then those outside it.
  // floor: inside the floor. short, shortCi: net benefit over the first six months, if run.
  // behind: the most it falls short of the best design in any one scenario.
  // worthFrom: the share of the stated values at which its gains pay for its cost.
  // first: how often it ranks first when every value moves by up to `shake` either way.
  // The floor counts every ADA as one, whoever pays.
  function table(designs, value, loss, shake, rule, treasury = 1, n = 2000) {
    const names = Object.keys(designs);
    const rows = names.map((name) => {
      const d = designs[name], { by, half } = score(d, value, loss, 1, d.m, d.c, treasury);
      const row = { name, by, score: by[rule.score], ci: half[rule.score], short: null, shortCi: null };
      row.floor = inside(score(d, value, loss).by, d.m.map((r) => r[3]), rule);
      if (d.p) {
        const p = score(d, value, loss, 1, [d.p], d.pc, treasury);
        row.short = p.by[0];
        row.shortCi = p.half[0];
      }
      return row;
    });
    const S = names.length ? designs[names[0]].m.length : 3;
    rows.push({ name: null, by: new Array(S).fill(0), score: 0, ci: 0, floor: true, short: 0, shortCi: 0 });
    const best = [...Array(S).keys()].map((s) => Math.max(...rows.map((r) => r.by[s])));
    const means = [...names.map((nm) => designs[nm].m), [...Array(S)].map(() => [0, 0, 0, 0])];
    const split = [...names.map((nm) => designs[nm].s), 0];
    const weight = [...names.map((nm) => costWeight(designs[nm], treasury)), 1];
    const first = new Array(rows.length).fill(0);
    for (const f of draws(n, shake)) {
      let top = 0, topScore = -Infinity;
      means.forEach((m, i) => {
        const gains = m.map((a) => a[0] * value[0] * f[0] + a[1] * value[1] * f[1] + a[2] * value[2] * f[2]);
        const spent = m.map((a) => a[3] * (1 + loss * split[i] * f[3]));
        const by = gains.map((g, s) => g - weight[i] * spent[s]);
        if (inside(gains.map((g, s) => g - spent[s]), m.map((a) => a[3]), rule) && by[rule.score] > topScore) { topScore = by[rule.score]; top = i; }
      });
      first[top]++;
    }
    rows.forEach((r, i) => {
      const a = means[i][rule.score], gains = a[0] * value[0] + a[1] * value[1] + a[2] * value[2];
      r.behind = Math.max(...r.by.map((v, s) => best[s] - v));
      r.worthFrom = r.name === null ? null : gains > 0 ? (weight[i] * a[3] * (1 + loss * split[i])) / gains : Infinity;
      r.first = first[i] / n;
    });
    // equal scores (two rules that pay the same) are put in order of name, as in ranking.py
    const key = (r) => r.name ?? "";
    return rows.sort((p, q) => (q.floor - p.floor) || (q.score - p.score) || (key(p) < key(q) ? -1 : key(p) > key(q) ? 1 : 0));
  }

  return { score, table, costWeight };
})();
if (typeof module !== "undefined") module.exports = Ranking;
