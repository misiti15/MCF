Educational only — not financial advice

# KQ-07 Change-point detection for setup decay — INTEGRATION

Run 2026-12-31 KQ, lane Q. Research only, report only: a study of a MONITORING TOOL. Nothing here is a gate, a filter,
a setup verdict or a rule change; an alarm is a mark on a chart. No setup is named in this file (the seven example
rows, with n, sessions, avg R, avg R w/o best day, best-day share, day t and avg R w/o top 2 days, are in HOLDOUT.md).
**Source of every number: Live** (paper run 1 closed lots), **R after LR8 costs** on one basis, arena setup x active
session; Graveyard separate and in no bar. "Block S" = redraws of the 40 pre-ARENA sessions (2026-10-06..12-01) of 42
surviving setups, with a drop planted by us; it is Live noise, not a simulator of fills.
**Rule-change note (applies to every table):** inside Block S: −2R latch in testing 10-20 / off 10-23, cost filter
10-30, LR8 booked 11-12, half-size lots 11-17, EXIT100 11-19, FOOTRACE-EXIT 11-20, burst brake 11-23. HOLDOUT fire
dates 12-07..12-23 are all after ARENA (12-02: 1R halved to 0.125% of equity, −2R per-setup stop, cost filter 0.15R;
halt change 12-03) with reference levels from before it; half-day 12-24 and thin sessions 12-21..12-30 sit in the
forward windows. None of these is "decay".
**Integrator deviations:** none. I re-ran nothing and re-chose nothing; every figure below was read from the committed
result files (`results/holdout.json`, `select.csv`, `s1_*.json`, `s2_*.csv`) and checked against the two skeptic
reports. 0 configurations added at this stage.

## 1. Verdict, first

**FAIL, strictly by PREREG section 6.** Bar (a) fail, bar (b) infra; "(a) fail, whatever (b) says".
In plain words: on this record, CUSUM / Page-Hinkley / BOCPD do not find a planted drop meaningfully earlier than a
rolling average. The honest size of the gain is **about half a session to one session** on a wait of 12-14 active
sessions, against the 2.0 the bar asked for; BOCPD is slower. The real record had too few alarms to say whether an
alarm means anything.

| Bar | Estimator (PREREG 6) | Final number | Final grade |
|---|---|---|---|
| **(a) speed at a matched false-alarm rate** | Delta = RMD20(best baseline) − RMD20(best outside), Block S, X1, 10% per 30 active sessions, −0.40R step at session 26, EVAL worlds, 95% over 42 series; + = change-point rule faster | **−0.44 active sessions (−0.68 to −0.22)**, B-ROLL10 12.90 vs A-PH-d025 13.34; at −0.60R **−0.61 (−0.89 to −0.34)**. Both CONFIRM rates 9.8% (inside 7-13%). `Delta_no1125` −0.31 (−0.63 to +0.01). Transfer: B-ROLL10 5.8% / 15.4% (factor 2.7, outside the registered factor 2), A-PH-d025 9.7% / 10.2% | **FAIL** (Delta < 1.0 at −0.40R and at −0.60R) |
| **(b) alarms mean something** | G = fired setup minus <= 3 look-alikes over the next 10 calendar sessions, X1, 10%, fire dates 12-07..12-23, placebo p from 1,000 whole-day shuffles, p <= 0.025 each of 2 | A-CUS-S-k025 **0 alarms**; B-BOC-l60-L10 **1 alarm**, G −0.142R, p 0.126. Needs >= 8 alarms on >= 4 dates | **INFRA** (under-powered, not a negative) |
| **Overall** | verdict table | | **FAIL** |

Block grades: **Block S FAIL** (well powered: it could have seen a 0.33-session difference). **Block R HOLDOUT INFRA**
(267 monitored setup-sessions on 50 series, about 0.9 chance alarms per configuration; 8 chance-level alarms need about
2,300 monitored setup-sessions, **about 110 more sessions**). Block R on DEV (R-DEV) is in-sample and in no bar.

**Required power wording (PREREG 6, sd 0.62R):** single-setup minimum detectable drop 0.39R at 20 sessions / 0.32R at
30 / 0.26R at 45; −0.10R needs 302 sessions. The −0.05 / −0.10 / −0.20R plants (caught within 20 active sessions in
3-13% / 4-18% / 10-33% of worlds) are below what this record length can show for any method: not a detector's
failure and not evidence that small decay is absent.

## 2. Failures and limits first

