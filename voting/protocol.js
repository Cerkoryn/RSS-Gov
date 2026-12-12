// Shared by the wallet and the verifier. Each signature changes one role only.
import { blake2b } from "@noble/hashes/blake2.js";
import { bytesToHex, hexToBytes, utf8ToBytes } from "@noble/hashes/utils.js";
import { bech32 } from "@scure/base";

export const site = "https://cerkoryn.github.io/RSS-Gov/";
export const keyHash = pub => bytesToHex(blake2b(pub, { dkLen: 28 }));
export function address(role, hash) {
  const drep = role === "drep";
  return bech32.encode(drep ? "drep" : "stake", bech32.toWords(hexToBytes((drep ? "22" : "e1") + hash)));
}
export function message({ role, hash, action, design, version, expires }) {
  const purpose = { clear: "Clear all approvals for this role", view: "View my approvals for this role" };
  return utf8ToBytes([
    "RSS-Gov community poll v1 | Cardano mainnet", site,
    "Voter: " + address(role, hash),
    "Role: " + (role === "holder" ? "ADA holder" : "DRep"),
    "Action: " + (purpose[action] ?? action + " " + design),
    "Revision: " + version, "Expires: " + new Date(expires).toISOString(),
  ].join("\n"));
}
