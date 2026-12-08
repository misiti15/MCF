# OV-07 "Options as a crystal ball" — pre-registration (written before any scoring, 2026-12-08)

Educational only — not financial advice. Research only: Alpaca GET (stock + option bars), no orders, no config/ledger changes.

**Question.** Does yesterday's options activity in a stock predict today's 09:50 -> 15:55 move?

**Data (all "2-year backtest"-type history, GLOSSARY; never mixed with Live).**
- Options: Alpaca OPRA daily option bars (`/v1beta1/options/bars`, 1Day), from 2024-02-01. Locked block 2024-11-01..2025-02-28
  never requested (every request asserts it) and every feature/target row inside it is dropped; 20-day look-backs restart after it.
- Contracts are not listed historically, so OCC symbols are generated: every Friday expiry E (weeklies + monthlies; SPY/QQQ/IWM
  Mon-Thu dailies NOT included), strikes within +/-10% of the underlying close 14 calendar days before E on a fine grid
  (0.5 below $25; 1 and 2.5 multiples to $200; 2.5/5 to $500; 5/10 above), bars E-14..E. Non-existent symbols return nothing.
  So "option volume" = near-the-money (+/-10%), near-term (<= 14 days) volume, the bulk of flow. Caveat stated in NOTES.
- No historical greeks / IV / open interest from Alpaca (bars only, research/options_1206 PREREG). ATM IV is therefore
  back-solved (Black-Scholes, r = 4%) from the daily CLOSE of the nearest-strike call and put of the nearest Friday expiry
  with 5..14 DTE, vs the stock's RTH close (non-synchronous closes: noisy; labelled).
- Stocks: RTH 1-minute bars from the swarm_1207 harness caches (T2 cache to 2024-09-13, X cache 2024-09-16..2026-12-03),
  ATR14 from the harness daily panels. Target = 09:50 -> 15:55 move in ATR; trade = harness `stock_r` (1-ATR stop, LR8 costs).
- Universe: the 100 names with the highest median daily $ volume in the X daily panel (price >= $10, >= 400 sessions),
  minus leveraged/inverse ETFs (TQQQ SOXL SQQQ SOXS TSLL NVDL) -> 94 names. Time-box: downloads <= 45 min; if slower,
  names are sampled (first N by $ volume) and the NOTES say so.

**Features (known at the prior close, day D-1, used for day D).**
- F1 `cpz`: log(call vol / put vol) on D-1 minus its mean over the prior 20 sessions (min 10).
- F2 `uvol`: log(total option vol D-1 / mean of the prior 20 sessions).
- F3 `div`: ATM IV(D-1) - ATM IV(D-2) (vol points).

**Split (out-of-sample by date).** TRAIN = 2024-03-01..2025-09-30 (lock removed); TEST = 2025-10-01..2026-12-03, scored once.

**Configs (5 trading + 1 size check; counted = 6).** Per day, cross-sectional quintiles of the feature across the names that day.
- C1 F1 top vs bottom quintile; C2 F2 top vs bottom; C3 F3 top vs bottom; C4 F1 quintiles only among names whose F2 is in
  the top tercile that day ("unusual AND one-sided"); C5 equal-weight z-sum F1 + F3 (calls + rising IV = bullish).
  Direction (long top / short bottom, or the reverse) is fixed by the sign of the TRAIN mean of top-minus-bottom 09:50->15:55
  ATR move; TEST then scored once with that direction.
- S1 (size, not a trade): Spearman of F2 with |09:50->15:55 move in ATR| on TRAIN and TEST.

**Reported per config:** n trades, days, avg R after LR8 costs, total R, day-clustered t, avg R w/o best day, w/o top 2 days,
best-day share, hit rate; baseline = same names/days with a random side (seeded) and all-long / all-short; the deflated bar
sqrt(2 ln 6) = 1.89 on TEST day-t. PASS = TEST avg R > 0 after costs, TEST day t >= 1.89, same sign as TRAIN, avg R w/o best day > 0,
best-day share < 50%. PROMISING = right sign on TEST with t >= 1.0 and w/o best day > 0. Else FAIL (or INCONCLUSIVE if data fails).
