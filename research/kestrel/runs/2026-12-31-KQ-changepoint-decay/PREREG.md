Educational only — not financial advice

# KQ-07 PREREG — change-point detection for setup decay (fixed before any score)

Run 2026-12-31 KQ, lane Q. Written from CONTEXT.md, SOURCES.md, BUILD.md and the panel's column list only. No
detector, rolling rule or forward split has been computed; 0 configurations scored. The only numbers computed for
this file are population counts by date (section 2). This study measures a MONITORING TOOL. It is report-only: no
alarm is a verdict on a setup, and nothing here changes a rule, an exit, a filter or a lineup.

## 0. In plain words (limits first)
- A setup's per-session mean R has a within-setup sd of about 0.62R (BUILD). With the KQ-06 formula
  (`detectable_edge` = 2.8 x sd / sqrt(sessions), 80% power, two-sided 5%) a drop must be **0.39R to show in 20
  sessions, 0.32R in 30, 0.26R in 45**. A −0.10R step needs **302 sessions**, −0.20R 76, −0.40R 19, −0.60R 9.
  The record is 60 sessions. So: **no method can date a −0.10R or −0.20R drop on one setup here**; the fair place
  to compare methods is a −0.40R to −0.60R drop. "No lift over a rolling mean" is a likely and valid result.
- The real-record test (Block R) will be thin: at the registered false-alarm rate only **about 1 chance alarm per
  detector** is expected in the HOLDOUT (267 monitored setup-sessions x 0.35%). Its bar needs >= 8 alarms; fewer is
  called INFRA, not FAIL (section 6). **Bar (b) is expected to read INFRA; PASS is not a realistic outcome of this run.**
- Block S calibrates and scores on the SAME 40 pre-ARENA sessions (fresh draws, same days). It answers "which tool is
  faster on a planted drop in this noise", not "what will the false-alarm rate be next month"; two registered checks
  (dominant session out; early-half thresholds on late-half days) say how far that carries (section 3).
- ARENA (2026-12-02) cuts the window 40 / 20 sessions. It is a known date, handled by rule (section 2), never "decay".

## 1. Question and mechanism
**Question.** On past Live records, does an online change-point detector (CUSUM / Page-Hinkley / Shiryaev-Roberts /
BOCPD) mark the session a setup's edge stopped EARLIER than rolling averages and the existing rule shapes, at the
SAME false-alarm rate — and does a mark on a real record mean anything for the sessions that follow?
**Mechanism.** An edge that dies shows up as a sustained drop in a setup's per-session mean R. A sequential test
adds up small daily shortfalls against the setup's own earlier level and should cross its line sooner than a fixed
look-back average that has to wait for the bad sessions to fill its window, at the same false-alarm rate.
**Stated expectation (SOURCES S4 Lorden bound, S10):** an advantage of at most a few sessions, only for drops
>= 0.5 sd (>= 0.3R); nothing at −0.10R.

## 2. Data, unit, series, known dates
**Source: Live only** (paper run 1 closed lots, 10 journals), R after costs on ONE LR8 basis, identical signals
once, 2026-10-06..2026-12-30, 60 sessions (`session_idx` 0..59). Loader `code/kq07_load.py` (hash-checked); no
other data. Never Shadow, Session replay or 2-year data. The locked block is not touched.

**Unit = setup x ACTIVE session** (>= 1 closed lot), in date order, index t = 1, 2, .. over the series' active
sessions. Idle / benched sessions are skipped (they are not zero-R sessions); gaps are never read as a signal.
**Statistic x_t = per-session mean R after LR8 costs (`mean_r`), unweighted by lots** (the unit of day t in every MCF
rule). The lot count n_t travels with x_t. No lot-level test anywhere.

| Series | Definition | Role |
|---|---|---|
| **X1** raw | x_t = `mean_r` | PRIMARY in every bar |
| **X2** same-side net | x_t minus the equal-weight mean of `mean_r` over the OTHER arena series active that date with the same `side` and a different `copy_of`. If side = both or fewer than 5 such series: all other arena series with a different `copy_of`. If fewer than 3: subtract 0 and flag `net_thin` | secondary: takes out the tide and the common 12-02 step |
| **X3** market-adjusted | `mean_r_madj` (KQ-09) | descriptive, family primaries + ROLLZ10 only, real record only |

