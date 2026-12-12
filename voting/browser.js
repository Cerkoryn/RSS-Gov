// Built with npm run bundle. common.js supplies h(), $(), date() and ada().
import { address, keyHash, message, site } from "./protocol.js";
import { bytesToHex, hexToBytes } from "@noble/hashes/utils.js";

const ja = document.documentElement.lang === "ja";
const tr = (en, jp) => ja ? jp : en;
const endpoint = "https://rss-gov-approvals.vercel.app/api/approvals";
const live = location.href.startsWith(site) && !location.pathname.includes("/pr-preview/");
const nav = $("#connect-wallet");
const dialog = h("dialog", { id: "wallet", "aria-labelledby": "wallet-heading" }, document.body);
const content = h("div", {}, dialog);
// Keep this live region in place while controls and account details change.
const dialogStatus = h("p", { className: "small", role: "status", "aria-live": "polite" }, dialog);
const roles = { drep: "DRep", holder: tr("ADA holder", "ADA保有者") };
let connection, snapshot, preview, opener, busy = "", notice = "", offline = false, changedAt = 0;
const update = () => window.dispatchEvent(new Event("approvalchange"));
const shorten = s => s.slice(0, 12) + "…" + s.slice(-6);
const button = (host, label, onclick, style = "ghost", key = label) =>
  h("button", { type: "button", className: style, disabled: !!busy, "data-poll-focus": key, onclick }, host, label);
const note = (host, str, className = "small") => h("p", { className }, host, str);
const info = host => h("a", { href: "methods.html#community-approvals" }, host, tr("How approvals count", "賛同の集計方法"));
const question = () => tr("Which designs deserve more research? Pick as many as you like. Each gets your full weight for that role. This informal poll cannot change scores, authorize spending or cast a Cardano vote.", "さらに研究すべき設計はどれですか？複数選べます。各案にその役割の重みが全額反映されます。この参考アンケートはシミュレーションの評価、支出の承認、Cardanoのガバナンス投票に影響しません。");
const privacy = host => note(host, tr("No wallet is needed to explore or propose. Connecting shares your stake or DRep identifiers with the poll operator, who can see your choices. Public totals may reveal them too. Signing is free and moves no ADA.", "閲覧と提案にはウォレット不要です。接続するとステークまたはDRepの識別子が集計サービスに送信されます。運営者は選択内容を確認でき、公開集計から選択が推測される場合もあります。署名は無料でADAは移動しません。"), "small vote-privacy");
const designLabel = d => window.pollDesignLabel ? window.pollDesignLabel(d) :
  ((ja && window.RSS_JA?.ideas[d.rule]) || d.idea || pretty(d.rule)) + " · " +
  (d.fee ? tr(ada(d.fee) + " ₳ fee", "手数料 " + ada(d.fee) + " ₳") : tr(ada(d.budget) + " ₳/yr", ada(d.budget) + " ₳/年"));

