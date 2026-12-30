Educational only — not financial advice

# KQ-04 Time-of-day volatility normalisation — outside sources

Run 2026-12-30-16 KQ, area KQ-04. REPORT ONLY. Literature step: no bars or journals were read, nothing was scored
(configurations tried: 0). No rule, config, setup, exit or trading change is proposed here.

**The question in plain words.** A stock moving 0.4% in five minutes at 10:00 is ordinary; the same 0.4% at 14:00 is
unusual. MCF triggers are mostly written in fixed units (%, ATR fractions, raw volume multiples), so the same
trigger asks for a "normal" move in the morning and a "rare" move at midday. The outside literature has a standard
tool for this: split volatility into a slow daily level and a repeating time-of-day factor, divide the factor out,
and work on what is left. This file lists the sources and the formulas the next agent can use.

**How each entry was checked (be aware before quoting any formula).** Web search on 2026-12-30 confirmed every
citation (title, authors, journal, volume, pages). Two papers were read in full text from arXiv PDFs
(the intraday-jump paper arXiv:1912.07165, and Zhang et al. arXiv:2202.08962); four arXiv abstracts and two
TradingView script pages were read directly. The original texts of Andersen-Bollerslev, Taylor-Xu,
Boudt-Croux-Laurent, Lee-Mykland, Engle-Sokalska, Andersen-Thyrsgaard-Todorov and the Zarattini paper could NOT be
opened: their hosts are outside this session's allowed network (www.nber.org, lirias.kuleuven.be, ideas.repec.org,
core.ac.uk, sites.duke.edu, galton.uchicago.edu, archive.nyu.edu, is.muni.cz, search.r-project.org, rdrr.io,
concretumgroup.com, www.bloomberg.com failed to resolve; alphaarchitect.com returned 403). For those, formulas are
the standard forms written from memory and marked "formula: standard form, not read from the original". Constants
in section 4 (0.741, 1.081, 6.635, the 37% / 69% efficiencies) and in section 5 (window K, Gumbel constants) must be
checked once against an open implementation before any number is published: the R package `highfrequency`
(function `spotVol`, method "detPer", options SD / MAD / ShortestHalf / WSD / TML) is the reference implementation
by the same authors (Boudt, Cornelissen, Payseur).

**Practitioner-site coverage, stated honestly.** Targeted searches for Quantocracy, Robot Wealth, Alpha Architect and
Quantpedia write-ups on intraday volatility seasonality adjustment / z-scoring by time bucket returned nothing
on-topic (only a Quantpedia Bitcoin intraday-seasonality strategy page and an Alpha Architect post on the
first-half-hour / last-half-hour effect, which could not be opened). The practitioner material that does exist is
in TradingView scripts and in the Zarattini-Aziz-Barbon paper (sections 9-11). That gap is itself a finding: the
normalisation is standard in the academic literature and almost absent from the quant-blog world.

---

## 0. Notation used in this file

- s = symbol, d = session, b = time bucket of the regular session counted from 09:30 ET (5-minute buckets: b = 1..78;
  09:50 is the start of bucket 5). N = number of buckets per session.
- r_{s,d,b} = log return of the bucket (close/open of the bucket, or sum of 1-minute log returns);
  hl_{s,d,b} = ln(High/Low) of the bucket.
- L_{s,d} = the stock's DAILY volatility level for session d, expressed per bucket (a standard deviation).
- f_{s,b} (or f_b when pooled) = the periodic time-of-day factor, normalised so that mean_b( f_b^2 ) = 1.
- The multiplicative model every source below shares:

      r_{s,d,b} = L_{s,d} x f_{s,b} x z_{s,d,b}          with z roughly unit variance

  "sigma at time t = daily level x periodic factor (x a short-lived intraday component)". A time-normalised trigger
  is a trigger written on z instead of on r.

---

## A. Academic sources

### 1. Andersen & Bollerslev (1997) — the core paper

