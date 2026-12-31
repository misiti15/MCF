Educational only — not financial advice

# KQ-07 SOURCES — sequential change-point detection for setup decay

Stage: SOURCES (read-only web, 2026-12-31). Nothing scored, 0 configurations tried. Everything is paraphrased.
Status tags: **[read]** = full text opened; **[abstract]** = abstract / listing only; **[code]** = reference
implementation read; **[not verified]** = could not open (host blocked in this session or paywalled) — the recipe
is the textbook form from memory and must be treated as such.

Failures first:
- Hosts blocked by the session network: en.wikipedia.org, itl.nist.gov, people.duke.edu, man.com, escholarship.org,
  risk.net, repec.org, gwern.net, mql5.com, researcher.ibm.com, interactivebrokers.com, ar5iv; SSRN and
  alphaarchitect.com answer 403. So Page 1954, Hinkley 1971, Lorden 1971, Hawkins 1987, Philips-Yashchin-Stein 2003,
  Bailey & Lopez de Prado, Harvey-Liu, van Hemert et al. and McLean-Pontiff were NOT opened in the original.
- No Quantocracy / Alpha Architect post on CUSUM for strategy monitoring was found. Lopez de Prado's "7 reasons"
  paper was not found and, as far as the search shows, is about research process, not live decay detection.
- Adams & MacKay define NO alarm rule (paper read in full): any BOCPD alarm is our own choice and must be pre-registered.
- Reachable and used: arxiv.org (PDFs), robotwealth.com, raw.githubusercontent.com.

