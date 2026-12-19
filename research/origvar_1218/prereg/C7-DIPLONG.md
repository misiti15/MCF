# C7-DIPLONG pre-registration (F1218 swarm) - written 2026-12-19 ~03:00 ET BEFORE any scoring
Educational only - not financial advice.

Cluster: oversold dip / washout LONGS (RSI collapse dip-buy, opening-low reclaim, SMA50 flush, capitulation,
breadth / index-turn dip longs).

## Sources re-read and what they say
- docs/RESEARCH.md #10 (RSI(2): daily-bar evidence only, not intraday-proven) and sec. 5 "Oversold open bounce (long)":
  RSI < 25 in 09:30-11, n~30 each -> "long reclaim of the opening low after a washout, stocks in play".
- research/bdi/longs1020/NOTES.md (200 configs, 0 candidates): stock dip-timed longs are PURE BETA (up sessions
  -0.04..+0.38R, down sessions -0.15..-0.44R; all 64 Part-B rows negative); index dip-turn confirmations do not beat
  a random bar on the same dip days. Near-misses: B5-NS1-BRDUP (NS1 + breadth rising, +0.095R n134) -> LD1;
  B5-NS1-IDXTURN-holdtr -> LD7 (n177, +0.26R but w/o best day -0.073R).
- research/owner1008 NS1 / NS5, research/bdi/fullday ST1/ST2/ST4/ST7/ST8, heat_fade_long-FD, research/bdi/cwt CWT05
  flush, research/oct7/innovation BD-gapdn-reclaim / BD-hfl-nearPDL, ULT-03/13/16/23 (ULT-03 2-year FAIL; ULT-13 live
  -0.125 t -4.83).
- Live (data/live_records.json, LR8, 12-18): only LD7-ns1-idxturn-holdtr-long is PROMISING (n 12, +0.154, w/o best
  day +0.065, share 0.68). ST7-FD -0.112, CWT05-m05-v5 -0.020, NS1 -0.026, LD1/3/5/6 negative w/o best day.
  Excluded (no copies/derivatives): heat_fade_long(+FD), NM-AR-AM-gapdown-capitulation-long, NS1-FD, NS5(-FD),
  ST2-FD, ST4-FD, ST1-FD (+ST1-REVIVE), CWT05-m05-v3, ULT-07, ULT-13, ST7Q, ST7-FD-WB1.

Lesson carried in: a dip long is beta unless the tape is turning up. Every fresh variant below therefore carries a
point-in-time market-turn / up-tape condition anchored AFTER 09:50 (SPY vs its 09:50 level, or breadth rising), or
is a <= 2-change Workbench copy of the one promising parent. None is a copy of an excluded parent: C7C/C7D/C7E reuse
the TOPIC (RSI collapse / SMA50 flush / capitulation volume) with new rules and parent = null.

## Engine / data (unchanged repo tooling)
2-year backtest (top-10 benchmark engine, LR8 + 1.2 bp borrow, testing book) via the shared driver run_bench.py.
T1 = 2024-10 + 2025-03..2026-10 (FIT = 2024-10 + 2025-03..09, CHECK = 2025-10..2026-10); T2 = 2023-01-03..2024-09-13
(472 names). Locked block 2024-11-01..2025-02-28 never read. Entries >= 09:55 bar close (all windows start >= 10:00
except C7A, whose parent window starts 09:50 bar close), flat by 15:55 (engine). Long only (no borrow question).

## Common
- Intake (C7B-E): price >= $10, |gap| < 20%, daily ATR > 0, ADV20 >= $20M (MIN_ADV). C7A keeps the parent's $95M.
- "SPY at 09:50" = spy_fo on the session's tod-950 row (context), broadcast to the session; NaN -> no signal.
- "breadth rising by d" = breadth now >= breadth 2 bars (10 min) earlier + d, same session, exact 10-min lag.
- One trade per symbol-session (first qualifying bar) for every variant.
- Geometries: t1s1 / t05s1 = 1R/1R, 0.5R target/1R stop with R = 0.25 daily ATR; "hold" = engine catastrophic stop
  0.5 daily ATR (2R), no target, exit at the time stop; "S1R" = structural stop 1R (0.25 ATR) below the close, no target.

