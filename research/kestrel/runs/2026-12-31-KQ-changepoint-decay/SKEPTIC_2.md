Educational only — not financial advice

# KQ-07 SKEPTIC 2 — statistics and reproduction (tries to break the FAIL, either way)

Every number: **Live** (paper run 1 closed lots), R after **LR8** costs, arena setup x active session, X1. Block S =
redraws of the 40 pre-ARENA sessions (2026-10-06..12-01) of 42 surviving setups; rule changes inside that window, none
of them "decay": −2R latch in testing 10-20 / off 10-23, cost filter 10-30, LR8 booked 11-12, half-size lots 11-17,
EXIT100 11-19, FOOTRACE-EXIT 11-20, burst brake 11-23. HOLDOUT (12-07..12-23) is after ARENA 12-02 (1R halved, −2R
per-setup stop, cost filter 0.15R), reference levels from before it. Synthetic rows are labelled synthetic.
My code: `code/s2_core.py` (own detectors, written from PREREG only, nothing imported from a/b/c), `s2_blockS.py`,
`s2_cluster.py`, `s2_real.py`; outputs `results/s2_*`. My seed: `default_rng(91310000 + w)`; series bootstrap 91399.
Report-only: an alarm is a mark on a chart, never a verdict on a setup. No holdout statistic was re-scored.

**Count.** Registered: 20 configurations, 47 scored runs, 146 thresholds (+20 reverse), 12 holdout forward statistics
(recount below: agrees). **Mine, all POST HOC, in no bar: 0 new detector configurations; 5 of the 20 re-coded; 30
extra world x matching settings (150 detector runs, 2 plant sizes each); 15 leave-one-out rows, 3 multiple-testing
corrections, 1 alarm-count test on the committed holdout files.**

## Verdict of this review (failures first)
1. **The registered FAIL reproduces to the third decimal and does not come from a bug.** It is not under-powered.
2. **But the headline "no faster than the best rolling average" depends on one design choice.** The winner B-ROLL10 is
   told every setup's true level (all series centred on +0.10R). When each series keeps its own level, B-ROLL10 at its
   frozen threshold false-alarms on **57%** of no-change setups (per-series p90 93%); re-matched to a pooled 10% it is
   "uneven" by PREREG's own rule (p90 28%) and **1.5 sessions slower** than Page-Hinkley. In that world the registered
   table would read PARTIAL (lead 1.1-1.2 over the anchor), not FAIL. Finding 3.
3. **The like-for-like lead "about 1 session" is itself generous.** Change-point rules put more of their false alarms
   inside the 20 sessions where delay is scored (8.5-8.8% vs 7.3% for the anchor, 5.3% for B-ROLL10). Matched on that
   realised rate the lead over the anchor is **0.45-0.66 sessions**, not 1.07-1.15. Finding 2.
4. In none of my 8 worlds and 4 matchings does an outside configuration reach the bar's 2.0 sessions over an eligible
   baseline. Honest lead: **about 0.3 to 1.3 active sessions** over a rolling mean of the same kind on Live noise (0.2
   to 1.5 with the synthetic worlds). BOCPD is slower than both rolling rules wherever rates are comparable (−1.0 to −5.4).
5. Bar (b) INFRA is right and is a power statement, not a negative: 0 and 1 alarms. Findings 7-8.
**Grade: FAIL stands as registered (I do not re-grade post hoc). The sentence that goes with it must change.**

