Educational only — not financial advice

# KQ-12 outside-method sources: variance reduction by a control variate / market-model abnormal returns

Run 2026-12-31-KQ-madj-gates, lane Q (outside method -> one MCF study). Written 2027-01-01. Report only; no gate,
config or code change. Configurations run for this file: 0 (reading only).

## How far each source was verified (read this first)

WebFetch could NOT open any full text in this session: the three hosts tried (exp-platform.com, www.bu.edu,
leeds-faculty.colorado.edu) are outside the session's allowed network domains (DNS refused), and no further hosts were
tried after that. Everything below therefore rests on WebSearch result excerpts (12 searches), not on a page I read
end to end. Three labels are used:

- **[excerpt]** = the statement appeared in a search-result excerpt of the named source (or of a named copy of it)
  retrieved in this run. Wording and numbers are as the excerpt gave them; the surrounding text was not read.
- **[secondary]** = the statement came from a third-party summary of the source, not the source itself.
- **[not verified]** = recalled from memory, not retrieved in this run. Do not quote as fact.

No source here counts as "opened" in the strict sense of the brief. To upgrade them, allow-list exp-platform.com,
www.bu.edu, leeds-faculty.colorado.edu, people.duke.edu, arxiv.org and alexdeng.github.io and re-read.

## Sources

### S1. CUPED
"Improving the Sensitivity of Online Controlled Experiments by Utilizing Pre-Experiment Data". Alex Deng, Ya Xu,
Ron Kohavi, Toby Walker. WSDM 2013, pp. 123-132, DOI 10.1145/2433396.2433413.
https://exp-platform.com/Documents/2013-02-CUPED-ImprovingSensitivityOfControlledExperiments.pdf (host blocked);
copy https://ai.stanford.edu/~ronnyk/2013-02CUPEDImprovingSensitivityOfControlledExperiments.pdf (not fetched).
- (a) [excerpt] The adjusted estimator's variance is minimised at theta = cov(Y, X) / var(X), and at that theta
  var(Y_cv) = var(Y)(1 - rho^2). [secondary] rho 0.7 -> 49% less variance, rho 0.8 -> 64%.