## 1. Classical detectors
**S1. Page (1954), "Continuous inspection schemes", Biometrika 41:100-115. [not verified]**
Recipe as restated in S3/S4 [read]: with log-likelihood ratio l_t = log(f1(x_t)/f0(x_t)),
W_t = max(0, W_{t-1} + l_t), W_0 = 0, alarm when W_t >= b. For a Normal mean shift of size delta (in sd units)
this is the tabular form on standardised z_t: S_t = max(0, S_{t-1} + z_t - k), k = delta/2, alarm at S_t >= h
(b = delta * h). Downward version: replace z_t by -z_t.
**S2. Page-Hinkley test (Hinkley 1971, Technometrics, title not confirmed). [not verified — original]; [code] river**
`river/drift/page_hinkley.py` (https://raw.githubusercontent.com/online-ml/river/main/river/drift/page_hinkley.py):
running mean xbar_t (includes x_t); for a DOWNWARD shift m_t = alpha*m_{t-1} + (x_t - xbar_t) + delta,
M_t = max_{i<=t} m_i, alarm when M_t - m_t > lambda and t >= min_instances. Defaults delta 0.005, lambda 50,
alpha 0.9999, min_instances 30 are for raw ML streams and are useless for R; delta and lambda must be in sd units.
Note: PH = CUSUM whose pre-change mean is the running mean of the whole record, so after a change the reference
itself drifts toward the new level and the test loses power (the "same short record" pitfall, built in).
**S3. Moustakides, Polunchenko, Tartakovsky (2009), "Numerical comparison of CUSUM and Shiryaev-Roberts procedures
for detecting changes in distributions", arXiv 0908.4119. [read]**
- Likelihood ratio Lambda_t = f1(x_t)/f0(x_t). Shiryaev-Roberts: R_t = (1 + R_{t-1}) * Lambda_t, R_0 = 0,
  alarm at R_t >= A. CUSUM in the same notation: V_t = max(1, V_{t-1}) * Lambda_t, alarm at V_t >= A
  (equivalent to Page's W_t >= log A).
- Thresholds giving the same false-alarm rate are very different for the two; first guesses
  ARL_SR ~ A / v and ARL_CUSUM ~ 2A / (theta * v^2) (theta = post-change mean, 0 < v < 1 a renewal constant);
  the paper then solves for the exact threshold numerically. Takeaway: calibrate, never share a threshold.
- Result: CUSUM wins on worst-case delay (Lorden), SR wins on the stationary delay for a change far in the future;
  the gap matters only for SMALL shifts and is negligible for large ones.
**S4. Polunchenko, Sokolov, Du (2013), "Quickest change-point detection: a bird's eye view", arXiv 1310.3285;
Wang & Xie (2022), "Sequential change-point detection: computation versus statistical performance",
arXiv 2210.05181; Veeravalli & Banerjee (2012), "Quickest change detection", arXiv 1210.5552 (downloaded, skimmed). [read]**
- Risk pair: ARL to false alarm E_inf[T] >= gamma versus detection delay. Lorden (1971) [not verified in original]:
  CUSUM is asymptotically minimax; Moustakides (1986): exactly optimal for every gamma > 1.
- Lower bound for ANY detector: delay >= log(gamma) / KL(f1||f0) * (1 + o(1)). For a Normal mean shift of delta sd,
  KL = delta^2 / 2, so delay >= 2 ln(gamma) / delta^2.
- SR-r variant: start R_0 = r > 0 (a head start) — nearly minimax; a clean knob if we want one.
- CUSUM needs BOTH f0 and f1 specified; with a wrong model it stays usable but loses optimality and its ARL is no
  longer the nominal one. CUSUM ARL grows like e^b in the threshold b.
- Window-limited GLR needs a window w >= log(gamma) / KL_min: a rolling window shorter than the Lorden delay cannot
  be optimal — this is the formal version of "rolling averages are late or noisy".
**S5. NIST/SEMATECH handbook CUSUM page and Wikipedia CUSUM / Shiryaev-Roberts pages. [not verified]**
From memory only (check by simulation, do not cite as read): one-sided k = 0.5, h = 4 gives in-control ARL ~ 336,
h = 5 gives ~ 938 (Siegmund: ARL ~ (exp(-2*D*b) + 2*D*b - 1) / (2*D^2), D = shift - k, b = h + 1.166).
**S6. Bourazas (2024), "A comparative study of self-starting CUSUM control charts for location shifts",
arXiv 2410.12736; Lombard & Hawkins (2019), "CUSUM average run length: conditional or unconditional?",
arXiv 1904.00340. [read]** (Hawkins 1987 original [not verified].)
Self-starting CUSUM, mean and variance both unknown: with xbar_n, s_n (sd) from the first n points,
T_{n+1} = (x_{n+1} - xbar_n) / s_n; sqrt(n/(n+1)) * T_{n+1} ~ Student-t(n-1);
U_{n+1} = Phi^{-1}( F_{t,n-1}( sqrt(n/(n+1)) * T_{n+1} ) ) is exactly N(0,1) and independent under Normal data;
downward chart C_{n+1} = min(0, C_n + U_{n+1} + k), alarm at C < -h; C = 0 for n = 1, 2; k = half the target shift.
Lombard-Hawkins: the unconditional in-control ARL equals the known-parameter one ONLY under Normality and a fresh
warm-up at each restart; conditional on an unlucky warm-up the ARL differs (Keefe et al. 2015 critique). Plug-in
Phase-I estimates need very large samples to hold the nominal ARL. Neither paper covers heavy tails.

## 2. Bayesian online change-point detection
**S7. Adams & MacKay (2007), "Bayesian Online Changepoint Detection", arXiv 0710.3742. [read in full]**
- Run length r_t = sessions since the last change. Prior: r_t = 0 with prob H, r_t = r_{t-1} + 1 with prob 1 - H;
  constant hazard H = 1/lambda (geometric gaps, mean lambda). Start P(r_0 = 0) = 1.
- Each step, with pi_t(r) = predictive density of x_t given the data of run r:
  growth  P(r_t = r+1, x_1:t) = P(r_{t-1} = r, x_1:t-1) * pi_t(r) * (1 - H);
  change  P(r_t = 0, x_1:t)   = sum_r P(r_{t-1} = r, x_1:t-1) * pi_t(r) * H;
  normalise by the sum to get P(r_t | x_1:t); then update each run's sufficient statistics (new run = prior).
- Models in the paper: Gaussian mean (well log, lambda 250), zero-mean Gaussian with changing VARIANCE on 1972-75
  Dow Jones daily returns (gamma prior a = 1, b = 1e-4, lambda 250), Poisson (coal mines, lambda 1000).
  The finance example detects volatility regimes, not a mean (edge) change.
- No alarm rule and no false-alarm calibration anywhere in the paper.
**S8. Normal-inverse-gamma / Student-t predictive. [code]** hildensia `bayesian_changepoint_detection`
(https://raw.githubusercontent.com/hildensia/bayesian_changepoint_detection/master/bayesian_changepoint_detection/online_likelihoods.py);
Murphy (2007) conjugate-Gaussian note [not verified]. Per run, parameters (mu, kappa, alpha, beta):
predictive = Student-t with df = 2*alpha, location mu, scale = sqrt( beta*(kappa+1) / (alpha*kappa) );
update: mu' = (kappa*mu + x)/(kappa+1), kappa' = kappa+1, alpha' = alpha + 1/2,
beta' = beta + kappa*(x - mu)^2 / (2*(kappa+1)). Library defaults: mu 0, kappa 1, alpha 0.1, beta 0.1.
**S9. Altamirano, Briol, Knoblauch (2023), "Robust and scalable Bayesian online changepoint detection",
arXiv 2302.04759. [abstract + intro]** Standard BOCPD is not robust to outliers or model misspecification: single
odd points are declared change-points (their example: the 2013 flash crash on the Dow). Relevant to one-big-day
setups: a +10R session can reset the run length just like a real break. Their fix (generalised Bayes with score
matching) is out of scope; our cheap guard is winsorising x_t and requiring a downward posterior mean.

## 3. Practitioner / finance work on "has the strategy stopped working?"
**S10. Sinclair (Robot Wealth, 2025-10-10), "Why you can't tell if your strategy 'stopped working' (statistically
speaking)", https://robotwealth.com/why-you-cant-tell-if-your-strategy-stopped-working-statistically-speaking/ [read]**
Simulation: 10%/yr at 20% vol (daily signal/noise ~ 0.03), edge set to zero for 21 days. Welch t ~ -1.6 (p 0.12),
KS p 0.37 — nothing detected; in 7.5% of 3,000 runs the dead month beat 90% of the earlier months. Message: a
binary test cannot work at that signal-to-noise; use a running probability that drift > 0 and scale exposure.
No CUSUM tested. It is the honest prior for this study: if per-session standardised edge is small, NO detector
can be fast (see the Lorden numbers below).
**S11. Philips, Yashchin, Stein (2003), "Using statistical process control to monitor active managers",
J. Portfolio Management, Fall 2003, 86-94. [not verified — paper]; [code] R port `cusumActMgr`
(https://raw.githubusercontent.com/kecoli/PCRM/master/R/cusumActMgr.R)**
Closest prior art. Stream = monthly information ratio IR_t = active log return / current tracking error (sd from an
exponentially weighted estimate, returns winsorised at 4 sd). Good level IR 0.5/yr, bad level 0. Lindley recursion
L_t = max(0, L_{t-1} - IR_t + (IR_good + IR_bad)/2), alarm and reset at L > 6.66 (code; docs also say 6.81).
Claimed operating point (code docs): ~84 months between false alarms, ~41 months to detect good -> flat, versus
~16 years for a t-stat of 2. Note the ratio: even the optimal detector needs HALF the false-alarm interval to see
"edge went to zero" at IR 0.5. Robustness to the return distribution is asserted in the docs, not shown.
**S12. Bailey & Lopez de Prado, "Stop-outs under serial correlation and the triple penance rule", J. Risk 2015
(working title "Drawdown-based stop-outs..."). [abstract via search only; full text not verified]**
Under iid Normal P/L the recovery from the maximum quantile loss takes about 3x the time it took to get there;
with first-order serial correlation the multiple falls (to ~1.6) and ignoring autocorrelation understates
downside by up to ~70%. From memory [not verified]: MaxQL = (Z*sigma)^2 / (4*mu) reached at t* = (Z*sigma/(2*mu))^2,
time under water (Z*sigma/mu)^2 = 4*t*. Use: a drawdown/time-under-water stop is a legitimate BASELINE detector,
and its false-alarm rate depends strongly on autocorrelation.
**S13. Harvey & Liu, "Evaluating trading strategies" (JPM 2014) and "Backtesting" (JPM 2015). [abstract via search]**
About multiple testing of backtests (Bonferroni / Holm / BHY hurdles, non-linear Sharpe haircut). The search found NO
drawdown rule for a live "broken" call in either paper — the task's premise is not confirmed. The drawdown-rule
work is van Hemert, Ganz, Harvey, Rattray, Sanchez Martin, Yawitch, "Drawdowns" (JPM 2020) and Man Group "You're
fired" [not verified]: compares replacement rules by Type I (firing a good manager) vs Type II (keeping a bad one)
errors, with block-bootstrapped returns. Same framing as ours: fix one error rate, compare the other.
**S14. McLean & Pontiff (2016), "Does academic research destroy stock return predictability?", J. Finance 71(1).
[abstract via search]; Falck, Rej, Thesmar (2021), "Why and how systematic strategies decay", arXiv 2105.01380 [abstract read].**
97 predictors; returns are lower out of sample and lower again after publication (26% / 58% from memory, not
verified; a ~32% publication effect was confirmed by the search). Falck et al.: publication year alone explains ~30%
of the cross-section of Sharpe decay, overfitting proxies (signal complexity, sensitivity of in-sample Sharpe to
outliers) add ~15%. Use: decay in these papers is an AVERAGE step at a KNOWN date (sample end / publication), the
DECAY-1222 kind of measurement. Neither dates a break per strategy. A setup whose record leans on outliers is the
one most likely to "decay" — which is selection, not a change-point (keep separate from Explorer B59).
**S15. Lopez de Prado, Advances in Financial ML ch. 17 (structural-break CUSUM tests, SADF), ch. 2 (CUSUM event
filter). [not verified — third-party summaries]** These run on prices / forecast errors, not on a strategy's P/L: no recipe here.
**S16. MQL5 articles on trade-level CUSUM monitoring. [search snippets only, not verified]** Worth keeping: fix the
horizon in advance and set the threshold for the whole horizon; ~15 trades cannot separate no-edge from healthy.

## 4. Pitfalls (what each source says about fat-tailed, day-clustered P/L)
1. **Delay vs false alarms (Lorden bound, S4).** delay >= 2 ln(gamma) / delta^2 sessions (Normal, delta in session-sd):
   | delta (sd per session) | gamma = 100 sessions | gamma = 250 sessions |
   |---|---|---|
   | 0.25 | 147 | 177 |
   | 0.50 | 37 | 44 |
   | 1.00 | 9 | 11 |
   A setup with day t = 2 over 40 sessions has an edge of ~0.32 sd per session, so "edge went to zero" is a
   0.3-sd shift: roughly 90 sessions at best. Only a turn to clearly negative (>= 0.75-1 sd) is catchable in 10-20
   sessions. This is arithmetic, not a Live result; it sets what "earlier than rolling averages" can mean.
2. **Known pre-change mean (S1, S4, S6).** CUSUM/SR assume mu0, sigma0 known. Estimating them on the same short
   record makes the false-alarm rate random per setup; and a pre-change mean taken from a setup SELECTED for a good
   start is biased up, so regression to the mean looks like decay. Self-starting charts fix the first, not the second.
3. **Heavy tails (S9, S10, S11).** Normal-theory thresholds under-state false alarms with fat tails; one extreme
   session can fire BOCPD. Remedies seen: winsorise (S11 uses 4 sd), Student-t predictive (S8), calibrate thresholds
   on resampled real data. None of the finance sources shows a false-alarm rate measured on fat-tailed P/L.
4. **Autocorrelation and day clustering (S12).** Positive serial correlation raises false alarms and deepens
   drawdowns; trades inside a session are not independent, so the unit must be the per-session mean R, and shared
   market days hit many setups at once (KQ-02: shared-day t). Calibrate with whole-session / block resampling.
5. **Wrong post-change size (S3, S4).** k (or delta) tunes the detector to one shift size; mis-set it and delay
   grows. Keep the grid tiny; SR helps only for small shifts.
6. **Many streams (Dandapanthula & Ramdas 2025, "Multiple testing in multi-stream sequential change detection",
   arXiv 2501.04130 [abstract read]; Chen, Zhang, Poor 2020 IEEE TSP [not verified]).** Any procedure with a finite
   ARL has worst-case FDR and FWER of 1 — monitored long enough, every stream alarms. So report expected false
   alarms per horizon (N setups x per-horizon false-alarm probability), not "FDR-controlled"; their fix (e-detectors
   + e-BH, "error over patience") is beyond this run.
7. **Variance change mistaken for mean change (S7).** NIG-BOCPD alarms on volatility shifts too. The 2026-12-02 ARENA
   change (1R halved, -2R per-setup stop everywhere) changes the R distribution of every setup on one known date:
   it must be a labelled control date, never counted as detected decay (KQ-21 owns known-date pooling).
8. **Two-sidedness.** BOCPD and "both"-mode PH also fire on improvement; decay needs a downward condition.

## 5. Recipes to pre-register
Stream for every detector: x_t = the setup's per-session mean R on its active sessions (Live, LR8 costs; optionally
market-adjusted), winsorised at +/- 4 robust sd; z_t = (x_t - mu0) / sigma0. No alarm is allowed before 15 active
sessions AND 30 trades (rule 26); output is a monitoring flag only, never a kill or a filter.

- **D0 rolling baseline (the thing to beat).** m_t(w) = mean of the last w values of z; alarm when
  sqrt(w) * m_t(w) <= -c. Grid: w in {5, 10, 20}. Optional second baseline: drawdown of cumulative z >= c (S12/S13).
- **D1 one-sided downward CUSUM (S1/S3).** S_t = max(0, S_{t-1} - z_t - k), S_0 = 0, alarm at S_t >= h.
  Grid: k in {0.25, 0.5} (targets a 0.5 / 1.0 sd drop). mu0, sigma0 from a fixed warm-up of the first n0 sessions
  (n0 in {10, 15}) — or the self-starting form: D1s uses U_{n+1} of S6 in place of z (no mu0 / sigma0, start n = 3).
- **D2 Page-Hinkley, downward (S2).** m_t = m_{t-1} + (x_t - xbar_t) + delta*s_t, M_t = max m, alarm when
  M_t - m_t > lambda*s_t (s_t = running sd, alpha = 1, i.e. no forgetting). Grid: delta in {0.25, 0.5}.
- **D3 Shiryaev-Roberts (S3).** Lambda_t = exp(-delta*z_t - delta^2/2); R_t = (1 + R_{t-1}) * Lambda_t, R_0 = 0;
  alarm at R_t >= A. Grid: delta in {0.5, 1.0} (same shifts as D1, so D1 vs D3 is a like-for-like pair).
- **D4 BOCPD, NIG / Student-t (S7/S8).** Recursion of S7 with constant hazard H = 1/lambda and the S8 updates on z_t;
  prior mu 0, kappa 1, alpha 1, beta 1 (fixed, not tuned). Alarm (ours, not the paper's): P(r_t < L | z_1:t) > p AND
  the posterior mean of the most probable short run is below the mean of the data before it. Grid: lambda in
  {20, 60}, L in {5, 10}; p is the calibrated threshold.
- Count: D0 3 + D1 2 (x warm-up 2, + 2 self-starting) + D2 2 + D3 2 + D4 4 = about 17 configurations, each with ONE
  free threshold (c, h, lambda, A, p) set only by the calibration below. Report all of them.

**Fair-comparison principle.** Never compare detectors at their textbook thresholds. (1) Fix the monitoring horizon
H in sessions in advance (records are short, so use P(false alarm within H), not asymptotic ARL). (2) Build
no-change worlds from Live data that keep fat tails and day clustering: whole-session permutation / block bootstrap
of each setup's standardised stream, same calendar days shared across setups. (3) For each configuration pick its
single threshold so the false-alarm probability within H is the same alpha for all (e.g. 10%; also 5% and 20% as
fixed alternates). (4) Only then compare, on planted drops of known size and date (0.5 / 1.0 sd, and a drop to
below zero) and by date-ordered walk-forward on real records: detection probability within H, conditional delay
(median and 90th pct), and how often a detector beats D0 at the same alpha. (5) Thresholds are calibrated on the
earlier dates only and applied forward. (6) With N setups monitored report the expected number of false alarms
(N x alpha) beside the alarms found; an alarm cluster on 2026-12-02 or another ledger date is a rulebook change.
A detector "wins" only if it is earlier than D0 at matched false alarms; "no lift over a 10-session rolling mean"
is a valid, likely result given the Lorden arithmetic above.
