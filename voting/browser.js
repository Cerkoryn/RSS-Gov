// Built with npm run bundle. common.js supplies h(), $(), date() and ada().
import { address, keyHash, message, site } from "./protocol.js";
import { bytesToHex, hexToBytes } from "@noble/hashes/utils.js";

const endpoint = "https://rss-gov-approvals.vercel.app/api/approvals";
const live = location.href.startsWith(site) && !location.pathname.includes("/pr-preview/");
const nav = $("#connect-wallet");
const dialog = h("dialog", { id: "wallet", "aria-labelledby": "wallet-heading" }, document.body);
const roles = { drep: "DRep", holder: "ADA holder" };
let connection, snapshot, busy = "", notice = "", offline = false, shownDesign;
const update = () => window.dispatchEvent(new Event("approvalchange"));
const shorten = s => s.slice(0, 12) + "…" + s.slice(-6);
const button = (host, label, onclick, style = "ghost") =>
  h("button", { type: "button", className: style, disabled: !!busy, onclick }, host, label);
const note = (host, str) => h("p", { className: "small" }, host, str);
const info = host => h("a", { href: "methods.html#community-approvals" }, host, "How votes count");

function amount(s, role) {
  return snapshot ? BigInt(snapshot.totals[s.voteId]?.[role] ?? 0) : null;
}
function display(n, short = false) {
  if (n == null) return "–";
  if (short && n >= 1000000000n) return ada(Number(n) / 1e6) + " ₳";
  if (short && n >= 10000n) return Number((Number(n) / 1e6).toFixed(2)) + " ₳";
  const fraction = String(n % 1000000n).padStart(6, "0").replace(/0+$/, "");
  return (n / 1000000n).toLocaleString("en-US") + (fraction ? "." + fraction : "") + " ₳";
}
const format = (s, role, short) => display(amount(s, role), short);

class VoteError extends Error {}
async function request(data) {
  const r = await fetch(endpoint, {
    method: data ? "POST" : "GET", signal: AbortSignal.timeout(25000),
    ...(data && { headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) }),
  });
  const result = await r.json();
  if (!r.ok) throw new VoteError(result.error || "Voting is unavailable. Try again later.");
  if (!snapshot || result.asOf >= snapshot.asOf) snapshot = result;
  offline = false;
  return result.account;
}

async function refresh() {
  if (!live || busy || document.hidden) return;
  try { await request(); } catch { offline = true; }
  update();
}

async function run(label, task) {
  if (busy) return;
  busy = label;
  notice = "";
  redraw();
  try { await task(); }
  catch (e) {
    notice = e instanceof VoteError ? e.message : e.code === 3 || e.code === -3 ?
      "Wallet request cancelled." : "Could not complete the request. Check your wallet and reconnect.";
  } finally {
    busy = "";
    redraw();
  }
}

function remember(id) {
  try {
    if (id) sessionStorage.setItem("rss-wallet", id);
    else sessionStorage.removeItem("rss-wallet");
  } catch { /* Storage may be disabled. */ }
}
async function connect(id, provider) {
  const supports95 = provider.supportedExtensions?.some(e => e.cip === 95);
  let api;
  try {
    api = supports95 === false ? await provider.enable() : await provider.enable({ extensions: [{ cip: 95 }] });
  } catch (e) {
    if (e.code !== -1 || supports95 === false) throw e;
    api = await provider.enable();
  }
  if (await api.getNetworkId() !== 1) throw new VoteError("Switch your wallet to Cardano mainnet and try again.");
  const accounts = [];
  if (api.signData && api.getRewardAddresses) {
    const addresses = await api.getRewardAddresses();
    for (const a of new Set(addresses.map(a => a.toLowerCase()))) {
      if (/^e1[0-9a-f]{56}$/.test(a)) accounts.push({ role: "holder", hash: a.slice(2) });
    }
  }
  if (api.cip95?.signData && api.cip95.getPubDRepKey) {
    try {
      const pub = await api.cip95.getPubDRepKey();
      if (/^[0-9a-f]{64}$/i.test(pub)) accounts.push({ role: "drep", hash: keyHash(hexToBytes(pub)) });
    } catch { /* Some wallets expose the extension without a DRep key. */ }
  }
  if (!accounts.length) throw new VoteError("This wallet provided no supported stake or DRep key.");
  for (const a of accounts) Object.assign(a, await request({ action: "status", ...a }));
  connection = { api, accounts, name: String(provider.name || id) };
  remember(id);
  dialog.close();
}

async function sign(api, role, hash, payload) {
  if (role === "holder") return api.signData("e1" + hash, payload);
  // CIP-95 type 6 address. Some wallets expect the DRep ID instead.
  try { return await api.cip95.signData("61" + hash, payload); }
  catch (e) {
    if (![1, 2, -1].includes(e.code)) throw e;
    return api.cip95.signData(hash, payload);
  }
}

function act(account, action, design = null) {
  run("Confirm the message in your wallet…", async () => {
    const { role, hash, version } = account;
    const { api } = connection;
    if (await api.getNetworkId() !== 1) throw new VoteError("Switch to mainnet and reconnect.");
    const change = { role, hash, action, design, version, expires: Date.now() + 300000 };
    const proof = await sign(api, role, hash, bytesToHex(message(change)));
    busy = "Checking signature…";
    redraw();
    Object.assign(account, await request({ ...change, proof }));
    notice = ({ approve: "Approval saved.", remove: "Approval removed.", clear: "Approvals cleared.", view: "Your votes are visible." })[action];
  });
}

