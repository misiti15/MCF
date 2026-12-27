Educational only — not financial advice

# Fable review 2026-12-26: focus and task list

Built from STRENGTHS.md (what works) and REVIEW.md (what to fix), same folder. Numbers are Live (paper), LR8 after
costs, arena = Testing A–H + Setup Generator, "since ARENA" = 12-02..12-24 (17 sessions, 6,966 lots), unless a line
names another source. Rule changes in the window: ARENA 12-02, HALT-SCALE 12-03, lineup moves 12-03 / 12-09 / 12-15 / 12-21.

**Class A** = done without asking (research, measurement tools, leak audits, docs, Kestrel registry; nothing on the
trading path). **Class B** = needs the owner's yes (setups, exits, sizing, seats, filters, rules, accounts, protected
items, the live path, anything on the rule-26 ask-first list). No B item was acted on.

> **Corrected 12-27** (skeptic review of `mcf/analytics/madj.py`, PR #344; fix PR #345): (1) beta is now per symbol, point in time (prior sessions only), shrunk to a signed prior = the leverage of known leveraged / inverse ETFs (TQQQ +3, SQQQ −3, ...; 415 arena lots since ARENA are in such ETFs, 355 lots now carry a negative beta that the first run set to 0), else 1.0; (2) "sessions needed" is now sized for 80% power at a two-sided 5% test (1.96 + 0.84 = 2.80) instead of t = 2 (~50% power), so every count roughly doubles; (3) units checked: `edge` and the sd are both R per lot averaged within a session (per-day mean), so no conversion was needed (finding refuted; now stated in the code). Old numbers are struck, not deleted. Source: Live (paper), arena, 12-02..12-24, 17 sessions, 6,966 lots, LR8 after costs, same journals (tips 12-25/26) and packs; `out/madj_out_1227.txt`; old run `out/madj_out.txt` (unchanged).

## In plain words
1. Protect what works: the ARENA rulebook, the −2R stop, the spread rules, the cost model. No changes proposed to any of them.
2. Measure better: the new market-adjusted score and the "sessions needed" number are built and merged as tools.
3. The promotion gate was tested with planted winners and is sound; it is slow only for small edges.
4. The feared data leak was traced: the journal is fine, one parsing habit was the problem, and a safe reader now exists.
5. Seven decisions are yours (below). The two that matter most: longer stays for setups (D2) and showing the new score (D1).

Code: PR #344 https://github.com/misiti15/MCF/pull/344 (merged 2026-12-26, squash ded8564a4c; 1,258 tests passed locally, CI check green). Research: commits 2f4f155066 (registry claim), d21860bfee (this folder).

## Focus, in order
1. **Keep the floor.** Loss rate −0.173 → −0.027R per lot, worst day −1,202R → −125R, −2R stop +32.5R: the rulebook is
   the strength. Consistency over churn (owner 11-20).
2. **Judge on the market-adjusted score, in groups.** One-side verdicts in ~~about 15-20 sessions instead of about 120~~ **~31-40 sessions instead of ~230** (80% power; corrected 12-27, see task 1).
3. **Aim new ideas at direction and new information** (who-moves is in hand at 2-17x; which-way is not), sized for an
   edge of +0.20R or more, the size the gate can actually confirm in months.
4. **Give seated setups time.** A true +0.05R setup is retired before it passes 20-29% of the time; churn makes it worse.
5. **Make the morning start boring** (first review, point 5): owner decision D6.

## Task list (ranked)

| # | Class | Task | Goal | Evidence | Payoff | Effort | Status |
|---|---|---|---|---|---|---|---|
| 1 | A | Market-adjusted R tool (Kestrel KQ-09) | Separate "the market moved" from "the setup picked well", per lot | Long/short daily link −0.87; one-side day swing 60R | Sessions for +0.05R: ~~arena 25 → 9, shorts 118 → 15, longs 122 → 20~~ **corrected 12-27 (80% power, per-symbol point-in-time beta with leveraged / inverse ETF prior): arena 50 → 18, shorts 232 → 31, longs 239 → 40** | M | **done** — `tools/build_madj.py`, `tools/madj_stats.py`, `out/madj_out.txt`; library `mcf/analytics/madj.py` in PR #344 (merged, squash ded8564a4c); corrected 12-27 in PR #345, `out/madj_out_1227.txt` |
| 2 | A | Positive-control test of the pipeline (KQ-11) | Would the gates find a planted winner? | REVIEW "Is the pipeline able to find a winner?" was an estimate | +0.20R: passes within 60 / 120 sessions 30-39% / 51-66%, wrongly retired 1-2%; no-edge passes 2-3% | S | **done** — `tools/positive_control.py`, `out/positive_control_out.txt` |
| 3 | A | Sessions-needed calculator (KQ-06) | One shared "how long until we can tell" number | Done ad hoc per study (A39, A43) | Every verdict can carry its error bar | S | **done** — `sessions_needed` / `detectable_edge` in `mcf/analytics/madj.py` (PR #344), columns in `tools/madj_stats.py`; corrected 12-27 (PR #345): 80% power default (was t = 2, ~50%) |
| 4 | A | `trades.meta` leak audit + safe reader | Find every study that could have leaked the outcome | Kestrel-M v0 +0.61 fake rank correlation; "about 70 scripts unchecked" | Entry fields are intact (100% of lots); the trap is one parse habit; 35 scripts read entry fields, **1 old trap** (bdi/eu1103/open/latency.py, low impact), 1 already fixed | M | **done** — `tools/meta_audit.py`, `tools/meta_static.py`, `out/meta_*.txt`; `mcf/research/meta.py` in PR #344 |
| 5 | A | Strengths review | Find what works, with evidence | Owner request 12-26 | STRENGTHS.md | M | **done** — STRENGTHS.md, `analysis/s1_strengths.py`, `out/s1_strengths_out.txt` |
| 6 | A | Kestrel memory and registry | Swarms start from the corrected facts; no repeat work | KNOWLEDGE.md said "meta is rewritten" (wrong); KQ-06/09/11 were open | 3 rows closed, 3 new rows (KQ-12..14), 8 knowledge lines | S | **done** — research/kestrel/KNOWLEDGE.md, REGISTRY.md |
| 7 | A | Glossary: "Market-adjusted R", "Sessions needed", how to read `trades.meta` | Same words everywhere | docs/GLOSSARY.md had BETA1 only on the dashboard | Fewer mixed-up numbers | S | **done** — PR #344 |
| 8 | A | Market-adjusted R for 10-06..11-16 (KQ-13) | All 57 sessions on the new score | Packs in this session start 11-17 | Family table on the whole record | M | **not started** — needs the Live-session bar storage download; registry row KQ-13 open |
| 9 | A | Gates read on market-adjusted R, as a what-if (KQ-12) | How much faster / fewer false exits? | Tasks 1 + 2 | Evidence for D1 / D2 | S | **not started** — registry row KQ-12 open |
| 10 | A | Re-run bdi/eu1103/open/latency.py with the safe reader | Close the one trap found | Task 4 | Low (a descriptive spread table) | S | **not started** — flagged only; the 11-03 journals are needed |
| 11 | A | Point-in-time feature library with leak tests (KM-06) | One builder for every swarm | REVIEW point 4 | Fewer false leads | M | **partial** — the safe meta reader is its first brick; the library itself is Kestrel-M's open row |
| 12 | A | `tests/test_poll_log.py::test_overhead_and_size_on_a_live_sized_universe` fails under load | Stable test suite | Failed once in the full run, passes alone (timing test) | Housekeeping | S | **not started** — noted for the code owner |
| 13 | B | Show market-adjusted R in the nightly brief / Friday review | D1 | | | S | owner |
| 14 | B | Longer stays / frozen cohorts | D2 | | | none | owner |
| 15 | B | Undisturbed seats for the watch list | D3 | | | none | owner |
| 16 | B | Direction ("tide") research scored on the book | D4 | | | M | owner |
| 17 | B | Protected gap-down core: leave or review | D5 | | | none | owner |
| 18 | B | Morning start and safety nets | D6 | | | M | owner |
| 19 | B | Research queues: stop growing by rule | D7 | | | none | owner |

## Owner decisions (drafts for the Decision Desk; none applied)

**D1 — Show the market-adjusted score next to R in the nightly brief and Friday review?**
Recommendation: **Yes - add one line to the scorecard (arena, longs, shorts, Testing H: raw avg R and market-adjusted
avg R with day t), and no new leaderboard column.** Evidence (Live, since ARENA): with SPY's move over each trade's own
minutes taken out, a one-side verdict needs about ~~15-20 sessions instead of about 120~~ 31-40 sessions instead of about 230 (80% power; corrected 12-27) for a +0.05R edge, and the daily
long-versus-short see-saw falls from −0.87 to −0.37. On this score the arena is ~~−0.072R per lot (day t −4.05)~~ −0.069R per lot (day t −3.95; 12-27) against
−0.027 raw: the market helped by about ~~+0.045R~~ +0.042R per lot this month. What changes: one extra scorecard line
(`mcf/report/c3score.py`), computed from bars already stored; nothing about which trades are taken, and it is not used
for promotion or demotion unless you say so later. Your 11-18 note that the leaderboard already has many columns is
why this is a brief line, not a column.

**D2 — Give seated setups longer, fixed stays (frozen cohorts) instead of weekly ins and outs?**
Recommendation: **Yes - score each batch of new setups as a group at a fixed date (suggest 20 sessions after
seating), and run FOOTRACE-EXIT on a setup only from 20 active days instead of 15.** Evidence: in the planted-winner
test a real +0.05R setup is sent to the Graveyard before it can pass 20-29% of the time and a +0.10R one 7-13%
(2,000 simulations per row, Live noise since ARENA); 57 of the 200 setups trading since ARENA were first seen after
12-02, and only 6 have ≥ 30 lots and ≥ 15 active days. What changes: the Friday review's exit threshold and the cadence
of GEN-WEEKLY / rotation moves; no setup, exit or sizing change. May conflict with the playing-time rule (11-03, low-
activity setups rotate every ~2 sessions) and FOOTRACE-EXIT (11-19): this would amend both.

**D3 — Keep the four watch-list setups in their seats, untouched, for the next 20 sessions?**
Recommendation: **Yes - no move, tune, copy or bench for GEN-261019-10 (Testing F), RW6-ns2-up3-short-FD (C / F),
GEN-261029-06 (G) and GEN-261020-09 (D) until 2027-01-26; then judge them on raw and market-adjusted R.** Evidence
(Live, since ARENA): GEN-261019-10 119 lots +0.132 avg, +0.041 w/o best day, +0.008 w/o top 2 days, market-adjusted
~~+0.082~~ +0.081; RW6 107 lots +0.185 / +0.094 / +0.059, adjusted ~~+0.032~~ +0.033; GEN-261020-09 adjusted ~~+0.143 (day t 2.16)~~ +0.138 (day t 2.10; 12-27), raw
+0.015. None meets a promotion bar (best-day share 60-75%; with 35 setups two or three such records are expected by
luck), so this is "do not disturb", not a promotion. What changes: these four are skipped by rotation, Workbench and
the Friday exit for 20 sessions. The promotion hold stays on.

**D4 — Let direction research be scored on the whole book's "tide" payoff (research only)?**
Recommendation: **Yes - research and shadow only; no live day-type switch.** Evidence (Live, since ARENA): shorts made
+0.238R per lot on the 5 SPY-down days (1,409 lots) and longs +0.134 on the 5 up days (1,738 lots); the wrong-side
lots on those days lost −0.420 and −0.278; on the 7 flat days both sides lost. So a 09:50 direction reading that is
right modestly more often than not would be worth more than any single setup. This is on your rule-26 ask-first list
(day-type switches). Prior results: breadth-based afternoon direction lost after costs in all 24 configurations
(research/daytype_1127/REPORT.md, 2-year backtest) and regime steering failed (+0.073R a day, t 2.04, against a bar
of +0.5R and t ≥ 3.46; research/regsteer_1126/REPORT.md). Those are the odds, which is why this is a question: the ask is only to score existing 09:50 readings (Compass,
Hunch, breadth) against this payoff on one table (Kestrel row KQ-14). What changes: nothing live.

**D5 — Review the protection on the gap-down short core (PROT-06 / PROT-07: L3, RW3, RW5) now?**
Recommendation: **No - leave it; the change guard is not met.** Evidence: the guard asks for a full-tenure avg ≤ 0
AND avg w/o best day ≤ 0 over ≥ 15 active days. Whole record (Live, 10-06..12-24): L3 +0.019 on 637 lots (w/o best day
−0.035), RW3 +0.053 on 386 (−0.009), RW5 +0.042 on 374 (−0.009): the averages are still above zero, so the first half
of the guard fails. Since ARENA the three families are negative (L3 −0.060 on 391, RW3 −0.064 on 248, RW5 −0.003 on
255; market-adjusted ~~−0.103 / −0.068 / −0.061~~ −0.099 / −0.066 / −0.060, 12-27), which is worth a look at the next ~20-session review, not a change
now. What changes: nothing.

**D6 — Fix the morning start and the two safety nets that do not cover the whole session?**
Recommendation: **Yes - approve a second, earlier scheduled start and a watchdog that covers the session to the
close.** Evidence (research/explorer/2026-12-24-A-ops-schedule): GitHub's own schedule started trading on 0 of 17
sessions (median 10 hours late); 12 of 17 starts were on time, all by hand-over or a Claude task; the watchdog's
time cap ran out before the close on 14 of 17 sessions; session-guard checked 5 of 697. Measured cost so far is small
(late starts +1.5R, range −30 to +29), but an autonomous system should not depend on a manual start. What changes:
workflow schedules and the watchdog's cap (live path, so yours); no trading rule.

**D7 — Stop the research queues from growing by rule?**
Recommendation: **Yes - an Explorer / Kestrel run adds a new topic only when it beats one already open, and open items
older than 30 days are closed in bulk with a one-line outcome.** Evidence: 89 open Explorer rows, 26 open Kestrel rows,
1,310 backlog entries, 124 open items (32 with October / November due dates); each run must today add ≥ 3 new topics.
What changes: one line in the Explorer / Kestrel run instructions and a one-time clean-up of OPEN_ITEMS.md. The
swarms keep running on your schedule (C3-LEAN was not approved and this does not shrink them).

## Not proposed (and why)
- Any change to the −2R stop, spread gates, cost filter, halts or SHOCK-V: they work (STRENGTHS §2).
- Earlier exits on gap-down short fades, day-level locks, clock exits: rule-26 Stop list; prior nulls stand
  (giveback_1119: 0 of 3,836; sat_1226 T1: net −5.1R over 3 weeks).
- Promotions: the hold is on and nothing meets a bar.
