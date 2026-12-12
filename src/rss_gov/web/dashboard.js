// The results page. Every number comes from data.js (window.RSS), written by `rss-gov site`.
const NET = D.ranking;
const DES = D.designs;
const BY = Object.fromEntries(DES.map((s) => [s.name, s]));
const IX = Object.fromEntries(D.axes.map((a, i) => [a.name, i]));
const state = {
  scenario: "central", view: "frontier", selected: null, focusRow: null,
  find: "", kinds: { grid: true, idea: true, proposal: true }, budget: "all", best: false,
  rank: { pos: [0, 0, 0, 0], treasury: D.ranking.treasury, page: 0, per: 25, sig: "" }, // pos: the weight sliders
  cmp: { sort: "net", dir: 1, page: 0, per: 25, sig: "" }, measureAs: "chart",
  heat: "participation", heatv: { sort: null, dir: 1, page: 0, per: 25, sig: "" }, tab: "assumptions",
};
const YEAR = D.meta.epochs_per_year / D.meta.epochs; // programmes per year
const MONTHS = (epochs) => Math.round((epochs * 12) / D.meta.epochs_per_year);
const full = (s) => ({ ...D.form.defaults, ...s.scheme });
const seedCount = (scenario) => D.meta.scenario_seeds[scenario];
const seedSchedule = () => D.meta.scenarios.map((sc) => `${num(seedCount(sc), 0)} ${SCEN_SHORT[sc].toLowerCase()}`).join(", ");
const WARNING = { below: "Large loss with a weak response", overlap: "Weak-loss uncertain", above: "Above weak-loss line" };
function warningText(r) {
  return `${WARNING[r.floorState]}. Plain-ADA margin to the loss line: ${signed(r.floorMargin)} ±${ada(r.floorCi)} ADA a year (95% Monte Carlo interval). ` +
    `Margin = weak net benefit in plain ADA + ${pct(NET.floor.cost_share)} of plain cost; negative means a loss exceeding that share. Includes paired gain/cost covariance. The treasury premium applies to the displayed weak score, not this margin.`;
}
function captureContext(s) {
  const f = s.facts;
  const tests = D.meta.stress.filter((t) => t.whale && t.base === NET.score_scenario && Number.isFinite(s.results[t.name]?.take));
  const gross = tests.length ? Math.max(...tests.map((t) => s.results[t.name].take)) : null;
  return { gross, top: f.top10_award_share, extra: NET.designs[s.name].s };
}
function captureText(s) {
  const c = captureContext(s);
  return [`DRep top ten: ${c.top == null ? "–" : pct(c.top)}`, `Newcomer stress: ${c.gross == null ? "–" : pct(c.gross)}`, `Extra split: ${pct(c.extra)}`].join(" · ");
}

// ---------- a design in words ----------
// A grid rule's name says its blocks: by_pledge_skip30_d80_not70_L2; `pays` says its L.
const GRID = /^(equally|by_power|by_pledge)(?:_skip(\d+))?(?:_next(\d+))?(?:_d(\d+)(?:_not(\d+))?)?(?:_L[\d_]+)?$/;
const SPLIT_WORDS = { equally: "Equal pay", by_power: "By voting power", by_pledge: "By pledge-backed power" };
function title(s, brief = false) {
  if (s.kind === "idea") return s.idea;
  const m = s.kind === "grid" && GRID.exec(s.rule);
  if (!m) return pretty(s.rule).replace(/^Issue (\d+)$/, "Proposal #$1");
  const the = brief ? "" : "the ";
  const parts = [SPLIT_WORDS[m[1]]];
  if (m[2]) parts.push(`skip ${the}${m[2]} largest`);
  if (m[3]) parts.push(`pay ${the}next ${m[3]}`);
  if (m[4]) parts.push(`${m[4]}% to delegators` + (m[5] ? ` not via ${the}${m[5]} largest` : ""));
  return parts.join(", ");
}
const leverage = ({ scheme: { pledge_leverage: L } }) => (L ? `, L = ${L.toLocaleString("en-US")}` : "");
const pays = (s) => (s.fee ? `${ada(s.fee)} ADA fee per action` : `${ada(s.budget)} ADA a year`) + leverage(s);
const paysShort = (s) => (s.fee ? `${ada(s.fee)} fee` : `${ada(s.budget)}/yr`) + leverage(s);
const wordsCache = new Map();
function words(s) {
  if (!wordsCache.has(s.name)) wordsCache.set(s.name, Checks.sentence(full(s), D.meta.period));
  return wordsCache.get(s.name);
}

// ---------- net benefit: ADA a year, at values anyone can change ----------
const signed = (v) => (v > 0.5 ? "+" : v < -0.5 ? "−" : "") + ada(Math.abs(v));
const LOW = -3, HIGH = 3;
const weight = (p) => (p <= LOW ? 0 : 2 ** p);
const weightText = (p) => (p <= LOW ? "left out" : Math.abs(p) < 0.01 ? "starting weight" : `${num(weight(p), weight(p) < 1 ? 2 : 1)}× weight`);
const netValue = () => NET.value.map((v, i) => v * weight(state.rank.pos[i]));
const netLoss = () => NET.sybil_loss * weight(state.rank.pos[3]);
// ADA of cost one ADA paid out counts as: the treasury's share at the slider, a fee's as one
const costWeight = (name) => Ranking.costWeight(NET.designs[name], state.rank.treasury);
// Every design ranked among all of them at the current weights; filters only hide rows.
// Paying nothing is the row named null and has no rank of its own.
const allCache = { key: null, rows: null, by: null };
function ranked() {
  const value = netValue(), key = value.join(",") + "#" + netLoss() + "#" + state.rank.treasury;
  if (allCache.key !== key) {
    const rows = Ranking.table(NET.designs, value, netLoss(), NET.shake, NET.rule, state.rank.treasury);
    allCache.key = key;
    allCache.rows = rows;
    allCache.outreach = Ranking.outreach(NET.designs, value, netLoss(), state.rank.treasury);
    allCache.by = Object.fromEntries(rows.filter((r) => r.name !== null).map((r, i) => [r.name, { ...r, rank: i + 1 }]));
  }
  return allCache;
}
// Net benefit of a design in one scenario: what its gains are worth, minus its cost and what
// splitting could take. The ranked scenarios are read on as few seeds as what they are compared
// with, a reaction alone or a stress test, so that the luck is the same; the ranking reads every seed.
function netIn(s, scen, seeds = D.meta.check_seeds) {
  const r = s.results[scen];
  if (!r) return null;
  const d = s.few[seeds][scen] || [...NET.gains, "annual_cost_ada"].map((a) => r.d[IX[a]]);
  const gains = netValue().reduce((t, v, i) => t + v * d[i], 0);
  return gains - costWeight(s.name) * d[3] * (1 + netLoss() * NET.designs[s.name].s);
}
// What a design's gains are worth, and what it costs, a year: net benefit = k × gains − cost.
function netParts(r) {
  if (r.name === null) return { gains: 0, cost: 0 };
  const d = NET.designs[r.name];
  const cost = costWeight(r.name) * d.m[NET.rule.score][3] * (1 + netLoss() * d.s);
  return { gains: r.score + cost, cost };
}

// ---------- matched outreach comparison ----------
const reachView = { page: 0, per: 25, sig: "" };
const reachLabels = ["With paid outreach", "Without paid outreach", "Paired change"];
function millions(v) {
  return (v >= 5000 ? "+" : "") + num(v / 1e6, 2);
}
function estimate(v, ci) {
  return millions(v) + (ci == null ? " (interval unavailable)" : " ± " + num(ci / 1e6, 2));
}
function outreach() {
  const rows = Object.values(ranked().outreach);
  $("#outreach").hidden = !rows.length;
  if (!rows.length) return;
  const host = $("#outreach-leaders");
  host.textContent = "";
  for (const i of [0, 1]) {
    const r = rows.find((q) => q.rank[i] === 1), s = BY[r.name];
    const b = h("button", { className: "reach-lead", type: "button" }, host);
    h("span", { className: "small" }, b, reachLabels[i]);
    h("strong", {}, b, title(s, true) + " · " + paysShort(s));
    h("span", { className: "reach-value" }, b, estimate(r.by[i], r.half[i]) + "M ADA/yr");
    b.addEventListener("click", () => openDesign(s.name));
  }
  const common = rows.filter((r) => r.rank.every((k) => k <= 10)).length;
  $("#outreach-note").textContent = `Highest estimated scores across all paid designs on the same ${rows[0].n} seeds. ${common} of the top ${Math.min(10, rows.length)} appear in both groups. ± shows a 95% interval for simulation noise only. The Net benefit view uses ${seedCount(NET.score_scenario)} seeds.`;
  if ($("#outreach-expand").open) outreachTable();
}
function outreachTable() {
  const by = ranked().by, order = $("#outreach-sort").value;
  const q = $("#outreach-find").value.trim().toLowerCase();
  const rows = Object.values(ranked().outreach).filter((r) => {
    const s = BY[r.name];
    if (q) return [title(s), s.name, words(s)].join(" ").toLowerCase().includes(q);
    return $("#outreach-set").value === "all" || Math.min(...r.rank) <= 10;
  });
  const sortKey = (r) => {
    switch (order) {
      case "on": return r.rank[0];
      case "off": return r.rank[1];
      case "delta": return -r.by[2];
      case "drop": return r.by[2];
      case "default": return by[r.name].rank;
      default: return Math.min(...r.rank);
    }
  };
  rows.sort((a, b) => sortKey(a) - sortKey(b) || a.name.localeCompare(b.name));
  const list = page(rows, reachView, state.focusRow), host = $("#outreach-table");
  $("#outreach-count").textContent = shown(reachView, list.length, rows.length);
  pager($("#outreach-pager"), rows.length, reachView, outreachTable, $("#outreach-expand"));
  host.textContent = "";
  if (!list.length) { h("p", { className: "empty" }, host, "No design matches this search."); return; }
  const table = h("table", { className: "compare reach" }, host);
  const head = h("tr", {}, h("thead", {}, table));
  const n = list[0].n;
  const labels = [`With · ${n} seeds`, `Without · ${n} seeds`, `Change · ${n} pairs`, `Default · ${seedCount(NET.score_scenario)} seeds`];
  h("th", {}, head, "Design and funding");
  for (const label of labels) h("th", { className: "num" }, head, label);
  const body = h("tbody", {}, table);
  for (const r of list) {
    const s = BY[r.name], def = by[r.name];
    const tr = h("tr", { className: "pick" + (s.name === state.selected ? " sel" : "") }, body);
    pick(tr, s.name);
    const td = h("td", { className: "design" }, tr, title(s));
    h("div", { className: "small" }, td, paysShort(s) + (s.fork ? " · requires a ledger change" : ""));
    labels.forEach((label, i) => {
      const rank = i === 3 ? def.rank : r.rank[i];
      const cell = h("td", { className: "num", "data-label": label }, tr,
        i === 3 ? estimate(def.score, def.ci) : estimate(r.by[i], r.half[i]));
      if (rank) h("div", { className: "small" }, cell, "Rank " + rank);
    });
  }
}

