Educational only — not financial advice.

# Deep dive: why did the leading setups from 1-3 weeks ago decline? (2026-12-09)

## Plain-English summary (for the owner)

1. **Nothing man-made broke them.** Rules, glitches, fills, costs and the data were checked one by one and re-checked by skeptics. Together they move the result by about 5-15% of the drop, and the rules in NOW mostly *saved* R.
2. **The "great numbers" were mostly one day.** On 11-20 (SPY -3.3% after 09:50) the card leaders made +201R of their +222R THEN total (90.5%). Without that day they made +0.009R per trade in THEN, about break-even.
3. **They were picked with hindsight.** Setups entered the top 20 right after their lucky days and then fell back to the pool average (+0.171R per trade before entry, -0.172 after). Setups picked the night before, with no hindsight, actually did *better* in NOW than in THEN.
4. **One setup is most of the NOW loss.** RW7-gapdn-bounce-early-short-FD is -45.2R of the card group's -59.8R NOW loss. A replay of the same sessions shows it is the signal and the market (quiet, directionless tape), not execution or rules. Within its own swing (p 0.46).
5. **Small real defects were found and are listed for fixing** (paper target non-fills, poll gaps on minute-cadence setups, a truncated 12-02 data file used by replays, an exit-label bug). None of them explains the decline.

## Question and scope

**Question (owner, 2026-12-09):** why have the leading setups from 1-3 weeks ago lost efficiency / avg R / profitability compared to now? Rule out every non-natural cause: new rules, operational glitches, new conditions, data and accounting artefacts.

**Scope:** every setup that was in a top 20 at any point from 2026-11-11 to 2026-12-09 = **58 setups** (the "union"):
- **Card union, 32 setups:** the Primary-candidates card rule (C20 rank, >= 20 lots, avg R w/o best day > 0, not Graveyard-origin), rebuilt each night from lots dated before that night. Validated 10/10 against the recorded membership_log on 12-08 and 12-09. The card never had 20 eligible setups (5-16 per night), so its "top 20" is every eligible setup.
- **Board union, 55 setups:** the C20 board order without the w/o-best-day filter (fills 20 every night). 3 setups are card-only.
- C20 only existed live from 12-01; earlier nights are reconstructions with today's code and today's Graveyard-origin flags.

**Windows:** THEN = 11-11..11-27 (12 sessions). NOW = 11-30..12-08 (7 sessions). 12-09 is a partial session and is excluded (card union 12-09 partial: 30 trades, +16.1R).

**Basis:** Live = journal run 1 (paper accounts), R after costs on the one LR8 basis (`mcf.costs.cost_r_lr8` via `with_cost_r`), identical signals counted once across accounts (as `c20.read_journals`). Rebuilt per-setup n and total R match docs/live/c20.json on 58/58 setups. Shadow and Session replay numbers are labelled where used and never mixed with Live. What-if numbers use the corrected what-if (`mcf.report.c3score.whatif_corrected`), never raw sums. The locked block 2024-11-01..2025-02-28 was not touched.

### Group THEN vs NOW (Live, LR8)

| Group | Window | Trades | Total R | Avg R | Avg R w/o best day | Avg R w/o top 2 days | Day t | Green days | Best-day share |
|---|---|---|---|---|---|---|---|---|---|
| Card union (32) | THEN | 2,608 | +222.2 | +0.085 | +0.009 | -0.025 | +0.23 | 58% | 90.5% (11-20, +201.2R) |
| Card union (32) | NOW | 955 | -59.8 | -0.063 | -0.082 | -0.100 | -2.18 | 29% | n/a (total < 0) |
| All 58 | THEN | 4,626 | -38.5 | -0.008 | | | | | |
| All 58 | NOW | 1,790 | -27.6 | -0.015 | | | | | |
| Card top 20 picked the night before (no hindsight) | THEN | 764 | -153.3 | -0.201 | | | -2.13 | | |
| Card top 20 picked the night before (no hindsight) | NOW | 404 | -18.6 | -0.046 | | | +0.34 | | |
| Board top 20 picked the night before | THEN | 1,878 | -214.2 | -0.114 | | | | | |
| Board top 20 picked the night before | NOW | 599 | +1.9 | +0.003 | | | | | |

