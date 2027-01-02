Educational only — not financial advice

# GW1 — Green-day anatomy and feasibility (BDI green-week push, 2027-01-02)

**Verdict: FAIL for the 4-of-5 target next week (measurement done, no tradable lever that reaches it).** Pre-registration:
`PREREG.md` (commit 525bc0c86a, before any per-session R was computed). Scripts: `build.py` → `analyze.py` → `levers.py`;
small outputs in `out/`.

**Source / basis.** Every R figure is **Live** (journal run 1, closed lots, state-branch heads 2027-01-01 21:22 UTC),
R after costs on the LR8 basis (`mcf.costs.cost_r_lr8`). SPY = Alpaca 1-minute bars (GET). 21 ARENA sessions,
2026-12-02..12-31. Graveyard excluded. Locked block not read. Cross-check: AH −266.1R since ARENA and −208.8R for
12-28..12-31, CAND10 +5.3 / 0 / −1.8 / −8.1 last week and +50.2 / +10.4 / −7.5 / −4.6 by week — all match
`research/week_review_1231/REVIEW.md`.

**Rules in effect inside the window** (ledger): ARENA from 12-02 (one rulebook, −2R per-setup stop), HALT-SCALE-1202
(12-03), ROT-B8 / ACCEL-K12 / GY-MOVE-1228 / GEN-WEEKLY-1227 (12-28), GEN-EXTRA-1228 (12-29), GEN-EXTRA-1229 and
EXT-SL-1229 (12-30). 12-24 is a half day (13:00 close; its "13:00→close" is blank).

**Books.** CAND10 = Primary-candidates top-10 as picked the night before (`membership_log`; 17 "recorded" sessions
12-08..12-31 are the scored set; 12-02..12-07 are "rebuilt" walk-forward, marked * and shown only), all non-Graveyard
accounts, identical signals once. AH = pooled Testing A–H lots. AHG = AH + Gen. LONG / SHORT = AH by side.

