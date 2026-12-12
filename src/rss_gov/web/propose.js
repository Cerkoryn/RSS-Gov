// The proposal form. Fields, limits and help texts come from rss_gov/proposals.py via data.js.
const F = D.form;
const values = { ...F.defaults };
const OPEN = new Set(["The building blocks"]); // always shown; the other groups fold away
let previewTimer = null, previewSerial = 0, splitWorker = null;
const CHECKS_URL = document.querySelector('script[src^="checks.js"]')?.src || "checks.js";
const REPO = D.meta.repository ? D.meta.repository.replace(/\/$/, "") : null;
const inputs = {};
const groups = {};

const isDefault = (f) => {
  const v = values[f.name], d = F.defaults[f.name];
  if (f.kind === "bool") return !!v === !!d; // fee_ada is a number in a rule, yes or no here
  return v === d || ((v === null || v === "") && (d === null || d === undefined));
};

// Contribution links follow the repository configured for this copy of the site.
function contributions() {
  const brief = $("#agent-brief");
  const status = $("#brief-status");
  const tasks = {
    agent: "Goal: propose a reward rule that improves net benefit or extends a two-axis Pareto frontier without hiding large trade-offs. Inspect results/report.md, config.yaml and results/proposals/ first to see what has already been tested. Keep the evaluator fixed and compare against every existing design plus unpaid governance on matched seeds. Report all five measures, paired 95% intervals, single-response sensitivity and trade-offs. Avoid tuning settings to fixed-seed noise. If existing settings express the rule, prepare the YAML for a GitHub proposal issue; if a new building block is needed, follow program.md for a pull request. Update LESSONS.md only if you find a clear cross-design trend, and flag any model gaps as a method review.",
    lessons: "Goal: test and try to disprove an active claim in LESSONS.md (without needing to submit a new reward rule). Cite its lesson ID, prediction and scope, and define what would contradict it before searching. Reproduce the cited comparison under the same fixed evaluator, check paired 95% intervals and meaningful thresholds (or exact snapshot calculations), and search for counterexamples across budgets and response scenarios. Keep supported claims, narrow overbroad ones, or remove disproved lessons—never reuse retired IDs or edit LESSONS-HISTORY.md. Document all five measures and reproducible commands in a pull request.",
    method: "Goal: audit the simulation model, behavioural assumptions, calibration or static checks for flaws or blind spots. Inspect METHODS.md alongside model.py, calibrate.py, static.py, ranking.py and config.yaml. Identify a specific claim, assumption or calculation that looks wrong, construct a concrete counterexample or test, state which stakeholders and results would shift and in what direction, and define a check that could disprove your explanation. Do not change the evaluator to favour a specific reward design; prepare a method review issue instead."
  };
  const validTasks = new Set(Object.keys(tasks));
  function selectTask(task) {
    if (!validTasks.has(task)) task = "agent";
    for (const b of $("#lessons").children) b.setAttribute("aria-pressed", b.value === task);
    brief.value = `Work in ${REPO || "the RSS-Gov repository"}.\nRead AGENTS.md, program.md, METHODS.md and LESSONS.md first.\n\n${tasks[task]}`;
    status.textContent = "";
  }
  for (const b of $("#lessons").children) b.addEventListener("click", () => {
    selectTask(b.value);
    history.replaceState(null, "", "#" + b.value);
  });
  const initialTask = location.hash.slice(1);
  selectTask(validTasks.has(initialTask) ? initialTask : "agent");
  addEventListener("hashchange", () => {
    const t = location.hash.slice(1);
    if (validTasks.has(t)) selectTask(t);
  });
  if (REPO) {
    const docs = (host, links) => {
      host.textContent = "";
      for (const [label, path] of links) {
        if (host.childNodes.length) host.appendChild(document.createTextNode(" · "));
        h("a", { href: `${REPO}/${path}`, target: "_blank", rel: "noopener" }, host, label);
      }
    };
    docs($("#agent-docs"), [["program.md", "blob/main/program.md"], ["AGENTS.md", "blob/main/AGENTS.md"], ["LESSONS.md", "blob/main/LESSONS.md"], ["GitHub repo", ""]]);
    docs($("#building-docs"), [["program.md", "blob/main/program.md"], ["CONTRIBUTING.md", "blob/main/CONTRIBUTING.md"]]);
    h("a", { className: "button primary", href: `${REPO}/issues/new?template=method.yml`, target: "_blank", rel: "noopener" }, $("#method-actions"), "Open a method review");
  } else {
    $("#agent-docs").textContent = "Read program.md in your RSS-Gov checkout. This copy has no repository configured.";
  }
  $("#copy-brief").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(brief.value);
      status.textContent = "Brief copied.";
    } catch (_) {
      brief.focus();
      brief.select();
      status.textContent = "Copy the selected text manually.";
    }
  });
}

