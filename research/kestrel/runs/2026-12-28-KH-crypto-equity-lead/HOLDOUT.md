Educational only — not financial advice

# KH-03 Crypto → crypto-linked equities lead — HOLDOUT (scored once)

**In plain words.**
1. **Verdict: FAIL**, applied mechanically from PREREG section 9 as fixed in FROZEN.md. None of the three frozen
   cells meets the conditions, and no trade form of any cell is above zero after costs.
2. The primary test (bitcoin fund IBIT 3-sigma one-minute shock, 18 crypto stocks, 15 minutes) is +2.0 bp with
   day t +0.68 on the holdout; per event it is −0.6 bp, and it is negative on the newest 47 sessions.
3. One thing did repeat: after a 4-sigma bitcoin shock (cell 7) the stocks drift +6.3 bp more than their beta in
   the next 5 minutes (day t +2.27; DEV +4.8 bp, t +2.69). It is real against bitcoin and the stock market, but
   it is mostly bitcoin giving part of its jump back while the stocks hold: the stocks' own move is +2.9 bp
   (t +0.64) against a 13.8 bp round-trip cost. It also misses the placebo test (t +1.38 against 1.5).
4. The ether cell (cell 22) did not repeat: +0.9 bp, t +0.60 (DEV +3.0 bp, t +3.03).
5. What bitcoin shocks do NOT give us is a setup. This matches guild SC2 and mh-1121: the crypto stocks are
   repriced within about two minutes.

Source of every number: **bar study**, holdout sessions 2026-06-01..2026-12-23, 141 scored sessions = 88 on
**2-year history bars** (to 2026-10-05) + 53 on **Live session bars** (from 2026-10-06), shown apart where it
matters. Not Live trades, not the MCF backtest engine. Trade forms: engine "KH-03 bar-return event study with
costs"; costs LR8 (`mcf.costs` formulas as copied in the KH-02 run's `lr8_cost_per_share`) and LR8-strict =
2 × (1 cent + 1 bp) + 1.4 bp. Rule-change note: the 2026-12-02 ARENA change (1R = 0.125% of equity) falls inside
the window but does not touch these numbers: this study's 1R is 0.25 × ATR14 of price, not an account R.

Run: `holdout/score_frozen.py --split holdout` (sha256 `69e6aa6ebcfa…f8724efa1`, committed in acb174b5 before the
run), once; output `holdout/holdout_results.json`, readable view `holdout/holdout_view.txt`. The script refuses a
second run. File footers were checked first (earliest session in any holdout table 2026-05-15, the placebo
minutes of the first holdout events). No cell, window or threshold was added or changed after the run.

avg = mean of per-session means (the registered form; day t is on it). Per event, w/o best day, w/o top 2 and
best-day share are per-event figures with sessions ranked by summed value (`mcf/analytics/robust.py`).
"n/a" = the total is not positive.

## 1. DEV vs HOLDOUT, the three frozen cells (hedged drift, bp, before costs)

| cell | block | n events / sessions | avg | per event | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| **P0 = cell 2** IBIT 1m 3-sigma, 18 stocks, 15 min | DEV | 753 / 254 | +1.82 | +1.73 | +1.39 | +1.11 | 20% | +0.91 |
| | **HOLDOUT** | 431 / 128 | **+2.02** | −0.55 | −1.23 | −1.61 | n/a | **+0.68** |
| | 2-year history bars | 260 / 81 | +3.67 | +1.47 | +0.87 | +0.33 | 41% | +0.89 |
| | Live session bars | 171 / 47 | −0.83 | −3.63 | −5.47 | −6.54 | n/a | −0.22 |
| **Cell 22** ETHA 1m 3-sigma, ether set, 5 min | DEV | 832 / 262 | +2.98 | +2.25 | +2.10 | +1.98 | 7% | +3.03 |
| | **HOLDOUT** | 410 / 126 | **+0.89** | +2.19 | +1.87 | +1.59 | 16% | **+0.60** |
| | 2-year history bars | 262 / 77 | +2.38 | +2.84 | +2.43 | +2.08 | 17% | +1.36 |
| | Live session bars | 148 / 49 | −1.44 | +1.03 | +0.08 | −0.38 | 93% | −0.54 |
| **Cell 7** IBIT 1m 4-sigma, 18 stocks, 5 min | DEV | 325 / 161 | +4.75 | +4.29 | +3.81 | +3.48 | 12% | +2.69 |
| | **HOLDOUT** | 223 / 103 | **+6.31** | +4.46 | +3.93 | +3.43 | 13% | **+2.27** |
| | 2-year history bars | 128 / 62 | +9.26 | +7.30 | +6.41 | +5.74 | 14% | +2.72 |
| | Live session bars | 95 / 41 | +1.86 | +0.64 | −0.71 | −1.89 | 206% | +0.40 |

