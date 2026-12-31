Educational only — not financial advice

# KQ-07 SKEPTIC 1 — look-ahead, data and regime (tries to break the FAIL / INFRA result)

Every number: **Live** (paper run 1 closed lots), R after **LR8** costs, arena setup x active session unless a row says
Graveyard. Block S = redraws of the 40 pre-ARENA sessions (2026-10-06..12-01) of 42 surviving setups; rule changes
inside them (none is "decay"): −2R latch 10-20 / off 10-23, cost filter 10-30, LR8 booked 11-12, half-size lots 11-17,
EXIT100 11-19, FOOTRACE-EXIT 11-20, burst brake 11-23. Real-record figures past 12-01 are under the ARENA rulebook
(2026-12-02: 1R halved to 0.125% of equity, −2R per-setup stop, cost filter 0.15R; halt change 12-03).
Report-only: an alarm is a mark on a chart, never a verdict on a setup; no rule change is proposed.
**Count: 20 registered configurations (unchanged) + 7 POST HOC configurations of mine (finding 1), in no bar.** No
new statistic was computed on the HOLDOUT; I only re-derived what was scored, with the frozen thresholds.

## Verdict of this review
- **The arithmetic holds.** No look-ahead, thresholds and alarms reproduce exactly, the holdout was run after the
  freeze commit, the cost basis is one basis, and the alarms are not the ARENA change, a ledger date, a gap or a move.
- **The headline of bar (a) does not hold as worded.** "The rolling mean is faster" (−0.44 sessions) is true only in
  worlds where every setup is known to sit at +0.10R. With the same information on both sides the sequential test is
  **+1.15 to +1.18 active sessions faster**: bar (a)'s "partial" row, not "fail", and never the 2.0 of "pass".
- Bar (b) INFRA stands. Nothing in the real record supports or refutes an alarm's meaning.

## Findings (most severe first)
| # | Claim tested | Severity |
|---|---|---|
| 1 | "No change-point detector beat the best rolling average" (bar a, −0.44) | **changes the grade's basis** (FAIL by the registered letter; "partial" like for like) |
| 2 | HOLDOUT "chance alarms" and alarm dates mean a dated change | changes a reading (41% of alarms are entry-to-monitoring marks) |
| 3 | Who is monitored (survivors) | changes no number; sharpens a stated limit |
| 4 | No detector used data after its fire day | none found (cosmetic) |
| 5 | Thresholds / alarms / Block S numbers are reproducible from the raw panel | none found |
| 6 | Alarms are the ARENA change, a ledger date, a half-day, a gap, a bench, a config change or a Graveyard return | none found |
| 7, 8 | Holdout scored once from frozen thresholds; LR8 cost basis and source labels | none found |

### 1. Bar (a): the winning baseline was told the true level — POST HOC, 7 extra configurations, in no bar
**Claim tested.** HOLDOUT.md: B-ROLL10 12.90 vs A-PH-d025 13.34, Delta −0.44 (−0.68 to −0.22), "the rolling mean is faster".
**What I ran.** `code/s1_blockS.py`, `code/s1_posthoc.py` with my own engine (`code/s1_engine.py`, written from PREREG
only, DEV rows only, same seeds, same estimators, −0.40R step at session 26, 10% rate).
**Why it matters.** Block S centres every series on its own mean and then adds +0.10R. B-ROLL10 is a level rule
("rolling-10 mean below a line"), so in those worlds it knows where the line belongs. The 12 outside rules are blind
to the level by construction (they compare a setup with its own first 15 sessions). On the real record only **1 of
the 42 setups has a DEV mean at or above +0.10R; 34 are below zero; the mean is −0.107R**.

| Worlds | Baseline | Outside | Delta (95% over 42 series), + = sequential faster | Mine vs theirs |
|---|---|---|---|---|
| Registered (centred at +0.10R) | B-ROLL10 12.90 | A-PH-d025 13.34 | **−0.44 (−0.68, −0.22)** | identical (theirs −0.44) |
| Registered, change rule vs change rule | B-ROLLZ10 14.49 | A-PH-d025 13.34 | **+1.15 (1.09, 1.21)**, all 42 series | identical (theirs +1.15) |
| POST HOC: own-level worlds (no centring), PREREG pick rule | B-ROLLZ10 14.49 (only ROLLZ5 / 10 / 20 are eligible) | A-PH-d025 13.34 | **+1.15 (1.09, 1.21)** | new |
| POST HOC: own-level worlds, B-ROLL10 forced in although uneven | B-ROLL10 14.94 | A-PH-d025 13.34 | +1.60 (0.73, 2.51), 29 of 42 | new |
| POST HOC: registered worlds, CUSUM given the same level knowledge | B-ROLL10 12.90 | S1-CUS-L-k025 11.72 | **+1.18 (1.12, 1.24)**, all 42 series | new |

- In own-level worlds all five level baselines fail PREREG's own even-ness rule (per-series false-alarm p90 > 25%):
  B-ROLL5 28%, B-ROLL10 26% (worst series 52%), B-ROLL20 30%, B-CUM 32%, B-FOOT 35%; shift-invariant rules 14-18%.
