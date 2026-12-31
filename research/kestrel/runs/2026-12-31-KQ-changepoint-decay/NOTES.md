Educational only — not financial advice

# KQ-07 Change-point detection for setup decay — NOTES (run 2026-12-31-KQ, lane Q)

**Verdict: FAIL** (bar (a) speed FAIL, bar (b) real alarms INFRA; "(a) fail, whatever (b) says", by the bars fixed
in PREREG.md before any score). Report only: this was a test of a MONITORING TOOL. Nothing here is a verdict on a
setup, a gate, a filter or a rule change.

**In plain words (5 lines).**
1. The statistical "something just changed" alarms (CUSUM, Page-Hinkley, BOCPD) do **not** spot a dying setup
   meaningfully sooner than a rolling average. The registered comparison came out **0.44 active sessions SLOWER**
   (−0.68 to −0.22) than a plain rolling-10 average; the bar asked for 2.0 sessions faster.
2. That registered loss was partly unfair to the alarms (the rolling average was told each setup's true level).
   Compared like for like, the alarms are **0.5 to 1.2 active sessions faster** on a wait of 12-14 sessions. Still
   far from 2.0. BOCPD is **1 to 3 sessions slower**.
3. A rolling average of raw R is not a "change" alarm at all: on real setup levels it rings on **57% of setups
   where nothing changed** (10% was intended). It marks "this record is low", not "this broke on this date".
4. On the real record after the test was frozen (12-07..12-23) the two main alarms rang **0 times and 1 time**; 8
   were needed. We cannot say whether a real alarm means anything; that needs about **110 more sessions**.
5. Even a sudden −0.40R drop takes every method a median 12-14 active sessions to flag, and drops of −0.20R or
   less are invisible to all of them on records this short (−0.10R needs about 302 sessions per setup). 27
   configurations tried (20 registered + 7 post hoc). Nothing is proposed for the review rules.

All numbers come from INTEGRATION.md (the agreed source) unless a line says HOLDOUT.md. **Source of every number:
Live** (paper run 1 closed lots), **R after LR8 costs** on one basis (`mcf.costs.cost_r_lr8`), identical signals
counted once. No Shadow, Session replay or 2-year number is used. Graveyard lots are kept separate and are in no bar.

**Rule changes inside the window (never to be read as "decay"):** −2R latch in testing 10-20 / off 10-23; cost
filter 10-30; LR8 booked 11-12 (earlier lots re-costed on the same basis); half-size lots 11-17; EXIT100 11-19;
FOOTRACE-EXIT 11-20; burst brake 11-23; **ARENA 2026-12-02** (1R halved to 0.125% of equity, −2R per-setup stop on
closed R everywhere, cost filter 0.15R; halt change 12-03). ARENA splits the 60 sessions 40 / 20. Half-days 11-27
and 12-24; thin year-end sessions 12-21..12-30. Arena avg R per lot was −0.173 before ARENA and −0.030 since: a
step at 12-02 is the rulebook.

## 1. The question

When a setup's edge stops, do online change-point detectors find the date earlier than the rolling averages and
cumulative rules MCF reads today, at the same false-alarm rate? Earlier MCF work measured HOW MUCH records fade
(decay_1222) and found a single setup's record too noisy to call a level early (accel_1222 seqtest, reps2 SPRT,
fastdec). No MCF study had run a change-point detector or dated a change inside a record (CONTEXT.md, overlap about
30%).

## 2. The outside method and its sources

- **CUSUM**: Page, "Continuous inspection schemes", Biometrika 1954 (not opened, host blocked); recursions and
  thresholds from **Moustakides, Polunchenko, Tartakovsky, "Numerical comparison of CUSUM and Shiryaev-Roberts
  procedures..."** (arXiv 0908.4119, read in full). Self-starting form: **Bourazas, "A comparative study of
  self-starting CUSUM control charts for location shifts"** (arXiv 2410.12736, read).
- **Page-Hinkley test**: Hinkley 1971 (not opened); the form used is the reference code in the `river` library.
- **BOCPD**: **Adams and MacKay, "Bayesian Online Changepoint Detection"** (arXiv 0710.3742, read in full). The
  paper defines no alarm rule; ours was fixed in PREREG.
