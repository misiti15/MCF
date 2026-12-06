# Options workup: MCF as an indicator for intraday option plays (2026-12-06)

**Educational only — not financial advice.**
This is research and a report only: no orders, no trading code, no automation, and no config, ledger or assignment changes.
Data came from Alpaca market data (GET only). The locked block (2024-11-01..2025-02-28) was never read.
The pre-registration (e201efc72a) was pushed before any score.
Configurations / cells tried: 206, of which 0 passed. The running total across all research is about 65,200.
Visual board: https://claude.ai/artifact (see the owner inbox, 2026-12-06).

## 1. The honest bottom line
1. **MCF's signals have no edge to hand over.**
   - 3,092 live trades were repriced as real options in 12 structures. Every structure lost after costs: −8% to −33% of money at risk per trade.
   - The same trades in stock lost −0.15R to −0.34R.
2. **The toll decides it.** Spreads and time decay cost 3–25 points of premium per trade.
   - The top-20 setups made +0.15R per trade in stock.
   - As 0.50-delta weekly options they made +7.4% before costs and −0.9% after.
3. **MCF readings predict how BIG the rest of the day will be, not which WAY it goes.**
   - SPY's range after 09:50 was 0.70 ATR on quiet mornings vs 1.06 ATR on busy ones. Same sign in 2021-22, 2023-24 and 2025-26, t ≈ 10.
   - 0 of 34 direction cells passed.
4. **Option prices already charge for that size.**
   - Choosing condor vs straddle by the reading did not pay: 5 of 48 cells had a consistent sign, none with t ≥ 2.
   - Selling same-day SPY/QQQ premium made +4% to +7% before costs and −6% to −12% after.
5. **Same-day trades really do remove overnight risk.**
   - On earnings days, 67% of a stock's daily variance happens in the overnight gap.
   - 5%+ gaps happen on 30% of earnings days vs 1.7% of normal days.
   - If you trade options at all: same day only, A/B-list names, small fixed size, paper first.

## 2. Structure comparison (Live trades 10-06..12-04, 42 sessions, 64 liquid names)
Source: option-bar repricing using Alpaca OPRA 1-minute bars.
Cost model: measured spread × 1.5, plus $0.05 per contract per side. "Tight" = half the measured spread.

| Structure | n | After costs | Tight | Before costs | Win % | Day t | Stock R (same trades) |
|---|---|---|---|---|---|---|---|
| Long 0.50Δ, same day | 794 | −21.5% | −17.2% | −14.8% | 39% | −4.9 | −0.21 |
| Long 0.70Δ, same day | 746 | −16.7% | −10.5% | −7.1% | 41% | −4.9 | −0.17 |
| Debit spread, same day | 622 | −29.8% | −18.0% | −10.9% | 33% | −7.4 | −0.20 |
| Credit spread, same day | 707 | −9.6% | −5.4% | −3.1% | 52% | −4.8 | −0.16 |
| Long 0.50Δ, 1-7 days | 2,375 | −10.6% | −5.6% | −2.9% | 35% | −9.2 | −0.19 |
| Long 0.70Δ, 1-7 days | 1,134 | −12.8% | −5.5% | −1.5% | 28% | −14.2 | −0.17 |
| Debit spread, 1-7 days | 1,875 | −25.4% | −10.8% | −2.0% | 11% | −28.4 | −0.19 |
| Credit spread, 1-7 days | 1,759 | −8.5% | −3.7% | −1.1% | 22% | −11.6 | −0.17 |
| Long 0.50Δ, 14-28 days | 675 | −13.8% | −5.7% | −1.1% | 16% | −23.5 | −0.20 |
| Long 0.70Δ, 14-28 days | 310 | −19.4% | −8.7% | −2.4% | 8% | −23.3 | −0.34 |
| Debit spread, 14-28 days | 296 | −33.4% | −14.8% | −1.6% | 1% | −22.1 | −0.24 |
| Credit spread, 14-28 days | 332 | −11.9% | −4.7% | −0.2% | 5% | −12.4 | −0.14 |

**Top-20 setups** (picked on their own live record, so these numbers flatter):

| Structure | n | After costs | Before costs | Stock R |
|---|---|---|---|---|
| Long 0.50Δ, 1-7 days | 226 | −0.9% | +7.4% | +0.151 |
| Credit spread, same day | 63 | +0.1% | +5.7% | +0.060 |

**SPY/QQQ same-day premium** (633 sessions each, 2024-02..2026-12-04, entry 09:50, exit 15:55):

| Structure | SPY after / before costs | QQQ after / before costs | Win % |
|---|---|---|---|
| Long straddle | −5.9% / −3.0% | −5.9% / −3.4% | ~34% |
| Short iron butterfly | −11.7% / +4.1% | −7.1% / +7.2% | ~43% |
| Short iron condor | −9.3% / +5.0% | −6.1% / +6.4% | ~53% |

- The short structures' average loss was about −72%, and the worst was −130% of money at risk.

**Time decay of a same-day SPY straddle bought at 09:50** (share of its 09:50 time value left):

| 10:30 | 12:00 | 14:00 | 15:55 |
|---|---|---|---|
| 66% | 35% | 15% | 4% |

