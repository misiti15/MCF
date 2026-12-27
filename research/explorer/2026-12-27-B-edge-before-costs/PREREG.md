Educational only — not financial advice

# PREREG — B16: which entry events move price by more than they cost? (Explorer-B, 2026-12-27)

Written before any outcome of this study was computed.

**Question.** Take a fixed list of 14 ordinary entry events. After each one, how far does the stock move in 15, 30, 60 and 120 minutes, before any stop or target is chosen, and is that more than one round trip costs? Only events that clear the cost go on to setup design.

**Prior work: a pass is unlikely.** B3: random rules make about 0 before costs. B13: 111 pool shorts made 0.000R before costs on 2021-24. B14: three quiet-tape ideas moved under 1 bp. BLR-1222: classic patterns lost about their cost. `primitives` scanned 12,030 single-metric rules on 54 sessions, always with stops and targets. **The events are not new; the common ruler, the fixed horizons and the ruled-out statement are.** Closest earlier results, before costs unless noted: outsider_1222 median setup +0.5 bp against 5.8 bp cost, 0 of 84 pass; E01 opening-range breaks +4 to +18 bp there, but −0.05 to −0.10R after costs in movehunt_1127; E03 0 of 64 (backlog bdi-rdt-r17); E07 B6 +33 bp against 32 bp; E08 +28.7 then −15.7 bp (outsider s19); E09 −0.08R on 225,000 trades (r02); E10 −1.4 / −4.2 bp (s15), CWT13 0 of 64; E11 fade +1.4 / +2.4 bp (s48); E13 −0.6 / +0.9 bp (s39); E15 −0.38 / −1.57 bp (B14), pairs_1127 −3 to +2 bp. Nothing found for E12 as a bar event, E14, or E06 UP. A survivor must name its earlier result beside the verdict.
**MAIN and RECENT are new to this table but not untouched:** B12, B13, B14 and outsider_1222 used them, and B14 found "stocks down 1+ ATR since 09:50 on low volume come back by the close" with hindsight.

**Rule 26.** Failed breaks (CWT14) and coil / pullback breaks (CWT12: the drafted E04 and E16) are left out; new variants need the owner's yes. Their numbers stay unused so the code matches; they are never scored. No gate, day-type switch, entry-speed project or change to a live setup is tested or proposed.

## Data
Alpaca SIP 5-minute bars, split-adjusted, 1,226 lab symbols + SPY. Label: **5-minute event study** (returns, not a simulator). The locked block 2024-11-01..2025-02-28 is never requested; the two ranges are processed apart.
- **MAIN** 2021-04-01..2024-09-30. **RECENT** from the 61st usable session after 2025-03-01 to 2026-12-23. Half days and 2026-12-02/03/15/16 removed.
- Universe per day (all prior-day data, as B14): ordinary shares, raw price ≥ $5, 20-day dollar volume ≥ $50M, daily ATR20 1.5-12% of price, real 09:30 and 09:50 bars, overnight jump ≤ 40%. Easy-to-borrow names only (2026-10-05 snapshot), for both directions, because each event is tested as a follow and as a fade.
- **Tilt:** today's symbol list; names that died are missing, which flatters buying. Up and down events are always shown apart.

## Events (each has an UP and a DOWN mirror; "ATR" = 20-day daily ATR known the evening before)
Decision = close of a 5-minute bar ending 09:55..13:50. First time per stock, event, direction and day, counted from 09:30: if the first time falls before 09:55 the event is dropped for that day. Same-clock = same bar on the prior 20 usable sessions.
| | Event (UP version) | Who is supposed to be forced or late |
|---|---|---|
| E01 | first close above the 09:30-09:50 high | breakout buyers, trapped shorts |
| E02 | close above the day's high, which had stood for 60+ minutes | same, later in the day |
| E03 | first close above yesterday's high, having opened below it | stops above a level everybody sees |
| E05 | first close ≥ 1 ATR above yesterday's close | funds late to a big day |
| E06 | first close ≥ 10% above yesterday's close (DOWN = the short-sale price rule starts) | attention; short-sale rule change |
| E07 | opened ≥ 3% above yesterday's close; decision fixed at 09:55 | slow reaction to news |
| E08 | opened ≥ 2% BELOW yesterday's close and first closes back above it | gap sellers trapped |
| E09 | first close above session VWAP after 60+ minutes of closes below | average holder back in profit |
| E10 | first close ≥ 0.75 ATR above session VWAP | over-stretched, supply steps in |
| E11 | one bar up ≥ 3x the usual size for that clock time, on ≥ 3x same-clock volume | news or a large order arriving |
| E12 | bar volume ≥ 5x same-clock while the bar's move is ≤ 1x usual size; direction = move since 09:30 | large hidden order absorbing flow |
| E13 | 14-bar RSI crosses back above 30 from below | sellers exhausted |
| E14 | 6 rising closes in a row | one large order being worked |
| E15 | move since 09:50 beyond beta x SPY first reaches ≥ 2x its usual size for that clock time | the stock's own news |

