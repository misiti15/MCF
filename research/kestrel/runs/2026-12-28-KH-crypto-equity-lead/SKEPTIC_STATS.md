Educational only — not financial advice

# KH-03 Crypto → crypto-linked equities lead — SKEPTIC (statistics)

Written 2026-12-28, after the single holdout run. Job: try to break the result, whichever way it points.

**In plain words.**
1. **The FAIL stands, and it was applied by the book.** My own code rebuilds every registered number and all 21
   yes / no flags of the three frozen cells; the holdout script is the one committed and pushed before the run.
2. **Nothing here is tradable, by a wide margin.** In cell 7, the only cell that cleared its bar, the move before
   costs is 12-19% of the LR8-strict cost and 26-42% of the plain LR8 cost. The best single row anywhere (cell 22
   shorts) is at zero on plain LR8, half of it from one day. No cost assumption near ours rescues it.
3. **The one thing that "repeated" (cell 7, +6.3 bp, day t +2.27) is not bitcoin leading the stocks.** After
   bitcoin-only shocks the drift is +1.0 bp (t +0.27) on the holdout and +1.4 bp (t +0.52) on DEV. All of it sits on
   minutes where the stock market (SPY) jumped too, and on the holdout it rests on June-September 2026.
4. **One reason given for the FAIL is weak.** The placebo test that cell 7 "missed" (t +1.38 against 1.5) had only a
   19-46% chance of passing even if the effect were real. Against better controls from the same sessions the drift
   is clearly not chance (p 0.001). So "it failed the placebo test" should not be repeated as evidence; the verdict
   does not need it.
5. **Counting.** The run reports 190 configurations; its scripts wrote 2,095 statistic rows on DEV and 308 on the
   holdout. Every "salvage" row read off those tables is a best-of-hundreds pick and none clears the bar that goes
   with that.

**My view of the correct verdict: FAIL** (run and all three cells). Not PROMISING: point 3 outweighs point 4.
No backlog card. Five wording changes to HOLDOUT.md and the memory line are proposed in section 4.

Source of every number: **bar study** on **2-year history bars** (DEV 2025-03-31..2026-05-21, 285 scored sessions;
holdout sessions to 2026-10-05, 88) and **Live session bars** (holdout from 2026-10-06, 53). Not Live trades, not the
MCF backtest engine. Trade forms: engine "KH-03 bar-return event study with costs", the builder's per-row LR8
(`mcf.costs` formulas as copied from the KH-02 run) and LR8-strict = 2 × (1 cent + 1 bp) + 1.4 bp columns. Hedged
drift is in bp before costs. Rule-change note: none applies to a bar study (the 2026-12-02 ARENA change is inside
the holdout window but does not touch these numbers; 1R here is 0.25 × ATR14).

Everything I computed is a **robustness check made after the holdout run**: no new finalist, no new cell, no
changed window or threshold. Alpaca requests: 0. Nothing committed.

How to read the tables: avg = mean of per-session means (the registered form; day t is on it); per event,
w/o best day, w/o top 2 and best-day share are per-event figures with sessions ranked by summed value
(`mcf/analytics/robust.py`); n = events / sessions. "n/a" = the total is not positive.

## 1. Findings, ranked by severity

### F1 (decisive; confirms FAIL) — No trade form is near break-even, on any cost basis

Code: `skeptic_stats/s5_verdict_capture.py` part (d), `s8_table_rows.py`. Holdout, registered entry (t + 2 open).

| cell | form | n trades / sessions | before costs R (day t) | w/o best / top 2 | best-day share | after LR8 | after LR8-strict (day t) | strict w/o best / top 2 | before-costs ÷ strict cost | breaks even at |
|---|---|---|---|---|---|---|---|---|---|---|
| P0 | T1-long | 3,765 / 106 | −0.026 (−0.72) | −0.033 / −0.039 | n/a | −0.056 | −0.089 (−2.96) | −0.096 / −0.102 | below zero | never |
| P0 | T1-short, easy-to-borrow | 3,035 / 92 | +0.000 (+0.78) | −0.008 / −0.014 | n/a | −0.029 | −0.061 (−1.23) | −0.069 / −0.075 | 0% | 1% of LR8 |
| P0 | T2 pair | 6,849 / 128 | −0.004 (+0.70) | −0.007 / −0.010 | n/a | −0.049 | −0.100 (−4.57) | −0.103 / −0.105 | below zero | never |
| 22 | T1-long | 919 / 102 | +0.018 (+1.17) | +0.012 / +0.006 | 36% | −0.010 | −0.041 (−1.40) | −0.048 / −0.053 | 31% | 65% of LR8 |
| 22 | T1-short, easy-to-borrow | 570 / 95 | +0.023 (+0.87) | +0.012 / +0.003 | 50% | +0.001 | −0.025 (−1.08) | −0.037 / −0.046 | 48% | 104% of LR8 |
| 22 | T2 pair | 1,704 / 126 | +0.017 (+0.70) | +0.014 / +0.012 | 17% | −0.030 | −0.084 (−8.90) | −0.087 / −0.088 | 17% | 36% of LR8 |
| 7 | T1-long | 2,127 / 80 | +0.007 (+0.04) | −0.000 / −0.007 | 104% | −0.022 | −0.053 (−2.23) | −0.061 / −0.068 | 12% | 26% of LR8 |
| 7 | T1-short, easy-to-borrow | 1,397 / 63 | +0.009 (+0.56) | −0.000 / −0.007 | 104% | −0.019 | −0.051 (−1.59) | −0.060 / −0.066 | 15% | 31% of LR8 |
| 7 | T2 pair | 3,545 / 103 | +0.019 (+1.79) | +0.015 / +0.012 | 22% | −0.026 | −0.077 (−3.93) | −0.081 / −0.083 | 19% | 42% of LR8 |

