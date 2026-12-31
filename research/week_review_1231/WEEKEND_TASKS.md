Educational only — not financial advice

# MCF — weekend task list (start Sat 2027-01-02 after 06:00 ET)

From `REVIEW.md` in this folder (week 12-28..12-31). Ten tasks, ranked by expected tangible result. Only items the skeptic pass marked KEEP or REVISE are here.

**Honest framing.** No task is shown to add R. WK-01 removes a known negative, WK-02..04 and WK-07 remove failure risks, WK-06 improves what gets seated, the rest are measurements that close open questions.

**Approval classes.**
- **NONE** = can ship this weekend under the standing rules (housekeeping, ops fixes, research-only work, report lines). Live-path code still gets the rule-27 skeptic review before merge, tests, and a merge outside 09:30–16:00 ET.
- **OWNER** = protected item, rule-26 guardrail, promotion hold, an open owner card, or a possible conflict with an earlier owner statement. These parts are prepared this weekend and wait for the owner's answer on the Decision Desk (each card takes a pick plus an optional comment or condition).

**Ground rules for every task.** LR8 costs in; every number labelled by source; locked block 2024-11-01..2025-02-28 never read; configurations counted and all reported; no new one-off simulators (ENG1-A); no change to setups, exits or risk settings without tests + `research/ledger.jsonl` entry + after-hours PR, and `docs/live/assignments.json` regenerated in the same commit for any move. The 19:17 brief stays first; anything else reaches the owner after ~19:35 ET in at most 5 lines.

| id | Task | Class | Ships this weekend | Effort |
|---|---|---|---|---|
| WK-01 | Holiday-week review pack: exits with raw and market-adjusted R, one owner card | prep NONE / apply OWNER | review pack + card | S |
| WK-02 | Watchdog cover to the close | NONE | code + test | S |
| WK-03 | Journal size alarm; archive dry run on a copy | alarm NONE / archive OWNER | alarm | S + M |
| WK-04 | Evening jobs dispatched from the EOD chain | NONE | workflow / hand-over change | S |
| WK-05 | Research runs finish before new ones start | NONE (rule change OWNER) | prompt edit, 3 scored runs, queue tags | M |
| WK-06 | Generator: tradability-masked pick list beside the current one; pick-line tags | report NONE / switch OWNER | report + tags | M |
| WK-07 | Disk reclaim, age-gated, plus a free-space line | NONE | ~30 GB freed | S |
| WK-08 | Four diagnostics and two small fixes | NONE | fixes + tables | S–M |
| WK-09 | Frozen controls and readouts (Compass control, split-half re-run, class list, −2R readout) | NONE | hashed pre-registrations + reports | M |
| WK-10 | Two pre-registered tests: 09:35–09:45 harness go/no-go; burst-brake K6 paired test | NONE (research only) | verdicts | M |

Six tasks ship a real change under class NONE this weekend: WK-02, WK-03 (alarm), WK-04, WK-05 (prompt), WK-07, WK-08 (fixes).

---

## WK-01 — Holiday-week review pack and one owner card

- **Goal.** Let the exit rules act after two weeks without a review, with the owner seeing both the raw and the market-adjusted record first.
- **Evidence.** RW7-gapdn-bounce-early-short-FD (Testing F), Live: −54.0R / 162 lots this week; since 12-03 441 lots / 20 days, −53.8R, w/o best day −0.220, day t −2.51; last 10 sessions −91.3R. Waiting lists: FOOTRACE-EXIT 4, GY-LIFE 1, RETIRE-R3 7 (all Graveyard).
- **Method.**
  1. Re-run `python -m mcf.report.footrace` and `python -m mcf.report.arena_reps` on journals through 12-31; commit the refreshed `docs/live/footrace.json` and `arena_reps.json`.
  2. KQ-12 (report only): with `mcf/analytics/madj.py`, for every FOOTRACE-EXIT, RETIRE-R3, GY-LIFE and watch-list name, one row with raw and market-adjusted avg R, avg R w/o best day, w/o top 2 days, best-day share, day t, shrunk estimate, last-10 R, sessions needed. Fixed columns, no gate, no threshold tuning. Output `research/week_review_1231/kq12/TABLE.md`.
  3. One Decision Desk card combining FRIDAY-DATE and RW7-REEVAL, with a chart from the table. It states the conflict openly: "the review is a Friday-after-close item; 01-01 is a holiday — run it this weekend on data through 12-31, or wait for 01-08?" and "RW7: move to the Graveyard / keep". It records that the 12-11 condition (green 12-14 and 12-15) was met and what followed (−95.7R over 11 sessions).
