Educational only — not financial advice

# A8: when will each setup have enough data to be judged? (Explorer-A, 2026-12-25)

**Verdict: FAIL.** We can't yet forecast reliably when a setup reaches 30 trades. The method missed all three pre-registered
marks, with and without the 12-24 half day. The counts of today's status are solid; every date below is an unproven FORECAST.

All counts are **Live** (paper, LR8 costs in), 57 sessions 2026-10-06..12-24, Testing A-H and the Setup Generator, unless marked.
Enough data = **15 seated days AND 30 trades** (rule 24). A "seated day" is a day the setup was switched on, traded or not.

## 1. The forecast test (setups under 30 trades on 12-11, next 9 sessions, scored once)

| Mark | Needed | All 9 sessions | Without 12-24 | |
|---|---|---|---|---|
| 80% range holds the real trade count | 70-90% of 94 setups | 91.5% | 90.4% | miss (narrow) |
| Forecast trades / real trades | 0.8 to 1.2 | 1.71 | 1.66 | miss |
| Beats the setup's own average at "reaches 30 trades" (upper limit of the Brier gap) | below 0 | +0.029 | +0.022 | miss |

- 19 setups got there; the method expected 27. It borrows days from other setups, and some of those are very busy.
- It sorted likely from unlikely setups well, but no better than each setup's own average (0.947 vs 0.944, where 1 is perfect).
- The error is not stable: 0.58 times the real trades in the first tuning window, 1.85 in the second. No simple correction exists.

## 2. Where the 182 seated setups stand on 12-24

| Status | Setups | Kind of number |
|---|---|---|
| Enough data now | **68** (65 once three leave testing on 12-28) | Live |
| By 01-08, if it stays seated | 25 (13 of them lack only days) | FORECAST, failed method |
| By 01-29 | 34 | FORECAST, untested this far out |
| By 03-31 | 38 | FORECAST, untested this far out |
| After 03-31 | 17 | FORECAST, untested this far out |

- What the 114 others lack: trades only 65, both 36, days only 13.
- The class sizes move with the method: "after 03-31" is 11 to 41 setups across the four versions tried.
- Weekly arrival totals (chart) assume nobody leaves, and such totals ran 1.4 times too high in the test. Read them as an upper view.

## 3. Why the slow ones are slow (55 setups: the last two rows)
- **Signals are rare.** No signal on 77% of their seated days since 12-02, against 49% for the other 127 setups.
- **Most of the few signals they got were blocked:** 438 of 586 (75%; the others 63%). 430 of the 438 were stopped by things that follow
  the setup anywhere (spread, cost, no borrow, stock halt); only 5 by account limits. Changing accounts would not help, as A1 found.
- FORECAST: had every blocked signal traded, about 11 to 20 of the 55 would no longer be slow, depending on which days set the pace.
  That is a statement about time, **not a case for looser filters**; it says nothing about whether those trades would have paid.

## 4. What happens after the clock is met
- 50 setups got there in testing since 12-02. **22 had left testing by 12-24** (21 to the Graveyard, 1 retired), 25 counting 12-28, typically
  2 sessions later. Half went by the exit rule, half by the Graveyard floor. This is partly built in: the exit rule waits for the clock.
- Records on the crossing day, those 50 setups pooled:

| Avg R | w/o best day | w/o top 2 days | Best-day share | Day t |
|---|---|---|---|---|
| -0.156 | -0.180 | -0.183 | n/a (total below 0) | -2.92 |

- 13 of 50 had a positive average, and **12 of those 13 leaned on one big day**. None had a day t of +2 (highest +1.41).
- Without 11-25 the pooled average is -0.088 (day t -2.75). 62% of these trades are from before ARENA (12-02), so this does not describe today's rules.
- The exit rule can't reach 35 of the 182 today: 8 names on the 11-20 list, 27 because they are rare (that can change). Other rules still can.
  No rare setup has met the clock yet: below 0.5 signals a day, 30 trades take over 60 seated days, and the longest record is 55.

## What to take from this
1. Do not put forecast verdict dates on the dashboard or in briefs. "Days and trades still missing" is a plain count and safe.
2. Expect many slow setups to need months. That is how their trigger works, not a seat problem. "Slow" says nothing about quality and is
   no reason to bench, trim or remove (low-activity setups stay in testing, owner 2026-11-03).
3. Reaching the clock means "ready to be judged", not "good".

## Limits
- One 9-session test window; all setups share the same days. Knowing a setup stays seated is information a real forecast lacks.
- Only the 30-trade part, at most 9 sessions ahead, was tested.
- Block reasons exist only from 12-02. "No signal" means no row in the journal (A11 / A12 look into that).
- Rule changes in the window, nothing re-weighted: exit rule 11-20, ARENA 12-02, 25-seat cap 12-07, ROT-B5 12-09, GEN-BATCH-10 and ROT-B6
  12-15, FRIDAY-1218 and ROT-B7 12-21. Half days: 11-27 and 12-24.

## Method and honesty log
- PREREG.md was pushed (commit 27bd871f) before scoring. A critic then wrote AMENDMENTS.md, also before scoring by run order, but it is only
  pushed with these results. It corrected my eligible counts and a wrong holiday, added a fairer comparison and made the marks stricter.
- Not fully blind: the 12-24 counts of setups with 30 trades were known beforehand. The hold-out command ran twice (the chart step crashed);
  its code is deterministic and a verifier's re-run gave identical files.
- 9 agents: 1 critic, 4 tracks, 3 verifiers with their own code, 1 skeptic. The coordinating run recounted 182 / 133 / 81 / 68 and the 53 crossers
  (50 in testing, 3 already in the Graveyard): same results.
- **Configurations: 41 tried** (tracks 19, verifiers 20, skeptic 2) against 7 planned for the test. None changes the verdict.
- Track files keep their first wording. Where they say "dates lean early", "ceiling" / "upper bound" or "mostly out", this file is the corrected version.

## Files
PREREG.md, AMENDMENTS.md, t1_status (status.csv = every setup), t2_forecast, t3_slow, t4_rules, verify_*, skeptic/, charts/ (2 PNG), PROPOSALS.md.

## Summary for the coordinating session (not delivered: send_message was missing and the peer message was refused)
- **A8 = FAIL.** The forecast missed all 3 marks: 1.71 times the real trades (1.66 without 12-24), not shown better than each setup's own average.
- **Live, 12-24:** 68 of 182 seated setups have enough data (65 after 12-28). Slow setups had no signal on 77% of seated days since 12-02;
  only 5 of their 438 blocked signals were stopped by account limits.
- **After the clock:** 22 of 50 had left testing by 12-24; 12 of the 13 with a positive average leaned on one big day.
- **PROPOSALS:** no owner decision. Optional display of days / trades still missing.
- **Topics:** A8 marked done; A34-A38 added.
- **Commits:** 4c9349ff (claim), 27bd871f (pre-registration), be6d3cfc (results), a1ba2755 (merge).
