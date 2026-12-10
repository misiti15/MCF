# EARN / CATALYST move-hunt setups: RESULTS (2026-12-10)

*Educational only - not financial advice.* Research only. Nothing was committed and no config, setup or account was touched.

- **Engine:** the 2-year screen (E2 lab frames, 5-min bars, `lab_trades`, LR8-basis costs with the time-of-day entry multiplier, one trade per symbol-day).
- **Geometry:** R = 0.25 ATR. t1s1 means a target at +0.25 ATR and a stop at -0.25 ATR. Flat at 15:55.
- **LIVE_OOS** means the same engine run on the 2026-11-02..12-03 frames. It is not Live trades.
- **Locked block:** never read.
- **Pre-registration:** PREREG.md, written before scoring.
- **Configurations:** 40 pre-registered (32 at t1s1, plus t1s05 on each of the 8 FIT picks), all reported in grid1_res.json and grid2_res.json.
  - Plus 4 population controls, which are diagnostics: random bars on all event-day / day-2 names.
  - Plus the pack smoke test (1).
- **Selection:** on FIT only, the highest avg R without the best day, among configs with n >= 60.

## Headline
1. **The moves really are on earnings days.**
   - 27% of liquid event-day names are top-25 rest-of-day movers on the long side and 25% on the short side (VALIDATE).
   - That is about 10x the 2.64% base rate.
   - On FIT it is 35% / 33%. On LIVE_OOS it is only 11% / 8%.
2. **This engine cannot make money from them.**
   - A random entry on any event-day name, with the costs in, loses about -0.05R long and -0.10R short (FIT and VALIDATE).
   - The reason is a 0.25-ATR target and stop on names that swing 1+ ATR both ways.
3. **No pick passes the pre-registered MOVE-HUNT bar.**
   - The best VALIDATE result is +0.025R, and no pick reaches a VALIDATE day t of 1.5.
4. **Four picks meet the top-10 standard on T1 only.** These are S1-short, S3-long, S4-long and S4-short.
   - T2 is not in the pack, so this is not full Tier A.
   - The standard's medians are negative, so "meets" means "backtests no worse than the top 10". It does not mean profitable.
   - No pick is REALLY BAD.
   - None has a live promising parent. The parent, EARN-GO / ULT-28, is a failed backtest.

## Population controls (random bar on every liquid event-day / day-2 name, t1s1)

| control | FIT avg R | VALIDATE avg R | LIVE_OOS avg R |
|---|---|---|---|
| event day, long, 10:00-13:55 | -0.050 (n 1,698) | -0.049 (t -1.62) | -0.132 |
| event day, short (ETB), 10:00-13:55 | -0.120 (t -2.50) | -0.099 (t -2.18) | +0.061 |
| day 2, long, 09:50-12:25 | -0.051 | -0.085 (t -2.29) | -0.037 |
| day 2, short | -0.106 | -0.058 | -0.006 |

**Caveat on the harness RANDOM column.** The harness draws a random bar on the same symbol-days on which the rule fired.

- For rules that fire on a late condition (S3: a new session extreme after 10:30 or 11:30; S4: a pullback), the choice of day carries hindsight.
- That is why RANDOM is often +0.1 to +0.3.
- Both comparisons are shown below.

## Per setup (the FIT pick per side; t1s1 unless noted)

Stats are given as n / avg R / w/o best day / best-day share / w/o top-2 days / day t.

### S1 EC-WITHGAP-PB: earnings reaction drift, joined on a pullback after 10:30

**Mechanism:** the information shock is absorbed over hours, and the first opening-hour extreme is crowded (lead 1 of ULT-28).

**Rule:**
- Universe: earn_event, liquid, not LETF, gap held.
- Window: 10:30-12:25.
- On the gap side of VWAP, and at least D ATR off the HOD (long) or the LOD (short).
- 1 entry per symbol per day.

**Configs: 10.**

**S1-long pick: G3 D0.25** (|gap| >= 3%, at least 0.25 ATR off the HOD).
- FIT: 338 / +0.004 / -0.019 / n.m. / -0.034 / t 0.72. RANDOM -0.056.
- VALIDATE: 709 / -0.126 / -0.139 / n.m. / -0.151 / t -1.78. RANDOM -0.044 (population -0.049).
- LIVE_OOS: 41 / +0.212 / +0.027 / 93% / -0.185 / t -0.76.
- Verdict: **DEBATABLE.**
- t1s05: T1 combined -0.071, t -1.77, VALIDATE t -2.47. It is REALLY BAD (FIT -0.043 and VALIDATE -0.085 are both below -0.03).

