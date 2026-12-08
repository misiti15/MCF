# BDI 2026-12-08 (Tuesday, full session; lean run)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H, 2.5R × setups
backstop, per-setup stop counts open R; Gen −20R, Graveyard −120R); burst brake 30 / 10 min. No rule change on 12-08. All R
after costs (journal pnl_adj / $ risk, LR8 basis), live run 1, 10 journals pulled ~22:15 ET (build_T / fetch, 447 lots = nightly).
Day type (09:50 SPY tag, `mcf.report.c3score.day_type`): **flat-open / 09:50 up**; SPY gap +0.23%, +0.47% at 09:53, low −0.38%
vs its open at 11:05, close +0.30%; QQQ +0.61% (low −0.23% 11:04); IWM −0.31% (low −0.87% 11:11).
Scripts = copies of research/bdi/1207 (date / inputs only) unless noted; scratch inputs removed after the run.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
Same method as 12-04 / 12-07 (1-min SIP, decision every 5 min 09:35–15:00, extreme within 90 min, ATR14, ADV ≥ $95M, top 25 per side).
- **Capture ALL 1/50 = 2% (+0.76R); TRADABLE 1/42 = 2% (+0.76R)** vs 12-07 4% / 4% (+1.49R).
- Win: F5 Networks `FFIV` short (#23, 1.03 ATR, 13:00→13:59) by Testing F `GEN-261019-10-FlowShiftge0p42-SMA50dge1p...` +0.76R.
- Misses: no setup signalled 20, wrong side only 12, traded outside the move 9, blackout 8 (earnings: ASO, SNOW, OLLI, CNM,
  SAIL, SUNB, AZO). Wrong-side lots in the move windows 5, −2.37R. Biggest: Owens Corning `OC` long 3.72 ATR (12:55→14:24, no
  setup), Jack Henry `JKHY` short 2.57 ATR (10:20→11:44, wrong side only) then long 1.50 ATR.
- Pattern (same as 12-07): 17 of the 25 top short movers had their best decision at 09:35–09:45 and bottomed 10:11–11:05 —
  at SPY's 11:05 low. They came in sector clusters: airlines DAL / UAL / AAL / LUV (all 09:35→10:58, 1.04–1.19 ATR), managed
  care / hospitals MOH / CNC / UHS (09:35→11:01), banks JPM / TFC / LPLA. The short-side "moves" were mostly the index flush;
  the money was in the reversal: the 11:00 dip-buys (GY `GEN-261027-06` +46.93R on 51 lots, Gen `GEN-261202-02` +23.69R on
  27) bought many names for small moves, so they do not show in a top-25 mover list (a limit of the capture metric on
  breadth days). The opening-drive window itself was tested in October (mh-1029-open-drive-window / mh-1030: the opening moves
  follow the day's direction and the 09:35 entry cost eats the excess) — not repeated. Tonight's tested idea takes the
  reversal side instead (IDXLOW-DIP-LONG, below).

## 0b Swing autopsy — Primary-candidates group (12-07 card, no hindsight: members published after 12-07)
swings.py → swings_out.txt, timeline_p.csv. 28 lots (5 long / 23 short), 5 of 10 members traded (Gen, Testing E, Testing F homes).
**Close −0.64R ($−5)**; trough −4.15R 11:27, peak +4.99R 13:52, −1.44R at 15:19; range 9.15R (swing threshold 2.29R).

| Leg | R | Market | Setup-day mismatch | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 11:00 → 11:27 | −6.35 | −0.85 | +0.07 | −0.69 | −4.88 |
| 11:27 → 11:42 | +3.90 | −0.23 | +1.05 | 0.00 | +3.08 |
| 12:01 → 12:48 | +8.59 | −0.29 | +2.61 | 0.00 | +6.27 |
| **13:52 → 15:32 (the day's swing, sign flip)** | **−8.53** | **−1.59** | −0.74 | −0.16 | **−6.03** |

- 5-min timeline: no lots until 10:45; 0 L / 3 S at 10:49 (beta −1.8R per +1% SPY); 5 L / 20 S at 11:19 (beta −10.3R, open
  +0.90R, realised −1.15R); 12:49 open +7.82R, total +4.39R; 13:49 5 L / 17 S, total +4.26R, beta −8.1R; realised fell −3.55
  → −6.78R on stops 14:30–15:20 while SPY ground +0.22 → +0.37% and QQQ +0.54 → +0.68%; 15:49 −0.75R; the 15:55 flatten of 12
  lots closed it at −0.64R.
- **Cause:** a short-heavy group (8 of 10 members short) entered into SPY's 11:05 low — `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short`
  (Gen) shorted 18 names 10:45–11:02 (−4.92R of the −6.35R leg) — then gave back its midday gain as the index ground up in the
  afternoon and the held shorts were stopped one by one. Both legs are mostly stock-specific (the names bounced more than their
  beta), market second.
- Top 5 names of the 13:52 → 15:32 swing: American Express `AXP` (`GEN-261022-10-EMAdChgge0p15-ORLdistge0p41-PDLdistle0p14-PM-BRoplt0p5-holdtr-short`)
  −1.78R; APA `APA` (`GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short`) −1.25R; Quest Diagnostics `DGX`
  (`GEN-261020-10-...-short`) −1.15R; O'Reilly Automotive `ORLY` (`GEN-261020-10-...-short`) −1.01R; Perimeter Solutions
  `PRM` (`GEN-261020-10-...-short`) −0.74R (together −5.94R). By setup: GEN-261020-10 −5.21R, GEN-261022-10 −2.18R,
  GEN-261020-09 (long) −1.14R.
- What turned it: SPY's 11:05 low held (QQQ 11:04, IWM 11:11) and the tape rose into the close; the recovery 11:27 → 13:52
  came from the same shorts' names falling on their own (ORLY +4.19R, DGX, WCN) and GEN-261020-09 longs (IP +1.44R, +4.51R in
  total); the 15:55 flatten of the open shorts (+6.0R open at 15:49) closed the gap from −6.70R at 15:21.
- **Swing type merged:** `swing-burst-chase` (11-06; one setup bursts the same side AFTER the index already moved hard, the lots
  stop together in the snap-back) — occurrence logged. The pile-up side is covered by the consultant's PILE-SHADOW; STOP2 guards
  cross-setup caps. **One testable lead: L24 (below).**

### L24 — index-low shorts (pre-registered, IDXLOW_PREREG.md, sha256, commit bcf6d15c76 before scoring)
Rule: lab shorts in liquid names at their own low (tod 10:30–11:30, fromOpen ≤ −0.50%, dist_lod_atr ≤ 0.15) while SPY sits at
its running low since 09:50 (≤ low + 0.05%) after falling ≥ 0.40% from its 09:50 level (A), vs the same trigger with SPY ≥ 0.15%
off its low (B). Pass bar: n_A ≥ 300 / ≥ 30 sessions, A < 0, A − B ≤ −0.05R, excess ≤ 0 in TRAIN and VALID, day t ≤ −1.35,
worst session < 50%. idxlow_bt.py → idxlow_bt_out.txt (2-year lab, production + TOD costs, locked block never read, sessions
< 12-08, **configs 2** with the long-side idea).
- A n 44,784 on 104 sessions, **avg −0.067R vs B −0.068R: excess +0.000**, day t −1.17; TRAIN −0.011 / VALID −0.084 / LATE
  +0.320; A w/o best day −0.081; A on SPY up-close days −0.594, on down-close days +0.057.
- **FAIL — falsified:** at the index low a short is a coin flip on whether the low holds (pure beta), not a worse entry than
  the same short elsewhere. Logged forward anyway, as pre-registered (fwd_l24.py; forward bar: ≥ 8 sessions, n ≥ 150, A − other
  10:30–11:30 shorts ≤ −0.10R, day t ≤ −2.0). Day 0 (in-sample): 9 non-GY A n 12 −0.025R vs other 10:30–11:30 shorts n 36
  −0.038R (no separation today either); Graveyard A n 2 −1.15R.

### Forward tallies (forward.csv; running numbers refreshed in hypotheses.jsonl by fwd_refresh.py)
- L6 counter-index: today counter n 123 **+0.575R** vs others −0.084 (opposite sign: the against-drift 11:00 dip-buys won).
  Running 20 sessions, n 8,519, avg −0.266R, t −1.42 (from −1.98).
- L15 15:30 close of short losers ≤ −2%: today −1.12R on 13 lots (4 better). Running 3 sessions, n 142, +9.03R.
- L20 losing-sector late short cover: GDX / SMH / XBI / XLB, +5.12R on 47 lots (74% better). Running 4 sessions, n 105,
  +0.108R, t 1.18 — best forward lead, still well short of its bar.
- L21 stack lots: 4 lots +0.509R vs others −0.020. Running n 90, −0.235R, t −0.50.
- L23 fade shorts ≥ +1.0 ATR above open: 9 non-GY n 10 −0.030R vs rest −0.159 (falsifying sign); GY n 1 −1.22R. Running n 32,
  −0.005R, t 0.04.
- L22 (QQQ morning low −0.17%, no turn), L1 / L2 / L3 / L19: no qualifying signals.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; all on a flat-open / 09:50-up day, so the day-type split = the long / short split)
- **Testing H**: $+22.33, 37 trades, −0.75R (avg −0.020R); peak +3.96R 13:35 → −0.75R; best `L3-gap-slope-fromopen-FD` +3.79R (6), worst `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD` −3.77R (7); long −0.25R / short −0.50R.
- **Testing G**: $+2.50, 20, −1.25R (−0.063R); never above 0 → −1.25R; best `ST7-rsi50dn-long-pm-t1s1-FD-WB1` +1.03R (1), worst `GEN-261026-08-...-OPEN-SPYup-holdtr-short` −1.81R (4); long +0.70R / short −1.95R.
- **Testing A**: $−19.42, 15, −2.15R (−0.144R); peak +2.61R 12:40 → −2.15R; best `ST7-rsi50dn-long-pm-t1s1-FD` +1.17R (1), worst `ULT-07-pm-volatile-dip-long` −2.12R (4); long −0.62R / short −1.53R.
- **Testing B**: $+9.11, 15, +0.64R (+0.043R); peak +2.43R 11:55 → +0.64R; best `GEN-261205-13-...-LUNCH-...-short` +1.51R (3), worst `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230` −1.63R (5); long −0.16R / short +0.80R.
- **Testing C**: $−37.45, 26, −1.27R (−0.049R); peak +3.66R 13:30 → −1.27R; best `MF3-open-flowsell-rsi5hi` +1.38R (2), worst `SR-R9D-inplay-sectorstrength-1130` −1.62R (2); long −0.53R / short −0.73R.
- **Testing D**: $−59.98, 18, −11.61R (−0.645R); peak +2.55R 11:55 → −11.61R; best `SR-R9F-inplay-momentum-vote` +0.04R (1), worst `GEN-261028-06-RSI5le13-...-MID-...-short` −4.32R (5); long +0.04R / short −11.64R.
- **Testing E**: $−47.38, 67, −9.05R (−0.135R); peak +2.21R 10:50 → −9.05R; best `NM-ETF-late-dip-di-long-WB4` +0.20R (2), worst `GEN-261205-03-BearDiv-...-OPEN-...-short` −2.63R (8); long −0.80R / short −8.25R.
- **Testing F**: $−52.42, 56, −6.05R (−0.108R); peak +7.85R 14:35 → −6.05R; best `CWT09-gapdn-vwaploss-g10-short-WB4` −0.03R (1), worst `NS4-pm-vwap-reclaim-oversold-short-FD` −3.40R (3); long −0.74R / short −5.31R.
- **Gen**: $+225.18, 84, +26.92R (+0.320R); peak +31.31R 15:45 → +26.92R; best `GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long` +23.69R (27), worst `GEN-261020-10-...-short` −2.13R (18); long +31.35R / short −4.44R.
- **Graveyard**: $+220.24, 109, +47.97R (+0.440R); peak +57.24R 15:45 → +47.97R; best `GEN-261027-06-ORBfailUp-BarsSinceLODle5-MID-BRoplt0p35-holdtr-long` +46.93R (51), worst `GEN-261029-03-...-PM-QQQup-hold-long` −2.33R (9); long +51.72R / short −3.76R.
- 9 non-Graveyard: 338 trades −4.57R; longs +28.99R (119) / shorts −33.56R (219). Realized R matches the nightly loop in all 10.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +4 rows)
- Candidates 28 lots: MFE avg +0.96 / MAE −0.65; 9 reached +1R MFE and closed +0.89 vs MFE +2.00 (give-back ~1.1R); 3 never
  reached +0.25R (−2.73R). Exits: stops 12 −7.86R, flattens 15 +6.14R, target 1 +1.08R. GEN-261020-10: 3 of 18 reached +1R
  (closed +0.90 vs MFE +2.93), stops 6 −6.80R; GEN-261020-09 5 longs +4.23R, all reached +1R.
