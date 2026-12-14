// Compare the published point estimates in their original units. Equal pairs all qualify.
// Sort best-first on both axes, so a single pass suffices even for many submissions.
function pareto(points, higherX, higherY) {
  const x = higherX ? -1 : 1, y = higherY ? -1 : 1;
  const sorted = points.filter(p => Number.isFinite(p.x) && Number.isFinite(p.y))
    .sort((a, b) => x * (a.x - b.x) || y * (a.y - b.y));
  const edge = [];
  for (const p of sorted) {
    const last = edge.at(-1);
    if (!last || y * (p.y - last.y) < 0 || (p.x === last.x && p.y === last.y)) edge.push(p);
  }
  return higherX ? edge.reverse() : edge;
}
// Fit both axes to all three responses, but draw and inspect only the active one.
function frontierData(designs, scenarios, active, a, b, value, before, full) {
  const boundary = list => pareto(list, a.better === "higher", b.better === "higher");
  const dates = new Set(designs.map(d => d.proposal?.submitted).filter(Boolean));
  if (!dates.has(before)) before = [...dates].sort()[0] || "";
  const unpaid = { x: 0, y: 0 };
  const series = scenarios.map(sc => {
    const points = designs.map(design => ({ design, x: value(design, a.name, sc), y: value(design, b.name, sc) }))
      .filter(p => Number.isFinite(p.x) && Number.isFinite(p.y));
    points.push(unpaid);
    const edge = boundary(points);
    const prior = before ? boundary(points.filter(p => !p.design?.proposal?.submitted || p.design.proposal.submitted < before)) : [];
    return { points, edge, prior };
  });

  // A few hard caps can leave a large gap below the participation cloud.
  // Only zoom if every current and historical frontier remains visible.
  const outside = p => (a.name === "participation" ? p.x : b.name === "participation" ? p.y : 0) < -0.05;
  const all = series.flatMap(s => s.points);
  const canZoom = all.some(outside) && series.every(({ points, edge, prior }) =>
    points.filter(outside).length < points.length * 0.05 && !edge.some(outside) && !prior.some(outside));
  const inRange = list => canZoom && !full ? list.filter(p => !outside(p)) : list;
  const current = series[scenarios.indexOf(active)];
  return { ...current, unpaid, before, dates, canZoom, shown: inRange(current.points), scalePoints: inRange(all) };
}

if (typeof module !== "undefined") {
  module.exports = pareto;
  module.exports.frontierData = frontierData;
}

const plot = { x: "tau67", y: "participation", point: null, full: false, before: "" };

function setupFrontier() {
  for (const key of ["x", "y"]) {
    const select = $("#axis-" + key);
    for (const a of D.axes) h("option", { value: a.name }, select, a.short);
    select.onchange = () => {
      const other = key === "x" ? "y" : "x";
      if (select.value === plot[other]) plot[other] = plot[key];
      plot[key] = select.value;
      plot.point = null;
      frontier();
    };
  }
  $("#swap").onclick = () => { [plot.x, plot.y] = [plot.y, plot.x]; frontier(); };
  $("#extent").onclick = () => { plot.full = !plot.full; frontier(); };
  $("#view-details").onclick = () => openDesign(plot.point);
  for (const button of [$("#guide-btn"), $("#filters-btn")]) {
    const region = document.getElementById(button.getAttribute("aria-controls"));
    button.onclick = () => {
      region.hidden = !region.hidden;
      button.setAttribute("aria-expanded", !region.hidden);
    };
  }
}

// A thin historical line uses today's evaluator for both sets. A proposal can add a
// new trade-off even if none of the earlier points drops out.
function progress({ dates, before, edge, prior }) {
  const host = $("#progress");
  host.replaceChildren();
  plot.before = before;
  if (!dates.size) {
    h("a", { href: "propose.html" }, host, T("Improve the frontier →", "フロンティアを改善する提案を送る →"));
    return;
  }
  const select = h("select", { "aria-label": T("Compare with the frontier before a submission", "提案提出前のフロンティアと比較") }, host);
  for (const p of D.proposals) {
    if (dates.has(p.submitted)) h("option", { value: p.submitted }, select, T("Before " + pretty(p.name) + " · " + date(p.submitted, false), pretty(p.name) + " 以前 · " + date(p.submitted, false)));
  }
  select.value = plot.before;
  select.onchange = () => { plot.before = select.value; frontier(); $("#progress select").focus(); };
  const added = edge.filter(p => !prior.some(q => p.x === q.x && p.y === q.y));
  const count = new Set(added.map(p => [p.x, p.y].join(","))).size;
  h("span", {}, host, T(
    `Dashed line shows the earlier set under this method. ${count} new frontier ${count === 1 ? "point" : "points"} since then.`,
    `破線は同じ評価手法での過去のフロンティアです。それ以降に${count}件の新しいフロンティア点が加わりました。`
  ));
}

