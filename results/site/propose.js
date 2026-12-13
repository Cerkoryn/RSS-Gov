// The proposal form. Fields, limits and help texts come from rss_gov/proposals.py via data.js.
const F = D.form;
const _JA = typeof JA !== "undefined" ? JA : null;
const _T = typeof T !== "undefined" ? T : (en) => en;
const _ROOT = typeof ASSET_ROOT !== "undefined" ? ASSET_ROOT : "";
const values = { ...F.defaults };
const OPEN = new Set(["The building blocks"]); // always shown; the other groups fold away
let previewTimer = null, previewSerial = 0, splitWorker = null;
const CHECKS_URL = document.querySelector('script[src*="checks.js"]')?.src || (_ROOT + "checks.js");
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
  const tasks = JA ? JA.agentTasks : {
    agent: "Goal: propose a reward rule that improves net benefit or extends a two-axis Pareto frontier without hiding large trade-offs. Inspect results/report.md, config.yaml and results/proposals/ first to see what has already been tested. Keep the evaluator fixed and compare against every existing design plus unpaid governance on matched seeds. Report all five measures, paired 95% intervals, single-response sensitivity and trade-offs. Avoid tuning settings to fixed-seed noise. If existing settings express the rule, prepare the YAML for a GitHub proposal issue. If a new building block is needed, follow program.md for a pull request. Update LESSONS.md only if you find a clear cross-design trend, and flag any model gaps as a method review.",
    lessons: "Goal: test and try to disprove an active claim in LESSONS.md (without needing to submit a new reward rule). Cite its lesson ID, prediction and scope, and define what would contradict it before searching. Reproduce the cited comparison under the same fixed evaluator, check paired 95% intervals and meaningful thresholds (or exact snapshot calculations), and search for counterexamples across budgets and response scenarios. Keep supported claims, narrow overbroad ones, or remove disproved lessons. Never reuse retired IDs or edit LESSONS-HISTORY.md. Document all five measures and reproducible commands in a pull request.",
    method: "Goal: audit the simulation model, behavioural assumptions, calibration or static checks for flaws or blind spots. Inspect METHODS.md alongside model.py, calibrate.py, static.py, ranking.py and config.yaml. Identify a specific claim, assumption or calculation that looks wrong, construct a concrete counterexample or test, state which stakeholders and results would shift and in what direction, and define a check that could disprove your explanation. Do not change the evaluator to favour a specific reward design. Prepare a method review issue instead."
  };
  const reporting = T("Report the evaluated method/revision, snapshot epoch, full comparison universe, submission date and a primary outcome declared before searching. Show all five measures and losses outside any selected pair of axes.", "評価した手法・リビジョン、スナップショットのエポック、比較対象全体、提出日、探索前に宣言した主要評価指標を報告してください。5指標すべてと、選択した2軸以外での悪化も示してください。");
  const validTasks = new Set(Object.keys(tasks));
  function selectTask(task) {
    if (!validTasks.has(task)) task = "agent";
    for (const b of $("#lessons").children) b.setAttribute("aria-pressed", b.value === task);
    brief.value = JA
      ? `対象リポジトリ: ${REPO || "RSS-Gov リポジトリ"}\nまず AGENTS.md、program.md、METHODS.md（または METHODS.ja.md）、LESSONS.md を読んでください。\n\n${tasks[task]}\n\n${reporting}`
      : `Work in ${REPO || "the RSS-Gov repository"}.\nRead AGENTS.md, program.md, METHODS.md and LESSONS.md first.\n\n${tasks[task]}\n\n${reporting}`;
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
    docs($("#agent-docs"), [["program.md", "blob/main/program.md"], ["AGENTS.md", "blob/main/AGENTS.md"], ["LESSONS.md", "blob/main/LESSONS.md"], [T("GitHub repo", "GitHubリポジトリ"), ""]]);
    docs($("#building-docs"), [["program.md", "blob/main/program.md"], ["CONTRIBUTING.md", "blob/main/CONTRIBUTING.md"]]);
    h("a", { className: "button primary", href: `${REPO}/issues/new?template=method.yml`, target: "_blank", rel: "noopener" }, $("#method-actions"), T("Open a method review", "手法レビューを開く"));
  } else {
    $("#agent-docs").textContent = T("Read program.md in your RSS-Gov checkout. This copy has no repository configured.", "手元のRSS-Govリポジトリで program.md を参照してください（このコピーにはリポジトリURLが未設定です）。");
  }
  $("#copy-brief").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(brief.value);
      status.textContent = T("Brief copied.", "指示文をコピーしました。");
    } catch (_) {
      brief.focus();
      brief.select();
      status.textContent = T("Copy the selected text manually.", "選択されたテキストを手動でコピーしてください。");
    }
  });
}