**Conflict flag for the coordinator (CLAUDE.md "conflict check").** The owner's "4/5 green days every week" may
conflict with (a) RESEARCH_RULES 41 (green days are shown but NOT judged while the 20-session R per lot ≤ 0; at
Primary's lot correlation ≈ 0.19 and ≈ 38 lots/day, red ≤ 1 day in 20 needs ≈ +0.67R per lot) and (b) C3-BAR2 /
rule 23 "never choose a book by green-day % or smoothness" (fit 92% → check 31% green, −75.6R, P1). This study is a
feasibility measurement only; nothing here selects a book by green %.

## Per-session record

CAND10 R with lots; AH columns; SPY moves in %; net side = (long − short)/all lots; stops = exit 'stop'/'breakeven'.
| Session | CAND10 R (lots) | AH R (lots) | Long R | Short R | SPY 09:50 state % | SPY 09:30–09:50 range % | SPY 09:50→13:00 % | SPY 13:00→close % | AH net side | AH stops | AH top-3 (day sign) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 12-02 | +11.6 (19)* | -82.6 (434) | -6.2 | -76.4 | +0.32 | 0.50 | +0.04 | -0.24 | -0.62 | 104 | RW7-gapdn-bounce-early-short-FD-WB3 -18.2; RW7-gapdn-bounce-early-short-FD -17.3; L3-gap-slope-fromopen-FD -9.3 |
| 12-03 | +5.2 (35)* | -5.2 (365) | +15.6 | -20.7 | +0.17 | 0.35 | +0.72 | -0.08 | -0.00 | 95 | RW7-gapdn-bounce-early-short-FD -15.6; GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3 -6.2; RW5-heat30-flowsell-rsi5pop-gapdn-short-FD -5.4 |
| 12-04 | -11.1 (90)* | -32.0 (356) | -22.9 | -9.1 | -0.46 | 0.74 | -0.26 | -0.10 | -0.48 | 76 | GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-P -8.4; L3-gap-slope-fromopen-FD -7.5; ULT-05-withgap-cont-short -6.5 |
| 12-07 | -10.8 (61)* | -17.5 (365) | -27.1 | +9.6 | -0.22 | 0.49 | -0.57 | +0.26 | -0.52 | 51 | CWT14-failbrk-orl-p10-long-WB5 -10.8; GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-S -8.1; ST7Q-rsi50dn-qqqbelowvwap-long-t1s1-FD -3.4 |
| 12-08 | -0.6 (28) | -31.5 (254) | -2.4 | -29.1 | +0.31 | 0.42 | -0.20 | +0.11 | -0.55 | 55 | GEN-261028-06-RSI5le13-VWAPatrlem0p15-DayRngVsPr -4.3; RW5-heat30-flowsell-rsi5pop-gapdn-short-FD -3.8; RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 -3.6 |
| 12-09 | +1.4 (8) | +57.5 (427) | -29.0 | +86.5 | +0.60 | 0.67 | -0.59 | +0.33 | -0.27 | 119 | RW7-gapdn-bounce-early-short-FD +30.6; RW6-ns2-up3-short-FD +11.8; RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1 +6.5 |
| 12-10 | +34.9 (81) | +49.7 (370) | -56.7 | +106.4 | +0.60 | 1.08 | -2.07 | -0.55 | -0.34 | 108 | GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3 +48.5; GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-S +13.8; L3-gap-slope-fromopen-FD +9.8 |
| 12-11 | +14.5 (11) | -43.3 (288) | -65.8 | +22.4 | +0.07 | 0.55 | +0.91 | -0.61 | +0.27 | 103 | GEN-261205-17-Ret5mge0p21-FromPCATRlem0p96-LAM-S -15.6; GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-Q -11.9; GEN-261027-10-FlowShiftlem1p2-MACDhge0p079-SMA20 -11.8 |
| 12-14 | +3.0 (19) | +22.9 (342) | -46.1 | +69.0 | +0.51 | 0.69 | -1.48 | -0.45 | -0.43 | 83 | RW7-gapdn-bounce-early-short-FD +18.3; GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistl +9.2; RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 +8.3 |
| 12-15 | +17.7 (62) | +115.9 (371) | -12.0 | +128.0 | -0.34 | 0.49 | -0.92 | -0.55 | -0.70 | 76 | GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-S +24.8; GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRo +11.8; RW7-gapdn-bounce-early-short-FD +11.3 |
| 12-16 | -5.2 (33) | -10.7 (467) | +43.2 | -53.9 | -0.36 | 0.43 | +0.61 | +0.36 | +0.28 | 114 | GEN-261205-19-Ret15mATRge0p07-RSI7le30-SMA20slop -11.1; GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt -7.8; ULT-05-withgap-cont-long -7.6 |
| 12-17 | -3.3 (3) | -31.8 (468) | -0.2 | -31.6 | +0.72 | 0.77 | +0.94 | +0.34 | +0.49 | 130 | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWA -8.6; RW7-gapdn-bounce-early-short-FD -7.9; GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem0p59- -6.8 |
| 12-18 | -1.8 (2) | -22.3 (348) | +35.1 | -57.4 | +0.24 | 0.62 | +0.98 | +0.22 | +0.07 | 118 | MF3-open-flowsell-rsi5hi -8.2; RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230 -6.4; RW3-gapdn-rsi5pop-flowsell-short-FD -6.4 |
| 12-21 | -4.8 (13) | -4.4 (211) | +7.4 | -11.8 | -0.17 | 0.49 | +0.09 | +0.11 | +0.08 | 40 | GEN-261205-03-BearDiv-Ret15mge0p54-OPEN-BRvwlt0p -5.3; GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61- -3.7; RW7-gapdn-bounce-early-short-FD -3.6 |
| 12-22 | +0.0 (0) | -34.4 (276) | -5.5 | -28.9 | -0.23 | 0.26 | -0.20 | +0.40 | -0.33 | 45 | RW7-gapdn-bounce-early-short-FD -13.1; GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61- -7.8; GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM -7.0 |
| 12-23 | -1.1 (1) | +40.2 (204) | +66.5 | -26.3 | +0.35 | 0.64 | +0.04 | +0.43 | +0.34 | 33 | GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-Q +30.2; GEN-261220-03-UpWickge0p71-EMAdiffge0p29-PM-QQQg +20.5; GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWA +6.8 |
| 12-24 | -1.6 (2) | -27.9 (106) | -22.9 | -5.0 | +0.24 | 0.38 | +0.23 | half day | +0.45 | 22 | GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-Q -11.2; GEN-261029-05-BearDiv-RSI14ge78-Compress6le0p091 -6.2; L3-gap-slope-fromopen-FD -3.1 |
| 12-28 | +5.3 (5) | -1.6 (172) | +9.0 | -10.6 | -0.12 | 0.35 | +0.20 | +0.21 | -0.29 | 21 | GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3 -6.6; RW3-gapdn-rsi5pop-flowsell-short-FD -4.9; RW7-gapdn-bounce-early-short-FD -2.3 |
| 12-29 | +0.0 (0) | -45.0 (205) | -9.0 | -36.0 | +0.04 | 0.16 | -0.27 | +0.04 | -0.54 | 27 | RW7-gapdn-bounce-early-short-FD -11.4; GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-P -10.6; GEN-261227-01-MACDhge0p078-Slope6lem0p018-OPEN-B -5.5 |
| 12-30 | -1.8 (18) | -0.4 (309) | -26.0 | +25.6 | +0.03 | 0.17 | -0.89 | -0.06 | -0.63 | 69 | GEN-261220-02-BBpctle0p092-SMA20slopege0p29-AM-B -10.0; GEN-261227-01-MACDhge0p078-Slope6lem0p018-OPEN-B -9.4; CWT14-failbrk-orl-p10-long-WB5 -5.5 |
| 12-31 | -8.1 (47) | -161.8 (332) | -27.3 | -134.5 | -0.36 | 0.60 | -0.70 | +0.35 | -0.69 | 143 | RW7-gapdn-bounce-early-short-FD -39.6; GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-P -18.7; GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistl -12.9 |

Totals: CAND10 recorded 17 sessions +48.5R on 333 lots (6 green, 2 with no trades); AH −266.1R on 6,670 lots
(5 green of 21); LONG −182.2R (6 green); SHORT −84.0R (7 green); AHG −392.0R (7 green). Full table incl. CAND5/8/12,
AHG and R by entry window: `out/sessions.csv`.

## 1. What separates green from red days (descriptive; n = 21, CAND10 n = 17 — not a test)

35 comparisons (5 books × 7 features); noise line |t| < √(2 ln 35) ≈ 2.67. Welch t green vs red, Spearman ρ of day R.

| Book | Feature that separates most | Green mean | Red mean | t | ρ |
|---|---|---|---|---|---|
| AH | SPY 09:50→13:00 | −1.00% | +0.10% | −2.82 | −0.34 |
| AH | SPY 09:30–09:50 range | 0.71% | 0.46% | 2.40 | 0.16 |
| CAND10 | SPY 13:00→close | −0.27% | +0.23% | −2.76 | −0.63 |
| LONG | SPY 09:50→13:00 | +0.44% | −0.40% | 3.27 | 0.62 |
| SHORT | SPY 09:50→13:00 | −0.80% | +0.16% | −2.58 | −0.49 |
| SHORT | SPY 13:00→close | −0.23% | +0.17% | −2.41 | −0.51 |

- **Green vs red is mostly the tape after 09:50 against a net-short book** (AH net side −0.28 green / −0.19 red,
  CAND10 −0.80 / −0.78: net side itself does not separate, t −0.45 / −0.11). SPY's path explains 41–48% of the
  LONG and SHORT daily variance and 43–62% of CAND10's (R² on 09:50→close; two legs), but only 13% of AH (the two sides
  cancel: long/short day correlation −0.46). CAND10 loses about 20R per +1% SPY 13:00→close.
