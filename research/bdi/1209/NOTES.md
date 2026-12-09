# BDI 2026-12-09 (Wednesday, full session; lean run)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H, 2.5R × setups
backstop, per-setup stop counts open R; Gen −20R, Graveyard −120R); burst brake 30 / 10 min; **ROT-B5 from 12-09** (4 Workbench
copies moved to the Graveyard: RW1-FD-WB3 from D, NM-ETF-WB4 and RW7-FD-WB3 from E, MF2-FD-WB3 from H). All R after costs
(journal pnl_adj / $ risk, LR8 basis), live run 1, 10 journals pulled ~22:20 ET (816 lots = nightly count; realized R per
account matches the nightly in all 10). Day type (09:50 SPY tag): **flat-open / 09:50 up**; 1-min SIP vs SPY's 09:30 open:
gap −0.30%, +0.56% at 09:50, high +0.71% 10:09, slide to −0.25% at 14:00, low −0.94% at 15:21, +0.15% at 15:55, +0.34% at 16:00
(QQQ low −0.65% 15:21, close +1.11%; IWM low −0.73% 14:35). Scripts = copies of research/bdi/1208 (date / inputs only) unless
noted; scratch inputs removed after the run.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
Same method as 12-04..12-08 (1-min SIP, decision every 5 min 09:35–15:00, extreme within 90 min, ATR14, ADV ≥ $95M, top 25 per side).
- **Capture ALL 7/50 = 14% (+1.92R); TRADABLE 7/43 = 16% (+1.92R)** vs 12-08 2% / 2% (+0.76R).
- Wins: Testing H `CWT05-flush-m05-v5-long` caught the late gold rebound in GLD / IAU / GLDM (+1.22R, 14:25→15:54, 1.3 ATR);
  Roivant `ROIV` short (Testing A + GY `GEN-261023-03`, +0.68R), T-Mobile `TMUS` short (GY +0.39R), Sysco `SYY` short (A +0.33R);
  GDXJ long caught by G `NM-HL-T75-pm-long` +0.49R but D's `ULT-HV2-shock-snap-etf-long-K` −1.19R (net −0.70R).
- Misses: no setup signalled 23, blackout 7 (earnings: CHWY ×2, CASY, GME ×2, AVAV, ULTA), traded outside the move 7, wrong side
  only 6; wrong-side lots in move windows 5, −4.78R. Biggest: Equifax `EFX` short 2.30 ATR (11:05→12:31, no setup), Viking
  `VKTX` long 2.25 ATR (12:30→13:55, no setup), Rollins `ROL` short 2.19 ATR (10:05→11:09) then long 1.23 ATR.
- Pattern: **14 of the 25 top long moves decided 14:25–14:55 and peaked 15:47–15:54** in names already down 0.7–3.8% from
  their open — the gold complex (GLD / IAU / GLDM / SGOL / IAUM / PHYS / GDXJ / GDXU / AGI, one bet), utilities AEP / CNP,
  DHI, QXO, SBAC, COMP — the late-day turn off SPY's afternoon lows. Precursor tested tonight as PMTURN-LAGGARD-LONG (below):
  FAIL — on the 2-year lab the same state is a beta bet on the turn holding.

## 0b Swing autopsy — Primary-candidates group (12-08 card, no hindsight: members published 12-08 17:24 ET)
swings.py → swings_out.txt, timeline_p.csv. 8 lots, all short, 2 of 10 members traded (Testing B, Testing F).
**Close +1.42R ($+11)**; trough 0.00R (no lots before 10:00), peak +6.14R 14:17; range 6.14R (swing threshold 1.53R).

| Leg | R | Market | Setup-day mismatch | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 14:17 (build) | +6.14 | +3.62 | +0.47 | +0.36 | +1.69 |
| **14:17 → 14:55 (give-back 1)** | **−4.03** | **−2.23** | −0.49 | 0.00 | −1.31 |
| 14:55 → 15:27 | +2.58 | +2.62 | −0.02 | 0.00 | −0.02 |
| **15:27 → 15:59 (give-back 2)** | **−3.27** | **−2.65** | +0.12 | 0.00 | −0.74 |

- Timeline: `NM-RWN3-ns3-spyup-early-short` (B) one DNTH short, target +1.12R by 11:21; `GEN-261026-03-…-LUNCH-…-short` (F)
  7 shorts from lunch (HSY, EL, TMO, DLTR, GTLB, ZM, …), +5.02R open at 14:17 as SPY slid to −0.83%; net beta −4.4R per +1%
  SPY at 14:17, −3.0R at 15:27.