VWAP, RSI and all levels use bars up to the decision only (RSI runs across days). "Usual size" = root mean square on the prior 60 sessions, same clock.
A **placebo** (E00: random eligible stock-bars, a quarter of stock-days per direction) runs through the same code; it is not a test.

## Score
Entry = open of the next bar. Exit = open of the bar 15 / 30 / 60 / 120 minutes after entry.
**Move** = event direction x (stock return − beta x SPY return), bp; beta from 5-minute returns, prior 60 sessions, clipped 0.2-2.5. A negative move means fading pays.
**Primary number** = average of day averages (days with ≥ 3 events). Cells: 14 events x 2 directions x 4 horizons = **112**. A cell needs 60 valid days to be judged.
**Cost** = 2 x (1 raw cent + 1 bp) + 1.4 bp on the stock (B14's LR8-strict market-exit cost; stops would cost more). The entry leg is x1.4 before 10:30 (project cost code) and everything x3 when the overnight gap is ≥ 20%. No hedge cost is charged: this favours the event.
**Luck control:** two-sided max-|t| over all judged cells, 2,000 draws resampling blocks of 10 sessions of centred day averages, all cells together. Simultaneous 95% ranges use the same critical value.
**Drift check:** same number minus the average eligible stock of the same day, same bar and same ATR%-tercile (it includes the event stocks, which shrinks the excess: conservative).

## Order and verdict per cell
1. Counts and the smallest visible move printed and pushed first.
2. MAIN scored for all 112. A cell **survives** if |t| beats the max-|t| line, |move| > cost on day average AND event average, and the drift-checked move has the same sign, |t| ≥ 2 and is also > cost. Survivor list (with direction: follow or fade) pushed.
3. RECENT opened once; every number is signed by the MAIN side. **PASS:** same sign, |move| > cost on both averages, drift-checked move > cost, one-sided Holm p < 0.05 among survivors (p from the centred 10-session block bootstrap of the t), still > cost without the best day and with entry one bar later, best-day share < 50%. **PROMISING:** same sign, |move| > cost on both averages, on the drift check and with entry one bar later, not significant.
   Caps at PROMISING: E05-E08 and E11 unless the move also beats the round trip from recorded quotes on its own events (B6 method); DOWN fades of E05 / E10 / E15 unless they still pass without B14's plunges (down 1+ ATR since 09:50, relative volume < 1.5); any short side unless it still passes without stocks under the short-sale price rule (−10% that day by the decision, or the day before).
4. If nothing survives step 2, RECENT is still printed for all cells as description, marked post hoc.
Every cell gets the first that fits: **PASS / PROMISING / DID NOT REPEAT** (survivor that failed RECENT) **/ RULED OUT** (whole simultaneous range inside ±cost, for the plain and the drift-checked move, and |event average| < cost; "real but too small" is added if |t| beats the luck line) **/ UNDECIDED** (everything else).
RULED OUT means: the average, unfiltered move of this event, in easy-to-borrow liquid names still listed today, 15-120 minutes after next-bar entry, was smaller than one round trip in 2021-24. It says nothing about filtered versions, other holding times or rare large moves.
Study verdict: PASS if any cell passes, PROMISING if any is promising, else FAIL.
5. Only for PASS / PROMISING cells: two fixed exits (stop 1 ATR + time exit at that horizon; stop 0.5 ATR + 1R target, flat 15:55) with B14's reused E4 path on RECENT, label "one-off simulator (E4, B13)", plus a frozen score on 2016-2020 (not for DOWN fades of E05 / E10 / E15: topic B53 has that reserved). At most 2 x survivors extra configs.

## Description only
Ranking of the 14 events by move as a share of cost; by year; by hour; Live lots since 2026-10-06 near such events are NOT scored (rule 26: no filters from short samples).

## Counting
112 planned cells. Everything else is post hoc, counted and marked. Three critics (statistics, prior work, code) attacked the draft before any score; their fixes are in this version. Skeptics (rebuild from raw bars; statistics; meaning) attack before the verdict is written.