- My numbers equal HOLDOUT.md section 3 to three decimals. At the t + 5 entry every row is worse (−0.042 to −0.114R).
- The only row that touches zero on plain LR8 is cell 22's short side (+0.001R; one day is 50% of its
  before-costs total; −0.011R after LR8 without that day).
- Cell 7's T1 forms make nothing even BEFORE costs (+0.007 / +0.009R, day t +0.04 / +0.56, zero without the best
  day). The hedged drift does not turn into money on the stock leg.
- **Effect on the verdict:** condition 5 fails for every cell with a margin no cost model can close. A FAIL "by
  mistake" is not possible on tradability. This alone rules out PASS.

### F2 (high; changes what the result means) — Cell 7's drift is a joint bitcoin + stock-market shock effect, not a bitcoin lead

Code: `s6_extra.py` part (2), `s7_salvage_rows.py`, `s1_inference.py` (parts table). Cell 7 = IBIT 1-minute 4-sigma
shock, 18 stocks, 5 minutes.

| row (hedged drift, bp) | block | n / sessions | avg | per event | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| all events (registered) | DEV | 325 / 161 | +4.75 | +4.29 | +3.81 | +3.48 | 12% | +2.69 |
| all events (registered) | HOLDOUT | 223 / 103 | +6.31 | +4.46 | +3.93 | +3.43 | 13% | +2.27 |
| SPY also moved 2 sigma (minute t or t − 1) | DEV | 194 / 111 | +6.13 | +5.66 | +4.87 | +4.34 | 15% | +2.70 |
| **bitcoin-only shock** | DEV | 131 / 98 | **+1.44** | +2.27 | +1.63 | +1.08 | 29% | **+0.52** |
| SPY also moved 2 sigma | HOLDOUT | 112 / 65 | +10.32 | +7.25 | +6.23 | +5.51 | 16% | +3.01 |
| **bitcoin-only shock** | HOLDOUT | 111 / 64 | **+0.98** | +1.65 | +0.98 | +0.29 | 41% | **+0.27** |
| part: the stocks' own move | DEV | 325 / 161 | +4.37 | +6.94 | +5.84 | +5.01 | 19% | +1.43 |
| part: credit from the bitcoin-fund hedge | DEV | 325 / 161 | +0.42 | −1.55 | −2.35 | −2.61 | n/a | +0.28 |
| part: the stocks' own move | HOLDOUT | 223 / 103 | +2.89 | +1.14 | +0.29 | −0.48 | 75% | +0.64 |
| part: credit from the bitcoin-fund hedge | HOLDOUT | 223 / 103 | +3.26 | +2.28 | +1.55 | +1.25 | 35% | +1.88 |

- **Bitcoin-only shocks show nothing in either block.** With-minus-without difference: +4.7 bp on DEV (Welch t
  +1.31), +9.3 bp on the holdout (t +1.87). At 15 and 30 minutes the bitcoin-only rows on the holdout are
  −2.0 bp (t −0.32, n 111 / 64, w/o best −3.67, w/o top 2 −4.76, share n/a) and −0.8 bp (t −0.09; −6.29 / −8.03).
- **The two blocks are not the same effect.** On DEV the stocks carried it (+4.4 bp) and the hedge added nothing.
  On the holdout the stocks' own move is +2.9 bp (t +0.64; negative without the top 2 days) and the larger half
  is the bitcoin fund giving back 4.3 bp while the stocks stand still. "Same sign in both blocks" is true of the
  total only.
- **Condition 4c ("larger than after SPY shocks") was met on a point comparison.** As a difference it is
  +3.6 bp, Welch t +1.05 (one-sided p 0.15): not shown. Condition 4b (against the 1x funds) is solid: paired
  +6.13 bp, n 223 / 103, per event +4.14, w/o best +3.58, w/o top 2 +3.08, share 14%, day t +2.24.