1. **The registered comparison failed, and so does the fairest one.** Both skeptics showed the registered −0.44 is an
   information mismatch (item 2), but the like-for-like lead that replaces it is 0.45-0.66 sessions when false alarms
   are matched inside the timed window and 1.07-1.21 at the nominal rate. Only the upper end touches the "partial"
   line of 1.0; nothing reaches 2.0 in any of 8 worlds and 4 matchings. The verdict line stays FAIL (section 4).
2. **The sentence "a plain rolling average is as fast" is wrong and is withdrawn.** B-ROLL10 is a level rule, and
   Block S put every setup at a known +0.10R. Only 1 of the 42 setups has a DEV mean that high (mean −0.107R; 34 below
   zero). On real levels its frozen threshold fires on 57% of unchanged setups per 30 sessions, not 10%. It marks
   "this record is low", not "something changed on this date".
3. **Bar (b) could not be tested** (0 and 1 alarms). Nothing in the real record supports or refutes an alarm.
4. **41% of HOLDOUT alarms carry no date:** 14 of 34 fired on the setup's first monitored session (3.4 expected).
5. **Survivors only.** The monitor never saw the fastest failures: series cut before the 16-session floor and later
   found in the Graveyard averaged −0.247R over their first 10 active sessions (median 9 sessions) against −0.069R for
   those that reached monitoring. "Earlier than the live rule" can only be shown on planted drops.
6. **Thresholds are fragile outside this data** (synthetic, in no bar): day-to-day correlation of +0.3 doubles every
   family's false-alarm rate (20-27%); heavy tails nearly double BOCPD's only (18.9%). Live lag-1 is −0.05.
7. Block S noise is from before ARENA; nothing here says what the false-alarm rate is under the ARENA rulebook.

## 3. Claim -> analyst number -> skeptic number -> final

