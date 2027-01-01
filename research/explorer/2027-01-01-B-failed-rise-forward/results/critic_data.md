Educational only — not financial advice

# B24 critic: data, code and prior work (2027-01-01)

Scope: PREREG_draft.md against the parent's code, Alpaca SPY bars, the Live pickle to 2026-12-23 and earlier MCF studies.
No Live or Shadow trade after 2026-12-23 was read. Alpaca: SPY only, market-data GETs (5Min, 1Min, 1Day).
Scratch code: /tmp/claude-0/-home-user-MCF/d8516d0d-06a4-5609-b808-701f681e4c83/scratchpad/critic-data/ (pull.py, ev.py, hist.py, live.py).

## What checks out
- **Definition matches the parent's code.** `lib.trigger` / `extreme`, K0 16, K1 53, extreme on bars 4..min(17, k−1), P0 = open of bar 4, T = 09:35 + 5k min, entry minute >= T, dedupe keys, non-event comparison days: all as in the draft.
- **ATR matches.** `build_panel.py` uses the plain mean of the last 14 daily true ranges before the day.
- **Alpaca reproduces the parent exactly (SPY, feed sip, raw, 5Min).** 2025-04-01..2026-12-23: 101 of 101 events, same day, same bar k, no extra day, largest x difference 0.00001. Live window: 12 of 12. 5Min bars equal 1Min bars rolled up on all 61 sessions checked. Raw and split-adjusted daily bars are identical for SPY (the stored packs are split-adjusted).
- **"After 12-23" is unseen.** `live_t6.py` keeps `date in lib.days()`, the panel ends 12-23, events.csv ends 12-23. No other file in research/ or docs/ cuts Live trades by failed rise (only B5, its PROPOSALS, TOPICS and two Kestrel registry rows).
- **Rule 26 / STOP2:** no gate, block, switch or filter is proposed. Rules 2, 6, 14, 31-32, 38 are met as drafted.

