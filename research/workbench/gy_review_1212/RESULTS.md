Educational only — not financial advice

# GY-REVIEW 1212 — Workbench results (scored after PREREG.md, commit 1ca676e777)

**How it was tested (engine labels, ENG1-A).** E1 = the WB-TOP30-1204 lab-frame engine, unchanged (each parent's live module + live Graveyard
YAML block, raw qualifying bars -> first-hit chain -> 1-minute exit walk -> LR8-basis costs + borrow -> the testing book as live since 12-02).
CHECK = E1 replay of the live sessions after the fit half through **2026-12-11** (engine disk extended 12-04..12-11 from the session packs, see
PREREG.md); 2Y = E1 2-year backtest 2024-10-01..2026-10-08, locked block never read. Clean windows (round-5 bench, read-only cache): T3 =
2021-01-04..2022-12-30, T2 = 2023-01-03..2024-09-13, LIVE-L costs decide (LR8 alongside). Columns: n / avg R / avg R w/o best day / worst day R
(T3/T2: n / avg / w/o best day / day t). Rule-change context: CHECK sessions span 11-20 footrace / stop rounding, 12-02 ARENA U2 (-2R latch,
100 lots), 12-03 halt scale (research/ledger.jsonl); the replay applies the 12-02 book to parent and copy alike, so no rule change separates them.

**Engine note (disclosed).** The first scoring pass had no 1-minute bars after 12-03 (a leftover `NEWCUT = 9999-12-31` line in the 1204 evalx
overrode the cutover), so trades on 12-04..12-11 had no exits. It was fixed (code/evalx_gy1212.py) and everything re-scored; the FIT screen and
the pre-registered copies were not affected (all FIT halves end by 11-30). The verdicts below are from the corrected run only.

**Configurations tried: 88 (FIT screen) + 3 parent-only 2-year runs. Copies: 6. Workbench-rule passes: 2. Passing the T3/T2 deploy bar too: 0. Nothing deployed; no PR.**

