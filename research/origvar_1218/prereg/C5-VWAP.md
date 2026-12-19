# C5-VWAP pre-registration (F1218 swarm, written 2026-12-19 ~02:35 UTC BEFORE any variant was scored)

*Educational only - not financial advice. Research only: nothing here changes a setup, exit, config or account.*

Cluster: VWAP loss / reclaim / failed reclaim. Sources re-read: docs/RESEARCH.md #5 (VWAP trend, Zarattini & Aziz 2023:
costs dominate), #8 (VWAP-band fade / reclaim: blog stats, negative skew), section 5 "VWAP loss / reclaim" (MarcoFlow
recurring best rule 11-12 ET; "short-side VWAP loss mirror"); research/SETUP_SCREEN.md (vwap_reclaim -0.172,
vwap_pullback -0.017, vwap_reversion -0.267: all fail after costs); research/owner1008 NS3 / NS4; research/bdi/cwt/live
CWT09 / CWT04 / CWT13 (cwt_live_lib.a7); research/workbench/CWT09-gapdn-vwaploss-g10-short (DIAGNOSIS + RESULTS: 54
copies already tried - gap size, ADV, ETFs, window end, VWAP-loss depth, below-open (WB1), first-hour close (WB2), BE /
targets; WB4 = WB1+WB2+ADV20M PASSED the workbench but is live n 21 -0.232); research/swarm1017 NM1; research/
ultimate_1119 ULT-09 (PLAN.md: "fading gap-ups ... proven not to work" -> no gap-up VWAP-loss short is built here).

Live parents (data/live_records.json, LR8, all accounts, 12-18):
- CWT09-gapdn-vwaploss-g10-short (top-10 parent): n 47, +0.108, w/o best day -0.043, share 1.35.
- NM1-cwt09-g10-vwaploss-short: n 16, +0.337, w/o best day +0.276, share 0.28, day t 1.74 = PROMISING (low reps).
- Not used as parents (losing / not promising): NS3*, NS3V1, NS4*, ULT-09, CWT13*, CWT09-g5*, CWT09 lower-half, WB4,
  CWT04. Retail VWAP reclaim / reversion lines are not derived from (screen: all lose).

Key evidence that shapes the grid (not re-fitted): the workbench 2-year test of the CWT09 family splits up / flat / down
SPY days at -0.274 / +0.204 / +0.380 (WB4) and -0.362 / +0.268 / +0.250 (parent): the VWAP-loss short loses on up
tapes. The parent's live losers are squeezes back to the first-hour high (CIFR) and "VWAP losses" inside recoveries
(SOXS, HPQ). 89% of live signals are blocked by borrow (non-ETB): reps are the binding problem for NM1.

## Engine (fixed, unchanged)
2-year backtest (top-10 benchmark engine, LR8 + 1.2 bp borrow, testing book) via the shared driver
f1218/data/engine/run_bench.py: sig1 (T1 default months 2024-10, 2025-03..2026-10; FIT = 2024-10 + 2025-03..09, CHECK =
2025-10..2026-10), walk1, t2 (2023-01-03..2024-09-13, 472 names), score. Locked block 2024-11-01..2025-02-28 never read.
No new simulator. Verdict = run_bench's PLAN.md tier rule (fixed thresholds) + the CLAUDE.md admission rule.
Known engine limitation (same for parent and copies): the T1 lab frame starts at the 09:50 bar, so a7's "a bar high above
VWAP 09:35-10:30" is seen only on the 09:50-10:30 bars in T1 (live sees 09:35 on).

## Common
- Entries at bar close >= 10:30 (A/D/E/REF, as the parents) or >= 10:35 / 11:00 (B, C); <= 15:00; flat 15:55 (engine).
- First qualifying bar per symbol-session (lab default, refire off, as the parents). Shorts: ETB >= 90% (testing book).
- "SPY since 09:50" = SPY's % change from its 09:50 bar close (owner anchor 2026-11-14); missing -> no signal.
- R = 0.25 x daily ATR for t1s1 / hold; structural "S" = a7_stop (09:30/09:50-10:30 high) as the CWT09 parent.