**Population.** PRIMARY = arena series (setup id, arena lots only; `load_setup_day()`). A series that moves to the
Graveyard stops there (resumes if it returns). Copies (-FD / -WB) are their own series, never chained to a parent.
Graveyard series are run with the family primaries only, real record only, in a separate labelled table, in no bar.
**Reps floor (rule 26):** a detector may alarm on a series only from its 16th active session AND once cumulative
lots >= 30. Sessions 1-15 are warm-up. Counts (descriptive): arena series at the floor inside DEV: 42; by
12-04: 45; by 12-23: 75; whole window: 80. Graveyard: 21 / 22 / 25 / 26.
**Monitored** setup-session = the series' active session t >= 16 with cumulative lots through t >= 30 (the same rule in
Block S worlds, where lots travel with the drawn day). Arena monitored setup-sessions (counts only): DEV 333 on 40
series; ARENA band 48 on 26; **HOLDOUT fire dates 267 on 50 series** (15-26 per date); after 12-23: 54.
**Survivors (stated limit).** The 42 DEV series are the setups that stayed in the arena for >= 15 active sessions
before 12-02; EXIT100 (11-19), FOOTRACE-EXIT (11-20) and the Friday reviews had already moved the worst records to
the Graveyard, where the arena series stops. So (i) the Block S noise is survivors' noise, and (ii) the real record
cannot show "earlier than the live rule" (the live rule already cut those series): only Block S speaks to earliness.

**Date split (walk-forward by date only).**
| Part | Sessions | Use |
|---|---|---|
| DEV | idx 0..39, 10-06..12-01 (all before ARENA) | noise for Block S worlds; thresholds; R-DEV (exploratory) |
| PURGE = ARENA band | idx 40..42, 12-02 / 12-03 / 12-04 | detectors keep updating; alarms here are labelled `band=ARENA` and are in no bar; no forward window from DEV reaches past idx 39 |
| HOLDOUT | fire dates idx 43..55 (12-07..12-23), forward windows to idx 59 (12-30) | scored ONCE (section 5) |

**Known dates (pre-fixed handling; this does not answer KQ-21).**
1. **ARENA 12-02** (1R halved to 0.125% of equity, −2R per-setup stop on closed R everywhere outside the Graveyard,
   cost filter 0.15R, account moves; halt change 12-03). Detectors run through it WITHOUT reset on X1 (what a live
   monitor would have seen). Band alarms are reported apart. Every HOLDOUT figure carries "after ARENA; reference
   level estimated before ARENA" and the X2 result next to it. No statement is made on how a record should be read
   across 12-02.
2. **Config changed under the same id** (`cfg_change` = 1): no reset; an alarm within 3 active sessions after it is
   flagged `near_cfg`; the Block R statistic is also shown without those alarms.
3. **Other ledger days** (11-12, 11-17, 11-19, 11-20, 11-23 ..): a table of alarms per calendar date with
   `ledger_entries_effective` beside it; share of alarms on 11-25, 10-15, 11-23 and within ±1 session of 11-12 /
   11-17 / 11-19. Rule changes before DEV's end named with every DEV figure: per-setup −2R latch in testing 10-20 /
   off 10-23, cost filter 10-30, LR8 booked 11-12 (panel re-costed, no step), half-size lots 11-17, EXIT100 11-19,
   FOOTRACE-EXIT 11-20, burst brake 11-23.
4. Half-days (11-27, 12-24), thin sessions (10-06..10-09, 12-21..12-30) and outlier lots are kept as booked and flagged.

## 3. BLOCK S — synthetic calibration (the core tool test; DEV noise only)
**Series used:** the arena series with >= 15 active sessions and >= 30 lots inside DEV (expected 42; < 30 = INFRA).
Each has a pool of DEV rows (date, x, n_lots) for X1 and for X2.

**World w (deterministic, so three independent codes build identical worlds):**
`d = numpy.random.default_rng(70700000 + w).integers(0, 40, size=600)` is ONE sequence of DEV session indices,
shared by every series in world w (a redrawn day hits all setups together, as in Live). Series i's stream is its
row on each drawn day on which it was active, in draw order, cut at the first 60 values (t = 1..60).
**Centring:** x' = x − (series i's DEV mean) + e0, sum R' = x' x n_lots. PRIMARY **e0 = +0.10R** (a setup with a
constant edge = the no-change world). Sensitivity, thresholds unchanged: e0 = 0 and e0 = −0.10 (false-alarm rate
only; level rules are expected to rise, change rules not).
| World set | w | Use |
|---|---|---|
| CAL | 0..1999 | set each configuration's ONE threshold |
| CONFIRM | 2000..3999 | re-measure the false-alarm rate with the threshold fixed |
| SELECT | 4000..5999 | planted worlds: pick the best baseline and the best outside configuration |
| EVAL | 6000..7999 | planted worlds: score the picked pair ONCE |

**False-alarm rate (FAR), estimator:** share of (series, world) pairs with >= 1 alarm in monitored sessions
t = 16..45 of a no-change world, each series weighted equally = "per setup per 30 active sessions".
**Matched rate:** alpha = **10%** (primary); 5% and 20% are registered alternates (tables only, no bar).
**Threshold of a configuration** = `numpy.quantile(M, 1 − alpha, method="higher")` where M = the per-(series, world)
maximum of its alarm statistic over t = 16..45 on CAL; alarm = statistic >= threshold. X1 and X2 are calibrated
separately. A configuration whose CONFIRM rate cannot be brought into the band (e.g. side conditions rarely
true) is "not matchable": reported, left out of matched comparisons. Also reported: per-series FAR p10 / p50 / p90.
**Even-ness (eligibility for "best" in bar (a)):** a pooled 10% can hide a rule that fires on nearly every world of a
few series and never on the rest (likely for B-CUM, which is in R units). A configuration whose per-series CONFIRM
rate has **p90 > 25%** is "uneven": reported, not eligible to be picked in bar (a).
An alarm needs the lot floor too (cumulative lots >= 30); the window t = 16..45 is the same for every series.