- Nothing known at 09:50 separates them at this n: SPY 09:50 state t 1.70 (AH), 0.75 (CAND10); opening range 2.40 / 1.61.
  The post-09:50 SPY moves are known only at the close (KNOWLEDGE 2026-12-31: a close-known day type is selection).
  Any day-type on/off use is a GUARDRAIL (rule 26, PROT-28) — none proposed.
- Stop share is an outcome, not a cause (LONG t −3.03, SHORT −2.67).

## 2. Concentration of red days

- **AH**: 16 red days, −552.4R. On a median red day ~56 setups trade and the worst 3 carry 42% of the gross loss.
  The 5 setups with the largest red-day loss carry 44% of all red-day R (124 of 182 setups lost on red days):

| Setup (AH, all accounts) | Red-day R | Window lots / days | Window R | Avg R | W/o best day | Best-day share | Day t | W/o top 2 |
|---|---|---|---|---|---|---|---|---|
| RW7-gapdn-bounce-early-short-FD | −126.5 | 474 / 21 | −71.0 | −0.150 | −0.244 | n/a (neg) | −2.73 | −0.317 |
| GEN-261026-07 PM short | −40.7 | 224 / 9 | −31.5 | −0.140 | −0.198 | n/a | −0.75 | −0.235 |
| RW3-gapdn-rsi5pop-flowsell-short-FD | −28.4 | 162 / 20 | −17.0 | −0.105 | −0.154 | n/a | −1.78 | −0.208 |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | −24.2 | 159 / 21 | −7.5 | −0.047 | −0.108 | n/a | 0.05 | −0.158 |
| RW7-gapdn-bounce-early-short-FD-WB3 | −22.9 | 67 / 4 | −22.9 | −0.341 | −0.513 | n/a | −2.21 | −0.541 |

  Four of the five are gap-down short fades (earlier exits on them = STOP2 GUARDRAIL; not proposed).