## Required fixes
1. **The half-day backstop does not work.** Alpaca has SPY 5-minute bars through 15:55 on half days (after-hours prints): 2026-11-27 and 2026-12-24 each have all 35 bars from 13:05 to 15:55. "Bars end before 15:55" never fires, and after-hours bars up to 14:00 could make a false event. Fix: the fixed list decides; backstop on volume (for example 13:05..15:55 volume under 15% of the day's regular-hours volume; 11-27 and 12-24 are far below). From my calendar knowledge there is no half day between 2027-01-04 and 2027-06-30; not checked against an API.
2. **Say "regular session only, 09:30-16:00 New York, bar stamped by its start".** Alpaca returns pre-market and after-hours bars in the same call.
3. **Tighten the reproduction check.** Require all 101 events 2025-04-01..2026-12-23, same k, x within ±0.001 (not ±0.02). Three of the last 12 events have |x| of 0.2046, 0.2123 and 0.2047, and m_k between −0.054 and −0.057, so ±0.02 would hide a real mismatch.
4. **Drop the fallback to stored packs.** The packs are the source that breaks (A17: 12-02 and 12-15 cut short). Alpaca already matches.
5. **12-02 and 12-15.** With complete Alpaca bars neither day has an event of either direction. The parent dropped them only because of the packs. State that S7 uses the parent's 41 comparison days unchanged (like for like), and that forward "broken data" is judged on Alpaca bars only.
6. **Start on 2027-01-04.** SPY shows no event of either direction on 12-28, 12-29, 12-30 or 12-31. Those sessions could only be comparison days, their results were already in the nightly briefs, and dropping them costs zero events. S5 then disappears (6 secondary readouts, not 7).
7. **Expected wait is overstated.** In 436 sessions of history, a 65-session stretch held 8 or more failed rises only 52% of the time (median 8, lowest 2, highest 13). Every 120-session stretch held at least 8 (lowest exactly 8). So "early April" is a coin flip, and the 06-30 cap (about 122 sessions) is only just enough before the 15-short minimum removes any day. Say so, or move the cap to 2027-07-30.
8. **Power: 8 days cannot see an effect smaller than the one already seen.** Live to 12-23, shorts after 11:45 on non-event days: day-mean spread 0.375R (43 days; 0.337R on the 13 since ARENA; 0.31 / 0.28 after 13:25). With 8 event days the error is about 0.12-0.14R, so p <= 0.05 needs D near −0.20 to −0.23R and 80% power needs a true D near −0.30 to −0.33R. The seen −0.289R was the best of 9 cuts and should shrink. So the −0.10R line never binds and UNDECIDED is the likely result even if a real −0.15R effect exists. Fix: print this in the PREREG; use 12 events (about 0.25-0.27R) or keep 8 and say plainly what it can see. My figures are rough; the analysis step's number rules.
9. **Prior work that constrains the reading (B1, 2026-12-23-B-upday-short-edge).** Live shorts opened in an up market averaged −0.233R against −0.096R for the rest (day t −1.66). On the 7 seen failed-rise days SPY rose from the trigger to the close on 5 of 7: mean +16.8 bp, against −15.3 bp from the same clock on the 43 non-event days (Alpaca SPY bars). The 2-year bars say the opposite on average (SPY drifts a little further down). So the seen loss may be this window's SPY bounce, not a failed-rise effect. Against that: on 11-02 SPY fell 102 bp after the trigger and shorts still lost −0.392R. Fix: make S2 (market part) part of the verdict sentence, print SPY trigger-to-close for every event day beside the same-clock non-event mean, and freeze the S2 formula now (beta 1). "Whichever of B24 / B26 lands first sets the definition" is an open fork.
10. **Comparison days need the 15-short minimum too.** At clocks from 13:25 on, 2 of 43 non-event days have no short and 6 to 11 have fewer than 15 (lowest 1). The spread barely changes (0.307 to 0.298R at 13:25), so it costs little.
11. **Rule-change context cannot come from the ledger alone.** Its last entry is effective 12-02, but A17's PREREG lists HALT-SCALE 12-03 and lineup changes on 12-07, 12-09, 12-10, 12-15, 12-17, 12-21. Name a second source (assignments.json history / git log of config).
12. **Baseline has moved.** Non-event shorts after 11:45 average +0.12R on the 13 ARENA days, against −0.015R on all 43. Quote the ARENA base in the "what was seen" paragraph.

## Numbers added for the seen cut (Live, LR8, to 12-23; reproduces the parent exactly)
| cut | trades | days | avg R | avg R w/o best day | best-day share | day t | avg R w/o top 2 days |
|---|---|---|---|---|---|---|---|
| shorts after a failed rise | 771 | 7 | −0.291 | −0.306 | n/a, total negative | −5.05 | −0.306 |

- Without the most negative day (11-10: 205 trades, −106R, 47% of the loss): −0.209R.
- Dedupe removes 21 of 31,709 rows; keeping the last account instead of the first gives the same −0.2913. "Known problem 3" is negligible.
- Rule changes in the window: LR8 11-12, half-size lots 11-17, burst brake 11-23, ARENA 12-02.

## Prior studies read
- pmdir_1127, compass2_1216, turns_1130, daytype_1127: SPY's direction after midday or after a turn could not be called. They agree with the 2-year null and do not answer the Live question.
- B15 (long-loss): every trade pays about 0.10-0.13R in costs, so "event days vs zero" (S1) would be negative anyway. The relative primary statistic is the right choice.
- upday_1218, bdi 1125: nothing on shorts after a failed rise.

## Answers to the open questions (data view)
1. Start 2027-01-04. 2. Keep 15. 3. 12 events if the owner of the analysis step confirms the power figure. 4. −0.10R is harmless but not binding; p decides. 5. Fixed end at the Nth event. 6. Yes, 15 on comparison days. 7. Beta 1, frozen now.

## Count
0 new outcome cuts. On the seen sample: 1 reproduction of the parent's cut, 2 added robustness figures, 4 baseline-spread figures for power. SPY-only descriptives: event reproduction, event counts per window, SPY after-trigger moves.