## Variants and grid (20 configs)
- C7A LD7-WB (Workbench copy of LD7-ns1-idxturn-holdtr-long, parent PROMISING): parent signal unchanged (RSI14
  crosses below 40, RSI5 >= 80, > 2% above open, SPY running low since 09:50 <= -0.15% and SPY >= low + 0.10, ADV $95M).
  Change 1 (exit): the engine has no trailing stop, so holdtr -> S1R stop (same 1R stop) + time stop H.
  Change 2 (window end): 11:30 (parent) vs 13:00 (more reps). Grid H{60,120} x end{1130,1300} = 4.
  Mechanism: a stock still showing a strong opening pop when the index has dipped and turned up gets the index's
  rebound tailwind (parent's mechanism).
- C7B ORL-washout-reclaim: after 09:50 the stock trades below its 09:30-09:50 range low by >= 0.10 ATR with RSI14 <= 25
  at some bar since 09:55 (washout), then the first 5-min close back above the range low with buyPressure > 0
  (reclaim), bar close 10:00-13:00. Grid tape{none, SPY >= its 09:50 level} x geom{t1s1 hold 60, hold 90} = 4.
  Mechanism: RESEARCH.md sec.5 oversold open bounce - trapped sellers below the opening low cover on the reclaim.
- C7C rsi-collapse-breadth-turn: RSI5 <= 15 (RSI(2)-style collapse), down >= 1.5% from the open, flow3 > 0 (buy flow
  turning) and breadth rising by d; bar close 10:00-14:30. Grid d{0.03,0.06} x geom{t1s1,t05s1} (hold 60) = 4.
  Mechanism: an idiosyncratic sell-off exhausts while the whole market turns up; the stock's beta pulls it back.
- C7D sma50-flush-uptape: 5-min SMA50 distance <= D%, RSI14 <= 30, down >= 1% from the open, lower wick >= 0.4 (rejection
  candle), SPY up from its open AND >= its 09:50 level; bar close 10:00-14:30. Grid D{-1.5,-2.5} x geom{t1s1 hold 60,
  hold 60} = 4. Mechanism: NS5 flush, but only on an up tape, where a stretched stock reverts toward its mean.
- C7E capitulation-climax: volume climax (vol_climax) >= V, lower wick >= 0.5, down >= 2% from the open, buyPressure > 0,
  breadth not falling (>= breadth 10 min earlier); bar close 10:00-14:30. Grid V{2.5,4} x geom{t1s1 hold 60, hold 60} = 4.
  Mechanism: CWT05 flush / capitulation - a high-volume flush with a long lower wick marks the sellers' exhaustion.
Total configs tried = 20 (<= 24).

## Random-entry control (not configs)
For EVERY config a twin "-RND": same intake / ADV / window / market condition (C7A: the SPY dip-turn filter; C7B tape
config: SPY gate; C7C/C7E: the breadth condition; C7D: the up-tape gate), but the stock trigger is replaced by
deterministic pseudo-random bars from that eligible pool, with the SAME count as the real hits in the same frame (T1:
same month; T2: same symbol), one per symbol-session, same side / geometry / hold. Only information known at the bar
(no look-ahead). It measures whether the stock trigger adds anything over "buy a liquid name at that tape state".

## Selection and pass bar (fixed)
- Per variant the finalist = best T1 FIT avg R (testing book) among its 4 configs with >= 20 fit trades. CHECK / T2 are
  not used for selection.
- Verdict = run_bench PLAN.md tiers unchanged. C7A has a promising parent (LD7) -> TIER A or TIER B
  "debatable / derived from LD7-ns1-idxturn-holdtr-long" admits. C7B-E parent = null -> only TIER A admits.
- Extra admission bar: finalist T1 combined avg R > its RND twin's T1 combined avg R (reported as the difference).
- Report all 20 configs and all controls, pass or fail: avg R, w/o best day, best-day share, day t, SPY up/flat/down.