Holdout bar: day t >= 1.5 (3 cells). Only cell 7 clears it.

## 2. The rows the conditions use (HOLDOUT; DEV in brackets)

| row | P0 (cell 2) | cell 22 | cell 7 |
|---|---|---|---|
| stocks' raw carry, bp (day t) | +1.12 (+0.22) [+1.14] | +0.69 (+0.23) [+2.13] | +2.89 (+0.64) [+4.37] |
| trigger's own continuation, bp (day t) | −2.15 (−0.88) [−1.44] | −0.44 (−0.25) [−1.07] | −4.25 (−1.91) [−0.27] |
| up shocks: avg (t), n / sessions | +4.15 (+1.11), 238 / 106 [+4.34] | +1.19 (+0.59), 220 / 102 [+3.89] | +3.74 (+1.10), 134 / 80 [+3.61] |
| down shocks: avg (t), n / sessions | +0.29 (+0.07), 193 / 92 [−0.70] | +2.91 (+1.45), 190 / 95 [+1.81] | +9.53 (+2.53), 89 / 63 [+6.12] |
| placebo excess: avg (t), n / sessions; w/o best / top 2; share | −0.18 (−0.05), 343 / 116; −3.30 / −3.92; n/a [−0.78, t −0.31] | +0.81 (+0.43), 319 / 121; +1.83 / +1.44; 19% [+1.97, t +1.57] | **+4.68 (+1.38)**, 213 / 101; +2.51 / +1.99; 18% [+2.10, t +1.03] |
| events without a usable placebo | 88 | 91 | 10 |
| 1x bitcoin funds (control), avg (t) | +0.03 (+0.14) [−0.03] | not built | +0.19 (+0.70) [−0.21] |
| after SPY 3-sigma shocks, avg (t), n / sessions | +0.49 (+0.17), 418 / 116 [+0.40] | not built | +2.71 (+1.33), 418 / 116 [+0.73] |
| after QQQ 3-sigma shocks, avg (t) | +0.19 (+0.06) [−1.02] | not built | −0.69 (−0.34) [+0.92] |
| without SPY 2-sigma minutes: avg (t), n | −1.17 (−0.35), 245 [+2.66] | −0.19 (−0.10), 211 [+1.35] | +0.98 (+0.27), 111 [+1.44] |
| with SPY 2-sigma minutes: avg (t), n | +2.02 (+0.43), 186 [−1.22] | +2.66 (+1.40), 199 [+5.20] | +10.32 (+3.01), 112 [+6.13] |
| entry t + 1 open (D8): avg (t) | +4.09 (+1.40) [+3.24] | +0.26 (+0.18) [+4.75] | +5.80 (+2.05) [+8.77] |
| entry t + 5 open (D9): avg (t); per event | −1.43 (−0.49); −4.06 [+1.82] | +1.76 (+1.30); +1.59 [+0.56] | +4.89 (+2.10); +2.14 [+2.83] |
| low-cost tier: avg (t); its cost | +1.84 (+0.71); 6.1 bp | +0.09 (+0.05); 5.2 bp | +6.95 (+2.53); 6.1 bp |
| high-cost tier: avg (t); its cost | +2.01 (+0.60); 18.3 bp | +3.26 (+2.79); 17.0 bp | +5.89 (+1.95); 18.5 bp |
| follower-leg cost, LR8-strict / LR8, bp | 13.7 / 6.5 | 11.3 / 5.3 | 13.8 / 6.6 |
| raw carry minus LR8-strict cost, bp (t) | −12.34 (−2.44) | −10.35 (−3.53) | −10.77 (−2.39) |