- The frozen B-ROLL10 threshold (1.93) on the setups' real levels fires on **57% of setups per 30 no-change
  sessions, not 10%** (34 of 42 series above 25%; correlation with the setup's DEV mean −0.94). The HOLDOUT agrees:
  6 onsets on 267 monitored setup-sessions against 0.93 at the nominal rate. The rates were not matched in practice.
- S1-CUS-L = max(0, S − w/sd − k), k 0 or 0.25 (best of 2 on SELECT: 11.74; the other 11.77); both beat B-ROLL10.
**Severity: changes the grade's basis.** By the registered letter (pair picked in centred worlds) bar (a) is FAIL and
I do not re-grade it. But the result is an information mismatch, not "rolling beats sequential". Like for like the
gain is +1.15 to +1.18 active sessions (about 2 calendar sessions) on a 12-14 session median delay: bar (a) "partial",
which with (b) INFRA reads PROMISING in the PREREG table. **My numbers for the write-up: +1.15 (1.09, 1.21) like for
like; −0.44 only against a baseline that knows the level; 2.0 is not reached under any reading; small drops stay
invisible to everything.** HOLDOUT.md failure 1 and its closing sentence contradict its own failure 5: reword them.

### 2. 41% of the HOLDOUT alarms fired on the first session the setup could be monitored
**What I ran.** `code/s1_regime.py`: every X1, 10%, `repeat` = 0 HOLDOUT alarm of the 20 configurations joined to the
panel. **Mine:** 14 of 34 alarms sit on the setup's first monitored session (base rate over the 267 monitored
setup-sessions: 10.1%, so 3.4 expected). B-FOOT 8 of 13, B-ROLL10 3 of 6, both BOCPD alarms 2 of 2.
**Theirs:** HOLDOUT.md notes this for the one BOCPD alarm only.
An alarm on session 16 says "this record was already low when the reps floor let the detector speak"; it carries
no date. The whole-day placebo keeps these marks (a setup reaches session 16 in the shuffled worlds too), so the
placebo p values are not inflated, but B-ROLL10's "chance alarms 4.4" are mostly this entry effect, not noise
crossings. **Severity: changes a reading, no grade.**

### 3. Survivorship in who is monitored
**Mine (`s1_regime.py`):** of the 193 arena series that started by 11-09 (idx 24), 45 reached 15 DEV sessions (42
also pass the lot floor); their mean R over their first 10 active sessions is −0.069R. The 148 that did not: −0.140R;
the 81 of those later found in the Graveyard: **−0.247R**, median 9 active sessions. Of the 50 series monitored in the
HOLDOUT, 15 left for the Graveyard afterwards and 21 had their last arena session before 12-23.
**Theirs:** the limit is stated in words, without numbers. The monitor never saw the fastest failures (the live rules
cut them at a median 9 sessions, before the 16-session floor) and Block S noise is that of the better-behaved quarter.
**Severity: no number changes; the limit is larger than the text suggests.**

### 4. Look-ahead: none
**What I ran (`code/s1_lookahead.py`).** For each of the 75 arena series with >= 16 sessions, X1 and X2, every value
after session t (returns and lot counts) was replaced with junk and the analysts' own detector code re-run.
**Result:** the statistic at t moved by exactly 0.0 for all 20 configurations (the test can fail: a statistic that
peeks one session ahead moves by 67). X2 rebuilt on the panel cut at 12-01 and at 12-11 equals the full-panel X2
(difference 0.0): same-date rows only. Clip, frozen reference and self-starting score are coded as registered.

### 5. Reproduction from the raw panel: exact
| Item | Mine | Theirs |
|---|---|---|
| Onsets, arena, X1 + X2, 10%, whole record, 20 configurations | 217 | 217 (0 only-mine, 0 only-theirs; statistic differs by <= 0.0001, file rounding) |
| X1 onsets by band | DEV 83, ARENA 11, HOLDOUT 41, after 12-23: 7 | same rows |
| CAL threshold B-ROLL10 / B-ROLLZ10 / A-PH-d025 / A-CUS-S-k025 / B-BOC-l60-L10 | 1.931928 / 3.011043 / 5.642632 / 5.907451 / 0.469002 | 1.93193 / 3.01104 / 5.64263 / 5.90745 / 0.469002 |
| CONFIRM false-alarm rate, same five | 9.81% / 9.88% / 9.81% / 9.91% / 9.98% | 9.81% / 9.88% / 9.81% / 9.91% / 9.98% |
| RMD20 on EVAL, same five | 12.90 / 14.49 / 13.34 / 13.42 / 16.47 | 12.90 / 14.49 / 13.34 / 13.42 / 16.47 |
| Monitored setup-sessions DEV / ARENA band / HOLDOUT | 333 on 40 / 48 on 26 / 267 on 50 (15-26 per date) | same |
My loader asserts idx <= 39 and `arena_era` = 0 before any threshold is computed. **Severity: none.**