- On DEV ordinary minutes show the same thing in small: the 5-minute drift is 5%, 7% and 8% of the bitcoin
  minute's size for moves under 1, 1-2 and 2-3 sigma (`s3_null.py` profile; all quiet minutes: +0.30 bp, t +3.81,
  n 84,537 minutes / 283 sessions, w/o best +0.30, w/o top 2 +0.28, share 6%). So on DEV cell 7 was a standing
  "a little arrives late" effect seen at a size where it shows in bp, not something special about shocks. On the
  holdout that standing effect is gone below 3 sigma (−2%, 4%, 6%; all quiet minutes +0.04 bp, t +0.32).
- **Effect on the verdict:** none mechanically (D11 is a descriptive row). On substance it answers the registered
  question "do bitcoin shocks lead the stocks beyond their beta": no. HOLDOUT.md's salvage line "a real, small,
  fast lag after the biggest bitcoin shocks" overstates it. This is my main reason for FAIL and not PROMISING.

### F3 (medium-high; cuts against the FAIL's stated reasoning) — The placebo condition (4a) had little power; its miss is noise

Code: `s5_verdict_capture.py` part (b), `s3_null.py`. My minute map reproduces the builder's event values exactly
(largest difference 0.000000 bp on all 2,974 events of the three cells, both blocks).

| control for cell 7 | block | n / sessions | excess avg | per event | w/o best day | w/o top 2 | best-day share | day t / p |
|---|---|---|---|---|---|---|---|---|
| registered: same clock minute, prior 5 sessions (D12) | DEV | 311 / 160 | +2.10 | +1.92 | +1.48 | +1.07 | 23% | t +1.03 |
| registered: same clock minute, prior 5 sessions (D12) | HOLDOUT | 213 / 101 | +4.68 | +3.00 | +2.51 | +1.99 | 18% | **t +1.38** |
| mine: minus the mean of the SAME session's quiet minutes | DEV | 325 / 161 | +4.49 | +4.14 | +3.66 | +3.30 | 12% | t +2.54 |
| mine: minus the mean of the SAME session's quiet minutes | HOLDOUT | 223 / 103 | +6.32 | +4.35 | +3.85 | +3.31 | 13% | **t +2.28** |
| mine: 5,000 draws of random minutes, same sessions, same count, 31 minutes apart | DEV | 325 / 161 | actual +4.75 vs null +0.36 (sd 1.51) | | | | | p 0.0014 |
| mine: 5,000 draws of random minutes, same sessions, same count, 31 minutes apart | HOLDOUT | 223 / 103 | actual +6.31 vs null +0.15 (sd 1.96) | | | | | **p 0.0010** |

- The placebo minutes themselves average zero on the holdout (+0.14 bp, t +0.10, 616 minutes / 136 sessions,
  per event +0.20, w/o best −0.28, w/o top 2 −0.57). Subtracting about 2.9 noisy zeros per event only widens the
  error: standard error 3.39 bp for the excess against 2.78 bp for the drift.
- **Power of condition 4a at t >= 1.5:** 19% if the true excess were DEV's +2.1 bp, 46% if it were the whole DEV
  drift of +4.75 bp; it needed +7.9 bp for 80% power. For cell 22: 33-53%. For P0: 4-16%. The MDE line in the
  PREREG was computed for the drift, not for the excess.
- Cell 22 against the same controls on the holdout: same-session excess +0.75 bp (t +0.50, n 410 / 126, per event
  +2.10, w/o best +1.82, w/o top 2 +1.54, share 15%), random-minute p 0.25. P0: +1.88 bp (t +0.63, n 431 / 128,
  per event −0.70, w/o best −1.38, w/o top 2 −1.77, share n/a), p 0.22 (DEV p 0.24). Those two are plain nulls
  on every control.
- **Effect on the verdict:** the registered statistic is D12 and it is t +1.38, so the mechanical FAIL is right
  and swapping the control now would be re-windowing. But had 4a been registered with a same-session control,
  cell 7 would read PROMISING under the PREREG. The label is deciding on design noise; HOLDOUT.md should say so
  and not list "misses the placebo test" as a finding about the market.

### F4 (medium) — Multiple testing: what was really run, and the bar restated

Code: `s2_counts.py` (counts every mean that was written with its own day t).

| count | rows | bar sqrt(2 ln N) | chance at least one null row clears it | Bonferroni 5% |
|---|---|---|---|---|
| cells frozen for the holdout | 3 | 1.50 | 18.7% | 2.13 |
| gated grid (the registered DEV N) | 24 | 2.52 | 13.1% | 2.87 |
| registered configurations | 47 | 2.77 | 12.2% | 3.07 |
| the run's own count (47 + 143 exploratory) | 190 | 3.24 | 10.8% | 3.47 |
| family after the run | 218 | 3.28 | 10.6% | 3.50 |
| statistic rows written on the HOLDOUT (distinct signals) | 308 (182) | 3.39 (3.23) | 10% | 3.59 (3.46) |
| statistic rows written on DEV (distinct signals) | 2,095 (1,440) | 3.91 (3.81) | 9% | 4.07 (3.98) |