// ---------- the form ----------
function buildForm() {
  const form = $("#fields");
  for (const group of [...new Set(F.fields.map((f) => f.group))]) {
    const box = h("details", { className: "group", open: OPEN.has(group) }, form);
    const summary = h("summary", {}, box, group);
    const note = h("span", { className: "state-note" }, summary);
    const set = h("fieldset", {}, box);
    groups[group] = { box, note };
    for (const f of F.fields.filter((q) => q.group === group)) {
      const row = h("div", { className: "field" }, set);
      const id = "f-" + f.name;
      const head = h("div", { className: "title-row" }, row);
      h("label", { htmlFor: id }, head, f.label);
      info(head, f.help, "About " + f.label);
      const control = h("div", { className: "control" }, row);
      let input;
      if (f.kind === "bool") {
        input = h("input", { type: "checkbox", id }, control);
        input.addEventListener("change", () => set1(f.name, input.checked));
      } else if (f.kind === "choice") {
        input = h("select", { id }, control);
        for (const [value, label] of f.choices) h("option", { value }, input, label);
        input.addEventListener("change", () => set1(f.name, input.value));
      } else {
        const slider = f.max - f.min <= 10;
        input = h("input", { type: slider ? "range" : "number", id, min: f.min, max: f.max, step: f.step }, control);
        if (f.optional) input.placeholder = "no cap";
        input.addEventListener("input", () => {
          const raw = input.value.trim();
          set1(f.name, raw === "" ? (f.optional ? null : f.min) : Number(raw));
        });
      }
      const out = h("div", { className: "readout" }, control);
      inputs[f.name] = { f, input, out };
    }
  }
  for (const id of ["m-name", "m-hypothesis", "m-author"]) $("#" + id).addEventListener("input", changed);
}
function set1(name, v) {
  values[name] = v;
  changed();
}
function fill(from) {
  Object.assign(values, F.defaults, from);
  for (const { f, input } of Object.values(inputs)) {
    const v = values[f.name];
    if (f.kind === "bool") input.checked = !!v;
    else input.value = v === null || v === undefined ? "" : v;
  }
  for (const [group, { box }] of Object.entries(groups)) {
    if (!OPEN.has(group) && F.fields.some((f) => f.group === group && !isDefault(f))) box.open = true;
  }
  changed();
}
// Every listed rule is a starting point: its settings without the budget.
const RULES = new Map();
for (const s of D.designs || []) if (!RULES.has(s.rule)) RULES.set(s.rule, s);
const rule = (s) => Object.fromEntries(Object.entries(s.scheme).filter(([k]) => k !== "budget_ada"));
function presets() {
  const sel = $("#preset");
  const groups = [["idea", "Ideas"], ["grid", "The grid of building blocks"], ["proposal", "Proposals"]];
  for (const [kind, label] of groups) {
    const list = [...RULES.values()].filter((s) => s.kind === kind);
    if (!list.length) continue;
    const g = h("optgroup", { label }, sel);
    for (const s of list) h("option", { value: s.rule }, g, kind === "idea" ? `${s.idea} (${s.rule})` : pretty(s.rule));
  }
  sel.addEventListener("change", () => fill(rule(RULES.get(sel.value))));
  const m = /from=([^&]+)/.exec(location.hash);
  const named = m && (D.designs || []).find((s) => s.name === decodeURIComponent(m[1]));
  const start = named ? RULES.get(named.rule) : RULES.get("proportional") || RULES.values().next().value;
  if (named) {
    $("#m-name").value = named.rule + "_variant";
    wanted = named.fee || named.budget;
    $("#builder").scrollIntoView();
  }
  if (start) { sel.value = start.rule; fill(rule(start)); } else fill({});
}
// The rule runs at every budget, or at every fee if a fee pays it; the instant checks and the
// sentence show one of them.
let shownFee = null, wanted = null;
function shownAt(fee) {
  if (shownFee === fee) return;
  shownFee = fee;
  const sel = $("#budget"), list = fee ? D.meta.fees : D.meta.budgets;
  sel.textContent = "";
  for (const x of list) h("option", { value: String(x) }, sel, fee ? `${num(x, 0)} ADA per action` : `${ada(x)} ADA a year`);
  sel.value = String(list.includes(wanted) ? wanted : list[Math.floor(list.length / 2)]);
}
const previewed = (p) => {
  const at = Number($("#budget").value);
  return { ...F.defaults, ...p, budget_ada: p.fee_ada ? 0 : at, fee_ada: p.fee_ada ? at : 0 };
};

