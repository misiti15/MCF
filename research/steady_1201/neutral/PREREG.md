# STEADY-1201 round 2 / market-neutral leg: pre-registration (committed before any finalist is scored on CHECK or T2)

*Educational only — not financial advice.* Research only. No config, setup, account, assignment or ledger change, and no
orders. Alpaca was used for GET market data only: 1-minute SIP bars for 2026-11-05..11-27, which the caches lack
(`fetch_tail.py`). No secrets were written. The locked block 2024-11-01..2025-02-28 is dropped in the loader
(`../mechanism/common.load`) before any frame is used, and every table asserts it is absent.

## Splits (fixed, same as round 1)
- **FIT:** 2024-10 and 2025-03..2025-09. All iteration happened here, with an internal walk-forward: selection on
  FIT-A (2024-10 + 2025-03..06), read on FIT-B (2025-07..09).
- **CHECK:** 2025-10-01..2026-11-27. **T2:** 2023-01-03..2024-09-30. Each finalist is scored on them **once**, by
  `score.py`, after this file is pushed.

## Universe (point-in-time, `univ.py`)
- For each month M, only the 60 sessions before M's first day are used. Stocks only: ETFs, ETNs and leveraged products
  are excluded by name and by list; GOOG is dropped as the dual class of GOOGL.
- **A, the low-cost zone:** median close $10-60, median dollar volume ≥ $40M, top 40 by median 5-minute range in bps.
- **B, liquid large caps:** median close ≥ $20, top 40 by median dollar volume, not already in A.
- 80 names a month, 247 distinct names over 2023-01..2026-11.
- Survivorship caveat: the pool is the cached symbol set (469 names with 2022-10..2024-09 bars, 1,226 with 2024-09..
  2026-11 bars). It was assembled in 2026, so T2 can carry survivorship bias. That bias is in the universe, not in the
  signal.

## Hedge and residual (point-in-time, `gen_events.prep_days`)
- **Hedge ETF per stock-month:** the candidate with the best R² of 5-minute returns over the prior 40 sessions. The
  candidates are SPY QQQ IWM XLK XLF XLE XLV XLI XLY XLP XLU XLB XLC XLRE SMH SOXX XBI IBB KRE KBE ITB XHB URA XME XOP OIH
  GDX GDXJ IGV ARKK KWEB FXI JETS ITA IYR ICLN CIBR IBIT COPX SLV GLD TAN; an ETF needs ≥ 30 sessions of data to qualify.
- **β per day:** OLS of 5-minute returns over the prior 20 sessions, clipped to [0.2, 3].
- **Residual sigmas, from the prior 20 sessions:**
  - σ1: 1-minute residual sd;
  - σD: daily close-to-close residual sd;
  - u = σ1·√30, the 30-minute residual sd.
- **Volume profile:** the mean volume per minute slot over the prior 20 sessions.
- **Residual since the open:** R_t = (S_t/S_open − 1) − β(H_t/H_open − 1). **Overnight residual gap:** the same quantity
  from the prior close to the open.

## Trade mechanics (all finalists)
- **Signal and entry:** the signal is read on the close of minute t. Both legs fill at the open of t+1: long or short
  the stock, the opposite side of the ETF × β.
- **Exit monitoring:** pair P&L = side·[(S/S0 − 1) − β(H/H0 − 1)], checked on minute closes. A stop or target that
  triggers on minute j fills at the open of j+1.
  - Stop at −k·u.
  - Target at +f·|signal deviation|: the residual since the open (family X), or the window residual (family E).
  - Time stop after T minutes, and flat at the 15:55 open.
  - Half days are skipped.
- **Overlap:** one position per stock at a time.
- **R:** 1R = k·u, the residual stop distance in bps of stock notional.

## Costs
- **LIVE-L, both legs (the pass bar).** `research/primshorts_1126/cells_live.json`; cost bps = a + b × width.
  - Each leg uses its own price bucket and its own width: k × that leg's 30-minute raw sd.
  - Exit kind: stop → stop cells; time or target → market cells (a pair target is closed with market orders).
  - Pair cost (bps of stock notional) = stock leg + |β| × ETF leg.