**What CONFIRM does and does not show.** CAL, CONFIRM, SELECT and EVAL are fresh draws of the SAME 40 sessions and 42
series, so CONFIRM landing in the band is close to automatic and the interval over series does not cover "a different
40 days". Two registered checks, thresholds unchanged, alpha 10%, X1, all 20 configurations (operating points, not
new configurations):
1. **Dominant session out.** Worlds 2000..3999 (rate) and 6000..7999 (planted −0.40R, tau 26) rebuilt with every draw
   of idx 36 (11-25, which carries most of the pooled lot-R variance, CONTEXT 2b) skipped; and again with idx 36, 7
   (10-15) and 34 (11-23) skipped. Report each configuration's rate and RMD20, and Delta for the picked pair
   (`Delta_no1125`, `Delta_no3`). Section 6 uses `Delta_no1125`.
2. **Date transfer of the false-alarm rate.** EARLY = idx 0..19 (10-06..11-02), LATE = idx 20..39 (11-03..12-01).
   Series = those of the 42 with >= 6 active sessions in EACH half (34 expected; streams are redraws of as few as 6
   values, which is said next to the result). EARLY worlds `default_rng(70750000 + w).integers(0, 20, size=600)`,
   LATE worlds `default_rng(70760000 + w).integers(20, 40, size=600)`, w = 0..999, each centred on the series' mean in
   that half + e0. Threshold = the 90% quantile on EARLY worlds; **transfer rate = the false-alarm rate of that
   threshold on LATE worlds** (and the reverse, LATE -> EARLY, for symmetry). LATE spans the 11-12 / 11-17 / 11-19 /
   11-20 / 11-23 rule changes, named with the figure. Section 6 uses the transfer rates of the picked pair.

**Planted worlds** (SELECT, EVAL; applied to x' and sum R' from active session tau on):
| Plant | Size (R per lot, added to every session from tau) | tau |
|---|---|---|
| step | −0.05, −0.10, −0.20, **−0.40 (primary)**, −0.60 | 26 (10 clean monitored sessions first) |
| step, late | −0.40 | 36 |
| slow ramp | 0 at tau−1 falling linearly to −0.40 at tau+9, then flat | 26 |
With e0 = +0.10 the −0.10 step is "edge to zero", −0.40 is "edge to −0.30". Past cases in CONTEXT 2a fell 0.25-0.60R.
The pair in bar (a) is picked ONCE, on the −0.40R step at tau = 26 in SELECT worlds, and the same pair is scored on
every other plant (no re-picking per plant; ties go to the configuration id that sorts first).
**Detection estimators** (worlds with an alarm in 16..tau−1 are dropped for that configuration and counted):
delay = first alarm session − tau + 1; **RMD20** = mean of min(delay, 20), no alarm by tau+19 counts 20 (PRIMARY);
PD10 / PD20 = share detected within 10 / 20 sessions; censored median delay. Per series first, then the equal-weight
mean over series. Differences between two configurations: mean over series of the per-series difference, 95%
interval by resampling SERIES 2,000 times (`default_rng(70901)`).
All detectors read every active session in Block S (the live rules read on Fridays only: this favours the baselines).

## 4. Detectors — 20 configurations, one free threshold each
**Shared inputs (no look-ahead).** w_t = x_t clipped to median ± 4 x max(1.4826 x MAD, 0.10) of x_1..x_{t−1}
(no clip for t <= 8). Frozen reference: mu0, s0 = mean and sd (ddof 1, floor 0.10) of w_1..w_15; z_t = (w_t − mu0) / s0
(defined for all t; no alarm is possible before t = 16). Self-starting score (SOURCES S6), t >= 4: m, s = mean, sd of
w_1..w_{t−1} (floor 0.10); u_t = Phi^{-1}( F_t,df=t−2( sqrt((t−1)/t) x (w_t − m)/s ) ). Every accumulator is 0 at
t = 15 and runs from t = 16. Larger statistic = more alarm. B-CUM and B-FOOT use raw x and sum R (the live shapes).

