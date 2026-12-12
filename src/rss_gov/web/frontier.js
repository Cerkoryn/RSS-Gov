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
if (typeof module !== "undefined") module.exports = pareto;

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
function progress(points, edge, boundary) {
  const host = $("#progress");
  host.replaceChildren();
  const dates = new Set(points.map(p => p.design?.proposal?.submitted).filter(Boolean));
  if (!dates.size) {
    h("a", { href: "propose.html" }, host, "Improve the frontier →");
    return [];
  }
  if (!dates.has(plot.before)) plot.before = [...dates].sort()[0];
  const select = h("select", { "aria-label": "Compare with the frontier before a submission" }, host);
  for (const p of D.proposals) {
    if (dates.has(p.submitted)) h("option", { value: p.submitted }, select, "Before " + pretty(p.name) + " · " + date(p.submitted, false));
  }
  select.value = plot.before;
  select.onchange = () => { plot.before = select.value; frontier(); $("#progress select").focus(); };
  const prior = boundary(points.filter(p => !p.design?.proposal?.submitted || p.design.proposal.submitted < plot.before));
  const added = edge.filter(p => !prior.some(q => p.x === q.x && p.y === q.y));
  const count = new Set(added.map(p => [p.x, p.y].join(","))).size;
  h("span", {}, host, `Dashed line shows the earlier set under this method. ${count} new frontier ${count === 1 ? "point" : "points"} since then.`);
  return prior;
}

function frontier() {
  const a = AX[plot.x], b = AX[plot.y];
  $("#axis-x").value = plot.x;
  $("#axis-y").value = plot.y;
  const points = visible().map(design => ({ design, x: val(design, plot.x), y: val(design, plot.y) }))
    .filter(p => Number.isFinite(p.x) && Number.isFinite(p.y));
  const unpaid = { x: 0, y: 0 };
  points.push(unpaid);
  const boundary = list => pareto(list, a.better === "higher", b.better === "higher");
  const edge = boundary(points);
  const prior = progress(points, edge, boundary);
  const host = $("#scatter");
  host.replaceChildren();
  const empty = points.length === 1;
  $("#inspector").hidden = empty;
  $("#front-note").hidden = empty;
  $(".plot-key").hidden = empty;
  if (empty) {
    h("p", { className: "empty" }, host, "No designs match. Open Filters to change or reset your search.");
    return;
  }
  const selected = points.find(p => (p.design?.name ?? "unpaid") === (state.selected || plot.point));
  let current = selected || edge.find(p => p.design) || unpaid;
  const W = host.clientWidth, H = W < 520 ? 312 : 350;
  const svg = el("svg", { width: W, height: H, role: "img",
    "aria-label": `${a.short} versus ${b.short}, ${edge.length} options on the Pareto frontier. Use the adjacent buttons to inspect them or Each measure for the data table.` }, host);
  const L = 53, R = W - 15, T = 14, B = H - 51;
  // A few hard caps can leave a large gap below the entire participation cloud.
  // Never crop the frontier or the reference comparison. Offer a full-scale view.
  const outside = points.filter(p => (plot.x === "participation" ? p.x : plot.y === "participation" ? p.y : 0) < -0.05);
  const canZoom = outside.length && outside.length < points.length * 0.05 && ![...edge, ...prior].some(p => outside.includes(p));
  const extent = $("#extent");
  extent.hidden = !canZoom;
  extent.textContent = plot.full ? "Zoom in" : `Show ${outside.length} off-scale · full range`;
  const shown = canZoom && !plot.full ? points.filter(p => !outside.includes(p)) : points;
  if (!shown.includes(current)) current = edge[0];
  const axes = (axis, key, start, end) => {
    const values = shown.map(p => p[key] * axis.factor);
    const lo = Math.min(...values), hi = Math.max(...values);
    const horizontal = key === "x";
    const ts = ticks(lo, hi === lo ? lo + 1 : hi, horizontal && W > 500 ? 7 : 5);
    const pad = (hi - lo || 1) * 0.055;
    const project = scale(lo - pad, hi + pad, start, end);
    for (const t of ts) {
      if (t < lo - pad || t > hi + pad) continue;
      const v = project(t);
      const coords = horizontal ? { x1: v, x2: v, y1: T, y2: B } : { x1: L, x2: R, y1: v, y2: v };
      el("line", { ...coords, class: t === 0 ? "base" : "grid" }, svg);
      text(svg, horizontal ? v : L - 9, horizontal ? B + 19 : v + 4,
        tickLabel(t, ts.step), { "text-anchor": horizontal ? "middle" : "end" });
    }
    const center = horizontal ? (L + R) / 2 : (T + B) / 2;
    const units = { participation: "pp", tau67: "DReps", backing: "pp", annual_cost_ada: "M ADA/yr", split_gain: "% of pay" };
    const label = axis.short + " (" + (axis.better === "higher" ? "Δ " : "") + units[axis.name] + ")";
    text(svg, center, horizontal ? H - 4 : 12, label + (axis.better === "higher" ? " →" : " ←"),
      { "text-anchor": "middle", class: "axis-title", transform: horizontal ? "" : `translate(0 ${T+B}) rotate(-90)` });
    return p => project(p[key] * axis.factor);
  };
  const x = axes(a, "x", L, R), y = axes(b, "y", B, T);
  const dot = (p, r, cls) => el("circle", { cx: x(p), cy: y(p), r, class: cls }, svg);
  const path = (list, cls) => el("polyline", { points: list.map(p => x(p) + "," + y(p)).join(" "), class: cls }, svg);
  for (const p of shown) if (p !== unpaid && !edge.includes(p)) dot(p, 3.7, "other");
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
  h("strong", {}, note, `${edge.length} on the frontier across ${num(points.length - 1, 0)} designs plus unpaid. `);
  note.append("These options are unbeaten on the two selected measures. Small gaps can reflect simulation noise.");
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
      h("option", { disabled: true }, same, matches.length + " designs at or near this point");
      for (const q of matches) {
        const name = q.design ? title(q.design, true) + " · " + paysShort(q.design) : "Unpaid";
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
      ...[a, b].map(q => ({ label: q.short + " " + measureValue(s, q, state.scenario) }))] : [{ value: "Unpaid governance" }]);
  };
  svg.onpointerleave = hideTip;
  svg.onclick = e => { hideTip(); const p = nearest(e); if (p) choose(p); };
}

