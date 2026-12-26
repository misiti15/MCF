Educational only — not financial advice

# Fable review of MCF, 2026-12-26: better points of focus and attention

Independent read of the whole project (owner request 2026-12-26). Research and review only: nothing was changed, no
orders, no owner message. The locked block 2024-11-01..2025-02-28 was never read; Alpaca / MarcoFlow were not called.

## In plain words
1. Before costs, the arena's trades since 12-02 are a coin flip: +0.005R per trade. Costs (0.032R) make it −0.027R.
2. The setups do not differ from each other in any way the data can see. Last half's winners did no better this half.
3. So the leaderboard, the foot race and the nightly top-10 are mostly ranking luck, and weekly reshuffles reset the clock.
4. One setup with a real +0.05R edge would need about 900 sessions to prove itself. A +0.20R edge needs about 60.
5. What a day makes is mostly market direction: longs and shorts cancel each other (−0.87 link between the two).
6. The fastest honest fix is measurement: score every trade against the market's own move, and judge ideas in groups.
7. The edge has to come from new information (news, filings, events), not more recombining of price indicators.
8. A lot of machinery runs with no reader: 124 open items, 1,310 backlog ideas, queues built to never run dry.
9. Three look-ahead traps were found this month; about 70 scripts read the same risky journal field and are unchecked.
10. Nothing here asks for a rule change tonight. Two items need your yes (points 2 and 4 below).

**Source and basis for every number marked [F]:** Live (paper), closed lots of run 1 read from the `mcf-data*` journals
(tip of 2026-12-26), R after costs on the LR8 basis (`mcf.costs.cost_r_lr8`), identical signals counted once, 47,822
lots 2026-10-06..12-24, 57 sessions. "Arena" = Testing A–H + Setup Generator (no Graveyard). "Since ARENA" = 12-02..12-24,
17 sessions, 6,966 lots, 200 setups. Scripts: `analysis/` in this folder (no configurations tuned; descriptive cuts only,
about 25 tables looked at, so single cells below are leads, not findings).
**Rule changes inside the windows:** ARENA 12-02 (one rulebook, 1R = 0.125% equity, −2R per-setup stop), HALT-SCALE 12-03,
lineup moves 12-03 / 12-09 / 12-15 / 12-21. Numbers before and after 12-02 are different rule regimes and are kept apart.

## Where the R goes (question 1)

| Cut, Live, since ARENA [F] | Lots | Total R | Avg R | Before costs | Avg w/o best day | Day t |
|---|---|---|---|---|---|---|
| Arena, all | 6,966 | −188.8 | −0.027 | +0.005 | −0.042 | −1.10 |
| Longs | 3,551 | −264.5 | −0.074 | −0.042 | −0.105 | −1.72 |
| Shorts | 3,415 | +75.7 | +0.022 | +0.054 | −0.017 (best day 169%) | −0.57 |
| Generator longs | 2,588 | −141.3 | −0.055 | −0.018 | −0.093 | −1.36 |
| Hand-built longs | 963 | −123.2 | −0.128 | −0.106 | −0.162 | −2.46 |
| Generator shorts | 1,440 | +144.0 | +0.100 | +0.135 | +0.031 (best day 74%; w/o top 2 days −0.034) | −0.30 |
| Hand-built shorts | 1,975 | −68.3 | −0.035 | −0.005 | −0.084 | −0.95 |
| Gap-down short-fade families (L3, RW3, RW5, RW7) | 1,273 | −80.2 | −0.063 | −0.031 | −0.120 | −1.09 |
| Testing H (the scoreboard) | 744 | −43.8 | −0.059 | — | −0.083 | −1.72 |
| Graveyard (for scale only) | 3,956 | −401.1 | −0.101 | −0.046 | −0.117 | −1.80 |

- **Before ARENA the arena lost −0.173R per lot (24,865 lots, −0.124 before costs)**; since ARENA −0.027. The big step
  was the rulebook and the lineup clean-out, not a found edge: the before-cost figure went from clearly negative to zero.
