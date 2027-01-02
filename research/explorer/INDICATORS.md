# Indicator Explorer — one swarm per indicator (owner 2026-12-23)

Owner, 2026-12-23: "add an additional swarm to investigate the efficiency of every indicator that we use. One at a time, one swarm per indicator ... to know what's the most reliable or the top 3 or 4 reliable in terms of intraday setups. Then use that information to give to the hunch project in order to be more efficient at guessing the next bar over time ... It's not a matter of full conviction ... It's a matter of the likelihood of what the next bar is. And then when you combine that with other factors, we're able to pinpoint that accuracy a little bit more."

Same test for every indicator (fixed, so results compare):
1. Next-bar likelihood: on Hunch's own bars (3-min, Hunch universe; read mcf/hunch/), the indicator's out-of-sample lift in P(next bar up) over the base rate, walk-forward by date, measured by log-loss / Brier skill and calibration, by time of day (after 09:50) and by day type. Day-clustered CIs.
2. Incremental value: the same lift ON TOP of Hunch v2's current features (does it add anything Hunch doesn't already know?).
3. Setup value: in live trades of setups that use it (Live) and the 2-year screen (separate columns), does the indicator's reading at entry separate winners from losers after costs?
4. Stability: lift in each calendar month; decay with horizon (1, 2, 3 bars).
Every parameter variant counted; multiple-testing control across the whole queue (keep a running count in this file). Locked block never read.

Each run takes the first `open` row (claim and push first), may take a second if time allows, writes research/explorer/ind-<name>/NOTES.md, adds any indicator it finds in the code that is missing here, and updates the scoreboard below. When every row is done, the next run writes research/explorer/ind-SYNTHESIS.md: the top 3-4 by incremental next-bar lift, how they combine, and a concrete Hunch proposal (a side-by-side shadow variant; Hunch v2 is not changed without the owner).

| # | Indicator (family) | Status |
|---|---|---|
| I1 | VWAP distance and VWAP std bands | done ind-vwap — WEAK |
| I2 | RSI (2, 5, 14; level and turn) | claimed 2026-12-28-03 ET |
| I3 | Relative volume / cumulative volume profile vs normal | claimed 2026-12-28-05 ET |
| I4 | Opening range (15/30 min) position and breaks | claimed 2026-12-28-09 ET |
| I5 | Relative strength vs SPY / QQQ (since 09:50) | claimed 2026-12-30-13 ET |
| I6 | Order-flow proxies used by setups (flowsell / flowbuy, heat) | claimed 2026-12-30-17 ET |
| I7 | Gap size and gap fill progress | claimed 2026-12-30-21 ET |
| I8 | ATR-scaled range and intraday volatility (incl. range expansion) | claimed 2026-12-31-05 ET |
| I9 | Slope / trend (EMA slopes, slope-from-open) | claimed 2026-12-31-09 ET |
| I10 | New high / low of day and count-since events | claimed 2026-12-31-17 ET |
| I11 | Market context: Market Compass reading, SPY day type, QQQ up/down | claimed 2026-12-31-21 ET |
| I12 | Bar micro-structure: last bars' body/wick, close location, streaks | claimed 2027-01-01-01 ET |
| I13 | Sector / ETF leadership (sector ETF vs SPY) | claimed 2027-01-01-09 ET |
| I14 | Bollinger / mean-reversion bands and z-scores | claimed 2027-01-01-17 ET |
| I15 | MACD / momentum oscillators | claimed 2027-01-01-21 ET |
| I16 | Prior-day high / low and round-number distance (`dist_pdh_atr`, `dist_pdl_atr`, `dist_round_atr`; Hunch `pdh`, `pdl`, `d05`..`d100`) | claimed 2027-01-02-01 ET |
| I17 | Market breadth (share of names up / above their open, universe median move; `breadth`, `breadth_open`, Hunch `breadth3`, `ew_*`) | open |
| I18 | Trend quality: ADX / DI, efficiency ratio (`adx7`, `di_diff7`, `eff6`) | open |
| I19 | Beta / peer-ETF residual moves and lead-lag (Hunch v2 `peer_*`, lead-lag, `spy_m1`, the beta itself; v2's SPY residuals `resid*`: see I5) | open |
| I20 | Tick size, tie rate and spread proxies (Hunch v2 `tick_*`, `tie10`, `roll_spread`) | open |

## Scoreboard (filled as runs finish)

| Indicator | Lift vs base (Brier skill) | Incremental over Hunch v2 | Setup separation (Live) | Stable months | Configs | Verdict |
|---|---|---|---|---|---|---|
| I1 VWAP distance and std bands (`ind-vwap`) | +0.0052% [+0.0032, +0.0072] (best of 15: fresh VWAP cross); std bands -0.0003% | None: 13 extra readings -0.0082% [-0.0163, -0.0001]; v2's own two VWAP inputs -0.0006% [-0.0027, +0.0015] | None reliable: 0 of 4 pass; closest +0.042R per sd (t 2.3, Holm p 0.10), +0.010 without 2026-11-25 | Fresh cross 15/15, std bands 7/15; over v2 6/15 and 7/15 | 298 | WEAK |

Running config count across the queue: 298 (I1 298)

Reusable tools for the next runs: `ind-vwap/code/fetch.py`, `build.py` (data pack through Hunch's own code), `ielib.py` (walk-forward and day-clustered scoring); see the last section of `ind-vwap/NOTES.md`. I16-I20 were added 2026-12-28: found in the code, missing from the owner's first list.
