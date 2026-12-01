# EDGE_37DAY — long entry signals for a 3-7 day hold (pre-registration, 2026-12-01)

*Educational only — not financial advice. Research only: no order, no setup, exit, config, account, assignment or
ledger change. Written and committed before any outcome was computed.*

## Question (owner 2026-12-01, options research)
Which simple LONG entry signals on SPY / QQQ / IWM / DIA, the major sector ETFs and ~80 blue chips are followed by an
underlying move over the next 3-7 sessions that is big, fast and reliable enough to matter for buying calls?
This study measures the underlying only (stock/ETF, costs in); an option P&L is modelled for information only.

## Prior work (cited, not redone)
- Intraday setups ~0 edge after costs (exploration 11-27, research/solo_1130, research/turns_1130).
- turns_1130 clock D: after a 2-ATR stretch down, long next open, +1/-1 ATR over 5 days: FIT gross +0.112R / net
  +0.021R; drift ~0.13 ATR over 5 days. C3 below re-scores it on daily SIP bars over a longer history.
- ultimate_1119 round 5/6: long mean-reversion worked 2025-26, failed 2023-24 (regime dependence) -> C8 adds a regime
  filter, and every config is shown by split.
- research/forward/month_end (MEREB1) and research/forward/idx_dip are intraday SPY rules; C4 / C6 are multi-day
  versions of the same ideas (index dip, month turn), not the same rules.
- Earnings dates are not available locally for history (mcf/data/earnings.py is a live, per-day lookup), so true
  post-earnings drift is SKIPPED; C7 is a gap-and-hold proxy (big gap up on heavy volume), stated as a proxy.

## Data
- Daily SIP bars, adjustment=all (splits + dividends), Alpaca market-data GET (fetch.py). 96 symbols: 79 blue-chip
  stocks + SPY QQQ IWM DIA XLK XLF XLE XLV XLY XLP XLI XLU XLB XLRE XLC SMH + VIXY (signal input only).
  All except SPY are in data/universe.csv. Survivorship: today's blue chips applied to the past (winners over-represented)
  - this inflates raw long returns for every config AND the base rate equally; the excess-over-base metric removes most of it.
- **Locked block 2024-11-01..2025-02-28 is never requested** (two fetch windows around it; asserted absent).
  Indicators run on the series with the block removed: the first session after the gap has no prior-close-based
  value (no day return, true range = high-low), and no event is taken in the first 20 sessions after the gap.
  An event whose forward window would cross the gap is dropped.
- Splits by signal date: EARLY 2016-01-04..2022-12-30; T2 2023-01-01..2024-09-30; FIT 2024-10-01..2024-10-31 +
  2025-03-01..2025-09-30; CHECK 2025-10-01..2026-11-27 (forward windows may run to the last bar 2026-11-30;
  events without a full 7-session forward window are dropped).

## Trade definition (same for every config)
- Signal computed on day t's daily bar (close). **Entry = next session open** (primary, realisable). Same-day close
  entry (a proxy for buying at 15:45) is reported for information only.
- Hold k sessions: exit at the close of the k-th session counting the entry session as 1. k in {3, 5, 7} (1, 2 info).
- **Costs (stock/ETF version): 5 bp per side (10 bp round trip)** on every trade, ETFs and stocks alike (conservative
  for these names).
- De-duplication: a config fires on a symbol only if it did not fire on that symbol in the prior 5 sessions.
- Eligibility: >= 200 prior sessions in the (gap-removed) series and the 20-session rule above.

## Configs (10, fixed; N = 10)
| # | Name | Rule on day t (long) | Names |
|---|---|---|---|
| C1 | RSI2-200 | close > SMA200 and RSI(2) < 10 | all 95 |
| C2 | 3DOWN-50 | close > SMA50 and 3 lower closes in a row (c_t < c_t-1 < c_t-2 < c_t-3) | all |
| C3 | STRETCH2 | close <= HH10 - 2 x ATR14 (HH10 incl. today), first day of the episode | all |
| C4 | IDX-DIP | SPY/QQQ/IWM/DIA only: own close-to-close <= -1.0% and VIXY close-to-close < +10% | 4 index ETFs |
| C5 | BRK20V | close > max(prior 20 closes), volume >= 1.5 x prior-20 average, close > SMA50 | all |
| C6 | TOM | t = 3rd-last trading session of the month (entry at the open of the 2nd-last) | all |
| C7 | GAPGO | gap up >= max(2%, 1 x ATR14), close >= open, volume >= 3 x prior-20 average (earnings proxy) | 79 stocks |
| C8 | RSI2-REG | C1 and SPY close > SPY SMA200 | all |
| C9 | DIPDAY-STRONG | SPY close-to-close <= -1.0% and VIXY < +10% (C4's SPY day) and the name's close > SMA50 | all |
| C10 | RSI2-CONF | close > SMA50, RSI(2) on t-1 < 10, and close_t - close_t-1 >= 0.5 x ATR14 (an up day confirms) | all |
ATR14 = simple mean of true range over 14 sessions; RSI = Wilder; SMA on closes. The trading-month calendar is the
SPY session list (a known exchange calendar, not future prices).

## Metrics (every config, every split)
1. Net return % at k = 3 / 5 / 7 (mean, median, share > 0) and in ATR units.
2. **Excess over base rate** = event net return - mean net return of ALL eligible symbol-days of the same symbol in the
   same split (= expected result of a random entry day on the same name). Base-rate hit rates shown alongside.
3. Barrier hits within 5 and 7 sessions from the entry open (daily high/low; a day touching both = against):
   +0.5 / +1 / +2 ATR before -1 ATR; +1% / +2% / +3% before -1 ATR.
4. Speed: max favourable excursion (MFE, highest high vs entry) over 7 sessions, the session it occurs, and the share
   of events whose +1 ATR touch happens by session 1 / 2 / 3.
5. Breadth: share of names (>= 5 events) with positive mean excess. Concentration: best-week share of total excess,
   mean excess without the best week. Clustering: cluster-robust t by signal ISO-week.
6. Information only: a Black-Scholes ATM call (expiry 10 sessions after entry, IV = 1.15 x 20-day realised vol,
   r = 0, round-trip spread 4% of premium for ETFs / 8% for stocks), sold at the k-session close. Model-priced, not
   real quotes; IV is usually higher than this around selloffs, so this flatters dip-buying calls.

## Pass bar (fixed now; primary metric = k = 5 net excess over base)
- **SURVIVES** = mean k=5 net excess > 0 in CHECK AND in T2, and mean k=5 net return > 0 in CHECK AND in T2.
- **STRONG** = SURVIVES and pooled CHECK+T2 cluster t of k=5 excess >= max(1.5, sqrt(2 ln 10)) = 2.15, and best-week
  share < 50% with excess without the best week > 0, and breadth > 50% of names.
- EARLY sign reported as support (not required: older regime). FIT reported (no selection happens: configs are fixed).
- Ranking = pooled CHECK+T2 cluster t of k=5 excess. Every config is reported, failures first.
Rule-change context: research on history only; no ledger rule applies to these hypothetical trades.

*Educational only — not financial advice.*
