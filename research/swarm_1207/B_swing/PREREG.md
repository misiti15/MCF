# SWARM_1207 lane B - multi-day / swing patterns: pre-registration

Educational only - not financial advice. Research only (no orders, config, ledger or assignment changes).
Written and pushed BEFORE any scoring (2026-12-07). Data source label: 2-year backtest-type history (docs/GLOSSARY.md), never Live.

## Common settings (all families unless stated)

- Decision time: the daily close (`daily_<WIN>.parquet`, tod 1600); F22 uses the 15:00 snapshot.
- Horizons: every trigger is scored at d1, d2 and d3 (close 1/2/3 sessions later), outcome `dir` in the pre-registered side. Each (trigger, side, horizon) is one counted pattern.
- Universe: harness `default_universe` (price >= $5, adv20 >= $2M, ATR 0.3-25% of price).
- Mine on T3 (2021-01-04..2022-12-30) only; check T2 (2023-01-03..2024-09-13) and X (2024-26 minus the locked block 2024-11-01..2025-02-28, which is never requested or read).
- Deflated bar = sqrt(2 ln N) with N = the final count of every pattern scored in this lane (expected ~1,000-1,150, bar ~3.7). Verdicts by `swarmlib.classify`.
- Note on the harness z: `z_dm` is day-matched (event hit minus the same-date base), so it measures a CROSS-SECTIONAL edge. Pure calendar families (F12, F13) cannot show a day-matched lift by construction when applied to every stock; they are scored on a high-beta subset (cross-sectional) and additionally reported at the market level (SPY next-day, per-event) as a side note that does not change the verdict.
- Extra long-history features (50/200-day MA, 52-week high/low, RSI(2)/RSI(14), 1-year return, weekly return, 20-day relative-strength rank) come from Alpaca SIP daily bars (split-adjusted), fetched for the lane symbols for 2019-01-02..2024-10-31 and 2025-03-01..2026-12-05 only (locked block never requested); every feature at date t uses bars <= t. In X the 200-day / 1-year lookbacks skip over the locked gap (approximation, no locked data used).
- Side legend: L = long (outcome: higher close), S = short (lower close).

## Families (mechanism, grid, count = triggers x 3 horizons)

