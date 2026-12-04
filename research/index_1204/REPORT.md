# INDEX 1204 — Primary as a rotating index of setups (research only)

**Educational only — not financial advice.** Paper (live journal) results, R after costs (LR8). No config, setup, account or order change; owner "INDEX test yes" 2026-12-04.

## Verdict

- **No variant is positive.** 0 of 90 configurations finished above 0R over 2026-10-19..2026-12-03 (7 weeks, 33 sessions); **0 of 90 are positive even without 11-25** (the L3 blow-up day). Not a pass.
- Every index book also lost to SPY at the same risk (SPY -2.7% over the matched sessions; SPY buy-and-hold -3.2% over the window = $96,846 from $100,000).
- The setup supply is the binding problem: at the Monday reviews there were 10-19: 3 C / 0 W, 10-26: 4 C / 0 W, 11-02: 6 C / 0 W, 11-09: 7 C / 1 W, 11-16: 8 C / 2 W, 11-23: 12 C / 2 W, 11-30: 15 C / 0 W (C = Contender, W = Winning). A Winning-only index was nearly empty (0.5-0.7 setups on average) and a Contender index of 10-15 was short at 5-6 of 7 reviews.
- 90 configurations tried (pre-registered in prereg.json: 72 equal-risk + 18 with the -2R daily cap); they collapse to 39 distinct outcomes because the pools were so small (e.g. every Winning-no-fill variant with the same rebalance is identical, and Winning-fill = Contender whenever Winning had < 1-2 setups).

## Best 3 distinct outcomes by the pre-registered order (total R) and the best filled books, with baselines

| book | wks | trades | total R | avg R | avg R w/o best day | green wks | worst wk R | turnover / rebal | avg basket | short reviews | $100k 0.5% (%) | $100k 1% (%) | vs SPY matched risk (book % vs SPY %) | ex-11-25 R | ex-11-25 avg R | ex-11-25 green wks | ex-11-25 $100k 1% (%) | ex-11-25 vs SPY matched (book %) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| winning_nofill / N5 / c20 / nobuf / 2w / eq (+11 identical) | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N5 / c20 / nobuf / 1w / cap2R (+5 identical) | 7 | 201 | -74.4 | -0.37 | -0.544 | 0/7 | -49.4 | 1.33 | 0.7 | 7/7 | -21.3 | -21.1 | -39.0 vs -2.7 | -38.5 | -0.233 | 0/7 | -12.3 | -31.7 |
| winning_nofill / N5 / c20 / nobuf / 1w / eq (+11 identical) | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_fill / N5 / c20 / nobuf / 1w / cap2R (filled) | 7 | 777 | -82.0 | -0.105 | -0.173 | 3/7 | -72.4 | 4.33 | 4.6 | 2/7 | -17.8 | -15.9 | -11.9 vs -2.7 | -29.5 | -0.041 | 3/7 | -2.5 | -5.4 |
| contender / N5 / c20 / buf / 1w / cap2R (filled) | 7 | 647 | -88.0 | -0.136 | -0.216 | 4/7 | -78.3 | 2.33 | 3.4 | 2/7 | -14.2 | -10.2 | -15.0 vs -2.7 | -32.4 | -0.055 | 4/7 | 2.1 | -6.6 |
| contender / N5 / c20 / buf / 1w / eq (filled) | 7 | 904 | -228.7 | -0.253 | -0.317 | 4/7 | -227.8 | 2.33 | 3.4 | 2/7 | -18.4 | -12.8 | -36.0 vs -2.7 | -26.7 | -0.041 | 4/7 | 6.2 | -6.7 |
| Walk-forward top 5 (C20, >=20 trades, exbest>0, weekly) | 7 | 1062 | -229.8 | -0.216 | -0.273 | 3/7 | -227.8 | 4.33 | - | - | -22.6 | -20.1 | -29.7 vs -2.7 | -27.8 | -0.035 | 3/7 | -2.7 | -6.1 |
| Walk-forward top 10 (C20, >=20 trades, exbest>0, weekly) | 7 | 1464 | -254.0 | -0.174 | -0.213 | 2/7 | -239.4 | 7.17 | - | - | -31.9 | -36.4 | -29.3 vs -2.7 | -44.8 | -0.037 | 2/7 | -10.5 | -7.2 |
| Every live setup (non-Graveyard) | 7 | 21797 | -3494.6 | -0.16 | -0.17 | 0/7 | -1351.6 | - | - | - | -61.1 | -56.6 | -44.7 vs -2.7 | -2292.2 | -0.117 | 0/7 | -54.1 | -28.5 |

SPY buy-and-hold (100% of the account): -3.2% (max drawdown -10.8%); without 11-25 -2.9% (SPY moved -0.29% that day).

