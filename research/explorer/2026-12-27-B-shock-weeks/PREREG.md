Educational only — not financial advice

# PREREG — B18: do shock weeks pay the same way every time? (Explorer-B, 2026-12-27)

Written before any intraday outcome was computed. Only daily bars were read (SPY's ranges define the weeks; stocks' prior-day facts define the universe). Three critics (statistics, prior work, code) attacked the draft; their fixes are in.

**Question.** April 2025 made most of the 2-year history's winners. Mark "shock weeks" from facts known the evening before. In the OTHER shock weeks since 2016, which side and which mechanism paid after 10:00, and was it more than cost?

**Rule 26.** Measurement of separate mechanisms. A pass gives no switch, filter, size or cap for any existing setup; the switch version was already 0 of 196 (bdi/p1_1029), the "volatile regime" cells in swarm_1207 D16 were all noise, and B11 found shaky markets no different (+8.3 bp, t 0.85). At most a result becomes a NEW setup candidate (rule 28). Index tests take their direction from 09:50 onward; S2 and S3 rank single stocks and make no market call.

**Prior work (all days unless noted): a pass is unlikely.** Only the shock-week condition is new, so HOLD is opened once here but is not untouched.
| | Earlier result, bp before costs |
|---|---|
| I1 | nothing direct; SPY dip bought at 09:50: about 0 (indexlink) |
| I2 | big mornings followed through 57.9% in 2016-22, 49-50% since (pmdir_1127); sharp moves gave back +2.8 (B11) |
| I3 | +4.8 / +3.9 (outsider s03), stressed tape -0.8 / -3.3 (r03), 2020 +3.2 (wildcard_1127), cost 2-3. **Replication: printed, not in the verdict** |
| S1 | the opposite trade +4.0 / +3.1 (outsider s22); -2.8 (B5); pull-back about 2 (B16) |
| S2 | +1.7 / -0.3 (outsider s21); big news gaps drift +33 the other way (B6) |
| S3 | long leg -7.8 / -11.3 (outsider s25): against the story |
| S4 | nothing direct |
| S5 | about zero to slight reversal (bdi/1223 PMDRIFT, bdi/1118 EODREV1, outsider r01) |

## Shock week (frozen; code/lib.py `shock`)
True range of SPY in % of the prior close. Trigger evening: mean of the last 3 sessions >= 2.0 x the median of the 60 sessions before those 3 (at least 15) AND >= 1.5%. The next 5 sessions are shock days; new triggers extend the spell. Shock days less than 10 sessions apart are one **episode**. History restarts after the locked block.
Result: 376 days, 27 episodes; 371 days after half days are dropped. **April 2025 (04-07..04-21) is the discovery episode: shown alone, never in a verdict.** That leaves 26.
- FIT 2016-2020: 12 episodes. HOLD 2021-01..2024-10 and 2025-10..2026-12: 14 episodes (10 + 4). HOLD contains the program's older holdouts (Apr-Jun and 16 Sep-5 Oct 2026); nothing is chosen on them. The Nov-Dec 2026 episode was already seen Live.
- Variants, description only: multiple 1.75 and 2.5; floor 2.0%.

## Data
Alpaca SIP 10-minute bars, raw, all shock days plus calm control days (same number per calendar year, at least 20 a year, drawn with seed 18 from sessions with no shock day within 10 sessions). Half days dropped. Locked block 2024-11-01..2025-02-28 never requested.
Stocks per day, all from prior-day data: raw close >= $5, 20-day dollar volume >= $50M, 60 daily returns (20-60 in the first weeks of 2016 and after 2025-03-03: 17 sample days, April 2025 among them); one ticker per company; dead tickers included (B6 list). Funds and notes removed by name with a hand-checked keep list; unnamed dead tickers removed when their 60-day R2 with SPY > 0.7, plus eight named leveraged or volatility notes. A stock-day is dropped if Alpaca's adjusted price jumps where the traded price did not (wrong spin-off adjustment), in the 60-day memory or in today's opening gap. Beta = 60 daily returns; S4 ranks on the unclipped beta, hedges use it clipped to 0.2-3 and shrunk. About 1,080 stocks a day.
Label: **10-minute event study** (returns, not a simulator).

