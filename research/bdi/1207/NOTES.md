# BDI 2026-12-07 (Monday, full session; lean run)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H, 2.5R × setups
backstop, per-setup stop counts open R; Gen −20R, Graveyard −120R); burst brake 30 / 10 min (did not fire). Friday-review moves
and SEATFILL-1204/1206 took effect from this session. All R after costs (journal pnl_adj / $ risk = LR8 basis for these dates),
live run 1, 10 journals pulled ~17:20 ET (build: scratch build_T / fetch, 592 lots = nightly count).
Day type (09:50 SPY tag, `mcf.report.c3score.day_type`): **gap-down / 09:50 down**; SPY gap −0.44%, open→close −0.51%
(−0.80% at the 15:00 low vs the open), QQQ gap −1.17% / o→c −0.40%, IWM gap −0.33% / o→c −1.26% (small caps led down).

## 0a Move Hunt (lite-1m — mh.py, copy of 1204, date/inputs only → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
Same method as 12-04 (1-min SIP, decision every 5 min 09:35–15:00, extreme within 90 min, ATR14, ADV ≥ $95M, top 25 per side).
- **Capture ALL 2/50 = 4% (+1.49R); TRADABLE 2/47 = 4% (+1.49R)** vs 12-04 2% / 3% (+1.72R).
- Wins: Charter `CHTR` short (#23, 1.05 ATR, 10:15→11:36) by Gen `GEN-261125-08-MACDhlem0p12-...` **+1.22R**; Coinbase `COIN`
  long (#22, 0.78 ATR) by Testing F `GEN-261021-05-RSIslopelem14-ORHdistge0p4...` +0.27R.
- Misses: no setup signalled 23, wrong side only 14, traded outside the move 8, blackout 3. Wrong-side lots in the move windows
  11, −6.56R. Moves were small (max 1.51 ATR: AAON long; EXPE short 1.34).
- Recurring precursor (CAPTURE, gap day / opening drive): 18 of the 25 top short movers had their best decision at 09:35–09:45
  and bottomed 10:40–11:10; ≥ 9 had gapped UP against the index gap-down (ALL +2.74%, CINF, ROP, ACN, CMCSA, FNF, VTR, CF, GFL).
  Today's 09:50 rows (igrs_today.py): gap ≥ +1% and below own open → ≥ 0.75 ATR drop by 11:20 in 11.8% (11/93) vs 2.5% base
  (≥ 1.0 ATR 2.2% vs 0.4%). ONE day, hindsight → pre-registered and tested on 2 years as IGRS-1207 (below): **FAIL, falsified**.
  Same lineage as mh-1105 (FAIL) and the IGR1 / GUD1 index-gap rotation family (FAIL, beta).

## 0b Swing autopsy — Primary-candidates group (12-04 card, in force at the open)
swings.py (copy of 1204, date only) → swings_out.txt, timeline_p.csv. 61 lots (35 long / 26 short), 5 of 10 members traded.
**Close −10.76R ($−81)**; peak +0.01R 10:12, trough −11.96R 15:13; **the day's swing 10:12→15:13 = −11.97R**.

| Leg | R | Market | Setup-day mismatch | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| **10:12 → 15:13 (the day's swing)** | **−11.97** | **−5.53** | −2.55 | −2.92 | −0.97 |
| 10:12 → 11:39 | −10.02 | −5.64 | −2.08 | −1.79 | −0.51 |
| 11:39 → 12:14 | +8.37 | +4.86 | +0.45 | +0.03 | +3.03 |
| 12:14 → 13:01 | −8.69 | −7.81 | −0.85 | −0.27 | +0.25 |
| 13:38 → 15:13 | −7.86 | −4.05 | −0.33 | −0.89 | −2.59 |
| 15:13 → 15:59 | +1.19 | −0.22 | −0.65 | 0.00 | +2.07 |

- 5-min timeline: 0 lots at 09:54; 17 longs / 0 shorts at 10:34 (beta +8R per +1% SPY); 23 L / 1 S at 11:39 (open −8.51R,
  beta +16R); 26 L / 1 S at 13:04 (beta +19R, total −8.93R); shorts arrive 14:00–14:35 (GEN-261029-06/-07 LATE, book 24 L /
  19 S at 14:34, beta +2R); 15:54 −7.69R marked → −10.76R at the close (the 15:55 flatten of 40 lots and costs: −3.1R).
- **Cause:** market — a long book (CWT14-failbrk-orl-p10-long-WB5 19 longs 10:10–10:31, GEN-261020-09 MID longs) built
  against a gap-down tape that kept grinding lower (IWM −1.3%); plus bad entries (15 of the 19 CWT14 longs never reached
  +0.25R) and group mismatch (the names' sectors fell more than SPY). The late shorts (+2.8R GEN-261029-06) could not offset.
- Top 5 names of the swing: e.l.f. `ELF` (`CWT14-failbrk-orl-p10-long-WB5`) −1.14R; Prudential `PRU` (`CWT14-failbrk-orl-p10-long-WB5`)
  −1.12R; Gap Inc `GAP` (`GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long`) −1.11R; Brookfield
  Infrastructure `BIP` (`GEN-261021-01-BearDiv-RVolDayle0p47-BarsSinceHODle0-LAM-SPYltm0p25-t1s1-short`) −1.09R; Delta `DAL`
  (`CWT14-failbrk-orl-p10-long-WB5`) −1.05R.
- What turned it: SPY failed at +0.21% (09:35) and slid through the open level by 10:50; the 11:39→12:14 and 13:01→13:38
  bounces (SPY −0.47→−0.17%, −0.59→−0.22%) were sold each time; the 15:13 low-to-close lift helped the new shorts only.
- **Swing type merged (no new lead):** swing-counter-index-burst / L6 counter-index (same as 12-04). L6 forward today: counter
  entries n 179 −0.330R vs others +0.034R. Its backtest failed and STOP2 guards cross-setup caps; the consultant's PILE-SHADOW
  (8+ open lots tag) covers the pile-up side — not duplicated here. Occurrence logged in hypotheses.jsonl.
- One pre-registered 2-year backtest tonight = IGRS-1207 (below). L23's backtest is still queued (bt_lab1104 not on this machine).

### Forward tallies (forward.csv; running numbers refreshed in hypotheses.jsonl by fwd_refresh.py)
- L6 counter-index: today n 179 −0.330R (others +0.034). Running 19 sessions, n 8,396, avg −0.279R, t −1.98.
- L15 15:30 close of short losers ≤ −2%: today +5.62R on 83 lots (55 better; Testing H +0.86R on 7).
- L20 losing-sector late short cover: IGV / KRE, +4.38R on 16 lots (75% better). Running 3 sessions n 58 +0.108, t 0.78.
- L21 stack lots: 5 lots −0.03R vs others −0.02R (drop-stack vs null 14th pct). Running n 86, −0.269R, t −1.58.
- L23 fade shorts ≥ +1.0 ATR above open: 9 non-GY n 4 +1.32R (vs rest +0.079); GY n 7 −5.26R (RARE). Running n 21, +0.064R.
- L22 (no QQQ turn), L1 / L2 / L3 / L19: no qualifying signals.
- Best forward lead: none clears its forward bar; L6 most consistent in sign (t −1.98, backtest failed); L20 positive but n 58 of its bar.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; all on a gap-down / 09:50-down day)
- **Testing H**: −$52.33, 34 trades, −5.90R (avg −0.174R); peak +0.37R 10:25 → −5.90R; best `RW3-gapdn-rsi5pop-flowsell-short-FD` +0.59R, worst `L3-gap-slope-fromopen-FD` −2.13R (6); long −0.46R / short −5.44R.
- **Testing G**: +$36.76, 44, −1.75R (−0.040R); peak +2.03R 15:35 → −1.75R; best `GEN-261029-06-...-LATE-...-short` +2.81R (20), worst `ST7-rsi50dn-long-pm-t1s1-FD-WB1` −2.68R; long −5.03R / short +3.28R.
- **Testing A**: −$16.47, 47, −2.73R (−0.058R); peak +1.76R 10:55 → −2.73R; best `GEN-261026-07-...-PM-...-short` +1.91R, worst `ST7-rsi50dn-long-pm-t1s1-FD` −3.34R; long −6.26R / short +3.54R.
- **Testing B**: −$49.50, 33, −2.35R (−0.071R); peak +3.13R 10:35 → −2.35R; best `GEN-261022-05-...-PM-...-short` +4.10R (18), worst `ST7Q-rsi50dn-qqqbelowvwap-long-t1s1-FD` −3.37R; long −5.43R / short +3.08R.
- **Testing C**: +$24.37, 32, +4.12R (+0.129R); peak +9.05R 15:00 → +4.12R; best `MF3-open-flowsell-rsi5hi` +2.71R, worst `RW6-ns2-up3-short-FD` −0.54R; long −0.32R / short +4.44R.
- **Testing D**: −$51.03, 33, −10.28R (−0.311R); never above 0 → −10.28R; best `SR-R9F-inplay-momentum-vote` +1.03R, worst `CWT14-failbrk-orl-p10-long-WB5` −10.80R (19); long −10.80R / short +0.53R.
- **Testing E**: −$55.93, 96, −5.20R (−0.054R); peak +7.78R 11:40 → −5.20R; best `GEN-261205-23-...-short` +2.38R, worst `GEN-261205-04-...-short` −8.06R (26, debut); long +0.31R / short −5.50R.
- **Testing F**: +$38.07, 46, +6.60R (+0.143R); peak +8.23R 15:55 → +6.60R; best `GEN-261022-10-...-PM-...-short` +4.71R, worst `GEN-261019-10-...-short` −1.56R; long +0.90R / short +5.70R.
- **Gen**: +$1.91, 79, +7.48R (+0.095R); peak +13.62R 14:40 → +7.48R; best `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short` +14.76R (19), worst `GEN-261202-02-...-long` −7.88R (16); long −9.28R / short +16.76R.
- **Graveyard**: −$264.95, 148, −35.06R (−0.237R); peak +12.07R 10:15 → −35.06R; best `MF1-945-flowsell-vwapup` +10.07R, worst `GEN-261027-06-ORBfailUp-...-long` −15.45R (32); long −42.43R / short +7.37R.
- 9 non-Graveyard: 444 trades −10.00R; longs −36.39R (123) / shorts +26.39R (321). Realized R matches the nightly loop in all 10.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +5 rows)
- Candidates 61 lots: MFE avg +0.38 / MAE −0.52; 23 never reached +0.25R (−12.36R, all of the loss); the 5 that reached +1R
  closed +0.75 vs MFE +1.23 (give-back ~0.5R). Exits: stops 14 −12.10R, flattens 39 −2.76R, targets 8 +4.10R.
- CWT14-WB5: 15 of 19 never +0.25R (−9.91R) — a direction/entry loss, not give-back. GEN-261205-04 (E, debut): 26 lots, stops
  12 −9.31R. Best GEN-261020-10 (Gen): 13 of 19 reached +1R, closed +1.27 vs MFE +1.74.
- Stacking (9 non-GY, same symbol and side, overlapping, other setup/account): 173 lots −15.61R (avg −0.090 vs all −0.023);
  worst CBRS short 7 lots −3.42R, PAYX / INTU / PINS longs ≈ −3.4R each. Leveraged/inverse by underlying: SOXL shorts 8 lots in
  5 accounts −1.16R plus a SOXS long (same bet) — small. No mapping module in the repo; done by list.
- Patterns: counter_tape_burst (CWT14-WB5; GY ORBfailUp), debut_pileup (GEN-261205-04), cross_account_stack, missed_gapup_fade.

## 2–4 New idea tested (CAPTURE, gap day / opening drive): IGRS-1207 — FAIL (falsified)
Pre-registered (IGRS_PREREG.md, sha256, committed ed2c8d1cd5 before scoring); igrs_bt.py → igrs_bt_out.txt. SPY gap ≤ −0.40%
sessions; short adv20 ≥ $95M names with gap ≥ +1.0% and below their open at the 09:50 bar; t1s1, production + TOD costs, open
months only (locked block never read), **configs 1**.
- Pooled: n 3,222 on 79 sessions, **avg −0.151R, day t −3.35**, w/o best day −0.167R, best-day share 13%, positive months 4/23.
- SPY up-close −0.178R / down-close −0.125R. TRAIN −0.179 / VALID −0.189 / LATE −0.035.
- Control (same stock rule on other sessions) −0.084R: the gap-down condition makes it WORSE (excess TRAIN −0.05, VALID −0.18).
- Verdict: FAIL on every bar; mechanism falsified (gap-up names on gap-down mornings that dip below the open do not keep
  fading on average — today's fades were a defensive-sector day, not a rule). Backlog `mh-1207-igrs-gapup-vs-index-gapdn-short`
  (parked, configs 1). Finalists 1, configs 1. No forward shadow, no arena suggestion. Queue order unchanged (LEASH-SHADOW run by
  the nightly; RISK1 / COMPASS-* / ROTA1 are guarded or owner items; mech-gapup-movehunt waits for a gap-up session).

## 5 Decision
None needed.
