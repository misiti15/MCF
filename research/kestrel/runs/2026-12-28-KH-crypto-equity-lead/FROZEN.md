Educational only — not financial advice

# KH-03 Crypto → crypto-linked equities lead — FROZEN finalists (written before any holdout file is opened)

**In plain words.**
1. The primary test failed on the development block: after a 3-sigma one-minute bitcoin-fund (IBIT) shock, the 18
   crypto stocks drift +1.8 bp more than their beta over the next 15 minutes, day t +0.91 against a bar of 2.52.
2. Three of the 24 registered cells cleared the development bar (cells 7, 8, 22). All three are 2-8 bp before
   costs against a 6-18 bp round trip, and no registered trade form is above zero after costs.
3. Frozen for the single holdout run: **P0 (cell 2, by rule, reported as "failed on DEV"), cell 22 and cell 7.**
4. Nothing on the holdout block (2026-06-01..2026-12-23) has been opened, counted by outcome or scored.

Source of every number here: **bar study on 2-year history bars**, DEV sessions 2025-03-31..2026-05-21 (285 scored
sessions). Not Live trades, not the MCF backtest engine. Engine label for trade forms: "KH-03 bar-return event
study with costs". Costs: LR8 (`mcf.costs` formulas as copied in the KH-02 run's `lr8_cost_per_share`, the builder's
per-row columns) and LR8-strict = 2 × (1 cent + 1 bp) + 1.4 bp. No rule, setup, exit or config changed in the DEV
window by this run (research only), so no rule-change note applies to these bar-study numbers.

## 1. Reconciliation of the three analysts (DEV)

I re-scored the three frozen cells and their control rows with one script (`holdout/score_frozen.py --split dev`,
output `holdout/dev_results.json`) built from the analysts' own functions. It reproduces A, B and C.

| item | Analyst A | Analyst B | Analyst C | why they differ | number that stands |
|---|---|---|---|---|---|
| P0 avg (mean of day means), day t | +1.82 bp, +0.91 | +1.8, 0.91 | +1.83, +0.91 | C prices the hedge at the follower's exit minute on 27 rows (0.16%); builder / A at the window end | **+1.82 bp, t +0.91** (builder columns, A) |
| P0 best-day share | 20% | 26% | 20% | B ranks sessions by their mean and divides by the sum of day means; A and C use `mcf/analytics/robust.py` (session sums of event values) | **20%** (A / C) |
| P0 w/o best day / w/o top 2 | +1.39 / +1.11 | +1.4 / +1.0 | +1.40 / +1.12 | same reason: B drops days from the day-mean list, A / C from the event list | **+1.39 / +1.11** (A) |
| t + 5 entry (D9) w/o best / top 2, share | not scored | +1.4 / +1.0, 24% | not scored | B's day-mean form | per-event form: **+0.84 / +0.52, 29%**; avg +1.82 bp, t +0.86 unchanged |
| Cell 7 day t | +2.69 | n/a | +2.70 | the 27-row exit convention | **+2.69** |
| Cell 8 avg | +7.69 | n/a | +7.68 | same | +7.69 |
| Cell 22 day t | +3.03 | n/a | +3.04 | same | **+3.03** |
| MDE for P0 | 3.2 bp (placebo sd 20.3) | n/a | 5.0 bp (placebo sd 32.1) | A averages about 5.8 de-duplicated placebo minutes per placebo session; C takes one placebo minute per event, clustered like the events (about 3 a session). C's layout matches the test; A's own "realised" figure is also 5.0 | **5.0 bp** (C). Both: not underpowered (< 2 × low-tier cost 12.4 bp) |
| P0 follower-row cost, LR8-strict | 13.6 bp (mean over events), 13.0 (rows) | 13.1 bp (rows, mean) | 12.3 bp (rows, median) | different averages of the same column | rows mean **13.1 bp**; low tier 6.2, high tier 18.4 |
| D6 1x-fund control at P0 | not scored | n/a | −0.04 bp, t −0.39, n 752 | C needs all 3 funds (one event has 2); C's own grid values. Builder columns with all 3 funds: −0.03 bp, t −0.25 | **−0.03 bp, t −0.25, n 752 / 254** (builder columns; the frozen script) |
| D12 placebo excess at P0 | unpaired level −0.03 | n/a | −0.77 bp, t −0.30 | C's own grid values; builder columns give −0.78, t −0.31 | **−0.78 bp, t −0.31, n 625 / 241** |
| P0 events without a placebo | n/a | n/a | 128 | builder counted 126 with no kept placebo minute; 2 more have a minute but fewer than 3 valid followers there | **128** without a usable placebo value |
| D4 treasury group minimum | 2 followers | n/a | n/a | builder's count; PREREG general rule is 3 | descriptive only; labelled "min 2" |
| T1 / T2 trade forms | n/a | table in ANALYST_B.md | n/a | reproduced to 3 decimals | B |
| Capture C1 / C2 | n/a | n/a | recall 94 / 255, excess +0.006 (t +0.16); C2 lift −0.18 pts (t −1.48) | reproduced from the builder's tables | C (INFRA: catalogue overlap 57.7% < 60%) |