// ---------- which designs are shown ----------
function visible() {
  const q = state.find.trim().toLowerCase();
  let list = DES.filter((s) => state.kinds[s.kind]
    && (state.budget === "all" || (state.budget === "fee" ? s.fee > 0 : !s.fee && s.budget === +state.budget)));
  if (q) list = list.filter((s) => [title(s), s.rule, s.name, words(s)].join(" ").toLowerCase().includes(q));
  if (state.best) {
    const by = ranked().by, best = new Map();
    for (const s of list) { const b = best.get(s.rule); if (!b || by[s.name].rank < by[b.name].rank) best.set(s.rule, s); }
    list = list.filter((s) => best.get(s.rule) === s);
  }
  return list;
}
// Long lists show one page at a time. v = { page, per, sig }: a new order or a new set of
// rows goes back to page 1; `focus` names a design whose page to show instead.
function page(list, v, focus) {
  const sig = list.map((s) => s.name).join("|");
  if (sig !== v.sig) { v.sig = sig; v.page = 0; }
  const i = focus ? list.findIndex((s) => s.name === focus) : -1;
  if (i >= 0 && v.per) v.page = Math.floor(i / v.per);
  const pages = v.per ? Math.max(1, Math.ceil(list.length / v.per)) : 1;
  v.page = Math.min(v.page, pages - 1);
  return v.per ? list.slice(v.page * v.per, (v.page + 1) * v.per) : list;
}
const shown = (v, n, total) => (total > n ? `${v.page * v.per + 1}–${v.page * v.per + n} of ${total} designs` : `${total} design${total === 1 ? "" : "s"}`);
function pager(host, total, v, redraw, anchor) {
  host.textContent = "";
  if (!total) return;
  const per = v.per, pages = per ? Math.ceil(total / per) : 1;
  const nav = h("nav", { className: "pages", "aria-label": "Pages of designs" }, host);
  const go = (p) => { v.page = p; redraw(); anchor.scrollIntoView({ behavior: "smooth", block: "start" }); };
  const btn = (label, p, opts = {}) => {
    const b = h("button", { type: "button", className: "pg" + (opts.wide ? " wide" : ""), "aria-label": opts.aria || `Page ${p + 1}` }, nav, label);
    if (opts.current) b.setAttribute("aria-current", "page");
    if (p < 0 || p >= pages || opts.current) b.disabled = true;
    else b.addEventListener("click", () => go(p));
  };
  if (pages > 1) {
    btn("‹ Previous", v.page - 1, { wide: true, aria: "Previous page" });
    let prev = -1; // first, last and the pages around the current one
    for (let p = 0; p < pages; p++) {
      if (p !== 0 && p !== pages - 1 && Math.abs(p - v.page) > 1) continue;
      if (p - prev > 1) h("span", { className: "gap", "aria-hidden": "true" }, nav, "…");
      btn(String(p + 1), p, { current: p === v.page });
      prev = p;
    }
    btn("Next ›", v.page + 1, { wide: true, aria: "Next page" });
  }
  const size = h("label", { className: "control-group per" }, host);
  h("span", { className: "label" }, size, "Designs per page");
  const sel = h("select", {}, size);
  for (const n of [10, 25, 50, 100]) {
    const o = h("option", { value: String(n) }, sel, String(n));
    if (n === per) o.selected = true;
  }
  sel.addEventListener("change", () => {
    const first = v.page * v.per;
    v.per = Number(sel.value);
    v.page = Math.floor(first / v.per);
    redraw();
  });
}
// A sortable column heading: the first click gives the natural order, the next reverses it.
const sortHint = (key, dir) => (key === "name" ? ["A to Z", "Z to A"] : ["best first", "worst first"])[dir > 0 ? 0 : 1];
function sortHeading(th, label, key, v, onSort, ascending) {
  const on = v.sort === key;
  const b = h("button", { type: "button", className: "th-sort" + (on ? " on" : "") }, th, label);
  h("span", { className: "hint" }, b, on ? sortHint(key, v.dir) : "⇅");
  b.title = on ? `Sorted ${sortHint(key, v.dir)}. Click for ${sortHint(key, -v.dir)}.` : `Sort ${sortHint(key, 1)}`;
  b.addEventListener("click", () => onSort(key, on ? -v.dir : 1));
  if (on) th.setAttribute("aria-sort", (v.dir > 0) === ascending ? "ascending" : "descending");
}
// Use the higher precision paired means already exported for the ranking. The
// shorter display series can round different delivery costs to the same budget.
const netColumns = [...NET.gains, "annual_cost_ada"];
function val(s, axis, scen = state.scenario) {
  const index = D.meta.scenarios.indexOf(scen);
  if (index < 0) return s.results[scen]?.d[IX[axis]] ?? null;
  const data = NET.designs[s.name];
  return axis === "split_gain" ? data.s : data.m[index][netColumns.indexOf(axis)];
}
// How a design does on one axis over the three reactions: good, good-some, bad, bad-some or flat.
function tone(s, axis) {
  if (AX[axis].exact) return "flat";
  return { "▲": "good", "△": "good-some", "▼": "bad", "▽": "bad-some" }[s.marks[axis]] || "flat";
}
const SYM = { good: "▲", "good-some": "△", bad: "▼", "bad-some": "▽", flat: "●" };
const symbol = (s, axis, t = tone(s, axis)) => (AX[axis].exact ? "" : SYM[t]);
function pick(el2, name) {
  el2.tabIndex = 0;
  el2.addEventListener("click", () => openDesign(name));
  el2.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openDesign(name); } });
}

// ---------- opening a design ----------
let lastFocus = null;
function openDesign(name) {
  const s = BY[name];
  if (!s) return;
  state.selected = name;
  state.focusRow = name;
  try { history.replaceState(null, "", "#design=" + encodeURIComponent(name)); } catch (e) { /* file: URLs */ }
  hideTip();
  lastFocus = document.activeElement;
  document.body.classList.add("drawer-open");
  $("#drawer").setAttribute("aria-hidden", "false");
  renderAll();
  $("#drawer-close").focus({ preventScroll: true });
  $("#detail").scrollTop = 0;
}
function closeDrawer() {
  document.body.classList.remove("drawer-open");
  $("#drawer").setAttribute("aria-hidden", "true");
  try { history.replaceState(null, "", location.pathname + location.search); } catch (e) { /* file: URLs */ }
  state.selected = null;
  renderAll();
  if (lastFocus && document.contains(lastFocus)) lastFocus.focus({ preventScroll: true });
}

// ---------- hero and the five measures ----------
// A projected dot mesh, decorative and independent of the chart.
function wave() {
  const canvas = $("#wave"), ctx = canvas.getContext("2d");
  if (!ctx) return;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = getComputedStyle(canvas).color;
  for (let j = 0; j < 39; j++) {
    const v = j / 38;
    for (let i = 0; i < 118; i++) {
      const u = i / 117;
      const x = 1390 * u + 55 + 105 * (v - .5);
      const y = 285 + 145 * (v - .5) + 105 * Math.sin(u * 7.6 - v * 2.7 - 1)
        + 45 * Math.sin(15 * u + v * 3);
      ctx.globalAlpha = (.25 + .68 * v) * Math.sin(u * Math.PI) ** .7;
      ctx.beginPath();
      ctx.arc(x, y, 1.6 + 1.7 * v, 0, 2 * Math.PI);
      ctx.fill();
    }
  }
}

function hero() {
  const m = D.meta;
  const meta = $("#meta");
  const stat = (key, label, href) => {
    const item = h(href ? "a" : "span", href ? { href } : {}, meta);
    icon(key, item);
    item.append(label);
  };
  stat("designs", `${DES.length < m.listed ? DES.length + " of " + m.listed : DES.length} designs · ${new Set(DES.map(s => s.rule)).size} rules`);
  stat("epoch", "Epoch " + m.tip_epoch, "methods.html#data");
  if (m.method_version) stat("method", "Method " + m.method_version, "methods.html#phase-1");
  wave();
  addEventListener("themechange", wave);
  const misses = D.checks.filter((c) => Math.abs(c.latest.error) > c.tolerance);
  const verdict = m.validation_passed ? "Unpaid model within average limits" : "Unpaid model outside average limits";
  const recent = misses.map((c) => {
    const e = c.latest.error;
    const size = c.kind === "relative" ? pct(Math.abs(e), 2) : num(Math.abs(e) * 100, 2) + " percentage points";
    const label = c.metric.toLowerCase().replace("drep", "DRep");
    return `${label} ${size} ${e > 0 ? "high" : "low"}`;
  });
  const v = h("a", { className: "badge " + (m.validation_passed ? (misses.length ? "" : "good") : "bad"), href: "#deeper" }, $("#validation-status"),
    verdict + (recent.length ? " · latest " + recent.join(", ") : ""));
  v.addEventListener("click", () => { $("#diagnostics").open = true; setTab("model"); });
  if (!m.validation_passed) {
    h("div", { className: "warn" }, $("#banner"), "The model failed at least one check against history. Treat every result as provisional.");
  }
}
function measures() {
  const m = D.meta, t = D.today, b = D.baseline;
  const sim = (v) => `Simulated for the next ${MONTHS(m.epochs)} months with no rewards: ${v}. Every design is compared with this value.`;
  const snapshot = "Epoch " + m.tip_epoch;
  const budgets = m.budgets.map((x) => ada(x)).join(", ");
  const cards = {
    participation: ["Prior " + t.recent_epochs + " epochs", t.participation === null || t.participation === undefined ? "–" : pct(t.participation, 1),
      "of delegated ADA voted on a typical action",
      ["The share of all delegated ADA, always-abstain included, whose DRep voted on a governance action.", `Mainnet average over the ${t.participation_actions} actions that closed in the last ${t.recent_epochs} epochs.`, sim(pct(b.participation, 1))]],
    tau67: [snapshot, num(t.tau67, 0), "DReps hold over 67% of the power",
      [`The fewer DReps it takes to reach over 67%, the more concentrated power is. There are ${num(t.dreps, 0)} DReps with voting power.`, sim(num(b.tau67, 1) + " DReps")]],
    backing: [snapshot, pct(t.backing, 2), "of the ADA delegated to DReps is their own pledge",
      ["Skin in the game: DReps who pledge their own ADA bear the consequences of what they vote for.", "Pledge is estimated from accounts linked to each DRep on chain, such as the one that funded its registration.", sim(pct(b.backing, 2))]],
    annual_cost_ada: [snapshot, "0 ADA", "paid in governance rewards",
      [`Every rule is simulated at ${budgets} ADA a year, so no idea is judged at a budget that suits another.`, m.treasury ? `The treasury holds ${ada(m.treasury)} ADA.` : ""].filter(Boolean)],
    split_gain: [snapshot, "0%", "extra pay from splitting without rewards",
      ["A Sybil attack is one person posing as many DReps to collect more rewards.", "For each design this is computed on today’s DReps: the extra share of pay received by the DRep and accompanying delegators after splitting. It can exceed the operator’s own income gain.", "The net benefit counts what splitting could take as lost, on top of the cost."]],
  };
  const definition = {
    participation: "Count Yes, No and explicit Abstain votes. Include all delegated ADA in the denominator.",
    tau67: "Count the largest DReps first. One owner could control several identities.",
    backing: "Count only the portion of delegation covered by each DRep’s own ADA. Linked accounts give a provisional estimate.",
    annual_cost_ada: "Count actual payouts and delivery costs per year, whether funded by the treasury or proposer fees.",
    split_gain: "Take the largest extra share of all rewards a group gains in tested splits, including delegators who follow."
  };
  const host = $("#measures");
  for (const a of D.axes) {
    const [when, value, note, more] = cards[a.name] || ["", "", "", []];
    const card = h("div", { className: "measure" }, host);
    const row = h("div", { className: "title-row" }, card);
    h("h3", { className: "m-title" }, row, a.short);
    info(row, [{ value: a.question }, ...more], `About ${a.short}`);
    h("div", { className: "m-when" }, card, when);
    h("div", { className: "m-value" }, card, value);
    h("div", { className: "m-note" }, card, note);
    h("p", { className: "small" }, card, definition[a.name]);
    h("span", { className: "dir" }, card, a.better === "higher" ? "↑ more is better" : "↓ less is better");
  }
}