## Findings
### 1. Reproduction of Block S with my own code — CONFIRMED (cosmetic)
Claim: thresholds, false-alarm rates and delays of FROZEN / HOLDOUT. Ran: my detectors on the registered worlds
(scenario R0: CAL 0..1999, EVAL 6000..7999) and on my own 4,000 worlds (M1), shared day draws, 11-25 kept.
| Config | Threshold theirs / mine (R0) | FAR, frozen threshold, my worlds (M1) | RMD20 −0.40R theirs / mine R0 / mine M1 |
|---|---|---|---|
| B-ROLL10 | 1.93193 / 1.9319 | 9.8% | 12.90 / 12.90 / 12.93 |
| B-ROLLZ10 (anchor) | 3.011043 / 3.0110 | 10.1% | 14.49 / 14.49 / 14.53 |
| A-CUS-S-k025 | 5.907451 / 5.9075 | 10.0% | 13.42 / 13.42 / 13.45 |
| A-PH-d025 | 5.64263 / 5.6426 | 9.9% | 13.34 / 13.34 / 13.37 |
| B-BOC-l60-L10 | 0.469002 / 0.4690 | 10.2% | 16.47 / 16.47 / 16.49 |
Delta (B-ROLL10 − A-PH-d025), −0.40R: theirs −0.44 (−0.68, −0.22); mine R0 −0.44 (−0.68, −0.21), M1 **−0.44 (−0.68,
−0.20)**, 13 of 42 series faster. −0.60R: −0.61 theirs, −0.61 / −0.63 mine. Anchor − PH: +1.15 theirs, +1.15 / +1.16
mine; anchor − CUSUM +1.07 / +1.09; anchor − BOCPD −1.98 / −1.95. A fourth independent code gives the same numbers.

### 2. Realised, not nominal, false-alarm rate — CHANGES A NUMBER (lead over the anchor about halves)
Claim: "matched 10% rate". The 10% is counted over sessions 16..45, but delay is scored from session 26 on worlds with
no earlier alarm. What each rule actually spends in 26..45 among those worlds (R0, frozen thresholds; M1 within 0.4):
B-ROLL10 **5.3%**, B-BOC 5.7%, B-ROLLZ10 7.3%, CUSUM **8.5%**, Page-Hinkley **8.8%**. Rolling rules and BOCPD fire
early (4.6% / 3.0% / 4.3% of worlds dropped before the plant vs 1.1-1.5% for PH / CUSUM). Re-matched so every rule has
10% in the scoring window (`cond`), and with one threshold per series (`perser`, 10% each):
| Delta at −0.40R (95% over series) | nominal (registered) | matched in the scoring window | per-series thresholds |
|---|---|---|---|
| B-ROLL10 − A-PH-d025, R0 | −0.44 (−0.68, −0.21) | **−1.74 (−1.99, −1.46)** | −0.58 (−0.92, −0.25) |
| B-ROLLZ10 − A-PH-d025, R0 | +1.15 (1.08, 1.21) | **+0.45 (0.39, 0.51)** | +1.21 (1.03, 1.40) |
| B-ROLLZ10 − A-CUS-S-k025, R0 | +1.07 (0.99, 1.15) | **+0.50 (0.43, 0.57)** | +1.16 (1.04, 1.29) |
| same three, my worlds M1 | −0.44 / +1.16 / +1.09 | −1.63 / +0.61 / +0.66 | −0.56 / +1.28 / +1.26 |
Half of the "about 1 session" is extra false-alarm budget spent in the window being timed. At −0.60R: +0.66 / +0.78.
Unevenness across series does not explain anything (per-series thresholds leave the picture as registered).

### 3. Is the comparison unfair to the outside method? YES in one respect — CHANGES THE READING, AND WOULD CHANGE THE GRADE HAD IT BEEN REGISTERED
Claim: B-ROLL10 is the best baseline and beats Page-Hinkley by 0.44. Ran: my worlds with NO centring (M2: every
series keeps its own DEV mean, which a live monitor does not know; change rules are shift-invariant, so only the
level rule moves).
| M2, −0.40R | B-ROLL10 false-alarm rate | per-series p10 / p90 / max | B-ROLL10 − A-PH-d025 | B-ROLLZ10 − A-PH-d025 |
|---|---|---|---|---|
| frozen thresholds | **56.7%** | 22% / 93% / 98% | not comparable (rates differ 6x) | +1.16 |
| re-matched, pooled 10% | 10.1% | 0.5% / **28%** / 52% (uneven by PREREG) | **+1.57 (0.69, 2.50)**, PH faster on 29 of 42 | +1.22 (1.16, 1.27) |
| matched in the scoring window | 10.2% in window | 2% / 49% / 72% | −0.09 (−1.02, 0.94) | +0.61 (0.56, 0.66) |
| per-series thresholds | 10.3% | 9% / 12% / 13% | +0.12 (−0.31, 0.57) | +1.28 (1.11, 1.46) |
At −0.60R the pooled re-match gives +2.00 (1.20, 2.87). Analyst C had already flagged the symptom (27% at a true 0
edge, 56% at −0.10R; date transfer 5.8% / 15.4%); HOLDOUT.md limit 5 says "not like for like". My number puts a size
on it: **B-ROLL10's 0.44-session win exists only when the rule is handed each setup's true level.** With the level
unknown the eligible best baseline is the anchor and the registered table reads "1.0 <= Delta < 2.0, lower end > 0" =
PARTIAL (verdict PROMISING with (b) INFRA) at nominal matching, and FAIL again (+0.6) at scoring-window matching.
PREREG fixed e0 = +0.10R before any score, so the grade stays FAIL; the write-up must not say a plain rolling average
is as fast as a change-point test. What the live shape "rolling-10 mean <= 0" does is mark low records (89% natural
rate), which is a different job.