function showDialog() {
  notice = "";
  drawDialog();
  if (!dialog.open) dialog.showModal();
}
function drawDialog() {
  dialog.replaceChildren();
  const bar = h("div", { className: "vote-bar" }, dialog);
  h("h2", { id: "wallet-heading" }, bar, connection ? connection.name : "Connect wallet");
  const close = button(bar, "×", () => dialog.close(), "icon-btn");
  close.setAttribute("aria-label", "Close wallet");
  close.disabled = false;
  if (!live) {
    h("a", { href: site }, dialog, "Vote on the published RSS-Gov site");
  } else if (!connection) {
    note(dialog, "Use a Cardano mainnet wallet to approve designs. You sign messages for free. No ADA moves.");
    const providers = Object.entries(window.cardano || {}).filter(([, p]) => typeof p?.enable === "function");
    if (!providers.length) note(dialog, "No Cardano wallet detected. Open this site in your wallet’s browser or enable a Cardano browser extension.");
    for (const [id, provider] of providers) {
      const name = String(provider.name || id);
      button(dialog, name, () => run("Connecting to " + name + "…", () => connect(id, provider)), "ghost provider");
    }
    note(dialog, "Connecting sends your stake and DRep identifiers to the voting service to look up their weight.");
  } else {
    for (const a of connection.accounts) {
      const block = h("div", { className: "wallet-role" }, dialog);
      const addr = address(a.role, a.hash);
      h("strong", {}, block, roles[a.role]);
      h("div", { className: "small", title: addr }, block, shorten(addr));
      note(block, display(BigInt(a.weight)) + (a.role === "drep" ? " voting power" : " held"));
      if (!a.designs) button(block, "Sign to view my approvals", () => act(a, "view"));
      else if (a.designs.length) {
        const list = h("div", { className: "my-votes" }, block);
        for (const id of a.designs) {
          const d = window.RSS.designs.find(s => s.voteId === id);
          const row = h("div", { className: "vote-bar" }, list);
          if (d) {
            const name = d.idea || pretty(d.rule);
            const funding = d.fee ? ada(d.fee) + " fee" : ada(d.budget) + "/yr";
            h("a", { href: "index.html#design=" + encodeURIComponent(d.name), onclick: () => dialog.close() }, row, name + " · " + funding);
          }
          else h("span", {}, row, "Retired design");
          button(row, "Remove", () => act(a, "remove", id), "ghost small-btn");
        }
        button(block, "Clear all " + roles[a.role] + " approvals", () => act(a, "clear"));
      } else note(block, "No approvals yet.");
    }
    if (!connection.accounts.some(a => a.role === "drep")) note(dialog, "DRep voting requires a wallet with CIP-95 DRep signing.");
    button(dialog, "Disconnect", () => {
      connection = null;
      remember(null);
      notice = "";
      dialog.close();
      redraw();
    });
  }
  h("p", { className: "small", role: "status" }, dialog, busy || notice);
  info(dialog);
}
function redraw() {
  nav.textContent = connection ? "My votes" : "Connect wallet";
  if (dialog.open) drawDialog();
  update();
}

function render(host, s) {
  if (shownDesign !== s.voteId) notice = "";
  shownDesign = s.voteId;
  host.replaceChildren();
  const top = h("div", { className: "vote-bar" }, host);
  h("strong", {}, top, "Community approvals");
  if (!connection) info(top);
  const grid = h("div", { className: "vote-grid" }, host);
  for (const role of ["drep", "holder"]) {
    const cell = h("div", {}, grid);
    h("div", { className: "small" }, cell, role === "holder" ? "Holder ADA" : "DRep voting power");
    h("strong", {}, cell, format(s, role));
    const accounts = connection?.accounts.filter(a => a.role === role) || [];
    for (const a of accounts) {
      if (accounts.length > 1) note(cell, shorten(address(role, a.hash)));
      const approved = a.designs?.includes(s.voteId);
      if (!a.designs) button(cell, "Load my votes", () => act(a, "view"), "ghost small-btn");
      else if (!approved && a.weight === "0") note(cell, role === "holder" ? "No balance" : "No active power");
      else {
        const b = button(cell, approved ? "Remove vote" : "Approve",
          () => act(a, approved ? "remove" : "approve", s.voteId), (approved ? "ghost" : "primary") + " small-btn");
        b.setAttribute("aria-label", b.textContent + " as " + roles[role]);
        b.setAttribute("aria-pressed", String(approved));
      }
    }
  }
  if (!connection && live) button(host, "Connect wallet to vote", showDialog, "ghost small-btn");
  if (connection) button(top, "My votes", showDialog, "ghost small-btn");
  const status = !live ? "Voting is available on the published site." : offline ? "Couldn’t refresh vote totals." :
    snapshot ? "Updated " + date(snapshot.asOf) : "Loading approvals…";
  h("div", { role: "status", className: "small" }, host, busy || notice || status);
}

window.Approvals = { amount, format, render };
nav.onclick = showDialog;
if (live) {
  if ($("#ranking")) {
    refresh();
    setInterval(refresh, 300000);
    document.addEventListener("visibilitychange", () => {
      if (!snapshot || Date.now() - snapshot.asOf >= 300000) refresh();
    });
  }
  try {
    const id = sessionStorage.getItem("rss-wallet"), provider = id && window.cardano?.[id];
    if (provider?.isEnabled) provider.isEnabled().then(ok => {
      if (ok && !connection && !busy) run("Reconnecting…", () => connect(id, provider));
    }).catch(() => {});
  } catch { /* No saved connection. */ }
}