**Break-even move for a 0.50Δ option after costs, on a ~1-hour trade:**
- same day: +0.47%
- weekly: +0.77%
- The stock went the trade's way only 47–49% of the time.

## 3. Why intraday only (daily bars 2021..2026-12-04, 1,620 names, Nasdaq earnings calendar)
Share of daily variance that happens in the overnight gap:

| Group | Share |
|---|---|
| Normal-day stocks | 32% (rising 28 → 31 → 36%) |
| Earnings days | 67% |
| SPY/QQQ/IWM/DIA | 35% |

- Gaps of 5% or more: 1.7% of normal days vs 30% of earnings days.
- Only 18% of 5%+ gaps fall on earnings days. Most big gaps are surprise news, so the fix is being flat every night, not just avoiding earnings.

## 4. Indicator findings
- **Size readings work:**
  - opening range 09:30–09:50 vs ATR: SPY t ±10, QQQ t ±8;
  - gap vs ATR;
  - the flat-open / 09:50-flat day type: t −4.5;
  - SPY flat vs its open at 09:50: t −3.6.
- **Direction readings do not:**
  - 0 of 34 direction cells pass;
  - the 09:50 drift continues only 54% of the time;
  - the Compass at 10:00 had too few live days (17) to judge.
- **Options already price in the size:** SPY's actual move was a median 0.73× the move implied by the straddle, and beat it on only 35% of days.

## 5. Morning routine (not validated: paper-trade 30+ logged trades first)
- **Before 09:30:** check for FOMC / CPI / payrolls or earnings today. Use A/B-list names only, starting with SPY / QQQ / IWM.
- **At 09:50:** read the SIZE of the day.
  - Opening range / ATR14: SPY low ≤ 0.23, high > 0.34.
  - Gap / ATR: low ≤ 0.17, high > 0.40.
  - Day type.
  - A direction counts only from a setup with positive avg R both with and without its best day, over 30+ trades.
- **Which structure:**

| Situation | Structure |
|---|---|
| Proven direction | ~0.70Δ, 1-7 day expiry |
| Direction, small defined risk | Credit spread on the adverse side |
| Quiet day, no direction | Nothing, or a small SPY/QQQ condor |
| Busy day, no direction | Nothing |

  Never use debit spreads or lottery tickets (cheap far out-of-the-money options).
- **Entries:** 10:00–12:00. Use a limit at the mid and chase after ~5 minutes. Live spread under 2% for ETFs, under 5% for stocks.
- **Exits:** +50% target / −50% stop. For credit trades: take 50% of the credit, stop at 2× the credit. Time stop of 60 minutes for same-day options. Everything closed by 15:55.
- **Sizing:** max loss per trade 0.25–0.5% of the account; 1% daily loss limit; at most 3 positions; one per underlying.

## 6. Ticker list (12-04 at-the-money spread of the nearest weekly)
- **A (≤ 3%):** ARM, SPCX, BE, SPY, XOM, NBIS, MSTR, QQQ, SKHY, IWM, IBIT, SNDK.
- **B (3–6%):** NFLX, TLT, PLTR, AVGO, PANW, MRNA, NVDA, ORCL, V, INTC, TGT, HOOD, GOOG, JPM, IREN, USO, CRWD, SMCI, AMD, APP, MARA.
- **C (6–10%):** 31 names incl. AAPL, AMZN, META, TSLA, MU, TQQQ, SOXL.
- **D (> 10%):** 478 names. No weekly options: 994.
- Only ~10% of MCF's live trades are on A/B/C names.

## 7. Rules never to break
1. No overnight holds.
2. Never sell naked options.
3. The premium is the bet: size it at 0.25–0.5% of the account.
4. 1% daily loss limit, then stop for the day.
5. Limit orders only; no D-list names.
6. No lottery options.
7. Get out of a same-day option within an hour if it isn't working.
8. Trade 09:50–15:00 only; be flat by 15:55.
9. Skip trading, or halve size, on event days.
10. Paper first. Judge by average return and average without the best day, not by win rate.
11. Options are leverage, not edge.

## 8. What would make it better
- Historical option bid/ask, or a recorded midday snapshot job (GET only).
- A forward paper log of this routine.
- A real stock edge first (positive on T3/T2 and live), then reprice it with code/a1_price.py.
- SPX/XSP index options.
- Earnings report times (before open vs after close).
- More live Compass days.

## Data limits
- **Bid/ask and costs:**
  - Alpaca has no historical bid/ask, greeks or IV; option bars start 2024-01-18.
  - Costs come from the 12-04 closing snapshot, cross-checked against 12-02 midday at ×0.95. They may be overstated intraday; the "tight" column is the optimistic bound and is still negative.
- **Exit prices:** 9–16% of same-day and weekly exits are model-priced (46–61% for 14-28 day expiries). Averages using traded prices only are within ~3 points.
- **Live window:** 42 sessions in one regime. Rule changes inside it: ARENA (12-02) and HALT-SCALE (12-03).
- **Scoring fixes before the verdict:** verticals were clamped to their width, and the 0DTE leg spread was capped at $0.10. Verdicts were unchanged.
- **Engine:** an option repricer built on the options_1201 library. No new stock simulator.

*Educational only — not financial advice.*