- 11:00 dip-buys: GY GEN-261027-06 51 lots, 37 reached +1R, flattens 47 +47.49R; Gen GEN-261202-02 27 lots, 21 reached +1R,
  flattens 19 +21.86R. On 12-07 the same two lost −15.45R / −7.88R: a flip-day bet, not a stable edge yet.
- Stacking (9 non-GY, same symbol and side, overlapping, other setup/account): 133 lots −5.29R (avg −0.040 vs all −0.014);
  worst CME short 4 lots −4.68R, HSBC short 6 −3.92R, CLX short 3 −3.58R. No leveraged / inverse pairs of note.
- Patterns: burst_at_index_low (GEN-261020-10), afternoon_grind_giveback (group), dip_buy_flip_day (GY / Gen dip-buys),
  cross_account_stack.

## 2–4 New idea tested (COVERAGE, recovery days; mechanism = late-morning index flush): IDXLOW-DIP-LONG — FAIL
Same pre-registration and run as L24 (long side of the same Q bars; control = same trigger off the low). Bar = BAR90 (configs 2,
t ≥ 1.35, months ≥ 54%, up AND down closes > 0, TRAIN / VALID > 0, excess over control > 0 in TRAIN and VALID).
- n 44,784 on 104 sessions, **avg −0.069R, day t −0.20**, w/o best day −0.080, w/o top 2 days −0.090, best-day share 5%,
  positive months 11/23 (48%).
- SPY up-close +0.460 / down-close −0.194 — a bet on the low holding (beta). TRAIN −0.058 / VALID +0.002 / LATE −0.326; excess
  over the control +0.022 / +0.089 / −0.306.
- Verdict: FAIL on every bar; the 11:00 dip-buy's 12-08 win is the day's direction, not a repeatable index-state edge (same
  lesson as L14 / L9 / bdi1021). Backlog `bdi-1208-idxlow-dip-long` (parked, configs 2). Finalists 2, configs 2. No forward
  shadow, no arena suggestion. Queue order unchanged (guarded / owner items ahead; mech-gapup-movehunt waits for a gap-up day).

## 5 Decision
None needed.

Housekeeping note: `tests/test_od1118.py::test_assignments_tag_archived_and_shadow_lane` fails on the branch head before and
after this commit (not touched here).
