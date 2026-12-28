Educational only — not financial advice.

# KQ-02 Shared-day correlation in our t-stats — outside sources

Run 2026-12-28-04 KQ, area KQ-02 (statistics TOOL study). Literature scout only: no MCF data was read and nothing was
computed (configurations tried here: 0). Proposals below are only about how t-stats are computed and reported; nothing
here is a gate, filter, verdict or rule change.

Question: are family / book day-clustered t's (and the count of "setups with t above the bar") inflated because all
setups trade the same sessions, and which outside methods give honest t-stats / p-values for a setup x day panel?

## How each entry was checked (read this before trusting a formula)

- **No full text could be opened in this session.** WebFetch failed with "host not resolvable" for www.nber.org,
  mba.tuck.dartmouth.edu and people.duke.edu (outside this session's allowed network domains); after three hosts failed
  no further sites were tried. To open the papers, those hosts (and arxiv.org, uzh.ch, cameron.econ.ucdavis.edu,
  econ.queensu.ca) would have to be allowed in the session's network settings.
- What WAS done: 17 web searches (2026-12-28). Status codes in the table:
  - **C** = citation (title, authors, year, journal) confirmed by search results;
  - **S** = the one-line claim is supported by a search snippet / abstract;
  - **M** = "not opened, cited from memory": the detail or formula is the standard textbook form written from memory.
- Every formula in "What to run" is therefore a standard form from memory. Before a number from the tool is published,
  check each formula once against an open implementation (named per recipe: R `sandwich`, `fwildclusterboot`,
  `poolr::meff`, Python `arch.bootstrap`).
- No Alpha Architect / Robot Wealth / Quantocracy / Quantpedia post on this exact topic was returned by search; none is
  cited. The usable material is all academic.

## Sources

| # | Source | Status | What it says (one line) | How it maps to MCF's setup x day panel |
|---|---|---|---|---|
| 1 | Petersen, M. (2009). "Estimating Standard Errors in Finance Panel Data Sets: Comparing Approaches." Review of Financial Studies 22(1), 435-480. NBER WP 11280. https://www.nber.org/papers/w11280 | C, S; formula M | With a "time effect" (units correlated inside the same period) plain OLS standard errors are too small; clustering by time or Fama-MacBeth fixes it; with both firm and time effects cluster on both. Inflation of the variance is about 1 + (m - 1) x rho_x x rho_e. | Our "firm" = setup, "time" = session. For an average R (the regressor is a constant, so rho_x = 1) the inflation is the full 1 + (m - 1) x rho: the worst case. Recipe 2. |
| 2 | Thompson, S. (2011). "Simple formulas for standard errors that cluster by both firm and time." Journal of Financial Economics 99(1), 1-10. https://econpapers.repec.org/RePEc:eee:jfinec:v:99:y:2011:i:1:p:1-10 | C, S | Two-way variance = firm-clustered + time-clustered - heteroskedasticity-robust (the overlap). Recommends leaving out the extra serial-correlation terms unless the time dimension is long. | V(day) + V(setup) - V(setup-day cell) for a pooled family / book avg R. With 57 sessions the serial terms are left out (his own advice). Recipe 2. |
| 3 | Cameron, A. C., Gelbach, J., Miller, D. (2011). "Robust Inference With Multiway Clustering." Journal of Business & Economic Statistics 29(2), 238-249. Draft: https://cameron.econ.ucdavis.edu/research/CGM_twoway_ALL_13may2008.pdf | C, S | Same two-way estimator for general (non-nested) clusters; works with any one-way cluster routine; the smaller number of clusters governs accuracy. | Same as #2; our binding dimension is days (57, or 17 since ARENA), not setups. Recipe 2. |
| 4 | Cameron, A. C., Gelbach, J., Miller, D. (2008). "Bootstrap-Based Improvements for Inference with Clustered Errors." Review of Economics and Statistics 90(3), 414-427. NBER TWP 344. https://www.nber.org/papers/t0344 | C, S; steps M | With few clusters (5-30) cluster-robust t-tests reject too often; a wild cluster bootstrap-t (flip the sign of a whole cluster's residuals, null imposed) gives much better size, tested down to 5 clusters. | 17 post-ARENA sessions is squarely "few clusters". For an average R the wild cluster bootstrap is a whole-day sign-flip test. Recipe 4. |
| 5 | MacKinnon, J., Nielsen, M., Webb, M. (2023). "Cluster-robust inference: A guide to empirical practice." Journal of Econometrics 232(2), 272-299. arXiv 2205.03285. https://arxiv.org/abs/2205.03285 (also Webb 2014, 6-point weights, QED WP 1315; Cameron & Miller 2015, "A Practitioner's Guide to Cluster-Robust Inference", J. Human Resources 50(2): M, not confirmed by search) | C, S; details M | Practical guide: cluster at the coarsest level that carries dependence, use t(G - 1) critical values, check cluster-size imbalance (a few huge clusters = fewer "effective clusters"), use the restricted wild cluster bootstrap; Webb weights below ~12 clusters. | Cluster at the session, compare with t(D - 1), and report the day-size imbalance (a few sessions hold most lots). Recipes 2 and 4. |
| 6 | Driscoll, J., Kraay, A. (1998). "Consistent Covariance Matrix Estimation with Spatially Dependent Panel Data." Review of Economics and Statistics 80(4), 549-560. https://ideas.repec.org/a/tpr/restat/v80y1998i4p549-560.html ; Hoechle, D. (2007). "Robust standard errors for panel regressions with cross-sectional dependence." Stata Journal 7(3), 281-312. https://ageconsearch.umn.edu/record/119278 | C, S | Newey-West applied to the time series of per-period cross-sectional sums: robust to any same-day correlation AND to day-to-day serial correlation. Needs a long time dimension; slightly optimistic in small samples; poor below ~15 periods. Lag rule m = floor(4 (T/100)^(2/9)). | The per-day book total R is exactly that series. Use only as a sensitivity check ("does day-to-day carry-over add to the SE?") on the 57-session window; not on 17. Recipe 6. |
| 7 | Politis, D., Romano, J. (1994). "The Stationary Bootstrap." Journal of the American Statistical Association 89(428), 1303-1313. https://gnosis.library.ucy.ac.cy/handle/7/57533 ; Politis, D., White, H. (2004). "Automatic Block-Length Selection for the Dependent Bootstrap." Econometric Reviews 23(1), 53-70 (a later correction exists: M). | C, S | Resample blocks of consecutive periods whose length is geometric with mean 1/p; the resampled series stays stationary. Politis-White picks the block length from the data. | Resample runs of consecutive SESSIONS (whole days, all setups together). Mean block 1 = plain day bootstrap; 2-3 = sensitivity for day-to-day dependence. Recipe 1. |
| 8 | Fama, E., French, K. (2010). "Luck versus Skill in the Cross-Section of Mutual Fund Returns." Journal of Finance 65(5), 1915-1947. https://econpapers.repec.org/RePEc:bla:jfinan:v:65:y:2010:i:5:p:1915-1947 | C, S; "same months for all funds" M | Subtract each fund's own alpha (true alpha = 0 by construction), then draw 10,000 samples of whole months, the same months for every fund, so cross-fund correlation is kept; compare the actual cross-section of t(alpha) with the simulated one, percentile by percentile. | The template for this study: subtract each setup's own avg R, resample whole sessions for ALL setups at once, and compare the actual spread of setup t's (max, min, count above the bar) with the simulated spread. Recipe 1. |
| 9 | Kosowski, R., Timmermann, A., Wermers, R., White, H. (2006). "Can Mutual Fund 'Stars' Really Pick Stocks? New Evidence from a Bootstrap Analysis." Journal of Finance 61(6), 2551-2595. https://econpapers.repec.org/RePEc:bla:jfinan:v:61:y:2006:i:6:p:2551-2595 ; comparison: Blake, Caulfield, Ioannidis, Tonks (2017), JFQA 52(3), https://openaccess.city.ac.uk/id/eprint/17408/ | C, S | Baseline bootstrap resamples each fund's residuals on its own (funds treated as independent); Blake et al. show this gives narrower bands than Fama-French, whose bands are wider because cross-correlation is preserved. | The "independent" arm of the comparison: resample each setup's days separately. Joint band / independent band = the inflation number the study is after. Recipe 1. |
| 10 | Harvey, C., Liu, Y. (2022). "Luck versus Skill in the Cross Section of Mutual Fund Returns: Reexamining the Evidence." Journal of Finance 77(3) (issue/pages M). https://people.duke.edu/~charvey/Research/Published_Papers/P151_Luck_versus_skill.pdf | C, S | The Fama-French date bootstrap "undersamples" units with short histories (a draw may hold few of their dates), which makes the test lose power; two adjustments restore near-correct size and more power. | Most MCF setups trade on a minority of sessions: a day draw can leave a setup with 0-3 active days. The tool needs a minimum-drawn-days rule and must report how many setups it drops per draw. Recipe 1 caveat. |
| 11 | Harvey, C., Liu, Y. (2021). "Lucky factors." Journal of Financial Economics 141(2), 413-435. https://econpapers.repec.org/RePEc:eee:jfinec:v:141:y:2021:i:2:p:413-435 ; Harvey, C., Liu, Y. (2015). "Backtesting." Journal of Portfolio Management 42(1), 13-28 (volume/pages M). https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF | C, S | Lucky factors: bootstrap the whole data matrix by time period under the null, use the max statistic, add the next candidate only if it beats the bootstrapped max. Backtesting: the multiple-testing haircut depends on sample length, number of tests AND the correlation among tests; it is non-linear (marginal t's are cut hardest). | Supports recipe 5 (max-t over all setups from the same day draws) and the reporting idea "haircut depends on how correlated the setups are", i.e. on the effective number of setups, not the raw count. |
| 12 | White, H. (2000). "A Reality Check for Data Snooping." Econometrica 68(5), 1097-1126. https://users.ssc.wisc.edu/~bhansen/718/White2000.pdf ; Hansen, P. R. (2005). "A Test for Superior Predictive Ability." JBES 23(4), 365-380 ; Romano, J., Wolf, M. (2005). "Stepwise Multiple Testing as Formalized Data Snooping." Econometrica 73(4), 1237-1282 ; Romano, J., Wolf, M. (2016). "Efficient computation of adjusted p-values for resampling-based stepdown multiple testing." Statistics & Probability Letters 113, 38-40. https://econpapers.repec.org/RePEc:eee:stapro:v:113:y:2016:i:c:p:38-40 | C, S; SPA studentizing M | Reality Check: p-value of the BEST rule = share of bootstrap maxima above the actual maximum (time bootstrap keeps the rules' dependence). SPA: studentize and ignore clearly bad rules (more power). Romano-Wolf: step down to find every rule that survives, with adjusted p = (1 + count of bootstrap max >= observed) / (B + 1), made monotone. | Gives each setup a "family-adjusted p" that already accounts for shared days. Recipe 5. |
| 13 | Nyholt, D. (2004), Am. J. Human Genetics 74(4), 765-769 ; Li, J., Ji, L. (2005). "Adjusting multiple testing in multilocus analyses using the eigenvalues of a correlation matrix." Heredity 95, 221-227. https://www.nature.com/articles/6800717 ; Galwey, N. (2009), Genetic Epidemiology 33(7), 559-568 ; R `poolr::meff` https://rdrr.io/pkg/poolr/man/meff.html ; warning: Halle et al., arXiv 1612.04535 | C, S; Galwey formula M | "Effective number of independent tests" from the eigenvalues of the tests' correlation matrix. Nyholt: 1 + (M - 1)(1 - Var(lambda)/M). Li-Ji: count eigenvalues >= 1 as 1 each plus fractional parts. Halle et al.: these do not strictly control the family error rate. | A one-number, plain-English summary ("our S setups behave like about M_eff independent ones"). Descriptive only; the bootstrap (recipe 5) is the reference. Recipe 6. |
| 14 | Kish, L. (1965). Survey Sampling. Wiley. Summary: https://en.wikipedia.org/wiki/Design_effect ; https://cran.r-project.org/web/packages/PracTools/vignettes/Design-effects.html | C, S (book itself M) | Design effect deff = 1 + (m - 1) x rho (m = cluster size, rho = intraclass correlation); effective sample = n / deff. | Lots inside a session, and setup-days inside a session: "N lots are worth N / deff independent lots". Recipe 3. |
| 15 | Ibragimov, R., Mueller, U. (2010). "t-Statistic Based Correlation and Heterogeneity Robust Inference." JBES 28(4), 453-468. https://www.princeton.edu/~umueller/tstat_slides.pdf | C, S | Split the data into q groups, estimate in each, run an ordinary t-test on the q estimates with q - 1 degrees of freedom; valid (conservative at 5% or below) for few, unequal-variance groups. | This IS `mcf.analytics.robust.day_t` with groups = sessions. So one setup's own day t is already robust to its lots sharing a day; what is missing is t(q - 1) critical values and the cross-setup step. Recipe 4. |
| 16 | Bailey, D., Lopez de Prado, M. (2014). "The Deflated Sharpe Ratio." J. Portfolio Management 40(5). https://papers.ssrn.com/abstract=2460551 ; Lopez de Prado (2018/2019) ONC clustering of trials (M) | C, S | Deflate the best Sharpe by the expected maximum over the EFFECTIVE number of independent trials, found by clustering correlated trials. | Same idea as #13 with clusters instead of eigenvalues; listed for completeness, not ranked (MCF rule 33 already uses a sqrt(2 ln N) bar; M_eff would replace N there). |

Sources actually opened in full: 0 of 16 (network block, see above). Citations confirmed by search: 16 of 16 main
entries; side references marked M are from memory.

## What the literature says in one paragraph

A t-stat built from one setup's per-session means (what `day_t` does) is already the "few groups" t of Ibragimov-Mueller
/ Fama-MacBeth: shared days across OTHER setups do not bias it. Shared days bite in three other places: (a) a pooled
family / book t computed from lots or setup-days as if they were independent (Petersen's time effect; the inflation is
about sqrt(1 + (m - 1) x rho)); (b) the COUNT and the BEST of many setup t's — on a common tape the t's rise and fall
together, so "40 setups above t 1.5" or "best t 3.1" has a much wider no-edge range than independence suggests
(Fama-French, White, Romano-Wolf); (c) the degrees of freedom — with 57 sessions, and 17 since ARENA, a t of 2.0 is not
the 5% line (Cameron-Gelbach-Miller 2008). Each recipe below targets one of these.

## What to run on MCF data (ranked by fit)

Notation. s = setup (1..S), d = session (1..D), lots i. R = lot R after LR8 cost (`mcf.costs.with_cost_r`), source Live.
n_sd = lots of setup s on day d, T_sd = their total R, m_sd = T_sd / n_sd (missing when n_sd = 0), D_s = active days of
s. For a pool P (family, book): n_d = sum of n_sd over s in P, T_d = sum of T_sd, N = sum_d n_d, avg = sum_d T_d / N.

Common rules for every recipe:
- Arena (Testing A-H + Setup Generator) and Graveyard are separate panels; no single account leads.
- The ARENA rulebook (session 2026-12-02: 1R = 0.125% equity, -2R per-setup daily stop on closed R, 400 slots, SHOCK-V)
  changed both the size of a daily setup total and how setups co-move inside a day (the -2R stop cuts the left tail).
  Run each recipe on (i) pre-ARENA sessions, (ii) the 17 post-ARENA sessions, (iii) all ~57 with the break stated;
  never read a pooled number as one regime. Other ledger effective dates inside the window are listed next to results.
- Count configurations: each (recipe x panel x window x weighting x block length) is one configuration; pre-register
  the list. Seeds fixed and stated. B = 10,000 draws unless stated.
- Every setup / family shown carries n lots, active days, avg R, avg R w/o best day, best-day share, day t, avg R w/o
  top 2 days; the new columns are added next to those, never instead.

### Recipe 1 (best fit) — Joint day bootstrap of the whole panel (Fama-French 2010 style; sources 7-10)

Answers: "under no edge, on OUR tape, how many setups would show t >= x, and how big would the best t be?"

1. Null panel: for each setup subtract its own mean so its true edge is 0. Two weightings, both pre-registered:
   day-weighted (m_sd - mean_d m_sd; matches `day_t`) and lot-weighted (R_sdi - avg_s; matches avg R per lot).
2. Draw b: sample D sessions with replacement — ONE draw of dates applied to every setup (a session comes with all the
   lots every setup took that day). Variant: stationary bootstrap of consecutive sessions, block length geometric with
   mean L = 2 and L = 3 (L = 1 is the plain draw).
3. In each draw recompute every setup's day t: t_s* = mean(m_sd*) / (sd(m_sd*) / sqrt(D_s*)).
   Minimum-days rule (Harvey-Liu 2022 undersampling): a setup counts in draw b only if it has >= 8 distinct active
   days in the draw; report the share of setups dropped per draw. Apply the same >= 8 rule to the actual t's.
4. Record per draw: max t, min t, count(t >= 1.5), count(t >= 2), count(t <= -1.5), count(t <= -2), the 5/25/50/75/95th
   percentile of the cross-section of t's, and each family's and the book's pooled day t.
5. Independent arm (Kosowski et al. baseline): repeat 2-4 with a SEPARATE date draw per setup.
6. Read-out:
   - inflation of the count = sd of count(t >= 2) in the joint arm / sd in the independent arm (1.0 = no inflation);
   - the 5%-95% no-edge band for the count and for max t, joint arm, next to the actual values;
   - family / book: actual pooled t vs the joint-arm distribution of the same statistic (this is its honest p-value).
- Check against: Python `arch.bootstrap.StationaryBootstrap` (index = session list).
- Small-sample caveats: with D = 57 the 95th percentile of max t is estimated from only 57 distinct days: it is coarse;
  measure and state the spread across >= 5 seeds rather than quoting one value. With D = 17 (post-ARENA) a draw holds
  on average only ~11 distinct sessions (63%): few setups pass the >= 8-days rule, so report ONLY family / book
  statistics and the count band there, not max t. A bootstrap cannot invent days the sample never saw: a regime absent
  from 57 sessions (e.g. a crash week) is absent from every draw, so bands are too narrow, never too wide.

### Recipe 2 — Cluster-robust pooled t, three ways, and the ratio between them (sources 1-3, 5)

Answers: "by how much does a pooled family / book t shrink once the session is the unit?" — the inflation number.

For pool P, residual of the ratio estimator on day d: u_d = T_d - avg x n_d (sums to 0).
- SE_lot (lots independent) = sd(R) / sqrt(N).
- SE_cell (cluster by setup-day) = sqrt( C/(C-1) x sum over cells (T_sd - avg x n_sd)^2 ) / N, C = number of cells.
- SE_day (cluster by session) = sqrt( D/(D-1) x sum_d u_d^2 ) / N.
- Two-way (Thompson / CGM), sessions and setups: V = V_day + V_setup - V_cell, where V_setup is the same formula with
  setup totals; SE_2way = sqrt(V). If V_setup - V_cell < 0 report SE_day (the estimator is not guaranteed positive).
- t = avg / SE, compared with t(D - 1): 5% two-sided line 2.00 at D = 57, 2.12 at D = 17 (2.92 at 1%).
- Inflation factors to report per family and for the book: SE_day / SE_lot and SE_day / SE_cell (Moulton factors;
  1.0 = shared days cost nothing), plus the implied rho from recipe 3.
- Also report the equal-day-weight version (mean of m_d over days / its SE) = today's `day_t` applied to the pool, so
  the reader sees lot-weighted and day-weighted side by side.
- Which to lead with: SE_day. Clustering by setup as well answers a different question ("would a NEW draw of setups
  show this?"); for "do the setups we run have edge" the setups are fixed, so the setup term is a sensitivity only.
- Check against: R `sandwich::vcovCL(lm(R ~ 1), cluster = ~ session)` and `multiwayvcov` / `sandwich` two-way.
- Small-sample caveats: D/(D-1) is the mildest correction; with lots concentrated in a few sessions the "effective
  number of clusters" is below D, so also report G_eff = (sum_d n_d)^2 / sum_d n_d^2 (57 sessions with a few
  monster days may behave like 20-30). With 17 sessions SE_day is itself noisy (its own relative error is about
  1/sqrt(2 x 16) = 18%): show t with recipe 4's sign-flip p beside it, and never quote the post-ARENA t to 2 decimals.

### Recipe 3 — Design effect / intraclass correlation and the effective number of setups (sources 1, 14)

Answers in plain English: "our N lots are worth about N_eff independent lots; our S setups about S_eff independent bets."

- Intraclass correlation of lots within a session (one-way ANOVA estimator, unequal sizes):
  MSB = sum_d n_d (m_d - avg)^2 / (D - 1); MSW = sum_d sum_i (R_di - m_d)^2 / (N - D);
  n0 = (N - sum_d n_d^2 / N) / (D - 1); rho = (MSB - MSW) / (MSB + (n0 - 1) x MSW)  (can be slightly negative: report it).
- Design effect with unequal day sizes: deff = 1 + (sum_d n_d^2 / N - 1) x rho; N_eff = N / deff.
  Cross-check: deff should be close to (SE_day / SE_lot)^2 from recipe 2; a large gap means a few sessions dominate.
- Same at the middle level (setup-day cells within a session, using m_sd) to split the correlation into "lots of one
  setup on one day" and "different setups on one day".
- Effective number of setups for an equal-weight book: rho_bar = average pairwise correlation of the daily series
  x_sd = T_sd (0 on inactive days) over the common window; Var(book mean) = sigma^2 / S x (1 + (S - 1) x rho_bar);
  S_eff = S / (1 + (S - 1) x rho_bar). Report by side as well (all longs, all shorts, long vs short), since
  KNOWLEDGE.md already records a long/short daily link of -0.87 raw and -0.37 market-adjusted.
- Run it twice: on raw R and on market-adjusted R (`mcf/analytics/madj.py`), to show how much of the shared-day
  correlation is simply the tape.
- Small-sample caveats: with D = 57 a single pairwise correlation has standard error about 1/sqrt(54) = 0.14 (0.27 at
  D = 17), so individual pair values are noise; only the AVERAGE rho_bar and its day-bootstrap band (recipe 1 draws)
  are reportable. rho from ANOVA is pulled around by 1-2 extreme sessions: show it with and without the largest
  |T_d| session. A design effect measured in one regime is not carried to another (pre vs post ARENA separately).

### Recipe 4 — Few-sessions correction: t(D - 1) lines and the whole-day sign-flip test (sources 4, 5, 15)

Answers: "with only 17 (or a setup's 9) sessions, what is the honest p-value of this day t?"

- Critical values: a setup's day t is a t on D_s group means (Ibragimov-Mueller), so compare with t(D_s - 1), not 2.0:
  two-sided 5% lines 2.36 (8 days), 2.14 (15), 2.12 (17), 2.05 (30), 2.00 (57). Report "p (t, D_s - 1 df)" beside day t.
- Whole-day sign flip (= restricted wild cluster bootstrap-t with Rademacher weights for a mean):
  for draw b pick w_d = +1 or -1 per session with probability 1/2; y_d* = w_d x y_d where y_d is the session's value
  (m_sd for one setup; u_d-type day totals for a pool, null imposed so no re-centring); t* = day t of y*;
  p = share of |t*| >= |t|. With D <= 20 enumerate all 2^D patterns (2^17 = 131,072) instead of sampling; below 12
  sessions the p-value moves in visible steps (2^-D x 2), so use Webb's 6-point weights
  (+-sqrt(1/2), +-1, +-sqrt(3/2)) or just say "too few sessions for a p-value".
- Joint version (keeps the cross-setup link, the few-days twin of recipe 1): use the SAME w_d for every setup in a
  draw; record max |t*| and count(|t*| >= 2) across setups. This is the preferred joint null for the 17 post-ARENA
  sessions, where a day bootstrap loses a third of the days per draw.
- Check against: R `fwildclusterboot::boottest`.
- Caveats: the sign flip assumes a no-edge session is as likely to be +x as -x. MCF day results are skewed (a few big
  days carry records; the -2R stop clips the downside after ARENA), so right-tail p-values lean optimistic for
  big-day setups: show the sign-flip p next to "avg R w/o best day" and best-day share, and flag disagreement.
  The Ibragimov-Mueller guarantee is for two-sided tests at 5% or tighter; do not use it for 10% or one-sided 5% lines.
  None of this turns a < 15-active-day record into a verdict (rule 26: no early-kill); it only widens the error bar.

### Recipe 5 — Family-adjusted p-values: Reality Check / Romano-Wolf stepdown on the day draws (sources 11, 12)

Answers: "after allowing for the S setups we looked at AND their shared days, which setup t's are still unusual?"

Uses the joint arm of recipe 1 (or the joint sign-flip of recipe 4 for 17 sessions); no new resampling design.
1. Studentized statistics: actual t_s; in draw b, t_s*b computed on the null panel (already centred).
2. Order setups by actual t, largest first: t_(1) >= t_(2) >= ...
3. Step 1: p_adj(1) = (1 + #{b: max over ALL s of t_s*b >= t_(1)}) / (B + 1)   (this is White's Reality Check p for
   the best setup, on studentized values as Hansen's SPA advises).
4. Step j: max taken only over the setups ranked j or lower; p_adj(j) = max(that share, p_adj(j - 1)).
5. Two one-sided runs (best and worst) or one two-sided run on |t|; choice pre-registered.
- Also report, as the gentler companion, the Fama-French style comparison: actual count(t >= x) vs its joint band
  (recipe 1), because with S in the hundreds and D = 57 almost nothing clears a family-wise 5% line.
- Check against: Romano-Wolf 2016 Algorithm 4.1; Python `arch.bootstrap.StepM` / `SPA`.
- Small-sample caveats: the no-edge maximum over a few hundred setups on 57 sessions is likely to sit well above t 3
  (a rough expectation, not a measured number) and is fat-tailed because setups with 8-12 active days produce wild t's: restrict the family to setups with >= 15 active
  days AND >= 30 lots (the same reps line MCF already uses for arena verdicts) and say how many setups that leaves.
  Power is low: "not significant after adjustment" is NOT evidence of no edge and must not be worded as a verdict.
  This is a reporting column ("family-adjusted p"), never a pass/fail by itself.

### Recipe 6 — Two cheap cross-checks: effective number of tests (eigenvalues) and Driscoll-Kraay (sources 6, 13)

6a. M_eff. Build the S x S correlation matrix of setup daily series (x_sd = T_sd, 0 when inactive, or m_sd with
pairwise-complete days, minimum 15 common days), eigenvalues lambda_1..lambda_S (negative ones set to 0).
- Nyholt: M_eff = 1 + (S - 1) x (1 - Var(lambda) / S).
- Li-Ji: M_eff = sum over k of [ 1 if lambda_k >= 1 else 0 ] + (lambda_k - floor(lambda_k)).
- Galwey: M_eff = (sum_k sqrt(lambda_k))^2 / sum_k lambda_k.
- Use: report "S setups ~ M_eff independent ones" and what MCF's existing bar sqrt(2 ln N) (rule 33) becomes with
  M_eff in place of N — shown as information, the rule itself is not touched.
- Caveats: with S > D the matrix has at most D - 1 non-zero eigenvalues, so M_eff <= 56 (or 16) by arithmetic, not
  by finding: run it on families (S well below D) or on setups with >= 30 active days, and state the cap. The three
  formulas can differ by 2x; show all three. Halle et al.: M_eff methods do not guarantee the error rate — recipe 5
  is the reference, M_eff is the plain-English summary. Check against R `poolr::meff`.

6b. Driscoll-Kraay SE for a pooled avg R (serial + same-day correlation). With h_d = u_d from recipe 2, in session order:
  V = (1 / N^2) x [ sum_d h_d^2 + 2 x sum_{j=1..m} (1 - j/(m+1)) x sum_{d>j} h_d x h_{d-j} ],
  m = floor(4 x (D/100)^(2/9)) = 3 at D = 57. SE_DK = sqrt(V); report SE_DK / SE_day.
- Use: only to answer "does day-to-day carry-over (hot / cold streaks of the tape) add to the session-clustered SE?".
  Ratio near 1.0 -> the plain day bootstrap (L = 1) is enough and recipe 1's block variants can be dropped.
- Caveats: Newey-West type estimators are biased DOWN in short samples (Hoechle: "slightly optimistic"); at D = 57 the
  ratio is rough (give its day-bootstrap band); at D = 17 (m = 2) do not run it. Sessions must be in true calendar order with
  gaps (holidays, half days, halted sessions) noted. Check against R `sandwich::vcovPL` / `plm::vcovSCC`.

## Small-sample summary for ~57 sessions (17 since ARENA)

| Issue | At ~57 sessions | At 17 post-ARENA sessions |
|---|---|---|
| 5% two-sided t line for a pooled, session-clustered t | 2.00 | 2.12 (and 2.92 for 1%) |
| Noise in the clustered SE itself | about 9-10% | about 18% |
| Distinct sessions in one bootstrap draw | ~36 of 57 | ~11 of 17 |
| Day bootstrap for max t / tail counts | usable, seed spread stated | not usable; joint sign-flip (recipe 4) instead |
| Pairwise setup correlation, one pair | +-0.14 (1 SE) | +-0.27: averages only |
| Driscoll-Kraay / block bootstrap | sensitivity only (L = 2-3, m = 3) | skip |
| Setups with < 8 active days | excluded from joint t statistics, listed by name | most setups: report families / book only |
| What a null result means | "no inflation found" is a valid finding | "cannot tell yet" is the honest reading |

Two further cautions that apply to every recipe: (1) all of them treat sessions as exchangeable draws of one regime;
the ARENA break and any ledger change inside the window are reasons to split, and a split makes each piece smaller, not
cleaner; (2) every method here corrects the ERROR BAR, none of them changes avg R, total R or the concentration
columns, which stay the primary read.

## What this scout does NOT claim

- It does not say MCF's t's are inflated. A single setup's day t is already session-robust; the open question is the
  pooled t's, the counts and the best-of-many, and "no inflation found" would be a perfectly good result.
- No formula above was read from an original paper in this session (network block); each is the standard form and
  must be checked once against the named open implementation before any tool output is published.
- No practitioner blog (Alpha Architect, Robot Wealth, Quantocracy, Quantpedia) was found on this exact question.