| Parent | role | copy | part changed (one gate step) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | T3 copy (LIVE-L) | T2 copy (LIVE-L) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long` | promise | `WB1` | tighten breadth_open < 0.5 -> 0.4 (0.10) | 32 / -0.182 / -0.277 / -3.4 | 29 / -0.197 / -0.276 / -3.4 | 1743 / +0.062 / +0.020 / -32.4 | 1084 / +0.033 / -0.047 / -32.4 | 736 / -0.010 / -0.045 / t -0.2 (LR8 +0.064) | 194 / -0.151 / -0.171 / t -2.4 (LR8 -0.080) | **FAIL (check: FAIL avgR; 2y: FAIL avgR w/o-best)** |
| `GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long` | promise | `WB2` | tighten ret3_atr <= -0.12 -> -0.144 (20%) | 32 / -0.182 / -0.277 / -3.4 | 16 / +0.154 / +0.079 / -0.6 | 1743 / +0.062 / +0.020 / -32.4 | 1322 / +0.079 / +0.016 / -31.8 | 726 / -0.003 / -0.043 / t -0.1 (LR8 +0.074) | 194 / -0.134 / -0.147 / t -2.5 (LR8 -0.061) | **PASS (Workbench rule) but FAILS the T3/T2 deploy bar** |
| `NM-ETF-late-dip-di-long-WB4` | promise | `WB1` | entry on the trade side of VWAP (short below VWAP; long above) | 17 / +0.106 / -0.099 / -1.9 | 13 / +0.116 / -0.198 / -1.9 | 674 / +0.134 / +0.098 / -5.5 | 348 / +0.138 / +0.130 / -2.6 | 534 / +0.014 / +0.002 / t +0.2 (LR8 +0.094) | 166 / -0.145 / -0.165 / t -1.9 (LR8 -0.069) | **FAIL (check: FAIL w/o-best; 2y: PASS)** |
| `NM-ETF-late-dip-di-long-WB4` | promise | `WB2` | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 17 / +0.106 / -0.099 / -1.9 | 10 / +0.378 / +0.222 / +0.1 | 674 / +0.134 / +0.098 / -5.5 | 330 / +0.127 / +0.107 / -2.8 | 533 / -0.066 / -0.083 / t -1.2 (LR8 +0.011) | 224 / -0.062 / -0.077 / t -1.1 (LR8 +0.015) | **PASS (Workbench rule) but FAILS the T3/T2 deploy bar** |
| `GEN-261027-02-NewLOD-RSI14le35-Gapge2-PM-SPYup-holdtr-long` | archive | `WB1` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 18 / +0.149 / -0.098 / -2.2 | 7 / -0.159 / -0.489 / -2.1 | 524 / +0.113 / +0.085 / -6.6 | 290 / +0.160 / +0.137 / -6.2 | 105 / +0.095 / +0.049 / t +0.9 (LR8 +0.156) | 43 / +0.084 / +0.015 / t +0.5 (LR8 +0.142) | **FAIL (check: FAIL (only 7 trades: no evidence); 2y: PASS)** |
| `GEN-261027-02-NewLOD-RSI14le35-Gapge2-PM-SPYup-holdtr-long` | archive | `WB2` | window starts 30 min later (1330) | 18 / +0.149 / -0.098 / -2.2 | 12 / +0.023 / -0.204 / -1.2 | 524 / +0.113 / +0.085 / -6.6 | 375 / +0.062 / +0.039 / -6.8 | 153 / +0.106 / +0.076 / t +1.1 (LR8 +0.164) | 65 / +0.113 / -0.014 / t +0.7 (LR8 +0.174) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |

## Parents on every leg (E1; T3/T2 LIVE-L, LR8 in brackets)

| Parent | role | CHECK (E1 replay) | 2Y (E1 backtest) | T3 | T2 |
|---|---|---|---|---|---|
| `GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long` | promise | 32 / -0.182 / -0.277 / -3.4 | 1743 / +0.062 / +0.020 / -32.4 | 1005 / -0.025 / -0.062 / t -0.5 (LR8 +0.049) | 259 / -0.131 / -0.146 / t -2.4 (LR8 -0.060) |
| `NM-ETF-late-dip-di-long-WB4` | promise | 17 / +0.106 / -0.099 / -1.9 | 674 / +0.134 / +0.098 / -5.5 | 1018 / -0.030 / -0.037 / t -0.8 (LR8 +0.046) | 331 / -0.094 / -0.106 / t -1.8 (LR8 -0.020) |
| `GEN-261027-02-NewLOD-RSI14le35-Gapge2-PM-SPYup-holdtr-long` | archive | 18 / +0.149 / -0.098 / -2.2 | 524 / +0.113 / +0.085 / -6.6 | 211 / +0.084 / +0.048 / t +0.9 (LR8 +0.140) | 83 / +0.086 / -0.014 / t +0.6 (LR8 +0.146) |
| `L3-gap-slope-fromopen-FD-WB4` | archive-parent-only | 97 / +0.012 / -0.072 / -5.0 | 2901 / -0.086 / -0.092 / -48.1 | 1360 / -0.100 / -0.112 / t -2.2 (LR8 -0.052) | 665 / -0.074 / -0.089 / t -1.6 (LR8 -0.035) |
| `MF4-h40-open-flowsell` | archive-parent-only | 92 / -0.130 / -0.166 / -9.3 | 1991 / -0.060 / -0.066 / -11.9 | 629 / -0.123 / -0.135 / t -3.4 (LR8 -0.046) | 540 / -0.235 / -0.247 / t -5.0 (LR8 -0.159) |
| `GEN-261029-03-MACDhlem0p12-Ret5mlem0p062-Gapge2-PM-QQQup-hold-long` | archive-parent-only | 255 / -0.019 / -0.148 / -15.5 | 4493 / +0.053 / +0.019 / -51.9 | 2151 / -0.025 / -0.105 / t -0.3 (LR8 +0.020) | 994 / -0.141 / -0.169 / t -2.2 (LR8 -0.097) |

Engine vs live (coverage): the E1 lab universe is 1,226 symbols, the live universe ~5,000, so E1 sees fewer trades on CHECK than live for setups
with low liquidity floors (GEN-261019-03: 32 E1 CHECK trades vs 50 live; GEN-261027-02: 18 vs 32). NM-ETF-WB4 (ETF list) matches well (17 vs 18).

## Read
- **GEN-261019-03 PM Sharp-Drop Buy (in uptrend)** (new Promise, +0.5R on 27 Graveyard trades). WB2 *ret3_atr <= -0.144* meets the Workbench
  rule (CHECK +0.155 vs -0.182 on 16 trades / 7 sessions, paired t +2.4; 2Y +0.079 vs +0.062) but is -0.003 (T3) / -0.134 (T2) after LIVE-L
  costs (parent -0.025 / -0.131): not deployable. Its live losses sit on SPY-down days (57 trades -14.5R) and in stops (23 trades -25.9R).
- **NM-ETF-late-dip-di-long-WB4** (new Promise, +2.1R on 10 Graveyard trades). WB2 *skip SPY >= 0.3% against the trade* meets the rule (CHECK
  +0.378 vs +0.106 on 10 trades / 4 sessions; 2Y +0.127 vs +0.134, within 0.01R) but is -0.066 / -0.062 on T3 / T2 (parent -0.030 / -0.094).
  Live: SPY-down days -20.6R on 34 trades vs flat/up days +9.0R on 27, the same failure the gate targets, but the clean windows do not confirm it.
- **GEN-261027-02 PM Gap-Up New-Low Buy (SPY up)** (archive candidate, -11.7R / 32 Graveyard trades). Both copies fail CHECK. Its parent is
  POSITIVE on every backtest (2Y +0.113, T3 +0.084, T2 +0.086 LIVE-L; w/o best day +0.085 / +0.048 / -0.014) while live is -0.386: the
  archive condition (parent 2-year negative) is not met -> HOLD. Live losses: 13:xx entries (45 trades -25.7R) and SPY-up days (48 trades -24.5R).
- **Archive candidates scored parent-only (C3-WB):** L3-gap-slope-fromopen-FD-WB4 2Y -0.086 (T3 -0.100, T2 -0.074) and MF4-h40-open-flowsell 2Y
  -0.060 (T3 -0.124, T2 -0.236): negative everywhere -> archive-ready for the owner. GEN-261029-03 2Y +0.053 (w/o best day +0.019; T3 -0.026,
  T2 -0.141) -> 2-year positive, archive condition not met -> HOLD.
- Families (Remedies rule): gate / threshold steps only this round (6 copies): module-threshold tightening 2 copies (1 rule pass), market state
  (SPY) 1 copy (1 rule pass), VWAP side 1, stretch from the open 1, later window 1 (0 passes). 0 of 6 cleared the T3/T2 bar; the one copy
  positive on both clean windows (GEN-261027-02-WB1, +0.095 / +0.084, w/o best day +0.049 / +0.015) lost on CHECK (7 trades, -0.159R).

Teardown files: diag/<setup>.json (E1 helpers on the live record, all accounts: component tables, 5 worst / 5 best trades with MFE / MAE, best day vs
losing days) for all 27 Promise / archive setups, and diag/gy_teardown.json (Graveyard-period record only). Educational only — not financial advice