- **Title:** Intraday Periodicity and Volatility Persistence in Financial Markets
- **Site / reference:** Journal of Empirical Finance 4(2-3), 115-158. DOI 10.1016/S0927-5398(97)00004-2.
  https://www.kellogg.northwestern.edu/academics-research/research/detail/1997/intraday-periodicity-and-volatility-persistence-in-financial-markets/
  (working paper NBER w5752, https://www.nber.org/papers/w5752.pdf — not reachable from this session)
- **Status:** citation and headline findings verified by search; formula: standard form, not read from the original.
- **What it says that is usable:**
  - Model: R_{t,n} = E(R) + sigma_t x s_{t,n} x Z_{t,n} / sqrt(N). sigma_t = daily volatility (they take it from a
    daily GARCH, i.e. it is known BEFORE the day), s_{t,n} = periodic factor, Z = unit-variance noise. Data: 5-minute
    S&P 500 futures and Deutsche mark-dollar returns.
  - The periodic pattern is the largest systematic feature of 5-minute volatility; if ignored it produces a
    U-shaped wave in the autocorrelation of absolute returns and misleading GARCH estimates at intraday
    frequencies. Their prescription: estimate the pattern, divide it out ("filtered returns" R / s), then model.
  - The pattern for equity index futures is a U; for single stocks later work finds a reverse-J (open much higher
    than close). Relevant to MCF: the open-heavy shape is why a fixed trigger fires mostly in the first hour.

### 2. The flexible Fourier form (FFF) — Andersen & Bollerslev (1997, 1998), after Gallant (1981)

- **Site / reference:** appendix of source 1; and source 3.
- **Status:** formula: standard form, not read from the original.
- **What it says that is usable:**
  - Take x_{t,n} = 2 ln|R_{t,n} - mean| - ln(sigma_t^2) + ln(N). In the model this equals ln(s_{t,n}^2) + ln(Z^2), so
    a regression of x on smooth functions of the bucket index n recovers the log periodic factor:

        x_{t,n} = sum_{j=0..J} sigma_t^j x [ mu_0j + mu_1j (n/N1) + mu_2j (n^2/N2) + sum_i lambda_ij D_i(n)
                  + sum_{p=1..P} ( gamma_pj cos(2 pi p n / N) + delta_pj sin(2 pi p n / N) ) ] + error

    N1 = (N+1)/2, N2 = (N+1)(N+2)/6; D_i = dummies for special buckets (open, close, announcement times);
    J = 0 gives a fixed shape, J = 1 lets the shape depend on the day's volatility level; P is small (about 2-6).
  - Then s_hat_{t,n} = exp(fitted/2), rescaled so its mean over the day is 1.
  - Why smooth instead of one number per bucket: with 78 (5-min) or 390 (1-min) buckets and few past sessions the
    per-bucket estimates are noisy; the Fourier form shares information between neighbouring buckets. Cost: it
    blurs genuine spikes (10:00 data releases, 14:00 FOMC, the open and close) unless those get dummies.
  - Pitfall for stocks: ln|R| is undefined at R = 0 and very negative near 0. KQ-01 found 27% of 1-minute bars with
    high = low, so the log regression needs 5-minute (or wider) buckets, or a floor (e.g. half a tick), or a
    range-based x.

### 3. Andersen & Bollerslev (1998) — DM-dollar: pattern vs announcements vs persistence

- **Title:** Deutsche Mark-Dollar Volatility: Intraday Activity Patterns, Macroeconomic Announcements, and Longer Run
  Dependencies
- **Site / reference:** Journal of Finance 53(1), 219-265.
  https://www.kellogg.northwestern.edu/academics-research/research/detail/1998/towards-a-unified-framework-for-high-and-low-frequency/?p=1
  (related Kellogg page found by search; the JF article itself was not opened)
- **Status:** citation from memory + search snippet (the 1997/1998 pair is cited together as the origin of the FFF
  by arXiv:2111.02376); findings: standard reading, not read from the original.
- **What it says that is usable:**
  - Three separate sources of intraday volatility: (i) the repeating time-of-day pattern, (ii) scheduled
    announcements (large but short-lived: they dominate the biggest single returns yet explain little of total
    volatility), (iii) slow day-to-day persistence. Each must be modelled to see the others.
  - Usable rule: scheduled-release buckets (10:00 ET macro releases; 14:00 ET on FOMC days) are NOT part of the
    everyday profile. Either give them their own dummy / calendar flag or the profile for "10:00" and "14:00" is a
    blend of ordinary days and event days. This matters directly for a question phrased as "10:00 vs 14:00".

### 4. Taylor & Xu (1997) — the simple per-bucket estimator ("SD")

- **Title:** The Incremental Volatility Information in One Million Foreign Exchange Quotations
- **Site / reference:** Journal of Empirical Finance 4(4), 317-340.
  https://econpapers.repec.org/RePEc:eee:empfin:v:4:y:1997:i:4:p:317-340
- **Status:** citation verified by search; formula: standard form (as restated by Boudt-Croux-Laurent), not read
  from the original.
- **What it says that is usable:**
  - The non-parametric benchmark: periodic variance of bucket b = average over days of the squared return in bucket
    b, divided by the average over all buckets. In today's usual form the returns are first divided by the day's
    level: rbar_{d,b} = r_{d,b} / L_d, then

        SD_b = sqrt( mean_d( rbar_{d,b}^2 ) ),      f_b^SD = SD_b / sqrt( mean_j( SD_j^2 ) )

  - Efficient if returns are Gaussian with no jumps; a single news jump in one bucket on one day can dominate that
    bucket's mean square (squares are outlier-hungry). The mean-absolute-return version (replace the square by
    |rbar| and normalise the same way) is less sensitive but still not robust.

### 5. Boudt, Croux & Laurent (2011) — robust profile + jump test on filtered returns