## 3. Trade forms after costs (HOLDOUT; avg R per trade, session = cluster; 1R = 0.25 × ATR14)

| cell | form | n trades / sessions | before costs R (day t) | after LR8 R | **after LR8-strict R (day t)** | strict w/o best / top 2 | best-day share (before costs) | strict at t + 5 entry |
|---|---|---|---|---|---|---|---|---|
| P0 | T1-long | 3,765 / 106 | −0.026 (−0.72) | −0.056 | **−0.089** (−2.96) | −0.096 / −0.102 | n/a | −0.105 |
| P0 | T1-short, easy-to-borrow | 3,035 / 92 | +0.000 (+0.78) | −0.029 | **−0.061** (−1.23) | −0.069 / −0.075 | n/a (total about 0) | −0.062 |
| P0 | T2 pair, both sides | 6,849 / 128 | −0.004 (+0.70) | −0.049 | **−0.100** (−4.57) | −0.103 / −0.105 | n/a | −0.114 |
| P0 | T2 long / T2 short easy-to-borrow | 3,765 / 3,035 | −0.012 / +0.008 | −0.057 / −0.036 | **−0.108 / −0.086** | | | −0.125 / −0.099 |
| 22 | T1-long | 919 / 102 | +0.018 (+1.17) | −0.010 | **−0.041** (−1.40) | −0.048 / −0.053 | 36% | −0.042 |
| 22 | T1-short, easy-to-borrow | 570 / 95 | +0.023 (+0.87) | +0.001 | **−0.025** (−1.08) | −0.037 / −0.046 | 50% | −0.076 |
| 22 | T2 pair, both sides | 1,704 / 126 | +0.017 (+0.70) | −0.030 | **−0.084** (−8.90) | −0.087 / −0.088 | 17% | −0.097 |
| 7 | T1-long | 2,127 / 80 | +0.007 (+0.04) | −0.022 | **−0.053** (−2.23) | −0.061 / −0.068 | 104% | −0.061 |
| 7 | T1-short, easy-to-borrow | 1,397 / 63 | +0.009 (+0.56) | −0.019 | **−0.051** (−1.59) | −0.060 / −0.066 | 104% | −0.096 |
| 7 | T2 pair, both sides | 3,545 / 103 | +0.019 (+1.79) | −0.026 | **−0.077** (−3.93) | −0.081 / −0.083 | 22% | −0.095 |
| 7 | T2 long / T2 short easy-to-borrow | 2,127 / 1,397 | +0.012 / +0.029 | −0.033 / −0.015 | **−0.084 / −0.066** | | | −0.077 / −0.120 |

Every registered trade form of every frozen cell is negative after LR8-strict, and after plain LR8 too except
cell 22's T1-short at +0.001R (−0.011R without the best day). The best before-costs row (cell 7 hedged pair,
+0.019R) is a third of its two-leg cost (0.096R). Stop rate: 5.4% (P0, 15 min), 0.7% (cells 22 and 7, 5 min).

## 4. Verdict, condition by condition (as coded in FROZEN.md section 3)

