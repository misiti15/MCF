Educational only — not financial advice

# A10: where do Setup Generator specs die, and are the dropped ones any good? (Explorer-A, 2026-12-25)

**Verdict: FAIL, and underpowered.** No stage was shown to throw away good setups, and none was shown to pick better ones. The gaps we could reliably see are 0.09R
and 0.06R, so a small effect could still be there. What limits us is not the number of ideas: more ideas per run would add nothing today.

**Read first:** by the letter, our own rebuild check failed. The 2026 data matched the old runs (91.8% of 450 specs), the 2025 data did not (49.6%). We went on because the test
uses one rebuilt data set for both the pick and the later result. That change was written down and pushed before any later result was computed (ADDENDUM.md).

## 1. Where specs go (22 runs, 10-19 to 12-21)
| Stage | In | Out | Lost | Source |
|---|---|---|---|---|
| Random draw to a legal, new spec | 72,121 | 66,000 | 8.5% | 2-year screen |
| Screened (504 lab seeds added) to enough trades to rank | 66,504 | 43,714 | 34.3% | 2-year screen |
| Profitable in both blocks and 1-40 trades a day ("tier 1") | 43,714 | 298 | **99.3%** | 2-year screen |
| Overlap rule | 298 | 231 | 22.5% | 2-year screen |
| Picked (89 were never looked at: the batch was full) | 231 | 142 | 38.5% | 2-year screen |
| All picks (18 were not tier 1) to a seat | 160 | 143 | 10.6% | Live |
| Seat to a first trade | 143 | 137 | 4.2% | Live |
| Old enough: seat to 15 seated days and 30 trades | 105 | 83 | 21.0% | Live |

- None of the 22 still short was dropped: all have the days and lack trades. 38 more setups are simply too new to count.
- With 15 *traded* days instead of seated days, only 33 are judged, not 83. Always print which one is meant.
- **The 83 judged setups lose Live:** -0.099R a trade (13,230 trades), -0.117 w/o best day, -0.125 w/o top 2 days, day t -3.21, best-day share n/a (total is negative).
  12 of 83 are positive with and without their best day; 3 of those have day t above 1.

## 2. What sets the pace (Live counts)
- A run takes 14 minutes and a pick usually gets its seat for the next session. **From seat to enough data takes a median 15 sessions for those that finished; counting
  the unfinished too, half are done by session 21 and 82% by session 40.**
- Each judged setup used 20.6 seat-days: 3.7 waiting for a signal, 0.3 to a trade, 11.1 to day 15, 5.6 waiting for trade 30.
- *Arithmetic only:* twice the specs per run gives no extra judged setup. Twice the seats per week gives twice as many, but needs about 152 standing seats instead of 76.

## 3. Do the gates keep the better ones? (2-year screen, 49 sessions 10-08..12-23, after LR8 costs)
![gates](charts/gates.png)

| Test | Kept v rejected | Gap after costs (95% range) | Before costs | p (Holm) | Smallest gap visible | Result |
|---|---|---|---|---|---|---|
| Profit gate: made money in both blocks to 10-07 | 282 v 28,147 | +0.026R (-0.038 to +0.091) | +0.010R | 0.36 (0.72) | 0.090R | not shown |
| Shelf test: best fifth on 27 new sessions, scored on the next 22 | 5,642 v 22,567 | +0.008R (-0.031 to +0.047) | +0.001R | 0.66 (0.72) | 0.062R | not shown |

| Group | Avg R after costs | w/o best day | w/o top 2 days | Day t |
|---|---|---|---|---|
| Profit gate, kept | -0.085 | -0.115 | -0.135 | -4.6 |
| Profit gate, rejected | -0.126 | -0.136 | -0.142 | -11.5 |
| Shelf test, kept | -0.097 | -0.112 | -0.121 | -5.3 |
| Shelf test, rejected | -0.108 | -0.114 | -0.117 | -14.3 |

Best-day share is n/a throughout: every total is negative. "Gap" is measured against the average stock at the same minute; group averages weight setups, not trades.

