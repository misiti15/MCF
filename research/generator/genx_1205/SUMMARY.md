# GENX-FILL 2026-12-05 - Setup Generator one-time fill (owner GENX-FILL / GENX-MIX 2026-12-04)

Each batch: `python -m mcf.research.generator run --date 2026-12-05 --n 5 --min-long 2 --apply --seed S --workers 2 --screen-workers 3` on origin/claude/intraday-trading-system-witis4 @ 55accc7d, default grammar / screen / ranking / pick rules (no re-tune, no filter). Batches chain in one worktree: batch k sees batches 1..k-1 in the registry and as prior GEN setups for overlap and family avoidance; ids continue GEN-261205-NN. Only the new strategy blocks, modules, run json, registry lines and setup_names entries are kept here (the full account_gen.yaml rewrite was discarded). Nothing is placed in any account by this run.

Data source: 2-year screen (quick screen on the open history, costs in, first qualifying bar per symbol-day; train <= 2025-12, valid 2026-01..2026-10-07; locked block never read). NOT a tested edge. Educational only - not financial advice.

| batch | seed | configs scored | rankable | tier-1 | picks | long / short | overlap not checked | peak PSS GB |
|---|---|---|---|---|---|---|---|---|
| 1 | 20261205 | 3000 | 1934 | 12 | 5 | 2 / 3 | 18 | 8.55 |
| 2 | 20261206 | 3000 | 1958 | 12 | 5 | 3 / 2 | 18 | 8.98 |
| 3 | 20261207 | 3000 | 2010 | 12 | 5 | 3 / 2 | 18 | 9.31 |

Totals: 3 batches, 9000 configurations scored, 36 tier-1 (counted per batch), 15 picks: 8 long / 7 short (47% short; aim ~60/40 short/long), 15 positive on both train and valid.

Stop reason: in progress (after batch 3)

## Picks