| Family (analyst) | Config id | Statistic at session t | Fixed parameters |
|---|---|---|---|
| Baselines (C) | B-ROLL5 / 10 / 20 | −sqrt(K) x mean(w_{t−K+1..t}) / sd(w_1..w_t); t >= max(16, K). Level rule "rolling-K mean <= −c sd/sqrt(K)"; live shape is c = 0 | K = 5, **10**, 20 |
| | B-ROLLZ5 / 10 / 20 | −sqrt(K) x mean(z_{t−K+1..t}); t >= max(16, K). Rolling mean against the setup's own early level (SOURCES D0) | K = 5, **10 (anchor)**, 20 |
| | B-CUM | −sum of sum R over sessions 16..t (the "−10R since admission" shape; R units) | — |
| | B-FOOT | −day t of x_1..x_t (`robust.day_t` formula) if avg R per lot <= 0 AND avg R w/o best day <= 0, else −inf (FOOTRACE-EXIT shape; live c = 1.5) | — |
| CUSUM / PH (A) | A-CUS-S-k025 / k050 | C_t = max(0, C_{t−1} − u_t − k), self-starting | k = **0.25**, 0.50 |
| | A-CUS-F-k025 / k050 | S_t = max(0, S_{t−1} − z_t − k), frozen reference | k = 0.25, 0.50 |
| | A-PH-d025 / d050 | xbar_t, s_t = running mean, sd of w_1..w_t; m_t = m_{t−1} + (w_t − xbar_t) + d x s_t; statistic (max_{15<=j<=t} m_j − m_t) / s_t | d = 0.25, 0.50 |
| BOCPD / SR (B) | B-BOC-l20-L5, l20-L10, l60-L5, l60-L10 | Adams-MacKay recursion (SOURCES S7) on z_1..z_t, constant hazard 1/lambda, Normal-inverse-gamma prior mu 0, kappa 1, alpha 1, beta 1, Student-t predictive (S8). r = number of latest sessions in the current run. Statistic = P(r_t < L given z_1..t) if DOWN else 0; r* = most probable r in 1..L−1; DOWN = mean(z of the last r* sessions) < mean(z before them) | lambda 20, **60**; L 5, **10** |
| | B-SR-d05 / d10 | log R_t, R_t = (1 + R_{t−1}) x exp(−d z_t − d²/2), R_15 = 0 | d = 0.5, 1.0 |

Bold = the family primary: **A-CUS-S-k025**, **B-BOC-l60-L10**, **B-ROLL10** (level) with **B-ROLLZ10** as the
anchor every analyst also codes. Count: baselines 8 + CUSUM / PH 6 + BOCPD / SR 6 = **20 configurations**.
**Scored runs:** 20 x {X1, X2} = 40, + X3 for 4 configurations = 44, + 3 as-is rule points (B-ROLL10 at c = 0,
B-CUM at 10R, B-FOOT at 1.5: their natural FAR at e0 = +0.10 / 0 / −0.10, and the two outside primaries
re-thresholded to each natural FAR for an RMD20 comparison at −0.40R; "not matchable" if that FAR is < 1% or > 50%)
= **47**. Three alpha levels and the plant table are operating points of these runs, not new configurations. Nothing
else may be added; anything added after this file is labelled POST HOC and can enter no bar.
**Exact count, to be quoted in every summary:** **20 configurations; 47 scored runs; 146 calibrated thresholds**
(20 x {X1, X2} x 3 alpha levels = 120, + 6 re-thresholds of the two outside primaries to the 3 as-is rates, + 20
EARLY-half thresholds for the transfer check; the reverse transfer adds 20 more, shown as "+20 reverse"). On the real
HOLDOUT only **4 configurations** get a forward statistic (section 5): 4 x {X1, X2, X3} = 12 G values, 2 of them in
bar (b).

