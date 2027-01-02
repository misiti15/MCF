**End of week (12-28 to 12-31): the last afternoon of the year bit us**

See previous posts for the basics. Short version: an automated day-trading system I'm building with Claude (AI), on paper money. R = what we risk on one trade; every number is after costs. Holiday week: 4 sessions, market closed Friday for New Year's.

**Primary candidates (image 1):**

- Our top 10 setups, re-picked every night. Each day uses the list picked the night before (no hindsight).
- **-4.6R / -$30 on 70 trades**, 1 green day of 4.
- By day: +5.3, no trades, -1.8, -8.1.
- The swing: on Thursday one morning short setup (Testing A) took 16 trades in 16 minutes, then the market bounced: -12.9R. The rest of the list made +4.8R.
- Since the list went live (12-02): **+43.3R**, 8 green days of 19. Without its best day it's +8.4R, so one day still carries most of it.
- Monday's list: 8 shorts, 2 longs.

**Testing (all A-H):**

- **-208.7R / -$1,191** (Alpaca, our paper broker) on 1,018 trades.
- By day: -1.6, -45.0, -0.4, **-161.8 (Thu)**.
- Honest take: our worst week since every account moved to one rulebook (12-02).
- Thursday the market slid until 12:50, then bounced. Shorts opened after 1 pm: 206 trades, -118.5R.
- One short setup in Testing F lost 54R, a quarter of the week. It's already on the exit list; that review waits on my call (holiday Friday).
- Bright spot: a computer-made late-morning short in Testing E, +27.3R on 83 trades, 5 of its 6 days green. Only 6 days, so reps, not a verdict.
- 31 setups green, 44 red. Costs were 38.7R, so costs weren't the story.
- **Since Day 1 (10-23):** all of Testing about **-2,677R / -$24.9k**. (11-05/11-06 broker glitch left out.)

**What the research tested (image 3):**

- Short week, and research paused for about two days. Still: **32 studies scored, 0 new setups passed.**
- The common wall: we can spot who will move big, not which way. Picking stocks earns ~0.07R a trade before costs; costs are ~0.11R.
- 4 outside and nightly setup ideas: all failed. "Short after a failed spike" was really bad (-0.135R a trade).
- 10 tweaks and trade tags hit their ~20-session score: all failed.
- Tuning 3 testing setups: 6 copies, none better.
- 3 useful tools passed: a better volatility forecast, fresher backtest costs, a short-selling-rule check. Measurements, not setups.
- 22 new computer-made setups went in, all longs. In a down week, 14 of the 17 extra picks never traded.

**What we change (from 01-04):**

- No change to how any setup trades.
- The safety watchdog ran out 36 minutes before Thursday's close (every account still closed flat), so its cover gets extended. Plus a file-size alarm and on-time evening reports.
- The setup generator adds a second pick list that skips trades our filters would refuse (report only).
- One computer-made setup graduates into Testing G.

**Graveyard:** we're not exploring those setups right now.

**Reps matter (image 2):**

- **1,546 live trades** this week across 131 setups, in 4 sessions.
- **49,389 live trades** since 10-06, over 61 sessions; 316 different setups have traded.
- 85 of 199 active setups didn't trade this week (many only switch on in up markets).
- Every setup needs reps and exposure for a fair verdict, so equal playing time matters.

**Our rules in one line each:**

- **R:** results in units of what we risked; +1R = made what we risked, -1R = lost it.
- **-2R stop per setup:** a setup down 2R in a day sits out the rest of it, and open trades count too.
- **Account backstop:** since 12-03, a testing account stops new trades at -2.5R × its number of setups (replaced the flat -20R stop).
- **Costs always in:** every number is after trading costs.
- **Paper before real money:** a 4-step check first, and nothing has passed step 1.
- **Primary candidates:** 20+ live trades, still positive without their best day, then the top 10 by a steady-results score, re-picked nightly.
- **The Graveyard never deletes:** benched setups stay on the record and can be re-tested.

**Rule changes:** 12-02 one rulebook for every account, plus 3 setups from an outside research set; 12-03 the account backstop above; 12-28 reshuffle (3 weak setups out), 5 new computer-made setups, late-start alarm; 12-29 2 out, 5 in; 12-30 12 new longs. Numbers before 12-02 ran under older rules.

As always, thanks so much for the support and input!

Fun stuff!

Educational only — not financial advice.