## Eight tests (entry = open of the bar at the entry time, decided on the bar that closed then; exit = 15:50 open)
| | Trade (positive = the story is right) | Who is forced |
|---|---|---|
| I1 | long SPY+QQQ, 10:00 to 15:50 | side test: fear premium paid in the day |
| I2 | SPY+QQQ in the direction of their own 09:50-11:00 move, 11:00 to 15:50 | funds still cutting risk |
| I3 | SPY+QQQ in the direction of 09:50-15:20, 15:20 to 15:50 | leveraged ETFs and option hedgers near the close |
| S1 | long the 10% weakest, short the 10% strongest since 09:50 (move beyond beta x SPY), 11:00 to 15:50 | market makers paid to absorb rushed selling |
| S2 | long the 10% largest gaps down, short the 10% largest gaps up (beyond beta), 10:00 to 15:50 | overnight panic orders at the open |
| S3 | long yesterday's 10% weakest, short its 10% strongest (beyond beta), 10:00 to 15:50 | margin calls end |
| S4 | long the 10% lowest beta, short the 10% highest beta, each stock hedged with SPY, 10:00 to 15:50 | investors dump risky names all day |
| S5 | with the move 09:50-15:00 (beyond beta): long top 10%, short bottom 10%, 15:00 to 15:50 | late forced orders |
S-legs: equal weight, each stock hedged with beta x SPY; number = average of long-leg and short-leg return (per dollar of stock), so it compares with one round trip. Long and short legs always shown apart. Two-sided: the reverse trade may win.

## Score
Day value in bp before costs. **Cost per round trip:** stock entry 1 bp + 1 cent (x1.4 before 10:30), exit max(1 cent, 1 bp), fees 0.4 bp, plus beta x 2 bp for the SPY hedge; index 2.4 bp (entry x1.4 before 10:30). Spreads are wider in shock weeks, so this is kind to the ideas. **Net** = signed day value - cost.
**Inference** is on the scaled day value: net / SPY's 3-session mean range known the evening before, so Feb-Apr 2020 does not decide alone. Unit = **episode**: t from episode sums (cluster-robust), p from sign-flips over episodes. Hedge beta = 2/3 beta + 1/3.
1. FIT picks the sign of each of the 7 verdict tests. It moves on if |t| of the scaled gross value >= 1.5, raw |move| > cost, and same sign with |move| > cost without the 2020-01-29..04-16 episode. Freeze and push the list.
2. HOLD opened once. **PASS, all of:** raw net > 0; one-sided sign-flip p of scaled net < 0.05 after Holm over the tests that moved on; raw net > 0 without the best day, without the best episode, and without the Nov-Dec 2026 episode; best-day share < 50%; net > 0 with entry one bar later; the part not explained by SPY's own move in the same window (regression intercept) > cost for S tests; short leg re-scored on easy-to-borrow names (today's list) still net > 0; **shock-specific**: scaled shock minus calm one-sided p < 0.05 (episodes resampled for shock, months for calm, calm weighted to the shock days' year mix).
   **PROMISING:** the same list, but unadjusted p < 0.15, at least 9 of 14 episodes net positive, and shock minus calm > 0 with p < 0.15. Without it the label is "general effect, not shock-specific", which is no candidate.
   Everything else FAIL, shown with a 90% episode-level interval of the raw move: "ruled out" only if the interval lies inside +-cost, else "not shown". Under pure luck about 0.2 x 7 = 1.4 tests move on and fewer than 0.2 PROMISING are expected.
3. S tests whose day values correlate above 0.5 count as one finding.
4. All 8 tests are then printed for every period as description. April 2025: bp a day and its rank among the 26 other episode means only; it neither supports nor weakens a verdict.
5. Only for PASS / PROMISING: the single leg with the larger FIT move, unhedged, in the existing Backtester (stop 1 ATR, flat 15:50, LR8): 1 configuration each. No hedge is proposed.
The smallest visible effect is computed from FIT's noise and HOLD's episode lengths and pushed before HOLD is opened.

No Live section: the shock period 2026-11-03 onward overlaps ARENA and many rule changes, so no comparison would mean anything.

## Counting
8 tests, two directions each. Variants, cuts and checks are description and counted. Related open topics: B25, B42, B46.