- **Secondary, not for the pass:** LR8 (`mcf/costs.py` live model fees) plus the median quoted spread per symbol
  (`../mechanism/spreads_by_symbol.csv`), for both legs.

## Finalists (7), exact rules (`finalists.json`)
Side "cont" = trade in the direction of the residual move. Side "rev" = trade against it.

Filters (s = sign of the residual move):
- vr12: volume since the open / the prior-20-day profile ≥ 1.2.
- vr15: the same over the signal window, ≥ 1.5.
- grpA: the stock is in universe group A that month.
- brd_op: s·(share of hedge ETFs above their open − 0.5) < −0.1.
- spy_op: s·(SPY return since the open) < −10 bps.
- gap_al: s·(overnight residual gap / σ, the family's unit) > 0.3.
- r2lo: hedge R² < 0.4.
- rvlo: SPY prior-20-day realised-vol percentile (over the prior 250 sessions) < 0.5.

| ID | Family | Trigger | Filters | Side | Exit |
|---|---|---|---|---|---|
| N1 | X (fixed times) | \|R_t\|/σD ≥ 1.0 at the 10:59 or 11:29 close | vr12 + grpA + brd_op | cont | k=3, f=1.0, to 15:55 |
| N2 | X | same | vr12 + grpA + spy_op | cont | k=3, f=1.0, to 15:55 |
| N3 | X | same | vr12 + grpA + spy_op | cont | k=6, f=1.0, to 15:55 |
| N4 | X | \|R_t\|/σD ≥ 1.0 at the 10:29, 10:59 or 11:29 close | vr12 + grpA + spy_op | cont | k=3, f=1.0, to 15:55 |
| N5 | E (crossings) | open-anchored z = R_t/(σ1√(t+1)) first crosses 2.5 (re-armed below 1), 09:45-15:30 | gap_al + grpA + brd_op | cont | k=1.5, f=1.0, T=60 |
| N6 | E | 60-minute z = ΔR₆₀/(σ1√60) crosses 2.5, 10:30-14:00 | gap_al + brd_op + r2lo | cont | k=3, no target, T=90 |
| N7 | E | 60-minute z crosses 3.5, 10:30-14:00 | vr15 + rvlo + grpA | rev | k=1.5, no target, T=60 |

FIT (in-sample, selected from the counts below; LIVE-L): N1 +0.157R, t 2.40, 52% green days, 2.5 trades/day ·
N2 +0.141R, t 2.22, 56% · N3 +0.065R, t 2.02, 59% · N4 +0.107R, t 1.85, 56% · N5 +0.119R, t 1.19 · N6 +0.068R, t 1.19 ·
N7 +0.038R, t 0.56. **None meets the green-day bar even in-sample**, so a pass is not expected. They are scored because
they are the best FIT structures, and the honest out-of-sample read is the point.

## Pass bar (on CHECK and on T2, LIVE-L)
1. Net R/trade > 0 with day-clustered t ≥ 2.5.
2. Green days ≥ 60%.
3. Green weeks ≥ 70%.
4. Positive months ≥ 75%.
5. Mean R > 0 on SPY up (≥ +0.25%), down (≤ −0.25%) and flat days.
6. Best-day share of total R < 20%.
7. Mean R above the 95th percentile of **both** controls:
   - random-side (500 draws, each trade's side set by coin flip, same exit rule);
   - random-entry (200 draws, each trade replaced by a random event of the same family on the same date, same exit
     rule, random side).

**Near tiers (reported, not passes):**
- "near": all except one of criteria 2-4 within 5 points.
- "positive": R > 0 with t ≥ 1.5 on both splits.

Also reported: deflated Sharpe over the cumulative config count, overlap violations, LR8 + spread, and gross / cost in
bps.

## Count
This round evaluated **3,058,020** configurations on FIT:
- scan1: 288;
- descriptive scans 2/3/5: 370, counted conservatively;
- scan4: 480;
- greedy search: E 62,223 and X 41,843;
- netting scan6: 720;
- exhaustive search2: X 1,298,880 and E 1,653,120;
- neighbourhood scan7: 96.

Cumulative ≈ 10,175 → **3,068,195**. The configs are highly correlated, so the effective number is far smaller.
The deflated Sharpe uses the raw count, which is conservative.