| condition | P0 (cell 2) | cell 22 | cell 7 |
|---|---|---|---|
| 1. drift > 0 with day t >= 1.5 | no (t +0.68) | no (t +0.60) | **yes** (+6.31, t +2.27) |
| 2. > 0 w/o best day and w/o top 2; best-day share < 50% | no (−1.23 / −1.61) | yes | **yes** (+3.93 / +3.43; 13%) |
| 3. same sign as DEV; >= 100 events on >= 40 sessions; > 0 on both bar tiers | no (Live session bars −0.83) | no (Live session bars −1.44) | **yes** (+9.26 / +1.86) |
| 4a. placebo excess > 0 with t >= 1.5 | no (−0.18) | no (+0.81, t +0.43) | **no** (+4.68, t +1.38) |
| 4b. larger than the 1x-fund control | yes | not built = no | yes (+6.31 vs +0.19) |
| 4c. larger than after SPY shocks | yes | not built = no | yes (+6.31 vs +2.71) |
| 5. a trade form > 0 after LR8-strict, also w/o best day, also at t + 5 | no (0 of 5) | no (0 of 5) | **no** (0 of 5) |
| **cell verdict** | **FAIL** | **FAIL** | **FAIL** |

**Run verdict: FAIL.** No INFRA condition applies (141 scored holdout sessions, 431 P0 events, floors 100 / 100).

