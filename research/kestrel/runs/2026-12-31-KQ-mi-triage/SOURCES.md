Educational only — not financial advice

# KQ-08 SOURCES — mutual information as a feature-screening tool (read-only web, 2026-12-31)

No logins. **Fetched** = the page was read in this session (abstract page unless said). **Not fetched** = the host
is outside this session's allowed network (journals.plos.org, www.pnas.org, www.jmlr.org, www.ncbi.nlm.nih.gov,
readthedocs-hosted.com all failed to resolve) and the entry is cited from memory: check before quoting a number.
Lines marked "(memory)" inside a fetched entry go beyond what the fetched page states.

Units: 1 nat = 1.443 bits. For a Gaussian pair, I = −½ ln(1 − ρ²), about ρ²/2 for small ρ.

---

## 1. Kraskov, Stoegbauer, Grassberger — "Estimating Mutual Information" (arXiv cond-mat/0305641; Phys. Rev. E 69, 066138, 2004). FETCHED (arXiv abstract).

- Two estimators ("KSG 1 / 2") built from k-nearest-neighbour distances in the joint space instead of bins: count
  how many points fall within the k-th-neighbour distance in each marginal.
- Adaptive: resolution is finer where data are dense. Systematic error scales with k / N. Numerically the estimate
  is zero (up to fluctuation) for independent variables, for all marginals tested.
- Small k = low bias, high variance; larger k the reverse. (memory) Common practice k = 3-5 for estimation, larger
  k (N/20..N/5) for independence TESTING, where variance matters more than bias.
- (memory) Pitfalls for this run: (a) assumes continuous variables with no ties; tied values (0 / 100 RSI, flat
  bars, integer counts, flags) put neighbours at distance zero and break the counts; the usual fix, adding tiny
  noise, is a workaround, not a cure. (b) Not invariant in finite samples to marginal shape: heavy tails stretch
  distances, so rank- or normal-score-transform each variable first (MI itself is invariant to monotone
  transforms, the estimate is not). (c) Underestimates strong dependence; not our problem. (d) Estimates can be
  slightly negative. (e) Standard error near independence is roughly 0.01 nats at N = 10,000 and falls with √N:
  about 0.001 at 1M rows, above the 0.0002-0.0005 nats a direction effect would have here.
- Cost: O(N log N) with trees, with a large constant; 1M rows x 80 features x permutations is not free.

## 2. Ross — "Mutual Information between Discrete and Continuous Data Sets" (PLoS ONE 9(2): e87357, 2014). NOT FETCHED (host blocked; from memory).

- kNN estimator for one discrete and one continuous variable: for each point find the distance to its k-th
  neighbour among points with the SAME discrete value, then count all points within that distance; average of
  digamma terms: I ≈ ψ(N) − <ψ(N_x)> + ψ(k) − <ψ(m)>.
- Shown to beat binning the continuous variable, whose answer depends on the bin width.
- This is what scikit-learn's `mutual_info_classif` uses for continuous features (and KSG in `mutual_info_regression`);
  scikit-learn adds small noise to continuous features to break ties.
- Pitfalls: needs at least k + 1 points per discrete class; small negative estimates are normal; row-level
  independence is assumed, so its error bars are too small on clustered panel data; repeated continuous values
  still hurt. For a side (up / down) target this is the right kNN form; a plain decile x side table is simpler.

## 3. Gao, Kannan, Oh, Viswanath — "Estimating Mutual Information for Discrete-Continuous Mixtures" (arXiv 1709.06212; NIPS 2017). FETCHED (arXiv abstract).

- Problem: real variables are often mixtures (a continuous feature with a spike at one value: zero volume flow, RSI
  capped at 100, a distance that is exactly 0). Entropy is not defined there, so "estimate three entropies and
  combine" fails; adding noise or quantising both do worse.
- Gives a consistent estimator for mixtures (a KSG variant that switches to plain counts when the k-th neighbour
  distance is zero).
- For this run: several METRIC_MAP items are mixtures (`pricePosition` filled with 0.5, clipped `buyPressure` /
  `flow3` at ±1, wick shares at 0 or 1, `rsi` = 100). Report the tie share per feature and use counts or this
  estimator where it is above a few percent.

## 4. Holmes, Nemenman — "Estimation of mutual information for real-valued data with error bars and controlled bias" (arXiv 1903.09280; Phys. Rev. E 100, 022404, 2019). FETCHED (arXiv abstract).

