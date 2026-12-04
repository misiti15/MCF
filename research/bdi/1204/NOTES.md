# BDI 2026-12-04 (Friday, full session; lean run)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H, 2.5R × setups
backstop, per-setup stop counts open R; Gen −20R, Graveyard −120R); burst brake 30 entries / 10 min (bound today, see 0b).
All R after costs on the LR8 basis (`mcf.costs.with_cost_r`), live run 1, 10 journals pulled 22:24 ET.
Day type (09:50 SPY tag, `mcf.report.c3score.day_type`): **gap-down / 09:50 down**; SPY gap −0.69%, open→close −0.82%
(low −1.10% at 15:25), QQQ −1.03%, IWM −0.57%.

## 0a Move Hunt (lite-1m — research/bdi/1204/mh.py)
Method: 1-min SIP bars, decision = every 5-min close 09:35–15:00, extreme within 90 min (capped 15:55), daily ATR14 (prior
14 sessions), liquid = live universe ADV ≥ $95M, top 25 per side, all 10 accounts; tradable = earnings blackout removed
(mcf-data earnings/2026-12-04.json). Not strictly comparable to 12-03's lite-5m (5-min bars, late 09:59 start).
- **Capture ALL 1/50 = 2% (+1.72R); TRADABLE 1/39 = 3% (+1.72R)** vs 12-03 16% / 12%.
- The win: Quantum Computing `QNT` short (#3 short, 1.69 ATR, 13:50→15:17) by Testing A `CWT04-backside-vwaptest-a15-short` +1.72R.
- Misses: traded outside the move 13, no setup signalled 13, wrong side only 12, blackout 11.
- Wrong-direction lots inside the move windows: 29 lots −9.66R; QNT long window (10:35→11:57) had 11 L3-gap-slope shorts
  −12.83R in 6 accounts (all stopped); MP short window 5 lots −9.05R.
- Recurring precursor (CAPTURE): 4 of the top 11 short movers (QNT, IONQ, RGTI, QBTS) gapped down ≥ 4%, rallied back to
  yesterday's close in the afternoon and then fell ≥ 1.25 ATR. On today's rows (non-blackout, 13:30–15:00) "gap ≤ −3% and
  price ≥ prior close −0.5%" had a 36.6% hit rate for a ≥ 1.0 ATR drop vs a 0.27% base rate (71 rows, 5 symbols, ONE day,
  hindsight) → tested on 2 years below (GAPFILL-1204): FAIL.

## 0b Swing autopsy — Primary-candidates group (12-03 card, the membership in force at the open)
Script research/bdi/1204/swings.py (copy of 1202, date only) → swings_out.txt, timeline_p.csv. 90 lots (44 long / 46 short),
5 of 10 members traded. **Close −11.14R after costs ($−82)**, peak **+11.28R at 11:57**, trough −11.14R at the close; swing
−22.43R. Members today: `CWT14-failbrk-orl-p10-long-WB5` (Testing D) 30 lots −3.17R; `GEN-261026-07-...-PM-...-holdtr-short`
(Testing A) 17 lots −8.44R; `CWT09-gapdn-vwaploss-g10-short` (Testing G) 3 lots −2.45R; `GEN-261029-06-...-LATE-...-short`
(Testing G) 26 lots +2.77R; `GEN-261020-09-...-MID-...-long` (Gen) 14 lots +0.15R.

