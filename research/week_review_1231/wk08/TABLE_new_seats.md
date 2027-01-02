Educational only — not financial advice

# WK-08 item 1 — new-seat defect check (a bug hunt, not a verdict)

All four seats are far below 15 active days / 30 trades, so nothing here says whether a setup is good or bad
(rule 26: no early verdicts). The only question is: **did Live do what the setup's own code says?**

**Sources, never mixed.**
- **Live**: journal run 1 of each seat's account, 2026-12-28..2026-12-31, R after LR8 costs (`mcf.costs.with_cost_r`).
- **Session replay (same days)**: the existing replay engine (mcf/replay live runner, livecal params_v2, full live
  universe, stored bars from the `bars-2026-12` release, the recorder `research/replay_prelive/run.py`). The three
  longs were replayed together in one host account (Testing C rulebook); the short was replayed alone in its own
  account, because the pooled host's small account halt (4 setups) blocked it on 12-30 / 12-31, which is a pooling
  artefact, not a Live fault. Scratch run only: nothing was written to `research/replay_prelive/records.jsonl`.
  Weight 0.
- **2-year screen**: the generator's own figures from its run reports (its frames end 2026-12-03, so the screen
  itself cannot be re-run on these four days without rebuilding frames; that was not done).
- Rules in effect: ARENA rulebook (12-02), HALT-SCALE-1202 (12-03); seat fills GEN-WEEKLY-1220 / GEN-FILL-1221
  (from 12-21), GEN-WEEKLY-1227 (from 12-28).

## Result: all four are faithful

| | GEN-261227-01 (A) | GEN-261220-02 (D) | GEN-261227-02 (E) | GEN-261221-18 (C) |
|---|---|---|---|---|
| Side / window | long, 09:50–10:30 | long, 09:50–11:00 | long, 09:50–10:30 | short, 13:00–15:00 |
| Seated since | 12-28 (4 sessions) | 12-21 (8) | 12-28 (4) | 12-21 (8) |
| Live signals (symbol + bar) | 52 | 38 | 12 | 25 |
| Replay signals | 52 | 38 | 12 | 25 |
| **Same symbol and same bar** | **52 of 52** | **38 of 38** | **12 of 12** | **25 of 25** |
| Signals outside the window | 0 | 0 | 0 | 0 |
| Live entries / replay entries / in both | 21 / 23 / 17 | 14 / 15 / 13 | 11 / 11 / 11 | 11 / 11 / 10 |
| Why they differ | spread filters on live quotes | spread filters | — | 1 borrow list, 1 open-mark latch timing |
| Matched lots: same stop price | 17 of 17 | 13 of 13 | 11 of 11 | 10 of 10 |
| Matched lots: same exit reason | 17 of 17 | 13 of 13 | 11 of 11 | 10 of 10 |
| Matched lots: Live raw R / replay R | −11.8 / −11.8 | −13.8 / −13.6 | −6.2 / −6.0 | −6.3 / −6.7 |
| Entry time: signal → fill, median (max) | 1.3 s (5.2 s) | 1.3 s (2.4 s) | 1.6 s (2.5 s) | 1.4 s (3.1 s) |
| Stop distance in daily ATR (min–max) | 0.25–0.25 | 0.25–0.25 | 0.25–0.25 | 0.25–0.25 |
| Fill vs decision-bar close, mean (against us) | 0.068R | 0.093R | 0.030R | 0.055R |
| Live fill vs replay fill, mean | 0.014R | 0.038R | 0.055R | 0.003R |
| LR8 cost per lot | 0.045R | 0.044R | 0.054R | 0.039R |
| Most entries on one 5-minute bar, Live / replay | 9 / 6 | 10 / 10 | 5 / 5 | 2 / 2 |
| Live lots, total R after costs | 21, −17.1R | 14, −14.3R | 11, −6.8R | 11, −7.2R |
| Live exits | 18 stops, 3 at the close | 13 stops, 1 close | 7 stops, 4 close | 5 stops, 5 close, 1 target |
| 2-year screen: trades / day | 5.9 | 6.4 | 1.1 | 1.0 |
| Live signals per seated session | 13.0 | 4.8 | 3.0 | 3.1 |
| **Outcome** | **faithful** | **faithful** | **faithful** | **faithful** |

In plain words:
- **Signals.** Every one of the 127 Live signals is reproduced by the replay on the stored bars: same stock, same
  5-minute bar. The replay found no signal Live missed, and Live made no signal the replay did not.
- **Entry time.** Orders filled 1–2 seconds after the signal (worst 5.2 s); signals came within a minute of
  the bar's close (typically 15–50 seconds). No late polls.
- **Stops.** Every stop sat exactly 0.25 × the 14-day ATR from the decision-bar close (checked against the stored
  daily bars) and every matched lot has the same stop price in Live and in the replay.
- **Slip.** Live fills were 0.03–0.09R worse than the decision-bar close and 0.00–0.06R worse than the replay's
  fills; LR8 charges 0.04–0.05R per lot. Costs were not the story: 43 of the 57 lots (75%) were stopped out.
- **Lots per minute.** Entries bunch on one bar because the market gate opens for every stock at once: 10 lots of
  GEN-261220-02 at the 10:44 bar on 12-30, 9 of GEN-261227-01 at 10:14. The replay shows the same bunching (10 / 6).
  That is how the setup is written, not a fault; bunched entries are already the subject of the open PILE-SHADOW
  card and of PROT-23 / rule 26, so nothing is proposed here.
- **Why the first signals come late in the window** (10:14, 10:24, 10:44): the market gate ("fewer than 40% / 30% of
  stocks above VWAP") was not met earlier on these days (12-29: about 45–50% until 10:09, 33% at 10:14; own rough
  count from the stored bars), and two indicators need bars from today only (Bollinger %B needs 12 bars, so 10:30 at the earliest).
  The replay agrees bar for bar.

## What was not checked

- The 2-year screen was not re-run on these four days (its frames end 12-03). Live, the replay and the screen share
  the same feature code (`heat_frame`, `extra_features`, `arena.indicators.compute`); Live carries 60 prior
  5-minute bars for warm-up, the screen a continuous history. A 26-bar EMA started 60 bars back is within about 1%
  of its converged value, so no threshold effect is expected, but this is reasoning, not a measurement.
- The screen's cost model (1 cent + 1 bp on entry) is lighter than what Live paid (0.03–0.09R of slip plus LR8).
  That is a screen-realism point already on WK-06 (masked pick list), not an execution defect.
- 12-21..12-24 (the first four sessions of the two older seats) were not replayed: neither setup signalled Live on
  those days.

No fix PR from this item. Files: `item1_summary.csv`, `live_vs_replay.csv` (per setup and day), `live_checks.csv`,
`code/`.