function retainFocus(host, draw) {
  const active = document.activeElement;
  const key = host.contains?.(active) && active?.getAttribute?.("data-poll-focus");
  draw();
  if (key) {
    const next = [...host.querySelectorAll("[data-poll-focus]")].find(e => e.getAttribute("data-poll-focus") === key && !e.disabled);
    (next || host.querySelector("button:not(:disabled)"))?.focus();
  }
}
function amount(s, role) { return snapshot ? BigInt(snapshot.totals[s.voteId]?.[role] ?? 0) : null; }
function count(s, role) { return snapshot?.counts ? snapshot.counts[s.voteId]?.[role] ?? 0 : null; }
function display(n, short = false) {
  if (n == null) return "–";
  if (short && n >= 1000000000n) return ada(Number(n) / 1e6) + " ₳";
  if (short && n >= 10000n) return Number((Number(n) / 1e6).toFixed(2)) + " ₳";
  const fraction = String(n % 1000000n).padStart(6, "0").replace(/0+$/, "");
  return (n / 1000000n).toLocaleString("en-US") + (fraction ? "." + fraction : "") + " ₳";
}
const format = (s, role, short) => display(amount(s, role), short);
const status = () => ({ asOf: snapshot?.asOf ?? null, offline, pending: changedAt > (snapshot?.asOf ?? 0) });
class VoteError extends Error {
  constructor(message, status) { super(message); this.status = status; }
}
async function request(data) {
  const r = await fetch(endpoint, {
    method: data ? "POST" : "GET", signal: AbortSignal.timeout(25000),
    ...(data && { headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...data, client: 2 }) }),
  });
  const result = await r.json();
  if (!r.ok) {
    const text = ja ? (r.status === 409 ? "賛同情報が変更されたか、ページの更新が必要です。再読み込みして再試行してください。" : r.status === 503 ? "集計サービスを利用できません。時間をおいて再試行してください。" : "処理できませんでした。残高とウォレットを確認し、情報を更新して再試行してください。") : result.error || "The poll is unavailable. Try again later.";
    throw new VoteError(text, r.status);
  }
  // Account receipts must never replace a public snapshot, including during a
  // rolling deployment where an older API may still return both.
  if (!data && result.totals && (!snapshot || result.asOf >= snapshot.asOf)) snapshot = result;
  return result.account;
}
function mergeAccount(account, receipt, signed = false) {
  if (receipt.version < account.version) return;
  if (signed || receipt.version !== account.version) account.designs = receipt.designs;
  account.version = receipt.version;
  account.weightStale = receipt.weight == null;
  if (receipt.weight != null) {
    account.weight = receipt.weight;
    account.weightAsOf = receipt.weightAsOf || Date.now();
  }
}
async function refreshAccounts() {
  if (!connection) return;
  let failure;
  for (const a of connection.accounts) {
    try { mergeAccount(a, await request({ action: "status", role: a.role, hash: a.hash })); }
    catch (error) { a.weightStale = true; failure = error; }
  }
  if (failure) throw failure;
}
async function refresh() {
  if (!live || busy || document.hidden) return;
  try { await request(); offline = false; } catch { offline = true; }
  try { await refreshAccounts(); } catch { /* Keep the last weight and label it. */ }
  redraw();
}
async function run(label, task) {
  if (busy) return;
  const focusKey = document.activeElement?.getAttribute?.("data-poll-focus");
  busy = label;
  notice = "";
  redraw();
  try { await task(); }
  catch (e) {
    if (e.status === 409) {
      try { await refreshAccounts(); } catch { /* Recheck remains available. */ }
    }
    notice = e instanceof VoteError ? e.message : e.code === 3 || e.code === -3 ?
      tr("Wallet request cancelled. Your choices are unchanged.", "ウォレット操作はキャンセルされました。選択は変更されていません。") :
      tr("Could not confirm the result. Recheck your approvals before trying again.", "結果を確認できませんでした。再試行する前に賛同情報を再確認してください。");
  } finally {
    busy = "";
    redraw();
    if (focusKey) [...(document.querySelectorAll?.("[data-poll-focus]") || [])]
      .find(e => e.getAttribute("data-poll-focus") === focusKey && !e.disabled)?.focus();
  }
}
async function connect(id, provider) {
  const supports95 = provider.supportedExtensions?.some(e => e.cip === 95);
  let api;
  try { api = supports95 === false ? await provider.enable() : await provider.enable({ extensions: [{ cip: 95 }] }); }
  catch (e) {
    if (e.code !== -1 || supports95 === false) throw e;
    api = await provider.enable();
  }
  if (await api.getNetworkId() !== 1) throw new VoteError(tr("Switch your wallet to Cardano mainnet and try again.", "ウォレットをCardanoメインネットに切り替えて再試行してください。"));
  const accounts = [];
  if (api.signData && api.getRewardAddresses) {
    for (const a of new Set((await api.getRewardAddresses()).map(a => a.toLowerCase())))
      if (/^e1[0-9a-f]{56}$/.test(a)) accounts.push({ role: "holder", hash: a.slice(2), designs: null });
  }
  if (api.cip95?.signData && api.cip95.getPubDRepKey) {
    try {
      const pub = await api.cip95.getPubDRepKey();
      if (/^[0-9a-f]{64}$/i.test(pub)) accounts.push({ role: "drep", hash: keyHash(hexToBytes(pub)), designs: null });
    } catch { /* Some wallets expose the extension without a DRep key. */ }
  }
  if (!accounts.length) throw new VoteError(tr("This wallet provided no supported stake or DRep key.", "対応するステークキーまたはDRepキーが見つかりませんでした。"));
  for (const a of accounts) mergeAccount(a, await request({ action: "status", role: a.role, hash: a.hash }));
  connection = { api, accounts, name: String(provider.name || id) };
  // No automatic reconnect: the privacy notice precedes each new connection.
}
async function sign(api, role, hash, payload) {
  if (role === "holder") return api.signData("e1" + hash, payload);
  try { return await api.cip95.signData("61" + hash, payload); }
  catch (e) {
    if (![1, 2, -1].includes(e.code)) throw e;
    return api.cip95.signData(hash, payload);
  }
}
function act(account, action, design = null) {
  preview = { account, action, design, version: account.version };
  showDialog(false);
}
async function confirm() {
  const { account, action, design, version } = preview;
  return run(tr("Confirm the message in your wallet…", "ウォレットで署名を確認してください…"), async () => {
    const { role, hash } = account;
    if (version !== account.version) throw new VoteError(tr("Your approvals changed. Go back and review them before signing.", "賛同情報が変更されました。戻って内容を確認してください。"), 409);
    const { api } = connection;
    if (await api.getNetworkId() !== 1) throw new VoteError(tr("Switch to mainnet and reconnect.", "メインネットに切り替えて再接続してください。"));
    const change = { role, hash, action, design, version, expires: Date.now() + 300000 };
    const proof = await sign(api, role, hash, bytesToHex(message(change)));
    busy = tr("Checking signature…", "署名を確認中…");
    redraw();
    mergeAccount(account, await request({ ...change, proof }), true);
    if (action !== "view") changedAt = Date.now();
    preview = null;
    notice = (ja ? { approve: "賛同を保存しました。集計への反映には最大5分かかります。", remove: "賛同を取り消しました。集計への反映には最大5分かかります。", clear: "賛同をすべて消去しました。集計への反映には最大5分かかります。", view: "あなたの賛同を表示しました。" } :
      { approve: "Approval saved. Public totals can take five minutes to update.", remove: "Approval removed. Public totals can take five minutes to update.", clear: "Approvals cleared. Public totals can take five minutes to update.", view: "Your approvals are visible." })[action];
  });
}
function closeDialog() { dialog.close(); preview = null; opener?.focus?.(); }
dialog.addEventListener?.("cancel", () => { preview = null; });
dialog.addEventListener?.("close", () => { opener?.focus?.(); });
function showDialog(recheck = true) {
  if (!dialog.open) opener = document.activeElement;
  notice = "";
  drawDialog();
  if (!dialog.open) dialog.showModal();
  if (recheck && connection) return run(tr("Refreshing your weight…", "重みを更新中…"), refreshAccounts);
}
function drawDialog() {
  retainFocus(content, () => {
    content.replaceChildren();
    const bar = h("div", { className: "vote-bar" }, content);
    h("h2", { id: "wallet-heading" }, bar, connection ? tr("My approvals", "自分の賛同") : tr("Community poll", "コミュニティアンケート"));
    const close = button(bar, "×", closeDialog, "icon-btn", "close-wallet");
    close.setAttribute("aria-label", tr("Close wallet", "ウォレット画面を閉じる"));
    close.disabled = false;
    if (!connection) note(content, question());
    if (!live) h("a", { href: ja ? site + "ja/" : site }, content, tr("Open the poll on the published site", "公開サイトでアンケートを開く"));
    else if (!connection) {
      privacy(content);
      const providers = Object.entries(window.cardano || {}).filter(([, p]) => typeof p?.enable === "function");
      if (!providers.length) note(content, tr("No Cardano wallet detected. Open this site in your wallet’s browser or enable a Cardano browser extension.", "Cardanoウォレットが見つかりません。ウォレット内蔵ブラウザか対応拡張機能で開いてください。"));
      for (const [id, provider] of providers) button(content, String(provider.name || id), () =>
        run(tr("Connecting…", "接続中…"), () => connect(id, provider)), "ghost provider");
    } else if (preview) {
      const { account: a, action, design } = preview;
      const box = h("div", { className: "wallet-role vote-preview" }, content);
      h("strong", {}, box, ({ approve: tr("Support further study", "追加研究を支持する"), remove: tr("Remove approval", "賛同を取り消す"), clear: tr("Clear all approvals for this role", "この役割の賛同をすべて消去"), view: tr("View my approvals for this role", "この役割の自分の賛同を見る") })[action]);
      note(box, roles[a.role] + " · " + address(a.role, a.hash));
      if (design) {
        const d = window.RSS.designs.find(s => s.voteId === design);
        note(box, d ? designLabel(d) : tr("Retired design", "廃止された設計"));
        h("code", {}, box, design);
      }
      if (action === "approve") note(box, tr("Your full weight applies to this rule and funding level regardless of simulation settings.", "シミュレーション設定にかかわらず、表示されたルールと資金条件にこの役割の重み全体が加算されます。"));
      if (action === "view") note(box, tr("This only loads your saved choices.", "保存した選択を読み込むだけです。"));
      if (action === "clear") note(box, tr("Clearing keeps your identifier and revision to prevent replay.", "消去後も署名の再利用防止のため識別子と更新番号は保持されます。"));
      privacy(content);
      button(content, tr("Continue to wallet", "ウォレットで署名する"), confirm, "primary", "confirm-signature");
      button(content, tr("Back", "戻る"), () => { preview = null; drawDialog(); });
    } else {
      for (const a of connection.accounts) {
        const block = h("div", { className: "wallet-role" }, content);
        const addr = address(a.role, a.hash);
        h("strong", {}, block, roles[a.role]);
        h("div", { className: "small", title: addr }, block, shorten(addr));
        note(block, display(a.weight == null ? null : BigInt(a.weight)) + (a.role === "drep" ? tr(" voting power", " の投票力") : tr(" held", " 保有")));
        note(block, (a.weightStale ? tr("Weight unavailable or stale. Last checked: ", "重みを更新できません。最終確認: ") : tr("Weight checked: ", "重みの確認: ")) + (a.weightAsOf ? date(a.weightAsOf) : tr("not yet", "未確認")));
        if (!a.designs) button(block, tr("Sign to view my approvals", "署名して自分の賛同を見る"), () => act(a, "view"), "ghost", a.role + a.hash + "view");
        else if (a.designs.length) {
          for (const id of a.designs) {
            const d = window.RSS.designs.find(s => s.voteId === id), row = h("div", { className: "vote-bar" }, block);
            if (d) h("a", { href: "index.html#design=" + encodeURIComponent(d.name), onclick: closeDialog }, row, designLabel(d));
            else note(row, tr("Retired design: ", "廃止された設計: ") + id);
            button(row, tr("Remove approval", "賛同を取り消す"), () => act(a, "remove", id), "ghost small-btn", a.role + a.hash + id);
          }
          button(block, tr("Clear all " + roles[a.role] + " approvals", roles[a.role] + "としての賛同をすべて消去"), () => act(a, "clear"));
        } else note(block, tr("No approvals yet.", "まだ賛同はありません。"));
      }
      button(content, tr("Recheck my weight and approvals", "重みと賛同情報を再確認"), () => run(tr("Refreshing…", "更新中…"), refreshAccounts));
      if (!connection.accounts.some(a => a.role === "drep")) note(content, tr("DRep approvals require a wallet with CIP-95 DRep signing.", "DRepとして賛同するにはCIP-95署名対応ウォレットが必要です。"));
      button(content, tr("Disconnect", "切断"), () => { connection = null; preview = null; notice = ""; closeDialog(); redraw(); });
    }
    info(content);
  });
  dialogStatus.textContent = busy || notice;
}
function redraw() {
  if (nav) nav.textContent = connection ? tr("My approvals", "自分の賛同") : tr("Community poll", "コミュニティアンケート");
  if (dialog.open) drawDialog();
  update();
}
function render(host, s) {
  // The live region survives ordinary updates to the same selected design.
  if (!host._pollBody || !host.contains(host._pollBody)) {
    host.replaceChildren();
    host._pollBody = h("div", {}, host);
    host._pollStatus = h("div", { role: "status", className: "small", "aria-live": "polite" }, host);
  }
  retainFocus(host._pollBody, () => {
    const body = host._pollBody;
    body.replaceChildren();
    const top = h("div", { className: "vote-bar" }, body);
    h("strong", {}, top, tr("Community poll", "コミュニティアンケート"));
    info(top);
    note(body, question());
    const grid = h("div", { className: "vote-grid" }, body);
    for (const role of ["drep", "holder"]) {
      const cell = h("div", {}, grid);
      h("div", { className: "small" }, cell, role === "holder" ? tr("Holder ADA", "保有者ADA") : tr("DRep voting power", "DRep投票力"));
      h("strong", {}, cell, format(s, role));
      const n = count(s, role);
      note(cell, n == null ? tr("Credential count unavailable", "賛同キー数は未取得") : tr(n + " approving credentials", n + " 件の賛同キー"));
      const accounts = connection?.accounts.filter(a => a.role === role) || [];
      for (const a of accounts) {
        if (accounts.length > 1) note(cell, shorten(address(role, a.hash)));
        const approved = a.designs?.includes(s.voteId);
        if (!a.designs) button(cell, tr("Load my approvals", "自分の賛同を読み込む"), () => act(a, "view"), "ghost small-btn", role + a.hash + "view");
        else {
          // Let a previously zero-weight voter retry: the server rechecks power.
          const b = button(cell, approved ? tr("Remove approval", "賛同を取り消す") : tr("Support further study", "追加研究を支持する"), () => act(a, approved ? "remove" : "approve", s.voteId), (approved ? "ghost" : "primary") + " small-btn", role + a.hash + "approval");
          b.setAttribute("aria-label", tr(b.textContent + " as " + roles[role], roles[role] + "として" + b.textContent));
          b.setAttribute("aria-pressed", String(approved));
        }
      }
    }
    note(body, tr("Zero approvals don’t mean opposition. This voluntary poll isn’t representative. Weights change with balances and delegation.", "賛同ゼロは反対を意味しません。自主参加のため全体の意向を代表するものではありません。重みは残高・委任により変わります。"));
    if (!connection && live) button(body, tr("Connect wallet", "ウォレットを接続"), showDialog, "ghost small-btn");
    if (connection) button(top, tr("My approvals", "自分の賛同"), showDialog, "ghost small-btn");
    if (live) button(body, tr("Refresh poll", "アンケートを更新"), refresh, "ghost small-btn");
  });
  const time = snapshot ? tr("Last tally: ", "最終集計: ") + date(snapshot.asOf) : "";
  const text = !live ? tr("The poll is available on the published site.", "アンケートは公開サイトで利用できます。") : offline ? tr("Could not refresh totals. ", "集計を更新できません。") + (snapshot ? tr("Showing the last available tally. ", "最後に取得した集計を表示しています。") + time : tr("Please try again later.", "時間をおいて再試行してください。")) : snapshot ? time : tr("Loading approvals…", "賛同を読み込み中…");
  host._pollStatus.textContent = busy || text + (status().pending ? tr(" Saved changes can take five minutes to appear.", " 反映には最大5分かかります。") : "");
}
window.Approvals = { amount, count, format, render, refresh, status };
if (nav) nav.onclick = showDialog;
redraw();
if (live && $("#ranking")) {
  refresh();
  setInterval(refresh, 300000);
  document.addEventListener("visibilitychange", () => { if (!snapshot || Date.now() - snapshot.asOf >= 300000) refresh(); });
}
