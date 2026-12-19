# UPDAY-1218 results (2026-12-19) - up-morning persistence and gated longs

**Educational only - not financial advice.** Costs in (LR8 / generator prod costs). Locked block 2024-11-01..2025-02-28
never read. Pre-registered in each stage's PREREG.md (timestamps beside them) before scoring. Splits TRAIN / VALID
(2026-01-01..10-05) / FWD (10-06..12-18) as COMPASS-LEARN. Data sources labelled per GLOSSARY: Study A = market-only
SPY/QQQ 1-min statistics; Study B = 2-year backtest + Live; build = 2-year backtest (lab frames); gen = 2-year screen
(Setup Generator quick screen). Sources never blended.

## Configs tried: 240 (A) + 46 (B) + 27 (build) + 3,045 (generator) = 3,358
Verified / deployed: **0**. Seats (13 of the 26 conservative free seats from SEATFILL-1218) left free.

## Stage A - market (studyA/RESULTS.md)
- Prior-close states (ALL30, GAPHOLD, above PC at 09:50/10:00/10:20/10:30, any point, gaps): no continuation after the
  decision time (t -0.5..0.85 SPY; QQQ "any point" 2.06, VALID not confirming). Green-close rate is mechanical.
- SPY-OPN60 (every 1-min close 09:30-10:29 above the 09:30 open; ~12% of days), 10:30 -> close: IS +10.6 bp vs +1.2
  base (t 2.14), VALID +22.1 bp (t 3.21), FWD +13.8 bp (6 days); w/o best day +7.6 bp, best-day share 29%; ~+8.4 bp
  net of 2.2 bp cost; beats 98.9% of random same-size day sets; positive 7-8 of 10 years (2024 weak).
- SPY-OPN45 (entries from 10:15): IS +11.4 bp (t 2.32), VALID +15.2, FWD +7.5 (6 days); 9 of 10 years positive.
- QQQ OPN60: IS t 2.18, VALID t 2.38, FWD -3.9 bp (5 days). Down mirror reverses in VALID.
- 0 of 240 met the bar (t >= 3). Gate status: DEBATABLE.

## Stage B - stock longs on prior-close states (studyB/RESULTS.md)
0 of 46 passed (bar t 2.77). S6 (above PC and above open at 09:50) lifts every-name longs +0.07..0.08R vs other days
(t 2.15-2.44, perm p 0.01-0.02) but the long itself only breaks even (best +0.013R, ~0 w/o best day). Live arena longs
(10-06..12-18, 53 sessions, 15,229 trades, LR8) about -0.15R/trade on every day type.

## Stage C - hand-built gated longs (build/, 6 setups x 2 geometries, gate ON / OFF / NOT; 27 configs)
| setup | geom | gate-ON n / days | avg R | w/o best day | day t | VALID | FWD |
|---|---|---|---|---|---|---|---|
| UP-GAPHOLD | t1s1 | 1,952 / 54 | +0.027 | -0.025 | 0.36 | +0.098 | -0.122 (4 d) |
| UP-PDHBRK | t1s1 | 5,182 / 54 | -0.006 | -0.056 | -0.12 | -0.005 | -0.285 |
| UP-TRENDPM | t1s1 | 16,688 / 54 | -0.012 | -0.048 | -0.24 | +0.012 | -0.380 |
| UP-VWAPPB | t1s1 | 4,663 / 54 | -0.027 | -0.048 | -0.58 | +0.054 | -0.249 |
| UP-HODBRK | t1s1 | 4,720 / 54 | -0.040 | -0.067 | -0.83 | -0.006 | -0.306 |
| UP-RSDIP | t1s05 | 9,464 / 54 | -0.072 | -0.083 | -2.61 | -0.007 | -0.194 |
The gate helped 11 of 12 setup/geometry pairs vs gate-OFF (-0.01..+0.10R), but no setup is positive w/o its best day; 0 finalists, 0
leads. Tier A T1 numbers were reachable for GAPHOLD / TRENDPM / VWAPPB ("debatable"), but these are new hand-built
setups with no promising parent -> not admissible under the 11-19 testing-admission rule. Engine note: T2 cache not
available in this container.

## Stage D - Setup Generator, gate forced on (gen/; 3,000 specs + 45 extra evaluations = 3,045)
54 gated sessions in the open 2-year history (TRAIN 30 / VALID 20 / FWD 4). 1,240 rankable, 121 tier 1, 15 picked, 14
kept (one dropped for no mechanism). None verified: 6 of 14 trade on only 4-9 of 54 gated sessions (a day-type bet, not a
setup), 5 carry `1 day` (best-day share >= 50%), 10 of the 11 with FWD trades are negative in FWD, and with the
deployable 5-min proxy gate (proxy fires on 137 days vs 54 exact) 8 of 14 are negative w/o best day and 3 more within
+/-0.02R. The best-looking pick (GEN-261219-02, +0.79R on 500 trades) trades on 6 gated days only. Per-pick
rows in results.csv / gen/stats.json. The extra generator batch was the owner's explicit 12-18 request, outside the
5-a-week cadence.

## How this differs from what failed before
COMPASS-RD-1126 / COMPASS-5M / DAYTYPE scored where SPY stands at entry; this study agrees standing does not predict the
move after entry. OPN is a path-quality filter (no dip below the open for an hour), measured strictly after 10:30, the
only family with the same sign in IS, VALID and most years. Rule 26 lists day-type switches as ask-first; the owner
asked on 12-18. Nothing changed in config, setups, ledger or backlog.
