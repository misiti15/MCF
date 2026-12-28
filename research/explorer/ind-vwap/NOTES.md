Educational only — not financial advice

# I1: VWAP distance and VWAP std bands (Indicator Explorer, 2026-12-28)

**Verdict by the pre-registered rule: WEAK.** VWAP shows a real but tiny next-bar pattern on its own. It adds nothing to a close copy of Hunch v2, and it does not reliably separate winners from losers in our setups.

- **Next bar:** the best of 15 VWAP readings (a fresh cross of VWAP) scores +0.0052% skill. The last bar's own move scores +0.0624%, twelve times as much.
- **Useful for guessing?** No. With the fresh cross alone the guess is right 51.14% of the time, the same as always guessing "not up".
- **On top of a v2-like model:** 13 extra VWAP readings moved the hit rate from 52.15% to 52.13%. Taking out the two VWAP inputs v2 already has left it at 52.16%.
- **In our trades (Live):** none of the 4 main tests passes. The closest one loses three quarters of its size without one day, 2026-11-25.
- **Stable?** The fresh-cross pattern showed up in 15 of 15 full months, but the average move behind it is about 0.3 bp (0.003%) and is over by the next bar's first trade.

**Brier skill in one line:** how much smaller our guessing error is than if we always said the average up rate; 0% = no help, 100% = perfect.

![VWAP readings next to other inputs](charts/skill.png)

## Data
- **2-year backtest bars** (1-min SIP), Hunch's 200 names. Tested month by month, always fitted on earlier sessions only: 332 sessions, 2025-09 to 2026-12-24, 7,972,429 guesses. Next bar closes up 48.86% of the time.
- **Live:** 31,852 closed trades without the Graveyard, 57 sessions, 2026-10-06 to 12-24, 306 setups, LR8 costs in, average -0.141R.
- **2-year screen:** 361,960 signals from 277 setups, 92 sessions of 2026 (Jan-Mar, Aug, Sep 1-15), screen costs. Never pooled with Live.
- Ranges in [ ] are 95% ranges clustered by day. "t" is signal over noise; about 2 is the usual minimum for one test, 3.73 for this whole queue.

## Test 1: each reading alone (2-year backtest bars)

| Reading | Skill | t | Without best day | Best day's share |
|---|---|---|---|---|
| Fresh VWAP cross, last 3 bars | +0.0052% [+0.0032, +0.0072] | 5.1 | +0.0050% | 3% |
| Touched VWAP and held / rejected | +0.0011% [+0.0004, +0.0018] | 3.1 | +0.0010% | 7% |
| Std bands (`v_sd`) | -0.0003% [-0.0032, +0.0026] | -0.2 | -0.0006% | n/a |
| Distance in 3-min ATR (in v2) | -0.0025% [-0.0049, -0.0001] | -2.1 | -0.0028% | n/a |
| Share of the 200 names above VWAP | -0.0109% [-0.0178, -0.0040] | -3.1 | -0.0115% | n/a |
| *For comparison: last bar's move* | +0.0624% [+0.0492, +0.0757] | 9.2 | +0.0612% | 2% |

- Two of 15 pass the correction for 15 tests (fresh cross and touch; the touch one is fragile, see the skeptics). Only the fresh cross passes the stricter queue bar.
- **It is a fade, not follow-through.** After a cross up the next bar is up 0.83 points less often than average; after a cross down, 1.23 points more often.
- **You could not trade it.** No skill is left after the next bar's first minute (-0.0007%, range includes 0). It also adds nothing once the last bar's move is known (-0.0008%) [added].
- **Std bands:** below -2 sd the next bar is up 49.66% of the time (+0.80 points); above +2 sd 48.30% (-0.56). Between the bands every zone is within 0.14 points of average.
- The gap between the two extremes is 1.36 points for the whole next bar, but only 0.15 [-0.66, +0.95] after its first minute.
- By time of day the fresh cross is strongest 12:03-14:00 (+0.0085%) and close to nothing 09:51-10:30 (+0.0016%, range includes 0).

![Next-bar lean by VWAP band](charts/bands.png)

## Test 2: on top of Hunch v2 (2-year backtest bars)
The model is a v2-like refit, not the frozen v2. Run on our data pack, the frozen v2 does match what v2 really said: same side on 99.7% of 253,787 Live guesses.

| Change | Skill | t | Without best day | Full months positive |
|---|---|---|---|---|
| Add 13 VWAP readings | -0.0082% [-0.0163, -0.0001] | -2.0 | -0.0091% | 6 of 15 |
| Keep v2's two VWAP inputs, against dropping them | -0.0006% [-0.0027, +0.0015] | -0.6 | -0.0009% | 7 of 15 |
| *For scale: the whole v2-like model over average* | +0.314% [+0.288, +0.339] | 24.2 | +0.312% | |

