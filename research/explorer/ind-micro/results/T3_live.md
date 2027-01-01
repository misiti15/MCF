Educational only — not financial advice

# I12 Test 3 (Live part): bar shape at entry, in our setups (Live and Live Graveyard)

Report only. Rule 26: nothing here is a gate, a switch or a filter proposal, for any setup or group. Plan: `../PREREG.md` "T3. In setups". Sources are never pooled: **Live** (run kind "paper", closed trades 2026-10-06..2026-12-31, LR8 cost basis) and **Live Graveyard** (own table). The 2-year screen is a separate part. x = side x reading at the last 3-minute bar of the traded stock that had closed when the signal fired: higher = the last bars leaned the trade's way.

## Plain-English reading

1. **No separation shown: 0 of the 4 primary Live slopes pass.** Close location of the last bar (x1): USES +0.003 R per sd (95% CI -0.063 to +0.070, day t +0.09, Holm p 1.00; 1,317 trades, 46 days, 10 setups); NOT -0.008 (-0.025 to +0.009, day t -0.95, Holm p 1.00; 30,896 trades, 61 days, 222 setups). Closes in a row (x2): USES +0.021 (-0.041 to +0.082, day t +0.68, Holm p 1.00); NOT +0.011 (-0.005 to +0.027, day t +1.39, Holm p 0.68).
2. **The big group is measured tightly and is flat.** In NOT (30,896 trades, 61 sessions) the test could have seen a slope of about 0.024 R per sd (80% power, before Holm); what it found is -0.008 (x1) and +0.011 (x2). Top third minus bottom third: x1 -0.013 R (95% CI -0.056 to +0.029), x2 +0.035 R (-0.006 to +0.075). AUC 0.503 and 0.509 (0.5 = coin flip). Setups leaning + / -: 109 / 113 (x1), 128 / 94 (x2).
3. **Without the best days nothing appears.** x1 NOT without its best day -0.003, without the top 2 -0.001, without 2026-11-25 -0.003; x2 NOT +0.008 / +0.005 / +0.015. x1 USES -0.035 / -0.046 / +0.007; x2 USES -0.013 / -0.018 / +0.020.
4. **One trade per bet (same stock, side, 5-min bar; planned):** x1 USES +0.007 (t +0.22), NOT -0.005 (t -0.60); x2 USES +0.026 (t +0.86), NOT +0.010 (t +1.28). None reaches t 2.
5. **Against same-side trades at the same 5-min bar (I1's control; planned):** x1 USES -0.023 (t -1.12), NOT +0.010 (t +1.43); x2 USES +0.030 (t +1.31), NOT +0.018 (95% CI +0.004 to +0.032, t +2.51). That last row is the only one of the 8 check rows above t 2: among trades fired in the same 5 minutes on the same side, stocks with more closes in a row the trade's way did slightly better. It is 1 of 8 checks, unadjusted, about 1.8 hundredths of an R per sd, and the raw slope it checks does not pass (Holm p 0.68). By the plan's wording rule it is not a pass.
6. **Before / after ARENA 2026-12-02:** x1 NOT -0.007 (t -0.72, 40 days) then -0.012 (t -1.08, 21 days); x2 NOT +0.014 (t +1.49, 40 days) then -0.004 (t -0.31, 21 days); x1 USES +0.006 (t +0.20, 33 days) then -0.041 (t -0.70, 13 days); x2 USES +0.019 (t +0.66, 33 days) then -0.004 (t -0.07, 13 days). Flat in both eras. Size (0.125%), the -2R per-setup stop, the cost filter and SHOCK-V all started on 12-02, so the split cannot credit one of them.
7. **Sides (described):** x1 NOT longs +0.004 (t +0.32, 61 days), shorts -0.019 (t -1.87, 61 days); x2 NOT longs +0.025 (t +2.13, 61 days), shorts -0.001 (t -0.13, 61 days). Splits are not tests; none is adjusted.
8. **USES is small and mixed.** 1,366 Live trades (767 from the wick-condition generator setups, 517 from the CWT12 coil, 82 from the CWT09 lower-half setups); it clears the plan's size bar (10 setups of 20+ trades, 1,317 trades, 46 sessions) but could only have seen a slope of about 0.09 R per sd. USES minus NOT: x1 +0.011 (t +0.33), x2 +0.009 (t +0.31): no difference shown. A USES setup already cuts on bar shape, so its x has a narrow range; a flat slope there does not judge its rule.
9. **Live Graveyard (separate, never pooled):** x1 USES +0.036 (day t +1.00, 1,156 trades, 34 days), NOT -0.009 (day t -0.86, 15,021 trades, 50 days); x2 USES +0.036 (day t +1.58), NOT -0.000 (day t -0.03). None reaches |t| 2.
10. **Bottom line:** in 61 Live sessions the shape of the stock's last 3-minute bars at entry (where the bar closed, how many closes in a row went the trade's way) did not separate winners from losers inside our setups, in the setups that read bar shape or in the rest. Of the 20 described rows (4 other readings, and the Graveyard), 1 reaches |t| 2 unadjusted (largest Live: side x ms_hhll in NOT, +0.016, t +2.02, without the top 2 days +0.006); with 20 rows about one is expected by chance. It cannot raise the I12 verdict (PREREG), and no gate, switch or filter follows from it.

## What was scored

