Educational only — not financial advice

# PREREG — B5: after SPY's morning trend fails, which stocks follow the turn and which fade it? (Explorer-B, 2026-12-24)

Written before any outcome after an event was scored. Two critics (statistics; data, code and prior work) attacked draft 1; their fixes are in this version. Seen so far: event counts, pre-trigger data, and the noise level on non-event days.

**Question.** SPY trends after 09:50, then falls back through its 09:50 price. From then on, which stocks move with the new direction, which move against it, and is it big enough to trade after costs?
**Mechanism A (trapped traders).** People who joined the morning trend are losing. They hold most in the stocks that led it, so those get unwound hardest: leaders FOLLOW the turn by more than their beta.
**Mechanism B (real demand).** Leaders have a real buyer of their own and keep resisting: leaders FADE the turn.
**Null.** Each stock just moves with its beta; the rest is noise.

**Prior work.** bdi1125-vrl (SPY dips >= 0.5%, reclaims its open, buy laggards): FAIL, 21 days, laggards = control. bdi1027-index-reclaim-leaders-long: parked. pmdir_1127: SPY's afternoon not callable at noon. compass2_1216, turns_1130, regx: no turn or day-type edge. B1: a few reversal mornings carried the "up-day shorts".
**New here:** both directions, the 09:50 anchor, the whole cross-section measured beyond beta, same-clock controls that had not failed, about 100 events.
**Rule 26:** no gate on a live setup, no day-type switch. A setup triggered by the event itself is a new entry idea.

## Data
Label: **2-year history bars** (stored SIP 1-minute packs made into 5-minute bars; live-session packs from 2026-10-06), event-study returns. The setup test is a **2-year backtest** (mcf Backtester). Sessions 2024-09-16..10-31 and 2025-04-01..2026-12-23. The locked block is never downloaded; March 2025 is skipped because its daily packs reach into it.
Dropped by date everywhere: 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27 (half days).
Universe each day (known before the open): 20-session dollar volume >= $25M, price >= $5, 14-session ATR >= 1%. Stock-days with 09:30 open / previous close outside 0.6-1.6 dropped.
Common stock = not `is_etf` in research/swarm1010/w3_daily/assets_meta.csv and no fund wording in the universe.csv name. Names in neither list = third group, outside the main tests, shown as a check.
**FIT** = to 2025-12-31. **TEST** = 2026, scored once in this study (2026 has been used by other studies, so not an untouched holdout). TEST is also shown before / after 2026-10-06 (pack change).

## Event (all known at the trigger)
P0 = open of SPY's 09:50 bar; A = SPY's 14-session ATR. m = (5-minute close − P0)/A. Morning extreme = largest |m| on bars from 09:50 to the one ending 11:00 (only bars before the trigger), at least 0.20; its sign is d.
Trigger bar k = first bar ending 10:55..14:00 with m x d <= −0.05 while the bar before was not. One per day. Turn direction s = −d.
Entry = open of bar k+2 (one full bar skipped). Exits: 60 minutes after entry (open of that bar), and the open of the 15:55 bar.

## Stock features at the close of bar k (own-ATR units, x d, so + = with the morning trend)
F1 LED: hedged move from the 09:50 open to SPY's extreme bar. F2 HELD: hedged move from there to bar k. F4 relative volume to bar k vs the same bars in up to 20 earlier sessions. F5 beta. F6 gap. F7 prior-day return. F3 (own price vs own 09:50 price) is description only: it is almost exactly F1 + F2.
Beta = raw 5-minute slope on SPY over the last 20 earlier panel sessions inside 45 calendar days (at least 10; otherwise the slope of the 20 prior daily returns), clipped 0.2-3. Check: half-shrunk beta.
**Fifths of F1, F2, F4, F6, F7 are formed inside beta fifths**, because beta error otherwise fakes Mechanism A. F5 itself is sorted plainly.

## Tests (N = 46, bar t >= sqrt(2 ln 46) = 2.77)
**T1 index (2).** s x SPY's return after entry, both exits. Description.
**T2 primary (1 of the 12 in T3).** Per event day: mean of s x hedged return to 15:55, top fifth of F1 minus bottom fifth. Stock returns in bp of price, equal weight, clipped at ±2,000 bp.
Adjusted value = raw minus b x (s x SPY's return), b fitted on the control days only. **The verdict uses the adjusted value**; raw, half-shrunk beta and a per-day regression on F1 + beta are shown.
FOLLOW: pooled t >= 2, positive in FIT and TEST. FADE: the mirror. UNSTABLE: |t| >= 2, signs differ. Otherwise NO EFFECT SEEN. The smallest effect the test can see (2.8 x SE) is printed beside it (about 13 bp expected).
**T3 grid (12).** F1, F2, F4, F5, F6, F7 x two exits. False-discovery control 10%, pooled.
**T4 is it the failure?** For F1. Each event at bar k gets up to 3 control days: same period, no trigger up to and including k (a later one is allowed), same d, extreme so far within ±0.10 A (nearest first). Same k, s = −d, same entry and exits. Difference with a bootstrap by calendar day. For F1 only; random days are description.
**T5 trading rules (32).** {F1, F2} x {top, bottom fifth} x {outright, SPY-hedged} x two exits x {with, against the turn}. Costs in. One value per day. FIT picks the direction and at most 2 finalists (best FIT day t among rules with FIT mean > 0 after cost); they are written to results/finalists.json and committed before TEST is read. No positive FIT rule = no finalist = FAIL. TEST numbers of other rules are never shown.
Finalists also go through the Backtester (0.5 x ATR stop = 1R, exit 15:55, no target), engine costs set to zero and the costs below charged once.
**T6 Live check (description).** Live arena trades (no Graveyard), LR8 R, opened after a trigger since 2026-10-06: R with vs against the turn, and against the same clock on other days. Rule changes inside the window named.

## Costs (round trip, always in)
LR8: entry 1 bp, market exit max($0.01, 1 bp), stops max($0.02, 4 bp), dated fees; plus a full quoted spread, at least $0.01:
common stock 8 bp (>= $1B a day), 10 ($100M-1B), 12 ($50-100M), 16 ($25-50M, a guess; stressed x2); SPY 0.3 bp. Shorts add 1.2 bp borrow and are limited to names flagged easy-to-borrow in universe.csv (**today's flags**, not point in time). Hedged rules pay the SPY leg x beta.

## Bars for the finalists
**PASS (all):** FIT and TEST mean > 0 after full cost; TEST one-sided t >= 1.65; pooled day t >= 2.77; w/o best day and w/o best 2 days > 0; best-day share < 50%; > 0 after both up-failures and down-failures; beats the same-minute equal-side mean of all common stocks; T4-style control difference > 0 with t >= 1.65; still > 0 when entered one bar later.
**PROMISING** (finalists only): FIT and TEST > 0, pooled t >= 2, control difference > 0, at most one other bar missed. Otherwise **FAIL**.
Two skeptics rebuild the results before anything is concluded. Any later change goes in ADDENDUM.md, dated.