- Split of the DEV rows: Analyst A 150, B 1,228 (699 distinct after merging the three cost bases), C 411, the
  freeze script 306 (180). "Distinct" merges before-costs / LR8 / LR8-strict; the counts are upper counts (the 24
  cells appear in A, C and the freeze; some rows are levels such as same-minute correlations).
- **"190 configurations" understates what was looked at by 7 to 11 times.** It counts kinds of cut, not rows.
- **DEV:** at the run's own N = 190 no gated cell clears the bar (best: cell 22 at t +3.03 against 3.24). "Three
  cells cleared the DEV bar" is true only for N = 24, where a false pass somewhere has a 13% chance. That is what
  the holdout is for, and the freeze used it correctly.
- **HOLDOUT, the three frozen cells:** the bar of 1.5 lets a null family through 18.7% of the time. Only cell 7
  also clears a Bonferroni test for 3 (one-sided p 0.0125, × 3 = 0.038; bootstrap over sessions p 0.012). Of the
  three DEV-passing cells the holdout t is +2.27 (cell 7), +1.49 (cell 8, robustness only), +0.60 (cell 22).
- **HOLDOUT, everything else is best-of-182.** Rows quoted as salvage and their day t: treasury names at 5 minutes
  +2.53, cell 7 down shocks +2.53, cell 7 on SPY minutes +3.01, capture event-minus-placebo +2.55, cell 22
  high-cost tier +2.79, cell 7 at the t + 5 entry +2.10 (full rows in HOLDOUT.md sections 2 and 5). Bar for 182:
  3.23. **None clears it.**
- The treasury row, checked (`s7_salvage_rows.py`; P0 shocks, 5 minutes, MSTR / BMNR / SBET, minimum 2):

| row | block | n / sessions | avg | per event | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| treasury group | DEV | 609 / 202 | +6.35 | +5.63 | +5.07 | +4.58 | 11% | +3.29 |
| treasury group | HOLDOUT | 431 / 128 | +5.40 | +4.04 | +3.59 | +3.37 | 12% | +2.53 |
| bitcoin-only shocks | DEV | 310 / 152 | +4.61 | +4.80 | +3.68 | +2.64 | 25% | +2.14 |
| bitcoin-only shocks | HOLDOUT | 245 / 103 | +1.94 | +2.50 | +1.68 | +1.15 | 34% | +0.83 |
| SPY also moved 2 sigma | HOLDOUT | 186 / 84 | +7.76 | +6.05 | +5.46 | +4.88 | 11% | +2.85 |
| MSTR alone | DEV | 753 / 254 | +1.69 | +0.92 | +0.64 | +0.39 | 30% | +1.00 |
| MSTR alone | HOLDOUT | 431 / 128 | +5.51 | +3.39 | +3.03 | +2.69 | 12% | +2.26 |
| BMNR alone | DEV | 552 / 184 | +7.18 | +4.55 | +3.67 | +2.99 | 20% | +2.70 |
| BMNR alone | HOLDOUT | 431 / 128 | +5.62 | +4.87 | +4.38 | +4.13 | 11% | +2.36 |

  The group repeats in total, but it is a different group in each block (DEV: BMNR and SBET, MSTR flat; holdout:
  MSTR and BMNR, SBET eligible on 37 of 141 sessions), and on the holdout it too is on SPY minutes only. HOLDOUT.md
  calls it "the only honest open thread"; I would not keep it open as a bitcoin-lead thread.
- **Effect on the verdict:** none on the three frozen cells. Every descriptive or exploratory positive in the run
  (treasury 5 minutes, exchange group long 30 minutes, capture lift) is unproven at the bar its selection needs.
- This skeptic added about 700 robustness statistics in about 45 kinds of cut (sections F2-F9). None is a
  finalist; each needs t >= 3.4 to be read alone, and I read none alone.

### F5 (medium) — Regime: cell 7's holdout pass rests on June-September 2026; bar tier and bitcoin trend cannot be separated

Code: `s4_regime_list.py`, `s1_inference.py`, `s6_extra.py` part (4), `s7_salvage_rows.py`. The bitcoin fund went
48.9 (2025-03-03) → 44.0 (end of DEV) → 26.7 (2026-12-23). Month-on-month in the holdout: June −20%, July +7%,
August +25%, September +6%, October −8%, November −24%, December −19%.

