Educational only — not financial advice

# B16 — which entry events move price by more than they cost? (Explorer-B, 2026-12-27) — verdict: **FAIL**

**Short answer: none that we could confirm. We tested 14 ordinary entry events, up and down, over 15 to 120 minutes: 112 combinations ("cells"). In 74 of them the average move in 2021-24 was clearly smaller than one round trip. Two passed every 2021-24 test (bigger than cost, beyond luck, better than similar stocks), and both failed the check on 2025-26. The other 36 are undecided.** Nothing goes on to setup design.

- **What does happen is a small pull-back.** After most events the price gives back about 2 bp (100 bp = 1%), against a cost of about 7 bp. It shows up in both periods, though against similar stocks it is clear only in 2021-24. Either way it is too small to trade.
- **The two that failed only at the check are one idea:** buying a stock that has dropped far below its average price of the day (VWAP), held 60 or 120 minutes. Counted per trade after costs, it about broke even in 2021-24 (+1.2 / +1.3 bp). In 2025-26 it lost 5.0 bp at 60 minutes and 0.6 bp at 120.
- **The event's name added little in 2021-24** once we matched on how far the stock already was from VWAP (60 minutes, found afterwards). 2025-26 could not confirm it.

![Move against cost](charts/move_vs_cost.png)

- **Move** = the stock's return after the event with the market's part removed, before any stop or target. Entry at the next 5-minute bar's open. A minus means the move reversed.
- **Data:** easy-to-borrow ordinary shares, $50M+ a day. Source: **5-minute event study** (returns, not a simulator, not Live), except earlier results and live quotes, labelled where used. MAIN 2021-04 to 2024-09, 875 days. RECENT 2025-05-28 to 2026-12-23, 389 days. The locked block was never read.
- **Order:** plan pushed (836ff33d merge, plan commit ac140c08), counts next (5f828e9b), survivor list frozen (7989d437), then RECENT opened once.

## 1. The verdict table
| Result | Cells | Meaning |
|---|---|---|
| PASS / PROMISING | 0 / 0 | |
| DID NOT REPEAT | 2 | passed every MAIN test, failed the check in RECENT |
| RULED OUT | 74 | whole 95% range (corrected for all the tries) inside the cost; in 29 of them the move is real but too small |
| UNDECIDED | 36 | mostly rare or noisy events: 10% days, 3% gaps, filled gaps, far from VWAP, 1-ATR days |

- **The "no" answers are firm at this cost.** In MAIN, 73 of 74 hold when each trade counts equally. In RECENT all 74 averages stayed inside the cost, and 68 pass the full ruled-out test again.
- **Fully ruled out at all four holding times:** opening-range breaks, new day highs and lows, breaks of yesterday's high or low, VWAP crosses, RSI turns, six-bar runs, and heavy volume without a move.
- **Meaning of "ruled out":** the *average, unfiltered* move in liquid names still listed today. It does not cover filtered versions, other holding times or rare big moves.

## 2. The one candidate: buy a stock 0.75 ATR below VWAP (ATR = normal daily range)
Bought, before costs. n = all events (on 791 days in MAIN, 378 in RECENT); days = those with 3 or more events, used for the each-day-equal columns:

| | n / days | each day equal, bp | day t | w/o best day | best-day share | each trade equal, bp | cost, bp |
|---|---|---|---|---|---|---|---|
| 60 min, MAIN | 8,799 / 599 | +14.8 | 6.2 | +14.4 | 3% | +8.3 | 7.1-7.4 |
| 60 min, RECENT | 5,936 / 333 | +7.7 | 1.9 | +6.9 | 11% | **+1.9** | 6.9-7.1 |
| 120 min, MAIN | 8,799 / 599 | +12.5 | 4.2 | +12.0 | 4% | +8.4 | 7.1-7.4 |
| 120 min, RECENT | 5,936 / 333 | +10.4 | 2.2 | +9.5 | 9% | **+6.3** | 6.9-7.1 |

- **60 minutes failed clearly. 120 minutes missed narrowly,** by 0.3 to 0.6 bp.
- **We cannot say the bounce has gone.** The drop between periods is within noise (t 1.3 and 0.3), and RECENT was too short to prove a profit after costs.
- **Both periods together, each trade equal: −1.3 bp at 60 minutes and +0.5 bp at 120, after costs** (n 14,735 on 1,169 days, day t −0.7 and 0.3; w/o best day −1.7 and −0.1; best-day share n/a as the 60-minute total is negative, and 115% at 120). That is flattered, because the idea was picked on MAIN.
- **Against similar stocks in RECENT:** +4.9 bp (t 1.2) and +6.7 bp (t 1.5), both under the 7.1 bp cost.
- **By year,** each day equal after costs, it was already negative in 2024: −1.0 bp (60 min) and −5.5 bp (120).
- **Crowded days were poor.** In 2021-24 quiet days paid and crowded days did not; 2025-26 leans the same way but is within noise. The busiest tenth of days hold 46% of the signals.
- **It overlaps B14's "plunge" lead** (27 to 29% of its signals). Without those and without short-sale-rule stocks, RECENT at 60 minutes falls from +7.7 to +3.0 bp (n 3,885, 304 days, t 0.65, w/o best day +2.0, best-day share 35%). MAIN barely moves: +14.4 bp (n 6,060, 536 days, t 5.8, w/o best day +14.0, share 3%).
- **Related ideas failed before.** An ETF VWAP-band fade with stops (outsider_1222 s15, its own simulator, fit / check periods) made −6.3 / −8.8 bp after costs: w/o best day −7.1 / −9.9, day t −2.1 / −1.6, no best-day share because the total is negative. On stocks, 0 of 64 CWT13 versions passed.

