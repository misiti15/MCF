Educational only — not financial advice

# PREREG — B22: same-day options and the intraday reversal (Explorer-B, 2026-12-31)

Written before any price bar was pulled and before any return or reversal number was computed.
40 configurations are listed. 0 are scored. Nothing here is a Live number. Source labels: "10-year bars event study" (returns from bars, not a simulator) and "Backtester".

**Question.** B4 found that the intraday gap between the leading and the lagging sector stopped persisting and began to close after 2021 (+0.8 bp a day in 2016-21, −3.8 bp in 2022-26; that split was made after looking, and 2026 alone carries much of it). One explanation: options that expire the same day.

**Mechanism in plain words.** Customers sell short-dated options. The dealers who buy them are "long gamma": to stay hedged they must sell when the price rises and buy when it falls. That should pull a morning move back in the afternoon. If the story is true, the extra pull-back appears (1) in underlyings that got weekday expiries, (2) only after the listing date, (3) mostly on the days an option actually expires, and (4) not in similar underlyings without them.

**What this study cannot do (stated first).**
- It cannot test the B4 sector gap directly. Sector ETFs had Friday-only expiries through at least mid-2026. The story reaches them only through S&P 500 hedging.
- Dealer positions are not observed. "An option expires today" is the only stand-in. Dealers may be short gamma on some days, which predicts the opposite sign.
- The cleanest event (single stocks, 2026) has 8 + 3 treated names and about 11 months.

**Rule 26.** Measurement of a mechanism, then at most a NEW setup idea. No day-type switch, no filter or gate on any live setup, no order.

## 1. Words
- **bp** = one hundredth of a percent. **R** = the risk unit; here 1R = 0.25 x ATR20 (event-study convention from B4).
- **ATR20** = average true range of the prior 20 sessions (split-adjusted daily bars, today not included). **atr_pct** = ATR20 / prior close.
- **Expiry day** = a day on which at least one option on that underlying expires.
- **Treated** = an underlying that got new weekday expiries on a known date. **Control** = a similar underlying that did not.
- **Difference-in-differences (DiD)** = (treated after − treated before) − (control after − control before).
- **Day-clustered** = all rows of one day count as one cluster, because names move together within a day.

## 2. Blocks (4), and what was cut

### Block S — single stocks, 2026 (PRIMARY)
- **Wave 1 treated (8):** NVDA, TSLA, AAPL, AMZN, META, MSFT, GOOGL, AVGO. First Monday expiry 2026-02-02, first Wednesday 2026-02-04. Seen in Alpaca contract data for NVDA; the other seven come from secondary sources.
- **Wave 2 treated (3):** AMD, MU, INTC. First Monday expiry 2026-07-13, Wednesday 2026-07-15 (seen in contract data).
- **Date check before scoring (data agent, dates only):** for all 11 names list every Monday / Wednesday expiry 2026-01-20..2026-12-30 from Alpaca's expired-contract list. A name's event date = its true first Monday / Wednesday expiry. If that differs from the date above by more than 10 sessions, the name leaves its wave and is reported apart. If a name later loses the programme (quarterly review), its days after the last weekday expiry + 5 sessions are dropped and counted.
- **Control pool (rule, pre-event data only):** Alpaca daily bars 2025-09-02..2026-01-15 (the day before SEC approval). US common stocks (funds, notes, units, preferreds removed with the B19 `s2_elig` name filter; one share class per company, so GOOG is out), raw close >= $20. Rank by median daily dollar volume. Take the top 50 that are not among the 11 treated names. Drop every name that shows any Monday / Wednesday expiry in Alpaca's list 2026-01-20..2026-12-30 (later additions; listed in the output). Keep the 30 most liquid that remain. The list is written to `results/controls_S.csv` before any outcome is read.
- **Matched controls (for C06):** for each treated name the 3 pool names nearest on (log median dollar volume, median atr_pct), both scaled to unit variance over the pool plus treated names, same pre-event window, with replacement.
- **Periods, wave 1:** BEFORE = 2025-05-01..2026-01-15. Dropped: 2026-01-16..2026-01-30 (approval and listing days). AFTER = 2026-02-02..2026-12-30.
  - Why BEFORE starts 2025-05-01 and not 2025-03-03: ATR20 and beta must restart after the locked block, and KQ-05 warned that one April 2025 session (2025-04-09) can carry half the weight of a regression. Fixed now, blind.
