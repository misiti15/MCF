Educational only — not financial advice

# GY-REVIEW 1219 — Workbench results (scored after PREREG.md, commit 6bc0ed4f2d)

**How it was tested (engine labels, ENG1-A).** E1 = the WB-TOP30-1204 lab-frame engine, unchanged (each parent's live module + live Graveyard
YAML block, raw qualifying bars -> first-hit chain -> 1-minute exit walk -> LR8-basis costs + borrow -> the testing book as live since 12-02).
CHECK = E1 replay of the live sessions after the fit half through **2026-12-18** (engine disk extended 12-04..12-18 from the session packs, 12-15
re-read GET-only from Alpaca, see PREREG.md); 2Y = E1 2-year backtest 2024-10-01..2026-10-08, locked block never read. Clean windows (round-5 bench,
read-only cache): T3 = 2021-01-04..2022-12-30, T2 = 2023-01-03..2024-09-13, LIVE-L costs decide (LR8 alongside). Columns: n / avg R / avg R w/o best
day / worst day R (T3/T2: n / avg / w/o best day / day t). Rule-change context: CHECK sessions span 11-20 footrace / stop rounding, 12-02 ARENA U2
(-2R latch, 100 lots), 12-03 halt scale (research/ledger.jsonl); the replay applies the 12-02 book to parent and copy alike.

**Configurations tried: 148 (FIT screen) + 5 parent-only 2-year runs. Copies: 10. Workbench-rule passes: 3. Passing the T3/T2 deploy bar too: 0. Nothing deployed; no PR.**

| Parent | role | copy | part changed (one gate step) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | T3 copy (LIVE-L) | T2 copy (LIVE-L) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `NS5-sma50-flush-oversold-long` | promise | `WB1` | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 52 / +0.099 / -0.040 / -6.8 | 16 / +0.360 / +0.272 / -2.1 | 915 / +0.022 / +0.006 / -21.6 | 577 / -0.037 / -0.053 / -16.3 | – | – | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `NS5-sma50-flush-oversold-long` | promise | `WB2` | day range so far <= 1.2 daily ATR | 52 / +0.099 / -0.040 / -6.8 | 48 / +0.045 / -0.119 / -6.8 | 915 / +0.022 / +0.006 / -21.6 | 769 / -0.003 / -0.023 / -20.5 | – | – | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |
| `CWT13-vwapstretch-z075-short` | promise | `WB1` | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 49 / +0.356 / +0.221 / -3.1 | 12 / +0.537 / +0.452 / -1.1 | 1247 / -0.067 / -0.085 / -9.3 | 720 / -0.099 / -0.111 / -7.1 | – | – | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `CWT13-vwapstretch-z075-short` | promise | `WB2` | daily ATR <= 4% of price (skip the wildest names) | 49 / +0.356 / +0.221 / -3.1 | 35 / +0.309 / +0.044 / -2.1 | 1247 / -0.067 / -0.085 / -9.3 | 1014 / -0.074 / -0.095 / -10.2 | – | – | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |
| `GEN-261027-09-ORBfailDn-Gapge2-Slope6ge0p03-LAM-BRvwlt0p5-t05s05-short` | archive | `WB1` | tighten breadth < 0.5 -> 0.4 (0.10) | 26 / -0.161 / -0.469 / -3.5 | 15 / -0.162 / -0.688 / -3.5 | 1275 / +0.049 / +0.005 / -23.7 | 759 / +0.009 / -0.074 / -14.8 | – | – | **FAIL (check: FAIL w/o-best; 2y: FAIL avgR w/o-best)** |
| `GEN-261027-09-ORBfailDn-Gapge2-Slope6ge0p03-LAM-BRvwlt0p5-t05s05-short` | archive | `WB2` | tighten gap >= 2 -> 2.4 (20%) | 26 / -0.161 / -0.469 / -3.5 | 17 / -0.012 / -0.222 / -2.3 | 1275 / +0.049 / +0.005 / -23.7 | 1040 / +0.054 / +0.007 / -23.5 | 300 / -0.061 / -0.092 / t -0.69 (LR8 +0.015) | 154 / -0.043 / -0.099 / t -0.44 (LR8 +0.036) | **PASS (Workbench rule) but FAILS the T3/T2 deploy bar** |
| `GEN-261023-05-NewLOD-SMA20dlem0p94-ORLdistlem0p24-PM-BRopgt0p65-hold-long` | archive | `WB1` | SPY from open on the trade's side by >= 0.3% (long: >= +0.3; short: <= -0.3) | 15 / +0.096 / -0.393 / -2.1 | 15 / +0.096 / -0.393 / -2.1 | 379 / +0.038 / -0.014 / -9.9 | 286 / +0.007 / -0.017 / -9.9 | – | – | **FAIL (check: PASS; 2y: FAIL avgR)** |
| `GEN-261023-05-NewLOD-SMA20dlem0p94-ORLdistlem0p24-PM-BRopgt0p65-hold-long` | archive | `WB2` | tighten breadth_open > 0.65 -> 0.7 (0.05) | 15 / +0.096 / -0.393 / -2.1 | 13 / +0.272 / -0.064 / -0.6 | 379 / +0.038 / -0.014 / -9.9 | 221 / +0.058 / +0.013 / -7.3 | 186 / +0.037 / -0.060 / t +0.27 (LR8 +0.106) | 117 / +0.247 / +0.144 / t +1.42 (LR8 +0.308) | **PASS (Workbench rule) but FAILS the T3/T2 deploy bar** |
| `GEN-261023-03-RSI5le13-VWAPatrlem0p34-OPEN-BRvwgt0p6-holdtr-short` | archive | `WB1` | tighten rsi5 <= 13 -> 11.7 (10%) | 35 / -0.680 / -0.735 / -8.3 | 34 / -0.700 / -0.757 / -9.5 | 1736 / -0.011 / -0.046 / -25.4 | 1664 / -0.010 / -0.044 / -24.3 | – | – | **FAIL (check: FAIL avgR worst-day; 2y: PASS)** |
| `GEN-261023-03-RSI5le13-VWAPatrlem0p34-OPEN-BRvwgt0p6-holdtr-short` | archive | `WB2` | no Monday entries | 35 / -0.680 / -0.735 / -8.3 | 33 / -0.654 / -0.712 / -8.3 | 1736 / -0.011 / -0.046 / -25.4 | 1449 / +0.008 / -0.033 / -25.4 | 649 / -0.311 / -0.340 / t -4.92 (LR8 -0.257) | 617 / -0.124 / -0.147 / t -1.90 (LR8 -0.070) | **PASS (Workbench rule) but FAILS the T3/T2 deploy bar** |