- Improves practical use of KSG: a self-consistent check that the estimate is unbiased, a way to estimate its
  variance, and a criterion for choosing k.
- (memory) The check: estimate on random subsamples of size N/2, N/3, ...; an unbiased estimate does not drift with
  the subsample size, and the spread across non-overlapping subsamples scales to an error bar at full N. They also
  recommend reparameterising marginals (e.g. to normal scores) before estimating.
- For this run: the subsample-drift check is cheap and should be run for every reported KSG number; subsample by
  SESSION, not by row.

## 5. Brown, Pocock, Zhao, Luján — "Conditional Likelihood Maximisation: A Unifying Framework for Information Theoretic Feature Selection" (JMLR 13: 27-66, 2012). NOT FETCHED (host blocked; from memory).

- Shows the classic filter criteria are approximations of one objective (the conditional likelihood of the labels):
  MIM (rank by I(X; Y) alone), mRMR (relevance minus redundancy), JMI (joint MI with already-chosen features), CMIM
  (worst-case conditional MI), and others differ only in how they treat redundancy and conditional relevance.
- Empirical recommendation: JMI gives the best trade-off of accuracy and stability in small samples; criteria that
  need high-dimensional conditional MI are unstable because those terms cannot be estimated well.
- They measure the STABILITY of the selected set under resampling as a criterion in its own right: the question
  this run's rank-stability test asks, with dates in place of bootstrap draws.
- Pitfalls: plain MIM picks redundant features (here: `rsi`, `rsi5`, `pricePosition`, `dayRangePos` all say the
  same thing); conditional MI on more than one conditioning variable needs far more data; all results assume
  discretised features and independent rows.

## 6. Runge — "Conditional independence testing based on a nearest-neighbor estimator of conditional mutual information" (arXiv 1709.01447; AISTATS 2018). FETCHED (arXiv abstract).

- Test of X independent of Y given Z using a kNN conditional-MI estimator (Frenzel-Pompe form) and a LOCAL
  permutation null: X is shuffled only among rows whose Z is close, so the X-Z link survives and only the
  conditional link is destroyed.
- Reported as well calibrated in small samples and with several conditioning variables, better than kernel tests
  with analytic nulls; cost grows steeply with sample size and dimension.
- For this run: "direction beyond size" and "beyond the clock" are conditional questions. With a discrete Z (5
  decision times, 3 size states) the local permutation is simply a permutation inside each Z cell; here it must
  also move whole sessions (below).

## 7. Reshef et al. — "Detecting Novel Associations in Large Data Sets" (Science 334: 1518-1524, 2011; not fetched) and "Measuring dependence powerfully and equitably" (arXiv 1505.02213; JMLR 17, 2016). FETCHED (arXiv abstract of the second).

- MIC: the largest normalised MI over many grids on the scatterplot, scaled to 0..1, sold as "equitable" (equally
  noisy relationships of different shapes get similar scores).
- The 2016 paper defines the population value MIC*, an efficient consistent estimator MICe, and a companion
  statistic TICe built for POWER in independence testing; equitability and power are treated as two separate
  goals. A consistency proof needed a later correction (arXiv 2107.03836).
- For this run: a triage needs power to detect faint dependence, not equitability; MIC's grid search costs power
  and compute. If anything from this family is used it should be TICe, and only as a cross-check.

## 8. Kinney, Atwal — "Equitability, mutual information, and the maximal information coefficient" (arXiv 1301.7745; PNAS 111(9): 3354-3359, 2014). FETCHED (arXiv abstract; pnas.org blocked).

- Proves that no non-trivial dependence measure satisfies Reshef's definition of equitability; offers a consistent
  definition ("self-equitability", from the data-processing inequality) that MI satisfies and MIC does not; says
  the simulation evidence for MIC was an artefact; concludes that estimating MI directly is practical.