## 5. BLOCK R — real records, walk-forward ("does an alarm mean anything")
**Running a detector on a real series.** Its own arena active sessions in date order, section-4 inputs, thresholds
from Block S (X1 / X2; X3 uses the X1 threshold), alpha = 10% (alternate 20%: exploratory table only). State is never
reset. **Alarm onset** = a monitored session where the statistic is >= threshold and was below it (or not yet
monitored) at the series' previous active session. Only onsets are alarms. Uses data up to that session only.
**One alarm per forward window:** after an onset of a configuration on a series, further onsets of that
configuration on that series within the next 10 calendar sessions are listed (`repeat` = 1) but are not alarms for G,
for the alarm count of bar (b) or for the controls rule (a re-crossing would count the same forward sessions twice).
**Reference era of an alarm (`ref_era`):** `pre` = the series' sessions 1..15 all before 12-02, `straddle`, `post`.
Of the 50 series monitored on HOLDOUT fire dates, 23 are `pre`, 26 `straddle`, 1 `post`: nearly every HOLDOUT alarm
compares ARENA-era sessions with a level set partly or wholly under the old rulebook. An onset at idx 43..45 on a
series that was active in the band is also flagged `carry` = 1 (a sum that built up over the rule change). G is
shown for all alarms, without `carry`, and by `ref_era`.
**Forward outcome F** of a setup at fire date d: mean of its per-session mean R (X1 `mean_r`, any pool —
`load_setup_day(pool="all", join_pools=True)` — so a later move to the Graveyard does not hide the outcome; the
Graveyard share of forward sessions is reported) over its active sessions in the next **H = 10 calendar sessions**
(cut at idx 59 in HOLDOUT, at idx 39 in DEV), needing >= 3 active sessions.
**Controls** for a fired setup: arena series at the reps floor at d, different `copy_of`, same `side` (any side if
fewer than 3 candidates), no onset of that configuration in the 10 calendar sessions up to d, with a valid F. Take
the 3 nearest (>= 1 needed) by |past avg R_i − past avg R_j| / 0.14 + |ln(active sessions_i / active sessions_j)| / 0.5,
past avg R = mean of `mean_r` over the series' active sessions through d.
**Statistic G** = mean over FIRE DATES of the date's mean of (F fired − mean F of its controls), in R. Negative =
fired setups did worse than look-alikes afterwards. Reported with it: alarms, fire dates, the day-clustered t of the
per-date gaps, G on X2 forward outcomes, G without `near_cfg` alarms, alarms per date.
**Alarms with no forward outcome** (fewer than 3 active sessions ahead, or no control) are counted by reason: retired
/ switched off, moved to the Graveyard and idle there, idle in the arena, window cut by 12-30. They are in no G. If
the setups dropped are the ones the Friday review retired, G is biased TOWARDS zero, and the write-up says so.
Counts only: 202 of the 267 monitored HOLDOUT setup-sessions have >= 3 active sessions ahead (93% of those on 12-07,
41% on 12-23: the year-end stretch is thin).
**Null = placebo worlds (primary p).** Under "no change inside the window" the order of sessions carries no
information. HOLDOUT: history through idx 42 kept as is; the 17 calendar days idx 43..59 are permuted as WHOLE days
(all setups together): `perm = numpy.random.default_rng(70800000 + p).permutation(17)`, position k takes the data of
idx 43 + perm[k], p = 1..1000. Detectors, onsets, controls and G are recomputed in each world (a world with no alarm
has G = 0). **Placebo p = (1 + count of worlds with G <= the real G) / 1001**, one-sided.
What this null keeps: whole days move together (shared-day dependence intact); every real day, including the worst,
is in every world; each series' history and detector state through 12-04 are untouched, so a setup that the ARENA
rulebook itself moved to a new level fires, and has a poor forward stretch, in the placebo worlds too. A persistent
12-02 step therefore cannot make p small: p is small only if the TIMING of alarms inside 12-07..12-23 carries
information. Also reported from the placebo worlds: mean and 5%-95% range of the alarm count per configuration (the
chance alarm count in ARENA-era noise, which the pre-ARENA thresholds need not hold to 10%).
**R-DEV (exploratory, IN-SAMPLE, labelled, scored before HOLDOUT, changes nothing):** the thresholds were set on
redraws of these same sessions and the worst records were being moved out during them. Same statistic, fire dates idx <= 34,
windows cut at idx 39, null from `default_rng(70850000 + p).permutation(40)` over idx 0..39, p = 1..500; shown with
and without session 11-25. It spans the DEV rule changes of section 2.
**Scored once.** `results/thresholds_<analyst>.csv` are committed before any detector runs on idx >= 40. Each alarm
file is scored on HOLDOUT once by `code/forward_test.py` (analyst C's, unchanged afterwards). No re-run with another
H, matching rule or alpha.
**Which configurations get a forward statistic.** G and its placebo p are computed on HOLDOUT (and on R-DEV) for
FOUR configurations only: A-CUS-S-k025, B-BOC-l60-L10 (the two in bar (b)), B-ROLL10 and B-ROLLZ10 (the comparison:
does a change alarm say more than a rolling one), on X1, X2 and X3. For the other 16 the real-record alarms are
listed and tabled by date (count, ledger entries, `ref_era`, `carry`) with NO forward statistic: about 1 chance alarm
each cannot carry a G, and 20 forward tests on 13 fire dates would be a search. B-CUM and B-FOOT thresholds are in R
and in day-t units set before the −2R per-setup stop (12-02): their HOLDOUT alarm counts are shown as "threshold from
the old rulebook".
**Arithmetic of what to expect (the minimum detectable effect of bar (b)):** 10% per 30 sessions is about 0.35% per
monitored setup-session; the HOLDOUT has **267** monitored arena setup-sessions (202 with a usable forward window),
so about **0.9 chance onsets per configuration, 0.7 with a forward outcome**. Reaching 8 alarms by chance has
probability below 1 in 100,000: bar (b) can be met only if alarms come about 9 times as often as chance. With A
independent alarms the minimum detectable gap (80% power, one-sided 2.5%) is about 2.8 x 0.29 / sqrt(A): **0.29R at
A = 8, 0.21R at 15, 0.15R at 30; a true gap of −0.10R needs about 66 alarms** (0.29 = sd of one fired-minus-controls
gap for about 5 forward sessions and 3 controls; alarms sharing a date are worth less than this). At the HOLDOUT's
rate of about 20 monitored setup-sessions per session, 8 chance-level alarms need about 2,300 monitored
setup-sessions = **about 110 more sessions**, 66 alarms about 900 sessions. This block cannot confirm a small gap.

## 6. Pass bars (every bar names its estimator)
**(a) Speed at a matched false-alarm rate — Block S.** Estimator: **Delta = RMD20(best baseline) − RMD20(best
outside configuration)**, X1, alpha 10%, e0 = +0.10R, step −0.40R at tau = 26, EVAL worlds, mean over series of
per-series differences, 95% interval over series. "Best" = lowest RMD20 on SELECT worlds among matchable
configurations (8 baselines; 12 outside) that are not "uneven" (section 3). Both must show a CONFIRM false-alarm
rate of **7-13%**. Named robustness terms: `Delta_no1125` (same estimator, session 11-25 out of the worlds) and the
pair's **transfer rates** (EARLY-half thresholds on LATE-half days, section 3).
Minimum detectable effect of (b), stated in the bar: **0.29R at 8 alarms**; about 1 chance alarm is expected.
**(b) Alarms mean something — Block R HOLDOUT.** Estimator: **G** (section 5), X1, alpha 10%, fire dates
12-07..12-23, for the two outside primaries A-CUS-S-k025 and B-BOC-l60-L10; placebo p as defined; Bonferroni over 2.

| | (a) Block S | (b) Block R HOLDOUT |
|---|---|---|
| pass | Delta >= 2.0 sessions AND interval lower end > 0 AND `Delta_no1125` >= 1.0 AND both transfer rates within 4-20% and within a factor 2 of each other (if either robustness term fails: partial) | for >= 1 outside primary: >= 8 alarms (onsets with a forward outcome, `repeat` = 0) on >= 4 fire dates AND G <= −0.10R AND placebo p <= 0.025 AND day-clustered t < 0 AND G without `carry` alarms < 0 |
| partial | 1.0 <= Delta < 2.0 with lower end > 0; or Delta >= 2.0 only at −0.60R or the ramp | G < 0 with p <= 0.20, any alarm count >= 4 |
| fail | Delta < 1.0 or interval includes 0, at −0.40R AND at −0.60R | >= 8 alarms and (G > −0.03R or p > 0.20) |
| infra | CONFIRM rate outside 7-13% for either picked configuration; analysts' worlds or anchor disagree | fewer than 8 alarms or fewer than 4 fire dates for both primaries (and not "partial") |

| Verdict | Rule |
|---|---|
| **PASS** | (a) pass AND (b) pass |
| **PROMISING** | (a) pass with (b) partial or infra; or (a) partial with (b) pass / partial / infra |
| **FAIL** | (a) fail (whatever (b) says: "not earlier than rolling averages"); or (a) pass / partial with (b) fail ("earlier on planted drops, alarms not informative on Live") |
| **INFRA** | (a) infra; fewer than 30 DEV series; a panel hash mismatch; thresholds not committed before idx >= 40 was run |

**Power wording that must appear in the result (KQ-06 formula, sd 0.62R):** single-setup minimum detectable drop
0.39R at 20 sessions / 0.32R at 30 / 0.26R at 45; −0.10R needs 302 sessions. The −0.05 / −0.10 / −0.20R plants are
reported as "below what this record length can show for any method" — never as a detector's failure and never as
evidence that small decay is absent. If (b) is infra the write-up says how many more sessions it needs.
R-DEV, X2, X3, the alternates and the 18 non-primary configurations can support or weaken a verdict in words; they
cannot produce PASS.
**Wording of any (a) pass or partial:** "faster by Delta active sessions on a planted −0.40R drop in redrawn
pre-ARENA sessions of 42 surviving setups, at a matched 10% false-alarm rate per 30 active sessions" — never "detects
decay earlier" without those words. 2 active sessions are about 3.4 calendar sessions for these setups (active on a
median 58% of sessions).

