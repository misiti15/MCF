# OPTIONS_1206 — options workup: MCF as an indicator for intraday option plays (pre-registration)

*Educational only — not financial advice.* Research and report only: no orders, no trading code, no automation, no
config / ledger / assignment change. Alpaca market data GET only (`data.alpaca.markets`); keys never printed or written.
**Locked block 2024-11-01..2025-02-28 never requested or read** (every fetch path asserts it; daily/minute frames are
filtered before use). Written 2026-12-06 before any score below was computed. Owner request 2026-12-06 (options workup,
mostly intraday, no overnight / earnings exposure, layman's terms).

## Prior results this builds on (read before writing)
- `research/options_1201/` (12-01/02): 44 daily-bar configs + 7,277 intraday configs (8 frozen), **0 pass**. Direction
  09:45-12:00 not predictable (lift ~1.00); size predictable (RVOL, gap) but already priced into options; robust
  mechanics: limit-then-chase entries, 1-2 DTE beats 0 DTE for afternoon holds, 0 DTE only with quick exits,
  09:35-09:45 worst entry window. No historical bid/ask (quotes 404), bars from 2024-01-18 (re-probed 12-06: same).
- Weekend 12-05 (`round5_1205`, `round6_1205`, `remine_1205`, `pockets_1205`, `smallcap_1205`, `top5_1205`): ~57,700
  configs / cells, 0 bench passes; stock setups show ~0 gross edge out of sample. Live (39,288 paper trades, 10-06..12-04):
  LIVE-L −0.229 R/trade, LR8 −0.158.
- `mcf-data-options-watch`: one README commit, no recorded alerts (nothing to score).
- Earnings: `research-data:earnings_cal.parquet` (Nasdaq calendar dates 2019-01..2026-11-09, no times for most rows) exists,
  so earnings days are tagged from it (not only the gap proxy); the gap-and-volume proxy (`research/rework_1205`) is the
  fallback where the calendar has no row. The `_lockedblock` file is never read.

## Data
- **Live**: 10 journal copies (`gh api` tree -> blob), `runs.kind='paper'`, closed trades, timestamps normalised to ET,
  session date = ET entry date, R on LR8 (`mcf.costs.cost_r_lr8`), identical signals across accounts counted once
  (strategy|symbol|date|entry minute). Window 10-06..12-04. Rule changes inside it (ledger): everything in top5_1205's
  list, incl. 12-02 ARENA (one rulebook, −2R per-setup stop, Primary -> Testing H) and 12-03 HALT-SCALE.
- **Option-bar repricing**: Alpaca OPRA 1-minute option bars (trade-based, vwap used as the mid proxy). No historical
  quotes -> spreads from **today's measured snapshot** (12-04 closing quotes via `/v1beta1/options/snapshots`, plus the
  12-02 midday snapshots in `options_1201/intraday/spreads_intraday.csv` as a cross-check).
- **Stock bars**: Alpaca SIP daily (2021-01..2026-12-04, locked block removed) and SPY / QQQ 1-minute (same window).

## Analyses and scoring rules (frozen)

### A1. Signal -> option translation (live window 10-06..12-04 only; intraday only)
Trades: entry 09:50..15:00 ET, exit the same day at or before 15:55, symbol on the liquid list (A2: nearest-weekly ATM
full spread <= 10% of mid). Entry minute = entry_time minute, exit minute = exit_time minute (the setup's own exit).
Signal sets (4): **ALL** (every account, deduped); **H** (Testing H = old Primary account); **TOP20** (the 20 setups of
the 12-05 table in `research/bdi/top20/CONDITIONS.md`); **POS** (setups with >= 30 live trades, LR8 avg R > 0 and avg R
w/o best day > 0 — selected in-sample, labelled as such).
Structures (12) = 4 shapes x 3 expiries:
- shapes: **L50** long call (long signal) / put (short signal) ~0.50 delta; **L70** ~0.70 delta; **DV** debit vertical
  long 0.50 / short 0.30 delta, same expiry; **CV** credit vertical on the signal's adverse side (long signal -> sell a put
  spread, short 0.30 / long 0.15 delta; short signal -> call spread).
- expiries: **0D** (expires that day; only where one exists), **W** (1-7 DTE, nearest to 3), **M** (14-28 DTE, nearest to 21).
Contract choice: strike whose Black-Scholes delta (at that contract's own IV from its last bar in the 10 minutes before
entry) is nearest the target; strike must lie within 3% of the target-delta strike.
Prices: entry = vwap of the first bar in minutes g..g+2; exit = vwap of the first bar in x..x+2; if no exit bar,
Black-Scholes at the contract's entry IV and the underlying exit price (flagged `fb`; results shown with and without).
Costs: pay mid + half the measured full spread on every leg each side (name x DTE bucket x delta bucket, from the snapshot;
names without a row use the class median: ETF / stock by price bucket), x1.0 base and **x1.5 stress (decides)**, plus
$0.05 per contract per side (Alpaca is commission-free; this covers ORF / OCC / TAF with room).
Return measure: long and debit = net P&L / premium paid; credit = net P&L / (width - credit received) (max loss).
**Equal-risk stock comparison**: the same trade's stock R on LR8 (1R = the stop distance = the stock's max planned loss).
Control (not a config): **FLIP** = the same structure in the opposite direction at the same minutes (does the signal's
direction add anything?).
Report per structure x set: n, avg % return on risk, median, win %, avg win, avg loss, worst day (equal-weight day mean),
avg w/o best day, best-day share, day-clustered t, fallback share, FLIP mean and gap.
**Verdict rule (per structure x set):** WORKS only if x1.5-cost mean > 0, avg w/o best day > 0, best-day share < 50%,
day t >= 2.0 and signal mean > FLIP mean. Expectation (disclosed): 0 pass (live window is 44 sessions; prior studies 0/7,321).
Configs: 12 x 4 = **48**.

