# PREREG — IFVG gold strategy: robustness + efficiency grid

Written 2026-12-22 BEFORE any scoring. Research only (no MCF config/setup/order change). Educational only — not financial advice.
Engine label: "ifvg-robust 1m path sim" (one-off research sim for an external strategy on spot XAUUSD proxy; not an MCF engine).

## Data
- ../data/gold_1m.csv (spot XAUUSD bid proxy, 2020-01-02 .. 2026-12-22 08:59 ET). Bars of other timeframes are resampled from 1m on the ET clock (left-labelled).
- MCF locked block 2024-11-01..2025-02-28 is absent from the data; the code also asserts that no session in that range is scored.
- Session = 18:00 ET (day D-1) .. 17:00 ET (day D), labelled D. Hard flat at 16:55 ET.

## Base rules (poster's strategy = BASE config)
- FVG on timeframe TF: bars c1,c2,c3 consecutive; bull if c3.low > c1.high, bear if c3.high < c1.low; gap >= 1 tick (0.10).
- Eligible FVG: c3 bar starts at/after the anchor (c1/c2 may be older, even prior session); c3 starts before the entry deadline.
- Inversion: first later TF bar whose CLOSE is below a bull gap's bottom (c1.high) -> short; above a bear gap's top (c1.low) -> long.
- "First IFVG" = the earliest inverting bar close among eligible FVGs (tie: most recently formed FVG). Inverting bar must close by the entry deadline = anchor + 8h (capped at 15:55 ET).
- Stop: short = highest high from c1 through the inverting bar (protected swing); long = lowest low over the same span. Rounded to 0.10 away from entry.
- Entry (market): at the inverting bar close + 1 tick adverse slippage; 1m path starts with the first 1m bar after the inverting bar closes.
- Risk = |entry fill - stop|; skip the day (no trade) if risk < 0.50 (5 ticks). Target = entry fill +/- RR x risk (limit).
- Exits on the 1m path: stop fills at stop - 1 tick adverse; target fills only when traded THROUGH by 1 tick (touch is not a fill); if stop and target can both fill in one 1m bar -> stop first (conservative). Time / session-end exit at that 1m close - 1 tick.
- Costs: MGC $0.50/side commission = 0.10 price units per round trip, + slippage above. R = (dir x (exit - entry) - 0.10) / risk.
- One trade per day (first only); BE off; no time cut (hold until stop/target/16:55 ET).

## Grid (full factorial) — 3 x 4 x 3 x 2 x 2 x 5 x 2 x 2 = 2,880 configs
1. TF: 5m / 15m* / 30m
2. RR: 0.75 / 1* / 1.5 / 2
3. Stop: swing* / swing + 10% of (swing - entry) buffer / candle body (max(open,close) for shorts, min(open,close) for longs over the same span)
4. Breakeven at 68%: off* / on (when price touches entry + 0.68 x (target - entry), stop moves to entry fill from the NEXT 1m bar; BE exit = entry - 1 tick slip, minus commission)
5. Entry: market at inverting close* / limit retest of the gap edge (short: sell limit at bull gap bottom c1.high; long: buy limit at bear gap top c1.low). Fill when traded through by 1 tick, no entry slippage. Stop unchanged, target = limit +/- RR x |limit - stop|. Cancel if not filled within 2h, or if the stop or the market-version target is touched first. A stop touched in the fill bar counts as a stop; a target is checked from the next bar.
6. Anchor: 18:00* / 19:00 / 20:00 / 03:00 / 09:30 ET
7. Count: first IFVG only* / first two (2nd = next inversion event whose bar closes after trade 1 exits, before the deadline)
8. Time cut: off* / on = exit at anchor + 8h (18:00 -> 02:00 ET; capped at 16:55, so for the 09:30 anchor on == off)
(* = base / poster)
Extra, not counted in the grid: BASE with optimistic intrabar (target first when both in one 1m bar) and with touch = fill on targets. Total configs scored = 2,882.

## Stats per config
n trades, sessions traded, avg R, avg R w/o best day, avg R w/o top 2 days, day-clustered t (t of per-session R), best-day share of total R, win rate, profit factor, max drawdown (R), longest losing streak, R per hour of exposure, avg hold, split 2020-22 vs 2023-26, per-year avg R.

## Nulls / deflation
- Sign-flip null per config: each chosen trade is re-simulated with its geometry mirrored around the decision price (same time, same stop distance, same RR/BE/time rules, opposite direction). Family-wise null: 1,000 draws of a random direction per trade for every config; take the MAX avg R (and max day-t) over all 2,880 configs per draw; the best real config must beat the 95th pct of that max to count as more than selection luck.
- Shuffled-date null (BASE + top 3): each trade's (offset from anchor, direction, risk distance) placed on a random other session; 200 reps.
- Random-entry baseline (BASE + top 3): per session a random entry time drawn from the config's entry-offset distribution, random direction, risk drawn from the config's risk distribution, RR 1 (and config RR); 200 reps.

## Plateau and the "single change" question
- Plateau: all one-parameter neighbours of each top-3 config, with avg R and day-t.
- Single change: each one-factor change from BASE, ranked by avg R per trade and R per hour; counted as "not overfit" only if it improves avg R in BOTH halves (2020-22, 2023-26) and in >= 5 of 7 years, and its neighbours agree.
- Ranking of top 3: by day-clustered t among configs with >= 300 trades (not by raw avg R).