| batch | id | side | window | geometry | train n | train exp R | valid n | valid exp R | tier1 | score | expected live/day | max overlap | overlap with |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GEN-261205-01-Ret15mATRge0p16-RSI14le36-MID-QQQgt0p3-hold-long | long | MID | hold | 881 | 0.767 | 1222 | 0.0357 | yes | 0.62 | 0.55 | 0.278 | GEN-261125-04-Ret15mATRlem0p16-Flow3lem1-PDLdistle0p14-LUNCH-QQQgt0p3-hold-long |
| 1 | GEN-261205-02-ORBfailUp-OPEN-SPYgt0p5-hold-long | long | OPEN | hold | 2187 | 0.2276 | 2378 | 0.0267 | yes | 0.5 | 0.0 | 0.467 | GEN-261021-07-VWAPxUp-ORBfailUp-AM-SPYgt0p5-hold-long |
| 1 | GEN-261205-03-BearDiv-Ret15mge0p54-OPEN-BRvwlt0p3-hold-short | short | OPEN | hold | 604 | 0.0701 | 685 | 0.1094 | yes | 1.18 | 0.0 | 0.35 | LD8-spy-dip030-breadthturn-spxl-holdtr-long |
| 1 | GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short | short | LAM | holdtr | 1618 | 0.116 | 1609 | 0.1218 | yes | 1.1 | 0.0 | 0.432 | LD2-qqq-dip015-breadthturn-tqqq-t05s1-long |
| 1 | GEN-261205-05-Ret15mATRge0p16-BarsSinceLODge36-LUNCH-BRoplt0p35-hold-short | short | LUNCH | hold | 950 | 0.1404 | 494 | 0.2412 | yes | 0.74 | 0.0 | 0.225 | LD2-qqq-dip015-breadthturn-tqqq-t05s1-long |
| 2 | GEN-261205-06-FlowShiftlem0p41-SMA20dlem0p94-ORHdistgem0p018-MID-BRopgt0p5-t05s1-long | long | MID | t05s1 | 649 | 0.0832 | 711 | 0.0262 | yes | 0.8 | 0.0 | 0.5 | CWT04-backside-lh-a25-short |
| 2 | GEN-261205-07-RSIslopelem14-OPEN-SPYgt0p5-hold-long | long | OPEN | hold | 1181 | 0.3039 | 1600 | 0.0535 | yes | 0.71 | 0.0 | 0.173 | CWT14-failbrk-orl-p10-long-WB5 |
| 2 | GEN-261205-08-RSI5ge96-DayRngVsPrevge1p9-LUNCH-BRoplt0p35-hold-short | short | LUNCH | hold | 1143 | 0.4591 | 847 | 0.0728 | yes | 0.72 | 0.0 | 0.387 | LD2-qqq-dip015-breadthturn-tqqq-t05s1-long |
| 2 | GEN-261205-09-RSIslopege19-ATRdge6p1-SMA50dge1p7-LATE-BRopgt0p5-holdtr-short | short | LATE | holdtr | 398 | 0.0225 | 578 | 0.1208 | yes | 0.54 | 0.0 | 0.336 | LD2-qqq-dip015-breadthturn-tqqq-t05s1-long |
| 2 | GEN-261205-10-RSI5ge88-PDLdistlem0p044-SMA50dlem1p7-AM-BRopgt0p65-hold-long | long | AM | hold | 504 | 0.0015 | 886 | 0.1007 | yes | 0.01 | 0.0 | 0.326 | GEN-261125-05-RSI2ge100-PDLdistlem0p043-SMA20slopelem0p45-LAM-SPYgt0p5-holdtr-long |
| 3 | GEN-261205-11-VWAPxDn-Gaplem0p61-FromOpenATRge0p78-PM-SPYgt0p25-hold-long | long | PM | hold | 350 | 0.3427 | 207 | 0.0362 | yes | 0.61 | 0.0 | 0.515 | LD2-qqq-dip015-breadthturn-tqqq-t05s1-long |
| 3 | GEN-261205-12-BBpctge0p91-ORBfailUp-BuyPressge0p17-LAM-BRopgt0p65-hold-long | long | LAM | hold | 582 | 0.038 | 408 | 0.0474 | yes | 0.43 | 0.0 | 0.2 | LD2-qqq-dip015-breadthturn-tqqq-t05s1-long |
| 3 | GEN-261205-13-EMAdChgge0p05-RSI14le22-LUNCH-BRvwgt0p6-t05s1-short | short | LUNCH | t05s1 | 456 | 0.0199 | 647 | 0.0216 | yes | 1.24 | 1.1 | 0.5 | LD8-spy-dip030-breadthturn-spxl-holdtr-long |
| 3 | GEN-261205-14-FlowShiftge0p42-ATRdge7p9-SMA20dlem0p58-AM-BRvwgt0p6-t1s1-short | short | AM | t1s1 | 1605 | 0.054 | 2812 | 0.0418 | yes | 0.83 | 3.3 | 0.462 | NM-ETF-late-dip-di-long-WB1 |
| 3 | GEN-261205-15-Ret15mATRlem0p16-Eff6le0p21-OPEN-BRoplt0p5-hold-long | long | OPEN | hold | 5102 | 0.03 | 6554 | 0.0797 | yes | 0.24 | 24.2 | 0.551 | LD8-spy-dip030-breadthturn-spxl-holdtr-long |

Overlap not checked (non-lab setups, same list every batch): BEG-GNG-gap-and-go-long, BEG-ORB-orb15-inplay-stopOR, IDX1-qqq100-0955-TQQQ-hold, IDX1-qqq100-0955-TQQQ-trail, IDX2-spy075-0945-3x-trail, IDX3-spy075-0955-3x-trail, IDX5-spy050-0945-3x-trail, MF2-open-rsimidhi-flowsell, MF3-open-flowsell-rsi5hi, MF4-h40-open-flowsell, NS1-rsidip-rsi5pop-long, NS4-pm-vwap-reclaim-oversold-short, NS5-sma50-flush-oversold-long, SR-R10F-inplay-momentum-1100, SR-R9D-inplay-sectorstrength-1130, SR-R9F-inplay-momentum-vote, orb20_a, orb20_a-WB3

Educational only - not financial advice.
