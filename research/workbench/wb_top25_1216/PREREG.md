Educational only — not financial advice

# WB-TOP25-1216 — pre-registration (written 2026-12-16 before any CHECK or 2-year scoring)

Owner 2026-12-16: the top 25 setups of the last two weeks go to the Workbench for potential improvement copies, added to
the testing arenas beside their parents (not replacing them; completely independent setups). 11 of the 25 are new to the
Workbench and run here; the other 14 already had their ONE Workbench tune (ODPREP) in WB-TOP30-1204 or earlier copies and
are not touched. This round repeats WB-TOP30-1204's method unchanged (same engine, menu, pick rule, pass rule).
Rules: research/workbench/RULES.md (C3-WB reform), MECHANIC.md.

## Method (fixed before scoring)
- **Split (C3-WB rule 3).** Per parent: live traded sessions through 2026-12-16 in every non-Graveyard account it ran in
  (journals run_id 1, closed lots, identical signals once = one row per strategy / symbol / side / date / signal time;
  R = pnl_adj / (|entry - stop| x shares)); FIT = first ceil(D/2) traded sessions, CHECK = every session after the last
  fit session through 2026-12-16. Parent record for the C3-WB menu (proven / refire / losing 100+) = every live account
  incl. the Graveyard, as 1204's live_all.
- **Engine.** Lab frames (research/history2y build through 2026-12-03, extended 2026-12-04..12-16 from GET-only Alpaca SIP
  1-minute bars with the same build: parity on the overlap sessions 2026-12-01..12-03 (229,809 frame rows, 1,219 symbols) exact except two symbols split-re-adjusted after 12-03 (SITM, SNXX) and float32 rounding (heat buckets flip on 0.3% of rows; adv20 float rounding); lab context spy_fo / qqq_fo / breadth / qqq_vwap exact, breadth_open within 0.001), each parent's LIVE module + live YAML block
  (live trunk origin/claude/intraday-trading-system-witis4 @ c15c6d19dd, block of the account it is enabled in), raw
  qualifying bars -> first-hit / refire chain -> 1-minute exit walk (stop first, target traded through by 1c, holdtr trail,
  time stop, SPY exit, flat 15:55; the 1204 vectorised walk) -> LR8-basis costs + short borrow (bench10 add_r) -> testing
  book as live since 12-02 (100 lots per setup, <= 3 per symbol, stop-cost filter 0.15R, -2R per-setup daily latch, shorts
  ETB >= 90% (mcf-data-borrow mornings 11-04..12-14), price >= $5). Raw hits on symbol-days where the frame close and the
  1-minute cache disagree (split re-adjusted after the frames were built: SITM, SNXX (26 symbol-days in the live era; 2-year days listed in adj_bad.parquet)) are dropped for parent and copy alike.