- **Side:** every long group loses; the only green line is Generator shorts, and it is negative without its top 2 days.
- **Families:** the protected gap-down core is no longer earning. L3 / RW3 / RW5 / RW7 lots: +154.3R on 2,063 in
  10-06..11-19 (w/o best day +0.037), **−1,206R on 2,147 in the 7 sessions 11-20..12-01** (the WB4 / RQa copies ran at
  −0.85 to −0.93R per lot), −80.2R since ARENA. `L3-gap-slope-fromopen-FD` since ARENA: 158 lots −16.7R, avg −0.106,
  w/o best day −0.183, day t −1.41.
- **Time of day:** nothing stable. 12:00–13:00 entries −0.113 (767 lots), 10:00–10:30 −0.108 (648, day t −2.91);
  13:00–14:00 +0.078 (1,167; best day 63%). Longs before 10:00: −0.487 on 119 lots. Leads only.
- **Exit mix:** stops 27% of lots at −0.94R, targets 20% at +0.67R, 15:56 flatten 46% at +0.23R. Win rate 49.9%, avg
  win +0.67R, avg loss −0.73R; 24% of lots end at −1R or worse, 9.6% at +1R or better. The median target sits 0.83R
  away. With that shape the book needs about 52–55% winners to break even and gets 50%. Lots with a target: −0.052;
  without: +0.003 (shorts without a target +0.131 on 907, longs with a target −0.121 on 1,277). This is a description,
  not a cause (setups differ), and earlier exit research was a clean null (giveback_1119: 0 of 3,836).
- **The day's result is market direction.** Daily long R and short R: correlation −0.69 on totals, **−0.87 on per-lot
  means**. A one-side book's daily swing is about 60R on ~200 lots; if lots were independent it would be about 12R.

**The single biggest lever not being worked:** MCF has no standard way to separate "the market moved" from "the setup
picked well", and no source of information beyond price and volume bars. The first makes every verdict slow and noisy;
the second is why about 1.3M + 80,700 + 66,000 configurations of the same inputs keep returning zero before costs.

## Top 5 points of focus

