# STEADY_1201 ROUND 8 — pre-registration: provide liquidity on the reversal signal (2026-12-02)

Educational only — not financial advice. Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (1-minute bars, SIP quotes, SIP trades). No secrets written. Locked block
2024-11-01..2025-02-28 is never requested (asserted in every fetch and load).

Written after the FIT iteration and **before any CHECK or T2 bar, quote or trade was requested**. CHECK
(2025-10-01..2026-11-27) and T2 (2023-01-03..2024-09-13) are each scored once with `final8.py`, after the hashes in
`PREREG.sha256` are re-verified.

## Hypothesis
Short-term reversal (the only signal stable across FIT / CHECK / T2 in round 7) buys what just fell, which is where a
resting bid gets filled. If the fills are not adversely selected, posting at the NBBO earns the spread instead of
paying it and could turn the ~−0.03R taker result positive.

## Sample (fixed before data, `days8.py`, `out/days.json`)
40 random full sessions per split (seed 8 / 9 / 10 for FIT / CHECK / T2), half days and the locked block excluded,
from the Alpaca SPY daily calendar. Pools: FIT 169, CHECK 289, T2 424 sessions.

## Signal (pre-registered simple reversal score; frozen, no fitting)
The round-4 300-stock universe (today's liquid names: T2 is survivor-biased, which would flatter results). At the
close of each decision bar, over the eligible names (price ≥ $5, ≥ 20 of the last 30 bars traded):
S = −mean of the centred cross-sectional percentile ranks of: 1m close location, 5m close location, 5m body /
(σ30·√5), Wilder RSI(2) on 1m closes, 15m return / (σ30·√15). High S = closed weak = long candidate.
This is the R7E feature family with sign-consistent equal weights. R7E itself is not used: its Hunch-pressure input
needs the Hunch pipeline and its FIT coefficients have a mixed sign on 5m close location.
- **T5 set:** 10:00 10:30 11:30 13:00 14:30 (round-7 times); top 5 long / bottom 5 short, plus 3 random names with a
  random side (control).
- **F5 set:** every 5 minutes 10:00..15:00; top 2 / bottom 2.

## Execution simulation (`r8lib.simulate`, real SIP quotes and trades)
- Post at Ta = bar close + 2 s, at the NBBO bid (long) / ask (short) prevailing at Ta (newest quote with timestamp ≤ Ta).
- Queue ahead = displayed NBBO size at Ta in shares. Quote sizes are round lots × 100 before 2025-11-03 and shares
  after (`out/size_units.txt`). Our size = ceil($10,000 / price).
- Fill rules, lit (non-TRF) regular prints strictly after Ta:
  - **N (primary):** a print through our price, or cumulative volume printed at our price ≥ ahead + our size.
  - **P (pessimistic):** only a print through our price by ≥ $0.01.
  - **NL (latency check):** N, ignoring prints in the first second.
- Cancel after C ∈ {2, 5, 10} min; unfilled = no trade.
- Exit on the clock at decision + H (5 / 15 / 30 / 60 min or 15:55):
  - **P:** post at the opposite quote with the same rule, 2-minute timeout, then market.
  - **M:** market.
- One open position or pending order per symbol; a busy symbol passes to the next-ranked name.
- **Costs:** the spread is inside the simulation. The LIVE-L non-spread components are charged in full: 1 bp cushion,
  max(1 bp, $0.01) exit, SEC/TAF/CAT, LIVE-L b × w slippage, and 1.2 bp borrow on shorts.
  - **No exchange rebates** (Alpaca retail accounts do not receive them).
  - Information only, 'adj': cushion and half of b × w are dropped on each leg that filled passively.
- R unit w = max(10 bps, 2·σ30·√H).

## FIT iteration (in sample; `explore8.py`, `cond8.py`; full tables `out/explore_fit.csv`, `out/cond_fit.csv`)
- 106 grid cells (T5: K 1/2/5 × C × H × exit; F5: K 1/2 × C × H ≤ 30 × exit), **all negative**:
  −0.061R (t −2.7) at best, −0.33R at worst.
- 60 conditional cells (spread in ticks, queue ratio, rank, side) and 2 bar-IC diagnostics: no bucket positive after
  costs. The best 'adj' bucket is +0.001R.
- **Why it fails on FIT:**
  - The bar IC of S is +0.039 (15 min, t 6.8), but the **mid-to-mid** move of all signal orders is ≈ 0 (−1.7 to
    +1.2 bps), the same as random names. The bar-level reversal is mostly bid-ask bounce.
  - Filled orders: the mid moves −4 to −7 bps against us. Unfilled orders: +16 to +30 bps in our favour. Adverse
    selection eats the ~2-4 bps of spread captured.
  - Fill rate 62 % (C 2) to 82 % (C 10).
- Trials this round: 106 + 60 + 2 + 5 frozen = **173**. Cumulative about 3,074,356 → **about 3,074,529**.

## Frozen configs (`final8.CFG`; FIT in-sample R / t, rule N)
| Config | Set | K/side/time | Cancel | Hold | Exit | FIT R (t) | FIT P-rule R | FIT fill |
|---|---|---|---|---|---|---|---|---|
| R8A | T5 | 5 | 2 min | 15:55 | passive → market | −0.077 (−5.3) | −0.080 | 64 % |
| R8B | T5 | 1 | 2 min | 15:55 | passive → market | −0.061 (−2.7) | −0.061 | 63 % |
| R8C | T5 | 5 | 10 min | 30 min | passive → market | −0.121 (−8.5) | −0.135 | 82 % |
| R8D | F5 | 2 | 5 min | 15 min | passive → market | −0.188 (−18.7) | −0.210 | 73 % |
| R8E | T5 | 5 | 5 min | 60 min | market | −0.118 (−8.2) | −0.129 | 75 % |

R8B is the best FIT cell. The others are registered to cover the cancel / hold / exit / frequency space, not because
they did well. All are expected to lose.

## Bars (each split separately; a pass needs CHECK and T2)
- **Strict:** R > 0 with day-clustered t ≥ 2.5; ≥ 60 % green days; ≥ 70 % green weeks; ≥ 75 % positive months;
  positive on SPY up / down / flat days (±0.3 % open → close); best-day share < 20 %; R above the p95 of the
  random-direction control (same names and times, random side, same execution, 200 reps).
- **SOLID (information only):** R > 0, t ≥ 2, ≥ 55 % green days, ≥ 60 % green weeks.
- Each is reported under rule N (primary) and rule P (pessimistic queue).
- With 40 sampled days, weeks and months hold 1-3 sampled days each.
- Also reported:
  - fill rate;
  - adverse selection: market-entry gross of filled vs unfilled orders, and post-fill mid drift;
  - gross / spread captured / cost / net by hold;
  - the random-name control;
  - the NL latency variant;
  - deflated Sharpe over about 3,074,529 trials;
  - the bar IC vs the mid-to-mid move;
  - per-criterion misses.