### 4. Autocorrelation — NO CHANGE on Live noise; synthetic shows the thresholds are fragile to it
- Real day-to-day dependence kept (M3: moving blocks of 5 consecutive sessions, shared days, 11-25 in): frozen
  thresholds give 8.5-9.9% (ROLL10 8.5, ROLLZ10 9.0, CUSUM 9.0, PH 8.9, BOCPD 9.9); per-series p90 rises to 18-24%
  (max 41% BOCPD). Re-matched: ROLL10 − PH **−0.76 (−1.04, −0.49)**; anchor − PH +1.09 (0.97, 1.21), +0.33 in the
  scoring window. Same order as registered.
- Synthetic, lag-1 +0.3 (42 series with the real sds, shared-day correlation 0.17, a dominant shared day): frozen
  thresholds give **20-27%** for every family (ROLL10 26.7, ROLLZ10 19.9, CUSUM 21.8, PH 21.7, BOCPD 22.4); lag-1
  −0.3 gives 3.3-6.8%. Re-matched: ROLL10 − PH −0.27 / −0.91; anchor − PH +0.81 / +1.32. Live lag-1 is −0.05 (BUILD),
  so this is a warning for other data, not a correction here. No family is protected; none gains an edge.

### 5. Heavy tails and the dominant session — CHANGES A NUMBER for BOCPD only
- Synthetic Student-t3 noise: frozen thresholds give ROLL10 10.9%, ROLLZ10 11.7%, CUSUM 10.6%, PH 9.5%, **BOCPD
  18.9%** (its probability threshold is tail-sensitive). Re-matched: ROLL10 − PH −0.83, anchor − PH +1.44, anchor −
  BOCPD −2.94. Gaussian synthetic: ROLL10 12.6%, others 9.6-10.6%; ROLL10 − PH −0.69, anchor − PH +1.15.
- Dominant session (my worlds, frozen thresholds): streams whose sessions 16..45 hold 11-25 (29% of them) false-alarm
  at ROLL10 **11.6% vs 9.0%** without it; ROLLZ10 10.8 / 9.9; CUSUM 10.3 / 9.8; PH 10.4 / 9.7; BOCPD 10.4 / 10.1. The
  level rule is the one that leans on that day; the analysts' "under 0.35 points" (day removed) is consistent.
- Shared days: alarms per world are over-dispersed (variance 5.0-5.9 vs 3.7 binomial; design effect 1.35-1.55), so
  the quoted Monte-Carlo s.e. of 0.11-0.12 points should be 0.12-0.13. Worlds with 8+ of 42 series alarming together:
  8-10% vs 5-6% if independent. Cosmetic.

### 6. Recount and multiple testing — CONFIRMED (cosmetic)
- Files: 20 distinct configurations; 120 threshold rows owned (20 x X1/X2 x 3 rates) + 6 re-thresholds + 20 early-half
  = 146; 6 more rows are cross-check copies of other analysts' configurations (not new). Block S holds 1,806
  operating-point rows (7 plants, 4 world sets). 12 holdout forward statistics. Matches "20 / 47 / 146 / 12".
- Bar (a): one pair picked on SELECT, scored on EVAL; the same pair wins on my fresh worlds, so no selection bias.
- All 12 holdout p-values corrected together (`results/s2_multitest.csv`): smallest 0.013 and 0.017 (X2, one and the
  same alarm) become **0.16 / 0.19 Holm, 0.10 Benjamini-Hochberg**; the two bar rows are p 0.90 (0 alarms) and 0.126
  (1 alarm). Nothing survives any correction. HOLDOUT.md already says so.