function frontier() {
  const a = AX[plot.x], b = AX[plot.y];
  $("#cost-note").hidden = ![plot.x, plot.y].includes("annual_cost_ada");
  $("#axis-x").value = plot.x;
  $("#axis-y").value = plot.y;
  const data = frontierData(visible(), D.meta.scenarios, state.scenario, a, b, val, plot.before, plot.full);
  const { points, edge, prior, unpaid, canZoom, shown, scalePoints } = data;
  progress(data);
  const host = $("#scatter");
  host.replaceChildren();
  const empty = points.length === 1;
  $("#inspector").hidden = empty;
  $("#front-note").hidden = empty;
  $(".plot-key").hidden = empty;
  if (empty) {
    h("p", { className: "empty" }, host, T("No designs match. Open Filters to change or reset your search.", "条件に一致する設計がありません。「絞り込み」を開いて条件を変更またはリセットしてください。"));
    return;
  }
  const selected = points.find(p => (p.design?.name ?? "unpaid") === (state.selected || plot.point));
  let current = selected || edge.find(p => p.design) || unpaid;
  const W = host.clientWidth, H = W < 520 ? 312 : 350;
  const svg = el("svg", { width: W, height: H, role: "img",
    "aria-label": T(
      `${a.short} versus ${b.short}, ${edge.length} options on the Pareto frontier. Use the adjacent buttons to inspect them or Each measure for the data table.`,
      `${a.short}と${b.short}の比較。パレートフロンティア上に${edge.length}件あります。横のボタンで詳細を確認するか、「指標ごとの比較」で表を見られます。`
    ) }, host);
  const L = 53, R = W - 15, T_ = 14, B = H - 51;
  const extent = $("#extent");
  const omitted = points.length - shown.length;
  extent.hidden = !canZoom;
  extent.textContent = plot.full ? T("Zoom in", "拡大表示") : omitted
    ? T(`Show ${omitted} off-scale · full range`, `範囲外の${omitted}件を含めて全体表示`)
    : T("Full range", "全体表示");
  if (!shown.includes(current)) current = edge[0];
  const axes = (axis, key, start, end) => {
    const values = scalePoints.map(p => p[key] * axis.factor);
    const lo = Math.min(...values), hi = Math.max(...values);
    const horizontal = key === "x";
    const ts = ticks(lo, hi === lo ? lo + 1 : hi, horizontal && W > 500 ? 7 : 5);
    const pad = (hi - lo || 1) * 0.055;
    const project = scale(lo - pad, hi + pad, start, end);
    for (const t of ts) {
      if (t < lo - pad || t > hi + pad) continue;
      const v = project(t);
      const coords = horizontal ? { x1: v, x2: v, y1: T_, y2: B } : { x1: L, x2: R, y1: v, y2: v };
      el("line", { ...coords, class: t === 0 ? "base" : "grid" }, svg);
      text(svg, horizontal ? v : L - 9, horizontal ? B + 19 : v + 4,
        tickLabel(t, ts.step), { "text-anchor": horizontal ? "middle" : "end" });
    }
    const center = horizontal ? (L + R) / 2 : (T_ + B) / 2;
    const units = JA
      ? { participation: "pt", tau67: "人", backing: "pt", annual_cost_ada: "百万ADA/年", split_gain: "pt" }
      : { participation: "pp", tau67: "DReps", backing: "pp", annual_cost_ada: "M ADA/yr", split_gain: "pp" };
    const label = axis.short + " (" + (axis.better === "higher" ? "Δ " : "") + units[axis.name] + ")";
    text(svg, center, horizontal ? H - 4 : 12, label + (axis.better === "higher" ? " →" : " ←"),
      { "text-anchor": "middle", class: "axis-title", transform: horizontal ? "" : `translate(0 ${T_+B}) rotate(-90)` });
    return p => project(p[key] * axis.factor);
  };
  const x = axes(a, "x", L, R), y = axes(b, "y", B, T_);
  const dot = (p, r, cls) => el("circle", { cx: x(p), cy: y(p), r, class: cls }, svg);
  const path = (list, cls) => el("polyline", { points: list.map(p => x(p) + "," + y(p)).join(" "), class: cls }, svg);
  for (const p of shown) if (p !== unpaid && !edge.includes(p)) dot(p, W < 520 ? 2.5 : 3.2, "other");
  if (prior.length) {
    path(prior, "prior");
    for (const p of prior) dot(p, 4.5, "prior");
  }
  path(edge, "boundary");
  for (const p of edge) if (p !== unpaid) dot(p, 6, "on-edge");
  el("rect", { width: 10, height: 10, x: -5, y: -5, transform: `translate(${x(unpaid)} ${y(unpaid)}) rotate(45)`, class: "unpaid" }, svg);
  const ring = dot(current, 10, "selection");
  $("#edge-count").textContent = edge.length;
  const note = $("#interpretation");
  note.replaceChildren();
  h("strong", {}, note, T(
    `${edge.length} on the frontier across ${num(points.length - 1, 0)} designs plus unpaid. `,
    `${num(points.length - 1, 0)}設計と無報酬のうち、${edge.length}件がフロンティア上にあります。`
  ));
  note.append(T("Small gaps may reflect simulation noise. Check all five measures before deciding.", "わずかな差はシミュレーション誤差の可能性があります。判断前に5つの指標すべてを確認してください。"));
  const same = $("#coincident");
  same.onchange = () => choose(points[Number(same.value)]);
  function choose(p) {
    current = p;
    plot.point = p.design?.name ?? "unpaid";
    ring.setAttribute("cx", x(p));
    ring.setAttribute("cy", y(p));
    inspectPoint(p.design, edge.indexOf(p), edge.length);
    const matches = shown.filter(q => Math.hypot(x(p) - x(q), y(p) - y(q)) < 5);
    same.hidden = matches.length <= 1;
    same.replaceChildren();
    if (!same.hidden) {
      h("option", { disabled: true }, same, T(matches.length + " designs at or near this point", `この位置付近に${matches.length}件の設計が重なっています`));
      for (const q of matches) {
        const name = q.design ? title(q.design, true) + " · " + paysShort(q.design) : T("Unpaid", "無報酬");
        h("option", { value: String(points.indexOf(q)), selected: q === p }, same, name);
      }
    }
  }
  choose(current);
  for (const [id, step] of [["previous", -1], ["next", 1]]) {
    $("#" + id).onclick = () => {
      const i = edge.indexOf(current);
      choose(edge[i < 0 ? (step > 0 ? 0 : edge.length - 1) : (i + step + edge.length) % edge.length]);
    };
  }
  const targets = [...shown, ...edge];
  function nearest(e) {
    const rect = svg.getBoundingClientRect();
    let best, distance = 16;
    for (const p of targets) {
      const d = Math.hypot(x(p) - (e.clientX - rect.left), y(p) - (e.clientY - rect.top));
      if (d <= distance) { distance = d; best = p; }
    }
    return best;
  }
  svg.onpointermove = e => {
    if (e.pointerType !== "mouse") return;
    const p = nearest(e);
    svg.style.cursor = p ? "pointer" : "";
    if (!p) return hideTip();
    const s = p.design;
    showTip(e, s ? [{ value: title(s, true) }, { label: pays(s) },
      ...[a, b].map(q => ({ label: q.short + " " + measureValue(s, q, state.scenario) })),
      ...(s.fee ? [{ label: proposerPayout(s, state.scenario) }] : [])] : [{ value: T("Unpaid governance", "無報酬ガバナンス") }]);
  };
  svg.onpointerleave = hideTip;
  svg.onclick = e => { hideTip(); const p = nearest(e); if (p) choose(p); };
}