No disagreement changes a pass / fail. The three analysts agree on which cells clear the bar.

**DEV, the registered cells that matter (hedged drift, bp, before costs).** avg = mean of per-session means;
per event, w/o best day and w/o top 2 are per-event figures with sessions ranked by summed value (robust.py).

| cell | definition | n / sessions | avg | per event | w/o best day | w/o top 2 | best-day share | day t | clears DEV bar 2.52 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | IBIT 1m K3, STK, 5 min | 753 / 254 | +2.50 | +2.21 | +1.96 | +1.74 | 12% | +1.77 | no |
| **2 = P0** | IBIT 1m K3, STK, 15 min | 753 / 254 | +1.82 | +1.73 | +1.39 | +1.11 | 20% | +0.91 | **no** |
| 3 | IBIT 1m K3, STK, 30 min | 753 / 254 | +2.19 | +2.22 | +1.74 | +1.30 | 22% | +0.77 | no |
| **7** | IBIT 1m K4, STK, 5 min | 325 / 161 | +4.75 | +4.29 | +3.81 | +3.48 | 12% | +2.69 | **yes** |
| 8 | IBIT 1m K4, STK, 15 min | 325 / 161 | +7.69 | +4.52 | +3.81 | +3.12 | 16% | +2.67 | yes |
| 9 | IBIT 1m K4, STK, 30 min | 325 / 161 | +9.44 | +5.35 | +4.45 | +3.65 | 18% | +2.25 | no |
| 10 | IBIT 1m K4, MIN, 5 min | 325 / 161 | +5.18 | +4.94 | +4.43 | +4.05 | 12% | +2.18 | no |
| **22** | ETHA 1m K3, ETH set, 5 min | 832 / 262 | +2.98 | +2.25 | +2.10 | +1.98 | 7% | +3.03 | **yes** |

The other 16 cells are in ANALYST_A.md section 3 (day t −1.01 to +1.71; none clears).

## 2. Frozen cells (exact)

Shared by all three: shock per PREREG section 5 (sigma = median of the prior 20 sessions' 1-minute sd; shock bar
start 09:50-15:25 ET; refractory 31 minutes per definition); decision = close of bar t; entry = OPEN of the
follower's bar at t + 2 (else t + 3, else dropped), earliest 09:52; outcome = hedged drift
`side × [follower − b_T × trigger − b_S × SPY]` from the entry, betas from the prior 20 sessions; one shock = one
event = equal-weight mean over valid followers; long and short pooled by side, one-sided.

| frozen | cell | trigger and shock | follower set | horizon | min followers | why |
|---|---|---|---|---|---|---|
| **P0** | 2 | IBIT 1-minute, abs z >= 3 | STK (18 stocks: COIN, HOOD, CRCL, GLXY, FIGR, BLSH, MARA, RIOT, CLSK, HUT, CIFR, IREN, WULF, CORZ, BTDR, MSTR, BMNR, SBET) | 15 min | 3 | registered primary; always scored. **Failed the DEV bar** (t +0.91) |
| **F1** | 22 | ETHA 1-minute, abs z >= 3 | ETH (BMNR, SBET, ETHU, COIN, HOOD) | 5 min | 2 | highest DEV day t (+3.03) |
| **F2** | 7 | IBIT 1-minute, abs z >= 4 | STK | 5 min | 3 | next highest (+2.69) |

Cell 8 (t +2.67) also cleared the bar but shares cell 7's follower set and events; the rule allows one cell per
follower set and takes the higher t. It is not frozen and will not be scored on the holdout. Nothing exploratory
(EX long 30 minutes, the treasury group, any group / side cut) is frozen; those rows cannot be finalists.