- "3 alarms against 8.4 by chance" for the 12 outside configurations: in the shuffled worlds the total is 2 to 14
  (5%-95%, median 9); P(total <= 3) = **0.17**. "Fewer than chance" is not established; the 12 counts are one
  correlated draw. Cosmetic wording: say "within the chance range".

### 7. Is the forward gap carried by one session or one setup? — YES on the holdout; it is noise either way
`results/s2_leaveout.csv`, from the committed alarm tables (no re-scoring). G = mean over fire dates.
| Row | Alarms / dates | G | Day t | w/o most negative date | w/o 2 | leave-one-setup-out range | sign flips |
|---|---|---|---|---|---|---|---|
| HOLDOUT B-ROLL10 X1 (comparison) | 5 / 4 | −0.041R | −0.46 | **+0.010R** | +0.077R | −0.126R to +0.010R | 1 date, 1 setup |
| HOLDOUT B-BOC-l60-L10 X1 (bar) | 1 / 1 | −0.142R | n/a | n/a | n/a | n/a | one alarm |
| HOLDOUT A-CUS-S-k025 X1 (bar) | 0 | — | | | | | |
| R-DEV B-ROLL10 X1 (in-sample) | 7 / 7 | −0.140R | −2.00 | −0.105R | −0.063R | −0.178R to −0.105R; family −0.176R to −0.105R | none |
- The holdout G of the rolling rule changes sign when the 12-23 alarm is left out, and triples (to −0.126R) when the
  12-11 alarm whose forward sessions were all in the Graveyard is left out. One alarm each way: no information.
- The R-DEV gap is not carried by one date, setup or family (6 families), but it is in-sample, p 0.088, t −2.0 < 2.45.
- The placebo null is not centred on 0: mean G of B-ROLL10 in shuffled worlds is **+0.040R** (a low stretch bounces
  back against look-alikes). Any future reading of G must be against the placebo, never against 0. Cosmetic today.

### 8. Minimum detectable effect — "no lift" is negative for bar (a), under-powered for bar (b)
- **Bar (a) is well powered.** s.e. of Delta over series is 0.12 sessions; minimum detectable Delta (80% power) about
  **0.33 sessions**. A 2.0-session lead, or 1.0, would have been seen in every one of my worlds. The registered
  comparison is a real "no", within its design (finding 3 is about the design, not the power).
- **Bar (b) is under-powered, not negative.** 0 and 1 alarms. Empirical sd of one fired-minus-look-alike gap: 0.17R
  on 14 distinct X1 alarms (holdout + R-DEV; wide: roughly 0.12-0.27R), about 0.22R from the placebo spread; PREREG
  used 0.29R. Minimum detectable gap: **0.47-0.81R at 1 alarm, 0.17-0.29R at 8, 0.09-0.15R at 30**; a true −0.10R gap
  needs **22 to 66 alarms**. At about 1 chance alarm per configuration per 13 fire dates, "about 110 more sessions"
  for 8 alarms stands; the PREREG figure is on the cautious side, not the optimistic one.
- Single-setup drop sizes (sd 0.62R): 0.39R at 20 sessions / 0.32R at 30 / 0.26R at 45; −0.10R needs 302: unchanged.

## Wording the result should carry (my numbers)
"On a planted −0.40R drop in redrawn pre-ARENA sessions of 42 surviving setups, CUSUM / Page-Hinkley are **about 0.5
to 1.2 active sessions faster than a rolling mean of the same kind** (0.5 when false alarms are matched inside the
timed window, 1.2 at the nominal 10% per 30 sessions); BOCPD is 1 to 3 sessions slower. A plain level rule (rolling-10
mean) is 0.4 sessions faster still **only if it is told each setup's true level**; without that it false-alarms on
57% of unchanged setups. No setting reaches the 2.0 sessions the bar asked for. Registered grade: FAIL. The real
record had too few alarms to test (0 and 1; 8 needed, about 110 more sessions)."
Not broken: no look-ahead (statistic before the plant identical with and without it; BOCPD equals a scalar recursion),
the INFRA grading, the ARENA labels. Guardrails: no setup verdict, no early-kill reading, no rule change proposed.
