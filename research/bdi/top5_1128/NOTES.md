Educational only — not financial advice.

# Top-20 conditions + top-5 execution tune, 2026-11-28 (twenty-first run, Saturday weekly): 0 of 99 meet the Testing bar; 6 variants beat their parent

- **Live** numbers are **paper** trades (rule 7), so they are a diagnosis, not evidence. Every row is re-priced on the **LR8 cost basis**
  (`mcf.costs.cost_r_lr8`). **History** numbers are **backtests** on the open two-year history. They use production + time-of-day
  costs, x3 on the extended tier, TRAIN (<= 2025-12) and VALID (2026-01..03, 07..09-15). The locked block
  (2024-11-01..2025-02-28) was **never loaded**. No holdout was scored, because nothing reached the Testing bar.
- **Data:**
  - Live journals of all 10 accounts (`fetch_live.py`): 35,519 closed run-1 trades, 10-06..11-27, with cross-account duplicate signals counted once.
  - Market data by Alpaca market-data GET only.
  - 2-year frames per `research/bdi/1104/DATA.md` (frames to 2026-11-04).
  - The compass backfill file used up to 11-21 is gone. Live "compass at entry" therefore covers only the 15 sessions that have a recorded `mcf-data-compass` row (11-06+). On two years, `compass_2y.py` was rebuilt tonight.
- **Not re-tested (settled by the 11-27/28 exploration night, `origin/explore/2026-11-27` exploration/findings/):**
  - No positive edge per lot after costs (edgehunt.md, metrics.md).
  - The RW3/RW5 1.25x target fails under LIVE-L costs (rw_target.md).
  - The gap-up short switch fails (gapswitch.md).
  - Wide-stop and hold-to-close arms fail (edgehunt.md).

  The usual G01 "stop x1.5" row was therefore dropped for every setup, and G04 "target x1.5" for the RW3 copy. No hold-to-close or gap-up switch row was scored (PLAN.md section 0).
- **Configurations scored: 99**, pre-declared in `PLAN.md` and committed (f5b5b0e938) before any history row was scored. That is 20 one-knob variants x 4 setups + 19 for RW3-RQa. G20 (first signal per symbol-day) equals the parent for the four non-refire setups; G13 (CF) equals the parent for NM-HL-T75 and ULT-07 because CF never binds on them. Both are counted anyway. **Cumulative ~9,680 + 99 = ~9,779.**
- Part A reads are descriptive and tune nothing: 11 dimensions x 20 setups live, plus 7 setups on 2 years.
- **Result: 0 variants meet the Testing bar. No DECISION, no Testing proposal, no Primary change.**
- **Parity:** every parent equals the cached production R (mean |d| <= 0.00005R, 100% within 0.01R).
- **Nothing changed** in config/, mcf/, docs/live/ or the workflows.
- **Backlog:** 11 lines with tag `top5-tune` were appended to `research/backlog.jsonl` (5 grid lines parked, 6 beat-parent lines rework). Copies are in `backlog_proposals.jsonl`.

## Rule changes in effect inside the stats windows (research/ledger.jsonl effective dates)
- **Part A live window, 10-06..11-27:**
  - Earlier changes: the full list in top5_1121/NOTES.md, from 10-28 Primary size, 10-29 -2R latch, 11-12 LR8 + half-day flatten, 11-17 TSZ1, to 11-19 C3 Epoch 1.
  - 11-20: stop rounding, ultimate_1119 admissions, FOOTRACE-EXIT, GY-FOOTRACE, ROT block 2, RETIRE-R3.
  - 11-21: QA cost-basis fix (report only).
  - 11-23: BRAKE-BURST + BRAKE-WATCHDOG act on all accounts, ST7-MOVE (Primary -> On Deck), Remedy-Q Testing copies, PSHADOW, beginner_1120 admissions, Friday review 11-20 moves.
  - 11-27: GYH V1+V3, ROT-B3, the GEN seed.
  - 23+ distinct effective dates in this window (exploration dev_tactics.md, finding 4). Every live window mixes rule regimes. All live R is on one cost basis (LR8). Sizing changes (TSZ1) change $ only.
