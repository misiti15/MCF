Educational only — not financial advice

# A18 pre-registration: the cost of dead air (Explorer-A, 2026-12-28)

**Question.** When no poll runs (the daily job hand-over, and abnormal pauses inside a job), how many signals did the accounts never see, and what were they worth after costs and the book's own rules?
Measurement only. No setup is judged, nothing in the system is changed, and no speed, latency or streaming work is proposed or designed (rule 26). If a number points there, it is stated and the study stops.

**Known before writing (not blind).** A2: hand-over gap about 3.5 minutes (median 213 s); Testing B had 19.5 minutes without a poll on 12-14 (10:08:03 to 10:27:32).
A11 / A13: 1,554 of 24,739 recomputed trigger moments (6.3%) were never evaluated: 1,244 thin-name / slow-poll, 183 before the first poll, 126 "no poll on the bucket's last minute" (123 of them in Testing A), 1 late bar.
So the count is already known to be at most about 0.5% to 1.2% of moments; the count bar below was set knowing this. Scouts (today, nothing scored): 160 hand-over gaps, median 201 s, p90 275 s, max 406 s;
70 in-job gaps over 300 s between 09:50 and 15:50 (Testing A 42, Graveyard 25); late first polls on 12-03, 12-04, 12-17, 12-18, 12-21. On Testing B 12-14 the ordinary pause after a decision poll has a median of 182.5 s, so the hand-over adds about one minute over routine.
The runner has no catch-up for liquid names: a 5-minute bucket whose deciding minute no poll saw is lost, not late. No signal in a gap has been counted and no R computed.

## Window, accounts, data
- 17 sessions 2026-12-02..12-24 (12-24 is a half day, 13:00 close). **Main table:** Testing A-H and the Setup Generator (9 accounts), judged as one pool. **Graveyard:** separate table, gap census only (the recompute does not cover it).
- **Live** = poll logs (`polls/<day>/*.jsonl.gz`), journal run 1 and `setups/<day>.json` on the `mcf-data*` branches, read-only, tips of 12-28 09:26 ET; Live trades and signals with LR8 R from `../2026-12-24-A-seat-use/data/`.
- **Offline trigger recompute** = each lab setup's own mask() on recorded 1-minute bars (A13 kit `../2026-12-26-A-gen-parity/build/`, tracer unchanged). It finds 99.7% of Live's signals. Not Live, not Session replay.
- **Session replay** = the weekly as-live engine (`mcf.replay` harness.run_session + livecal.Calibrator, params_v2, fills costs, R by `research/replay_cal/score.py` lots(), LR8), code from the trading branch. 12-24 calibration: match 97.3%, extra 9.2%, bias +0.024R (optimistic), effective weight 0. Replay R is never a record.
- Bars: published packs only. 12-02 and 12-15 stop at 12:02 and 10:43 ET, so their 20 hand-over gaps cannot be recomputed unless full packs become available without a market-hours bulk pull; otherwise those two sessions are "census only" and 12-03 / 12-16 (look-back) are flagged. Testing H replays use its right settings (400 slots, 0.125%), merged research-side. The locked block is not read.
- Rule changes shown next to every table: ARENA 12-02; HALT-SCALE-1202 from 12-03; lineup changes 12-07, 12-09, 12-10, 12-14, 12-15, 12-17, 12-21; **poll-timing fixes in Testing A: OPS-POLL-A1210 from 12-11 and OPS-POLL-A1214 (hand-over) from 12-15**. Testing A is always split before / after 12-15.

