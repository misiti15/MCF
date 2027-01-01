Educational only — not financial advice

# KQ-18 Trend-or-chop hour (direction-free) — outside sources

Run 2027-01-01-16 KQ, area KQ-18. Research only, forecast scoring only (no trades, no R, no simulator).

Question: can we say at 09:50 / 10:30 / 11:30 / 13:00 / 14:30 ET whether the NEXT 60 minutes will trend or chop,
measured as efficiency e = |close − open| ÷ (high − low) of that hour, beyond the base rate and the clock?

This file records outside methods only. No market data was read here. Configurations tried on market data: 0.
Section 12 holds three small checks on MADE-UP random walks (labelled "synthetic", not a market result).

## How each entry was checked (read this first)

Web search and page fetches on 2027-01-01. This session's network allows arxiv.org but NOT most university /
publisher / practitioner hosts. These failed to resolve and would have to be allowed in the session's network
settings to read the originals: public.econ.duke.edu, www3.nd.edu, alexandria.unisg.ch, www.sfi.ch,
econpapers.repec.org, repec.econ.au.dk, is.muni.cz, web.mit.edu, search.r-project.org, ar5iv.labs.arxiv.org,
www.luxalgo.com, in.tradingview.com, www.fernuni-hagen.de. SSRN and alphaarchitect.com returned HTTP 403.
Quantpedia / Robot Wealth / Quantocracy: a targeted search returned nothing usable from them (0 entries below).

Status labels used on every entry:
- OPENED = the page or PDF text was read in this session.
- SEARCH-VERIFIED = title / authors / venue confirmed by search-result records and snippets; full text not read.
- FORMULA FROM MEMORY = the standard textbook form, not read from the original in this session. Check once against
  an open implementation before any number built on it is published (same caveat as the KQ-01 SOURCES.md).
- UNVERIFIED = seen only as a secondary mention.

Honest headline of the scout: **no source was found that forecasts the efficiency (net move ÷ range) of a coming
intraday window.** The literature gives (a) the descriptive statistics, (b) evidence that intraday return
autocorrelation is small, negative at short horizons and weakly positive from ~30 minutes up, and (c) direction
forecasts (intraday momentum) that can be read direction-free. KQ-18 is therefore a genuinely new target; expect a
small effect or none.

---

## 0. Notation (same as KQ-01 where it overlaps)

One symbol, one session. 1-minute bars i with O_i, H_i, L_i, C_i. A "block" is k consecutive 1-minute bars merged
into one bar (O = first open, H = max high, L = min low, C = last close); k = 5 unless stated.

- u = ln(H/O) >= 0, d = ln(L/O) <= 0, c = ln(C/O), hl = u − d = ln(H/L).
- Target for decision time T: the merged bar over [T, T+60min): **e_next = |c| ÷ hl** (0 = pure chop, 1 = straight
  line). Undefined when hl = 0 (drop and count).
- Every feature uses bars with end time <= T only (strictly before the decision), and nothing before 09:50 is a
  DECISION; bars from 09:30 may be used as inputs at T >= 09:50. No prior-close anchor in the primary features
  (owner direction-anchor rule 2026-11-14): "today so far" starts at 09:30 and is read at 09:50 or later.

---

## 1. Kaufman efficiency ratio ("fractal efficiency")

- **Source:** Perry J. Kaufman, *Smarter Trading* (1995) and *New Trading Systems and Methods*. Book not opened.
- **Status:** SEARCH-VERIFIED (formula confirmed by the TC2000 help page snippet
  https://help.tc2000.com/m/69445/l/755884-kaufman-efficiency-ratio : "100 × (C − C[x]) / SUM(ABS(C − C1), x)";
  the 1995 book attribution comes from secondary pages only = UNVERIFIED as to edition/page).
- **Formula:** ER_n = |C_t − C_{t−n}| ÷ Σ_{i=1..n} |C_{t−i+1} − C_{t−i}|, between 0 and 1.
- **Claim:** a signal-to-noise reading of a price path; it drives Kaufman's adaptive moving average. It is a
  DESCRIPTION of the window just seen. No out-of-sample claim that it forecasts the next window was found.