// ---------- filters ----------
function controls() {
  $("#weights").open = innerWidth > 1030;
  $("#diagnostics").addEventListener("toggle", renderTab);
  $("#sensitivity").addEventListener("toggle", () => {
    if ($("#sensitivity").open) rankChart(rankRows());
  });
  $("#outreach-expand").addEventListener("toggle", () => {
    if ($("#outreach-expand").open) outreachTable();
  });
  $("#outreach-find").addEventListener("input", () => {
    if ($("#outreach-find").value.trim()) $("#outreach-set").value = "all";
    outreachTable();
  });
  $("#outreach-set").addEventListener("change", () => {
    $("#outreach-find").value = "";
    outreachTable();
  });
  $("#outreach-sort").addEventListener("change", outreachTable);
  const find = $("#find");
  find.addEventListener("input", () => { state.find = find.value; renderAll(); });
  const kinds = $("#kinds");
  for (const k of Object.keys(KIND)) {
    const n = DES.filter((s) => s.kind === k).length;
    if (!n) continue;
    const b = h("button", { className: "toggle", type: "button", title: KIND[k].about }, kinds);
    b.style.setProperty("--kind", KIND[k].color);
    b.dataset.k = k;
    h("span", { className: "dot" }, b);
    b.appendChild(document.createTextNode(KIND[k].plural + " "));
    h("span", { className: "count" }, b, String(n));
    b.addEventListener("click", () => { state.kinds[k] = !state.kinds[k]; renderAll(); });
  }
  const budget = $("#budget");
  h("option", { value: "all" }, budget, "Every budget");
  for (const x of D.meta.budgets) h("option", { value: String(x) }, budget, `${ada(x)} ADA a year`);
  if (DES.some((s) => s.fee)) h("option", { value: "fee" }, budget, "Paid by a proposer fee");
  budget.addEventListener("change", () => { state.budget = budget.value; renderAll(); });
  $("#best-only").addEventListener("click", () => { state.best = !state.best; renderAll(); });
  for (const b of $("#view").children) b.addEventListener("click", () => { state.view = b.dataset.v; renderAll(); });
  for (const b of $("#measure-as").children) b.addEventListener("click", () => { state.measureAs = b.dataset.m; renderAll(); });
  const sort = $("#measure-sort");
  h("option", { value: "net" }, sort, "Rank");
  for (const a of D.axes) h("option", { value: a.name }, sort, a.short);
  h("option", { value: "name" }, sort, "Design name");
  sort.addEventListener("change", () => { state.cmp.sort = sort.value; state.cmp.dir = 1; renderAll(); });
  scoreLegend();
  const reaction = $("#scenario");
  for (const s of D.meta.scenarios) h("option", { value: s }, reaction, SCEN_SHORT[s] || s);
  reaction.value = state.scenario;
  reaction.onchange = () => { state.scenario = reaction.value; renderAll(); };
  $("#clear").onclick = () => {
    state.find = find.value = "";
    state.budget = budget.value = "all";
    state.best = false;
    for (const k of Object.keys(state.kinds)) state.kinds[k] = true;
    renderAll();
  };
  setupFrontier();
}
function syncControls() {
  for (const b of $("#kinds").children) b.setAttribute("aria-pressed", !!state.kinds[b.dataset.k]);
  $("#best-only").setAttribute("aria-pressed", state.best);
  for (const b of $("#view").children) b.setAttribute("aria-pressed", b.dataset.v === state.view);
  for (const b of $("#measure-as").children) b.setAttribute("aria-pressed", b.dataset.m === state.measureAs);
  $("#measure-sort").value = state.cmp.sort;
  const active = Number(!!state.find.trim()) + Number(state.budget !== "all") + Number(state.best)
    + Object.values(state.kinds).filter(x => !x).length;
  $("#filter-n").textContent = active || "";
  $("#reaction").hidden = state.view === "rank";
  $("#view-frontier").hidden = $("#front-note").hidden = state.view !== "frontier";
  $("#view-rank").hidden = state.view !== "rank";
  $("#view-measures").hidden = state.view !== "measures";
}

