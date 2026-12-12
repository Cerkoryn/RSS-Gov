# Community approvals

The GitHub Pages site loads the wallet bundle generated from [browser.js](browser.js).
The Vercel project `rss-gov-approvals` uses this directory as its root, Node 24
and a private Blob store linked only to production. Pushes to main deploy the API.
The published site and signing domain are set in [protocol.js](protocol.js).
When moving domains, update that URL and the API origin together. The API reads
the allowed design IDs from the production site's generated ballot list.
Changing a scheme or budget changes its ID. Retired approvals can still be removed.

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
  A status request exposes weight, revision and whether any approvals exist.
  The operator can read the choices. This is an informal poll without a public audit trail.
- Public totals are cached for five minutes. Every fresh tally rechecks all active
  ballots against Koios mainnet account balances and DRep power. ADA linked to a
  stake key is a proxy for ownership. A stake signature cannot prove control of
  every spending key. The two columns overlap and must remain separate.
- This single-document approach is for low traffic. Monitor Vercel Blob operations,
  conflicts and Koios limits. The function accepts an optional server-side
  `KOIOS_API_KEY`. Move to transactional storage if writes regularly conflict.
  The Blob token belongs only in the Vercel production environment.