// ---------- the form ----------
function buildForm() {
  const form = $("#fields");
  for (const group of [...new Set(F.fields.map((f) => f.group))]) {
    const box = h("details", { className: "group", open: OPEN.has(group) }, form);
    const summary = h("summary", {}, box, JA?.groupNames[group] || group);
    const note = h("span", { className: "state-note" }, summary);
    const set = h("fieldset", {}, box);
    groups[group] = { box, note };
    for (const f of F.fields.filter((q) => q.group === group)) {
      const jf = JA?.fields[f.name];
      const fLabel = jf?.label || f.label;
      const fHelp = jf?.help || f.help;
      const row = h("div", { className: "field" }, set);
      const id = "f-" + f.name;
      const head = h("div", { className: "title-row" }, row);
      h("label", { htmlFor: id }, head, fLabel);
      info(head, fHelp, T("About " + fLabel, fLabel + "について"));
      const control = h("div", { className: "control" }, row);
      let input;
      if (f.kind === "bool") {
        input = h("input", { type: "checkbox", id }, control);
        input.addEventListener("change", () => set1(f.name, input.checked));
      } else if (f.kind === "choice") {
        input = h("select", { id }, control);
        for (const [value, label] of f.choices) h("option", { value }, input, jf?.choices?.[value] || label);
        input.addEventListener("change", () => set1(f.name, input.value));
      } else {
        const slider = f.max - f.min <= 10;
        input = h("input", { type: slider ? "range" : "number", id, min: f.min, max: f.max, step: f.step }, control);
        if (f.optional) input.placeholder = T("no cap", "上限なし");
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
  const groups = JA
    ? [["idea", "アイデア"], ["grid", "基本ブロックの組み合わせ"], ["proposal", "コミュニティ提案"]]
    : [["idea", "Ideas"], ["grid", "The grid of building blocks"], ["proposal", "Proposals"]];
  for (const [kind, label] of groups) {
    const list = [...RULES.values()].filter((s) => s.kind === kind);
    if (!list.length) continue;
    const g = h("optgroup", { label }, sel);
    for (const s of list) {
      const baseTitle = window.designTitle(s);
      const optLabel = baseTitle + (s.scheme.pledge_leverage && !/\bL\s*=/.test(baseTitle) ? `, L = ${num(s.scheme.pledge_leverage, 0)}` : "");
      h("option", { value: s.rule }, g, optLabel);
    }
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
  for (const x of list) h("option", { value: String(x) }, sel, fee ? T(`${num(x, 0)} ADA per action`, `1提案あたり ${num(x, 0)} ADA`) : T(`${ada(x)} ADA a year`, `年間 ${ada(x)} ADA`));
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
    note.textContent = OPEN.has(group) ? "" : changedHere ? T(`${changedHere} set`, `${changedHere}件設定済み`) : T("off", "未設定");
  }
  const p = payload();
  shownAt(p.fee_ada);
  $("#plain").textContent = JA ? JA.sentence(previewed(p), D.meta.period) : Checks.sentence(previewed(p), D.meta.period);
  $("#budget-note").textContent = p.fee_ada ? T("Preview fee", "プレビュー手数料") : T("Preview budget", "プレビュー予算");
  $("#yaml").textContent = yaml(p);
  $("#issue-hypothesis").value = p.hypothesis;
  $("#issue-rule").value = yaml(p, false);
  const submit = $("#submit-proposal");
  if (submit) submit.href = issueURL(p);
  clearTimeout(previewTimer);
  previewSerial++;
  previewTimer = setTimeout(() => renderChecks(check(p)), 150);
}

// ---------- instant checks: the rule applied to today's DReps, in this browser ----------
// The same limits proposals.py applies, so a rule that passes here is accepted there.
function invalid(p) {
  for (const f of F.fields) {
    const v = p[f.name];
    const fLabel = _JA?.fields[f.name]?.label || f.label;
    if (f.kind === "bool" || f.kind === "choice" || (f.optional && v === null)) continue;
    if (typeof v !== "number" || !Number.isFinite(v) || v < f.min || v > f.max) return _T(`${fLabel}: between ${setting(f, f.min)} and ${setting(f, f.max)}.`, `${fLabel}: ${setting(f, f.min)}〜${setting(f, f.max)}の範囲で入力してください。`);
    if (f.kind === "int" && v !== Math.round(v)) return _T(`${fLabel}: a whole number.`, `${fLabel}: 整数を入力してください。`);
  }
  const fixedPay = _JA ? _JA.fixedPayError(p) : Checks.fixedPayError(p);
  if (fixedPay) return fixedPay;
  if (p.skip_share && p.k_exclude) return _T("Skip the largest by number or by share of voting power, not both: set one of them to 0.", "上位DRepの除外は「人数」か「投票力シェア」のどちらか一方のみ指定できます。もう一方を0にしてください。");
  if (p.delegator_yield_cap && p.delegator_yield_cap < 1) return _T("The delegator yield cap is 0 (off) or at least 1, the flat yield itself.", "委任者利回りの上限倍率は0（無効）または1以上にしてください。");
  if (p.pledge_leverage && p.pledge_leverage < 1) return _T("The pledge leverage L is 0 (off) or at least 1.", "プレッジレバレッジ L は0（無効）または1以上にしてください。");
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
  if (!today) return { error: T("The instant checks need today.js, which this copy of the site lacks.", "即時チェックに必要な today.js がこのコピーに含まれていません。") };
  const bad = invalid(p);
  if (bad) return { error: bad };
  if (p.delegator_share > 0 && !window.RSS_ACCOUNTS) {
    if (!accountsLoading) { // about 1 MB, so it is fetched only for rules that pay delegators
      accountsLoading = true;
      const s = h("script", { src: ASSET_ROOT + today.accounts }, document.body);
      s.addEventListener("load", changed);
      s.addEventListener("error", () => { accountsLoading = false; renderChecks({ error: T("Could not load the delegator accounts.", "委任者口座データを読み込めませんでした。") }); });
    }
    return { loading: true };
  }
  return {
    pilot_testable: !(p.hard_cap || p.fee_ada > 0), // Scheme.feasibility
    notes: JA ? JA.notes(p) : Checks.notes(p),
    checks: Checks.analyse(p, today, window.RSS_ACCOUNTS, { splits }),
    same_as: sameAs(p),
  };
}
// Exhaustive calculations are requested explicitly and use the same checks.js in a
// worker, leaving form controls responsive. A local-file copy can fall back on demand.
function runSplits(result, button) {
  const id = previewSerial;
  button.disabled = true; button.textContent = T("Checking every incumbent…", "全既存DRepの分裂を検査中…");
  const finish = (message) => {
    if (id !== previewSerial) return;
    if (message.error) { button.disabled = false; button.textContent = T("Retry all split checks", "分裂チェックを再実行"); say(message.error, "err"); return; }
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
    h("p", { className: "small" }, host, T("Loading today's delegators for the delegator checks…", "委任者チェック用の口座データを読み込み中…"));
    return;
  }
  if (r.error) {
    h("p", { className: "status err" }, host, r.error);
    return;
  }
  if (!r.pilot_testable) h("span", { className: "badge" }, badges, T("Hard fork required", "ハードフォーク要"));
  if (r.same_as) h("span", { className: "badge bad" }, badges, T("Already listed as " + r.same_as, "既存ルールと重複: " + r.same_as));
  const c = r.checks;
  const kpis = h("div", { className: "kpis" }, host);
  const kpi = (label, value) => { const k = h("div", { className: "kpi" }, kpis); h("div", { className: "k" }, k, label); h("div", { className: "v" }, k, value); };
  kpi(T("DReps paid today", "現在の支給対象DRep数"), num(c.paid_dreps, 0));
  kpi(c.fee_share ? T("Expected annual fee funding", "想定年間手数料財源") : T("Annual funding ceiling", "年間予算上限"), ada(c.annual_budget_ceiling_ada) + " ADA");
  kpi(T("Annualised payouts", "年換算の支給額"), ada(c.annual_snapshot_cost_ada) + " ADA");
  kpi(T("Largest award per epoch", "1エポック最大支給額"), c.max_award === null ? "–" : ada(c.max_award) + " ADA");
  const points = (q) => num(q * 100, 1) + T(" pp", " pt");
  kpi(T("Sybil split risk", "シビル分裂リスク"), c.splits_computed ? points(c.split_gain) : T("Not computed", "未計算"));
  h("p", { className: "small" }, host, T("Simulated costs can change as voting and delegation respond to rewards.", "シミュレーション上のコストは、報酬に対する投票・委任の変化で変動します。"));
  if (!c.splits_computed) {
    const run = h("button", { type: "button", className: "ghost" }, host, T("Run all split checks", "全分裂チェックを実行"));
    run.addEventListener("click", () => runSplits(r, run));
    h("p", { className: "small" }, host, T("Test whether splitting into multiple DReps increases rewards.", "複数のDRepに分裂して報酬を増やせるか検査します。"));
  } else h("p", { className: "small" }, host, T(
    `Largest extra share from splitting: ${num(c.split_gain * 100, 1)} percentage points of total rewards (assuming full voting and cooperating delegators).`,
    `分裂による最大の追加報酬シェアは総報酬の ${num(c.split_gain * 100, 1)} ポイントです（全投票・委任者同行を仮定）。`
  ));
  const more = h("details", { className: "more" }, host);
  h("summary", {}, more, T("Payout and split details", "支給額と分裂の詳細"));
  const dl = h("dl", { className: "facts" }, more);
  const row = (k, v) => { h("dt", {}, dl, k); h("dd", {}, dl, v); };
  if (c.top10_award_share !== null) row(T("Share of DReps' pay that goes to the 10 best paid", "DRep報酬の上位10人への集中度"), pct(c.top10_award_share));
  if (c.splits_computed) {
    row(T(`An outsider with ${ada(window.RSS_TODAY.outsider)} ADA could take`, `${ada(window.RSS_TODAY.outsider)} ADA保有の外部者が得られる割合`), pct(c.newcomer_capture));
    row(T("…of which from splitting", "うち分裂による上乗せ分"), pct(c.newcomer_extra));
    row(T("Incumbent group extra share", "既存DRepグループの分裂上乗せ"), points(c.incumbent_extra));
    row(T("Operator extra share, including traced self-stake", "運営者本人の上乗せ（追跡自己プレッジ分を含む）"), points(c.operator_extra));
    row(T("Group cash gain per epoch (whole versus split)", "グループの1エポック増収（分裂前後）"), ada(c.incumbent_cash_gain_ada) + " ADA");
    row(T("Operator cash gain per epoch", "運営者本人の1エポック増収"), ada(c.operator_cash_gain_ada) + " ADA");
    row(T("Today’s total spend per epoch (common reference)", "今日の1エポック総支給額（共通基準）"), ada(c.reference_spend_ada) + " ADA");
    row(T("Group extra share with 75 identities (sensitivity)", "75体分裂時のグループ上乗せ（感度確認）"), points(c.split75_extra));
    const rule = previewed(payload());
    const countsMatter = rule.min_delegators || rule.basis === "delegators";
    row(T("Operator extra from moving only traced own ADA", "追跡自己プレッジのみ別DRepへ移した場合の上乗せ"), countsMatter ? T("Not tested", "対象外") : points(c.self_move_extra));
    if (c.self_move_rank) row(T("Self-move baseline → resulting share", "自己プレッジ移動の前後シェア"), `${pct(c.self_move_base_share, 1)} → ${pct(c.self_move_split_share, 1)}`);
    row(T("Operator extra from shedding outside delegation in one identity", "外部委任を外した場合の運営者上乗せ"), countsMatter ? T("Not tested", "対象外") : points(c.self_shed_extra));
    h("p", { className: "small" }, more, T(
      "Operator cases count DRep awards and yield on traced own ADA. A self-only move pays a new deposit and leaves outside delegators in place. It is tried only when account counts do not matter. Shedding delegation may be unavailable in practice. These diagnostics do not replace the group penalty.",
      "運営者ケースではDRep報酬と追跡可能な自己プレッジへの利回りのみを合算します。自己プレッジ移動は新規デポジットを払い外部委任者は元のDRepに残す想定で、委任者数が影響しないルールでのみ検査します。これらの診断値はグループ基準のペナルティを置き換えるものではありません。"
    ));
  }
  row(T("Voting power kept", "維持される投票力"), pct(c.power_kept));
  if (c.fee_share) row(T("Paid by fees, at the past pace of actions", "過去の提案ペースで手数料が占める割合"), pct(c.fee_share));
  if (c.paid_delegators) row(T("Delegating accounts paid today", "現在の支給対象委任口座数"), num(c.paid_delegators, 0));
  if (r.notes && r.notes.length) {
    const ul = h("ul", { className: "notes" }, more);
    for (const n of r.notes) h("li", {}, ul, n);
  }
}

// ---------- actions ----------
function issueURL(p) {
  const q = new URLSearchParams({ template: "proposal.yml", title: "Proposal: " + p.name, hypothesis: p.hypothesis, rule: yaml(p, false) });
  return `${REPO}/issues/new?${q}`;
}
function selectForCopy(field) {
  const details = field.closest("details");
  if (details) details.open = true;
  field.focus();
  field.select();
}
async function copyField(field) {
  try {
    await navigator.clipboard.writeText(field.value);
    say(T("Copied.", "コピーしました。"), "ok");
  } catch (_) {
    selectForCopy(field);
    say(T("Copy the selected text manually with Ctrl+C or Command+C.", "選択されたテキストをCtrl+CまたはCommand+Cでコピーしてください。"), "err");
  }
}
function actions() {
  const host = $("#actions"), fallback = $("#fallback-actions");
  host.textContent = "";
  fallback.textContent = "";
  if (REPO) {
    // A real target is kept up to date, so Tab and Enter work before any pointer click.
    const b = h("a", { id: "submit-proposal", className: "button primary", href: issueURL(payload()), target: "_blank", rel: "noopener" }, host, T("Submit on GitHub", "GitHubで提出"));
    b.title = T("Opens the English GitHub proposal form. Needs a GitHub account.", "英語の提案フォームをGitHubで開きます（GitHubアカウントが必要です）。");
    b.addEventListener("click", (e) => {
      const p = payload();
      const same = sameAs(p);
      const bad = !p.name
        ? T("Give the proposal a short name first (step 3).", "先にステップ3で提案の短い名前を入力してください。")
        : invalid(p) || (same && T(`This rule is already listed as ${same}.`, `このルールはすでに ${same} として登録されています。`));
      if (bad) {
        e.preventDefault();
        say(bad, "err", true);
        return;
      }
      // Japanese text is heavily percent-encoded. Keep it copyable when a browser or
      // GitHub cannot accept a long prefilled URL; 8 KB is a conservative handoff limit.
      if (b.href.length > 8000) {
        e.preventDefault();
        selectForCopy($("#issue-hypothesis"));
        say(T("This filled link is long. Copy Hypothesis and Rule below, then open the empty GitHub form.", "入力済みリンクが長いため、下のHypothesisとRuleをコピーし、空のGitHubフォームを開いてください。"), "err");
        return;
      }
      say(T("Review Hypothesis and Rule in the English form, then select “Create” on GitHub to submit for simulation and publication.", "英語フォームのHypothesisとRuleを確認し、GitHubで「Create」を押すとシミュレーションと公開が始まります。"), "ok");
    });
    h("a", { className: "button ghost", href: `${REPO}/issues/new?template=proposal.yml`, target: "_blank", rel: "noopener" }, fallback, T("Open empty GitHub form", "空のGitHubフォームを開く"));
  }
  for (const [id, label] of [["issue-hypothesis", T("Copy Hypothesis", "Hypothesisをコピー")], ["issue-rule", T("Copy Rule", "Ruleをコピー")]]) {
    h("button", { className: "ghost", type: "button" }, fallback, label).addEventListener("click", () => copyField($("#" + id)));
  }
  const dl = h("button", { className: "ghost", type: "button" }, host, T("Download", "ダウンロード"));
  dl.title = T("Download the proposal as a YAML file, for rss-gov submit", "rss-gov submit 用のYAMLファイルとしてダウンロード");
  dl.addEventListener("click", () => {
    const p = payload();
    const blob = new Blob([yaml(p)], { type: "text/yaml" });
    const a = h("a", { href: URL.createObjectURL(blob), download: (p.name || "proposal").replace(/[^a-z0-9_]+/gi, "_") + ".yaml" }, document.body);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  });
  const cp = h("button", { className: "ghost", type: "button" }, host, T("Copy", "コピー"));
  cp.title = T("Copy the proposal as YAML", "提案をYAML形式でコピー");
  cp.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(yaml(payload())); say(T("Copied.", "コピーしました。"), "ok"); }
    catch (_) { selectForCopy($("#issue-rule")); say(T("Copying is blocked here; copy the selected Rule text manually or download the complete YAML.", "コピーが制限されています。選択されたRuleを手動でコピーするか、全文をYAMLでダウンロードしてください。"), "err"); }
  });
}
function say(message, kind = "", focus = false) {
  const s = $("#status");
  s.className = "status " + kind;
  s.textContent = message;
  if (focus) s.focus();
}