**S1-short pick: G3 D0.5** (|gap| >= 3%, at least 0.5 ATR off the LOD).
- FIT: 233 / +0.047 / +0.025 / 49% / +0.003 / t 0.18. RANDOM -0.032.
- VALIDATE: 442 / -0.020 / -0.038 / n.m. / -0.056 / t -0.45. RANDOM +0.015 (population -0.099).
- LIVE_OOS: 16 / -0.055 / -0.322 / t -0.46.
- Verdict: **MET on T1 only.** T1 combined is +0.003 (n 675).

**Capture (rest-of-day top 25, share of all top-25 moves in the split, VALIDATE):**
- S1-long: 1.65%. Precision 34% vs the 2.64% base rate, which is 13x but no better than the 27% event-day base.
- S1-short: 0.80%.

**Live capture lift:** +4 moves.

### S2 EC-GAPFAIL: the reaction is rejected, fade toward the prior close

**Mechanism:** trapped gap traders exit, and the prior close acts as a magnet.

**Rule:**
- Universe: earn_event, liquid, not LETF.
- Window: 10:00-12:55.
- |gap| >= G, price gave back at least F% from the open, and price is on the other side of VWAP. Trade against the gap.
- 1 entry per symbol per day.

**Configs: 10.**

**S2-long pick: gap-down G5 F2.**
- FIT: 130 / +0.140 / +0.116 / 21% / +0.090 / t 1.19. RANDOM +0.145.
- VALIDATE: 333 / -0.095 / -0.116 / n.m. / -0.133 / t -1.69. RANDOM -0.001 (population -0.049).
- LIVE_OOS: 10 / -0.205 / -0.337 / t -0.02.
- Verdict: **DEBATABLE.** FIT does not hold up.
- t1s05: REALLY BAD (T1 combined -0.099, t -2.58).

**S2-short pick: gap-up G5 F2.**
- FIT: 130 / +0.003 / -0.027 / n.m. / -0.052 / t -0.89. RANDOM +0.177.
- VALIDATE: 302 / -0.089 / -0.102 / n.m. / -0.114 / t -1.45. Population -0.099.
- LIVE_OOS: 5 trades.
- Verdict: **DEBATABLE.**
- t1s05: FIT -0.027, VALIDATE -0.015, T1 combined -0.018. That meets T1 only, but it is not the pick.

**Capture (VALIDATE):** 0.8% each side. Precision 35-41%.

**Live capture lift:** +1 move.

**Note:** all 4 S2-short configs fail on FIT. Of the 8 S2 configs at t1s1, 0 are positive on VALIDATE. This is consistent with CWT09 (parked).

### S3 EC-RANGE-EXP: a new session extreme late in the morning on an event day

**Mechanism:** the opening auction has absorbed the overnight order imbalance, so a new extreme after T means fresh one-sided flow.

**Rule:**
- Universe: earn_event, liquid, not LETF.
- Window: T..13:55.
- dist_hod_atr <= 0.02 (long) or dist_lod_atr <= 0.02 (short), on the same side of VWAP. Optionally with-gap (|gap| >= 2%).
- 1 entry per symbol per day.

**Configs: 10.**

**S3-long pick: T 11:30, with-gap.**
- FIT: 93 / +0.069 / +0.029 / 61% / -0.004 / t 0.82. RANDOM +0.131 (biased).
- VALIDATE: 212 / -0.025 / -0.045 / n.m. / -0.065 / t -0.77. RANDOM +0.188 (biased; population -0.049).
- LIVE_OOS: 35 / +0.134 / +0.060 / 79% / -0.002 / t 0.58.
- Verdict: **MET on T1 only.** T1 combined is +0.003 (n 305).
- t1s05: REALLY BAD (-0.135, t -2.97).

**S3-short pick: T 10:30, any gap.**
- FIT: 410 / -0.005 / -0.049 / n.m. / -0.064 / t -0.31.
- VALIDATE: 841 / -0.129 / -0.139 / n.m. / -0.145 / t -1.75. Population -0.099.
- LIVE_OOS: 132 / +0.105 / +0.081 / 48% / +0.027 / t 1.38.
- Verdict: **DEBATABLE.** T1 combined is -0.088 with t -1.61, close to the REALLY BAD line.
- t1s05: REALLY BAD.

