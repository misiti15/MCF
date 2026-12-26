**End of week (12-21 to 12-24): more setups green than red, but the half day tipped us red**

See previous posts for the basics. Short version: an automated day-trading system I'm building with Claude (AI), on paper money. R = what we risk on one trade; every number is after costs. Short holiday week: 4 sessions, Thursday closed at 1 pm.

**Primary candidates (image 1):**

- Our top 10 setups, re-picked every night. Each day uses the list picked the night before (no hindsight).
- **-7.5R / -$50 on 16 trades**, 0 green days.
- By day: -4.8, no trades, -1.1, -1.6.
- Why so quiet: the list is mostly shorts, and the market mostly drifted up. So they sat out.
- Since the list went live (12-02): **+47.9R**, 7 green days. Without its best day it's +13.0R, so one day still carries a lot.

**Testing (all A-H):**

- **-26.5R / +$145** (Alpaca, our paper broker) on 797 trades.
- By day: -4.4, -34.4, **+40.2 (Wed)**, -27.9 (half day).
- Honest take: the arena as a whole was not positive in R this week.
- What was positive: Mon-Wed (+1.4R, before the half day's -27.9R), 52 setups green vs 39 red, Testing B (+27.2R) and G (+14.7R), and the dollars.
- R and $ don't line up because some trades are capped in size.
- **Since Day 1 (10-23):** all of Testing about **-2,468R / -$23.7k**. (11-05/11-06 broker glitch left out.)

**Two more of our best, last 5 sessions (3rd and 4th by R):**

- **Late-morning bounce buy (Testing E):** a big, busy stock that's down on the day ticks back up between 10:30 and noon while the S&P is up; hold till the close. 11 trades, +20.4R. Honest: 99% of it came on one day (12-18).
- **Gap-down rebound buy (Testing E):** buys stocks that opened 2%+ lower, 10:30 to noon, when most of the market is up, with a trailing stop. 22 trades, +17.4R, 3 of 5 days green, but 87% came on 12-18.
- Both computer-made. Fun to watch, not proven yet.

**What the research tested (image 3):**

- **14 ideas tested, 0 passed.**
- **Skip long holds on half days:** those trades lost on both half days, but the "why" didn't hold up. Fail, parked until the next early close.
- **Breakaway gap buy** (stock gaps above its 20-day high): 4 versions, all lost after costs. Fail.
- **Bigger profit target on 2 shorts:** +6.6R over 20 sessions, but 58% from one day. Fail, retired.
- **Inverse-fund test** (shadow only, no real orders): -114.3R over 841 trades. Closed.
- Plus 3 nightly ideas, 5 outside ideas and 2 scoring tweaks: none beat what we have.
- One useful build: a fast single-setup checker (about 13 seconds a session) that matches live closely. Record only for now.

**Coming up (from 12-28):**

- Regular reshuffle: 3 weak setups move to the Graveyard.
- The setup generator runs faster (same picks).
- A new alarm if a session starts late.
- No change to how any setup trades.

**Graveyard:** we're not exploring those setups right now.

**Reps matter (image 2):**

- **1,630 live trades** this week across 154 setups, in 4 sessions (one a half day).
- **47,822 live trades** since 10-06, over 57 sessions; 306 different setups have traded.
- Every setup needs reps and exposure for a fair verdict, so equal playing time matters.

**Our rules in one line each:**

- **R:** results in units of what we risked; +1R = made what we risked, -1R = lost it.
- **-2R stop per setup:** a setup down 2R in a day sits out the rest of it, and open trades count too.
- **Account backstop:** since 12-03, a testing account stops new trades at -2.5R × its number of setups (replaced the flat -20R stop).
- **Costs always in:** every number is after trading costs.
- **Paper before real money:** a 4-step check first, and nothing has passed step 1.
- **Primary candidates:** 20+ live trades, still positive without their best day, then the top 10 by a steady-results score, re-picked nightly.
- **The Graveyard never deletes:** benched setups stay on the record and can be re-tested.

**Rule changes:** 12-02 one rulebook for every account; 12-03 the account backstop above; 12-21 reshuffle (14 weak setups out, 15 new ones in, mostly computer-made); 12-22 a seat-check tweak (no trading change). Coming 12-28: the reshuffle, faster generator and late-start alarm above. Numbers before 12-02 ran under older rules.

As always, thanks so much for the support and input!

Fun stuff!

Educational only — not financial advice.