- **Title:** Robust Estimation of Intraweek Periodicity in Volatility and Jump Detection
- **Site / reference:** Journal of Empirical Finance 18(2), 353-367.
  https://econpapers.repec.org/RePEc:eee:empfin:v:18:y:2011:i:2:p:353-367 (working paper: CORE DP 2411; KU Leuven
  https://lirias.kuleuven.be/handle/123456789/203659 — not reachable)
- **Status:** citation and abstract-level findings verified by search ("jumps bias classical periodicity
  estimators"; "non-parametric weighted standard deviation and parametric truncated maximum likelihood ... robust
  to price jumps"; "accounting for periodicity greatly improves the accuracy of intraday jump detection"). Use of
  the WSD factor inside a Lee-Mykland statistic confirmed by reading arXiv:1912.07165 (source 7). Formulas and
  constants below: standard form, not read from the original — CHECK against `highfrequency::spotVol`.
- **What it says that is usable:**
  - Step 0: standardise each return by a jump-robust daily level, rbar_{d,b} = r_{d,b} / L_d with
    L_d^2 = BV_d / N, BV_d = (pi/2) x sum_b |r_{d,b}| |r_{d,b-1}| (bipower variation; MedRV is the common modern
    substitute).
  - Shortest Half scale (very robust, inefficient: about 37% efficiency under normality): sort the n standardised
    returns of bucket b; h = floor(n/2) + 1;

        ShortH_b = 0.741 x min{ rbar_(h) - rbar_(1), ..., rbar_(n) - rbar_(n-h+1) },
        f_b^ShortH = ShortH_b / sqrt( mean_j( ShortH_j^2 ) )

  - Weighted Standard Deviation (WSD; the recommended non-parametric estimator, about 69% efficiency):

        w_{d,b} = 1 if ( rbar_{d,b} / f_b^ShortH )^2 <= 6.635   (99% point of chi-square with 1 df), else 0
        WSD_b = sqrt( 1.081 x sum_d( w_{d,b} rbar_{d,b}^2 ) / sum_d( w_{d,b} ) ),
        f_b^WSD = WSD_b / sqrt( mean_j( WSD_j^2 ) )

    i.e. "the Taylor-Xu SD, after throwing out the returns that look like jumps, with 1.081 correcting for the
    truncation".
  - TML: the Andersen-Bollerslev Fourier form estimated by truncated maximum likelihood instead of OLS on logs —
    the smooth AND robust version (the OLS-on-logs FFF is hurt by both jumps and near-zero returns).
  - Result: with jumps in the data the classical SD and OLS-FFF profiles are biased at exactly the buckets where
    news lands; WSD / TML are not. Feeding the robust profile into a jump test removes most false jump flags at
    high-volatility times of day and recovers missed jumps at quiet times.

### 6. Lee & Mykland (2008) — the jump test and its time-of-day problem

- **Title:** Jumps in Financial Markets: A New Nonparametric Test and Jump Dynamics
- **Site / reference:** Review of Financial Studies 21(6), 2535-2563.
  https://econpapers.repec.org/RePEc:oup:rfinst:v:21:y:2008:i:6:p:2535-2563
- **Status:** citation and abstract verified by search; the statistic's basic form (return / bipower-based sigma)
  confirmed in arXiv:1912.07165 eq. (1)-(2); window sizes and Gumbel constants: standard form from memory, not read
  from the original.
- **What it says that is usable:**
  - Statistic: L_i = r_i / sigma_hat_i, with sigma_hat_i^2 = (1/(K-2)) x sum over the K-2 bars before i of
    |r_j| |r_{j-1}| (a trailing bipower "local volatility"; K about 270 for 5-minute data, 156 for 15-minute).
  - Jump flagged when ( |L_i| - C_n ) / S_n > -ln(-ln(1 - alpha)) (= 4.60 at 1%), where
    C_n = sqrt(2 ln n)/c - [ln(pi) + ln(ln n)] / (2 c sqrt(2 ln n)), S_n = 1 / (c sqrt(2 ln n)), c = sqrt(2/pi).
  - **The periodicity issue.** The trailing window spans several days (K = 270 five-minute bars is ~3.5 sessions),
    so sigma_hat is close to an all-day average. At the open the true volatility is far above that average, so
    ordinary opening bars are flagged as "jumps"; at midday the true volatility is below it, so real jumps are
    missed. Student replications on TAQ stocks (Van Tassel; Rognlie, Duke — found by search, not opened) report
    close to half of all flagged jumps falling in a short window after the open.
  - **This is MCF's problem in miniature.** Any trigger of the form "bar move > k x (a volatility number that does
    not know the clock)" — ATR fractions, a trailing all-day sigma, a fixed % — has the same bias: too easy early,
    too hard at midday.
  - Fix (Boudt-Croux-Laurent): filtered statistic FL_i = |r_i| / ( sigma_hat_i x f_hat_{b(i)} ), same critical value.

### 7. Lee-Mykland + MedRV + WSD in practice (full text read)

