Educational only — not financial advice

# KQ-20 Error bar for avg R per lot when one session dominates — outside sources

Run 2027-01-01-22 KQ, area KQ-20 (statistics TOOL study). Literature scout only: no MCF data was read and nothing was
scored (configurations tried here: 0). Everything below is about how an error bar is computed; nothing here is a gate,
filter, weight, rank, verdict or rule change. Winsorising appears only as an interval device (CLAIM.md edge).

Question: which interval is calibrated for a per-lot average (total R / lots, a ratio of sums over sessions) when one
session carries most of the variance (KQ-02: 3 sessions = 76% of session variance; 11-25 = 2,278 lots, −1,202R; Live,
R after LR8)?

## How each entry was checked

- **Opened in full (PDF text extracted and read, 2027-01-01):** 7 arXiv papers, marked **F** below. Formulas marked F
  were copied from the paper's own text.
- **A** = abstract only. **S** = search snippet only. **M** = "not verified": written from memory, the source was not
  opened. Treat every M line as a pointer, not a fact.
- Hosts that could not be reached (outside this session's allowed network domains): `users.ssc.wisc.edu` (Hansen's
  jackknife paper) and `www.stats.bris.ac.uk` (R `bcaboot` vignette). After two failures no further non-arXiv hosts
  were tried. To open them they have to be allowed in the session's network settings.
- No Quantocracy / Alpha Architect / Robot Wealth / Quantpedia piece on this exact problem was found; the usable
  material is econometrics / statistics (cluster-robust inference with a few very large clusters).
- The mapping onto MCF ("MCF form") is this scout's own algebra from the papers' regression formulas with one
  regressor (a constant). It is not printed in any paper; check it once in code against a generic OLS routine.

## Notation (MCF form)

Sessions d = 1..D; n_d lots and T_d total R (after LR8) in session d; N = Σ n_d; T = Σ T_d.
Per-lot average θ̂ = T / N (= OLS of lot R on a constant, clustered by session).
Session score e_d = T_d − n_d·θ̂ (Σ e_d = 0). Session share L_d = n_d / N.
Delete-one value θ̂_(d) = (T − T_d) / (N − n_d); note θ̂ − θ̂_(d) = e_d / (N − n_d).
Usual session-clustered SE (what KQ-02 called CR1): σ̂² = c · Σ e_d² / N², c = D / (D − 1).

## Sources

