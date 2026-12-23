// Simulation results come from data.js. Community approvals are loaded separately.
const NET = D.ranking;
const DES = D.designs;
const BY = Object.fromEntries(DES.map((s) => [s.name, s]));
const IX = Object.fromEntries(D.axes.map((a, i) => [a.name, i]));
const state = {
  scenario: "central", view: "frontier", selected: null, focusRow: null,
  find: "", kinds: { grid: true, idea: true, proposal: true }, budget: "all", best: false,
  rank: { pos: [0, 0, 0, 0], page: 0, per: 25, sig: "" }, // pos: the weight sliders
  cmp: { sort: "net", dir: 1, page: 0, per: 25, sig: "" }, measureAs: "chart",
  heat: "participation", heatv: { sort: null, dir: 1, page: 0, per: 25, sig: "" }, tab: "assumptions",
};
const YEAR = D.meta.epochs_per_year / D.meta.epochs; // programmes per year
const MONTHS = (epochs) => Math.round((epochs * 12) / D.meta.epochs_per_year);
const full = (s) => ({ ...D.form.defaults, ...s.scheme });
const seedCount = (scenario) => D.meta.scenario_seeds[scenario];
const seedSchedule = () => D.meta.scenarios.map((sc) => T(`${num(seedCount(sc), 0)} ${SCEN_SHORT[sc].toLowerCase()}`, `${SCEN_SHORT[sc]}${num(seedCount(sc), 0)}回`)).join(T(", ", "・"));
const WARNING = JA
  ? { below: "弱い反応で大きな損失", overlap: "弱い反応での損失は不確定", above: "弱い反応チェックを通過" }
  : { below: "Large loss with a weak response", overlap: "Uncertain if responses are weak", above: "Passes weak-response check" };
function warningText(r) {
  if (NET.designs[r.name]?.t === 0) return T(
    `With zero Treasury cost, the loss limit is zero. Weak-response net benefit is ${signed(r.floorMargin)} ±${ada(r.floorCi)} ADA/yr.`,
    `トレジャリー支出がゼロのため、許容損失はゼロです。弱い反応での純便益は年間${signed(r.floorMargin)} ±${ada(r.floorCi)} ADAです。`
  );
  const limit = pct(NET.floor.cost_share);
  if (JA) {
    if (r.floorState === "below") return `反応が弱い場合、年間トレジャリー支出の${limit}を超える損失が出ます（許容基準を ${ada(Math.abs(r.floorMargin))} ±${ada(r.floorCi)} ADA/年 超過）。`;
    if (r.floorState === "above") return `反応が弱い場合でも、損失は年間トレジャリー支出の${limit}未満に収まります（許容基準まで ${ada(r.floorMargin)} ±${ada(r.floorCi)} ADA/年 の余裕）。`;
    return `反応が弱い場合、年間トレジャリー支出の${limit}を超える損失が出る可能性がありますが、誤差の範囲内で判別できません（許容基準との差: ${signed(r.floorMargin)} ±${ada(r.floorCi)} ADA/年）。`;
  }
  if (r.floorState === "below") return `Loses more than ${limit} of annual Treasury cost if responses are weak (${ada(Math.abs(r.floorMargin))} ±${ada(r.floorCi)} ADA/yr past the limit).`;
  if (r.floorState === "above") return `Losses stay under ${limit} of annual Treasury cost even if responses are weak (${ada(r.floorMargin)} ±${ada(r.floorCi)} ADA/yr buffer).`;
  return `Could lose more than ${limit} of annual Treasury cost if responses are weak, but runs are too close to call (${signed(r.floorMargin)} ±${ada(r.floorCi)} ADA/yr from the limit).`;
}
const CAPTURE_RISE_THRESHOLD = 0.25;
function captureRise(s) {
  let hit = null;
  for (const t of D.meta.stress) {
    if (!t.whale || t.base !== NET.score_scenario) continue;
    const take = s.results[t.name]?.take;
    if (!Number.isFinite(take) || take < CAPTURE_RISE_THRESHOLD) continue;
    const q = netIn(s, t.name), b = netIn(s, t.base, t.seeds);
    if (q != null && b != null && q > b && (!hit || take > hit.take)) hit = { take, delta: q - b };
  }
  return hit;
}
function captureRiseText(hit) {
  return T(
    `In the wealthy-newcomer stress test, one actor takes ${pct(hit.take)} of payouts and raises net benefit by ${signed(hit.delta)} ADA/yr (mostly via its own pledge). Shown for context; does not change rank.`,
    `大口新規参入テストでは1主体が報酬の${pct(hit.take)}を獲得しつつ、純便益が年間${signed(hit.delta)} ADA上昇します（主に自己プレッジ計上による）。順位は変わりません。`
  );
}
function captureContext(s) {
  const f = s.facts;
  const tests = D.meta.stress.filter((t) => t.whale && t.base === NET.score_scenario && Number.isFinite(s.results[t.name]?.take));
  const gross = tests.length ? Math.max(...tests.map((t) => s.results[t.name].take)) : null;
  return { gross, top: f.top10_award_share, extra: NET.designs[s.name].s };
}
function captureText(s) {
  const c = captureContext(s);
  return JA
    ? [`DRep上位10人: ${c.top == null ? "–" : pct(c.top)}`, `大口参入テスト: ${c.gross == null ? "–" : pct(c.gross)}`, `分裂によるグループの増加: ${num(100 * c.extra, 1)} pt`].join(" · ")
    : [`DRep top ten: ${c.top == null ? "–" : pct(c.top)}`, `Newcomer stress: ${c.gross == null ? "–" : pct(c.gross)}`, `Group split gain: ${num(100 * c.extra, 1)} pp`].join(" · ");
}

const wordsCache = new Map();
function words(s) {
  if (!wordsCache.has(s.name)) wordsCache.set(s.name, JA ? JA.sentence(full(s), D.meta.period) : Checks.sentence(full(s), D.meta.period));
  return wordsCache.get(s.name);
}

// ---------- net benefit: ADA a year, at values anyone can change ----------
const signed = (v) => (v > 0.5 ? "+" : v < -0.5 ? "−" : "") + ada(Math.abs(v));
const LOW = -3, HIGH = 3;
const weight = (p) => (p <= LOW ? 0 : 2 ** p);
const weightText = (p) => (p <= LOW ? T("left out", "対象外") : `${num(weight(p), 2)}×`);
const netValue = () => NET.value.map((v, i) => v * weight(state.rank.pos[i]));
const netLoss = () => NET.sybil_loss * weight(state.rank.pos[3]);
// Every design ranked among all of them at the current weights; filters only hide rows.
// Paying nothing is the row named null and has no rank of its own.
const allCache = { key: null, rows: null, by: null };
function ranked() {
  const value = netValue(), key = value.join(",") + "#" + netLoss();
  if (allCache.key !== key) {
    const rows = Ranking.table(NET.designs, value, netLoss(), NET.shake, NET.rule);
    allCache.key = key;
    allCache.rows = rows;
    allCache.outreach = Ranking.outreach(NET.designs, value, netLoss());
    allCache.by = Object.fromEntries(rows.filter((r) => r.name !== null).map((r, i) => [r.name, { ...r, rank: i + 1 }]));
  }
  return allCache;
}
// The score of a design that locks pay takes the lock to hold. Wherever it is shown, what the
// design scores if the lock leaks or fails stands beside it. r: a row of ranked().
const LOCK_CASES = D.meta.lock_cases.map((x) => x < 1
  ? T(`if ${pct(x)} of the lock leaks`, `ロックの${pct(x)}が漏れる場合`)
  : T("if the lock fails", "ロックが効かない場合"));
const lockCases = (r) => (r.lock ? r.lock.by.map((v, i) => `${LOCK_CASES[i]} ${signed(v)}`).join(T(", ", "、")) : "");
const withLock = (r, value) => value + (r.lock ? T(` (${lockCases(r)})`, `（${lockCases(r)}）`) : "");
const lockNote = (r, cell) => { if (r.lock) h("div", { className: "lock-note" }, cell, pretty(lockCases(r))); }; // in a table
// Net benefit of a design in one scenario: what its gains are worth, minus its cost and what
// splitting could take. The ranked scenarios are read on as few seeds as what they are compared
// with, a reaction alone or a stress test, so that the luck is the same; the ranking reads every seed.
function netIn(s, scen, seeds = D.meta.check_seeds) {
  const r = s.results[scen];
  if (!r) return null;
  const design = NET.designs[s.name];
  const d = s.few[seeds][scen] || [...NET.gains.map(a => r.d[IX[a]]), r.payout ?? r.d[IX.annual_cost_ada]];
  const gains = netValue().reduce((t, v, i) => t + v * d[i], 0);
  return gains - d[3] * ((design.t ?? 1) + netLoss() * design.s);
}
// What a design's gains are worth, and what it costs, a year: net benefit = k × gains − cost.
function netParts(r) {
  if (r.name === null) return { gains: 0, cost: 0 };
  const d = NET.designs[r.name];
  const cost = d.m[NET.rule.score][3] * ((d.t ?? 1) + netLoss() * d.s);
  return { gains: r.score + cost, cost };
}

// ---------- matched outreach comparison ----------
const reachView = { page: 0, per: 25, sig: "" };
const reachLabels = JA
  ? ["広報で委任が増える場合", "広報に効果がない場合", "広報効果がないときの差"]
  : ["Promotion attracts delegators", "Promotion has no effect", "Change if promotion has no effect"];
function millions(v) {
  return (v >= 5000 ? "+" : "") + num(v / 1e6, 2);
}
function estimate(v, ci) {
  return millions(v) + (ci == null ? T(" (interval unavailable)", "（区間なし）") : " ± " + num(ci / 1e6, 2));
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
    h("strong", {}, b, title(s) + " · " + pays(s));
    h("span", { className: "reach-value" }, b, estimate(r.by[i], r.half[i]) + T("M ADA/yr", "M ADA/年"));
    const main = ranked().by[r.name];
    if (main.lock) h("span", { className: "small" }, b, T("Assumes its pay lock holds. Main ranking ", "報酬ロックが機能する前提です。通常の順位付け ") + withLock(main, signed(main.score)));
    b.addEventListener("click", () => openDesign(s.name));
  }
  const common = rows.filter((r) => r.rank.every((k) => k <= 10)).length;
  const overlap = rows.length < 10 ? "" : common
    ? T(`The two top 10 lists share ${common} ${common === 1 ? "design" : "designs"}. `, `両ケースの上位10件に共通する設計は${common}件です。`)
    : T("No design appears in both top 10 lists. ", "両ケースの上位10件に共通する設計はありません。");
  $("#outreach-note").textContent = JA
    ? `${overlap}両ケースとも同一条件の${rows[0].n}回実行で比較しています（通常の順位付けは${seedCount(NET.score_scenario)}回）。±は95%シミュレーション区間です。`
    : `${overlap}Both cases use ${rows[0].n} matched runs. The main ranking uses ${seedCount(NET.score_scenario)}. ± shows a 95% simulation interval.`;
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
  if (!list.length) { h("p", { className: "empty" }, host, T("No design matches this search.", "検索条件に一致する設計がありません。")); return; }
  const table = h("table", { className: "compare reach" }, host);
  const head = h("tr", {}, h("thead", {}, table));
  const labels = JA ? ["広報効果あり", "効果なし", "差", "通常の順位"] : ["Promotion works", "No effect", "Change", "Main ranking"];
  h("th", {}, head, T("Design and funding", "設計と財源"));
  for (const label of labels) h("th", { className: "num" }, head, label);
  const body = h("tbody", {}, table);
  for (const r of list) {
    const s = BY[r.name], def = by[r.name];
    const tr = h("tr", { className: "pick" + (s.name === state.selected ? " sel" : "") }, body);
    pick(tr, s.name);
    const td = h("td", { className: "design" }, tr, title(s));
    h("div", { className: "small" }, td, paysShort(s) + (s.fork ? T(" · Hard fork required", " · ハードフォーク要") : ""));
    labels.forEach((label, i) => {
      const rank = i === 3 ? def.rank : r.rank[i];
      const cell = h("td", { className: "num", "data-label": label }, tr,
        i === 3 ? estimate(def.score, def.ci) : estimate(r.by[i], r.half[i]));
      if (i === 3) lockNote(def, cell);
      if (rank) h("div", { className: "small" }, cell, T("Rank " + rank, `${rank}位`));
    });
  }
}

