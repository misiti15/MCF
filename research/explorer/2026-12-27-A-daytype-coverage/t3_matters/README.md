Educational only — not financial advice

# A15 T3: does the kind of day explain our daily results?

**B3 missed: could not tell.** p = 0.92 (needed < 0.05). The nine kinds of day explain 7.6% of the session-to-session swing; shuffled tags explain 15.3% by luck. After that correction the share is -9%, so nothing shows.
This does not mean the kind of day is irrelevant: a small or medium effect would usually be missed here.

## What the test could see (`power.json`, written before the real result; simulated)
- 53 sessions kept. A true share of about **29%** is seen 80% of the time (one side, both p-values); 20% if longs and shorts were independent. They are not (correlation -0.74), so 29% is the closer figure.
- A true share of 10% is seen only 21% of the time; 20% is seen 54%.
- Taking off each setup's own mean leaves about 91% of a tag effect (10th percentile 83%), before noise.

## Results (Live, paper, LR8 costs in, 2026-10-06..12-24)
| Version | Sessions | Raw share | By luck | Adjusted | p shuffle | p shift | Larger p |
|---|---|---|---|---|---|---|---|
| **1. Nine tags (decides B3)** | 53 | 7.6% | 15.3% | -9.1% | 0.919 | 0.887 | **0.919** |
| 2. Gap only | 53 | 0.9% | 3.8% | -3.0% | 0.877 | 0.887 | 0.887 |
| 3. Early move only | 53 | 2.0% | 3.8% | -1.9% | 0.644 | 0.660 | 0.660 |
| 4. [added] Own mean split at 12-02 | 53 | 7.1% | 15.3% | -9.8% | 0.941 | 0.906 | 0.941 |
| 5b. [added] Series with 20+ traded days | 52 | 8.1% | 15.6% | -8.9% | 0.904 | 0.904 | 0.904 |
| Check: dividend-adjusted tags [added] | 53 | 11.7% | 15.3% | -4.3% | 0.693 | 0.736 | 0.736 |
| Check: without half days | 51 | 6.9% | 16.0% | -10.8% | 0.954 | 0.941 | 0.954 |
| Check: without the 10-30 clock cluster | 46 | 7.4% | 17.8% | -12.6% | 0.969 | 0.957 | 0.969 |

No check flips the answer. Longs alone and shorts alone are both -9.1% adjusted in the main version.
**Can the test see anything?** Yes. [added] A hindsight label, whether SPY rose or fell after 09:50, gives an adjusted 29% (p 0.019, the smallest possible). It is unknown until the close, so it is a check of the test, not a signal.

## How it was done
- 249 series (124 long, 125 short; setup x side, 5+ traded days, all accounts). A day's value is the mean R minus the series' own mean, averaged over series per side.
- Dropped for under 10 series on a side: 10-06, 10-07, 10-08, 10-09. Typical session: 39 long and 44 short series. One session's average moves by 0.21R (long) and 0.27R (short), one standard deviation.
- Doubles across accounts within 120 seconds: 55 of 47,822 trades removed. 10,000 shuffles; 52 circular shifts, so the smallest shift p is 0.019. The raw share was recounted with separate code and agrees.

## Problems and limits
- **Config 5 (30+ traded days) could not run as written:** only 8 long and 17 short series qualify, so no session has 10 on both sides. I used 20+ days instead (5b), picked from counts before any result was printed.
- Setups share the same sessions, so there are 53 facts here, not 249.
- Tags rest on the 0.30% and 0.20% cuts, and 12 of the 57 Live tags sit very close to one. Dividend dates and size are from memory, not checked.
- 10-26 (first entry 10:40), 12-03 (10:05) and late polls on 12-17 and 12-18 were kept.
- Rule changes in the window: lineups 11-16, 11-20, 12-07, 12-09, 12-10, 12-15, 12-17, 12-21; ARENA 12-02 (-2R per-setup stop, 0.125% size); halt scaling 12-03.

**Configurations here: 8** = 3 planned + 3 [added] planned by the critic (4, 5, 13; 5 could not run) + 2 further [added] (5b = 14, hindsight check = 15). The study total goes from 13 to 15. The two sensitivity checks were pre-registered and are not counted.
No result by tag is listed, for any setup or family. Files: `panel.py`, `power.py`, `t3.py`, `control.py`, `power.json`, `results.json`.
