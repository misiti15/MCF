Educational only — not financial advice

# A16: how much of a setup's record hangs on the exact moment its -2R daily stop fired? (Explorer-A, 2026-12-27)

**Verdict: FAIL, but a mild one.** All three of our bars were missed, so we can't say records are safe from the stop's timing. For most setups the
effect is small: about 0.01R per trade. Six of 67 setups could change sign, and four of those already read about zero. Nothing here is a reason to change the stop.

Live = paper trades, 17 sessions 12-02..12-24, Testing A-H + Setup Generator, LR8 costs in. A stop that fires **earlier** only removes real Live trades. A stop that
fires **later** adds trades that never happened, valued with A9's **offline** estimate (never Live).

## 1. How often is it close? (Live counts)
- 1,082 setup-days. On **144 (13.3%, range 11.1-15.5%)** the day's lowest point was within 0.5R of -2: 70 just missed, 74 just through.
- 337 days (31.1%) reached -2R at some poll. On 176 of them the stop refused at least one trade; on 161 it refused nothing, mostly because no later signal got that far.
- 40% of the 337 days ended above -2R and 24% ended above zero. Open losses do come back.
- Close calls are no more common in Generator setups than in others, and repeat visitors are no more common than chance.

## 2. How much changes if the stop had acted slightly earlier or later?
Seven readings of each day: as it was, one poll earlier / later, and 0.10R or 0.25R earlier / later.

| Question | Result | Bar | Met? |
|---|---|---|---|
| B1 Days with a different trade list | 130 of 1,082 = **12.0%** | at most 10% | no |
| B2 Setups whose avg R moves by a quarter of its own day-to-day error or less | 52 of 67 = **77.6%** | 90% | no |
| B2 Same, only setups with an affected day | 27 of 42 = **64.3%** | 80% | no |
| B3 Setups that can change sign (avg R, or avg R w/o best day) | 6 of 67 = **9.0%** | at most 5% | no |

![range](charts/stop_range.png)

- **In plain R:** the furthest a setup's avg R moves is 0.010R at the median, and 0.022R among the 42 with an affected day. Six setups move more than 0.05R.
- **On an affected day** the day's total moves by about 1R (median 1.03R, 90th percentile 3.2R).
- **One stop reading can't be real.** NM-AR-AM-gapdown-capitulation-long, Testing A, 12-10: all 21 entries went in at one poll, with nothing held before. "One poll earlier" the stop had nothing to
  fire on. It makes the longest bar in the chart. Without it B2 is 53 of 67 and B3 is 5 of 67: still missed.

## 3. How firm is that?
- **B1 hangs on missing spreads.** 57% of usable refused signals have no known spread, so we can't tell whether another rule would have stopped them. Leaving them out gives 93 days (8.6%), which meets the bar.
  B2 and B3 are missed either way.
- **B2 hangs on how "moves" is measured.** The pre-registered half-width gives 61 of 67 (91.0%) and would pass. The critic's stricter version, fixed before any changed trade list existed, is the one that counts.
- **The test takes the worst of seven guesses.** With one affected day the "5-95% range" is simply lowest to highest. Applying any single shift to every day at once keeps the setups we can score inside all bars [added].
- Leaving out any one session: B2 73-81%, 4 to 9 sign changes. Missed every time [added].
- **Few days is the bigger problem.** Removing one well-chosen day flips the sign of avg R in 38 of 67 setups; the stop's timing does so in 4 [added].

## 4. Did it change any decision?
- 46 setup moves from 12-04 to 12-24 were made on a Live-record line. All 46 figures were reproduced within rounding.
- **One could really have missed its line:** NM-HL-T75-pm-long, 12-18, floor move to the Graveyard. Shrunk avg R -0.107 against -0.095 (line -0.10). Part offline, and it needs four signals with unknown spread.
  Whole record: avg R w/o best day -0.164, day t -0.49, no best-day share because the total is negative. It stays negative either way.