The top three by total R are the Winning-only (no fill) books: least negative because they barely traded (152-205 trades, average basket under 1 setup), not because the structure works. Among books that actually held ~3-5 setups, the best are the 5-setup C20 books with the -2R cap (about -82 to -88R; -30R without 11-25).

## What each structure element did (paired: same config, one element changed)

- **Buffer** (enter ≤ N/2, stay ≤ 2N): cuts turnover by about 40-45% (top 5: 4.3 → 2.3 setups changed per weekly review; top 10: 7.2 → 3.8) and fewer weeks in the red (C20 top 5: 4 green weeks vs 3). Effect on R is mixed — 13 better / 17 worse of 45 pairs, median 0 — mostly because the basket runs smaller (3.4 vs 4.6 setups at N = 5). Keeps turnover low; does not fix the losses.
- **Weekly vs every 2 weeks**: weekly is better with 11-25 in (24 of 36 pairs worse at 2 weeks, median -126R; the 2-week books held the L3 setups through 11-25), roughly neutral without it (22 of 36 pairs slightly better at 2 weeks, median +3.7R). Weekly also had the smaller worst week.
- **C20 vs avg R without best day as the rank**: C20 equal or better (exbest worse in 15 of 36 pairs, better in 5).
- **Per-setup -2R daily cap**: the one element that clearly helps the total: all 18 pairs better, median +138R, worst week 18/18 better — but almost all of it is 11-25. Without 11-25 it is neutral to slightly negative for the index books (8 better / 10 worse, median -4.5R), while across every live setup it still adds +283R without 11-25 (the testing accounts ran without a latch until 12-02).
  - Remedy check per setup (Contender top 10, C20, weekly): 14 of 23 setups changed — 5 improved (+152.0R), 9 worse (-14.6R); net 137.4R, net without 11-25 -9.1R. Biggest: L3-gap-slope-lowdist-FD +137.7, GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short +9.1, MF2-open-rsimidhi-flowsell-FD -5.7, GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short +2.7, RW1-gapdn-bounce-flowsell-short-FD -2.6.
  - Remedy check per setup (every live setup): 109 of 247 setups changed — 68 improved (+1415.4R), 41 worse (-164.1R); net 1251.3R, net without 11-25 283.3R. Biggest: L3-gap-slope-rsi5hi-FD +204.3, L3-gap-slope-rsi5hi-FD-WB5 +157.3, L3-gap-slope-lowdist-FD +137.7, L3-gap-slope-rsi5hi-FD-WB4 +132.8, L3-gap-slope-fromopen-FD-WB4 +124.0.
  - Note: the live -2R per-setup latch already applies to live R in Primary/Testing H from 10-29 (ST-P) and in every non-Graveyard account from 12-02 (ARENA-U2). It was OFF in the testing accounts from 10-23 (ST-A) to 12-01, which is where the 11-25 L3 losses happened (Testing 1 / On Deck -391R, Testing F -261R, Live Lab -187R, Explore 1 -184R, Testing 2 -135R; Primary only -42R). So the cap adds little for lots from 12-02 on — the live rulebook now does what the cap does.

## The 11-25 dependency

11-25 = -1202.4R across every live setup, of which the L3 family -1072.0R. The Monday 11-23 walk-forward top 5 held two L3 setups (L3-gap-slope-lowdist-FD, L3-gap-slope-fromopen-FD). Without 11-25 every index book is still negative (filled books best about -24 to -30R over ~700-1,000 trades; the near-empty Winning-only books -9 to -40R, avg about -0.03 to -0.04R/trade) — the picked books lose less per trade than every live setup (-0.117R) but do not turn positive. The $100k simulation at 1% risk shows small positive % for a few buffered 5-setup books without 11-25 (e.g. Contender top 5, C20, buffer, weekly: +6.2% equal risk) while their R stays negative — that is sequencing / buying-power trimming, not an edge; do not read it as a pass.

## Setup supply the index needs

- Contender pool at the reviews: 3, 4, 6, 7, 8, 12, 15 (now 15, the highest). Winning: 0, 0, 0, 1, 2, 2, 0 (now 0). Primary-grade: 0, 0, 0, 1, 2, 2, 0.
- A full 5-setup Winning-only index needs ≥ 5 Winning setups every Monday (max seen 2; 0 now) — about 3-7x today's best supply; a 10-setup one ~10. With the buffer (enter at rank ≤ N/2, i.e. top 3 of 5) the pool must hold ≥ 3 fresh qualifiers to rebuild a basket. A Contender top 10 was full only from 11-23 (12, 15 Contenders).
- Even with supply, the Contender label did not predict forward R in this window (forward R of every Contender book negative, with and without 11-25). The index structure needs setups whose Contender/Winning status persists out of sample, not just more names.