- **Cause:** a short-only book riding the index — the two give-back legs are 67% market (−4.88R of −7.30R): SPY's bounce off
  the 14:35 dip, then its ~1.1% rip off the 15:21 low into the close; 2 late stops (15:42–15:53, −2.19R) were in that rip.
  Top 5 names of the two legs: TMO −2.55R, EL −1.24R, DLTR −1.54R, GTLB −1.07R, ZM −1.00R (all GEN-261026-03).
- What turned it: the index (no stock news); the 15:55 flatten of the 2 remaining lots kept +1.37R.
- **Swing type merged:** end-of-day short-covering reversal (lineage swing1118-L15 / swing1130-L20, same mechanism) — occurrence
  logged in their forward rows; **no new lead** (both already shadow-forward; a third copy would repeat them). The pre-registered
  2-year backtest of the night is the long side of the same turn (PMTURN, below).

### Forward tallies (forward.csv; running numbers refreshed in hypotheses.jsonl by fwd_refresh.py)
- **L20 losing-sector late short cover:** KRE / XLC / XLP, **+5.97R on 24 lots (75% better)**; Testing H −0.31R. Running 5
  sessions, n 129, **+0.134R, t 1.82** (from +0.108 / 1.18) — best forward lead; bar = 20 sessions, day-t ≥ 1.5, positive w/o best.
- L15 15:30 close of short losers ≤ −2%: **+10.85R on 18 lots (16 better)**, Testing H 0 lots — the 15:21-low rip. Pooled tally kept
  in its own dict (11-20 −64.81R still dominates); needs ≥ 10 sessions.
- L6 counter-index: counter n 365 +0.393R vs others −0.267 (opposite sign again). Running 21 sessions, n 8,884, −0.239R, t −1.13.
- L3 up-morning delay (qualifying day): after-cut n 32 +0.173 vs before n 37 +0.679 (against the rule). Running 6 sessions, −0.296R, t −1.26.
- L21 stack lots: 3 lots −0.004R vs others +0.058 (9 non-GY). Running n 93, −0.227R, t −0.52.
- L22 (QQQ morning low +0.67%, no turn), L23 (0 blocked shorts), L24 (SPY never in the late-morning low state), L19, L1, L2: no signals.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; one day type, so the day-type split = the long / short split)
- **Testing H**: $−10.57 (journal; Alpaca day $0.00), 60 trades, +9.08R (avg +0.151R); peak +15.68R 15:20 → +9.08R; best `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD` +5.98R (7), worst `ULT-05-withgap-cont-long` −1.45R (8); long −0.64R / short +9.72R.
- **Testing G**: $+15.76, 22, −1.33R (−0.060R); peak +0.51R 10:50 → −1.33R; best `ULT-HV1-etf-late-pop-fade-short-X` +2.64R (9), worst `GEN-261020-08-…-OPEN-QQQup-t05s05-long` −1.80R (5); long −2.79R / short +1.46R.
- **Testing A**: $+96.11, 58, +15.74R (+0.271R); peak +24.48R 15:25 → +15.74R; best `RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230` +5.69R (9), worst `GEN-261026-01-UpWick…-AM-…-short` −1.06R (6); long +5.56R / short +10.17R.
- **Testing B**: $−1.24, 47, −4.39R (−0.093R); peak +3.56R 10:35 → −4.39R; best `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230` +6.50R (8), worst `GEN-261029-01-ORBfailUp-…-hold-long-WB1` −15.25R (22); long −13.11R / short +8.72R.
- **Testing C**: $+110.06, 51, +15.34R (+0.301R); peak +25.40R 15:20 → +15.34R; best `RW6-ns2-up3-short-FD` +11.83R (23), worst `RW3-gapdn-rsi5pop-flowsell-short-FD-WB4` −1.23R (5); long −0.43R / short +15.77R.
- **Testing D**: $−185.79, 58, −19.29R (−0.333R); peak +2.00R 10:25 → −19.29R; best `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4` +6.49R (13), worst `CWT14-failbrk-orl-p10-long-WB5` −14.67R (24); long −23.45R / short +4.17R.
- **Testing E**: $+20.46, 37, +2.84R (+0.077R); peak +10.27R 14:55 → +2.84R; best `GEN-261205-16-VWAPxDn-…-LATE-…-long` +3.89R (18), worst `GEN-261205-23-RSI5ge88-…-PM-…-short` −2.28R (2); long +5.04R / short −2.20R.
- **Testing F**: $+226.84, 94, +39.54R (+0.421R); peak +53.48R 15:20 → +39.54R; best `RW7-gapdn-bounce-early-short-FD` +30.65R (58), worst `NS4-pm-vwap-reclaim-oversold-short-FD` −1.08R (2); long +0.80R / short +38.74R.
- **Gen**: $−199.90, 55, −29.82R (−0.542R); peak +0.99R 10:00 → −29.82R (−20R halt 13:18); best `GEN-261021-09-…-AM-…-long` −0.15R (2), worst `GEN-261021-02-…-OPEN-SPYgt0p5-t1s1-long` −9.56R (15); all long.
- **Graveyard**: $+206.08, 334, −4.71R (−0.014R); peak +21.64R 15:20 → −4.71R; best `GEN-261026-02-VolRatioge2-…-LATE-…-long` +25.46R (34), worst `GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long` −85.94R (76); long −39.67R / short +34.96R.
- 9 non-Graveyard: 482 trades +27.70R; longs −58.84R (210) / shorts +86.55R (272). Every account peaked 15:20–15:25 or earlier
  and gave back into the close rip (short-heavy books).

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +4 rows)
- Candidates 8 lots: MFE avg +1.21 / MAE −0.56; 5 reached +1R MFE and closed +0.78 vs MFE +1.52; none failed to reach +0.25R.
  Exits: stops 5 −1.06R, flattens 2 +1.37R, target 1 +1.12R.