| # | Claim | Analyst / HOLDOUT number | Skeptic number | Final |
|---|---|---|---|---|
| 1 | Bar (a) Delta, registered pair, −0.40R | −0.44 (−0.68, −0.22) | S1 −0.44 (−0.68, −0.22); S2 own code and seed −0.44 (−0.68, −0.20) | **−0.44 (−0.68, −0.22)**. Firm. FAIL |
| 2 | Same at −0.60R | −0.61 (−0.89, −0.34) | S2 −0.61 / −0.63 | **−0.61**. Firm |
| 3 | "No change-point detector beat the best rolling average" (HOLDOUT failure 1) | stated as the headline | S1 / S2: true only when the level rule is told each setup's level; own-level worlds make all 5 level baselines "uneven" (per-series p90 26-35%) | **Reworded**: "not meaningfully earlier than a rolling mean of the same kind; the level rule's win needs the true level". Grade unchanged |
| 4 | Like for like: anchor B-ROLLZ10 minus Page-Hinkley / CUSUM | +1.15 (1.09, 1.21) / +1.07 | S1 +1.15 (identical). S2 nominal +1.15 / +1.07; **matched in the timed window +0.45 (0.39, 0.51) / +0.50 (0.43, 0.57)** (own worlds +0.61 / +0.66); per-series thresholds +1.21 / +1.16 | **0.5 to 1.2 active sessions** (skeptic 2 wins: half of "about 1" is extra false-alarm budget spent in the timed window). Post hoc |
| 5 | BOCPD vs anchor | −1.98 (1.75-2.20 slower) | S2 −1.95; −1.4 in the timed window; −1.0 to −5.4 across worlds | **1 to 3 sessions slower**. Firm direction |
| 6 | "Rates matched at 10%" | CONFIRM 9.7-10.0% all 20 | S2: spent in sessions 26..45: B-ROLL10 5.3%, BOCPD 5.7%, anchor 7.3%, CUSUM 8.5%, PH 8.8% | Nominal match holds; **realised match does not**. Row 4 uses both |
| 7 | B-ROLL10 false-alarm rate on real levels | "27% at 0, 56% at −0.10R; transfer 5.8% / 15.4%" | S1 57% (34 of 42 series above 25%); S2 56.7% (p90 93%) | **57%**, not 10%. Post hoc |
| 8 | B-ROLL10 vs Page-Hinkley with levels unknown | not run | S1 forced in though uneven: +1.60 (0.73, 2.51); S2 pooled re-match +1.57 (0.69, 2.50), timed window −0.09 (−1.02, 0.94), per-series +0.12 (−0.31, 0.57) | **No reliable difference either way** once B-ROLL10 is matched fairly; it is ineligible ("uneven") by PREREG's own rule there. Post hoc |
| 9 | CUSUM given the same level knowledge as B-ROLL10 | not run | S1: +1.18 (1.12, 1.24) faster, all 42 series | **+1.18**, 1 post hoc pick of 2. Supports row 4, in no bar |
| 10 | Bar (b) | 0 alarms; 1 alarm, G −0.142R, p 0.126 | reproduced; the one alarm is a first-monitored-session mark | **INFRA**. Firm |
| 11 | "12 outside configurations: 3 alarms against 8.4 by chance, fewer than chance" | 3 vs 8.4 | S2: shuffled worlds 2 to 14, P(<= 3) = 0.17 | **Within the chance range**; "fewer than chance" withdrawn |
| 12 | X2 rows with p 0.013 / 0.017 | "one alarm, in no bar" | S2: 0.16 / 0.19 Holm over the 12 statistics | **Nothing survives**; one alarm, thin year-end week |
| 13 | B-ROLL10 HOLDOUT G −0.041R, 5 alarms, "chance 4.4" | −0.041R, p 0.233 | S2: +0.010R without one date; placebo mean G is +0.040R, not 0. S1: 3 of its 6 onsets are first-session marks | **Noise**; any future G is read against the placebo, never against 0 |
| 14 | Bar (b) minimum detectable gap | 0.29R at 8 alarms | S2: 0.17-0.29R at 8; 0.09-0.15R at 30; a −0.10R gap needs 22-66 alarms | **0.17-0.29R at 8 alarms; about 110 more sessions** (PREREG figure was the cautious end) |
| 15 | No look-ahead | self-tests pass | S1: junk after session t moves no statistic (0.0; 20 configurations, 75 series); S2 same | **Firm** |
| 16 | Reproducibility | three calibrations agree exactly | S1: 217 of 217 onsets, thresholds to 6 digits; S2: a fourth code, 4-5 digits | **Firm** |
| 17 | Scored once after the freeze | freeze 9b68b1e8 before the run | S1: freeze commit 10:34:49, first idx >= 40 output 10:35; 29 frozen files unchanged | **Firm** (to the minute) |
| 18 | Alarms are not ARENA / ledger dates / moves / gaps | no clustering on ledger dates | S1: correlation with ledger entries −0.29; config change 0 (0.1 expected), move 1 (2.0), gap 1 (1.8); no step in the detectors' input at 12-02 | **Firm**: none found |
| 19 | Dominant session 11-25 | removing it moves rates < 0.35 points | S2: the level rule leans on it (11.6% vs 9.0% with / without); others within 1 point | **Minor**; the level rule is the sensitive one |
| 20 | Monte-Carlo s.e. of rates | 0.11-0.12 points | S2: 0.12-0.13 (shared days, design effect 1.35-1.55) | **0.12-0.13**. Cosmetic |
| 21 | Survivors | stated in words | S1: −0.247R vs −0.069R over the first 10 sessions | Limit is larger than first written |
| 22 | As-is rule shapes (measurement only) | at the 32% rate of "−10R since session 16": CUSUM 9.4 vs 11.5 sessions; at the 5% rate of the FOOTRACE-EXIT shape: 15.3 vs 18.5; "rolling-10 mean <= 0" 89% natural rate, not matchable | not re-run by either skeptic; row 6's caveat applies (rates are nominal) | **Unverified by a skeptic**; treat as 2-3 sessions at most, likely less. No rule change is proposed |

Where the skeptics differ from each other: S1 reads the like-for-like result as bar (a) "partial" (+1.15 to +1.18); S2
shows that lead halves once realised rates are matched. Both are right about their own matching; the final range
(0.5-1.2) carries both, and neither re-grades.

## 4. Why the verdict line is FAIL and not PROMISING

- PREREG fixed e0 = +0.10R, the pick rule and the eligibility rule before any score. Under them the picked pair is
  B-ROLL10 vs A-PH-d025 and Delta is below 1.0 at both plant sizes: "fail". Re-picking the baseline after seeing that
  it was a level rule would be a post hoc choice, so it is not made.
- Had own-level worlds been registered, the eligible best baseline would be the anchor and the table would read
  "partial" at nominal matching (+1.15) and "fail" again at timed-window matching (+0.45 to +0.66). A grade that
  flips with the matching rule is not a result to promote.
- The bar's own question was 2.0 sessions. No reading gets within 0.8 of it.

## 5. Firm vs post hoc

**Firm (pre-registered, reproduced by four independent codes):** the grades in section 1; BOCPD slower; small drops
invisible to all 20 configurations; median wait 12-14 active sessions for a −0.40R drop (38-44% caught within 10
sessions, 65-74% within 20); no look-ahead; holdout scored once; alarms unrelated to ARENA or ledger dates.
**Post hoc (in no bar, cannot move a grade):** everything about own-level worlds and the 57% rate; the 0.5-1.2 range;
the level-aware CUSUM; block, lag and heavy-tail stress worlds; first-session share of alarms; survivor numbers;
leave-one-out and Holm corrections; R-DEV (in-sample: B-ROLL10 G −0.14R on 7 alarms, day t −2.0, p 0.088, under the
2.45 a non-primary needs).

