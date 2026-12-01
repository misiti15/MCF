# EDGE_12DAY — pre-registration (frozen 2026-12-01, before any scoring)

*Educational only — not financial advice.* Research only: no orders, no config changes, Alpaca market-data GET only.
The locked block 2024-11-01..2025-02-28 is never requested (`optdata.assert_not_locked`).

## Question
Which LONG entry signals on liquid blue chips and major ETFs are followed by an underlying move over the next
1-2 trading days that is big, fast and reliable enough to matter for a short-dated call option? This study
measures the **underlying** only (plus a costs-in stock/ETF version). Option pricing is someone else's job; this
file supplies the move size and timing they need.

## Universe (fixed list, 81 names)
- ETFs (15): SPY QQQ IWM DIA XLK XLF XLE XLV XLY XLP XLI XLU XLB XLC SMH
- Blue chips (66): AAPL MSFT NVDA AMZN GOOGL META TSLA AVGO JPM V MA UNH LLY JNJ XOM CVX WMT COST HD PG KO PEP MRK
  ABBV BAC GS MS WFC C ORCL CRM ADBE AMD INTC QCOM TXN CSCO IBM NFLX DIS MCD NKE SBUX CAT DE BA GE HON LMT UNP UPS
  TMO ABT PFE AMGN MU AMAT LRCX KLAC BKNG LOW T VZ CMCSA PM
- Helper: VIXY (VIX index levels are not served; VIXY daily change is the "VIX spiking" proxy).
- Survivorship caveat: today's blue chips applied to the past.

## Data
Alpaca SIP daily bars, `adjustment=all`, two segments: A 2015-06-01..2024-10-31, B 2025-03-01..2026-11-27.
Every indicator is computed **inside its segment** (no window spans the locked gap), so segment B signals start
only once the 50-day window is full (~mid-May 2025). Trades whose exit would fall outside the segment are dropped.

## Splits (entry date)
EARLY 2016-01-01..2022-12-31 · T2 2023-01-01..2024-09-30 · FIT 2024-10-01..2024-10-31 + 2025-03-01..2025-09-30 ·
CHECK 2025-10-01..2026-11-27. No parameter is tuned anywhere; FIT and EARLY are reported, CHECK and T2 gate.

## Definitions (all known at the close of signal day t)
ATR14 = mean true range of the last 14 sessions incl. t. SMA50 = 50-session mean close. RSI(2) = Wilder RSI, 2 periods.
HH10 = highest high of the last 10 sessions incl. t.

## Candidates (6 mechanisms)
| id | name | signal at close of day t | names traded |
|---|---|---|---|
| C1 | RSI2 pullback in uptrend | close > SMA50 and RSI(2) < 10 | all 81 |
| C2 | 2-ATR stretch down (turns_1130 clock D) | close <= HH10 - 2.0 x ATR14, first day of episode | all 81 |
| C3 | Index dip, VIX calm | SPY close-to-close <= -1.0% and VIXY close-to-close < +10% | SPY QQQ IWM DIA |
| C4 | Breakout with volume | close > max(close of prior 20 sessions), volume >= 1.5 x mean volume of prior 20, close > SMA50 | all 81 |
| C5 | Turn of month | t = second-to-last trading session of the month (hold covers last day + first day) | all 81 |
| C6 | C1 in a healthy market | C1 and SPY close > SPY SMA50 | all 81 |

No new entry on a name while an earlier trade of the same candidate/entry is still open on it.

## Entry timings (x2) -> 12 configurations in total
- E1 "buy into the close": entry = close of t (stands in for a ~15:45-15:59 buy; uses the close as the signal price,
  a small look-ahead that E2 bounds).
- E2 "buy next open": entry = open of t+1.
Exit = close of t+2 (primary, "2-day"); close of t+1 reported as "1-day" (descriptive, same configuration).

## Costs (always in)
Per side: $0.01/share + 1 bp of price (MCF LR8-style), charged on entry and exit, in the stock/ETF version.

## Measurements per config x split
mean / median 1-day and 2-day return (% and ATR14 units, costs in); hit rates of +0.5 / +1 / +2 ATR and +1% / +2% / +3%
reached (daily highs) before -1 ATR (daily lows) within the 2 days, both on one day = counted as a loss;
MFE (max high over the hold) in ATR and % and the share of +1 ATR hits that came on day 1; per-name breadth;
best-week share (ISO week of entry) and mean without the best week; **base-rate control** = every name-day of
the same names in the same split treated as an entry with the same rules (excess = trade value minus its name's
base mean in that split); week-clustered t of the excess.

## Survival rule (fixed now)
A config SURVIVES only if, with costs in:
1. mean 2-day return > 0 in CHECK and in T2;
2. mean 2-day excess over the base rate > 0 in CHECK and in T2;
3. week-clustered t of the excess, CHECK+T2 pooled, >= 1.0 (the try-count bar sqrt(2 ln 12) = 2.23 is reported as the
   stronger bar);
4. best-week share of total return < 50% in CHECK and in T2;
5. >= 50% of names with >= 3 trades (CHECK+T2) have positive mean excess.
"Option-useful" flag (descriptive): P(+1 ATR before -1 ATR within 2 days) beats the base rate by >= 5 points in both
CHECK and T2. EARLY and FIT signs are reported next to the verdict.

Post-earnings drift is **skipped**: no historical earnings calendar is stored locally (mcf.data.earnings only caches
recent sessions). Earnings days are not filtered out of the stock signals; this is said in the report.
