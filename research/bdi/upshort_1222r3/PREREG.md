# upshort_1222r3 — pre-registration, round 3: the hedge pair (written and pushed BEFORE any pair is scored)

*Educational only — not financial advice. Research only (Tuesday 2026-12-22): no config, setup, exit, ledger or account
change, no PR, no owner message. Anything that passes becomes an after-hours Testing suggestion for the owner.*

## Owner approval
**Owner override 2026-12-22, research only, no promotion implied.** The owner said "Try the hedge pair" in chat at about
10:35 ET. That lifts the rule 26 guardrail item "hedge promotions" for THIS research only. It approves no promotion,
no live hedge and no engine change.

## Why
Rounds 1–2 (research/bdi/upshort_1222, upshort_1222r2; 38 configs) found one repeatable stock-specific short signal:
the prior-day news drop. It beats a same-minute random short by +0.03..+0.05R on every day type (A3: excess +0.052,
t 2.52) but stays negative in absolute terms (−0.03R; −0.15R on SPY-up days) because a short starts in the market's
up-drift hole. The edge is relative (market-neutral). Round 3 tries to capture it by pairing each short with a long in
the stock's own sector ETF (or SPY), so the market / sector move cancels and the stock-specific excess is what is left.

## Engine (round 2's, unchanged for the short leg; label **2-year screen**, GLOSSARY)
Lab 5-minute frames via `research.history2y.lib.load_month`; locked block 2024-11-01..2025-02-28 never loaded (asserted).
Universe adv20 >= $95M, price >= $5, easy-to-borrow common stocks (round-1 ETF-name filter). First qualifying bar per
symbol-day, entry at that bar's close. FIT = 2024-10 + 2025-03..2025-09; CHECK = 2025-10..2026-12 (same as round 2).
Day type = SPY 09:50 -> close: UP > +0.3%, DOWN < −0.3%, else FLAT — reporting only, never inside a rule.
Sector map = round 2's `sector_map.csv` (price-only, fit 2023-10-02..2024-09-30), unchanged.

### Short legs (P1; unchanged rules from rounds 1–2, all exit t05s1 = 0.5R target / 1R stop / else 15:55)
Common H3 base: prior session close-to-close <= Z, prior-session volume >= 2 x its 20-day average, bar 10:00-13:00,
rs = fromOpen − SPY fromOpen <= 0.
- **H3-7** (round-1 H3, prior <= −7%): base with Z = −7%, plus vwapDistPct < 0 and rsi5 >= 60.
- **A1-ORB-7** (round-2 A1 finalist): base with Z = −7%, plus opening-range-low break (previous bar close >= ORL
  09:30-09:50 low, this bar close < ORL).
- **A3-5** (round-2 A3 finalist): H3 with Z = −4% plus prior-session drop >= 5 points worse than its sector ETF's
  prior-session move. (Needs a mapped sector by construction.)
Short-leg R = `prod_r` (1c + 1 bp per side, time-of-day entry multiplier, free target exits, +2c on stops) + 1.2 bp
borrow on entry notional — exactly round 2. 1R = 0.25 x daily ATR (per share).

### Short-leg exit time (needed for "exit together")
Re-derived from the bars: after the entry bar, the first 5-minute bar whose low <= entry − 0.5R (target) or high >=
entry + 1R (stop), using frame bars to 15:00 and Alpaca 15:00-15:55 bars (round 2 `fetch_post.py` logic, GET only);
none -> 15:55. If both hit in one bar, the frame's own `win_short_t05s1` decides which. The frame's R is kept as the
short leg's R; the re-derived exit bar only times the hedge. Engine check reported: share of trades where the
re-derived outcome (target / stop / timed) agrees with the frame.

### Hedge leg (P2 / P3)
A long in the hedge ETF bought at the close of the SAME 5-minute bar as the short entry.
- **Hedge ETF**: `SEC` = the name's mapped sector ETF (round-2 map); unmapped names are SKIPPED. `SECF` = sector ETF,
  unmapped names fall back to SPY (its own config). `SPY` = SPY for every name (P3 comparison).