**DEV numbers of the frozen cells with the rows the holdout conditions use** (same script, same columns):

| row | P0 (cell 2) | F1 (cell 22) | F2 (cell 7) |
|---|---|---|---|
| hedged drift avg, bp (day t) | +1.82 (+0.91) | +2.98 (+3.03) | +4.75 (+2.69) |
| n events / sessions | 753 / 254 | 832 / 262 | 325 / 161 |
| w/o best day / w/o top 2 / best-day share | +1.39 / +1.11 / 20% | +2.10 / +1.98 / 7% | +3.81 / +3.48 / 12% |
| up shocks avg (t) / down shocks avg (t) | +4.34 (+1.54) / −0.70 (−0.27) | +3.89 (+3.01) / +1.81 (+1.38) | +3.61 (+1.51) / +6.12 (+1.96) |
| raw carry / trigger's own continuation, bp | +1.14 / −1.44 | +2.13 / −1.07 | +4.37 / −0.27 |
| placebo excess, bp (t; n / sessions) | −0.78 (−0.31; 625 / 241) | +1.97 (+1.57; 671 / 252) | +2.10 (+1.03; 311 / 160) |
| 1x-fund control, bp (t) | −0.03 (−0.25) | not built | −0.21 (−1.23) |
| after SPY 3-sigma shocks, bp (t) | +0.40 (+0.16) | not built | +0.73 (+0.51) |
| without SPY 2-sigma minutes, bp (t; n) | +2.66 (+1.07; 380) | +1.35 (+1.21; 444) | +1.44 (+0.52; 131) |
| t + 1 open entry (D8), bp (t) | +3.24 (+1.50) | +4.75 (+4.82) | +8.77 (+4.31) |
| t + 5 open entry (D9), bp (t) | +1.82 (+0.86) | +0.56 (+0.62) | +2.83 (+1.36) |
| follower-leg cost, LR8-strict / LR8, bp (rows mean) | 13.1 / 6.1 | 8.7 / 3.9 | 12.9 / 6.0 |
| T1-long avg R: before costs / LR8 / LR8-strict (n) | +0.023 / −0.010 / −0.046 (5,495) | +0.007 / −0.013 / −0.037 (1,767) | +0.035 / +0.006 / −0.028 (2,658) |
| T1-short easy-to-borrow: same | −0.004 / −0.036 / −0.073 (5,492) | +0.018 / +0.002 / −0.019 (1,137) | +0.040 / +0.009 / −0.026 (2,187) |
| T2 pair, both sides: same | +0.018 / −0.025 / −0.078 (11,422) | +0.013 / −0.017 / −0.055 (3,535) | +0.030 / −0.011 / −0.063 (5,030) |
| T1-long / T1-short / T2 at the t + 5 entry, LR8-strict R | −0.042 / −0.066 / −0.073 | −0.061 / −0.025 / −0.061 | −0.040 / −0.054 / −0.074 |

Trade-form averages are per trade with the session as the cluster. On DEV every trade form of every frozen cell is
below zero after LR8-strict; the two small positives after plain LR8 in cell 7 (+0.006R, +0.009R) are ≤ 0 or about
0 without the best day (+0.001R / −0.003R). Capture for P0 (catalogue INFRA): recall 94 of 255 top-25 moves in the
18 stocks (36.9%), +0.006 flags per event over placebo minutes (t +0.16); precision 0.28% vs placebo 0.33%, lift
−0.18 points (t −1.48).

## 3. The holdout bar and how the verdict is applied (fixed now)

Holdout = 2026-06-01..2026-12-23, 141 scored sessions (88 on 2-year history bars + 53 on Live session bars, shown
apart), scored ONCE with `holdout/score_frozen.py --split holdout` (sha256
`69e6aa6ebcfa3a6440d1a40374a3da135b8f6c11719778568508325f8724efa1`; printer `holdout/show.py`
`69ff52444ba6012fb09187b4adf4ca70cdb0fec70f41ef15d0f0ffd5c8b44253`). The script refuses a second holdout run.
Bar for k <= 3 cells: day t >= max(1.5, sqrt(2 ln 3) = 1.48) = **1.5**.

Each frozen cell is judged on its OWN definition, set and horizon. Conditions (PREREG section 9), as coded:

1. avg (mean of day means) > 0 and day t >= 1.5.
2. Per-event average > 0 without the best day AND without the top 2 days; best-day share < 50%.
3. avg > 0 (all three DEV signs are +); >= 100 events on >= 40 sessions; avg > 0 on each bar tier.
4. Three parts: (a) placebo excess avg > 0 with day t >= 1.5 (events with a usable placebo only; the count without
   one is shown); (b) avg larger than the 1x-fund control's avg (FBTC, GBTC, BITO at the same events and horizon,
   all three funds needed); (c) avg larger than the avg after SPY 3-sigma shocks (same followers, horizon, hedge).
5. At least one of T1-long, T1-short (easy-to-borrow names only), T2 pooled, T2 long, T2 short (easy-to-borrow)
   has LR8-strict avg R per trade > 0 AND > 0 without the best day at the registered entry, AND > 0 at the t + 5
   entry.

- **PASS** = 1-5. **PROMISING** = 1-4 hold and 5 fails, or 1-3 and 5 hold and exactly one part of 4 fails.
  **FAIL** = anything else. Run verdict = the best cell verdict. INFRA floors (>= 100 scored holdout sessions,
  >= 100 P0 holdout events) were met in the build (141 sessions, 431 events).
- **Interpretations fixed before the run, to be read with the verdict:**
  - The third PROMISING clause ("holdout drift > 0 with 1.5 <= t below the bar") is empty here: the bar for 3
    cells is exactly 1.5. A cell with condition 1 alone is a FAIL; it will be named in the report.
  - **Cell 22 cannot PASS.** The builder made no 1x-fund control and no SPY-shock rows hedged against the ether
    fund, so parts 4b and 4c cannot be evaluated for it and count as not met. Two parts of 4 are then missing,
    so its mechanical verdict is FAIL whatever the drift shows. The report will say which conditions it met, so a
    good holdout drift there is visible as "controls not built", not hidden.
  - For cell 7 the SPY-shock comparison uses the only market-shock list built (SPY abs z >= 3), at 5 minutes.
  - P0 failed on DEV. If it met 1-5 on the holdout it would be reported as "PASS on the holdout after a DEV
    fail", which is weak evidence and would be said so.
- Shown beside the verdict for every frozen cell, same pass, no gate: up / down, the two bar tiers, raw carry, the
  trigger's own continuation, D8 / D9 entries, D11, D16, D17, D18 (QQQ); for P0 also D3, D4, D5, D7, D13, D15 and
  capture C1 / C2 (INFRA). No new cell, window or threshold.

**Expectation, stated before looking:** condition 5 fails for all three cells (drift 2-5 bp against a 6-18 bp
round trip). The realistic outcomes are FAIL, or PROMISING for cell 7 if its placebo excess reaches t 1.5 (it did
not on DEV: +1.03).

## 4. Configurations counted so far

| who | registered | exploratory |
|---|---|---|
| Analyst A | 24 gated + D1, D2, D3, D4, D5, D14, D16, D17 = 32 (+ D15 shared) | 6 |
| Analyst B | T1-long, T1-short, T2, D8, D9, D15 = 6 | 23 |
| Analyst C | D6, D7, D10, D11, D12, D13, D18, C1, C2 = 9 | 102 |
| Freeze (this file) | 0 | 12: the condition rows of cells 7 and 22 at their own definition (control, SPY / QQQ shocks, no-SPY split, entry delays, raw minus cost, cost tiers; some already in B's and C's exploratory rows, counted again to be safe) |
| **Total** | **47** (all of PREREG section 7) | **143** |

Total this run **190**; family 28 → **218**. The holdout run adds no configuration (the same rows on new dates).

## 5. Problems to know before the holdout

- Capture is INFRA (rebuilt catalogue overlaps the stored one at 57.7%, bar 60%). Shown, never used.
- 128 of 753 DEV P0 events have no usable placebo; those carry the DEV drift (+9.2 bp vs +0.0 bp for the rest).
- Half of the shocks are also market shocks (SPY 2 sigma in the same or prior minute); cells 7 and 22 sit mostly
  on those minutes (cell 7: +6.1 bp with, +1.4 without; cell 22: +5.2 with, +1.4 without).
- The easy-to-borrow flag and the name list are December 2026 facts; the 2-year tier is survivor-biased.
- SBET and ETHU (cell 22) are not easy-to-borrow; short trade forms count easy-to-borrow names only.
- Placebo minutes of the first holdout events lie in the last DEV / purge sessions (builder note); the script reads
  those sessions' catalogue thresholds from the full catalogue file for the capture base rate only.
