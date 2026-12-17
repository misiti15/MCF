Educational only — not financial advice

# WB-U-1217 — "universal" copies of two GEN longs — pre-registration (written 2026-12-17 before any CHECK or 2-year scoring)

**Owner request 2026-12-17 (verbatim):** "GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long
and GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long need to be sent to the workbench to be
more universal between bear and bull markets. These performed great yesterday and could be crucial for future success
without a market condition toggle."

**Owner clarification 2026-12-17:** neither parent setup is adjusted at all. This study produces only NEW copies / variants
(new ids `<parent>-WB-U<n>`) to see how they test. The parents' config, modules and live blocks stay exactly as they are
(GEN-261023-07 in Testing G, GEN-261020-09 in Testing D, live trunk origin/claude/intraday-trading-system-witis4 @ ce23c14d62).

**Owner override (2026-12-17, "Yes, override once"):** GEN-261020-09 is a proven parent under C3-WB rule 1 (live avg R
+0.21 over 354 trades, avg R w/o best day +0.006), so a copy may normally change only exits / frequency. The owner granted a
ONE-TIME exception: a COPY of GEN-261020-09 may change its market gate (QQQ from open < -0.3%). Nothing else of rule 1 is
waived: its compensating part is still drawn from exit / frequency parts only. GEN-261023-07 is not proven (avg R w/o best
day -0.024) and needs no override.

**Prior Workbench history (flagged):** both parents already had a Workbench round (WB-TOP30-1204: 261023-07 WB1-WB3 and
261020-09 WB1-WB2, all FAIL, never deployed; research/workbench/<parent>/variants.jsonl). This round is an explicit owner
request; the new ids (`-WB-U1`, `-WB-U2`) do not collide with those.

## Why (mechanism)
- 261023-07's spec gate `breadth > 0.7` (share of stocks above VWAP) is a bull-day gate. Live (run 1, LR8, identical
  signals once): 261 trades / 16 days, +85.7R, avg +0.328, best day 11-25 = 106% of R, w/o top 2 days -36.5R, day t -0.53.
- 261020-09's spec gate `qqq_fo < -0.3` (QQQ down 0.3% from its open) is a bear-day gate: 14 of its 19 live days were SPY-down
  days. Live: 354 trades / 19 days, +74.3R, avg +0.21, best day 11-13 = 98% of R, w/o top 2 days -23.9R, day t 0.38.
- The question: does widening / removing the market gate keep avg R while adding trades on the other day type?

## Method (fixed before scoring; reuses research/workbench/wb_top25_1216 unchanged except where stated)
- **Split (C3-WB rule 3).** Live traded sessions through 2026-12-16 in every non-Graveyard account (journals run_id 1,
  closed lots, identical signals once; split.json). FIT = first ceil(D/2) traded sessions, CHECK = sessions after the
  last fit session through 2026-12-16.
  - 261023-07: D = 16; FIT = 8 traded sessions 10-23..11-23 (replay = all 22 sessions 10-23..11-23); CHECK = 11-24..12-16.
  - 261020-09: D = 19; FIT = 10 traded sessions 10-30..11-23 (replay = all 17 sessions 10-30..11-23); CHECK = 11-24..12-16.
  - 2Y = "2-year backtest" 2024-10-01..2026-10-08 (before the live era). The locked block 2024-11-01..2025-02-28 is never
    read (asserted in every load; no 1-minute bar requested there).
- **Engine (unchanged from wb_top25_1216).** Lab frames (research/history2y through 2026-12-03 + the 1216 round's
  2026-12-04..12-16 build), raw qualifying bars -> first-hit chain -> 1-minute exit walk -> LR8-basis costs -> testing book as
  live (100 lots per setup, <= 3 per symbol, stop-cost filter 0.15R, -2R per-setup daily latch, price >= $5).
  Labels: CHECK = "Session replay (lab frames)", 2Y = "2-year backtest". No new simulator: wbcore / evalx / walk reused.
  Only additions: (a) a **superset module** per parent = the parent module with the market-gate line removed
  (superset_modules/); every gate option is the superset's raw hits with the gate re-applied on the entry bar's exact
  float64 context value. RECON check: superset + the parent's own gate reproduces the parent's raw hits exactly
  (13,360 / 13,360 and 10,378 / 10,378 bars, 0 differences) and the FIT replay trade-for-trade (recon_ok in screen.json);
  (b) evalx.bars_for also reads this round's extra 1-minute days (WBT/m1x: GET-only Alpaca SIP, same fetch_new.py, 2-year
  symbol-days the supersets need that the 1216 cache lacks: 25,282 symbol-days / 1,150 symbols). Symbol-days whose frame
  close and 1-minute close disagree (adjcheck.py) are dropped for parent and copy alike.
- **Day type** (for the universality measure and the widening test): SPY open -> close of the session from the 1-minute
  cache: up > +0.3%, down < -0.3%, flat otherwise.