- **Periods, wave 2:** BEFORE = 2026-02-02..2026-07-10. AFTER = 2026-07-13..2026-12-30. Controls = the same pool. Wave 2 names are never used as controls for wave 1.

### Block E — index ETFs, Tuesday / Thursday expiries
- **E1:** SPY and QQQ got Tuesday / Thursday expiries on 2022-11-15 / 11-17. IWM did not. Treated = SPY, QQQ. Control = IWM. BEFORE = 2021-11-01..2022-11-14 (all three already had Monday / Wednesday / Friday). AFTER = 2022-11-15..2024-04-22.
- **E2:** IWM got them on 2024-04-23 / 04-25 (seen in contract data). Treated = IWM. Controls = SPY, QQQ (no change). BEFORE = 2022-11-15..2024-04-22. AFTER = 2024-04-23..2024-10-31 and 2025-03-03..2026-12-30.
- Tuesdays and Thursdays only in C07-C09. The last session of each month is dropped (month-end and quarter-end expiries fall on any weekday). Weeks with a market holiday are dropped.
- Known flaw: S&P 500 index options (SPX) already expired every weekday from 2022-05-11, so E1 is not a clean "zero to one" switch.

### Block C — commodity and bond ETFs, Wednesday expiries (within-name only)
- GLD, SLV, TLT, USO, UNG. First Wednesday expiry 2023-11-29 (high confidence).
- Compare Wednesdays with Tuesdays / Thursdays in the same five ETFs. BEFORE = 2021-01-04..2023-11-28. AFTER = 2023-11-29..2024-10-31 and 2025-03-03..2026-08-19 (GLD's own Tuesday / Thursday expiries start 2026-08-20).
- Mondays are not used (the Monday listing date is unconfirmed and sits next to the locked block). Fridays are not used (always an expiry). Month-end sessions and holiday weeks dropped.

### Block W — stocks with Friday weeklies against monthly-only stocks, 2024-26 (secondary, weakest)
- There is no "before": which stocks had Friday weeklies is knowable only from 2024-01. So this is a weekday contrast, not an event.
- **Candidates:** common stocks ranked 101-700 by median daily dollar volume 2023-07-03..2023-12-29, raw close >= $10.
- **Status from Alpaca expired contracts (calls only, narrow strike band), expiries 2024-02-01..2024-03-28:** "weeklies" = contracts expire on all six non-third Fridays (02-02, 02-09, 02-23, 03-01, 03-08, 03-22). "Monthly-only" = none of those six and both third Fridays (02-16, 03-15). Everything else is dropped.
- **Pairs:** the 60 most liquid monthly-only names, each matched to one weeklies name (nearest on log dollar volume and atr_pct from the 2023 window, without replacement). Status is re-checked once per quarter; a pair is dropped from the quarter in which either name's status changed.
- Window: 2024-01-16..2024-10-31 and 2025-03-03..2026-12-30. Third Fridays and holiday weeks dropped.

### Cut, and why
- A 10-year stock universe: no stock had a weekday expiry before 2026 and weeklies status before 2024 is not knowable. This also keeps the download small.
- SPY Wednesday 2016 and Monday 2018, IWM Monday / Wednesday 2021, QQQ Monday / Wednesday 2021: planned dates only or one unit each. Not scored.
- GLD / SLV / TLT Monday (date unconfirmed, next to the locked block). Late-2026 ETF additions (sources disagree). IBIT (no matched control).
- Stocks added to the Friday weeklies list during 2024-26: a possible staggered event study later. Not scored here.

## 3. Data rules
- **Locked block 2024-11-01..2025-02-28: never requested, never read, any symbol, any endpoint (bars, quotes, option contracts).** Every fetch function raises if a requested range touches it, and the panel builder raises if a date in it is present.
- Bars: Alpaca SIP 5-minute, raw prices, regular hours. Daily bars raw and split-adjusted (for ATR20, prior close, beta). Last session used: 2026-12-30.
- Half days dropped. Alpaca GET market data only. Bulk pulls only outside 09:25-16:05 ET.
- **Prices:** p0950 = open of the 09:50 bar. p1300 = open of the 13:00 bar. p1555 = open of the 15:55 bar. If a bar is missing, the last close within the 15 minutes before it; else the row is dropped and counted. The 9:30 open is never used.
- **Returns (log, bp):** morning move m = ln(p1300 / p0950). Afternoon a = ln(p1555 / p1300).
- **Hedge (stocks only):** m_h = m − beta x m_SPY, a_h = a − beta x a_SPY. beta = slope of daily returns on SPY over the prior 60 sessions (at least 20 after the locked gap), then 2/3 x beta + 1/3, clipped 0.2-3. ETFs are not hedged.
- **Scaled values:** m* = m_h / atr_pct and a* = a_h / atr_pct (so volatile and quiet names can be pooled). Both clipped at ±3.
- **News days dropped (same rule for every group and period):** a symbol-day is dropped if the hedged move from the prior close to p0950 is 1.0 x atr_pct or more in size. This removes earnings mornings without an earnings calendar. Counts per cell are printed.
- **Expiry-day flag:** from Alpaca's contract list by exact date (2024-01 onward). Before 2024 (ETFs only): from the weekday and the listing dates in `results/expiry_dates.csv`.
- **Weekday tests:** a Monday / Wednesday on which a treated stock has NO expiry (earnings skip, holiday) is left out of both sides and counted.

## 4. Outcome and statistics
- **Reversal slope b** = slope of a* on m* (ordinary least squares, one intercept and one slope per cell, equal weight per symbol-day). b < 0 means the morning move partly comes back.
- **Fade return** f = −sign(m_h) x a_h, in bp and in R, on days with |m*| >= 0.5 (a morning move of at least half a usual daily range). Before costs. It is a measurement, not a trade.
- **Primary statistic** = DiD of slopes = (b treated after − b treated before) − (b control after − b control before), from one regression with cell slopes. Standard errors clustered by day. **The mechanism predicts DiD < 0.** Tests are one-sided in that direction. A clearly positive DiD is reported as OPPOSITE.
- **Few-names check (Block S):** the label "treated" is given to 8 random names out of the 38 (3 out of 33 for wave 2), 5,000 draws, seed 22. p = share of draws with a DiD at or below the real one. **The p-value used for Block S is the larger of the day-clustered p and this one.**
- **Influence:** each slope result is shown again without the day, and without the 2 days, whose removal moves it most toward zero.
- **Every fade or trade number shows:** n, average in bp and in R, average R without the best day, best-day share, day-clustered t, average without the top 2 days.
- **Many tests:** Holm across the primary family of four independent events {C01, C03, C07, C08}, one-sided 5%. Everything else in C01-C22 is description with unadjusted p, and about 1 in 20 of those will look significant by luck. Trade grid: the largest t must beat sqrt(2 ln 18) = 2.40.

## 5. Periods: what is fit, what is confirm
- **Mechanism tests (C01-C22):** nothing is fitted. Every definition is fixed in this file. Each is scored once.
- **Trade grid (C23-C40):** FIT picks which configs move on (net average R > 0 and day-clustered t >= 1.0 on FIT). CONFIRM is scored once. All 18 are printed for both periods.
  - Stocks: FIT = 2026-02-02..2026-07-10 (wave 1 names). CONFIRM = 2026-07-13..2026-12-30 (wave 1 and wave 2 names).
  - ETFs: FIT = 2022-11-17..2024-10-31. CONFIRM = 2025-03-03..2026-12-30.
- Not untouched: B4 and KQ-05 already looked at 2022-26 (KQ-05 used SPY 2026 as its holdout). "Scored once in this study" is the honest label.

## 6. Power (printed BEFORE scoring) and the planted-effect check
The data agent prints, per block, from the BEFORE rows only, all groups pooled, without ever relating m to a:
- s_m = standard deviation of m*, s_a = standard deviation of a*, rho = average same-day correlation of a* between names, k = names per day, D = days per cell.
- Design effect DE = 1 + (k − 1) x rho. Standard error of a cell slope: SE_cell = s_a / (s_m x sqrt(D x k / DE)).
- SE_DiD = sqrt(sum of the four SE_cell squared).
- **Smallest visible effect (80% power):** MDE = (2.24 + 0.84) x SE_DiD = 3.08 x SE_DiD at the Holm level (one-sided 5% / 4), and 2.49 x SE_DiD unadjusted.
- For fades: MDE = 3.08 (or 2.49) x sd(f) x sqrt(1/D_after + 1/D_before), doubled for a DiD, with D = days that have at least one qualifying row.
- **A block is UNDERPOWERED if its Holm-level MDE is above 0.10** (a tenth of the morning move coming back; smaller effects than that could not be seen). The label is fixed before scoring.
- Row counts above each threshold (0.5, 0.75, 1.0) are printed per cell. Counts only.

**Planted-effect check (must pass before the real score is read).** Take a copy of the panel. Move the afternoon values to other dates as whole days within each period (seed 22; this keeps the same-day clustering and breaks any real link to the morning). Then:
1. With nothing added, the test must flag at most 10% of 200 draws at one-sided 5%.
2. With −MDE x m* added to the treated-after rows, it must flag at least 70% of 200 draws, with the right sign.
If either fails, fix the code, not the definition.

## 7. Verdict bars (fixed now)

**Mechanism (from Block S, the primary):**
- **SUPPORTED** — all of: C01 DiD < 0 with Holm-adjusted p < 0.05; still < 0 without its 2 most influential days; at least 2 of these 3 have the same sign with unadjusted p < 0.10: C03 (wave 2), C11 (expiry days inside the treated names), C09 (ETFs stacked); both placebos C19 and C20 are NOT significant (p >= 0.05) in the predicted direction.
- **NOT SUPPORTED** — Block S is not underpowered AND the 90% interval of C01 lies wholly above −0.05 (an effect of a twentieth of the morning move is ruled out); or C01 is positive with two-sided p < 0.05 (OPPOSITE).
- **UNDECIDED (underpowered)** — everything else. "UNDECIDED, leaning" may be added if C01 < 0 with unadjusted p < 0.10, 2 of the 3 corroborations agree and the placebos are clean.
- Blocks E, C and W can corroborate or contradict. They cannot make the mechanism SUPPORTED on their own (one or two treated units, or no "before").

**Tradable fade (C23-C40), after LR8 costs, all of, on CONFIRM:**
- average R > 0; average R without the best day > 0; best-day share < 50%;
- day-clustered t >= max(1.5, sqrt(2 ln 18)) = 2.40 (2.72 for all 40 is printed next to it);
- positive in both sub-periods (FIT and CONFIRM), and the config moved on from FIT;
- at least 30 trades and 15 active days in CONFIRM;
- positive on days when SPY's morning move is up and when it is down, separately (rule 19; shown, never used as a switch);
- beats its baseline before costs: the same rule on control names (stocks) or on the BEFORE period (ETFs);
- entry one bar later is still > 0.
The shrunk estimate n/(n+150) x avg + 150/(n+150) x (−0.10R) is printed for any config that passes (rule 23). No promotion comes from this study.

**Words for NOTES.md:**
- **PASS** = at least one trade config meets every line above. Then one Backtester run (existing engine, LR8, flat by 15:55), labelled "Backtester".
- **PROMISING** = mechanism SUPPORTED or "leaning", AND at least one trade config that moved on has CONFIRM average R > 0, > 0 without the best day, and day-clustered t >= 1.5.
- **FAIL** = anything else. The mechanism word is written next to it, for example "FAIL (mechanism SUPPORTED, does not pay after costs)". Failures are reported first. No window is moved to cross a bar.

## 8. The 40 configurations

**Analyst 1 — event DiD (C01-C10).** Slope DiD unless said otherwise.
| # | Block | What |
|---|---|---|
| C01 | S | **PRIMARY.** Wave 1 (8 names) against the 30-name pool, hedged, all weekdays |
| C02 | S | C01 as a fade return, \|m*\| >= 0.5 (bp and R) |
| C03 | S | Wave 2 (AMD, MU, INTC) against the pool |
| C04 | S | Waves 1 and 2 stacked on event time |
| C05 | S | C01 without the SPY hedge |
| C06 | S | C01 with the matched controls (3 nearest per treated name) |
| C07 | E | E1: SPY + QQQ against IWM, Tuesdays / Thursdays, event 2022-11-15 |
| C08 | E | E2: IWM against SPY + QQQ, Tuesdays / Thursdays, event 2024-04-23 |
| C09 | E | E1 and E2 stacked |
| C10 | W | (non-third Fridays − Monday..Thursday) in weeklies stocks minus the same in matched monthly-only stocks |

**Analyst 2 — within-name, dose, placebos (C11-C22).**
| # | Block | What |
|---|---|---|
| C11 | S | Wave 1 names only: (Monday / Wednesday expiry days − Tuesdays / Thursdays) after, minus the same weekday split before |
| C12 | S | C11 minus the same quantity in the control pool (triple difference) |
| C13 | S | C11 for wave 2 |
| C14 | E | IWM: (Tuesday / Thursday − Monday / Wednesday / Friday) after minus before 2024-04-23 |
| C15 | E | SPY + QQQ: the same around 2022-11-15, window 2021-11-01..2024-04-22 |
| C16 | C | GLD, SLV, TLT, USO, UNG: (Wednesday − Tuesday / Thursday) after minus before 2023-11-29 |
| C17 | C | GLD Tuesdays / Thursdays after minus before 2026-08-20, against those of SLV, TLT, USO, UNG still without them (checked in Alpaca). Short sample, description |
| C18 | S | Dose: treated names on Monday / Wednesday expiry days after listing. Dose = option volume in contracts expiring that day on the PREVIOUS Monday / Wednesday expiry, divided by that day's share volume (known beforehand). Slope on high-dose days minus low-dose days, split at each name's median. Reported "not run" (still counted) if the option-bar pull takes more than 20 minutes |
| C19 | S | Placebo date: C01 with a fake event on 2025-09-08 inside BEFORE (2025-05-01..2025-09-05 against 2025-09-08..2026-01-15) |
| C20 | S | Placebo group: the 8 most liquid pool names as fake treated against the other 22, real dates |
| C21 | E | Placebo date for IWM: C08 with a fake event on 2023-08-01 (inside its BEFORE) |
| C22 | bridge | Description for the B4 question: slope b per calendar year, 2016-04..2026-12 without the locked block, for SPY, QQQ, IWM and the 11 sector ETFs (hedged with SPY). A chart, never a pass |

**Analyst 3 — does it pay (C23-C40).** Fade trade. Decision at 13:00:00 from p0950 and p1300. Short if m_h > 0, long if m_h < 0. Entry = open of the 13:05 bar. No stop. 1R = 0.25 x ATR20.
- Stocks (C23-C34): treated names on their expiry days (Monday / Wednesday / Friday with an expiry) after listing. News days dropped as above.
- ETFs (C35-C40): SPY and QQQ from 2022-11-17, IWM from 2024-04-25, every weekday. Not hedged.
- Grid: threshold |m*| >= 0.5 / 0.75 / 1.0; exit at the 15:55 open or after 60 minutes (14:05 open).

| # | Universe | Threshold | Exit | Hedge |
|---|---|---|---|---|
| C23 / C24 / C25 | stocks | 0.5 / 0.75 / 1.0 | 15:55 | SPY-hedged |
| C26 / C27 / C28 | stocks | 0.5 / 0.75 / 1.0 | 60 min | SPY-hedged |
| C29 / C30 / C31 | stocks | 0.5 / 0.75 / 1.0 | 15:55 | none |
| C32 / C33 / C34 | stocks | 0.5 / 0.75 / 1.0 | 60 min | none |
| C35 / C36 / C37 | ETFs | 0.5 / 0.75 / 1.0 | 15:55 | none |
| C38 / C39 / C40 | ETFs | 0.5 / 0.75 / 1.0 | 60 min | none |

- **Cost per round trip (LR8, `mcf.costs`):** entry 1 bp; market exit max(1 cent, 1 bp); fees (SEC, TAF, CAT) from `lot_costs`; hedge leg beta x 2 bp. Plus the MEASURED quoted half-spread at entry and exit where it is larger than the LR8 line (first 10 seconds of SIP quotes at 13:05, 14:05 and 15:55, 10 fixed random days per symbol, seed 22, as in B4 `t4_quotes.py`). The cost function is checked against `mcf.costs.lot_costs` in a self-test.
- Baselines (same rule on control names, on Tuesdays / Thursdays, on the BEFORE period) are part of each config and are not counted again.
- Configs that share most trades (neighbouring thresholds, hedged and unhedged) count as one finding.

**Counting.** 40 listed: Analyst 1 = 10, Analyst 2 = 12, Analyst 3 = 18. Any extra cut, variant or re-run with a changed definition is a new configuration and is added to `results/configs_tried.md`. Expected from luck alone at 5%: about 2 of 40.

## 9. Data spec for the data-build agent

**Symbols and windows (5-minute bars):**
| Set | Symbols | Window |
|---|---|---|
| Index ETFs + sector ETFs | SPY, QQQ, IWM, XLK, XLF, XLE, XLI, XLV, XLY, XLP, XLU, XLB, XLRE, XLC (14) | 2016-04-01..2026-12-30 |
| Block C | GLD, SLV, TLT, USO, UNG (5) | 2021-01-04..2026-12-30 |
| Block S | 11 treated + 30 pool (41) | 2025-03-03..2026-12-30 |
| Block W | up to 120 stocks | 2024-01-02..2026-12-30 |
All without 2024-11-01..2025-02-28. Daily bars (raw and split-adjusted) for the same symbols, plus all US equities for the two ranking windows (2023-07-03..2023-12-29 and 2025-09-02..2026-01-15).

**Size and time (from the scout's timing test):** about 140,000 symbol-sessions, equal to about 55 symbols for 10 years. Bars about 5 minutes with 16 streams, daily bars and option-contract lists about 15 minutes, quotes sample about 10 minutes. Under 0.5 GB of scratch. Use B19 `net.py` / `s3_bars.py` (copy into our `code/`, do not import across folders). Must finish before 09:25 ET or run after 16:05 ET.

**Output 1 — `panel.parquet`** (scratch `b22/`, never committed; csv.gz if pyarrow is not installed). One row per symbol-day:
`date, symbol, block (S/E/C/W/bridge; a symbol-day may appear in two blocks as two rows), wave, treated (0/1), post (0/1), event_date, expiry_day (0/1), expiry_source (alpaca/rule), weekday, holiday_week (0/1), month_end (0/1), third_friday (0/1), p0950, p1300, p1305, p1405, p1555, m, a, spy_m, spy_a, beta, m_h, a_h, atr20, atr_pct, m_star, a_star, prior_close_adj, gap_to_0950_h, news_day (0/1), dollar_vol_20d, spread_half_bp (measured, else empty), cost_bp (LR8 round trip at p1305), match_id (pairs and matched controls), fit_confirm (trade grid label)`.

**Output 2 — `bars_1300_1555.npz`:** 5-minute open, high, low, close, volume from 13:00 to 15:55 for the trade-grid symbols (11 treated, the pool, SPY, QQQ, IWM), for "entry one bar later" and the 60-minute exit.

**Output 3 (committed, small):** `results/controls_S.csv`, `results/pairs_W.csv`, `results/expiry_check.csv` (true first weekday expiry per treated name, later additions and removals), `results/power.md` (the numbers of section 6 and the planted-effect result), `results/data_report.md` (rows per cell, dropped rows by reason, missing bars).

**Order of work:** build lists from pre-event data → pull → panel → power and planted effect printed and pushed → only then do the analysts score.

## 10. Known weaknesses
1. **Few treated units.** 8 + 3 stocks; 1 or 2 ETFs per event. The random-label check helps but cannot make 8 names into 80.
2. **Treated names were chosen because they are the biggest and busiest.** Anything that changed for mega-caps in 2026 (AI news, crowding) looks like treatment. Wave 2, the weekday test and the placebo group are the defences.
3. **Market-wide changes at the same time.** 2022 was a bear market and SPX went to daily expiries six months before SPY did. E1 cannot separate these.
4. **SPY hedge and the treated names.** The 8 names are a large part of SPY, so hedging removes part of any effect they share. C05 shows the unhedged number.
5. **Today's symbol lists applied to the past.** Control and Block W lists come from pre-event windows, but only names with bars today are easy to find; dead tickers are searched with the B19 method for Block W and any gap is stated.
6. **Periods already seen.** B4 and KQ-05 read 2022-26. Nothing here is an untouched holdout.
7. **Expiry is a stand-in.** No dealer positions. A null result does not show dealers do not hedge; it shows no extra reversal where expiries were added.
8. **Short "after" windows.** Wave 2 has about 5 months; C17 about 4.
9. **Planned listing dates** for the seven unverified wave-1 names until the Alpaca check is done.
10. **Block W has no "before"** and weeklies names differ from monthly-only names in ways matching cannot fully remove.
11. **The 15:55 bar open is not the official close.** Fine for an intraday exit, but stated.
12. **B4's own split was post hoc** and leans on 2026. B22 may explain a pattern that is partly noise.

## Deviations — data build, 2026-12-31 (appended; nothing above was changed; 0 configurations scored)

Each line: what differs, and why. None of these was chosen after seeing an outcome; no slope, fade or trade result exists yet.

1. **Reports merged.** `results/power.md` and `results/data_report.md` are one file, `results/data_coverage.md` (the data agent's task named that file). `results/controls_S.csv`, `pairs_W.csv` and `expiry_check.csv` are written but were outside the data agent's commit scope; the full control list, the pair list and the expiry check are printed in `data_coverage.md` so they are on record before scoring.
2. **Contract lists: no strike band.** All call contracts were listed instead of a narrow strike band. This returns the same expiry dates (a superset of strikes) and avoids missing dates on low-priced names.
3. **Ranking rules, reading choices.** "Raw close >= $20 / $10" = the close on the last day of the ranking window. A name needs a bar on at least 80% of the window's sessions and must trade on the window's last day. "atr_pct" for matching = median daily true range / prior close inside the ranking window (raw bars), not ATR20.
4. **Reference lists.** Asset names (for the fund / share-class filter) and option-contract dates come from Alpaca's read-only reference endpoints (GET `/v2/assets`, GET `/v2/options/contracts`), not the market-data host. No order or account endpoint was called.
5. **Dead tickers.** The search covers 1-4 letter tickers with at least $300M traded in some month of the window. 43 of the 600 Block W candidates have no name in the asset list and could not be name-filtered; two of them are in pairs (SPLK, EA; both real companies).
6. **Pair W29 (B / DLR) is never used.** The ticker B was Barnes Group in 2024 (monthly-only options) and is Barrick today; the bars under B are Barrick's. 59 usable pairs, not 60.
7. **Block W quarterly re-check, exact rule.** Monthly-only name: changed in the first quarter (from 2024Q2) with any non-third-Friday expiry. Weeklies name: changed in the first quarter where fewer than 80% of non-third Fridays have an expiry. The pair is out from that quarter on. 34 of 60 pairs are never dropped.
8. **Block W power.** Block W has no BEFORE rows, so its spread numbers (s_m, s_a, rho) come from its 2024 rows (2024-01-16..2024-10-31). Morning and afternoon are still never related.
9. **INTC.** INTC lost its weekday expiries in October 2026 (last full one 2026-10-14; one stub contract on 2026-10-19). By the section-2 rule its rows after 2026-10-26 are dropped (45 rows).
10. **Daily bars** are split-adjusted only (`adjustment=split`), as the text says; dividends are not adjusted. A cash dividend therefore shows as a small gap on the ex-day.
11. **Fade MDE.** sd(f) is taken as the root mean square of the hedged afternoon move on qualifying BEFORE rows (its size, not its sign against the morning), so that m and a are never related before scoring.
12. **Planted-effect check.** The planted size is the Holm-level MDE. The random-label p inside the check uses 2,000 draws per moved panel (the real score uses 5,000). C10 has no periods to move days within and was not checked. All five checked designs pass (C01, C03, C07, C08, C16).
13. **Panel layout.** Extra helper columns: `period`, `period_w2`, `hedged`, `r_unit_bp`, `expiry_n_calls`, `spread_half_bp_1405`, `spread_half_bp_1555`, `cost_bp_60`, `cost_hedge_bp`, `pair_active`, `grid`, `n_bars`, `n_fallback_prices`. `cost_bp` is the stock leg only; the hedge leg is `cost_hedge_bp`. Block E is stored as wave 1 (E1) and wave 2 (E2). Bridge rows are hedged with SPY except SPY itself. News days stay in the file with `news_day = 1`.
14. **Expiry flag before 2024-01-12 (ETFs only)** uses a weekday rule: Fridays (Thursday when Friday is a holiday), plus the listing dates of `results/expiry_dates.csv`, plus month-end for SPY / QQQ / IWM. Assumed first expiries where only the listing date was known: SPY Wednesday 2016-08-31, SPY Monday 2018-02-26, IWM Wednesday 2021-10-20, IWM Monday 2021-10-25. XLRE has no Friday weeklies, so its rule-based flag is wrong on non-monthly Fridays (bridge rows only; C22 does not use the flag).
15. **Holiday week** = a week in which a weekday was a market holiday or a half day (half days are dropped sessions).
16. **Facts found that the plan did not have** (dates only, no configuration added): GLD / SLV / TLT Monday expiries start 2024-09-09; XLF shows Monday / Wednesday expiries from mid-July 2026 and XLE from mid-August 2026; GOOGL's first Wednesday expiry is 2026-02-11.
