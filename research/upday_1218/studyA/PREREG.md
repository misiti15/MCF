# UPDAY-1218 Study A — pre-registration (written before any score)

Educational only — not financial advice. Market-only statistics script (no setup R, no new trade simulator).

Owner 12-18: does "opened above the prior close and stayed there" (or variations) mean the up day is likely to
CONTINUE? No trades 09:30-09:50: opening-period / prior-close facts are used as INFORMATION only; every measurement
starts at the decision time T (>= 09:50; >= 10:30 for 60-minute states).

## Data
SPY and QQQ 1-min RTH bars. Repo caches (bench t3 2020-10..2022-12, t2 2022-10..2024-09, cache_hist 2024-09..2026-12-03)
+ Alpaca GET (SIP, split-adjusted like the caches) for 2016-01-04..2020-09-30 and 2026-12-04..2026-12-18.
Locked block 2024-11-01..2025-02-28 dropped inside every read, never loaded; also no fetch
requests that window. Prior close (PC) = previous session's last RTH 1-min close, dividend-adjusted via Alpaca daily
bars (adjustment all / split ratio) so ex-dividend days do not fake a gap down. Half-days (last bar < 15:55) are
excluded as the day being measured (still usable as a prior close).

## Splits
HIST 2016-01-04..2020-09-30 | TRAIN 2020-10-01..2025-12-31 (locked removed) | VALID 2026-01-01..2026-10-05 |
FWD 2026-10-06..2026-12-18 (COMPASS-LEARN boundaries; HIST is the extra older history).
IN-SAMPLE (IS) = HIST + TRAIN.

## States (15 UP + 15 mirror DOWN = 30). Price at T = close of the 1-min bar ending at T (bar starting T-1).
| id | UP condition (DOWN = mirror) | T |
|---|---|---|
| GAP0 | 09:30 open > PC | 09:50 |
| GAP25 | open >= PC +0.25% | 09:50 |
| GAP50 | open >= PC +0.50% | 09:50 |
| ALL30 | every 1-min close 09:30-09:59 > PC | 10:00 |
| ALL45 | every close 09:30-10:14 > PC | 10:15 |
| ALL60 | every close 09:30-10:29 > PC | 10:30 |
| AT1000 | price at 10:00 > PC | 10:00 |
| AT1020 | price at 10:20 > PC | 10:20 |
| AT1030 | price at 10:30 > PC | 10:30 |
| OPN30 | every close 09:30-09:59 > 09:30 open | 10:00 |
| OPN45 | every close to 10:14 > open | 10:15 |
| OPN60 | every close to 10:29 > open | 10:30 |
| PCVW | price at 10:00 > PC AND > session VWAP | 10:00 |
| GAPHOLD | open >= PC +0.25% AND every close 09:30-09:59 > PC | 10:00 |
| ANY30 | any 1-min high 09:30-09:59 > PC (DOWN: any low < PC) | 10:00 |

## Measured after T (per symbol)
r_close = close(15:59 bar) / P_T - 1; r60 = P_{T+60}/P_T - 1; r120 = P_{T+120}/P_T - 1;
P(up to close) = share r_close > 0; P(close > PC) (shown only, partly mechanical when already above PC).
Base rate = all eligible days at the same T. Test = state days vs NOT-state days at the same T (Welch t,
one observation per day so this is the day-clustered t); also mean vs 0 shown. DOWN states are read as
"continuation" when the after-T return is negative (a long after a DOWN state is the mirror question).
Tradability: LR8 round trip for an index ETF market-in/market-out (mcf.costs.lot_costs with config live_model) in bp,
compared to the conditional mean. Best-day share and mean w/o best day for r_close of each state.

## Configs counted
30 states x 2 symbols x 3 horizons (mean return diff) = 180 + 30 x 2 P(up-to-close) diff = 60 -> **240 configs**.
Bar (task): t >= 3 (sqrt(2 ln 240) = 3.31 shown as reference).

## Pass rule (fixed now)
CONTINUATION PASS for a state/symbol/horizon: IS diff t >= 3 in the continuation direction (UP: state minus base > 0;
DOWN: < 0) AND VALID same sign AND FWD same sign (FWD sign only, small). STRONG = also VALID t >= 2.
REVERSAL is reported the same way with the sign flipped (not a target, just honest reading).
A state that passes is a candidate RULE for new long setups (UP) — it becomes a backlog idea, never a config change.
