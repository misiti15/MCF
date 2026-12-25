Educational only — not financial advice

# B12 pre-registration — when one setup fires on 50+ stocks at once, what does the market do next? (Explorer-B, 2026-12-25) — DRAFT

Written before any return after a pile-up was read. Research only: no setup, exit, cap, config or ledger change.

**Why.** Live has seen piles go both ways: 12-09 long piles were followed by SPY −0.3%, 12-10 short piles by a further fall (backlog nightly-1209). Is the pile itself information about the index?

**Rival stories, all falsifiable**
- *Crowd is right:* 50 stocks meeting one pattern in one bar is broad pressure that slow funds keep feeding. The index then moves the setup's way.
- *Crowd is late:* the pattern needs a move that has already happened, so it completes near the end of it. The index then moves against the setup.
- *Only an echo:* the pile just restates the index's last half hour. After matching on that move, nothing is left.

**Already known.** BURST1 / BURST2 (29 configs), pile-up caps and weights (PILEUP-1130): the setups' own burst trades are no worse than their other trades. BREADTH-1125: share of stocks above VWAP does not forecast the close (0 of 12). BURST-1222: 006's burst lots were its better lots. None asked what the index does after a pile. Prior: "only an echo".
**Rule 26:** this is a measurement and at most a separate index trade. It is not a day-type switch, cap or filter on any setup, and nothing here can be used as one.

## Data
- 5-minute SIP bars, split-adjusted, for the 1,226 lab symbols (`code/fetch.py`); features by the 2-year screen's own code (`code/fires.py`). Label: **5-minute rule replay, 2021-2024** and **2-year screen, 2025-2026**. SPY 1-minute bars for the trade.
- Rules: 343 frozen Setup Generator rules (200 POOL1222 + 143 GEN modules). A signal = first qualifying bar per stock and day, 09:50-15:00.
- **FIT 2021-01-04..2022-12-30, CHECK 2023-01-03..2024-10-31, RECENT 2025-03-24..2026-12-23.** The rules were all chosen on 2024-10..2026-12 because they made money there, and much of that money was the index moving their way (B8). So RECENT is tilted towards "the crowd is right"; it is shown apart and decides nothing. FIT + CHECK is clean ground (its last month, 2024-10, overlaps the screen and is dropped from CHECK as a sensitivity).
- Locked block 2024-11-01..2025-02-28 never requested. Half days and 2026-12-02, 12-03, 12-15, 12-16 dropped. The symbol list is today's, so dead names are missing and early years hold fewer names; that changes how often 50 is reached, not SPY's later move.

## Pile-up
- One rule has >= 50 first signals in the same 5-minute bar. **Fresh** = not the first bar of the rule's window: on that bar everything that already qualified is released at once, which is a clock effect. Window-open piles are shown separately.
- Side = the rule's side. Several rules often pile up together, so the unit is **the first fresh pile per day and side**; a day's value is the average of its (one or two) sides. All t-values are on days.
- Entry = SPY open two minutes after the pile bar closes (bar close + decision ~54 s, next full minute). Return to +60 minutes. **Signed**: + = SPY goes the setups' way. In bp, before costs.

## Tests (FIT + CHECK, two-sided, Holm at 5%)
| # | Question | Statistic |
|---|---|---|
| P1 | Does SPY go the setups' way in the next 60 minutes? | mean signed return, HC t on days |
| P2 | Is there anything beyond an echo? | signed return minus the average of the 5 nearest bars without a pile of that side within 60 minutes either way, from other days of the same period, same clock +-10 minutes; nearest in SPY's last 30 minutes, SPY since its open and breadth (each divided by its spread) |
| P3 | Do long piles and short piles differ? | mean signed return after long piles minus after short piles, day-clustered |
| P4 | Bigger pile, bigger answer? | Spearman of signed return on pile size (largest rule count at that bar), first fresh pile of >= 20 per day and side |
| P5 | Is it one index bet? | the piled stocks' own next 60 minutes minus the average stock's at that minute, signed, first fresh pile per day and side: is any stock choice left? |

Descriptive (no pass route): 15 / 30 / 120 minutes and 15:55; N >= 100 and >= 5% of eligible stocks; window-open piles; against / with SPY's last 30 minutes; pool mechanism class; QQQ and IWM; by year; RECENT for all five.

## Setups (24 configs)
{with, against} the pile x trigger {first fresh N >= 50; first fresh N >= 100} x state {any; SPY's last 30 minutes ran the setup's way; ran against it} x exit {60 minutes; 15:55}. SPY, one trade per side per day. 1R = 0.25 x SPY's 14-day ATR (known before the open); stop 1R, no target. 1-minute bars, stop first, gap through the stop fills at the open. LR8 costs: 1 bp entry, max($0.01, 1 bp) market exit, max($0.02, 4 bp) stop exit, fees.
- The two best on FIT by day t (>= 30 days, average > 0) are frozen and pushed, then scored once on CHECK. None positive = best "with" and best "against" scored for the record only.
- **PASS:** CHECK net R > 0 with day t >= 2.52 (sqrt(2 ln 24)); FIT + CHECK w/o best day > 0 and best-day share < 50%; positive in at least 3 of 4 years; above the 95th percentile of 1,000 placebo runs (same side, clock and exit on random days without a pile, same year); still positive one minute later; same sign in RECENT.
- **PROMISING:** CHECK net R > 0 and w/o best day > 0, and P1 has the matching sign in FIT and in CHECK, but a PASS line is missed. **FAIL:** anything else.

## Live (description only)
All testing accounts since 2026-10-06, no Graveyard, identical signals once: bars where one setup opened or signalled >= 20 names within 5 minutes; SPY's signed next 60 minutes; and those lots' R against SPY's signed move. LR8 R. No verdict.

## Counting
5 tests + 24 setups + descriptive cuts as listed (counted in NOTES). Later looks are post hoc and cannot be findings.

## Counts and power (no return after a pile was read; `code/counts.py`, results/counts.csv)
- Sessions: FIT 501, CHECK 458, RECENT 434. Days with a fresh pile of >= 50: FIT 270, CHECK 183, RECENT 240 (both sides on 117 / 48 / 99). Of >= 100: 135 / 49 / 117. Of >= 20: 420 / 382 / 397.
- In 44% of the first piles the rule's own market condition switched on at that very bar, so the "pile" is the index crossing a line. Shown as a descriptive split.
- SPY's 60-minute move on 2021-24 days without a pile has a spread of 16 to 22 bp; pile days are wilder, so assume about 35. Then P1 (453 days) sees about 4.6 bp with 80% power (5.7 at the strictest Holm step), P2 a little more, P3 about 7 to 9. The SPY round trip costs about 2 to 3 bp. A FAIL therefore rules out an edge above roughly 5 bp, not a smaller one.
- Setups: 183 CHECK days need an average of about 9 to 10 bp for t 2.52 with 80% power; the state and N >= 100 versions are far thinner.