- **AH by entry window (ET)**, red days / green days / all: 09:30–10 +13 / +19 / +32; 10–11 −184 / +55 / −129;
  11–12 −106 / +20 / −86; 12–13 −25 / −4 / −30; 13–14 −146 / +141 / −5; 14–16 −103 / +55 / −48. The 13–14 window is
  the afternoon short bet (swings ±140R by tape, ~0 net); 10–12 is net negative on all days. One month, descriptive.
- **CAND10**: 9 red days total only −28.4R (median −1.8R) vs +76.9R on 6 green days. Red days are small and made by
  1–2 setups (median 2 setups traded; worst 3 = 100% of gross loss). From 12-16 the group traded 0–13 lots a day
  (2 sessions with no trade): one stop makes a red day. The largest red-day loser is GEN-261020-10 ORBfailDn AM short
  (−15.9R on red days, in-group 109 lots / 5 days +40.6R, avg +0.372, w/o best day −0.103, best-day share 120%,
  day t 0.39, w/o top 2 −0.361: a one-day record).

## 3. Feasibility of ≥ 80% green days (method pre-registered)

| Book | Days | Mean R/day | SD | Skew | Median | Lots/day | Avg R/lot | Shrunk R/lot | F1 P(green) | Boot P(green) obs / shrunk / zero | Boot P(≥4 of 5) obs / shrunk / zero | Mean needed for 80% (normal / skew-adj) | Per lot needed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CAND10 | 17 | +2.85 | 10.55 | +2.10 | −0.64 | 19.6 | +0.146 | +0.069 | 0.61 | 0.35 / 0.29 / 0.30 | 0.06 / 0.03 / 0.03 | +8.9 / +10.0 | +0.45 |
| CAND5 | 17 | +2.37 | 10.07 | +2.58 | 0.00 | 12.6 | +0.188 | +0.070 | 0.59 | 0.35 / 0.24 / 0.24 | 0.05 / 0.01 / 0.01 | +8.5 / +9.7 | +0.67 |
| CAND8 | 17 | +2.90 | 10.79 | +2.24 | 0.00 | 18.0 | +0.161 | +0.075 | 0.61 | 0.41 / 0.30 / 0.30 | 0.10 / 0.03 / 0.03 | +9.1 / +10.3 | +0.51 |
| CAND12 | 17 | +3.09 | 12.72 | +1.28 | −1.57 | 32.6 | +0.095 | +0.053 | 0.60 | 0.35 / 0.36 / 0.35 | 0.05 / 0.06 / 0.06 | +10.7 / +11.5 | +0.33 |
| AH | 21 | −12.67 | 55.16 | −0.28 | −17.48 | 317.6 | −0.040 | −0.041 | 0.41 | 0.24 / 0.24 / 0.48 | 0.01 / 0.01 / 0.16 | +46.4 / +45.7 | +0.15 |
| AHG | 21 | −18.66 | 54.00 | −0.93 | −9.10 | 382.9 | −0.049 | −0.050 | 0.37 | 0.33 / 0.33 / 0.67 | 0.04 / 0.05 / 0.46 | +45.4 / +43.0 | +0.12 |
| LONG | 21 | −8.67 | 31.89 | +0.50 | −8.95 | 123.0 | −0.071 | −0.072 | 0.39 | 0.29 / 0.29 / 0.48 | 0.03 / 0.03 / 0.17 | +26.8 / +27.6 | +0.22 |
| SHORT | 21 | −4.00 | 61.83 | +0.43 | −11.77 | 194.7 | −0.021 | −0.023 | 0.47 | 0.34 / 0.33 / 0.33 | 0.05 / 0.04 / 0.05 | +52.0 / +53.3 | +0.27 |