## Variants and grid (configs counted)
A  NMW - Workbench copies of PROMISING parent NM1-cwt09-g10-vwaploss-short (a7 gap <= -10 trig 1, fromOpen < 0,
   sma20 slope > 0, t1s1, 10:30-15:00, ADV $1M). Mechanism unchanged: gap-down name that bounced above VWAP and closes
   back below it after 10:30 while under its open = sellers back in control, continuation.
   A0 REF NM1 as live (reference, counted) .................................................. 1 config
   A1 change 1: gap <= -7% instead of -10% (more reps: the binding problem; same mechanism) ..... 1 config
   A2 change 1: up-tape guard, skip when SPY since 09:50 > +0.30% (family loses on up days, 2-year evidence) 1 config
   A3 A1 + A2 (2 changes) .................................................................... 1 config
D  NMW-S - NM1 copy, 1 change: exit t1s1 -> the CWT09 structural stop (first-hour high, no target, hold to 15:55),
   i.e. the top-10 parent's exit on NM1's signal ............................................... 1 config
E  CWV - Workbench copies of top-10 parent CWT09-gapdn-vwaploss-g10-short: keep the parent's signal bar only when the
   VWAP-loss bar comes on volume (volumeRatio >= 1.5): institutional selling confirms the benchmark loss.
   E1 change 1 (volume), parent exit (structural) ............................................... 1 config
   E2 volume + exit t1s1 (2 changes) ............................................................ 1 config
REF CWT09-gapdn-vwaploss-g10-short as live (structural, ADV $1M, 10:30-15:00), reference ......... 1 config
B  VWL-lunch-short - fresh angle on RESEARCH section 5 (MarcoFlow best rule 11-12 ET, short-side VWAP-loss mirror),
   parent null. Rule: house intake (px >= $10, |gap| < 20%, LR8 stop-out cost_r <= 0.10), ADV20 >= $20M, no leveraged /
   inverse funds; gap <= -G; the name held >= 3 consecutive 5-min closes above VWAP earlier in the session (a real
   reclaim, not a wick - unlike NS3 / ULT-09); now the close crosses back below VWAP; fromOpen < 0; SPY since 09:50
   <= +0.30%; t1s1. Mechanism: the reclaim attempt by dip buyers failed at the institutional benchmark; trapped longs
   supply continuation. Grid: G {3, 5} x window {11:00-12:30, 10:30-14:00} ..................... 4 configs
C  VWS-squeeze-long - LONG mirror of the gap-down VWAP-loss line (up-day coverage), parent null. Rule: price >= $5,
   ADV20 >= $5M, no leveraged / inverse funds; gap <= -G; the a7 VWAP-loss trigger already fired earlier this session
   (sellers tried after 10:30); now a close above the first-hour high (max high of bars closing <= 10:30); SPY since
   09:50 >= 0; window 10:35-14:00. Mechanism: shorts who sold the VWAP loss are trapped once price clears the
   first-hour high (their structural stop) - forced covering + overnight->intraday reversal (Lou-Polk-Skouras); this is
   exactly where the parent family's losers come from. Grid: G {5, 10} x exit {t1s1, hold} ....... 4 configs

TOTAL = 4 + 1 + 2 + 1 + 4 + 4 = 16 configs (<= 24). No re-tuning after scoring; no extra configs.

## Random-entry controls (not configs; deterministic hash sampling of rows, same window / intake / geometry)
CTL-S-t1s1 (short, gap <= -3, ADV $1M, 10:30-15:00, t1s1), CTL-S-S (short, gap <= -10, structural a7_stop, rows below
the first-hour high), CTL-B-t1s1 (B's intake, gap <= -3, 10:30-14:00), CTL-L-t1s1 / CTL-L-hold (long, gap <= -5, price
>= $5, ADV $5M, no lev, 10:35-14:00). Comparison: each variant trade drawn against control trades at the same bar time
(nearest) and gap <= the variant's G, 50 draws, same split (fit / check / T2) -> excess avg R.

## Pass bar
- Tier per run_bench (PLAN.md thresholds, fixed 11-19) on the testing book.
- ADMISSION (CLAUDE.md 11-19): TIER A, or TIER B "debatable / derived from <parent>" (not REALLY BAD) with a promising
  parent (A*, D -> NM1; E*, REF -> CWT09-g10, a top-10 setup). B and C (parent null) are admissible only at TIER A.
- Additionally reported (not a gate): excess vs random control, avg R w/o best day, best-day share, day t, SPY up / flat
  / down split, TRAIN (fit) / VALID (check) halves. A finalist whose excess vs random is <= 0 on both T1 combined and T2
  is flagged "no edge over random" in the report.