The no-hindsight rows are themselves reconstructions (44 of 45 nights rebuilt with today's code), so treat them as indicative.

**Measurement basis matters for the size of the "decline":**
- All lots: THEN-minus-NOW gap 282.0R. On the board's own C20 basis (first 20 lots per setup-day): card union THEN 1,729 lots +38.6R (+0.022; -0.038 without 11-20) vs NOW 830 lots -49.9R (-0.060). Gap 88.5R. Lots beyond the 20th per setup-day carried +183.6R in THEN, mostly 11-20 pile-ups.
- Same-bet stacking (parent + Workbench/twin copies on the same symbol-day-side in different accounts): card NOW is -59.8R at lot level but -24.1R at symbol-day-side cluster level; THEN barely changes (+222.2 vs +219.7R). So the lot-level NOW loss is roughly doubled by stacking of the RW3/RW5/RW7/L3 families. Each setup's own record is unaffected.

### Per-setup table (all 58, Live LR8)

Sorted by card peak rank, then board peak rank. "Best-day share" is the best session's share of the window's total R, shown only when the total is positive; a share above 100% means the rest of the window lost money. Day t = t of the per-session mean R (0 when the window has <= 2 sessions; "-" for w/o-best when there is 1 session). Includes each setup's Graveyard lots. Full table with green %, pre-11-11 record and Graveyard flag: `tables/union_then_now.csv`.

| Setup | Card / board peak | THEN n | THEN R | THEN avg | w/o best | w/o top 2 | day t | best-day share | NOW n | NOW R | NOW avg | w/o best | w/o top 2 | day t | best-day share | Account now |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short | 1 / 1 | 91 | +4.6 | +0.050 | -0.252 | -0.275 | +0.68 | 519% | 10 | +13.9 | +1.391 | - | - | +0.00 | n/a | Gen |
| GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short | 1 / 1 | 29 | +26.9 | +0.927 | +0.429 | +0.051 | +0.78 | 57% | 1 | -1.2 | -1.173 | - | - | +0.00 | n/a | E |
| GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short | 1 / 1 | 6 | +1.3 | +0.211 | -1.058 | - | +0.00 | 267% | 10 | +3.0 | +0.301 | -0.014 | - | +0.00 | 104% | F |
| GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short | 1 / 2 | 73 | -23.1 | -0.317 | -0.536 | -0.611 | -0.12 | n/a | 16 | -0.6 | -0.041 | -0.271 | - | +0.00 | n/a | GY |
| RW3-gapdn-rsi5pop-flowsell-short-FD | 1 / 2 | 102 | -11.8 | -0.116 | -0.194 | -0.276 | -0.82 | n/a | 55 | -3.4 | -0.063 | -0.154 | -0.191 | -1.17 | n/a | H |
| GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | 2 / 1 | 186 | +76.4 | +0.411 | +0.035 | -0.315 | +0.52 | 95% | 35 | +3.6 | +0.103 | -0.021 | -0.048 | +0.93 | 117% | Gen |
| GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short | 2 / 2 | 100 | +41.6 | +0.416 | +0.328 | +0.272 | +1.97 | 34% | 37 | +12.6 | +0.342 | -0.118 | - | +0.00 | 117% | Gen |
| L3-gap-slope-fromopen-FD | 2 / 2 | 175 | -8.1 | -0.046 | -0.318 | -0.603 | -1.69 | n/a | 103 | -16.0 | -0.155 | -0.213 | -0.271 | -0.70 | n/a | H |
| NM-ETF-late-dip-di-long | 3 / 3 | 35 | -8.1 | -0.230 | -0.381 | -0.472 | +0.20 | n/a | 5 | -0.6 | -0.128 | -0.219 | -0.530 | -0.28 | n/a | H |
| GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short | 3 / 4 | 173 | +103.8 | +0.600 | +0.100 | +0.091 | +1.31 | 91% | 31 | -6.5 | -0.211 | -0.497 | - | +0.00 | n/a | A |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | 3 / 4 | 83 | -7.8 | -0.094 | -0.155 | -0.226 | -0.04 | n/a | 54 | -10.7 | -0.199 | -0.384 | -0.430 | -2.18 | n/a | H |
| GEN-261021-01-BearDiv-RVolDayle0p47-BarsSinceHODle0-LAM-SPYltm0p25-t1s1-short | 3 / 5 | 27 | +8.6 | +0.318 | +0.318 | +0.119 | -0.05 | 52% | 13 | +3.5 | +0.273 | -0.372 | -1.087 | -0.46 | 131% | E |
| CWT09-gapdn-vwaploss-g10-short | 4 / 4 | 14 | -4.1 | -0.291 | -0.380 | -0.447 | -1.22 | n/a | 13 | +4.5 | +0.350 | -0.327 | -0.620 | +0.22 | 150% | G |
| GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | 4 / 5 | 28 | +5.1 | +0.182 | +0.021 | -0.156 | +1.29 | 94% | 19 | -9.3 | -0.487 | -0.635 | -0.563 | -2.99 | n/a | E |
| GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | 4 / 6 | 17 | -2.3 | -0.134 | -0.499 | -0.687 | +0.05 | n/a | 13 | +4.9 | +0.379 | - | - | +0.00 | n/a | Gen |
| GEN-261027-07-RSI14le35-FromOpenge2-AM-BRvwlt0p5-t1s1-short | 5 / 6 | 52 | -26.1 | -0.502 | -0.607 | -0.686 | -0.57 | n/a | 19 | -4.9 | -0.260 | -0.320 | -0.501 | -0.50 | n/a | GY |
| GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | 5 / 7 | 31 | -3.2 | -0.103 | -0.547 | - | +0.00 | n/a | 14 | +3.9 | +0.278 | +0.010 | - | +0.00 | 98% | Gen |
| NM-RWN3-ns3-spyup-early-short | 5 / 7 | 12 | +3.2 | +0.269 | +0.280 | -0.248 | +0.90 | 83% | 2 | -0.0 | -0.021 | - | - | +0.00 | n/a | B |
| NM-RWR4-ns2-up3-qqqup-slopedn-short | 5 / 7 | 29 | +6.7 | +0.232 | +0.312 | +0.211 | +4.42 | 77% | 6 | +4.4 | +0.730 | +0.447 | +0.232 | +3.13 | 80% | E |
| ST7-rsi50dn-long-pm-t1s1-FD | 5 / 8 | 29 | -7.4 | -0.254 | -0.298 | -0.344 | -0.45 | n/a | 8 | -4.1 | -0.518 | -0.759 | -1.002 | -0.43 | n/a | A |
| GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short | 6 / 9 | 247 | +39.5 | +0.160 | +0.085 | +0.052 | +2.34 | 56% | 46 | +5.6 | +0.121 | +0.107 | - | +0.00 | 50% | G |
| RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | 7 / 9 | 44 | -3.4 | -0.078 | -0.165 | -0.275 | -0.56 | n/a | 45 | -7.4 | -0.164 | -0.192 | -0.234 | -2.02 | n/a | C |
| ST5-pdbrkup-short-mid-t05s1-FD | 7 / 10 | 44 | -10.1 | -0.230 | -0.478 | -0.571 | -0.79 | n/a | 1 | +0.6 | +0.559 | - | - | +0.00 | n/a | C |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 | 8 / 12 | 26 | +4.6 | +0.179 | +0.064 | -0.088 | +0.99 | 70% | 31 | -10.0 | -0.324 | -0.378 | -0.412 | -2.72 | n/a | D |
| CWT14-failbrk-orl-p10-long-WB5 | 9 / 14 | 148 | +11.2 | +0.076 | +0.035 | -0.010 | -0.63 | 76% | 157 | -1.1 | -0.007 | -0.082 | -0.169 | -0.31 | n/a | D |
| GEN-261022-10-EMAdChgge0p15-ORLdistge0p41-PDLdistle0p14-PM-BRoplt0p5-holdtr-short | 10 / 14 | 15 | -1.1 | -0.072 | -0.130 | -0.179 | -0.28 | n/a | 18 | +6.8 | +0.378 | +0.299 | -0.774 | +0.28 | 69% | F |
| GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short | 10 / 16 | 65 | +6.7 | +0.103 | +0.042 | -0.009 | +1.20 | 67% | 15 | -0.6 | -0.042 | -0.183 | - | +0.00 | n/a | H |
| RW7-gapdn-bounce-early-short-FD | 11 / 14 | 556 | -22.1 | -0.040 | -0.124 | -0.172 | -0.70 | n/a | 129 | -45.2 | -0.350 | -0.428 | -0.446 | -2.37 | n/a | F |
| GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | 11 / 20 | 22 | +3.2 | +0.144 | +0.084 | +0.004 | +2.23 | 50% | 8 | -2.5 | -0.313 | -0.251 | - | +0.00 | n/a | E |
| GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short | 11 / - | 72 | +9.1 | +0.127 | +0.019 | -0.231 | +0.30 | 90% | 37 | -1.9 | -0.051 | - | - | +0.00 | n/a | E |
| ST3-rsi5up-short-pm-t1s1-FD | 11 / - | 32 | +2.3 | +0.073 | -0.000 | -0.045 | +0.88 | 100% | 3 | +0.1 | +0.028 | -0.428 | - | +0.00 | 604% | H |
| NM-RWN5-ns3-mon-weakrs-short | 12 / - | 45 | +6.1 | +0.135 | +0.989 | - | +0.00 | 84% | 1 | -1.0 | -1.035 | - | - | +0.00 | n/a | D |
| GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | - / 2 | 126 | +68.1 | +0.540 | -0.292 | -0.353 | +0.80 | 133% | 43 | -7.0 | -0.162 | -0.285 | -0.243 | -1.15 | n/a | G |
| ULT-05-withgap-cont-short | - / 2 | 109 | -13.9 | -0.127 | -0.292 | -0.465 | -0.12 | n/a | 99 | -10.9 | -0.110 | -0.112 | -0.117 | -2.21 | n/a | E |
| NM-RWN4-ns2-spyup05-notfri-short | - / 5 | 32 | +9.4 | +0.295 | - | - | +0.00 | n/a | 15 | -0.1 | -0.003 | - | - | +0.00 | n/a | D |
| GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | - / 7 | 39 | -14.9 | -0.383 | -0.447 | -0.468 | -1.71 | n/a | 15 | -2.4 | -0.162 | -0.325 | -1.010 | -1.19 | n/a | GY |
| GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | - / 8 | 190 | -73.5 | -0.387 | -0.641 | -0.800 | -0.78 | n/a | 26 | -1.6 | -0.060 | -0.116 | -0.175 | -0.47 | n/a | GY |
| GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short | - / 10 | 16 | -11.1 | -0.694 | -0.868 | -0.729 | -3.79 | n/a | 9 | -4.9 | -0.547 | -0.888 | - | +0.00 | n/a | F |
| GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short | - / 10 | 30 | +11.6 | +0.387 | +0.001 | -0.111 | +1.06 | 100% | 13 | -4.4 | -0.338 | -0.492 | -0.419 | -1.67 | n/a | G |
| GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | - / 10 | 16 | +4.0 | +0.252 | -0.678 | - | +0.00 | 234% | 9 | +6.0 | +0.669 | +0.752 | - | +0.00 | 50% | H |
| NM-MF3-qqqdn-gapdn-FD | - / 10 | 52 | -1.4 | -0.028 | -0.149 | -0.260 | -0.92 | n/a | 11 | +0.1 | +0.011 | -0.058 | -0.479 | +0.26 | 592% | A |
| GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short | - / 11 | 87 | +10.1 | +0.116 | +0.070 | +0.016 | +0.74 | 46% | 84 | -2.1 | -0.025 | -0.073 | -0.193 | -0.64 | n/a | F |
| GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short | - / 11 | 49 | -1.3 | -0.027 | -0.208 | -0.267 | +0.03 | n/a | 28 | +1.6 | +0.057 | -0.035 | - | +0.00 | 122% | C |
| GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | - / 12 | 61 | -27.4 | -0.449 | -0.513 | -0.542 | -1.95 | n/a | 18 | -7.2 | -0.402 | -0.337 | - | +0.00 | n/a | GY |
| GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | - / 12 | 0 | - | - | - | - | - | n/a | 43 | +15.8 | +0.368 | -0.493 | - | +0.00 | 150% | Gen |
| GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | - / 13 | 0 | - | - | - | - | - | n/a | 20 | +4.0 | +0.201 | - | - | +0.00 | n/a | Gen |
| NM-RWN5-ns3-mon-weakrs-short-WB3 | - / 13 | 32 | +11.3 | +0.352 | - | - | +0.00 | n/a | 1 | -1.0 | -1.035 | - | - | +0.00 | n/a | G |
| MF4-h40-open-flowsell | - / 15 | 82 | -4.9 | -0.060 | -0.209 | -0.243 | -1.68 | n/a | 23 | -4.3 | -0.186 | -0.270 | -0.492 | -1.62 | n/a | GY |
| ULT-05-withgap-cont-long | - / 15 | 467 | -11.7 | -0.025 | -0.056 | -0.065 | +0.88 | n/a | 122 | +0.7 | +0.006 | -0.067 | -0.076 | +0.48 | 979% | H |
| NS1-rsidip-rsi5pop-long | - / 16 | 8 | -3.5 | -0.435 | -0.550 | -0.664 | -0.66 | n/a | 13 | +4.4 | +0.339 | +0.241 | +0.151 | +2.70 | 56% | G |
| GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | - / 17 | 223 | -9.6 | -0.043 | -0.482 | -0.641 | -0.16 | n/a | 122 | +33.0 | +0.271 | +0.189 | +0.009 | +0.85 | 50% | GY |
| GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | - / 17 | 30 | -8.5 | -0.284 | - | - | +0.00 | n/a | 30 | +10.6 | +0.354 | - | - | +0.00 | n/a | Gen |
| GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | - / 18 | 64 | -45.2 | -0.707 | -0.772 | -0.786 | -1.74 | n/a | 15 | -6.4 | -0.429 | -0.450 | - | +0.00 | n/a | GY |
| L3-gap-slope-rsi5hi-FD-WB4 | - / 18 | 223 | -130.2 | -0.584 | -0.698 | -0.706 | -1.39 | n/a | 43 | +8.1 | +0.187 | -0.223 | -0.307 | +0.69 | 144% | B |
| NS4-pm-vwap-reclaim-oversold-short-FD | - / 18 | 24 | -5.1 | -0.211 | -0.243 | -0.284 | -0.69 | n/a | 15 | -0.0 | -0.002 | -0.147 | -0.270 | +0.41 | n/a | F |
| GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | - / 19 | 18 | -3.4 | -0.191 | -0.261 | -0.287 | -1.19 | n/a | 8 | +1.2 | +0.144 | -0.104 | - | +0.00 | 145% | A |
| NS5-sma50-flush-oversold-long | - / 19 | 29 | -6.3 | -0.216 | -0.322 | -0.361 | -0.54 | n/a | 6 | -0.9 | -0.147 | -0.263 | -0.320 | -0.32 | n/a | G |
| orb20_a | - / 20 | 11 | -3.1 | -0.284 | -0.419 | -0.504 | -1.78 | n/a | 4 | -0.1 | -0.022 | -0.298 | -1.076 | -0.11 | n/a | G |

## Decomposition of the THEN -> NOW change (card union, 32 setups, Live LR8)

Total change: avg R +0.085 -> -0.063 = **-0.148R per trade** (about -141R on NOW's 955 trades; THEN-minus-NOW gap 282R in totals). Only findings that survived the skeptic re-checks are counted. The pieces overlap (the market-direction and selection pieces describe the same 11-20 day from two sides), so they are given as ranges and are not meant to add up exactly.

| Component | Effect on card union THEN -> NOW | Natural? | Status | Evidence |
|---|---|---|---|---|
| **One big day + selection (11-20 concentration, hindsight top-20 entry, regression to the mean)** | -0.076R/trade of the -0.148 (THEN +0.085 -> +0.009 without 11-20). Post-entry avg -0.172 vs pre-entry +0.171; vs the same-date pool (-0.107) the leaders were -0.065/trade worse after entry (day t -1.21). Permutation null (no rules/glitches/regime) expects a drop of 0.144; actual 0.144 (50th percentile) - but the test has low power (would miss ~0.2R/trade). | Yes | Upheld (wording "beyond doubt" refuted) | tables/stats_per_setup.csv, stats_sim_summary.csv, stats_entry_C20.csv, stats_oot_slopes.csv |
| **Market conditions (direction after 09:50, quiet tape)** | Real mechanism: card R tracks SPY's after-09:50 direction, +0.24R per 1% (PRE-only fit, day t 4.9). Card book is ~85% short lots. Share of the drop it "explains" ranges from ~0% (leave out 11-19/11-20) to ~200% (trade-window SPY move) depending on specification, so no single share is claimed. Mostly the same fact as the 11-20 row above (do not add). Quiet NOW tape: SPY day range 1.98% -> 0.97%, 5/7 NOW sessions < 1% range vs 0/12 THEN; card target exits 28% -> 15.5% (RW family), MFE 0.50 -> 0.33R. | Yes | Upheld as a contributor; "explains essentially all" refuted | tables/conditions_persetup.csv, conditions_decomp.csv |
| **Rule / config effects** | Rulebook-equalised drop -0.137 to -0.142 vs -0.148 actual -> rules explain about -0.006 to -0.011R/trade (4-7%). Blocking rules *added* R in NOW: +9.8R (key3, live lot cap) to +47.9R (key2). THEN was more rule-assisted (+215.9R at key3, mostly the 11-25 Testing H -20R halt and RW7 cap/split-tape blocks) and rule-enabled pile-ups (cap raises REPV 11-12 / TSZ1 11-17: 390 lots +61.7R, 28% of THEN R). | No (man-made) | Upheld; small | tables/rules_then_under_now_persetup.csv, rules_persetup_final.csv, gap0_rule_effect_per_setup.csv, gap0_whatif_key_grid.csv |
| **Execution / costs / crowding** | Within-setup cost + entry slip + stop slip slightly worse NOW: about -7.3R (22 card setups) to -11R (19 declining union setups) = -0.008 to -0.011R/trade (<10%). Pooled "execution better" was a setup-mix effect. Cost per trade 0.034 -> 0.030R. Cross-account same-bet stacking changes the lot-level total (see basis note) but not each setup's fills. | Mostly natural | Upheld (sign corrected) | tables/execution_persetup.csv |
| **Ops glitches** | Net between about -2R and +6R for the union in NOW (12-03 scheduler outage ~0.2R; Testing A slow cycle ~+0.3R avoided; Testing E poll gaps 12-04 +1.36R lost; 11-13 flatten carry -0.63R in THEN). <5% of the drop, sign uncertain. Excluding every ops-affected day, card still falls +0.087 -> -0.037. | No | Upheld; negligible | tables/gap1_daypl_broker_recon.csv, gap3_now_load_eval.csv |
| **Data / accounting artefacts** | Near-stop R-denominator artefact: rebasing shrinks the gap 282.0 -> 269.8R (-4%; full rebase -5%). 11-13 carry included above. Journals match the broker (Testing H fill-level exact; all 10 accounts within $5/day on 182/185 account-days). | No | Upheld; small | tables/gap1_daypl_broker_recon.csv |
| **Unexplained remainder** | After removing 11-20 the card decline is about -0.07R/trade (+0.009 -> -0.063), ~2 standard errors; on the C20 basis without 11-20 only 0.022R/lot. Of this, rules + execution + data account for roughly -0.01 to -0.025. The rest (~-0.05R/trade) is concentrated in RW7 (Session replay: signal + market) and is within normal noise at day level (RW7 day-mean Welch p 0.46; card residual not day-significant on its own, t -0.44 on matched-tailwind days). No man-made cause was found for it. | Natural / noise | Open (natural, not proven beyond doubt) | tables/gap2_replay_match.json |

### Per setup (the main decliners)

| Setup | THEN avg -> NOW avg (Live) | Attribution | Source |
|---|---|---|---|
| RW7-gapdn-bounce-early-short-FD (Testing F) | -0.040 -> -0.350 (NOW 129 trades, -45.2R; w/o best -0.428, w/o top 2 -0.446, day t -2.37) | Signal + market. Session replay matched 129/129 NOW lots; replay NOW avg -0.311 with live rules. On equal rules (no -2R stop) the replay drop is -0.166R/lot; the ARENA -2R stop makes avg/lot look ~0.142 worse while *saving* +6.4R total (replay) to +47R (corrected what-if). Execution gap widened -0.033R/lot (~-4.2R). THEN was already negative w/o best day (-0.122). Trade count fell 46 -> 18/session mostly because of the -2R stop (36 blocked/session), plus -21% natural signal supply. | Live, Session replay |
| RW5-heat30-...-short-FD-WB4 (Testing D) | +0.179 -> -0.324 | ~100% signal + market (replay +0.256 -> -0.258, execution gap narrowed). THEN was 26 lots, 70% of R from one day, w/o top 2 -0.088. 97% of its NOW clusters are the same bet as other RW5 copies. | Live, Session replay |
| GEN-261027-01-MACDh...-long (Testing E) | +0.182 -> -0.487 | Signal + market (replay +0.181 -> -0.254). THEN = one volatility-ETF event (94% of R on 11-23). ~-2.2R from two paper target non-fills (standing leak, see bugs). | Live, Session replay |
| GEN-261026-07-Flow3...-short | +0.600 -> -0.211 | 11-20 = +94.4R of +103.8R THEN (79-lot pile-up in Testing A, 29 lots beyond the old cap 50, before the burst brake existed). 2-year replay CHECK: +0.041R on down days, so THEN was an outlier. Rules ~0. | Live, 2.5-year replay |
| GEN-261023-06-...-short (card rank 1) | +0.927 -> -1.173 (NOW 1 trade) | Did not decay; it barely traded. Loaded and evaluated 7/7 NOW sessions; its SPY-down day gate was open on 4/7 NOW vs 10/12 THEN. THEN 5.3 signals/session vs 2-year screen 1.0/session (a 5x sell-off burst). One near-stop fill on 11-18 booked +16.6R (+2.8R on planned risk) = 73% of its record. | Live, 2-year screen |
| NM-RWN5 / -WB3, NM-RWN3, ST5-pdbrkup | 1-2 NOW trades each | Ran normally (42/42 setup-sessions loaded + evaluated, replay found all 42 live signals). Monday-only / SPY-gated / rare. THEN record was mostly 11-23. | Live, Session replay |
| L3-gap-slope-fromopen-FD (Testing H) | -0.046 -> -0.155 | The one setup where rules may have cost R in NOW: the -2R latch blocked refires on 12-04 worth +35.1R at key3 (upper bound, one day) vs -0.75R first-per-symbol; rule cost 43.7R at key3 vs 5.6R at key2. One-day effect, below any evidence bar for changing a rule. THEN was flattered by the 11-25 halt. | Live, corrected what-if |

## Man-made causes: verdict table

R effects are on NOW for the union/card setups unless stated (Live LR8; corrected what-if where priced).

| Candidate cause | Verdict | R effect | Evidence |
|---|---|---|---|
| Rule/config changes overall (ARENA 12-02, HALT-SCALE 12-03, LR8, burst brake, cost filter, caps) | Ruled out as cause | -0.006 to -0.011R/trade of -0.148 | rules_then_under_now_persetup.csv |
| ARENA -2R per-setup stop (closed R; open R from 12-03) | Confirmed active; net protective | +9.8R (key3) to +47.9R (key2) added to card NOW; RW7 saved +6R (replay) to +47R (what-if); L3-fromopen cost 5.6-43.7R (one day) | gap0_rule_effect_per_setup.csv, gap0_whatif_key_grid.csv |
| Open-R latch marks wrong/stale | Ruled out | 0 of 37 fires mis-marked; marks_ok 43/43, 0 fallbacks/carried | gap0_latch_open_audit.csv |
| Latch leaks / reset at ~14:24 standby handover | Ruled out (only in-flight lots) | 15 lots within 2.2 min of the losing exit, +0.78R; 0 entries after a latch skip in 193 latch setup-days; 55/55 restored after handover | gap0_latch_leaks.csv |
| Removal of -20R account halt in A-H (HALT-SCALE) | Ruled out | 0R (no A-H account reached -20R closed before a later entry) | gap0 (s8_halt) |
| Cost filter 0.15R in Gen/H (ARENA) | Ruled out; about neutral to protective | -24.2R saved at key3 (key2 -6.7, key1 -1.1); the earlier conflicting figures differ only in scope/key | gap0_whatif_key_grid.csv |
| Burst brake | Ruled out | NOW -3.3R (key3) | gap0_rule_effect_per_setup.csv |
| SHOCK-V, scaled halt, slots/buying power, ROT2 family caps, foot-race benching, scale-out removal, TOP30 priority | Ruled out (never fired / 0 effect in NOW) | 0R | rules findings |
| Setup definition / module / feature-code edits | Ruled out | 0 commits to any union module or shared feature code after creation | rules verify (gh commit history) |
| Account moves / setup not loaded or not evaluated | Ruled out | 42/42 setup-sessions loaded + evaluated for the barely-traded leaders; moved vs unmoved setups lost signal frequency equally (ratio 0.69) | gap3_now_load_eval.csv, gap3_replay_vs_live.csv |
| 12-03 GitHub scheduler outage (first poll 10:03) | Confirmed glitch; negligible | ~0.2R expected; RWN3 HNGE -1.15R (losing it helped) | ops findings |
| Testing A slow poll cycle (OPS-POLL) | Confirmed; negligible | ~+0.3R avoided | ops findings |
| Testing E poll gaps 12-04 (minute-cadence GEN triggers missed) | Confirmed glitch; negligible | +1.36R lost (2 trades, GEN-261021-01) | gap3 |
| Standby handovers, stale data, outages, kill, broker rejects | Ruled out | handover gaps 30-74 s; 0 outages/kills; rejects 15 -> 0 | ops findings |
| 11-13 flatten failure / weekend carry (THEN) | Confirmed glitch (fixed by HK-FLAT-1113 from 11-17) | -0.63R union, THEN only | gap1 |
| Testing G late flatten 11-25 (3 min, 198 lots) | Confirmed; not in union | ~-5R on non-union L3 lots, THEN | gap1 |
| Testing G SOXX phantom position (11-24..12-02) | Confirmed; account $ only | 0R on setup records | gap1_daypl_broker_recon.csv |
| Journal vs broker mismatch | Ruled out | Testing H fill-level exact (775/775 fills; 570/570 symbol-days within $1); all 10 accounts within $5/day on 182/185 account-days (residual = EOD fee posting) | gap1_daypl_broker_recon.csv |
| Shadow leakage, date bucketing, missing/duplicate trades, double counting across accounts | Ruled out | 0 rows | data findings |
| Near-stop R denominator (R measured from fill, stop anchored to signal) | Confirmed artefact; small | gap shrinks 4-5%; GEN-261023-06 rank 1 rests on one such trade | data findings |
| Entry/stop slip, costs | Minor, mostly natural | within-setup -7 to -11R | execution_persetup.csv |
| Paper target not filled although price traded through it | Confirmed standing leak, both windows (1.5% THEN, 1.6% NOW of non-target lots in D/E/F) | GEN-261027-01 -2.2R NOW; est. ~20R THEN / ~7R NOW across D/E/F | gap2 |
| "Gap-through stop = bracket glitch" (MP 12-04, MRNA 11-30) | Refuted - natural (tight stop, fast move) | ~-2.8R | execution verify |
| "Target misbook" (TOST 12-03) | Refuted - correct blended multi-part exit with a wrong label | 0R | ops verify |

### Refuted or corrected findings (not counted)

- "Market direction explains essentially all of the decline (-100.6 of -102.6R)": refuted; the share is 0-200% depending on specification and mostly restates 11-19/11-20.
- "Selection explains the decline beyond doubt": refuted as wording; consistent with the data, but the permutation test has low power.
- "The whole live pool improved, so no system-wide decline": a composition artefact (fixed panel of 133 setups is flat, -0.103 -> -0.086).
- "Card -2R stops saved 42R": method-dependent; ~neutral at the live lot cap for the group, robust saving only for RW7 and CWT14-WB5.
- "L3-fromopen lost +11.1R to the open-R stop": understated; 5.6R (key2) to 43.7R (key3, one-day upper bound).
- "Execution got better NOW (+4R)": a setup-mix effect; within setups it got slightly worse (-7 to -11R).
- "Crowding mix effect at most -13R": understated, about -20R on the lot basis (a basis issue, not lost fills).
- "RW7 trade count fell because of the quiet tape": mostly the -2R stop (rule), plus -21% natural supply.
- "Short book lost -13.4R on 11-19": not shorts; that figure is Testing H's ST7 long lots' open-mark giveback. Card-union market-shorts made +15.4R that day.
- "11-20's +201R came from 79 GEN-261026-07 shorts": GEN-261026-07 was +94.4R (47%); RW7 +40.2R, GEN-261021-04 +23.7R, GEN-261029-06 +22.0R and others.
- DI-3 "account_r unit is inconsistent": refuted; 0.25% is the owner-defined display unit (UNIT1).
- Cost-filter "-12.8R protected" and latch "-37.7R": scope/key differences, settled on one method above.

## Rule-change context inside the window (research/ledger.jsonl effective dates)

Results in THEN and NOW ran under different rulebooks. Key effective dates (full list of 149 entries: `tables/ledger_window.csv`):

- **11-12:** LR8 live cost model + R after costs everywhere; Testing D/E/F accounts; Testing A full universe (was top 500); generic per-setup cap 10 -> 30, Gen cap 150; account halt 300R in testing; On Deck split-tape gate off; flatten-failure handling.
- **11-16 / 11-17:** RW7 On Deck -> Testing F; shadow mode; TSZ1 testing sizing (0.125%, cap 100); ~20 Workbench copies (WB1-WB5) start; SPYEXIT engine; kill-flat-open.
- **11-19:** C3 bundle (epoch 1 C3-NS5, BASE1, EXIT100, ROT, BAR2, WB); GY archive 20; DQ-P3 LR8 reporting basis; U9 target-quote check and ETB borrow list.
- **11-20:** footrace exit, GY foot race, stop rounding, ROT arena block 2, ULT 11-19 admissions.
- **11-23:** burst brake + watchdog act mode; WW-PROTECT; ST7 move; testing admissions.
- **11-27:** ROT-B3, GEN seed, GYH v1-v3. **11-30:** ETF-STOP50 / AV50.
- **12-02:** ARENA (U2 rules: 1R = 0.125%, 400 slots, -2R per-setup stop everywhere, SHOCK-V, cost filter 0.15R in Gen/H; Primary -> Testing H, On Deck -> Testing G; BASE1 off; epoch 4); ARENA-MAP moves; TOP30 priority; C20 board; T1X2 SOXX close.
- **12-03:** HALT-SCALE-1202 (no -20R halt in A-H, -2R stop counts open R, 2.5R x setups backstop); ROT-B4; GEN weekly.
- **12-07:** L3 copies to GY, seat fills, GY archive 12-06, GEN extra. **12-09:** ROT-B5.

## Confirmed defects (recommendations only; no setup/exit change proposed)

None of these explains the decline. No new gates or per-setup filters are proposed (guardrail rule 26; separate owner decision).

1. **Paper target non-fill when price trades through the target** (D/E/F, 1.5-1.6% of non-target lots in both windows; e.g. SDGR 12-03, PBLS 12-08). Check the bracket take-profit leg status in the Alpaca order history (GET only).
2. **Sub-5-minute poll gaps lose minute-cadence GEN triggers invisibly** (Testing E 12-04; Testing A slow cycle). The blocked audit counts 5-minute decision minutes only; add minute-level coverage for GEN accounts.
3. **Truncated 12-02 1-minute data asset** (Release bars-2026-12, fetched 12:04 ET, ends 12:02). Any Session replay / calibration / shadow-trust number for 12-02 (and 5-minute priors up to ~24 days after) used a stale pack. Rebuilt copy exists in the deep-dive scratch (gap2/keep); re-upload and rerun.
4. **exit_reason on multi-part exits** carries the first part's label with the blended price ("target" exits with negative R). Label fix only.
5. **`whatif_corrected` UNFILLABLE regex drops account-halt rows**, so halt what-ifs are missing from standard reports.
6. **Testing G flatten took 3 min on 11-25** (198 lots) vs ~1 min elsewhere; check for a queue/throttle before books grow.
7. **Testing F state pushes failed 12-07 10:02-10:32 ET** (`commit_refs_rules`); trading unaffected.
8. **Near-stop R denominator** (fill within half the planned stop distance inflates R both ways): an owner question, not a change (guarded item).

## What is still uncertain

- **Power:** with 7 NOW sessions, a non-natural effect of about 0.2R/trade could hide inside the selection null. No union setup meets the 15-active-day / 30-trade bar in NOW alone, so no setup verdict is made here.
- **Conditions share:** the market-direction mechanism is real but its share of the drop is specification-dependent (0-200%).
- **Rule effect size per setup depends on the counterfactual:** L3-fromopen 5.6-43.7R; RW7 latch saving 6R (Session replay) vs 47R (corrected what-if, which ignores burst brake, cost checks and position dynamics).
- **Broker verification at fill level covers Testing H only.** The other 9 accounts are verified at day level (within $5/day); fill-level checks need read-only keys for those accounts.
- **No-hindsight picks** are rebuilt for 44 of 45 nights with today's code and Graveyard-origin flags.
- **RW5 / RW7 FD copies run below their parents' 2-year tercile expectations** in every bucket; the 2-year proxies are the parents, not the exact -FD / -WB copies.
- 12-09 open-latch fires (B GEN-261029-01-WB1, D CWT14-WB5) could not be checked mid-session; USAR 12-03 (RWN3) replay-vs-live mismatch unexplained (unfillable, 0R).
- **Part 2 (conditions/rules that could stabilise these setups) is not covered by this report.** Prior evidence to respect: DAYTYPE-1127 FAIL, round6 0/24 gates passed, STOP2 / rule 26 guardrails.

## How much work was done

19 agent runs: 1 scout (shared data pack), 6 investigators (rules, ops, conditions, statistics, execution, data) each followed by an independent skeptic re-check (6), 1 completeness critic, 4 gap follow-ups (rule effects at the live lot cap + latch audit; broker reconcile + key days; Live-vs-Session-replay forensic of RW7 / RW5-WB4 / GEN-261027-01; setup load/evaluation audit), and this synthesis. Configurations tried include 3 ranking methods (card, C20 board, score_all), 3 what-if dedup keys, 400 + 400 permutation simulations plus a joint-permutation variant, about 4 market models x 3 fit windows, Session replays of 3 setups (with and without the -2R stop) and a 6-setup full-coverage replay with calibrated reruns, and broker reconciles in 10 accounts. Scratch scripts stayed in the session scratch area (not committed).

## Supporting tables (`tables/`)

`union_then_now.csv` (58-setup THEN/NOW robust stats), `daily_ranks.csv` (nightly top 30 by method), `ledger_window.csv`, `rules_*` (rulebook-equalised THEN, per setup), `stats_*` (entry event study, permutation summary, out-of-time slopes), `gap0_*` (rule effect per setup at 3 keys, latch mark audit, leak list), `gap1_*` (broker day-P/L reconcile, corrected skip what-ifs), `gap2_replay_match.json` (Live vs Session replay), `gap3_*` (load/evaluation audit), `conditions_*`, `execution_persetup.csv`.

Educational only — not financial advice.
