Educational only — not financial advice.

# Check of T2 trade start (own script `verify.py`, own numbers `results.json`)
- Starts, bars (50 of 12,240), dispatch times, ready times (4.8 / 5.7 / 6.6 min) and trade counts reproduce from the raw data. Differences are only bootstrap draws.
- **Lost-trades headline is not the frozen measure.** AMENDMENTS 12 = baseline minus actual, 09:50 to first poll + 30 min. That gives -24 trades (-64 to +19) for the 9 testing accounts, so no loss shown; R +1.5 (-30 to +28). The 43 counts only trades normally opened before the first poll and should be labelled [added].
- **"A first poll at 09:53 loses the bar" is too strict.** Opening-range stop-entry setups (orb20_a, BEG-ORB...) still acted on the 09:49 trigger after a late start: matching trades by decision bar, 5 testing and 3 Graveyard trades from the missed bars were still made. Net by bar: 39 testing (13-72), R -7.5 (-34 to +11); Graveyard 17 (10-27).
- 09:23 as latest dispatch is worst parts added together; the latest start seen to reach 09:30 is 09:21:45.
- **Unlisted conflict, matters for the simulator:** the 12-17 inbox note says dispatched 09:36, jobs picked up 09:48; GitHub shows the run created 09:48:33 (12 min later). With 12-21 (09:23 noted, 09:30:21 created, 7 min) that is two starts where the wish came well before the run. 12-18: the inbox says the start task was blocked again and the start was owner-approved. The 4.8-6.6 min runs from run creation, so it leaves this wait out.