## Definitions (fixed now)
- **Poll** = one record in the account's poll log; its time is `t` (start of the runner step, ET). **Interval** = time from one poll's `t` to the next on the same account-day.
- **Normal cadence** = per account-day: the median interval, and the median interval that follows a decision poll (the "routine pause"). Both are reported per account; neither is dead air.
- **Trading span** = 09:50 to 15:50 ET (12:50 on 12-24), and only after the account's first poll of the day and before its last.
- **GAP (dead air)** = an interval of at least max(300 s, 3 x that account-day's median interval) that overlaps the trading span. Two kinds, never added without saying so:
  - **hand-over gap** = the interval that ends at the first poll of a new runner process (`lms == 0`), whatever its length (so all 160 are listed); reported whole and as **excess over routine** (minus that account-day's routine pause, floor 0);
  - **in-job gap** = any other interval meeting the threshold.
- **Late start** (first poll after 09:32) is listed in its own table and is NOT dead air here (it belongs to A6 / A50). Intervals under the threshold are the routine layer (A11's thin-name leak), reported for scale only.
- **Lost decision minute** = a 5-minute bucket's deciding minute (the bucket's last minute) inside the trading span that was never the newest bar (`lm`) of any poll.
- **Missed signal** = a trigger moment of the offline trigger recompute (`emit` true: the row a live runner would emit under the setup's own refire / first-hit rules, for a seated setup) whose deciding minute falls inside a GAP, that the tracer marks never evaluated, AND that has no Live journal signal row for the same account + setup + symbol from the gap's start to 10 minutes after its end.
  - **Caught late** = the same, but a journal row exists in that span: counted in its own column, not as missed, not priced.
  - **Re-caught later** = missed, but the same setup + symbol was journaled later that day: stays in the missed count, shown as a sub-count.
  - Hand-coded setups (195 setup-days) are outside the recompute: listed as NOT TESTED with their share of seats.
- **Share missed** = missed signals / Live signal rows of the same accounts and sessions (lab setups, run 1). Second reading: / recomputed trigger moments.
- **R of the missed signals (corrected what-if, Session replay).** One engine, two poll tapes: arm L = the Live tape; arm F = the same tape with polls added only inside the GAPs, one every 60 s from gap start + 60 s, with the account-day's median fetch time. Arm F is a yardstick, not a proposal.
  Missed R = trades in F not in L minus trades in L not in F (matched by setup + symbol + minute), so displaced trades are netted. Because the real runner runs in both arms, the difference is already corrected for seats / 400 slots, the -2R per-setup daily stop, the 0.15R cost filter, the burst brake, SHOCK-V and the account halt.
  It then goes through `mcf/report/c3score.py whatif_corrected` (first signal per name-day; flat 0.05R haircut, used instead of, not on top of, the 0.044R replay haircut; spread already in the replay fills). Raw is always printed next to corrected and never called "the gap cost us R".
  - **Second reading (Live-rate, shrunk):** each missed signal priced at its setup's own Live fill rate x shrunk Live avg R, n/(n+150)·avg + 150/(n+150)·(-0.10), LR8, window 12-02..12-24.
- **Priced sample** = every account-session with at least one missed signal; if more than 24, the 24 with the most missed signals (ties: earlier date, then account name), count stated. Account-sessions with no missed signal count as 0 R.
- **Confidence range** = per-session pooled corrected R (9 accounts; sessions with nothing missed = 0), mean, day-clustered t (`mcf/analytics/robust.py`), 95% range. Any setup cited carries avg R w/o best day, best-day share and day-clustered t.
- **Placebo** = for each GAP, 4 windows of the same length on the same account-day, starting 60 and 30 minutes earlier and 30 and 60 minutes later; a window that touches a GAP, a hand-over or the edge of the trading span is replaced by -90, +90, -120, +120 in that order; under 2 valid windows = "no placebo", listed.
  Placebo count = never-evaluated trigger moments in those windows (the routine leak) and Live signals journaled there (what ordinary minutes yield). Placebo R = arm L minus arm P (polls removed inside the placebo windows), same engine, same correction, mean of the windows.

## Tests
- **T1 gap census, two methods that must agree.** (a) intervals from the poll logs; (b) built independently: decision-minute coverage from `lm`, GitHub `trade.yml` job records for hand-overs, and journal timestamps (no Live signal row may sit strictly inside a GAP).
  Agree = the same hand-overs (160 of 160), at least 95% of in-job gaps found by both with edges within 60 s, zero journal rows inside a GAP, and `research/ops/blocked12*_results.json` max gaps within 0.2 minutes where both exist. Otherwise T1 is reported as a range and PASS is impossible.
- **T2 missed signals per account** (and caught late, re-caught, lost decision minutes), split hand-over / in-job, with the placebo counts.
- **T3 corrected what-if R per account** with the day-clustered range, both readings, against the placebo. Port check first: arm L must repeat the weekly recheck's replay trade counts (`research/replay_cal/weekly/2026-12-24/daily.csv`) within 2% in total and 5% per day, else T3 is INFRA.
- **T4 where it concentrates:** by account, kind of gap, time of day, session, setup family, first-trigger-only setups against refiring ones, and before / after the two Testing A poll fixes. Description only; no verdict of its own.

## Bars and verdict (decided now)
- **B1 count:** share missed, main table. **B2 size:** |day-clustered t| of pooled corrected R per session (replay reading). **B3 placebo:** |day-clustered t| of the per-session difference, gap R minus placebo R.
- **PASS** (dead air is small, no action) = B1 under 1% AND B2 under 2 AND B3 under 2, with T1 agreed and the Live-rate reading inside the replay reading's 95% range.
- **FAIL** (dead air changes results by a real amount, either sign) = B1 at 3% or more, OR B2 at 2 or more AND B3 at 2 or more. The sign is reported; a positive number is never a reason to want gaps, a negative one never a reason for a speed project.
- **PROMISING** = anything between; or bars met for PASS but at least 60% of missed signals sit in one account or one named non-speed cause (for example hand-over ordering) that is still live after 12-15.
- **INFRA** = the port check fails, or under 60% of missed signals can be priced, or the two sessions without bars hold more than 25% of the gap minutes: counts only (B1 alone can still give FAIL or "count small, R unknown").
- A share between the two readings of B1 that straddles a bar is reported as PROMISING, not rounded.

## Configurations and limits
Planned: 7 (T1 one gap rule; T2 one missed rule + one placebo rule; T3 arm F, arm P, two pricing readings). Everything beyond is [added] and counted.
Sensitivities that cannot change the verdict (7): thresholds 240 s and 600 s; without 12-24; without 12-03 and 12-16; without Testing A before 12-15; without the Testing B 12-14 gap; haircut 0.044R.
Out of scope: speed / latency / streaming / limit-entry projects (rule 26), any rule, config, setup or workflow change, late starts (A6 / A50), bad replay inputs (A17), setup verdicts, the Graveyard beyond the census.
Alpaca: no bulk pulls during market hours; GET only if needed at all. No orders. Costs always in (LR8).
