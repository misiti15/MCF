# STEADY_1201 ROUND 10 — pre-registration: concentration, pairing / hedges, path exits, entry order type (2026-12-02)

Educational only — not financial advice. Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (daily, 15-minute and 1-minute SIP bars, SIP quotes and trades) plus read-only GET
/v2/assets for the symbol list. No secrets written. The locked block 2024-11-01..2025-02-28 is never requested
(asserted in every fetch path).

Written after the FIT iteration and **before any CHECK or T2 bar, quote or trade was requested** (only FIT daily
segments 2024-06..2024-10 and 2025-03..2025-09 and FIT intraday data were fetched). CHECK (2025-10-01..2026-11-27) and
T2 (2023-01-03..2024-09-30) are each scored once with `final10.py SPLIT score` after `final10.py SPLIT prep` (data
only, prints no outcome) and after the hashes in `PREREG.sha256` are re-verified.

## What round 9 left and what round 10 tries
Round 9: in-play selection halves cost per R; momentum inputs (RS vs sector, opening-range break, VWAP side, return
since open) beat random entry by +0.02..+0.04R; configs still net −0.03..−0.05R (LIVE-L), 39-44 % green days.
Round 10 tests, on FIT only, the four directions in the brief:
1. **Concentration:** the 1-3 strongest of the day's top-K in-play names by a combined score of the four stable inputs
   (S = mean of clip(z_rs)/3, clip(z_ret)/3, clip(vwap)/3, orb — 'abs' — or the mean of their centred cross-sectional
   ranks — 'rank'), conviction threshold θ, optional all-four agreement, no trade when nothing qualifies.
2. **Market-neutral:** 'bal' = equal numbers of longs and shorts from the in-play set (no trade unless both sides
   qualify); 'spy' / 'sec' = each leg hedged with SPY (ratio beta60) or its best-correlated SPDR sector ETF (ratio
   beta60 to it), the hedge leg's real spread and LIVE-L non-spread cost included.