## Rule / config changes inside the window (research/ledger.jsonl, effective dates)

- 10-23 ST-A per-setup daily stop OFF in Testing 1/2 and Gen (Graveyard keeps -2R); 10-23 LL-LATCH. 10-29 ST-P Primary per-setup -2R latch. 10-30 CF Testing cost filter (> 0.15R round trip skipped). 10-30 L3-rsi5hi / L3-fromopen promoted to Primary. 11-04 UNI1 Testing 2 top-500 pool (removed 11-12). 11-05 ROLL1 low-rep homes (Explore 1 / Live Lab). 11-11..11-13 TEAM-6 Primary (open-ended from 11-16). 11-12 LR8 live cost model, LR1 flatten, LR3 Primary halts on R after costs, account halt 300R in testing, Gen/Graveyard sizing, Testing D/E/F live, generic per-setup cap 30. 11-17 TSZ1 testing half-size lots (R comparable, $ not). 11-19 DQ-P3 one LR8 basis, C3-NS5 move. 11-23 BRAKE-BURST (≤ 30 entries per setup per 10 min), Remedy-Q L3 copies, ST7 move. 11-27 GYH / ROT-B3 moves, 11-30 ETF-STOP50. 12-02 ARENA-U2 (one rulebook: 1R = 0.125% of equity, -2R per-setup daily stop on closed R, -20R account halt, everywhere outside the Graveyard), HS-SCALE-SHOCK (SHOCK-V no-new-entries brake), ARENA-MAP (26 account moves), ARENA-RETIRE (Primary → Testing H, On Deck → Testing G), TOP30 priority.
- No entry named HALT-SCALE effective 12-03 is in the ledger on claude/charming-mccarthy-i3rhhr as read today; the nearest is HS-SCALE-SHOCK effective 12-02. Results before and after 12-02 run under different risk rules; the 12-02/12-03 sessions are 2 of 33.

## Method

- Data: closed live lots 10-06..12-03, every account except the Graveyard, LR8 R after costs, identical signals once. Window starts 2026-10-19, the first Monday with any setup at ≥ 20 trades and avg R w/o best day > 0; every book is scored on the same 33 sessions.
- Reviews use only lots dated before the review Monday (winning_setups.setup_stats / levels; primary_candidates.per_setup for C20 and avg R w/o best day). The basket trades its setups' live lots until the next review.
- A picked setup that had no non-Graveyard lots that week contributes nothing (counted as idle setup-weeks in results.json; at most 10 of 55).
- -2R cap: within each setup-day an entry is skipped once that setup's R closed before the entry is ≤ -2R.
- $100k: primary_candidates._sim_book (risk % of start-of-day balance per trade, 4x buying power, compounding). vs SPY matched: winning_setups.vs_spy (risk per R set so the book's trailing-20-session swings match SPY's, capped at 2%).
- Caveats: 7 weeks; tiny pools; paper fills; one day (11-25) dominates the totals.

## All 90 configurations (ranked by total R)

