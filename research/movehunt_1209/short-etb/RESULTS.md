# Move Hunt swarm - SHORT-SIDE BIG MOVES IN EASY-TO-BORROW NAMES + VOLATILITY: results

*Educational only - not financial advice.* Pre-registered in PREREG.md (same folder) before scoring. Engine for every money
number: **2-year screen** (E2 lab frames, 5-min bars, mcf.research.gates.lab_trades; entry at decision-bar close; lab
exits t1s1 / t05s1 / t1s05 in 0.25 x daily ATR; flat 15:55; LR8-basis production costs with time-of-day multiplier; one
trade per symbol-day; cap 10 entries/day per config). Locked block 2024-11-01..2025-02-28 never read. Splits: FIT 149
sessions, VALIDATE 294 (never used to choose), LIVE_OOS 23 (2026-11-02..12-03; frames end 12-03). Live capture check
uses the **Live** Move Hunt catalogue (pack live_capture.csv, primary_set) 11-02..12-03 (1,050 moves, 525 short).
No rule/config change in the ledger is relevant: this is a screen on lab frames, not live setup records.
**Configurations tried: 48 (4 setups x 12) + 0 extra.** The baselines (2 random runs) are not configs.

## C3-MECH easy-to-borrow universe flag (built)
`etb_universe.csv`: 6,003 symbols; etb_ok = ETB in >= 90% of live snapshots AND >= 10 snapshots -> 3,557 symbols
(3,659 pass the rate alone). Every short here trades only etb_ok names. NOT point-in-time (snapshots 10-07..12-09):
optimistic for 2024-25. Finding: the only liquid vol ETPs (VXX, UVXY; UVIX) are NOT easy to borrow (10% / 16% / 0% of
snapshots), so a vol-ETP short is not tradable -> vol ETPs are used only as a day gate (SE-4).

## Two baselines (important)
The harness RANDOM (same symbol-days, random bar anywhere in the window) has LOOK-AHEAD when the trigger fires late:
the symbol-day was chosen because it fell later, so a random EARLIER bar catches that fall. It came out positive for
most configs (e.g. SE-1 G3 VALIDATE +0.160). The fair baseline is **POST-TRIGGER RANDOM** (random bar at/after the
trigger bar, same symbol-day; random_post.csv.gz). Both are reported. Reading: the setups pick names that DO fall
(precision 2-5x base), but the confirmation bar mostly enters after much of the fall.

## Per-setup finalists (finalist = best FIT avg R among its 12 configs, picked on FIT only)
Base rate = share of the universe's symbol-days that are a top-25 short mover (h90 or rest-of-day): tradable & ETB
FIT 3.53% / VALIDATE 3.11% / LIVE_OOS 2.83%. Capture = share of ALL liquid top-25 short movers (h90 or rod) the setup
enters before the move's extreme; [..] = share of the tradable & ETB top-25 short movers.

| | SE-1 GAPFAIL | SE-2 DIST2 | SE-3 MOMUNWIND | SE-4 VOLSHOCK |
|---|---|---|---|---|
| finalist | G3.0, tradable, t1s1, 09:50-12:00 | V1.5, E13:00, t1s05 | K0.5, E13:00, t1s05 | V2.0, E13:00, t05s1 |
| FIT n / avg R | 180 / -0.091 | 388 / -0.086 | 538 / -0.068 | 410 / +0.025 |
| FIT w/o best / share / w/o top2 / day t | -0.124 / n/a (total<0) / -0.155 / -2.25 | -0.101 / n/a / -0.114 / -1.27 | -0.087 / n/a / -0.105 / -1.09 | +0.013 / 48% / +0.001 / 0.35 |
| VALIDATE n / avg R | 778 / -0.039 | 1,059 / -0.018 | 1,349 / -0.113 | 680 / -0.113 |
| VALIDATE w/o best / share / w/o top2 / day t | -0.053 / n/a / -0.064 / -2.80 | -0.026 / n/a / -0.033 / -1.55 | -0.121 / n/a / -0.128 / -3.34 | -0.122 / n/a / -0.131 / -2.08 |
| LIVE_OOS n (sess) / avg R | 67 (13) / -0.283 | 66 (17) / +0.289 | 55 (6) / -0.321 | 100 (10) / +0.098 |
| LIVE_OOS w/o best / share / w/o top2 / day t | -0.434 / n/a / -0.486 / -0.18 | +0.194 / 43% / +0.059 / 0.51 | -0.430 / n/a / -0.470 / -2.25 | +0.056 / 49% / +0.004 / 0.80 |
| FIT+VAL combined avg R / w/o best / day t | -0.049 / -0.060 / -3.58 | -0.036 / -0.042 / -2.00 | -0.100 / -0.106 / -3.35 | -0.061 / -0.066 / -1.42 |
| RANDOM (harness) FIT / VAL / LIVE | +0.144 / +0.160 / -0.094 | -0.077 / -0.053 / -0.043 | -0.025 / +0.019 / -0.163 | +0.071 / +0.086 / -0.133 |
| POST-TRIGGER RANDOM FIT / VAL / LIVE | +0.012 / -0.013 / -0.214 | -0.118 / -0.057 / -0.061 | -0.090 / -0.040 / -0.217 | -0.116 / -0.069 / -0.064 |
| precision FIT / VAL / LIVE (lift) | 16.7% / 13.4% / 9.0% (4.7x / 4.3x / 3.2x) | 6.4 / 5.7 / 6.1% (1.8x / 1.8x / 2.1x) | 10.8 / 10.1 / 7.3% (3.1x / 3.2x / 2.6x) | 8.5 / 8.1 / 7.0% (2.4x / 2.6x / 2.5x) |
| capture FIT / VAL / LIVE_OOS | 0.55% / 1.02% / 0.76% [0.82 / 1.45 / 1.16%] | 0.51 / 0.61 / 0.51% [0.76 / 0.86 / 0.78%] | 1.08 / 1.30 / 0.51% [1.61 / 1.85 / 0.78%] | 0.71 / 0.52 / 0.88% [1.06 / 0.74 / 1.36%] |
| Live catalogue: moves entered / NEW (not caught live) | 4 / 3 (GRAL 11-02, LQDA + TPL 11-23) | 4 / 4 (UNH 11-18, CI + UNH 11-19, UTHR 12-01) | 3 / 3 | 10 / 8 |
| Live capture lift (pp of all 1,050 moves; base 5.52%) | +0.29 | +0.38 | +0.29 | +0.76 |
| uncapped / capped trades (all splits) | 1,409 / 1,025 | 2,010 / 1,513 | 7,767 / 1,942 | 18,567 / 1,190 |
| Move-hunt PASS bar | FAIL (VAL avg < 0) | FAIL (lift 1.8x < 3x; VAL < 0) | FAIL | FAIL |
| Top-10 standard, T1 analogue (T2 n/a) | not met | **MET-T1** (comb -0.036 >= -0.038; VAL -0.018 >= -0.046; w/o best -0.042 / -0.026 ok) | not met | not met |
| Verdict | **REALLY BAD** (FIT and VAL both < -0.03; T2 missing -> fallback leg) | **DEBATABLE** (meets the T1 analogue only; no T2; not derived from a top-10 parent) | **REALLY BAD** (FIT and VAL < -0.03; VAL t -3.34) | **DEBATABLE** (not really bad: FIT +0.025; but VAL -0.113, t -2.08, below both randoms -> mechanism falsified on VALIDATE) |