| cell 7 row (hedged drift, bp) | block | n / sessions | avg | per event | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| June-September 2026 | HOLDOUT | 127 / 61 | +9.59 | +7.45 | +6.55 | +5.88 | 13% | +2.79 |
| October-December 2026 | HOLDOUT | 96 / 42 | +1.55 | +0.51 | −0.82 | −1.99 | 252% | +0.34 |
| without July 2026 (the best month) | HOLDOUT | 207 / 90 | +3.57 | +3.05 | +2.46 | +1.89 | 20% | **+1.23** |
| without January 2026 (the best month) | DEV | 300 / 148 | +3.59 | +3.32 | +2.79 | +2.46 | 17% | +1.97 |
| trailing 20-session bitcoin return > 0 | HOLDOUT | 75 / 41 | +10.53 | +8.29 | +6.78 | +5.74 | 20% | +2.29 |
| trailing 20-session bitcoin return <= 0 | HOLDOUT | 148 / 62 | +3.52 | +2.52 | +1.73 | +0.97 | 33% | +1.02 |
| trailing 20-session bitcoin return > 0 | DEV | 145 / 82 | +5.67 | +6.01 | +5.48 | +5.05 | 11% | +2.32 |
| trailing 20-session bitcoin return <= 0 | DEV | 180 / 79 | +3.80 | +2.91 | +2.01 | +1.34 | 32% | +1.48 |
| 2-year history bars | HOLDOUT | 128 / 62 | +9.26 | +7.30 | +6.41 | +5.74 | 14% | +2.72 |
| Live session bars | HOLDOUT | 95 / 41 | +1.86 | +0.64 | −0.71 | −1.89 | 206% | +0.40 |

- July 2026 is 16 events on 13 sessions, 12 of them positive, 37% of the holdout's summed drift. Without it the
  cell is under the 1.5 bar. Without the best 5 days: avg +4.66, per event +2.07, t +1.67.
- The drift is larger when bitcoin has been rising, in both blocks; no single regime difference is significant
  (holdout up-minus-down about +7 bp, t about 1.2).
- **Live session bars are the falling months.** Only 5 of the 41 Live-tier sessions have a rising 20-session trend
  (36 of 62 on the 2-year tier). A regression of the day mean on both gives Live tier −5.3 bp (t −0.83) and
  trend-up +4.6 bp (t +0.72): neither can be told from the other, or from zero. The tier gap itself is +7.4 bp,
  Welch t +1.28.
- **Condition 3 ("above zero on both bar tiers") passed on +1.86 bp, t +0.40**, a tier that is +0.64 per event and
  negative without its best day. It is the thinnest "yes" in the verdict table.
- P0 and cell 22 get worse with regime cuts, not better: cell 22 without July is −0.35 bp (t −0.22, n 366 / 108,
  per event +1.33, w/o best +0.96, w/o top 2 +0.63, share 29%).
- **Effect on the verdict:** cell 7's conditions 1-3 are met, but not robustly: one month or the newest 42 sessions
  decide it. Supports FAIL; says nothing was hidden in a regime for P0 or cell 22.

### F6 (medium) — The two averages disagree; one frozen cell's condition 1 depends on which is used

Code: `s1_inference.py`.

| cell, HOLDOUT | n / sessions | avg of day means (day t) — registered | per event (session-clustered t) | w/o best day | w/o top 2 | best-day share | sessions above zero | week-clustered t |
|---|---|---|---|---|---|---|---|---|
| P0 | 431 / 128 | +2.02 (+0.68) | −0.55 (−0.25) | −1.23 | −1.61 | n/a | 65 of 128 | −0.23 |
| cell 22 | 410 / 126 | +0.89 (+0.60) | **+2.19 (+1.98)** | +1.87 | +1.59 | 16% | 73 of 126 (p 0.045) | +1.82 |
| cell 7 | 223 / 103 | +6.31 (+2.27) | +4.46 (+2.02) | +3.93 | +3.43 | 13% | 63 of 103 (p 0.015) | +1.93 |

- **Cell 22 fails condition 1 on the registered average and would clear 1.5 on the per-event one.** Its 22
  one-shock sessions average −5.8 bp and count as much as busy sessions in the registered form. It still fails
  condition 3 (Live session bars −1.44 bp), 4a on every control (F3) and 5, and drops to t +0.19 without BMNR
  (46% of its summed drift). No change to its FAIL, but "did not repeat" is too flat: it is weaker, not gone.
- Cell 7 clears 1.5 on every form I tried: per event +2.02, week-clustered +1.93, mean of 30 weekly means +1.77,
  of 7 monthly means +1.82, events winsorised at 1% / 99% +2.33, Wilcoxon p 0.016. Day means are not serially
  correlated (lag-1 +0.01), so day clustering is enough.
