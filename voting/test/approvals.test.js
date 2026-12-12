import test from "node:test";
import assert from "node:assert/strict";
import { ed25519 } from "@noble/curves/ed25519.js";
import { bytesToHex, hexToBytes } from "@noble/hashes/utils.js";
import { encode } from "cborg";
import handler, { processRequest } from "../api/approvals.js";
import { BallotError, counts, verify } from "../ledger.js";
import { address, keyHash, message } from "../protocol.js";
import { weights } from "../koios.js";

const A = "rule_1m@" + "a".repeat(32), B = "rule_2m@" + "b".repeat(32);
const secret = ed25519.utils.randomSecretKey();
const pub = ed25519.getPublicKey(secret), hash = keyHash(pub);
function ballot(role, action, version, design = null, prefix = role === "holder" ? "e1" : "61") {
  const b = { role, hash, action, version, design, expires: Date.now() + 300000 };
  const payload = message(b);
  const key = encode(new Map([[1, 1], [3, -8], [-1, 6], [-2, pub]]));
  const headers = encode(new Map([[1, -8], ["address", hexToBytes(prefix + hash)]]));
  const sig = ed25519.sign(encode(["Signature1", headers, new Uint8Array(), payload]), secret);
  const proof = encode([headers, new Map([["hashed", false]]), payload, sig]);
  return { ...b, proof: { key: bytesToHex(key), signature: bytesToHex(proof) } };
}

function store() {
  let ledger = {}, revision = 0;
  const balances = { holder: 12345678n, drep: 10000000000000001n };
  return {
    balances,
    load: () => ({ ledger, etag: revision }),
    save: (data, etag) => { assert.equal(etag, revision++); ledger = data; },
    published: id => [A, B].includes(id),
    weights: ids => Object.fromEntries(ids.map(id => [id, balances[id.split(":")[0]]])),
  };
}

test("full independent weights, multiple designs, no replay, remove and clear by role", async () => {
  const service = store();
  const send = b => processRequest(b, service);
  const first = ballot("holder", "approve", 0, A);
  await send({ ...first, weight: "9000000000" });
  await assert.rejects(send(first), /changed/);
  await assert.rejects(send(ballot("holder", "approve", 1, A)), /changed/);
  await send(ballot("holder", "approve", 1, B));
  await send(ballot("drep", "approve", 0, A));
  const result = await send(null);
  assert.deepEqual(result.totals, {
    [A]: { holder: "12345678", drep: "10000000000000001" },
    [B]: { holder: "12345678", drep: "0" },
  });
  assert.equal(result.account, undefined);
  assert.deepEqual(result.counts, { [A]: { holder: 1, drep: 1 }, [B]: { holder: 1, drep: 0 } });
  assert.equal((await send({ role: "holder", hash, action: "status" })).account.designs, null);
  assert.deepEqual((await send(ballot("holder", "view", 2))).account.designs, [A, B]);
  service.balances.holder = 500n;
  assert.equal((await send(null)).totals[A].holder, "500");
  assert.deepEqual((await send(ballot("holder", "remove", 2, A))).account.designs, [B]);
  service.balances.holder = 0n;
  const cleared = await send(ballot("holder", "clear", 3));
  assert.equal(cleared.totals, undefined);
  assert.equal(cleared.account.weight, "0");
  assert.deepEqual((await send(null)).totals, { [A]: { holder: "0", drep: "10000000000000001" } });
  await assert.rejects(send(first), /changed/);
  await assert.rejects(send(ballot("holder", "approve", 4, A)), /No ADA/);
  await assert.rejects(send(ballot("drep", "approve", 1, "old@" + "c".repeat(32))), /design has changed/);
});

test("account operations query only their credential at any electorate size", async () => {
  for (const count of [0, 100, 101, 300, 1000]) {
    const service = store();
    const initial = Object.fromEntries(Array.from({ length: count }, (_, i) =>
      ["holder:" + i.toString(16).padStart(56, "0"), { version: 1, designs: [A] }]));
    service.save(initial, 0);
    const queried = [];
    service.weights = ids => {
      queried.push(ids);
      return Object.fromEntries(ids.map(id => [id, 1n]));
    };
    for (const b of [{ action: "status", role: "holder", hash },
      ballot("holder", "view", 0), ballot("holder", "approve", 0, A),
      ballot("holder", "remove", 1, A)]) {
      const result = await processRequest(b, service);
      assert.equal(result.totals, undefined);
      assert.equal(result.asOf, undefined);
      assert.equal(result.account.weight, "1");
      assert.ok(result.account.weightAsOf);
    }
    assert.deepEqual(queried, Array.from({ length: 4 }, () => ["holder:" + hash]));
  }
});

