Educational only — not financial advice

# A14: can we tell before seating a setup that it will repeat one we already run? (Explorer-A, 2026-12-27)

**Verdict: FAIL. None of the four pre-registered bars was met.** A forecast built from a setup's rules and its trades in the 2-year screen
could not be shown to beat one plain fact: do both setups trade the same side, long or short?
**What does hold up (described, no bar):** setups that pick the same stocks on the same days in the screen also tend to do so Live. That spots near-copies well.

Live = paper trades, LR8 costs in, Graveyard left out, 10-06..12-24. Screen = 2-year screen, 92 sessions (Jan-Mar, Aug, Sep 1-15 2026).
"Score" = correlation between forecast and what happened: 0 is useless, 1 is perfect. Ranges are 95%.

![forecast](charts/t1_predict.png)

## 1. Forecasting whether daily results move together

| | Older setups (6,040 pairs, to 12-04) | New setups (231 pairs, 12 setups, 12-07..12-24) |
|---|---|---|
| Full forecast (stocks, screen results, rules) | 0.33 (0.23 to 0.49) | 0.47 (0.21 to 0.61) |
| Only "same side or not" | 0.32 (0.19 to 0.43) | 0.54 (no range, added later) |
| Full forecast after allowing for side | 0.19 (0.10 to 0.38) | 0.18 (-0.01 to 0.36) |
| Same, near-copies left out [added] | 0.05 (-0.01 to 0.12) | 0.13 (-0.13 to 0.39) |

| Bar | Result |
|---|---|
| B1 Works on new setups, also after allowing for side | Not met, **could not tell**: the test had about a 1-in-3 chance of passing even if the link were real |
| B2 Pairs it flags really do move together more | Not met: only 11 pairs flagged, 15 needed |
| B3 Beats the family label and the side by 0.05 on older setups | **Missed**: +0.22 over the label, but only +0.02 (-0.05 to 0.16) over side |
| B4 Forecast has the right size | Missed: real links were 2.5 times as strong as forecast (range 1.1 to 3.9, allowed 0.5 to 1.5) |

- Even a pass on the small new-setup test would not have changed the verdict, because PROMISING also needs B3.
- B3's range still allows a real gain, so this is "not shown to beat side", not "proven no better".
- Adding the rule text to the screen data changed the score by 0.002.
- What the forecast adds beyond side comes almost entirely from near-copies.
- [added] Take out each day's average long and short result and the forecast for ordinary older pairs drops to 0.01 (-0.06 to 0.08).
  So most of the link between ordinary setups looks like a shared long or short day, not a tie between the two.
- One day, 12-18, supplies much of the new-setup score: 0.33 (-0.03 to 0.56) without it.

## 2. A correlation from a few days is mostly noise
- At 5 shared days only about 11% (5% to 22%) of the spread between pairs is real. The best possible forecast would then score about 0.33 (0.23 to 0.46). Rough estimate from older setups.
- A pair's own Live correlation up to 12-04 scored just 0.28 (0.07 to 0.49) against its later one. Pairs that read 0.5 or more early averaged 0.68, then 0.22.
- So don't call two setups "the same" or "independent" from one or two weeks of daily results.

## 3. Forecasting shared stocks works better

| Screen overlap against Live overlap | All pairs | Near-copies left out |
|---|---|---|
| Older pairs (4,133) | 0.82 | 0.45 |
| Pairs with a December arrival (464), older fit unchanged | 0.78 | 0.63 (0.52 without one setup, GEN-261205-17) |

