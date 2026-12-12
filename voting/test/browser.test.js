// Entire wallet/API flow is offline: temporary keys, an in-memory ledger and DOM.
import test from "node:test";
import assert from "node:assert/strict";
import { runInNewContext } from "node:vm";
import { build } from "esbuild";
import { ed25519 } from "@noble/curves/ed25519.js";
import { bytesToHex, hexToBytes } from "@noble/hashes/utils.js";
import { encode } from "cborg";
import { keyHash } from "../protocol.js";
import { processRequest } from "../api/approvals.js";

const { outputFiles } = await build({ entryPoints: [new URL("../browser.js", import.meta.url).pathname], bundle: true, platform: "browser", write: false });
const source = outputFiles[0].text;
const A = "rule_1m@" + "a".repeat(32);

function fixture(ja = false) {
  const document = { documentElement: { lang: ja ? "ja" : "en" }, addEventListener() {}, activeElement: null };
  function h(tag, opts = {}, parent, textContent = "") {
    const node = { tag, textContent, children: [], attrs: {}, ...opts,
      getAttribute(k) { return this.attrs[k] ?? this[k]; },
      setAttribute(k, v) { this.attrs[k] = v; },
      appendChild(child) { child.parent?.removeChild(child); this.children.push(child); child.parent = this; },
      removeChild(child) { this.children = this.children.filter(c => c !== child); child.parent = null; },
      replaceChildren(...children) { for (const c of [...this.children]) this.removeChild(c); for (const c of children) this.appendChild(c); },
      contains(child) { return all(this).includes(child); },
      querySelectorAll(selector) { return all(this).filter(n => selector === "[data-poll-focus]" ? n.getAttribute("data-poll-focus") : false); },
      querySelector(selector) { return all(this).find(n => selector === "button:not(:disabled)" && n.tag === "button" && !n.disabled); },
      focus() { document.activeElement = this; },
      showModal() { this.open = true; this.querySelector("button:not(:disabled)")?.focus(); },
      close() { this.open = false; }, addEventListener() {},
    };
    parent?.appendChild(node);
    return node;
  }
  function all(n) { return [n, ...n.children.flatMap(all)]; }
  const root = document.body = h("body"), nav = h("button", {}, root), panel = h("section", {}, root);
  document.querySelectorAll = selector => root.querySelectorAll(selector);
  const keys = { holder: ed25519.utils.randomSecretKey(), drep: ed25519.utils.randomSecretKey() };
  const hash = Object.fromEntries(Object.entries(keys).map(([role, secret]) => [role, keyHash(ed25519.getPublicKey(secret))]));
  let signed = 0, enabled = 0, reject = false;
  async function sign(address, body) {
    signed++;
    if (reject) { reject = false; throw { code: 3 }; }
    const secret = keys[address.startsWith("e1") ? "holder" : "drep"], pub = ed25519.getPublicKey(secret), payload = hexToBytes(body);
    const headers = encode(new Map([[1, -8], ["address", hexToBytes(address)]]));
    return {
      key: bytesToHex(encode(new Map([[1, 1], [3, -8], [-1, 6], [-2, pub]]))),
      signature: bytesToHex(encode([headers, new Map([["hashed", false]]), payload,
        ed25519.sign(encode(["Signature1", headers, new Uint8Array(), payload]), secret)])),
    };
  }
  const api = { getNetworkId: () => 1, getRewardAddresses: () => ["e1" + hash.holder], signData: sign,
    cip95: { getPubDRepKey: () => bytesToHex(ed25519.getPublicKey(keys.drep)), signData: sign } };
  const provider = { name: "Temporary wallet", supportedExtensions: [{ cip: 95 }], enable: () => { enabled++; return api; } };
  const d = { name: "rule_1m", rule: "rule", budget: 1e6, voteId: A };
  const label = ja ? "比例配分 · 1M ₳/年" : "Proportional · 1M ₳/yr";
  const win = { RSS: { designs: [d] }, cardano: { local: provider }, pollDesignLabel: () => label,
    dispatchEvent() { if (win.Approvals) win.Approvals.render(panel, d); } };
  let ledger = {}, revision = 0, chainOffline = false, dropReceipt = false;
  const balances = { holder: 12500000n, drep: 75000000n };
  const service = {
    load: () => ({ ledger, etag: revision }),
    save(next, etag) { assert.equal(etag, revision); ledger = next; revision++; },
    published: id => win.RSS.designs.some(d => d.voteId === id),
    weights(ids) { if (chainOffline) throw new Error("Chain offline"); return Object.fromEntries(ids.map(id => [id, balances[id.split(":")[0]]])); },
  };
  const pending = [];
  runInNewContext(source, { window: win, document, location: { href: "https://rssgov.xyz/", pathname: "/" },
    $: q => q === "#connect-wallet" ? nav : q === "#ranking" ? {} : null,
    h, ada: String, date: String, pretty: String, console, TextEncoder, TextDecoder, AbortSignal,
    Uint8Array, ArrayBuffer, DataView, Event, setInterval() {},
    fetch: async (url, options) => {
      assert.equal(url, "https://rss-gov-approvals.vercel.app/api/approvals");
      const body = options.body ? JSON.parse(options.body) : null;
      if (body) assert.equal(body.client, 2);
      const task = processRequest(body, service);
      pending.push(task.catch(() => {}));
      try {
        const result = await task;
        if (dropReceipt && body?.action === "approve") { dropReceipt = false; throw new Error("Lost response"); }
        return { ok: true, status: 200, json: () => result };
      } catch (error) {
        return { ok: false, status: error.status || 503, json: () => ({ error: error.message }) };
      }
    },
  });
  async function settle() { await Promise.all(pending.splice(0)); await new Promise(resolve => setImmediate(resolve)); }
  function nodes() { return all(root); }
  function find(label, nth = 0) {
    const modal = nodes().find(n => n.tag === "dialog" && n.open);
    return (modal ? all(modal) : nodes().filter(n => !nodes().some(d => d.tag === "dialog" && d.contains(n))))
      .filter(n => n.onclick && (n.textContent === label || n.getAttribute("aria-label") === label))[nth];
  }
  async function click(label, nth = 0) {
    const node = find(label, nth);
    assert.ok(node?.onclick, "Missing control: " + label);
    assert.ok(!node.disabled);
    node.focus();
    await node.onclick();
    await settle();
  }
  return { win, panel, nav, d, label, hash, balances, nodes, find, click, settle, document,
    text: () => nodes().map(n => n.textContent).join("\n"), signed: () => signed, enabled: () => enabled,
    reject: () => { reject = true; }, outage: value => { chainOffline = value; }, loseReceipt: () => { dropReceipt = true; },
    concurrentChange(role) { ledger[role + ":" + hash[role]].version++; revision++; },
  };
}