// ---------- what is sent ----------
function payload() {
  const out = { name: $("#m-name").value.trim(), hypothesis: $("#m-hypothesis").value.trim(), author: $("#m-author").value.trim() };
  for (const f of F.fields) {
    let v = values[f.name];
    if (f.kind === "int" && v !== null) v = Math.round(v);
    if (f.kind === "bool") v = !!v;
    if (f.optional && (v === "" || v === undefined)) v = null;
    out[f.name] = v;
  }
  if (!out.pledge_leverage) out.hard_cap = false;
  if (!(out.pledge_leverage || out.min_pledge_ada || out.pledge_rate)) out.pledge_hold_epochs = 0;
  if (!out.n_pay) out.roll_down = false;
  return out;
}
function yaml(p, withIdea = true) {
  const q = (v) => (v === null || v === undefined ? "null" : typeof v === "string" ? JSON.stringify(v) : String(v));
  const lines = [`- name: ${q(p.name || "my_proposal")}`];
  if (p.hypothesis && withIdea) lines.push(`  hypothesis: ${q(p.hypothesis)}`);
  if (p.author) lines.push(`  author: ${q(p.author)}`);
  for (const f of F.fields) lines.push(`  ${f.name}: ${q(p[f.name])}`);
  return lines.join("\n") + "\n";
}

function changed() {
  for (const { f, input, out } of Object.values(inputs)) {
    out.textContent = f.kind === "bool" || f.kind === "choice" ? "" : setting(f, values[f.name]);
    if (f.name === "hard_cap") input.disabled = !values.pledge_leverage;
    if (f.name === "pledge_hold_epochs") input.disabled = !(values.pledge_leverage || values.min_pledge_ada || values.pledge_rate);
    if (f.name === "roll_down") input.disabled = !values.n_pay;
  }
  for (const [group, { note }] of Object.entries(groups)) {
    const changedHere = F.fields.filter((f) => f.group === group && !isDefault(f)).length;
    note.textContent = OPEN.has(group) ? "" : changedHere ? `${changedHere} set` : "off";
  }
  const p = payload();
  shownAt(p.fee_ada);
  $("#plain").textContent = Checks.sentence(previewed(p), D.meta.period);
  $("#budget-note").textContent = p.fee_ada ? "Preview fee" : "Preview budget";
  $("#yaml").textContent = yaml(p);
  clearTimeout(previewTimer);
  previewSerial++;
  previewTimer = setTimeout(() => renderChecks(check(p)), 150);
}

