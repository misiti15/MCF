Educational only — not financial advice

# B12 — when one setup fires on 50+ stocks at once, what does the market do next? (Explorer-B, 2026-12-25) — verdict: **FAIL** as a trade; the index question itself is **NOT DECIDED**

**Short answer: SPY drifted the setups' way by 5.5 bp in the next hour (100 bp = 1%). But the drift is concentrated in 2022, did not repeat in 2023-24, and both SPY trades built on it lost money there.**

- **The two chosen SPY trades lost on 2023-24:** −0.200R and −0.122R a day after costs.
- **Piled stocks did not beat the average stock** in 2021-2024 (−0.006% over 60 minutes).
- **Side finding, worth more than the main one:** on years they were not picked on, the 343 generator rules' signals moved +0.028% in 60 minutes, against +0.154% on the years they were picked on.

![After a pile-up](charts/after_a_pile.png)

- **Pile-up:** one setup gets 50 or more first signals in the same 5-minute bar, not caused by its time window or its market condition switching on. First one each day. We enter SPY two minutes later; + means SPY goes the setups' way.
- **Rules:** 343 frozen Setup Generator rules (200 pool + 143 GEN).
- **Data:** the rules were picked on 2024-10 to 2026-12. We therefore rebuilt their signals on 2021-01 to 2024-09 (**5-minute rule replay**). Recent years (**2-year screen**) are shown apart and decide nothing. The locked block was never read.

## 1. SPY in the next 60 minutes (before costs; a round trip costs about 2.2 bp, 5.2 if stopped)
| | 2021-22 | 2023 to 2024-09 | both | both: day t | w/o best day | best-day share |
|---|---|---|---|---|---|---|
| Main test 1: SPY's move the setups' way | +8.3 bp (218 days, t 2.49) | **+0.7 bp** (127 days, t 0.21) | +5.5 (95% range +0.7 to +10.3) | 2.26 | +4.9 | 12% |
| Main test 2: the same, minus similar moments without a pile | +3.5 (t 0.98) | +2.8 (t 0.79) | +3.2 (−1.9 to +8.3) | 1.24 | +2.5 | 23% |

- **Test 1 only just passes** (corrected p 0.049). Without 2022 it is +1.3 bp (t 0.51). Measured against SPY's normal daily range it no longer passes (t 1.59).
- **Test 2 does not pass** and depends on how the similar moments are chosen (0 to +7 bp). No version of it counts as a pass.
- **So none of the three stories is confirmed:** crowd right, crowd late, or just an echo of the last half hour.
- **This is not "no effect".** Days swung more than planned (45 bp, not 35), so the test needed about 7 bp to be reliable.
- **Long and short piles** do not differ reliably (gap +1.2 bp, t 0.24; the sign flips between periods). **Bigger piles** are not followed by more (rank correlation +0.057; +0.145, then −0.052).
- **Recent years** (tilted, not evidence): +7.3 bp (194 days, t 2.47, w/o best day +6.0, best day 18%). April 2025 is 68% of the total; without it, +2.6 bp (t 1.05).

## 2. The SPY trades
12 setups were tried on 2021-22. The best two were pushed (713ce7b8) before any 2023-24 result was computed. R after LR8 costs, 1R = a quarter of SPY's daily range, exit 15:55.

| Trade with the pile | 2021-22 (choose) | 2023 to 2024-09 (check) | check w/o best day | both periods | both w/o best day | best-day share, both |
|---|---|---|---|---|---|---|
| Only when SPY's last 30 minutes ran the same way | +0.343R (110 days, t 1.93) | **−0.200R** (60 days, t −1.19) | −0.259R | +0.151R (t 1.16) | +0.112R | 26% |
| Always | +0.125R (218 days, t 1.08) | **−0.122R** (127 days, t −0.95) | −0.165R | +0.034R (t 0.39) | +0.015R | 57% |

- **Each made money in only one of the four years, 2022.** On 2023-24, random similar moments did about as well or better.
- FAIL here means "not shown", not "proven useless". The two share days, so they are nearly one test.
- The other 10 setups, including every trade against the pile, were never scored on 2023-24.

