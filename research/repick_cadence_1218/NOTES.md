Educational only — not financial advice.

# How often should the Primary candidates group be re-picked? (research, 2026-12-18)

Report only. Nothing in live config, setups, accounts or trading was changed.

## The short answer

- **Right now the group is re-picked every weeknight** (16:55 ET, for the next session). No buffer is used: it is simply the top 10 eligible setups by C20 each night.
- **Re-picking less often (every 2-5 nights) did not help.** On average across all start dates, every slower cadence made less R than the nightly pick, and the slower it got the worse it got (since ARENA: nightly +55.4R, every 2 nights +52.9R, every 3 +46.6R, every 4 +30.4R, every 5 +19.2R).
- **A top-15 "stay until you drop out" buffer did not help either** (+42.5R vs +55.4R since ARENA). The nightly group already changes only about 1.2 seats a night, so the buffer does little except keep fading setups longer.
- **Ranking by recent form (the "let the trend steer" idea) was no better** (last 5 sessions: +49.1R, last 10: +22.3R since ARENA). Exploratory only.
- **None of the differences is statistically solid.** 13 sessions is a tiny sample; the biggest effects have a paired t around -1.5. Treat all of this as "no evidence that a change would help", not as proof.

## Were the 12-17 and 12-18 groups the same?

**Yes, identical sets** — 9 shorts and 1 long (GEN-261205-16-VWAPxDn-…-long). The 12-16 group (published after 12-15) was different by two seats: GEN-261022-02-ORBfailUp-…-long and GEN-261021-01-BearDiv-…-short dropped out after 12-16; GEN-261205-16-…-long and GEN-261205-04-VolRatio-…-short came in. The group for the next session (published after 12-18) is the same 10 again. The rebuilt nightly pick in this study matches the published `membership_log` on all three nights.

**Why did the picks not "learn" from the up days?** Because they barely traded on them. Most of the 9 shorts carry a tape gate in their own rules (e.g. `SPYltm0p25`, `QQQltm0p3`: only short when the index is already down), so on up days they mostly sit out. The whole group took 33 lots on 12-16 (−5.2R), **3 lots on 12-17 (−3.3R)** and **2 lots on 12-18 (−1.8R)**. With almost no new lots, their C20 scores could not move, so the ranking stayed put.

C20 rank / score of each member, as picked the night before each session (pick for 12-21 = after 12-18):

| Setup (short name) | side | 12-16 | 12-17 | 12-18 | 12-21 |
|---|---|---|---|---|---|
| GEN-261023-06-RSI7le38 | S | 1 / 0.531 | 1 / 0.476 | 1 / 0.476 | 1 / 0.476 |
| GEN-261026-03-NewLOD | S | 2 / 0.353 | 2 / 0.345 | 4 / 0.287 | 4 / 0.268 |
| GEN-261020-10-BBpct | S | 3 / 0.306 | 3 / 0.306 | 2 / 0.306 | 2 / 0.306 |
| GEN-261028-06-RSI5le13 | S | 4 / 0.251 | 4 / 0.293 | 3 / 0.293 | 3 / 0.293 |
| NM-RWN3-ns3-spyup-early | S | 6 / 0.164 | 5 / 0.164 | 5 / 0.164 | 5 / 0.164 |
| GEN-261205-23-RSI5ge88 | S | 7 / 0.161 | 6 / 0.161 | 6 / 0.161 | 6 / 0.161 |
| NM-RWR4-ns2-up3-qqqup | S | 9 / 0.143 | 7 / 0.143 | 7 / 0.143 | 9 / 0.132 |
| GEN-261029-06-EMAdChg | S | 10 / 0.141 | 8 / 0.141 | 8 / 0.141 | 7 / 0.141 |
| GEN-261205-16-VWAPxDn | L | 11 / 0.141 | 9 / 0.141 | 9 / 0.141 | 8 / 0.141 |
| GEN-261205-04-VolRatio | S | 12 / 0.125 | 10 / 0.125 | 10 / 0.125 | 10 / 0.125 |
| GEN-261020-09-EMAdChg (first long out) | L | not eligible | 11 / 0.118 | 11 / 0.118 | 11 / 0.118 |
| GEN-261023-02-Ret15mATR | L | 15 / 0.112 | 12 / 0.109 | 22 / 0.068 | out |
| GEN-261022-02-ORBfailUp | L | 5 / 0.164 | not eligible | 21 / 0.071 | 19 / 0.071 |

