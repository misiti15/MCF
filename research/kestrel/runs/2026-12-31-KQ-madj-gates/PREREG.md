Educational only — not financial advice

# KQ-12 PREREG: gate verdicts read on market-adjusted R (positive-control what-if)

Run 2026-12-31-KQ-madj-gates, KESTREL lane Q. Written 2027-01-01, BEFORE any gate or simulation was run on these
data. Report only: FOOTRACE-EXIT and the path-to-live gate are owner rules; this study proposes no change to them.

What was looked at before writing (data shape only, no gate, no simulation): session list, lot counts per session and
side, column names, activity profiles, side means and sds of the three scores, share of leveraged / inverse ETF lots.
Configurations run so far for this study: 0 (the data build ran 2 pack builds, see DATA_README.md in scratch).

## 1. Question

KQ-11 planted synthetic setups with a known after-cost edge in the Live arena's own noise and read the two gates on
raw R. It found the gates slow and lossy for small true edges (a +0.05R setup is sent to the Graveyard first 20-29%
of the time; a +0.20R setup needs a median 80-120 sessions to pass). KQ-09 built a market-adjusted score with less
noise. Nobody combined them. If the SAME gates, with the SAME thresholds and reps floors, read market-adjusted R:

1. how much sooner do true edges pass,
2. how many fewer true edges are wrongly sent to the Graveyard,
3. does the false-pass rate of a zero-edge setup stay where it is?

## 2. Mechanism, and when it should NOT work

- Definition used here (KQ-09, `mcf/analytics/madj.py`, corrected 12-27): market-adjusted R of a lot =
  lot R (LR8, after costs) minus side x beta x SPY return over the lot's holding minutes x entry / |entry - stop|.
  Beta is per symbol, fitted on the 10 PRIOR sessions only (5-minute returns vs SPY, shrunk 50% to a prior, bounded
  -4..+4; prior = signed leverage for the 62 known leveraged / inverse ETFs, else 1.0). Columns `mkt_rb`, `r_adjb`.
  This is NOT the "market-adjusted R" of research/replay_filter_1227/PREREG.md line 53 (lot R minus the same-side
  session mean). The two are never mixed here.
- Why it should shorten verdicts: for a setup that picks names, the market's swing during the hold is noise shared
  by every lot on that day. Removing it cuts the variance of the day mean, so the day-clustered t moves away from
  zero sooner in both directions (control variate / event-study market model: variance x (1 - rho^2)).
  Live figures (arena, 12-02..12-31, 21 sessions, 8,040 lots; rule changes in section 4): corr(lot R, market part)
  0.50; lot sd long 0.869 raw -> 0.747 adjusted, short 0.850 -> 0.743 (variance x 0.74-0.76).
- Why the gain should be modest per setup: the gates read ONE setup with a median 3.3 lots per active day, so most
  of its noise is its own. KQ-09: median setup 708 -> 465 sessions for +0.05R (about a third fewer), against
  50 -> 18 for the whole arena. Pre-registered expectation: sessions-to-pass fall by a quarter to a third; at the
  60-session look much of the wait is the reps floor (15 active days, 60 lots), which adjustment cannot shorten.
  "No lift" is a valid result.
- When it should NOT work, or would mislead:
  1. A setup whose edge IS market timing (Compass-gated, day-type, index-direction setups). The adjustment subtracts
     its edge; the adjusted gate would under-pass and over-exit it (Treynor-Mazuy / Henriksson-Merton bias).
  2. Leveraged / inverse ETF lots (452 of 8,040 = 5.6%: 366 long, 86 short; 36 symbols). Their R is almost all
     market, beta is large and path-dependent, stops truncate the pass-through; the adjusted score of such a lot
     is mostly beta-estimation error.
  3. A change of null, not of precision: in this window shorts were helped by the tape. Real Live side means
     (arena, 12-02..12-31): longs raw -0.084R, adjusted -0.077R; shorts raw -0.017R, adjusted -0.073R. Reading real
     short setups on adjusted R moves their centre down by 0.056R. The simulation removes this by de-meaning
     (section 5); the real-record read (section 7) shows it.
  4. Real edges drift. accel_1222/r1/varred (NOT FIRM, 5 configurations, Live 10-06..12-21) found the SPY-over-hold
     control variate cuts variance (multiplier 1.54, CI 1.33-1.83, 56 held-out setups) but did not predict later raw
     avg R better (rank correlation 0.31 -> 0.09-0.15), drift being ~39% of forward error against 28% for sampling
     noise; its own conclusion was that the adjusted number "does NOT shorten the reps gate". A planted edge is
     constant by construction, so this study measures only the precision gain and will overstate the benefit on
     real, drifting setups. This is stated with whatever result comes out.