- **Fit screen.** Every single part of the fixed 1204 menu (code/parts.py) on the replay of the FIT sessions only
  ("Session replay (lab frames)", every session from the parent's first live day to its last fit day).
  Proven parents (live avg R > 0 and avg R w/o best day > 0): exit / frequency parts only (geom switch among the live
  geometries, r_atr_frac x1.25 / x0.8, trail_r 0.75, time stops, SPY exit, refire only with parent avg R > 0). Others: those
  plus gate parts (window -30/-90 min, SPY/QQQ state, gap side, stretch from the open, VWAP side, weekday, price, liquidity,
  ATR band, range so far, each module condition tightened 10% / 20%). Losing parent with 100+ live trades: no copy.
- **Pick rule.** A part qualifies when FIT n >= max(8, 40% of the parent's FIT n), FIT avg R >= parent + 0.02 and FIT avg R
  w/o best day >= parent's. Ranked by (avg gain + w/o-best gain); top 2 from different part groups = copies 1-2; their
  2-part combination = copy 3 when it beats both singles on FIT. At most 2 changed parts per copy. No automatic -FD copies;
  no CWT12 / CWT14 variants (none among these parents).
- **Scoring legs (after this file is pushed).** CHECK = "Session replay (lab frames)" of the sessions after the fit half
  through 2026-12-16; 2Y = "2-year backtest" 2024-10-01..2026-10-08 (before the live era), locked block
  2024-11-01..2025-02-28 never read. PASS = copy avg R meets or exceeds the parent's (within 0.01R or >= 95%) on BOTH legs,
  and not worse on avg R w/o best day or worst day by more than 0.02R / 10%; fewer than 10 check trades = no evidence = FAIL.
  Costs in on every number (LR8 basis + short borrow).

**Configurations tried in the fit screen: 260** (single parts + tested combinations, parents included) over 11 parents. **Copies pre-registered: 25** on 10 parents.

Module / stub parity (code/verify.py: each copy's written module + stub gives the same qualifying bars as the scored spec): 50 / 50 OK on months 2026-09 and 2026-12 (verified 50 mismatch 0).

## Copies

FIT numbers: Session replay (lab frames), costs in, n / avg R / avg R w/o best day. Live record = journals (all live accounts).

| Parent (account) | live n / avg / w/o best | proven | fit sessions (traded D) | parent FIT n / avg / w/o best | copy | parts | FIT n / avg / w/o best |
|---|---|---|---|---|---|---|---|
| `GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short` (Testing E) | 96 / 0.3453 / 0.1613 | yes | 4 (2 of 4) | 69 / 0.3999 / -0.0985 | `WB1` | exit geometry holdtr -> hold (1R stop, no target) | 69 / 0.5723 / 0.0866 |
| 〃 | | | |  | `WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 73 / 0.5464 / 0.0871 |
| 〃 | | | |  | `WB3` | exit geometry holdtr -> hold (1R stop, no target) + R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 73 / 0.5762 / 0.0871 |
| `GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short` (Testing B) | 305 / 0.4094 / 0.0183 | yes | 16 (7 of 13) | 216 / 0.0166 / -0.1958 | `WB1` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 192 / 0.0614 / -0.1719 |
| 〃 | | | |  | `WB2` | exit geometry holdtr -> hold (1R stop, no target) | 206 / 0.0564 / -0.1898 |
| 〃 | | | |  | `WB3` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) + exit geometry holdtr -> hold (1R stop, no target) | 181 / 0.1551 / -0.1642 |
| `GEN-261204-01-UpWickge0p44-PDHdistlem0p11-ORLdistlem0p065-LAM-BRoplt0p35-hold-long` (Setup Generator) | 11 / 1.9896 / 0.0788 | yes | 6 (2 of 3) | 4 / 0.1254 / -0.4258 | none | no part met the pick rule on FIT | - |
| `RW6-ns2-up3-short-FD` (Testing C) | 318 / 0.1001 / -0.0258 | no | 30 (13 of 25) | 277 / 0.0587 / -0.0236 | `WB1` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 210 / 0.1507 / 0.0611 |
| 〃 | | | |  | `WB2` | day range so far <= 1.2 daily ATR | 193 / 0.1493 / 0.0533 |
| 〃 | | | |  | `WB3` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) + day range so far <= 1.2 daily ATR | 166 / 0.1761 / 0.0688 |
| `GEN-261125-05-RSI2ge100-PDLdistlem0p043-SMA20slopelem0p45-LAM-SPYgt0p5-holdtr-long` (Setup Generator) | 148 / 0.1268 / -0.238 | no | 3 (2 of 3) | 106 / 0.6844 / None | `WB1` | entry on the far side of VWAP (short above VWAP; long below) | 57 / 0.8879 / None |
| 〃 | | | |  | `WB2` | daily ATR <= 4% of price (skip the wildest names) | 74 / 0.846 / None |
| `MF3-open-flowsell-rsi5hi` (Testing C) | 165 / 0.0164 / -0.0181 | no | 30 (16 of 32) | 146 / 0.024 / -0.0087 | `WB1` | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 63 / 0.1607 / 0.0901 |
| 〃 | | | |  | `WB2` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 68 / 0.1394 / 0.0891 |
| `GEN-261026-09-BBpctle0p3-SMA20slopege0p46-FromPCATRge0p45-LATE-BRvwgt0p6-t05s05-long` (Testing E) | 19 / 0.3982 / -0.3166 | no | 1 (1 of 2) | 2 / -1.0538 / None | `WB1` | exit geometry t05s05 -> t05s1 (0.5R target / 1R stop) | 11 / 0.2486 / None |
| 〃 | | | |  | `WB2` | window starts 30 min later (1430) | 8 / 0.0269 / None |
| 〃 | | | |  | `WB3` | exit geometry t05s05 -> t05s1 (0.5R target / 1R stop) + window starts 30 min later (1430) | 9 / 0.2756 / None |
| `GEN-261205-23-RSI5ge88-BarRngATRge0p14-DayRngVsPrevge1p2-PM-BRoplt0p35-t1s1-short` (Testing E) | 31 / 0.2642 / 0.1397 | yes | 4 (3 of 5) | 17 / 0.1441 / 0.0139 | `WB1` | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 9 / 0.4897 / 0.4045 |
| 〃 | | | |  | `WB2` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 16 / 0.2109 / 0.1799 |
| `GEN-261022-10-EMAdChgge0p15-ORLdistge0p41-PDLdistle0p14-PM-BRoplt0p5-holdtr-short` (Testing F) | 48 / 0.0863 / -0.0154 | no | 21 (8 of 15) | 47 / 0.004 / -0.135 | `WB1` | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 67 / 0.1242 / 0.0397 |
| 〃 | | | |  | `WB2` | liquidity floor (min_adv) -> 190M | 30 / 0.1737 / -0.0281 |
| `GEN-261205-16-VWAPxDn-Ret15mlem0p19-SMA50dlem1p7-LATE-BRvwlt0p5-t1s1-long` (Testing E) | 27 / 0.2451 / 0.3034 | yes | 5 (3 of 5) | 19 / 0.2963 / None | `WB1` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 22 / 0.3872 / None |
| 〃 | | | |  | `WB2` | time stop: out at entry + 60 min | 19 / 0.3493 / None |
| `GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long` (Testing A) | 65 / 0.0519 / -0.0673 | no | 16 (7 of 13) | 53 / 0.1817 / -0.1016 | `WB1` | not stretched from the open (\|from open\| < 0.5 ATR on the entry side) | 27 / 0.4432 / 0.1516 |
| 〃 | | | |  | `WB2` | tighten sma50_dist_pct <= -1.7 -> -1.87 (10%) | 40 / 0.3011 / 0.0536 |
| 〃 | | | |  | `WB3` | not stretched from the open (\|from open\| < 0.5 ATR on the entry side) + tighten sma50_dist_pct <= -1.7 -> -1.87 (10%) | 21 / 0.4929 / 0.1898 |

Files: each copy's module + config stub under research/workbench/wb_top25_1216/copies/<parent>/ (modules/<id>.py,
<id>.yaml; research only, no account loads them), lineage in variants.jsonl there (both parts recorded). Split: split.json;
screen detail: screen.json; copies: prereg.json; module parity: verify.log; code: code/.

Educational only — not financial advice