## Parents on every leg (E1; T3/T2 LIVE-L, LR8 in brackets)

| Parent | role | live (all accounts, n / R) | CHECK (E1 replay) | 2Y (E1 backtest) | T3 | T2 |
|---|---|---|---|---|---|---|
| `NS5-sma50-flush-oversold-long` | promise | 82 / -4.6R | 52 / +0.099 / -0.040 / -6.8 | 915 / +0.022 / +0.006 / -21.6 | – | – |
| `CWT13-vwapstretch-z075-short` | promise | 69 / -1.4R | 49 / +0.356 / +0.221 / -3.1 | 1247 / -0.067 / -0.085 / -9.3 | – | – |
| `NM-RWR1-exh150-gapdn-spyup-pm-short` | promise | 75 / -30.4R | 11 / +0.006 / -0.170 / -1.3 | 484 / +0.133 / +0.095 / -3.1 | – | – |
| `GEN-261027-09-ORBfailDn-Gapge2-Slope6ge0p03-LAM-BRvwlt0p5-t05s05-short` | archive | 66 / -26.1R | 26 / -0.161 / -0.469 / -3.5 | 1275 / +0.049 / +0.005 / -23.7 | 412 / -0.113 / -0.140 / t -1.24 (LR8 -0.039) | 211 / -0.103 / -0.150 / t -1.15 (LR8 -0.023) |
| `GEN-261023-05-NewLOD-SMA20dlem0p94-ORLdistlem0p24-PM-BRopgt0p65-hold-long` | archive | 79 / -30.3R | 15 / +0.096 / -0.393 / -2.1 | 379 / +0.038 / -0.014 / -9.9 | 237 / +0.096 / +0.026 / t +0.84 (LR8 +0.163) | 145 / +0.159 / +0.073 / t +1.09 (LR8 +0.220) |
| `GEN-261023-03-RSI5le13-VWAPatrlem0p34-OPEN-BRvwgt0p6-holdtr-short` | archive | 61 / -22.9R | 35 / -0.680 / -0.735 / -8.3 | 1736 / -0.011 / -0.046 / -25.4 | 823 / -0.301 / -0.323 / t -5.36 (LR8 -0.247) | 777 / -0.150 / -0.169 / t -2.64 (LR8 -0.096) |
| `GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long` | archive-parent-only | 151 / -34.9R | 34 / -0.145 / -0.178 / -2.2 | 1119 / +0.040 / +0.009 / -19.8 | – | – |
| `GEN-261019-07-VolRatioge2-UpWickge0p59-DayRngVsPrevge1p5-LATE-SPYgt0p5-t05s1-long` | archive-parent-only | 120 / -22.0R | 33 / -0.088 / -0.114 / -1.8 | 1102 / +0.042 / +0.016 / -7.1 | – | – |
| `GEN-261023-04-EMAdChglem0p028-PDHdistle0p074-EMAdifflem0p46-PM-QQQltm0p6-t1s1-long` | archive-parent-only | 105 / -39.5R | 30 / -0.287 / -0.355 / -4.3 | 601 / +0.076 / +0.055 / -17.0 | – | – |
| `GEN-261021-02-BarRngATRge0p14-PDLdistlem0p045-OPEN-SPYgt0p5-t1s1-long` | promise-parent-only | 491 / -71.7R | 305 / -0.366 / -0.493 / -79.9 | 2117 / +0.101 / +0.057 / -59.0 | – | – |
| `GEN-261019-06-VWAPxUp-EMAdiffge0p29-PM-SPYgt0p5-holdtr-long` | promise-parent-only | 106 / -4.6R | 58 / +0.581 / +0.222 / -0.7 | 1126 / +0.114 / +0.028 / -30.9 | – | – |

