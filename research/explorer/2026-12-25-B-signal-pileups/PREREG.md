Educational only — not financial advice

# B12 pre-registration — when one setup fires on 50+ stocks at once, what does the market do next? (Explorer-B, 2026-12-25)

Frozen before any return after a pile-up was read; two critics' fixes are in. Research only: no setup, exit, cap, config or ledger change. `code/lib.py` holds the one shared version of every definition below; `code/test_lib.py` tests it on pile-free days and made-up numbers only.

**Why.** Live has seen piles go both ways: 12-09 long piles were followed by SPY −0.3%, 12-10 short piles by a further fall (backlog nightly-1209). Is the pile itself information about the index?

**Rival stories, all falsifiable**
- *Crowd is right:* 50 stocks meeting one pattern in one bar is broad pressure that slow funds keep feeding. The index then moves the setup's way.
- *Crowd is late:* the pattern needs a move that has already happened, so it completes near the end of it. The index then moves against the setup.
- *Only an echo:* the pile just restates what the index already did. After matching on that, nothing is left.

**Already known.** BURST1 / BURST2 (29 configs), pile-up caps and weights (PILEUP-1130): the setups' own burst trades are no worse than their other trades. BREADTH-1125: share of stocks above VWAP does not forecast the close (0 of 12). BURST-1222: 006's burst lots were its better lots. B11: after a sharp index spike SPY / QQQ give back +2.8 bp by 15:55, t 0.73. None asked what the index does after a pile. Prior: "only an echo".

**Rule 26.** This is a measurement and at most a separate index trade. It is not a day-type switch, cap, gate, size tilt or filter on any setup, and not a hedge for the setups' book. The Live section and the "against" setups may not be used to argue for any of these; that needs a new plan and the owner's yes first.

## Data
- 5-minute SIP bars, split-adjusted, for the lab symbols (1,179 files in the old range, 1,226 in the new; median names per bar 1,055 in 2021, 1,214 in 2026); features by the 2-year screen's own code (`code/fires.py`). Label: **5-minute rule replay, 2021-2024** and **2-year screen, 2025-2026**. SPY 1-minute bars for the index's move.
- Rules: 343 frozen Setup Generator rules (200 POOL1222 + 143 GEN modules). A signal = first qualifying bar per stock and day, 09:50-15:00.
- **FIT 2021-01-04..2022-12-30 (501 sessions), CHECK 2023-01-03..2024-09-30 (435), RECENT 2025-03-24..2026-12-23 (434).** The rules were chosen on 2024-10..2026-12 because they made money there, and much of that money was the index moving their way (B8), so RECENT is tilted towards "the crowd is right": it is shown apart and decides nothing. October 2024 overlaps that screen and is in no result. FIT + CHECK looks clean for the 200 pool rules; the full selection history of the 143 GEN modules was not traced.
- Locked block 2024-11-01..2025-02-28 never requested. Half days and 2026-12-02, 12-03, 12-15, 12-16 dropped (the day after a half day still uses a late print as its prior close). The symbol list is today's, so dead names are missing; that changes how often 50 is reached, not SPY's later move.

## The event
- **Pile** = one rule has >= 50 first signals in the same 5-minute bar. Only bars closing by 14:50 count, so entry + 60 minutes ends by 15:52.
- **Fresh** = (a) not the first bar of the rule's window, and (b) not a gate release: the rule's market conditions (all 343 rules have at least one, on SPY, QQQ or breadth) were already met one 5-minute bar earlier. In both cases stocks that already qualified are let through at once, which is a clock or index effect, not a crowd. Window-open and gate-release piles are each shown apart and decide nothing.
- **Unit = the FIRST fresh pile of the day, whichever side; one event per day, later piles are ignored.** If long and short share that bar, the larger rule count decides; an exact tie drops the day. An earlier window-open or gate-release pile that day does not remove the event; days without one are shown as a cut.
- **Entry** = open of the SPY minute that starts two minutes after the pile bar closes (10:00 close, 10:02 entry). The decision takes about 54 s, so the second minute is deliberate margin. **Exit** = the open 60 minutes later; 15:55 at the latest everywhere. **Signed**: + = SPY goes the setups' way. In bp (100 bp = 1%), before costs.
- **SPY's last 30 minutes** = price at the pile bar's close against 30 minutes earlier, from the 1-minute file; before 10:00 measured from the 09:30 open, never overnight. The same number serves the setups' state, P2 and the placebo. "Ran the setups' way" is judged by the pile's side, for "with" and "against" trades alike. Exactly zero drops the day from both state versions.

## Tests (FIT + CHECK, two-sided, Holm over 2 at 5%)
| # | Question | Statistic |
|---|---|---|
| P1 | Does SPY go the setups' way in the next 60 minutes? | mean signed return, robust t on days |
| P2 | Is there anything beyond an echo? | signed return minus the average of 5 matched comparison bars, same side sign |

**P2 comparison bars.** Another day of the same period, same clock +-10 minutes, judged only on what was known at that bar: no fresh pile of >= 50 of either side so far that day, and no pile of >= 50 of any kind or side at the bar or in the 60 minutes before. Piles LATER that day never disqualify a bar (dropping them would use the future). Take the 5 nearest from 5 DIFFERENT days. Distance = root of the summed squared gaps in SPY's last 30 minutes, SPY since its open and breadth, each divided by its standard deviation over all bars of the period. Events whose 5 bars average more than 1.0 away are left out and counted. The t adds up every contribution by calendar date (event +1, each comparison bar −1/5, each measured from its own group's mean), so reused days are counted. The remaining average gap in each matching variable is reported.