Bootstrap = i.i.d. days, 20,000 weeks, seed 20270102; 2-day blocks give the same picture (CAND10 P(≥4/5) 0.11 / 0.06 /
0.07; all in `out/results.json`). Shrunk = C3-BAR2 n/(n+150)·avg + 150/(n+150)·(−0.10) per lot × lots/day.

- **The normal model overstates CAND10's green rate** (0.61) because its days are strongly right-skewed (skew +2.1,
  median −0.64): many small red days, a few big green ones. Resampling its own days gives 0.29–0.38.
- **F2 decomposition (setup-day panel).** AH: 52.5 setups active a day, setup-day mean −0.24R, sd 4.51R, 6.05 lots per
  setup-day, mean pairwise correlation ρ = 0.074 (same side 0.227; shorts with shorts **0.375**; longs with longs
  −0.004; long with short −0.093). μ/σ ≈ √n·(m/s)/√(1+(n−1)ρ) caps at (m/s)/√ρ as the count grows, so:
  - 80% green needs m/s ≥ 0.84·√ρ: **0.23 at ρ 0.074** (≈ +1.0R per setup-day, ≈ +0.17R per lot), **0.52 for a
    shorts-only book at ρ 0.375** (≈ +0.38 to +0.43R per lot whatever the count: 5, 10, 20 or 40 short setups).
  - Needed per lot at ρ 0.074: n = 5 +0.32R, 10 +0.26, 20 +0.22, 40 +0.20 (ρ halved: +0.30 / +0.23 / +0.18 / +0.16).
    For a long-only panel (ρ ≈ 0): n = 20 +0.14R, 40 +0.10R.
  - CAND10: 3.3 setups active a day; its ρ is not estimable at the pre-registered ≥ 8 common days (0 pairs;
    deviation: ≥ 5 days gives 1 pair, ρ 0.86 — unusable). With AH's ρ, the infinite-count cap is P(green) 0.67 at its
    observed m/s 0.117 and **0.58 at the shrunk edge**; with the short-book ρ it is 0.58 / 0.54.
- **Realistic next week.** Honest prior = scenario (b), shrunk: CAND10 ≈ 30% green days (1.5 of 5), P(≥ 4 of 5) ≈ 3–6%;
  AH ≈ 24% (1.2 of 5), P(≥ 4 of 5) ≈ 1–3%. Even at CAND10's observed (unshrunk) forward mean: 35–38%, 6–11%.
  **4 of 5 green next week is not a realistic expectation from any book MCF has.** It needs roughly 3–6× the best
  honest per-lot edge (CAND10 shrunk +0.069R → +0.2 to +0.45R per lot) with many low-correlation setups, or a much
  busier group at the same edge.

