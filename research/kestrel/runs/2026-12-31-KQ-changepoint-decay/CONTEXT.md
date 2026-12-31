Educational only — not financial advice

# KQ-07 Change-point detection for setup decay — CONTEXT (dispatcher: dedup + what to build on)

Run 2026-12-31-04 KQ, lane Q. Research only, report only: this run measures a MONITORING TOOL (no setup verdict,
kill rule, filter or gate). 0 configurations tried here; "dispatcher count" = a descriptive count from the KQ-02 panel.
Every number below is **Live** (closed paper lots, run 1), **R after LR8 costs**, unless the line names another source.
**Rule-change note for every figure that spans it:** ARENA rulebook from session 2026-12-02 (1R halved to 0.125% of
equity, −2R per-setup daily stop on closed R in every non-Graveyard account, 400 slots, SHOCK-V, one rulebook);
section 4 lists the rest.

## 0. Verdict of the dedup check

**Overlap about 30% (honest range 25-35%). Not a duplicate. The run goes on.**
- NEW (about 70%): nobody has dated a change inside a setup's own record, compared a change detector's delay and
  false alarms with the existing rolling rules, or run CUSUM / Page-Hinkley / BOCPD on any MCF record (repo-wide grep:
  the only hits for those words are the KQ-07 row itself and one crypto-market sentence).
- COVERED (about 30%): the power arithmetic. Three finished studies already say a setup's own record is too noisy to
  call a LEVEL early (section 1, rows 2-5). A change in level is harder to see than a level, so the prior expectation
  is "low power on single setups". The study must start from that, not rediscover it — and "no lift" is a valid result.
- Flag, not a blocker: 12-29 files mention a "12-28 research hold" to the 12-31 close (research/external/
  strategy_ledger_1229/SCREEN.md); no rule file gives its scope and Kestrel ran on 12-30 / 12-31. This run changes nothing.

## 1. Dedup table

| # | Neighbour (path) | What it answered | Overlap with KQ-07 | What KQ-07 must NOT redo / must reuse |
|---|---|---|---|---|
| 1 | `research/decay_1222/` (DECAY-1222, P06) | AVERAGE fading: slope of future 15-session avg R on past avg R at 5 Friday cutoffs | 10% — same records, different question (how much, not when) | its slopes (section 2a); its loader `load.py` |
| 2 | `research/accel_1222/r1/seqtest/` (12-22) | Sequential EARLY-KILL rules (SPRT, confidence sequence, EB, naive) on the level of avg R; 16 + 4 configs | 30% — same maths family (SPRT ~ CUSUM), but tests "is the mean < 0", not "did the mean move"; firm negative | design effect D ≈ 8, median SD of session-mean R 0.59R, ~155 active sessions to split 0 from −0.10R |
| 3 | `research/reps2/PREREG_SPRT.md`, `sprt.py`, NOTES §4 (11-18) | Two Wald SPRTs (FAILS / WORKS, ±0.20R) with sessions as unit | 25% — a one-sided CUSUM without reset is this SPRT | its error table: at true 0 the block bootstrap gave 10.4% FAIL / 7.0% WORKS vs 3.7 / 3.8% in the Gaussian model |
| 4 | `research/fastdec/` (11-11) | Bayesian sequential demote / promote calls | 15% | demote calls came a median 3 sessions early at 76% precision vs 79% for the plain bar (base rate 69%) |
| 5 | `research/whatworks_1120/retire/REPORT.md` | Walk-forward test of 50 RETIRED-rule configs -> RETIRE-R3 | 15% — it is the source of one baseline | retired setups later −0.129R / lot vs −0.073 for mature setups kept; −0.10 "not a plateau" |
| 6 | `research/factory_tier_1220/NOTES.md` | Call a setup's sessions 16-33 at session 15 / 20 | 10% | no method beat "call everything REMOVE" (5/6, 6/6); only 6 TEST setups |
| 7 | KQ-11 `kestrel/fable_review_1226/tools/positive_control.py` | Plants a CONSTANT edge, times FOOTRACE-EXIT and step 1 | 20% — same harness idea; KQ-07 plants an edge that STOPS | gate timings (2d); the planting recipe; baseline code for FOOTRACE-EXIT |
| 8 | KQ-02 `kestrel/runs/2026-12-28-KQ-shared-day-t/` | Are day t's honest with shared days | 10% — supplies the panel and the placebo method | false-alarm facts (2b); `data/` panel; `code/build_panel.py` |
| 9 | KQ-06 `mcf/analytics/madj.py` `sessions_needed` / `detectable_edge` | Sessions needed to see an edge | 5% — tool to quote | 2e |
| 10 | KQ-09 market-adjusted R | Faster score (market taken out) | 5% — an input series | 2c |
| 11 | Explorer **B59** (open, THEIRS) | Do kept setups fade faster than CHANCE (selection / regression to the mean)? | boundary, see 6 | do not answer |
| 12 | **KQ-21** (open) | Reading a record across a KNOWN rulebook date | boundary, see 6 | do not answer |
| 13 | KQ-19 / KQ-20 / KQ-12 (open) | Re-registered shared-day tool; error bar with a dominant session; market-adjusted gates what-if | boundary, see 6 | do not answer |
| 14 | backlog `ext-sl-1229-slump-column-friday-review` (idea, 12-29) | Display column: share of same-length past stretches of the setup's own record that did worse | 15% — a rolling-style "slump or broken" reading, not built yet | may serve as one more BASELINE detector; do not build the column |
| 15 | PRIME-RULES probation, FOOTRACE-EXIT, RETIRE-R3, −10R since admission | The live rules | they are the baselines | section 3 |