### 1. Stop judging single setups; judge mechanisms in groups, on market-adjusted R
- **What:** make two numbers standard in every table: (a) market-adjusted R per lot (the lot's R minus what the same
  side of SPY, scaled by the stock's beta, made over the same minutes), and (b) a pooled estimate per mechanism tag
  (family × side × day-type), with single setups shrunk hard toward their group.
- **Evidence [F]:** true spread between setups since ARENA is about **0.012R** (random-effects estimate on 64 setups
  with ≥ 30 lots; spread of z-scores 1.03 where 1.00 is pure noise; 1 setup above +2, 3 below −2). Odd-vs-even-session
  rank correlation of setup avg R: **+0.02** (49 setups); first half → second half: −0.15, and the 24 first-half
  winners made −0.025 afterwards vs +0.033 for the losers. All arena, 57 sessions: −0.03 and −0.10. This agrees with
  decay_1222 ("ignore the record fits best") and Kestrel-M v0 (rank corr +0.015).
- **Payoff:** verdicts that mean something. Whole-arena pooled, +0.05R per lot shows at t = 2 in about 22 sessions; a
  one-side book or a family needs 130–280 sessions raw, because of the market swing that adjustment removes.
- **Effort:** small–medium (one shared function + bars already stored; report-only columns). **Owner decision:** no
  for the report columns; yes before any promotion rule uses them (C3-BAR2 / path-to-live wording).

### 2. Slow the churn: fewer new seats, longer stays, frozen cohorts
- **What:** treat each batch of new setups as a frozen cohort that is scored as a group at a fixed date, instead of
  weekly ins and outs.
- **Evidence:** 57 of the 200 setups trading since ARENA were first seen after 12-02 (25% of lots) [F]; 50 in and 34
  out in 14 sessions (research/explorer/TOPICS.md A31); the week of 12-21 was "the first week of a new lineup" again
  (research/bdi/sat_1226/NOTES.md). Only 6 of 200 setups have ≥ 30 lots and ≥ 15 active days since ARENA [F]. A
  median setup (7 lots per active day, active 41% of sessions, day swing 3.6R) needs about **920 sessions** for a
  +0.05R edge at t = 2, 230 for +0.10R, 57 for +0.20R [F]. FOOTRACE-EXIT at t ≤ −1.5 and the nightly top-10 pick are
  therefore sorting noise in both directions.
- **Payoff:** stops resetting records; frees the nightly / Friday effort spent on moves that cannot be told from luck.
- **Effort:** none to build; it is a cadence choice. **Owner decision: yes** (touches ROT / FOOTRACE / GEN-WEEKLY
  cadence and "consistency over churn" 11-20, which it supports; conflict check against the playing-time rule 11-03).

### 3. Point new-idea work at new information, not new combinations of bars
- **What:** the next setups should each start from a fact the bars do not hold: a headline stamped during the session,
  an intraday filing, a scheduled forced trade, a borrow change, an options-implied move.
- **Evidence:** before-cost R is +0.005 on 6,966 lots [F]; outside setups made +0.5 bp before costs vs 5.8 bp cost
  (research/outsider_1222/REPORT.md); who moves is predictable (2–17x chance), which way is ~1.2 : 1
  (research/movehunt_1209/REPORT.md); MCF's own signals add nothing to a meta-model (steady_1201/round5; Kestrel-M v0).
  Generator output since ARENA: longs −141.3R on 2,588, shorts +144.0R on 1,440 but −0.034 w/o its top 2 days [F].
- **Payoff:** the only route to a before-cost edge big enough to see (≥ 0.15–0.20R per lot) in weeks, not years.
- **Effort:** medium (Alpaca news from 2026-04-29, EDGAR timestamps; Kestrel lanes H and Q can carry it).
  **Owner decision:** no (research direction inside C3-MECH).

### 4. One leak-proof research harness, then re-check what the leaderboard rests on
- **What:** a single point-in-time feature and baseline builder with automatic leak tests (REGISTRY KM-06), used by
  every swarm; then a one-time audit of older studies that used the risky inputs.
- **Evidence:** three look-ahead faults in December: `trades.meta` rewritten at exits (research/kestrel/model/PLAN.md
  addendum A), the same-symbol-day random baseline (research/bdi/sat_1226/NOTES.md "Process lesson"), half-day bar
  files 12-02 / 12-15 (explorer A17). About 70 scripts under research/ and mcf/ reference the trades `meta` field
  (grep count, not audited). The Primary-candidates "picked the night before" record is recorded for 13 sessions and
  **rebuilt for 44** (docs/live/primary_candidates.json `picked_before_basis`): its +47.9R on 468 lots since ARENA
  (avg +0.102, w/o best day +0.034, best day 73%) should be read with that in mind.
- **Payoff:** each of the ~24 swarm runs a day stops rebuilding features by hand; fewer false leads reach the owner.
- **Effort:** medium, once. **Owner decision:** no.

### 5. Make the session start and its safety nets boring
- **What:** fix the start path and the two nets that do not work before adding anything else to the schedule.
- **Evidence (research/explorer/2026-12-24-A-ops-schedule/NOTES.md):** GitHub's schedule started trading on 0 of 17
  sessions (median 10 h late); 12 of 17 starts on time, all by hand-over or Claude task; session-guard checks 5 of 697;
  watchdog cap hit before the close on 14 of 17 sessions (~860 minutes per account uncovered); borrow record 0 of 17
  on time, 5 never; options-watch saved 0 of 150 scans; long-hold weekly orders 33 of 33 and 36 of 37 unfilled.
- **Payoff:** no measurable R today (late starts cost +1.5R, range −30 to +29), but this is the gap between a paper
  system and an autonomous one, and it corrupts evidence (missing borrow days, half-day bars).
- **Effort:** medium (ACCEL-LATESTART alarm ships 12-28; the relay clock needs 7 fixes). **Owner decision:** no for
  housekeeping; the watchdog cap and any outside scheduler would be yours.

## Stop or shrink (recommendations only; several are owner-standing work)
- **Queues that are built to grow.** Each Explorer / Kestrel run must add ≥ 3 new topics: 89 open Explorer rows, 26
  open Kestrel rows, 1,310 backlog entries (553 parked, 320 rework, 301 idea, 5 live), 124 open rows in OPEN_ITEMS.md
  (14 with October due dates, 18 November). Suggest: runs add a topic only when it beats one already open; close
  OPEN_ITEMS older than 30 days in bulk with a one-line outcome.
- **Indicator Explorer (one swarm per indicator, 6 a day).** Its target is next-bar direction for Hunch; Hunch v2's own
  report calls its +0.50 pp "label accuracy, not a trading edge" (research/hunch/v2_1209/REPORT.md). Owner asked for
  it on 12-23, so this is a flag, not a stop: finish the queue, write the synthesis, do not extend.
- **Explorer-A process studies** past A12: most of A13–A43 are audits of machinery whose output (single-setup
  verdicts) point 1 says cannot be trusted yet. Keep A17, A22, A23, A26, A38, A42 (data and rule integrity); park the rest.
- **Saturday backlog re-test:** 400 runnable entries, 66 scored, 333 skipped for no lab module, 0 passes this week
  (sat_1226 §1). Shrink to the entries with a module.
- **Weekly Graveyard Workbench:** 76 configs + 4 two-year runs → 6 copies, 0 deploy passes (commit 89ccb4527a). The
  Graveyard is −2,159R on 15,991 lots, avg −0.135, day t −5.5 [F]; tuning its members is the lowest-odds work in MCF.
- **Nightly Primary-candidates re-pick and per-setup "monitor" rows:** informative as a display, but a top-10 of 22
  eligible setups picked on ≤ 17 sessions is not evidence (point 1). Keep the page; stop treating its R as a result.
- **Rules that look costly, flagged only (rule 26 / protected items; no action proposed):** PROT core "gap-down short
  fades" has not earned since 11-20 (table above) — the protection guards a record that rests on two October/November
  days (research/whatworks_1120/REPORT.md); and the STOP2 item "no earlier exits on gap-down short fades" sat on all
  three real hand-backs on 12-22 (sat_1226 §3: H +8.5 → −7.2R, F +8.4 → −14.3R, C +9.4 → +0.8R). One week is a
  diagnosis, not evidence; the prior null (giveback_1119) still stands.
- **Rules that pay for themselves:** the −2R per-setup stop (net 32.5R saved 12-03..12-24, sat_1226 §3) and the spread
  gates (PROT-01; explorer A9). Leave them alone.

## Kestrel aim (question 5)
**First, in this order:**
1. **KQ-06 minimum-detectable-effect tool + KQ-02 shared-day correlation** — do together, on market-adjusted R (see
   "missing" 1). Everything else is read through this.
2. **KM-06 point-in-time feature library with leak tests** — before any more model versions.
3. **KH-02 mid-session single-stock news** — new information with a timestamp; direction is the open question.
4. **KH-07 intraday SEC filings** — same reason; dilution has a mechanism and a side.
5. **KH-06 big down-moves on SPY-up days** — the owner's 12-22 goal, asked from the move catalogue rather than setups.
6. **KM-08 who-moves ranker** — size is the one thing that predicts; needed by 3–5 and by "missing" 4.
7. **KH-03 crypto → crypto-linked equities** — cheap, clear mechanism, 24-hour data.
8. **KM-01 predict the move, not R** and **KM-05 gross vs cost split** (this review already gives the pooled answer
   for KM-05: +0.005R before costs since ARENA).
9. KH-04 repeat movers, KH-05 afternoon movers, KH-08 move-rich days, KH-01 loading signature.

**Low priority:** KQ-03 leaderboard haircut (answered above: the between-setup spread is ~0.012R, so almost nothing
survives; run only as a one-page confirmation), KM-03 within-setup ranking, KM-07 abstention, KM-10 shadow labels,
KM-04 2-year pretraining (heavy; the 2-year fit has not predicted Live), KM-09 (free, just wait for 20 sessions),
KQ-01 volatility forecasts, KQ-04 time-of-day normalisation, KQ-05 dealer gamma (data unknown), KQ-07 change points
(nothing to detect while the edge is zero), KQ-08 mutual-information triage (keep only with the size target).

**Missing from the registry (0 hits in REGISTRY.md / TOPICS.md):**
1. **Market-adjusted R as the standard score** (lane Q tool): per-lot R minus beta × SPY over the holding minutes;
   re-state the leaderboard, family tables and Kestrel-M's label on it. Why: −0.87 long/short daily link; one-side day
   swing 60R vs ~12R if independent [F]. Report-only; it is a measurement, not a hedge (hedge promotions stay on the
   Stop list).
2. **Partial-pooling model of edge by mechanism** (lane Q/M): family × side × day-type × information source, setups
   shrunk to their group; output = which mechanism groups, if any, differ from zero, and how many sessions each needs.
3. **Positive-control test of the pipeline** (lane Q): plant a synthetic +0.05 / +0.10 / +0.20R setup in the Live
   journals' noise and run arena → foot race → path-to-live step 1 on it. How often does it pass, how long does it
   take, how often is it sent to the Graveyard first? Gives the honest answer to "can this pipeline find a winner".
4. **Sell or buy the size forecast instead of guessing direction** (lane H): for names the 09:50 who-moves score
   flags, compare the realised move with the option-implied move for that day. options_1206 tested options as an
   overlay on setups (0 of 206), not this; check its files first. Data availability is the first gate.

## Is the pipeline able to find a winner? (question 3)
- **Not at a +0.05R edge, at today's counts.** Median setup: ~920 sessions for t = 2 (1,800 for 80% power); busy
  setup (21 lots a day): ~790. +0.10R: ~230. **+0.20R: ~57 sessions (≈ 3 months)** [F]. The gate's step 1 (≥ 15 active
  days, ≥ 60 lots, day t ≥ 1.5, w/o best day > 0; research/arena_1130/PLAN.md §5) will pass a zero-edge setup by luck
  a few percent of the time and, with ~200 seated, will produce false contenders at about the rate it has (6
  contenders, 1 "winning" in docs/live/primary_candidates.json). Steps 2–4 (4 frozen weeks, 15-session rehearsal, 20
  more sessions) are the real protection and should stay exactly as strict.