## 3. Outside method and sources

Full notes: SOURCES.md in this folder. No source could be opened full-text in this run (hosts blocked); every
statement there is a search-result excerpt, a secondary summary or marked not verified. Methods borrowed:

- Control variate / CUPED (Deng, Xu, Kohavi, Walker, WSDM 2013): variance x (1 - rho^2); unbiased for any FIXED
  coefficient; never use a covariate the treatment can affect. Our coefficient is a prior-sessions beta (fixed for
  the judged lots); our covariate is contemporaneous SPY, valid only if entries do not predict SPY (point 2.1).
- Market-model abnormal returns (MacKinlay, JEL 1997): estimation window outside the event window.
- Size and power by planted abnormal returns (Brown and Warner, JFE 1985): draw real returns, plant a known
  effect, count rejections; with nothing planted the rejection rate must stay at nominal. KQ-11 is this design
  with gates in place of a t-test; KQ-12 keeps it and changes the score.
- Both error types side by side (Harvey and Liu, JF 2020); repeated looks inflate false passes (Johari, Pekelis,
  Walsh): adjustment should not change that mechanism, so the zero-edge pass rate should stay put at each horizon.
- KQ-06 calculator (`sessions_needed`, `detectable_edge` in `mcf/analytics/madj.py`): quoted beside each headline
  row; no new calculator is written.

Not run: a CUPED "optimal theta" fitted on earlier sessions. SOURCES.md does not support it as worth a
configuration: at lot level the fixed beta is already at the optimum (observed variance ratio 0.748 against the
1 - rho^2 bound 0.749, theta* about 1.0). Counted as 0 configurations.

## 4. Data, source labels, windows, filters, rule changes

- Source label for every real number: **Live (paper), LR8 after costs** (`mcf.costs.cost_r_lr8`; journals not
  rewritten). Every simulated number: **simulation on Live lots**. Nothing here is a backtest, replay or shadow.
- Files (scratch, not in git; built by the unchanged KQ-09 / fable_review_1226 tools, see DATA_README.md there):
  `/tmp/claude-0/-home-user-MCF/451dd3f9-a8cb-5396-a60b-719d5d5b19d3/scratchpad/kq12/madj.parquet`
  (25,020 non-dup lots, 31 sessions 11-17..12-31; key = (acct, id)) and `lots.parquet` (49,389 lots, 61 sessions).
  The KQ-09 headline numbers reproduce on 12-02..12-24 (raw -0.027 / day t -1.10; adjusted -0.069 / -3.95).
  Packs read: `packs_full/` (12-02 and 12-15 topped up), never `packs/`.
- Filters (identical to KQ-11): `dup` False, `acct != "graveyard"` (arena only), `date >= 2026-12-02`.
- **Primary window P** = every session since ARENA with market-adjusted lots: 2026-12-02..2026-12-31, 21 sessions,
  8,040 lots (3,802 long, 4,238 short); 100% have an adjusted value; 27 lots use the prior beta only.
  Smallest day-side pool: 51 long lots (12-29), 30 short lots (12-24). 12-24 is a half day.
- **Reproduction window R** = the KQ-11 window 2026-12-02..2026-12-24, 17 sessions, 6,966 lots (3,551 long,
  3,415 short).
- Not used: 11-17..12-01 (10 sessions, old rulebook: different 1R size, halt and stop rules), the Graveyard, and
  sessions before 11-17. KQ-10's panel (runs/2026-12-31-KQ-partial-pooling, 61 sessions with an adjusted value) is
  noted as available; it is not needed because the question is about the current rulebook.
