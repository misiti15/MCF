# Project Pyramid — Round 4 (overnight 2026-12-04/05), PM report

Educational only — not financial advice. Research only: nothing changed in config/, the ledger, accounts, orders or assignments. The locked block 2024-11-01..2025-02-28 was never read. (Report text written by the PM agent; committed by the main session because the subagent could not write report files.)

## Bottom line
- **0 of 25 configurations reach TIER A or TIER B.** No "ultimate" setup to deploy.
- **One lead, stub only (not applied): W2 = BearDiv weak-tape short, 0.5-ATR stop, hold to 15:55.**
  - T2 (2023-24): +0.163R/trade (t 1.54), w/o best day +0.130, best day 24%, beats 100% of random entries; 1-minute re-check +0.153 (t 1.46).
  - Fails the pre-registered gate on FIT (w/o best day −0.024) → FAIL by rule.
  - Admission-eligible under CLAUDE.md "Testing admission" as "debatable / derived from GEN-261021-01" — owner or seat-fill decides.

## Setup
- T2 rebuilt (2023-01-03..2024-09-13) from GET-only Alpaca SIP bars: the same 484-name list as earlier T2 + UVXY/VXX/TLT/GLD (472 with data); history2y frame build unchanged.
- Engine: 2-year screen lab labels on 5-min bars; 1R = 0.25 × daily ATR; entry at decision-bar close; flat 15:55.
- Costs: LIVE-L decides; LR8 and gross shown. Shorts 1.2 bp borrow, easy-to-borrow only (≥ 90% of 6 borrow snapshots).
- Windows: FIT = 2024-10 + 2025-03..09 (170 sessions); CHECK = 2025-10-01..2026-12-03 (296); T2 = 2023-01..2024-09 (427).
- "Book" = Primary short trio (L3-fromopen + RW3 + RW5) replayed on the same engine without caps/latch (ranks bad days, not a level).

## Pre-registrations (pushed before scores were read)
- PREREG.md (89e1c2a77d): 16 configs. W2/PREREG.md (4f14268140): 6 configs, check-informed but fixed before any T2 number; T2 decides. W3/PREREG.md (607084247d): 3 configs.

## Not re-tested (prior failures)
SPY-close gates from midday breadth (breadth_1125 0/12, breadthgate_1127, daytype_1127, compassidx_1126); hedge books of Primary shorts + gated longs (breadth_1125 PYR4, longbook_1127 0/8, idxhedge_1127 0/12, hedgeb_1126); earnings reaction-day intraday (ULT-28..35; earnings blackout); K6 mover list + direction (SECDIR-1130, GAPNEWS); opening drive, rotation longs, buy-the-flush, GEN siblings, WB-TOP30.

## Lanes (25 configs this round)
| Lane | Configs | Result |
|---|---|---|
| B live-seeded: BearDiv B1-B3, mirror long B4-B5, NM1 failed-bounce family B6-B9 | 9 | 0 pass. BearDiv gross +0.09..+0.24R, LIVE-L costs ~0.15R. Mirror longs lose everywhere. NM1 positive on FIT (in-sample) but −0.25R on T2 (t −2.5/−3.5). |
| D+C SQZFLIP: buy at family stop-out after a stop cluster (D1-D3); SPY at trigger (D4-D5) | 5 | 0 pass. D1-D3 −0.18..−0.53R, negative before costs. SPY arms 9/5 trades. Book test: worst-5 days unchanged. |
| A' UVXY-since-09:50 gate | 2 | A1 nothing. A2 (shorts only when UVXY ≥ 0) helps 6/7 shorts CHECK, 7/7 T2, 2/7 FIT; beats random skips on CHECK and T2 for 1/7. FAIL; lead. |
| W2 wider stop / hold to close on the 2 seeds | 6 | BearDiv W1/W2 positive on T2 only; NM1 W3-W6 negative on T2 (t −2.4..−3.3). |
| W3 SQZ2: buy family names whose shorts are still open at trigger | 3 | S1 +0.16 FIT / +0.22 CHECK, one-day (84% / 126% best-day share); T2 one day −0.16. S2/S3 lose OOS. |

Configs: round 25; Pyramid lineage ~435 → ~460; global trial count ~3,135,300. No t above 1.8 tonight.