### A2. Liquidity map (descriptive; no configs)
Snapshot (12-04 close quotes) for every live-traded symbol priced >= $5 with listed options, strikes +-5%, 0-35 DTE:
ATM full spread % of mid by DTE bucket, quote size, contract volume, open interest is not served by the snapshot endpoint
(checked; if absent, said so) -> volume used. Plus 1-minute option-bar activity from A1 (share of minutes with a print for
the chosen contracts). Output: "tradable intraday" list = nearest-weekly ATM spread <= 3% (A-list), 3-6% (B-list),
6-10% (C-list, small size only); everything else "don't". Cross-check the 11 names against the 12-02 midday snapshots
(close-quote spreads are usually wider than midday; the ratio is reported).

### A3. Overnight / news risk (descriptive; no configs)
Universe = live-traded symbols with daily bars, price >= $5. Windows T3 2021-22, T2 2023-01..2024-09, R 2024-10..2026-12-04
(locked block removed). Per name-day: gap = open / prev close - 1, intraday = close / open - 1. Report: share of the daily
variance from the gap, mean |gap| vs mean |intraday|, frequency of |gap| >= 3% / 5% / 10%, worst gaps, and the same on
earnings days (calendar date d or d+1 = the reaction day for BMO/AMC ambiguity) vs other days, ETFs vs stocks.
What an overnight hold of a 0.50-delta weekly would have done on the worst-decile gap days (option P&L approximated
with delta x gap / premium, labelled as approximation).

### A4. 0DTE time-of-day decay and IV behaviour (SPY, QQQ; 2024-02-01..2026-12-04, locked block removed)
Per session: 0DTE ATM straddle (strike nearest the 09:50 SPY/QQQ price) value from bar vwaps at 09:35, 09:50, 10:00,
10:30, 11:00, ..., 15:30, 15:55; median value / 09:50 value. Same for a 1-7 DTE ATM straddle. IV (Black-Scholes, ATM, 1-7
DTE) at 09:35 / 09:50 / 10:30 / 12:00 / 15:00: the morning IV change. Premium buy vs sell outcome (configs, x1.5 costs):
**S1** long 0DTE ATM straddle 09:50 -> 15:55; **S2** short 0DTE iron butterfly (short ATM straddle, long wings at +-1x
the 09:50 straddle price); **S3** short 0DTE iron condor (shorts at +-0.6x, wings at +-1.2x the straddle price), each
held to 15:55; x 2 underlyings = **6 configs**. Max-loss-based return as in A1. By split (T2-opt 2024-02..09, FIT 2024-10
+ 2025-03..09, CHECK 2025-10..2026-12-04).

### A5. What MCF readings carry information (SPY / QQQ)
Readings known at 09:50 (one per family): (a) `c3score.day_type` (gap band 0.30%, drift band 0.20%) — 9 tags;
(b) SPY "flat vs open" at 09:50 (|drift| < 0.10%) vs not; (c) 09:50 drift direction (continuation test);
(d) opening range 09:30-09:50 width / ATR14 tercile (quiet vs active open); (e) |gap| / ATR14 tercile.
Outcomes 09:50 -> 15:55: direction (sign of the return; for (a)/(c): share in the drift's direction), size (|return| and
high-low range / ATR14), and in the option era the S1 / S2 / S3 P&L (does the reading pick condor days vs straddle days?).
Windows: T3, T2, R (stock), option-era splits for S1-S3. **Information rule:** a reading carries information for an outcome
if the effect (difference vs all days) has the same sign in all three stock windows and the pooled day t >= 2.0; for
structure choice, if the S2/S3-minus-S1 difference by reading tercile has the same sign in all option splits.
Cells: (a) 9 tags x 3 outcomes + (b) 2 x 3 + (c) 1 + (d) 3 x 3 + (e) 3 x 3 = 52 cells x 2 underlyings = **104 cells**;
structure-choice cells (d),(e),(b) x 3 structures x 2 = 48. Live tie-in: live trade LR8 R by the session's day-type tag and
by recorded Market Compass state (Compass rows exist only from 11-06; few sessions -> descriptive).

### Totals
48 (A1) + 6 (A4) + 104 + 48 (A5) = **206 configurations / cells**. Cumulative project count noted in the report
(weekend ~57,700 + options_1201 7,321).

## Not done (data limits, declared)
No historical bid/ask, greeks or IV from Alpaca (bars only) -> spreads from current snapshots; no open interest history;
no point-in-time earnings times for most rows; no historical Market Compass before 11-06 for live; SPX / XSP index
options not repriced (SPY/QQQ only). Results are reported once; no re-runs after scoring except disclosed bug fixes.

*Educational only — not financial advice.*