- **Limits known beforehand**: Polunchenko, Sokolov, Du, "Quickest change-point detection: a bird's eye view"
  (arXiv 1310.3285): the Lorden bound, delay >= 2 ln(gamma) / delta² sessions, so a 0.3-sd drop needs 90+ sessions.
  Sinclair, "Why you can't tell if your strategy 'stopped working'" (Robot Wealth, 2025). Philips, Yashchin, Stein,
  "Using statistical process control to monitor active managers" (2003; via an R port).
- Not verified (hosts blocked): Page, Hinkley, Lorden originals, NIST, Bailey and Lopez de Prado, Harvey and Liu.
  16 sources in SOURCES.md.

## 3. What we built

- **Panel (BUILD.md):** 48,897 Live lots, 314 setups, 60 sessions 2026-10-06..12-30, 10 accounts; arena 32,546
  lots, Graveyard 16,351 (separate). Exact match to the KQ-02 and decay_1222 panels on the shared sessions.
  Unit = one setup x one active session (mean R of its lots). Idle sessions are not zero-R observations.
- **Noise:** sd of a setup's session mean R about 0.62-0.70R; median 3 lots per setup-day; lag-1 within setup
  −0.05; one session (11-25) holds 69% of the pooled variance.
- **Block S (the tool test):** redraws of the 40 pre-ARENA sessions of 42 surviving setups (16+ active sessions),
  centred on +0.10R, with a drop planted by us (step −0.40R at session 26 is the bar; also −0.60 / −0.20 / −0.10 /
  −0.05R, a ramp and a late step). This is Live noise re-ordered, not a simulator of fills. Each configuration gets
  ONE threshold, set so it false-alarms on 10% of unchanged series per 30 active sessions. Score = RMD20, the
  average wait in active sessions, capped at 20.
- **Block R (the real record):** thresholds frozen (commit 9b68b1e8), then run once over fire dates 12-07..12-23
  (HOLDOUT, all after ARENA, reference levels from before it). Score G = fired setup minus up to 3 look-alike
  setups over the next 10 calendar sessions, judged against 1,000 whole-day shuffles.
- **20 registered configurations:** 6 CUSUM / Page-Hinkley, 4 BOCPD, 2 Shiryaev-Roberts, and 8 baselines: rolling
  mean of raw R over 5 / 10 / 20 sessions (B-ROLL, a level rule), rolling mean against the setup's own early level
  (B-ROLLZ, the like-for-like "anchor"), cumulative R since session 16 (the shape of "−10R since admission") and the
  FOOTRACE-EXIT shape. RETIRE-R3, EXIT100 and PRIME-RULES probation were described in CONTEXT.md but not coded.

## 4. Pass bars and final grades

| Bar | What it asked | Final number | Grade |
|---|---|---|---|
| **(a) speed** | best outside configuration at least 2.0 active sessions faster than the best baseline (1.0 = partial) on a −0.40R step, false alarms matched at 10% per 30 sessions, 95% interval over 42 series | **−0.44 (−0.68 to −0.22)**: B-ROLL10 12.90 vs A-PH-d025 13.34. At −0.60R **−0.61 (−0.89 to −0.34)**. Without session 11-25: −0.31 (−0.63 to +0.01) | **FAIL** |
| **(b) alarms mean something** | G < 0 with placebo p <= 0.025 on each of 2 primaries, >= 8 alarms on >= 4 dates | A-CUS-S-k025 **0 alarms**; B-BOC-l60-L10 **1 alarm**, G −0.142R, p 0.126 | **INFRA** (under-powered, not a negative) |
| **Overall** | | | **FAIL** |

Power: bar (a) could have seen a 0.33-session difference, so it is a real "no" within its design. Bar (b) had 267
monitored setup-sessions on 50 series (about 0.9 chance alarms per configuration); at 8 alarms it could detect a
0.17-0.29R gap; a −0.10R gap needs 22-66 alarms.

## 5. What we found (failures first)

