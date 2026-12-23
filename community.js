// GitHub supplies public titles and submission times. Only a published design
// can create a results link. The static research data also works offline.
function communityRows(proposals, designs, issues) {
  const byIssue = new Map(issues.map(p => [p.issue, p]));
  const variants = new Map();
  for (const s of designs) {
    if (s.kind !== "proposal") continue;
    if (!variants.has(s.rule)) variants.set(s.rule, []);
    variants.get(s.rule).push(s);
  }
  const rows = proposals.map(p => {
    const issue = byIssue.get(p.issue);
    byIssue.delete(p.issue);
    return { ...p, title: issue?.title, created: issue?.created || p.submitted, variants: variants.get(p.name) || [] };
  });
  for (const item of byIssue.values()) if (item.open) rows.push({ ...item, variants: [] });
  return rows.sort((a, b) => (b.created || "").localeCompare(a.created || "") || (b.issue || 0) - (a.issue || 0));
}

function community() {
  const host = $("#community");
  const home = !!$("#ranking");
  const repo = D.meta.repository?.replace(/\/$/, "");
  const issues = JSON.parse($("#community-data").textContent);
  const rows = communityRows(D.proposals || [], D.designs, issues);
  const results = rows.filter(p => p.variants.length);
  const pending = rows.filter(p => !p.variants.length);
  if (!rows.length && home) { host.hidden = true; return; }

  const titleFor = p => p.title || (p.issue ? T("Proposal #", "提案 #") + p.issue : pretty(p.name));
  const published = new Map(results.map(p => [p.name, { title: titleFor(p), created: p.created }]));
  window.communityProposal = rule => published.get(rule);
  if (home) {
    const jump = h("a", { href: "#community", className: "community-jump" }, $("#meta"));
    icon("activity", jump);
    jump.append(T("Recent submissions", "新着の提案"));
  }

  const head = h("div", { className: "community-head" }, host);
  h("h2", { id: "list-title" }, head, home ? T("Recent submissions", "新着の提案") : T("Community proposals", "コミュニティ提案一覧"));
  const tabs = h("div", { className: "seg", role: "group", "aria-labelledby": "list-title" }, head);
  const completed = h("button", { type: "button" }, tabs, T("Simulated", "計算済み") + " (" + results.length + ")");
  const waiting = h("button", { type: "button" }, tabs, T("Pending", "結果待ち") + " (" + pending.length + ")");
  const list = h("div", { id: "list" }, host);
  const footer = h("div", { className: "community-foot" }, host);
  const more = h("button", { className: "link-btn", type: "button" }, footer);
  if (home) {
    const compare = $("#new-proposals");
    footer.append(compare);
    h("a", { href: "propose.html#builder" }, footer, T("Build a rule →", "ルールを作成 →"));
  } else if (repo) {
    h("a", { href: repo + "/issues?q=is%3Aissue+is%3Aopen+label%3Aproposal" }, footer, T("Pending on GitHub ↗", "GitHubで結果待ちの提案を見る ↗"));
  }

  function entry(p) {
    const ready = p.variants.length > 0;
    const issue = p.issue && repo ? repo + "/issues/" + p.issue : null;
    const href = ready ? (home ? "" : "index.html") + "#rule=" + encodeURIComponent(p.name) : issue;
    const row = h("article", { className: "submission" }, list);
    const copy = h("div", { className: "submission-copy" }, row);
    const heading = h("h3", {}, copy);
    h(href ? "a" : "span", href ? { href, dir: "auto" } : {}, heading, titleFor(p));
    const meta = h("div", { className: "submission-meta" }, copy);
    h("span", {}, meta, p.author ? (issue ? "@" : "") + p.author : T("Anonymous", "匿名"));
    if (p.created) h("time", { dateTime: p.created }, meta, date(p.created));
    if (issue) h("a", { href: issue }, meta, "GitHub #" + p.issue + " ↗");
    if (p.hypothesis) h("p", { className: "small" }, copy, p.hypothesis);
    if (!href) return;
    const actions = h("div", { className: "submission-actions" }, row);
    if (p.variants.length > 1) {
      const choices = h("details", {}, actions);
      const n = p.variants.length;
      h("summary", {}, choices, p.variants[0].fee && !p.variants[0].budget ? T(n + " fees", "手数料" + n + "通り") : T(n + " budgets", "予算" + n + "通り"));
      const options = h("div", {}, choices);
      for (const s of p.variants) h("a", { href: (home ? "" : "index.html") + "#design=" + encodeURIComponent(s.name) }, options, paysShort(s));
    }
    const label = ready ? T("View results →", "結果を見る →") : T("View issue ↗", "提案を見る ↗");
    h("a", { className: "result-link", href, "aria-label": label + " " + titleFor(p) }, actions, label);
  }

  function show(group) {
    completed.setAttribute("aria-pressed", group === results);
    waiting.setAttribute("aria-pressed", group === pending);
    list.replaceChildren();
    if (!group.length) h("p", { className: "empty" }, list, group === results ?
      T("No simulations published yet.", "公開済みの結果はまだありません。") :
      T("No submissions awaiting results.", "結果待ちの提案はありません。"));
    let count = 0;
    function append(n) {
      const batch = group.slice(count, count + n);
      batch.forEach(entry);
      count += batch.length;
      more.hidden = count === group.length;
      more.textContent = T("Show more", "もっと見る") + " (" + (group.length - count) + ")";
    }
    more.onclick = () => append(10);
    append(home ? 3 : 10);
  }
  completed.onclick = () => show(results);
  waiting.onclick = () => show(pending);
  show(results.length ? results : pending);
}
community();
