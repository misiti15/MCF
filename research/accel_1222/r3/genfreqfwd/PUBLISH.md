# Publishing the frozen hashes (DRAFT for the owner; nothing pushed)

Educational only — not financial advice.

**Until one of these is published with a date, neither ledger is out-of-time evidence.** A commit or a dated brief line
is the timestamp; a hash that sits only in a scratch folder proves nothing to anyone else.

## The two hashes
| ledger | rows | sha256 (file) | written |
|---|---:|---|---|
| r2/predledger `2026-12-21.jsonl` (record predictors, 182 arena setups) | 182 | `d36f5a713d112ff8430727baace7f4167c75f2cadac9836b771de1df7fab6519` | 2026-12-22 |
| r3/genfreqfwd `genfreq-2026-12-22.jsonl` (GEN active-rate forecasts: POOL 200, UNSEATED 17, EXIST 129) | 346 | `de3ef3ceb45e1be668fe26613e9bf86792fcce738f988453eadafe9e79a84b08` | 2026-12-23 ~03:00 UTC |
| genfreqfwd `PREREG.md` (original text) | - | `7da4b673ea5e703e7b44de87d669dbbb31bd6f3cc3bfc229adb1188a8c1b9bc2` | 2026-12-23 02:16 UTC |
| genfreqfwd `FROZEN.json` (offset, map, baseline table) | - | `7f82bee8bf845d3e3747a85ae05a75f9376b818be5684908d1f2247fa77d4c58` | 2026-12-23 |

## Option A (recommended): research-branch commit, outside market hours
Path `research/accel/ledger/` on claude/charming-mccarthy-i3rhhr: the two jsonl files, both manifests, `SHA256SUMS`,
genfreqfwd `PREREG.md` + `FROZEN.json`. Research path only: no setup, exit, config or rotation file, so the
setup-freeze check does not apply. Commit message draft:

    research(accel): freeze forward prediction ledgers 12-21 (predledger) + 12-22 (genfreq), hashes only, no rule change
    SHA256 d36f5a71...6519 (predledger 2026-12-21.jsonl), de3ef3ce...4b08 (genfreq-2026-12-22.jsonl).
    Educational only - not financial advice.

## Option B: one line in the 19:17 nightly brief / a Decision Desk FYI card
"Prediction ledgers frozen (research only, no rule change): predledger 12-21 sha256 d36f5a71…6519; GEN active-rate
forecast 12-22 sha256 de3ef3ce…4b08. First scoring 12-31."

## What publication date changes
Each setup's label window starts at the first session AFTER the publication date. Sessions 12-22 up to publication
are excluded from scoring. GEN setups first seated before publication without a published row are excluded and counted.