- **Title:** Predicting intraday jumps in stock prices using liquidity measures and technical indicators
- **Site:** arXiv:1912.07165 — https://arxiv.org/pdf/1912.07165
- **Status:** full text read (section 3.1).
- **What it says that is usable:**
  - Working recipe on 5-minute stock returns: daily level from MedRV over the last K = 5 days, periodic factor from
    the Boudt-Croux-Laurent WSD estimator, jump statistic = r_{t,i} / ( sigma_med_t x f^WSD_{t,i} ), Gumbel critical
    value as in Lee-Mykland. This is the exact "daily level x periodic factor" denominator, built from past and
    current-day bars only at the 5-minute scale.
  - Second usable detail: activity variables (number of trades, volume, trade size) are standardised by "dividing
    by the median of their data at the same time of the previous 60 days and subtracting 1"; spreads, imbalance and
    realised volatility by subtracting the same-time 60-day median. That is time-of-day RVOL and time-of-day
    de-meaning with a median, in a published paper, with a 60-session lookback.

### 8. Engle & Sokalska (2012) — daily x diurnal x intraday, 2,500 US stocks

- **Title:** Forecasting Intraday Volatility in the US Equity Market. Multiplicative Component GARCH
- **Site / reference:** Journal of Financial Econometrics 10(1), 54-83.
  https://econpapers.repec.org/RePEc:oup:jfinec:v:10:y::i:1:p:54-83 (working paper https://archive.nyu.edu/handle/2451/26361 —
  not reachable)
- **Status:** citation, model structure and pooling finding verified by search; formula: standard form.
- **What it says that is usable:**
  - r_{t,i} = sqrt( h_t x s_i x q_{t,i} ) x eps. h_t = daily variance forecast known before the day (they use a
    commercial risk-model forecast; a daily GARCH or trailing realised variance also works), s_i = diurnal
    variance = mean over days of r_{t,i}^2 / h_t for bin i, q = unit-mean GARCH(1,1) on what is left.
    10-minute returns on more than 2,500 US equities — the closest published match to MCF's universe.
  - **Pooling wins:** forecasts from a pooled cross-section of companies beat company-by-company estimation, and
    thinly traded names do best when grouped with other thinly traded names (group by liquidity / industry).
  - The third component matters: after dividing out daily level and clock, volatility is still clustered within
    the day (a busy 10:30 predicts a busy 10:40). A normalised trigger is "unusual for this clock time on a day
    like today", not "unusual given the last 20 minutes" — two different questions.

### 9. Zhang, Zhang, Cucuringu & Qian (2023) — intraday commonality (full text read)