- **Pass bar.** None; this is a report plus a decision.
- **Ships.** Now: refreshed review files, the table, the card. On the owner's yes: after-hours PR applying the listed moves as the rules say (RW7 switched off in Testing F in the same change as its Graveyard move; ledger entries; `assignments.json` regenerated; `tests/test_assignments.py` green), then a seat audit for the freed accounts.
- **Class.** Prep NONE. Applying is OWNER (two open cards; conflict check on a Saturday run; Graveyard moves and retirements). No protected item is touched. Framed as a rule-based review item, not a losing-day ask.
- **Effort.** S.
- **Measured next week.** Seats freed (expected 4: F, G, D, Gen). Testing F weekly R with and without RW7 lots over the next 10 sessions (expected about −2.7R per session avoided, from the since-12-03 record; not a promise). If the owner says wait, the measure is simply the card being answered.

## WK-02 — Watchdog cover to the close

- **Goal.** The watchdog runs through the 15:55 flatten on every session.
- **Evidence.** 12-31: last watchdog 15:29 ET, 36 minutes uncovered. `mcf/execution/handover.py`: `WATCHDOG_MAX_DISPATCHES = 45`, minimum gap 8 min; ten staggered loops need about 46–47 over 390 minutes. Cap reached before the close on 14 of 17 December sessions.
- **Method.** Raise `WATCHDOG_MAX_DISPATCHES` 45 → 60. Leave the 8-minute gap alone (widening it reduces cover). Add a unit test that simulates 09:35–16:06 with 10 staggered loops and asserts: no gap over 12 min, at least one dispatch after 15:55, total under the cap. Also a half-day case (13:00 close).
- **Ships.** PR on the code branch with the test and a ledger note (ops, no trading rule). Rule-27 skeptic review first (live-path code); merge on the weekend.
- **Class.** NONE. Not on the protected list; the watchdog's `act` mode and thresholds are unchanged.
- **Effort.** S.
- **Measured next week.** From the Actions run records: last in-window watchdog run ≥ 15:55 ET and max gap ≤ 12 min on 5 of 5 sessions (this week 3 of 4).

## WK-03 — Journal size alarm; archive dry run on a copy

- **Goal.** The first sign of the 100 MB limit is a warning, not a rejected Graveyard push.
- **Evidence.** mcf-data-graveyard `journal.db` 80,121,856 bytes (47.0 MB on 11-30); +0.8–1.5 MB a session; 60% of it is October–November rows. No guard in `mcf/` or `.github/`.
- **Method.**
  - (a) Size check in the nightly loop and EOD for all 10 state branches: warn at 85 MB, system-fault alert at 92 MB, projected cross date in the brief's ops line. Unit test on the thresholds.
  - (b) Dry run on a local copy of the Graveyard journal only: move rows older than the previous calendar month to `journal_archive_<YYYY-MM>.db`, VACUUM, record the new size, and confirm leaderboard / c20 / footrace totals are identical before and after. Nothing applied to any state branch. Delete the copy afterwards.