| # | Source | Status | Precise method | Known failure modes | MCF mapping |
|---|---|---|---|---|---|
| 1 | Chiang, H., Sasaki, Y., Wang, Y. (2023; v8 dated 5 Oct 2025). "Genuinely Robust Inference for Clustered Data." arXiv 2308.10138. https://arxiv.org/abs/2308.10138 | F | **Cluster score (CS) bootstrap** = an m-out-of-n, studentised cluster bootstrap. Draw b < G clusters with replacement (counts w_g); δ̂_b = (G/b)·r′(Σ X_g′X_g)⁻¹ Σ X_g′ w_g Y_g; σ̂_b² = (G/b)²·r′(ΣX′X)⁻¹(Σ Ŝ_g,j w_g Ŝ_g,j′)(ΣX′X)⁻¹r with Ŝ_g,j = X_g′(Y_g − X_g θ̂_b); the "inverse factor" is always the FULL-sample one. Use the quantiles ĉ(0.025), ĉ(0.975) of (δ̂_b − δ̂)/σ̂_b in place of ±1.96 with the ordinary CR standard error. b by their Algorithm 1 (after Bickel-Sakov 2008): b_ℓ = ⌈q^ℓ·φ(G)⌉, pick the ℓ minimising sup_t of the distance between the bootstrap CDFs at b_ℓ and b_ℓ+1, ties → largest b. Authors' defaults: φ(G) = G^0.99, q = 0.99. Theory: conventional CR t is asymptotically normal if and only if the cluster score has stability index α = 2; max_g N_g²/N → 0 is the usual sufficient condition and fails with "unignorably large" clusters; the CS bootstrap is valid for α in (1, 2] without estimating α. Simulation G = 50, 10,000 runs, Pareto cluster sizes α = 1.1..2.0: CS bootstrap closest to 95% throughout; wild cluster bootstrap and CR1 under-cover, worst at small α (values are in their Figure 2, not tabulated). Diagnostic they use: max_g N_g²/N (55% of 2020-21 AER / Econometrica cluster papers have it ≥ 1). | Asymptotic in G (theirs: 50; example 2,101). b must be "neither too large nor too small": too close to G = largest clusters drawn too often; too small = noisy. Trimming large clusters is biased when the outcome depends on cluster size (their Remark 1). No guarantee at α ≤ 1. | Exactly KQ-20's case: it is the only source that targets the UNWEIGHTED (per-lot) estimand with a dominant cluster. Their finding that the wild cluster bootstrap fails matches KQ-02's whole-day sign flip at 12.0%. MCF form in "What to run", recipe 1. With D = 61 the q = 0.99 grid gives repeated integers (61^0.99 ≈ 58.6), so the b grid has to be pre-registered as integers. |
| 2 | Sasaki, Y., Wang, Y. (2022; v3 27 Jan 2025). "Non-Robustness of the Cluster-Robust Inference: with a Proposal of a New Robust Method." arXiv 2210.16991 (merged into #1). https://arxiv.org/abs/2210.16991 | F | Conventional CR fails when cluster sizes follow a power law with exponent < 2 (the cluster score then has no finite variance). Fix proposed: **weighted CR (WCR)**, weight each cluster by 1/N_g: θ̂_WCR = (Σ N_g⁻¹X_g′X_g)⁻¹(Σ N_g⁻¹X_g′Y_g), with a jackknife variance Σ(θ̂_−g − θ̂)(θ̂_−g − θ̂)′. Table 1 (G = 50, K = 0, nominal 5%): unweighted CR rejects 9.5 / 14.1 / 27.2% for exponent 4 / 2 / 1; unweighted + jackknife SE 7.2 / 8.8 / 10.6%; WCR + jackknife 6.7 / 6.9 / 6.8%. They state "even the jackknife is not guaranteed to work" under a power law. Diagnostic: Hill plot of cluster sizes. | Re-weighting changes what is estimated whenever the outcome depends on cluster size (this scout's reading, supported by #1 Remark 1 on trimming; the paper's own treatment of the estimand was not checked line by line). | With a constant only, WCR = the plain average of session means = MCF's **day-weighted** avg R, which KQ-02 already found calibrated (4.30 / 4.85%). So the literature's "simple fix" is the figure we already trust, NOT a band for the per-lot figure the owner reads. Their jackknife row (7-11%) is the outside prior for recipe 2: better than CR1, not a cure. |
| 3 | MacKinnon, J., Nielsen, M., Webb, M. (2023). "Fast and Reliable Jackknife and Bootstrap Methods for Cluster-Robust Inference." arXiv 2301.04527 (J. Applied Econometrics: M). https://arxiv.org/abs/2301.04527 | F | **Cluster jackknife.** CV3 = ((G−1)/G)·Σ_g (β̂_(g) − β̂)(β̂_(g) − β̂)′ (centred at the full estimate); CV3J = same centred at the mean of the delete-one estimates; CV3 ≥ CV3J, differing by ((G−1)/G)(β̂ − β̄)(β̂ − β̄)′. Compare the t with t(G − 1). Recommendation: look at the cluster structure first; when CV1 and CV3 differ a lot, trust bootstrap p-values / intervals over either; their one pick is WCR-S (wild cluster restricted bootstrap with jackknife-transformed scores); ≥ 9,999 bootstrap draws. Simulations: 400,000 replications; cluster-size imbalance up to 47:1 at G = 24. | CV3 + t(G−1) "does not always" work: under-rejects in some designs, over-rejects in others (5.49% at G = 84 with a skewed regressor vs CV1 9.04%). All methods degrade with few or seriously unbalanced clusters. Their designs have no single cluster as dominant as 11-25 and no heavy-tailed scores. | Recipe 2 (baseline). Leave-one-session-out is exactly CV3 for a constant-only regression. WCR-S for a constant = a sign-flip of jackknife-rescaled session scores: a variant of the whole-day sign flip that KQ-02 saw fail, so not re-run as an arm. |
| 4 | MacKinnon, Nielsen, Webb (2022, rev. 2023). "Leverage, Influence, and the Jackknife in Clustered Regression Models: Reliable Inference Using summclust." arXiv 2205.03288. https://arxiv.org/abs/2205.03288 ; and (2023) "Cluster-robust inference: A guide to empirical practice", arXiv 2205.03285 (J. Econometrics 232(2): M). https://arxiv.org/abs/2205.03285 | F | **Diagnostics to print beside any clustered SE.** Cluster leverage L_g = Tr(X_g′X_g (X′X)⁻¹); average k/G; "2k/G probably does not qualify [as high], 5k/G probably does". Influence = β̂_(g) vs β̂ for every g. Effective number of clusters G* (Carter, Schnepel, Steigerwald 2017: M) is a decreasing function of the scaled variance of the leverages V_s = (1/(G·L̄²))·Σ(L_g − L̄)². Guide: cases of particular concern include "seriously unbalanced cluster sizes (even when G is quite large)" and any heterogeneity that gives a few clusters high leverage; "it is always reassuring when several methods yield essentially the same inferences". | Diagnostics, not a fix. | L_d = n_d / N, average 1/D; flag sessions with L_d ≥ 5/D. Print L_max, V_s, max n_d²/N (#1) and the largest share of Σ e_d² on every KQ-20 table: these say WHEN the bar is untrustworthy. |
| 5 | Hesterberg, T. (2014). "What Teachers Should Know about the Bootstrap: Resampling in the Undergraduate Statistics Curriculum." arXiv 1411.5279 (The American Statistician 69(4), 2015: M). https://arxiv.org/abs/1411.5279 | F | **Bootstrap-t:** interval (θ̂ − q_(1−α/2)·Ŝ, θ̂ − q_(α/2)·Ŝ), q = quantiles of t* = (θ̂* − θ̂)/Ŝ*; the UPPER quantile sets the LOWER end. With skew the mean and its SE are correlated, so t is skewed the opposite way and a symmetric t interval misses on one side. One-sided accuracy within 10% of nominal (0.0225-0.0275) for an exponential population needs n ≥ 101 (bootstrap-t), 220 (skewness-adjusted t), 2,235 (expanded percentile), 2,383 (percentile), 4,815 (t). Use r = 10,000 resamples routinely, ≥ 15,000 for 10% accuracy of percentile / bootstrap-t endpoints. Judge intervals by ONE-SIDED miss rates: "an error on one side does not compensate" for the other. | Percentile intervals are too narrow in small samples; the ordinary bootstrap is poor for statistics that depend on a few observations. i.i.d. theory: "n" here is sessions (61), below his n ≥ 101 even for a mild skew. | Supports the PREREG rule "report each side's error rate separately". Recipe 3 (baseline) = bootstrap-t on whole sessions with b = D. |
| 6 | Owen, A. (2025). "Better bootstrap t confidence intervals for the mean." arXiv 2508.10083. https://arxiv.org/abs/2508.10083 | F | **BCa** as coded in R `bcanon`: z0 = Φ⁻¹(share of θ̂* < θ̂); acceleration a = Σu_i³ / (6·(Σu_i²)^1.5), u_i = θ̂ − θ̂_(i); adjusted levels α̃_j = Φ(z0 + (z0 + z_j)/(1 − a·(z0 + z_j))); interval = those quantiles of θ̂*. Findings (small n, many populations): BCa is shorter but "tends to severely under-cover"; "we can rule out BCa" for the mean of a small sample; the ordinary bootstrap-t covers best but is long and erratic because some resamples drop the extreme points; for the very heavy-tailed lognormal the best coverage came from schemes that CAN leave points out. | Study is n ≤ ~20, i.i.d. means, not ratios. Bootstrap-t can be infinite when the resample SE is 0. | Outside prior for the BCa arm: expect under-coverage. Also explains why recipe 1 works: leaving the big session out of a resample is what widens the bar. The general-statistic form of a (centred at the mean of the delete-one values, Efron-Tibshirani 1993 eq. 14.15) is M; for a ratio use it, not the mean-only shortcut. |
| 7 | Müller, U. (2020). "A More Robust t-Test." arXiv 2007.07065 (Review of Economics and Statistics: M). https://arxiv.org/abs/2007.07065 | F | Treat the k largest and k smallest cluster-level observations with extreme-value theory and the rest with a normal approximation; default k = 8 for ≥ 50 clusters, k = 4 variant for ≥ 25; critical values come from pre-computed tables in the replication files (Stata). Applies to clustered GMM through W_i = β̂ + (linear transform of the cluster score). States that unequal cluster sizes "induce a form of heavy tails" in W_i even when no variable is heavy-tailed. Theory: with 2-3 moments the percentile-t bootstrap gives NO refinement over the t-test. Table 1, n = 50, 95/5 mixture "Mix 2" (closest to "a few huge sessions"): t 18.8%, symmetric bootstrap-t 18.1%, asymmetric 17.6%, new test 12.2%; n = 100: 15.4 / 14.1 / 13.4 / 7.9%; n = 500: 9.6 / 8.1 / 7.7 / 3.2%. For symmetric heavy tails (t(3)) the plain t-test controls size. | Needs the author's tables (not obtained here; not portable as an MCF tool this run). Even it is at 12% on Mix 2 at n = 50. | Two design lessons: (a) at ~60 sessions with a mixture-type dominant session NO published method reaches 5% — "no interval passes" is a live outcome and a wider honest floor is the product; (b) whole-day SIGN-FLIP placebo worlds are symmetric by construction and so flatter every symmetric interval — the calibration must also use worlds that keep the skew (centred whole-session redraws and the made-up dominant-session panel). |
| 8 | Hansen, B. (2022 / 2025). "Jackknife Standard Errors for Clustered Regression." Forthcoming Review of Economic Studies (per search). https://users.ssc.wisc.edu/~behansen/papers/tcauchy.pdf | S (host blocked) | Search snippet + citation inside #3: conventional cluster SEs can have worst-case coverage of zero; jackknife (CV3-type) intervals have coverage bounded via a Cauchy distribution under normal errors; CV3 tests "should almost always be more conservative" than CV1 (#3's wording). Formulas not verified. | not verified | Theory backing for recipe 2 only. |
| 9 | Chen, X., Kiesel, J., Woody, J. (2026). "Studentized inference in randomized experiments when a few units dominate the outcome variation." arXiv 2611.03561. https://arxiv.org/abs/2611.03561 | A | Abstract only: with a few dominant units the studentised statistic has a non-normal limit; the usual 95% Wald interval can cover as little as about 0.42. Method details not verified. | not verified | Context only; not used. |
| 10 | Winsorised / trimmed-mean t intervals (Tukey-McLaughlin 1963; Yuen 1974; Wilcox's textbook). | M — not verified (no open primary source reached) | Standard form from memory: winsorise the g lowest and g highest values, SE = s_w / ((1 − 2g/n)·√n), t with n − 2g − 1 df; it is an interval for the TRIMMED mean. | Verified caveat from #1 Remark 1 and #7: clipping the big cluster changes the estimand, and is biased exactly when outcome and cluster size are related (at MCF the pile-up day IS the loss day). | The winsorised arm can only be scored against the TRUE per-lot mean of each placebo world; expect a shifted centre. Named in the question, so it is run as an arm, with its centre shift reported; never a smoothing or ranking device. |

Opened in full: 7 (rows 1-7; row 4 is two papers, both opened). Abstract only: 1. Snippet only: 1. Memory only: 1.

## What the literature says in one paragraph

A per-lot average over sessions is a cluster-robust mean with wildly unequal clusters. The standard theory needs the
largest cluster to be negligible (max n_d² / N → 0); when it is not, the t-ratio is not normal and the clustered SE,
the wild (sign-flip) bootstrap and the ordinary bootstrap all under-cover (#1, #2, #7) — which is what KQ-02 measured
(11-13%). The delete-one-session jackknife helps but does not cure (#2: 7-11%; #3). BCa is the wrong tool for a
small-sample mean (#6). The two published remedies are (i) re-weight to the average of session means (#2), a different
figure that MCF already has and trusts, and (ii) keep the per-lot figure and take critical values from a studentised
bootstrap that draws FEWER sessions than exist, so the dominant session is often absent (#1). Nothing published reaches
the 5% target at ~50 clusters in the hardest mixture case (#7: 12% at n = 50).

## What to run on MCF data (ranked by fit; formulas in MCF form)

Common rules: source Live, R after LR8; sessions are the resampling unit everywhere; windows as labelled splits
(pre-ARENA to 2026-12-01, whole window) with the 2026-12-02 ARENA rulebook note on every table; ARENA-era alone printed
as "cannot tell yet"; seeds fixed; count every (method × window × tuning) as one configuration; each side's miss rate
reported separately; every table also prints D, N, L_max = max n_d/N, max n_d²/N, V_s and the top session's share of
Σ e_d² (#4, #1). The arena is one pool; no single account leads.

### Recipe 1 (PRIMARY) — Cluster score bootstrap, b-out-of-D sessions (#1)

For j = 1..M: draw b sessions with replacement (counts w_d, Σ w_d = b).
- θ_j = (D/b)·Σ w_d T_d / N  (full-sample N in the denominator, as in the paper)
- S_d,j = T_d − n_d·θ_j ;  σ_j² = (D/b)²·Σ w_d S_d,j² / N²
- t_j = (θ_j − θ̂) / σ_j
- ĉ(p) = p-quantile of t_j. 95% band: [ θ̂ − ĉ(0.975)·σ̂ , θ̂ − ĉ(0.025)·σ̂ ], σ̂² = Σ e_d² / N² (their a_G = 1).
- b: authors' rule = grid b_ℓ = ⌈0.99^ℓ · D^0.99⌉, choose the b whose bootstrap CDF moves least (sup distance) to the
  next grid point, ties → largest. At D = 61 that grid repeats integers, so pre-register an integer grid (suggest every
  integer from ⌈D/4⌉ to ⌈D^0.99⌉) with the same minimum-distance rule; also report fixed b = ⌈D/2⌉ as a sensitivity.
- M = 9,999 (≥ #3's and #5's advice).
Expected direction (their theory): wider and lopsided toward the side the dominant session can push.

### Recipe 2 (baseline A) — delete-one-session jackknife, t(D − 1) (#3, #8)

- V3 = ((D − 1)/D)·Σ (θ̂_(d) − θ̂)² = ((D − 1)/D)·Σ e_d² / (N − n_d)² ; band θ̂ ± t_(0.975, D−1)·√V3.
- Also print CV3J (centred at the mean of θ̂_(d)) and the ratio √V3 / σ̂: a large ratio is #3's own signal that neither
  is reliable. Outside prior: 7-11% false alarms under power-law sizes (#2 Table 1), i.e. better than CR1, symmetric,
  so its two sides will be unequal.

### Recipe 3 (baseline B) — ordinary session bootstrap-t, b = D (#5)

- Resample D sessions; θ* = Σ T*_d / Σ n*_d ; Ŝ* = resample's own √V3 (or σ̂*); t* = (θ* − θ̂)/Ŝ*;
  band (θ̂ − q_0.975·Ŝ, θ̂ − q_0.025·Ŝ). This is recipe 1's b = D end, so the pair shows what "drawing fewer" buys.
  Outside prior: little or no gain over t with 2-3 moments (#7); 17-18% in the mixture case at n = 50.

### Arms named in the question but not recommended as baselines

- BCa on θ* (#6 formulas, a from delete-one-session values): expected to under-cover; run once for the record.
- Winsorised session scores (#10): interval device only; report the centre shift against each world's true per-lot
  mean; M-status formula must be checked against an open implementation before use.
- Reference line, not an arm: the day-weighted average (mean of T_d / n_d) with its plain day t — calibrated in KQ-02
  (4.30 / 4.85%), a DIFFERENT figure (#2); print it beside the per-lot band so the reader sees both.

### Calibration worlds (from #7's lesson and the KQ-19 carry-in)

1. Whole-session centred redraws (sessions drawn with replacement, true mean set to 0 by subtracting n_d·θ̂): keeps
   skew and the size-outcome link. 2. Whole-session sign flips: symmetric, kept only for comparability with KQ-02.
3. A made-up panel with exactly one session the size of 11-25, with and without a loss attached to it. Report
   lower-side and upper-side miss rates separately and the band's median length; name estimator, window and pass band
   in every bar.

## Recommendation

ONE primary: **recipe 1, the cluster score bootstrap (Chiang-Sasaki-Wang)** on the per-lot average. Baselines (2):
**recipe 2, CV3 jackknife with t(D − 1)** and **recipe 3, the ordinary session bootstrap-t**. Honest expectation from
the sources: the primary should beat both, but a 5% two-sided rate with balanced sides at 61 sessions is not
promised by anyone (#7); if no arm passes, the useful product is still the diagnostic line (L_max, max n_d²/N) plus the
widest honest band, labelled a floor.