- **Map to 1-minute bars:** ER on 1-minute closes from 09:30 to T, and on the trailing 60 minutes. Note the
  difference from the registry target: ER divides by PATH LENGTH (sum of |1-min moves|), the target divides by the
  high-low RANGE. ER shrinks with the number of steps (a random walk of 60 steps has mean ER ~0.13, section 12), so
  it must be compared like-for-like (same n) or converted to a percentile by clock.

## 2. Variance ratio (Lo and MacKinlay)

- **Source:** Andrew W. Lo, A. Craig MacKinlay, "Stock Market Prices Do Not Follow Random Walks: Evidence from a
  Simple Specification Test", Review of Financial Studies 1(1), 41-66, 1988. Companion: "The Size and Power of the
  Variance Ratio Test in Finite Samples: A Monte Carlo Investigation", Journal of Econometrics 1989 (NBER t0066).
- **Status:** SEARCH-VERIFIED (citation). Originals not reachable. The test-statistic formulas below were read from
  a SECONDARY source that restates them (section 3 paper), not from the 1988 article.
- **Formula:** VR(q) = Var(q-period return) ÷ (q × Var(1-period return)).
  VR(q) ≈ 1 + 2 Σ_{j=1..q−1} (1 − j/q) ρ(j), where ρ(j) is the lag-j autocorrelation of 1-period returns.
  VR > 1 = returns continue (trend), VR < 1 = returns reverse (chop), VR = 1 = random walk.
  Robust z*(q) = (VR(q) − 1) ÷ sqrt(φ2(q)), φ2(q) = Σ_{j=1..q−1} [2(q−j)/q]² δ(j),
  δ(j) = n Σ_t (r_t − m)²(r_{t−j} − m)² ÷ [Σ_t (r_t − m)²]². (As restated in arXiv 2606.29591; check against the
  original before relying on z*.)
- **Claim:** weekly US stock index returns 1962-1985 reject the random walk (positive autocorrelation); the
  statistic is robust to changing volatility.
- **Map to 1-minute bars:** VR_today(k, q) = Σ (q·k-minute log returns)² ÷ Σ (k-minute log returns)² over the same
  span from 09:30 to T (non-overlapping; equal total time so no extra factor). Suggested (k, q): (1, 5), (5, 3),
  (5, 6). With 20 minutes of data at 09:50 only (1, 5) is computable; flag 09:50 as thin.
- **Warning from section 12 (synthetic):** 1-minute autocorrelation of ±0.2 moves the hour's mean efficiency only
  from 0.49 to 0.52. Hour efficiency is driven by drift at the 30-60-minute scale, so VR at (1, 5) is expected to
  be a weak lever; the coarser (5, 6) pair is the relevant one.

## 3. Sign vs magnitude in return autocorrelation (recent preprint)

- **Source:** Victoria Portnaya, "The Bounce Has No Direction: Sign, Magnitude, and the Microstructure of Equity
  Return Predictability", arXiv:2606.29591, submitted 28 June 2026 (q-fin.TR). https://arxiv.org/abs/2606.29591
- **Status:** OPENED (abstract page). Unreviewed preprint, single author; derivations not checked.
- **Method:** splits return autocorrelation into a sign channel and a magnitude channel; shows VR(q) = 1 + 2C_q
  (spectral reading of the Lo-MacKinlay statistic).
- **Claims:** SPY DAILY lag-1 autocorrelation −0.081 (z −7.4) comes from magnitude (a big move is followed by a
  smaller one), not direction (sign test p = 0.11); a directional reversal shows at lag 3 (p = 0.02).
- **Why it matters here:** a low VR can come from shrinking move sizes, not from back-and-forth direction. KQ-18's
  target is direction-free shape, so a VR feature should be reported next to a pure sign feature (section 10, F6)
  to see which channel carries any forecast. Daily data in the paper; the intraday carry-over is our assumption.

## 4. Parkinson, Garman-Klass, Rogers-Satchell: drift sensitivity of range estimators