// ---------- instant checks: the rule applied to today's DReps, in this browser ----------
// The same limits proposals.py applies, so a rule that passes here is accepted there.
function invalid(p) {
  for (const f of F.fields) {
    const v = p[f.name];
    if (f.kind === "bool" || f.kind === "choice" || (f.optional && v === null)) continue;
    if (typeof v !== "number" || !Number.isFinite(v) || v < f.min || v > f.max) return `${f.label}: between ${setting(f, f.min)} and ${setting(f, f.max)}.`;
    if (f.kind === "int" && v !== Math.round(v)) return `${f.label}: a whole number.`;
  }
  const fixedPay = Checks.fixedPayError(p);
  if (fixedPay) return fixedPay;
  if (p.skip_share && p.k_exclude) return "Skip the largest by number or by share of voting power, not both: set one of them to 0.";
  if (p.delegator_yield_cap && p.delegator_yield_cap < 1) return "The delegator yield cap is 0 (off) or at least 1, the flat yield itself.";
  if (p.pledge_leverage && p.pledge_leverage < 1) return "The pledge leverage L is 0 (off) or at least 1.";
  return null;
}
function sameAs(p) {
  const keys = F.fields.map((f) => f.name);
  const canonical = Checks.normalized({ ...F.defaults, ...p });
  const same = [...RULES.values()].find((s) => {
    const other = Checks.normalized({ ...F.defaults, ...s.scheme });
    return keys.every((k) => other[k] === canonical[k]);
  });
  return same ? same.rule : null;
}
let accountsLoading = false;
function check(p, splits = false) {
  const today = window.RSS_TODAY;
  p = previewed(p);
  if (!today) return { error: "The instant checks need today.js, which this copy of the site lacks." };
  const bad = invalid(p);
  if (bad) return { error: bad };
  if (p.delegator_share > 0 && !window.RSS_ACCOUNTS) {
    if (!accountsLoading) { // about 1 MB, so it is fetched only for rules that pay delegators
      accountsLoading = true;
      const s = h("script", { src: today.accounts }, document.body);
      s.addEventListener("load", changed);
      s.addEventListener("error", () => { accountsLoading = false; renderChecks({ error: "Could not load the delegator accounts." }); });
    }
    return { loading: true };
  }
  return {
    pilot_testable: !(p.hard_cap || p.fee_ada > 0), // Scheme.feasibility
    notes: Checks.notes(p),
    checks: Checks.analyse(p, today, window.RSS_ACCOUNTS, { splits }),
    same_as: sameAs(p),
  };
}
// Exhaustive calculations are requested explicitly and use the same checks.js in a
// worker, leaving form controls responsive. A local-file copy can fall back on demand.
function runSplits(result, button) {
  const id = previewSerial;
  button.disabled = true; button.textContent = "Checking every incumbent…";
  const finish = (message) => {
    if (id !== previewSerial) return;
    if (message.error) { button.disabled = false; button.textContent = "Retry all split checks"; say(message.error, "err"); return; }
    renderChecks({ ...result, checks: message.checks });
  };
  const scheme = previewed(payload());
  const fallback = () => setTimeout(() => {
    if (id === previewSerial) finish({ checks: Checks.analyse(scheme, window.RSS_TODAY, window.RSS_ACCOUNTS) });
  }, 0);
  try {
    if (!splitWorker) {
      splitWorker = new Worker(CHECKS_URL);
      splitWorker.addEventListener("message", ({ data }) => {
        if (data.id === previewSerial && splitWorker.finish) splitWorker.finish(data);
      });
      splitWorker.addEventListener("error", () => {
        const retry = splitWorker.fallback;
        splitWorker.terminate(); splitWorker = null;
        if (retry) retry();
      });
    }
    splitWorker.finish = finish;
    splitWorker.fallback = fallback;
    splitWorker.postMessage({ id, scheme, today: window.RSS_TODAY, accounts: window.RSS_ACCOUNTS });
  } catch (_) { fallback(); }
}