- Live: 32,926 closed trades, 61 sessions (2026-10-06..2026-12-31), 316 setups; 16,005 long / 16,921 short; 8,040 trades from 12-02. Live Graveyard: 16,463 trades, 50 sessions, 136 setups. No trade without R. LR8 costs (`mcf.costs.with_cost_r`).
- Groups (file `t3_live_rules.csv`, committed before any R was loaded; 316 setups): **USES bar shape = 14 setups** (10 generator setups with an `upper_wick` / `lower_wick` condition on the 5-min decision bar; 2 CWT09 "bounce bar closes in the lower half of its range"; 2 CWT12 coil "last 4 / 6 bars each narrow and closing just under the high"). **NOT = 300 setups**, of which 3 read only the opening candle's colour (CANDLE_COLOUR) and 9 compare the bar with the previous bar's high / low only (PREV_BAR). Unknown: 2 setups (3 Live trades, left out). No Live rule reads a direction streak, an inside / outside bar, an engulfing bar or a pin-bar flag.
- **A judgement call, made before R:** the CWT12 coil is in USES because the plan says "a count of bars in a row"; it is a run of NARROW bars, not a run of up or down closes. USES is therefore shown with and without it below ([added]).
- Reading at entry: `mslib.ms_feats` (the pack's own function) on the traded stock's Hunch 3-min bars built from its 1-min SIP bars (Hunch's 200 names from the 2-year backtest bars on disk; the other traded symbols fetched for their traded days: 19,996 symbol-days, 1,002 Alpaca GET requests, all symbols returned bars). Taken at the last 3-min bar closed at or before the signal time (0 to 180 seconds old, median 93). Dropped: 0 Live and 0 Graveyard trades (every trade had a bar). Input check: for the 8,605 Live + 3,731 Graveyard trades on the 200 names, all 9,685 different (stock, session, bar) cells equal the pack's own cells for all 6 readings (0 cells differ by more than 0.002; largest difference 0.00024 = float16 rounding; log in `t3_live_entry_log.txt`).
- Tick lumpiness: the last bar closed exactly at its high or low (clv0 = +-1) in 7,656 of 32,926 Live trades (23%); 390 had no range and 126 no trade in the reading bar (clv0 = 0, streak = 0 there).
- Overlap: the 32,926 Live trades are 27,239 different bets (same stock, side, 5-min bar); 30% of trades share a bet with another trade. They sit in 5,439 date x 5-min bar x side cells on 61 days.

## Live: group averages (R after costs, LR8 basis; context, not a result of this test)

| source | group | cut | trades | sessions | setups | avg R | day t | avg R w/o best day | avg R w/o top 2 days | best day | best day's share of total R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Live | USES | all | 1,366 | 49 | 14 | -0.045 | -0.82 | -0.149 | -0.168 | 2026-11-20 | n/a (total R <= 0) |
| Live | USES | before 12-02 | 1,074 | 33 | 9 | -0.062 | -1.88 | -0.200 | -0.225 | 2026-11-20 | n/a (total R <= 0) |
| Live | USES | from 12-02 | 292 | 16 | 9 | +0.017 | +0.25 | -0.060 | -0.141 | 2026-12-16 | over 100%: the rest of the record is negative |
| Live | USES | long | 743 | 32 | 8 | -0.147 | -0.94 | -0.177 | -0.210 | 2026-12-16 | n/a (total R <= 0) |
| Live | USES | short | 623 | 37 | 6 | +0.076 | -0.62 | -0.153 | -0.191 | 2026-11-20 | over 100%: the rest of the record is negative |
| Live | NOT | all | 31,557 | 61 | 300 | -0.146 | -6.55 | -0.151 | -0.158 | 2026-12-15 | n/a (total R <= 0) |
| Live | NOT | before 12-02 | 23,809 | 40 | 238 | -0.177 | -6.89 | -0.187 | -0.199 | 2026-11-12 | n/a (total R <= 0) |
| Live | NOT | from 12-02 | 7,748 | 21 | 201 | -0.051 | -2.04 | -0.064 | -0.073 | 2026-12-15 | n/a (total R <= 0) |
| Live | NOT | long | 15,262 | 61 | 161 | -0.149 | -4.82 | -0.163 | -0.174 | 2026-11-25 | n/a (total R <= 0) |
| Live | NOT | short | 16,295 | 61 | 146 | -0.144 | -3.08 | -0.166 | -0.176 | 2026-11-20 | n/a (total R <= 0) |
| Live | USES | kind: BAR_RUN | 517 | 13 | 2 | -0.164 | -1.71 | -0.210 | -0.243 | 2026-10-15 | n/a (total R <= 0) |
| Live | USES | kind: CLOSE_LOCATION | 82 | 20 | 2 | -0.391 | -0.17 | -0.462 | -0.506 | 2026-10-30 | n/a (total R <= 0) |
| Live | USES | kind: WICK | 767 | 36 | 10 | +0.072 | -0.29 | -0.108 | -0.142 | 2026-11-20 | over 100%: the rest of the record is negative |
| Live Graveyard | USES | all | 1,158 | 34 | 6 | -0.137 | -1.40 | -0.168 | -0.195 | 2026-11-09 | n/a (total R <= 0) |
| Live Graveyard | USES | before 12-02 | 949 | 24 | 5 | -0.147 | -1.03 | -0.185 | -0.216 | 2026-11-09 | n/a (total R <= 0) |
| Live Graveyard | USES | from 12-02 | 209 | 10 | 3 | -0.094 | -0.94 | -0.250 | -0.355 | 2026-12-18 | n/a (total R <= 0) |
| Live Graveyard | USES | long | 996 | 30 | 4 | -0.160 | -2.31 | -0.197 | -0.231 | 2026-11-09 | n/a (total R <= 0) |
| Live Graveyard | USES | short | 162 | 21 | 2 | -0.000 | +0.87 | -0.072 | -0.145 | 2026-11-02 | n/a (total R <= 0) |
| Live Graveyard | NOT | all | 15,305 | 50 | 130 | -0.138 | -5.85 | -0.147 | -0.152 | 2026-11-10 | n/a (total R <= 0) |
| Live Graveyard | NOT | before 12-02 | 11,086 | 29 | 79 | -0.146 | -6.15 | -0.159 | -0.165 | 2026-11-10 | n/a (total R <= 0) |
| Live Graveyard | NOT | from 12-02 | 4,219 | 21 | 74 | -0.119 | -2.59 | -0.133 | -0.147 | 2026-12-08 | n/a (total R <= 0) |
| Live Graveyard | NOT | long | 9,101 | 50 | 71 | -0.138 | -2.88 | -0.156 | -0.173 | 2026-11-25 | n/a (total R <= 0) |
| Live Graveyard | NOT | short | 6,204 | 50 | 62 | -0.139 | -2.69 | -0.150 | -0.162 | 2026-11-20 | n/a (total R <= 0) |
| Live Graveyard | USES | kind: BAR_RUN | 726 | 16 | 2 | -0.190 | -2.25 | -0.244 | -0.279 | 2026-11-09 | n/a (total R <= 0) |
| Live Graveyard | USES | kind: CLOSE_LOCATION | 162 | 21 | 2 | -0.000 | +0.87 | -0.072 | -0.145 | 2026-11-02 | n/a (total R <= 0) |
| Live Graveyard | USES | kind: WICK | 270 | 14 | 2 | -0.079 | -1.05 | -0.189 | -0.256 | 2026-12-18 | n/a (total R <= 0) |

These averages mix many setups and rule eras. Where the total is negative no day "carries" it. USES WICK's positive Live average is one day: without its best day it is negative (see the per-setup table).

## Live: the slopes (source: Live, LR8 costs; the first 4 rows are primary, Holm over 4)

| reading | group | trades | days | setups | slope R per sd | 95% CI | day t | p | Holm p (4) | day-and-ticker t | best day | best day's share | w/o best day | w/o top 2 days | w/o 11-25 | top minus bottom third (R) | its 95% CI | AUC | setups + / - | smallest slope the test could see (80% power) | wording |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x1 = side x clv0 (close location of the last 3-min bar) | USES | 1,317 | 46 | 10 | +0.003 | -0.063 to +0.070 | +0.09 | 0.925 | 1.00 | +0.09 | 2026-11-20 | n/a (sign flips) | -0.035 | -0.046 | +0.007 | +0.001 | -0.208 to +0.211 | 0.517 | 2 / 8 | 0.094 | no separation shown |
| x1 = side x clv0 (close location of the last 3-min bar) | NOT | 30,896 | 61 | 222 | -0.008 | -0.025 to +0.009 | -0.95 | 0.346 | 1.00 | -0.95 | 2026-11-25 | 54% | -0.003 | -0.001 | -0.003 | -0.013 | -0.056 to +0.029 | 0.503 | 109 / 113 | 0.024 | no separation shown |
| x2 = side x ms_streak (closes in a row) | USES | 1,317 | 46 | 10 | +0.021 | -0.041 to +0.082 | +0.68 | 0.502 | 1.00 | +0.66 | 2026-11-20 | n/a (sign flips) | -0.013 | -0.018 | +0.020 | -0.022 | -0.158 to +0.114 | 0.527 | 6 / 4 | 0.087 | no separation shown |
| x2 = side x ms_streak (closes in a row) | NOT | 30,896 | 61 | 222 | +0.011 | -0.005 to +0.027 | +1.39 | 0.169 | 0.68 | +1.38 | 2026-10-14 | 31% | +0.008 | +0.005 | +0.015 | +0.035 | -0.006 to +0.075 | 0.509 | 128 / 94 | 0.023 | no separation shown |
| side x ms_pos3 (close inside the 3-bar range) | USES | 1,317 | 46 | 10 | -0.038 | -0.105 to +0.029 | -1.14 | 0.259 | described | -1.15 | 2026-10-15 | 54% | -0.018 | -0.007 | -0.038 | -0.099 | -0.260 to +0.062 | 0.498 | 2 / 8 | 0.095 |  |
| side x ms_pos3 (close inside the 3-bar range) | NOT | 30,896 | 61 | 222 | +0.004 | -0.015 to +0.023 | +0.40 | 0.692 | described | +0.40 | 2026-10-15 | 88% | +0.000 | -0.003 | +0.008 | +0.014 | -0.024 to +0.053 | 0.514 | 110 / 112 | 0.027 |  |
| side x ms_body3 (3-bar body / range) | USES | 1,317 | 46 | 10 | -0.077 | -0.170 to +0.016 | -1.66 | 0.104 | described | -1.66 | 2026-11-20 | 40% | -0.038 | -0.009 | -0.077 | -0.220 | -0.505 to +0.065 | 0.476 | 1 / 9 | 0.132 |  |
| side x ms_body3 (3-bar body / range) | NOT | 30,896 | 61 | 222 | +0.003 | -0.014 to +0.021 | +0.36 | 0.718 | described | +0.36 | 2026-11-12 | 76% | +0.001 | -0.002 | +0.004 | +0.011 | -0.029 to +0.052 | 0.510 | 103 / 119 | 0.025 |  |
| side x ms_wick3 (net lower-wick share, 3 bars) | USES | 1,317 | 46 | 10 | -0.007 | -0.061 to +0.046 | -0.28 | 0.783 | described | -0.29 | 2026-10-21 | n/a (sign flips) | +0.006 | +0.014 | -0.006 | -0.055 | -0.222 to +0.112 | 0.491 | 4 / 6 | 0.076 |  |
| side x ms_wick3 (net lower-wick share, 3 bars) | NOT | 30,896 | 61 | 222 | +0.009 | -0.012 to +0.030 | +0.89 | 0.379 | described | +0.88 | 2026-11-05 | 46% | +0.005 | +0.002 | +0.013 | +0.030 | -0.023 to +0.083 | 0.511 | 118 / 104 | 0.030 |  |
| side x ms_hhll (higher-high run minus lower-low run) | USES | 1,317 | 46 | 10 | -0.016 | -0.080 to +0.047 | -0.52 | 0.609 | described | -0.52 | 2026-11-05 | 77% | -0.004 | +0.013 | -0.017 | -0.102 | -0.283 to +0.079 | 0.496 | 3 / 7 | 0.090 |  |
| side x ms_hhll (higher-high run minus lower-low run) | NOT | 30,896 | 61 | 222 | +0.016 | +0.000 to +0.031 | +2.02 | 0.047 | described | +2.06 | 2026-11-20 | 27% | +0.011 | +0.006 | +0.012 | +0.042 | +0.003 to +0.081 | 0.513 | 116 / 106 | 0.022 |  |

"Best day's share" is the share of the slope that one day supplies; "n/a (sign flips)" = the slope changes sign or more than all of it sits in that day. Setups + / - = how many setups lean each way.

## Live: checks of the 4 primary slopes (planned, 8 rows)

| reading | group | check | rows | days | slope | 95% CI | day t | w/o best day | w/o top 2 days | w/o 11-25 |
|---|---|---|---|---|---|---|---|---|---|---|
| x1 = side x clv0 | USES | one trade per bet (stock, side, 5-min bar) | 1,282 | 46 | +0.007 | -0.060 to +0.075 | +0.22 | -0.023 | -0.034 | +0.012 |
| x1 = side x clv0 | USES | same 5-min bar and side (setup + date x bar x side fixed effects) | 1,317 | 46 | -0.023 | -0.065 to +0.019 | -1.12 | -0.013 | -0.006 | -0.018 |
| x1 = side x clv0 | NOT | one trade per bet (stock, side, 5-min bar) | 25,455 | 61 | -0.005 | -0.022 to +0.012 | -0.60 | +0.000 | +0.002 | +0.000 |
| x1 = side x clv0 | NOT | same 5-min bar and side (setup + date x bar x side fixed effects) | 30,896 | 61 | +0.010 | -0.004 to +0.025 | +1.43 | +0.007 | +0.004 | +0.011 |
| x2 = side x ms_streak | USES | one trade per bet (stock, side, 5-min bar) | 1,282 | 46 | +0.026 | -0.035 to +0.087 | +0.86 | -0.001 | -0.008 | +0.028 |
| x2 = side x ms_streak | USES | same 5-min bar and side (setup + date x bar x side fixed effects) | 1,317 | 46 | +0.030 | -0.016 to +0.075 | +1.31 | +0.018 | +0.009 | +0.032 |
| x2 = side x ms_streak | NOT | one trade per bet (stock, side, 5-min bar) | 25,455 | 61 | +0.010 | -0.006 to +0.027 | +1.28 | +0.008 | +0.005 | +0.015 |
| x2 = side x ms_streak | NOT | same 5-min bar and side (setup + date x bar x side fixed effects) | 30,896 | 61 | +0.018 | +0.004 to +0.032 | +2.51 | +0.015 | +0.013 | +0.020 |

## Live: inside the kinds (described; 10 rows [added] before R, the CANDLE_COLOUR rows are the plan's own)

| reading | kind | trades | days | setups | slope | 95% CI | day t | w/o best day | w/o top 2 days | note |
|---|---|---|---|---|---|---|---|---|---|---|
| x1 = side x clv0 | USES: WICK only | 718 | 31 | 6 | +0.023 | -0.084 to +0.130 | +0.44 | -0.048 | -0.061 | [added] |
| x1 = side x clv0 | USES: CLOSE_LOCATION only | 82 | 20 | 2 | -0.087 | -0.416 to +0.241 | -0.56 | +0.003 | +0.098 | too few to test; [added] |
| x1 = side x clv0 | USES: BAR_RUN only (CWT12 coil) | 517 | 13 | 2 | -0.010 | -0.110 to +0.090 | -0.23 | +0.029 | +0.048 | too few to test; [added] |
| x1 = side x clv0 | USES without BAR_RUN | 800 | 42 | 8 | +0.012 | -0.089 to +0.113 | +0.24 | -0.053 | -0.064 | [added] |
| x1 = side x clv0 | NOT: PREV_BAR only | 716 | 43 | 7 | +0.063 | -0.045 to +0.170 | +1.17 | +0.016 | +0.000 | [added] |
| x1 = side x clv0 | NOT: CANDLE_COLOUR only | 84 | 42 | 2 | +0.181 | -0.010 to +0.373 | +1.92 | +0.161 | +0.135 | too few to test; planned, described (not an extra configuration) |
| x2 = side x ms_streak | USES: WICK only | 718 | 31 | 6 | +0.036 | -0.070 to +0.142 | +0.69 | -0.027 | -0.038 | [added] |
| x2 = side x ms_streak | USES: CLOSE_LOCATION only | 82 | 20 | 2 | -0.146 | -0.444 to +0.152 | -1.02 | -0.040 | +0.036 | too few to test; [added] |
| x2 = side x ms_streak | USES: BAR_RUN only (CWT12 coil) | 517 | 13 | 2 | +0.025 | -0.028 to +0.078 | +1.04 | +0.012 | +0.003 | too few to test; [added] |
| x2 = side x ms_streak | USES without BAR_RUN | 800 | 42 | 8 | +0.018 | -0.082 to +0.117 | +0.36 | -0.040 | -0.050 | [added] |
| x2 = side x ms_streak | NOT: PREV_BAR only | 716 | 43 | 7 | +0.017 | -0.059 to +0.094 | +0.46 | +0.005 | -0.004 | [added] |
| x2 = side x ms_streak | NOT: CANDLE_COLOUR only | 84 | 42 | 2 | +0.174 | -0.033 to +0.381 | +1.70 | +0.139 | +0.107 | too few to test; planned, described (not an extra configuration) |

USES with or without the CWT12 coil gives the same answer: flat. The CANDLE_COLOUR rows are 2 setups and fewer than 200 trades: too few to test, shown only because the plan lists them.

## Live: before / after ARENA 2026-12-02, to 12-24 only, and by side (splits of the same samples; not tests)

| source | reading | group | split | trades | days | setups | slope | 95% CI | day t |
|---|---|---|---|---|---|---|---|---|---|
| Live | x1 = side x clv0 | USES | era: before 12-02 | 1,074 | 33 | 9 | +0.006 | -0.058 to +0.071 | +0.20 |
| Live | x1 = side x clv0 | USES | era: from 12-02 | 243 | 13 | 5 | -0.041 | -0.169 to +0.087 | -0.70 |
| Live | x1 = side x clv0 | USES | to 12-24 only | 1,222 | 43 | 9 | +0.012 | -0.054 to +0.077 | +0.36 |
| Live | x1 = side x clv0 | USES | side: short | 623 | 37 | 6 | +0.027 | -0.096 to +0.149 | +0.44 |
| Live | x1 = side x clv0 | USES | side: long | 694 | 21 | 4 | -0.018 | -0.093 to +0.058 | -0.49 |
| Live | x1 = side x clv0 | NOT | era: before 12-02 | 23,596 | 40 | 196 | -0.007 | -0.028 to +0.013 | -0.72 |
| Live | x1 = side x clv0 | NOT | era: from 12-02 | 7,300 | 21 | 140 | -0.012 | -0.036 to +0.012 | -1.08 |
| Live | x1 = side x clv0 | NOT | to 12-24 only | 30,018 | 57 | 221 | -0.009 | -0.026 to +0.008 | -1.04 |
| Live | x1 = side x clv0 | NOT | side: short | 16,053 | 61 | 116 | -0.019 | -0.039 to +0.001 | -1.87 |
| Live | x1 = side x clv0 | NOT | side: long | 14,843 | 61 | 111 | +0.004 | -0.020 to +0.028 | +0.32 |
| Live | x2 = side x ms_streak | USES | era: before 12-02 | 1,074 | 33 | 9 | +0.019 | -0.039 to +0.076 | +0.66 |
| Live | x2 = side x ms_streak | USES | era: from 12-02 | 243 | 13 | 5 | -0.004 | -0.122 to +0.115 | -0.07 |
| Live | x2 = side x ms_streak | USES | to 12-24 only | 1,222 | 43 | 9 | +0.028 | -0.031 to +0.088 | +0.95 |
| Live | x2 = side x ms_streak | USES | side: short | 623 | 37 | 6 | +0.032 | -0.092 to +0.155 | +0.52 |
| Live | x2 = side x ms_streak | USES | side: long | 694 | 21 | 4 | +0.010 | -0.038 to +0.058 | +0.45 |
| Live | x2 = side x ms_streak | NOT | era: before 12-02 | 23,596 | 40 | 196 | +0.014 | -0.005 to +0.033 | +1.49 |
| Live | x2 = side x ms_streak | NOT | era: from 12-02 | 7,300 | 21 | 140 | -0.004 | -0.033 to +0.024 | -0.31 |
| Live | x2 = side x ms_streak | NOT | to 12-24 only | 30,018 | 57 | 221 | +0.011 | -0.005 to +0.027 | +1.36 |
| Live | x2 = side x ms_streak | NOT | side: short | 16,053 | 61 | 116 | -0.001 | -0.023 to +0.020 | -0.13 |
| Live | x2 = side x ms_streak | NOT | side: long | 14,843 | 61 | 111 | +0.025 | +0.001 to +0.048 | +2.13 |
| Live Graveyard | x1 = side x clv0 | USES | era: before 12-02 | 949 | 24 | 5 | +0.012 | -0.064 to +0.088 | +0.33 |
| Live Graveyard | x1 = side x clv0 | USES | era: from 12-02 | 207 | 10 | 2 | +0.155 | -0.084 to +0.394 | +1.46 |
| Live Graveyard | x1 = side x clv0 | USES | to 12-24 only | 1,153 | 33 | 5 | +0.035 | -0.039 to +0.108 | +0.96 |
| Live Graveyard | x1 = side x clv0 | USES | side: short | 160 | 19 | 1 | -0.061 | -0.299 to +0.177 | -0.54 |
| Live Graveyard | x1 = side x clv0 | USES | side: long | 996 | 30 | 4 | +0.052 | -0.030 to +0.133 | +1.29 |
| Live Graveyard | x1 = side x clv0 | NOT | era: before 12-02 | 10,980 | 29 | 62 | -0.009 | -0.037 to +0.019 | -0.64 |
| Live Graveyard | x1 = side x clv0 | NOT | era: from 12-02 | 4,041 | 21 | 53 | -0.009 | -0.041 to +0.024 | -0.56 |
| Live Graveyard | x1 = side x clv0 | NOT | to 12-24 only | 14,597 | 46 | 94 | -0.011 | -0.034 to +0.011 | -1.02 |
| Live Graveyard | x1 = side x clv0 | NOT | side: short | 6,076 | 50 | 47 | -0.025 | -0.053 to +0.002 | -1.83 |
| Live Graveyard | x1 = side x clv0 | NOT | side: long | 8,945 | 50 | 47 | +0.001 | -0.024 to +0.027 | +0.11 |
| Live Graveyard | x2 = side x ms_streak | USES | era: before 12-02 | 949 | 24 | 5 | +0.031 | -0.023 to +0.085 | +1.19 |
| Live Graveyard | x2 = side x ms_streak | USES | era: from 12-02 | 207 | 10 | 2 | +0.061 | -0.028 to +0.151 | +1.56 |
| Live Graveyard | x2 = side x ms_streak | USES | to 12-24 only | 1,153 | 33 | 5 | +0.035 | -0.011 to +0.081 | +1.57 |
| Live Graveyard | x2 = side x ms_streak | USES | side: short | 160 | 19 | 1 | -0.037 | -0.204 to +0.130 | -0.47 |
| Live Graveyard | x2 = side x ms_streak | USES | side: long | 996 | 30 | 4 | +0.048 | -0.001 to +0.096 | +2.00 |
| Live Graveyard | x2 = side x ms_streak | NOT | era: before 12-02 | 10,980 | 29 | 62 | +0.003 | -0.032 to +0.039 | +0.19 |
| Live Graveyard | x2 = side x ms_streak | NOT | era: from 12-02 | 4,041 | 21 | 53 | -0.006 | -0.036 to +0.024 | -0.43 |
| Live Graveyard | x2 = side x ms_streak | NOT | to 12-24 only | 14,597 | 46 | 94 | -0.001 | -0.028 to +0.026 | -0.08 |
| Live Graveyard | x2 = side x ms_streak | NOT | side: short | 6,076 | 50 | 47 | -0.029 | -0.062 to +0.004 | -1.74 |
| Live Graveyard | x2 = side x ms_streak | NOT | side: long | 8,945 | 50 | 47 | +0.019 | -0.017 to +0.055 | +1.06 |

The same splits for the 4 described readings are in `t3_live_splits.csv`.

## Live Graveyard: the slopes (separate table, never pooled with Live; all described)

| reading | group | trades | days | setups | slope R per sd | 95% CI | day t | p | Holm p (4) | day-and-ticker t | best day | best day's share | w/o best day | w/o top 2 days | w/o 11-25 | top minus bottom third (R) | its 95% CI | AUC | setups + / - | smallest slope the test could see (80% power) | wording |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x1 = side x clv0 (close location of the last 3-min bar) | USES | 1,156 | 34 | 5 | +0.036 | -0.038 to +0.110 | +1.00 | 0.327 | described | +1.00 | 2026-12-18 | 55% | +0.014 | -0.004 | +0.020 | +0.056 | -0.121 to +0.233 | 0.531 | 2 / 3 | 0.104 |  |
| x1 = side x clv0 (close location of the last 3-min bar) | NOT | 15,021 | 50 | 94 | -0.009 | -0.031 to +0.012 | -0.86 | 0.392 | described | -0.86 | 2026-10-28 | 44% | -0.005 | -0.002 | -0.010 | -0.035 | -0.085 to +0.016 | 0.505 | 35 / 59 | 0.031 |  |
| x2 = side x ms_streak (closes in a row) | USES | 1,156 | 34 | 5 | +0.036 | -0.010 to +0.082 | +1.58 | 0.123 | described | +1.59 | 2026-11-25 | 32% | +0.025 | +0.017 | +0.025 | +0.050 | -0.082 to +0.181 | 0.539 | 2 / 3 | 0.065 |  |
| x2 = side x ms_streak (closes in a row) | NOT | 15,021 | 50 | 94 | -0.000 | -0.026 to +0.026 | -0.03 | 0.978 | described | -0.03 | 2026-10-28 | n/a (sign flips) | +0.003 | +0.006 | -0.001 | -0.020 | -0.080 to +0.039 | 0.502 | 45 / 49 | 0.037 |  |
| side x ms_pos3 (close inside the 3-bar range) | USES | 1,156 | 34 | 5 | +0.050 | -0.002 to +0.102 | +1.97 | 0.057 | described | +2.00 | 2026-11-02 | 28% | +0.038 | +0.026 | +0.039 | +0.160 | +0.010 to +0.310 | 0.533 | 3 / 2 | 0.074 |  |
| side x ms_pos3 (close inside the 3-bar range) | NOT | 15,021 | 50 | 94 | +0.004 | -0.022 to +0.030 | +0.28 | 0.779 | described | +0.28 | 2026-11-04 | n/a (sign flips) | -0.003 | -0.008 | +0.003 | -0.002 | -0.057 to +0.053 | 0.509 | 45 / 49 | 0.037 |  |
| side x ms_body3 (3-bar body / range) | USES | 1,156 | 34 | 5 | +0.048 | -0.016 to +0.112 | +1.53 | 0.135 | described | +1.59 | 2026-11-02 | 37% | +0.032 | +0.018 | +0.042 | +0.104 | -0.066 to +0.274 | 0.531 | 4 / 1 | 0.090 |  |
| side x ms_body3 (3-bar body / range) | NOT | 15,021 | 50 | 94 | +0.013 | -0.017 to +0.043 | +0.89 | 0.378 | described | +0.89 | 2026-11-05 | 50% | +0.006 | +0.001 | +0.010 | +0.028 | -0.042 to +0.097 | 0.507 | 45 / 49 | 0.042 |  |
| side x ms_wick3 (net lower-wick share, 3 bars) | USES | 1,156 | 34 | 5 | -0.001 | -0.064 to +0.062 | -0.04 | 0.966 | described | -0.04 | 2026-11-25 | n/a (sign flips) | +0.013 | +0.025 | +0.013 | -0.094 | -0.267 to +0.078 | 0.508 | 3 / 2 | 0.090 |  |
| side x ms_wick3 (net lower-wick share, 3 bars) | NOT | 15,021 | 50 | 94 | -0.003 | -0.023 to +0.016 | -0.33 | 0.743 | described | -0.33 | 2026-11-23 | 98% | +0.001 | +0.005 | -0.001 | -0.007 | -0.061 to +0.047 | 0.502 | 46 / 48 | 0.028 |  |
| side x ms_hhll (higher-high run minus lower-low run) | USES | 1,156 | 34 | 5 | +0.056 | -0.014 to +0.126 | +1.62 | 0.115 | described | +1.66 | 2026-11-02 | 41% | +0.035 | +0.024 | +0.047 | +0.187 | +0.015 to +0.359 | 0.529 | 4 / 1 | 0.099 |  |
| side x ms_hhll (higher-high run minus lower-low run) | NOT | 15,021 | 50 | 94 | +0.023 | -0.006 to +0.053 | +1.61 | 0.115 | described | +1.59 | 2026-11-05 | 29% | +0.017 | +0.010 | +0.019 | +0.036 | -0.044 to +0.116 | 0.509 | 54 / 40 | 0.042 |  |

## The USES setups one by one (R after costs, LR8; record only, no verdict)

| source | setup | kind | side | trades | sessions | avg R | day t | avg R w/o best day | avg R w/o top 2 days | median x1 | median x2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Live | CWT09-gapdn-bounce-g10-lowerhalf-short | CLOSE_LOCATION | short | 40 | 18 | -0.152 | -1.09 | -0.280 | -0.329 | +0.51 | +1.0 |
| Live | CWT09-gapdn-bounce-g5-lowerhalf-short | CLOSE_LOCATION | short | 42 | 4 | -0.618 | +0.22 | -0.705 | -0.694 | +0.44 | +1.0 |
| Live | CWT12-coil-k4-long | BAR_RUN | long | 427 | 13 | -0.128 | -0.78 | -0.155 | -0.202 | +0.00 | +0.0 |
| Live | CWT12-coil-k6-long | BAR_RUN | long | 90 | 9 | -0.332 | -2.55 | -0.473 | -0.474 | +0.00 | +1.0 |
| Live | GEN-261019-07-VolRatioge2-UpWickge0p59-DayRngVsPrevge1p5-LATE-SPYgt0p5-t05s1-long | WICK | long | 48 | 4 | -0.196 | -2.10 | -0.441 | -0.408 | -0.07 | -1.0 |
| Live | GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long | WICK | long | 129 | 7 | -0.354 | -1.41 | -0.531 | -0.690 | +0.74 | +1.0 |
| Live | GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short | WICK | short | 340 | 16 | +0.300 | -0.17 | -0.080 | -0.129 | +0.68 | +1.0 |
| Live | GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short-WB2 | WICK | short | 33 | 3 | -0.606 | -3.85 | -0.610 | -0.856 | +0.67 | +1.0 |
| Live | GEN-261026-01-UpWickge0p59-Since950ATRlem0p61-AM-BRopgt0p5-holdtr-short | WICK | short | 24 | 8 | -0.118 | -0.35 | -0.289 | -0.327 | +0.37 | +1.0 |
| Live | GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short | WICK | short | 144 | 15 | +0.003 | -0.41 | -0.031 | -0.062 | +0.66 | +1.0 |
| Live | GEN-261125-02-UpWickge0p71-Slope6ge0p03-PDLdistlem0p59-MID-BRvwlt0p5-t1s05-long | WICK | long | 5 | 5 | -0.219 | -0.33 | -0.653 | -1.314 | -0.71 | -1.0 |
| Live | GEN-261204-01-UpWickge0p44-PDHdistlem0p11-ORLdistlem0p065-LAM-BRoplt0p35-hold-long | WICK | long | 15 | 5 | +1.211 | +0.36 | -0.426 | -0.781 | -0.31 | -1.0 |
| Live | GEN-261220-03-UpWickge0p71-EMAdiffge0p29-PM-QQQgt0p6-t1s05-long | WICK | long | 18 | 1 | +1.137 | n/a | n/a | n/a | -0.12 | +1.0 |
| Live | GEN-261227-02-ORBfailUp-UpWickge0p44-FromOpenATRlem0p2-OPEN-BRoplt0p5-hold-long | WICK | long | 11 | 3 | -0.618 | -1.40 | -1.127 | -1.139 | -0.94 | -1.0 |
| Live Graveyard | CWT09-gapdn-bounce-g10-lowerhalf-short | CLOSE_LOCATION | short | 2 | 2 | +0.218 | n/a | +0.155 | n/a | -0.08 | +2.5 |
| Live Graveyard | CWT09-gapdn-bounce-g5-lowerhalf-short | CLOSE_LOCATION | short | 160 | 19 | -0.003 | +0.83 | -0.076 | -0.150 | +0.34 | +1.0 |
| Live Graveyard | CWT12-coil-k4-long | BAR_RUN | long | 545 | 14 | -0.190 | -2.57 | -0.225 | -0.253 | +0.09 | +1.0 |
| Live Graveyard | CWT12-coil-k6-long | BAR_RUN | long | 181 | 15 | -0.188 | -1.65 | -0.304 | -0.415 | +0.19 | +1.0 |
| Live Graveyard | GEN-261019-07-VolRatioge2-UpWickge0p59-DayRngVsPrevge1p5-LATE-SPYgt0p5-t05s1-long | WICK | long | 85 | 7 | -0.169 | -1.97 | -0.221 | -0.236 | -0.50 | -1.0 |
| Live Graveyard | GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long | WICK | long | 185 | 11 | -0.037 | -0.47 | -0.211 | -0.316 | +0.34 | +1.0 |

All below 15 active days or 30 trades are too short for any verdict (rule 24); this table is only to show what the USES group is made of. Several of these records sit on one day (compare avg R with avg R w/o best day).

## Rule changes inside the window (owner rule 2026-11-02)

`t3_live_rule_changes.csv` lists all 309 ledger entries effective 2026-10-06..2026-12-31 (2026-10: 133, 2026-11: 126, 2026-12: 50). Every figure above spans them. The ones that matter most for reading this page:

| effective | ledger id | what |
|---|---|---|
| 2026-10-20 | 2026-10-21-graveyard-cwt09-g5 | Owner move: CWT09-gapdn-bounce-g5-lowerhalf-short Testing 2 -> Graveyard |
| 2026-10-26 | 2026-10-25-graveyard-cwt09-vwaploss-g5 | Owner D2: CWT09-gapdn-vwaploss-g5-short Testing 2 -> Graveyard (move) |
| 2026-10-27 | 2026-10-26-graveyard-cwt12-coil-k6 | Owner D3: CWT12-coil-k6-long (Coil Under the High (6 bars)) Testing 1 -> Graveyard (move); 4-bar version stays in Testing 2 |
| 2026-10-29 | 2026-10-28-graveyard-cwt12-coil-k4 | Owner K4-2: CWT12-coil-k4-long (Coil Under the High (4 bars)) Testing 2 -> Graveyard (move) |
| 2026-11-17 | 2026-11-16-wb-cwt09g10-wb4 | Workbench copy CWT09-gapdn-vwaploss-g10-short-WB4 added to Testing F, at the top of setup_order (Mechanic pass; owner yes to all 15 WB copies) |
| 2026-12-02 | 2026-12-02-arena-map | ARENA-MAP: 26 setups change testing account to split conflicts (copies, family long/short, corr >= 0.75, shared symbol-days >= 25%) and even out the accounts (H 16, G 17, A 19, B-F 18, Gen 24); low-rep homes Testing B / C kept (mo |
| 2026-12-02 | 2026-12-02-arena-retire-primary-ondeck | ARENA: Primary becomes Testing H and On Deck becomes Testing G (display names only; same Alpaca accounts, keys, coid prefixes, data branches, workflow keys); BASE1 shadow and the PSHADOW lane end; ROT2 rotation and FOOTRACE-EXIT / |
| 2026-12-02 | 2026-12-02-arena-shock-v | HS-SCALE shock-only: SHOCK-V on in every non-Graveyard account - no new entries for the session (alert, never a flatten) after the account's closed + open R falls >= 16R in 2 min or >= 24R in 10 min on 2 consecutive polls; HS-SCAL |
| 2026-12-02 | 2026-12-02-arena-top30-priority | TOP30: the top-30 setups on the leaderboard's new primary ranking C20 (first 20 lots per setup-day, R / (lots + 20)) are first in line in every testing account - first in live.setup_order (slots, buying power, a symbol's lot cap)  |
| 2026-12-02 | 2026-12-02-arena-u2-rules | ARENA-U2: one rulebook based on Primary's live-money rules in every non-Graveyard account - 1R = 0.125% of equity (uniform size, TSZ1), 400 slots x BP 2.0, min 3 shares, 100 open lots per setup, -2R per-setup daily stop on CLOSED  |
| 2026-12-21 | 2026-12-21-origvar-1218 | ORIGVAR-1218: 1 original-research variant (C5-NMW-S-short, debatable / derived from NM1-cwt09-g10-vwaploss-short) into Testing C; 106 configs tried in 7 clusters; 12 of the 13 variant seats stay open (never pad) |

The CWT09 lower-half and both CWT12 coil setups moved to the Graveyard between 10-20 and 10-29, so from November the Live USES group is almost only the wick-condition generator setups. From 2026-12-02 every account runs the ARENA rulebook (1R = 0.125% of equity, -2R per-setup stop, cost filter 0.15R, SHOCK-V).

## Limits

- 61 sessions, one quarter, one market regime; the independent unit is the day.
- The reading is up to 3 minutes old at the signal and our setups decide on 5-minute bars; a 5-minute-bar shape is a different reading (only the wick-condition setups use one) and was not scored here.
- Within-setup slopes say nothing about which setups are good; they ask only whether, inside a setup, trades entered after bars that leaned their way did better.
- USES is small (about 1,300 Live trades): it could only have shown a large slope.
- Not a virgin sample: these Live trades were scored by I1-I11 for other readings.

## Configurations scored in this part

24 planned main rows (6 readings x 2 groups x Live, Live Graveyard) + 8 planned checks of the 4 primary slopes + 10 [added] kind rows = **42**. Not counted (PREREG): the 2 CANDLE_COLOUR rows, 120 split rows of the same samples, 12 USES-minus-NOT differences, day removals. The 2-year screen's 12 rows belong to the screen part.

## Files

`t3_live_rules.csv` (groups, before R), `t3_live_entry_coverage.csv`, `t3_live_entry_log.txt`, `t3_live_fetch_log.txt`, `t3_live_coverage.csv`, `t3_live_groups.csv`, `t3_live_main.csv`, `t3_live_primary_checks.csv`, `t3_live_subgroups.csv`, `t3_live_splits.csv`, `t3_live_thirds.csv`, `t3_live_uses_minus_not.csv`, `t3_live_per_setup.csv`, `t3_live_rule_changes.csv`. Code: `../code/t3_live_rules.py`, `fetch_live.py`, `t3_entry.py`, `t3_live.py`, `t3_rule_changes.py`, `t3_live_report.py`.