for (const ja of [false, true]) test(`offline ${ja ? "Japanese" : "English"} wallet: consent, preview, both roles, refresh, retirement and recovery`, async () => {
  const f = fixture(ja), t = (en, jp) => ja ? jp : en;
  const view = t("Sign to view my approvals", "署名して自分の賛同を見る");
  const confirm = t("Continue to wallet", "ウォレットで署名する");
  const close = t("Close wallet", "ウォレット画面を閉じる");
  const my = t("My approvals", "自分の賛同");
  const support = t("Support further study as ADA holder", "ADA保有者として追加研究を支持する");
  await f.settle();
  assert.equal(f.win.Approvals.amount(f.d, "holder"), 0n);
  await f.click(t("Community poll", "コミュニティアンケート"));
  assert.match(f.text(), ja ? /運営者は選択内容を確認/ : /who can see your choices/);
  assert.equal(f.enabled(), 0);
  await f.click("Temporary wallet");
  assert.equal(f.signed(), 0);
  const liveRegion = f.nodes().find(n => n.getAttribute("role") === "status" && n.tag === "p");
  await f.click(close);
  await f.click(support);
  assert.ok(f.text().includes(f.label));
  assert.ok(f.text().includes(A));
  assert.ok(f.text().includes(t("ADA holder", "ADA保有者")));
  assert.equal(f.signed(), 0, "preview does not sign");
  f.reject();
  await f.click(confirm);
  assert.match(f.text(), ja ? /キャンセル/ : /cancelled/);
  assert.equal(f.document.activeElement, f.find(confirm), "cancelled request returns focus to retry");
  assert.ok(f.nodes().includes(liveRegion), "live status node stays mounted");
  await f.click(confirm);
  assert.equal(f.win.Approvals.amount(f.d, "holder"), 0n, "account receipt does not fabricate aggregate update");
  await f.win.Approvals.refresh();
  assert.equal(f.win.Approvals.amount(f.d, "holder"), 12500000n);
  assert.equal(f.win.Approvals.count(f.d, "holder"), 1);
  await f.click(close);
  await f.click(t("Support further study as DRep", "DRepとして追加研究を支持する"));
  await f.click(confirm);
  f.balances.holder = 42000000n;
  await f.win.Approvals.refresh();
  assert.equal(f.win.Approvals.amount(f.d, "holder"), 42000000n);
  assert.equal(f.win.Approvals.amount(f.d, "drep"), 75000000n);
  assert.ok(f.text().includes("42 ₳"), "connected weight follows aggregate refresh");
  f.balances.holder = 0n;
  f.win.RSS.designs = [];
  await f.win.Approvals.refresh();
  assert.equal(f.win.Approvals.amount(f.d, "holder"), 0n);
  assert.equal(f.win.Approvals.count(f.d, "holder"), 1, "zero weight remains a stored positive approval");
  assert.match(f.text(), ja ? /廃止された設計/ : /Retired design/);
  await f.click(t("Remove approval", "賛同を取り消す"));
  await f.click(confirm);
  f.outage(true);
  await f.click(t("Clear all DRep approvals", "DRepとしての賛同をすべて消去"));
  await f.click(confirm);
  await f.win.Approvals.refresh();
  assert.equal(f.win.Approvals.status().offline, true);
  assert.equal(f.win.Approvals.amount(f.d, "drep"), 75000000n, "failed aggregate refresh preserves last tally");
  f.outage(false);
  f.win.RSS.designs = [f.d];
  f.balances.holder = 9000000n;
  await f.win.Approvals.refresh();
  assert.equal(f.win.Approvals.amount(f.d, "drep"), 0n);
  await f.click(close);
  await f.click(support);
  f.loseReceipt();
  await f.click(confirm);
  await f.click(t("Back", "戻る"));
  await f.click(t("Recheck my weight and approvals", "重みと賛同情報を再確認"));
  await f.click(view);
  await f.click(confirm);
  assert.match(f.text(), ja ? /比例配分/ : /Proportional/);
  // Another device changes the revision after this browser last read it.
  f.concurrentChange("holder");
  await f.click(t("Remove approval", "賛同を取り消す"));
  await f.click(confirm);
  assert.match(f.text(), ja ? /再読み込み/ : /changed/);
  await f.click(t("Back", "戻る"));
  await f.click(view);
  await f.click(confirm);
  await f.click(t("Remove approval", "賛同を取り消す"));
  await f.click(confirm);
  await f.win.Approvals.refresh();
  assert.equal(f.win.Approvals.count(f.d, "holder"), 0);
  await f.click(close);
  await f.click(my);
  assert.ok(f.text().includes("9 ₳"), "opening panel rechecks personal weight");
});
