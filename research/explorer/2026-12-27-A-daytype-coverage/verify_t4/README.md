Educational only — not financial advice

# Check of T4 (B4, D4): numbers reproduce, B4 NOT MET holds; two sentences need softer wording

**Live** (paper, LR8 costs in, 57 sessions 10-06..12-24). Survivors only. `verify.py` was written from PREREG + AMENDMENTS before the track's code was opened.

## Bar and headline numbers
| | track | mine |
|---|---|---|
| clock setups / on 10-30 / eligible / doubles removed | 194 / 43 / 144 / 55 | same |
| squared error raw, re-weighted, difference | 0.09086, 0.09049, -0.00037 | same |
| highest 97.5% limit (clock dates; must be < 0) | +0.0032 | +0.0031 (random draws) |
| early move only: difference, limit | +0.0037, +0.0119 | same |
| without half days: difference, limit | -0.0003, +0.0032 | -0.0003, +0.0031 |
| without 10-30 (n 101): difference, limit | +0.0004, +0.0047 | same |
| [added by track] 0R forecast: error, limit | 0.0598, +0.0001 | same |
| D4 coverage gap / traded-days gap | 0.050R / 0.111R | same, intervals too |
| rank correlation coverage and traded days | 0.80 | 0.80 (0.81 if coverage is not rounded) |

## What needs changing
1. **The traded-days split is also weaker without the 10-30 cluster, and the track does not say so.** Gap 0.091R, interval -0.004 to 0.194 (clock dates): it no longer
   clears 0. With all setups it is 0.111R (0.052 to 0.185). Amendment 22 asks for such a change to be named.
2. **"There was little to correct because the clock record barely predicts" is a cause the test did not show.** Correlation 0.05 has a rough interval of -0.15 to 0.25 (setups).
   The correction is small mainly because of the registered shrinkage; without shrinkage it averages 0.078R and the error gets worse (+0.0197).

## Tried to break it (all [added], none rescues B4)
- **Look-ahead:** none found. Calendar weights and records stop at the clock day. Tags are known before entry (critic's check).
- **Doubles:** keeping all 55 gives the same difference (-0.0004).
- **Copies:** setups sharing half or more of their symbol-days form 114 groups (largest 5). Limit +0.0028; one vote per group turns the difference to +0.0003. At 80% overlap: 136 groups, -0.0003.
- **One date:** leaving out one clock date moves the difference from -0.0013 to +0.0004; only small shifts, and 10-30 is the one at the +0.0004 end.
  Leaving out one later session: -0.0007 to +0.0005. One family: -0.0015 to +0.0005. One setup: -0.0013 to +0.0005. The sign is not stable, so -0.0004 is not a gain.
- **Few setups carry the error:** 10 of 144 make up 49% of the raw squared error.
- Average miss without squaring: 0.219R raw, 0.217R re-weighted. Same answer.

## Verdict
B4 not met; "could not tell" is right. "A large gain is not supported" is fair for this exact, heavily shrunk correction only. D4 is descriptive. Nothing is proposed.

Configurations: 3 of the track's recomputed + 11 [added] checks (no shrinkage, doubles kept, copies at 50% and 80%, family averages, four leave-one-out scans,
traded-days split without half days and without 10-30) = 14. No setup record is cited. Files: `verify.py`, `copies.py`, `results.json`, `copies.json`, `own_panel.csv`.