- **What speeds it up honestly:** (1) market-adjusted R (removes the common swing; biggest gain at family / side
  level); (2) pooled mechanism tests (whole arena: 22 sessions for +0.05R); (3) frozen cohorts instead of rolling
  moves; (4) aiming at larger edges (information events) rather than more small ones; (5) long history for the
  *mechanism* (dead tickers in, 2025-04-03..04-11 out, locked block untouched) with Live as confirmation, not the
  other way round. What does **not** speed it up: more seats, more accounts, more setups, earlier kills.

## Risks (question 4)
- **Look-ahead:** see point 4. Also every "random baseline" in older BDI / scout / 12-09 swarm work used the biased
  same-symbol-day design; results that leaned on "beats random" there need the corrected baseline.
- **Cost realism:** paper fills copy the quote; LR8 has no size term (12% of entries exceed the displayed quote at 10x
  size, explorer A21); no borrow fee; the average cost charged since ARENA is only 0.032R per lot [F]. The true gap
  to real money is unknown and is at least as large as the whole before-cost result. A24 (real-fill check, design
  only) is the right next step when a contender exists; not before.
- **Regime mixing:** 267 ledger entries in 11 weeks (133 in October, 126 in November, 8 in December). December is the
  first month a clean sample could even form; almost every pre-12-02 statistic mixes rule sets.