## 4. Three most promising levers that are NOT guarded (each still needs its own test)

1. **Let the exit rules act (FOOTRACE-EXIT as written)** — already WK-01 (owner card); not duplicated here, only
   sized. Walk-forward (each night, setups whose Live record before that session meets FOOTRACE-EXIT: ≥ 15 traded
   days, ≥ 30 lots, avg ≤ 0, w/o best day ≤ 0, day t ≤ −1.5), AH book, simple subtraction (slots do not bind; what
   freed seats would trade is unknown), 1 configuration, exploratory (designed after parts 1–3): +36.3R over 21
   sessions (445 lots), worst day −161.8 → −121.2R, green days 5 → 7 (both flips are near-zero days: −1.6 → +0.7,
   −0.4 → +0.3), median day −17.5 → −19.9R, 12 days better / 7 worse, day t of the removed R −0.61 (weak).
   Per setup removed: RW7-…-FD −28.8R, CWT14-failbrk-pdl-p10-lowvol-long-WB3 −13.7, MF4-h40-open-flowsell −2.2,
   ST7-…-FD-WB1 −1.1 (4 improve), GEN-261027-01 +0.8, CWT14-failbrk-orl-p10-long-WB5 +8.7 (2 worsen). Honest size:
   ≈ +1.7R/session and the worst-day tail, not a green-day engine. Owner card (WK-01) + Friday window.
2. **Score the candidate group on market-adjusted R (report column, `mcf/analytics/madj.py`)** — CAND10 is 80% short by
   lots and 43–62% of its daily variance is SPY after 09:50 (−20R per +1% SPY 13:00→close); taking the tape out cuts
   its day SD 10.55 → 6.99R (μ/σ 0.27 → 0.41; normal P(green) 0.61 → 0.66). A candidate whose edge is not the
   afternoon tape is the only kind that can be green on both tapes. Report-only: no guardrail; using it to pick
   Primary is an owner question (promotion hold). Must not become "choose by smoothness" (C3-BAR2).
3. **Breadth of low-correlation, above-cost setups through the normal pipeline (seat quality, WK-06)** — the short
   book is one bet (shorts ρ 0.375: more short setups cannot lift green odds; +0.38–0.43R/lot needed at any count), while
   long/long ρ ≈ 0 and long/short −0.09 mean independent setups do add up (+0.10–0.14R/lot at 20–40 long-side
   setups). Today the candidate group has 3.3 active setups a day and 2 no-trade sessions in 17. Only via the
   admission rules, equal flat risk, and never promoting a setup because it offsets another (**"hedge promotions"
   and "sizing tilts" are GUARDRAILS — owner must ask**); the `--min-long` / side mix of generator picks is an
   owner question (WK-06).

Not proposed (guarded, prior results): day-type switches on the post-09:50 tape (PROT-28, rule 26); earlier exits on
gap-down short fades (STOP2; REVIEW.md: "close shorts at 15:00" would have cost ≈ 156R over 16 sessions); daily /
cross-setup caps on the 10–12 or 13–14 windows (PROT-23, rule 26); books by green % (C3-BAR2, fit 92% → 31%).

**Configurations:** Part 3 = 8 series × (F1, F1b, F3 × 3 scenarios × 2 bootstrap variants) = 64 cells, all
reported; Part 1 = 35 comparisons; Part 4 = 1 walk-forward exit config + 8 tape regressions + 1 correlation-threshold
deviation (labelled). Nothing selected.

**Green-day impact.** None shown that reaches 4 of 5. Realistic: CAND10 ~1.5 green days a week, AH ~1.2; the exit
rules acting would add roughly +1.7R a session and trim the worst day, flipping only near-zero days.