| Leg | R | Market | Setup-day mismatch | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| **11:57 → 15:55 (the day's swing)** | **−22.43** | **−16.41** | −1.45 | −0.78 | −3.79 |
| 11:57 → 13:20 | −17.02 | −18.59 | +0.45 | +0.04 | +1.08 |
| 13:20 → 14:49 | +12.14 | +3.32 | +1.63 | −0.42 | +7.60 |
| 14:49 → 15:59 | −17.55 | −1.14 | −3.53 | −0.40 | −12.47 |

- 5-min timeline (timeline_p.csv): 35 longs / 1 short open at the 11:57 peak, net beta **+33R per +1% SPY**; SPY −0.21% →
  −0.82% by 13:20. Shorts arrive late: 29 opened 14:00–14:30, 13 more 14:49–15:05 (book 29 L / 30 S at 14:49, beta +2R).
- **Cause:** (1) market — a long book built against a gap-down tape (CWT14 orl failed-break longs: 30 lots 10:15–10:21, the
  30-entry burst brake bound; GEN-261020-09 crypto/AI longs) gave back on the midday leg; (2) a late short burst into
  relative-strength names — GEN-261026-07 9 shorts 14:56–15:02 at the upper band (BBpct ≥ 0.98), held to the flatten while
  those names kept rising (stock-specific −12.47R).
- Top 5 names of the swing: Zebra `ZBRA` (`GEN-261026-07`) −1.45R; Baidu `BIDU` (`GEN-261020-09`) −1.34R; Apple `AAPL`
  (`CWT14-failbrk-orl-p10-long-WB5`) −1.17R; Qualys `QLYS` (`GEN-261029-06`) −1.13R; Bristol-Myers `BMY` (`GEN-261026-07`) −1.13R.
- What turned it: 11:57 QQQ failed at −0.10% and SPY slid to −0.82% (13:20); 13:20–14:49 the GEN-261029-06 shorts carried
  +12R; after 15:25 SPY bounced +0.35 pt into the close against the fresh shorts.
- **Swing types merged (no new lead):** leg 1 = swing-counter-index-burst / L6 counter-index (L6 forward today: counter
  entries n 317 avg −0.29R vs others −0.02R); leg 3 = near swing-burst-chase (QQQ fell 0.26% in the 30 min before the burst,
  below the 0.40% type bar). Both have failed remedy families (L6 backtest; burst 35 configs 0 pass) and STOP2 guards
  cross-setup caps → BDI logs the occurrences and adds no lead (hypotheses.jsonl).

### Forward tallies (research/bdi/swings/forward.csv; running numbers refreshed in hypotheses.jsonl)
- L6 counter-index: today n 317, −0.293R (others −0.018). Running: 18 sessions, n 8,217, avg −0.278R, t −1.77.
- L15 15:30 close of short losers ≤ −2%: today +4.53R on 46 lots (31 better).
- L21 stack lots: today 6 lots −0.77R vs others −0.03R (drop-stack +4.61R vs null +3.23R, 81st pct). Running n 81, −0.284R.
- L22 QQQ-turn midday shorts: TURN day (QQQ low −0.97%); A n 76 −0.028R vs rest-of-day shorts +0.094R (A − rest −0.12R). First forward day.
- L23 fade shorts ≥ +1.0 ATR above open: day 1 **falsifying sign** — 9 non-GY n 8 +7.54R (HPQ shorts +10.46R) vs other shorts
  −0.01R; Graveyard n 2 −2.25R (QNT). Its 2-year backtest is still queued (lab lists bt_lab1104 not on this machine).
- L1 / L2 / L3 / L19 / L20: no qualifying signals.
- Best forward lead: none clears its forward bar; L6 is the most consistent in sign (t −1.77, but its backtest failed).

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market)
- **Testing H**: −$99.83, 50 trades, −12.99R (avg −0.260R); never above 0 (peak = flat before the first entry) → close −12.99R; best `GEN-261029-07-...-LATE-...-short` +0.28R, worst `L3-gap-slope-fromopen-FD` −7.47R (10; QNT/IONQ/SNDK); long −3.63R / short −9.36R.
- **Testing G**: −$75.31, 38, −4.68R (−0.123R); peak +2.26R 15:05 → −4.68R; best `GEN-261029-06-...-LATE-...-short` +2.77R, worst `CWT09-gapdn-vwaploss-g10-short` −2.45R; long −5.00R / short +0.32R.
- **Testing A**: −$45.07, 39, −11.34R (−0.291R); never above 0 → −11.34R; best `CWT04-backside-vwaptest-a15-short` +1.72R, worst `GEN-261026-07-...-PM-...-short` −8.44R; long −0.19R / short −11.15R.
- **Testing B**: +$160.53, 43, +12.00R (+0.279R); peak +12.80R 15:55 → +12.00R; best `L3-gap-slope-rsi5hi-FD-WB4` +11.63R (27), worst `ST7Q-rsi50dn-qqqbelowvwap-long-t1s1-FD` −2.13R; long −2.70R / short +14.70R.
- **Testing C**: +$40.32, 35, +3.61R (+0.103R); peak +6.99R 15:25 → +3.61R; best `MF3-open-flowsell-rsi5hi` +2.69R, worst `LD6-spy-dip020atr-breadthturn-spxl-holdtr-long` −1.06R; long −2.32R / short +5.94R.
- **Testing D**: −$103.13, 48, −6.98R (−0.145R); peak +1.47R 10:55 → −6.98R; best `NS4-pm-vwap-reclaim-oversold-short` +1.68R, worst `L3-gap-slope-fromopen-FD-RQa-1230` −3.35R; long −3.97R / short −3.00R.
- **Testing E**: −$271.85, 57, −9.94R (−0.174R); peak +1.27R 11:05 → −9.94R; best `GEN-261021-01-BearDiv-...-short` +4.66R, worst `ULT-05-withgap-cont-short` −6.54R (27); long −4.52R / short −5.42R.
- **Testing F**: +$29.47, 46, −1.68R (−0.037R); peak +0.90R 15:05 → −1.68R; best `GEN-261022-10-...-PM-...-short` +3.64R, worst `RW7-gapdn-bounce-early-short-FD` −5.19R; long −0.58R / short −1.11R.
- **Gen**: +$87.00, 26, +17.19R (+0.661R); peak +25.15R 14:40 → +17.19R; best `GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short` +13.91R (10), worst `GEN-261020-09-...-long` +0.15R; long +3.29R / short +13.91R.
- **Graveyard**: −$373.36, 309, −84.58R (−0.274R); never above 0; best `MF1-945-flowsell-vwapup` +4.48R, worst `CWT14-failbrk-orl-p05-long` −53.20R (153 lots, Compass exemption); long −81.12R / short −3.45R.
- 9 non-Graveyard: 382 trades −14.80R; longs −19.62R (108) / shorts +4.82R (274) on a gap-down / 09:50-down day.