- **Random ideas lose the cost of trading.** All 65,995 made +0.008R before costs (day t 1.10) and -0.108R after (-0.111 w/o best day, -0.115 w/o top 2, day t -24.55), and lost on all 49 days.
- **No lost gems shown.** 522 dropped specs looked good in the first half; luck alone gives 844 on average (range 109 to 2,371). In the second half they made -0.153R each on
  average. This check is blunt: it would catch only 5% of specs with a true +0.10R edge and 28% at +0.20R (checked afterwards).
- **The shelf test could hardly have passed** (checked afterwards). Its kept group had to make money, and lasting differences between random specs look like only about 0.04R.
- Described, not tested: specs skipped for overlap made -0.019R against -0.141R for the picked ones, but one day (11-25) carries much of it. -0.114R against -0.164R without the best day.

## 4. Does the screen agree with Live?
- **On the same trades, yes.** 96 setups, 8,625 trades: correlation 0.891 (0.819 to 0.958). Live is 0.027R a trade worse: 0.058R with a target, 0.009R without.
- **That bar was too easy.** Market direction alone already gives 0.51. Without matching the trades it is 0.675, the better guide here. Live never took 63% of the screen's
  signals since each setup's first seat, and 31% of Live trades are not in the screen.
- **A pick's screen score says nothing visible about its Live result:** correlation 0.01 (-0.27 to +0.27), 110 picks. This fits accel_1222 and B3.

## 5. Faults found on the way
1. **The run files give the wrong end date.** The note "valid to 2026-10-07" is fixed text. 13 of 22 runs really used data to about 11-04 or 12-03. Anyone testing those picks on
   October or November data would have counted days the picker had already seen. Our first plan made this mistake; the critic caught it.
2. **The first gate charges less than our standard cost.** With LR8, 100 of 284 tier-1 specs are no longer profitable on their 2026 block (checked afterwards; one look, not a finding).
3. **One odd Live R:** GEN-261023-06, MP short on 11-18, shows +16.6R on a 1R target; the screen has +0.97R. Cause not traced. Check before using that setup's record.

## 6. Limits and honesty log
- 49 days, one autumn. The 28,450 specs overlap so much that they act like at most about 40 separate series. The error range allows for that.
- The profit-gate gap shrinks from +0.026R to +0.010R before costs, so part of it *may* be cheaper stocks; the data cannot settle it. It drops to +0.001R without its five best days.
- Three planned gates (overlap, batch size, seating) had too few clean cases and were only described. Overlap partners' sample size was not computed.
- Two leaks can't be removed: the generator's rules were fixed on 10-19, after 8 of the 49 sessions, and overlap partners were partly chosen on Live results.
- The frozen rules' own word is UNDERPOWERED. In the queue's wording that is a FAIL to show anything, not proof that the gates do nothing.
- **Configs:** 2 tested gates and 1 yardstick test; the rest is description. The specs are the test population. Items marked "checked afterwards" cannot support a rule change.
- Rule changes in the Live window: LR8 costs 11-12 (applied to all rows), burst brake 11-23, ARENA rulebook 12-02. The -2R daily stop is not in the screen.
- One skeptic re-coded both gates and the Live link from the frozen rules and matched every number. A second tried to break them; its softer wordings are used above.

Files: PREREG.md, AMENDMENTS.md (overrides it), ADDENDUM.md (overrides both), PROPOSALS.md, build/, t1_census/, t2_gates/, t2_lost/, t3_live/, skeptic/, charts/.
The rebuilt panel (4.7 GB) was deleted; build/README.md says how to remake it.

## Summary for the coordinating session (not delivered: send_message was missing and the peer message was refused)
- **A10 = FAIL, underpowered.** No Generator stage was shown to drop good setups or to pick better ones. No owner decision needed.
- **Pace:** seat to enough data (median 15 sessions, 21 counting unfinished setups), not the number of ideas. More specs per run adds no judged setups.
- **Fault to fix:** 13 of 22 run files say their data ends 2026-10-07; it really ran to about 11-04 or 12-03.
- **Record to check:** GEN-261023-06, MP short 11-18, +16.6R Live on a 1R target.
- **PROPOSALS:** five record-keeping items, no trading change.
- **Topics:** A10 marked done; A43-A48 added.
- **Commits:** 396cdcc0 (claim), f68463c7 (plan frozen), 71ba71b0 (results), 6683b9cd (queue).