Engine vs live (coverage): the E1 lab universe is 1,226 symbols and its book is the testing book as of 12-02, so E1 trade counts differ from live
(e.g. NS5 CHECK 52 E1 trades vs 46 live; GEN-261021-02 305 vs 186; NM-RWR1 FIT 126 vs 65 live). Parent and copy always share the identical pipeline.

## Read
- **New Promise, copies allowed (small losing parents, < 100 live trades):** NS5-sma50-flush-oversold-long (Big Loser Flush Buy) — WB1 *skip SPY >= 0.3%
  against the trade* beats the parent on CHECK (+0.360 vs +0.099, 16 trades) but loses on 2Y (-0.037 vs +0.022): FAIL; WB2 *day range <= 1.2 ATR* fails
  both. CWT13-vwapstretch-z075-short — WB1 (same SPY gate) wins CHECK on 12 trades but is worse on 2Y (-0.099 vs -0.067); WB2 *ATR <= 4%* fails CHECK.
  NM-RWR1-exh150-gapdn-spyup-pm-short — no gate met the pick rule on FIT (its FIT half is dominated by one -58R E1 day, 11-25); no copy.
  Parent 2Y: NS5 +0.022, CWT13 -0.067, NM-RWR1 +0.133.
- **New Promise under C3-WB (teardown + parent 2Y only):** GEN-261021-02 Open Below-Prior-Low Buy (491 live trades, -71.7R; one -52.6R day) 2Y +0.101
  (w/o best +0.057) but CHECK -0.366 on 305 E1 trades; GEN-261019-06 PM VWAP Reclaim Buy (106, -4.6R) 2Y +0.114 (w/o best +0.028), CHECK +0.581.
  Teardown: GEN-261021-02 loses on SPY flat/down days (202 trades -112R) and wins on SPY-up days (289 +40R); GEN-261019-06 makes its money in the
  13:00 hour (67 trades +9.8R) and gives it back after 14:00 (38 trades -14.4R). Both are noted for a later gate round if C3-WB ever allows it.
- **New archive candidates, small parents (diagnosis + 2 copies):** GEN-261027-09 — WB2 *gap >= 2.4%* meets the Workbench rule (CHECK -0.012 vs
  -0.161; 2Y +0.055 vs +0.049) but is negative on T3 (-0.061) and T2 (-0.043); parent 2Y POSITIVE (+0.049) -> archive condition not met -> HOLD.
  GEN-261023-05 — WB2 *breadth_open > 0.70* meets the rule (CHECK +0.272 vs +0.096 on 13 trades; 2Y +0.058 vs +0.038), T2 +0.247 / w/o best +0.144
  but T3 avg R w/o best day -0.060 (avg +0.037): fails the deploy bar; parent 2Y POSITIVE (+0.038; T3 +0.096, T2 +0.159) -> HOLD.
  GEN-261023-03 — WB2 *no Monday entries* meets the rule (CHECK -0.654 vs -0.680; 2Y +0.008 vs -0.011) but T3 -0.311 / T2 -0.124; WB1 fails CHECK.
  **Parent negative on every backtest (2Y -0.011, w/o best -0.046; T3 -0.301; T2 -0.150) and no copy passes -> archive-ready (owner's yes).**
- **New archive candidates under C3-WB (diagnosis + parent 2Y only):** GEN-261026-06 2Y +0.040, GEN-261019-07 2Y +0.042, GEN-261023-04 2Y +0.076:
  all positive -> HOLD.
- Families (Remedies rule): one gate step per copy (10 copies): market state (SPY) 3 copies (0 deploy passes), module-threshold tightening 3 (gap
  rule pass; breadth / rsi5 fail), breadth_open 1 (rule pass), day range 1, ATR 1, weekday 1 (rule pass). 3 rule passes, 0 deploy passes.

Teardown files: diag/<setup>.json (E1 helpers on the live record, all accounts: component tables, 5 worst / 5 best trades with MFE / MAE, per-day table,
best day vs losing days) for the 11 engine parents, and gy_teardown.json (Graveyard-period record only, every Promise / archive setup). Educational only — not financial advice