- **Sources:** Parkinson (1980) J. Business 53(1) 61-65; Garman, Klass (1980) J. Business 53(1) 67-78;
  L.C.G. Rogers, S.E. Satchell, "Estimating Variance From High, Low and Closing Prices", Annals of Applied
  Probability 1(4), 504-512, 1991 (https://projecteuclid.org/euclid.aoap/1177005835); Yang, Zhang (2000)
  "Drift-independent volatility estimation based on high, low, open, and close prices", J. Business 73(3).
- **Status:** citations SEARCH-VERIFIED (also cited in the reference list of arXiv:1112.4534, Buescu, Taksar, Koné
  2011, whose PDF text was OPENED: it names Rogers-Satchell as the drift-handling estimator and builds Yang-Zhang
  as V0 + k·VC + (1−k)·VRS). Search snippets: Rogers-Satchell "unbiased for all drifts", efficiency 6.0 at zero
  drift and above 2 for any drift; Garman-Klass "biased from non-zero drifts". Formulas: FORMULA FROM MEMORY.
- **Formulas (per merged bar, log units):**
  - Parkinson: v_P = hl² ÷ (4 ln 2) = 0.3607 × hl²
  - Garman-Klass: v_GK = 0.5 × hl² − (2 ln 2 − 1) × c² = 0.5 × hl² − 0.3863 × c²
  - Rogers-Satchell: v_RS = u(u − c) + d(d − c)   (each term >= 0, so v_RS >= 0; it is 0 on a straight-line bar)
- **Claim used:** under zero drift all three estimate the same variance; with drift, Parkinson (and Garman-Klass)
  read too high and Rogers-Satchell does not. So the GAP between them is a reading of drift relative to noise —
  exactly "trend vs chop" — without using direction.
- **Map to 1-minute bars (the registry's second feature):** drift share
  G(k; span) = 1 − mean(v_RS over k-minute blocks in the span) ÷ mean(v_P over the same blocks).
  G near 0 or slightly negative = no drift inside the blocks (chop); G toward 1 = blocks are straight lines (trend).
  Also the Garman-Klass form: G_GK = 1 − mean(v_RS) ÷ mean(v_GK).
- **Three build warnings:**
  1. At k = 1 the gap is almost pure tick noise and many 1-minute bars have high = low (KNOWLEDGE.md: KQ-01 found
     this on thin names). Build on k = 5 / 15 / 30-minute blocks or on the whole span as one bar.
  2. Discrete sampling biases both estimators down and not equally: on a 60-step synthetic random walk the mean
     v_RS is 0.78 and the mean v_P 0.84 of the true variance, so G of a driftless path is NOT 0 (mean −0.09 on one
     merged bar; section 12). Use G as a ranked feature or a percentile by clock, never against a fixed 0 line.
  3. On ONE merged bar, G and the bar's own efficiency e are almost the same number (synthetic correlation 0.92).
     The registry's two features are only distinct information when G is built from SUB-blocks (k-minute bars
     averaged) while e is taken on the whole span. PREREG should fix k and say so, or it will count one feature
     twice.

## 5. Realised range vs realised variance

- **Sources:** Martin Martens, Dick van Dijk, "Measuring volatility with the realized range", J. Econometrics
  138(1), 181-207, 2007. Kim Christensen, Mark Podolskij, "Realized range-based estimation of integrated variance",
  J. Econometrics 141(2), 323-349, 2007 (posted as arXiv:2601.20463, https://arxiv.org/abs/2601.20463).
- **Status:** Martens-van Dijk SEARCH-VERIFIED; Christensen-Podolskij abstract OPENED. Formula FROM MEMORY.
- **Formula:** RRV = Σ_blocks hl_block² ÷ (4 ln 2); RV = Σ (1-minute log return)².
- **Claims:** replacing squared returns by normalised squared ranges is about 5 times more precise than realised
  variance on full paths; with discrete data the range is biased DOWN (true extremes unobserved) and needs a
  correction that depends on how many observations build each range.
- **Map:** ratio RRV(k-minute blocks) ÷ RV(1-minute) over 09:30..T as a supporting drift/roughness reading
  (above its clock-typical level = blocks travel further than 1-minute noise implies). Secondary; overlaps F2/F3.

## 6. Realised semivariance and signed jumps

- **Sources:** Ole E. Barndorff-Nielsen, Silja Kinnebrock, Neil Shephard, "Measuring downside risk - realised
  semivariance", CREATES Research Paper 2008-42 / Oxford Economics WP 382 (2008). Andrew J. Patton, Kevin Sheppard,
  "Good Volatility, Bad Volatility: Signed Jumps and the Persistence of Volatility", Review of Economics and
  Statistics 97(3), 683-697, 2015 (doi 10.1162/REST_a_00503).
- **Status:** SEARCH-VERIFIED (definition of RS− confirmed in the search snippet of the CREATES paper; limits
  confirmed from the Shephard slides snippet). Full texts not reachable. The signed-jump formula is FROM MEMORY.
- **Formulas:** RS+ = Σ r_i² · 1{r_i > 0}, RS− = Σ r_i² · 1{r_i < 0}, RV = RS+ + RS−.
  Each converges to half the integrated variance plus the squared jumps of its own sign.
  Signed jump variation ΔJ = RS+ − RS−.
- **Claims:** (S&P 500 and 105 stocks, high-frequency data) future volatility is tied more to past NEGATIVE-return
  volatility; jump sign matters (negative jumps raise, positive jumps lower later volatility). These are claims
  about the SIZE of later moves, not their shape.
- **Map (direction-free):** one-sidedness A = |RS+ − RS−| ÷ (RS+ + RS−) on 1-minute returns 09:30..T and on the
  trailing 60 minutes: 0 = balanced up/down variance, 1 = all variance on one side. A supporting "was the move so
  far one-sided" feature; only |.| is used so no direction enters.

## 7. Market intraday momentum (direction results read direction-free)

- **Source A:** Lei Gao, Yufeng Han, Sophia Zhengzi Li, Guofu Zhou, "Market intraday momentum", Journal of
  Financial Economics 129(2), 394-414, 2018. **Status:** SEARCH-VERIFIED (nd.edu PDF and Alpha Architect summary
  not reachable). Claim (abstract as quoted in search records): on SPY 1993-2013 the first half-hour return
  MEASURED FROM THE PRIOR CLOSE predicts the last half-hour return, predictive R² about 1.6%, stronger on
  high-volatility and high-volume days.
- **Source B:** Guido Baltussen, Zhi Da, Sten Lammers, Martin Martens, "Hedging demand and market intraday
  momentum", Journal of Financial Economics 142(1), 377-403, 2021. **Status:** SEARCH-VERIFIED. Claim: across 60+
  futures 1974-2020 the return from the prior close to the last 30 minutes predicts the last 30 minutes; tied to
  gamma hedging (options market makers, leveraged ETFs); reverses over following days.
- **Source C:** Carlo Zarattini, Andrew Aziz, Andrea Barbon, "Beat the Market: An Effective Intraday Momentum
  Strategy for S&P500 ETF (SPY)", Swiss Finance Institute Research Paper 24-97, SSRN 4824172 (first version
  2024-05-10, this version 2025-02-03). **Status:** SEARCH-VERIFIED (abstract); PDF host not reachable.
  Claim (their backtest, their costs, 2007 to early 2024): total return 1,985%, 19.6% a year, Sharpe 1.33 — NOT an
  MCF number and not checked. Noise-area formula, FROM MEMORY and to be re-read before use:
  σ(hh:mm) = average over the last 14 sessions of |Close(hh:mm) ÷ Open(09:30) − 1|;
  upper = max(Open_today, Close_yesterday) × (1 + σ(hh:mm)); lower = min(Open_today, Close_yesterday) × (1 − σ).
  Price outside the band = "abnormal imbalance", they follow it.
- **Why they matter for a shape forecast:** all three say "a move that is already large for this time of day tends
  to continue" on the index. Read without direction: when |move so far| is large in its own clock-specific noise
  units, the next window should be more efficient. That gives a direction-free feature (F5).
- **MCF conflicts to respect:** all three anchor at the prior close or the 09:30 open; MCF's direction work is
  anchored at the ~09:50 state. The feature below uses the 09:30 open only as a measuring point for a quantity read
  at >= 09:50 and a second version anchored at 09:50. Baltussen et al.'s gamma channel was already tested on MCF
  data as a direction call (KQ-05: FAIL) — do not re-open it here. These are INDEX results; single stocks differ
  (section 8).

## 8. Intraday autocorrelation in single stocks: what the base rate should look like

- **Source A:** Steven L. Heston, Robert A. Korajczyk, Ronnie Sadka, "Intraday Patterns in the Cross-Section of
  Stock Returns", Journal of Finance 65(4), 1369-1407, 2010; arXiv:1005.3535. **Status:** OPENED (arXiv abstract).
  Claims: NYSE stocks, 13 half-hour intervals; half-hour returns REVERSE over the next several half-hours (temporary
  liquidity imbalance lasting under an hour, plus bid-ask bounce); returns continue at lags that are exact
  multiples of one day (same half-hour, next days) for at least 40 days; volume / volatility / spread show the same
  clock pattern but do not explain it.
- **Source B:** Sara A. Safari, Christof Schmidhuber, "Trends and Reversion in Financial Markets on Time Scales
  from Minutes to Decades", arXiv:2501.16772 (v1 2025-01-28). **Status:** OPENED (HTML full text, via a reader
  summary). Method: trend strength φ = weighted sum of past standardised returns (weights n·exp(−2n/T), a trend
  t-statistic clipped at ±2.5); regress next return on φ, φ³ (and φ⁵, sign(φ) intraday). Claims on 14 years of
  FUTURES tick data: at 2-16 minutes markets mean-revert (b = −0.912%, tick-size term significant); the reversion
  regime ends at about 30 minutes; at >= 1 hour weak trends persist (b = +0.132%) and strong trends revert
  (c = −0.039%).