Searched REGISTRY.md, explorer TOPICS.md + INDICATORS.md, 1,319 backlog lines, all research/ folder names and every
.md under research/ and docs/ for the 14 terms in the brief. Backlog: 83 lines mention decay / fading / probation /
slump; only row 14 is a monitoring idea. `research/setup_pulse_1229` / `_1230` are a market gauge (0% overlap).

## 2. What is already known (build on it)

### 2a. DECAY-1222 (`research/decay_1222/NOTES.md`; 46,526 lots, 298 setups, 54 sessions 10-06..12-21, arena + Graveyard)
- Before ARENA a record predicted nothing: slope of future-15-session avg R on past avg R **−0.06** (95% −0.21..+0.09),
  R² 0.002, 540 cases / 175 setups. No past measure did better (w/o best day −0.15, day t +0.01, shrunk −0.24).
- Setups that looked good at a Friday cutoff (avg > 0 and w/o best day > 0; 60 cases): **+0.24R -> −0.05R** per lot,
  40% stayed positive; ~80% of the drop was inside each day type.
- After ARENA (2 cutoffs, ~13 future sessions, added after scoring): slope **+0.28** (SE 0.14), good-looking cases
  +0.24 -> +0.18R, 69% stayed positive. Too young.
- Old Primary book at 11-16: L3-gap-slope-fromopen-FD +0.26 (371 lots, 22 sessions) -> −0.25 (249 lots);
  L3-gap-slope-rsi5hi-FD +0.11 -> −0.49; RW3-gapdn +0.20 -> −0.05; ST7-rsi50dn +0.15 -> −0.41; RW5-heat30 +0.12 ->
  +0.03. (Full stat lines are not in that file; an analyst who cites these setups must print n, sessions, avg R,
  avg R w/o best day, best-day share, day t, avg R w/o top 2 days.)