- Locked block 2024-11-01..2025-02-28: not read (journals start 2026-10-06).
- Rule changes inside the windows (code-branch ledger), to be printed beside every table: ARENA-U2 rulebook
  12-02 (first session of both windows); HALT-SCALE 12-03; lineup moves / rotations 12-03, 12-07, 12-09, 12-15,
  12-17, 12-21, 12-28, 12-29, 12-30; Friday-review exits effective 12-07, 12-14, 12-21; half day 12-24.
  The noise pool therefore mixes lineups; it is one rulebook from 12-03 on (12-02 had the fixed -20R halt).

## 5. Simulation design (simulation on Live lots)

Step 0, exact baseline. Run the UNCHANGED `fable_review_1226/tools/positive_control.py` (2,000 sims, seed 7) on
`lots.parquet` cut to date <= 2026-12-24. It must print 176 profiles (median active rate 0.35, 3.3 lots per
active day) and the KQ-11 table (out/positive_control_out.txt).

Then a new paired engine, specified so two people can code it independently and agree within Monte Carlo error.

**Scores.** Three per lot: raw `r`, adjusted `r_adjb` (point-in-time beta), adjusted `r_adj1` (beta = 1).

**De-meaning.** Within the window in use, each score is de-meaned by ITS OWN side mean over the whole window
(long lots by the long mean of that score, short lots by the short mean), so a zero-edge setup has expectation 0
on every score. Means removed (computed by the code; these are the values expected):

| window | side | raw `r` | `r_adjb` | `r_adj1` |
|---|---|---|---|---|
| P 12-02..12-31 | long | -0.0839 | -0.0772 | -0.0783 |
| P | short | -0.0172 | -0.0732 | -0.0695 |
| R 12-02..12-24 | long | -0.0745 | -0.0776 | -0.0764 |
| R | short | +0.0222 | -0.0606 | -0.0542 |

(Live, LR8 after costs. So the real adjusted Live mean is about -0.075R per lot on both sides; the pooled arena
record in P is raw -0.049R, w/o best day -0.063R, day t -1.80; adjusted -0.075R, w/o best day -0.083R, day t
-4.10; best-day share undefined because total R is negative.) In noise worlds that change the pool (halves, ETF
lots excluded) the means are recomputed on that pool.

**Activity profiles** (as KQ-11). For every real (setup id, side) in the window: active = distinct sessions with a
lot, lots, first date; seated = window sessions on or after its first date; keep seated >= 8;
rate = active / seated, lpd = lots / active. Window P gives 198 profiles (94 long, 104 short; median rate 0.30,
3.3 lots per active day); window R gives 176 (80 long, 96 short). Profiles come from setups still trading, a
selected population (KQ-07).

**One simulated world** (side S, 250 sessions), base noise world W0:
1. Draw one profile uniformly from the profiles of side S. It is fixed for the world.
2. For session s = 1..250: the setup is active with probability `rate`. If active: k = max(1, Poisson(lpd));
   draw one real session d uniformly from the window's sessions (with replacement across s, so the real market
   day is kept); draw k lot INDICES uniformly with replacement from the real lots of side S on day d (all arena
   setups pooled). If that pool is empty the session records nothing.
3. The world stores, for each active session, the k lots. Every score is read from those same lots: day sum of
   the de-meaned score, plus k x planted edge.
4. The path is always generated to 250 sessions (no early stop), so every configuration and every edge is read on
   identical draws. This is the paired design: the only thing that differs between configurations is the score
   the gate reads; the only thing that differs between edges is the constant added.

**Planted edges** (R per lot, after costs, added equally to every score): 0, +0.05, +0.10, +0.20, +0.30 (the
KQ-11 grid) plus -0.10 (added here, descriptive only: are true losers still caught as fast).

**Gates** (identical to KQ-11; read at every 5th session = the Friday review, once active days >= 15).
With day sums a_j, day lot counts n_j, N = sum n, tot = sum a, avg = tot / N, best day b = the day with the
largest day SUM, wo = (tot - a_b) / max(N - n_b, 1), day means m_j = a_j / n_j,
t = mean(m) / (sd(m, ddof 1) / sqrt(days)); an undefined t fails both gates:
- PASS (path-to-live step 1 core): active days >= 15, N >= 60, avg > 0, wo > 0, a_b < 0.5 x tot, t >= 1.5.
  First review where it holds = pass session. (C10, pile-up, latch and shrunk sub-checks are not simulated.)