- **STRONG needed +0.02%.** Both ranges stay far below that, so more data is unlikely to change the answer for this model.
- Top 40 guesses per bar: 55.26% right with or without v2's VWAP inputs, 55.22% with the extra ones. "Not up" alone would get 53.3%.
- **After the first minute:** also no gain (-0.0041% and +0.0004%, both ranges include 0).
- **Live forward check** (11 sessions, 12-10 to 12-24, 253,774 guesses): adding the readings gave -0.068% [-0.135, -0.001], better on 1 of 11 days. Without its worst day (12-10) it is -0.041%; without its best day -0.074%. It agrees, but proves little.

## Test 3: in our setups
Main question: did entries further on the trade's own side of VWAP do better? R per one normal step (1 sd) of the reading, within each setup.

**Live** (after LR8 costs, no Graveyard; several rule changes fall inside this window, listed below)

| Reading, setups | Trades | R per step | t | Without best day | Best minus worst third |
|---|---|---|---|---|---|
| 1. Std bands, setup uses VWAP | 11,092 | +0.013 [-0.028, +0.054] | 0.6 | +0.006 | +0.021R |
| 2. Std bands, setup does not | 20,078 | +0.042 [+0.005, +0.079] | 2.3 | +0.010 | +0.096R |
| 3. Daily-ATR distance, uses | 11,052 | +0.018 [-0.023, +0.059] | 0.9 | +0.010 | +0.042R |
| 4. Daily-ATR distance, does not | 19,991 | +0.034 [0.000, +0.069] | 2.0 | +0.024 | +0.080R |

- None passes the correction for 4 tests (best p = 0.10). Even the best third in row 2 loses: -0.119R.
- **One day carries much of row 2.** 2026-11-25 was -1,202R over 2,278 trades (all setups). It holds 39% of row 2's slope and 75% of its best-minus-worst gap; without it the slope falls from +0.042 to +0.010.
- Row 4 without 11-25 is +0.013 (its own best day is 11-20). Without the top 2 days, rows 2 and 4 are both +0.001.
- **Live Graveyard, kept apart:** one of 4 slopes stands out (daily-ATR distance, does not use VWAP: +0.055, t 2.4, 46 sessions), before any correction.

**2-year screen** (screen costs)

| Reading, setups | Signals | R per step | t | Without best day |
|---|---|---|---|---|
| Std bands, uses VWAP | 79,258 | -0.007 [-0.034, +0.019] | -0.5 | -0.003 |
| Std bands, does not | 282,666 | -0.002 [-0.017, +0.014] | -0.2 | 0.000 |
| Daily-ATR distance, uses | 79,258 | +0.002 [-0.029, +0.032] | 0.1 | -0.008 |
| Daily-ATR distance, does not | 282,666 | -0.003 [-0.017, +0.012] | -0.4 | -0.001 |

- All flat. The screen does not back up the Live lean. Against same-side signals at the same 5-min bar it is flat too (-0.002 to +0.004) [added].
- Compared only within the same day and side, the screen slopes turn negative (-0.015 to -0.029, t -1.9 to -3.0) [added]. The skeptic says that check is biased downward, so we draw nothing from it.
- We could have missed effects smaller than about 0.05-0.06R per step (Live) or 0.02-0.04R (screen). So: nothing large, not "nothing".
- A setup that already picks by VWAP has a narrow range of readings. A flat line there does not mean its VWAP rule is useless.

## Test 4: stability (2-year backtest bars)
- **Months with positive skill (15 full months):** fresh cross 15, touch 12, std bands 7, distance in ATR 4. December (part month) is not counted.
- **Direction:** the fresh cross faded in all 15 months. Which side of the std bands did better switched 7 times.
- **Horizon:** the fresh cross goes +0.0052% at 1 bar, +0.0036% at 2, +0.0026% at 3. That is bar 1 carried along: bar 2 alone is -0.0002%, bar 3 alone -0.0007%.