- **Hedge ratio**: `D` = 1.0 x the short's dollar notional. `B` = beta x notional, beta = OLS slope of the stock's
  daily return on the hedge ETF's daily return over the sector-map fit window 2023-10-02..2024-09-30 (Alpaca daily
  bars, adjustment all, GET only; the same window the map was fit on, before every scored month), clipped to
  [0.3, 2.5]; names with < 120 fit days get beta 1.0.
- **Hedge exit**: `X` = sold at the close of the bar in which the short leg exits (exit together). `H` = held to the
  15:55 bar close whatever the short does (after the short exits the ETF long is unhedged — stated, not hidden).
- Hedge P/L in R = ratio x (stock entry price / R per share) x (ETF exit / ETF entry − 1).
- **Hedge costs (LR8 basis, conservative; ETF spreads are a cent on $40-$600 ETFs, so this over-charges)**: entry
  (1c + 1 bp) x the same time-of-day multiplier + LR8 entry cushion 1 bp; market exit (1c + 1 bp) + LR8 market-exit
  max(1c, 1 bp); fees on the sale at 2026 rates (SEC $20.60 per $1M, FINRA TAF $0.000195/share, CAT $0.00005/share
  per side). All in $ per ETF share x ETF shares, ÷ the short leg's risk $.
- **Pair R** = short-leg R (after its costs) + hedge P/L (after hedge costs) ÷ the same risk $. 1R = the short leg's risk.
  Also reported: gross hedge P/L, hedge cost in R per pair, and the share of the short leg's excess over random that
  the hedge cost eats.

## Grid (counted)
Per short leg: hedge {SEC, SPY} x ratio {D, B} x exit {X, H} = 8, plus SECF-D-X for H3-7 and A1-ORB-7 (A3-5 has no
unmapped names, so SECF = SEC there and is not counted). **Total 3 x 8 + 2 = 26 configs this round** (cumulative with
rounds 1-2: 18 + 20 + 26 = **64**). Unhedged short legs are shown as references (not counted).
Finalist per idea = best FIT avg pair R (ideas: P1/P2 sector-hedged per short leg, P3 SPY-hedged per short leg).

## What is reported for every config
Overall, FIT, CHECK, SPY-up, flat and down days: n, sessions, avg pair R, avg R w/o best day, w/o top 2 days,
day-clustered t, best-day share, max drawdown in R (cumulative daily pair R), correlation of daily pair R with SPY's
09:50 -> close return (should be near 0), short-leg R and hedge-leg R separately, hedge cost per pair. Capital: median
short notional and pair gross notional as % of equity under 1R = 0.125% of equity (arena U2), slots used (2 per pair),
and whether the 400-slot x 2.0 buying-power slot cap (0.5% of equity per slot) would bind. Deflation note: with 26
configs a Bonferroni-style bar is about t 2.9 (64 cumulative: about 3.2), information only.

## Pass bar (on PAIR R, 2-year screen, costs on both legs)
The top-10 benchmark (Tier A) needs the bench10 1-minute engine, which is not in this container: not scorable.
CLAUDE.md testing admission (Tier B "debatable / derived from <parent>") then applies, with round 2's PROMISING bar
adapted to a pair. PROMISING needs ALL of:
1. avg pair R > 0 on FIT+CHECK AND > 0 on CHECK;
2. SPY-up days: avg pair R > 0 AND avg w/o best up day > 0, with >= 40 up-day pairs;
3. day-clustered t >= 2.0;
4. avg pair R w/o best day > 0;
5. |correlation of daily pair R with SPY 09:50 -> close| <= 0.30 (the hedge actually neutralises the market);
6. >= 150 pairs.
NEAR-MISS = 1 and 2 hold, others fail -> backlog only. REALLY BAD (CLAUDE.md): avg <= −0.05 with t <= −2, or < −0.03 on
both FIT and CHECK -> dropped. Parent for Tier B: RW3-gapdn-rsi5pop-flowsell-short-FD (top-10 #2) via H3.

## Admission route
PROMISING and not REALLY BAD -> OPEN DECISION in research/owner_inbox/2026-12-22.md + docs/live/decisions.json + a
backlog Testing suggestion; it would need an engine change (two-leg orders) and an after-hours PR. Otherwise one parked
backlog line. Practical notes (read-only look at mcf/execution): two-leg support, slots / caps a pair consumes,
leveraged/inverse-ETF and twin-rule interactions.