**Would a long have got in?** The best-placed long outside the group, GEN-261020-09 (+17.8R on 12-16 from 14 lots, which made it eligible), sat at rank 11 — one seat short. Under the variants:
- nightly, buffer ≤ 12, recent-10: no extra long on 12-17 / 12-18;
- buffer ≤ 15 / ≤ 20: kept GEN-261023-02 (long) on 12-17 (it lost −2.6R that day);
- every 2-5 nights: depending on start date, kept GEN-261022-02 and/or GEN-261023-02 longer (net −1 to −2R on 12-17);
- recent-5 (exploratory): brought in GEN-261020-09 and GEN-261019-02 (both longs) for 12-18 — neither traded that day.

So no variant turned the 12-17 / 12-18 up days into winners: the group R on those two days ranged from about −2.3R to −5.9R under every variant.

## What was tested (pre-registered, all reported)

Engine: **Live lots, walk-forward re-selection**. Real closed live lots of every non-Graveyard account (LR8 R after costs, identical signals once), loaded and ranked with the card's own code (`mcf/report/primary_candidates.py`: `C20.read_journals`, `lots_frame`, `_wf_proven`, `graveyard_origin`). Each session is scored with the members picked the night before it, using only lots before that night. No new simulator. The card's "live now" filter cannot be known for past nights, so it is **not** applied (same as the card's own rebuild); Graveyard-origin uses today's assignments. Check: the nightly variant reproduces the card's "picked the night before, since ARENA" figure exactly (+55.41R, 452 trades).

**10 configurations, 20 runs including phase offsets:**
- A. Cadence k = 1, 2, 3, 4, 5 sessions; for k > 1 every start offset (0..k−1) run and averaged (14 offset runs).
- B. Nightly with a buffer: a member stays while its eligible rank ≤ 15 (main), ≤ 12, ≤ 20; empty seats filled from the top.
- C. Recent form (EXPLORATORY): same eligibility, ranked by avg R over the last 5 / last 10 sessions (≥ 5 lots in that window), nightly; seats short of 10 filled in C20 order (on average 1.5 seats a night for last-5, 0 for last-10 since ARENA). **Caution:** this sits close to the rule-26 guardrails "day-type switches" and "live filters from short samples". It is here only to answer the owner's question.

Group R per session = the sum of the members' closed lots that session. Up / down days = SPY from 09:50 to the close (09:49 bar close → 15:59 bar close; > 0 = up). Paired difference = same-day group R minus the nightly group's, with its t. "Sessions for t = 2" = how many sessions it would take to reach t = 2 if the observed average difference and spread held.

## Results

Offset means for k = 2-5 (the range across start dates is shown under "offset range"). R after costs. Day t = day-clustered t (`mcf/analytics/robust.py`).

### Window 1 — since ARENA, 2026-12-02..12-18 (13 sessions: 5 up, 8 down/flat)

| Variant | Total R | Avg R | Green % | Worst day | w/o best day | Day t | Up-day R | Down-day R | Seats changed / re-pick | Diff vs nightly (t) | Offset range |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A nightly (k=1) | +55.4 | +0.123 | 54% | −11.1 | +20.6 | 0.30 | +9.4 | +46.0 | 1.2 | — | — |
| A every 2 | +52.9 | +0.111 | 54% | −11.0 | +18.0 | 0.58 | +7.4 | +45.5 | 1.9 | −2.5 (−0.33) | +44.5 to +61.3 |
| A every 3 | +46.6 | +0.094 | 51% | −11.2 | +11.7 | 0.59 | +4.4 | +42.2 | 2.5 | −8.8 (−0.90) | +40.9 to +56.6 |
| A every 4 | +30.4 | +0.059 | 50% | −11.3 | −0.4 | 0.55 | +4.0 | +26.4 | 2.9 | −25.0 (−1.58) | −25.8 to +59.7 |
| A every 5 | +19.2 | +0.036 | 48% | −12.7 | −9.2 | 0.31 | +5.2 | +14.0 | 3.4 | −36.2 (−1.53) | −20.2 to +59.5 |
| B buffer ≤ 15 | +42.5 | +0.084 | 54% | −13.2 | +7.6 | 0.36 | +6.0 | +36.4 | 0.7 | −12.9 (−0.84) | — |
| B buffer ≤ 12 | +45.8 | +0.095 | 54% | −13.2 | +10.9 | 0.08 | +9.4 | +36.4 | 0.7 | −9.6 (−0.62) | — |
| B buffer ≤ 20 | +42.5 | +0.084 | 54% | −13.2 | +7.6 | 0.36 | +6.0 | +36.4 | 0.7 | −12.9 (−0.84) | — |
| C recent 5 (expl.) | +49.1 | +0.094 | 46% | −14.4 | +19.2 | −0.19 | +2.8 | +46.3 | 1.9 | −6.3 (−0.24) | — |
| C recent 10 (expl.) | +22.3 | +0.054 | 54% | −14.4 | −5.9 | 0.32 | +1.4 | +20.9 | 2.1 | −33.1 (−1.52) | — |

Best day share for the nightly group: 63% of the window's R (12-10, +34.9R) — a `1 day` record. Buffer ≤ 15 and ≤ 20 gave the identical group here (nothing that fell out of the top 10 sat between ranks 16 and 20 while still eligible).

### Window 2 — longest clean window, 2026-11-19..12-18 (21 sessions; 11-19 = first session with ≥ 10 eligible setups)

| Variant | Total R | Avg R | Green % | Worst day | Day t | Up-day R | Down-day R | Diff vs nightly (t) |
|---|---|---|---|---|---|---|---|---|
| A nightly | −199.4 | −0.182 | 48% | −199.0 | −0.59 | −223.0 | +23.6 | — |
| A every 2 | −211.9 | −0.199 | 43% | −202.1 | −0.61 | −234.9 | +23.0 | −12.5 (−1.14) |
| A every 3 | −217.6 | −0.210 | 41% | −204.5 | −0.70 | −236.4 | +18.7 | −18.2 (−1.38) |
| A every 4 | −226.9 | −0.220 | 40% | −200.9 | −0.70 | −229.5 | +2.6 | −27.5 (−1.56) |
| A every 5 | −281.0 | −0.249 | 40% | −246.3 | −0.90 | −272.3 | −8.7 | −81.6 (−1.57) |
| B buffer ≤ 15 | −238.4 | −0.201 | 48% | −208.2 | −0.67 | −249.1 | +10.7 | −39.0 (−2.03) |
| B buffer ≤ 12 | −218.3 | −0.194 | 48% | −205.1 | −0.80 | −232.4 | +14.0 | −18.9 (−1.09) |
| C recent 5 (expl.) | −55.6 | −0.057 | 38% | −44.4 | −1.36 | −71.0 | +15.4 | +143.8 (+0.77) |
| C recent 10 (expl.) | −213.9 | −0.219 | 43% | −199.0 | −0.65 | −204.0 | −9.9 | −14.5 (−0.50) |

This window is dominated by **11-25 (an up day): the nightly group lost −199.0R that session**, almost all from L3-gap-slope-lowdist-FD (198 lots, −144.6R in On Deck) and L3-gap-slope-fromopen-FD (35 lots, −35.0R), under the pre-ARENA sizing / halt rules. (A −60.5R figure has been quoted for 11-25; that is not this group's number: this table counts every non-Graveyard lot of the 10 members picked the night before 11-25.) Recent-5's +143.8R "win" here is entirely that one day: it had dropped the L3 setups by then.

**Same window without 11-25 (20 sessions: 9 up, 11 down/flat):**

| Variant | Total R | Avg R | Green % | Worst day | w/o best day | Day t | Up-day R | Down-day R | Diff vs nightly (t) |
|---|---|---|---|---|---|---|---|---|---|
| A nightly | −0.4 | −0.000 | 50% | −28.7 | −35.3 | −0.29 | −24.0 | +23.6 | — |
| A every 2 | −9.8 | −0.013 | 45% | −27.5 | −44.7 | −0.30 | −32.8 | +23.0 | −9.4 (−0.89) |
| A every 3 | −13.2 | −0.018 | 43% | −27.2 | −48.1 | −0.39 | −31.9 | +18.7 | −12.8 (−1.03) |
| A every 4 | −26.1 | −0.034 | 43% | −27.0 | −56.9 | −0.39 | −28.7 | +2.6 | −25.7 (−1.45) |
| A every 5 | −34.7 | −0.045 | 42% | −26.7 | −63.1 | −0.58 | −26.0 | −8.7 | −34.3 (−1.37) |
| B buffer ≤ 15 | −30.2 | −0.033 | 50% | −28.7 | −65.0 | −0.35 | −40.8 | +10.7 | −29.8 (−1.69) |
| B buffer ≤ 12 | −13.2 | −0.015 | 50% | −28.7 | −48.0 | −0.51 | −27.2 | +14.0 | −12.8 (−0.78) |
| C recent 5 (expl.) | −36.2 | −0.038 | 40% | −44.4 | −66.1 | −1.11 | −51.6 | +15.4 | −35.8 (−0.84) |
| C recent 10 (expl.) | −14.9 | −0.021 | 45% | −28.7 | −43.1 | −0.37 | −5.0 | −9.9 | −14.5 (−0.50) |

(B buffer ≤ 20 = buffer ≤ 15 in every window.) Full per-offset rows, trades, median day, best-day share, long seats and "sessions for t = 2" are in `results.csv`; per-session R for every run in `daily.csv`.

## What it means, in plain words

1. **Nightly is the best of the tested options, and the slower the re-pick, the worse.** The mean over start dates drops steadily from k = 1 to k = 5 in both windows. A slow cadence also makes the result depend on luck of the calendar: every-4 and every-5 ranged from about −25R to +60R since ARENA depending only on which night the cycle started.
2. **The group is already stable.** The nightly pick changes about 1.2-1.5 seats a night on average, so "re-pick less often" mainly means "keep a setup for a few more days after the record says it has faded".
3. **The trend idea doesn't show up here.** Both up-day and down-day R got smaller with slower cadences, and recent-form ranking did not catch the up days: up-day R since ARENA was +9.4R nightly vs +2.8R (last 5) and +1.4R (last 10). The real reason the group was flat on 12-17 / 12-18 is that its shorts are tape-gated and simply didn't fire.
4. **Caveats.** 13 sessions (ARENA) and 20-21 sessions (window 2) are small; no difference reaches a reliable level (the largest is buffer ≤ 15 at t = −2.0 in window 2 with 11-25 in, and with 10 configurations tried one |t| ≈ 2 is expected by chance). At the observed spread, confirming even the clearest effect (k = 4 or 5 worse than nightly) would take about 20-45 sessions; small ones like every-2 would need roughly 65-480 sessions depending on the window. The "live now" filter is not applied back in time. This is a re-selection of lots that were traded under the arena's own rotation, caps and halts, not a simulation of a different account.

## Rule / config changes inside the windows (research/ledger.jsonl effective dates)

- Window 1 (12-02..12-18, 27 changes): 12-02 ARENA-U2, HS-SCALE-SHOCK, ARENA-MAP, TOP30, T1X2, SR1202; 12-03 HALT-SCALE-1202, ROT-B4, Gen weekly batch, OPT-EMAIL; 12-07 FRIDAY-1204, L3-COPIES, SEATFILL-1204 (+FIX), SEATFILL-1206, GY-ARCHIVE-1206, Gen extra batch; 12-09 ROT-B5; 12-10 SEATFILL-1209; 12-11 OPS-POLL-A1210; 12-14 FRIDAY-1211; 12-15 GENMOVE-1214, ROT-B6, OPS-POLL-A1214, GEN-BATCH-10; 12-17 ST1-REVIVE, WBDEPLOY-1216 (MARKS-DROP3 and BAR-LEVELS-30-15 are reporting only).
- Window 2 adds (11-19..12-01, 24 changes): 11-19 C3-NS5, C3-EXIT100, C3-ROT, C3-WB5, GY-ARCHIVE-20, DQ-P4, U9-TGT, U9-ETB; 11-20 ultimate_1119 admissions, BATCH trim, GY-FOOTRACE, rotation block 2; 11-23 BRAKE-BURST, BRAKE-WATCHDOG, ST7-MOVE, Remedy-Q, beginner_1120, Friday review 11-20; 11-27 ROT-B3, GYH V1+V3, Gen seed; 11-30 ETF-STOP50, Friday review 11-27. Before 12-02 the accounts ran under the old Primary / On Deck rules and sizing (no −2R per-setup stop in testing accounts), which is part of why 11-25 was so large.

## Files

- `run.py` — the study (run it from a checkout of the code branch, `claude/intraday-trading-system-witis4`, with this folder copied in: `python research/repick_cadence_1218/run.py`; it reads the mcf-data* journals read-only, or `--trades` a saved pickle).
- `results.csv` — every variant × offset × window (+ offset means). `daily.csv` — per-session R of every run. `membership.json` — groups for 12-16..12-18, top-25 C20 ranks before 12-16 / 12-17 / 12-18 / 12-21, longs that entered under each variant.
- `spy_days.csv` — SPY 09:50→close per session (Alpaca 1-minute bars, from the saved 10-06..12-04 file and the 11-16..12-18 file).

Data: journals as of the 2026-12-18 EOD commit (16:00 ET). Configurations tried: 10 (20 runs with offsets), 3 scoring windows.

Educational only — not financial advice.