- Inside cell 7 the structure flips between blocks: the first shock of a session carried DEV (+5.54 bp, t +2.37,
  n 161 / 161, w/o best +5.13, w/o top 2 +4.73, share 8%) and does nothing on the holdout (+1.45 bp, t +0.36,
  n 103 / 103, w/o best +0.59, w/o top 2 −0.17, share 60%); later shocks are +8.98 bp (t +3.09, n 120 / 59,
  per event +7.05, w/o best +5.96, w/o top 2 +5.28, share 17%) against DEV's +4.04 (t +1.53, n 164 / 84).
- On DEV the 4-sigma result also needs the 31-minute refractory rule: all 625 four-sigma minutes give +0.31 bp per
  minute (avg of day means +4.00, t +2.55, w/o best −0.02, w/o top 2 −0.34, share 105%) against +4.29 for the 325
  registered events.
- **Effect on the verdict:** none. It lowers confidence that cell 7 is one stable effect.

### F7 (medium-low) — Capture: recall beats chance, but only because shocks sit inside moves; direction adds nothing

Code: `s5_verdict_capture.py` part (e), `s6_extra.py` part (5). Catalogue is INFRA (57.7% overlap against 60%), so
no capture claim can be made either way; this is about whether the reported numbers mean what they seem to.

- **The registered "event minus placebo" is confounded by which sessions are compared.** Top-25 moves in the 18
  stocks per session: holdout event sessions 0.84 against 0.59 on their placebo sessions (1.41 times); DEV 0.87
  against 0.90 (0.96 times). That alone explains DEV +0.006 flags per event (t +0.16, n 625 / 241) turning into
  holdout +0.070 (t +2.55, n 343 / 116, w/o best +0.056, w/o top 2 +0.039, share 30%).
- **Against random minutes of the same sessions recall does beat chance in both blocks:** DEV 94 of 255 moves
  flagged against 65.6 expected (5%-95%: 53-78; p < 0.001); holdout 51 of 97 against 28.8 (18-41; p 0.0005).
  With the real shocks' sides reshuffled: 69.5 and 31.6 expected.
- **But a shock in the OPPOSITE direction "flags" as many moves:** DEV 94 same-direction against 91 opposite;
  holdout 51 against 46 (binomial p 0.44 / 0.34). In the 30 minutes BEFORE a move starts: 18 same against 31
  opposite on DEV, 20 against 21 on the holdout. Same-direction shocks are ahead only INSIDE moves already under
  way (100 against 66; 56 against 27), where the shock is a piece of the move.
- Size: 51 − 29 = 22 extra flagged moves in 141 sessions, out of 7,050 catalogue moves. Precision is nil
  (HOLDOUT.md: 0.24% of follower-rows, lift +0.10 points, t +1.52; DEV −0.18 points).
- **Effect on the verdict:** none. A bitcoin shock tells you a large move in a crypto stock is more likely nearby
  (volatility clusters), not which way. HOLDOUT.md's "not evidence of capture" is right; the reason is this, not
  only that the sign flipped.

### F8 (low) — Equity list: hindsight names do not make or hide the result; the packs cannot settle survivorship

Code: `s4_regime_list.py`.

| cell 7 (hedged drift, bp) | block | n / sessions | avg | per event | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| 8 names eligible on the first DEV session (COIN, HOOD, MSTR, MARA, RIOT, CLSK, IREN, CORZ) | DEV | 325 / 161 | +4.21 | +3.13 | +2.64 | +2.38 | 16% | +2.43 |
| 10 names that entered later (HUT, BTDR, GLXY, SBET, CIFR, WULF, CRCL, BMNR, BLSH, FIGR; min 2) | DEV | 297 / 148 | +5.96 | +6.24 | +5.78 | +5.27 | 9% | +2.69 |
| 8 names eligible on the first DEV session | HOLDOUT | 223 / 103 | +6.28 | +4.33 | +3.89 | +3.42 | 12% | +2.41 |
| 10 names that entered later | HOLDOUT | 223 / 103 | +6.26 | +4.50 | +3.90 | +3.34 | 14% | +2.01 |

- Cell 7 is the same in the names nobody had to pick with hindsight. Leave-one-name-out day t on the holdout:
  +2.16 (without MARA) to +2.36; no name is over 14% of the summed drift. P0 and cell 22 are name-heavy instead:
  SBET + BMNR are 40% of P0's DEV sum; cell 22 on the holdout is 46% BMNR.
- The point-in-time rule does remove names: BLSH is eligible on 0 holdout sessions, SBET on 37, CONL on 65.
- **Names left off that pass the liquidity rule** (close >= $5, 20-session median dollar volume >= $50M; beta not
  checked; my own December 2026 list): ASST on 83 DEV and 106 holdout sessions, ETOR 36 / 0; crypto-adjacent XYZ,
  GME, PYPL, SOFI on all sessions, BULL 229 / 86, DJT 199 / 0. Funds dropped as "thin" from 23 sample days pass the
  registered rule on most DEV sessions: ARKB 272, BITB 268, ETHE 250, BITU 249, MSTY 191. That exclusion was a
  judgement, not the rule. I could not score them (the reduced bars hold the 30 listed symbols only).