- (memory) Also shows MIC has lower power than KSG-estimated MI and than distance correlation on many relationship
  shapes (see also Simon and Tibshirani's comment, arXiv 1401.7645, not fetched).
- For this run: use MI (binned or kNN), not MIC. MI's invariance to monotone transforms is the property that makes
  it a fair any-shape screen across features in different units.

## 9. López de Prado — "Codependence (Presentation Slides)" (SSRN 3512994, Cornell ORIE 5256 lecture, 2020); also chapter 3 of "Machine Learning for Asset Managers" (2020). NOT FETCHED (found by search only; from memory).

- Correlation is a poor codependence measure for finance: linear only, sensitive to outliers, not a metric.
  Proposes entropy-based measures: MI, normalised MI, and the variation of information, which is a true metric.
- For continuous data, discretise with an "optimal" number of bins (Hacine-Gharbi et al.: a closed-form bin count
  that grows with about N^(1/3) for one variable and depends on the correlation for a pair).
- Elsewhere (Advances in Financial ML, ch. 8) warns that every feature-importance number in finance needs an
  out-of-sample form and a comparison against known-noise features.
- Pitfalls for this run: the optimal-bin formulas assume independent rows; with millions of clustered rows they
  give far too many bins. Fix a small bin count in advance (10 x 2, 10 x 3) and correct the bias (below).

## 10. Practitioner notes. FETCHED.

- **Robot Wealth, Kris Longmore, "Machine learning for Trading: Adventures in Feature Selection" (2016-03-04,
  robotwealth.com).** Ranks Aronson-style candidate features by MIC against the next day's ATR-normalised return
  on one FX market. Every MIC was low and bunched (0.088-0.102 for the top eleven); the top items were a
  volatility ratio and trend. The author notes the MIC ranking was the one method NOT cross-validated, that it
  ignores interactions, and that selection on one market carries selection bias. Lesson: an in-sample dependence
  ranking on noisy returns is nearly flat, and a volatility feature at the top is a size effect, not a direction
  effect.
- **Quantpedia blog, Kingsley-Nyinah and Egorov, "Gauging Existing Technical Fundamental Features through Mutual
  Information" (2024-02-16).** A firm scores candidate features by MI with a binary "downtrend" label, keeps those
  with significant p-values, and reports model precision 0.37 -> 0.57. No out-of-sample design, other changes made
  at the same time, vendor interest. Lesson: this is the claim the run tests honestly (does the ranking carry
  forward?), not evidence for it.
- No Quantocracy or Alpha Architect piece on MI screening turned up in two searches. (memory) The quant-practice
  standard remains the information coefficient: per-period rank correlation between a feature and the forward
  return, judged by its mean over its standard deviation across periods. That is the baseline screen here.

---

## What the sources imply for the design (carried into DISPATCH section 4)

1. **Sample size for small information.** For a contingency-table (plug-in) estimate, under independence
   2N x I is approximately chi-square with (r − 1)(c − 1) degrees of freedom (the G-test), so the bias is about
   (r − 1)(c − 1) / 2N (Miller-Madow correction) and the standard error about √(2(r − 1)(c − 1)) / 2N. With
   10 x 2 bins and N = 1,000,000 independent rows: bias 0.0000045, s.e. 0.000002 nats. With kNN estimators the
   s.e. is about three orders larger at the same N. To see I = 0.001 nats (a rank correlation of about 0.045) a
   binned screen needs a few tens of thousands of INDEPENDENT rows; KSG needs millions. (memory; verify by
   simulation before the pre-registration is committed.)
2. **Independent rows are the scarce thing.** Stocks on one session share the hour's tide; MCF measured row-level t
   4-7x too large (KQ-02) and 4.63 by lot against 0.94 by session (KM-01). Every analytic MI error bar above is
   therefore too small. The null must permute whole sessions (within symbol, same decision time), never rows, and
   never inside a session (KNOWLEDGE section 7).
3. **Ties and discrete features:** contingency tables or the Ross / Gao estimators; never raw KSG.
4. **Heavy tails:** rank-transform (equal-count bins or normal scores) before anything; this also makes binned MI
   a "copula MI" and removes unit differences between features.
5. **MI's invariance cuts both ways.** It cannot tell a monotone effect from a U-shape, and it cannot tell size
   from side: I(X; signed move) is mostly I(X; |move|). Report the chain-rule split and, for any survivor, the
   shape (the bin-by-bin table), since only the shape says whether it is tradable.
6. **Redundancy:** rank correlations among the top features must be shown (MIM picks copies); conditional MI on
   one discrete conditioning variable at a time only (clock, size state).
7. **In-sample dependence rankings on returns are nearly flat** (Robot Wealth): rank stability, not the ranking,
   is the result to report; include known-noise features (shuffled copies of real ones) in the ranking.