- **Source C:** William H. Press, "NYSE Price Correlations Are Abitrageable Over Hours and Predictable Over Years"
  [title as printed], arXiv:2305.08241 (2023-05-14). **Status:** OPENED (abstract). Claims: ~1,000 NYSE stocks,
  1-minute prices 2018-2022; Hurst exponent 0.465 (slightly mean-reverting); about 45% of a stock's 1-hour return
  variance is explained by co-movement with other stocks, more in high-volatility periods; his arbitrage returns
  assume zero costs (not usable as a return claim).
- **Source D (UNVERIFIED, host not reachable):** a working paper at fernuni-hagen.de (cesa_wp_14) on the term
  structure of intraday return autocorrelations in US stocks; the search snippet says average autocorrelations are
  mostly negative, with continuation in large stocks, under market stress and in the first half-hour. Not read;
  authors and date not confirmed. Also a 2025 nd.edu working paper on end-of-day REVERSAL in single stocks (last
  30 minutes), UNVERIFIED.
- **What this means for KQ-18:**
  1. Expect single-stock hour efficiency to sit at or slightly BELOW the random-walk value, and to differ by clock
     (section 12 gives the random-walk value: about 0.51 for 60 one-minute steps). The clock base rate is a real
     competitor, as the registry question says.
  2. The 30-minute boundary (Safari-Schmidhuber) says: measure trendiness on 30-60-minute structure, not on
     1-minute wiggles.
  3. 45% common variance at one hour (Press) says: a stock's hour is often the MARKET's hour. SPY's own
     today-so-far efficiency / drift share is a legitimate extra feature, and it also means observations on one
     date are not independent — hence the day-clustered t the rules already require.
  4. Same-half-hour continuation across days (Heston et al.) says: the stock's own efficiency in the SAME clock
     window on prior days is a fair baseline input (F8).