function renderChecks(r) {
  const host = $("#checks"), badges = $("#badges");
  host.textContent = "";
  badges.textContent = "";
  if (r.loading) {
    h("p", { className: "small" }, host, "Loading today's delegators for the delegator checks…");
    return;
  }
  if (r.error) {
    h("p", { className: "status err" }, host, r.error);
    return;
  }
  if (!r.pilot_testable) h("span", { className: "badge" }, badges, "Hard fork required");
  if (r.same_as) h("span", { className: "badge bad" }, badges, "Already listed as " + r.same_as);
  const c = r.checks;
  const kpis = h("div", { className: "kpis" }, host);
  const kpi = (label, value) => { const k = h("div", { className: "kpi" }, kpis); h("div", { className: "k" }, k, label); h("div", { className: "v" }, k, value); };
  kpi("DReps paid today", num(c.paid_dreps, 0));
  kpi(c.fee_share ? "Expected annual fee funding" : "Annual funding ceiling", ada(c.annual_budget_ceiling_ada) + " ADA");
  kpi("Annualised payouts", ada(c.annual_snapshot_cost_ada) + " ADA");
  kpi("Largest award per epoch", c.max_award === null ? "–" : ada(c.max_award) + " ADA");
  const points = (q) => num(q * 100, 1) + " pp";
  kpi("Sybil split risk", c.splits_computed ? points(c.split_gain) : "Not computed");
  h("p", { className: "small" }, host, "Simulated costs can change as voting and delegation respond to rewards.");
  if (!c.splits_computed) {
    const run = h("button", { type: "button", className: "ghost" }, host, "Run all split checks");
    run.addEventListener("click", () => runSplits(r, run));
    h("p", { className: "small" }, host, "Test whether splitting into multiple DReps increases rewards.");
  } else h("p", { className: "small" }, host, `Largest extra share from splitting: ${num(c.split_gain * 100, 1)} percentage points of total rewards (assuming full voting and cooperating delegators).`);
  const more = h("details", { className: "more" }, host);
  h("summary", {}, more, "Payout and split details");
  const dl = h("dl", { className: "facts" }, more);
  const row = (k, v) => { h("dt", {}, dl, k); h("dd", {}, dl, v); };
  if (c.top10_award_share !== null) row("Share of DReps' pay that goes to the 10 best paid", pct(c.top10_award_share));
  if (c.splits_computed) {
    row(`An outsider with ${ada(window.RSS_TODAY.outsider)} ADA could take`, pct(c.newcomer_capture));
    row("…of which from splitting", pct(c.newcomer_extra));
    row("Incumbent group extra share", points(c.incumbent_extra));
    row("Operator extra share, including traced self-stake", points(c.operator_extra));
    row("Group cash gain per epoch (whole versus split)", ada(c.incumbent_cash_gain_ada) + " ADA");
    row("Operator cash gain per epoch", ada(c.operator_cash_gain_ada) + " ADA");
    row("Today’s total spend per epoch (common reference)", ada(c.reference_spend_ada) + " ADA");
    row("Group extra share with 75 identities (sensitivity)", points(c.split75_extra));
    const rule = previewed(payload());
    const countsMatter = rule.min_delegators || rule.basis === "delegators";
    row("Operator extra from moving only traced own ADA", countsMatter ? "Not tested" : points(c.self_move_extra));
    if (c.self_move_rank) row("Self-move baseline → resulting share", `${pct(c.self_move_base_share, 1)} → ${pct(c.self_move_split_share, 1)}`);
    row("Operator extra from shedding outside delegation in one identity", countsMatter ? "Not tested" : points(c.self_shed_extra));
    h("p", { className: "small" }, more, "Operator cases count DRep awards and yield on traced own ADA. A self-only move pays a new deposit and leaves outside delegators in place; it is tried only when account counts do not matter. Shedding delegation may be unavailable in practice. These diagnostics do not replace the group penalty.");
  }
  row("Voting power kept", pct(c.power_kept));
  if (c.fee_share) row("Paid by fees, at the past pace of actions", pct(c.fee_share));
  if (c.paid_delegators) row("Delegating accounts paid today", num(c.paid_delegators, 0));
  if (r.notes && r.notes.length) {
    const ul = h("ul", { className: "notes" }, more);
    for (const n of r.notes) h("li", {}, ul, n);
  }
}