## 1 Patterns (patterns.csv +5 rows)
counter_tape_burst (CWT14 orl longs, D + GY), late_burst_into_strength (GEN-261026-07), gap_refill_squeeze (L3 family on QNT,
11 lots in 6 accounts), two_way_whipsaw (MP: 5 dip longs −9.06R then 10 gap-down shorts −10.81R), win_fade_extension (HPQ).

## 2–4 New idea tested (CAPTURE): GAPFILL-1204 — FAIL
Pre-registered (GAPFILL_PREREG.md, sha256 GAPFILL_PREREG.sha256) before any 2-year number; gapfill_bt.py → gapfill_bt_out.txt.
Short, 13:30–15:00, gap ≤ −3% and price back to ≥ prior close −0.5%, t1s1, production + TOD costs, open months only (locked
block never read), **configs 1**.
- Pooled: n 2,874, 337 days, **avg +0.009R, day-clustered t 0.15**, avg w/o best day −0.023R, best-day share 15%, positive months 52%.
- Splits: TRAIN +0.015R (t 0.21); VALID +0.093R (t 1.04); **LATE −0.250R (t −2.04, n 439)**.
- Up sessions −0.024R (n 2,295) vs down sessions +0.141R (n 579); excess over the window's other shorts +0.10R (others −0.092R).
- Verdict: **FAIL** (t, months, w/o-best-day, up-day sign, LATE). The relative edge over other afternoon shorts is real-looking
  but the setup does not pay on its own; not a Testing suggestion. Finalists 1, configs 1.
- No arena near-miss suggestion tonight. research/queue.jsonl order unchanged (LEASH-SHADOW, LEASH-SHADOW-RESCORE, RISK1,
  COMPASS-LEARN, COMPASS-ROLL, ROTA1 …).

## 5 Decision
None needed.