## 3. Pile signals against the same rule's ordinary signals (before costs, 60 minutes)
- **2021-2024:** pile signals did +0.033% better (t 1.28, w/o best day +0.024%, best-day share 30%). All of it was the average stock moving; beyond that, 0.000%.
- **Piled stocks minus the average stock:** −0.006% (345 days, t −0.38, w/o best day −0.014%; no best-day share because the total is negative).
- 161 of the 343 rules had at least one such pile-up in 2021-2024. Bars with 50 or more signals of any kind hold 12.7% of all signals.

## 4. Side finding: how much the 2-year screen flatters (post hoc, not a test)
Average 60-minute move the rules' way, each rule equal, before costs. A stock round trip costs very roughly 0.10%.

| | On the years they were picked on | 2021-2024 |
|---|---|---|
| All 343 rules | +0.154% (day t 4.5); +0.080% without April 2025 | +0.028% (day t 2.7) |
| The 200 pool rules | +0.166% (t 4.1) | +0.014% (t 1.3) |

- **A rule's rank on one period says nothing about its rank on the other** (correlation 0.00).
- 90 GEN modules written in October 2026: +0.173% before they were written, −0.016% in the 41 sessions after (t −0.6).
- **Limits:** this is a plain 60-minute hold, not the setups' own stops and targets. With each rule-day counted once the drop is smaller (+0.028% to +0.014%). W/o-best-day figures were not computed. B44 proposes the proper test.

## 5. Live (description only)
Live trades 2026-10-06 to 12-23, LR8 R, no Graveyard. A Live pile here is 20 or more names in 5 minutes.
- **SPY afterwards:** −4.0 bp (48 piles, 36 days, t −0.79; w/o best day −5.3). No visible direction.
- **Pile lots against the same setup's other lots: −0.038R** (15,838 lots, 54 days, t −0.79). The sign changes between periods.
- The raw averages (−0.237R, day t −3.45, w/o best day −0.259R, against −0.140R, day t −2.84, w/o best day −0.151R) mostly reflect which setups pile up. **They are not a case for a cap.**
- Rule changes in the window: LR8 costs 11-12 (applied to all rows), burst brake 11-23, ARENA 12-02.

## 6. What to take from this
1. No index trade, cap, gate, filter or switch follows from this (rule 26).
2. The live examples that raised the question (12-09 and 12-10, opposite outcomes) fit what we found: no dependable direction.
3. The older years are now a practical check for generator rules: signals for 343 rules can be rebuilt in about 25 minutes.

## Counting, checks and limits
- **Configs:** 143 planned and 623 post hoc, 766 in all (346 of the post hoc ones are one skeptic's checks). None of the 160 results with p-values from 2021-2024 survives a 10% false-discovery limit.
- **Checks:** a separate rebuild matched all 290,052 first signals of 13 rules and both main tests. Its finalists' trades agree except for five rows affected by the bug below. The referee re-ran the setups, stock part and Live counts.
- **Small bug, left in and measured:** two 2020 half days stayed in SPY's daily range for early January 2021. The largest change to any setup is 0.0015R; the picks and verdicts do not change. The table shows corrected figures; t2_fit.csv has the originals.
- **Deviations:** recent-year figures were printed in the same run as the check. Live was computed seconds before the check; the picks were already fixed. Graveyard rows were computed in Live and are left out here.
- **Data limits:** today's symbol list, so dead names are missing. No earnings blackout, so about 7% more signals than the original screen. The past selection of the 143 GEN modules was not fully traced.
- **Data pull:** Alpaca GET only, after 18:00 ET on a market holiday.
- **Earlier work:** BURST1 / BURST2, PILEUP-1130 and BREADTH-1125 asked about the setups' own trades or the close, not SPY's next hour. This answers the index part of backlog idea nightly-1209-signal-breadth-index-read.

Files: PREREG.md, PROPOSALS.md, code/ (fetch, fires, stocks, lib, counts; t1-t4 = analysts, sk1-sk3 = skeptics, ref_check = referee), results/, charts/. The bars were scratch and are deleted; fetch.py and fires.py rebuild them.

## Handoff to the coordinating session (the message could not be delivered from this run)
- B12 is done: FAIL as a trade, index question not decided. No owner decisions, no testing-admission candidates, no setup changes.
- PROPOSALS.md has a caution for quoting 2-year-screen numbers and two backlog notes.
- New topics B44-B48 are in TOPICS.md. Commits: plan b60a0ba3, frozen picks 713ce7b8, results 029dcf72, topics 5434e5e9.