- **Pass bar for (b).** New file ≤ 40 MB and every reader total identical to the cent / 0.01R.
- **Ships.** (a) now, as a housekeeping PR. (b) a results note plus a Decision Desk card.
- **Class.** (a) NONE. (b) applying is OWNER: conflict check against "journals never rewritten" (DQ-P3: archiving moves rows, it does not change them, but it is close enough to ask), rule-27 review and a restart drill (PROT-13 adjacent).
- **Effort.** (a) S, (b) M.
- **Measured next week.** The ops line shows size and projected date for each branch every night; no state push rejected.

## WK-04 — Evening jobs dispatched from the EOD chain

- **Goal.** `primary_candidates.json`, stored bars and tags are fresh shortly after the close instead of 17:33–23:02 ET.
- **Evidence.** GitHub delivered each cron line about once a day, 4–10 h late; the dispatch-driven EOD chain has worked 170 of 170.
- **Method.** In `handover.run_eod`, after dispatching `eod.yml` also dispatch `store-bars.yml`, `primary-candidates.yml` and the compass after-close catch-up; `tags1` is dispatched from the end of `store-bars`. Cron lines stay as backups (the jobs are idempotent; confirm that with a second-run test for each). Record in OPEN_ITEMS that late-start alerts are annotation-only while `MCF_ALERT_WEBHOOK` is empty.
- **Ships.** PR on the code branch with tests; rule-27 skeptic review; weekend merge.
- **Class.** NONE for this evening chain. Not in scope: the 10:08 late-start dispatch, in-session compass dispatches and extra morning starts. Those change session-start and hand-over paths (PROT-03 / PROT-13 adjacent) and wait for the owner's D6 answer; put D6 back on the Decision Desk with this week's run counts.
- **Effort.** S.
- **Measured next week.** `primary_candidates.json` refreshed by ~16:30 ET on 5 of 5 sessions; each evening job runs once from the chain; the late cron arrival skips cleanly.

## WK-05 — Research runs finish before new ones start