## 7. Multiple testing
- 20 configurations, 47 scored runs (section 4); all are reported, with the count, in every summary.
- (a): one comparison, picked on SELECT and scored on EVAL (fresh worlds), so no correction; the picked ids are
  written to `results/select.csv` before EVAL is read.
- (b): 2 primaries, Bonferroni p <= 0.025 each. B-ROLL10 and B-ROLLZ10 get G and p as a comparison only. The other
  16 configurations get NO forward statistic on the real record (section 5), so there is no 20-way search to correct;
  any "lift" sentence about a non-primary still needs day-clustered |t| >= sqrt(2 ln 20) = 2.45 (rule 33). R-DEV and
  X2 / X3 are never corrected into a bar.
- Calibrated thresholds: 146 (+20 reverse), section 4. Quote "20 configurations, 47 scored runs, 146 thresholds".
- Many setups are monitored at once: report expected chance alarms (monitored setup-sessions x 0.35%) beside the
  alarms found. No FDR claim (SOURCES pitfall 6).

## 8. Analyst split, shared formats, seeds
Three analysts work independently; each writes its own code under `code/analyst_<a|b|c>/` and re-implements the world
builder and the false-alarm calibration for its OWN detectors. Scratch `/tmp/kq07/<analyst>/`.
| Analyst | Detectors | Also |
|---|---|---|
| **A** | 6 CUSUM / Page-Hinkley | shared engine check: writes `results/world_check.csv` (the 5 alphabetically first DEV series x worlds 0..4, X1 before centring: t = 1..5 values and the sum of t = 1..60) |
| **B** | 4 BOCPD + 2 Shiryaev-Roberts | — |
| **C** | 8 baselines + 3 as-is points | `code/forward_test.py` (Block R statistic, controls, placebo p) for every alarm file |
- **Series and worlds, exactly** (run from the worktree root; `PYTHONDONTWRITEBYTECODE=1` or leave `__pycache__`,
  which is git-ignored):
  ```
  import sys; sys.path.insert(0, "research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code")
  from kq07_load import load_setup_day
  P = load_setup_day()                                  # arena, active sessions, 3,532 rows
  D = P[P.session_idx <= 39]
  g = D.groupby("series").agg(a=("date", "size"), l=("n_lots", "sum"))
  dev = sorted(g[(g.a >= 15) & (g.l >= 30)].index)      # 42 series; first = 'CWT05-flush-m05-v3-long'
  ```
  A drawn value k is `session_idx` k. Series i's stream = for each draw in order, its DEV row of that session if it has
  one (else skip), first 60 kept; columns carried: x (`mean_r` or X2), `n_lots`, `sum_r`. X2 is computed ONCE on the
  real panel from all arena rows of that date (not only the 42) and travels with the day. "Skip idx 36" worlds use the
  same draw sequence with those draws removed. Transfer series: the `dev` series with >= 6 rows in idx 0..19 and >= 6
  in idx 20..39 (34 expected).