## Finalist cards (n · avg R LIVE-L (LR8) · day t · w/o best day · best-day share · random pct)
- **B6 NM1-cwt09-g10-vwaploss-short (seed), short.** Gap ≤ −10%, bounce above VWAP before 10:30 fails back below, below open, SMA20 rising; 10:30-15:00, t1s1. FIT 118 (0.69/session) · +0.173 (+0.249) · 1.76 · +0.135 · 34%. CHECK 200 · +0.061 · 0.76 · +0.017 · 73% (`1 day`). T2 99 · −0.253 · −2.53 · pct 20; win 42% vs 56% break-even. Book corr 0.04-0.13; −0.5/−2.4/−3.9R on book's 10 worst days; 14-18% symbol-day overlap. **FAIL.**
- **B7 NM1 gap ≤ −7%.** FIT +0.165 (t 1.51) · CHECK +0.008 · T2 −0.267 (t −3.51, pct 4). Corr 0.29; −14R on worst days. **FAIL.**
- **B8 NM1 gap ≤ −5%, ADV ≥ $20M.** FIT +0.133 · CHECK −0.045 · T2 −0.188 (t −3.2). Corr 0.54; −54R on worst days. **FAIL** (the book's own bet).
- **B9 NM1 window 10:30-12:00.** FIT +0.067 · CHECK +0.063 (`1 day`) · T2 −0.303. **FAIL.**
- **D4 SQZFLIP buy SPY at K10.** 9/9/1 trades. **FAIL** (noise).
- **W3-W6 NM1 0.5-ATR / first-hour-high stop, hold to close.** FIT +0.11..+0.16 · CHECK −0.05..0.00 · T2 −0.14..−0.20 (t −2.4..−3.3). **FAIL.**
- **S1 SQZ2 K10, long.** FIT 447 on 9 days · +0.160 (+0.233) · 0.80 · +0.032 · 84%. CHECK 375 on 9 days · +0.222 · 0.75 · −0.089 · 126%. T2 1 day −0.161. +83R / +116R on book's worst days but 1-2 days. **FAIL** (one-day).
- **W2 BearDiv weak-tape short, wider stop.** First 5-min bar 10:30-12:00 making a new HOD with bearish RSI divergence, rvol_day ≤ 0.47, SPY ≤ −0.25% from open, ADV ≥ $95M, ETB; stop 0.5 ATR, no target, flat 15:55. Configs: 5 BearDiv + 2 re-walks. FIT 157 (0.92/session) · +0.025 (+0.099) · 0.31 · −0.024 · 186% · pct 45. CHECK 378 (1.28/session) · +0.038 (+0.107) · 0.65 · +0.004 · 90% · pct 100. **T2 98 · +0.163 (+0.242) · 1.54 · +0.130 · w/o top-2 +0.105 · 24% · pct 100 · 60% green days.** 1-min re-check +0.032/+0.036/+0.153 (entries 100% matched). By year: 2023 +0.26, 2024 +0.08/+0.20, 2025 −0.05/0.00, 2026 +0.06. Median hold ~290 min. No hedge value (−5.6/−6.5R on book's worst days; corr 0.01-0.15; overlap 3-5%). **Rule tier FAIL; admission-eligible as debatable copy** (backtest not "really bad"; parent live 27 tr avg +0.314, w/o best day +0.224; 2 changes). Parent B1 itself does not confirm its live +0.31R on the bench (−0.023 / +0.001 / +0.050).

## Deployable item (NOT applied)
`deploy/GEN-261021-01-BearDiv-RVolDayle0p47-BarsSinceHODle0-LAM-SPYltm0p25-t1s1-short-PYR4W2.yaml` + `deploy/modules/…-PYR4W2.py` (parent entry rule unchanged; GEOM "hold"; r_atr_frac 0.5). Only via the seat fill or the owner, outside Testing E (parent's account), with ledger + assignments.

## Answers to the consultant
1. B1 not confirmed on the bench. 2. LIVE-L ≈ 2× LR8 on B1 (0.162 vs 0.073R/trade): target exits are 51% of trades (LR8 0.045R on limit fills vs LIVE-L 0.156R live-calibrated) and 65% of trades are $100+ names where LIVE-L's fixed 0.05-0.10R floor doesn't shrink with stop width. Paper journals (LR8) read setups like this ~0.09R/trade better than LIVE-L. 3. W1-W6 check-informed, fixed before any T2 number; all reported; T2 is the only clean window.

## Honest read
Costs remain the binding constraint. Live seeds don't generalize (NM1 −0.25R on unseen data). Squeeze longs hedge the book only on 1-2 extreme days. Longs: 0 of 6 configs positive outside one-day records; the long-side direction source is still missing.

## Next steps (backlog)
1. W2 debatable testing admission if owner/seat-fill agrees; judge only on its own live record (≥ 15 active days, 30 trades). 2. A2 journal-only shadow tag "UVXY since 09:50 ≥ 0" on live shorts (a live gate on proven shorts is rule 26 — ask first). 3. S1 as a live FYI detector; re-test at ≥ 20 trigger days. 4. Rebuild the 1-min cache for 2 years and re-check lane B on 1-min exits.