## What the skeptics found
Three skeptics re-checked the work, mostly with their own code. No main number changed. They found no look-ahead in Tests 1 and 2. In Test 3, 36 Live trades have a signal time later than their entry, so their reading may be slightly late; without them rows 1 and 2 do not move (+0.013 and +0.042). What they corrected or added:
1. **The touch reading is fragile.** Counting repeated stocks as well as days, t falls from 3.1 to 2.7, below its bar. The WEAK verdict rests on the fresh cross alone.
2. **"VWAP makes Hunch worse" is wrong; it just adds nothing.** The stock's own 10 readings changed nothing (+0.0001% [-0.0042, +0.0043]). In the same refit all 13 cost -0.0194%, the loss came from the 3 market-wide readings, and scrambled dummy columns also hurt (-0.0145%). That points to over-fitting. [added; 8 of 16 months]
3. **The fresh-cross move is over sooner than "one bar".** The average gap between a cross up and a cross down is -0.29 bp over the whole next bar, and -0.31 bp is already there at that bar's first trade. This fits bid-ask bounce, but without quotes it is not proven.
4. **Live trades overlap.** 31,852 trades are 26,291 different bets (same stock, side and 5-min bar = one bet). One trade per bet cuts row 2 to +0.031 (t 1.8).
5. **Most of the Live lean is day and time, not stock choice.** Against same-side trades at the same 5-min bar, all four slopes are +0.002 to +0.017, t at most 0.8 [added].
6. **Two setups were filed wrongly** (LD3-st2-idxturn-t05s1-long, LD5-st2-breadthup-t05s1-long do use VWAP). Corrected: 105 use it, 199 do not, 2 unknown. No Live or screen result changes: both setups have under 20 trades and signals, so they were never in the tests.
7. One leftover held up: below -2 sd at 12:03-14:00 the next bar is up 1.84 points more often, and 1.27 after the first minute (t 3.0). It is one of about 108 cells looked at, so it is an observation, not a finding.

## Configurations tried: 298
| | Test 1 | Test 2 | Test 3 Live | Test 3 screen | Test 4 | Skeptics | Total |
|---|---|---|---|---|---|---|---|
| Count | 36 | 12 | 32 | 28 | 64 | 126 (49 + 19 + 58) | **298** |

- The analysts' 172 = 112 planned + 60 [added]. The skeptics' 126 are checks; many repeat an analyst's configuration, and none can change the verdict.

## Not done, or different from the plan
- 60 analyst configurations were added after the plan: bars 2 and 3 alone, model carry-over, same-minute and random-stock controls, Live sensitivity runs, and the last-bar check.
- 29 of the 306 Live setups are not in the screen (no lab module, or no signals).
- Setups were classed by today's rules, not the rule on the trade date. Two hand-read entries were patched into the table and the script was not re-run. The two misfiled setups are left as they were in `t3_live_rules.csv`.
- The skeptics did not rebuild 12 of the 15 readings for Test 1 or re-simulate screen R. The Test 2 refit covers 8 of 16 months.
- These dates were used in earlier Hunch work, and the 200 names were picked on late-2026 liquidity. Only the 11 Live sessions are truly new.
- Hit rates are guess quality only. No trade on these guesses was tested.

## Rule changes inside the Live window
Setup results mix these periods (full list: `results/t3_live_rule_changes.csv`):
- 10-13 up to 3 lots per symbol; 10-23 setup stop off in testing; 10-29 -2R setup stop in Testing H; 10-30 cost filter in two accounts.
- 11-04 Testing A top-500 pool; 11-12 LR8 costs and wider halts; 11-17 half-size lots; 11-20 stop rounding and Graveyard rotation; 11-23 burst brake; 11-30 one setup's stops.
- **12-02 ARENA** (0.125% size, -2R setup stop, 0.15R cost filter, SHOCK-V sudden-loss brake); 12-03 fixed -20R account halt removed and the setup stop counts open R. Lineup changes 11-16, 11-20, 12-07, 12-09, 12-10, 12-15, 12-17, 12-21. 12-24 was a half day.
- Row 2 before 12-02: +0.042 (40 sessions). From 12-02: 0.000 (17 sessions). Too many changes at once to credit any one of them.

## Rerun for the next indicator
1. `code/fetch.py OUTDIR START END`: 1-min bars, outside market hours only. It refuses dates before 2025-03-01.
2. `code/build.py BARS1_DIR OUT_DIR [workers]`: the data pack (2.7 GB). Replace `vwap_feats` and the `VW` list with the new readings; the Hunch inputs stay as they are.
3. `code/ielib.py`: `Pack.folds` (monthly walk-forward), `Bin1` (one reading alone), `LR` (v2-style model), `skill` (day-clustered result with the best-day check).
4. `code/t1.py`, `t2.py`, `t3_live_rules.py`, `t3_live.py`, `t3_screen.py`, `t4.py`: change the reading lists at the top. Usage is in each file. `code/charts.py` redraws the charts.
5. Keep three checks from the start: the last-bar control, the after-first-minute check, and scrambled dummy columns in Test 2.

What Hunch should take from this: `PROPOSALS.md`.