- **BITF, BTBT, CAN, SMLR, ETQ are in none of the 451 packs**, so they are missing for a data reason, not a
  liquidity one. From general knowledge, not checked here: the first three traded under $5 for most of the span,
  so the $5 rule would have dropped them anyway.
- "Survivor-biased" cannot be measured from the packs: of the 4,332 symbols in the first pack, 95% / 87% / 82% /
  89% / 83% / 92% / 87% / 91% / 81% / 85% are present on ten later sample days in date order. The share goes up
  and down, so absence on a day is not a delisting.
- **Effect on the verdict:** none. Any missed names are small and dear to trade; they cannot turn F1 around.

### F9 (low) — The cells are not independent bets

Code: `s6_extra.py` part (1), `s5_verdict_capture.py` part (c).

- 55% of holdout cell-7 shocks (122 of 223) are the same minute as a P0 shock (DEV 60%); 45% of ether shocks (185
  of 410) lie within 2 minutes of a P0 bitcoin shock (DEV 39%). Day means of cell 7 and cell 22 correlate +0.40
  on the holdout. Three frozen cells are fewer than three independent tests, so the Bonferroni figure in F4 is on
  the safe side.
- Viewed as robustness only, the whole registered grid on the holdout is 21 of 24 cells positive, and all seven
  bitcoin-fund cells at 5 minutes have day t +1.86 to +2.74 (cells 1, 4, 7, 10, 13, 16, 19 below). That is not
  seven confirmations: they share events and the hedge leg (day-mean correlations +0.3 to +0.9; cell 7 with cell
  10: +0.93). It does show cell 7 was not a lone lucky pick, and that the 15- and 30-minute cells fade (cells
  3, 6, 21 turn negative).

| 5-minute cell (HOLDOUT, robustness only) | n / sessions | avg | per event | w/o best day | w/o top 2 | best-day share | day t | DEV avg (t) |
|---|---|---|---|---|---|---|---|---|
| 1: IBIT 1m 3-sigma, 18 stocks | 431 / 128 | +5.20 | +2.94 | +2.71 | +2.44 | 10% | +2.59 | +2.50 (+1.77) |
| 4: IBIT 1m 3-sigma, miners | 431 / 128 | +7.14 | +3.46 | +3.11 | +2.75 | 11% | +2.74 | +2.10 (+1.14) |
| 7: IBIT 1m 4-sigma, 18 stocks (frozen) | 223 / 103 | +6.31 | +4.46 | +3.93 | +3.43 | 13% | +2.27 | +4.75 (+2.69) |
| 10: IBIT 1m 4-sigma, miners | 223 / 103 | +6.12 | +4.54 | +3.78 | +3.15 | 18% | +1.86 | +5.18 (+2.18) |
| 13: IBIT 5m 3-sigma, 18 stocks | 304 / 111 | +6.44 | +4.00 | +3.66 | +3.35 | 9% | +2.51 | +1.46 (+0.86) |
| 16: IBIT 5m 3-sigma, miners | 304 / 111 | +7.05 | +4.38 | +3.85 | +3.36 | 13% | +2.01 | +1.04 (+0.49) |
| 19: IBIT 1m 3-sigma, leveraged funds | 416 / 122 | +6.83 | +4.04 | +3.62 | +3.18 | 11% | +2.06 | +3.60 (+1.70) |
| 22: ETHA 1m 3-sigma, ether set (frozen) | 410 / 126 | +0.89 | +2.19 | +1.87 | +1.59 | 16% | +0.60 | +2.98 (+3.03) |

- On the holdout the same pattern as F2 holds for the 3-sigma cells. Cell 1: +6.70 bp with a SPY 2-sigma minute
  (t +2.45, n 186 / 84, per event +4.88, w/o best +4.37, w/o top 2 +3.92, share 12%) and +2.47 without (t +0.98,
  n 245 / 103, per event +1.47, w/o best +0.77, w/o top 2 +0.33, share 49%). Cell 13: +14.49 (t +3.97,
  n 114 / 56, per event +8.68, w/o best +7.96, w/o top 2 +7.37, share 11%) and +0.76 (t +0.27, n 190 / 86,
  per event +1.19, w/o best +0.62, w/o top 2 +0.14, share 50%). On DEV only cell 7 shows it.
- **Effect on the verdict:** none.

## 2. Was the verdict applied mechanically? Yes

Code: `s5_verdict_capture.py` part (a), git history.

- **Order.** PREREG commit 453dbc7e 13:59:07 UTC; build 446b531d 14:31:07; freeze acb174b5 15:02:02, pushed
  15:02:10; `holdout_results.json` created 15:02:20; holdout commit 0a4fd7af 15:03:48.