- **Anchor:** all three code B-ROLLZ10 on X1 and report its CAL threshold and CONFIRM rate. Agreement needed:
  world-check values to 1e-9, threshold within 1%, rate within 0.5 points; otherwise INFRA until the difference is
  found. Analysts do not read each other's code before their own numbers are written.
- **Order:** CAL -> CONFIRM -> thresholds file -> SELECT -> EVAL tables -> R-DEV -> HOLDOUT alarms. A and B compute NO
  forward statistic. C scores A's and B's alarm files with `forward_test.py` if they exist when C runs; any file
  not yet there is scored by the integration stage with the same script, unchanged, once.
- **Files (results/, each < 5 MB):**
  - `alarms_<analyst>.csv` — real record (world 0), all onsets from each series' start: `detector, config, setup,
    fire_session, stat` plus `series_type` (X1 / X2 / X3), `pool`, `fire_idx`, `threshold`, `alpha`,
    `n_active_at_fire`, `n_lots_at_fire`, `band` (DEV / ARENA / HOLDOUT / TAIL for idx > 55), `near_cfg`,
    `repeat`, `ref_era` (pre / straddle / post), `carry`.
  - Placebo onsets (same columns + `world`, `block`) are scratch, not git:
    `/tmp/kq07/alarms/perm_<analyst>.parquet`; only onsets with idx >= 43 (HOLDOUT worlds) or all (R-DEV worlds).
  - `thresholds_<analyst>.csv`: `series_type, detector, config, alpha, threshold, far_cal, far_confirm, far_p10,
    far_p50, far_p90, far_e0_0, far_e0_m010, matchable, uneven`.
  - `robust_<analyst>.csv` (X1, alpha 10%, each of the analyst's configurations): `config, far_no1125, far_no3,
    rmd20_no1125, rmd20_no3, n_transfer_series, thr_early, far_early_to_late, thr_late, far_late_to_early`; the
    per-series RMD20 of the no-11-25 worlds goes in `blockS_series_<analyst>.csv` with `world_set` = EVAL_no1125.
  - `blockS_<analyst>.csv`: `series_type, config, alpha, plant, tau, world_set, n_valid, pre_tau_alarm_share, rmd20,
    pd10, pd20, median_delay_cens`; `blockS_series_<analyst>.csv`: the same per series (for the paired interval).
  - `ANALYST_<A|B|C>.md`: failures first; every number labelled Live + LR8; the rule-change note; configurations counted.
- **Seeds:** worlds `70700000 + w`; HOLDOUT placebo `70800000 + p`; R-DEV placebo `70850000 + p`; series bootstrap
  `70901`. No other randomness.
- **Per-setup tables** (at most 10 setups per analyst, as examples of the tool's behaviour, labelled "not a verdict")
  show n, sessions, avg R, avg R w/o best day, best-day share, day-clustered t, avg R w/o top 2 days, the pool, and
  any `cfg_change` / ARENA note.

## 9. Out of scope and guardrails
- **Not answered here:** how much fading is selection or chance (Explorer B59; redrawn sessions are used ONLY as the
  no-change world); how to read a record across 12-02 or any regime-adjusted t (KQ-21); shared-day bootstrap grading
  and error bars for per-lot averages (KQ-19 / KQ-20); gates re-timed on market-adjusted R (KQ-12); constant planted
  edges (KQ-11, done).
- **No rule change:** no threshold, exit, retire, shrink or promotion change is proposed. At most a report-only
  column, in PROPOSALS.md, and only on PASS or PROMISING.
- **Rule 26:** no detector reads a series before 15 active sessions AND 30 lots (alarms from session 16); no
  early-kill verdict; no per-setup live filter, day-type switch or gate. An alarm is a mark on a chart.
- No setup is named as "decayed". A cluster of alarms on 12-02 or another ledger date is a rulebook change.
- Graveyard rows are data, labelled separately, in no bar. Idle sessions are never zero-R observations.
- Costs always in (LR8). Every number labelled Live. Alpaca / MarcoFlow are not needed and not called.
- Deviations: any departure from this file is listed first in the analyst note as POST HOC with its reason.

## 10. Design review changes (adversarial review, before any score; 0 configurations scored)
Checked and left as written: no look-ahead in the clip, the frozen reference or the self-starting score (each uses
sessions before t, or 1..15 with no alarm before 16); one shared day sequence per world keeps the shared-day
dependence and the dominant sessions (11-25 is 1 of the 40 drawable days, about 15 draws per 600); the HOLDOUT null
moves whole days; thresholds are fixed before idx >= 40; idle sessions are skipped and no arena session is benched
(all 42 benched setup-sessions are Graveyard); baselines include the live rule shapes and a frozen-reference rolling
mean, each with its own calibrated threshold, and the best of 8 is picked the same way as the best of 12.
Changed (counts by date only were computed for this; nothing scored):
1. **Block S is in-sample in days.** CAL / CONFIRM / SELECT / EVAL redraw the same 40 sessions, so CONFIRM is nearly
   automatic. Added the dominant-session-out worlds and an EARLY -> LATE date-transfer check of the false-alarm rate,
   and made them terms of bar (a) pass (sections 0, 3, 6).
2. **A pooled 10% could be met by firing on everything in a few series.** Added the "uneven" exclusion (per-series
   p90 > 25%) for the picked pair (section 3).
3. **The pair could have been re-picked per plant.** Now picked once at −0.40R / tau 26, with a tie rule (section 3).
4. **Bar (b) had no stated minimum detectable effect and its arithmetic was optimistic.** Counted the HOLDOUT: 267
   monitored setup-sessions (not 250-350), about 0.9 chance alarms per configuration, 0.29R detectable at 8 alarms,
   about 110 more sessions for 8 chance alarms (was "about 50"), 66 alarms for −0.10R. Written into sections 0, 5, 6.
5. **Twenty forward tests on 13 fire dates was a search.** Forward statistic on the real record now for 4
   configurations only; the other 16 are alarm lists. Benjamini-Hochberg step removed (sections 5, 7).
6. **A re-crossing counted the same forward sessions twice.** One alarm per series per 10 calendar sessions (section 5).
7. **ARENA carry-over.** A 3-session band does not empty a running sum. Added `ref_era` and `carry` labels (49 of 50
   monitored HOLDOUT series have a reference set partly or wholly before 12-02), a "G without carry < 0" term in bar
   (b), and the reason the placebo already blocks a persistent 12-02 step from producing a small p (section 5).
8. **Survivors and truncation.** Stated that the 42 DEV series are survivors, that the live rules had already cut the
   worst arena series (so "earlier than the live rule" can only be shown in Block S), and that alarms with no forward
   outcome are counted by reason with the direction of the bias (sections 2, 5).
9. **R-DEV** is now labelled in-sample (thresholds set on redraws of the same sessions).
10. **Count made exact:** 20 configurations, 47 scored runs, 146 calibrated thresholds (+20 reverse transfer), 12
    HOLDOUT forward statistics of which 2 are in a bar (sections 4, 7).
11. **Runnable split:** exact series-selection snippet for `code/kq07_load.py`, the stream rule, new columns and the
    `robust_<analyst>.csv` file (section 8). Required pass wording added (section 6).
Not changed: the −0.40R primary plant, the 10% rate, the 20 detector definitions, seeds, H = 10, the controls rule.
Lanes: nothing added touches B59 (no chance level of fading), KQ-21 (no regime-adjusted t; `ref_era` is a label) or
KQ-19 / KQ-20. Guardrail check: report-only, floor 15 active sessions and 30 lots on every alarm, no setup verdicts.
