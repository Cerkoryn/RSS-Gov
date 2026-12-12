import { ed25519 } from "@noble/curves/ed25519.js";
import { bytesToHex, hexToBytes } from "@noble/hashes/utils.js";
import { decode, encode } from "cborg";
import { keyHash, message } from "./protocol.js";

export class BallotError extends Error {
  constructor(message, status = 400) {
    super(message);
    this.status = status;
  }
}

export function voter({ role, hash }) {
  if (!["drep", "holder"].includes(role) || typeof hash !== "string" || !/^[0-9a-f]{56}$/.test(hash))
    throw new BallotError("Invalid voting credential.");
  return role + ":" + hash;
}

// CIP-8 COSE_Sign1 with embedded, unhashed payload and a COSE_Key.
const unpack = bytes => decode(bytes, {
  useMaps: true, rejectDuplicateMapKeys: true, allowIndefinite: false, strict: true,
});
function validProof(b) {
  const key = unpack(hexToBytes(b.proof.key));
  const pub = key.get(-2);
  if (key.get(1) !== 1 || key.get(3) !== -8 || key.get(-1) !== 6 ||
      !(pub instanceof Uint8Array) || pub.length !== 32 || keyHash(pub) !== b.hash) return false;
  const raw = hexToBytes(b.proof.signature);
  const cose = unpack(raw[0] === 0xd2 ? raw.slice(1) : raw);
  if (!Array.isArray(cose) || cose.length !== 4) return false;
  const [headers, extra, payload, sig] = cose;
  if (!(extra instanceof Map) || extra.get("hashed") || !(payload instanceof Uint8Array) || !Buffer.from(payload).equals(message(b))) return false;
  const protectedMap = unpack(headers);
  const addr = bytesToHex(protectedMap.get("address"));
  const expected = b.role === "holder" ? ["e1" + b.hash] : [b.hash, "61" + b.hash, "22" + b.hash];
  if (protectedMap.get(1) !== -8 || !expected.includes(addr)) return false;
  const signed = encode(["Signature1", headers, new Uint8Array(), payload]);
  return ed25519.verify(sig, signed, pub, { zip215: false });
}

export function verify(b, now = Date.now()) {
  voter(b);
  if (!["approve", "remove", "clear", "view"].includes(b.action) ||
      !Number.isSafeInteger(b.version) || b.version < 0 ||
      (["clear", "view"].includes(b.action) ? b.design !== null :
        typeof b.design !== "string" || !/^[a-zA-Z0-9_-]{1,128}@[a-f0-9]{32}$/.test(b.design)))
    throw new BallotError("Invalid approval.");
  if (!Number.isSafeInteger(b.expires) || b.expires < now || b.expires > now + 600000)
    throw new BallotError("Signature expired or device clock incorrect. Please try again.");
  try {
    if (validProof(b)) return;
  } catch { /* Malformed keys and CBOR are invalid proofs. */ }
  throw new BallotError("Could not verify the wallet signature. Reconnect and try again.", 403);
}

export const current = (ledger, id) => ledger[id] ?? { version: 0, designs: [] };

export function change(ledger, b) {
  const id = voter(b);
  const { version, designs } = current(ledger, id);
  if (version !== b.version || (b.action === "clear" ? !designs.length :
      designs.includes(b.design) === (b.action === "approve")))
    throw new BallotError("Approvals changed. Reconnect to load your latest votes.", 409);
  // Retain a revision even after clearing so a previous signature can't be replayed.
  return { ...ledger, [id]: {
    version: version + 1,
    designs: b.action === "clear" ? [] : b.action === "approve" ?
      [...designs, b.design] : designs.filter(d => d !== b.design),
  } };
}

export function tally(ledger, weights) {
  const totals = {};
  for (const [id, { designs }] of Object.entries(ledger)) {
    const role = id.split(":")[0];
    for (const design of new Set(designs)) {
      const row = totals[design] ??= { holder: "0", drep: "0" };
      row[role] = String(BigInt(row[role]) + weights[id]);
    }
  }
  return totals;
}

// Count stored approving credentials, including credentials whose current
// weight is zero. Credentials are not unique people; roles must stay separate.
export function counts(ledger) {
  const result = {};
  for (const [id, { designs }] of Object.entries(ledger)) {
    const role = id.split(":")[0];
    for (const design of new Set(designs)) {
      const row = result[design] ??= { holder: 0, drep: 0 };
      row[role]++;
    }
  }
  return result;
}