- EXIT (FOOTRACE-EXIT): active days >= 15, N >= 30, avg <= 0, wo <= 0, t <= -1.5, and no pass at or before that
  review. First such review = exit session. As in KQ-11 the path continues after an exit.
- Where a configuration reads two scores, each gate computes all its quantities (including which day is best)
  on its own score.

**Outputs per side x edge x configuration x world**: pass by 20 / 40 / 60 / 120 / 250 sessions; median sessions
to pass (">250" if under half pass); "Graveyard first" (exit session earlier than pass session, or exit and never
pass); Graveyard by 60 and by 120; for edges 0 and -0.10 also exit by 60 / 120 / 250. For every configuration
against C0: the paired difference in each percentage with its Monte Carlo standard error
sqrt((p10 + p01 - (p10 - p01)^2) / n) (p10, p01 = shares of worlds where only one of the two fires) and a 95%
interval. Beside each headline row: `sessions_needed` (KQ-06) for that edge from the simulated sd of the
setup-day mean on each score.

**Sims and seeds.** W0: 10,000 worlds per side. Every other noise world: 4,000 worlds per side.
Generator: `numpy.random.default_rng([20261231, w, side_index])` with w = noise-world number below and
side_index 0 = long, 1 = short; worlds drawn in sequence. Reference draw order inside a world: profile index
(`integers`), 250 activity uniforms (`random`), 250 Poisson counts, 250 day indices (`integers`), then lot indices
session by session. An independent implementation need not match bit for bit; it must match every percentage
within 3 Monte Carlo standard errors.

Expected Monte Carlo error: a rate near 3% has SE 0.17 points at 10,000 worlds (0.27 at 4,000); a paired
difference with 2% discordant worlds has SE about 0.14 points (0.22 at 4,000); a paired difference near 30-40%
rates has SE at most about 0.5 points (0.8 at 4,000).

## 6. Configurations, counted

Gate configurations (what the gates read): **6**.

| id | PASS reads | EXIT reads | role |
|---|---|---|---|
| C0 | raw | raw | baseline (KQ-11 reproduced in the same worlds) |
| **C1** | adjusted, point-in-time beta | adjusted, point-in-time beta | **PRIMARY** |
| C2 | adjusted, beta = 1 | adjusted, beta = 1 | secondary (does the beta fit matter) |
| C3 | adjusted, point-in-time beta | raw | secondary (faster passes only) |
| C4 | raw | adjusted, point-in-time beta | secondary (exit on the cleaner score only) |
| C5 | raw AND adjusted both pass at the same review | raw AND adjusted both exit at the same review | secondary (both-must-agree, the market-timer safeguard) |

Noise worlds (how the noise is drawn; these are not gate configurations): **8**.

| w | world | what changes against W0 | configurations read |
|---|---|---|---|
| 0 | W0 base | window P, design of section 5 | C0-C5 |
| 1 | WR reproduction | window R (17 sessions, 176 profiles) | C0, C1 |
| 2 | W1 days in runs | sessions come in blocks of 5 consecutive real sessions: at s = 1, 6, 11, ... draw a start index uniformly from the window; session s uses real session (start + (s - 1) mod 5) mod 21 (wraps around); inactive sessions still use up their day | C0, C1 |
| 3 | W2a first half | pool = 12-02..12-15 (10 sessions), own side means; profiles from all of P | C0, C1 |
| 4 | W2b second half | pool = 12-16..12-31 (11 sessions), own side means; profiles from all of P | C0, C1 |
| 5 | W3 lots of one real setup-day together | on an active day, pick ONE real (setup, side S, day d) cell with probability proportional to its lot count, then draw the k lots with replacement from that cell only (30% of real cells hold one lot, so this repeats lots: deliberately harsher than reality; truth lies between W0 and W3) | C0, C1 |
| 6 | W4 leveraged / inverse ETF lots excluded | drop lots whose symbol is in `madj.ETF_BETA` (452 lots) from pools and profiles; side means recomputed | C0, C1 |
| 7 | W5 market-timer stress | half the edge is market timing, see below | C0, C1, C5 |