// ---------- which designs are shown ----------
function visible() {
  const q = state.find.trim().toLowerCase();
  let list = DES.filter((s) => state.kinds[s.kind]
    && (state.budget === "all" || (state.budget === "fee" ? s.fee > 0 : s.budget === +state.budget)));
  if (q) list = list.filter((s) => [title(s), s.rule, s.name, words(s), window.communityProposal?.(s.rule)?.title || "", s.proposal?.author || ""].join(" ").toLowerCase().includes(q));
  if (state.best) {
    const by = ranked().by, best = new Map();
    for (const s of list) { const b = best.get(s.rule); if (!b || by[s.name].rank < by[b.name].rank) best.set(s.rule, s); }
    list = list.filter((s) => best.get(s.rule) === s);
  }
  return list;
}
// Long lists show one page at a time. v = { page, per, sig }: a new order or a new set of
// rows goes back to page 1; `focus` names a design whose page to show instead.
function page(list, v, focus, order = list) {
  const sig = order.map((s) => s.name).join("|");
  if (sig !== v.sig) { v.sig = sig; v.page = 0; }
  const i = focus ? list.findIndex((s) => s.name === focus) : -1;
  if (i >= 0 && v.per) v.page = Math.floor(i / v.per);
  const pages = v.per ? Math.max(1, Math.ceil(list.length / v.per)) : 1;
  v.page = Math.min(v.page, pages - 1);
  return v.per ? list.slice(v.page * v.per, (v.page + 1) * v.per) : list;
}
const shown = (v, n, total) => JA
  ? (total > n ? `${total}件中 ${v.page * v.per + 1}〜${v.page * v.per + n}件を表示` : `${total}件`)
  : (total > n ? `${v.page * v.per + 1}–${v.page * v.per + n} of ${total} designs` : `${total} design${total === 1 ? "" : "s"}`);
function pager(host, total, v, redraw, anchor) {
  host.textContent = "";
  if (!total) return;
  const per = v.per, pages = per ? Math.ceil(total / per) : 1;
  const nav = h("nav", { className: "pages", "aria-label": T("Pages of designs", "ページ送り") }, host);
  const go = (p) => { v.page = p; redraw(); anchor.scrollIntoView({ behavior: "smooth", block: "start" }); };
  const btn = (label, p, opts = {}) => {
    const b = h("button", { type: "button", className: "pg" + (opts.wide ? " wide" : ""), "aria-label": opts.aria || T(`Page ${p + 1}`, `${p + 1}ページ目`) }, nav, label);
    if (opts.current) b.setAttribute("aria-current", "page");
    if (p < 0 || p >= pages || opts.current) b.disabled = true;
    else b.addEventListener("click", () => go(p));
  };
  if (pages > 1) {
    btn(T("‹ Previous", "‹ 前へ"), v.page - 1, { wide: true, aria: T("Previous page", "前のページ") });
    let prev = -1; // first, last and the pages around the current one
    for (let p = 0; p < pages; p++) {
      if (p !== 0 && p !== pages - 1 && Math.abs(p - v.page) > 1) continue;
      if (p - prev > 1) h("span", { className: "gap", "aria-hidden": "true" }, nav, "…");
      btn(String(p + 1), p, { current: p === v.page });
      prev = p;
    }
    btn(T("Next ›", "次へ ›"), v.page + 1, { wide: true, aria: T("Next page", "次のページ") });
  }
  const size = h("label", { className: "control-group per" }, host);
  h("span", { className: "label" }, size, T("Designs per page", "1ページの表示件数"));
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
const approvalLabels = JA ? { drep: "賛同・DRep投票力", holder: "賛同・保有者ADA" } : { drep: "Poll · DRep power", holder: "Poll · Holder ADA" };
function showPoll(on) {
  $("#show-approvals").checked = on;
  $("#poll-sort").disabled = $("#poll-sort").hidden = !on;
  if (on) state.measureAs = "table";
  else if (approvalLabels[state.cmp.sort]) Object.assign(state.cmp, { sort: "net", dir: 1 });
}
function pollTime() {
  const status = window.Approvals?.status();
  const time = status?.asOf ? T("Last tally ", "最終集計 ") + date(status.asOf) : T("Tally unavailable.", "集計未取得。");
  $("#poll-time").textContent = time + (status?.offline ? T(" Refresh failed.", " 更新失敗。")
    : status?.pending ? T(" Saved changes can take five minutes to appear.", " 反映には最大5分かかります。") : "");
}
const sortHint = (key, dir) => (key === "name" ? [T("A to Z", "昇順"), T("Z to A", "降順")] : approvalLabels[key] ? [T("most first", "多い順"), T("least first", "少ない順")] : [T("best first", "良い順"), T("worst first", "悪い順")])[dir > 0 ? 0 : 1];
function sortHeading(th, label, key, v, onSort, ascending) {
  const on = v.sort === key;
  const b = h("button", { type: "button", className: "th-sort" + (on ? " on" : "") }, th, label);
  h("span", { className: "hint" }, b, on ? sortHint(key, v.dir) : "⇅");
  b.title = on ? T(`Sorted ${sortHint(key, v.dir)}. Click for ${sortHint(key, -v.dir)}.`, `${sortHint(key, v.dir)}で並べ替え中。クリックで${sortHint(key, -v.dir)}に変更。`) : T(`Sort ${sortHint(key, 1)}`, `${sortHint(key, 1)}に並べ替え`);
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
  if (axis === "split_gain") return data.s;
  const mean = data.m[index][netColumns.indexOf(axis)];
  return axis === "annual_cost_ada" && mean != null ? mean * (data.t ?? 1) : mean;
}
// How a design does on one axis over the three reactions: good, good-some, bad, bad-some or flat.
function tone(s, axis) {
  if (AX[axis].exact) return "flat";
  return { "▲": "good", "△": "good-some", "▼": "bad", "▽": "bad-some" }[s.marks[axis]] || "flat";
}
const SYM = { good: "▲", "good-some": "△", bad: "▼", "bad-some": "▽", flat: "●" };
const symbol = (s, axis, t = tone(s, axis)) => (AX[axis].exact ? "" : SYM[t]);
function pick(el2, name) {
  el2.dataset.design = name;
  el2.tabIndex = 0;
  el2.addEventListener("click", () => openDesign(name));
  el2.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openDesign(name); } });
}

