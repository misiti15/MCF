# PREREG - Skeptic pass on the "Asia-open first 15m IFVG, 1:1" gold strategy
Written 2026-12-22 BEFORE any strategy scoring. Educational only - not financial advice.

Data: ../data/gold_15m.csv + gold_1m.csv (spot XAUUSD proxy, 2020-01-02 .. 2026-12-22 morning).
Locked block 2024-11-01..2025-02-28 is ALREADY absent from both files and is not read; also excluded
explicitly in code (any session dated in that range is dropped). Hole 2026-11-11..11-26 has no data.

## Session / window
- Session date = (ET timestamp + 6h).date; session starts at the 18:00 ET reopen.
- FVG = 3 consecutive 15m bars c1,c2,c3; c3 must open at/after the session's 18:00 bar (c1/c2 may be the
  prior session if within 4 calendar days). Gap-forming c3 and the inversion bar must both CLOSE before the
  deadline. Primary deadline 03:00 ET (Asia); sensitivity (primary config only): 00:00 and 08:00 ET.
- One trade per session max.

## Primary config (P)
gap=wick (bull: c3.low > c1.high; bear: c3.high < c1.low), inversion = a later 15m bar CLOSES beyond the far
edge (bull gap closed below c1.high -> short; bear gap closed above c1.low -> long), min gap 0,
selection A = first inversion event of ANY gap formed in-window (if two invert on one bar, the most recent gap),
stop = protected swing by wicks over c1..inversion bar (+1 tick beyond), entry = inversion bar close,
target = entry +/- planned risk (1:1). Prices rounded to 0.10 tick (stop away from entry).

## Grid (definition ambiguity, all reported) = 2 x 2 x 3 x 2 x 2 = 48 configs
- gap basis: wick | body (bodies of c1/c3: bull min(o3,c3) > max(o1,c1))
- inversion: close (15m close through, enter at close) | wick (stop-entry 1 tick through far edge, resolved on 1m)
- min gap: 0 | 0.10 x ATR14(15m) | 0.25 x ATR14(15m)
- selection: A first inversion of any gap | B only the first gap formed (no trade if it never inverts)
- stop: wick swing | body swing (max/min of candle bodies c1..inversion bar)
+ 2 deadline sensitivities on P. Total 50 configs. Plus baselines (not configs of the strategy).

## Fills and costs (MGC, $10/pt, tick 0.10 = $1)
- Entry: signal price + 1 tick adverse. Commission $0.50/side = 0.05 pt/side.
- Stop: stop - 1 tick adverse. Target: limit, filled only if traded THROUGH by >= 1 tick (touch is not a fill), 0 slip.
- Exits resolved on 1m bars starting AFTER the entry (close-inversion: the 1m bars after the inverting 15m bar).
  Same 1m bar hits both -> stop (conservative); optimistic case also reported. Count reported.
- No hit by 16:55 ET of the session date -> exit at that 1m close, 1 tick slip.
- R = net pts / planned risk (|signal entry - stop|).
- Sensitivity: +1 and +2 extra ticks on entry AND stop (thin Asia liquidity).

## Metrics per config
n, avg R, avg R w/o best day, w/o top 2 days, day-clustered t (1 trade/day so t = mean/sd*sqrt(n)),
best-day share of total R, win %, PF, max DD (R), longest losing streak, by year, long vs short.

## Baselines
- Random entry: for each P trade day, 200 draws: random 15m bar close in the same window (18:00-deadline),
  random side, that day's P stop distance, same 1:1/costs/1m resolution. Report P's percentile.
- Coin-flip long / short: enter at the close of the 18:00 bar (first session bar) with that day's P risk.
- Same entries as P but always long / always short (direction removed).
## Regime
Trailing 20-session gold return known at entry: up (> +3%), down (< -3%), flat. P avg R per regime and side.
Detrended view: per trade, subtract side * (avg R of 'always long' at the same entries) -- i.e. compare P to the
drift-only same-entry result.
## Power
Days needed to separate a 0.10R edge from 0 at the observed sd (80% power, 5% two-sided).

## Claim check
Break-even win rate after costs at the median risk; PF implied by 66.7% win at exact 1:1 vs claimed 1.69.
Verdict rule: "edge" only if P avg R > 0 after costs with day t >= 2 AND > 0 w/o best day AND P beats the
random baseline at >= 95th pct AND the sign holds in >= 2/3 of the definition grid.