Total: 6 gate configurations; 19 configuration x world cells (6 + 2 + 2 + 2 + 2 + 2 + 2 + 3), each read for
2 sides x 6 edges; plus the unchanged KQ-11 script once (step 0); plus the descriptive real-record read
(section 7). W2a / W2b are date halves with nothing fitted on either (beta is already prior-sessions only), so no
purge is needed; they test whether the result is one fortnight's market.

**W5, the honest stress** (one world, pre-registered secondary). The planted edge e is split: e / 2 is the usual
constant; the other e / 2 is earned THROUGH the market. Each drawn lot i gets an extra raw return
c x |mkt_rb_i| with c = (e / 2) / mean(|mkt_rb|) over side S in window P, so its average is e / 2 and it is
larger on big SPY moves (a setup that is on the right side of the market while it holds). Because this part is
delivered as market exposure, the adjustment removes it: raw score = de-meaned raw + e / 2 + c x |mkt_rb_i|;
adjusted scores = de-meaned adjusted + e / 2. True raw edge = e; the adjusted gate sees e / 2. Edge 0 is
unchanged. The fully-timed case (all of e through the market) needs no run: the adjusted gate sees a zero-edge
setup by construction.
Pre-registered prediction: in W5, C1 passes edge e about as often as it passes e / 2 in W0, is slower than C0 for
e >= 0.20, and sends MORE true edges to the Graveyard than C0; C5 (both-must-agree) limits the extra exits at the
price of slower passes.

## 7. Real-record read (separate, descriptive; no verdict on any setup)

One snapshot, Live, LR8 after costs, arena setups (by setup id, all arena accounts pooled), record
12-02..12-31 only. This is NOT the official gate record (the Friday review uses its own record and sub-checks)
and proposes nothing for any setup. For each setup with >= 15 active days and >= 30 lots, on raw, `r_adjb` and
`r_adj1`: lots, active days, avg R, avg R w/o best day, best-day share (blank when total R <= 0), avg R w/o top
2 days, day-clustered t, and whether the PASS core and the EXIT conditions of section 5 hold on that score.
Summary: counts of setups meeting PASS / EXIT on each score and how many flip, split by side (the short-side
shift of 0.056R from point 2.3 is expected to show here), with `sessions_needed` for +0.05R on each score for the
median setup. Setups are listed by id with their numbers only. RW7-gapdn-bounce-early-short-FD is an open owner
card and gets no comment. This is not the WK-01 "KQ-12" table (week_review_1231/WEEKEND_TASKS.md, a label
collision: real exit candidates incl. RETIRE-R3 / GY-LIFE); that deliverable is not produced here.

## 8. Primary metric and the bar for the tool (fixed now)

One primary configuration: **C1 against C0 in W0**. One primary metric: **the paired rise in pass-by-60-sessions
at a planted +0.20R edge, averaged over the two sides** (KQ-11 raw: 39.0% long, 29.8% short).
All tests below are paired differences C1 - C0 in the same worlds.

- **S1 size preserved (W0, each side):** zero-edge pass-by-60 and pass-by-120 each rise by no more than +0.5
  points, and the upper end of the paired 95% interval is no more than +1.0 point. (KQ-11 raw: 2.5% / 4.8% long,
  1.7% / 3.0% short; +0.5 is 10-30% of the base rate and about 3 Monte Carlo SEs.)
- **S2 speed (W0):** primary metric >= +8.0 points, and each side >= +5.0 points. Why 8: a 25% cut in sessions
  makes "adjusted by 60" equal "raw by about 80", which on the KQ-11 curves is +8 to +11 points; 8 points is
  about a quarter more true +0.20R setups through within a quarter of a year.
- **S3 fewer wrong exits (W0, each side):** at +0.05R, "Graveyard first" falls by at least 25% of its C0 rate
  (KQ-11 raw: 20.2% long, 28.7% short, so about 5-7 points).