// ---------- actions ----------
function actions() {
  const host = $("#actions");
  host.textContent = "";
  if (REPO) {
    // GitHub's issue form for proposals, filled in: the proposer only has to press Submit.
    const b = h("a", { className: "button primary", target: "_blank", rel: "noopener" }, host, "Submit on GitHub");
    b.title = "Opens a filled-in proposal on GitHub. Needs a GitHub account.";
    b.addEventListener("click", (e) => {
      const p = payload();
      const same = sameAs(p);
      const bad = !p.name ? "Give the proposal a short name first (step 3)." : invalid(p) || (same && `This rule is already listed as ${same}.`);
      if (bad) { e.preventDefault(); say(bad, "err"); return; }
      const q = new URLSearchParams({ template: "proposal.yml", title: "Proposal: " + p.name, hypothesis: p.hypothesis, rule: yaml(p, false) });
      b.href = `${REPO}/issues/new?${q}`;
      say("Select “Create” on GitHub to submit your rule for simulation and publication.", "ok");
    });
  }
  const dl = h("button", { className: "ghost", type: "button" }, host, "Download");
  dl.title = "Download the proposal as a YAML file, for rss-gov submit";
  dl.addEventListener("click", () => {
    const p = payload();
    const blob = new Blob([yaml(p)], { type: "text/yaml" });
    const a = h("a", { href: URL.createObjectURL(blob), download: (p.name || "proposal").replace(/[^a-z0-9_]+/gi, "_") + ".yaml" }, document.body);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  });
  const cp = h("button", { className: "ghost", type: "button" }, host, "Copy");
  cp.title = "Copy the proposal as YAML";
  cp.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(yaml(payload())); say("Copied.", "ok"); } catch (e) { say("Copying is blocked here; use the YAML below.", "err"); }
  });
}
function say(message, kind = "") {
  const s = $("#status");
  s.className = "status " + kind;
  s.textContent = message;
}

// ---------- the list of proposals ----------
function renderList(rows) {
  const host = $("#list");
  host.textContent = "";
  if (!rows.length) { h("p", { className: "empty" }, host, "No published proposals yet."); return; }
  const table = h("table", {}, host);
  const head = h("tr", {}, h("thead", {}, table));
  for (const c of ["Proposal", "State"]) h("th", {}, head, c);
  const body = h("tbody", {}, table);
  for (const p of rows) {
    const tr = h("tr", {}, body);
    const td = h("td", { style: "min-width:260px" }, tr);
    const name = h("div", { className: "dname" }, td);
    if (RULES.has(p.name)) h("a", { href: "index.html#rule=" + encodeURIComponent(p.name) }, name, pretty(p.name));
    else name.textContent = pretty(p.name);
    const by = h("div", { className: "small" }, td, `${p.author || "Anonymous"} · ${date(p.submitted, false)}`);
    if (p.issue && REPO) {
      by.appendChild(document.createTextNode(" · "));
      h("a", { href: `${REPO}/issues/${p.issue}`, target: "_blank", rel: "noopener" }, by, `the idea behind it (#${p.issue})`);
    }
    if (p.hypothesis) { const q = h("div", { className: "small", style: "max-width:460px; margin-top:4px; font-style:italic" }, td, "“" + (p.hypothesis.length > 220 ? p.hypothesis.slice(0, 219) + "…" : p.hypothesis) + "”"); q.title = p.hypothesis; }
    const span = h("span", { className: "state" }, h("td", {}, tr));
    h("span", { className: "dot", style: `background:${RULES.has(p.name) ? "var(--good)" : "var(--neutral)"}` }, span);
    span.appendChild(document.createTextNode(RULES.has(p.name) ? "Simulated" : "Waiting"));
  }
}
function showList() {
  renderList(D.proposals || []);
  if (REPO) {
    const note = h("p", { className: "small", style: "margin:12px 0 0" }, $("#list"));
    h("a", { href: `${REPO}/issues?q=${encodeURIComponent("is:issue is:open label:proposal")}`, target: "_blank", rel: "noopener" }, note, "View pending proposals on GitHub");
  }
}

function start() {
  contributions();
  buildForm();
  $("#budget").addEventListener("change", changed);
  presets();
  if (!REPO) say("Offline copy. Download your proposal to submit it later.", "ok");
  actions();
  changed();
  showList();
}
start();