function inspectPoint(s, index, count) {
  const host = $("#snapshot");
  host.replaceChildren();
  $("#point-status").textContent = index < 0 ? "Selected design" : "On the frontier";
  $("#position").textContent = index < 0 ? "Frontier" : `${index + 1} / ${count}`;
  $("#view-details").hidden = !s;
  const grid = s?.kind === "grid" && GRID.exec(s.rule);
  const label = grid ? [SPLIT_WORDS[grid[1]], grid[2] && "skip " + grid[2] + " largest",
    grid[3] && "pay next " + grid[3], grid[4] && grid[4] + "% to delegators"].filter(Boolean).join(", ") : s && title(s, true);
  h("h2", {}, host, s ? label : "Unpaid governance");
  if (grid?.[5]) h("p", { className: "small" }, host, `Delegators to the ${grid[5]} largest DReps receive no rewards.`);
  h("p", { className: "small" }, host, s ? pays(s) + (s.fork ? " · Hard fork required" : "") : "Reference case with no governance rewards.");
  const list = h("dl", {}, host);
  for (const a of D.axes) {
    const term = h("dt", {}, list);
    icon(a.name, term);
    term.append(a.short);
    const notes = [a.question, a.better === "higher" ? "Higher is better." : "Lower is better.", a.basis];
    if (a.name === "backing") notes.push("Pledge is estimated from linked accounts. Results that depend on it remain provisional.");
    if (s && a.name === "annual_cost_ada") notes.push(annualCost(s, state.scenario) + " a year with a 95% interval.");
    info(term, notes, "About " + a.short);
    const i = IX[a.name], value = s ? val(s, a.name) : 0, ci = s?.results[state.scenario].c?.[i];
    const cost = a.name === "annual_cost_ada";
    const dd = h("dd", {}, list);
    if (value == null) { dd.textContent = "–"; continue; }
    if (cost) dd.textContent = ([plot.x, plot.y].includes(a.name) ? num(value, 2) : ada(value)) + " ADA";
    else if (a.exact) dd.textContent = pct(value, 1);
    else dd.textContent = fmt(a.name, value).replace(" pts", " pp");
    if (!cost && !a.exact && ci != null && Math.abs(value) > ci && Math.abs(value * a.factor) >= a.threshold) {
      dd.className = value > 0 ? "gain" : "loss";
    }
    if (ci != null && !a.exact) {
      dd.title = "95% interval ± " + (cost ? num(ci, 2) + " ADA" : num(ci * a.factor, a.digits + 1));
      if (!cost) {
        const size = ci * a.factor;
        h("span", { className: "ci" }, dd, "±" + (size > 0 && size < .01 ? "<0.01" : num(size, 2)));
      }
    }
  }
  h("p", { className: "small" }, host, s
    ? "Changes vs unpaid in percentage points (pp) or DReps. ± shows 95% simulation uncertainty. Sybil risk measures extra pay from splitting."
    : "Changes here are zero by definition. The unpaid model still includes voting and delegation.");
}
