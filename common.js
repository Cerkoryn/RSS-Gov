// Helpers shared by every page. Names and text from data are always inserted as text, never as HTML.
const D = window.RSS || {};
const JA = (typeof document !== "undefined" && document.documentElement?.lang === "ja" && window.RSS_JA) || null;
const T = (en, ja) => (JA ? ja : en);
const ASSET_ROOT = (typeof document !== "undefined" && document.documentElement?.dataset?.root) || "";
if (JA && D.axes) {
  for (const a of D.axes) if (JA.axes[a.name]) Object.assign(a, JA.axes[a.name]);
}
const NS = "http://www.w3.org/2000/svg";
const $ = (q) => document.querySelector(q);
const AX = Object.fromEntries((D.axes || []).map((a) => [a.name, a]));
// The three assumptions about how strongly people respond to rewards.
const SCEN = JA
  ? { low: "弱い反応", central: "中程度の反応", high: "強い反応" }
  : { low: "Weak response", central: "Medium response", high: "Strong response" };
const SCEN_SHORT = JA
  ? { low: "弱", central: "中", high: "強" }
  : { low: "Weak", central: "Medium", high: "Strong" };
const KIND = JA
  ? {
      grid: { label: "グリッド設計", plural: "グリッド", color: "var(--c1)", about: "基本的な報酬ブロックの網羅的な組み合わせ" },
      idea: { label: "アイデア", plural: "アイデア", color: "var(--c2)", about: "既存提案や検証済みの着想（効果の薄い案も含む）" },
      proposal: { label: "コミュニティ提案", plural: "提案", color: "var(--c3)", about: "コミュニティから提出されたルール" },
    }
  : {
      grid: { label: "Grid design", plural: "Grid", color: "var(--c1)", about: "Systematic combinations of core reward building blocks" },
      idea: { label: "Idea", plural: "Ideas", color: "var(--c2)", about: "Named proposals and variations tested so far, including dead ends" },
      proposal: { label: "Proposal", plural: "Proposals", color: "var(--c3)", about: "Rules submitted by the community" },
    };