- **Title:** Volatility Forecasting with Machine Learning and Intraday Commonality
- **Site:** arXiv:2202.08962 — https://arxiv.org/pdf/2202.08962
- **Status:** full text read (sections 3, 5.1.2, 6).
- **What it says that is usable:**
  - HAR-D: next-bucket realised volatility = a + b x D_{i,tau} + lag-1 intraday RV + daily / weekly / monthly RV,
    where D_{i,tau} is "the average diurnal realized volatility in the bucket-of-the-day tau computed from the last
    21 days" — a per-stock, 21-session, per-bucket mean as the diurnal term. Top-100 S&P 500 names, 2011-2021,
    1-minute returns aggregated to 10 / 30 / 65-minute buckets.
  - The diurnal shape for stocks is a reverse-J (open high, close somewhat high); cross-stock correlation of
    realised volatility rises with the bucket length (0.598 at 10-min, 0.731 at 30-min, 0.766 at 65-min) and rises
    through the day — so a pooled / market profile is a better description late in the day than early.
  - Models trained on pooled stocks work on stocks they never saw ("universal volatility mechanism"), which
    supports a pooled profile as the default with a per-stock correction on top. (Matches KQ-01: the clock was 54%
    of the gain, the stock's own-hour profile only 12%.)

### 10. Andersen, Thyrsgaard & Todorov (2019) — the profile is not constant

- **Title:** Time-Varying Periodicity in Intraday Volatility
- **Site / reference:** Journal of the American Statistical Association 114(528), 1695-1707.
  https://econpapers.repec.org/RePEc:taf:jnlasa:v:114:y:2019:i:528:p:1695-1707 (working paper CREATES RP 2018-05)
- **Status:** citation and abstract findings verified by search; full text not opened.
- **What it says that is usable:**
  - A formal test rejects "constant time-of-day factor" for the S&P 500: the shape changes with the volatility
    level. In high-volatility regimes the period before the close carries a significantly larger share of the
    day's variance than in calm regimes.
  - Consequence: a frozen profile goes stale (same lesson as KQ-01's frozen scales). Use a rolling window, and
    check the normalisation separately on high- and low-volatility days.

### 11. Christensen, Hounyo & Podolskij — is the clock enough?

- **Title:** Is the diurnal pattern sufficient to explain intraday variation in volatility? A nonparametric assessment
- **Site:** arXiv:2601.16613 — https://arxiv.org/abs/2601.16613 (also CREATES RP 2017-30; journal version not verified)
- **Status:** abstract read.
- **What it says that is usable:**
  - Divide returns by the diurnal factor; if the clock were the whole story the result would have constant
    volatility within the day. On a large set of equities the clock "explains a substantial share" of intraday
    variation "but other sources of heteroskedasticity remain".
  - Sets the honest expectation for KQ-04: normalising by the clock should remove a large part, not all, of the
    10:00-vs-14:00 gap; a remaining gap is expected, not a bug.

### 12. Allez & Bouchaud (2011) — the clock changes more than the variance

- **Title:** Individual and collective stock dynamics: intra-day seasonalities
- **Site:** arXiv:1009.4785 — https://arxiv.org/abs/1009.4785 (New Journal of Physics 13, 2011)
- **Status:** abstract read.
- **What it says that is usable:**
  - Besides the U in volatility: average correlation between stocks RISES through the day, and kurtosis (fat
    tails) is LOWEST at the open even though volatility is highest there. Early moves are mostly stock- or
    sector-specific; later moves are more market-driven and more "surprising".
  - Consequence: dividing by a standard deviation equalises the SIZE of a signal across the day, not its NATURE. A
    +3-sigma bar at 10:00 (idiosyncratic, thin tails) and at 14:00 (more market-wide, fatter tails) are not the
    same event; and with fatter tails later, "3 sigma" fires more often at 14:00 than a normal table implies. Test
    exceedance rates directly; do not assume them.

### 13. Heston, Korajczyk & Sadka (2010) — a clock effect in RETURNS, not volatility

- **Title:** Intraday Patterns in the Cross-section of Stock Returns
- **Site:** arXiv:1005.3535 — https://arxiv.org/abs/1005.3535 (Journal of Finance 65(4))
- **Status:** abstract read.
- **What it says that is usable:**
  - "A striking pattern of return continuation at half-hour intervals that are exact multiples of a trading day",
    lasting at least 40 sessions; volume, volatility and spread show similar same-time patterns but do not explain
    it; reversals inside an hour come from liquidity imbalance and bid-ask bounce.
  - Consequence for the design: a stock's own same-time-of-day history carries information beyond volatility, so a
    per-stock, per-bucket profile is not only a noise scaler. Keep "profile for scaling" (volatility) and "same
    clock-time return" (direction) as separate things; KQ-04 is about the first.

### 14. Yan (2021) — irregular spacing, non-parametric periodicity

- **Title:** Multiplicative Component GARCH Model of Intraday Volatility
- **Site:** arXiv:2111.02376 — https://arxiv.org/abs/2111.02376
- **Status:** abstract read.
- **What it says that is usable:** restates the three-part product (periodic x intraday stochastic x daily) of Engle
  (2012) and Andersen-Bollerslev (1998) and gives a non-parametric periodicity estimator that also works on
  irregularly spaced data. Not needed for bar data; cited as the open-access statement of the decomposition.

---

## B. Practitioner sources

### 15. Zarattini, Aziz & Barbon (2024/2025) — a time-of-day "noise area" used as the trigger

- **Title:** Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)
- **Site:** Swiss Finance Institute Research Paper 24-97;
  https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy
  (summary: https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/ ;
  author page concretumgroup.com not reachable). 4th place, Quantpedia Awards 2025.
- **Status:** existence, the 14-day same-time average and HH:00 / HH:30 checks verified by search; exact band
  formula: standard form from memory, not read from the original.
- **What it says that is usable:**
  - The trigger itself is clock-normalised: sigma_{HH:MM} = mean over the last 14 sessions of
    | price at HH:MM / that day's 09:30 open - 1 |. Bands: upper = max(open, prior close) x (1 + sigma_{HH:MM}),
    lower = min(open, prior close) x (1 - sigma_{HH:MM}). Inside = noise; outside = abnormal move for this time
    of day.
  - It is the practitioner form of "mean absolute move from the open by clock time", per symbol, short lookback,
    no daily-level division, no jump handling. Reported results are the authors' / a replication's backtest on SPY
    (source label for MCF purposes: outside backtest, not ours, not comparable to Live).
  - Note for MCF: this normalises the cumulative move since 09:30 — anchored on the 9:30 open, which MCF does not
    use as a reference (owner 2026-11-14: anchor after ~09:50). The same construction can be anchored at 09:50.

### 16. TradingView — "TE Relative Volume at Time: Time of Day Participation Percentile" (page read)

- **Site:** https://www.tradingview.com/script/70iCeyZ7/
- **Status:** page read.
- **What it says that is usable:**
  - Slot k = floor(minutes since midnight / bar minutes). Bar-level RVOL = volume / median (or mean) of the
    previous M = 20 same-slot volumes.
  - Percentile form: p_tod = ( count(V_i < V) + 0.5 x count(V_i = V) ) / n over the previous M same-slot bars —
    a rank, so no distribution assumption and no outlier problem. Also "session pace": today's cumulative volume
    ranked against cumulative volume at the same clock time on earlier sessions.
  - Missing bars are not inserted into the history. Nothing on half-days or the opening bar (pitfalls below).

### 17. TradingView — "Intraday RVOL Overlay: Time-of-Day Relative Volume" and "Relative Volume" scripts (search summary)

- **Site:** https://in.tradingview.com/scripts/cumulativevolume/ ; https://de.tradingview.com/script/hzQGxwoj-Relative-Volume/
- **Status:** search summary only.
- **What it says that is usable:** the two standard RVOL definitions. (a) bar-level: this bar's volume / median of
  the same slot on earlier days; (b) cumulative: cumulative volume up to this time today / average cumulative
  volume up to this time on earlier days. Conventional reading 1.0 = normal, 1.5x / 2x = elevated (conventions, not
  evidence). (b) is smooth but slow to notice a burst late in the day; (a) is fast but noisy on thin names.

### 18. TradingView — "Coldbore Labs: Time-of-Day Volatility" and "Intraday Volatility Clock" (search summary)

- **Site:** https://www.tradingview.com/script/OmenUcTP/ ; https://it.tradingview.com/script/p70vR7M7-Intraday-Volatility-Clock/
- **Status:** search summary only.
- **What it says that is usable:** bar range / expected range for that clock bucket, where expected = MEDIAN of
  roughly the last 20 sessions' ranges in the bucket (medians because ranges are right-skewed), with a 25th-75th
  percentile "normal" band, and the expectation read BEFORE the current bar is added to the pool (no look-ahead).
  Both authors state the tool says nothing about direction. This is the simplest robust range-based profile.

### 19. Reference implementation — R package `highfrequency`, `spotVol(method = "detPer")`

- **Site:** CRAN `highfrequency` (Boudt, Cornelissen, Payseur and co-authors);
  https://search.r-project.org/CRAN/refmans/highfrequency/html/spotVol.html (not reachable from this session)
- **Status:** not opened; listed as the place to verify the constants of section 5.
- **What it says that is usable:** deterministic-periodicity spot volatility r_{t,i} = f_i x s_t x u_{t,i} with a
  choice of daily level (bipower variation, MedRV, realised variance) and of periodic estimator (SD, MAD,
  ShortestHalf, WSD non-parametric; OLS or TML for the Fourier form with optional dummies). Use it to cross-check a
  Python implementation on one symbol before trusting any profile.

---

## What this means for an MCF study

Not a study design (the next agent writes PREREG.md) and nothing here is scored. Definitions, pitfalls, and what
the question should be tested as.

### Candidate estimators (all computable from 1-min / 5-min bars, past sessions only)

Common inputs. D(d) = the W sessions strictly before session d (e.g. W = 20 or 60; W is a configuration to count).
Buckets b = 5-minute bars from 09:30 (use 5-min, or 5-min ranges built from 1-min bars; KQ-01: 1-min bars are too
noisy, 27% have high = low). x_{s,d,b} = the bucket's size measure: |r| (close-to-close) or hl = ln(High/Low).
Level L_{s,d'} for a PAST session d' in D(d) = that session's own whole-day level (e.g. sqrt(BV/N), MedRV, or the
session's median 5-min range) — fine, the session is finished. Level for TODAY must be known at the decision
minute: a prior-sessions number (ATR14 as the system uses it, or the trailing 20-session median of L) optionally
updated with today's bars up to the decision minute — never today's full-day level.

**E1. Per-bucket mean absolute (the plain "z-score by time bucket" denominator).**

    m_{s,b} = mean over d' in D(d) of ( x_{s,d',b} / L_{s,d'} )
    f_{s,b} = m_{s,b} / mean_j( m_{s,j} )                              (j over the tradable buckets)

  Simple, transparent, per stock. Sensitive to one news bar; noisy on thin names with W = 20.

**E2. Per-bucket root-mean-square (Taylor-Xu SD).**

    SD_{s,b} = sqrt( mean over d' of ( r_{s,d',b} / L_{s,d'} )^2 )
    f_{s,b} = SD_{s,b} / sqrt( mean_j( SD_{s,j}^2 ) )

  The textbook estimator; the right scale if the trigger is a variance-type quantity. Most jump-sensitive of all.

**E3. Robust per-bucket (median, or Boudt-Croux-Laurent WSD).**

    median form:  f_{s,b} = median_{d'}( x_{s,d',b} / L_{s,d'} ) / mean_j( median_{d'}( x_{s,d',j} / L_{s,d'} ) )
    WSD form:     as in source 5: ShortH_b -> weights w = 1{ (rbar / f^ShortH_b)^2 <= 6.635 } ->
                  WSD_b = sqrt( 1.081 x sum(w rbar^2) / sum(w) ) -> normalise

  Jumps and earnings bars stop contaminating the profile. Median form needs no constants and is what practitioners
  use (source 18). Caveat: with |r| on thin names the median can be 0 (zero-return buckets) — use hl or wider
  buckets.

**E4. Smooth profile (flexible Fourier form, or any smoother across neighbouring buckets).**

    ln f_b^2 = mu_0 + mu_1 (b/N1) + mu_2 (b^2/N2) + sum_{p=1..P}( gamma_p cos(2 pi p b/N) + delta_p sin(2 pi p b/N) )
               + dummies for special buckets,       fitted to  2 ln( x_{s,d',b} / L_{s,d'} )  over d' in D(d)
    f_b = exp(fitted/2), then normalise

  Fewer parameters (about 2P + 3 instead of 78), so usable with short lookbacks; needs a floor on x to avoid ln 0;
  blurs the 10:00 / 14:00 / close spikes unless they get dummies. A cheap stand-in: a centred 3-bucket moving
  average of E1 or E3.

**E5. Pooled profile with per-stock shrinkage (Engle-Sokalska pooling; KQ-01 clock-vs-own-hour split).**

    f^pool_{g,b} = E1 or E3 computed over ALL stock-sessions of group g (g = liquidity third / price tier / ETF vs
                   single stock), each stock-session first divided by its own level L_{s,d'}
    f_{s,b} = ( n_s / (n_s + k) ) x f^own_{s,b} + ( k / (n_s + k) ) x f^pool_{g(s),b}        (k fixed in advance)

  The pooled part is very stable (thousands of stock-sessions per bucket); the per-stock part corrects names with a
  truly different day shape. Expectation from KQ-01 and source 9: the pooled clock carries most of the benefit.

Two side definitions the next agent will need alongside any of the above:

- Normalised trigger: z_{s,d,b} = x_{s,d,b} / ( L_today_{s,d} x f_{s,b} ) for a bar; for a move over a window of
  buckets B, divide by L_today x sqrt( sum_{b in B} f_{s,b}^2 ) (variances add, factors do not).
- Time-of-day RVOL (same idea for volume): RVOL_{s,d,b} = V_{s,d,b} / median_{d'}( V_{s,d',b} ) (bar) or
  cumV_{s,d,<=b} / median_{d'}( cumV_{s,d',<=b} ) (cumulative); or the percentile rank of source 16.

### Known pitfalls

1. **Jumps contaminate the profile.** One earnings / news bar can set a bucket's mean square for the whole lookback
   (worst for E2 with W = 20). Use E3, or drop from the profile history the stock-sessions that are event days
   for that stock. The same contamination hits the daily level: use bipower / MedRV / a median range, not the
   plain sum of squares.
2. **Look-ahead through the daily level.** The academic recipe standardises a day's returns by that SAME day's
   bipower variation — future information at 10:00. Legal for finished past sessions inside the profile; illegal
   for today's trigger. Today's level must come from earlier sessions (plus today's bars up to the decision
   minute). Also read the profile before adding today's bar (source 18).
3. **Multiplicative decomposition is an approximation.** sigma = level x factor assumes the SHAPE is the same on
   quiet and wild days. It is not (source 10: the close takes a larger share in high-volatility regimes; source 11:
   heteroskedasticity remains after the clock is removed). Check the normalisation separately on high- and
   low-level days and on gap days; an optional fix is the J = 1 term of the Fourier form (shape depends on level).
4. **The open-auction minute and the first 20 minutes.** The 09:30 bar holds the opening cross (huge volume, a
   price jump from the prior close, wide spread). If it sits inside the normalisation ("mean f^2 = 1 over the
   day") it changes every other bucket's factor. Normalise over the tradable window only (09:50-15:55, in line
   with the 09:50 anchor) or do not normalise at all — only RATIOS of f between buckets matter for the question.
   Same for the 15:55-16:00 closing bucket (closing-auction positioning).
5. **Half-days and odd sessions.** On a 13:00 close the U is compressed: "14:00" does not exist and 12:30 behaves
   like 15:30. Exclude half-days from the profile history and from the test, or key those sessions by minutes
   to the close. Also: halts, LULD pauses and missing bars (a missing bar is not a zero; do not insert it), and
   stale split-adjusted bars (TOD-1216 dropped 100 such lots).
6. **Scheduled events sit exactly on the two clock times in the question.** 10:00 ET carries macro releases on some
   days; 14:00 ET carries the FOMC statement 8 days a year. The plain profile blends event and non-event days
   (source 3). Flag those sessions (calendar known before the day) and report with and without them.
7. **Stock-specific vs market-wide profile.** Per-stock, per-bucket estimates from 20 sessions are noisy (one
   number from 20 observations has roughly a 16-22% standard error before jumps); pooled estimates are stable but
   miss real differences (ETFs vs single stocks, leveraged ETFs, ADRs with a home-market close, thin names whose
   5-min returns are often zero). Published evidence favours pooled by liquidity group (source 8); KQ-01 measured
   clock 54% vs own-hour profile 12% of the gain on our own bars.
8. **Stale profiles.** A frozen profile drifts (KQ-01 lesson; source 10). Rolling window, walk-forward by date.
9. **Zero returns and tick size.** Low-priced / thin names have many zero 5-min returns and a range floor of one
   tick, so their "profile" is partly a tick-size effect and flatter than the truth. Ranges beat close-to-close
   returns; consider a minimum-activity filter rather than a floor constant.
10. **Sigma units are not probability units.** Tails are thinner at the open and fatter later (source 12), so the
    same z threshold does not give the same firing rate across the day even with a perfect variance profile. A
    percentile-by-bucket trigger (source 16) fixes the firing rate by construction, at the cost of saying nothing
    about size.
11. **Normalising the trigger is not the same as normalising the outcome.** The clock already explains why R
    means different things at different times (KQ-01: 0.25 x ATR14 is ~0.6 of the coming hour at 09:50 and ~1.4
    at 13:00). A z-trigger at 14:00 selects a SMALLER move in % than at 10:00; whether that smaller move clears
    round-trip cost is a separate question and must be shown next to any "equalised" result (costs always in,
    LR8, when R is shown).
12. **Within-day clustering remains.** After level and clock, a busy quarter-hour still predicts a busy next
    quarter-hour (source 8's q component). A clock-normalised trigger will still bunch on active days; that is
    expected and is not evidence the profile is wrong.

### What "a signal means the same move at 10:00 and 14:00" should be tested as

The sentence hides three different claims. They should be tested separately, in this order, raw trigger vs
normalised trigger side by side, all with profiles from earlier sessions only and decision times after 09:50.

- **T1. Same rarity (calibration of the trigger).** For a fixed threshold c, the firing rate
  P( trigger > c | bucket ) should be flat across clock buckets under the normalised trigger and steeply
  open-heavy under the raw one. Read-out: firing rate per stock-bucket by time of day; ratio of the highest to
  the lowest bucket (raw vs normalised); the same for the mean and the 90th / 99th percentile of z by bucket.
  Flat mean but non-flat tail = pitfall 10. This is a measurement on bars ("2-year history bars" /
  "Live session bars"), no R involved.
- **T2. Same forward meaning (what follows the signal).** Conditional on firing at the same threshold, compare
  what happens next across buckets, in two unit systems reported side by side:
  (a) in forward-volatility units — the next-h-minutes move divided by its expected size for that clock time and
  level (the KQ-01 forecast or L x sqrt(sum f^2)); "same meaning" = the distribution of this ratio (mean
  continuation / reversal, hit rate of a fixed multiple) does not depend on the bucket;
  (b) in money units — the same forward move in bp and as a multiple of the round-trip cost (LR8 basis); "same
  meaning" here will generally FAIL by construction at midday (smaller moves, same cost) and that gap should be
  quantified, not hidden (pitfall 11).
  The comparison of interest is the spread across buckets (e.g. 10:00-10:30 vs 14:00-14:30) under raw vs
  normalised triggers, with a per-session paired difference so the day-clustered t applies.
- **T3. Same information (does normalising improve the sort?).** Within a bucket the profile is a constant, so
  normalising cannot change the ranking of signals inside one bucket for a pooled profile; it only changes which
  signals are selected ACROSS buckets (and across stocks, if per-stock). So the honest lift test is at a matched
  number of signals: take the top-K raw triggers and the top-K normalised triggers per session and compare their
  forward outcome (signed where the trigger has a direction; costs in if R is shown). "No lift" is a valid result:
  it would mean the clock normalisation re-labels signals without improving them.

Reporting needs that follow from the house rules (for the next agent, not designed here): every read-out by
session with n, sessions, day-clustered t, value w/o best day, w/o top 2 days, best-day share; half-days and
event days shown separately; high- vs low-level days shown separately (pitfall 3); each estimator x lookback x
bucket-width x pooled/per-stock choice counted as a configuration; locked block 2024-11-01..2025-02-28 never read
and no session on or after 2026-12-28 touched; report-only — no time-of-day on/off switch, gate or per-setup filter
is implied by any of the above (rule 26).

### One-paragraph bottom line

The outside method is settled and simple: volatility at clock time t = a daily level x a repeating time-of-day
factor; estimate the factor per bucket from past sessions (robustly, because jumps poison it; pooled by liquidity
group, because per-stock estimates are noisy), divide triggers by level x factor, and re-estimate on a rolling
window because the shape drifts with the volatility regime. The literature's own warning is that the clock
explains a large part but not all of intraday volatility variation, and that equal sigma does not mean equal
rarity (tails differ by time of day) or equal profit after costs (midday moves are smaller). So the MCF question
splits into: does normalising make triggers equally rare across the day (likely yes), equally meaningful in
volatility units (open), and better at picking moves that clear costs (open; "no lift" is a real possibility).