**How the stories are read**
- *Right:* P1 and P2 both positive after Holm.
- *Late:* P1 and P2 both negative after Holm, and P2 also negative on days where SPY's last 30 minutes ran the setups' way. If negative only where SPY ran against them, the finding is "fade rules failed", not "late".
- *Echo:* the 95% range of P2 lies wholly inside −5 to +5 bp.
- Anything else = not decided. A P2 that merely misses significance is never called an echo.

**Descriptive (95% ranges, no significance claim, no pass route)**
- P3: long piles minus short piles, as the difference in P2 (the raw difference contains market drift; P1 is shown per side).
- P4: is a bigger pile followed by more? Spearman of signed return on size, first fresh pile of >= 20 per day; size = the largest rule's count / stocks above that rule's own volume floor at that bar; both ranked within the calendar year.
- P5: the piled stocks' own 60 minutes from the NEXT 5-minute close (pile close + 5) minus the average stock with >= $20M a day, signed. The version from the signal close is shown beside it (contains bid-ask bounce). Not beta-adjusted: it shows whether there was a return beyond the average stock, not whether stock choice has skill. Around zero = not shown, not "one index bet".
- P1 and P2: by year, without 2022, equal-weight average of the four years, w/o best day; 15 / 30 / 120 minutes and 15:55; N >= 100; >= 5% of eligible stocks; first pile per day AND side; days with piles on one side / both; days with no earlier window or gate pile; SPY's last 30 minutes with / against; pool mechanism class; QQQ and IWM; P2 matched on SPY's last 30 minutes only. Window-open and gate-release piles; RECENT for P1-P5: same statistics, shown apart.

## Setups (12 configs)
{with, against} the event x state {any; SPY's last 30 minutes ran the setups' way; ran against it} x exit {60 minutes; 15:55}. SPY, one trade per day, on that same event; the state is a filter on it, not a search for a later pile that fits. 1R = 0.25 x SPY's 14-day ATR (known before the open); stop 1R, no target. Engine: the repo's own `mcf/backtest/engine.py` trade walk on 1-minute SPY bars (stop first; a gap through the stop fills at the open), no new simulator (rule 31). LR8 costs by `mcf.costs.lot_costs`: 1 bp entry, max($0.01, 1 bp) market exit, max($0.02, 4 bp) stop exit, fees at 2026-12-23 rates.
- The two best on FIT by day t (>= 30 days, average > 0) are the finalists. If none is positive, the best "with" and best "against" are scored for the record only and cannot pass.
- **PASS, all of:** CHECK net R > 0 with day t >= 2.23 (sqrt(2 ln 12), rule 18); FIT + CHECK w/o best day > 0 and best-day share < 50%; positive in at least 3 of 4 years; CHECK average above the 95th percentile of 1,000 placebo runs (each replaces every trade by one random bar from the P2 comparison pool: same year, clock +-10 minutes, same sign of SPY's last 30 minutes, same side, stop and exit); CHECK still positive when entered one minute later.
- **PROMISING:** CHECK net R > 0 with day t >= 1.3, CHECK w/o best day > 0, and P1 has the matching sign in FIT and in CHECK (positive for "with", negative for "against"), but a PASS line is missed. **FAIL:** anything else.
- RECENT is printed beside the verdict and does not change it.

## Order of reading
1. All 12 setups on FIT only. 2. Finalists written down, committed and pushed. 3. Only then P1, P2 and the finalists on CHECK, once. 4. RECENT and the descriptive cuts last.

## Live (description only)
All testing accounts since 2026-10-06, no Graveyard, identical signals once: bars where one setup opened or signalled >= 20 names within 5 minutes; SPY's signed next 60 minutes; and those lots' R against SPY's signed move. LR8 R. No verdict.

## Counting
2 tests + 12 setups + descriptive cuts as listed (each counted in NOTES). Later looks are post hoc and cannot be findings.

## Counts and power (no return after a pile was read; `code/counts.py`, results/counts.csv)
- Event days: **FIT 218 (109 long, 109 short), CHECK 127 (62, 65), RECENT 194.** By year: 65 / 153 / 79 / 48, so 2022 alone supplies 44%. N >= 100: 104 / 36 / 83 (descriptive only); N >= 20: 386 / 312 / 350. First gate-release pile: 159 / 89 / 167 days; window-open: 152 / 59 / 132.
- Of the 345 FIT + CHECK events, 120 come after an earlier window-open or gate-release pile of the same side; 97 days have fresh piles on both sides, 15 of them in the same first bar (no exact tie). SPY's last 30 minutes ran the setups' way on 170 days, against on 175.
- P2 matching: 41,157 allowed bars on 907 days; median distance 0.35; 35 events left out (17 FIT, 18 CHECK), so 310 remain; comparison bars come from 565 days, the busiest used 23 times.
- Assuming a 35 bp spread on pile days (a guess; 16 to 22 bp on days without a pile), P1 on 345 days has 80% power for about 5.3 bp (5.8 at the stricter Holm step); P2 needs a little more. An "echo" reading needs P2 within about 1 bp of zero at that spread, so "not decided" is a likely outcome. An unfiltered setup on 127 CHECK days needs about 9.5 bp a trade AFTER costs (round trip about 2 bp, 5 if stopped) for 80% power at t 2.23; a state version (about 60 days) about 14 bp.
- What a null result rules out is read only from the 95% range of P1 and P2, printed with the actual spread. A setup FAIL means "not shown", not "no edge".