- **Script.** `holdout/score_frozen.py` on disk and in commit acb174b5 both hash to `69e6aa6e…f8724efa1`, the hash
  in FROZEN.md.
- **Finalists.** DEV day t from my code: cells 22 (+3.03), 7 (+2.69), 8 (+2.67) are the only ones at 2.52 or more;
  one per follower set leaves 22 and 7. P0 goes by rule. No cell, window, horizon or threshold differs from
  PREREG section 7.
- **Conditions.** My own aggregation gives the same seven flags for each of the three cells as
  `holdout_results.json` (21 of 21) and the same registered rows to two decimals.
- **The PROMISING reading.** The third clause is empty when the bar is exactly 1.5; FROZEN.md fixed that before
  the run and it is the literal reading. Cell 22's two unbuilt controls decided nothing.
- **What I cannot prove:** that no holdout table was read before the freeze. File access times do not record it
  on this disk. The analysts' scripts open only `*_dev` tables, and Analyst C's own bar reader has a DEV-end guard.

## 3. What held up

- Day clustering is adequate (no serial correlation of day means; week and month clustering give the same answers).
- One-day carry: none in cell 7 (best-day share 13%; t +1.92 without the top 3 days). P0's holdout total is
  negative per event and cannot be carried by anything.
- A real lead hidden by a wrong beta: no. The 60-session beta gives cell 7 +7.25 bp (t +2.51, n 223 / 103, per
  event +5.20, w/o best +4.60, w/o top 2 +4.17, share 12%) and P0 +2.51 bp (t +0.82, n 431 / 128, per event
  −0.30, w/o best −0.97, w/o top 2 −1.54, share n/a).
- A real lead hidden in a regime, a side or a cohort for P0: no cut of P0 reaches t 1.5 on the holdout.
- The 1x-fund control (no bar-timing artefact at the t + 2 open) and the spot cross-check stand as reported.

## 4. Proposed wording changes (I edited nothing but this file)

1. HOLDOUT.md section 5, first bullet: replace "a real, small, fast lag after the biggest bitcoin shocks" with
   "a 5-minute hedged drift on minutes when bitcoin AND the stock market both jump; after bitcoin-only 4-sigma
   shocks it is +1.0 bp (t +0.27) on the holdout and +1.4 bp (t +0.52) on DEV".
2. HOLDOUT.md "it also misses the placebo test": add "that test had 19-46% power; against same-session controls
   the drift is not chance (p 0.001); the verdict does not depend on it".
3. Memory line: add "bitcoin-only shocks show nothing; the 4-sigma drift is a joint bitcoin + SPY shock effect,
   June-September 2026 on the holdout; costs are 5-8 times the move on LR8-strict, 2.4-3.8 times on LR8".
4. Configuration count: say "190 kinds of configuration; 2,095 DEV and 308 holdout statistic rows written; the
   stats skeptic added about 700 robustness rows".
5. Drop "the only honest open thread" for the treasury names, or restate it as a joint-shock question.

## 5. Limits of this check

- No names outside the 30 reduced symbols were scored (F8).
- Bar tier and bitcoin regime are confounded in the holdout; I cannot say which one the weak October-December
  numbers belong to.
- My same-session controls were chosen after seeing the holdout. They are evidence about the placebo design,
  not a replacement test.
- I did not re-derive costs, betas or bar timing from the raw packs (the builder's independent recompute and
  Analyst C's re-implementation cover those; other skeptics own them).

## 6. Files

Scripts and outputs in `skeptic_stats/` (run with the scratch venv plus scipy on the path):

| script | what | output |
|---|---|---|
| `sk_lib.py` | own event aggregation and statistics (no analyst or holdout module imported) | |
| `s1_inference.py` | frozen cells re-derived; other estimators, clustering, months, names, parts | `out_s1.txt`, `out_s1.json` |
| `s2_counts.py` | statistic rows written by every script; bars restated | `out_s2.txt` |
| `s3_null.py` | minute map (checked against the builder), same-session excess, random-minute null, size profile | `out_s3.txt`, `out_s3.json` |
| `s4_regime_list.py` | bitcoin trend / volatility cuts, cohorts, pack attrition, omitted names | `out_s4.txt`, `out_s4.json` |
| `s5_verdict_capture.py` | verdict flags, placebo power, grid on both blocks, break-even, capture chance | `out_s5.txt`, `out_s5.json` |
| `s6_extra.py` | cell overlap, parts with / without SPY minutes, difference tests, tier × trend, capture direction | `out_s6.txt`, `out_s6.json` |
| `s7_salvage_rows.py`, `s8_table_rows.py` | treasury rows, month cuts, full rows for every number quoted here | `out_s7.txt`, `out_s8.txt` |