// ---------- opening a design ----------
let lastFocus = null, returnRow = null, returnArea = null;
function openDesign(name) {
  const s = BY[name];
  if (!s) return;
  state.selected = name;
  state.focusRow = name;
  try { history.replaceState(null, "", "#design=" + encodeURIComponent(name)); } catch (e) { /* file: URLs */ }
  hideTip();
  if (!$("#drawer").contains(document.activeElement)) {
    lastFocus = document.activeElement;
    returnRow = lastFocus.dataset?.design;
    returnArea = lastFocus.closest("[id]")?.id;
  }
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
  const area = document.getElementById(returnArea);
  const row = returnRow && area && [...area.querySelectorAll("[data-design]")].find(b => b.dataset.design === returnRow);
  const target = lastFocus !== document.body && document.contains(lastFocus) ? lastFocus : row || $('#view [aria-pressed="true"]');
  target?.focus({ preventScroll: true });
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
  stat("designs", T(
    `${DES.length < m.listed ? DES.length + " of " + m.listed : DES.length} designs · ${new Set(DES.map(s => s.rule)).size} rules`,
    `${DES.length < m.listed ? m.listed + "中" + DES.length : DES.length} 設計 · ${new Set(DES.map(s => s.rule)).size} ルール`
  ));
  stat("epoch", T("Epoch " + m.tip_epoch, "エポック " + m.tip_epoch), "methods.html#data");
  wave();
  addEventListener("themechange", wave);
  if (!m.validation_passed) {
    h("div", { className: "warn" }, $("#banner"), T("The model failed at least one check against history. Treat every result as provisional.", "モデルが過去データとの検証に1項目以上不合格となりました。結果はすべて暫定として扱ってください。"));
  }
}
function measures() {
  const goals = {
    participation: "How much delegated ADA casts an explicit vote (Yes, No or Abstain)?",
    tau67: "How many DReps are needed to hold over 67% of voting power (the treasury withdrawal threshold)?",
    backing: "How much of the ADA delegated to DReps is backed by their own pledged ADA?",
    annual_cost_ada: "How much does the Treasury pay each year, including delivery?",
    split_gain: "How much extra reward share could splitting redirect to a group of DReps and their delegators?"
  };
  const host = $("#measures");
  for (const a of D.axes) {
    const card = h("div", { className: "measure" }, host);
    icon(a.name, card);
    h("h3", {}, card, a.short);
    h("p", {}, card, JA ? a.goal : goals[a.name]);
    h("span", { className: "dir" }, card, a.better === "higher" ? T("↑ more is better", "↑ 高いほど良い") : T("↓ less is better", "↓ 低いほど良い"));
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
  h("option", { value: "all" }, budget, T("Every budget", "すべての予算"));
  for (const x of D.meta.budgets) h("option", { value: String(x) }, budget, T(`${ada(x)} ADA a year`, `年間 ${ada(x)} ADA`));
  if (DES.some((s) => s.fee)) h("option", { value: "fee" }, budget, T("Paid by a proposer fee", "提案者手数料を財源"));
  budget.addEventListener("change", () => { state.budget = budget.value; renderAll(); });
  $("#best-only").addEventListener("click", () => { state.best = !state.best; renderAll(); });
  for (const b of $("#view").children) b.addEventListener("click", () => { state.view = b.dataset.v; renderAll(); });
  for (const b of $("#measure-as").children) b.addEventListener("click", () => {
    state.measureAs = b.dataset.m;
    if (state.measureAs === "chart") showPoll(false);
    renderAll();
  });
  const sort = $("#measure-sort");
  h("option", { value: "net" }, sort, T("Rank", "純便益の順位"));
  for (const a of D.axes) h("option", { value: a.name }, sort, a.short);
  h("option", { value: "name" }, sort, T("Design name", "設計名"));
  if (DES.some(submittedAt)) {
    h("option", { value: "newest" }, sort, T("Newest proposals", "新着提案順"));
    const recent = $("#new-proposals");
    recent.hidden = false;
    recent.onclick = () => {
      state.find = find.value = "";
      state.budget = budget.value = "all";
      state.best = false;
      state.kinds = { grid: false, idea: false, proposal: true };
      state.view = "measures";
      state.measureAs = "table";
      showPoll(false);
      Object.assign(state.cmp, { sort: "newest", dir: 1, page: 0 });
      $("#filters").hidden = false;
      $("#filters-btn").setAttribute("aria-expanded", "true");
      renderAll();
      $("#ranking").scrollIntoView();
      sort.focus({ preventScroll: true });
    };
  }
  const poll = h("optgroup", { label: T("Community poll", "コミュニティアンケート"), id: "poll-sort" }, sort);
  for (const [value, label] of Object.entries(approvalLabels)) h("option", { value }, poll, label);
  showPoll(false);
  $("#show-approvals").onchange = e => { showPoll(e.target.checked); renderAll(); };
  sort.addEventListener("change", () => { state.cmp.sort = sort.value; state.cmp.dir = 1; renderAll(); });
  scoreLegend();
  for (const s of D.meta.scenarios) {
    const label = SCEN_SHORT[s] || s;
    const button = h("button", { type: "button", value: s }, $("#measure-response"), label);
    button.addEventListener("click", () => { state.scenario = s; renderAll(); });
  }
  $("#clear").onclick = () => {
    state.find = find.value = "";
    state.budget = budget.value = "all";
    state.best = false;
    for (const k of Object.keys(state.kinds)) state.kinds[k] = true;
    if (state.cmp.sort === "newest") state.cmp.sort = "net";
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
  for (const b of $("#measure-response").children) b.setAttribute("aria-pressed", b.value === state.scenario);
  $("#view-frontier").hidden = $("#front-note").hidden = state.view !== "frontier";
  $("#view-rank").hidden = state.view !== "rank";
  $("#view-measures").hidden = state.view !== "measures";
}

// ---------- the ranking ----------
function weakSummary() {
  const designs = ranked().rows.filter(r => r.name !== null);
  const count = key => designs.filter(r => r.floorState === key).length;
  return JA
    ? `全設計の弱い反応チェック · 大きな損失 ${count("below")}件 · 不確定 ${count("overlap")}件 · 通過 ${count("above")}件`
    : `Weak response across all designs · ${count("below")} with large losses · ${count("overlap")} uncertain · ${count("above")} pass.`;
}
function rankSide() {
  const side = $("#rank-side");
  side.textContent = "";
  const row = h("div", { className: "title-row" }, side);
  h("h3", {}, row, T("Your priorities", "重視する項目"));
  info(row, () => JA ? [
    `1×設定時、参加率1ポイント増は年間${ada(NET.value[0] / 100)} ADA、67%ラインのDRep1人増は年間${ada(NET.value[1])} ADA、自己プレッジ1ポイント増は年間${ada(NET.value[2] / 100)} ADAの価値として換算します。`,
    "シビルリスクは、複数DRepへの分裂で余分に獲得されうる報酬分にペナルティを掛けます。",
    "トレジャリーからの支出だけをコストに計上します。シビルペナルティは提案者負担分を含む支給総額から計算します。",
    weakSummary(),
  ] : [
    `At 1×, one percentage point of participation is worth ${ada(NET.value[0] / 100)} ADA/yr, one extra DRep at the 67% threshold is worth ${ada(NET.value[1])} ADA/yr, and one percentage point of pledge backing is worth ${ada(NET.value[2] / 100)} ADA/yr.`,
    "Sybil risk penalises extra rewards a group could capture by splitting into several DReps.",
    "Only direct Treasury spending counts as cost. The penalty applies to all payouts, including those funded by proposers.",
    weakSummary(),
  ], T("How ranking weights work", "重み付けの仕組み"));
  h("p", { className: "small" }, side, T("Slide right to value a measure more, or all the way left to ignore it.", "右に動かすほど重視します。左端にすると評価から外します。"));
  NET.gains.forEach((a, i) => weightSlider(side, AX[a].family, i));
  weightSlider(side, T("Sybil risk", "シビルリスク"), 3);
  const reset = h("button", { className: "ghost small-btn", type: "button" }, side, T("Reset weights", "重みをリセット"));
  reset.addEventListener("click", () => { state.rank.pos = [0, 0, 0, 0]; rankSide(); renderAll(); });
}
function weightSlider(side, label, i) {
  const box = h("label", { className: "rank-slider" }, side);
  h("span", { className: "what" }, box, label);
  const out = h("output", {}, box, weightText(state.rank.pos[i]));
  const input = h("input", { type: "range", min: LOW, max: HIGH, step: 0.25, value: state.rank.pos[i] }, box);
  input.addEventListener("input", () => { state.rank.pos[i] = +input.value; out.textContent = weightText(+input.value); renderAll(); });
}
function rankRows() {
  const keep = new Set(visible().map((s) => s.name));
  return ranked().rows.filter((r) => r.name === null || keep.has(r.name));
}
function rankList(rows) {
  const host = $("#rank-list");
  host.textContent = "";
  const head = h("div", { className: "title-row" }, host);
  h("h3", {}, head, T("Ranked by net benefit", "純便益ランキング"));
  info(head, JA ? [
    "順位は「中程度の反応」で決まります。±は95%シミュレーション区間であり、僅差は別の乱数実行で入れ替わる場合があります。",
    `「弱い反応で大きな損失」は、反応が弱いときに年間トレジャリー支出の${pct(NET.floor.cost_share)}を超える損失が出る設計を示します。手数料のみの場合、許容損失はゼロです。誤差の範囲で判別できない場合は不確定と表示します。警告は順位を変えません。`,
    "「大口占有でスコア上昇」は、大口新規参入テストで1主体が報酬の25%以上を獲得しつつ純便益が上がる設計を示します（自己プレッジ計上による。順位は変わりません）。",
    "上位DRepの報酬をロックする設計は、ロックが機能する前提で順位を付けます。その下の行に、ロックした報酬の4分の1または全部が委任獲得に使われた場合の純便益を示します。",
    "「1位と同率圏」は、1位との差が両者の誤差幅の範囲内であることを示します（多数の中から上位を選ぶ選択バイアスは未補正）。",
  ] : [
    "The medium response sets the ranking. ± shows a 95% simulation interval. Small gaps can disappear on another run.",
    `“Large loss with a weak response” flags designs that lose more than ${pct(NET.floor.cost_share)} of annual Treasury cost if responses are weak. Fee-only designs have a zero loss limit. Uncertain means runs are too close to call. Warnings do not change rank.`,
    "“Score rises under capture” flags designs whose net benefit rises in a wealthy-newcomer stress test while one actor takes 25% or more of payouts (mostly via its own pledge). It does not change rank.",
    "A design that locks the pay of its largest DReps is ranked as if the lock works. The line under it gives its net benefit if the locked pay still attracts delegators: a quarter of it, or all of it.",
    "“Tied for first” means the gap falls within the combined uncertainty of the two scores. This estimate does not account for selecting the best of many designs.",
  ], T("How to read the ranking", "順位の見方"));
  const v = state.rank;
  const all = rows, list = page(all, v, state.focusRow);
  $("#rank-count").textContent = JA
    ? shown(v, list.length, all.length) + "（無報酬を含む）"
    : shown(v, list.length, all.length).replace(/designs?$/, "rows") + " including unpaid";
  pager($("#rank-pager"), all.length, v, () => rankList(rankRows()), $("#ranking"));
  if (all.length <= 1) { h("p", { className: "empty" }, host, T("No design matches the filters above.", "絞り込み条件に一致する設計がありません。")); return; }
  const by = ranked().by;
  const lo = Math.min(0, ...list.map((r) => r.score - r.ci)), hi = Math.max(0, ...list.map((r) => r.score + r.ci));
  const x = (q) => ((q - lo) / (hi - lo || 1)) * 100;
  const ol = h("ol", { className: "rank-list" }, host);
  const hr = h("li", { className: "rank-row rank-head", "aria-hidden": "true" }, ol);
  for (const t of (JA ? ["", "", "弱", "中", "強", "", "ADA / 年"] : ["", "", "Weak", "Medium", "Strong", "", "ADA / yr"])) h("span", {}, hr, t);
  for (const r of list) {
    const s = r.name === null ? null : BY[r.name];
    const li = h("li", {}, ol);
    const b = h(s ? "button" : "div", { className: "rank-row" + (s ? "" : " zero") + (s && s.name === state.selected ? " sel" : ""), type: "button" }, li);
    h("span", { className: "rank" }, b, s ? String(by[s.name].rank) : "");
    const nm = h("span", { className: "nm" }, b);
    const t = h("span", { className: "t" }, nm);
    if (s) { const dot = h("span", { className: "dot" }, t); dot.style.background = KIND[s.kind].color; }
    t.appendChild(document.createTextNode(s ? title(s) : T("Unpaid governance", "無報酬ガバナンス")));
    if (s) {
      const sub = h("span", { className: "m" }, nm, pays(s));
      if (s.fork) h("span", { className: "tag" }, sub, T("Hard fork required", "ハードフォーク要"));
      if (r.floorState !== "above") h("span", { className: "tag warning-" + r.floorState, title: warningText(r) }, sub, WARNING[r.floorState]);
      const cap = captureRise(s);
      if (cap) h("span", { className: "tag warning-overlap", title: captureRiseText(cap) }, sub, T("Score rises under capture", "大口占有でスコア上昇"));
      if (r.ties && by[s.name].rank > 1) h("span", { className: "tag", title: T("Too close to resolve on these runs (combined-interval heuristic, without selection correction)", "現在の実行回数では1位との差を判別できません（合算誤差による目安、多重選択補正なし）") }, sub, T("Tied for first", "1位と同率圏"));
      if (r.lock) h("span", { className: "lock-note" }, nm, T("Assumes the pay lock holds: ", "報酬ロックが機能する前提: ") + lockCases(r));
      h("span", { className: "capture-context", title: T(`Day-one DRep award concentration, largest annual wealthy-newcomer gross capture in the tested medium scenarios, and extra share gained by splitting across tested attacks (one ${ada(D.meta.outsider)}-ADA outsider across 2–5,000 DReps, or an incumbent split 2–20× with cooperating delegators). Only extra splitting enters the score.`, `初日のDRep上位10人集中度、中程度ストレステストにおける大口新規参入者の最大獲得シェア、試した分裂（${ada(D.meta.outsider)} ADAの外部者による2〜5,000体分裂、または委任者同行の既存DRep2〜20体分裂）による追加獲得シェア。スコアに反映されるのは分裂上乗せ分のみです。`) }, nm, captureText(s));
    }
    if (s) b.setAttribute("aria-label", [
      T("Rank ", "順位 ") + by[s.name].rank, nm.textContent,
      ...r.by.map((q, i) => SCEN[D.meta.scenarios[i]] + " " + signed(q)),
      T("Annual net benefit, medium response, 95% interval", "年間純便益、中程度の反応、95%区間") + " " + signed(r.score) + " ±" + ada(r.ci) + " ADA",
    ].join(T(". ", "。")));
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
      b.title = JA ? [
        `95%区間 · 年間 ${signed(r.score - r.ci)} 〜 ${signed(r.score + r.ci)} ADA`,
        `各反応シナリオでの1位との最大差 · 年間 ${ada(r.behind)} ADA`,
        w === Infinity ? "損益分岐倍率なし" : `損益分岐となる改善価値の倍率 · 現在設定の ${num(w, 2)}×`,
        `改善価値とシビル罰則を最大±${pct(NET.shake)}ランダムに揺らした試行で1位になる確率: ${pct(r.first)}`,
      ].join("\n") : [
        `95% interval · ${signed(r.score - r.ci)} to ${signed(r.score + r.ci)} ADA a year`,
        `Largest gap to the leader across responses · ${ada(r.behind)} ADA a year`,
        w === Infinity ? "No break-even weight" : `Break-even value of gains · ${num(w, 2)}× current weights`,
        `Ranks first in ${pct(r.first)} of trials varying gain values and the Sybil penalty by up to ${pct(NET.shake)}`,
      ].join("\n");
      b.dataset.design = s.name;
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
  for (const [k, label] of (JA ? [[0, "0倍"], [0.5, "半分"], [1, "現在設定"], [1.5, "1.5倍"], [2, "2倍"]] : [[0, "nothing"], [0.5, "half"], [1, "as set"], [1.5, "1½×"], [2, "double"]])) {
    el("line", { x1: x(k), x2: x(k), y1: m.t, y2: H - m.b, class: "grid" }, svg);
    text(svg, x(k), H - m.b + 32, label, { "text-anchor": ["start", "end"][[0, K].indexOf(k)] || "middle", "font-weight": k === 1 ? 650 : 400 });
  }
  text(svg, (m.l + W - m.r) / 2, H - 10, T("Gain values relative to your settings", "現在設定に対する改善価値の倍率"), { "text-anchor": "middle", class: "ink2" });
  text(svg, 0, 12, T("Net benefit, ADA a year  ↑ better", "年間純便益（ADA） ↑ 高いほど良い"), { class: "ink2" });
  const halo = (t) => { t.setAttribute("paint-order", "stroke"); t.setAttribute("stroke", "var(--surface)"); t.setAttribute("stroke-width", 3); return t; };
  el("line", { x1: m.l, x2: W - m.r, y1: y(0), y2: y(0), stroke: "var(--ink-2)", "stroke-width": 1.5, "stroke-dasharray": "4 3" }, svg);
  halo(text(svg, W - m.r - 4, y(0) + 15, T("unpaid", "無報酬"), { "text-anchor": "end", "font-size": 11.5, class: "ink2" }));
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
    if (x1 - x0 > 26) text(svg, (x0 + x1) / 2, sy + 10, run.l ? String(run.l.rank) : T("unpaid", "無報酬"), { "text-anchor": "middle", style: `fill:${run.l ? "#fff" : "var(--ink-2)"};font-size:10px;font-weight:700` });
  }
  halo(text(svg, m.l - 6, sy + 10, T("first*", "1位*"), { "text-anchor": "end", "font-size": 11, class: "ink2" }));
  const cross = el("line", { y1: m.t, y2: H - m.b, stroke: "var(--ink-2)", "stroke-width": 1, visibility: "hidden", "pointer-events": "none" }, svg);
  const layer = el("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b + 22, class: "hit" }, svg);
  layer.addEventListener("pointermove", (e) => {
    const b = svg.getBoundingClientRect(), k = Math.max(0, Math.min(K, ((e.clientX - b.left - m.l) / (W - m.l - m.r)) * K));
    cross.setAttribute("x1", x(k)); cross.setAttribute("x2", x(k)); cross.setAttribute("visibility", "visible");
    const list = [...lines.map((l) => ({ key: KIND[l.s.kind].color, v: at(l, k), label: `${l.rank}. ${title(l.s)}, ${paysShort(l.s)}` })), { key: "var(--surface)", v: 0, label: T("Unpaid governance", "無報酬ガバナンス") }].sort((p, q) => q.v - p.v);
    showTip(e, [{ value: T(`Gain values at ${num(k, 2)}× your settings`, `改善価値を現在設定の ${num(k, 2)}倍 にしたとき`) }, ...list.map((q) => ({ key: q.key, value: signed(q.v), label: q.label }))]);
  });
  layer.addEventListener("pointerleave", () => { hideTip(); cross.setAttribute("visibility", "hidden"); });
  const say = (q) => (Math.abs(q - 1) < 0.005 ? T("as set", "現在設定") : `${num(q, 2)}×`);
  const parts = runs.map((run, i) => {
    const who = run.l ? `${run.l.rank}. ${title(run.l.s)}` : T("unpaid governance", "無報酬ガバナンス");
    if (runs.length === 1) return T(`${who} comes first throughout`, `全範囲で ${who} が1位`);
    return i === 0 ? T(`${who} up to ${say(run.to)}`, `${say(run.to)}まで ${who}`) : i === runs.length - 1 ? T(`${who} beyond ${say(run.from)}`, `${say(run.from)}以上は ${who}`) : T(`${who} from ${say(run.from)} to ${say(run.to)}`, `${say(run.from)}〜${say(run.to)}は ${who}`);
  });
  svg.setAttribute("aria-label", T(
    `Net benefit of the ${lines.length} leading designs shown if every improvement were worth less or more than the weights set. First among the ${lines.length} shown and unpaid: ${parts.join("; ")}.`,
    `上位${lines.length}設計の改善価値を上下させたときの純便益推移。表示した${lines.length}設計と無報酬の中で1位: ${parts.join("、")}。`
  ));
  h("p", { className: "small", style: "margin:4px 0 0" }, host, T(
    `*First among the ${lines.length} shown and unpaid. Other designs may lead at different values. The ${lines.length} current leaders are numbered by rank. At "as set" they stand where the list puts them, and the scale changes only the three gains. A line above zero means the gains outweigh the costs at that valuation.`,
    `*表示した${lines.length}設計と無報酬の中での1位です。評価倍率が変わると、表示外の設計が全体の1位になる場合があります。現在の上位${lines.length}設計を順位番号で示しています。横軸は3つの改善価値のみをまとめて拡大・縮小した倍率です。線が0より上にあれば、その評価基準では便益がコストを上回ります。`
  ));
  for (const l of lines) if (l.r.lock) h("p", { className: "small", style: "margin:4px 0 0" }, host, T(
    `Design ${l.rank} is drawn as if its pay lock holds: ${withLock(l.r, signed(l.r.score))}.`,
    `${l.rank}位の設計は、報酬ロックが機能する前提で描いています: ${withLock(l.r, signed(l.r.score))}。`
  ));
}

// ---------- each measure: the same designs, as a chart or a table ----------
function sortValue(s, key, scenario) {
  if (key === "newest") return submittedAt(s) ? -Date.parse(submittedAt(s)) : null;
  if (key === "name") return title(s).toLowerCase();
  if (key === "net") return ranked().by[s.name].rank;
  if (approvalLabels[key]) {
    const amount = window.Approvals?.amount(s, key);
    return amount == null ? null : -amount;
  }
  const q = val(s, key, scenario);
  return q === null ? null : AX[key].better === "higher" ? -q : q;
}
function annualAmount(amount, ci) {
  if (amount == null) return "–";
  const interval = ci == null || ci === 0 ? "" : " ± " + (ci < 0.5 ? "<1" : num(ci, 0));
  return num(amount, 0) + interval + " ADA";
}
function annualCost(s, sc) {
  return annualAmount(val(s, "annual_cost_ada", sc), s.results[sc].c?.[IX.annual_cost_ada]);
}
function proposerPayout(s, sc) {
  const r = s.results[sc], share = 1 - (NET.designs[s.name].t ?? 1);
  const amount = annualAmount(r.payout * share, r.payoutCi == null ? null : r.payoutCi * share);
  return T(`${amount}/yr paid by proposers`, `提案者負担は年間 ${amount}`);
}
const measureValue = (s, a, sc) => a.name === "annual_cost_ada" ? annualCost(s, sc) : fmt(a.name, val(s, a.name, sc));
function measureView() {
  const v = state.cmp, chart = state.measureAs === "chart";
  const byName = (p, q) => title(p).localeCompare(title(q));
  // Sorting by a simulated measure can put different designs on the same page.
  // Use the same page number and cover every response's rows on its scales.
  const designs = visible();
  const scenarios = AX[v.sort] && !AX[v.sort].exact ? D.meta.scenarios : [state.scenario];
  const orders = scenarios.map(sc => [...designs].sort((p, q) => {
    const a = sortValue(p, v.sort, sc), b = sortValue(q, v.sort, sc);
    if (a === null || b === null) return (a === null) - (b === null) || byName(p, q);
    return (a < b ? -1 : a > b ? 1 : 0) * v.dir || byName(p, q);
  }));
  const all = orders[scenarios.indexOf(state.scenario)];
  const list = page(all, v, state.focusRow, orders[0]);
  $("#measure-count").textContent = shown(v, list.length, all.length);
  pager($("#measure-pager"), all.length, v, measureView, $("#ranking"));
  const host = $(chart ? "#measure-chart" : "#measure-table");
  for (const id of ["#measure-chart", "#measure-table"]) { $(id).textContent = ""; $(id).hidden = $(id) !== host; }
  $("#score-legend").hidden = !chart;
  $("#poll-note").hidden = !$("#show-approvals").checked;
  if (!$("#poll-note").hidden) pollTime();
  if (!all.length) { h("p", { className: "empty" }, host, T("No design matches the filters above.", "絞り込み条件に一致する設計がありません。")); return; }
  if (!chart) return measureTable(host, list);
  const start = v.page * v.per;
  const scaleRows = new Set(orders.flatMap(rows => rows.slice(start, start + list.length)));
  scorecard(host, list, scaleRows);
}
function measureTable(host, list) {
  const v = state.cmp;
  const onSort = (key, dir) => { v.sort = key; v.dir = dir; renderAll(); };
  const table = h("table", { className: "compare" }, host);
  const head = h("tr", {}, h("thead", {}, table));
  sortHeading(h("th", {}, head), T("Design", "設計"), "name", v, onSort, true);
  sortHeading(h("th", { className: "num", title: T("Rank by net benefit, at the weights in the ranking.", "現在の重み付けによる純便益の順位") }, head), T("Rank", "順位"), "net", v, onSort, true);
  for (const a of D.axes) sortHeading(h("th", { className: "num", title: `${a.question}${T(". ", "。")}${a.better === "higher" ? T("More is better.", "高いほど良い。") : T("Less is better.", "低いほど良い。")}` }, head), a.short, a.name, v, onSort, a.better !== "higher");
  if ($("#show-approvals").checked) for (const [key, label] of Object.entries(approvalLabels))
    sortHeading(h("th", { className: "num", title: T("Community approvals in ADA", "コミュニティ賛同の合計ADA") }, head), label, key, v, onSort, false);
  const body = h("tbody", {}, table);
  const by = ranked().by;
  for (const s of list) {
    const tr = h("tr", { className: "pick" + (s.name === state.selected ? " sel" : "") }, body);
    pick(tr, s.name);
    const td = h("td", { className: "design" }, tr);
    const n = h("div", { className: "dname" }, td);
    h("span", { className: "kind", style: `background:${KIND[s.kind].color}` }, n);
    n.appendChild(document.createTextNode(window.communityProposal?.(s.rule)?.title || title(s)));
    h("div", { className: "small" }, td, pays(s) + submissionDate(s) + (s.fork ? T(" · Hard fork required", " · ハードフォーク要") : ""));
    const c = h("td", { className: "num" }, tr, String(by[s.name].rank));
    c.dataset.label = T("Rank", "順位");
    for (const a of D.axes) {
      const cell = h("td", { className: "num" }, tr);
      cell.dataset.label = a.short;
      const t = tone(s, a.name);
      const span = h("span", { className: "cell " + t }, cell);
      const sym = symbol(s, a.name, t);
      if (sym) h("span", { className: "sym", "aria-hidden": "true" }, span, sym);
      span.appendChild(document.createTextNode(measureValue(s, a, state.scenario)));
    }
    if ($("#show-approvals").checked) for (const [key, label] of Object.entries(approvalLabels)) {
      const exact = window.Approvals?.format(s, key);
      const cell = h("td", { className: "num approval-total", "data-label": label, ...(exact ? { title: exact } : {}) }, tr, window.Approvals?.format(s, key, true) ?? "–");
      const count = window.Approvals?.count(s, key);
      h("div", { className: "small" }, cell, count == null ? "–" : T(`${count} keys`, `${count}件の賛同キー`));
    }
  }
}
// One panel per measure, the designs in the table's order, on a scale fitted to the page:
// the mark at the reaction picked, its 95% interval, and a band from weak to strong.
const TONES = JA
  ? [["good", "全反応で改善"], ["good-some", "一部反応で改善"], ["flat", "明確な差なし"], ["bad-some", "一部反応で悪化"], ["bad", "全反応で悪化"]]
  : [["good", "better under every response"], ["good-some", "better under some"], ["flat", "no clear difference"], ["bad-some", "worse under some"], ["bad", "worse under every response"]];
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
  band.appendChild(document.createTextNode(T("weak to strong response", "弱〜強の反応幅")));
  const ci = h("span", {}, host);
  el("line", { x1: 2, x2: 24, y1: 6, y2: 6, stroke: "var(--ink-2)", "stroke-width": 1.25 }, el("svg", { width: 26, height: 12 }, ci));
  ci.appendChild(document.createTextNode(T("95% interval", "95%区間")));
}
function hbar(x0, x1, y, hgt, r = 4) {
  const dir = x1 >= x0 ? 1 : -1, len = Math.abs(x1 - x0);
  r = Math.min(r, len, hgt / 2);
  const top = y - hgt / 2, bot = y + hgt / 2, end = x1 - dir * r;
  if (len < 0.5) return "";
  return `M${x0},${top} H${end} Q${x1},${top} ${x1},${top + r} V${bot - r} Q${x1},${bot} ${end},${bot} H${x0} Z`;
}
function domainFor(a, list) {
  const i = IX[a.name];
  let lo = 0, hi = 0;
  for (const s of list) {
    for (const sc of D.meta.scenarios) {
      const value = val(s, a.name, sc);
      if (value == null) continue;
      const ci = a.exact ? 0 : s.results[sc]?.c?.[i] ?? 0;
      lo = Math.min(lo, (value - ci) * a.factor);
      hi = Math.max(hi, (value + ci) * a.factor);
    }
  }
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
// Measure the actual glyphs, including fallback CJK fonts. Funding always has its own line.
function fitLabel(node, width) {
  if (node.getComputedTextLength() <= width) return;
  const chars = Array.from(node.textContent);
  let lo = 0, hi = chars.length;
  const shorten = n => { node.textContent = chars.slice(0, n).join("").trimEnd() + "…"; };
  while (lo + 1 < hi) {
    const mid = Math.floor((lo + hi) / 2);
    shorten(mid);
    if (node.getComputedTextLength() <= width) lo = mid;
    else hi = mid;
  }
  shorten(lo);
}
function scorecard(host, list, scaleRows) {
  const W = host.clientWidth, wide = W >= 940, by = ranked().by;
  const rowH = 40, top = 46, bottom = 30, gap = 28, lx = 34;
  const labelW = wide ? Math.min(290, W * 0.25) : Math.min(200, W * 0.5);
  const labelRoom = Math.max(1, labelW - lx - 10);
  const height = top + rowH * list.length + bottom;
  const pw = wide ? (W - labelW - gap * (D.axes.length - 1)) / D.axes.length : W - labelW - 8;
  const sel = list.findIndex((s) => s.name === state.selected);
  let svg;
  D.axes.forEach((a, i) => {
    if (!svg || !wide) {
      svg = el("svg", { width: W, height, role: "img", "aria-label": T(`${wide ? "Every measure" : a.short} for the designs on this page, in the order picked. The table has the same numbers.`, `このページの設計を指定の順に並べた${wide ? "全指標" : a.short}のグラフ。表でも同じ数値を確認できます。`) }, host);
      if (!wide) svg.style.marginBottom = "18px";
    }
    const x0 = wide ? labelW + i * (pw + gap) : labelW + 4, labels = !wide || i === 0;
    const dom = domainFor(a, scaleRows), x = scale(dom.lo, dom.hi, x0, x0 + pw);
    const g = el("g", {}, svg);
    text(g, x0, 14, a.short, { class: "ink", "font-weight": 650, "font-size": 13 });
    text(g, x0, 30, `${a.change} · ${a.better === "higher" ? "↑" : "↓"} ${T("better", "良い")}`, { style: "font-size:10.5px" });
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
        const look = { class: mine ? "ink" : "ink2", "font-size": 12, "font-weight": mine ? 650 : 400 };
        text(g, 20, y + 4, String(by[s.name].rank), { "text-anchor": "end", "font-size": 11 });
        el("circle", { cx: 27, cy: y - 6, r: 3.5, fill: KIND[s.kind].color }, g);
        const name = text(g, lx, y - 2, title(s, true), look);
        fitLabel(name, labelRoom);
        const funding = text(g, lx, y + 12, paysShort(s), { class: "funding" });
        if (funding.getComputedTextLength() > labelRoom) {
          funding.setAttribute("lengthAdjust", "spacingAndGlyphs");
          funding.setAttribute("textLength", labelRoom);
        }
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
function effect(s, axis, scenario = "central") {
  if (axis === "annual_cost_ada") {
    const cost = annualCost(s, scenario);
    return T(`${cost}/yr from the Treasury including delivery.`, `配布手数料を含むトレジャリー支出は年間 ${cost}です。`)
      + (s.fee ? " " + proposerPayout(s, scenario) + T(" (95% interval).", "（95%区間）。") : "");
  }
  const q = val(s, axis, scenario);
  const a = AX[axis], base = D.baseline[axis];
  const small = Math.abs(q * a.factor) < a.threshold;
  const threshold = axis === "tau67" ? T(`${num(a.threshold, 1)} DRep`, `${num(a.threshold, 1)}人`) : T(`${num(a.threshold, a.digits)} percentage points`, `${num(a.threshold, a.digits)}ポイント`);
  const practical = small ? T(`Below our practical threshold of ${threshold}; estimated change ${fmt(axis, q)}. `, `推定変化は${fmt(axis, q)}で、実用上の閾値${threshold}未満です。`) : "";
  if (JA) {
    switch (axis) {
      case "participation":
        return practical + `一般的な提案で投票する委任ADAの割合が ${pct(base, 1)} → ${pct(base + q, 1)} に変化。`;
      case "tau67":
        return practical + `投票力の67%超を占めるDRep数が ${num(base, 1)}人 → ${num(base + q, 1)}人に変化${q === 0 ? "" : `（${q > 0 ? "より分散" : "より集中"}）`}。`;
      case "backing":
        return practical + `DRepへの委任ADAに占める自己プレッジの割合が ${pct(base, 2)} → ${pct(base + q, 2)} に変化。`;
      case "split_gain":
        return `試した分裂（${ada(D.meta.outsider)} ADAの外部者による2〜5,000体分裂、または委任者同行の既存DRep2〜20体分裂の最大値）により、グループに振り向けられる総報酬の割合が最大${num(q * 100, 1)}ポイント増えます。`;
      default:
        return fmt(axis, q);
    }
  }
  switch (axis) {
    case "participation":
      return practical + `${pct(base, 1)} → ${pct(base + q, 1)} of delegated ADA votes on a typical action.`;
    case "tau67":
      return practical + `${num(base, 1)} → ${num(base + q, 1)} DReps hold over 67% of the power${q === 0 ? "" : `: power is ${q > 0 ? "more spread out" : "more concentrated"}`}.`;
    case "backing":
      return practical + `${pct(base, 2)} → ${pct(base + q, 2)} of the ADA delegated to DReps is their own pledge.`;
    case "split_gain":
      return `Extra share redirected to the group in tested splits: up to ${num(q * 100, 1)} percentage points of total rewards (largest of an ${ada(D.meta.outsider)}-ADA outsider across 2–5,000 DReps, or an incumbent split 2–20× with cooperating delegators).`;
    default:
      return fmt(axis, q);
  }
}
// Use the diagnostic seed set throughout, including the combined response.
function responseMean(s, axis, scenario) {
  const i = netColumns.indexOf(axis);
  const raw = s.few[D.meta.check_seeds][scenario]?.[i];
  if (raw == null) return s.results[scenario]?.d[IX[axis]];
  return axis === "annual_cost_ada" ? raw * (NET.designs[s.name].t ?? 1) : raw;
}
// Standalone values are sensitivities, not additive or causal shares.
function restsOn(s) {
  const v = netValue();
  const worth = (sc) => NET.gains.reduce((t, a, i) => t + v[i] * responseMean(s, a, sc), 0);
  const parts = D.meta.channels.map((c) => {
    return { c: { ...c, label: JA?.channels[c.name] || c.label }, worth: worth(c.name) };
  });
  const all = worth("central");
  const amounts = parts.map((p) => `${p.c.label} ${millions(p.worth)}M`).join(T(", ", "、"));
  const caveat = s.fee ? T(
    " Fee deterrence is present in every arm. A comparison with the same fee and all responses off is unavailable, so these are not the added effects of each response alone.",
    " すべてのケースに手数料による提案抑止が含まれます。同じ手数料で全反応を無効にした比較はないため、各反応だけの追加効果ではありません。"
  ) : "";
  return {
    parts, all, caveat,
    say: T(
      `Compared with unpaid governance, all four responses together are worth ${millions(all)}M ADA per year before costs. Tested separately on the same ${D.meta.check_seeds} runs at your current weights, the results are ${amounts}. Responses interact, so these values may not add up.`,
      `無報酬に対するコスト控除前の指標価値（百万ADA/年）: ${amounts}、4つすべて同時: ${millions(all)}M。すべて同一シード${D.meta.check_seeds}回と現在の重みで比較。反応は相互作用するため、これらは同時効果に占める割合ではありません。`
    ) + caveat,
  };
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
    row.cells.forEach((x, i) => {
      const cell = h("td", { className: i ? "num" : "" }, r, x);
      if (i === 1 && row.score) lockNote(row.score, cell);
    });
  }
}
function submittedAt(s) {
  return window.communityProposal?.(s.rule)?.created || s.proposal?.submitted;
}
function submissionDate(s) {
  return submittedAt(s) ? T(" · Submitted ", " · 提出日 ") + date(submittedAt(s), false) : "";
}
function scoreSummary(host, s, expanded = false) {
  const r = ranked().by[s.name];
  const box = h("div", { className: "score-summary" }, host);
  const score = (v, ci) => `${millions(v)}M ± ${num(ci / 1e6, 2)}M` + T(" ADA/yr", " ADA/年");
  h("div", {}, box, T("Net benefit · Medium response", "純便益 · 中程度の反応"));
  h("strong", {}, box, score(r.score, r.ci));
  if (r.lock) {
    h("div", {}, box, T("This assumes the lock on pay holds. Nobody has tested that.", "報酬ロックが機能する前提の値です。実際に機能するかは検証されていません。"));
    r.lock.by.forEach((v, i) => h("div", {}, box, pretty(LOCK_CASES[i]) + " · " + score(v, r.lock.half[i])));
  }
  const custom = state.rank.pos.some(Boolean);
  h("div", {}, box, T(`Rank ${r.rank} of ${DES.length}`, `${DES.length}件中${r.rank}位`)
    + (custom ? T(" (custom weights)", "（カスタム重み）") : "")
    + (r.ties && r.rank > 1 ? T(" · Tied for first", " · 1位と同率圏") : ""));
  if (state.scenario !== NET.score_scenario) {
    const i = D.meta.scenarios.indexOf(state.scenario);
    const { half } = Ranking.score(NET.designs[s.name], netValue(), netLoss());
    h("div", {}, box, SCEN[state.scenario] + " · " + score(r.by[i], half[i]));
  }
  const warning = h("details", { className: "loss-check warning-" + r.floorState }, box);
  h("summary", {}, warning, WARNING[r.floorState]);
  const note = h("p", { className: "small" }, warning, warningText(r) + " ");
  h("a", { href: "methods.html#ranking-by-net-benefit-rankingpy" }, note, T("Method", "計算方法"));
  const cap = captureRise(s);
  if (cap) {
    const capNote = h("details", { className: "loss-check warning-overlap" }, box);
    h("summary", {}, capNote, T(`Score rises under capture (${pct(cap.take)} newcomer share)`, `大口占有でスコア上昇（新規参入者${pct(cap.take)}）`));
    h("p", { className: "small" }, capNote, captureRiseText(cap));
  }
  if (expanded) h("p", { className: "small" }, box, T(
    "± shows the 95% simulation interval. A shared link opens the design with default settings for a new visitor.",
    "±は95%シミュレーション区間です。共有リンクから新たに開く場合は初期設定が使われます。"));
}
function detail() {
  const host = $("#detail");
  host.textContent = "";
  const s = BY[state.selected];
  if (!s) return;
  const kind = $("#drawer-kind");
  kind.textContent = "";
  h("span", { className: "dot", style: `display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;background:${KIND[s.kind].color}` }, kind);
  const source = s.proposal?.issue ? "#" + s.proposal.issue + (s.proposal.author ? " · @" + s.proposal.author : "") : s.rule;
  kind.appendChild(document.createTextNode(KIND[s.kind].label + " · " + source));
  h("h2", { id: "detail-title" }, host, window.communityProposal?.(s.rule)?.title || title(s));
  h("p", { className: "desc" }, host, words(s));
  h("p", { className: "small" }, host, pays(s) + submissionDate(s));
  const r = ranked().by[s.name];
  scoreSummary(host, s, true);

  section(host, T("What it changes", "無報酬からの変化"), SCEN[state.scenario] + T(" compared with unpaid governance.", "で無報酬と比較。"));
  const eff = h("ul", { className: "effects" }, host);
  for (const a of D.axes) {
    const t = tone(s, a.name);
    const li = h("li", { className: t.startsWith("good") ? "good" : t.startsWith("bad") ? "bad" : "" }, eff);
    h("span", { className: "ico", "aria-hidden": "true" }, li, symbol(s, a.name, t) || "₳");
    const box = h("div", {}, li);
    h("div", { className: "what" }, box, a.short);
    h("div", { className: "say" }, box, effect(s, a.name, state.scenario));
    if (!a.exact && !(a.name === "annual_cost_ada" && NET.designs[s.name].t === 0)) {
      const range = D.meta.scenarios.map((sc) => `${SCEN_SHORT[sc]} ${measureValue(s, a, sc)}`).join(" · ");
      h("div", { className: "range" }, box, range + (t.endsWith("some") ? T(" · depends on the response", " · 反応の強さに依存") : ""));
    }
  }

  window.Approvals?.render(h("section", { className: "approvals" }, host), s);

  // what it would take
  section(host, T("What it would take", "実装・運用に必要な条件"));
  const ul = h("ul", { className: "effects" }, host);
  const item = (good, what, say) => {
    const li = h("li", { className: good === true ? "good" : good === false ? "bad" : "" }, ul);
    h("span", { className: "ico", "aria-hidden": "true" }, li, good === true ? "✓" : good === false ? "!" : "•");
    const box = h("div", {}, li);
    h("div", { className: "what" }, box, what);
    if (say) h("div", { className: "say" }, box, say);
  };
  if (s.fork) item(false, T("Hard fork required", "ハードフォークが必要"), T(
    "Requires a Cardano ledger change beyond the CIP-159 direct deposits assumed across all simulations.",
    "全シミュレーションで前提としているCIP-159直接入金に加え、Cardanoレジャー自体の変更が必要です。"
  ));
  const both = s.fee && s.budget;
  item(null, both ? T("Paid by the treasury and proposers", "トレジャリーと提案者手数料が財源") : s.fee ? T("Paid by proposers", "提案者手数料が財源") : T("Paid from the treasury", "トレジャリー資金が財源"), both
    ? T(
      `A fee kept from each proposer's deposit is added to the Treasury budget. Fees pay for about ${pct(s.facts.fee_share)} of the money. Only the Treasury's part counts as Treasury cost. Fewer proposals also mean the budget is spread over fewer votes, which raises the score by itself.`,
      `提案者のデポジットから徴収する手数料をトレジャリー予算に上乗せします。財源の約${pct(s.facts.fee_share)}が手数料です。トレジャリー支出に計上するのはトレジャリーの負担分のみです。提案が減ると同じ予算がより少ない票に配分されるため、それだけでもスコアが上がります。`
    )
    : s.fee ? T(
      "Proposers fund rewards from their deposits. In the model, higher fees deter more proposals, so there are fewer governance actions. Lower fees allow more proposals but leave a smaller reward pot.",
      "提案者のデポジットの一部を報酬に充てます。モデルでは手数料が高いほど提案が減り、ガバナンスアクションも少なくなります。手数料が低いほど提案は増えますが、報酬の原資は小さくなります。"
    )
    : T(
      "The Treasury pays for rewards and delivery. Each ADA spent counts once.",
      "報酬と配布手数料をトレジャリーから支払い、支出1 ADAをそのまま1 ADAとして計上します。"
    ));
  if (s.fee) {
    item(null, T("What the score leaves out", "スコアに含まれない影響"), T(
      "Proposers could include fees in Treasury Withdrawal requests. Ratified withdrawals made up 42% of past actions (70 of 167). The score excludes this indirect cost and the value of deterred proposals, including non-Treasury actions.",
      "トレジャリー引き出しの申請額に手数料が上乗せされる可能性があります。可決された引き出しは過去の全167件中70件（約42%）です。この間接費用や、引き出し以外も含めて見送られた提案の価値はスコアに含めません。"
    ));
    if (s.forgone != null && s.forgone > 0) item(null, T("Proposals forgone", "抑止が見込まれる提案数"), T(
      `${num(s.forgone, 1)} expected actions a year (${pct(1 - 0.5 ** (s.fee / D.meta.fee_halving))}). Harm of ${ada(Math.max(0, r.score) / s.forgone)} ADA per forgone action would exhaust a positive net benefit at these weights${r.score <= 0 ? " (the score is already nonpositive)" : ""}.`,
      `年間約${num(s.forgone, 1)}件（${pct(1 - 0.5 ** (s.fee / D.meta.fee_halving))}）の提案が抑止される見込みです。現在の重みでは、失われる1提案あたりの損失が${ada(Math.max(0, r.score) / s.forgone)} ADAを超えるとプラスの純便益が相殺されます${r.score <= 0 ? "（現在のスコアはすでに0以下です）" : ""}。`
    ));
  }
  item(null, T("On-chain data required", "必要なオンチェーンデータ"), s.inputs.map((x) => JA?.inputs[x] || x).join(T("; ", "、")) + T(".", "。"));
  item(s.pledge ? false : true, s.pledge ? T("DReps must declare pledge accounts", "DRepによるプレッジ口座の申告が必要") : T("No pledge declarations needed", "プレッジ口座の申告は不要"), s.pledge
    ? T("Pledge is not a ledger concept: each DRep must sign for the accounts it counts as its own.", "プレッジはレジャー上の概念ではないため、各DRepが自己保有口座に署名して申告する必要があります。")
    : T("Uses only data already visible on chain.", "すでにオンチェーンで確認できるデータのみを使用します。"));
  const rest = restsOn(s);
  item(null, T("How each response changes the outcome", "コスト控除前の反応比較（符号付き）"), rest.say);
  const rawNotes = JA ? JA.notes(full(s)) : Checks.notes(full(s));
  for (const n of rawNotes) {
    if (s.pledge && (n.startsWith("Pledge is not a ledger concept") || n.startsWith("プレッジはレジャー上の概念"))) continue;
    item(null, T("Note", "注意点"), n);
  }

  // the same rule at every budget
  const same = DES.filter((q) => q.rule === s.rule).sort((p, q) => (p.fee - q.fee) || (p.budget - q.budget));
  if (same.length > 1) {
    section(host, s.fee && !s.budget ? T("Fee comparison", "手数料水準ごとの比較") : T("Budget comparison", "予算規模ごとの比較"));
    smallTable(host, [T("Funding", "財源"), T("Net benefit", "純便益"), T("Rank", "順位")], same.map((q) => {
      const x = ranked().by[q.name];
      return { name: q.name === s.name ? null : q.name, self: q.name === s.name, score: x, cells: [pays(q), `${signed(x.score)} ±${ada(x.ci)}`, String(x.rank)] };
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
    section(host, T("Related designs", "関連する設計"));
    smallTable(host, [T("Design", "設計"), T("Net benefit", "純便益"), T("Rank", "順位")], [base, ...built].filter(Boolean).map((q) => {
      const x = ranked().by[q.name];
      return { name: q.name, score: x, cells: [`${title(q)}, ${paysShort(q)}`, signed(x.score), String(x.rank)] };
    }), true);
  }

  // deeper diagnostics: folded by default so voters see essentials first
  const f = s.facts;
  const moreSpend = h("details", { className: "more", style: "margin-top:20px" }, host);
  h("summary", {}, moreSpend, T("Annual net benefit and spending", "年間純便益と支出の内訳"));
  const netRows = D.meta.scenarios.map((sc, i) => ({ cells: [SCEN[sc], signed(r.by[i]) + (sc === NET.score_scenario ? ` ±${ada(r.ci)}` : "")] }));
  r.lock?.by.forEach((v, i) => netRows.push({ cells: [SCEN[NET.score_scenario] + T(", ", "・") + LOCK_CASES[i], `${signed(v)} ±${ada(r.lock.half[i])}`] }));
  if (r.short !== null) netRows.push({ cells: [T(`First ${MONTHS(D.meta.short_epochs)} months (medium)`, `最初の${MONTHS(D.meta.short_epochs)}か月（中程度の反応）`), `${signed(r.short)} ±${ada(r.shortCi)}`] });
  smallTable(moreSpend, [T("Scenario", "シナリオ"), T("Net benefit (ADA/yr)", "純便益（ADA/年）")], netRows);
  h("p", { className: "small", style: "margin:10px 0 6px" }, moreSpend, T(
    "Snapshot applies the rule to today’s votes. Simulated spending includes delivery fees and behavioural responses (± = 95% interval).",
    "スナップショットは今日の投票状況にルールを適用した試算です。シミュレーション支出には配布手数料と行動変化が含まれます（±は95%区間）。"
  ));
  smallTable(moreSpend, [T("Funding and spending", "財源と支出"), T("ADA per year", "年間ADA")], [
    { cells: [both ? T("Budget ceiling and expected fees", "予算上限と想定手数料") : s.fee ? T("Expected fee funding", "想定手数料財源") : T("Budget ceiling", "予算上限"), ada(f.annual_budget_ceiling_ada)] },
    { cells: [T("Today’s allocation, annualised", "今日の配分額（年換算）"), ada(f.annual_snapshot_cost_ada)] },
    ...D.meta.scenarios.map((sc) => ({ cells: [
      SCEN[sc] + T(" · Treasury cost", "・トレジャリー支出"), annualCost(s, sc)
    ] })),
    ...(s.fee ? D.meta.scenarios.map(sc => ({ cells: [
      SCEN[sc] + T(" · total payouts", "・総支給額"), annualAmount(s.results[sc].payout, s.results[sc].payoutCi)
    ] })) : []),
  ]);

  const pair = ranked().outreach[s.name];
  if (pair) {
    const moreReach = h("details", { className: "more" }, host);
    h("summary", {}, moreReach, T("Promotion sensitivity (if DReps advertise)", "広報効果の感度比較"));
    h("p", { className: "small" }, moreReach, T(
      `Compares net benefit over ${pair.n} matched runs when DReps spend rewards on promotion to attract delegators versus when promotion has no effect. A positive change means this design scores higher when promotion has no effect.`,
      `同一条件の${pair.n}回実行で、DRepの報酬による広報が委任を集める場合と集めない場合の純便益を比較しています。差がプラスなら、広報効果がない場合に評価が上がる設計です。`
    ));
    smallTable(moreReach, [T("Assumption", "仮定"), T("Net benefit (M ADA/yr)", "純便益（百万ADA/年）"), T("Rank", "順位")], reachLabels.map((label, i) =>
      ({ cells: [label, estimate(pair.by[i], pair.half[i]), pair.rank[i] || "–"] })));
  }

  const moreSplit = h("details", { className: "more" }, host);
  h("summary", {}, moreSplit, T("Concentration, payouts and Sybil split details", "報酬の集中度・支給状況・シビル分裂の詳細"));
  h("p", { className: "small" }, moreSplit, T(
    `Only the extra group share enters the net benefit score. Each figure bounds only the tested strategy and identity count (${ada(D.meta.outsider)}-ADA outsider across 2–5,000 DReps; incumbents split 2–20× with cooperating delegators; 75-identity sensitivity shown below). Operator receipts include awards and yield on traced self-stake. Each test finds its own worst-case actor, so do not add them.`,
    `純便益スコアに反映されるのは「グループ全体の分裂上乗せ」のみです。各数値は試した攻撃とID数（${ada(D.meta.outsider)} ADAの外部者2〜5,000体、委任者同行の既存DRep2〜20体、下に75体感度）の範囲に限られます。運営者本人の数値にはDRep報酬と追跡自己プレッジへの利回りを含みます。各テストは個別に最悪ケースを探すため、合算しないでください。`
  ));
  const capture = captureContext(s);
  const points = (x) => num(x * 100, 1) + T(" pp", " pt");
  const countsMatter = s.scheme.min_delegators || s.scheme.basis === "delegators";
  const rowsSplit = [
    { cells: [T("Ten best-paid DReps’ share of today’s awards", "今日のDRep報酬における上位10人のシェア"), pct(capture.top, 1)] },
    { cells: [T("Wealthy newcomer, largest annual share (medium stress tests)", "大口新規参入者の最大年間シェア（中程度ストレステスト）"), pct(capture.gross, 1)] },
    { cells: [T("Extra group share from splitting, scored", "分裂によるグループ追加シェア（スコア反映）"), points(capture.extra)] },
  ];
  if (f.operator_extra != null) rowsSplit.push({ cells: [T("Operator gain, equal split with followers", "運営者本人の上乗せ（委任者同行の均等分裂）"), points(f.operator_extra)] });
  if (!countsMatter && f.self_move_extra != null) {
    rowsSplit.push({ cells: [T("Operator gain, moving only traced self-stake", "運営者本人の上乗せ（追跡自己プレッジのみ移動）"), points(f.self_move_extra)] });
    if (f.self_move_rank) rowsSplit.push({ cells: [T(`Operator share at rank ${f.self_move_rank}, before → after`, `順位${f.self_move_rank}位での運営者シェア（前後）`), `${pct(f.self_move_base_share, 1)} → ${pct(f.self_move_split_share, 1)}`] });
    rowsSplit.push({ cells: [T("Operator gain, shedding outside delegation", "運営者本人の上乗せ（外部委任を除外した場合）"), points(f.self_shed_extra)] });
  }
  if (f.split75_extra != null) rowsSplit.push({ cells: [T("Group gain with 75 equal identities (sensitivity)", "75体分裂時のグループ上乗せ（感度確認）"), points(f.split75_extra)] });
  smallTable(moreSplit, [T("Test", "テスト項目"), T("Share or gain", "割合・上乗せ")], rowsSplit);
  h("p", { className: "small" }, moreSplit, countsMatter
    ? T("Self-move and shedding tests are unavailable when the rule uses delegator counts.", "委任者数を使うルールでは、自己プレッジ移動・外部委任除外テストは適用外です。")
    : T("Outside delegators stay put in the self-stake test. Similar gains from shedding delegation suggest a new identity may not be needed, though an operator cannot easily shed delegators.", "自己プレッジ移動テストでは外部委任者は元のDRepに残ります。外部委任を外すだけでも同等の増加が出る場合、新IDを作らずとも有利になる構造を示しますが、実運用で委任者を任意に外すのは困難です。"));
  if (f.reference_spend_ada != null) {
    const reference = f.reference_spend_ada;
    const amount = (x) => num(x, 0) + " ADA" + (reference > 0 ? ` (${pct(x / reference, 1)})` : "");
    h("p", { className: "small" }, moreSplit, T(
      `Across equal splits, the largest extra receipts per epoch are ${amount(f.incumbent_cash_gain_ada)} for an incumbent group and ${amount(f.operator_cash_gain_ada)} for an operator, relative to today’s payout of ${num(reference, 0)} ADA per epoch. Splitting can change total spending.`,
      `均等分裂における1エポックあたりの最大増収は、既存DRepグループで ${amount(f.incumbent_cash_gain_ada)}、運営者本人で ${amount(f.operator_cash_gain_ada)} です（基準となる今日の1エポック総支給額は ${num(reference, 0)} ADA）。分裂によって総支出額自体が変わることもあります。`
    ));
  }
  const dl = h("dl", { className: "facts" }, moreSplit);
  const row = (k, q) => { h("dt", {}, dl, k); h("dd", {}, dl, q); };
  row(T("DReps paid today", "今日の支給対象DRep数"), num(f.paid_dreps, 0));
  if (f.max_award !== null) row(T("Largest award per epoch", "1エポック最大支給額"), ada(f.max_award) + " ADA");
  row(T(`An outsider with ${ada(D.meta.outsider)} ADA could take`, `${ada(D.meta.outsider)} ADA保有の外部者が得られる割合`), T(
    `${pct(f.newcomer_capture)} (as ${num(f.newcomer_identities || 0, 0)} DRep${f.newcomer_identities === 1 ? "" : "s"})`,
    `${pct(f.newcomer_capture)}（${num(f.newcomer_identities || 0, 0)}体のDRepとして）`
  ));
  row(T("…of which from splitting", "うち分裂による上乗せ分"), pct(f.newcomer_extra));
  row(T("Incumbent group extra share (2–20 split)", "既存DRepグループの分裂上乗せ（2〜20体）"), f.incumbent_extra >= 0.005 ? T(`${pct(f.incumbent_extra)} (rank ${f.incumbent_rank}, into ${f.incumbent_parts})`, `${pct(f.incumbent_extra)}（${f.incumbent_rank}位、${f.incumbent_parts}体分裂）`) : "0%");
  row(T("Voting power kept", "維持される投票力"), pct(f.power_kept));
  if (f.fee_share) row(T("Paid by fees", "手数料による財源比率"), pct(f.fee_share));
  if (f.paid_delegators) row(T("Delegating accounts paid today", "今日の支給対象委任口座数"), num(f.paid_delegators, 0));
  if (s.pay) row(T("Payments a year", "年間の支払い件数"), num(s.pay * YEAR, 0));

  const moreStress = h("details", { className: "more" }, host);
  h("summary", {}, moreStress, T("Single-response breakdown and stress tests", "単一反応の内訳とストレステスト"));
  h("p", { className: "small" }, moreStress, T(
    `Each response enabled at medium strength, then all four together, over ${num(D.meta.check_seeds, 0)} matched runs (main ranking uses ${seedCount(NET.score_scenario)} runs). Values are relative to unpaid at your current weights. Net benefit subtracts Treasury cost and the split penalty from the outcome value. Responses interact, so standalone values are not causal shares.`,
    `各反応を1つずつ「中」の強さで有効にした場合と、4つ同時の場合を${num(D.meta.check_seeds, 0)}回の同一シードで比較（通常の順位付けは${seedCount(NET.score_scenario)}回）。現在の重みで無報酬との差を示します。純便益は指標価値からトレジャリー支出と分裂ペナルティを差し引いた額です。反応は相互作用するため、単独の値は因果的な寄与割合ではありません。`
  ));
  if (rest.caveat) h("p", { className: "small" }, moreStress, rest.caveat.trim());
  smallTable(moreStress, [T("Response", "反応チャネル"), T("Before costs (M ADA/yr)", "コスト控除前（百万ADA/年）"), T("Net benefit (M ADA/yr)", "純便益（百万ADA/年）")], [...rest.parts.map((p) => ({ cells: [p.c.label, millions(p.worth), millions(netIn(s, p.c.name))] })), { self: true, cells: [T("All four together", "4つすべて同時"), millions(rest.all), millions(netIn(s, "central"))] }]);
  if (D.meta.stress.length) {
    h("p", { className: "small", style: "margin:12px 0 6px" }, moreStress, T(
      "Each stress test changes one assumption on matched runs. A newcomer’s own pledge can raise net benefit even when it collects most of the rewards.",
      "仮定を1つだけ変えた同一シード比較です。大口新規参入者の自己プレッジは自己プレッジ指標を押し上げるため、報酬の大部分を獲得しても純便益が上がる場合があります。"
    ));
    smallTable(moreStress, [T("Stress test", "ストレステスト"), T("Runs", "回数"), T("Net benefit", "純便益"), T("Change", "変化"), T("Newcomer takes", "新規参入者のシェア")], D.meta.stress.map((t) => {
      const q = netIn(s, t.name), b = netIn(s, t.base, t.seeds), res = s.results[t.name];
      const lbl = JA ? `${JA.stressLabel(t)}（${SCEN_SHORT[t.base]}）` : `${t.label} (${SCEN_SHORT[t.base].toLowerCase()} responses)`;
      return { cells: [lbl, num(t.seeds, 0), signed(q), signed(q - b), t.whale && res ? pct(res.take) : ""] };
    }));
  }

  const more1 = h("details", { className: "more" }, host);
  h("summary", {}, more1, T("All numbers by response strength", "反応の強さごとの詳細数値"));
  const rows = D.axes.map((a) => ({ cells: [a.short, ...D.meta.scenarios.map((sc) => {
    const q = s.results[sc], i = IX[a.name];
    if (a.name === "annual_cost_ada") return annualCost(s, sc);
    const ci = q && q.c && q.c[i] !== null && !a.exact ? ` ± ${num(q.c[i] * a.factor, a.digits)}` : "";
    return q ? fmt(a.name, q.d[i], !a.exact) + ci : "–";
  })] }));
  smallTable(more1, [T("Change from unpaid", "無報酬からの変化"), ...D.meta.scenarios.map((sc) => SCEN_SHORT[sc])], rows);
  h("p", { className: "small" }, more1, T(
    `± is the 95% simulation interval over ${seedSchedule()} runs, paired with unpaid governance on identical seeds within each scenario. Diagnostics use ${[...new Set([D.meta.check_seeds, ...D.meta.stress.map((t) => t.seeds)])].sort((a, b) => a - b).join(" or ")} runs.`,
    `±は${seedSchedule()}のシミュレーション実行（無報酬と同一シードのペア比較）から求めた95%区間です。診断テストは${[...new Set([D.meta.check_seeds, ...D.meta.stress.map((t) => t.seeds)])].sort((a, b) => a - b).join("回または")}回実行しています。`
  ));

  const on = D.form.fields.filter((fd) => fd.name in s.scheme && fd.name !== "budget_ada");
  if (on.length) {
    const more3 = h("details", { className: "more" }, host);
    h("summary", {}, more3, T(`Rule settings (${on.length} non-default)`, `ルールの設定値（初期値以外 ${on.length}項目）`));
    const dl3 = h("dl", { className: "facts" }, more3);
    for (const fd of on) { h("dt", {}, dl3, JA?.fields[fd.name]?.short || fd.short); h("dd", {}, dl3, setting(fd, s.scheme[fd.name])); }
  }
  if (s.refs.length) {
    section(host, T("Sources", "参考資料"));
    const refs = h("ul", { className: "notes" }, host);
    for (const x of s.refs) {
      const away = /^https?:/.test(x.url) ? { target: "_blank", rel: "noopener" } : {};
      h("a", { href: x.url, ...away }, h("li", {}, refs), JA?.sources[x.title] || x.title);
    }
  }
  if (s.proposal) {
    const p = s.proposal;
    const submitted = submittedAt(s);
    const box = h("div", { style: "margin-top:16px" }, host);
    const line = h("div", { className: "small" }, box, JA
      ? (p.author ? `提案者: ${p.author}` : "匿名提案") + (submitted ? `（${date(submitted, false)}）` : "")
      : (p.author ? `Proposed by ${p.author}` : "Proposed anonymously") + (submitted ? `, ${date(submitted, false)}` : ""));
    // Link to the author's original hypothesis on GitHub.
    if (p.issue && D.meta.repository) {
      line.appendChild(document.createTextNode(T(". The idea behind it: ", "。提案の背景: ")));
      h("a", { href: `${D.meta.repository.replace(/\/$/, "")}/issues/${p.issue}`, target: "_blank", rel: "noopener" }, line, T(`issue #${p.issue}`, `Issue #${p.issue}`));
    }
    if (p.hypothesis) h("div", { className: "quote" }, box, p.hypothesis);
  }
  const act = h("div", { className: "actions", style: "margin-top:20px" }, host);
  h("a", { className: "primary", href: "propose.html#from=" + encodeURIComponent(s.name) }, act, T("Propose a variation", "このルールを基に改良案を作る"));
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
  for (const [c, label] of (JA
    ? [["var(--div-worse)", "無報酬より悪化"], ["var(--div-mid)", "実用上の閾値未満"], ["var(--div-better)", "無報酬より改善"]]
    : [["var(--div-worse)", "worse than unpaid"], ["var(--div-mid)", "below the practical threshold"], ["var(--div-better)", "better than unpaid"]])) {
    const span = h("span", {}, legend);
    const svg = el("svg", { width: 14, height: 12 }, span);
    el("rect", { x: 0, y: 0, width: 14, height: 12, rx: 3, fill: c, stroke: "var(--ring)" }, svg);
    span.appendChild(document.createTextNode(label));
  }
  h("span", {}, legend, T("darker: a larger change", "色が濃いほど変化が大きい"));
}

// ---------- which reaction each result rests on ----------
function heat() {
  for (const b of $("#heat-axis").children) b.setAttribute("aria-pressed", b.dataset.a === state.heat);
  const host = $("#heat");
  host.textContent = "";
  const a = AX[state.heat];
  const cols = [...D.meta.channels.map((c) => ({ ...c, label: JA?.channels[c.name] || c.label })), { name: "central", label: T("All four together", "4つすべて同時") }];
  const v = state.heatv;
  const sign = a.better === "higher" ? 1 : -1;
  let all = visible().filter((s) => cols.every((c) => s.results[c.name]));
  const values = all.flatMap((s) => cols.map((c) => responseMean(s, a.name, c.name)));
  const max = Math.max(...values.map(Math.abs), 1e-12);
  if (v.sort) {
    const key = (s) => (v.sort === "name" ? title(s).toLowerCase() : -sign * responseMean(s, a.name, v.sort));
    all = [...all].sort((p, q) => { const x = key(p), y = key(q); return (x < y ? -1 : x > y ? 1 : 0) * v.dir || title(p).localeCompare(title(q)); });
  }
  const rows = page(all, v);
  const threshold = fmt(a.name, a.threshold / a.factor, false);
  $("#heat-count").textContent = shown(v, rows.length, all.length) + T(` (the filters above apply). Every column: ${D.meta.check_seeds} matched runs. Grey: below our practical threshold (${threshold}), not a test of statistical uncertainty.`, `（上の絞り込みが反映されます）。全列が同一シード${D.meta.check_seeds}回の比較。灰色は実用上の閾値（${threshold}）未満を示し、統計的不確かさの判定ではありません。`);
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
      const q = responseMean(s, a.name, c.name);
      const meaningful = Math.abs(q * a.factor) >= a.threshold;
      const t = meaningful ? Math.min(1, Math.abs(q) / max) : 0;
      const share = Math.round(10 + 35 * t);
      const pole = sign * q > 0 ? "var(--div-better)" : "var(--div-worse)";
      const td = h("td", { className: "num" }, tr, fmt(a.name, q, a.name !== "annual_cost_ada"));
      td.style.background = meaningful ? `color-mix(in oklab, ${pole} ${share}%, var(--div-mid))` : "var(--div-mid)";
      td.style.color = "var(--ink)";
      td.style.borderBottom = "2px solid var(--surface)";
      td.style.borderLeft = "2px solid var(--surface)";
    }
  }
}

// ---------- does the model match history? ----------
let validInfo = [];
function validation() {
  const v = D.meta.validation, newest = v.starts[v.starts.length - 1];
  const off = (c, e) => c.kind === "relative" ? pct(e, 1) : `${num(e * 100, 2)}${T(" points", " pt")}`;
  const signed = (c, e) => (e > 0 ? "+" : "−") + off(c, Math.abs(e));
  const misses = D.checks.filter((c) => Math.abs(c.latest.error) > c.tolerance);
  $("#valid-note").textContent = JA
    ? `無報酬ガバナンスのモデルを過去${v.starts.length}期間で検証しました。`
      + (v.passed ? "平均誤差はすべて許容範囲内に収まっています。" : "一部の平均誤差が許容範囲を超えました。")
      + (misses.length ? "直近期間の予測では一部指標が基準を外れました。" : "")
      + "なお、報酬に対する行動変化は仮定のままです。"
    : `We tested unpaid governance over ${v.starts.length} historical periods. `
      + (v.passed ? "Average errors stayed within limits." : "Some average errors exceeded their limits.")
      + (misses.length ? " The latest forecast missed some targets." : "")
      + " Responses to rewards remain assumptions.";
  $("#valid-details").textContent = JA
    ? `直近予測: エポック ${newest + 1}〜${newest + v.epochs}。`
      + (misses.length ? `許容超過: ${misses.map(c => `${JA.checks[c.metric] || c.metric}（${signed(c, c.latest.error)}）`).join("、")}。` : "すべて許容範囲内でした。")
    : `Latest forecast · epochs ${newest + 1}–${newest + v.epochs}. `
      + (misses.length ? `Errors above the limits · ${misses.map(c => `${c.metric} (${signed(c, c.latest.error)})`).join(", ")}.` : "All errors were within limits.");
  const aligned = (v.diagnostics || []).find((c) => c.metric === "tau67_second_half");
  const participation = (v.diagnostics || []).find((c) => c.metric === "participation");
  if (aligned && participation) {
    $("#valid-details").textContent += JA
      ? `参加率の誤差は ${signed(participation, participation.latest.error)} でした。後半の67%超DRep数は予測 ${num(aligned.latest.simulated, 1)}人 に対し実績 ${num(aligned.latest.observed, 1)}人 でした（これら2項目は合否基準外）。`
      : ` The participation error was ${signed(participation, participation.latest.error)}. In the second half, the model expected ${num(aligned.latest.simulated, 1)} DReps to hold over 67% of power and observed ${num(aligned.latest.observed, 1)}. These two checks do not affect the pass criteria.`;
  }
  validInfo = JA ? [
    "報酬ありのシミュレーションを信頼する前に、まず報酬なしの世界でモデルを検証します。",
    `直近の動向は最大${v.window}エポック、投票低下は各時点の全投票履歴を使って当てはめ、その先${v.epochs}エポック（${v.seeds}回実行）を予測します（開始エポック: ${v.starts.join(", ")}）。`,
    "「平均誤差」は各期間の誤差絶対値の平均です。「変化なし仮定」の誤差と並べて比較できます。",
    "過去の口座構成は現在の口座構成から再構築しているため、将来の情報が含まれる可能性があります。",
    "検証期間は互いに重複し、モデル設計の判断にも使われています。エポック673で凍結した別途の将来予測は、713で40エポック地点、746で1年地点に到達します。",
    "帯は40経路の中央95%範囲です。経路数が少ないため端の精度には限界があります。各設計の横にある±はシミュレーション乱数誤差のみを示します。",
  ] : [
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
      const pLabel = JA?.checks[p.label] || p.label;
      const W = box.clientWidth || 280, H = 190, m = { l: 44, r: 10, t: 24, b: 26 };
      const svg = el("svg", { width: W, height: H, role: "img", "aria-label": pLabel }, box);
      text(svg, 0, 13, pLabel, { class: "ink", "font-weight": 650, "font-size": 13 });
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
          { label: T(`epoch ${ep[i]}`, `エポック ${ep[i]}`) },
          { key: "var(--ink)", value: num(p.observed[i], d), label: T("what happened", "メインネット実績") },
          { key: "var(--c1)", value: num(p.mean[i], d), label: T(`model average (${num(p.low[i], d)}–${num(p.high[i], d)})`, `モデル平均（${num(p.low[i], d)}〜${num(p.high[i], d)}）`) },
        ]);
      });
      layer.addEventListener("pointerleave", () => { hideTip(); cross.setAttribute("visibility", "hidden"); });
    }
  }
  const tbl = $("#checks");
  tbl.textContent = "";
  const table = h("table", {}, tbl);
  const head = h("tr", {}, h("thead", {}, table));
  const colsCheck = JA
    ? ["指標", "平均誤差", "変化なし仮定", "許容上限", "直近予測", "直近3回平均", "最大誤差（開始）", "95%帯内", "判定"]
    : ["Measure", "Typical error", "If nothing changed", "Allowed", "Newest forecast", "Last 3, typical", "Worst miss (start)", "Inside 95% of runs", "Result"];
  for (let i = 0; i < colsCheck.length; i++) h("th", { className: i === 0 || i === colsCheck.length - 1 ? "" : "num" }, head, colsCheck[i]);
  const body = h("tbody", {}, table);
  for (const c of D.checks) {
    const tr = h("tr", {}, body);
    h("td", {}, tr, JA?.checks[c.metric] || c.metric);
    for (const t of [off(c, c.error), off(c, c.no_change), off(c, c.tolerance), signed(c, c.latest.error), off(c, c.recent_three_error), `${signed(c, c.worst_error)} (${c.worst_start})`, T(`${c.inside} of ${v.starts.length}`, `${v.starts.length}中${c.inside}`)]) h("td", { className: "num" }, tr, t);
    h("span", { className: c.passed ? "mark-good" : "mark-bad" }, h("td", {}, tr), c.passed ? T("✓ pass", "✓ 合格") : T("✕ FAIL", "✕ 不合格"));
  }
}

// ---------- glossary ----------
function glossary() {
  const m = D.meta;
  const terms = JA ? JA.glossary(m, ada, num, MONTHS) : [
    ["Unpaid governance", `The baseline simulating ${MONTHS(m.epochs)} months of governance without rewards, fitted to Cardano’s voting and delegation history.`],
    ["Design", `One reward rule paired with an annual budget (${m.budgets.map(x => ada(x)).join(", ")} ADA) or a proposer fee (${m.fees.map(x => num(x, 0)).join(", ")} ADA per action). A few rules add a ${num(m.top_up_fee, 0)} ADA fee to each budget.`],
    ["Grid, ideas and proposals", "Grid designs systematically combine core building blocks. Ideas test named proposals and variations. Proposals come from contributors. All share the same simulations."],
    ["Net benefit", "The ADA value of governance gains minus Treasury cost and a Sybil splitting penalty, per year. Adjust the weights to match your priorities."],
    ["Treasury cost", "Each ADA the Treasury spends on payouts and delivery counts as 1 ADA. Proposer fees cost the Treasury 0 ADA directly. The Sybil penalty applies to total payouts including delivery, regardless of funding."],
    ["Assumed response", "Weak, medium and strong reflect how strongly DReps and delegators might respond to rewards. Because no DRep has been paid on mainnet, actual responses are unknown."],
    ["Stress test", "A simulation that changes one assumption, such as whether always-abstain holders react to yield, to test how sensitive results are to it."],
    ["Sybil risk", `The largest extra share of total rewards a group can capture by splitting into multiple DReps across two snapshot tests: an outsider with ${ada(m.outsider)} ADA (the largest delegating account today) splitting across many DReps, and an existing DRep splitting into 2–20 identities with cooperating delegators.`],
    ["± and intervals", `The 95% interval measures simulation noise under fixed assumptions (${seedSchedule()} runs per design). Medium response sets the ranking.`],
    ["Exact vs simulated", "Sybil split checks are exact calculations on today’s chain snapshot. Annual spending and governance changes come from simulated runs."],
    ["Pledge", "The ADA a DRep owns and delegates to itself, estimated from on-chain linked accounts (registration funder and metadata payment address). Because untraced holdings are missed, pledge results remain provisional. A real pilot would require signed declarations."],
    ["Pledge leverage L", `Caps the voting power counted for rewards at L times a DRep’s pledge (mirroring CIP-50 for stake pools). Grid rules test L = ${m.L.join(" and ")}, ideas use L = ${m.L[0]}, and proposals set their own L. Higher L gives more weight to delegated ADA and less to pledge.`],
    ["Hard fork", "Capping actual voting power or retaining part of a proposer’s deposit changes Cardano’s ledger rules and requires a hard fork beyond CIP-159."],
  ];
  const dl = $("#glossary");
  for (const [k, v] of terms) { h("dt", {}, dl, k); h("dd", {}, dl, v); }
}

// ---------- everything ----------
function renderAll() {
  syncControls();
  outreach();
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
if (innerWidth <= 600) state.measureAs = "table";
document.fonts?.ready.then(() => {
  if (state.view === "measures" && state.measureAs === "chart") measureView();
});
measures();
controls();
rankSide();
tabs();
glossary();
setTab("assumptions");
renderAll();
fromHash();
$("#drawer-close").addEventListener("click", closeDrawer);
addEventListener("keydown", (e) => { if (e.key === "Escape" && !$("dialog[open]") && document.body.classList.contains("drawer-open")) closeDrawer(); });
addEventListener("hashchange", fromHash);
addEventListener("approvalchange", () => {
  if (state.view === "measures" && $("#show-approvals").checked) measureView();
  const host = $("#detail .approvals");
  if (state.selected && host) window.Approvals.render(host, BY[state.selected]);
});
let pending = null, lastWidth = innerWidth;
addEventListener("resize", () => {
  if (innerWidth === lastWidth) return;
  lastWidth = innerWidth;
  cancelAnimationFrame(pending);
  pending = requestAnimationFrame(renderAll);
});