// ---------- the ranking ----------
function rankSide() {
  const side = $("#rank-side");
  side.textContent = "";
  const row = h("div", { className: "title-row" }, side);
  h("h3", {}, row, "Your priorities");
  info(row, [
    "Net benefit is what a design's gains are worth, minus what it costs, in ADA a year. The sliders let you choose how much each gain is worth.",
    `At the starting weights, 1 point of participation is worth ${ada(NET.value[0] / 100)} ADA a year, 1 more DRep holding over 67% of the power ${ada(NET.value[1])}, and 1 point of pledge backing ${ada(NET.value[2] / 100)}. A third of the way right doubles a measure's weight and all the way makes it 8 times as much; left does the reverse, and all the way left leaves it out.`,
    "Sybil risk counts the extra pay a splitting group could receive as lost, on top of cost. The group includes the DRep and any delegators that follow; the operator’s own gain is shown separately in the details.",
    `Treasury money: each ADA paid from the treasury counts as ${num(NET.treasury, 2)} ADA of cost to begin with, and each ADA from a proposer fee as one. Money from the treasury could have paid for something else. A fee is a price paid by those who choose to propose, and the fees here are about what an action costs its voters in effort. ${num(NET.treasury, 2)} is the premium Norway's official cost-benefit guidance puts on public money.`,
  ]);
  h("p", { className: "small", style: "margin:2px 0 12px" }, side, "Slide right to count a measure for more, left for less. The ranking follows.");
  NET.gains.forEach((a, i) => weightSlider(side, AX[a].family, i));
  weightSlider(side, "Sybil risk", 3);
  h("p", { className: "small" }, side, "The penalty counts extra group receipts under tested splits with full voting and cooperation. The likelihood of splitting, personal profit and social harm are separate questions.");
  treasurySlider(side);
  h("p", { id: "weak-summary", className: "small warning-summary", "aria-live": "polite" }, side);
  h("p", { className: "small" }, side, "Weak-loss warnings use a paired 95% Monte Carlo interval in plain ADA. An interval crossing the loss line is uncertain. They update with the gain and Sybil sliders; treasury weighting does not change them.");
  const reset = h("button", { className: "ghost small-btn", type: "button" }, side, "Reset weights");
  reset.addEventListener("click", () => { state.rank.pos = [0, 0, 0, 0]; state.rank.treasury = NET.treasury; rankSide(); renderAll(); });
}
// What an ADA from the treasury counts as, against one from a proposer fee.
function treasurySlider(side) {
  const box = h("label", { className: "rank-slider" }, side);
  h("span", { className: "what" }, box, "Treasury money");
  const say = (v) => `1 ADA counts as ${num(v, 2)}`;
  const out = h("output", {}, box, say(state.rank.treasury));
  const input = h("input", { type: "range", min: 0.5, max: 2.5, step: 0.05, value: state.rank.treasury }, box);
  input.addEventListener("input", () => { state.rank.treasury = +input.value; out.textContent = say(+input.value); renderAll(); });
  const ends = h("span", { className: "ends", "aria-hidden": "true" }, box);
  h("span", {}, ends, "← cheaper than fees");
  h("span", {}, ends, "dearer than fees →");
}
function weightSlider(side, label, i) {
  const box = h("label", { className: "rank-slider" }, side);
  h("span", { className: "what" }, box, label);
  const out = h("output", {}, box, weightText(state.rank.pos[i]));
  const input = h("input", { type: "range", min: LOW, max: HIGH, step: 0.25, value: state.rank.pos[i] }, box);
  input.addEventListener("input", () => { state.rank.pos[i] = +input.value; out.textContent = weightText(+input.value); renderAll(); });
  const ends = h("span", { className: "ends", "aria-hidden": "true" }, box);
  h("span", {}, ends, "← less important");
  h("span", {}, ends, "more important →");
}
function rankRows() {
  const keep = new Set(visible().map((s) => s.name));
  return ranked().rows.filter((r) => r.name === null || keep.has(r.name));
}
function rankList(rows) {
  const host = $("#rank-list");
  host.textContent = "";
  const head = h("div", { className: "title-row" }, host);
  h("h3", {}, head, "Ranked by net benefit");
  info(head, [
    "Each design's gains, at your selected weights, minus its cost and what splitting could take, in ADA a year. Paying nothing scores 0, so a design below it is not worth its cost at these values.",
    `Every design is run for ${MONTHS(D.meta.epochs)} months (${D.meta.epochs} epochs) on the same random runs within each reaction (${seedSchedule()}): pledge, delegation and new DReps take time to move. Hover over a design for its first ${MONTHS(D.meta.short_epochs)} months.`,
    "Weak, medium and strong: the same under each reaction to rewards. The ranking uses the medium one; ± is its 95% interval.",
    `The weak-loss line is a loss of ${pct(NET.floor.cost_share)} of yearly cost, in plain ADA. “Large loss with a weak response”: the entire paired 95% Monte Carlo interval is below the line; “Weak-loss uncertain”: the interval overlaps it; “Above weak-loss line”: the entire interval is above it. Warnings do not change rank. Hover for the margin, including gain/cost covariance.`,
    "“Tied for first” means too close to resolve on these runs: the gap falls within both designs’ combined intervals. This heuristic does not correct for selecting among many designs, and intervals cover simulation noise, not uncertainty about the model.",
    "Beside the score: DRep top ten is the day-one share of DRep awards going to the ten best paid. Newcomer stress is the largest share of all pay taken by one actor over the year in the tested medium scenarios. Extra split is the largest extra share gained by splitting today. These answer different questions; gross capture and recipient concentration are outside the score.",
    "The numbers are ranks among all designs; the filters above only hide rows.",
  ]);
  const v = state.rank;
  const all = rows, list = page(all, v, state.focusRow);
  $("#rank-count").textContent = shown(v, list.length, all.length).replace(/designs?$/, "rows") + ", paying nothing among them";
  pager($("#rank-pager"), all.length, v, () => rankList(rankRows()), $("#ranking"));
  if (all.length <= 1) { h("p", { className: "empty" }, host, "No design matches the filters above."); return; }
  const by = ranked().by;
  const lo = Math.min(0, ...list.map((r) => r.score - r.ci)), hi = Math.max(0, ...list.map((r) => r.score + r.ci));
  const x = (q) => ((q - lo) / (hi - lo || 1)) * 100;
  const ol = h("ol", { className: "rank-list" }, host);
  const hr = h("li", { className: "rank-row rank-head", "aria-hidden": "true" }, ol);
  for (const t of ["", "", "Weak", "Medium", "Strong", "", "a year"]) h("span", {}, hr, t);
  for (const r of list) {
    const s = r.name === null ? null : BY[r.name];
    const li = h("li", {}, ol);
    const b = h(s ? "button" : "div", { className: "rank-row" + (s ? "" : " zero") + (s && s.name === state.selected ? " sel" : ""), type: "button" }, li);
    h("span", { className: "rank" }, b, s ? String(by[s.name].rank) : "");
    const nm = h("span", { className: "nm" }, b);
    const t = h("span", { className: "t" }, nm);
    if (s) { const dot = h("span", { className: "dot" }, t); dot.style.background = KIND[s.kind].color; }
    t.appendChild(document.createTextNode(s ? title(s) : "Paying nothing"));
    if (s) {
      const sub = h("span", { className: "m" }, nm, pays(s));
      if (s.fork) h("span", { className: "tag" }, sub, "Needs another hard fork");
      h("span", { className: "tag warning-" + r.floorState, title: warningText(r) }, sub, WARNING[r.floorState]);
      if (r.ties && by[s.name].rank > 1) h("span", { className: "tag", title: "Too close to resolve on these runs; combined-interval heuristic, without selection correction" }, sub, "Tied for first");
      h("span", { className: "capture-context", title: "Day-one DRep award concentration; largest annual wealthy-newcomer gross capture in the tested medium scenarios; extra share gained by splitting today. Only extra splitting enters the score." }, nm, captureText(s));
    }
    for (const q of r.by) h("span", { className: "sc" + (q < 0 ? " neg" : "") }, b, s ? signed(q) : "0");
    const bar = h("span", { className: "nbar" }, b);
    h("span", { className: "zero-line", style: `left:${x(0)}%` }, bar);
    if (s) {
      h("span", { className: "fill" + (r.score < 0 ? " neg" : ""), style: `left:${x(Math.min(0, r.score))}%;width:${x(Math.max(0, r.score)) - x(Math.min(0, r.score))}%` }, bar);
      h("span", { className: "ci", style: `left:${x(r.score - r.ci)}%;width:${x(r.score + r.ci) - x(r.score - r.ci)}%` }, bar);
    }
    h("span", { className: "val" }, b, s ? `${signed(r.score)} ±${ada(r.ci)}` : "0");
    if (s) {
      const w = r.worthFrom;
      b.title = [
        `${title(s)}, ${pays(s)}: ${signed(r.score)} ADA a year over ${MONTHS(D.meta.epochs)} months (95% ${signed(r.score - r.ci)} to ${signed(r.score + r.ci)}).`,
        r.short === null ? null : `Over the first ${MONTHS(D.meta.short_epochs)} months, medium reactions: ${signed(r.short)} ADA a year (±${ada(r.shortCi)}).`,
        warningText(r),
        captureText(s),
        `Falls at most ${ada(r.behind)} ADA a year behind the best design under any one reaction.`,
        w === Infinity ? "Its gains would not cover its cost at any weight." : `Worth its cost once every weight is ${num(w, 2)}× the one set.`,
        `First in ${pct(r.first)} of draws when every value moves by up to ${pct(NET.shake)}.`,
      ].filter((q) => q !== null).join("\n");
      b.addEventListener("click", () => openDesign(s.name));
    }
  }
}
// Net benefit of the leading designs shown if every gain were worth k times the values set.
function rankChart(rows) {
  const host = $("#rank-chart");
  host.textContent = "";
  const by = ranked().by;
  const top = rows.filter((r) => r.name !== null).slice(0, 5);
  if (!top.length) return;
  const K = 2;
  const lines = top.map((r) => ({ r, s: BY[r.name], rank: by[r.name].rank, ...netParts(r) }));
  const at = (l, k) => k * l.gains - l.cost;
  const W = host.clientWidth, H = Math.max(260, Math.min(340, W * 0.45));
  const m = { l: 52, r: 16, t: 30, b: 74 };
  const ys = lines.flatMap((l) => [at(l, 0), at(l, K)]);
  const yt = ticks(Math.min(0, ...ys), Math.max(0, ...ys), 5);
  const x = scale(0, K, m.l, W - m.r), y = scale(yt[0], yt[yt.length - 1], H - m.b, m.t);
  const svg = el("svg", { width: W, height: H, role: "img" }, host);
  for (const q of yt) {
    el("line", { x1: m.l, x2: W - m.r, y1: y(q), y2: y(q), class: q === 0 ? "base" : "grid" }, svg);
    text(svg, m.l - 6, y(q) + 4, q ? signed(q) : "0", { "text-anchor": "end" });
  }
  for (const [k, label] of [[0, "nothing"], [0.5, "half"], [1, "as set"], [1.5, "1½×"], [2, "double"]]) {
    el("line", { x1: x(k), x2: x(k), y1: m.t, y2: H - m.b, class: "grid" }, svg);
    text(svg, x(k), H - m.b + 32, label, { "text-anchor": ["start", "end"][[0, K].indexOf(k)] || "middle", "font-weight": k === 1 ? 650 : 400 });
  }
  text(svg, (m.l + W - m.r) / 2, H - 10, "Gain values relative to your settings", { "text-anchor": "middle", class: "ink2" });
  text(svg, 0, 12, "Net benefit, ADA a year  ↑ better", { class: "ink2" });
  const halo = (t) => { t.setAttribute("paint-order", "stroke"); t.setAttribute("stroke", "var(--surface)"); t.setAttribute("stroke-width", 3); return t; };
  el("line", { x1: m.l, x2: W - m.r, y1: y(0), y2: y(0), stroke: "var(--ink-2)", "stroke-width": 1.5, "stroke-dasharray": "4 3" }, svg);
  halo(text(svg, W - m.r - 4, y(0) + 15, "paying nothing", { "text-anchor": "end", "font-size": 11.5, class: "ink2" }));
  el("line", { x1: x(1), x2: x(1), y1: m.t, y2: H - m.b, stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "2 3" }, svg);
  for (const l of [...lines].reverse()) {
    el("line", { x1: x(0), x2: x(K), y1: y(at(l, 0)), y2: y(at(l, K)), stroke: KIND[l.s.kind].color, "stroke-width": l === lines[0] ? 3 : 2 }, svg);
  }
  // rank badges where the lines cross "as set", in a column just right of it, kept apart
  const badges = lines.map((l) => ({ l, py: y(at(l, 1)) })).sort((a, b) => a.py - b.py);
  for (let i = 1; i < badges.length; i++) badges[i].py = Math.max(badges[i].py, badges[i - 1].py + 19);
  const bx = x(1) + 22;
  for (const b of badges) {
    el("line", { x1: x(1), y1: y(at(b.l, 1)), x2: bx - 9, y2: b.py, stroke: KIND[b.l.s.kind].color, "stroke-width": 1, opacity: 0.6 }, svg);
    el("circle", { cx: x(1), cy: y(at(b.l, 1)), r: 3, fill: KIND[b.l.s.kind].color }, svg);
    el("circle", { cx: bx, cy: b.py, r: 9, fill: KIND[b.l.s.kind].color, stroke: "var(--surface)", "stroke-width": 2 }, svg);
    text(svg, bx, b.py + 4, String(b.l.rank), { "text-anchor": "middle", style: "fill:#fff;font-size:10px;font-weight:700" });
  }
  // who comes first at each k, paying nothing included: a strip under the plot
  const N = 400, leader = (k) => lines.reduce((best, l) => (at(l, k) > (best ? at(best, k) : 0) ? l : best), null);
  const runs = [];
  for (let i = 0; i <= N; i++) {
    const k = (i / N) * K, l = leader(k);
    if (runs.length && runs[runs.length - 1].l === l) runs[runs.length - 1].to = k;
    else runs.push({ l, from: k, to: k });
  }
  const sy = H - m.b + 8;
  for (const run of runs) {
    const x0 = x(run.from), x1 = x(Math.min(K, run.to + K / N));
    el("rect", { x: x0, y: sy, width: Math.max(1, x1 - x0), height: 12, fill: run.l ? KIND[run.l.s.kind].color : "var(--grid)", opacity: run.l ? 0.85 : 1 }, svg);
    if (x1 - x0 > 26) text(svg, (x0 + x1) / 2, sy + 10, run.l ? String(run.l.rank) : "nothing", { "text-anchor": "middle", style: `fill:${run.l ? "#fff" : "var(--ink-2)"};font-size:10px;font-weight:700` });
  }
  halo(text(svg, m.l - 6, sy + 10, "first", { "text-anchor": "end", "font-size": 11, class: "ink2" }));
  const cross = el("line", { y1: m.t, y2: H - m.b, stroke: "var(--ink-2)", "stroke-width": 1, visibility: "hidden", "pointer-events": "none" }, svg);
  const layer = el("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b + 22, class: "hit" }, svg);
  layer.addEventListener("pointermove", (e) => {
    const b = svg.getBoundingClientRect(), k = Math.max(0, Math.min(K, ((e.clientX - b.left - m.l) / (W - m.l - m.r)) * K));
    cross.setAttribute("x1", x(k)); cross.setAttribute("x2", x(k)); cross.setAttribute("visibility", "visible");
    const list = [...lines.map((l) => ({ key: KIND[l.s.kind].color, v: at(l, k), label: `${l.rank}. ${title(l.s)}, ${paysShort(l.s)}` })), { key: "var(--surface)", v: 0, label: "Paying nothing" }].sort((p, q) => q.v - p.v);
    showTip(e, [{ value: `Gain values at ${num(k, 2)}× your settings` }, ...list.map((q) => ({ key: q.key, value: signed(q.v), label: q.label }))]);
  });
  layer.addEventListener("pointerleave", () => { hideTip(); cross.setAttribute("visibility", "hidden"); });
  const say = (q) => (Math.abs(q - 1) < 0.005 ? "as set" : `${num(q, 2)}×`);
  const parts = runs.map((run, i) => {
    const who = run.l ? `${run.l.rank}. ${title(run.l.s)}` : "paying nothing";
    if (runs.length === 1) return `${who} comes first throughout`;
    return i === 0 ? `${who} up to ${say(run.to)}` : i === runs.length - 1 ? `${who} beyond ${say(run.from)}` : `${who} from ${say(run.from)} to ${say(run.to)}`;
  });
  svg.setAttribute("aria-label", `Net benefit of the ${lines.length} leading designs shown if every improvement were worth less or more than the weights set. Comes first: ${parts.join("; ")}.`);
  h("p", { className: "small", style: "margin:4px 0 0" }, host,
    `The ${lines.length} leading designs shown, numbered by rank. At "as set" they stand where the list puts them; the scale changes only the three gains. ` +
    "A line above zero means the gains outweigh the costs at that valuation.");
}

// ---------- each measure: the same designs, as a chart or a table ----------
function sortValue(s, key) {
  if (key === "name") return title(s).toLowerCase();
  if (key === "net") return ranked().by[s.name].rank;
  const q = val(s, key);
  return q === null ? null : AX[key].better === "higher" ? -q : q;
}
function annualCost(s, sc) {
  const i = IX.annual_cost_ada, result = s.results[sc];
  const cost = val(s, "annual_cost_ada", sc);
  if (cost == null) return "–";
  const ci = result.c?.[i];
  const interval = ci == null ? "" : " ± " + (ci > 0 && ci < 0.5 ? "<1" : num(ci, 0));
  return num(cost, 0) + interval + " ADA";
}
const measureValue = (s, a, sc) => a.name === "annual_cost_ada" ? annualCost(s, sc) : fmt(a.name, val(s, a.name, sc));
function measureView() {
  const v = state.cmp, chart = state.measureAs === "chart";
  const byName = (p, q) => title(p).localeCompare(title(q));
  const all = [...visible()].sort((p, q) => {
    const a = sortValue(p, v.sort), b = sortValue(q, v.sort);
    if (a === null || b === null) return (a === null) - (b === null) || byName(p, q);
    return (a < b ? -1 : a > b ? 1 : 0) * v.dir || byName(p, q);
  });
  const list = page(all, v, state.focusRow);
  $("#measure-count").textContent = shown(v, list.length, all.length);
  pager($("#measure-pager"), all.length, v, measureView, $("#ranking"));
  const host = $(chart ? "#measure-chart" : "#measure-table");
  for (const id of ["#measure-chart", "#measure-table"]) { $(id).textContent = ""; $(id).hidden = $(id) !== host; }
  $("#score-legend").hidden = !chart;
  if (!all.length) { h("p", { className: "empty" }, host, "No design matches the filters above."); return; }
  if (chart) scorecard(host, list);
  else measureTable(host, list);
}
function measureTable(host, list) {
  const v = state.cmp;
  const onSort = (key, dir) => { v.sort = key; v.dir = dir; renderAll(); };
  const table = h("table", { className: "compare" }, host);
  const head = h("tr", {}, h("thead", {}, table));
  sortHeading(h("th", {}, head), "Design", "name", v, onSort, true);
  sortHeading(h("th", { className: "num", title: "Rank by net benefit, at the weights in the ranking." }, head), "Rank", "net", v, onSort, true);
  for (const a of D.axes) sortHeading(h("th", { className: "num", title: `${a.question}. ${a.better === "higher" ? "More" : "Less"} is better.` }, head), a.short, a.name, v, onSort, a.better !== "higher");
  const body = h("tbody", {}, table);
  const by = ranked().by;
  for (const s of list) {
    const tr = h("tr", { className: "pick" + (s.name === state.selected ? " sel" : "") }, body);
    pick(tr, s.name);
    const td = h("td", { className: "design" }, tr);
    const n = h("div", { className: "dname" }, td);
    h("span", { className: "kind", style: `background:${KIND[s.kind].color}` }, n);
    n.appendChild(document.createTextNode(title(s)));
    h("div", { className: "small" }, td, pays(s) + (s.fork ? " · needs another hard fork" : ""));
    const c = h("td", { className: "num" }, tr, String(by[s.name].rank));
    c.dataset.label = "Rank";
    for (const a of D.axes) {
      const cell = h("td", { className: "num" }, tr);
      cell.dataset.label = a.short;
      const t = tone(s, a.name);
      const span = h("span", { className: "cell " + t }, cell);
      const sym = symbol(s, a.name, t);
      if (sym) h("span", { className: "sym", "aria-hidden": "true" }, span, sym);
      span.appendChild(document.createTextNode(measureValue(s, a, state.scenario)));
    }
  }
}
// One panel per measure, the designs in the table's order, on a scale fitted to the page:
// the mark at the reaction picked, its 95% interval, and a band from weak to strong.
const TONES = [["good", "better under every reaction"], ["good-some", "better under some"], ["flat", "no clear difference"], ["bad-some", "worse under some"], ["bad", "worse under every reaction"]];
const toneColour = (t) => (t.startsWith("good") ? "var(--good)" : t.startsWith("bad") ? "var(--bad)" : "var(--neutral)");
function markShape(g, x, y, t, size = 5) {
  const up = t.startsWith("good"), down = t.startsWith("bad"), s = size * 1.25, d = up ? 1 : -1;
  const shape = up || down
    ? el("path", { d: `M${x},${y - d * s} L${x + s},${y + d * s * 0.75} L${x - s},${y + d * s * 0.75} Z` }, g)
    : el("circle", { cx: x, cy: y, r: size - 0.5 }, g);
  const look = t.endsWith("some")
    ? { fill: "var(--surface)", stroke: toneColour(t), "stroke-width": 1.75 }
    : { fill: toneColour(t), stroke: "var(--surface)", "stroke-width": 2 };
  for (const [k, v] of Object.entries({ ...look, "stroke-linejoin": "round" })) shape.setAttribute(k, v);
}
function scoreLegend() {
  const host = $("#score-legend");
  for (const [t, label] of TONES) {
    const span = h("span", {}, host);
    markShape(el("svg", { width: 14, height: 14 }, span), 7, 7.5, t, 4.6);
    span.appendChild(document.createTextNode(label));
  }
  const band = h("span", {}, host);
  el("line", { x1: 4, x2: 22, y1: 6, y2: 6, stroke: "var(--neutral)", "stroke-width": 8, "stroke-linecap": "round", style: "opacity:var(--band)" }, el("svg", { width: 26, height: 12 }, band));
  band.appendChild(document.createTextNode("weak to strong reaction"));
  const ci = h("span", {}, host);
  el("line", { x1: 2, x2: 24, y1: 6, y2: 6, stroke: "var(--ink-2)", "stroke-width": 1.25 }, el("svg", { width: 26, height: 12 }, ci));
  ci.appendChild(document.createTextNode("95% interval"));
}
function hbar(x0, x1, y, hgt, r = 4) {
  const dir = x1 >= x0 ? 1 : -1, len = Math.abs(x1 - x0);
  r = Math.min(r, len, hgt / 2);
  const top = y - hgt / 2, bot = y + hgt / 2, end = x1 - dir * r;
  if (len < 0.5) return "";
  return `M${x0},${top} H${end} Q${x1},${top} ${x1},${top + r} V${bot - r} Q${x1},${bot} ${end},${bot} H${x0} Z`;
}
function domainFor(a, list) {
  const i = IX[a.name], vals = [0];
  for (const s of list) {
    const q = s.results[state.scenario];
    if (!q) continue;
    const value = val(s, a.name);
    vals.push(value);
    if (a.exact) continue;
    if (q.c && q.c[i]) vals.push(value - q.c[i], value + q.c[i]);
    for (const sc of D.meta.scenarios) { const w = val(s, a.name, sc); if (w !== null) vals.push(w); }
  }
  const scaled = vals.map((w) => w * a.factor);
  let lo = Math.min(...scaled), hi = Math.max(...scaled);
  // at least ten meaningful changes wide, so a change too small to matter never fills a panel
  const short = 10 * a.threshold - (hi - lo);
  if (short > 0) {
    if (lo >= 0) hi += short;
    else if (hi <= 0) lo -= short;
    else { lo -= short / 2; hi += short / 2; }
  }
  const pad = (hi - lo) * 0.04 || 1;
  if (lo < 0) lo -= pad;
  if (hi > 0) hi += pad;
  const t = ticks(lo, hi, 3);
  return { lo: Math.min(lo, t[0]), hi: Math.max(hi, t[t.length - 1]), t };
}
// A label in two lines of at most n characters, the second ending with `tail`.
function twoLines(str, n, tail) {
  if (str.length <= n) return [str, "", tail];
  let cut = str.lastIndexOf(" ", n);
  if (cut < n / 2) cut = n;
  const rest = str.slice(cut).trim(), room = n - tail.length - 3;
  return [str.slice(0, cut), (rest.length > room ? rest.slice(0, room - 1).trimEnd() + "…" : rest) + " · ", tail];
}
function scorecard(host, list) {
  const W = host.clientWidth, wide = W >= 940, by = ranked().by;
  const rowH = 40, top = 46, bottom = 30, gap = 28, lx = 34;
  const labelW = wide ? Math.min(290, W * 0.25) : Math.min(200, W * 0.5);
  const maxChars = Math.floor((labelW - lx) / 6.4);
  const height = top + rowH * list.length + bottom;
  const pw = wide ? (W - labelW - gap * (D.axes.length - 1)) / D.axes.length : W - labelW - 8;
  const sel = list.findIndex((s) => s.name === state.selected);
  let svg;
  D.axes.forEach((a, i) => {
    if (!svg || !wide) {
      svg = el("svg", { width: W, height, role: "img", "aria-label": `${wide ? "Every measure" : a.short} for the designs on this page, in the order picked; the table has the same numbers` }, host);
      if (!wide) svg.style.marginBottom = "18px";
    }
    const x0 = wide ? labelW + i * (pw + gap) : labelW + 4, labels = !wide || i === 0;
    const dom = domainFor(a, list), x = scale(dom.lo, dom.hi, x0, x0 + pw);
    const g = el("g", {}, svg);
    text(g, x0, 14, a.short, { class: "ink", "font-weight": 650, "font-size": 13 });
    text(g, x0, 30, `${a.change} · ${a.better === "higher" ? "↑" : "↓"} better`, { style: "font-size:10.5px" });
    if (sel >= 0) el("rect", { x: labels ? 0 : x0 - 6, y: top + sel * rowH, width: labels ? x0 + pw + 6 : pw + 12, height: rowH, rx: 5, class: "rowsel" }, g);
    for (const t of dom.t) {
      if (t < dom.lo - 1e-9 || t > dom.hi + 1e-9) continue;
      el("line", { x1: x(t), x2: x(t), y1: top - 4, y2: top + rowH * list.length, class: "grid" }, g);
      text(g, x(t), height - 10, tickLabel(t, dom.t.step), { "text-anchor": "middle" });
    }
    el("line", { x1: x(0), x2: x(0), y1: top - 4, y2: top + rowH * list.length, class: "base", "stroke-width": 1.5 }, g);
    list.forEach((s, r) => {
      const y = top + r * rowH + rowH / 2, mine = r === sel;
      if (labels) {
        const [first, rest, tail] = twoLines(title(s, true), maxChars, paysShort(s));
        const look = { class: mine ? "ink" : "ink2", "font-size": 12, "font-weight": mine ? 650 : 400 };
        text(g, 20, y + 4, String(by[s.name].rank), { "text-anchor": "end", "font-size": 11 });
        el("circle", { cx: 27, cy: y - 6, r: 3.5, fill: KIND[s.kind].color }, g);
        text(g, lx, y - 2, first, look);
        const second = text(g, lx, y + 12, "", look);
        if (rest) el("tspan", {}, second).textContent = rest;
        el("tspan", { fill: "var(--muted)", "font-weight": 400 }, second).textContent = tail;
      }
      const q = s.results[state.scenario];
      if (!q) return;
      const v = val(s, a.name) * a.factor;
      if (a.exact) el("path", { d: hbar(x(0), x(v), y, 10), fill: "var(--neutral)" }, g);
      else {
        const t = tone(s, a.name), ci = q.c ? q.c[IX[a.name]] : null;
        const xs = D.meta.scenarios.map((sc) => val(s, a.name, sc)).filter((w) => w !== null).map((w) => x(w * a.factor));
        el("line", { x1: Math.min(...xs), x2: Math.max(...xs), y1: y, y2: y, stroke: toneColour(t), "stroke-width": 8, "stroke-linecap": "round", style: "opacity:var(--band)" }, g);
        if (ci) el("line", { x1: x(v - ci * a.factor), x2: x(v + ci * a.factor), y1: y, y2: y, stroke: "var(--ink-2)", "stroke-width": 1.25 }, g);
        markShape(g, x(v), y, t);
      }
      const hit = el("rect", { x: labels ? 0 : x0 - gap / 2, y: y - rowH / 2, width: labels ? x0 + pw : pw + gap, height: rowH, class: "hit" }, g);
      const range = a.exact ? measureValue(s, a, state.scenario) : D.meta.scenarios.map((sc) => `${SCEN_SHORT[sc]} ${measureValue(s, a, sc)}`).join(" · ");
      hit.addEventListener("pointermove", (e) => showTip(e, [{ value: `${by[s.name].rank}. ${title(s)}` }, { label: pays(s) }, { label: `${a.short}: ${range}` }]));
      hit.addEventListener("pointerleave", hideTip);
      hit.addEventListener("click", () => openDesign(s.name));
    });
  });
}

// ---------- the drawer: one design ----------
function effect(s, axis) {
  const q = val(s, axis, "central");
  const a = AX[axis], base = D.baseline[axis];
  const small = Math.abs(q * a.factor) < a.threshold;
  switch (axis) {
    case "participation":
      return small ? `No clear change: about ${pct(base, 1)} of delegated ADA votes.` : `${pct(base, 1)} → ${pct(base + q, 1)} of delegated ADA votes on a typical action.`;
    case "tau67":
      return small ? `About the same: ${num(base, 0)} DReps hold over 67% of the power.`
        : `${num(base, 1)} → ${num(base + q, 1)} DReps hold over 67% of the power: power is ${q > 0 ? "more spread out" : "more concentrated"}.`;
    case "backing":
      return small ? `No clear change: ${pct(base, 2)} of the ADA delegated to DReps is their own pledge.` : `${pct(base, 2)} → ${pct(base + q, 2)} of the ADA delegated to DReps is their own pledge.`;
    case "annual_cost_ada":
      return `${annualCost(s, "central")} a year including delivery. Lower spending improves the score.`;
    case "split_gain":
      return `A splitting group, including accompanying delegators, gains an extra ${pct(q)} of the pay in the tested cases.`;
    default:
      return fmt(axis, q);
  }
}
// What the gains rest on: the value of the gains with one reaction switched on at a time.
function restsOn(s) {
  const v = netValue();
  const parts = D.meta.channels.map((c) => {
    const r = s.results[c.name];
    return { c, worth: r ? NET.gains.reduce((t, a, i) => t + v[i] * r.d[IX[a]], 0) : 0 };
  });
  const total = parts.reduce((t, p) => t + Math.max(0, p.worth), 0);
  if (total <= 0) return { parts, say: "No single reaction gives a gain worth anything." };
  const main = parts.filter((p) => p.worth / total >= 0.2).sort((p, q) => q.worth - p.worth);
  const all = s.few[D.meta.check_seeds].central.slice(0, 3).reduce((t, d, i) => t + v[i] * d, 0) / total;
  return { parts, say: "Switched on one at a time: " + main.map((p) => `${p.c.label} (${pct(p.worth / total)} of the gains)`).join(", ") + "."
    + (all >= 1.25 ? ` All four at once give ${num(all, 1)} times as much as they do one by one, so the gains need them together.` : "") };
}
function section(host, heading, note) {
  h("h3", { style: "margin-top:22px" }, host, heading);
  if (note) h("p", { className: "small", style: "margin:0 0 8px" }, host, note);
}
function smallTable(host, heads, rows, onPick) {
  const wrap = h("div", { className: "tablewrap" }, host);
  const t = h("table", { className: "kin" }, wrap);
  const tr = h("tr", {}, h("thead", {}, t));
  heads.forEach((x, i) => h("th", { className: i ? "num" : "" }, tr, x));
  const body = h("tbody", {}, t);
  for (const row of rows) {
    const r = h("tr", { className: (row.name && onPick ? "pick" : "") + (row.self ? " self" : "") }, body);
    if (row.name && onPick) pick(r, row.name);
    row.cells.forEach((x, i) => h("td", { className: i ? "num" : "" }, r, x));
  }
}
function detail() {
  const host = $("#detail");
  host.textContent = "";
  const s = BY[state.selected];
  if (!s) return;
  const kind = $("#drawer-kind");
  kind.textContent = "";
  h("span", { className: "dot", style: `display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;background:${KIND[s.kind].color}` }, kind);
  kind.appendChild(document.createTextNode(KIND[s.kind].label + " · " + s.rule));
  h("h2", { id: "detail-title" }, host, title(s));
  h("p", { className: "desc" }, host, words(s));
  const r = ranked().by[s.name];
  h("p", { className: "small", style: "margin:8px 0 0" }, host,
    `Ranks ${r.rank} of ${DES.length} by net benefit over ${MONTHS(D.meta.epochs)} months, at the weights in the ranking: ${signed(r.score)} ADA a year (±${ada(r.ci)}) with medium reactions${r.ties && r.rank > 1 ? ", tied for first: the gap is within the luck of the runs" : ""}` +
    ".");
  const warning = h("details", { className: "more loss-check" }, host);
  h("summary", {}, warning, WARNING[r.floorState]);
  h("p", { className: "small" }, warning, warningText(r));

  // what it changes
  section(host, "What it changes", "Compared with paying nothing, medium reactions; the range is weak · medium · strong.");
  const eff = h("ul", { className: "effects" }, host);
  for (const a of D.axes) {
    const t = tone(s, a.name);
    const li = h("li", { className: t.startsWith("good") ? "good" : t.startsWith("bad") ? "bad" : "" }, eff);
    h("span", { className: "ico", "aria-hidden": "true" }, li, symbol(s, a.name, t) || "₳");
    const box = h("div", {}, li);
    h("div", { className: "what" }, box, a.short);
    h("div", { className: "say" }, box, effect(s, a.name));
    if (!a.exact) {
      const range = D.meta.scenarios.map((sc) => `${SCEN_SHORT[sc]} ${measureValue(s, a, sc)}`).join(" · ");
      h("div", { className: "range" }, box, range + (t.endsWith("some") ? " · depends on the reaction" : ""));
    }
  }

  const pair = ranked().outreach[s.name];
  if (pair) {
    section(host, "Paid outreach", `Same ${pair.n} seeds in both cases. The paired change removes only the extra publicity bought by awards. Intervals reflect simulation noise.`);
    smallTable(host, ["Assumption", "M ADA per year", "Rank"], reachLabels.map((label, i) =>
      ({ cells: [label, estimate(pair.by[i], pair.half[i]), pair.rank[i] || "–"] })));
  }

  const f = s.facts;
  section(host, "Annual spending", "The snapshot applies the rule to today’s votes. The simulation includes delivery costs and responses to pay. ± gives a 95% interval for the mean.");
  smallTable(host, ["Funding and spending", "ADA per year"], [
    { cells: [s.fee ? "Expected fee funding" : "Budget ceiling", ada(f.annual_budget_ceiling_ada)] },
    { cells: ["Today’s allocation, annualised", ada(f.annual_snapshot_cost_ada)] },
    ...D.meta.scenarios.map((sc) => ({ cells: [SCEN[sc], annualCost(s, sc)] })),
  ]);

  section(host, "Where the pay goes", "Only the extra group share enters the score. Operator receipts include the award and yield on traced self-stake. Each test finds its own largest gain, possibly for a different actor. Do not add them.");
  const capture = captureContext(s);
  const points = (x) => num(x * 100, 1) + " pp";
  const countsMatter = s.scheme.min_delegators || s.scheme.basis === "delegators";
  const rowsSplit = [
    { cells: ["Ten best paid, share of today’s DRep awards", pct(capture.top, 1)] },
    { cells: ["Newcomer, largest annual share in the medium stress tests", pct(capture.gross, 1)] },
    { cells: ["Extra group share, scored (percentage points)", points(capture.extra)] },
  ];
  if (f.operator_extra != null) rowsSplit.push({ cells: ["Operator gain, equal split with followers", points(f.operator_extra)] });
  if (!countsMatter && f.self_move_extra != null) {
    rowsSplit.push({ cells: ["Operator gain, only self-stake moves", points(f.self_move_extra)] });
    if (f.self_move_rank) rowsSplit.push({ cells: [`Operator share at rank ${f.self_move_rank}, before and after`, `${pct(f.self_move_base_share, 1)} → ${pct(f.self_move_split_share, 1)}`] });
    rowsSplit.push({ cells: ["Operator gain, one identity sheds outside delegation", points(f.self_shed_extra)] });
  }
  if (f.split75_extra != null) rowsSplit.push({ cells: ["Group gain with 75 equal identities, sensitivity only", points(f.split75_extra)] });
  smallTable(host, ["Test", "Share or gain"], rowsSplit);
  h("p", { className: "small" }, host, countsMatter
    ? "Self-move and shedding tests are unavailable when the rule uses account counts."
    : "Followers stay put in the self-stake test. Similar gains from shedding delegation suggest that a new identity may be unnecessary. An operator may have little control over who delegates.");
  if (f.reference_spend_ada != null) {
    const reference = f.reference_spend_ada;
    const amount = (x) => num(x, 0) + " ADA" + (reference > 0 ? ` (${pct(x / reference, 1)})` : "");
    h("p", { className: "small" }, host, `Across equal splits, the largest extra receipts per epoch are ${amount(f.incumbent_cash_gain_ada)} for an incumbent group and ${amount(f.operator_cash_gain_ada)} for an operator. Both use today’s payout of ${num(reference, 0)} ADA per epoch as the reference. Splitting can change total spending.`);
  }

  // what it would take
  section(host, "What it would take");
  const ul = h("ul", { className: "effects" }, host);
  const item = (good, what, say) => {
    const li = h("li", { className: good === true ? "good" : good === false ? "bad" : "" }, ul);
    h("span", { className: "ico", "aria-hidden": "true" }, li, good === true ? "✓" : good === false ? "!" : "•");
    const box = h("div", {}, li);
    h("div", { className: "what" }, box, what);
    if (say) h("div", { className: "say" }, box, say);
  };
  if (s.fork) item(false, "Needs another hard fork", "This rule changes the ledger beyond the direct deposits assumed in every simulation.");
  item(null, s.fee ? "Paid by proposers" : "Paid from the treasury", s.fee
    ? `Part of each governance action's deposit is kept, so those who propose pay, each time they propose. This fee puts off about ${pct(1 - 0.5 ** (s.fee / D.meta.fee_halving))} of proposals: no proposer has paid a fee yet, so the model assumes every ${ada(D.meta.fee_halving)} ADA of fee halves the number made.`
    : `A budget voted from the treasury, the same whatever governance does. Each treasury ADA counts as ${num(state.rank.treasury, 2)} ADA in the ranking.`);
  if (s.fee) {
    item(null, "Proposal value is not counted", "Fees may deter proposals valuable to everyone else even when their proposer would not pay. The score assigns no benefit or harm to proposals forgone.");
    if (s.forgone != null && s.forgone > 0) item(null, "Proposals forgone", `${num(s.forgone, 1)} expected actions a year. Harm of ${ada(Math.max(0, r.score) / s.forgone)} ADA per forgone action would exhaust a positive net benefit at these weights${r.score <= 0 ? "; the score is already nonpositive" : ""}.`);
  }
  item(null, "Reads", s.inputs.join("; ") + ".");
  item(s.pledge ? false : true, s.pledge ? "DReps must declare their pledge accounts" : "No pledge declarations", s.pledge
    ? "Pledge is not a ledger concept: each DRep signs for the accounts it counts as its own."
    : "It reads nothing a DRep has to declare.");
  const rest = restsOn(s);
  item(null, "Its gains rest on", rest.say);
  for (const n of Checks.notes(full(s))) item(null, "Note", n);

  // net benefit
  section(host, "Net benefit, ADA a year", "Gains worth, at the weights in the ranking, minus cost and what splitting could take.");
  const netRows = D.meta.scenarios.map((sc, i) => ({ cells: [SCEN[sc], signed(r.by[i]) + (sc === NET.score_scenario ? ` ±${ada(r.ci)}` : "")] }));
  if (r.short !== null) netRows.push({ cells: [`First ${MONTHS(D.meta.short_epochs)} months, medium`, `${signed(r.short)} ±${ada(r.shortCi)}`] });
  smallTable(host, ["", "Net benefit"], netRows);

  // the same rule at every budget
  const same = DES.filter((q) => q.rule === s.rule).sort((p, q) => (p.fee - q.fee) || (p.budget - q.budget));
  if (same.length > 1) {
    section(host, "The same rule at every budget", "Click one to open it.");
    smallTable(host, ["Pays", "Net benefit", "Rank"], same.map((q) => {
      const x = ranked().by[q.name];
      return { name: q.name === s.name ? null : q.name, self: q.name === s.name, cells: [pays(q), `${signed(x.score)} ±${ada(x.ci)}`, String(x.rank)] };
    }), true);
  }
  // what it is built from, and what is built from it
  const near = (rule) => {
    const list = DES.filter((q) => q.rule === rule);
    return list.find((q) => q.budget === s.budget && q.fee === s.fee) || list.sort((p, q) => ranked().by[p.name].rank - ranked().by[q.name].rank)[0];
  };
  const base = s.base && near(s.base);
  const built = DES.filter((q) => q.base === s.rule && q.budget === s.budget && q.fee === s.fee);
  if (base || built.length) {
    section(host, base ? "Changes one thing in" : "Ideas that change one thing in it", "Net benefit and rank; click one to open it.");
    smallTable(host, ["Design", "Net benefit", "Rank"], [base, ...built].filter(Boolean).map((q) => {
      const x = ranked().by[q.name];
      return { name: q.name, cells: [`${title(q)}, ${paysShort(q)}`, signed(x.score), String(x.rank)] };
    }), true);
  }

  // one reaction at a time, and the stress tests
  section(host, "One reaction at a time", `Net benefit with only one reaction to rewards switched on, at medium strength (the same ${num(D.meta.check_seeds, 0)} runs for each, so the last row differs a little from the ranking). A design whose gains come from one reaction is only as sure as that reaction.`);
  smallTable(host, ["Reaction", "Net benefit"], [...rest.parts.map((p) => ({ cells: [p.c.label, signed(netIn(s, p.c.name))] })), { self: true, cells: ["All four together", signed(netIn(s, "central"))] }]);
  if (D.meta.stress.length) {
    section(host, "Stress tests", "One thing about the world changed: net benefit, the change from the same runs without it, and a newcomer's share of all that is paid. A newcomer's own pledge counts as skin in the game like any DRep's, so a design can gain from one that takes most of the pay. With so few runs, small changes can be luck. The default ranking uses the central assumptions. Other assumptions can change which designs lead.");
    smallTable(host, ["Test", "Runs", "Net benefit", "Change", "Newcomer takes"], D.meta.stress.map((t) => {
      const q = netIn(s, t.name), b = netIn(s, t.base, t.seeds), res = s.results[t.name];
      return { cells: [`${t.label} (${SCEN_SHORT[t.base].toLowerCase()} reactions)`, num(t.seeds, 0), signed(q), signed(q - b), t.whale && res ? pct(res.take) : ""] };
    }));
  }

  // numbers, facts, sources, settings
  const more1 = h("details", { className: "more" }, host);
  h("summary", {}, more1, "Numbers for each reaction strength");
  const rows = D.axes.map((a) => ({ cells: [a.short, ...D.meta.scenarios.map((sc) => {
    const q = s.results[sc], i = IX[a.name];
    if (a.name === "annual_cost_ada") return annualCost(s, sc);
    const ci = q && q.c && q.c[i] !== null && !a.exact ? ` ± ${num(q.c[i] * a.factor, a.digits)}` : "";
    return q ? fmt(a.name, q.d[i], !a.exact) + ci : "–";
  })] }));
  smallTable(more1, ["Change from paying nothing", ...D.meta.scenarios.map((sc) => SCEN_SHORT[sc])], rows);
  h("p", { className: "small" }, more1, `± is the 95% Monte Carlo interval over ${seedSchedule()} simulated runs, paired with paying nothing and using the same seeds for every design within each scenario. Diagnostics use ${[...new Set([D.meta.check_seeds, ...D.meta.stress.map((t) => t.seeds)])].sort((a, b) => a - b).join(" or ")} runs.`);

  const more2 = h("details", { className: "more" }, host);
  h("summary", {}, more2, "Who gets paid, and the snapshot inputs");
  const dl = h("dl", { className: "facts" }, more2);
  const row = (k, q) => { h("dt", {}, dl, k); h("dd", {}, dl, q); };
  row("DReps paid today", num(f.paid_dreps, 0));
  if (f.max_award !== null) row("Largest award per epoch", ada(f.max_award) + " ADA");
  if (f.top10_award_share !== null) row("Share of DReps' pay that goes to the 10 best paid", pct(f.top10_award_share));
  row(`An outsider with ${ada(D.meta.outsider)} ADA could take`, `${pct(f.newcomer_capture)} (as ${num(f.newcomer_identities || 0, 0)} DRep${f.newcomer_identities === 1 ? "" : "s"})`);
  row("…of which from splitting", pct(f.newcomer_extra));
  row("Extra share of pay to an existing DRep and its delegators together", f.incumbent_extra >= 0.005 ? `${pct(f.incumbent_extra)} (rank ${f.incumbent_rank}, into ${f.incumbent_parts})` : "0%");
  if (f.operator_extra != null) row("Operator’s extra share of pay from an equal split", pct(f.operator_extra) + (f.operator_rank ? ` (rank ${f.operator_rank}, into ${f.operator_parts})` : "") + " excluding rewards paid to outside delegators");
  row("Voting power kept", pct(f.power_kept));
  if (f.fee_share) row("Paid by fees", pct(f.fee_share));
  if (f.paid_delegators) row("Delegating accounts paid today", num(f.paid_delegators, 0));
  if (s.pay) row("Payments a year", num(s.pay * YEAR, 0));

  const on = D.form.fields.filter((fd) => fd.name in s.scheme && fd.name !== "budget_ada");
  if (on.length) {
    const more3 = h("details", { className: "more" }, host);
    h("summary", {}, more3, `Its settings (${on.length} not at their default)`);
    const dl3 = h("dl", { className: "facts" }, more3);
    for (const fd of on) { h("dt", {}, dl3, fd.short); h("dd", {}, dl3, setting(fd, s.scheme[fd.name])); }
  }
  if (s.refs.length) {
    section(host, "Sources");
    const refs = h("ul", { className: "notes" }, host);
    for (const x of s.refs) {
      const away = /^https?:/.test(x.url) ? { target: "_blank", rel: "noopener" } : {};
      h("a", { href: x.url, ...away }, h("li", {}, refs), x.title);
    }
  }
  if (s.proposal) {
    const p = s.proposal;
    const box = h("div", { style: "margin-top:16px" }, host);
    const line = h("div", { className: "small" }, box, (p.author ? `Proposed by ${p.author}` : "Proposed anonymously") + (p.submitted ? `, ${date(p.submitted, false)}` : ""));
    // An issue's own text stays on GitHub: the site links to it rather than repeating it.
    if (p.issue && D.meta.repository) {
      line.appendChild(document.createTextNode(". The idea behind it: "));
      h("a", { href: `${D.meta.repository.replace(/\/$/, "")}/issues/${p.issue}`, target: "_blank", rel: "noopener" }, line, `issue #${p.issue}`);
    }
    if (p.hypothesis) h("div", { className: "quote" }, box, p.hypothesis);
  }
  const act = h("div", { className: "actions", style: "margin-top:20px" }, host);
  h("a", { className: "primary", href: "propose.html#from=" + encodeURIComponent(s.name) }, act, "Propose a variation");
}

// ---------- behind the numbers: tabs ----------
function setTab(tab) {
  state.tab = tab;
  for (const b of $("#tabs").children) {
    const on = b.dataset.tab === tab;
    b.setAttribute("aria-selected", on);
    b.tabIndex = on ? 0 : -1;
  }
  for (const p of document.querySelectorAll(".tabpanel")) p.hidden = p.dataset.panel !== tab;
  renderTab();
}
function renderTab() {
  if ($("#diagnostics").open) ({ assumptions: heat, model: validation, glossary: () => {} })[state.tab]();
}
function tabs() {
  const list = $("#tabs");
  for (const b of list.children) {
    b.id = "tab-" + b.dataset.tab;
    b.addEventListener("click", () => setTab(b.dataset.tab));
  }
  list.addEventListener("keydown", (e) => {
    const all = [...list.children], i = all.findIndex((b) => b.dataset.tab === state.tab);
    const j = e.key === "ArrowRight" ? (i + 1) % all.length : e.key === "ArrowLeft" ? (i - 1 + all.length) % all.length : -1;
    if (j >= 0) { setTab(all[j].dataset.tab); all[j].focus(); }
  });
  wireInfo($("#valid-info"), () => validInfo);
  const heatAxis = $("#heat-axis");
  for (const a of D.axes.filter((q) => !q.exact)) {
    const b = h("button", { type: "button" }, heatAxis, a.short);
    b.dataset.a = a.name;
    b.addEventListener("click", () => { state.heat = a.name; state.heatv.page = 0; heat(); });
  }
  const legend = $("#heat-legend");
  for (const [c, label] of [["var(--div-worse)", "worse than paying nothing"], ["var(--div-mid)", "no clear change"], ["var(--div-better)", "better than paying nothing"]]) {
    const span = h("span", {}, legend);
    const svg = el("svg", { width: 14, height: 12 }, span);
    el("rect", { x: 0, y: 0, width: 14, height: 12, rx: 3, fill: c, stroke: "var(--ring)" }, svg);
    span.appendChild(document.createTextNode(label));
  }
  h("span", {}, legend, "darker: a larger change");
}

// ---------- which reaction each result rests on ----------
function heat() {
  for (const b of $("#heat-axis").children) b.setAttribute("aria-pressed", b.dataset.a === state.heat);
  const host = $("#heat");
  host.textContent = "";
  const a = AX[state.heat];
  const cols = [...D.meta.channels, { name: "central", label: "All four together" }];
  const v = state.heatv;
  const sign = a.better === "higher" ? 1 : -1;
  let all = visible().filter((s) => cols.every((c) => s.results[c.name]));
  const values = all.flatMap((s) => cols.map((c) => val(s, a.name, c.name)));
  const max = Math.max(...values.map(Math.abs), 1e-12);
  if (v.sort) {
    const key = (s) => (v.sort === "name" ? title(s).toLowerCase() : -sign * val(s, a.name, v.sort));
    all = [...all].sort((p, q) => { const x = key(p), y = key(q); return (x < y ? -1 : x > y ? 1 : 0) * v.dir || title(p).localeCompare(title(q)); });
  }
  const rows = page(all, v);
  $("#heat-count").textContent = shown(v, rows.length, all.length) + " (the filters above apply)";
  pager($("#heat-pager"), all.length, v, heat, $("#deeper"));
  const onSort = (key, dir) => { v.sort = key; v.dir = dir; heat(); };
  const table = h("table", { className: "heat", style: "min-width:640px" }, host);
  const head = h("tr", {}, h("thead", {}, table));
  sortHeading(h("th", {}, head), `${a.short} (${a.change})`, "name", v, onSort, true);
  for (const c of cols) sortHeading(h("th", { className: "num" }, head), c.label, c.name, v, onSort, sign < 0);
  const body = h("tbody", {}, table);
  for (const s of rows) {
    const tr = h("tr", { className: "pick" + (s.name === state.selected ? " sel" : "") }, body);
    pick(tr, s.name);
    h("td", {}, tr, `${title(s)}, ${paysShort(s)}`);
    for (const c of cols) {
      const q = val(s, a.name, c.name);
      const meaningful = Math.abs(q * a.factor) >= a.threshold;
      const t = meaningful ? Math.min(1, Math.abs(q) / max) : 0;
      const share = Math.round(20 + 70 * t);
      const pole = sign * q > 0 ? "var(--div-better)" : "var(--div-worse)";
      const td = h("td", { className: "num" }, tr, fmt(a.name, q, a.name !== "annual_cost_ada"));
      td.style.background = meaningful ? `color-mix(in oklab, ${pole} ${share}%, var(--div-mid))` : "var(--div-mid)";
      td.style.color = meaningful && share > 58 ? "#ffffff" : "var(--ink)";
      td.style.borderBottom = "2px solid var(--surface)";
      td.style.borderLeft = "2px solid var(--surface)";
    }
  }
}

// ---------- does the model match history? ----------
let validInfo = [];
function validation() {
  const v = D.meta.validation, newest = v.starts[v.starts.length - 1];
  const off = (c, e) => c.kind === "relative" ? pct(e, 1) : `${num(e * 100, 2)} points`;
  const signed = (c, e) => (e > 0 ? "+" : "−") + off(c, Math.abs(e));
  const misses = D.checks.filter((c) => Math.abs(c.latest.error) > c.tolerance);
  $("#valid-note").textContent = `Starting from ${v.starts.length} past dates, the model forecast the next ${v.epochs} epochs. ` +
    (v.passed ? "Its typical error is within the limit on every measure. " : "Its typical error is over the limit on at least one measure. ") +
    `The charts show the newest forecast, epochs ${newest + 1}–${newest + v.epochs}` +
    (misses.length ? `, which by itself is over the limit on: ${misses.map((c) => `${c.metric} (${signed(c, c.latest.error)})`).join(", ")}. ` : ". ") +
    "No DRep has been paid on mainnet yet, so this tests the model without rewards; how people react to pay is assumed.";
  const aligned = (v.diagnostics || []).find((c) => c.metric === "tau67_second_half");
  const participation = (v.diagnostics || []).find((c) => c.metric === "participation");
  if (aligned && participation) {
    $("#valid-note").textContent += ` Two extra checks match the ranking. In the latest window, participation missed by ${signed(participation, participation.latest.error)}. In the second half, the model expected ${num(aligned.latest.simulated, 1)} DReps to hold over 67% of power and observed ${num(aligned.latest.observed, 1)}. Neither check changes the verdict.`;
  }
  validInfo = [
    "Before trusting the model with rewards, it is tested without them.",
    `Recent dynamics use up to ${v.window} epochs. Voting decay uses all available voting history at each date. The model forecasts the next ${v.epochs} epochs (${v.seeds} runs). This is done from epochs ${v.starts.join(", ")}.`,
    "The typical error is the average size of the miss over those dates. It is shown beside the error of simply assuming that nothing changes.",
    "We reconstruct each earlier population from today’s account mix, which can contain information from later epochs.",
    "The windows overlap and informed model choices. A separate forecast frozen at epoch 673 reaches 40 epochs at 713 and a full year at 746.",
    "The bands estimate the middle 95% of paths. With only 40 paths, the tails are imprecise. The ± beside a design measures simulation noise only.",
  ];
  const host = $("#bands");
  host.textContent = "";
  if (D.bands) {
    const ep = D.bands.epochs;
    const boxes = D.bands.panels.map(() => h("div", {}, host));
    for (const [n, p] of D.bands.panels.entries()) {
      const box = boxes[n];
      const W = box.clientWidth || 280, H = 190, m = { l: 44, r: 10, t: 24, b: 26 };
      const svg = el("svg", { width: W, height: H, role: "img", "aria-label": p.label }, box);
      text(svg, 0, 13, p.label, { class: "ink", "font-weight": 650, "font-size": 13 });
      const all = [...p.low, ...p.high, ...p.observed];
      let lo = Math.min(...all), hi = Math.max(...all);
      const pad = (hi - lo) * 0.15 || 1;
      lo -= pad; hi += pad;
      const t = ticks(lo, hi, 3);
      const x = scale(ep[0], ep[ep.length - 1], m.l, W - m.r), y = scale(lo, hi, H - m.b, m.t);
      for (const v2 of t) if (v2 >= lo && v2 <= hi) {
        el("line", { x1: m.l, x2: W - m.r, y1: y(v2), y2: y(v2), class: "grid" }, svg);
        text(svg, m.l - 6, y(v2) + 4, tickLabel(v2, t.step), { "text-anchor": "end" });
      }
      for (const e of [ep[0], ep[Math.floor(ep.length / 2)], ep[ep.length - 1]]) text(svg, x(e), H - 8, String(e), { "text-anchor": "middle" });
      const area = ep.map((e, i) => `${i ? "L" : "M"}${x(e)},${y(p.high[i])}`).join(" ") + " " +
        ep.map((e, i) => `L${x(ep[ep.length - 1 - i])},${y(p.low[ep.length - 1 - i])}`).join(" ") + " Z";
      el("path", { d: area, fill: "var(--c1)", opacity: 0.12 }, svg);
      const line = (vals, c) => el("path", { d: ep.map((e, i) => `${i ? "L" : "M"}${x(e)},${y(vals[i])}`).join(" "), fill: "none", stroke: c, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }, svg);
      line(p.mean, "var(--c1)");
      line(p.observed, "var(--ink)");
      const cross = el("line", { y1: m.t, y2: H - m.b, stroke: "var(--ink-2)", "stroke-width": 1, visibility: "hidden" }, svg);
      const layer = el("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, class: "hit" }, svg);
      layer.style.cursor = "crosshair";
      layer.addEventListener("pointermove", (e) => {
        const b = svg.getBoundingClientRect();
        const ex = ep[0] + ((e.clientX - b.left - m.l) / (W - m.l - m.r)) * (ep[ep.length - 1] - ep[0]);
        let i = 0;
        for (let k = 0; k < ep.length; k++) if (Math.abs(ep[k] - ex) < Math.abs(ep[i] - ex)) i = k;
        cross.setAttribute("x1", x(ep[i])); cross.setAttribute("x2", x(ep[i])); cross.setAttribute("visibility", "visible");
        const d = Math.abs(p.observed[i]) < 100 ? 1 : 0;
        showTip(e, [
          { label: `epoch ${ep[i]}` },
          { key: "var(--ink)", value: num(p.observed[i], d), label: "what happened" },
          { key: "var(--c1)", value: num(p.mean[i], d), label: `model average (${num(p.low[i], d)}–${num(p.high[i], d)})` },
        ]);
      });
      layer.addEventListener("pointerleave", () => { hideTip(); cross.setAttribute("visibility", "hidden"); });
    }
  }
  const tbl = $("#checks");
  tbl.textContent = "";
  const table = h("table", {}, tbl);
  const head = h("tr", {}, h("thead", {}, table));
  for (const c of ["Measure", "Typical error", "If nothing changed", "Allowed", "Newest forecast", "Last 3, typical", "Worst miss (start)", "Inside 95% of runs", "Result"]) h("th", { className: c === "Measure" || c === "Result" ? "" : "num" }, head, c);
  const body = h("tbody", {}, table);
  for (const c of D.checks) {
    const tr = h("tr", {}, body);
    h("td", {}, tr, c.metric);
    for (const t of [off(c, c.error), off(c, c.no_change), off(c, c.tolerance), signed(c, c.latest.error), off(c, c.recent_three_error), `${signed(c, c.worst_error)} (${c.worst_start})`, `${c.inside} of ${v.starts.length}`]) h("td", { className: "num" }, tr, t);
    h("span", { className: c.passed ? "mark-good" : "mark-bad" }, h("td", {}, tr), c.passed ? "✓ pass" : "✕ FAIL");
  }
}

// ---------- glossary ----------
function glossary() {
  const m = D.meta;
  const terms = [
    ["Paying nothing", `Governance as it would run over the next ${MONTHS(m.epochs)} months with no rewards, simulated from chain history. Every number on this page is a change from it.`],
    ["Design", `A rule and a budget. Every rule is simulated at ${m.budgets.map((x) => ada(x)).join(", ")} ADA a year; a rule paid by a proposer fee runs at ${m.fees.map((x) => num(x, 0)).join(", ")} ADA per action instead.`],
    ["Grid, ideas and proposals", "The grid is every combination of a few building blocks: how the money is split, skipping the largest DReps, paying only the next ones, and a share for delegators. Ideas are one rule for each idea tried so far, kept whether it led anywhere or not; many change one thing in a grid rule. Proposals come from anyone on the Propose page. All are simulated the same way."],
    ["Net benefit", "What a design's gains are worth, minus its cost and the extra pay a splitting group could receive, in ADA a year. What a gain is worth is a judgement: the sliders set it."],
    ["Who pays", `A budget is paid from the treasury, by everyone; a proposer fee by those who propose, each time they propose. In the ranking each treasury ADA counts as ${num(NET.treasury, 2)} ADA of cost, because treasury money could have paid for something else. Each fee ADA counts as one. Proposal value is outside the score: deterred proposals may have public benefits greater than their proposer’s willingness to pay. The Treasury money slider changes the cost weight only.`],
    ["Reaction to rewards", "How strongly DReps and delegators change what they do when paid is not known yet. Every design is simulated with a weak, a medium and a strong reaction, and with each of the four reactions alone. A result that only shows up with a strong reaction is a hope, not a finding."],
    ["Stress test", "Medium reactions with one thing changed: delegators who abstain and stay put, delegators who favour large DReps more, a wealthy newcomer chasing the pay, DReps able to pledge more or less, no direct effect of pay on stopping, or no award-funded promotion. The ADA a newcomer pledges counts as skin in the game like any DRep's: its value rides on how the newcomer votes."],
    ["Sybil attack", "One person posing as many independent DReps to collect more rewards. Rules that favour small DReps, or cap large ones, invite it."],
    ["± and intervals", `Each design uses ${seedSchedule()} runs; the medium reactions set its score. Diagnostic tests use ${[...new Set([m.check_seeds, ...m.stress.map((t) => t.seeds)])].sort((a, b) => a - b).join(" or ")} runs, paired on the same luck as every other design. The ± is a 95% Monte Carlo interval for the mean, conditional on the model; it does not measure model uncertainty.`],
    ["Exact versus assumed", "The split checks use today’s snapshot and specific strategies. Annual spending and changes in governance come from simulated paths."],
    ["Sybil tests", `Sybil risk is the larger extra group share of pay in two tests: an outsider with as much ADA as the largest account today (${ada(m.outsider)}) posing as many look-alike DReps instead of running one, and an existing DRep splitting into 2–20 with its delegators and traced pledge following. Delegators may not follow; but a DRep that owns more ADA than can be traced could gain more where pay follows pledge.`],
    ["Pledge", "The ADA a DRep owns itself and delegates to itself, estimated from accounts linked to it on chain (the funder of its registration, its declared payment address). It misses ADA held elsewhere; a real programme would need signed declarations."],
    ["Pledge leverage L", `A rule that counts voting power up to the DRep's pledge counts at most L times the pledge, the same L as CIP-50 proposes for stake pools. The grid rules that tie pay to pledge this way are simulated at L = ${m.L.join(" and ")}, each its own rule; ideas at L = ${m.L[0]}, and a proposal sets its own L. A larger L counts more of the ADA delegators bring, so the pledge matters less.`],
    ["Hard fork", "Limiting voting power itself, or keeping part of a proposer's deposit, changes the ledger's rules and needs a hard fork beyond CIP-159."],
  ];
  const dl = $("#glossary");
  for (const [k, v] of terms) { h("dt", {}, dl, k); h("dd", {}, dl, v); }
}

// ---------- everything ----------
function renderAll() {
  syncControls();
  outreach();
  const warnings = ranked().rows.filter((r) => r.name !== null);
  $("#weak-summary").textContent = ["below", "overlap", "above"].map((key) => `${warnings.filter((r) => r.floorState === key).length} ${key === "below" ? "below" : key === "overlap" ? "overlapping" : "above"} the weak-loss line`).join(" · ");
  if (state.selected) detail();
  if (state.view === "rank") {
    const rows = rankRows();
    if ($("#sensitivity").open) rankChart(rows);
    rankList(rows);
  } else if (state.view === "measures") measureView();
  else frontier();
  state.focusRow = null;
  renderTab();
}
// #design=<name> opens that design; #rule=<rule> opens the rule at its best-ranked budget.
function fromHash() {
  const m = /(design|rule)=([^&]+)/.exec(location.hash);
  if (!m) return false;
  const key = decodeURIComponent(m[2]), by = ranked().by;
  const name = m[1] === "design" ? key
    : DES.filter((s) => s.rule === key).map((s) => s.name).sort((a, b) => (by[a]?.rank ?? Infinity) - (by[b]?.rank ?? Infinity))[0];
  if (name && BY[name]) { openDesign(name); return true; }
  return false;
}

hero();
measures();
controls();
rankSide();
tabs();
glossary();
setTab("assumptions");
renderAll();
fromHash();
$("#drawer-close").addEventListener("click", closeDrawer);
addEventListener("keydown", (e) => { if (e.key === "Escape" && document.body.classList.contains("drawer-open")) closeDrawer(); });
addEventListener("hashchange", fromHash);
let pending = null, lastWidth = innerWidth;
addEventListener("resize", () => {
  if (innerWidth === lastWidth) return;
  lastWidth = innerWidth;
  cancelAnimationFrame(pending);
  pending = requestAnimationFrame(renderAll);
});