- (b) [excerpt] "Never use covariates that could be affected by the treatment, as this could bias the results."
  [secondary, Deng's online book ch. 10 "Improving Metric Sensitivity", https://alexdeng.github.io/causal/sensitivity.html]
  the estimator is unbiased for ANY fixed theta; theta only changes how much variance is removed.
- (d) [excerpt] The same metric from the pre-experiment period is usually the best covariate; a 1-2 week pre-period
  works well; the choice of covariate largely decides the gain.
- [not verified] The small bias from estimating theta on the same sample (order 1/n) and the treatment of units with
  no pre-period data. Follow-up to check: Deng et al., "From Augmentation to Decomposition: A New Look at CUPED in
  2023", arXiv:2312.02935 (title seen in results only).

### S2. Market-model abnormal returns
"Event Studies in Economics and Finance". A. Craig MacKinlay. Journal of Economic Literature 35(1), 1997, pp. 13-39.
https://www.bu.edu/econ/files/2011/01/MacKinlay-1996-Event-Studies-in-Economics-and-Finance.pdf (host blocked).
- (a) [excerpt] The market model removes the part of the return related to the market's return, which shrinks the
  variance of the abnormal return: "The higher the R2, the greater is the variance reduction of the abnormal return,
  and the larger is the gain." The constant-mean model reaches similar conclusions with "some loss of precision".
- (c) [excerpt] Power analysis: four abnormal-return sizes (0.5% to 2.0%) crossed with two average CAR variances
  (0.0004 and 0.0016); power rises with the effect and the number of events N and falls with variance; the effect is
  "difficult to detect" at the larger variance.
- [not verified] Parameters estimated on an estimation window that EXCLUDES the event window (so the event cannot
  leak into the "normal" return), the extra sampling-error term in the abnormal-return variance, the market-adjusted
  special case alpha = 0 / beta = 1, and the remark that multi-factor models add little beyond the market model.

### S3. Size and power by planted abnormal returns (the direct ancestor of our positive control)
"Using Daily Stock Returns: The Case of Event Studies". Stephen J. Brown, Jerold B. Warner. Journal of Financial
Economics 14 (1985), pp. 3-31, DOI 10.1016/0304-405X(85)90042-X.
https://leeds-faculty.colorado.edu/bhagat/BrownWarner1985.pdf (host blocked).
- (c) [excerpt] With NO abnormal performance the tests reject 4.4%-6.4% of the time in the main table (nominal 5%);
  another excerpt gives 4.0% (mean-adjusted returns) and 3.2% (market model).
- (c) [excerpt] With 1% abnormal performance planted, rejection frequencies were quoted as 75.6% (mean-adjusted
  returns) to 80.4% in one excerpt and from 46.8% in another (cut off; which table / condition is unknown).
- (c) [excerpt] Clustering (one shared event date) with no abnormal performance: 8.0% rejections in one quoted case.
  The paper also flags event-day variance increases as a case where the tests misbehave (pp. 22-25).
- [secondary] 250 is the maximum number of daily observations in the estimation period; the often-quoted design of
  250 samples x 50 securities was NOT confirmed by any excerpt. [not verified] The conclusion that simple
  market-adjusted returns do about as well as the market model except under date clustering, where raw /
  mean-adjusted returns are misspecified.

### S4. Companion on power
"Econometrics of Event Studies". S. P. Kothari, Jerold B. Warner. Ch. 1, Handbook of Corporate Finance: Empirical
Corporate Finance, vol. 1 (ed. B. E. Eckbo), 2007.
http://mba.tuck.dartmouth.edu/bespeneckbo/cfhandbook/VOLUME_1/CH1-EVENT/ECKBO-CH1-EVENT.doc (not fetched).
- (a)/(c) [excerpt] Power is inversely related to the sample securities' variance and is highly sensitive to sample
  size; the variance of a cumulative abnormal return grows with the window length L; the power formulas assume equal
  variances and pairwise covariances; an event that raises return variance is a source of misspecification.
- [secondary, unverified attribution] "about 50% power for a 1% abnormal return with 20 firms, above 80% at 50" —
  one summary credits Kothari-Warner, another Brown-Warner. Do not quote.

### S5. When market adjustment biases the verdict: the market timer
Lecture slides "Measuring Market-Timing Ability - Various Approaches" (R. Wermers, Univ. of Maryland, PEVA day 3),
https://terpconnect.umd.edu/~wermers/ftpsite/FAME/Chula_Day3%20[Compatibility%20Mode].pdf (not fetched), summarising
Treynor & Mazuy (1966) and Henriksson & Merton (1981).
- (b) [excerpt] "Jensen's alpha is negatively biased (and the beta is positively biased) in the presence of timing
  ability." A plain one-beta regression cannot tell selection skill from timing skill. Treynor-Mazuy adds a squared
  market term (positive coefficient = timing); Henriksson-Merton uses separate up-market and down-market betas.
- Source quality: course slides, not the original papers. Direction of the bias is standard but here [excerpt] only.

### S6. Strategy selection: both error types, and repeated looks
(i) "False (and Missed) Discoveries in Financial Economics". Campbell R. Harvey, Yan Liu. Journal of Finance 75(5),
2020. https://people.duke.edu/~charvey/Research/Published_Papers/P143_False_and_missed.pdf (not fetched).
- (c) [excerpt] A double-bootstrap method calibrates BOTH Type I and Type II errors, gives a t-hurdle for a chosen
  false-discovery rate (e.g. 5%), and a hurdle tied to a chosen ratio of misses to false discoveries, so the two
  mistakes can carry different costs. [not verified] that the bootstrap works by injecting known alphas into a
  fraction of the strategies — which would make it the same device as KQ-11.
(ii) "Always Valid Inference: Bringing Sequential Analysis to A/B Testing". Ramesh Johari, Leo Pekelis, David Walsh.
arXiv:1512.04922 (Operations Research 70(3), 2022, "Always Valid Inference: Continuous Monitoring of A/B Tests").
- (c) [excerpt] Fixed-horizon p-values are unreliable when decisions are made while continuously monitoring;
  "always valid" p-values (mixture sequential probability ratio tests) keep Type I error at any stopping time.
  [secondary, Wish engineering post] 1,000 A/A tests: ~4.7% false positives without peeking, about 4x with peeking.
(iii) "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality".
David H. Bailey, Marcos Lopez de Prado. Journal of Portfolio Management, 2014; SSRN 2460551.
- [secondary] Minimum track record length MinTRL = 1 + [1 - skew*SR + ((kurt - 1)/4)*SR^2] * [z / (SR - SR*)]^2:
  the record needed falls with the SQUARE of the per-observation Sharpe, so lowering the noise at the same mean
  shortens it in proportion to the variance removed.

### Practitioner sources asked for and not found
One targeted search for Alpha Architect / Robot Wealth / Quantocracy pieces on beta-adjusted or residual-return
evaluation returned none from those sites. The nearest hits (titles seen in results only, content [secondary]):
Sercu et al., "Thin-Trading Effects in Beta: Bias v. Estimation Error" (for market-neutral books the noise in beta
matters more than its bias); VertoxQuant, "Honey, I Shrunk the Sample Betas" (shrink extreme betas toward 1 or the
universe mean before hedging with them).

## What this means for the KQ-12 design

Our own figures used below are Live, LR8 after costs, arena without Graveyard, 2026-12-02..2026-12-24, 17 sessions,
6,966 lots (research/kestrel/fable_review_1226/out/madj_out_1227.txt, KQ-09 corrected 12-27). Rule changes inside
that window: ARENA rulebook 12-02, HALT-SCALE 12-03, lineup moves 12-03 / 12-09 / 12-15 / 12-21. Pooled arena record
on that file: raw avg -0.027R, w/o best day -0.042R, day t -1.10; market-adjusted avg -0.069R, w/o best day -0.078R,
day t -3.95 (best-day share is not meaningful for a negative total).

**(a) Expected gain = the share of variance the market explains (1 - rho^2), and it depends on the level.**
- Lot level: corr(lot R, market component) = 0.501, so 1 - rho^2 = 0.749. Observed: lot sd 0.873 -> 0.755, variance
  ratio 0.748. The CUPED formula fits the Live data almost exactly.
- Day level the market is shared by every lot, so the gain is larger: arena day-sum sd 47.7 -> 32.3 (variance x 0.46),
  shorts 60.7 -> 22.8 (x 0.14), longs 59.6 -> 34.6 (x 0.34).
- The gates read ONE setup's day-clustered t, with a median ~3.3 lots per active day (KQ-11 profile), so its noise is
  mostly its own. Prior expectation: sessions-to-pass fall by roughly a quarter to a third (KQ-09 median setup
  708 -> 465 sessions for +0.05R, -34%), NOT the 3-7x seen for side pools. Busy one-sided setups gain most.
  A modest lift or "no lift" on thin setups is the expected honest outcome.

**(b) Three ways adjustment can bias a verdict, and how our design stands.**
1. Theta / beta fitted on the data being judged. Ours is a per-symbol beta from PRIOR sessions (point in time), the
   event-study "estimation window outside the event window" arrangement, so a fixed coefficient keeps the estimator
   unbiased (S1). Keep it that way: never refit beta or theta on the setup's own judged lots.
2. Control affected by the treatment. SPY over the holding minutes is contemporaneous, not pre-experiment. It is a
   valid control only if the setup's entries do not predict SPY over its own holding minutes. A setup whose real edge
   IS market timing (Compass-gated, day-type or index-direction setups) has its edge subtracted: adjusted R
   understates it (S5) and the market-adjusted FOOTRACE-EXIT could send a true edge to the Graveyard. Adjusted gates
   need an exemption or a both-must-agree rule for such setups.
3. Changing the null. "Zero raw edge" and "zero adjusted edge" are different worlds when the tape drifted (the market
   component averaged +0.042R per lot in the window: longs +0.003, shorts +0.083). In the simulation the noise pool
   must be demeaned on the SAME measure the gate reads, or the false-pass comparison is contaminated by the drift.

**(c) How the literature checks size, and what to copy.**
- Brown-Warner: draw real returns, add a known abnormal return, count rejections; with nothing planted the rejection
  rate must sit near nominal (4-6%). KQ-11 is this design with gates in place of a t-test. Report the zero-edge
  pass rate AND the zero-edge Graveyard rate under both measures in the same simulated worlds (paired, same seeds).
- Clustering: lots on one day share the market, the case where unadjusted tests over-reject (S3: 8.0%). The
  day-clustered t already guards this; adjustment removes part of the shared component (KQ-09: long/short daily
  link -0.87 -> -0.37), so it should help size, not hurt it.
- Repeated looks (S6 ii): the gates are read every Friday, so the zero-edge pass rate grows with the number of looks
  (KQ-11: 2.5% by 60 sessions, 7.0% by 250, longs). Variance reduction does not change that mechanism: the false-pass
  rate should stay put at each horizon. If it RISES under adjustment, suspect point (b)3 before anything else.
- Report both error types side by side (S6 i): passes of true edges gained vs false passes added, and true edges
  wrongly exited vs zero / negative edges correctly exited.
- Resampling limit: 17 real sessions carry all the market-day variation, so variance-reduction estimates inherit
  that small sample; the planted edge being independent of the market is the BEST case for adjustment.

**(d) One pre-registered variant worth running (and one not).**
- Recommended: a "market-timer" world. Plant the same average edge, but deliver it through the market component
  (the lot earns its edge only via side x beta x SPY over its holding minutes, e.g. entries drawn toward minutes
  where that term is positive), and read both gates. Pre-registered prediction: raw gates behave as in KQ-11,
  adjusted gates pass it no more often than a zero-edge setup and exit it more. This measures the cost of (b)2 and
  tells the owner which setup families an adjusted gate must not judge alone. One configuration.
- Not recommended as the single variant: optimal theta = cov/var estimated out of sample versus the fixed beta.
  At the pooled lot level the fixed coefficient is already at the optimum (observed variance ratio 0.748 against the
  1 - rho^2 bound 0.749, implying theta* ~ 1.0), so the headroom is ~0. It could differ by side or family (stops and
  targets truncate the market pass-through), but that is a second-order check, and any theta must be fitted on
  prior sessions only.
