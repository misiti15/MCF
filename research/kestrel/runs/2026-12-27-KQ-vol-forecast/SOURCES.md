# KQ-01 Volatility forecast accuracy — outside sources

Run 2026-12-27-22 KQ, area KQ-01. REPORT ONLY (PROT-27 is not touched). Educational only — not financial advice.

Question: do Parkinson / Garman-Klass / Rogers-Satchell / Yang-Zhang / HAR-type estimates built from 1-minute
bars forecast a stock's NEXT-60-MINUTE high-low range better than the daily ATR14 the system uses
(1R = 0.25 x ATR)?

This file records the outside methods only. No data was read and no configuration was tried here (configs tried: 0).

**How each entry was checked.** Web search (2026-12-28) confirmed every citation below (title, authors, journal,
volume, pages). The original full texts are paywalled or their hosts were not reachable from this session
(www.phys.sinica.edu.tw, portfoliooptimizer.io, eprints.lancs.ac.uk, www.alexandria.unisg.ch failed to resolve), so
the formulas are the standard textbook forms written from memory and cross-checked against search snippets where
possible. Each entry says "citation: verified" and "formula: standard form, not read from the original" where that
applies. Before any number from this study is published, check the formulas once against an open implementation
(e.g. the R package TTR `volatility`, https://search.r-project.org/CRAN/refmans/TTR/html/volatility.html).

---

## 0. Notation and the common mapping to a 60-minute range

Bars: i = 1..n are the trailing bars of ONE symbol inside ONE session (1-min or 5-min), with O_i, H_i, L_i, C_i.

- u_i = ln(H_i / O_i)   (high relative to open, >= 0)
- d_i = ln(L_i / O_i)   (low relative to open, <= 0)
- c_i = ln(C_i / O_i)   (bar open-to-close return)
- hl_i = ln(H_i / L_i) = u_i - d_i   (bar log range)
- j_i = ln(O_i / C_{i-1})   (gap between bars; at 1-min inside a session this is ~0 except bar 1 of the day)

Every estimator below returns v = variance PER BAR (log units). Then:

1. Variance over the next 60 minutes: V60 = v x (60 / bar_minutes) x S, where S is the time-of-day adjustment
   from section 6 (S = 1 if volatility were flat through the day; it is not).
2. Expected high-low range over 60 minutes for a driftless diffusion (Feller 1951; the same fact Parkinson uses):
   - E[range] = sqrt(8 / pi) x sqrt(V60) = 1.596 x sqrt(V60)
   - E[range^2] = 4 ln2 x V60 = 2.773 x V60
3. In dollars: range$ ~= price x 1.596 x sqrt(V60). To compare with the system: 1R = 0.25 x ATR14$, so the
   forecast "in R" is range$ / (0.25 x ATR14$).

The 1.596 constant is exact only for a continuous, driftless, constant-volatility path. Real 60-minute windows have
drift, jumps, changing volatility and discrete prices, so the study should NOT hard-code it: fit one multiplier per
estimator walk-forward (forecast = b x sqrt(V60), b fitted on past dates only), and report the fitted b next to
1.596. The same freedom must be given to ATR14 (section 9), otherwise the comparison is unfair to ATR.

---

## 1. Parkinson (1980)

- **Title:** The Extreme Value Method for Estimating the Variance of the Rate of Return
- **Author:** Michael Parkinson. **Year:** 1980. Journal of Business 53(1), 61-65.
- **URL:** https://econpapers.repec.org/RePEc:ucp:jnlbus:v:53:y:1980:i:1:p:61-65
- **Status:** citation verified; formula standard form, not read from the original.
- **Formula (per-bar variance from a trailing window of n bars):**
  v_P = (1 / (4 ln2)) x mean_i( hl_i^2 ) = 0.3607 x mean_i( ln(H_i/L_i)^2 )
- **Map to 60-min range:** section 0. Note the shortcut: because v_P is itself built from ranges, the forecast is
  really "the 60-min range is about 1.596 x sqrt(0.3607 x 60 x mean squared 1-min log range)".
- **Finding relevant to us:** the high-low range carries far more information than the close-to-close move:
  Parkinson reports about 2.5 to 5 times the efficiency of the close-to-close variance (figure as quoted by
  secondary sources). So a short trailing window of intraday ranges can be a usable volatility reading.
- **Assumes:** zero drift, continuous trading, no gaps. Ignores j_i completely.

## 2. Garman-Klass (1980)

- **Title:** On the Estimation of Security Price Volatilities from Historical Data
- **Authors:** Mark B. Garman, Michael J. Klass. **Year:** 1980. Journal of Business 53(1), 67-78.
- **URL:** https://econpapers.repec.org/article/ucpjnlbus/v_3a53_3ay_3a1980_3ai_3a1_3ap_3a67-78.htm
  (same issue as Parkinson; page range confirmed via https://ideas.repec.org/p/arx/papers/1202.4311.html)
- **Status:** citation verified; formula standard form, not read from the original.
- **Formula (the practical version everyone uses):**
  v_GK = mean_i( 0.5 x hl_i^2 - (2 ln2 - 1) x c_i^2 ) = mean_i( 0.5 x hl_i^2 - 0.3863 x c_i^2 )
  (The paper's exact minimum-variance form is 0.511(u-d)^2 - 0.019[c(u+d) - 2ud] - 0.383 c^2; the line above is
  its recommended simplification.)
- **Map to 60-min range:** section 0.
- **Finding relevant to us:** adding open and close to high and low gives an efficiency of about 7.4 versus
  close-to-close (Parkinson ~5.2 on the same scale). Garman and Klass also state the pitfall that matters most at
  1-minute: with a finite number of trades the observed high is below and the observed low above the true
  continuous path, so range estimators are biased DOWN when trading is thin, and the bias grows as trades per bar
  fall.
- **Assumes:** zero drift, no gaps (their gap-aware version weights the overnight jump separately).

## 3. Rogers-Satchell (1991)

- **Title:** Estimating Variance From High, Low and Closing Prices
- **Authors:** L. C. G. Rogers, S. E. Satchell. **Year:** 1991. Annals of Applied Probability 1(4), 504-512.
- **URL:** https://projecteuclid.org/euclid.aoap/1177005835 (DOI 10.1214/aoap/1177005835)
- **Status:** citation verified; formula standard form, not read from the original.
- **Formula:**
  v_RS = mean_i( u_i x (u_i - c_i) + d_i x (d_i - c_i) )
       = mean_i( ln(H_i/C_i) x ln(H_i/O_i) + ln(L_i/C_i) x ln(L_i/O_i) )
- **Map to 60-min range:** section 0.
- **Finding relevant to us:** unbiased whatever the drift. Parkinson and Garman-Klass count a trending bar as
  "volatile" (a straight 1% climb looks like range); Rogers-Satchell does not. For intraday momentum names that
  trend for an hour this is the main reason to test it. The paper also gives a correction for the
  discrete-observation (random walk vs continuous path) error.
- **Watch for:** a bar that closes exactly on its high or low with the open on the other extreme gives 0 (a
  one-direction 1-min bar contributes nothing). At 1-min many bars are like that, so v_RS can be much smaller than
  v_P on the same window. Prefer 5-min bars for RS, or expect a larger fitted multiplier b.

## 4. Yang-Zhang (2000)

- **Title:** Drift-Independent Volatility Estimation Based on High, Low, Open, and Close Prices
- **Authors:** Dennis Yang, Qiang Zhang. **Year:** 2000. Journal of Business 73(3), 477-491.
- **URL:** https://econpapers.repec.org/RePEc:ucp:jnlbus:v:73:y:2000:i:3:p:477-91
- **Status:** citation verified; formula standard form, not read from the original.
- **Formula (multi-period, needs n >= 2 bars):**
  v_YZ = v_O + k x v_C + (1 - k) x v_RS
  - v_O = sample variance (n-1 divisor) of the gaps j_i = ln(O_i / C_{i-1})
  - v_C = sample variance (n-1 divisor) of the open-to-close returns c_i
  - v_RS = Rogers-Satchell from section 3
  - k = 0.34 / (1.34 + (n + 1) / (n - 1))
- **Map to 60-min range:** two honest uses, which are DIFFERENT configurations (count both):
  (a) intraday: bars inside the session; j_i is ~0 at 1-min so v_YZ is nearly k x v_C + (1-k) x v_RS, i.e. a blend
  of the close-to-close variance and Rogers-Satchell; map with section 0.
  (b) daily: the last n daily bars (as the paper intends), giving a daily variance that includes the overnight
  gap; for a 60-min RTH window use only the open-to-close part (k x v_C + (1-k) x v_RS), then
  V60 = that x (60/390) x S. This is the like-for-like "better daily ATR".
- **Finding relevant to us:** unbiased in the continuous limit, independent of drift, and handles opening jumps
  consistently; the authors report minimum variance among estimators with those properties (up to ~14x
  close-to-close at k's optimum). They also show that NO single-period estimator can handle an opening jump
  properly: this is why it is a multi-period formula, and why a short intraday window must not straddle the 9:30
  open.

## 5. Corsi (2009) HAR-RV

- **Title:** A Simple Approximate Long-Memory Model of Realized Volatility
- **Author:** Fulvio Corsi. **Year:** 2009. Journal of Financial Econometrics 7(2), 174-196.
- **URL:** https://econpapers.repec.org/RePEc:oup:jfinec:v:7:y:2009:i:2:p:174-196 (SSRN:
  https://papers.ssrn.com/abstract=1365738)
- **Status:** citation verified; formula standard form.
- **Original model (daily):** RV_d(t+1) = c + b_d x RV_d(t) + b_w x RV_w(t) + b_m x RV_m(t) + error, where RV_d is
  the day's realized variance (sum of squared intraday returns), RV_w the mean of the last 5 days, RV_m the mean
  of the last 22 days. Fitted by ordinary least squares.
- **Adapted to our target (range over the next 60 minutes), one regression pooled across symbols, refitted
  walk-forward by date:**
  y(t, next 60 min) = c + b_1 x X(last 30-60 min today) + b_2 x X(today so far) + b_3 x X(same clock window,
  mean of last 5 sessions) + b_4 x X(same clock window, mean of last 22 sessions) + error
  where X is the same kind of quantity as y (60-min log range, or its square, or its log), each divided by the
  time-of-day factor of section 6. The log-log form (ln y on ln X) is the usual choice because ranges are
  right-skewed; converting back to a level needs the exp(0.5 x residual variance) correction, or fit levels
  with a QLIKE objective instead. Because the output is already a range, no 1.596 constant is needed.
- **Finding relevant to us:** three plain averages over different horizons reproduce the long memory of
  volatility and forecast out of sample as well as much heavier models. Bollerslev, Patton and Quaedvlieg (2016)
  call it arguably the preferred specification for realized-volatility forecasting. For us: it is the natural
  way to COMBINE "today's last hour" with "this stock's usual" (which is what ATR14 measures), and it nests
  ATR14 as one more regressor, so it answers "does anything add to ATR?" directly.
- **Count as configurations:** each choice of regressors, of level / square / log, and of bar size.

## 6. Andersen-Bollerslev (1997) intraday periodicity

- **Title:** Intraday Periodicity and Volatility Persistence in Financial Markets
- **Authors:** Torben G. Andersen, Tim Bollerslev. **Year:** 1997. Journal of Empirical Finance 4(2-3), 115-158.
- **URL:** https://www.kellogg.northwestern.edu/academics-research/research/detail/1997/intraday-periodicity-and-volatility-persistence-in-financial-markets/
  (working paper: https://www.nber.org/papers/w5752.pdf)
- **Status:** citation and headline finding verified by search; formula standard form.
- **Model:** intraday return in interval n of day t = (daily volatility_t x s_n x z) / sqrt(N), where s_n is a
  repeating time-of-day factor (the U shape: high at the open, low at midday, up into the close) and N the number
  of intervals per day. They estimate s_n with a smooth Fourier form; a simple version is enough here:
  - s_n^2 = (average over past sessions of the squared return or squared range in minute-of-day n, each first
    divided by that session's own daily average) and then scaled so the mean of s_n^2 over the day = 1.
  - Use past dates only; pool across symbols or by liquidity bucket (per-symbol factors are noisy).
- **Use in our mapping (the S in section 0):**
  S = mean of s_n^2 over the 60 target minutes / mean of s_n^2 over the minutes of the estimation window.
  Example: a window measured 09:35-10:05 forecasts 10:05-11:05; volatility is falling, so S < 1. Without S every
  trailing-window estimator over-forecasts in the morning and under-forecasts into the close.
- **Finding relevant to us:** the time-of-day pattern is strong enough to distort any high-frequency volatility
  model that ignores it; remove it first, then model what is left. For this study it also means: a win over
  ATR14 might be nothing more than "knows what time it is". Give ATR14 its own time-of-day multiplier, and report
  results by time bucket.

## 7. Patton (2011) robust loss functions

- **Title:** Volatility Forecast Comparison Using Imperfect Volatility Proxies
- **Author:** Andrew J. Patton. **Year:** 2011. Journal of Econometrics 160(1), 246-256.
  DOI 10.1016/j.jeconom.2010.03.034.
- **URL:** https://scholars.duke.edu/publication/1827024 (working paper: https://ideas.repec.org/p/uts/rpaper/175.html)
- **Status:** citation verified; loss formulas standard form, not read from the original.
- **Loss functions (f = forecast, y = realized proxy, both in the same units and both > 0):**
  - MSE:   L = (y - f)^2
  - QLIKE: L = y / f - ln(y / f) - 1   (same ranking as ln f + y / f)
- **Finding relevant to us:** the true volatility is never observed; we only see a noisy proxy. Only some loss
  functions rank forecasts the same way with a noisy (but unbiased) proxy as with the truth. MSE and QLIKE do.
  MAE, MSE on standard deviations, MSE on logs and "proportional" errors do NOT: they can prefer a biased
  forecast. QLIKE is far less sensitive to extreme observations than MSE and depends only on the ratio y/f.
- **How to apply here:**
  - Our target (the realized 60-min range) is itself the thing the stop is sized against, so it can be scored
    directly: score forecasts of the RANGE with MSE and QLIKE on the range (both are consistent for the mean of a
    positive variable). Primary = QLIKE, because it is unit-free: a $5 stock and a $500 stock count equally,
    whereas MSE in dollars or even in % is dominated by a few very volatile names and sessions.
  - If the question is put as "variance", the proxy must be unbiased: use range^2 / (4 ln2), not range^2.
  - Do not rank by mean absolute error or by correlation alone; report MAE only as a plain-English extra.
  - A forecast of exactly 0 (all bars H = L) makes QLIKE infinite: floor the forecast (e.g. at one tick) and count
    how often the floor is hit.

## 8. Diebold-Mariano test

- **Title:** Comparing Predictive Accuracy
- **Authors:** Francis X. Diebold, Roberto S. Mariano. **Year:** 1995. Journal of Business & Economic Statistics
  13(3), 253-263. Working paper: https://www.nber.org/papers/t0169
- **Small-sample fix:** Harvey, Leybourne, Newbold (1997), Testing the equality of prediction mean squared errors,
  International Journal of Forecasting 13(2), 281-291.
  https://ideas.repec.org/a/eee/intfor/v13y1997i2p281-291.html
- **Status:** both citations verified; formulas standard form.
- **Test:** d_t = L(forecast A, y_t) - L(forecast B, y_t). DM = mean(d) / sqrt( long-run variance of d / T ),
  compared with a standard normal. The long-run variance includes the autocovariances of d up to lag h-1 for an
  h-step forecast. Harvey-Leybourne-Newbold: multiply DM by
  sqrt( (T + 1 - 2h + h(h-1)/T) / T ) and use Student t with T-1 degrees of freedom.
- **How to apply here (the part that is easy to get wrong):**
  - Our observations are thousands of symbols x many overlapping 60-min windows per session. They are NOT
    independent: one market-wide volatile day moves every row. A DM test on the raw rows would give absurd t
    values.
  - Do it on DAYS: d_day = the mean loss difference over all symbol-windows of that session; T = number of
    sessions; then the DM / HLN t on that daily series (lag 0 plus a few Newey-West lags). This is the same idea
    as MCF's day-clustered t (RESEARCH_RULES 38).
  - Use non-overlapping decision times (e.g. 09:50, 10:50, 11:50 ...) so windows inside a day do not overlap.
  - DM assumes non-nested forecasts. A HAR regression that contains ATR14 as a regressor nests the ATR forecast;
    for that pair the DM t is conservative (Clark and West 2007 give the adjustment; cited from memory, not
    searched). Simplest: keep the nested comparison descriptive, and test the fixed-formula estimators against ATR
    with DM.
  - Several estimators x bar sizes x windows are being compared with one baseline: report every one and the
    count; a single t > 2 among ~20 tries is not a finding.

## 9. The baseline being challenged (for reference, from the trading code, read-only)

`mcf/features.py atr(daily, n=14)`: true range per day = max(high - low, |high - prior close|, |low - prior
close|); ATR14 = simple mean of the last 14 daily true ranges (in dollars). 1R = 0.25 x ATR14 (PROT-27).

As a 60-min range forecast: range60$ ~= b(time of day) x ATR14$, with b fitted walk-forward. Under pure
square-root-of-time scaling a 60-min slice of a 390-min session has sqrt(60/390) = 0.39 of the day's volatility,
and a range grows with the same square root, so b ~= 0.39 before the time-of-day shape and before removing the
overnight gap that true range includes. So 0.25 x ATR14 is about 0.6 of a typical 60-minute range by this rough
arithmetic (to be measured, not assumed). ATR14 is a 14-day memory with no knowledge of today; the candidates
above are a 15-60 minute memory with no knowledge of the stock's normal. HAR-type blends (section 5) are the way
to use both.

---

## 10. Practitioner / applied pieces (3)

### 10.1 Zarattini, Barbon, Aziz (2024) — ORB on Stocks in Play, stop sized as a fraction of ATR14

- **Title:** A Profitable Day Trading Strategy For The U.S. Equity Market
- **Authors:** Carlo Zarattini, Andrea Barbon, Andrew Aziz. Swiss Finance Institute Research Paper 24-98, 2024.
- **URL:** https://ideas.repec.org/p/chf/rpseri/rp2498.html (SSRN DOI 10.2139/ssrn.4729284)
- **Status:** citation, data span (7,000+ US stocks, 2016-2023) and Stocks-in-Play finding verified by search. The
  stop rule "10% of the 14-day ATR" is from memory of the paper and matches the repo's own config comment
  (`stop_atr_frac: 0.10`, "published ORB study filter"); the PDF host was not reachable to re-read it.
- **Relevant finding:** the best-known recent intraday-stocks study sizes its stop the same way MCF does (a fixed
  fraction of daily ATR14) and never tests an intraday volatility estimate against it. So there is no published
  answer to our question; the ATR choice there is a convention, not a tested optimum.

### 10.2 Zarattini, Aziz, Barbon (2024) — the "Noise Area": a time-of-day move forecast from the last 14 sessions

- **Title:** Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)
- **Authors:** Carlo Zarattini, Andrew Aziz, Andrea Barbon. Swiss Finance Institute Research Paper 24-97, 2024.
- **URL:** https://ideas.repec.org/p/chf/rpseri/rp2497.html ; summary:
  https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/
- **Status:** citation and band construction verified via the secondary summary (CXO Advisory), not the PDF.
- **Method:** for each minute of the day, sigma(minute) = average over the last 14 sessions of |price at that
  minute / that day's open - 1|. Band = today's open x (1 +/- sigma(minute)), adjusted for the overnight gap.
- **Relevant finding / benchmark to add:** "the average move this stock made by this clock time over the last 14
  sessions" is a 14-day memory like ATR14 but TIME-OF-DAY AWARE. The direct analogue for us is a cheap extra
  baseline: mean of the same symbol's realized range in the same 60-minute clock window over the last 14
  sessions. If the fancy estimators cannot beat that, the lift is the clock, not the estimator.

### 10.3 Zhang, Zhang, Cucuringu, Qian (2022/2023) — intraday realized-volatility forecasting, pooled across stocks

- **Title:** Volatility Forecasting with Machine Learning and Intraday Commonality
- **Authors:** Chao Zhang, Yihuang Zhang, Mihai Cucuringu, Zhongmin Qian. arXiv 2202.08962 (v2 Feb 2023; to appear
  in the Journal of Financial Econometrics).
- **URL:** https://arxiv.org/abs/2202.08962
- **Status:** read from the arXiv abstract page.
- **Relevant finding:** for intraday realized volatility, (a) pooling the stocks into one model beats
  stock-by-stock fits, (b) adding a market-wide volatility proxy helps, (c) time-of-day effects help, (d) the
  pooled model generalises to stocks not in the training set; neural nets beat linear and tree models. For us:
  fit ONE pooled HAR-type regression (not 4,700 separate ones), include SPY's own trailing range as a regressor,
  and expect the linear model to capture most, not all, of the available lift.

(Not counted, host unreachable: "Range-Based Volatility Estimators: Overview and Examples of Usage",
portfoliooptimizer.io/blog — search snippets say Parkinson and Garman-Klass assume zero drift and that the more
complex Rogers-Satchell / Yang-Zhang estimators often add little predictive value in practice.)

---

## 11. Pitfalls the literature warns about (check each one in the study)

1. **Discrete trading biases ranges DOWN** (Garman-Klass 1980; Rogers-Satchell 1991 correction). The true high
   and low happen between trades. For a path seen at N steps the range is short by roughly
   2 x 0.5826 x sigma x sqrt(T/N) (Broadie-Glasserman-Kou continuity correction; from memory). At 1-min in a thin
   name (a handful of trades per minute) the bias is large; bars with H = L give a range of exactly 0.
2. **Bid-ask bounce and the tick size bias ranges UP.** The bar high is usually printed at the ask and the low at
   the bid, so each 1-min range contains about one spread. Squared, and summed over 60 bars, this can dominate in
   cheap or wide-spread names. The two biases (1 and 2) pull in opposite directions and depend on liquidity and
   price, so the 1-min estimators will be mis-scaled differently per symbol. Mitigations: 5-min bars; fitted
   multiplier b by price / spread / volume bucket; report results by bucket.
   (Realized-range literature: Martens and van Dijk 2007; Christensen and Podolskij 2007; from memory.)
3. **Drift.** Parkinson and Garman-Klass assume none; a trending hour is read as high volatility. Rogers-Satchell
   and Yang-Zhang are drift-free. But note our TARGET (the future high-low range) does include drift: a trend
   widens the range we must forecast. A drift-free estimator may be the "better volatility estimate" and still the
   worse range forecast. Decide by the range loss, not by theory.
4. **Opening jump / overnight gap.** No single-bar estimator handles it (Yang-Zhang 2000). Daily true range (ATR)
   includes the gap; an RTH 60-min range does not. Never let an intraday window straddle 9:30; bar 1 of the day
   has a huge j_i. The system does not enter at 9:30 and anchors at ~09:50 (owner 2026-11-14): start decision
   times at 09:50 with windows that begin at 09:30 at the earliest.
5. **Intraday periodicity** (Andersen-Bollerslev 1997). Trailing windows over-forecast after the open and
   under-forecast into the close unless adjusted; and any model can "beat ATR" just by knowing the clock. Give
   every forecast, ATR included, the same time-of-day adjustment and report by time bucket.
6. **The constants assume a constant-volatility Brownian path.** 1.596 and 4 ln2 fail with jumps and volatility
   bursts (halts, news). Fit the multiplier walk-forward; expect fat right tails in the errors.
7. **Loss function** (Patton 2011). Rank by QLIKE and MSE only; MAE / log / standard-deviation losses can reward a
   biased forecast. MSE is dominated by a few extreme symbol-days; QLIKE is not.
8. **Significance** (Diebold-Mariano 1995; Harvey et al. 1997). Rows are heavily dependent across symbols and
   overlapping windows: test on per-session mean loss differences. Nested models need a different test.
   Multiple estimators vs one baseline: count them all.
9. **Estimation noise in short windows.** Efficiency gains (5x-14x) are quoted for a GIVEN number of bars; a
   30-bar window is still noisy, and noisy forecasts are punished by QLIKE. Shrinking the intraday estimate toward
   the stock's own ATR-based level (which is what HAR does) is the standard cure.
10. **A better forecast is not automatically a better stop.** Forecast accuracy (this study) says nothing yet
    about trade R. Any stop-sizing claim needs the PROT-27 guard: beat t1s1 on the same signals, per setup, costs
    in, >= 15 Testing sessions. This study is report-only.

## 12. What this implies for the study design (suggestions for the PREREG, not decisions)

- Target: realized high-low range over the next 60 minutes from 1-min bars (exact from bar highs/lows), in % of
  price; decision times non-overlapping from 09:50.
- Baselines: (B0) ATR14 x fitted time-of-day multiplier; (B1) same-clock-window mean range of the last 14 sessions
  (section 10.2 analogue).
- Candidates: Parkinson, Garman-Klass, Rogers-Satchell, Yang-Zhang on 1-min and 5-min trailing windows, each with
  the section 6 adjustment and a walk-forward multiplier; a pooled HAR-type blend with and without ATR14.
- Scoring: QLIKE primary, MSE secondary, bias (mean forecast / mean realized) always shown; DM / HLN t on
  per-session mean loss differences; results by time bucket and by price / liquidity bucket; every configuration
  counted.
- Source labels: "2-year history bars" (sessions 2024-09-16..2026-10-05, never 2024-11-01..2025-02-28) and
  "Live session bars" (from 2026-10-06) kept separate.