## 6. Configuration count

| Stage | Configurations | Other counts |
|---|---|---|
| PREREG (registered) | 20 (6 CUSUM / Page-Hinkley, 4 BOCPD, 2 Shiryaev-Roberts, 8 baselines) | 47 scored runs; 146 thresholds (+20 reverse transfer) |
| Analysts A / B / C (DEV) | 6 / 6 / 8 = the same 20; 0 added | cross-check copies are not new configurations |
| Freeze + holdout | 0 added | 12 HOLDOUT forward statistics, 2 in a bar; scored once |
| Skeptic 1 (post hoc) | **+7** (5 level baselines re-matched in own-level worlds, 2 level-aware CUSUM) | 0 new HOLDOUT statistics |
| Skeptic 2 (post hoc) | **+0** new detectors; 5 of the 20 re-coded | 30 world x matching settings (150 detector runs, 2 plant sizes); 15 leave-one-out rows; 3 corrections |
| Integration | 0 | nothing re-run |
| **Total** | **27 = 20 pre-registered + 7 post hoc** | every finalist is in HOLDOUT.md / FROZEN.md |

## 7. What could be salvaged (registered questions, not claims)

Optimistic reading: the tool is cheap, clean (no look-ahead, stable thresholds on Live noise) and never slower than a
rolling mean of the same kind. What is missing is evidence that half a session to one session matters, and any
evidence at all from real alarms. Three questions worth registering, each on fresh sessions only:
1. **Does bar (b) clear once the record is long enough?** Same two primaries, same frozen thresholds, same G and
   placebo, re-read once when about 110 more sessions exist (or pooled with new series to reach 8 alarms on 4 dates).
   Thresholds should first be re-calibrated on ARENA-era noise, as a registered step, since Block S is pre-ARENA.
2. **Is the right comparison "change rule vs change rule, levels unknown, false alarms matched inside the timed
   window"?** Register that design up front, with the anchor as the baseline and 1.0 session as the bar. On today's
   post hoc numbers it would read +0.45 to +0.66, so the expected answer is "small", but it would be a clean one.
3. **Does pooling help where single setups cannot?** A single setup needs 302 sessions to show −0.10R. A CUSUM on a
   family or mechanism average (several setups sharing one trigger) has lower noise; the registered question is the
   delay on a planted −0.10R to −0.20R family-wide drop at a matched rate. This touches lane boundaries (B59, KQ-21)
   and must be scoped against them first.
Not salvage: any per-setup alarm rule, early exit, filter or gate. Alarms fired on records that were already low;
nothing here supports acting on one, and rule 26 (no early-kill verdicts, no live filters from short samples) applies.

## 8. Proposals and files

- **No PROPOSALS.md**: the verdict is FAIL and nothing is proposed. The existing monitoring rules are untouched.
- Wording to carry into NOTES / KNOWLEDGE: "On a planted −0.40R drop in redrawn pre-ARENA sessions of 42 surviving
  setups, CUSUM / Page-Hinkley are about 0.5 to 1.2 active sessions faster than a rolling mean of the same kind (0.5
  when false alarms are matched inside the timed window, 1.2 at the nominal 10% per 30 sessions); BOCPD is 1 to 3
  sessions slower. A plain level rule is 0.4 sessions faster still only if it is told each setup's true level;
  without that it false-alarms on 57% of unchanged setups. No setting reaches the 2.0 sessions the bar asked for.
  Registered grade: FAIL. The real record had too few alarms to test (0 and 1; 8 needed, about 110 more sessions)."
- HOLDOUT.md failure 1 and its closing sentence are superseded by rows 3, 4 and 11 above (the file is left as scored).
- Files: PREREG.md, FROZEN.md, HOLDOUT.md, SKEPTIC_1.md, SKEPTIC_2.md; `results/holdout.json`, `select.csv`,
  `s1_blockS.json`, `s1_posthoc.json`, `s1_regime.json`, `s2_delta_*.csv`, `s2_blockS_*.csv`, `s2_leaveout.csv`,
  `s2_multitest.csv`, `s2_real.json`; code `code/s1_*.py`, `code/s2_*.py`.
- Scratch still on disk for a later stage: `/tmp/kq07/panel` (lots.parquet, db/) and `/tmp/kq07/alarms/perm_A|B|C.parquet`.