### 6. Alarms are not the ARENA change, a ledger date, a gap or a move
**Mine (`s1_regime.py`), HOLDOUT, X1, 10%, 34 alarms on 16 setups and 13 dates:**
| Possible cause | Alarms with it | Expected from the base rate of the 267 monitored setup-sessions |
|---|---|---|
| Config changed under the same id within 3 active sessions | 0 | 0.1 |
| Account move within 3 active sessions | 1 | 2.0 |
| Return from the Graveyard since the last arena session / any earlier Graveyard time | 0 / 0 | 0 / 1.1 |
| Benched session since the last active one (all 42 benched setup-sessions are Graveyard) | 0 | 0 |
| Gap of 3+ calendar sessions before the alarm | 1 | 1.8 |
| Half-day (12-24 is after the last fire date) / short bar pack (12-15) | 0 / 4 | 0 / 3.1 |
- Alarms per date against ledger entries effective that date: correlation **−0.29** (13 dates); busiest dates 12-09
  and 12-18 (5 each; 1 and 0 ledger entries), as in HOLDOUT.md.
- ARENA band 12-02 / 12-03 / 12-04: 4 / 1 / 5 alarms = theirs; 8 are level rules, 2 are the two BOCPD L5 settings,
  none from CUSUM, Page-Hinkley, Shiryaev-Roberts or the ROLLZ rules.
- The detectors' own input shows no step at 12-02: mean frozen z after warm-up −0.10 in DEV (338 setup-sessions) and
  −0.07 on 12-02..12-30 (376), sd 1.05 and 1.01. For the 27 series with >= 8 active sessions on each side, session-mean
  R moved −0.015R to −0.047R (difference −0.032R, t over series −0.8) and the sd fell (median ratio 0.84: the −2R stop).
  BUILD's "arena lots −0.173R before, −0.030R since" is a change in which setups trade, not a step inside the series.
- 33% of the forward-window setup-sessions (12-08..12-30) are in the thin stretch 12-21..12-30. **Severity: none.**

### 7. Scored once, from frozen thresholds
Read-only `git log` / `show` / `diff` / `reflog` only (the brief asked for the history order; nothing state-changing).
- Order (UTC): PREREG commit fdbb4ded 10:07:28 -> first analyst result file 10:11 -> freeze commit 9b68b1e8 10:34:49
  -> merge of the remote branch 10:34:53 -> first file with idx >= 40 detector output 10:35 -> holdout commits 10:41:58.
- At the freeze commit the alarm files hold DEV rows only (max fire idx 38 / 38 / 39). Thresholds in the scored alarm
  files equal the frozen files (largest relative difference 1.4e-8). All 29 files in `frozen_hashes.json` are
  unchanged; the only code change after the freeze is the added `holdout_fix.py`. One pass of 7 steps is logged.
- Limit: file times resolve to one minute, so "pushed before the run" is shown to the minute. The panel (with
  post-ARENA rows) was built before PREREG, which quotes counts by date; no detector output existed. **Severity: none.**

### 8. Cost basis and labels (`code/s1_costs.py`)
- `setup_day.csv` equals the lot file aggregated once per identical signal (4,701 rows, lot counts equal, mean R
  within 0.00005). All 48,897 counted lots carry a cost above zero; raw R equals the journal's broker R in every lot.
- No step at 11-12 (journal basis change; earlier lots re-costed): within setup and exit type, 5 sessions each side,
  median stop-exit cost 0.061R vs 0.057R (16 setups, 7 lower after), target 0.023R vs 0.023R, flatten 0.023R vs
  0.025R. The all-lot mean (arena 0.061R before 11-12, 0.035R after) falls with the exit mix, not the basis.
- No step at 12-02: arena cost per lot 0.035R vs 0.033R since ARENA. Every table carries Live + LR8 and the ARENA
  note; Graveyard is separate; no Shadow, Session replay or 2-year number is used. **Severity: none.**

## What the next stage should carry
1. Keep the registered grades (bar (a) FAIL by the letter, bar (b) INFRA) and state beside them: **like for like the
   sequential tests are +1.15 to +1.18 active sessions faster (intervals 1.09 to 1.24); the registered −0.44 compares a
   rule that knows the level with rules that do not; 2.0 is not reached either way.** FAIL or PROMISING on the verdict
   line is the synthesis stage's call; my evidence is for "partial" on bar (a).
2. 14 of the 34 HOLDOUT alarms are first-monitored-session marks and carry no date; add finding 3's survivor numbers.
3. Count to quote: 20 registered + 7 post hoc (skeptic 1) = 27 configurations; 0 new HOLDOUT statistics.

## Files and reproduction
`code/s1_engine.py` (independent engine); `s1_lookahead.py`, `s1_blockS.py` (2 min), `s1_posthoc.py` (3 min),
`s1_regime.py`, `s1_costs.py` (needs scratch `/tmp/kq07/panel/lots.parquet`) -> `results/s1_*.json`, `s1_onsets.csv`.
Run with `PYTHONDONTWRITEBYTECODE=1 python3 code/<file>` from the run folder. No scratch of mine is left. Nothing committed.
