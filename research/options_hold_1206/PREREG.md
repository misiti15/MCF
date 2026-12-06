# OPTIONS_HOLD_1206 — expiry chooser for a move expected within 1-4 days (pre-registration)

*Educational only — not financial advice.* Research and report only: no orders, no trading code, no automation, no
config / ledger / assignment change. Alpaca market data GET only (`data.alpaca.markets`); keys from the environment,
never printed or written. **Locked block 2024-11-01..2025-02-28 never requested or read**: every fetch path asserts it
(`idlib.assert_open`), and entry days are chosen so the whole fetch range (entry day .. entry + 7 calendar days) is
outside it. Written 2026-12-06 before any score was computed.

## Owner request (2026-12-06, re-run with corrected intent)
Most of the move should happen the same day, but the option may be held 1-4 nights. Question: for a move of size X
expected within H trading days, which expiry gives the best after-cost return on premium, and what is the LONGEST expiry
that still makes sense given decay and costs? This is a buyer's planning tool, NOT a test of MCF signal edge (that was
answered in `research/options_1206`: no edge).

## Builds on
`research/options_1206` (cost model, option-bar loader `idlib.py`, A/B liquidity lists, overnight/earnings findings)
and `research/options_1201` (no historical bid/ask; option bars from 2024-01-18).

## Universe
- Index ETFs: SPY QQQ IWM.
- A-list stocks: ARM SPCX BE XOM NBIS MSTR SKHY IBIT SNDK.
- B-list stocks: NVDA AMD AVGO GOOG NFLX PLTR ORCL PANW CRWD SMCI APP MRNA V JPM INTC TGT HOOD IREN MARA TLT USO.
  (TLT/USO/IBIT are ETFs/ETPs but stay in the list the 12-04 snapshot put them in.) Names without option history on a
  sampled day simply have no rows that day.

## Sample (real Alpaca OPRA 1-minute option bars = "2-year history, option-bar repricing")
- Entry days: every 4th trading day (weekday rotation) in 2024-01-18..2024-10-24 and 2025-03-03..2026-11-27
  (so the 7-calendar-day fetch window never touches the lock or runs past 2026-12-04).
- Entry: the option bar nearest 10:00 ET within 09:45-10:15 (vwap = mid proxy); underlying = SIP 1-minute close at that minute.
- Exits: the option bar nearest 15:55 within 15:30-15:59 on trading day k = 0,1,2,3,4 after entry (H = k).
  Also the bar nearest 09:40 (09:31-09:50) on day 1 for the overnight-gap view. Missing exit bar -> Black-Scholes at
  the entry IV, flagged (`fb`); results are also shown on traded exits only.
- Expiry grid (target DTE, calendar days): 0,1,2,3,5,7,10,14,21,30,45,60. Cell T uses the nearest LISTED expiry with
  DTE in [T, next target) ([60,75) for 60). If none is listed that day, the cell is empty that day (so 0-3 DTE cells for
  Friday-weekly stocks only fill on some weekdays: disclosed). Expiry must be >= the exit day.
- Delta: 0.30 / 0.50 / 0.70 (calls and puts; strike chosen by Black-Scholes delta at each contract's own IV, within
  ±0.08 of target). 0.30 is information only (no sweet-spot verdicts).
- Earnings: windows containing an earnings reaction day (`research-data:earnings_cal.parquet`, calendar date or next
  session; calendar ends 2026-11-09) are EXCLUDED from the main grid and reported separately.

## Moves (empirical buckets of the realized favourable move, in ATR14 = 14-day average true range before entry)
Favourable = up for calls, down for puts. Move = (S_exit - S_entry) / ATR14 x direction.
- no move: |m| < 0.25; +0.5: [0.25, 0.75); +1: [0.75, 1.5); +2: [1.5, 2.5); +3: [2.5, 3.5]; wrong-way 1 ATR: [-1.5, -0.75].
- Timing split for H >= 1: "early" = the day-0 (15:55) move is already in the same bucket as the exit move (move on day 1,
  then held); "late" = |day H-1 move| < 0.5 ATR and the exit move in the bucket (move arrived on the last day).
- Weekend flag: calendar days held > trading days held (e.g. Friday entry, H=1 pays 3 calendar days).

## Costs (same as options_1206)
Base: half of the measured full spread x 1.5 per side + $0.05 per contract per side. Tight: half-spread x 1.0 + fee.
Spreads: Friday 2026-12-04 closing-quote snapshot (`/v1beta1/options/snapshots`, fetched 12-06), by name x DTE bucket
(0, 1-2, 3-7, 8-14, 15-30, 31-75) x delta bucket (0.3/0.5/0.7); missing -> the group median for that bucket.

## Measures per cell (group x H x DTE x delta x move bucket)
n, median and mean after-cost return on premium (tight shown too), pre-cost return; decay = pre-cost no-move return;
leverage = OLS slope of pre-cost return on favourable stock move % (|m| <= 2 ATR); round-trip cost % of premium;
break-even move (ATR and %) = first zero crossing of the binned (0.25 ATR) median after-cost return; efficiency =
median return / best expiry's median for the same window x move.

## Verdict rules (fixed now)
- SWEET SPOT = expiry with the highest median after-cost return for (group, H, move, delta), cells with n >= 30 only
  (n 15-29 shown as "thin"; < 15 -> model only, labelled).
- LONGEST SENSIBLE EXPIRY = longest expiry with median after-cost return >= 80% of the best (also 70% / 90% variants)
  AND pre-cost no-move decay over H <= 15% of premium. If the best return is <= 0: "no expiry pays; least-bad = X".
- ADVANTAGE TO HOLD OUT: per expiry, return when the move comes day 1 and is sold day 1 (H=0) vs the move slipping to
  day N (late split, H=N); and the no-move cost of holding to day N.
- Overnight: gap / ATR distribution for A/B names (daily SIP bars, 2024-01..2026-12-04 minus lock), earnings vs normal;
  option loss % of premium from day-0 15:55 to day-1 09:40 when the gap is adverse 0.75-1.5 ATR, by DTE (real bars).

## Model cross-check (labelled "model", never mixed with real-bar numbers)
Black-Scholes, each name's ATM IV term structure from the 12-04 snapshot, ATR% = median ATR14/price over the last
60 sessions, entry Monday 10:00 (no weekend) and a Friday variant, deterministic moves, same costs. Agreement with real
cells reported where both exist (median absolute gap in return points).

## Counting
Primary cells = 3 groups x 5 windows x 12 expiries x 3 deltas x 6 move buckets, valid only where expiry can reach the
exit (count reported after scoring), plus the same grid as model cells, plus timing splits and the overnight table.
Descriptive planning study: no pass / fail; it adds its cell count to the running total.

## Amendment A1 (2026-12-06, after a 99-name-day plumbing test, BEFORE any score)
- Entry days: every **2nd** trading day (still rotating weekdays) instead of every 4th, for thicker +2/+3 ATR cells.
- First entry day 2024-01-19: Alpaca's option minute bars start mid-session on 2024-01-18.
- Exit bar window widened to **14:30-15:59** (nearest to 15:55 wins; the exit minute is stored and the move is measured
  to the underlying at that same minute) because the test showed 30-45% BS fallbacks for 30-60 DTE exits with 15:30-15:59.
- 0 DTE spreads: Friday-close snapshots have no live 0 DTE contracts; the 1-2 DTE bucket spread is used for 0 DTE (disclosed).