- It **ranks** pairs. For ordinary pairs it hardly says how much they will share: its average miss is about 4 points, the same as always guessing zero.
- Sharing stocks is not the same as sharing profits.
- From 12-02, 52 high-overlap pairs signalled 73% the same stock-days but traded 60% the same, mostly because Live skips trades. Those pairs are only 12 independent groups.
- **Fresh days:** 8 near-copies among the December arrivals had 6 fresh days of 21 active. The other 30 had 90 of 106 (A7's gross count).
  Whether overlap matters among those 30: could not tell (-0.35, range -0.65 to +0.03).

## 4. The Generator's 60% overlap rule

![rule](charts/t2_rule60.png)

| Screen overlap, same side, older setups | 0-20% | 20-40% | 40-60% | 60%+ |
|---|---|---|---|---|
| Live stock-days shared | 4% | 19% | 35% | 66% |
| Live daily correlation | 0.14 | 0.23 | 0.37 | 0.55 |
| Pairs / independent groups | 2,682 / 102 | 185 / 52 | 48 / 18 | 104 / 18 |

- **60% is a workable line, not a natural threshold.** Repeats climb steadily. After allowing for that, the extra jump at 60% is +4 points (-18 to +14).
- It catches 56 of the 58 pairs that share 60% or more of their stock-days Live. Lines anywhere from 40% to 70% catch 55 to 57. Nothing here argues for moving it.
- **It is barely tested on Generator setups:** the 60%+ evidence is nearly all older hand-built ones. No scored new pair overlapped by more than 32%.
- Workbench copies do not go through this rule, so some sit at or near 100% overlap with their parent. That is by owner choice (copies are their own setups).

## Limits
- The older-setup test is not a true before-the-seat test: it uses today's rule files, and copies were built after their parents traded Live. The new-setup test is not fully blind either (A1 had seen those dates).
- 35 Live setups can't be run on the screen frames, and 14 more had under 30 screen signals. Highest-overlap figures are therefore lower bounds.
- The screen here ignores the earnings blackout, time stops, partial exits and re-entries.
- Rule changes in the window: ARENA 12-02 (0.125% size, -2R per-setup stop), halt scaling 12-03, lineup changes 11-16, 11-20 and 12-07..12-21. 12-24 is a half day.
- No setup is judged here and no R record is cited.

## Method and honesty log
- PREREG.md was pushed (commit 13e51faa) before any score. The critic then wrote 16 stricter amendments, before scoring by run order; AMENDMENTS.md is pushed only with these results.
  They added the side-only yardstick. **Under the first wording this would have been PROMISING** (B3 met at +0.22 over the label, B1 met on the raw score); the stricter wording makes it a FAIL.
- 8 agents: 1 critic, 3 tracks, 3 checkers with their own code, 1 skeptic. Track 1 holds; tracks 2 and 3 were judged weaker, and this file uses the corrected wording.
  The coordinating run recomputed the 231 new-pair correlations from the raw trades: same 0.467 and 0.537.
- **Configurations: 12 planned** (10, then 2 from the critic) **and about 164 added** (tracks 35, checkers 106, skeptic 23). Every added number is exploratory.
- After checking, one chart title was corrected because it claimed a jump at 60%. Track files keep their first wording; verify_* and skeptic/ hold the corrections.
- While building the inputs, the staging folder was deleted too early and 176 of 1,226 names were downloaded again. All names were in place before the frames were built.

## Files
PREREG.md, AMENDMENTS.md, PROPOSALS.md, build/, t1_predict, t2_rule60, t3_stocks, verify_t1..t3, skeptic/, charts/ (3 PNG).
build/ needs the bar packs from the GitHub releases (get_packs.py uses gen_pool_1222/code/fetch_packs.py), then frames.py, signals.py, features.py; paths point to this session's scratch folder.

## Summary for the coordinating session (send_message was refused in this run)
- **A14 = FAIL.** Rules plus 2-year-screen trades scored 0.33 at forecasting which older setups' Live results move together; "same side or not" scored 0.32. New setups: could not tell.
- **Useful, described only:** screen overlap spots near-copies and ranks which pairs share stocks Live. The Generator's 60% line is workable; no case for moving it.
- **PROPOSALS: none.** Nothing for the owner to decide.
- **Topics:** A14 done; A63-A67 added.
- **Commits:** 13e51faa (pre-registration), 7d52b2e2 (results), d13a9d93 (chart title).