## 3. The small pull-back (post hoc)
| All cells averaged, one number a day | days | move, bp | day t | w/o best day | best-day share |
|---|---|---|---|---|---|
| MAIN | 875 | −2.2 | −8.6 | −2.2 | 2% |
| RECENT | 389 | −1.9 | −4.5 | −1.8 | 3% |

- 92 of 112 cells reversed in MAIN and 93 in RECENT. The cells overlap a lot, so these are not separate proofs.
- **Against similar stocks at the same minute** it is −1.5 bp in MAIN and only −0.8 bp in RECENT, where luck could explain it.
- **Distance already travelled explains most of it in MAIN.** Of 28 event-and-direction pairs at 60 minutes, 9 beat luck before matching. After matching on distance from VWAP it is 1, on the move since 09:50 also 1, on the move since yesterday's close 3. RECENT had none before matching, so it cannot confirm this.
- **Do not flip the breakouts.** Fading everything earns about 2 bp and pays about 7.

## 4. Is the cost bar fair? Probably too kind
- The study charges about 7 bp on average. Median quoted spreads per name from late 2026 are higher on about 70% of the events (mean 13.5 to 15.6 bp). That is a stand-in: spreads at the events themselves were not measured.
- At **half** the cost one cell (120 minutes, above) would become PROMISING. None would pass.

## 5. What to take from this
1. **A plain breakout, VWAP cross, RSI turn or run of bars showed no edge by itself** over 15 to 120 minutes, on average, in liquid easy-to-borrow names. For a new setup built on one, it helps to note where the rest of the edge should come from. Information only; admission rules are unchanged.
2. **Once the bars are built, a table like this takes minutes.** The 36 undecided cells are where more data could still change the answer.
3. **What this does not say:** that any Live setup should be changed or switched off. Setups add filters, stops and targets, and none were tested here.

## Counting, checks and limits
- **Configs:** 112 planned, all scored. No exits were tested, because nothing passed. About 3,760 post hoc looks by four checkers (4 + 424 + 1,170 + 2,160) are description only, as are 2 more by the author (pooled.py).
- **Before scoring,** three critics fixed the plan: coil and pullback events dropped (rule 26, CWT12), "first time" now counted from 09:30, RECENT start date, stricter pass rules.
- **Rebuild:** separate code from raw bars reproduced 5 of the 14 events (40 of 112 cells): 95 to 100% of events matched and all 40 MAIN labels agreed. The other 9 events were not rebuilt, and both versions share the same input files. Removing or scrambling later bars changed 0 of 100 events.
- **Not in the plan, now stated:** beta needs 50 of the last 60 sessions; a bar with no print uses the last known price, so an exit during a trading halt is booked too kindly or too harshly. Using the first real trade instead (60 / 120 min, before costs): RECENT weakens to +6.3 / +9.0 bp (t 1.4 / 1.7, w/o best day +5.5 / +8.1, share 14% / 10%); MAIN rises to +17.1 / +14.7 (t 5.3 / 3.9, w/o best day +14.9 / +12.4, share 13% / 16%).
- **Luck line:** 3.62; other reasonable versions rule out 70 to 74 cells.
- **Tilt:** names that died are missing, which flatters buying dips; the easy-to-borrow list is from 2026-10-05, applied to all years; no hedge cost is charged, which favours the events. Same periods as B12 to B14, so MAIN and RECENT are not untouched.
- **April 2025** is in neither period.
- **No Live trade results are used,** so no Live rule change affects these figures. The spread comparison in section 4 uses live quotes from 2026-10-06 to 12-01.
- **Planned descriptions kept short:** hour of day showed no pattern (results/an1_curve.csv); the ranking by share of cost can be read from main.csv.

Files: PREREG.md, PROPOSALS.md, code/ (panel, score; sk1-sk3 = skeptics, an1 = structure), results/ (main.csv, recent.csv, verdicts.csv = all 112 cells plus placebo, survivors.json = the frozen list), charts/. The bars were scratch and are deleted; B12's fetch.py plus this folder's factor.py and panel.py rebuild them.

## Handoff to the coordinating session (the message could not be delivered from this run)
- B16 is done: FAIL. No owner decisions, no testing-admission candidates, no setup changes.
- PROPOSALS.md has one method note, one housekeeping check (exits inside trading halts) and one backlog line (record only).
- New topics are in TOPICS.md. Commits: plan ac140c08, counts 5f828e9b, frozen survivors 7989d437, recent period opened b2fb0df5, results eb69015d, topics 05d41e50.