- **Consequence for KQ-07:** most of what looks like "the edge stopped" in a selected record is regression to the
  mean. A detector that fires after a good stretch ends is expected to fire on noise. The control for that is a
  placebo world (2b), not a story about the setup. (How MUCH of the fading is chance is B59's question.)

### 2b. KQ-02 false alarms and the dominant sessions (`runs/2026-12-28-KQ-shared-day-t/NOTES.md`, BUILD.md)
- Day t (t of the per-session mean R, one number per day) holds about **5%** false alarms at a 5% target when days
  are redrawn one at a time (4.25 / 5.35%; 5.0% at 200,000 worlds). In whole-window worlds that keep days in runs
  across 12-02 it reads about **10%** (9.35-10.7%) against about 6% inside the pre-ARENA window (post hoc).
- Any test on a per-LOT average false-alarms 11-13% (day bootstrap 12.05%, session-clustered t 13.2%, sign flip
  12.0%) because **3 sessions carry 76% of that average's session variance**. Dispatcher count from
  `data/sessions.csv` (variance share of the lot-weighted arena average): **2026-11-25** 69.0% (2,278 arena lots,
  −1,202.4R), **2026-10-15** 3.9% (806 lots, −324.4R), **2026-11-23** 3.6% (965 lots, +65.1R); next 11-12 3.2%,
  11-04 2.6%. Check this list against the builder's panel before quoting it.
- A lot-level t is 4-7x too big (6.6-6.8; 3.9 without 11-25); a setup-day t 1.3x (2.2-2.4x inside one side).
- At 17 sessions the 5% line for a day t is 2.12, not 2.0.
- Setups share days: same side +0.10 / +0.21, same family group +0.29, mostly the market (+0.03 / +0.04 / +0.16 on
  market-adjusted R). 27% of lots are cross-setup twins (same symbol, minute, side).
- **Consequence:** (1) run every detector on ONE NUMBER PER ACTIVE SESSION (session mean R or session sum R with the
  estimator named in PREREG), never per lot; (2) one bad market day (11-25) hits many setups at once, so alarms
  cluster on dates — count alarms per date and report the share on 11-25 / 10-15 / 11-23; (3) false-alarm rates must
  come from placebo worlds built by redrawing whole sessions, not from the textbook ARL formula; (4) name the
  estimator, window and unit in the FAIL line (KQ-02 failed on exactly that prereg gap).

### 2c. KQ-09 market-adjusted R (available)
- Definition: lot R minus side x beta x SPY's return over the holding minutes x entry / |entry − stop|; beta from the
  prior <= 10 sessions' 5-minute returns, shrunk halfway to the leveraged-ETF prior, bounded ±4
  (`mcf/analytics/madj.py` on the trading branch; verbatim copy `runs/2026-12-28-KQ-shared-day-t/code/madj_copy.py`).
- In the KQ-02 panel it is filled on **47,843 of 47,843 lots, all 57 sessions 10-06..12-24** (`r_adjb`, `r_adj1`,
  `mkt_rb`; `setup_day.csv` has `sum_r_adjb`, `mean_r_adjb`). The fable review itself covered 27 sessions (packs from
  11-17); KQ-13 (longer history) is open in name but the KQ-02 builder already produced the columns.
- Arena since ARENA: −0.027R raw, **−0.069R adjusted** per lot (day t −3.95); the market added +0.042R per lot.
  Sessions for +0.05R at 80% power: arena 50 -> 18, one side ~230 -> 31-40, median setup 708 -> 465.
- **Use:** run the detectors on raw R (the owner's number) AND on market-adjusted R as a second, pre-registered
  series. A market regime turn is not setup decay; the adjusted series is the cheap way to tell them apart.
- Sessions after 12-24 need new SPY minutes for the adjustment; raw R needs journals only.

### 2d. KQ-11 gate timings (`fable_review_1226/out/positive_control_out.txt`; Live, resampled sessions since ARENA)
| Planted edge | pass step 1 by 60 / 120 sessions (long; short) | sent to Graveyard first | Graveyard by 60 |
|---|---|---|---|
| 0.00 | 2.5 / 4.8%; 1.7 / 3.0% | 47.8%; 53.9% | 19.2%; 19.2% |
| +0.05R | 8.6 / 16.0%; 3.8 / 7.7% | 20.2%; 28.7% | 9.0%; 10.2% |
| +0.10R | 16.2 / 31.6%; 9.8 / 20.5% | 7.2%; 12.6% | 3.6%; 5.6% |
| +0.20R | 39.0 / 66.0%; 29.8 / 50.9% | 1.4%; 2.2% | 1.0%; 0.6% |
- So FOOTRACE-EXIT takes a NO-EDGE setup out by session 60 only 19% of the time. That is the "slow rolling rule" the
  detectors are compared with — but KQ-11 planted constant edges; nobody has timed any rule on an edge that stops.
- Recipe to reuse: each simulated session draws one real session; lots are real same-side lots of that day minus the
  side mean plus the planted edge; gates read every 5th session. Limits: 17 real sessions, lots drawn independently.

### 2e. KQ-06 sessions-needed tool
- `sessions_needed(sd of the per-day mean, edge)` / `detectable_edge` in `mcf/analytics/madj.py` (trading branch,
  PR #344); quote one with every verdict. Median setup: 708 sessions raw / 465 adjusted for +0.05R at 80% power.
- seqtest's matching figure: median SD of a setup's session-mean R **0.59R**; 0 vs −0.10R needs ~155 active sessions.
- Rough guide (not a result): a mean shift of size d in a series with session SD s needs on the order of
  2·ln(1/alpha)·(s/d)² sessions after the change for a CUSUM tuned to d. With s = 0.59: d = 0.60R ~ 6-10 sessions,
  0.30R ~ 25-35, 0.10R ~ 200+. Only big breaks are findable on single setups; pooled (family / side / book) series
  have smaller s and may be where a detector earns its keep. PREREG should say which sizes it expects to see.

### 2f. How much record there is (dispatcher counts, KQ-02 panel, 57 sessions 10-06..12-24, 306 setups)
| Record | >= 15 active days | >= 20 | >= 25 | >= 30 | >= 40 | >= 15 days and >= 30 lots | >= 20 days and >= 150 lots |
|---|---|---|---|---|---|---|---|
| Arena lots only | 77 | 49 | 31 | 9 | 4 | 75 | 22 |
| Whole record (arena + Graveyard, kept labelled) | 134 | 101 | 65 | 27 | 6 | 132 | 61 |
- Setups with >= 10 active days before 12-02 and >= 5 after: 60; >= 10 and >= 10: 22. Since ARENA only 6 setups have
  >= 15 active days. Median active days per arena setup: 9. Median lots per arena setup-day: 3; 880 of 3,424
  setup-days are one lot.

## 3. The existing rules as precise detectors (baselines to code)

All read at the **Friday-after-close review only** (every 5th session in KQ-11's harness; real Fridays in a replay of
the record), on the record known at that date. "Active day" = a session on which the setup has >= 1 closed lot
(the rule text says "enabled"; journals only show traded days — say so). Day t = mean of per-day mean R / (sd / sqrt(D)),
`mcf/analytics/robust.py day_t` (0 with <= 2 days). Best day = the session with the largest total R.
Code of record: `mcf/report/footrace.py` on `origin/claude/intraday-trading-system-witis4`
(`EXIT_MIN_DAYS, EXIT_MIN_TRADES, EXIT_MAX_T, RARE_SIG_PER_DAY = 15, 30, -1.5, 0.5`;
`RETIRE_MIN_SESSIONS, RETIRE_MIN_TRADES, RETIRE_MAX_WO, RETIRE_MAX_LAST10 = 20, 150, -0.10, 0.0`).

| Baseline | Fires when ALL hold | Record used | Exemptions to code | In force from |
|---|---|---|---|---|
| **B1 FOOTRACE-EXIT** (rule 24) | active days >= 15; lots >= 30; avg R <= 0; avg R w/o best day <= 0; day t <= −1.5 | arena record, identical signals once | rare / day-gated (< 0.5 signals per active day); the 11-20 admissions (`ADMITTED_1120`); Workbench copies with < 15 active days | Friday review of 2026-11-20 |
| **B2 EXIT100** (rule 24; arena before 11-20, On Deck after) | lots >= 100; active days >= 15; avg R <= −0.05; avg R w/o best day <= 0 | same | — | 2026-11-19 (20 setups moved) |
| **B3 RETIRE-R3** (rule 39) | active sessions >= 20; lots >= 150; avg R w/o best day <= −0.10; total R over the last 10 active sessions <= 0 | WHOLE live record, all accounts incl. Graveyard, identical signals once | never a Testing H (ex-Primary) setup; Compass exemption: >= 15 lots per active session AND >= 3 days >= +10R that sum >= +40R | Friday review of 2026-11-20 |
| **B4 −10R since admission** (rule 23, C3-BAR2 demotion) | cumulative R since the admission date <= −10R | record since admission | Primary only; needs an admission date per setup (ledger moves) | 2026-11-18 |
| **B5 PRIME-RULES probation** (owner 2026-11-16) | total R over the last 20 TRADED sessions < 0 AND (that total is below the setup's own worst earlier 20-session stretch OR the −2R latch fired on >= 5 of those 20) -> PROBATION flag; DEMOTE only if it persists 10 more sessions AND whole-record avg R w/o best day <= ~0 | the setup's own record | written for Primary veterans (>= 20 traded sessions); "watch only" for 5-10 weak sessions | 2026-11-16 |
| **B6 plain rolling averages** (the textbook comparison) | rolling mean of the per-session mean R over the last W active sessions <= 0 (W fixed in PREREG, e.g. 10 and 20), read every session | own record | none | not an MCF rule |

Notes for coders:
- B5's "worse than its usual swing allows" is not a formula in any rule file; the reading above (below the worst prior
  20-session stretch) is the owner's own example. The simplest registered form is "last 20 traded sessions' total R < 0".
  The latch part needs per-session closed R <= −2R for the setup (derive from lots; pre-12-02 the latch was not on in
  every account, section 4).
- B4 and B5 were written for Primary, which no longer exists as a role (ARENA 12-02; "Primary is gone" 12-20). Coding
  them on every setup is a what-if of the rule's SHAPE, not a replay of what happened. Label it so.
- The rare-setup exemption needs signals per active day (docs/live/arena_reps.json, trading branch); from journals
  alone use lots per active day as a stand-in and say so.
- Guardrail (rule 26): no detector may be read before **15 active days AND 30 lots**. Give every change detector the
  same floor as B1, so the comparison is "earlier than the rule at equal reps", never "earlier than the reps floor".
- A detector "firing" in this study is a mark on a chart. It moves nothing, and no setup is to be named as "decayed —
  act". Per-setup tables are examples of the tool's behaviour and carry the full stat line.

## 4. Rulebook-change dates inside the Live window that can look like a change point

Source: `research/ledger.jsonl` `effective` dates. The research branch's copy ends at 12-02 (267 entries); the
trading branch's copy has 309 (read with `git show origin/claude/intraday-trading-system-witis4:research/ledger.jsonl`).
Entry counts per effective date (research copy): 10-12 23, 10-20 11, 10-21 15, 10-26 10, **11-12 17, 11-17 29, 11-19 27**,
11-20 11, 11-23 11, 12-02 8.

| Effective | Ledger id (prefix) | What changed | Who is hit | Why it can mimic a break |
|---|---|---|---|---|
| 10-12 | owner-testing-fullday; tod-costs | Testing runs full-day versions of 32 setups | Testing setups | new variant = new record |
| 10-20 | twin-cap-setup-loss | twin block; per-setup −2R daily loss limit in Testing | Testing | left tail of the day cut |
| 10-23 | setup-stop-latch; testing-setup-stop-off (ST-A) | latch defined; per-setup stop OFF in Testing 1 / 2 / Gen (Graveyard keeps −2R) | Testing, Gen | left tail back |
| 10-28 / 10-29 | primary-position-size-4k; primary-setup-daily-stop-2R (ST-P) | Primary slots 160 -> 77; −2R latch in Primary only | Primary | fewer lots; tail cut |
| 10-30 | testing-cost-filter-cf | Testing skips entries with stop-exit cost > 0.15R | Testing 1 / 2 | mix of lots changes |
| 11-12 | lr8-live-cost-model; lr1 / lr3; testing-a-full-universe; generic-cap-30; gen / graveyard sizing; account-halt-300 | LR8 costs booked (panel re-costed on ONE basis, so no step from this); half-day flatten; Testing A full universe; caps 10 -> 30; halt 120R -> 300R | all | universe and cap steps |
| 11-17 | tsz1-testing-sizing; 15 Workbench copies; spyexit; shadow-mode | Testing A-F half-size lots, 2x slots, per-setup cap 100; copies start | Testing A-F | lots per day jump; copies are new ids |
| 11-18 / 11-19 | gy-bench; c3-exit100; c3-rot / rot2; c3-ns5 (Epoch 1); u9-tgt-quote-check; u9-etb-borrow-list | 18 Graveyard setups benched 5 sessions; 20 arena setups moved to the Graveyard; family caps; entry skipped if quote already through target / stop; ETB list | arena, Graveyard, shorts | records change account; bench gaps; entry mix |
| 11-20 | footrace-exit; gy-footrace; stop-rounding | new exit rule; Graveyard leaders / whole-session bench; stop rounding direction | arena, Graveyard | bench gaps; small cost step |
| 11-23 | brake-burst; brake-watchdog; friday-review-1120; remedyq copies | 30 entries / 10 min brake everywhere; 12 moved + 12 retired | all | high-volume setups capped on burst days |
| 11-27 / 11-30 | gyh-v1-v3; rot-b3; etf-stop50; friday-review-1127 | more moves to the Graveyard; half-stop on one ETF setup | arena | account change |
| **12-02** | **arena-u2-rules; arena-shock-v; arena-map; arena-top30-priority; arena-retire-primary-ondeck** | **1R = 0.125% of equity everywhere, 400 slots, −2R per-setup daily stop on closed R everywhere, SHOCK-V, cost filter 0.15R; 26 setups change account; TOP30 priority** | **every non-Graveyard setup** | **the big one: left tail cut and lots per day change for all at once** |
| 12-03 | halt-scale-1202; rot-b4 | fixed −20R halt removed in Testing A-H, per-setup −2R counts closed + open R | arena | tail shape again |
| 12-07, 12-09, 12-10, 12-14, 12-15, 12-17, 12-21, 12-28, 12-29 | friday-review-*; rot-b5..b8; seatfill-*; genmove-1214; wbdeploy-1216; gy-move-1228 | weekly FOOTRACE-EXIT / RETIRE-R3 moves, rotation blocks, seat fills, copies deployed | the setups named | account change; new ids |

- The arena pool's avg R per lot is −0.173 before 12-02 (24,865 lots, 40 sessions) and −0.027 since (6,966 lots, 17
  sessions; before costs −0.124 and +0.005). A detector WILL see 12-02 in pooled series. That is a rulebook step plus
  a market tailwind (+0.042R per lot), not setups getting better or worse.
- Handling to pre-register: mark 12-02 as a KNOWN date; report alarms inside a fixed band around it (and around
  11-12, 11-17, 11-19) separately from alarms elsewhere; or run detectors inside one regime only (W-PRE 10-06..12-01,
  40 sessions; W-POST from 12-02). Do NOT estimate how a record should be read across 12-02: that is KQ-21.
- Account moves do not break a setup's record here (the panel pools accounts per setup), but a move to the Graveyard
  changes its rulebook (different caps, bench rotation, and the Graveyard did not get ARENA-U2). Keep `pool` as a
  label and say which rows are Graveyard.

## 5. Data caveats (KNOWLEDGE.md §7-8, KQ-02 BUILD.md)

- Costs: one LR8 basis for the whole window (journals booked LR8 from 11-12). Locked block: not needed, never read.
- **Source and key:** `git show origin/mcf-data*:journal.db` (10 account branches: mcf-data, -testing, -testing2,
  -gen, -graveyard, -livelab, -explore1, -testingd, -testinge, -testingf; they are NOT fetched in this worktree yet —
  `code/fetch_journals.sh` of the KQ-02 run does it), run_id 1, kind `paper`, closed lots, `mcf.costs.cost_r_lr8`,
  identical signals across accounts once (strategy | symbol | date | HH:MM). Never Shadow (run 3) or what-if (run 2).
- **Reusable panel:** `runs/2026-12-28-KQ-shared-day-t/data/` (`lots.csv.gz` 47,843 lots, `setup_day.csv` 4,525 rows,
  `sessions.csv` 57 sessions to 12-24, `setups.csv`). It reconciles to the fable review to the lot. Sessions
  12-28..12-30 are not in it; a rebuild will show whether the journals have them. If the panel is extended, re-check
  the reconciliation table in BUILD.md first.
- **Half-days:** 2026-11-27 (672 lots, last entry 12:53) and 12-24 (296 lots, last entry 12:52). Fewer lots, afternoon
  setups absent: a quiet or missing session there is the calendar, not the setup.
- **Short bar packs** 12-02 / 12-15: the session was full; only market-adjusted R is touched (SPY patched in KQ-02).
- **Account start dates:** H 10-06, G 10-09, A 10-12, Generator 10-19, Graveyard 10-21, B / C 11-05, D / E / F 11-12.
- **Benched sessions:** whole-session benching (Graveyard foot race from 11-20; GY-BENCH 11-18..11-24 for 18 setups;
  family caps) and rotation mean a setup can be absent for days by rule. Detectors must run on ACTIVE sessions in
  order (as every MCF rule does) and must not read a gap as a drop in activity or as zero R.
- **Version restarts:** a tuned setup is a new id (`-WB<n>`, `-FD`, `-RQ<x>`); 306 ids -> 253 parents. A modify-in-place
  tune restarts the stats under the same id with a ledger entry (ODPREP 11-18). Never chain a copy onto its parent's
  series; treat a ledger-dated in-place version change as a known date (section 4 handling).
- **Dependence:** 21 exact duplicates (`dup`, counted once); 13,108 cross-setup twin lots: alarms on twins are one event.
- **One dominant session:** 11-25 (section 2b). Report every pooled result with and without it.
- **Outliers kept as booked:** 21 lots with |R| > 5 (max +16.63, min −12.38); 24 overnight lots (−11.6R). One such lot
  moves a CUSUM on sums; the per-session mean is the safer unit.
- **Thin days:** 880 of 3,424 arena setup-days are a single lot, so the per-session mean has very unequal variance
  from day to day. Say in PREREG whether sessions are weighted and how.

## 6. Lane boundaries (out of scope here)

| Belongs to | Their question | KQ-07 must not |
|---|---|---|
| Explorer **B59** | How much fading does pure selection produce (shuffle sessions inside each setup), long and short, and how much of the top list's decline is that? | estimate the chance level of fading, or say what share of any setup's or list's decline is selection. KQ-07 may USE shuffled / redrawn sessions only as the no-change world that sets a detector's false-alarm rate. |
| **KQ-21** | Does a within-regime (stratified / regime-demeaned) day t restore 3-8% across the KNOWN 12-02 date, at what power cost, and how many records read differently? | build or grade a regime-adjusted t, or re-read records across 12-02. KQ-07 treats known ledger dates as marked dates (section 4) and looks for UNKNOWN ones. |
| **KQ-19 / KQ-20** | Re-registered shared-day bootstrap; calibrated error bar for a per-lot average with a dominant session | grade the day bootstrap, give a no-edge band for "count of setups above t", or propose an interval for avg R per lot |
| **KQ-12** | FOOTRACE-EXIT / step 1 read on market-adjusted R | re-time the gates on adjusted R as a gate what-if (using adjusted R as a detector INPUT is fine) |
| **KQ-11** (done) | Timing of the gates on a constant planted edge | repeat it; extend only to an edge that stops |
| Owner rules | FOOTRACE-EXIT, RETIRE-R3, EXIT100, C3-BAR2, PRIME-RULES, GY-LIFE; DECAY-SHRINK decision (open) | propose a threshold change, a new exit rule or a shrink change. At most: a report-only column, in PROPOSALS.md. |

In scope: (1) on planted worlds built from real sessions — an edge that stops at a known session — detection delay
and false alarms of CUSUM / Page-Hinkley / BOCPD against B1-B6 at EQUAL false-alarm rates and equal reps floor;
(2) on the real records — where each tool marks a change, how alarms cluster on ledger dates and on 11-25, and
whether a mark is followed by a worse forward stretch than an unmarked record's (walk-forward by date; mind 2a:
forward stretches are noisy and mostly negative for everyone).

## 7. Things the PREREG must settle (carried from failures of neighbouring runs)

1. Unit and estimator named in the PASS / FAIL lines (KQ-02's gap): per-active-session mean R is the default.
2. False-alarm rates measured on redrawn-session worlds, and compared at matched rates; a detector that is "earlier"
   only because it alarms more often is not earlier.
3. 12-02 as a registered boundary from the start; results for W-PRE, W-POST and the whole window kept apart.
4. Reps floor 15 active days / 30 lots on every detector (rule 26). No alarm is a verdict.
5. Raw R and market-adjusted R as two registered series; arena and Graveyard kept labelled.
6. Count every configuration: detector x threshold x drift allowance x hazard rate x series x window. Thresholds
   fitted on earlier dates only; bar t >= max(1.5, sqrt(2 ln N)) for any "lift" claim (rule 33).
7. With and without 11-25; alarms per calendar date; twins counted once.
8. A stated expectation of power from 2e, so "found nothing" can be told apart from "could not have found it".
