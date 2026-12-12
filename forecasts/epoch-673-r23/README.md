# Epoch-673 unpaid forecast, R23

The original manifest SHA-256 is
`ec9ca5f6722de82628429da07830d6bf5523855e2cefed1bff344e1b8f597ea7`.
`freeze.json` is an unchanged copy. It commits to 45 files, plus the manifest itself,
and covers 2,920 epoch rows across 40 unpaid paths on seeds 3000–3039, epochs 674–746.
Checkpoints are epochs 713 and 746. The R23 archive preserves the original saved paths
and actions while fixing the scorer's handling of periods with no actions.

`commitment.json` records identities and hashes. `forecast.tar.gz` contains the exact
frozen source, aggregate simulated paths, configuration, calibration, input manifest
and dependency lock. It omits all ten input tables. These outputs contain aggregate
simulation values, not account rows. The tar also includes the project's Apache-2.0
`LICENSE` and attribution `NOTICE`; R23's scorer is identified by its frozen hash.
The root-level manifest copy makes the commitment reviewable without extracting the tar.
`persistence.json` freezes the no-change comparison for every available prefix.

The local manifest's `created_utc` is self-reported. Use the public repository's push or workflow timestamp for the first revision
containing this digest to establish when others could verify the forecast. Any later
deposit should retain the original manifest digest and an immutable identifier.

## Restore and verify

Run from the repository root using its Python environment. To reuse an already
extracted epoch-673 data release, pass its directory (containing `tables/`):

```sh
python scripts/verify-forecast.py restore --data /path/to/data-epoch-673 \
  --out ../unpaid-forecast-673-r23
python scripts/verify-forecast.py verify --freeze ../unpaid-forecast-673-r23
```

The existing release route documented in the main README can supply those tables.
Download into a new directory so a current observation snapshot is never replaced:

```sh
mkdir ../forecast-673-input-release
gh release download data-epoch-673 --repo cerkoryn/RSS-Gov \
  --pattern data.tar.gz --dir ../forecast-673-input-release
tar -xzf ../forecast-673-input-release/data.tar.gz -C ../forecast-673-input-release
python scripts/verify-forecast.py restore --data ../forecast-673-input-release \
  --out ../unpaid-forecast-673-r23
```

Restoration checks every input table against the frozen manifest before copying it,
restores the archived input manifest rather than the release's mutable metadata,
and verifies all 45 hashes and 2,920 distinct seed/epoch rows. It refuses an existing
destination. An existing full archive can be checked with `verify` directly.
Restoration was tested with the published `data-epoch-673` release. All ten table
hashes matched. Different table bytes are rejected.

The archived `uv.lock` records the original dependencies, and `freeze.json` records
the four numerical package versions used. Use those versions for numerical reproduction.
The tar is deterministic (sorted files, fixed permissions and zero timestamps):

```sh
python scripts/verify-forecast.py bundle --freeze ../unpaid-forecast-673-r23 \
  --lean --out /new/path/forecast.tar.gz
sha256sum /new/path/forecast.tar.gz forecasts/epoch-673-r23/forecast.tar.gz
```

## Score a later snapshot

Do this only when an observation checkpoint is intentionally being evaluated.
Keep each observation snapshot and its manifest separately. Do not pull fresh data
or run a scorer as part of verifying this commitment.

```sh
python scripts/verify-forecast.py verify --freeze ../unpaid-forecast-673-r23
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../unpaid-forecast-673-r23/source \
  python -m rss_gov.prospective score --freeze ../unpaid-forecast-673-r23 \
  --data /path/to/observation-snapshot --end 713 --out ../forecast-check-713-r23.json
python scripts/verify-forecast.py compare --score ../forecast-check-713-r23.json \
  --out ../forecast-check-713-r23-persistence.json
```

At epoch 746 change the three occurrences of `713` to `746`. For an earlier prefix,
use that epoch and label it a descriptive diagnostic. Outputs refuse existing filenames.
The scorer saves the full observation manifest and forecast digest. It uses the original
series, action paths, definitions and tolerances; there is no refit or resimulation.
Missing action-based observations or predictions remain missing, not passing checks.

The comparison uses the same metrics, signed errors and tolerances as the archived
scorer. For a prefix of length H, persistence copies observations from `(673-H, 673]`,
with tau67 and effective_n replaced by their epoch-673 values and zero-power ballots
set to zero. This exactly follows `calibrate.validate`'s historical no-change convention;
other metrics retain its prior-window or terminal definitions, including second-half
tau67. Prefixes are precomputed solely from archived origin inputs, for H=1–73.
There are no baseline uncertainty bands. Regenerate it without viewing later outcomes:

```sh
python scripts/verify-forecast.py persistence --freeze ../unpaid-forecast-673-r23 \
  --out /new/path/persistence.json
sha256sum /new/path/persistence.json forecasts/epoch-673-r23/persistence.json
```

The checkpoints are nested, not independent tests. If the 40-epoch check misses any
recorded limit, flag affected conclusions and diagnose action type and DRep cohort;
preserve this original 73-epoch forecast while developing a separately versioned
challenger. Neither checkpoint validates an assumed response to governance rewards.

## Archive contents

The repository bundle contains the frozen calculation and aggregated simulations.
It omits the ten raw input tables, which include stake addresses, registration links
and balances. The manifest pins their bytes so the original epoch-673 release can
supply them. The full archive checksum in `commitment.json` lets a reviewer verify
a complete reconstruction built with the `bundle` command without `--lean`.