- **Goal.** Turn 20 claimed-unscored runs into verdicts or released rows, and stop the pattern that created them.
- **Evidence.** Indicator Explorer 9 claimed / 1 done, ends 01-06; 7 Explorer and 5 Kestrel rows claimed with 0 configurations scored; last Explorer and Kestrel M runs failed USAGE_LIMIT_REACHED.
- **Method.**
  1. Edit the Indicator Explorer task prompt: resume the oldest claimed row without NOTES.md before claiming; claim a new row only when none is older than 6 h; reuse the ind-vwap data pack and `ielib.py`; push a `PROGRESS.md` checkpoint after each of the four tests. Because runs die on budget, pair it with fewer, longer runs within the existing cadence. Add "claimed > 24 h, no NOTES → reopen" to `INDICATORS.md` and the Kestrel `REGISTRY.md`. Tell the owner in one line.
  2. Check whether the 12-31 claims are still running. Then score once, exactly as registered: KQ-10 (mechanism groups on market-adjusted R), KH-08 (count of big moves from 09:50 facts; stays a count forecast, never an on/off switch — rule 26), KQ-04 (time-of-day vol normalisation). Release A17 / A18 / B20 if their builds are stale. I2–I9 resume through the edited prompt.
  3. Tag every open Explorer / Kestrel row with two recorded criteria: "could it show ≥ +0.20R after costs?" and "does it bring direction or new information?". Draft the D7 card with before / after counts. List blocked data (EDGAR 403 for KH-07 and the scout's SEC / FINRA sources).
- **Pass bars.** As already pre-registered in each run's folder; no new bars.
- **Ships.** Prompt edit and registry lines now; three NOTES.md; tagged queue; D7 card.
- **Class.** NONE. Changing the add-rows rule or cadence (D7) and any network allow-list change are OWNER.
- **Effort.** M.
- **Measured next week.** Claimed-without-NOTES count from 20 to ≤ 5; at least 1 indicator finished per 2 runs (this week 1 in 4 days); open rows carrying both tags.

## WK-06 — Generator: masked pick list beside the current one; pick-line tags

- **Goal.** New seats get reps on any tape, and tier 1 is ranked on trades Live would take.
- **Evidence.** 64% of non-Graveyard signals skipped this week; 100 of 284 tier-1 specs lose on their 2026 block under LR8 (2-year screen); 14 of 17 extra picks never signalled; all 22 picks long because `--min-long 5` on a batch of 5 forces it; 5 of 22 picks are ORB-fail-up longs (PROT-17 family).
- **Method (report only).**
  1. Add a tradability mask to the screen as an optional flag, default off: easy-to-borrow for shorts, 30 bps spread proxy, 0.15R cost filter, $5 minimum, LR8 at the tier-1 gate. One configuration, written down before the first run. Tests for the mask.
  2. For the next 2 batches print both pick lists side by side in the seat-fill note. Seating keeps the current basis.
  3. Seat-fill line additions: each pick's pre-live Session replay signal-days by day type (weight 0, record only), its side, and a "PROT-17 family" tag on ORB-fail triggers.
- **Pre-registered forward bar** (for the owner's later decision, scored once after both batches reach 10 sessions): masked-basis picks versus current-basis picks on Live — blocked share of signals in the first 10 sessions at least 15 points lower, AND share of picks that signal within their first 3 sessions ≥ 50% (this week 3 of 17). Live avg R w/o best day is reported beside it, not used as the bar at these reps. Caveat written into the note: masking removes losers, so the masked tier 1 looks better on the screen by construction.
- **Ships.** The flag (off), tests, the side-by-side note format, the tags. Three owner cards:
  - Switch the pick basis to the masked screen after the bar is met?
  - `--min-long`: alternate sides and cap one tape-gate direction at half a batch? This may conflict with the owner's 10-27 "min-long 5" default and the 12-29 "long-focused setups" ask — asked as a conflict check. Stated plainly: generator shorts are also negative without their best day (−0.017 since ARENA, Live), so this is a reps fix, not an edge claim.
  - Does a fresh pick with an ORB-fail trigger count as the PROT-17 failed family returning? (Live after 11-20: 1,905 lots, +0.038 avg, −0.014 w/o best day, day t +0.02 — no evidence either way.)
- **Class.** Report and tags NONE. All three switches OWNER (PROT-17; rule-26 neighbour "GEN output without a mechanism"; earlier owner defaults). Live filters PROT-19 / 20 / 22 / 32 are not changed.
- **Effort.** M.
- **Measured next week.** Both lists printed for the next batch; signal-days per seat-day for new picks; share of picks tagged PROT-17.

## WK-07 — Disk reclaim, age-gated

- **Goal.** Free about 30 GB (93–97% full → roughly 50%) without touching live work.
- **Method.** For each stale worktree (8 under `/tmp/claude-0/s/804116598332/scratchpad`, plus pcfix, rnotes1217, wt-spy, wt_open): confirm it is older than 7 days, has no unpushed commits and no running process, then `git -C /home/user/MCF worktree remove --force`. Delete `wbt` only after confirming it holds no unpushed Workbench results (touched 12-26, so it waits until it is 7 days old or checked by hand), then `bench_cache`, `wbtop30`, `r6out`, `scd`, `g05`, `ifvg` and stale `/tmp` `srcv-*`, `mcf-journals-*`, `tmp*.db`. Leave `research/history2y`. Then `git worktree prune` and `git gc`. Add one nightly-loop line: free GB, alert under 10 GB.
- **Ships.** The clean-up and the nightly line.
- **Class.** NONE. Anything younger than 7 days or with unpushed commits is listed, not deleted.
- **Effort.** S.
- **Measured next week.** Free space ≥ 30 GB after the clean-up and still ≥ 20 GB on Friday.

## WK-08 — Four diagnostics and two small fixes

- **Goal.** Rule out defects behind this week's odd results; fix two known small faults.
- **Method.**
  1. New-seat defect check (bug hunt, not a verdict; all four are under 15 active days / 30 trades): GEN-261227-01 (A), GEN-261220-02 (D), GEN-261227-02 (E), GEN-261221-18 (C). Compare Live signals and fills with the generator's own backtest on the same days: entry time, stop distance, slip, lots per minute. Outcome per setup: "faithful" or a named defect with a fix PR.
  2. Parent / copy overlap: for every parent and Workbench copy live this week, the share of identical symbol-minute entries. List pairs above 80% for the owner under the "stacked same-bet exposure" clause (known case: GEN-261022-05 in B and -WB2 in C, 35 vs 33 lots).
  3. `latch_counts_open.hits` was `{}` at 15:57 in Testing F on 12-31 with 28 "(open)" skips: trace it in `mcf/execution/risk.py` (`_latch_open`) and the status writer; check the tie to OPS-LATCH-HANDOFF. Fix with a test if it is a reporting fault.
  4. Seat audit display: print "held by itself / held by another setup" for lot-cap skips in the seat-fill note; refresh `docs/live/arena_resources.json` (stale since 11-18) with a Testing H row. The 1% / 5% rule is not changed.
  5. Fix: schedule the pre-live Session replay to finish before 09:00 ET (it finished at 09:35 on 12-28). Record only; weight stays 0.
  6. Fix: regression test pinning that 12-25 and 01-01 are not sessions in `research/accel/ledger/nightly.py`; make the catch-up check read all of the day's trade runs, not only the morning one.
- **Ships.** Items 3–6 as housekeeping PRs with tests (item 3 only if a fault is found; rule-27 review if it touches the live path). Items 1–2 as tables in this folder.
- **Class.** NONE. Moving or switching off a copy, or any change to a setup found faithful, is OWNER.
- **Effort.** S–M.
- **Measured next week.** Replay record present before 09:00 ET on 5 of 5 sessions; `latch_counts_open.hits` non-empty on any day with "(open)" skips; the seat-fill note shows the own / other split.

## WK-09 — Frozen controls and readouts

- **Goal.** Make three pending judgements fair before their data arrives, and close one open card.
- **Method.**
  1. Compass gate control addendum (`research/forward/compass_gate`): without opening any outcome file, append and hash the control for the one score at 40 sessions — blocked minus kept avg R on the same days, the mirror gate, 1,000 random same-count blocks per day, per-setup and per-family improved / worse counts. The addendum discloses that 25 of 40 sessions were already tallied and that the entry-window split (before / after 13:00, long / short) is exploratory. No early score.
  2. Split-half re-run by a separate script on the same journals: odd / even days and first-half / second-half, setups with ≥ 30 lots and ≥ 10 traded days. Pre-registered reading: the original finding stands if the trade-average rank correlation is below +0.10 and "positive half → positive other half" is within 10 points of "negative half → positive other half".
  3. Class list freeze: publish the pooled Live class board (family × side × gate × window, with w/o best day, w/o top 2, day t), freeze and hash the top-third class list today, and score it once on sessions from 01-04 at 40 or more sessions. Pass = top-third classes beat the rest by ≥ +0.05R avg w/o best day with day-clustered t ≥ 2. No use in seat order before then (the five cuts were chosen in-sample).
  4. −2R per-setup stop, 20-session readout (HALT-SCALE-1202, 12-03..12-31) in the Remedies format: per setup better / worse, w/o best day, day t, each per-setup line carrying the one-day caveat. Attach it to the open PILE-SHADOW card so the owner can answer it once; no new tail-guard code.
- **Ships.** Two hashed pre-registrations, the re-run note, the readout. Nothing live.
- **Class.** NONE. Any gate, class-based seat order or stop change is OWNER (PROT-21, PROT-23, PROT-28, rule 26).
- **Effort.** M.
- **Measured next week.** Hashes committed before the 01-04 open; the Compass log keeps adding rows; PILE-SHADOW answered.

## WK-10 — Two pre-registered tests

- **Goal.** One number on whether pre-09:50 moves still offer anything at 09:50, and a verdict on the only brake idea that keeps its protection.
- **A. 09:35–09:45 decision-frame harness** (`mech-0935-harness`, owner-approved 11-18, pending in `research/queue.jsonl`).
  - Method: 2-year screen data, locked block excluded. For every logged top move decided before 09:50 and a same-minute control name, compute the residual move from the 09:50 price in ATR and in R after LR8 costs, and the hit rate of the 09:45 state. At most 3 state definitions, written down first; all reported. Entries stay ≥ 09:50 (PROT-05 and the 09:50 anchor untouched).
  - Pass bar (go): at least 40% of pre-09:50 moves have ≥ 0.5 ATR left from the 09:50 price, AND names in the 09:45 state reach +0.5 ATR from 09:50 at ≥ 1.5× the control rate with day-clustered t ≥ 2. Anything else is no-go.
  - Ships if it passes: research only — a backlog entry proposing 2–3 "state at 09:45" primitives for the generator, with the mechanism stated. Nothing is exposed to the generator this weekend (rule 26: GEN output without a mechanism).
- **B. Burst-brake K6 paired test** (`mh-1128-brake-queue-k6-priority`).
  - Method: on the 59 brake events (11-23..12-30), compare the K6-ranked 30 lots with the first 30 at the same lot count, costs in, per setup and per account. One configuration.
  - Pass bar: ≥ +0.03R per lot better with day-clustered t ≥ 2, positive without the best day and without 11-25, and at least 60% of setups improved. Expectation stated up front: likely fail (KM-01 / KM-03 show those features rank size and friction, not R).
  - Ships: a pass becomes a record-only shadow proposal for the owner; a fail closes the backlog item. No change to the 30 / 10-minute keys (PROT-23).
- **Class.** NONE (research only).
- **Effort.** M.
- **Measured next week.** Both verdicts in the Monday inbox with configurations counted; if A is a go, the post-09:50 capture rate (now 9.7%) is the later yardstick.

---

## Owner cards this list produces

Each goes on the Decision Desk with a chart from its real numbers, a one-sentence recommendation, and room for a comment or condition.

1. FRIDAY-DATE + RW7-REEVAL (WK-01): run the holiday-week review now, and RW7 to the Graveyard or keep.
2. Journal archive (WK-03b): allow a monthly row archive, given "journals never rewritten"?
3. D6 (WK-04): session-start and in-session jobs off GitHub's schedule.
4. D7 (WK-05): stop the add-rows rule from growing the queues.
5. Generator pick basis, side balance, and the PROT-17 ORB-fail question (WK-06).
6. Parent / copy pairs above 80% identical (WK-08).
7. PILE-SHADOW with the 20-session −2R readout attached (WK-09).

## Not on the list, with the prior result

- Net-beta shadow: scored FAIL 12-30 (781 blocked, −37.6R, day t −0.72).
- Pre-live replay as a seat screen: REPLAY-FILTER-1227 0 of 15 configs; rule 26; PROT-16.
- Lot, burst or cross-setup caps: every cap size negative without its best day (day t 0.36–0.49); PROT-23; rule 26.
- Setup-level flatten at −X: sign flips across the grid; the owner refused LATCH-CLOSE 11-21.
- Day-type or whole-side gates, earlier short exits: PROT-28; rule 26; STOP2 (a 15:00 short exit would have cost about 156R in the 16 sessions before this week).
- Seat-audit rule change for Testing H: it passed three days earlier, and ROT-B8 kept Testing H untouched.
- Early-kill verdicts on the new seats; easing cost, spread or borrow filters: rule 26; PROT-19 / 20 / 22.
