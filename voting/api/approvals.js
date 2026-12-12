import { get, put, BlobPreconditionFailedError } from "@vercel/blob";
import { BallotError, change, current, tally, counts, verify, voter } from "../ledger.js";
import { weights } from "../koios.js";
import { site } from "../protocol.js";

const path = "approvals-v1.json";
async function load() {
  const file = await get(path, { access: "private", useCache: false });
  if (!file) return { ledger: {} };
  return { ledger: await new Response(file.stream).json(), etag: file.blob.etag };
}

async function save(ledger, etag) {
  try {
    await put(path, JSON.stringify(ledger), {
      access: "private", contentType: "application/json", addRandomSuffix: false,
      ...(etag ? { ifMatch: etag } : { allowOverwrite: false }),
    });
  } catch (error) {
    if (error instanceof BlobPreconditionFailedError || /already exists/i.test(error.message))
      throw new BallotError("Another vote arrived. Reconnect and try again.", 409);
    throw error;
  }
}

async function published(design) {
  const r = await fetch(site + "ballots.json", { signal: AbortSignal.timeout(6000) });
  if (!r.ok) throw new Error("Could not load designs");
  const list = await r.json();
  return list.includes(design);
}

const storage = { load, save, published, weights };
export async function processRequest(b, service = storage) {
  const asOf = Date.now();
  const id = b && voter(b);
  const signed = b && b.action !== "status";
  const writing = signed && b.action !== "view";
  if (signed) {
    verify(b);
    if (b.action === "approve" && !await service.published(b.design))
      throw new BallotError("This design has changed. Refresh the page before approving.");
  }
  const { ledger, etag } = await service.load();
  if (b?.action === "view" && b.version !== current(ledger, id).version)
    throw new BallotError("Approvals changed. Reconnect to view them.", 409);
  const next = writing ? change(ledger, b) : ledger;
  if (!b) {
    const ids = Object.keys(next).filter(key => next[key].designs.length);
    const power = await service.weights(ids);
    return { totals: tally(next, power), counts: counts(next), asOf };
  }
  // An account operation never reprices the electorate. Withdrawal and viewing
  // remain available during a chain outage; an approval needs verified power.
  let power, weightAsOf = null;
  try {
    power = await service.weights([id]);
    weightAsOf = Date.now();
  } catch (error) {
    if (b.action === "approve") throw error;
  }
  if (writing) {
    if (b.action === "approve" && !power[id])
      throw new BallotError(b.role === "holder" ? "No ADA found for this stake key." :
        "This key has no active DRep voting power.");
    await service.save(next, etag);
  }
  const account = current(next, id);
  // Only the signer may retrieve individual choices. A returning voter can
  // unlock their previous list without changing it.
  // Revision zero already identifies a new credential; avoid asking a first-time
  // participant to sign merely to unlock an empty list. Returning choices stay private.
  const designs = signed || account.version === 0 ? account.designs : null;
  return {
    account: { version: account.version, designs,
      weight: power ? String(power[id]) : null, weightAsOf },
  };
}

export default async function handler(req, res) {
  const origin = new URL(site).origin;
  res.setHeader("Access-Control-Allow-Origin", origin);
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");
  res.setHeader("Cache-Control", "no-store");
  if (req.method === "OPTIONS") return res.status(204).end();
  const post = req.method === "POST";
  if (!post && req.method !== "GET") return res.status(405).end();
  if (post && req.headers.origin && req.headers.origin !== origin) return res.status(403).end();
  try {
    if (post && (!req.headers["content-type"]?.startsWith("application/json") ||
        !req.body || typeof req.body !== "object" || JSON.stringify(req.body).length > 8192))
      throw new BallotError("Invalid request.");
    // Older bundles expect an immediate aggregate on every response. Reject
    // them explicitly instead of letting an account receipt erase their tally.
    if (post && req.body.client !== 2)
      throw new BallotError("Please refresh this page to update the community poll.", 409);
    const result = await processRequest(post ? req.body : null);
    if (!post) res.setHeader("Vercel-CDN-Cache-Control", "public, s-maxage=300");
    return res.status(200).json(result);
  } catch (error) {
    if (error instanceof BallotError) return res.status(error.status).json({ error: error.message });
    console.error("Approval service failure", error.name, error.status ?? "");
    return res.status(503).json({ error: "Voting is temporarily unavailable. Please try again." });
  }
}
