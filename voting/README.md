# Community approvals

This is a positive-only, nonbinding poll about which designs deserve further
research. It does not authorize spending, cast a governance vote, or affect the
simulation. Zero approvals are not opposition. Each supported design receives
the credential's full weight for its role.

The GitHub Pages site loads the wallet bundle generated from [browser.js](browser.js).
The Vercel project `rss-gov-approvals` uses this directory as its root, Node 24
and a private Blob store linked only to production. Pushes to main deploy the API.
The published site and signing domain are set in [protocol.js](protocol.js).
When moving domains, update that URL and the API origin together. The API reads
the allowed design IDs from the production site's generated ballot list.
An approval stays with the named rule and its funding across simulation updates.
The V1 fingerprint in `website.py` hashes the original resolved fields, including
defaults. Register new fields as neutral only after verifying the specified value
leaves the rule unchanged. Use a new fingerprint version if payout semantics
change. Compare `ballots.json` before rollout. Changed or retired designs cannot
receive approvals under their previous IDs, but voters can still remove them.

From this directory, run the following after changing the wallet or protocol.

```sh
npm ci --ignore-scripts
npm test
npm run bundle
cd ..
uv run rss-gov site
```

Commit the generated browser bundle and site with the source. The test suite
uses temporary keys and an in-memory store. The voting UI is disabled on local
files and PR previews. Never put a storage token in the site or the browser bundle.

## Counting and storage

- Wallets use [CIP-30](https://cips.cardano.org/cip/CIP-0030) for stake keys
  and [CIP-95](https://cips.cardano.org/cip/CIP-0095) for DRep keys.
  The API checks the signed message, key hash, role, address, expiry and revision.
  One message authorizes one change, or reads the current choices for that role.
- The private object `approvals-v1.json` maps each role and key hash to a
  revision and a set of design IDs. A clear keeps the revision to prevent replay.
  An ETag guards concurrent updates. A conflict requires reconnecting and signing again.
  An unsigned status request exposes weight and revision, but hides returning
  choices and whether any remain. Revision zero already identifies a new
  credential, so its empty list needs no extra unlock signature.
  The operator can read choices. Public totals can make individual choices
  inferable. This is an informal poll without a public independent audit trail;
  clearing choices retains the revision needed to prevent signature replay.
- Public totals are cached for five minutes. Every fresh tally rechecks all active
  ballots against Koios mainnet account balances and DRep power. ADA linked to a
  stake key is a proxy for ownership. A stake signature cannot prove control of
  every spending key. The two columns overlap and must remain separate.
- Individual status, signed view and change requests only look up that account.
  Their receipt contains the revision, choices when authorized, weight and its
  check time; it never recomputes or replaces public totals. Opening the wallet
  panel, its recheck button and the regular refresh update personal weights.
  Failed refreshes retain and label old data. Removal, clear and signed view
  remain available with zero weight or unavailable chain data; adding an
  approval requires a successful weight lookup. Retired designs can be removed.
- Public totals include distinct approving credential counts per design and
  role, including stored approvals with zero current weight. Keys are not
  people. Do not add roles or designs to infer unique support. There is no
  population participation denominator for this voluntary poll.
- The private ledger and v1 signed message remain compatible. New browser POSTs
  send `client: 2` to request account receipts. The API rejects older bundles
  with a refresh-page error, rather than returning a receipt they would mistake
  for a tally. New bundles also accept the old API during rollout. Public
  `totals` retain their existing shape; `counts` and `asOf` are separate.
- This single-document approach is for low traffic. Monitor Vercel Blob operations,
  conflicts and Koios limits. The function accepts an optional server-side
  `KOIOS_API_KEY`. Move to transactional storage if writes regularly conflict.
  The Blob token belongs only in the Vercel production environment.

The offline tests exercise temporary holder and DRep keys, signature binding,
concurrent writers, zero weights, retirement, and chain failure. The bundled
browser is also exercised in English and Japanese with a simulated wallet and
DOM, including privacy before connection, signing previews, cancellation,
focus recovery, balance refresh, lost receipts and another device's changes.
These fixtures do not establish compatibility with real wallet browsers or
hosted Blob/Koios behavior. Real holder and DRep wallet checks belong on a
separate staging service before describing the poll as fully tested.

## Real-wallet staging check

Use an isolated staging origin, API and private test store. In the staging copy
only, set `site` in `protocol.js` to that origin with a trailing slash and
`endpoint` in `browser.js` to the staging API. Rebuild the bundle and site.
Verify that both the signed message and the design list use the staging domain.
Never point the staging API at the production ledger.

1. Check the privacy notice before connecting. Try a supported holder wallet
   and a CIP-95 DRep wallet, including a phone browser and both languages.
2. Check the role, rule, funding and ID. Reject a prompt, then approve and
   remove in each role. Confirm the other role is unchanged.
3. Reconnect on a second device. Check the signed view, personal weight and
   tally time. Submit concurrent changes and verify a conflict preserves the
   first change and a fresh retry succeeds.
4. Simulate a chain outage on staging. Confirm stale weights are identified,
   removal works, and the last tally is retained until recovery. Recheck totals
   and credential counts after the cache refreshes.
5. Record wallet and browser versions, outcomes and any gaps without retaining
   private identifiers or signatures. Remove the test records after the check.