| id | family | mechanism | grid | patterns |
|---|---|---|---|---|
| F01 | N-day streaks | short-term overreaction / liquidity-provision reversal after runs of same-sign closes | losing streak <= -k, k in {3,4,5,6} x trend {any, above 200-day MA} -> L; winning streak >= k x trend {any, below 200-day MA} -> S | 16 x 3 = 48 |
| F02 | dip in a 1-year uptrend | buy-the-dip: forced/impatient selling in a stock with persistent demand mean-reverts | 1/2/3-day return <= -x%, x in {3,5,8,12} x filter {1y return > 0, 1y > 0 and above 200-day MA} -> L | 24 x 3 = 72 |
| F03 | 52-week high / low | anchoring at the 52w high (George-Hwang) -> breakouts continue; 52w lows: continuation (S) vs capitulation (L) | high: {new 52w high, within 2% of it, first new high in 60 sessions} x vol {any, rvol >= 1.5} -> L; low: {new 52w low, within 2%, first new low in 60} x vol {any, rvol >= 1.5} x side {L, S} | 18 x 3 = 54 |
| F04 | big gap days, day-2 | information gaps drift if the day holds them (close in the gap direction half), fade if the day rejects them | gap up >= g ATR, g in {1,2,3} x close {top half, bottom half of range} x side {L,S}; same for gap down | 24 x 3 = 72 |
| F05 | close location | closes at the extreme of a wide-range day: continuation (late informed flow) or reversal (exhaustion) | clpos <= 0.1 or >= 0.9 x range_atr >= {1,1.5,2} x side {L,S} | 12 x 3 = 36 |
| F06 | volume climax | very high-volume big move days mark either exhaustion (reversal) or news (drift) | rvol >= {2,3,5} x move {ret_atr >= 1, <= -1} x side {L,S} | 12 x 3 = 36 |
| F07 | distance from 20/50/200-day MA | stretched prices revert (or trend persists) | distance (ATR) below MA20 by {2,3,4}, MA50 by {3,5,7}, MA200 by {5,8,12} and the same above, x side {L,S} | 36 x 3 = 108 |
| F08 | RSI extremes + trend | Connors-style short-term oversold in an uptrend reverts | RSI2 <= {5,10} -> L, RSI2 >= {90,95} -> S, RSI14 <= {25,30} -> L, RSI14 >= {70,75} -> S, each x trend {any, with-trend (above 200dma for L / below for S)} | 16 x 3 = 48 |
| F09 | weekly reversal | short-horizon weekly reversal (Lehmann) | Friday close, stock week return <= -x% -> L (Monday on), >= x% -> S, x in {3,5,8} | 6 x 3 = 18 |
| F10 | post-big-move contraction | a big move followed by quiet (range contraction) = consolidation before continuation | big move \|ret_atr\| >= 2 in the last {5,10} sessions x contraction {nr7 today, 3-day range <= 1.5 ATR} x continuation side (L after up move, S after down move) | 8 x 3 = 24 |
| F11 | relative-strength rank | cross-sectional momentum of rank changes; short-term rank extremes revert | 20d-return rank up >= {0.4,0.6} in 5 sessions -> L; down >= {0.4,0.6} -> S; top-decile 20d -> L; bottom-decile 20d -> L; top-decile 5d -> S; bottom-decile 5d -> L | 8 x 3 = 24 |
| F12 | turn of month | month-end window flows (pension / payroll inflows) | entry at the close of trading day -3 / -2 / -1 of the month -> L, x {all, top-tercile ATR% (high beta)} | 6 x 3 = 18 |
| F13 | FOMC | pre-FOMC drift / post-announcement drift | close of the day before an FOMC statement -> L; close of the statement day -> L; close of statement day after a down statement day (SPY < 0) -> L; x {all, high beta} | 6 x 3 = 18 |
| F14 | pre-market move -> day / next days | (OPTIONAL - run last, only if time allows; counted only if run) gap formed on heavy pre-market volume continues | - | 0 or <= 18 |
| F15 | earnings: owner's bounce + PEAD | owner's example: after a report, a drop in a stock with a strong earnings record and a 1-year uptrend is noise and bounces; PEAD: big beats drift up | bounce: decision at the close of react day +{0,1,2} with return since the pre-report close <= -x%, x in {3,5,8}, x filter {none; beat now; beat now + >= 3 of last 4 beats + 1y return > 0} -> L (27 triggers); PEAD: surprise >= {5,10,20}% x {any, gapped up >= 1 ATR}, decision at react-day close -> L (6) | 33 x 3 = 99 |
| F16 | FINRA short volume | heavy short-sale volume = liquidity provision by market makers -> subsequent mean reversion (or informed shorting -> lower returns); one-day lag (published after the close) | short-volume ratio (t-1) >= {0.65, 0.75} or its 20-day z >= {2} / <= -2 ... grid: {ratio >= 0.65, ratio >= 0.75, z >= 2, z <= -2} x side {L,S} | 8 x 3 = 24 |
| F17 | stock vs market divergence | relative strength on market down days marks accumulation | stock ret_atr >= {1,2} while SPY <= -1% -> L/S; stock <= -{1,2} while SPY >= +1% -> L/S | 8 x 3 = 24 |
| F18 | NR7 / inside day in a trend | volatility contraction in a trend resolves in the trend direction | {nr7, inside day} x {uptrend (above 50dma and r20 > 0) -> L, downtrend -> S} | 4 x 3 = 12 |
| F19 | VIX spike oversold | panic days overshoot in the hardest-hit names | VIX change >= {15%, 25%} x stock ret_atr <= {-1, -2} -> L | 4 x 3 = 12 |
| F20 | gap-and-reverse days | rejected gaps (gap up, close well below the open) trap buyers and continue down; mirror for gap down | gap up >= 1 ATR and oc_atr <= -{1,1.5}; gap down <= -1 ATR and oc_atr >= {1,1.5}; x side {L,S} | 8 x 3 = 24 |
| F21 | layered (stacked) conditions | several independent reasons lining up should raise the hit rate | pairwise AND of the T3-best trigger (per family, same side, best horizon kept) of up to the 10 best families by T3 z, scored at that horizon; at most 45 pairs per side, all counted; selection uses T3 only | <= 100 |
| F22 | strong / weak into 15:00 -> next days | late-day trend days carry into the next session (institutional order splitting) or revert overnight | 15:00 snapshot: r_open_atr >= {1,2} and pos >= 0.9 -> L/S; <= -{1,2} and pos <= 0.1 -> L/S | 8 x 3 = 24 |

Planned total: about 950 + up to 100 layered (+ up to 18 if F14 runs) = up to ~1,070. Every scored pattern is written to library.jsonl (NOISE included) and the final N is recorded in each row (`n_tried_lane`).

CPI dates are not used (no reliable public date list in hand without fetching paid data). The owner's "no major news" filter cannot be applied on T3/T2 (news only from 2026-04-29).