function el(tag, attrs = {}, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
function text(parent, x, y, str, attrs = {}) {
  const t = el("text", { x, y, ...attrs }, parent);
  t.textContent = str;
  return t;
}
function h(tag, props = {}, parent, content) {
  const e = document.createElement(tag);
  // aria-*, data-* and role are attributes, not properties
  for (const [k, v] of Object.entries(props)) if (k.includes("-") || k === "role") e.setAttribute(k, v); else e[k] = v;
  if (content !== undefined) e.textContent = content;
  if (parent) parent.appendChild(e);
  return e;
}
const minus = (s) => s.replace(/^-/, "−");
function num(v, digits) {
  if (Number(v.toFixed(digits)) === 0) v = 0;
  return minus(v.toLocaleString("en-US", { minimumFractionDigits: digits, maximumFractionDigits: digits }));
}
function fmt(axis, raw, signed = true) {
  if (raw === null || raw === undefined || Number.isNaN(raw)) return "–";
  const a = AX[axis];
  const v = raw * a.factor;
  if (a.exact) return num(v, a.digits) + a.unit;
  const s = num(v, a.digits);
  return (signed && Number(v.toFixed(a.digits)) > 0 ? "+" : "") + s + a.unit;
}
function ada(v) {
  if (v === null || v === undefined) return "–";
  const a = Math.abs(v);
  if (a >= 1e9) return num(v / 1e9, 2) + "B";
  if (a >= 1e6) return num(v / 1e6, a >= 1e7 || Number.isInteger(v / 1e6) ? 0 : 1) + "M";
  if (a >= 1e4) return num(v / 1e3, 0) + "K";
  return num(v, 0);
}
const pct = (v, d = 0) => (v === null || v === undefined ? "–" : num(v * 100, d) + "%");
function date(iso, withTime = true) {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString(JA ? "ja-JP" : undefined, withTime ? { dateStyle: "medium", timeStyle: "short" } : { dateStyle: "medium" });
}
function ticks(lo, hi, n = 4) {
  const span = hi - lo || Math.abs(hi) || 1;
  const raw = span / n;
  const mag = 10 ** Math.floor(Math.log10(raw));
  const e = raw / mag;
  const step = (e >= 7.5 ? 10 : e >= 3.5 ? 5 : e >= 1.5 ? 2 : 1) * mag;
  const out = [];
  for (let v = Math.floor(lo / step) * step; v <= hi + step * 0.999; v += step) out.push(+v.toFixed(10) || 0);
  out.step = step;
  return out;
}
function scale(d0, d1, r0, r1) {
  const f = (v) => r0 + ((v - d0) / (d1 - d0 || 1)) * (r1 - r0);
  f.domain = [d0, d1];
  return f;
}
function tickLabel(v, step) {
  const d = step ? Math.max(0, Math.ceil(-Math.log10(step) - 1e-9)) : 0;
  return num(v, Math.min(d, 3));
}

// ---------- words for designs ----------
// A name as people read it: "middle_out" becomes "Middle out".
function pretty(name) {
  if (!name) return "";
  const s = name.replace(/_/g, " ");
  return s.charAt(0).toUpperCase() + s.slice(1);
}
// ---------- a design in words ----------
// A grid rule's name says its blocks: by_pledge_skip30_d80_not70_L2.
const GRID = /^(equally|by_power|by_pledge)(?:_skip(\d+))?(?:_next(\d+))?(?:_d(\d+)(?:_not(\d+))?)?(?:_L[\d_]+)?$/;
function splitWord(s, kind) {
  if (kind === "equally") return T("Equal pay", "均等配分");
  if (kind === "by_power") return T("Proportional to voting power", "投票力に比例");
  const L = s.scheme?.pledge_leverage;
  if (L === 1) return T("Proportional to pledge (L=1)", "プレッジに比例（L=1）");
  if (L > 1) {
    const tag = L.toLocaleString("en-US");
    return T(`Proportional to voting power, limited by pledge (L=${tag})`, `投票力に比例・プレッジ上限（L=${tag}）`);
  }
  return T("Proportional to pledge", "プレッジに比例");
}
function title(s, brief = false) {
  if (s.kind === "idea") return JA?.ideas[s.rule] || s.idea;
  const m = s.kind === "grid" && GRID.exec(s.rule);
  if (!m) return pretty(s.rule).replace(/^Issue (\d+)$/, T("Proposal #$1", "提案 #$1"));
  if (JA) {
    const parts = [splitWord(s, m[1])];
    if (m[2]) parts.push(`上位${m[2]}人除外`);
    if (m[3]) parts.push(`次の${m[3]}人対象`);
    if (m[4]) parts.push(`委任者${m[4]}%` + (m[5] ? `（上位${m[5]}人除く）` : ""));
    return parts.join("・");
  }
  const the = brief ? "" : "the ";
  const parts = [splitWord(s, m[1])];
  if (m[2]) parts.push(`skip ${the}${m[2]} largest`);
  if (m[3]) parts.push(`pay ${the}next ${m[3]}`);
  if (m[4]) parts.push(`${m[4]}% to delegators` + (m[5] ? ` not via ${the}${m[5]} largest` : ""));
  return parts.join(", ");
}
const leverage = (s) => {
  const L = s.scheme?.pledge_leverage;
  return L && !/\bL\s*=/.test(title(s, true)) ? `, L = ${L.toLocaleString("en-US")}` : "";
};
// The budget, the proposer fee, or one with the other on top.
const funding = (s, budget, fee) => [s.budget && budget, s.fee && fee].filter(Boolean).join(T(" + ", "＋"));
const pays = (s) => funding(s, T(`${ada(s.budget)} ADA annual ceiling`, `年間上限 ${ada(s.budget)} ADA`), T(`${ada(s.fee)} ADA fee per action`, `1提案あたり ${ada(s.fee)} ADA 手数料`)) + leverage(s);
const paysShort = (s) => funding(s, T(`${ada(s.budget)}/yr`, `${ada(s.budget)}/年`), T(`${ada(s.fee)} fee`, `手数料${ada(s.fee)}`)) + leverage(s);
window.designTitle = title;
window.pollDesignLabel = (s) => title(s, true) + " · " + pays(s);

// One setting's value as people read it; `field` is from proposals.FIELDS.
const ALPHA_WORDS = JA
  ? [[0, "全員均等"], [0.5, "平方根"], [1, "完全比例"]]
  : [[0, "everyone the same"], [0.5, "square root"], [1, "in proportion"]];
function setting(field, v) {
  if (v === null || v === undefined || v === "") return field.optional ? T("no cap", "上限なし") : "–";
  if (field.kind === "bool") return v ? T("yes", "有効") : T("no", "無効");
  if (field.kind === "choice") {
    const jaChoices = JA?.fields[field.name]?.choices;
    if (jaChoices && jaChoices[v]) return jaChoices[v];
    const c = field.choices.find(([k]) => k === v);
    return c ? c[1] : String(v);
  }
  if (field.kind === "ada") return ada(v) + " ADA";
  if (field.kind === "share") return pct(v, field.step < 0.01 ? 1 : 0);
  if (field.name === "alpha") {
    const word = ALPHA_WORDS.find(([a]) => Math.abs(a - v) < 1e-9);
    return num(v, 2) + (word ? ` (${word[1]})` : v > 1 ? T(" (favours the largest)", "（大手優遇）") : "");
  }
  if (field.name === "pledge_leverage") return v ? `L = ${v.toLocaleString("en-US")}` : T("off", "無効");
  if (field.name === "delegator_yield_cap") return v ? T(`${num(v, 1)}× flat`, `一律の${num(v, 1)}倍`) : T("off", "無効");
  if (field.name === "delegator_alpha") {
    const list = JA ? [[0, "DRepごと均等"], [0.5, "平方根"], [1, "完全比例"]] : [[0, "equal per DRep"], [0.5, "square root"], [1, "in proportion"]];
    const word = list.find(([a]) => Math.abs(a - v) < 1e-9);
    return num(v, 2) + (word ? ` (${word[1]})` : "");
  }
  return num(v, 0);
}
// ---------- tooltip ----------
let tip;
function showTip(evt, lines) {
  if (!tip) tip = $("#tip") || h("div", { id: "tip", role: "tooltip" }, document.body);
  tip.textContent = "";
  for (const line of lines) {
    const row = h("div", { className: "row" }, tip);
    if (line.key) h("span", { className: "key" }, row).style.background = line.key;
    if (line.value !== undefined) h("span", { className: "v" }, row, line.value);
    if (line.label !== undefined) h("span", { className: line.value !== undefined ? "l" : "" }, row, line.label);
  }
  tip.style.display = "block";
  const r = tip.getBoundingClientRect();
  let x = evt.clientX + 14, y = evt.clientY + 14;
  if (x + r.width > innerWidth - 8) x = evt.clientX - r.width - 14;
  if (y + r.height > innerHeight - 8) y = evt.clientY - r.height - 14;
  tip.style.left = Math.max(8, x) + "px";
  tip.style.top = Math.max(8, y) + "px";
}
function hideTip() { if (tip) { tip.style.display = "none"; tip.classList.remove("note"); } }

// ---------- info bubbles: the explanation behind a heading or number, on hover, focus or tap ----------
let openInfo = null;
function info(parent, content, label = T("More about this", "詳しい説明")) {
  const b = h("button", { className: "info", type: "button" }, parent, "i");
  b.setAttribute("aria-label", label);
  wireInfo(b, content);
  return b;
}
function wireInfo(b, content) {
  const lines = () => {
    const c = typeof content === "function" ? content() : content;
    return (Array.isArray(c) ? c : [c]).map((x) => (typeof x === "string" ? { label: x } : x));
  };
  const describe = () => b.setAttribute("aria-description",
    lines().map(x => [x.value, x.label].filter(Boolean).join(" ")).join(" "));
  describe();
  const show = () => {
    describe();
    const r = b.getBoundingClientRect();
    showTip({ clientX: r.left - 4, clientY: r.bottom - 6 }, lines());
    tip.classList.add("note");
    openInfo = b;
  };
  const hide = () => { if (openInfo === b) { hideTip(); openInfo = null; } };
  b.addEventListener("pointerenter", (e) => { if (e.pointerType === "mouse") show(); });
  b.addEventListener("pointerleave", (e) => { if (e.pointerType === "mouse") hide(); });
  b.addEventListener("focus", show);
  b.addEventListener("blur", hide);
  b.addEventListener("click", (e) => { e.stopPropagation(); show(); });
}
addEventListener("click", () => { if (openInfo) { hideTip(); openInfo = null; } });
addEventListener("scroll", () => { if (openInfo) { hideTip(); openInfo = null; } }, { passive: true });
addEventListener("keydown", e => { if (e.key === "Escape") { hideTip(); openInfo = null; } });
function setupInfo() {
  for (const b of document.querySelectorAll("button.info")) if (!b.textContent) b.textContent = "i";
  for (const b of document.querySelectorAll("button.info[data-info]")) wireInfo(b, b.dataset.info.split("||").map((s) => s.trim()));
}

// ---------- theme ----------
const ICONS = {
  activity: "M2 12h5l3-8 4 16 3-8h5",
  arrow: "M4 12h16m-7-7 7 7-7 7",
  left: "m15 6-6 6 6 6", right: "m9 6 6 6-6 6",
  help: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM9 9a3 3 0 1 1 4.7 2.5Q12 12.5 12 14m0 3h.01",
  frontier: "M3 20V4m0 16h18M6 7l6-2 5 4 4 6M7 14h.01M12 11h.01M15 16h.01",
  measures: "M3 5h10m4 0h4M3 12h4m4 0h10M3 19h12m4 0h2M17 5a2 2 0 1 1-4 0 2 2 0 1 1 4 0ZM11 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0ZM19 19a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z",
  rank: "M3 20h18M6 16v-5m6 5V4m6 12V8",
  filter: "M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0ZM17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z",
  swap: "M3 7h18l-4-4m4 14H3l4 4",
  designs: "m12 3 10 5-10 5L2 8Zm-10 9 10 5 10-5M2 16l10 5 10-5",
  epoch: "M3 6q9-5 18 0v12q-9 5-18 0ZM3 6q9 5 18 0M3 12q9 5 18 0",
  participation: "M15 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM3 20v-1a6 5 0 0 1 6-5h4a6 5 0 0 1 6 5v1M18 4q5 3 0 6m1 4q3 1 3 5",
  tau67: "M10 3h4v4h-4Zm2 4v5M5 16v-4h14v4M3 16h4v4H3Zm14 0h4v4h-4Zm-5-4v4m-2 0h4v4h-4Z",
  backing: "m12 2 8 3v6q0 7-8 11-8-4-8-11V5ZM8.5 11.5l2.5 2.5 5-5",
  annual_cost_ada: "M16 9A7 7 0 1 1 2 9a7 7 0 1 1 14 0ZM9 6v6m-2-4h4m-4 2h4m8-2a7 7 0 1 1-11 11",
  split_gain: "M12 3 1.8 21h20.4ZM12 9v5m0 3h.01",
  moon: "M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5a8.5 8.5 0 1 0 11 11Z",
  sun: "M12 7a5 5 0 1 0 0 10a5 5 0 0 0 0-10Zm0-5v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4l1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4",
};
function icon(name, parent) {
  const svg = el("svg", { viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", "stroke-width": 1.8, "stroke-linecap": "round", "stroke-linejoin": "round", "aria-hidden": "true" }, parent);
  el("path", { d: ICONS[name] }, svg);
  return svg;
}
function setupTheme() {
  const root = document.documentElement;
  try { const saved = localStorage.getItem("rss-gov-theme"); if (saved) root.dataset.theme = saved; } catch (e) { /* storage unavailable */ }
  const btn = $("#theme");
  if (!btn) return;
  const isDark = () => (root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches);
  const paint = () => {
    btn.textContent = "";
    icon(isDark() ? "sun" : "moon", btn);
    btn.setAttribute("aria-label", isDark() ? T("Switch to the light theme", "ライトテーマに切り替え") : T("Switch to the dark theme", "ダークテーマに切り替え"));
    btn.title = btn.getAttribute("aria-label");
  };
  paint();
  btn.addEventListener("click", () => {
    root.dataset.theme = isDark() ? "light" : "dark";
    try { localStorage.setItem("rss-gov-theme", root.dataset.theme); } catch (e) { /* storage unavailable */ }
    paint();
    window.dispatchEvent(new Event("themechange"));
  });
}

function footer() {
  const f = $("footer.site .inner");
  if (!f || !D.meta) return;
  h("span", {}, f, T(`Chain data to epoch ${D.meta.tip_epoch}`, `エポック ${D.meta.tip_epoch} までのチェーンデータ`));
  const navLinks = JA
    ? [["index.html", "結果"], ["methods.html", "仕組み"], ["propose.html", "参加・提案"]]
    : [["index.html", "Results"], ["methods.html", "How it works"], ["propose.html", "Contribute"]];
  for (const [href, label] of navLinks) h("a", { href }, f, label);
  if (D.meta.repository) h("a", { href: D.meta.repository }, f, T("Source code", "ソースコード"));
}
function setupLangSwitch() {
  const link = $("#lang-switch");
  if (!link) return;
  link.addEventListener("click", () => {
    if (location.hash) {
      const base = link.getAttribute("href").split("#")[0];
      link.setAttribute("href", base + location.hash);
    }
  });
}

setupTheme();
setupInfo();
setupLangSwitch();
footer();

for (const host of document.querySelectorAll("[data-icon]")) icon(host.dataset.icon, host);
if (D.meta?.repository && $("#source")) {
  $("#source").href = D.meta.repository;
  $("#source").hidden = false;
}
