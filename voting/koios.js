import { address } from "./protocol.js";

async function query(path, data) {
  const headers = { "Content-Type": "application/json" };
  if (process.env.KOIOS_API_KEY) headers.Authorization = "Bearer " + process.env.KOIOS_API_KEY;
  const response = await fetch("https://api.koios.rest/api/v1/" + path, {
    method: data ? "POST" : "GET", headers, body: JSON.stringify(data),
    signal: AbortSignal.timeout(9000),
  });
  if (!response.ok) throw new Error("Koios unavailable");
  const rows = await response.json();
  if (!Array.isArray(rows)) throw new Error("Invalid chain response");
  return rows;
}

const batch = 100;
async function lookup(role, ids, read) {
  const holder = role === "holder";
  const addresses = new Map(ids.map(id => [address(role, id.split(":")[1]), id]));
  const keys = [...addresses.keys()];
  const result = Object.fromEntries(ids.map(id => [id, 0n]));
  for (let i = 0; i < keys.length; i += batch) {
    const group = keys.slice(i, i + batch);
    const rows = holder ? await read("account_info", { _stake_addresses: group })
      : await read("drep_info", { _drep_ids: group });
    for (const row of rows) {
      const key = holder ? row.stake_address : row.drep_id;
      if (!group.includes(key)) throw new Error("Unexpected chain credential");
      if (!holder && (row.has_script !== false || row.drep_status !== "registered" || !row.active)) continue;
      const amount = holder ? row.total_balance : row.amount ?? "0";
      if (typeof amount !== "string" || !/^\d+$/.test(amount)) throw new Error("Invalid balance");
      result[addresses.get(key)] = BigInt(amount);
    }
  }
  return result;
}

// Reprice all open approvals at tally time. If a role spans multiple queries,
// do not combine balances read either side of a transfer.
export async function weights(ids, read = query) {
  const holders = ids.filter(id => id.startsWith("holder:"));
  const dreps = ids.filter(id => id.startsWith("drep:"));
  const checkTip = Math.max(holders.length, dreps.length) > batch;
  const tip = async () => (await read("tip"))[0].hash;
  for (let attempt = 0; attempt < 2; attempt++) {
    const before = checkTip && await tip();
    const [h, d] = await Promise.all([lookup("holder", holders, read), lookup("drep", dreps, read)]);
    if (!checkTip || (before && before === await tip())) return { ...h, ...d };
  }
  throw new Error("Chain changed during tally");
}