## 9. Hurst exponent / DFA intraday

- **Sources:** Press (section 8C) for the 1-minute NYSE Hurst 0.465. A search also surfaced an SSRN paper
  "Measuring the Memory Structure of Intraday Returns: Evidence from E-mini S&P 500 Futures" (SSRN 6809080;
  HTTP 403, authors/date not confirmed = UNVERIFIED) whose snippet says the R/S Hurst estimator overstates
  persistence on 1-minute data, and a 2026 arXiv paper (2610.11028, snippet only = UNVERIFIED) reporting whole-series
  variance-ratio verdicts of random walk 79.6% / mean-reverting 18.75% / trending 1.7% over 240 series with rolling
  Hurst near 0.5.
- **Decision:** NOT a candidate feature. A Hurst/DFA fit on 20-240 one-minute points is too noisy, the estimator is
  biased at this frequency, and MCF's own record is 0/5 for Hurst/entropy rule stacks (KNOWLEDGE.md, steady_1201).
  The variance ratio (section 2) carries the same idea with one number and a known null.

## 10. Order-flow autocorrelation

- Not pursued: 1-minute OHLCV bars carry no signed trades, and the tick-rule proxies need trade-level data. The only
  bar-level stand-in is the sign-run feature F6 below. No source cited.

## 11. "Trend day" practitioner work