Two honest notes on the mechanics:
- **Cell 7 is one reading away from PROMISING.** It meets 1, 2, 3, 4b and 4c and misses 4a by t 1.38 against
  1.5, and misses 5 by a wide margin. PREREG's PROMISING needs either all of 4 (it has two of three parts) or
  condition 5 (it has none), so the result is FAIL. The third PROMISING clause ("drift > 0 with 1.5 <= t below
  the bar") is empty when the bar is exactly 1.5; I fixed that reading in FROZEN.md before the run. If the
  owner reads that clause as "condition 1 alone is enough", cell 7 would be PROMISING. Either way it is not a
  setup: nothing in it is tradable after costs.
- **Cell 22's two missing controls did not decide anything.** It also fails conditions 1, 3, 4a and 5.

## 5. What can be salvaged (descriptive, no gate, nothing here is a finalist)

- **A real, small, fast lag after the biggest bitcoin shocks.** Cell 7's hedged drift is positive in both blocks
  (+4.8 and +6.3 bp), on both sides, in both cost tiers, with best-day share 12-13%, and it is not there for the
  1x bitcoin funds (+0.2 bp) so it is not a bar-timing artefact. But: (a) on the holdout about 80% of the summed drift is on
  minutes where SPY also moved 2 sigma (+10.3 bp with, +1.0 without); (b) it is the trigger giving back 4.3 bp while the
  stocks' own carry is +2.9 bp (t +0.64); (c) on the newest tier (Live session bars) it is +1.9 bp, t +0.40;
  (d) cost on one leg is 13.8 bp. Use: knowledge ("crypto stocks do not give back with bitcoin in the first 5
  minutes after a 4-sigma shock"), not a trade.
- **Repricing speed (D15, P0 shocks, share of the beta-implied move made).** 18 stocks: 86% at the shock-minute
  close, 88% at the entry, 96% at +5 minutes, then 85% at +15 and 75% at +30 (DEV: 86 / 91 / 97 / 96 / 98%).
  Miners 84 / 85 / 94 / 78 / 66%. 1x funds 98 / 101 / 102 / 101 / 101%. So about 4-5 bp of a 36 bp implied
  move is left at the entry and most of it is made up within 5 minutes; after that the stocks fell behind
  bitcoin in this window (cause not studied), which is the opposite of a tradable lag.
- **Treasury names at 5 minutes (D4, MSTR / BMNR / SBET, minimum 2 followers).** +5.4 bp, day t +2.53,
  n 431 / 128, w/o best day +3.59, w/o top 2 +3.37, best-day share 12% (DEV +6.35 bp, t +3.29). The strongest
  descriptive row in both blocks; gone by 15 minutes (+3.4, t +1.03) and negative at 30. Cost 5-31 bp a leg
  (MSTR 5.3, BMNR 14.9, SBET 31.2 on the holdout). Descriptive, one of 18 rows, not tradable as measured.
- **Exchange group (D3)**, the DEV "EX at 30 minutes" lead Analyst B flagged as exploratory: holdout +1.8 bp at
  5 min (t +0.96), +0.0 at 15, −0.1 bp at 30 min (t −0.02; DEV +7.6, t +2.45). It did not repeat. (B's exact
  exploratory trade row, EX long after up-shocks for 30 minutes, was not frozen and was not scored here.)
- **Catch-up split (D13):** under-reacted rows +5.4 bp (t +1.50) vs the rest +2.4 bp; difference +2.2 bp
  (t +0.74), per event −0.3 bp; fill slope 0.037 (DEV 0.008). No catch-up effect.
- **Spot cross-check (D7):** all 431 holdout P0 shocks are confirmed on Alpaca BTC/USD (0 unconfirmed), so D7 is
  the same sample as P0. The fund is a clean bitcoin clock.
- **Move Hunt capture (P0; catalogue failed its 60% overlap check on the build, so INFRA: information only).**
  97 of the 7,050 top-25 moves are in the 18 stocks (0.7 a session, 1.4% of the catalogue). Recall: 51 of 97
  (52.6%; DEV 94 of 255, 36.9%). Against placebo minutes: +0.070 flags per event, day t +2.55, n 343 / 116,
  w/o best day +0.056, w/o top 2 +0.039, best-day share 30% (DEV +0.006, t +0.16). Precision: 0.24% of
  follower-rows reach the session's 25th-ranked move, placebo base 0.06%, lift +0.10 points, t +1.52,
  w/o top 2 +0.01 points (DEV lift −0.18 points, t −1.48). The sign flipped between blocks and the base is under
  1 move a session, so this is not evidence of capture.
- **Per name (D5, 15 minutes):** no name has day t >= 2. BMNR is the only name positive in every column in both
  blocks (holdout +5.2 bp, t +1.40, w/o top 2 +3.39; DEV +7.7, t +1.90); SBET flipped (−7.6 bp, 101 events).

## 6. Problems and limits

- Hedged drift is not money: it needs a short (or long) leg in the bitcoin fund, and the pair pays costs twice.
- On the holdout P0's two averages disagree in sign (+2.02 bp mean of day means, −0.55 bp per event): busy
  sessions were worse than quiet ones. Both are shown everywhere.
- 88 of 431 P0 events, 91 of 410 cell-22 events and 10 of 223 cell-7 events have no usable placebo minute.
- Cell 22 has no 1x-fund control and no SPY-shock control (not built for the ether hedge).
- The SPY-shock comparison for cell 7 uses SPY 3-sigma shocks (the only list built), not 4-sigma.
- The easy-to-borrow flag and the name list are December 2026 facts; the first 88 holdout sessions are on the
  survivor-biased 2-year tier. Packs carry no quotes, so "cost" is the LR8 model, not a measured spread.
- Capture is INFRA. BITO's ATR is wrong after its three adjustment breaks (bp columns are fine; it is only in
  the control).
- Guild SC2 saw holdout dates up to 2026-11-09 for its 15-minute form; nothing here depends on that.

## 7. Configurations and next step

- Configurations this run: **47 registered + 143 exploratory = 190**; family 28 → **218**. The holdout run
  scored the frozen cells' rows once and added none. Finalists reported: all 3 (P0, cell 22, cell 7).
- No backlog proposal comes out of this run. Suggested memory lines (not written here; KNOWLEDGE.md and
  REGISTRY.md are not in this task): "KH-03: bitcoin / ether 1-minute shocks after 09:50 do not lead the crypto
  stocks beyond beta in a tradable way; 86-91% of the implied move is made by the t + 2 open and the rest within
  5 minutes; 0 of 15 trade-form rows positive after LR8-strict; cell 7 (4-sigma, 5 min) hedged drift repeats at
  +6 bp but is the trigger giving back." Do not re-run 1-minute crypto-shock → equity cells without a new
  mechanism (ask-first, rule 26 style: prior result = this file).
- If anyone wants to continue, the only honest open thread is descriptive, not a setup: why the treasury names
  (MSTR, BMNR) keep 4-5 bp for 5 minutes in both blocks. It would need its own pre-registration and a cost
  below 5 bp a leg, which only MSTR has.