// ---------- the list of proposals ----------
function renderList(rows) {
  const host = $("#list");
  host.textContent = "";
  if (!rows.length) { h("p", { className: "empty" }, host, T("No published proposals yet.", "公開済みのコミュニティ提案はまだありません。")); return; }
  const table = h("table", {}, host);
  const head = h("tr", {}, h("thead", {}, table));
  for (const c of [T("Proposal", "提案"), T("State", "状態")]) h("th", {}, head, c);
  const body = h("tbody", {}, table);
  for (const p of rows) {
    const tr = h("tr", {}, body);
    const td = h("td", { style: "min-width:260px" }, tr);
    const name = h("div", { className: "dname" }, td);
    if (RULES.has(p.name)) h("a", { href: "index.html#rule=" + encodeURIComponent(p.name) }, name, pretty(p.name));
    else name.textContent = pretty(p.name);
    const by = h("div", { className: "small" }, td, `${p.author || T("Anonymous", "匿名")} · ${date(p.submitted, false)}`);
    if (p.issue && REPO) {
      by.appendChild(document.createTextNode(" · "));
      h("a", { href: `${REPO}/issues/${p.issue}`, target: "_blank", rel: "noopener" }, by, T(`the idea behind it (#${p.issue})`, `提案の背景 (#${p.issue})`));
    }
    if (p.hypothesis) { const q = h("div", { className: "small", style: "max-width:460px; margin-top:4px; font-style:italic" }, td, "“" + (p.hypothesis.length > 220 ? p.hypothesis.slice(0, 219) + "…" : p.hypothesis) + "”"); q.title = p.hypothesis; }
    const span = h("span", { className: "state" }, h("td", {}, tr));
    h("span", { className: "dot", style: `background:${RULES.has(p.name) ? "var(--good)" : "var(--neutral)"}` }, span);
    span.appendChild(document.createTextNode(RULES.has(p.name) ? T("Simulated", "計算済み") : T("Waiting", "待機中")));
  }
}
function showList() {
  renderList(D.proposals || []);
  if (REPO) {
    const note = h("p", { className: "small", style: "margin:12px 0 0" }, $("#list"));
    h("a", { href: `${REPO}/issues?q=${encodeURIComponent("is:issue is:open label:proposal")}`, target: "_blank", rel: "noopener" }, note, T("View pending proposals on GitHub", "GitHubで待機中の提案を見る"));
  }
}

function start() {
  contributions();
  buildForm();
  $("#budget").addEventListener("change", changed);
  presets();
  if (!REPO) say(T("Offline copy. Download your proposal to submit it later.", "オフライン版です。提案はダウンロードして後から提出できます。"), "ok");
  actions();
  changed();
  showList();
}
start();
