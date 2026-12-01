# OPTIONS translation — pre-registration (written 2026-12-01, before any option price was fetched or scored)

*Educational only — not financial advice.* Research only. Read-only GET calls to data.alpaca.markets (market data);
no trading endpoints, no orders, no secrets in files. The locked block 2024-11-01..2025-02-28 is never requested
(`optdata.assert_not_locked` on every call); any event whose entry, path or exit touches it is dropped.

## Question
If the long signals that survived (or nearly survived) edge_12day / edge_37day were traded with **calls** instead of
stock, which option choices at entry (delta, days to expiry, plain call vs call spread, exit rule, IV filter) do best —
and does any of them beat (a) the same option structure bought on random days and (b) just buying the stock?

## Universe (fixed): the 11 names whose option spreads the data scout measured as cheap
SPY, QQQ, IWM, NVDA, TSLA, AAPL, MSFT, AMZN, META, GOOGL, AMD. (Sector SPDRs, DIA, JPM, XOM, SMH excluded: 6-50% spreads.)

## Signals (taken as-is from the edge studies, no re-tuning)
- **1-2 day horizon — S12 = edge_12day C1** (RSI(2) < 10 and close > SMA50), entry at the signal-day close, exit at
  the close of the 2nd session after. C6 (C1 + SPY > its 50DMA) is reported as a subset, not a separate config.
- **3-7 day horizon — S37 = 2-ATR stretch** (close <= 10-day high - 2 x ATR14, first day of episode; edge_37day C3 =
  edge_12day C2), entry at the signal-day close, exit at the close of the 5th session after.
- **Control:** for every signal event, 2 random trading days on the same name in the same split (seed 1201), traded with
  the identical structure and rules. Random days may coincide with signal days.
- **Stock comparison:** the underlying bought/sold at the same 15:45-16:00 vwap prices, cost 1 bp + $0.01/share per side.

## Pricing
- **Primary (real prices): entries 2024-01-18 .. 2026-11-20**, Alpaca OPRA **15-minute option bars**; the price at a
  decision time = vwap of the 15:45-16:00 ET bar (treated as mid). Underlying spot = vwap of the same 15-min stock bar
  (raw, unadjusted). If the chosen contract has no trade in that bar, its IV is backed out from its latest earlier bar
  that day (vs the underlying vwap of that bar) and it is re-priced with Black-Scholes at the decision-time spot
  (`fallback` flag; share reported). If it has no bar at all that day, the IV from its last known bar is used.
- Contract choice at entry: Friday expiry nearest to entry + target calendar DTE (Thursday if that Friday is a market
  holiday; must expire after the exit date). Candidate strikes probed on a grid (K/S 0.88-1.15); each contract's
  delta = BS delta at its own implied vol (backed out of its entry vwap). Pick the traded contract nearest the target delta.
- **Costs (always in):** `optdata.round_trip_cost` logic per leg: half of `spread_pct(name, dte)` (scout table x 1.5
  stress) on entry and on exit, + $0.05/contract/side. Spread trades pay this on both legs.
- **Model check (secondary, not mixed into any score):** T2a entries 2023-01-03..2024-01-17 priced with Black-Scholes,
  sigma = RV20 x the scout's IV/RV ratio (SPY 1.25, QQQ 1.18, IWM 1.15, AAPL 1.11, MSFT 1.18, NVDA 1.02, others 1.15),
  with x0.8 and x1.2 bands; same costs.
- NVDA events whose hold spans the 2024-06-10 10:1 split are dropped.

## Grid — 22 configurations (fixed)
| # | Horizon | Structure | Delta | DTE (cal.) | Exit | IV filter |
|---|---|---|---|---|---|---|
| 1-6 | 1-2 day (S12) | long call | 0.70 / 0.50 / 0.30 | 7 / 14 | fixed (close of day 2) | none |
| 7-8 | 1-2 day | call debit spread long 0.65 / short 0.30 | - | 7 / 14 | fixed | none |
| 9 | 1-2 day | long call 0.50 | | 14 | +50% target / -50% stop on premium, checked on each 15-min bar vwap, else fixed | none |
| 10 | 1-2 day | spread 0.65/0.30 | | 14 | +50% / -50% of net debit | none |
| 11 | 1-2 day | long call 0.50 | | 14 | fixed | IV/RV20 at entry <= name's FIT median |
| 12-17 | 3-7 day (S37) | long call | 0.70 / 0.50 / 0.30 | 21 / 40 | fixed (close of day 5) | none |
| 18-19 | 3-7 day | spread 0.65/0.30 | - | 21 / 40 | fixed | none |
| 20 | 3-7 day | long call 0.50 | | 40 | +50% / -50% | none |
| 21 | 3-7 day | spread 0.65/0.30 | | 40 | +50% / -50% | none |
| 22 | 3-7 day | long call 0.50 | | 40 | fixed | IV/RV20 <= name's FIT median |

IV/RV20: IV of the chosen ~0.50 call at entry / 20-day close-to-close realized vol (adjusted daily bars). The threshold
is the median of that ratio over all FIT entries (signal + control) of the same name; applied to every split.

## Reported per config (signal and control side by side, by split T2 (real part) / FIT / CHECK and pooled)
n, avg net return on premium, median, win rate, worst trade, expectancy per $100 risked (= avg net return x 100,
since the premium is the most you can lose), stock return on the same days, best-week share of total P&L (one-big-week
check), per-name breadth (names with positive mean), fallback share.

## Verdict rule (fixed)
- **WORKS (weak):** pooled real-price mean net return > 0 **and** > the random-day control, with the signal-minus-control
  gap positive in both CHECK and (T2-real + FIT), and best week < 50% of total P&L.
- **STRONG:** additionally week-clustered t (signal-minus-control) >= 2.84 (one-sided 5% / 22 configs).
- Otherwise FAIL. The best config is named, but no rule is changed after scoring; any re-run for a bug is disclosed.

Configurations tried: 22 (+ subsets C6-only, ETF-only, and the BS model check reported descriptively, not scored).
Known gap: no historical earnings dates are available (Alpaca-only rule), so single-name holds may span earnings;
ETF-only results (no earnings) are shown as the clean check.