- **Blow-up path:** the 11-23 week lost −1,352R on 4,613 arena lots, most of it copies of one family in 7 sessions
  [F]. ARENA's −2R stop addresses it; a twin / copy explosion is the pattern to watch (twin cap blocked 0 since 12-05).
- **Ops:** point 5. Trading depends on a human or Claude task starting the run each morning.
- **Storage:** journals and poll logs live in git; the repository is 20.9 GB and grows ~59 MB a session (explorer A20).
- **Reporting drift:** the weekly post leads with "more setups green than red" (52 vs 39) in a week the arena lost;
  setup-count green/red is the kind of comfort number the 11-18 guardrail on green % warns about.

## What I could not check
- Real-money costs, borrow fees and fill quality (paper only).
- SPY's daily path in December against the long/short split (Alpaca not called); the "market drifted up" reading is
  from sat_1226 and the post.
- The 2-year backtest and screen engines, the Generator's grammar and the Session-replay engine: read about, not re-run.
- Whether any of the ~70 scripts that read the trades `meta` field actually used a post-exit value: counted, not audited.
- How the 44 rebuilt Primary-candidate sessions were rebuilt (the report module is not on the research branch).
- Usage cost per scheduled task; the task list was read only in part (Kestrel M/H/Q, rotation, Explorers, usage guard).
- Graveyard internals, Compass, Hunch live scores, long-hold results, crypto: outside the time available.
- The random-effects and power figures use 17 sessions; they are rough by nature and should be redone by KQ-06 / KQ-02.