test("zero weights, retired designs and a chain outage never trap approvals", async () => {
  const service = store();
  const send = b => processRequest(b, service);
  await send(ballot("holder", "approve", 0, A));
  service.published = () => false;
  service.balances.holder = 0n;
  assert.equal((await send({ action: "status", role: "holder", hash })).account.weight, "0");
  assert.deepEqual((await send(null)).counts[A], { holder: 1, drep: 0 });
  await send(ballot("holder", "remove", 1, A));
  service.published = () => true;
  service.balances.holder = 7n;
  await send(ballot("holder", "approve", 2, A));
  service.weights = () => { throw new Error("offline"); };
  const stale = (await send({ action: "status", role: "holder", hash })).account;
  assert.equal(stale.weight, null);
  assert.equal(stale.weightAsOf, null);
  assert.equal(stale.designs, null);
  assert.deepEqual((await send(ballot("holder", "view", 3))).account.designs, [A]);
  await assert.rejects(send(ballot("holder", "approve", 3, B)), /offline/);
  await assert.rejects(send(null), /offline/);
  await send(ballot("holder", "clear", 3));
  service.weights = ids => Object.fromEntries(ids.map(id => [id, 7n]));
  assert.deepEqual((await send(null)).totals, {});
});

test("counts distinguish credentials and roles, not duplicate rows or people", () => {
  const other = "f".repeat(56);
  assert.deepEqual(counts({
    ["holder:" + hash]: { designs: [A, A, B] },
    ["drep:" + hash]: { designs: [A] },
    ["holder:" + other]: { designs: [A] },
  }), { [A]: { holder: 2, drep: 1 }, [B]: { holder: 1, drep: 0 } });
});

test("old browser clients fail explicitly before any storage or chain call", async () => {
  const result = { headers: {}, setHeader(key, value) { this.headers[key] = value; },
    status(code) { this.code = code; return this; }, json(body) { this.body = body; return this; } };
  await handler({ method: "POST", headers: { "content-type": "application/json" },
    body: { action: "status", role: "holder", hash } }, result);
  assert.equal(result.code, 409);
  assert.match(result.body.error, /refresh/i);
  assert.equal(result.headers["Cache-Control"], "no-store");
});

test("simultaneous writers preserve the winner and reject the stale write", async () => {
  const service = store();
  let ledger = {}, revision = 0, release;
  const wait = new Promise(resolve => { release = resolve; });
  let waiting = 0;
  service.load = () => ({ ledger, etag: revision });
  service.weights = async ids => {
    if (++waiting === 2) release();
    await wait;
    return Object.fromEntries(ids.map(id => [id, 1n]));
  };
  service.save = (next, etag) => {
    if (etag !== revision) throw new BallotError("Another approval arrived", 409);
    ledger = next;
    revision++;
  };
  const results = await Promise.allSettled([
    processRequest(ballot("holder", "approve", 0, A), service),
    processRequest(ballot("drep", "approve", 0, B), service),
  ]);
  assert.equal(results.filter(r => r.status === "fulfilled").length, 1);
  assert.equal(results.find(r => r.status === "rejected").reason.status, 409);
  assert.equal(Object.keys(ledger).length, 1);
  const retryRole = ledger["holder:" + hash] ? "drep" : "holder";
  await processRequest(ballot(retryRole, "approve", 0, retryRole === "holder" ? A : B), service);
  assert.equal(Object.keys(ledger).length, 2);
});

test("CIP-8 binds the network address, key, action, design, role, revision and expiry", () => {
  const b = ballot("holder", "approve", 0, A);
  verify(b);
  verify(ballot("drep", "approve", 0, A, ""));
  for (const change of [
    { role: "drep" }, { hash: "0".repeat(56) }, { version: 1 }, { action: "remove" },
    { design: B }, { expires: b.expires - 1 }, { proof: {} },
    { proof: { ...b.proof, signature: b.proof.signature.slice(0, -2) + (b.proof.signature.endsWith("ff") ? "00" : "ff") } },
  ]) assert.throws(() => verify({ ...b, ...change }), /signature/);
  assert.throws(() => verify(b, b.expires + 1), /expired/);
  assert.throws(() => verify(ballot("holder", "approve", 0, A, "e0")), /signature/);
  assert.throws(() => verify(ballot("drep", "approve", 0, A, "e1")), /signature/);
});

test("lookup uses a stake balance and active key-based DRep power only", async () => {
  const ids = ["holder:" + hash, "drep:" + hash];
  const row = { drep_id: address("drep", hash), amount: "50000", active: true, drep_status: "registered", has_script: false };
  const read = async path => path === "drep_info" ? [row] : [{ stake_address: address("holder", hash), total_balance: "20" }];
  assert.deepEqual(Object.values(await weights(ids, read)), [20n, 50000n]);
  row.active = false;
  assert.equal((await weights(ids, read))[ids[1]], 0n);
  row.active = true;
  row.has_script = true;
  assert.equal((await weights(ids, read))[ids[1]], 0n);
  assert.deepEqual(Object.values(await weights(ids, async () => [])), [0n, 0n]);
  await assert.rejects(weights(ids, async () => { throw new Error("offline"); }), /offline/);
});

test("a transfer between batches forces a fresh tally", async () => {
  const ids = Array.from({ length: 101 }, (_, i) => "holder:" + i.toString(16).padStart(56, "0"));
  const tips = ["old", "new", "new", "new"];
  const power = await weights(ids, async (path, args) => path === "tip" ? [{ hash: tips.shift() }] :
    args._stake_addresses.map(stake_address => ({ stake_address, total_balance: tips.length > 2 ? "9" : "1" })));
  assert.equal(tips.length, 0);
  assert.equal(Object.values(power).reduce((a, b) => a + b, 0n), 101n);
});