function inspectPoint(s, index, count) {
  const host = $("#snapshot");
  host.replaceChildren();
  $("#point-status").textContent = index < 0 ? T("Selected design", "選択中の設計") : T("On the frontier", "フロンティア上");
  $("#position").textContent = index < 0 ? T("Frontier", "フロンティア") : `${index + 1} / ${count}`;
  $("#view-details").hidden = !s;
  const grid = s?.kind === "grid" && GRID.exec(s.rule);
  const label = grid ? (JA
    ? [splitWord(s, grid[1]), grid[2] && `上位${grid[2]}人除外`, grid[3] && `次の${grid[3]}人対象`, grid[4] && `委任者${grid[4]}%`].filter(Boolean).join("・")
    : [splitWord(s, grid[1]), grid[2] && "skip " + grid[2] + " largest",
      grid[3] && "pay next " + grid[3], grid[4] && grid[4] + "% to delegators"].filter(Boolean).join(", "))
    : s && title(s, true);
  h("h2", {}, host, s ? label : T("Unpaid governance", "無報酬ガバナンス"));
  if (grid?.[5]) h("p", { className: "small" }, host, T(`Delegators to the ${grid[5]} largest DReps receive no rewards.`, `上位${grid[5]}人のDRepへの委任者は報酬対象外です。`));
  h("p", { className: "small" }, host, s ? pays(s) + submissionDate(s) + (s.fork ? T(" · Hard fork required", " · ハードフォーク要") : "") : T("Baseline: no governance rewards.", "基準ケース（ガバナンス報酬なし）"));
  if (s?.fee) h("p", { className: "small" }, host, proposerPayout(s, state.scenario));
  if (s) scoreSummary(host, s);
  const list = h("dl", {}, host);
  for (const a of D.axes) {
    const term = h("dt", {}, list);
    icon(a.name, term);
    term.append(a.name === "split_gain" ? T("Extra group share from splitting", "分裂によるグループのシェア増") : a.short);
    const notes = [a.question, a.better === "higher" ? T("Higher is better.", "高いほど望ましい。") : T("Lower is better.", "低いほど望ましい。"), a.basis];
    if (a.name === "backing") notes.push(T("Pledge is estimated from linked accounts. Results that depend on it remain provisional.", "プレッジはオンチェーンで紐づく口座から推定しているため、これに依存する結果は暫定です。"));
    if (s && a.name === "annual_cost_ada") notes.push(T(annualCost(s, state.scenario) + " a year with a 95% interval.", `年間 ${annualCost(s, state.scenario)}（95%区間）`));
    info(term, notes, T("About " + a.short, a.short + "について"));
    const i = IX[a.name], value = s ? val(s, a.name) : 0, ci = s?.results[state.scenario].c?.[i];
    const cost = a.name === "annual_cost_ada";
    const dd = h("dd", {}, list);
    if (value == null) { dd.textContent = "–"; continue; }
    if (cost) dd.textContent = num(value, value !== 0 && [plot.x, plot.y].includes(a.name) ? 2 : 0) + " ADA";
    else dd.textContent = fmt(a.name, value).replace(" pts", " pp");
    if (!cost && !a.exact && ci != null && Math.abs(value) > ci && Math.abs(value * a.factor) >= a.threshold) {
      dd.className = value > 0 ? "gain" : "loss";
    }
    if (ci != null && !a.exact && !(cost && ci === 0)) {
      dd.title = T("95% interval ± ", "95%区間 ± ") + (cost ? num(ci, 2) + " ADA" : num(ci * a.factor, a.digits + 1));
      if (cost) {
        h("span", { className: "ci" }, dd, "±" + (ci > 0 && ci < 0.5 ? "<1" : num(ci, 0)));
      } else {
        const size = ci * a.factor;
        h("span", { className: "ci" }, dd, "±" + (size > 0 && size < .01 ? "<0.01" : num(size, 2)));
      }
    }
  }
  h("p", { className: "small" }, host, s
    ? T("Change from unpaid · pp = percentage points · ± = 95% simulation interval.", "無報酬との差 · pt = パーセントポイント · ± = 95%シミュレーション区間")
    : T("Baseline simulation of voting and delegation without rewards.", "報酬がない場合の投票・委任の基準シミュレーションです。"));
}