- Two more, ULT-05-withgap-cont-short and CWT09-gapdn-bounce-g10-lowerhalf-short: could not tell.
- On 12-24 no setup met or missed the exit or retirement line only because of this (0 of 103 and 0 of 218).

## 5. What we learned about the stop itself
1. **It did what its rule says.** Our rebuild from the poll logs matches Live on 7,671 of 7,673 entries and refusals. Most of those were easy calls, so read it as "no fault found".
2. **It usually lands past -2R.** Median 0.33R beyond at the poll it fires, 1.34R at the 90th percentile. Busy setups overshoot more.
3. **It is only checked when some signal gets that far.** Median wait from touching -2R to the next check: 112 seconds in Testing A-H. On 26 days it was touched and never came on; 9 of those setups traded again.
4. **A closed loss is booked late.** The trade leaves the running total at once, but its result arrives at the next reconcile. This happened on 38% of close-call setup-days, yet it changed only 3 trade lists [added].

## 6. The six setups that can change sign

| Setup | avg R (Live) | Range | avg R w/o best day | Best-day share | Day t |
|---|---|---|---|---|---|
| NM-AR-AM-gapdown-capitulation-long | -0.543 | -0.543 to +0.041 (not real, see 2) | -0.673 | n/a | -0.67 |
| MF3-open-flowsell-rsi5hi | +0.013 | -0.085 to +0.029 | -0.121 | 840% | 0.57 |
| GEN-261029-01-WB1 long | -0.003 | -0.016 to +0.045 | -0.175 | n/a | -0.91 |
| GEN-261205-14 short | -0.014 | -0.014 to +0.022 | -0.360 | n/a | -0.25 |
| GEN-261029-06 short | +0.024 | w/o best day: -0.056 to +0.001 | -0.036 | 226% | 0.22 |
| NM-MF3-qqqdn-gapdn-FD | +0.108 | w/o best day: -0.018 to +0.008 | -0.018 | 113% | 0.73 |

n/a = the total is negative. Setups have 5 to 17 traded days each in this window. All 67 are in `t3_record/setups.csv`.

## 7. Limits
- One month, 17 sessions. Later-stop trades have no Yardstick on 12-02 and 12-15; coverage was full on 74 of 98 affected days (bar 50%).
- "One poll earlier" is about 60 s, but "one poll later" is about 124 s in practice. It is the largest single part of B1.
- An added trade's open loss is not followed until it closes. Lot limits, the burst brake and other setups' reactions are not modelled.
- The 0.10R and 0.25R shifts stand for reading error, which Live data can't measure directly. Busy setups move more than that in one minute (90th percentile 0.46R with 6-10 lots open).
- Rule changes in the window: ARENA 12-02; HALT-SCALE-1202 from 12-03 (the stop counts open losses in Testing A-H, not in the Generator); lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.

## 8. Method and honesty log
- PREREG.md was pushed (269c18e1) before scoring. AMENDMENTS.md was written by the critic before any changed trade list, by run order; it is pushed only with these results.
- 10 agents: critic, 5 tracks, 3 verifiers with their own code, skeptic. All 9,738 day-by-version rows were rebuilt independently with no difference. I recounted B1-B3 from the saved tables and checked the 12-10 case in the raw signals.
- **Configurations: about 149 tried against 10 planned.** Everything beyond the plan is marked [added] and carries no verdict. The softer readings in section 3 were seen after the result, so they can't raise it.
- No total for what the stop cost or saved is given, on purpose (rule 26).
- Track files keep their first wording. Where they differ from this page (the 12-10 case in T3 and T5, "closed losses cannot come back" in T1, 56% unknown spread in T2, the Generator row in T3), this page and `skeptic/README.md` are right.

## Files
PREREG.md, AMENDMENTS.md, build, critic, t1_census .. t5_decisions, verify_*, skeptic, charts/, PROPOSALS.md. Re-running needs the state branches (journals and poll logs).

## Hand-off status
The summary for the coordinating session was **not delivered**: `send_message` was not available and the peer message was blocked by the permission check. This page and PROPOSALS.md hold everything it would have said. No owner decision is needed.