| book | wks | trades | total R | avg R | avg R w/o best day | green wks | worst wk R | turnover / rebal | avg basket | short reviews | $100k 0.5% (%) | $100k 1% (%) | vs SPY matched risk (book % vs SPY %) | ex-11-25 R | ex-11-25 avg R | ex-11-25 green wks | ex-11-25 $100k 1% (%) | ex-11-25 vs SPY matched (book %) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| winning_nofill / N5 / c20 / nobuf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N5 / c20 / buf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N5 / exbest / nobuf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N5 / exbest / buf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N10 / c20 / nobuf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N10 / c20 / buf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N10 / exbest / nobuf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N10 / exbest / buf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N15 / c20 / nobuf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N15 / c20 / buf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N15 / exbest / nobuf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N15 / exbest / buf / 2w / eq | 7 | 152 | -44.2 | -0.291 | -0.514 | 0/7 | -43.6 | 1.33 | 0.5 | 4/4 | -16.9 | -16.5 | -22.6 vs -2.7 | -9.2 | -0.079 | 0/7 | -6.2 | -9.8 |
| winning_nofill / N5 / c20 / nobuf / 1w / cap2R | 7 | 201 | -74.4 | -0.37 | -0.544 | 0/7 | -49.4 | 1.33 | 0.7 | 7/7 | -21.3 | -21.1 | -39.0 vs -2.7 | -38.5 | -0.233 | 0/7 | -12.3 | -31.7 |
| winning_nofill / N5 / c20 / buf / 1w / cap2R | 7 | 201 | -74.4 | -0.37 | -0.544 | 0/7 | -49.4 | 1.33 | 0.7 | 7/7 | -21.3 | -21.1 | -39.0 vs -2.7 | -38.5 | -0.233 | 0/7 | -12.3 | -31.7 |
| winning_nofill / N10 / c20 / nobuf / 1w / cap2R | 7 | 201 | -74.4 | -0.37 | -0.544 | 0/7 | -49.4 | 1.33 | 0.7 | 7/7 | -21.3 | -21.1 | -39.0 vs -2.7 | -38.5 | -0.233 | 0/7 | -12.3 | -31.7 |
| winning_nofill / N10 / c20 / buf / 1w / cap2R | 7 | 201 | -74.4 | -0.37 | -0.544 | 0/7 | -49.4 | 1.33 | 0.7 | 7/7 | -21.3 | -21.1 | -39.0 vs -2.7 | -38.5 | -0.233 | 0/7 | -12.3 | -31.7 |
| winning_nofill / N15 / c20 / nobuf / 1w / cap2R | 7 | 201 | -74.4 | -0.37 | -0.544 | 0/7 | -49.4 | 1.33 | 0.7 | 7/7 | -21.3 | -21.1 | -39.0 vs -2.7 | -38.5 | -0.233 | 0/7 | -12.3 | -31.7 |
| winning_nofill / N15 / c20 / buf / 1w / cap2R | 7 | 201 | -74.4 | -0.37 | -0.544 | 0/7 | -49.4 | 1.33 | 0.7 | 7/7 | -21.3 | -21.1 | -39.0 vs -2.7 | -38.5 | -0.233 | 0/7 | -12.3 | -31.7 |
| winning_nofill / N5 / c20 / nobuf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N5 / c20 / buf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N5 / exbest / nobuf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N5 / exbest / buf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N10 / c20 / nobuf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N10 / c20 / buf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N10 / exbest / nobuf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N10 / exbest / buf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N15 / c20 / nobuf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N15 / c20 / buf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N15 / exbest / nobuf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_nofill / N15 / exbest / buf / 1w / eq | 7 | 205 | -77.9 | -0.38 | -0.552 | 0/7 | -51.6 | 1.33 | 0.7 | 7/7 | -22.5 | -23.6 | -41.0 vs -2.7 | -39.8 | -0.239 | 0/7 | -12.9 | -33.6 |
| winning_fill / N5 / c20 / nobuf / 1w / cap2R | 7 | 777 | -82.0 | -0.105 | -0.173 | 3/7 | -72.4 | 4.33 | 4.6 | 2/7 | -17.8 | -15.9 | -11.9 vs -2.7 | -29.5 | -0.041 | 3/7 | -2.5 | -5.4 |
| contender / N5 / c20 / nobuf / 1w / cap2R | 7 | 798 | -87.8 | -0.11 | -0.177 | 3/7 | -78.3 | 4.33 | 4.6 | 2/7 | -17.9 | -15.9 | -12.6 vs -2.7 | -32.3 | -0.043 | 3/7 | -4.5 | -5.9 |
| contender / N5 / c20 / buf / 1w / cap2R | 7 | 647 | -88.0 | -0.136 | -0.216 | 4/7 | -78.3 | 2.33 | 3.4 | 2/7 | -14.2 | -10.2 | -15.0 vs -2.7 | -32.4 | -0.055 | 4/7 | 2.1 | -6.6 |
| contender / N10 / c20 / buf / 1w / cap2R | 7 | 921 | -91.8 | -0.1 | -0.156 | 2/7 | -78.3 | 3.83 | 4.9 | 5/7 | -14.6 | -18.1 | -12.7 vs -2.7 | -36.2 | -0.042 | 2/7 | -7.0 | -6.5 |
| winning_fill / N10 / c20 / buf / 1w / cap2R | 7 | 926 | -96.4 | -0.104 | -0.16 | 2/7 | -82.9 | 4.17 | 5.0 | 5/7 | -16.1 | -20.8 | -13.2 vs -2.7 | -37.8 | -0.043 | 2/7 | -7.4 | -6.6 |
| winning_fill / N5 / c20 / buf / 1w / cap2R | 7 | 661 | -96.9 | -0.147 | -0.226 | 4/7 | -73.6 | 2.67 | 3.4 | 2/7 | -18.0 | -13.0 | -16.1 vs -2.7 | -45.3 | -0.074 | 4/7 | 1.0 | -8.2 |
| winning_fill / N5 / c20 / buf / 1w / eq | 7 | 726 | -100.0 | -0.138 | -0.209 | 4/7 | -85.5 | 2.67 | 3.4 | 2/7 | -14.9 | -6.1 | -17.0 vs -2.7 | -39.5 | -0.06 | 4/7 | 5.1 | -8.2 |
| contender / N5 / exbest / nobuf / 1w / eq | 7 | 882 | -103.4 | -0.117 | -0.177 | 2/7 | -82.7 | 5.0 | 4.6 | 2/7 | -21.0 | -26.8 | -14.3 vs -2.7 | -46.0 | -0.056 | 2/7 | -15.4 | -8.0 |
| winning_fill / N5 / exbest / nobuf / 1w / eq | 7 | 882 | -103.4 | -0.117 | -0.177 | 2/7 | -82.7 | 5.0 | 4.6 | 2/7 | -21.0 | -26.8 | -14.3 vs -2.7 | -46.0 | -0.056 | 2/7 | -15.4 | -8.0 |
| contender / N5 / exbest / buf / 1w / eq | 7 | 788 | -108.1 | -0.137 | -0.202 | 4/7 | -80.9 | 3.0 | 3.6 | 2/7 | -14.8 | -10.2 | -16.3 vs -2.7 | -50.7 | -0.07 | 4/7 | -2.2 | -8.6 |
| winning_fill / N5 / c20 / buf / 2w / eq | 7 | 699 | -109.1 | -0.156 | -0.232 | 3/7 | -56.7 | 4.0 | 3.2 | 1/4 | -26.9 | -23.6 | -14.6 vs -2.7 | -68.0 | -0.103 | 3/7 | -15.2 | -8.8 |
| winning_fill / N5 / exbest / buf / 1w / eq | 7 | 793 | -112.7 | -0.142 | -0.207 | 4/7 | -85.5 | 3.33 | 3.7 | 2/7 | -16.2 | -13.0 | -16.9 vs -2.7 | -52.2 | -0.071 | 4/7 | -2.7 | -8.8 |
| contender / N10 / c20 / nobuf / 1w / cap2R | 7 | 1179 | -116.7 | -0.099 | -0.139 | 2/7 | -90.7 | 7.17 | 6.9 | 5/7 | -26.0 | -29.1 | -14.5 vs -2.7 | -53.9 | -0.048 | 2/7 | -15.2 | -7.6 |
| winning_fill / N10 / c20 / nobuf / 1w / cap2R | 7 | 1179 | -116.7 | -0.099 | -0.139 | 2/7 | -90.7 | 7.17 | 6.9 | 5/7 | -26.0 | -29.1 | -14.5 vs -2.7 | -53.9 | -0.048 | 2/7 | -15.2 | -7.6 |
| contender / N15 / c20 / buf / 1w / cap2R | 7 | 1101 | -130.3 | -0.118 | -0.163 | 1/7 | -77.1 | 6.0 | 6.4 | 6/7 | -25.3 | -34.2 | -15.5 vs -2.7 | -71.6 | -0.069 | 1/7 | -23.0 | -9.7 |
| winning_fill / N15 / c20 / buf / 1w / cap2R | 7 | 1101 | -130.3 | -0.118 | -0.163 | 1/7 | -77.1 | 6.0 | 6.4 | 6/7 | -25.3 | -34.2 | -15.5 vs -2.7 | -71.6 | -0.069 | 1/7 | -23.0 | -9.7 |
| contender / N15 / c20 / nobuf / 1w / cap2R | 7 | 1342 | -178.9 | -0.133 | -0.17 | 1/7 | -141.6 | 8.0 | 7.9 | 6/7 | -21.5 | -25.7 | -19.8 vs -2.7 | -81.6 | -0.066 | 1/7 | -13.3 | -10.6 |
| winning_fill / N15 / c20 / nobuf / 1w / cap2R | 7 | 1342 | -178.9 | -0.133 | -0.17 | 1/7 | -141.6 | 8.0 | 7.9 | 6/7 | -21.5 | -25.7 | -19.8 vs -2.7 | -81.6 | -0.066 | 1/7 | -13.3 | -10.6 |
| winning_fill / N5 / c20 / nobuf / 1w / eq | 7 | 1039 | -223.5 | -0.215 | -0.273 | 3/7 | -221.4 | 4.33 | 4.6 | 2/7 | -25.1 | -20.4 | -29.3 vs -2.7 | -24.5 | -0.031 | 3/7 | -2.8 | -5.6 |
| contender / N5 / c20 / buf / 1w / eq | 7 | 904 | -228.7 | -0.253 | -0.317 | 4/7 | -227.8 | 2.33 | 3.4 | 2/7 | -18.4 | -12.8 | -36.0 vs -2.7 | -26.7 | -0.041 | 4/7 | 6.2 | -6.7 |
| contender / N5 / c20 / nobuf / 1w / eq | 7 | 1062 | -229.8 | -0.216 | -0.273 | 3/7 | -227.8 | 4.33 | 4.6 | 2/7 | -22.6 | -20.1 | -29.7 vs -2.7 | -27.8 | -0.035 | 3/7 | -2.7 | -6.1 |
| contender / N10 / c20 / buf / 1w / eq | 7 | 1186 | -233.7 | -0.197 | -0.246 | 2/7 | -227.8 | 3.83 | 4.9 | 5/7 | -19.1 | -20.4 | -28.8 vs -2.7 | -31.7 | -0.034 | 2/7 | -3.0 | -6.6 |
| winning_fill / N10 / c20 / buf / 1w / eq | 7 | 1191 | -238.3 | -0.2 | -0.249 | 2/7 | -232.5 | 4.17 | 5.0 | 5/7 | -20.5 | -23.7 | -29.2 vs -2.7 | -33.2 | -0.036 | 2/7 | -3.5 | -6.8 |
| contender / N5 / c20 / nobuf / 2w / eq | 7 | 1062 | -238.7 | -0.225 | -0.305 | 3/7 | -212.1 | 6.67 | 4.5 | 1/4 | -38.1 | -38.8 | -26.5 vs -2.7 | -39.1 | -0.048 | 3/7 | -16.9 | -5.4 |
| winning_fill / N5 / c20 / nobuf / 2w / eq | 7 | 1062 | -238.7 | -0.225 | -0.305 | 3/7 | -212.1 | 6.67 | 4.5 | 1/4 | -38.1 | -38.8 | -26.5 vs -2.7 | -39.1 | -0.048 | 3/7 | -16.9 | -5.4 |
| contender / N5 / c20 / buf / 2w / eq | 7 | 874 | -245.9 | -0.281 | -0.349 | 3/7 | -207.1 | 4.0 | 3.2 | 1/4 | -36.2 | -35.0 | -33.8 vs -2.7 | -60.1 | -0.095 | 3/7 | -15.1 | -8.0 |
| contender / N10 / c20 / nobuf / 1w / eq | 7 | 1464 | -254.0 | -0.174 | -0.213 | 2/7 | -239.4 | 7.17 | 6.9 | 5/7 | -31.9 | -36.4 | -29.3 vs -2.7 | -44.8 | -0.037 | 2/7 | -10.5 | -7.2 |
| winning_fill / N10 / c20 / nobuf / 1w / eq | 7 | 1464 | -254.0 | -0.174 | -0.213 | 2/7 | -239.4 | 7.17 | 6.9 | 5/7 | -31.9 | -36.4 | -29.3 vs -2.7 | -44.8 | -0.037 | 2/7 | -10.5 | -7.2 |
| contender / N10 / exbest / nobuf / 1w / eq | 7 | 1451 | -259.0 | -0.178 | -0.218 | 2/7 | -239.4 | 7.17 | 6.9 | 5/7 | -31.8 | -38.8 | -29.4 vs -2.7 | -49.7 | -0.042 | 2/7 | -13.8 | -7.8 |
| winning_fill / N10 / exbest / nobuf / 1w / eq | 7 | 1451 | -259.0 | -0.178 | -0.218 | 2/7 | -239.4 | 7.17 | 6.9 | 5/7 | -31.8 | -38.8 | -29.4 vs -2.7 | -49.7 | -0.042 | 2/7 | -13.8 | -7.8 |
| contender / N10 / exbest / buf / 1w / eq | 7 | 1235 | -265.2 | -0.215 | -0.263 | 2/7 | -240.7 | 4.83 | 5.1 | 5/7 | -28.1 | -40.3 | -30.3 vs -2.7 | -57.1 | -0.059 | 2/7 | -16.0 | -9.3 |
| winning_fill / N10 / exbest / buf / 1w / eq | 7 | 1235 | -265.2 | -0.215 | -0.263 | 2/7 | -240.7 | 4.83 | 5.1 | 5/7 | -28.1 | -40.3 | -30.3 vs -2.7 | -57.1 | -0.059 | 2/7 | -16.0 | -9.3 |
| contender / N15 / c20 / buf / 1w / eq | 7 | 1382 | -268.2 | -0.194 | -0.237 | 1/7 | -226.6 | 6.0 | 6.4 | 6/7 | -28.7 | -35.9 | -29.2 vs -2.7 | -63.1 | -0.056 | 1/7 | -18.9 | -9.3 |
| winning_fill / N15 / c20 / buf / 1w / eq | 7 | 1382 | -268.2 | -0.194 | -0.237 | 1/7 | -226.6 | 6.0 | 6.4 | 6/7 | -28.7 | -35.9 | -29.2 vs -2.7 | -63.1 | -0.056 | 1/7 | -18.9 | -9.3 |
| contender / N15 / exbest / buf / 1w / eq | 7 | 1438 | -270.4 | -0.188 | -0.229 | 1/7 | -240.7 | 6.5 | 6.6 | 6/7 | -32.4 | -39.5 | -29.7 vs -2.7 | -62.3 | -0.053 | 1/7 | -14.8 | -9.1 |
| winning_fill / N15 / exbest / buf / 1w / eq | 7 | 1438 | -270.4 | -0.188 | -0.229 | 1/7 | -240.7 | 6.5 | 6.6 | 6/7 | -32.4 | -39.5 | -29.7 vs -2.7 | -62.3 | -0.053 | 1/7 | -14.8 | -9.1 |
| contender / N5 / exbest / nobuf / 2w / eq | 7 | 1009 | -290.2 | -0.288 | -0.346 | 2/7 | -212.1 | 7.33 | 4.5 | 1/4 | -46.2 | -50.4 | -34.7 vs -2.7 | -90.7 | -0.12 | 2/7 | -32.5 | -10.8 |
| winning_fill / N5 / exbest / nobuf / 2w / eq | 7 | 1009 | -290.2 | -0.288 | -0.346 | 2/7 | -212.1 | 7.33 | 4.5 | 1/4 | -46.2 | -50.4 | -34.7 vs -2.7 | -90.7 | -0.12 | 2/7 | -32.5 | -10.8 |
| contender / N5 / exbest / buf / 2w / eq | 7 | 1150 | -322.3 | -0.28 | -0.331 | 3/7 | -270.2 | 4.67 | 3.8 | 1/4 | -41.0 | -43.9 | -42.2 vs -2.7 | -62.1 | -0.078 | 3/7 | -24.4 | -7.7 |
| winning_fill / N5 / exbest / buf / 2w / eq | 7 | 1150 | -322.3 | -0.28 | -0.331 | 3/7 | -270.2 | 4.67 | 3.8 | 1/4 | -41.0 | -43.9 | -42.2 vs -2.7 | -62.1 | -0.078 | 3/7 | -24.4 | -7.7 |
| contender / N15 / c20 / nobuf / 1w / eq | 7 | 1723 | -351.1 | -0.204 | -0.238 | 1/7 | -325.2 | 8.0 | 7.9 | 6/7 | -27.4 | -32.9 | -33.4 vs -2.7 | -89.4 | -0.064 | 1/7 | -7.0 | -11.9 |
| contender / N15 / exbest / nobuf / 1w / eq | 7 | 1723 | -351.1 | -0.204 | -0.238 | 1/7 | -325.2 | 8.0 | 7.9 | 6/7 | -27.4 | -32.9 | -33.4 vs -2.7 | -89.4 | -0.064 | 1/7 | -7.0 | -11.9 |
| winning_fill / N15 / c20 / nobuf / 1w / eq | 7 | 1723 | -351.1 | -0.204 | -0.238 | 1/7 | -325.2 | 8.0 | 7.9 | 6/7 | -27.4 | -32.9 | -33.4 vs -2.7 | -89.4 | -0.064 | 1/7 | -7.0 | -11.9 |
| winning_fill / N15 / exbest / nobuf / 1w / eq | 7 | 1723 | -351.1 | -0.204 | -0.238 | 1/7 | -325.2 | 8.0 | 7.9 | 6/7 | -27.4 | -32.9 | -33.4 vs -2.7 | -89.4 | -0.064 | 1/7 | -7.0 | -11.9 |
| contender / N10 / c20 / nobuf / 2w / eq | 7 | 1710 | -466.2 | -0.273 | -0.324 | 2/7 | -434.7 | 9.67 | 6.8 | 3/4 | -40.1 | -45.6 | -47.5 vs -2.7 | -42.4 | -0.037 | 2/7 | -28.8 | -5.5 |
| winning_fill / N10 / c20 / nobuf / 2w / eq | 7 | 1710 | -466.2 | -0.273 | -0.324 | 2/7 | -434.7 | 9.67 | 6.8 | 3/4 | -40.1 | -45.6 | -47.5 vs -2.7 | -42.4 | -0.037 | 2/7 | -28.8 | -5.5 |
| contender / N10 / c20 / buf / 2w / eq | 7 | 1603 | -467.2 | -0.291 | -0.348 | 2/7 | -436.6 | 6.33 | 5.2 | 3/4 | -34.8 | -41.9 | -48.6 vs -2.7 | -42.4 | -0.041 | 2/7 | -22.3 | -5.9 |
| winning_fill / N10 / c20 / buf / 2w / eq | 7 | 1603 | -467.2 | -0.291 | -0.348 | 2/7 | -436.6 | 6.33 | 5.2 | 3/4 | -34.8 | -41.9 | -48.6 vs -2.7 | -42.4 | -0.041 | 2/7 | -22.3 | -5.9 |
| contender / N10 / exbest / nobuf / 2w / eq | 7 | 1697 | -471.1 | -0.278 | -0.33 | 2/7 | -434.7 | 9.67 | 6.8 | 3/4 | -40.0 | -47.6 | -47.6 vs -2.7 | -47.3 | -0.042 | 2/7 | -31.4 | -6.0 |
| winning_fill / N10 / exbest / nobuf / 2w / eq | 7 | 1697 | -471.1 | -0.278 | -0.33 | 2/7 | -434.7 | 9.67 | 6.8 | 3/4 | -40.0 | -47.6 | -47.6 vs -2.7 | -47.3 | -0.042 | 2/7 | -31.4 | -6.0 |
| contender / N15 / c20 / nobuf / 2w / eq | 7 | 1792 | -477.4 | -0.266 | -0.315 | 1/7 | -434.7 | 10.67 | 8.0 | 3/4 | -40.7 | -47.3 | -47.7 vs -2.7 | -53.6 | -0.044 | 1/7 | -31.1 | -6.6 |
| contender / N15 / exbest / nobuf / 2w / eq | 7 | 1792 | -477.4 | -0.266 | -0.315 | 1/7 | -434.7 | 10.67 | 8.0 | 3/4 | -40.7 | -47.3 | -47.7 vs -2.7 | -53.6 | -0.044 | 1/7 | -31.1 | -6.6 |
| winning_fill / N15 / c20 / nobuf / 2w / eq | 7 | 1792 | -477.4 | -0.266 | -0.315 | 1/7 | -434.7 | 10.67 | 8.0 | 3/4 | -40.7 | -47.3 | -47.7 vs -2.7 | -53.6 | -0.044 | 1/7 | -31.1 | -6.6 |
| winning_fill / N15 / exbest / nobuf / 2w / eq | 7 | 1792 | -477.4 | -0.266 | -0.315 | 1/7 | -434.7 | 10.67 | 8.0 | 3/4 | -40.7 | -47.3 | -47.7 vs -2.7 | -53.6 | -0.044 | 1/7 | -31.1 | -6.6 |
| contender / N15 / exbest / buf / 2w / eq | 7 | 1776 | -481.2 | -0.271 | -0.32 | 1/7 | -434.7 | 8.67 | 6.5 | 3/4 | -41.3 | -48.1 | -47.7 vs -2.7 | -57.4 | -0.048 | 1/7 | -32.2 | -7.0 |
| winning_fill / N15 / exbest / buf / 2w / eq | 7 | 1776 | -481.2 | -0.271 | -0.32 | 1/7 | -434.7 | 8.67 | 6.5 | 3/4 | -41.3 | -48.1 | -47.7 vs -2.7 | -57.4 | -0.048 | 1/7 | -32.2 | -7.0 |
| contender / N15 / c20 / buf / 2w / eq | 7 | 1669 | -493.1 | -0.295 | -0.35 | 1/7 | -434.7 | 8.67 | 6.5 | 3/4 | -41.6 | -50.9 | -47.8 vs -2.7 | -69.3 | -0.063 | 1/7 | -35.8 | -8.2 |
| winning_fill / N15 / c20 / buf / 2w / eq | 7 | 1669 | -493.1 | -0.295 | -0.35 | 1/7 | -434.7 | 8.67 | 6.5 | 3/4 | -41.6 | -50.9 | -47.8 vs -2.7 | -69.3 | -0.063 | 1/7 | -35.8 | -8.2 |
| contender / N10 / exbest / buf / 2w / eq | 7 | 1550 | -518.7 | -0.335 | -0.374 | 2/7 | -436.6 | 7.0 | 5.2 | 3/4 | -41.8 | -53.1 | -60.0 vs -2.7 | -94.0 | -0.096 | 2/7 | -37.3 | -11.2 |
| winning_fill / N10 / exbest / buf / 2w / eq | 7 | 1550 | -518.7 | -0.335 | -0.374 | 2/7 | -436.6 | 7.0 | 5.2 | 3/4 | -41.8 | -53.1 | -60.0 vs -2.7 | -94.0 | -0.096 | 2/7 | -37.3 | -11.2 |

Name = level | N | rank | buffer | rebalance | weighting. Files: prereg.json, index_test.py, report.py, results.json.

Educational only — not financial advice.