- **Status:** UNVERIFIED as evidence. Search surfaced a CEU thesis (Luca Polledro, 2018, etd.ceu.edu; not opened)
  on predicting ES-futures trend days from the prior session, a Scribd copy of a practitioner note "Capturing Trend
  Days" (open and close at opposite extremes after range contraction / NR7), and TradingView scripts (trend day =
  open within 15% of one extreme and close within 15% of the other). Nothing from Quantpedia, Robot Wealth or
  Quantocracy came back.
- **Usable idea only:** range CONTRACTION before expansion. Direction-free feature F7 (today-so-far range vs the
  name's own typical range by this clock). MCF guardrail: day-type SWITCHES are on the stop-doing list (rule 26);
  KQ-18 scores a forecast only and proposes no switch.

---

## 12. Three synthetic checks (made-up random walks, NOT market data; seed fixed; 40,000 paths each)

Purpose: to know what "no information" looks like before reading real bars.

1. Random-walk value of the target. Gaussian random walk, one merged bar:
   60 steps: mean e 0.510, median 0.520, quartiles 0.28 / 0.74, share with e >= 0.7: 29%, with e < 0.2: 18%.
   600 steps: mean 0.478. 6,000 steps: mean 0.466. So the "chance" level depends on how finely the path is
   sampled; for an hour of 1-minute bars it is about 0.51, and real bars with ticks and high = low minutes will
   differ again. Use the EMPIRICAL clock-by-clock base rate, never 0.5.
   Kaufman ER on 60 steps: mean 0.129 (theory sqrt(2 ÷ (π·60))·... = 0.129).
2. 1-minute autocorrelation barely moves hour efficiency. AR(1) coefficient −0.2 / −0.1 / 0 / +0.1 / +0.2 →
   mean e 0.494 / 0.500 / 0.509 / 0.514 / 0.522 (VR(5) 0.73 / 0.86 / 1.00 / 1.17 / 1.36). Drift moves it a lot:
   drift of 0.5 / 1 / 2 standard deviations per hour → mean e 0.54 / 0.62 / 0.82. The question is really "is there
   drift at the hour scale", not "are 1-minute returns autocorrelated".
3. Estimator behaviour on one merged 60-step bar: mean v_RS = 0.78 and mean v_P = 0.84 of true variance with no
   drift (discrete-sampling bias); with drift of 1 / 2 sd per hour v_P rises to 1.19 / 2.24 while v_RS stays at
   0.75 / 0.67. Drift share G = 1 − v_RS ÷ v_P on the same bar correlates 0.92 with that bar's e.

---

## 13. Candidate features (all direction-free, all from 1-minute OHLCV before T)

"Span S" = 09:30..T. "Trail" = the 60 minutes before T (at 09:50: the 20 minutes available; flag as thin).
Blocks are 5-minute merged bars unless stated. Every feature is also converted to a walk-forward percentile
within (symbol-liquidity bucket × decision time), using past dates only.

| id | name | exact formula | from |
|---|---|---|---|
| F1 | today-so-far efficiency | e_S = abs(ln(C_last ÷ O_first)) ÷ ln(H_max ÷ L_min) over span S; same on Trail (e_T) | registry; sec. 1 |
| F2 | drift share, Parkinson vs Rogers-Satchell | G_P = 1 − mean_b[u_b(u_b − c_b) + d_b(d_b − c_b)] ÷ mean_b[hl_b² ÷ (4 ln 2)], b = 5-min blocks in S (and in Trail); variants k = 15, 30 | registry; sec. 4 |
| F3 | drift share, Garman-Klass form | G_GK = 1 − mean_b[v_RS,b] ÷ mean_b[0.5·hl_b² − 0.3863·c_b²] | sec. 4 |
| F4 | variance ratio today | VR(k,q) = Σ(q·k-min log returns)² ÷ Σ(k-min log returns)² over S, non-overlapping; (k,q) = (5,6) main, (1,5) and (5,3) side | sec. 2 |
| F5 | move so far in noise units | M = abs(ln(C_last ÷ O_0930)) ÷ σ_clock, σ_clock = mean over the prior 14 sessions of abs(ln(C_at this clock ÷ O_0930)); second version anchored at the 09:50 close for T > 09:50 | sec. 7 |
| F6 | sign-run share (sign channel) | share of consecutive 5-min block returns in S with the same sign, zeros dropped: #(sign c_b = sign c_{b−1}) ÷ (#pairs) | sec. 3, 10 |
| F7 | range so far vs usual | X = ln(H_max ÷ L_min over S) ÷ mean of the same quantity at this clock over the prior 14 sessions | sec. 11 |
| F8 | own clock habit | mean of e_next for this symbol at this decision time over the prior 20 sessions (past dates only) | sec. 8A |
| F9 | one-sidedness of variance | A = abs(RS+ − RS−) ÷ (RS+ + RS−) on 1-min log returns in S | sec. 6 |
| F10 | market's shape so far | F1 and F2 computed on SPY for the same T | sec. 8C |
| F11 | realised-range ratio | Σ_b hl_b² ÷ (4 ln 2) ÷ Σ(1-min log returns)² over S | sec. 5 |

Baseline to beat (not a feature of interest): the decision time (clock) + the pooled base rate + F8 + F7.
F7 matters as a control because a small range makes e noisy and tick-bound, so a "chop" call could just be a
"quiet name" call; report results inside range terciles.

## 14. Recommended primary method

**Primary: the drift share of range variance — the Rogers-Satchell vs Parkinson gap (F2), built on 5-minute blocks
of today-so-far bars.** Why this one:

1. It is the registry's own question, and it is the only candidate with a stated reason to work that comes from
   the estimators' mathematics rather than from a backtest: Parkinson reads drift as volatility, Rogers-Satchell
   does not, so their gap measures drift relative to noise — the definition of trend vs chop — with no direction.
2. It needs nothing but OHLC of bars already stored; no fitted parameter beyond the block length k.
3. MCF already saw the effect in KQ-01's builder self-test (Parkinson inflates with drift, Rogers-Satchell does
   not), so the tooling and the formulas are in the repo.