Union of the 4 finalists: capture of all top-25 short movers FIT 2.5% / VAL 3.3% / LIVE_OOS 2.7% (tradable & ETB
subset 3.8 / 4.6 / 4.1%); Live catalogue lift +17 new catches = **+1.62 pp** (5.52% -> 7.14%) on 11-02..12-03.
Finalists overlap each other <= 12% of symbol-days. Overlap with the open-drive swarm's short configs (any OD short):
SE-1 38%, SE-2 23%, SE-3 54%, SE-4 49%.

## All 48 configs (avg R after costs; FIT / VALIDATE / LIVE_OOS; full table incl. n, w/o best day, day t, precision,
capture, both randoms: grid.csv)
- SE-1 (12): FIT -0.091..-0.178 (12/12 < 0); VAL -0.017..-0.083 (12/12 < 0); LIVE -0.045..-0.283.
- SE-2 (12): FIT -0.086..-0.208 (12/12 < 0); VAL -0.027..+0.056 (6/12 > 0); LIVE +0.065..+0.395 (12/12 > 0, n 15-66).
- SE-3 (12): FIT -0.068..-0.194; VAL -0.087..-0.182 (12/12 < 0); LIVE -0.215..-0.646.
- SE-4 (12): FIT -0.148..+0.025 (3/12 > 0); VAL -0.139..+0.031 (1/12 > 0); LIVE +0.017..+0.098.

## Day-type check (SPY from open at 15:00: down < -0.5% / quiet / up > +0.5%; hindsight label, NOT knowable at entry)
Every finalist is a market-beta short: positive only on SPY-down days, e.g. SE-2 VALIDATE down +0.121 (233) / quiet
-0.056 (609) / up -0.060 (217); SE-4 VALIDATE down +0.023 / quiet -0.208 / up -0.506; SE-1 VALIDATE down +0.180 / quiet
-0.074 / up -0.230. Same failure mode as R01 (shorts win only on down sessions). SE-4's own day gate (VXX up >= 2%,
SPY <= -0.3% at the bar) did not identify down days well enough out of sample.

## Reading
1. **Who falls is findable; when to be in is not (in this engine).** Precision lift 2-4.7x (SE-1 13-17% of its picks
   are top-25 short movers vs ~3% base), but the confirmation bar (prior close lost, PDL lost, new LOD) arrives after
   much of the move; post-trigger random entries do about as well or better than the trigger in 3 of 4 setups.
2. **Capture stays tiny:** each setup reaches 0.5-1.3% of the day's top-25 short movers; all four together 2.5-3.3%.
   The 10/day cap binds hard for SE-3 / SE-4 (uncapped 7,767 / 18,567 trades: they fire on whole baskets on a few days).
3. **SE-2 DIST2 is the only keeper-grade result:** VALIDATE -0.018 (beats post-trigger random by +0.039), meets the T1
   analogue of the top-10 standard, LIVE_OOS +0.289 (66 trades / 17 sessions, t 0.51, best day 43%, w/o top-2 +0.059) -
   but FIT was -0.086 (12/12 FIT configs negative), lift is only 1.8x, and the edge is concentrated on SPY-down days.
   It is a weak move-hunter (not a big-move catcher). DEBATABLE; it is not derived from a top-10 parent, so the
   admission rule does not cover it on the "derived" leg.
4. **SE-1 and SE-3 are REALLY BAD** by the pre-registered line; SE-4's vol-shock gate is falsified on VALIDATE.
5. Not testable here: late-day breakdowns (frames end 15:00), 09:35-09:45 decisions, point-in-time borrow, news.
Educational only - not financial advice.
