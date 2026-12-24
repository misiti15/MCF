Educational only — not financial advice
# Stop exits: real quotes vs paper vs our cost model (track t1_stops)
Source: Live (paper) vs SIP tape. 5,466 usable stop exits (of 5,468), 9 testing accounts, 29 sessions, 11-12..12-23.
Brackets = 90% range, resampling whole sessions. Stop leg only; entry leg not included. Rule changes inside: 11-20 stop rounding, 12-02 ARENA.
**Answer: LR8's stop charge was larger than the tape estimate, on average, in every cell checked and on all 29 days.**
| per trade | mean |
|---|---|
| Tape fill worse than paper by | -0.004R [-0.005, -0.002] = -0.5c [-0.7, -0.2] (paper was slightly too harsh) |
| LR8 stop charge | 0.048R, 5.2c |
| Margin (LR8 minus tape) | **+0.052R [+0.048, +0.058]**, clustered t 16.5; median lot +0.043R; dollar-weighted +0.043R |
- **Trigger case:** a (tape touched first) 4,882 lots +0.052R [+0.048, +0.058]; b 37 lots +0.037R [+0.010, +0.054] (thin);
  c 547 lots +0.054R [+0.047, +0.062]. Case c cannot show the paper delay; 411 of its 547 exits are > 0.02R better than the journal stop (moved stops).
- **Period:** before 12-02 +0.054R [+0.048, +0.064]; from 12-02 +0.048R [+0.045, +0.051].
- **Price:** under $10 +0.102R [+0.092, +0.113] (148 lots); $100+ +0.048R [+0.043, +0.054]. LR8's 2c floor weighs most on cheap names.
- **Time:** lowest after 15:45, +0.042R [+0.035, +0.049]. From 15:55 (66 lots) +0.038R [+0.008, +0.064], and 21% of those lots lost more than LR8 charged.
- **Bid-ask gap / stop distance:** under 2% +0.035R [+0.031, +0.038]; 20%+ +0.078R [+0.062, +0.094].
- **Accounts:** +0.042R [+0.037, +0.047] (D) to +0.071R [+0.058, +0.086] (Setup Generator).
- **Speed:** 0 s +0.067R [+0.062, +0.074]; 0.25 s +0.052R; 1 s +0.050R [+0.046, +0.057]; 2 s +0.049R [+0.044, +0.055].
- **Other trigger rules [added]:** odd lots can trigger +0.061R [+0.057, +0.068]; quote at the paper fill +0.047R [+0.042, +0.054].
  Without wide / stale quotes +0.052R [+0.048, +0.058].
**How late paper is (cases a + b).** Median 1.9 s after the first round-lot print at the stop; mean 3.7 s [3.4, 4.2]; p90 5.6 s; p99 45 s (search window is 90 s).
The delay is real: where the quote moved, paper matches the quote at its own time in 39% of lots and at the trigger in 5%.
Waiting did not flatter paper on average: price moved further against us, 0.005R [0.003, 0.007].
**Tail.** LR8 charged less than the tape loss on 3% of lots. Tape add-on p90 +0.014R, p99 +0.098R, worst +0.58R.
- Worst 20 lots: margins -0.13R to -0.54R, sum -5.0R against +285R in total. They do not drive the average.
- Halts: none seen (no 5-minute hole in the 1-minute bars; halt messages were not checked, so a short pause could be missed).
- Mostly a briefly wide quote: 15 of 20 had a bid-ask gap over 0.2R (median 0.49R). Five had the tape fill > 0.5R past the stop.
- 4 were in the 15:55 flatten minute (SNX, CNI twice, HTFL), 3 at 14:00 on 12-09 (VMC, BKE, COP), 2 were moved stops (APP, PYPL).
- In 16 of the 18 with a tape trigger, paper filled at about its own quote seconds later, after the wide quote had closed up.
**Days.** No negative day. 11-25 (1,179 stops) is 19% of the summed margin and 11-17 is 13%; without 11-25: +0.054R [+0.049, +0.060].
Lowest: 12-22 +0.030R and 12-02 +0.030R (single days, no range).
**Limits**
- Paper itself fills at the quote, so it agreeing with a quote-based estimate is partly built in. This shows paper used fair quotes, NOT that a real
  stop order would get them: no queue, no market impact, no real order sent.
- Displayed size was smaller than the order on 0.5% of lots (10% of 50+ share orders); the tape loss is understated there. Accounts not added up here.
- Before 11-20 the broker stop could sit up to 1c tighter than the journal stop (not corrected). Same trades repeat across accounts:
  one lot per date / symbol / side / stop gives +0.053R [+0.049, +0.060].
Configurations: 7 computed (0.25 s, 0 / 1 / 2 s, odd-lot, paper-time, wide/stale), all named in PREREG / AMENDMENTS. No new ones; extra cuts only.
Chart: ../charts/t1_stops_add_on.png. Run: `python3 analyze.py <datadir>` (6 s; needs matplotlib).