4. The synthetic check says hour efficiency is about drift at the 30-60-minute scale, which is what F2 on 5-30
   minute blocks reads; 1-minute autocorrelation (what Hurst / short VR read) hardly matters.

**Supporting formula 1: today-so-far efficiency (F1)** — the target's own statistic on the past span, i.e. the
plain persistence forecast. It is the natural benchmark for F2: because G and e on one merged bar are nearly the
same number (0.92 synthetic), F2 only earns its place if the block-averaged version adds lift OVER F1.

**Supporting formula 2: variance ratio today, VR(5,6) (F4)** — the classical random-walk test at the 5-vs-30-minute
scale where the literature (Safari-Schmidhuber) puts the switch from reversion to trend; reported next to the
sign-run share F6 so a magnitude effect is not mistaken for a direction-persistence effect (Portnaya).

Honest prior: published intraday persistence is small (Hurst 0.465 on 1-minute NYSE stocks; predictive R² 1.6% for
the best-known index effect), nobody was found forecasting window efficiency, and efficiency of a single hour is a
very noisy target (random-walk quartiles 0.28 / 0.74). A few points of precision over the clock base rate would be
a good outcome; "no lift" is a likely and valid one. If anything shows, the first places to look are the index
(SPY) and high-move days (F5 large), where the intraday-momentum literature reports its effect.

## 15. Things the PREREG should fix (from this scout)

- Block length k for F2/F3 (one main value, 5; others counted as configurations).
- Target classes by walk-forward quantiles of e_next within clock (e.g. top third = "trend hour", bottom third =
  "chop hour"), not fixed 0.7 / 0.2 cut-offs, because the chance level moves with sampling and clock.
- Handling of hl = 0 and of hours with fewer than ~45 one-minute bars (drop, count, report by clock).
- Locked block 2024-11-01..2025-02-28 dropped and asserted in every script. The KQ-01 holdout 2026-07-09..12-23
  was spent on RANGE forecasts, not on this target; say so wherever it is used.
- Per signal: best-day share, result w/o best day and w/o top 2 days, day-clustered t. Source label on every
  number: "2-year history bars" / "Live session bars".