- Pile-up: GY `GEN-261029-01` 76 longs −85.94R (45 never reached +0.25R = −66.92R; stops 66 −96.97R) + B's -WB1 22 −15.25R;
  D `CWT14-failbrk-orl-p10-long-WB5` 24 longs −14.67R (0 reached +1R). Winners: F `RW7-gapdn-bounce-early-short-FD` 58 lots,
  30 reached +1R, 44 targets +40.62R; GY `GEN-261026-02` 34 late longs +25.46R (30 targets).
- Stacking (9 non-GY, same underlying + side, overlapping, other setup/account): 163 lots +47.61R (avg +0.292 vs all +0.057)
  — stacks were the gap-down short families today; worst RL short 3 −3.70R, HPE long 3 −3.18R, KLAC short 3 −3.12R.
- Patterns: afternoon_turn_giveback_beta (group), burst_into_index_rollover (GEN-261029-01 + WB1), winner_with_drift_shorts
  (gap-down families), missed_pm_turn_laggards (Move Hunt).

## 2–4 New idea tested (CAPTURE; mechanism = EOD short covering after an afternoon index low): PMTURN-LAGGARD-LONG — FAIL
Pre-registered (PMTURN_PREREG.md + sha256, commit 6830fbc169 before scoring); pmturn_bt.py → pmturn_bt_out.txt. 2-year lab
frames, production + TOD costs, locked block never read, sessions < 12-09, **configs 1** (lineage N 5 → BAR90 t ≥ 1.61).
Prior results cited: wi-eod-reversal (parked), L15 (FAIL 11-18), L20 (FAIL 11-30; GDX −106.6R), IDXLOW-DIP-LONG (FAIL 12-08).
- n 5,413 on 27 sessions, **avg −0.135R, day t −1.35**, w/o best day −0.182, w/o top-2 days −0.219, best-day share 26%,
  positive months 5/14 (36%).
- SPY up-close +0.554 (n 85) / down-close −0.146 (n 5,328) — a beta bet on the turn holding; most afternoon "turns" fail.
  TRAIN −0.127 / VALID +0.009 / LATE −0.312; excess over the no-turn control −0.054 / +0.061 / −0.298 (control −0.056).
- Verdict: FAIL on every gate; today's late rebound was the day's direction, not a repeatable index-state edge (the same lesson
  as IDXLOW-DIP-LONG one session earlier, now in the afternoon). Backlog `bdi-1209-pmturn-laggard-long` (parked, configs 1).
  Finalists 1, configs 1. No forward shadow, no arena suggestion. Two index-state dip/turn longs have now failed on consecutive
  nights; the next CAPTURE idea should be stock-level (not another index-state turn).

## 5 Decision
None needed. (Nothing passed; no gates / filters on proven setups proposed — deep-dive Part 2 waits on the owner.)