**Capture (VALIDATE):** S3-long 0.9%, S3-short 2.6%, the highest of the family. Precision is 45-62%, but that is partly mechanical: a fresh extreme on a mover day.

**Live capture lift:** +9 moves (S3-long 2, S3-short 7).

### S4 EC-DAY2: continuation on the day after the reaction (the live blackout names)

**Mechanism:** the post-earnings drift continues as analyst revisions and fund repositioning arrive after the reaction day.

**Rule:**
- Universe: the prior session was the event day, today is not an event day, liquid, not LETF.
- The reaction (ret_1d) was at least X% in the trade direction.
- Today's fromOpen and VWAP side agree with it.
- Entry: early (09:50-10:25) or on a pullback (10:30-12:25, at least 0.25 ATR off the HOD or LOD).
- 1 entry per symbol per day.

**Configs: 10.**

**S4-long pick: X8, pullback.**
- FIT: 84 / +0.056 / +0.013 / 78% / -0.026 / t -0.51. RANDOM +0.312 (biased).
- VALIDATE: 207 / +0.025 / +0.007 / 75% / -0.013 / t -0.12. RANDOM +0.076 (population day-2 long -0.085).
- LIVE_OOS: 15 / +0.074 / +0.009 / 89% / -0.065 / t 1.71.
- Verdict: **MET on T1 only.** T1 combined +0.034, w/o best day +0.021.
- This is the only pick that is positive in all three windows, but it is thin, carried by one day, and has t ~0.
- It beats the population control by +0.11R, but not the same-day RANDOM.

**S4-short pick: X8, early.**
- FIT: 144 / +0.079 / +0.060 / 26% / +0.040 / t 1.59. RANDOM +0.064.
- VALIDATE: 288 / -0.044 / -0.063 / n.m. / -0.075 / t -1.06. RANDOM +0.038.
- LIVE_OOS: 28 / +0.221 / +0.125 / 62% / -0.041 / t 0.59.
- Verdict: **MET on T1 only.** T1 combined -0.003.

**Capture:** about 0.2% (precision 2-12%). Day 2 is not a big-move day. This setup trades blackout names, not top movers.

**Live capture lift:** +1 move.

## Capture vs the live record

- **Live baseline:** from 11-02 to 12-03 (the overlap with the frames, primary_set) the system caught 58 of 1,050 catalogued moves (5.5%). Over the full period 10-29..12-09 it caught 71 of 1,350.
- **All 8 picks together** would have been in 14 more moves (entry before the live extreme, none already caught), which takes 5.5% to 6.9% (+1.3 points).
  - S3 adds 9, S1 adds 4, S2 adds 1 and S4 adds 1.
  - Being in a move does not mean it paid: at t1s1 the exit is 0.25 ATR.
  - 454 of the 1,350 live misses are earnings-blackout misses, so the ceiling for this family is high. This engine cannot harvest it.

## Reading and next step (optimistic, honest)
- Earnings and catalyst days are the best "who will move" filter available: about 10x lift, 15% of all big movers.
- Direction is still not knowable at the decision time with these 09:50-14:00 features. Gap-hold, gap-fail, new extreme and day-2 agreement all flip sign between FIT and VALIDATE.
- The loss comes from a fixed 0.25-ATR stop on names that swing 1+ ATR both ways.
- **Next test (needs data/cache_hist/1Min, gap 6):** score S1-short, S3-long and S4-long on the ultimate_1119 bench engine with a structural stop (the OR or the session extreme) and a wide or trailing target (1-2 ATR, rest of day). The thesis is to catch the move, not 0.25 ATR of it. This would need its own pre-registration.
- **Optional, owner's call:** event-day names could run as shadow-only, given the approved C3-EARN exception. This is not proposed as a live change here.

## Files
All in /tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/earn-catalyst/:
- PREREG.md
- run_grid.py, which wraps the pack harness logic
- grid1.json, grid2.json, ctrl.json and their *_res.json and *_trades.csv.gz
- capture.csv
- picks.json

## Rule-change context
- All splits are scored under today's LR8 costs. The live 4-day earnings blackout was in force over the whole live window, so no live setup traded these names.
- The ETB flag (short_ok) is today's, which flatters 2024-25 shorts.
- The earnings dates come from yfinance.

*Educational only - not financial advice.*
