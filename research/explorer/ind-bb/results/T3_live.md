Educational only — not financial advice

# I14 Test 3 (Live part): Bollinger / z-score reading at entry, in our setups (Live and Live Graveyard)

Report only. Rule 26: nothing here is a gate, a switch or a filter proposal, for any setup or group. Plan: `../PREREG.md` "T3. In setups" and "Critic review" point 7. Sources are never pooled: **Live** (run kind "paper", closed trades 2026-10-06..2026-12-31, LR8 cost basis) and **Live Graveyard** (own table). The 2-year screen is a separate part. x = side x reading at the last complete minute before the signal: **higher = the stock was stretched in the trade's own direction** (a long above its recent average, a short below it); lower = the trade was a fade of the stretch.

## Plain-English reading

1. **0 of the 4 primary Live slopes pass.** 20-bar z-score on 3-min bars (x1): USES -0.069 R per sd (95% CI -0.131 to -0.007, day t -2.24, Holm p 0.12; 1,365 trades, 43 days, 6 setups); NOT +0.004 R per sd (95% CI -0.014 to +0.022, day t +0.42, Holm p 1.00; 30,424 trades, 61 days, 226 setups). The setups' own z12 on 5-min bars (x2): USES -0.051 R per sd (95% CI -0.147 to +0.045, day t -1.07, Holm p 0.87; 1,365 trades, 43 days, 6 setups); NOT +0.002 R per sd (95% CI -0.019 to +0.023, day t +0.18, Holm p 1.00; 24,293 trades, 61 days, 201 setups). Wording by the plan: x1 USES "no separation shown", x1 NOT "no separation shown", x2 USES "no separation shown", x2 NOT "no separation shown".
2. **The big group (NOT).** 30,424 trades in 61 sessions; the test could have seen a slope of about 0.025 R per sd (80% power, before Holm). Top third minus bottom third of x: x1 +0.005 R (95% CI -0.042 to +0.052; thirds -0.157 / -0.161 / -0.152), x2 -0.005 R (-0.062 to +0.052; thirds -0.147 / -0.153 / -0.153). AUC 0.509 and 0.500 (0.5 = coin flip). Setups leaning + / -: 121 / 105 (x1), 108 / 93 (x2).
3. **Without the best days** (slope w/o the best day / w/o the top 2 days / w/o 2026-11-25): x1 NOT -0.000 / -0.004 / -0.003 (best day 2026-10-30, its share of the slope 93%); x2 NOT -0.002 / -0.005 / -0.006 (best day 2026-10-30, n/a (sign flips)); x1 USES -0.048 / -0.028 / -0.076; x2 USES -0.021 / +0.002 / -0.056. Day-and-ticker t: x1 NOT +0.41, x2 NOT +0.17, x1 USES -2.20, x2 USES -1.06.
4. **One trade per bet (same stock, side, 5-min bar; planned):** x1 USES -0.069 (t -2.24), NOT -0.001 (t -0.12); x2 USES -0.051 (t -1.07), NOT -0.002 (t -0.21). 1 of the 4 reach |t| 2 (x1 USES; no two USES trades share a bet, so that row is the raw slope again, not a second piece of evidence).
5. **Against same-side trades at the same 5-min bar (I1's control; planned):** x1 USES +0.015 (t +0.42), NOT +0.002 (95% CI -0.016 to +0.020, t +0.20); x2 USES -0.020 (t -0.57), NOT +0.001 (95% CI -0.017 to +0.020, t +0.12). 0 of the 4 reach |t| 2. This control removes the day and the time of day: what is left is the choice of stock among trades fired together.
6. **Before / from ARENA 2026-12-02:** x1 NOT +0.002 (t +0.16, 40 days) then -0.004 (t -0.24, 21 days); x2 NOT +0.000 (t +0.03, 40 days) then -0.006 (t -0.41, 21 days); x1 USES -0.121 (t -3.38, 23 days) then -0.022 (t -0.87, 20 days); x2 USES -0.168 (t -3.72, 23 days) then +0.069 (t +1.35, 20 days). Size (0.125%), the -2R per-setup stop, the cost filter and SHOCK-V all started on 12-02, so the split cannot credit one of them. Splits are not tests.
7. **Sides (described):** x1 NOT longs +0.022 (t +1.75, 61 days), shorts -0.013 (t -1.04, 61 days); x2 NOT longs +0.013 (t +0.93, 61 days), shorts -0.008 (t -0.51, 61 days). None is adjusted.
8. **USES is small.** 1,400 Live trades in 44 sessions from 10 Setup Generator setups (571 with a `z12` condition, 829 with `bb_pctb12`; 1,261 trades from setups that fade the band, 139 from setups that enter with it). It clears the plan's size bar (500 trades, 15 sessions); with setups of 20+ usable trades x1 has 1,365 trades / 43 days / 6 setups and could only have seen a slope of about 0.09 R per sd. **What USES shows (not a pass):** x1 leans negative (-0.069 R per sd, unadjusted p 0.030, Holm p 0.12): inside these mostly band-fading setups the entries stretched further AGAINST the trade did a little better. It shrinks without the best day (-0.048) and the top 2 days (-0.028), is +0.015 against same-side trades of the same 5-min bar, sits in the sessions before 12-02 (-0.121 (t -3.38, 23 days); from 12-02 -0.022 (t -0.87, 20 days)) and in 5 of 6 setups; x2, the setups' own reading, is weaker (-0.051, t -1.07). One unadjusted p of that size among 4 primary tests is about what chance gives, and the era and side splits were not planned as tests. USES minus NOT: x1 -0.073 (t -2.48), x2 -0.053 (t -1.07). A USES setup already cuts on the band, so its x has a narrow range on one side; a slope there says whether a deeper stretch did better inside the rule, it does not judge the rule.
9. **Live Graveyard (separate, never pooled; described):** x1 NOT +0.022 (day t +1.37, 15,809 trades, 50 days), x2 NOT +0.017 (day t +1.05, 10,805 trades, 50 days); USES in the Graveyard: 19 trades, no setup with 20, so no slope (too few to test).
10. **The 4 described readings (no verdict):** bb_width20 NOT -0.012 (t -0.83), USES +0.035 (t +0.65); bb_squeeze NOT -0.028 (t -1.95), USES +0.096 (t +1.91); side x kc_z20 NOT +0.016 (t +1.33), USES -0.055 (t -1.26); side x bb_z20d NOT +0.016 (t +0.62), USES +0.126 (t +1.77). Of the 14 described rows with a slope (Live and Graveyard), 0 reach |t| 2 unadjusted (largest: Live, bb_squeeze, NOT: -0.028, t -1.95, w/o top 2 days -0.008); with 14 rows about 1 would be expected by chance. bb_squeeze leans opposite ways in NOT and USES (difference +0.124, t +2.47, unadjusted, 1 of 6 such differences): described only.
11. **Bottom line:** in 61 Live sessions, how far the stock sat from its own rolling average at entry (in standard deviations, on 3-min or on the setups' own 5-min bars) did not separate winners from losers inside our setups by the plan's test: no primary slope passes Holm; 1 of the 8 planned check rows reaches |t| 2, unadjusted (the x1 USES one-per-bet row, which repeats the raw slope), and by the wording rule that is not a pass. T3 cannot raise the I14 verdict (PREREG), and no gate, switch or filter follows from it.

## What was scored

- Live: 32,926 closed trades, 61 sessions (2026-10-06..2026-12-31), 316 setups; 16,005 long / 16,921 short; 8,040 trades from 12-02. Live Graveyard: 16,463 trades, 50 sessions, 136 setups. Trades without R: 0 Live, 0 Graveyard. LR8 costs (`mcf.costs.with_cost_r`).
- Groups (file `t3_live_rules.csv`, committed before any R was loaded; 316 setups with closed trades): **USES a Bollinger band / z-score of price = 10 setups**, all from the Setup Generator (5 with a `z12` condition, 5 with `bb_pctb12` = (z12 + 2) / 4; 7 fade the band, 3 enter with it). **NOT = 304 setups**, of which 3 (RW6G1) use a VWAP +- 2 sd guard: a band, but I1's VWAP reading, not a rolling-average band of closes (a judgement call made before R; shown apart below). Unknown: 2 setups (3 Live trades, left out). No hand-written setup computes a standard deviation of closes; 27 NOT generator setups read a relative without an sd (% from SMA20 / SMA50, VWAP distance, day-range position; column `rel_cols`).
- Reading at entry: 1-min SIP bars of the traded stock (Hunch's 200 names from the 2-year backtest bars on disk; the other traded symbols fetched for their traded days and the session before: 19,996 + 12,089 symbol-days, 1,658 Alpaca GET requests; daily bars for 2,400 symbols). 3-min bars stepped back from the last complete minute before the signal (0 to 60 seconds old, median 33); `bb_z12_5m` on the 09:30 five-minute grid, as the setups read it. Formulas = `bblib.py`. Dropped for no bar: 0 Live and 0 Graveyard trades. Missing readings (Live / Graveyard): bb_z20 424 / 368 (fewer than 7 bars or no spread); bb_z12_5m 6,522 / 5,348 (it does not exist before 10:30: 6,522 / 5,348 signals were earlier, so x2 is a late-morning-and-after sample); bb_z20d 31 / 13 (no 19 daily bars; a split inside the 19 sessions, handled on one price basis: 178 / 91 trades); kc_z20 424 / 368; no previous-session bars for the sigma / ATR carry-over: 0 / 0.
- Input check (no outcome): for trades on the 200 names whose minute ends a Hunch bar, 3,540 different (stock, session, bar) cells were compared with the pack's own cells. bb_z20: largest difference 0.0019, correlation 1.00000; bb_z12_5m: median diff 0.0002, 99% 0.001, corr 1.0000, cells off by > 2%: 0 of 2792; bb_width20: median diff 0.0064, 99% 0.070, corr 1.0000, cells off by > 2%: 6 of 3540; bb_squeeze: median diff 0.0000, 99% 0.000, corr 1.0000, cells off by > 2%: 0 of 3540; kc_z20: median diff 0.0001, 99% 0.001, corr 1.0000, cells off by > 2%: 0 of 3540; bb_z20d: median diff 0.0018, 99% 0.016, corr 1.0000, cells off by > 2%: 11 of 3540. bb_width20 and kc_z20 differ slightly because the sigma / ATR carry-over here is one previous session, not the whole history; bb_z20d because the daily closes here are Alpaca's official closes and the pack's are the last 1-min close (log in `t3_live_entry_log.txt`).
- Overlap: the 32,926 Live trades are 27,239 different bets (same stock, side, 5-min bar); 30% of trades share a bet with another trade. They sit in 5,439 date x 5-min bar x side cells on 61 days.

## Live: group averages (R after costs, LR8 basis; context, not a result of this test)

| source | group | cut | trades | sessions | setups | avg R | day t | avg R w/o best day | avg R w/o top 2 days | best day | best day's share of total R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Live | USES | all | 1,400 | 44 | 10 | +0.130 | +0.27 | +0.068 | +0.014 | 2026-11-20 | 52% |
| Live | USES | before 12-02 | 800 | 23 | 7 | +0.213 | +0.19 | +0.109 | +0.010 | 2026-11-20 | 55% |
| Live | USES | from 12-02 | 600 | 21 | 9 | +0.019 | +0.19 | -0.030 | -0.093 | 2026-12-16 | over 100%: the rest of the record is negative |
| Live | USES | long | 471 | 27 | 5 | +0.165 | -0.49 | +0.009 | -0.068 | 2026-11-13 | 95% |
| Live | USES | short | 929 | 39 | 5 | +0.112 | -0.79 | +0.004 | -0.054 | 2026-11-20 | 97% |
| Live | NOT | all | 31,523 | 61 | 304 | -0.154 | -6.81 | -0.159 | -0.166 | 2026-12-15 | n/a (total R <= 0) |
| Live | NOT | before 12-02 | 24,083 | 40 | 240 | -0.185 | -7.62 | -0.196 | -0.206 | 2026-11-23 | n/a (total R <= 0) |
| Live | NOT | from 12-02 | 7,440 | 21 | 201 | -0.054 | -1.88 | -0.068 | -0.076 | 2026-12-15 | n/a (total R <= 0) |
| Live | NOT | long | 15,534 | 61 | 164 | -0.158 | -5.22 | -0.172 | -0.179 | 2026-11-25 | n/a (total R <= 0) |
| Live | NOT | short | 15,989 | 61 | 147 | -0.150 | -3.31 | -0.174 | -0.185 | 2026-11-20 | n/a (total R <= 0) |
| Live | USES | kind: BB_PCTB12 | 829 | 28 | 5 | +0.161 | +1.09 | +0.050 | -0.014 | 2026-11-20 | 72% |
| Live | USES | kind: Z12 | 571 | 39 | 5 | +0.085 | -0.34 | -0.041 | -0.094 | 2026-11-13 | over 100%: the rest of the record is negative |
| Live Graveyard | USES | all | 19 | 9 | 2 | -0.188 | -1.71 | -0.318 | -0.454 | 2026-12-07 | n/a (total R <= 0) |
| Live Graveyard | USES | before 12-02 | 3 | 2 | 1 | -0.852 | n/a | -0.753 | n/a | 2026-11-18 | n/a (total R <= 0) |
| Live Graveyard | USES | from 12-02 | 16 | 7 | 1 | -0.064 | -0.86 | -0.194 | -0.335 | 2026-12-07 | n/a (total R <= 0) |
| Live Graveyard | USES | long | 3 | 2 | 1 | -0.852 | n/a | -0.753 | n/a | 2026-11-18 | n/a (total R <= 0) |
| Live Graveyard | USES | short | 16 | 7 | 1 | -0.064 | -0.86 | -0.194 | -0.335 | 2026-12-07 | n/a (total R <= 0) |
| Live Graveyard | NOT | all | 16,444 | 50 | 134 | -0.138 | -6.02 | -0.147 | -0.151 | 2026-11-10 | n/a (total R <= 0) |
| Live Graveyard | NOT | before 12-02 | 12,032 | 29 | 83 | -0.146 | -6.55 | -0.158 | -0.164 | 2026-11-10 | n/a (total R <= 0) |
| Live Graveyard | NOT | from 12-02 | 4,412 | 21 | 76 | -0.118 | -2.62 | -0.132 | -0.144 | 2026-12-08 | n/a (total R <= 0) |
| Live Graveyard | NOT | long | 10,094 | 50 | 74 | -0.140 | -2.92 | -0.157 | -0.173 | 2026-11-25 | n/a (total R <= 0) |
| Live Graveyard | NOT | short | 6,350 | 50 | 63 | -0.136 | -2.62 | -0.148 | -0.159 | 2026-11-20 | n/a (total R <= 0) |
| Live Graveyard | USES | kind: BB_PCTB12 | 3 | 2 | 1 | -0.852 | n/a | -0.753 | n/a | 2026-11-18 | n/a (total R <= 0) |
| Live Graveyard | USES | kind: Z12 | 16 | 7 | 1 | -0.064 | -0.86 | -0.194 | -0.335 | 2026-12-07 | n/a (total R <= 0) |

These averages mix many setups and rule eras (see the rule-change list). They are not a comparison of USES against NOT setups: the groups differ in age, account and size of record.

## Live: the slopes (source: Live, LR8 costs; the first 4 rows are primary, Holm over 4)

| reading | group | trades | days | setups | slope R per sd | 95% CI | day t | p | Holm p | day-and-ticker t | best day | best day's share | w/o best day | w/o top 2 days | w/o 11-25 | top minus bottom third (R) | its 95% CI | AUC | setups + / - | smallest slope the test could see (80% power) | wording |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x1 = side x bb_z20 (20-bar z-score, 3-min bars) | USES | 1,365 | 43 | 6 | -0.069 | -0.131 to -0.007 | -2.24 | 0.030 | 0.12 | -2.20 | 2026-11-13 | 34% | -0.048 | -0.028 | -0.076 | -0.129 | -0.299 to +0.040 | 0.488 | 1 / 5 | 0.088 | no separation shown |
| x1 = side x bb_z20 (20-bar z-score, 3-min bars) | NOT | 30,424 | 61 | 226 | +0.004 | -0.014 to +0.022 | +0.42 | 0.679 | 1.00 | +0.41 | 2026-10-30 | 93% | -0.000 | -0.004 | -0.003 | +0.005 | -0.042 to +0.052 | 0.509 | 121 / 105 | 0.025 | no separation shown |
| x2 = side x bb_z12_5m (the code's z12, 5-min bars) | USES | 1,365 | 43 | 6 | -0.051 | -0.147 to +0.045 | -1.07 | 0.289 | 0.87 | -1.06 | 2026-11-13 | 54% | -0.021 | +0.002 | -0.056 | -0.131 | -0.349 to +0.087 | 0.480 | 2 / 4 | 0.136 | no separation shown |
| x2 = side x bb_z12_5m (the code's z12, 5-min bars) | NOT | 24,293 | 61 | 201 | +0.002 | -0.019 to +0.023 | +0.18 | 0.860 | 1.00 | +0.17 | 2026-10-30 | n/a (sign flips) | -0.002 | -0.005 | -0.006 | -0.005 | -0.062 to +0.052 | 0.500 | 108 / 93 | 0.030 | no separation shown |
| bb_width20 (band width / bar sigma, unsigned) | USES | 1,365 | 43 | 6 | +0.035 | -0.074 to +0.143 | +0.65 | 0.522 | described | +0.65 | 2026-11-05 | 78% | +0.009 | -0.023 | +0.041 | +0.030 | -0.234 to +0.295 | 0.520 | 4 / 2 | 0.154 |  |
| bb_width20 (band width / bar sigma, unsigned) | NOT | 30,424 | 61 | 226 | -0.012 | -0.042 to +0.017 | -0.83 | 0.409 | described | -0.83 | 2026-11-25 | 95% | +0.005 | +0.009 | +0.005 | -0.028 | -0.112 to +0.056 | 0.496 | 113 / 113 | 0.042 |  |
| bb_squeeze (log sd20 / its mean today, unsigned) | USES | 1,365 | 43 | 6 | +0.096 | -0.005 to +0.197 | +1.91 | 0.063 | described | +1.92 | 2026-11-05 | 32% | +0.072 | +0.049 | +0.105 | +0.180 | -0.089 to +0.448 | 0.532 | 5 / 1 | 0.144 |  |
| bb_squeeze (log sd20 / its mean today, unsigned) | NOT | 30,424 | 61 | 226 | -0.028 | -0.057 to +0.001 | -1.95 | 0.056 | described | -1.96 | 2026-11-25 | 43% | -0.010 | -0.008 | -0.010 | -0.065 | -0.152 to +0.023 | 0.491 | 92 / 134 | 0.041 |  |
| side x kc_z20 (Keltner form) | USES | 1,365 | 43 | 6 | -0.055 | -0.144 to +0.033 | -1.26 | 0.216 | described | -1.24 | 2026-11-05 | 50% | -0.030 | -0.002 | -0.066 | -0.064 | -0.270 to +0.143 | 0.491 | 1 / 5 | 0.126 |  |
| side x kc_z20 (Keltner form) | NOT | 30,424 | 61 | 226 | +0.016 | -0.008 to +0.040 | +1.33 | 0.189 | described | +1.33 | 2026-11-25 | 45% | +0.002 | -0.002 | +0.002 | +0.032 | -0.041 to +0.104 | 0.519 | 118 / 108 | 0.034 |  |
| side x bb_z20d (daily Bollinger z) | USES | 1,365 | 43 | 6 | +0.126 | -0.018 to +0.269 | +1.77 | 0.084 | described | +1.77 | 2026-11-20 | 51% | +0.059 | +0.015 | +0.135 | +0.249 | -0.094 to +0.593 | 0.571 | 3 / 3 | 0.203 |  |
| side x bb_z20d (daily Bollinger z) | NOT | 30,817 | 61 | 226 | +0.016 | -0.036 to +0.069 | +0.62 | 0.538 | described | +0.62 | 2026-11-20 | 75% | +0.001 | -0.005 | +0.043 | +0.023 | -0.138 to +0.185 | 0.514 | 131 / 95 | 0.075 |  |

"Best day's share" is the share of the slope that one day supplies; "n/a (sign flips)" = the slope changes sign or more than all of it sits in that day. Setups + / - = how many setups lean each way. bb_width20 and bb_squeeze are unsigned (higher = wider band / band wider than earlier today).

## Live: thirds of x within setup (R after costs; the primary readings)

| reading | group | third | trades | median x | avg R | win rate |
|---|---|---|---|---|---|---|
| x1 = side x bb_z20 | USES | low | 453 | -2.10 | +0.234 | 56% |
| x1 = side x bb_z20 | USES | mid | 455 | -1.56 | +0.070 | 51% |
| x1 = side x bb_z20 | USES | high | 457 | -1.11 | +0.104 | 54% |
| x1 = side x bb_z20 | NOT | low | 10,067 | -1.58 | -0.157 | 46% |
| x1 = side x bb_z20 | NOT | mid | 10,136 | -0.73 | -0.161 | 47% |
| x1 = side x bb_z20 | NOT | high | 10,221 | +0.46 | -0.152 | 48% |
| x2 = side x bb_z12_5m | USES | low | 453 | -2.00 | +0.213 | 57% |
| x2 = side x bb_z12_5m | USES | mid | 455 | -1.56 | +0.113 | 51% |
| x2 = side x bb_z12_5m | USES | high | 457 | -1.32 | +0.082 | 53% |
| x2 = side x bb_z12_5m | NOT | low | 8,035 | -1.70 | -0.147 | 46% |
| x2 = side x bb_z12_5m | NOT | mid | 8,092 | -0.90 | -0.153 | 46% |
| x2 = side x bb_z12_5m | NOT | high | 8,166 | +0.28 | -0.153 | 46% |

## Live: checks of the 4 primary slopes (planned, 8 rows)

| reading | group | check | rows | days | slope | 95% CI | day t | w/o best day | w/o top 2 days | w/o 11-25 |
|---|---|---|---|---|---|---|---|---|---|---|
| x1 = side x bb_z20 | USES | one trade per bet (stock, side, 5-min bar) | 1,365 | 43 | -0.069 | -0.131 to -0.007 | -2.24 | -0.050 | -0.031 | -0.074 |
| x1 = side x bb_z20 | USES | same 5-min bar and side (setup + date x bar x side fixed effects) | 1,365 | 43 | +0.015 | -0.055 to +0.084 | +0.42 | +0.002 | -0.009 | +0.015 |
| x1 = side x bb_z20 | NOT | one trade per bet (stock, side, 5-min bar) | 25,061 | 61 | -0.001 | -0.019 to +0.017 | -0.12 | +0.001 | +0.003 | -0.002 |
| x1 = side x bb_z20 | NOT | same 5-min bar and side (setup + date x bar x side fixed effects) | 30,424 | 61 | +0.002 | -0.016 to +0.020 | +0.20 | -0.002 | -0.006 | +0.003 |
| x2 = side x bb_z12_5m | USES | one trade per bet (stock, side, 5-min bar) | 1,365 | 43 | -0.051 | -0.147 to +0.045 | -1.07 | -0.025 | -0.005 | -0.056 |
| x2 = side x bb_z12_5m | USES | same 5-min bar and side (setup + date x bar x side fixed effects) | 1,365 | 43 | -0.020 | -0.089 to +0.050 | -0.57 | -0.007 | +0.004 | -0.020 |
| x2 = side x bb_z12_5m | NOT | one trade per bet (stock, side, 5-min bar) | 20,437 | 61 | -0.002 | -0.024 to +0.019 | -0.21 | +0.002 | +0.005 | -0.002 |
| x2 = side x bb_z12_5m | NOT | same 5-min bar and side (setup + date x bar x side fixed effects) | 24,293 | 61 | +0.001 | -0.017 to +0.020 | +0.12 | -0.002 | -0.004 | +0.003 |

## Live: inside the kinds (described; 8 rows [added] before R)

| reading | kind | trades | days | setups | slope | 95% CI | day t | w/o best day | w/o top 2 days | note |
|---|---|---|---|---|---|---|---|---|---|---|
| x1 = side x bb_z20 | USES: Z12 condition only | 567 | 39 | 3 | -0.105 | -0.206 to -0.004 | -2.10 | -0.053 | -0.028 | [added] |
| x1 = side x bb_z20 | USES: BB_PCTB12 condition only | 798 | 26 | 3 | -0.043 | -0.106 to +0.020 | -1.41 | -0.016 | -0.013 | [added] |
| x1 = side x bb_z20 | USES: setups that fade the band (against) | 1,230 | 29 | 5 | -0.077 | -0.144 to -0.010 | -2.36 | -0.055 | -0.032 | [added] |
| x1 = side x bb_z20 | NOT: VWAP_BAND only (RW6G1) | 59 | 23 | 2 | -0.097 | -0.309 to +0.116 | -0.94 | -0.032 | +0.013 | too few to test; [added] |
| x2 = side x bb_z12_5m | USES: Z12 condition only | 567 | 39 | 3 | -0.138 | -0.253 to -0.024 | -2.45 | -0.077 | -0.040 | [added] |
| x2 = side x bb_z12_5m | USES: BB_PCTB12 condition only | 798 | 26 | 3 | +0.010 | -0.104 to +0.124 | +0.18 | -0.020 | -0.054 | [added] |
| x2 = side x bb_z12_5m | USES: setups that fade the band (against) | 1,230 | 29 | 5 | -0.051 | -0.159 to +0.057 | -0.97 | -0.018 | +0.009 | [added] |
| x2 = side x bb_z12_5m | NOT: VWAP_BAND only (RW6G1) | 59 | 23 | 2 | -0.072 | -0.253 to +0.109 | -0.82 | -0.006 | +0.034 | too few to test; [added] |

In the "fade" rows x is negative by construction (the setup buys below / sells above the band), so a positive slope there means the LESS stretched entries did better and a negative slope means the deeper stretch did better. None of these rows is a test.

## Live: before / from ARENA 2026-12-02, to 12-24 only, and by side (splits of the same samples; not tests)

| source | reading | group | split | trades | days | setups | slope | 95% CI | day t |
|---|---|---|---|---|---|---|---|---|---|
| Live | x1 = side x bb_z20 | USES | era: before 12-02 | 795 | 23 | 6 | -0.121 | -0.195 to -0.047 | -3.38 |
| Live | x1 = side x bb_z20 | USES | era: from 12-02 | 570 | 20 | 5 | -0.022 | -0.075 to +0.031 | -0.87 |
| Live | x1 = side x bb_z20 | USES | to 12-24 only | 1,201 | 39 | 6 | -0.081 | -0.149 to -0.012 | -2.38 |
| Live | x1 = side x bb_z20 | USES | side: short | 926 | 39 | 4 | -0.031 | -0.090 to +0.029 | -1.05 |
| Live | x1 = side x bb_z20 | USES | side: long | 439 | 26 | 2 | -0.149 | -0.228 to -0.070 | -3.87 |
| Live | x1 = side x bb_z20 | NOT | era: before 12-02 | 23,503 | 40 | 199 | +0.002 | -0.019 to +0.022 | +0.16 |
| Live | x1 = side x bb_z20 | NOT | era: from 12-02 | 6,921 | 21 | 140 | -0.004 | -0.035 to +0.028 | -0.24 |
| Live | x1 = side x bb_z20 | NOT | to 12-24 only | 29,616 | 57 | 224 | +0.003 | -0.016 to +0.021 | +0.28 |
| Live | x1 = side x bb_z20 | NOT | side: short | 15,609 | 61 | 118 | -0.013 | -0.039 to +0.012 | -1.04 |
| Live | x1 = side x bb_z20 | NOT | side: long | 14,815 | 61 | 113 | +0.022 | -0.003 to +0.046 | +1.75 |
| Live | x2 = side x bb_z12_5m | USES | era: before 12-02 | 795 | 23 | 6 | -0.168 | -0.262 to -0.075 | -3.72 |
| Live | x2 = side x bb_z12_5m | USES | era: from 12-02 | 570 | 20 | 5 | +0.069 | -0.038 to +0.175 | +1.35 |
| Live | x2 = side x bb_z12_5m | USES | to 12-24 only | 1,201 | 39 | 6 | -0.063 | -0.172 to +0.046 | -1.17 |
| Live | x2 = side x bb_z12_5m | USES | side: short | 926 | 39 | 4 | -0.012 | -0.108 to +0.085 | -0.25 |
| Live | x2 = side x bb_z12_5m | USES | side: long | 439 | 26 | 2 | -0.132 | -0.281 to +0.016 | -1.83 |
| Live | x2 = side x bb_z12_5m | NOT | era: before 12-02 | 18,248 | 40 | 178 | +0.000 | -0.026 to +0.026 | +0.03 |
| Live | x2 = side x bb_z12_5m | NOT | era: from 12-02 | 6,045 | 21 | 122 | -0.006 | -0.038 to +0.025 | -0.41 |
| Live | x2 = side x bb_z12_5m | NOT | to 12-24 only | 23,577 | 57 | 200 | +0.001 | -0.021 to +0.023 | +0.07 |
| Live | x2 = side x bb_z12_5m | NOT | side: short | 13,132 | 61 | 102 | -0.008 | -0.038 to +0.023 | -0.51 |
| Live | x2 = side x bb_z12_5m | NOT | side: long | 11,161 | 61 | 102 | +0.013 | -0.015 to +0.041 | +0.93 |
| Live Graveyard | x1 = side x bb_z20 | USES | to 12-24 only | 0 | 0 | 0 | n/a | n/a to n/a | n/a |
| Live Graveyard | x1 = side x bb_z20 | NOT | era: before 12-02 | 11,576 | 29 | 67 | +0.021 | -0.022 to +0.064 | +1.00 |
| Live Graveyard | x1 = side x bb_z20 | NOT | era: from 12-02 | 4,233 | 21 | 55 | +0.033 | -0.004 to +0.070 | +1.88 |
| Live Graveyard | x1 = side x bb_z20 | NOT | to 12-24 only | 15,383 | 46 | 99 | +0.020 | -0.013 to +0.052 | +1.23 |
| Live Graveyard | x1 = side x bb_z20 | NOT | side: short | 5,970 | 50 | 48 | -0.014 | -0.052 to +0.023 | -0.78 |
| Live Graveyard | x1 = side x bb_z20 | NOT | side: long | 9,839 | 50 | 51 | +0.043 | +0.005 to +0.082 | +2.28 |
| Live Graveyard | x2 = side x bb_z12_5m | USES | to 12-24 only | 0 | 0 | 0 | n/a | n/a to n/a | n/a |
| Live Graveyard | x2 = side x bb_z12_5m | NOT | era: before 12-02 | 7,345 | 29 | 63 | +0.017 | -0.029 to +0.063 | +0.77 |
| Live Graveyard | x2 = side x bb_z12_5m | NOT | era: from 12-02 | 3,460 | 21 | 48 | +0.021 | -0.032 to +0.075 | +0.83 |
| Live Graveyard | x2 = side x bb_z12_5m | NOT | to 12-24 only | 10,455 | 46 | 88 | +0.018 | -0.016 to +0.052 | +1.06 |
| Live Graveyard | x2 = side x bb_z12_5m | NOT | side: short | 4,055 | 50 | 42 | +0.012 | -0.028 to +0.051 | +0.60 |
| Live Graveyard | x2 = side x bb_z12_5m | NOT | side: long | 6,750 | 50 | 46 | +0.021 | -0.020 to +0.061 | +1.03 |

The same splits for the 4 described readings are in `t3_live_splits.csv`.

## Live Graveyard: the slopes (separate table, never pooled with Live; all described)

| reading | group | trades | days | setups | slope R per sd | 95% CI | day t | p | Holm p | day-and-ticker t | best day | best day's share | w/o best day | w/o top 2 days | w/o 11-25 | top minus bottom third (R) | its 95% CI | AUC | setups + / - | smallest slope the test could see (80% power) | wording |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x1 = side x bb_z20 (20-bar z-score, 3-min bars) | USES | 0 | 0 | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | too few to test |
| x1 = side x bb_z20 (20-bar z-score, 3-min bars) | NOT | 15,809 | 50 | 99 | +0.022 | -0.010 to +0.053 | +1.37 | 0.178 | described | +1.37 | 2026-11-25 | 39% | +0.012 | +0.007 | +0.012 | +0.063 | -0.019 to +0.144 | 0.520 | 50 / 49 | 0.045 |  |
| x2 = side x bb_z12_5m (the code's z12, 5-min bars) | USES | 0 | 0 | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | too few to test |
| x2 = side x bb_z12_5m (the code's z12, 5-min bars) | NOT | 10,805 | 50 | 88 | +0.017 | -0.016 to +0.051 | +1.05 | 0.299 | described | +1.05 | 2026-11-25 | 56% | +0.006 | -0.001 | +0.006 | +0.039 | -0.047 to +0.124 | 0.508 | 45 / 43 | 0.047 |  |
| bb_width20 (band width / bar sigma, unsigned) | USES | 0 | 0 | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | too few to test |
| bb_width20 (band width / bar sigma, unsigned) | NOT | 15,809 | 50 | 99 | +0.001 | -0.029 to +0.031 | +0.04 | 0.967 | described | +0.04 | 2026-11-12 | n/a (sign flips) | -0.009 | -0.013 | -0.000 | +0.033 | -0.038 to +0.103 | 0.509 | 55 / 44 | 0.043 |  |
| bb_squeeze (log sd20 / its mean today, unsigned) | USES | 0 | 0 | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | too few to test |
| bb_squeeze (log sd20 / its mean today, unsigned) | NOT | 15,809 | 50 | 99 | +0.010 | -0.017 to +0.038 | +0.74 | 0.462 | described | +0.74 | 2026-11-12 | 67% | +0.002 | -0.003 | +0.013 | +0.018 | -0.054 to +0.090 | 0.518 | 54 / 45 | 0.039 |  |
| side x kc_z20 (Keltner form) | USES | 0 | 0 | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | too few to test |
| side x kc_z20 (Keltner form) | NOT | 15,809 | 50 | 99 | +0.021 | -0.012 to +0.055 | +1.30 | 0.201 | described | +1.30 | 2026-11-25 | 37% | +0.012 | +0.007 | +0.012 | +0.039 | -0.047 to +0.124 | 0.517 | 59 / 40 | 0.047 |  |
| side x bb_z20d (daily Bollinger z) | USES | 0 | 0 | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | too few to test |
| side x bb_z20d (daily Bollinger z) | NOT | 16,164 | 50 | 99 | +0.023 | -0.026 to +0.071 | +0.95 | 0.348 | described | +0.95 | 2026-11-17 | 35% | +0.015 | +0.007 | +0.040 | +0.060 | -0.059 to +0.179 | 0.519 | 57 / 42 | 0.069 |  |

## The USES setups one by one (R after costs, LR8; record only, no verdict)

| source | setup | condition | band vs trade | side | trades | sessions | avg R | day t | avg R w/o best day | avg R w/o top 2 days | median x1 | median x2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Live | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | BB_PCTB12 | against | long | 50 | 17 | +0.056 | +0.46 | +0.026 | -0.007 | -2.11 | -2.21 |
| Live | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | Z12 | against | long | 389 | 23 | +0.200 | +0.50 | +0.016 | -0.075 | -1.12 | -1.10 |
| Live | GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short | BB_PCTB12 | against | short | 286 | 14 | +0.232 | +1.73 | +0.070 | +0.013 | -1.55 | -1.54 |
| Live | GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short | Z12 | with | short | 135 | 19 | -0.103 | -1.19 | -0.268 | -0.344 | +2.10 | +2.13 |
| Live | GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short | BB_PCTB12 | against | short | 462 | 17 | +0.146 | +0.12 | -0.070 | -0.100 | -2.18 | -2.19 |
| Live | GEN-261026-09-BBpctle0p3-SMA20slopege0p46-FromPCATRge0p45-LATE-BRvwgt0p6-t05s05-long | BB_PCTB12 | against | long | 17 | 3 | +0.646 | +2.01 | +0.147 | +0.004 | -0.99 | -1.26 |
| Live | GEN-261028-07-Z12ge1p6-Eff6le0p034-MID-SPYltm0p25-hold-short | Z12 | against | short | 43 | 9 | -0.349 | +0.84 | -0.451 | -0.556 | -1.75 | -1.68 |
| Live | GEN-261204-04-Z12ge1p6-EMAdiffge0p16-Since950ATRlem0p61-LATE-SPYltm0p25-t05s05-long | Z12 | with | long | 1 | 1 | +0.679 | n/a | n/a | n/a | +1.98 | +1.87 |
| Live | GEN-261220-02-BBpctle0p092-SMA20slopege0p29-AM-BRvwlt0p3-hold-long | BB_PCTB12 | against | long | 14 | 2 | -1.021 | n/a | -1.002 | n/a | -1.94 | -1.92 |
| Live | GEN-261221-09-Z12lem1p2-DayRngVsPrevle0p34-VWAPcrossesle1-LAM-QQQltm0p6-t1s05-short | Z12 | with | short | 3 | 2 | -0.273 | n/a | -1.286 | n/a | +2.15 | +2.19 |
| Live Graveyard | GEN-261026-09-BBpctle0p3-SMA20slopege0p46-FromPCATRge0p45-LATE-BRvwgt0p6-t05s05-long | BB_PCTB12 | against | long | 3 | 2 | -0.852 | n/a | -0.753 | n/a | -1.39 | -1.28 |
| Live Graveyard | GEN-261028-07-Z12ge1p6-Eff6le0p034-MID-SPYltm0p25-hold-short | Z12 | against | short | 16 | 7 | -0.064 | -0.86 | -0.194 | -0.335 | -1.72 | -1.76 |

No verdict on any setup follows from this table (rule 24: no arena verdict before 15 active days and 30 trades; rule 26: no live per-setup filter from short samples). It only shows what the USES group is made of; compare avg R with avg R w/o best day before reading anything into a record. Median x2 shows the setups' own condition at work (the fades sit well below 0).

## Rule changes inside the window (owner rule 2026-11-02)

`t3_live_rule_changes.csv` lists all 309 ledger entries effective 2026-10-06..2026-12-31 (2026-10: 133, 2026-11: 126, 2026-12: 50). Every figure above spans them. The ones that matter most for reading this page:

| effective | ledger id | what |
|---|---|---|
| 2026-10-06 | 2026-10-06-screen | Setup screen: ORB-5 and noise-band off; orb20_a on |
| 2026-10-09 | 2026-10-09-owner-rw6g1 | Owner-directed: add RW6 + VWAP band guard (RW6G1) to the primary account (probation) |
| 2026-10-14 | 2026-10-14-refire-option-b | Lab refire: RW6G1 in Primary + 13 Testing 1 setups fire again later in the day (cooldown per setup); owner option B, mid-session |
| 2026-10-22 | 2026-10-22-demote-rw6g1 | Owner N2: demote RW6G1-ns2-up3-vwap2sd-short from Primary to Testing 1 (move) |
| 2026-11-04 | 2026-11-03-graveyard-ns5fd-st4fd-rw6g1fd | Owner DM-N3: NS5-sma50-flush-oversold-long-FD (T1+T2 split), ST4-emadn-long-am-t1s05-FD (T1), RW6G1-ns2-up3-vwap2sd-short-FD (T1) -> Graveyard (move) |
| 2026-11-17 | 2026-11-16-wb-rw6g1-wb3 | Workbench copy RW6G1-ns2-up3-vwap2sd-short-FD-WB3 added to Testing A, at the top of setup_order (Mechanic pass; owner yes to all 15 WB copies) |
| 2026-12-02 | 2026-12-02-arena-map | ARENA-MAP: 26 setups change testing account to split conflicts (copies, family long/short, corr >= 0.75, shared symbol-days >= 25%) and even out the accounts (H 16, G 17, A 19, B-F 18, Gen 24); low-rep homes Testing B / C kept (mo |
| 2026-12-02 | 2026-12-02-arena-retire-primary-ondeck | ARENA: Primary becomes Testing H and On Deck becomes Testing G (display names only; same Alpaca accounts, keys, coid prefixes, data branches, workflow keys); BASE1 shadow and the PSHADOW lane end; ROT2 rotation and FOOTRACE-EXIT / |
| 2026-12-02 | 2026-12-02-arena-shock-v | HS-SCALE shock-only: SHOCK-V on in every non-Graveyard account - no new entries for the session (alert, never a flatten) after the account's closed + open R falls >= 16R in 2 min or >= 24R in 10 min on 2 consecutive polls; HS-SCAL |
| 2026-12-02 | 2026-12-02-arena-top30-priority | TOP30: the top-30 setups on the leaderboard's new primary ranking C20 (first 20 lots per setup-day, R / (lots + 20)) are first in line in every testing account - first in live.setup_order (slots, buying power, a symbol's lot cap)  |
| 2026-12-02 | 2026-12-02-arena-u2-rules | ARENA-U2: one rulebook based on Primary's live-money rules in every non-Graveyard account - 1R = 0.125% of equity (uniform size, TSZ1), 400 slots x BP 2.0, min 3 shares, 100 open lots per setup, -2R per-setup daily stop on CLOSED  |

From 2026-12-02 every account runs the ARENA rulebook (1R = 0.125% of equity, -2R per-setup stop, cost filter 0.15R, SHOCK-V). The 10 USES setups are Setup Generator setups admitted between 2026-10-19 and 2026-12-21; their moves between accounts are in the csv under their ids.

## Limits

- 61 sessions, one quarter, one market regime; the independent unit is the day.
- x1 is read on 3-min bars ending up to 60 seconds before the signal; our setups decide on 5-minute bars, so x2 (the setups' own z12 form) is the closer match to what a rule would see, and it does not exist before 10:30.
- Within-setup slopes say nothing about which setups are good; they ask only whether, inside a setup, trades entered more stretched in their own direction did better.
- USES is a small group of Setup Generator setups (counts above): it could only have shown a large slope, and its x is truncated by the setups' own condition.
- A z-score is largely "how far did the last bars move": a slope here is not told apart from short-term momentum / reversal at entry (I1's VWAP stretch, I2's RSI and I12's bar shape scored the same trades).
- Not a virgin sample: these Live trades were scored by I1-I12 for other readings.
- bb_width20 / kc_z20 use one previous session of carry-over and bb_z20d uses official daily closes (see the input check).

## Configurations scored in this part

24 planned main rows (6 readings x 2 groups x Live, Live Graveyard; the plan's table counts these as 24 of T3's 36, the other 12 are the screen's) + 8 planned checks of the 4 primary slopes (as I12; not in the plan's count, so counted here) + 8 [added] kind rows = **40**. Rows that could not be fitted (too few trades) are still counted. Not counted (PREREG): 96 split rows of the same samples, 6 USES-minus-NOT differences, thirds, day removals.

## Files

`t3_live_rules.csv` (groups, before R), `t3_live_entry_coverage.csv`, `t3_live_entry_log.txt`, `t3_live_fetch_log.txt`, `t3_live_coverage.csv`, `t3_live_groups.csv`, `t3_live_main.csv`, `t3_live_primary_checks.csv`, `t3_live_subgroups.csv`, `t3_live_splits.csv`, `t3_live_thirds.csv`, `t3_live_uses_minus_not.csv`, `t3_live_per_setup.csv`, `t3_live_rule_changes.csv`. Code: `../code/t3_live_rules.py`, `fetch_live.py`, `t3_entry.py`, `t3_live.py`, `t3_rule_changes.py`, `t3_live_report.py`.
