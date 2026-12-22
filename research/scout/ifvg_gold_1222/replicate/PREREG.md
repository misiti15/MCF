# PREREG — Gold 15m IFVG after 18:00 ET (faithful replication)
Written 2026-12-22 BEFORE any scoring. Research only; no MCF config/setup/order change.
Data: ../data/gold_15m.csv (signals) + ../data/gold_1m.csv (exits). Spot XAUUSD proxy, bid.
Locked block 2024-11-01..2025-02-28 is absent from the files and any session dated in it is
additionally rejected in code. Nothing in that block is read or scored.

## Session
Session D = bars from 18:00 ET on the previous calendar day to 16:59 ET on D (Sunday reopen -> Monday).
Signals may fire 18:00..16:44 ET (last 15m bar closing 16:59 is not an entry). Forced flat at the
last 1m bar before 17:00 ET (close, 1 tick slippage, both sides commission).

## Signal (PRIMARY = P0)
- FVG on consecutive 15m bars c1,c2,c3: bull if c3.low > c1.high (zone c1.high..c3.low);
  bear if c3.high < c1.low (zone c3.high..c1.low). c3 must be a bar of session D (open >= 18:00);
  c1/c2 may be prior-session bars if within 26h. Bars must be consecutive in the file
  (c1->c3 within 3 hours of clock time, to bridge the 17:00 break only).
- Inversion: a later bar k (k > c3) of session D CLOSES below a bull zone bottom (-> SHORT) or
  above a bear zone top (-> LONG). Every FVG formed in-session is tracked; the FIRST inversion event
  of the session is taken (ties in the same bar: earliest-formed FVG). One trade/day.
- Entry: signal price = close of bar k; fill = signal +/- 1 tick (0.10) adverse.
- Stop: protected swing = max high (short) / min low (long) of bars c1..k, plus/minus 1 tick, rounded
  outward to 0.10. Risk = |signal - stop|.  Target = signal +/- risk (1:1), rounded to 0.10.
- Exit on 1m bars from k+15min: stop fills at stop + 1 tick adverse; target fills only if traded
  THROUGH by >= 1 tick (touch is not a fill); both in one 1m bar -> stop first (conservative).
- Costs: $0.50/side commission on MGC ($10/pt) = 0.10 pt round trip; slippage per above.
  R = net pnl (pts) / planned risk (signal to stop).
- Skip if risk < 0.5 pt (degenerate) [counted].

## Variants (sensitivity, all reported; none chosen as "best")
V1 optimistic intrabar (target first if both in one 1m bar) and touch fills target.
V2 stop at swing BODY (max/min of open/close c1..k) +1 tick.
V3 only the FIRST FVG formed after 18:00 counts (if it never inverts -> no trade).
V4 entries restricted to the Asia window 18:00-02:59 ET.
V5 15m-only exit resolution (stop first if both in one bar) — engine check.
Total configs = 6 (P0 + 5).

## Reporting
avg R, avg R w/o best day, w/o top-2 days, day-clustered t (one trade/day so = trade t), best-day share,
win %, PF, max DD (R), longest losing streak. Breakdowns: year, quarter, month, Oct/Nov/Dec 2025 & 2026,
long/short, weekday, gap size ($ and %ATR14 daily), stop distance ($, %ATR), minutes after 18:00,
first half vs second half, rolling 6-month windows. Random baseline: per traded session, random
entry bar drawn from the strategy's entry-time distribution, random side, stop distance drawn from the
strategy's stop-distance-in-ATR distribution, 1:1, same costs/fills; 200 replications.
Edge verdict needs: avg R > 0 after costs with t >= 2, positive w/o best 2 days, positive in a majority
of years and in both halves, and above the random baseline's 95th percentile.
Engine label: "2-year backtest"-style offline sim on spot proxy (ifvg/replicate/bt.py), not an MCF engine.