- **Part B live window, 11-20..11-27** (11-20, 11-23, 11-24, 11-25, 11-27; 11-26 holiday, 11-27 half day):
  - 11-20: stop rounding, ultimate_1119 (ULT-07's first session).
  - 11-23: BRAKE-BURST / watchdog act, Remedy-Q copies (RW3-RQa's first session), ST7-MOVE.
  - 11-27: ROT-B3 (MF3 On Deck -> Live Lab).
- **After the windows:** ETF-STOP50 / AV50 for NM-ETF-late-dip and the Friday review 11-27 moves (11-30).

## Part A - top-20 conditions (live all 20, 2y for 7)
- **Where the rows are:** `research/bdi/top20/CONDITIONS.md` (2026-11-28 block, at the top of the table).
- **Outputs:** `research/bdi/top20/live_*_1128.*` and `hist_bt_*_1128.*`.
- **Scripts:** `conditions_live_1128.py` and `conditions_2y_bt_1128.py`.
- **Top 20** = leaderboard as of 11-27, >= 20 trades, GEN-* out.
- **2y second opinion:** for the 7 setups with a bt_lab1104 list (RW3-FD, RW5-FD, L3-fromopen-FD, NM-MF3-FD, ST7-FD, MF4 base, RW7-FD). These lists are unchanged since 11-04, so the 2y reads repeat earlier weeks except for ST7-FD.
- **New to the top 20:** the NM-RWN3/4/5 and NM-RWR4 shorts (Testing B/D/E), RW5-FD-WB4, ST3-FD, ULT-05-long and CWT14-pdl-p05-R2A-short (Graveyard). Most of them have 1-8 sessions.

**Top "thrives when" findings**
1. **RW3-gapdn-rsi5pop-flowsell-short-FD (Primary): deep gap-downs (gap < -3%: live +0.53R, n 40).**
   - The same as on 11-21 (+0.55R, n 38), so it holds after another week.
   - It struggles when the compass is unconfirmed at entry (-0.21R, n 48, recorded sessions only).
   - The record is now entirely 10-22: 107% of R, -0.007R without that day.
2. **RW5-heat30-...-FD (Primary): ETFs (live +0.46R, n 52).**
   - Stocks hold 92% of the losing R on 76% of the trades.
   - The record is 10-22: 102% of R, -0.002R without that day.
3. **L3-gap-slope-fromopen-FD (Primary): compass UP-confirmed at entry (live +0.44R, n 75).**
   - It struggles with SPY below its open at entry (-0.24R, n 154).
   - **It is now a one-day record** (10-20: 94% of R, +0.005R without that day). On 11-21 it was 39%. The 11-23..11-25 short-basket days (exploration findings/loss_anatomy.md) erased the rest.
   - 2y still shows 14:00+ as its best slice (+0.142R, both splits) and price < $20 as its worst (-0.222R).

**Other reads**
- **One-day records** (>= 50% of total R on one session) cover every positive top-20 setup:
  - NM-RWN5-WB3 (1 session)
  - NM-RWN4 (106%)
  - NM-RWN3 (93%)
  - NM-RWN5 (55%)
  - RW5-FD-WB4 (70%)
  - RW3-FD (107%)
  - NM-RWR4 (104%)
  - RW5-FD (102%)
  - L3-fromopen (94%)
  - CWT14-orl-WB5 (76%)
  - ST3-FD (103%)
  - CWT09-g10 (438%)
  - NM-MF3 (1,212%)

  The other 7 have a negative total. No top-20 record is free of a big day this week.
- **"SPY flat (+/-0.10%) vs its open at 10:00" is again the most common loser cluster.** It holds the largest excess share of losing R for 6 of 20: NM-RWN4, NM-RWR4, L3-fromopen, NM-MF3, MF4 and CWT14-pdl-R2A-short. It is also the worst bucket for RW7-FD (-0.32R, n 264) and for MF3 in Part B.
  - This crosses families, so per the Remedies rule it is a candidate for a *sizing* (not skip) remedy, tested per setup.
  - On two years it is not confirmed. RW7-FD's best 2y slice is SPY flat at entry, and L3-lowdist's 2y best was SPY flat at 10:00 (11-21).
  - It goes on deck for a future pre-registered per-setup sizing study, not as a filter.
- **The unconfirmed compass** is the losing state again for CWT09-g10 (72% of losing R on 38%) and for RW3-FD.
- **Screen-passing skips** (live only, n small, on deck only, none scored as filters): RW3-FD skip compass unconfirmed (+0.092 -> +0.167R, keeps 80% / 96%), RW5-FD skip compass DOWN (83% / 92%), L3-fromopen skip compass DOWN (88% / 100%), CWT14-orl-WB5 skip gap > +3% (90% / 100%), NM-ETF skip gap -3..-1% (81% / 100%).
  - The compass skips rest on 15 recorded sessions only.
  - Under rule 26 none of them can become a live on/off switch.

## Part B - top-5 execution tuning
**Selection** (PLAN.md section 1):
1. MF3-open-flowsell-rsi5hi (38, On Deck -> Live Lab 11-27)
2. RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230 (22, Testing A; first tune)
3. NM-HL-T75-pm-long (9, On Deck)
4. ULT-07-pm-volatile-dip-long (8, Testing A; first tune)
5. ST7-rsi50dn-long-pm-t1s1-FD (8, On Deck; first tune)

**Rotated out:**
- Tuned in the last 3 runs with no setup change since: L3-rsi5hi-FD 364, L3-lowdist-FD 201, NS3V1 172, RW1-FD 89, MF4 60, L3-fromopen-FD 57, NM-AR-AM 40, RW3-FD 35, NM-MF3 26, RW5-FD 25.
- The pdl lineage.
- Setups the harness does not cover: L3-fromopen-FD-WB4 155, ULT-13 22, NM-ETF 20, MF2-FD-WB3 13, ULT-HV1 10, RW6G1-FD-WB3 9.

Below the top two, live counts are tiny (8-9 trades). Those three live reads are anecdotes.

### Live (paper, 11-20..11-27, LR8 R)
| setup | n | win | avg R | w/o best day (share) | avg win / loss | BE win | med MFE / MAE | losers never +0.2R | give-back of losers | where losers cluster |
|---|---|---|---|---|---|---|---|---|---|---|
| MF3 base | 38 | 57.9% | +0.070 | +0.027 (11-24, 67%: `1 day`) | +0.74 / -0.86 | 53.5% | 0.75 / 0.64 | 3 of 16 (7 reached +0.5R) | 1.31R | 11-25 (-2.4R); whole record: SPY flat at 10:00 (-0.41R n 45, 54% of losing R) |
| RW3-RQa | 22 | 27.3% | -0.491 | -0.684 (11-23) | +0.76 / -0.96 | 55.8% | 0.25 / 0.92 | 9 of 16 | 1.18R | 11-24 / 11-25 (16 trades -12.6R, the short-basket days); 10:30-13:00 (19 trades, -0.77R) |
| NM-HL-T75 | 9 | 66.7% | +0.092 | -0.258 (11-25, 256%) | +0.45 / -0.62 | 58.1% | 0.32 / 0.38 | 3 of 3 | 0.72R | 11-20 (2 stops); whole record: SPY above its open at 10:00 (-0.27R n 34, 65% of losing R) |
| ULT-07 | 8 | 37.5% | -0.019 | -0.116 (11-25) | +0.51 / -0.34 | 39.8% | 0.31 / 0.43 | 4 of 5 | 0.50R | 11-20 (-0.9R); SPY below its open at entry (99% of losing R on 5 trades) |
| ST7-FD | 8 | 75.0% | +0.262 | +0.162 (11-25, 46%) | +0.46 / -0.34 | 42.6% | 0.74 / 0.40 | 0 of 2 (both reached +0.5R) | 1.00R | too few losers; whole record: price $20-50 (-0.42R n 14) |

Live vs backtest win% (TRAIN+VALID parent): MF3 57.9 vs 49.5%, RW3-RQa 27.3 vs 49.0%, NM-HL 66.7 vs 66.4%, ULT-07 37.5 vs
57.8%, ST7 75.0 vs 52.5%. RW3-RQa's first week fell on the short-basket days (11-24/11-25). The exploration
loss_anatomy finding covers it: one broad move stops a short basket together, and the 12:30 cut-off does not help.

### History (backtest parents, TRAIN+VALID)
| setup | n | win / BE | exp | TRAIN / VALID | up / down sessions | w/o best day | beat parent | best variant (d R; t) | its TRAIN / VALID |
|---|---|---|---|---|---|---|---|---|---|
| MF3 base | 3,416 | 49.5 / 54.5% | -0.094 | -0.124 / -0.027 | -0.23 / +0.09 | -0.099 | 3 | G13 CF +0.091 (5.31) | -0.051 / **+0.056** |
| RW3-RQa | 2,911 | 49.0 / 52.6% | -0.066 | -0.093 / -0.013 | -0.22 / +0.08 | -0.071 | 3 | G13 CF +0.045 (3.89) | -0.063 / **+0.026** |
| NM-HL-T75 | 1,484 | 66.4 / 64.0% | **+0.030** | **+0.052** / -0.003 | +0.04 / +0.02 | +0.019 | 0 | G19 ADV x1.2 +0.014 (2.32) | +0.062 / +0.016 |
| ULT-07 | 1,519 | 57.8 / 64.9% | -0.092 | -0.223 / +0.042 | -0.01 / -0.12 | -0.101 | 0 | G11 < 14:30 +0.073 (1.66) | -0.098 / +0.082 |
| ST7-FD | 741 | 52.5 / 51.4% | +0.019 | -0.062 / **+0.100** | +0.19 / -0.10 | +0.006 | 0 | G13 CF +0.047 (1.64) | -0.018 / +0.136 |

- **The 6 that beat the parent:**
  - MF3: G13 CF (d +0.091R, t 5.31), G16 SPY side (+0.112R, t 2.99) and G14 skip < $20 (+0.008R, t 2.71).
  - RW3-RQa: G13 CF (+0.045R, t 3.89), G14 (+0.014R, t 3.53) and G16 (+0.058R TRAIN / +0.037R VALID, t 2.48).
  - None meets the Testing bar. Every one still loses in TRAIN and in up sessions (-0.17..-0.33R), and its TRAIN+VALID t is far below BAR90 (4.72).
  - G16 strangles (keeps 33% / 46% of trades). MF3's G13 keeps 64% of trades, under the 70% screen. RW3-RQa's G13 passes the screen (78% / 100%).
- **Remedies rule, per setup:**
  - **G13 CF:** 3 improve (MF3 +0.091, ST7 +0.047, RW3-RQa +0.045R per parent signal), 2 unchanged (NM-HL and ULT-07: CF never binds), 0 worse.
  - **G14 skip < $20:** 4 improve (+0.001..+0.019R), 1 flat (ULT-07 -0.0004R), 0 worse.
  - CF is the best knob again, now on 2 of 5 here (3 of 5 on 11-21). It works where the stop is small next to price-based costs, and it does not turn a losing short positive.
- **MF3 base:** a down-tape short like MF4 (top5_1121), with up sessions -0.23R and every variant negative in TRAIN.
  - 562 of its 1,726 2y losers reached +0.5R first, so give-back is the failure mode.
  - The half-off + break-even row (G05) recovers only +0.016R (t 1.13). The 12:00 clock exit (G08) recovers +0.026R (t 1.36). Neither clears the bar.
- **RW3-RQa:** the parent RW3 family's 2y picture is unchanged (see top5_1110, rw_target 11-27). The time-stop rows (G06/G07, +0.02R, t 1.5) are the best exit knobs, and they fall short.
- **NM-HL-T75:** the only parent positive in TRAIN, but VALID is flat (-0.003R) and t 1.08. G19 (ADV >= $150M) is positive on both splits (+0.062 / +0.016R) but t 2.32 < 2.45: it misses the setup bar.
  - Live, it struggles with SPY above its open. The pre-declared loser skip (G21) is d -0.006R, t -0.45 on 2y, so live and 2y disagree.
- **ULT-07:** the TRAIN -0.223 / VALID +0.042 sign split dominates. Every filter that helps TRAIN (first 5, SPY side, compass skip, < 14:30, +0.17..+0.20R) loses in VALID.
- **ST7-FD:** the parent is VALID-led (+0.100R) and loses in TRAIN and in down sessions. No knob beats it.
  - The live loser pattern (skip price $20-50, G21) is d -0.010R on 2y, so it is not an opportunity.
- Tighter stop (G02) is the worst knob on 2 of 5 again (MF3 d -0.058R, RW3-RQa -0.036R), as on 11-21.
- **Bars:** per setup 2.45 (2.43 for RW3-RQa); study-wide 3.03 (N 99); BAR90 4.11-4.72 on lineage N.

## Today's win (charter)
- RW3-FD's "deep gap-down" condition held for a second week on new trades: +0.53R (n 40) vs +0.55R (n 38).
- CF was confirmed once more as a per-setup execution lever that hurts no setup it touches (0 of 5 worse).
- The "SPY flat at 10:00" loser cluster now spans 6 of the top 20 plus MF3. It goes on deck for a pre-registered per-setup sizing study.

## Owner inbox
Two FYI lines were appended to `research/owner_inbox/2026-11-28.md` (`inbox_lines.md`). No DECISION.

## Files
- **Pre-declaration:** `PLAN.md`.
- **Live:** `fetch_live.py`, `live_rank.py`, `live_rank.csv`, `live_top5.csv`, `live_top5_detail.txt`.
- **History scan:** `build_cache.py`, `scan_1128.py`.
- **Scoring:** `report_1128.py`, `results.csv`, `summary.json`, `hist_parent_detail.txt`.
- **Backlog:** `make_proposals.py`, `backlog_proposals.jsonl`.
- **Part A:** scripts and outputs in `research/bdi/top20/`.
- **Scratch:** /dev/shm/t28 (journals, bars, signal cache, compass, simulated trades) was deleted after the run.