1. **The registered comparison failed, and so does the fairest one.** Like for like (change rule vs change rule,
   each setup's level unknown; post hoc): Page-Hinkley / CUSUM lead the anchor by +1.15 / +1.07 sessions at the
   nominal 10% rate and by +0.45 / +0.50 once false alarms are matched inside the timed window (sessions 26..45,
   where the rules actually spend 5.3% to 8.8%). Range **0.5 to 1.2**; nothing reaches 2.0 in 8 worlds x 4 matchings.
2. **"A plain rolling average is as fast" is wrong and is withdrawn.** B-ROLL10 won only because every redrawn
   series sat at a known +0.10R. Only 1 of the 42 setups has a pre-ARENA mean that high (mean −0.107R). On real
   levels its frozen threshold fires on 57% of unchanged setups per 30 sessions; fairly re-matched it shows no
   reliable difference from Page-Hinkley either way (+1.57, −0.09, +0.12 by matching rule; post hoc).
3. **BOCPD is slower**: −1.98 sessions vs the anchor (1 to 3 across worlds), and its false-alarm rate nearly
   doubles (18.9%) under heavy tails.
4. **Small drops are invisible to every method.** Caught within 20 active sessions: −0.05R in 3-13% of worlds,
   −0.10R in 4-18%, −0.20R in 10-33%. A −0.40R step: 38-44% within 10 sessions, 65-74% within 20. Minimum detectable
   single-setup drop: 0.39R at 20 sessions, 0.32R at 30, 0.26R at 45. This is record length, not a detector fault,
   and not evidence that small decay is absent.
5. **The real record could not test the alarms.** The 12 outside configurations raised 3 HOLDOUT alarms in all
   against 8.4 in shuffled worlds (P(<= 3) = 0.17: within chance, not "fewer than chance"). 14 of the 34 HOLDOUT
   alarms across all 20 configurations fired on a setup's first monitored session (3.4 expected): they carry no date.
6. **Survivors only.** Setups cut before the monitor's 16-session floor averaged −0.247R over their first 10 active
   sessions against −0.069R for those that reached monitoring. The fastest failures were never seen by any detector.
7. **Clean checks:** no look-ahead (junk after session t moves no statistic; 20 configurations, 75 series); four
   independent codes agree (217 of 217 onsets; thresholds to 4-6 digits); holdout scored once after the freeze;
   alarms are not ARENA, ledger dates (correlation −0.29), account moves, gaps or config changes; no step in the
   cost basis at 11-12 or 12-02.

### Block S in full (HOLDOUT.md; positive = the change-point rule is faster)

| Plant | Wait, B-ROLL10 | Wait, A-PH-d025 | Difference (95% over 42 series) |
|---|---|---|---|
| step −0.40R at session 26 (the bar) | 12.90 | 13.34 | −0.44 (−0.68, −0.22) |
| step −0.60R | 9.14 | 9.75 | −0.61 (−0.89, −0.34) |
| ramp to −0.40R | 15.98 | 15.78 | +0.20 (−0.03, +0.41) |
| step −0.40R late (session 36) | 12.83 | 12.53 | +0.30 (+0.07, +0.52) |
| step −0.20 / −0.10 / −0.05R | 17.46 / 18.82 / 19.21 | 17.10 / 18.40 / 18.85 | +0.36 / +0.43 / +0.37 |

### The real alarms (HOLDOUT, Live, LR8, after ARENA; reference levels from before ARENA)

| Configuration | Alarms scored (dates) | G vs look-alikes | Day t | Placebo p | Chance alarms, mean (5-95%) |
|---|---|---|---|---|---|
| A-CUS-S-k025 (bar) | 0 | — | — | 0.90 | 0.8 (0-1) |
| B-BOC-l60-L10 (bar) | 1 (1) | −0.142R | n/a | 0.126 | 1.2 (1-2) |
| B-ROLL10 (comparison) | 5 (4) | −0.041R (+0.010R without one date) | −0.5 | 0.233 | 4.4 (2-7) |
| B-ROLLZ10 (comparison) | 0 | — | — | 0.49 | 1.2 (0-2) |

The two secondary rows with p 0.013 / 0.017 are one and the same alarm (0.16 / 0.19 after Holm over the 12
statistics). The shuffled-world mean of G for the rolling rule is +0.040R, not 0: a future G must be read against
the placebo.

### Setups behind the alarms of the four configurations: examples of the tool, NOT a verdict on any setup

Record = Live, LR8, arena lots through the fire date. **Every record spans ARENA 12-02**, so the level before and
since is shown and is not decay. Day t = t of per-session mean R. Best-day share n/a = total R <= 0. Samples of
36-108 lots are thin (rule 26: no early-kill reading; nothing here is a call on a setup).

| Setup | Alarm (configuration) | n | Sessions | Avg R | w/o best day | Best-day share | Day t | w/o top 2 days | Avg R before / since ARENA (sessions) |
|---|---|---|---|---|---|---|---|---|---|
| RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | 12-09 (ROLL10) | 94 | 16 | −0.128 | −0.169 | n/a | −1.48 | −0.212 | −0.110 (10) / −0.159 (6) |
| GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | 12-11 (BOC-l60-L10) | 62 | 16 | −0.023 | −0.129 | n/a | −0.71 | −0.183 | +0.098 (12) / −0.437 (4) |
| same setup | 12-18 (ROLL10) | 104 | 19 | +0.010 | −0.056 | 521% (12-16), `1 day` | −0.90 | −0.144 | +0.098 (12) / −0.066 (7) |
| orb20_a | 12-11 (ROLL10) | 59 | 30 | −0.170 | −0.273 | n/a | −1.55 | −0.355 | −0.101 (25) / −0.777 (5) |
| GEN-261023-10-MACDhge0p12-VWAPcrossesle0-EMAdiffge0p16-LUNCH-BRvwlt0p4-hold-long | 12-15 (ROLL10) | 36 | 16 | −0.412 | −0.521 | n/a | −2.32 | −0.562 | −0.541 (10) / −0.233 (6) |
| GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short | 12-18 (ROLL10) | 108 | 16 | −0.096 | −0.312 | n/a | −1.04 | −0.423 | −0.037 (10) / −0.209 (6) |
| RW7-gapdn-bounce-early-short-FD | 12-23 (ROLL10; CUSUM and ROLLZ10 on the same-side-net series) | 1,405 | 50 | −0.048 | −0.080 | n/a | −2.16 | −0.107 | −0.046 (34) / −0.054 (16) |

All seven were already negative on avg R w/o best day at the alarm. Forward outcomes per row are in HOLDOUT.md.

## 6. What the skeptics changed

Two skeptics, each with independent code. The grades did not move; the headline sentence did.

1. **Skeptic 1 (look-ahead, data, regime):** found the level-knowledge mismatch (finding 2 above), the
   first-session alarms (14 of 34) and the survivor gap. Post hoc: a CUSUM given the same level knowledge beats
   B-ROLL10 by +1.18 (1.12 to 1.24). Read like for like as "partial".
2. **Skeptic 2 (statistics):** reproduced −0.44 on its own code and seed; showed the nominal 10% match is not the
   realised match, which halves the like-for-like lead (+1.07-1.15 becomes +0.45-0.66); "3 alarms vs 8.4, fewer than
   chance" became "within chance" (p 0.17); synthetic day-to-day correlation of +0.3 doubles every family's
   false-alarm rate (20-27%).
3. **Why the line stays FAIL and not PROMISING:** the pair and the worlds were fixed before any score; re-picking
   the baseline afterwards would be post hoc; and the alternative reading flips between "partial" and "fail" with
   the matching rule. No reading gets within 0.8 sessions of the 2.0 the bar asked for.
4. **Not checked by either skeptic:** the "as-is rule shape" figures (at the natural 32% false-alarm rate of the
   "−10R since session 16" shape, CUSUM 9.4 vs 11.5 sessions; at the 5% rate of the FOOTRACE-EXIT shape, 15.3 vs
   18.5). Treat as 2-3 sessions at most and probably less; measurement only.

## 7. Configurations tried

**27 in total = 20 pre-registered + 7 post hoc.**

| Stage | Configurations | Other counts |
|---|---|---|
| PREREG / analysts A, B, C | 20 (6 / 6 / 8) | 47 scored runs; 146 calibrated thresholds (+20 reverse transfer) |
| Freeze + holdout | 0 added | 12 HOLDOUT forward statistics, 2 in a bar; scored once |
| Skeptic 1 (post hoc) | +7 (5 level baselines re-matched on real levels, 2 level-aware CUSUM) | 0 new HOLDOUT statistics |
| Skeptic 2 (post hoc) | +0 detectors | 30 world x matching settings on 5 of the 20; 15 leave-one-out rows |
| Integration, write-up | 0 | nothing re-run |

Every finalist is in HOLDOUT.md and FROZEN.md. Nothing is claimed from a post hoc row.

## 8. What this means for MCF's review rules (report only)

- **No rule change is proposed.** FOOTRACE-EXIT, RETIRE-R3, EXIT100, "−10R since admission" and the PRIME-RULES
  probation stay as they are. Any change to them is the owner's.
- **Conflict check.** FOOTRACE-EXIT (>= 15 active days AND >= 30 trades, avg R <= 0, w/o best day <= 0, day t <=
  −1.5) and RETIRE-R3 (>= 20 active sessions, >= 150 trades) are level rules with rep floors. This run gives no
  reason to replace them with a change alarm: the alarms are at best 0.5-1.2 sessions faster and no real alarm
  could be scored. An alarm before the rep floors would be an early-kill verdict (rule 26 guardrail: ask first;
  prior results accel_1222 seqtest, reps2 SPRT, fastdec, and now this run). Nothing here suggests one.
- **What the run does say about reading records:** (i) "the last 10 sessions are below zero" is not evidence that
  something changed: the shape "rolling-10 mean <= 0" fires on 89% of unchanged redrawn setups per 30 sessions, and a rolling average
  of raw R marks low records, not dates. (ii) A single setup's record cannot show a −0.10R fade inside any window
  MCF uses (302 sessions), which agrees with the 155-session figure from the earlier power work. (iii) A break at
  12-02 in any record is the rulebook until shown otherwise.
- **Protected list.** `docs/PROTECTED.md` has no item for FOOTRACE-EXIT, RETIRE-R3 or EXIT100; PROT-21 (the −2R
  latch and −20R halt) appears here only as a dated rule note. No protected item is touched.
- **No-human-on-losing-days rule:** unaffected; no alert, monitor or message is proposed.

## 9. Limitations

1. Block S noise is 40 pre-ARENA sessions of survivors; false-alarm rates under the ARENA rulebook are unknown.
2. Planted steps are cleaner than real decay (a ramp narrows every difference to about zero).
3. HOLDOUT fire dates are 13 sessions in a thin year-end stretch, with reference levels from the old rulebook.
4. Thresholds assume sessions are nearly independent (Live lag-1 −0.05); they fail under positive day-to-day
   correlation.
5. The originals of four classical sources were not opened.
6. The redraw sessions (10-06..12-01) and the fire dates 12-07..12-23 are now spent for these configurations.

## 10. What is salvageable / next step

1. **A cheap, clean tool exists.** Four codes agree, no look-ahead, thresholds stable on Live noise. If the owner
   ever wants a "date of change" mark on a chart, the self-starting CUSUM and Page-Hinkley are the ones to use;
   BOCPD is not.
2. **Bar (b) is unanswered, not failed.** One frozen re-read once the record is long enough (registry row KQ-28),
   with thresholds re-set on ARENA-era noise as a registered step.
3. **Pool where single setups cannot speak.** One setup needs 302 sessions for −0.10R; a family or mechanism
   average is much quieter. Change detection on group averages is registry row KQ-29.
4. **Two measurement gaps this run exposed** are rows KQ-30 (how much conditioning on long-record survivors bends
   panel results) and KQ-31 (day-to-day dependence of session R by family and era, which sets every sequential
   threshold).
5. **A reusable panel:** `data/setup_day.csv`, `setup_idle.csv`, `setups.csv`, `rule_changes.csv` with
   `code/kq07_load.py` (hash-checked) for any later setup x session study through 12-30.

## 11. Files

- `NOTES.md` (this note), `PROPOSALS.md`
- `PREREG.md`, `CONTEXT.md`, `SOURCES.md`, `BUILD.md`, `FROZEN.md`, `HOLDOUT.md`
- `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `SKEPTIC_1.md`, `SKEPTIC_2.md`, `INTEGRATION.md`
- `code/` (panel build, three analyst engines, freeze, the single holdout run, two skeptic engines), `data/`
  (panel, 2.5 MB), `results/` (largest file 3.1 MB). HOLDOUT.md's failure 1 and closing sentence are superseded by
  INTEGRATION.md rows 3, 4 and 11; the file is left as scored.