3. **Exits:** time stops 60/120/240/15:55, trailing stops (1/2/3 × σ30√60 from the best close), VWAP loss, VWAP loss
   or trail-2, a hard stop at 0.5 R unit; all checked every 5 minutes, filled at the real NBBO at check + 2 s.
   Entry time 10:00 / 10:15 / 10:30 / 11:00 / 11:30 or 'scan' (each name's first qualifying 15-minute decision).
4. **Order type:** entry as marketable limit at the decision touch (MLT0), 25 % of the spread through it (MLT25), or a
   limit at the mid (MID); 0.5 s arrival latency; resting fills from lit regular prints with the round-8 queue rule N
   and the pessimistic rule P; unfilled after 60 s → chase at market or skip. Exits stay market orders and keep the
   LIVE-L b × w live market-exit slippage in full.

Universe, in-play scores and costs as round 9 (`r10lib.py`, `data10.py`); changes are fetch-only: opening activity
from 15-minute bars (eligibility = ≥ 150 trades in 09:30-09:45 instead of ≥ 10 traded minutes; ≈ 2,090 eligible
names a day on FIT), patient retries and resumable parts for every bulk fetch, and an on-demand resumable quote cache.
σ30 is floored at 1 bp / minute. R unit w = max(10 bps, 2 σ30 √H), H = minutes to the exit for time stops and to 15:55
for TC and the path exits.

## FIT iteration (in sample; `explore10.py`, `fittick10.py`, tables in `out/`)
- **Grid (directions 1-3):** sel {comp, agap} × K {5, 10, 20} × score {abs, rank} × 6 times × 3 θ × agree {0, 1}
  × N {1, 2, 3} × pair {none, bal, spy, sec} × 10 exits = **51,840** cells. **287 positive; none with t ≥ 2; best
  t = 0.98** (n = 155-166). With 51,840 tries on 168 days, t ≈ 1 is what chance alone gives.
- **Marginals (mean over cells with n ≥ 30):** N = 1 / 2 / 3 → −0.054 / −0.053 / −0.052R (concentration does not
  raise the per-trade mid move); θ and all-four agreement change nothing systematic. Pair none −0.047, bal −0.047
  (green days 27 % vs 36 %: fewer trading days), spy −0.057, sec −0.060 (the hedge leg costs ≈ 0.010-0.013R a trade
  on FIT, mostly the market drift it gives away plus its own costs; green days do not rise). Exits: TC −0.039,
  ST −0.038, TR3 −0.039, TR2 −0.039, T240 −0.049, TR1 −0.055, VW −0.051, T120 −0.073, T60 −0.095 — trailing and
  VWAP-loss exits do not beat holding to 15:55; short holds pay more cost per R. 10:00 entries are the least bad
  (−0.037R).
- **Order type (`out/fit_ticks.json`, 5 candidates × 14 variants = 70):** marketable limits change R by
  ≤ 0.001R (91-96 % of them are marketable on arrival). Limit-at-mid + chase adds +0.002..+0.005R a trade; mid +
  skip fills 65-84 % and loses the best trades (R falls). Resting fills are adversely selected: the mid 60 s later is
  −6.6 bps (N) / −8.3 bps (P) against filled mid orders and +39 / +36 bps in favour of the unfilled ones — the round-8
  finding again.
- **Trials this round:** 51,840 + 70 + 6 frozen = **51,916**. Cumulative about 3,081,699 → **about 3,133,615**.
- **Expectation:** nothing on FIT approaches the bar. The six are the best representative of each direction on FIT
  (with neighbouring θ / exit cells within ≈ 0.2 t of each), registered to measure each direction honestly on CHECK
  and T2, not because they passed.

## Frozen configs (`out/configs10.json`; FIT in sample, LIVE-L)
| Config | Direction | Rule | FIT n | Trades/day | FIT R (t) | Green days | Rand-entry p95 |
|---|---|---|---|---|---|---|---|
| R10A | 1 + 3 | top 5 by comp; rank score at 10:15; θ 0.5; N 1; trail 2 σ√60 (else 15:55); market entry | 166 | 0.99 | +0.019 (0.98) | 52 % | −0.003 |
| R10B | 1 + 4 | top 10 by \|gap\|; rank score at 11:00; θ 0.7; all four agree; N 1; hold to 15:55; **limit at mid, rule N, chase after 60 s** | 155 | 0.92 | +0.037 (1.13) | 45 % | −0.002 |
| R10C | 2 | as R10F + **sector-ETF hedge** (ratio beta60 to the ETF); hard stop 0.5 R (else 15:55) | 155 | 0.92 | +0.025 (0.79) | 45 % | −0.017 |
| R10D | 2 | top 5 by comp; rank score at 11:00; θ 0.5; **balanced: 1 long + 1 short** (no trade unless both); hard stop 0.5 R | 124 | 0.74 | +0.009 (0.37) | 20 % | −0.004 |
| R10E | 1 + 3 | top 5 by comp; abs score at 11:30; θ 0.55; N 3; trail 3 σ√60 (else 15:55) | 353 | 2.10 | +0.008 (0.33) | 45 % | −0.016 |
| R10F | 1 (reference for 4) | as R10B with a market entry | 155 | 0.92 | +0.031 (0.96) | 44 % | −0.002 |

FIT best-day shares are high (R10A 28 %, R10B 45 %, R10C 67 %, R10D 84 %, R10E > 100 %): every FIT record leans on a
few days. Indicators per config: 4 momentum inputs + the in-play score (+ the hedge ETF for R10C).

## Bars (each split separately; a pass needs CHECK and T2)
- **Strict:** R > 0 with day-clustered t ≥ 2.5; ≥ 60 % green days; ≥ 70 % green weeks; ≥ 75 % positive months;
  positive mean R on SPY up / down / flat days (±0.3 % open → close); best-day share < 20 %; R above the p95 of the
  random-entry control (same traded names, random decision time in 10:00-11:30, random side, same exit rule and hedge,
  market-entry pricing, 200 reps); for R10B its market-entry R must also clear that p95. Days without trades count as
  not green.
- **SOLID (information):** R > 0, t ≥ 2, ≥ 55 % green days, ≥ 60 % green weeks, annualised Sharpe ≥ 1.5.
- **Also reported:** LR8 + spread, random-direction control (same entries, stock-leg side flipped), mid / spread /
  cost / hedge components, deflated Sharpe over about 3,133,615 trials, long / short, avg R without the best day,
  per-criterion misses, and direction contributions (R10B − R10F = order type; R10C vs R10F = hedge + stop).
- **Rule-change context:** bench simulation under today's cost rules over every window; LR8 fee rates went live
  2026-11-12, inside CHECK, and are applied uniformly. No live ledger change touches these rows.

## Scoring procedure
For CHECK and T2: `data10.py SPLIT` (same pool spec as FIT: top 20 by comp and by agap), `feat10.py SPLIT`,
`final10.py SPLIT prep` (quotes for every traded name-day's window entries and exits, hedge ETF quotes, R10B ticks),
then `final10.py SPLIT score` once.