- **S4 robustness:** in each of WR, W1, W2a, W2b, W3, W4 (mean of the two sides): the S2 difference is above 0,
  the S3 difference is below 0, and zero-edge pass-by-60 and pass-by-120 rise by no more than +1.0 point on
  either side (looser because 4,000 worlds).

Verdict:
- **PASS** = S1, S2, S3 and S4 all hold.
- **PROMISING** = S1 holds, AND the primary metric is >= +4.0 points with each side's paired 95% interval above
  0, AND +0.05R "Graveyard first" falls by >= 12.5% on each side, AND the S4 signs and size limit hold in at
  least 5 of the 6 robustness worlds.
- **FAIL** = anything else. If S1 fails it is reported as "FAIL (size)" whatever the speed gain.
- **INFRA** = step 0 does not reproduce the KQ-11 table (identical output expected; accepted if every
  percentage is within 3 binomial SEs at n = 2,000), OR C0 in WR differs from the KQ-11 table by more than 3
  combined SEs in more than 3 of the 70 percentage cells or by more than 5 SEs in any cell, OR fewer than 15
  sessions or an empty side pool in window P.

W5 is not part of the bar. It is reported beside the verdict as the boundary of validity, whatever the verdict.
A PASS or PROMISING verdict means only "the market-adjusted read is worth showing next to the raw read as
evidence for the existing owner decisions D1 / D2 (fable_review_1226/TASKS.md)". It is not a gate change.

## 9. Multiple testing

- One primary configuration (C1), one primary metric (section 8), one primary world (W0). S1, S3 and S4 are
  guards on the same comparison, not extra chances to pass: all must hold.
- Secondary gate configurations C2, C3, C4, C5: each tested on the primary metric against C0 in W0 (paired,
  two-sided), Holm-adjusted across the 4 at 5%. C2 is also compared with C1 directly (descriptive).
- Everything else (other edges and horizons, median sessions, -0.10R rows, W5, the real-record read) is
  descriptive and labelled so.
- Monte Carlo error is small by design and is not the binding uncertainty: all market-day variation comes from
  21 real sessions. WR, W2a and W2b are the check on that, not the p-values.

## 10. Known limits, reported whatever the result

1. Only 21 real sessions (17 in the reproduction window) carry all the market-day variation, one month, one
   rulebook, several lineup changes; 12-02 had the old fixed halt; 12-24 is a half day.
2. The planted edge is a constant, beta-free and the same every day: the best case for the adjusted score. W5 is
   the one stress for market timing; drift is not simulated (accel_1222 varred is the counter-evidence, point 2.4).
3. De-meaning makes "zero edge" mean zero on each score separately. On real records the two scores have
   different centres (shorts 0.056R lower on adjusted R in this window), so a real switch would also move which
   setups sit above zero; the simulation cannot price that, the real-record read only describes it.
4. Lots in a simulated setup-day are drawn from all arena setups of that side (W0) or from one real setup-day
   with repeats (W3); real setups sit in between. Activity profiles come from surviving setups (KQ-07).
5. C10, pile-up, latch and shrunk sub-checks of step 1 are not simulated, so real pass rates are lower on both
   scores. The shrunk estimate and C3-BAR2 non-overlap record are not modelled.
6. Beta is an estimate: 27 lots on the prior only; SPY move is taken at minute closes, not the fill second; the
   12-02 and 12-15 packs were topped up from a later Alpaca pull.
7. Sources in SOURCES.md were read as excerpts only.
8. Overlaps to keep apart: Explorer B67 (same mechanism on history, open; this run should be cited there so it
   is not duplicated), B26 (per-setup market split, not done here), WK-01 step 2 (same label, different table).

## 11. What is NOT proposed

- No change to FOOTRACE-EXIT, the path-to-live gate, RETIRE-R3, GY-LIFE, the reps floors (15 active days,
  30 / 60 lots) or any threshold. Nothing here shortens a reps gate or makes an early-kill verdict (rule 26).
- No verdict, exit, move or promotion for any setup. D1 / D2 are not re-proposed.
- No config, setup, exit, workflow or trading-code change; no orders; no PR. A gate change is the owner's
  decision, with the conflict check and consistency-over-churn applying.