- **FIT-screen menu (configs counted).**
  - Gate part (the point of the study): 261023-07 `breadth > 0.7` -> > 0.6 / > 0.5 / > 0.3 / removed;
    261020-09 `qqq_fo < -0.3` -> < -0.15 / < 0 / < +0.3 / removed.
  - Optional ONE compensating part from the 1204 menu (code/parts.py of wb_top25_1216), market-state parts excluded
    (SPY / QQQ / breadth gates would re-impose a market toggle) and the gate condition's own tighten parts excluded.
    261023-07 (not proven): exit / frequency + gate / threshold parts (29 parts). 261020-09 (proven): exit / frequency parts
    only (9 parts). At most 2 changed parts per copy (gate + 1).
  - Configurations tried on FIT: **121** for 261023-07 (4 gate options x (alone + 29 parts) + parent) and **41** for
    261020-09 (4 x (1 + 9) + parent) = **162** in all.
- **Pick rule (FIT only).** Widening: the copy's FIT trades on the parent's opposite day type (261023-07: SPY-down days;
  261020-09: SPY-up days) must exceed the parent's. Tier A = the wb_top25_1216 rule: n >= max(8, 40% of the parent's FIT
  n), avg R >= parent + 0.02, avg R w/o best day >= parent's. Tier B (fallback, only for an empty copy slot): n as A, avg R
  meets the parent (>= parent - 0.01 or >= 95%), w/o best day not worse than the parent's by > max(0.02, 10%). Ranked by
  (avg gain + w/o-best gain); copy 1 = best; copy 2 = best with a DIFFERENT gate setting; otherwise no copy 2.
- **Scoring (after this file is pushed).** PASS = C3-WB rule 4 on BOTH legs: copy avg R meets or exceeds the parent's
  (within 0.01R or >= 95%) on CHECK and on 2Y, and avg R w/o best day and worst day not worse by more than 0.02R / 10%;
  fewer than 10 CHECK trades = FAIL. Also reported for parent vs copy on both legs: trades, R, avg R on SPY up / flat /
  down days; best-day share, avg R w/o best day, avg R w/o top 2 days, day-clustered t. Costs in on every number.
- **What a PASS means:** research only. No account, module or config of the parents changes. Any testing placement of a
  copy is a separate step after the close (ledger + assignments), never during market hours.

## FIT screen result and pre-registered copies

FIT numbers: Session replay (lab frames), costs in. Parent FIT: replay of the same sessions.

| Parent | parent FIT n / avg / w/o best / worst | parent FIT up / flat / down n (R) | copy | tier | parts | FIT n / avg / w/o best / worst | FIT up / flat / down n (R) |
|---|---|---|---|---|---|---|---|
| 261023-07 (Testing G) | 100 / -0.134 / -0.262 / -17.34 | 46 (+8.4) / 22 (-4.5) / 32 (-17.3) | `-WB-U1` | A | breadth > 0.7 -> > 0.5 + vwap_cross_n >= 8 -> >= 9.6 | 194 / -0.013 / -0.063 / -6.51 | 34 (+1.5) / 122 (+3.0) / 38 (-7.0) |
| 〃 | | | `-WB-U2` | A | breadth > 0.7 -> > 0.6 + gap >= 0 (gap-up names only) | 167 / -0.045 / -0.165 / -13.00 | 67 (+17.6) / 64 (-15.2) / 36 (-9.9) |
| 261020-09 (Testing D) | 289 / +0.493 / +0.047 / -12.26 | 0 / 5 (+1.6) / 284 (+140.7) | `-WB-U1` | B | QQQ gate removed + R unit 0.25 -> 0.20 x daily ATR | 320 / +0.507 / +0.039 / -10.00 | 29 (+1.0) / 21 (+0.6) / 270 (+160.8) |

- 261023-07: 24 configurations met tier A (112 widened); copies are the top two with different breadth settings.
- 261020-09: no configuration met tier A; one met tier B (the fallback); the narrower QQQ options (< -0.15 / < 0 / < +0.3)
  added no SPY-up-day trades on FIT, so only gate removal widened. No second copy (no other gate setting qualified).
- Caveat flagged now: the FIT halves are short (8 and 10 traded sessions) and both parents' FIT records are one-day
  dominated (261020-09 FIT best-day share 94%); the widening on FIT is modest (261023-07: +6 / +4 down-day trades).

Module / stub parity (code/verify_u.py: each copy's written module + stub gives the same qualifying bars as the scored
spec): 12 / 12 OK on months 2025-06, 2026-09, 2026-11, 2026-12 (verify.log).

Files: copies/<parent>/ (modules/<id>.py, <id>.yaml, variants.jsonl; research only, no account loads them);
superset_modules/; split.json; screen.json (every configuration's FIT stats + day split); prereg.json (scoring specs);
blocks_live.json (parents' live blocks @ ce23c14d62); code/.

Educational only — not financial advice
