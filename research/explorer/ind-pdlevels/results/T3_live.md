Educational only — not financial advice

# I16 Test 3 (Live part): prior-day high / low and round-number distance at entry, in our setups (Live and Live Graveyard)

Report only. Rule 26: nothing here is a gate, a switch or a filter proposal, for any setup or group. Plan: `../PREREG.md` "T3. In setups". Sources are never pooled: **Live** (run kind "paper", closed trades 2026-10-06..2026-12-31, all testing accounts as one pool, LR8 cost basis) and **Live Graveyard** (own table). The 2-year screen is a separate part (another agent). Levels as the live code reads them: yesterday's high / low and the 14-day ATR from the daily bars before the session; close = the last complete 5-minute bar at the signal minute.

## Plain-English reading

1. **Does the entry's place against yesterday's high and low separate our winners from our losers? 0 of the 4 primary Live slopes pass.** Room ahead: USES +0.004 R per sd (Day t +0.13, Holm p 1.00), NOT -0.026 (Day t -1.29, Holm p 0.81). Position in yesterday's range, turned to the trade's side: USES +0.015 (Day t +0.59), NOT +0.012 (Day t +0.62). 4 of the four 95% ranges include zero; largest |t|: raw trades 1.29, one trade per bet 1.20, against same-side trades of the same 5-minute bar 1.04.
2. **Size of the test.** NOT has 26,794 trades in 61 sessions and could have seen a slope of about 0.058 R per sd (80% power, before Holm); USES 5,292 trades in 53 sessions, about 0.086. Without the best day / top 2 days the NOT room slope is -0.011 / -0.004 (full sample -0.026).
3. **Zones of yesterday's range (described).** After taking out each setup's own average, Live NOT trades entered beyond the level ahead average +0.008 R against the setup's norm, near half -0.009, far half +0.001, beyond the level behind -0.003: the largest of the four is 0.009 R from zero.
4. **Setups that use a prior-day level, as a group (context):** Live avg R after costs USES -0.144 (5,385 trades, Day t -3.35, w/o best day -0.154, w/o top 2 days -0.167) against NOT -0.142 (27,538 trades, Day t -5.86, w/o best day -0.147, w/o top 2 days -0.155). The CWT14 failed-break family is 75% of USES' Live trades. Context only, not a test of the reading.
5. **Round-number distance (described, no verdict) leans negative outside USES:** further from a round price (in daily ATRs) went with lower R in Live NOT (-0.029 R per sd, Day t -4.61, w/o top 2 days -0.025; thirds -0.131 / -0.129 / -0.173) and in the Graveyard (NOT -0.040, Day t -3.50; USES -0.055, Day t -2.61), but not in Live USES (+0.020, Day t +1.10). **Read with care:** the reading divides a cents distance by the daily ATR, so it can be high simply because a name's ATR is small in dollars (cheap or quiet names), and such names may also pay more cost per R (not measured here). Nothing here separates "far from a round price" from "small-ATR name"; no control for that was planned and none was added. It is a described row outside the Holm family, no setup reads this column, and it is not a filter proposal (rule 26). It is a candidate for a planned check in a later run (with the price / ATR level held fixed).
6. **Live Graveyard (separate, described):** largest |t| of the two primary readings there 1.27 (room NOT -0.037, Day t -1.27; pos_side NOT +0.024, Day t +0.93; USES +0.009 and +0.001).
7. **For the verdict:** T3 Live adds no support for the prior-day-level readings in our setups. By the plan T3 is printed next to the verdict and never raises it.

## Rule changes inside the window (read these with every figure)

309 ledger entries took effect 2026-10-06..2026-12-30 (`t3_live_rule_changes.csv`, from `research/ledger.jsonl`): 2026-10 133, 2026-11 126, 2026-12 50. The largest is **ARENA, 2026-12-02** (5 entries: one rulebook in every non-Graveyard account, 1R = 0.125% of equity, -2R per-setup daily stop, cost filter, SHOCK-V, TOP30 priority, account map). Every Live figure below mixes sessions before and after it; the split "before / from 12-02" is printed and cannot credit one of those changes. 16 entries name a prior-day-level setup (moves to / from the Graveyard, scale-out, the R2A exception, Workbench copies):

| effective | ledger id | what |
|---|---|---|
| 2026-10-09 | 2026-10-09-owner-testing-batch | Owner-directed (mid-session): Testing account gets 15 setups at a lowered bar (ST1-ST8, RW1-RW7); primary untouched |
| 2026-10-12 | 2026-10-12-testing1-liquidity-sweep | Testing 1: 2 liquidity-sweep long setups from the owner's Reddit post (LIQ-orl-sweep-open15-s25-long, LIQ-pdl-sweep-open15-vwap-long); LabStrategy opt-in target_price |
| 2026-10-16 | 2026-10-16-t2-cwt14-scaleout | Testing 2: CWT14 orl / orl-lowvol / pdl bank half at +0.25R, rest to breakeven |
| 2026-10-20 | 2026-10-21-promote-l3fromopen-cwt14pdl | Owner promotions (move): L3-gap-slope-fromopen-FD Testing 1 -> Primary; CWT14-failbrk-pdl-p10-lowvol-long Testing 2 -> Primary |
| 2026-10-21 | 2026-10-21-graveyard-move-cwt14-orl | Move the four CWT14-failbrk-orl longs (p05, p05-lowvol, p10, p10-lowvol) from Testing 2 to the Graveyard |
| 2026-10-21 | 2026-10-21-graveyard-moves | Move 12 setups to the Graveyard account: LIQ-orl-sweep-open15-s25-long, RW2-exhaustion-noon-adv150-short-FD, heat_fade_long (from Testing 2); RW6-ns2-up3-short-FD, NS2-sm |
| 2026-10-22 | 2026-10-22-graveyard-cwt14-pdh | Owner N6 (partial): CWT14-failbrk-pdh-p05-lowvol-short (Testing 1) and CWT14-failbrk-pdh-p10-lowvol-short (Testing 2) -> Graveyard; CWT14-failbrk-pdh-p10-short stays in T |
| 2026-10-23 | 2026-10-22-graveyard-cwt14-pdh-p10 | Owner P0: CWT14-failbrk-pdh-p10-short Testing 1 -> Graveyard (move) |
| 2026-10-28 | 2026-10-27-rotate-cwt14-pdl-p10-lowvol | Owner rotation 2026-10-27: CWT14-failbrk-pdl-p10-lowvol-long (Failed Prior-Day-Low Break Long (0.1 ATR, low volume)) Primary -> Testing 2 (move) |
| 2026-10-30 | 2026-10-30-graveyard-cwt14-pdl-p05 | Owner D1/D2: CWT14-failbrk-pdl-p05-long (Testing 1) and CWT14-failbrk-pdl-p05-lowvol-long (Testing 2) -> Graveyard (move); D3 no: CWT14-failbrk-pdl-p10-long stays in Test |
| 2026-11-02 | 2026-10-30-pdl1a-r2a-testing2 | Owner exception PDL-1a: regime-day R2A (Failed Prior-Day-Low Break, SPY-range regime) into Testing 2 as two legs CWT14-failbrk-pdl-p05-R2A-long / -short - below the BAR90 |
| 2026-11-03 | 2026-11-02-so1a-r2a-cap-exempt | Owner SO-1A: the PDL-1a R2A legs (Testing 2) scale out outside the account's 2/day scale-out cap |
| 2026-11-17 | 2026-11-16-wb-cwt14-orl-p10-wb5 | Workbench copy CWT14-failbrk-orl-p10-long-WB5 added to Testing D at normal priority (last in setup_order; Mechanic rerun pass; replaces the unapplied WB4 plan) |
| 2026-11-17 | 2026-11-16-wb-cwt14-pdl-p10-lowvol-wb3 | Workbench copy CWT14-failbrk-pdl-p10-lowvol-long-WB3 added to Testing F, at the top of setup_order (Mechanic pass; owner yes to all 15 WB copies) |
| 2026-12-17 | 2026-12-17-st1-revive | ST1-REVIVE: owner moves ST1-ordn-long-pm-t05s1-FD from the Graveyard to Testing G (key testing), from session 2026-12-17; label 'debatable, rules-adjusted record' (move) |
| 2026-12-21 | 2026-12-21-rot-b7 | Testing-arena rotation block 7 (ROT3 re-score, from session 2026-12-21): re-score on data to 12-18 (after the Friday review FRIDAY-1218); 6 arena setups at the Graveyard  |

## Who uses a prior-day level (list written and committed before any R was loaded)

| group | kind | setups with closed Live trades | closed trades, all accounts incl. Graveyard (count known before R) |
|---|---|---|---|
| NOT | NONE | 270 | 40,480 |
| NOT | PD_RANGE | 15 | 1,147 |
| USES | FAILBRK_PD | 10 | 6,111 |
| USES | PD_DIST | 16 | 1,461 |
| USES | ST_PD | 2 | 183 |
| USES | SWEEP_PD | 1 | 4 |
| unknown |  | 2 | 3 |

USES = an entry condition that really runs reads the stock's own prior-day high / low: FAILBRK_PD = CWT14 failed break of yesterday's high / low (incl. the two R2A legs and one Workbench copy), PD_DIST = a Setup Generator condition on `dist_pdh_atr` / `dist_pdl_atr`, ST_PD = ST1 (inside yesterday's range) and ST5 (cross above yesterday's high), SWEEP_PD = LIQ sweep of yesterday's low. **No setup with Live trades has a `dist_round_atr` condition.** NOT / PD_RANGE = conditions on the SIZE of yesterday's range (`day_vs_prev_range`), not on where the price sits against a level. Prior-close readings (gap) are NOT. Each module was opened; rules per setup in `t3_live_rules.csv`.

## Coverage (blind step, before R)

|  | Live | Live Graveyard |
|---|---|---|
| trades | 32,926 | 16,463 |
| sessions | 61 | 50 |
| symbols | 2,201 | 1,862 |
| symbol_days | 18,414 | 11,659 |
| trades_on_the_200_names | 8,605 | 3,731 |
| dropped: no daily bars for the symbol | 2 | 0 |
| dropped: symbol-day changed by a later split (dropped, PREREG) | 125 | 70 |
| no_dist_pdh_atr | 127 | 70 |
| no_pd_pos | 127 | 70 |
| reading_bar_had_no_trade | 25 | 3 |
| share of trades already beyond the level ahead | 27% | 19% |
| share of trades outside yesterday's range | 52% | 47% |
| long share | 49% | 61% |

Fetched for this part (Alpaca GET, 2026 dates only, after the main download was DONE): 1-min SIP bars for 19,996 traded symbol-days of 2,201 symbols outside the 200 names, and daily bars 2026-08-20..2026-12-31 (split-adjusted and raw) for every traded symbol; 1,052 requests, one at a time. Input check, prior-day HIGH: the daily bar against the prior session's RTH 1-min bars (Hunch's form, used in T1 / T2 / T4) on 5,091 symbol-days of the 200 names: median difference 0.00000 ATR, 99% 0.0021 ATR, more than 0.02 ATR apart on 0.33%, more than 0.10 ATR on 0.04%; the daily bar is the wider one on 0.35%. Input check, prior-day LOW: the daily bar against the prior session's RTH 1-min bars (Hunch's form, used in T1 / T2 / T4) on 5,091 symbol-days of the 200 names: median difference 0.00000 ATR, 99% 0.0000 ATR, more than 0.02 ATR apart on 0.29%, more than 0.10 ATR on 0.10%; the daily bar is the wider one on 0.43%.

Blind fidelity check (inputs only, `t3_entry_check.py`): the readings rebuilt here satisfy the Setup Generator setups' own `dist_pdh_atr` / `dist_pdl_atr` condition on 1,453 of 1,453 trade-conditions; CWT14-failbrk-pdl: the close is back inside the level on 99.4% of 4,510 trades (median +0.033 ATR from it); CWT14-failbrk-pdh: the close is back inside the level on 99.3% of 1,550 trades (median +0.040 ATR from it). So the anchoring (daily-bar levels, 5-minute close at the signal) matches what the live code read.

## Mean R of the two groups (context, not a test of the reading)

| source | group | cut | trades | sessions | setups | avg R | total R | Day t | avg R w/o best day | avg R w/o top 2 days | best day's share of total R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Live | USES | all | 5,385 | 56 | 29 | -0.144 | -775.7 | -3.35 | -0.154 | -0.167 | n/a (total <= 0) |
| Live | USES | before 12-02 | 4,793 | 36 | 21 | -0.146 | -697.9 | -4.37 | -0.157 | -0.172 | n/a (total <= 0) |
| Live | USES | from 12-02 | 592 | 20 | 17 | -0.131 | -77.8 | -1.33 | -0.222 | -0.280 | n/a (total <= 0) |
| Live | USES | long | 4,297 | 55 | 18 | -0.155 | -667.2 | -3.17 | -0.169 | -0.185 | n/a (total <= 0) |
| Live | USES | short | 1,088 | 42 | 11 | -0.100 | -108.4 | +0.22 | -0.124 | -0.142 | n/a (total <= 0) |
| Live | NOT | all | 27,538 | 61 | 285 | -0.142 | -3908.0 | -5.86 | -0.147 | -0.155 | n/a (total <= 0) |
| Live | NOT | before 12-02 | 20,090 | 40 | 226 | -0.179 | -3593.9 | -6.41 | -0.191 | -0.197 | n/a (total <= 0) |
| Live | NOT | from 12-02 | 7,448 | 21 | 193 | -0.042 | -314.1 | -1.53 | -0.057 | -0.069 | n/a (total <= 0) |
| Live | NOT | long | 11,708 | 61 | 151 | -0.147 | -1716.6 | -4.74 | -0.163 | -0.175 | n/a (total <= 0) |
| Live | NOT | short | 15,830 | 61 | 141 | -0.138 | -2191.4 | -3.07 | -0.168 | -0.180 | n/a (total <= 0) |
| Live | NOT | kind: NONE | 26,534 | 61 | 270 | -0.147 | -3912.5 | -5.93 | -0.152 | -0.160 | n/a (total <= 0) |
| Live | NOT | kind: PD_RANGE | 1,004 | 43 | 15 | +0.004 | +4.5 | -1.68 | -0.021 | -0.045 | over 100% (total R near zero) |
| Live | USES | kind: FAILBRK_PD | 4,017 | 44 | 10 | -0.141 | -568.3 | -4.01 | -0.155 | -0.173 | n/a (total <= 0) |
| Live | USES | kind: PD_DIST | 1,268 | 43 | 16 | -0.147 | -187.0 | -0.88 | -0.186 | -0.223 | n/a (total <= 0) |
| Live | USES | kind: ST_PD | 97 | 21 | 2 | -0.184 | -17.8 | -0.23 | -0.220 | -0.302 | n/a (total <= 0) |
| Live | USES | kind: SWEEP_PD | 3 | 2 | 1 | -0.833 | -2.5 | n/a | -0.643 | n/a | n/a (total <= 0) |

## Primary: 4 Live slopes (R after LR8 costs per one within-setup sd of the reading; day-clustered)

**0 of the 4 primary Live slopes pass** (USES clears the plan's size bar of 500 trades and 15 sessions: Holm over 4). "Passes" = Holm p < 0.05 on raw trades AND one-trade-per-bet t of at least 2 with the same sign.

| reading | group | trades | days | setups (20+) | slope | 95% CI | Day t | p | Holm p | t (day and ticker) | slope w/o best day | slope w/o top 2 days | best day's share | avg R by third (low / mid / high) | best minus worst third (95% CI) | one trade per bet | same side and 5-min bar control | smallest slope seen at 80% power | wording |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| room | USES | 5,292 | 53 | 20 | +0.004 | -0.056 to +0.064 | +0.13 | 0.896 | 1.000 | +0.13 | -0.017 | -0.027 | n/a (sign flips) | -0.137 / -0.152 / -0.152 | -0.015 (-0.148 to +0.117) | +0.006 (t +0.20) | +0.000 (t +0.00) | 0.086 | no separation shown |
| room | NOT | 26,794 | 61 | 212 | -0.026 | -0.067 to +0.015 | -1.29 | 0.204 | 0.814 | -1.28 | -0.011 | -0.004 | 48% | -0.127 / -0.143 / -0.163 | -0.036 (-0.171 to +0.099) | -0.024 (t -1.20) | +0.008 (t +0.55) | 0.058 | no separation shown |
| pos_side | USES | 5,292 | 53 | 20 | +0.015 | -0.037 to +0.068 | +0.59 | 0.560 | 1.000 | +0.58 | +0.003 | -0.006 | 82% | -0.151 / -0.153 / -0.138 | +0.013 (-0.073 to +0.100) | +0.008 (t +0.31) | +0.029 (t +1.04) | 0.075 | no separation shown |
| pos_side | NOT | 26,794 | 61 | 212 | +0.012 | -0.026 to +0.050 | +0.62 | 0.537 | 1.000 | +0.62 | +0.005 | -0.002 | 52% | -0.155 / -0.142 / -0.136 | +0.019 (-0.108 to +0.145) | +0.009 (t +0.51) | -0.011 (t -0.84) | 0.054 | no separation shown |

`room` = room ahead (long: PDH - close, short: close - PDL, in daily ATRs); + = the level ahead of the trade has not been reached. `pos_side` = side x (position in yesterday's range - 0.5); + = the entry sits in the half of yesterday's range the trade points to. The two are close to mirror images (room falls as pos_side rises), so they are not two independent findings; Holm counts them as two. A USES setup already cuts on the level, so inside it the reading has a narrow range: its slope says whether more or less room did better INSIDE the rule, it does not judge the rule.

USES minus NOT slope (Live, day-clustered jointly, not a test): room +0.030 (t +0.79); pos_side +0.004 (t +0.12); dist_round_atr +0.049 (t +2.60).

### Splits of the primary slopes (described, not tests)

| reading | group | before ARENA 12-02 | from 12-02 | to 12-24 only | longs | shorts |
|---|---|---|---|---|---|---|
| room | USES | +0.003 (t +0.09, 4,746 tr, 36 d) | +0.004 (t +0.09, 546 tr, 17 d) | +0.004 (t +0.13, 5,290 tr, 52 d) | -0.004 (t -0.11, 4,223 tr, 51 d) | +0.035 (t +0.79, 1,069 tr, 42 d) |
| room | NOT | -0.021 (t -0.88, 19,797 tr, 40 d) | -0.047 (t -1.77, 6,997 tr, 21 d) | -0.030 (t -1.45, 25,823 tr, 57 d) | -0.037 (t -1.58, 11,236 tr, 61 d) | -0.017 (t -0.74, 15,558 tr, 61 d) |
| pos_side | USES | +0.017 (t +0.62, 4,746 tr, 36 d) | +0.027 (t +0.43, 546 tr, 17 d) | +0.015 (t +0.56, 5,290 tr, 52 d) | +0.024 (t +0.80, 4,223 tr, 51 d) | -0.020 (t -0.47, 1,069 tr, 42 d) |
| pos_side | NOT | +0.009 (t +0.40, 19,797 tr, 40 d) | +0.018 (t +0.69, 6,997 tr, 21 d) | +0.015 (t +0.77, 25,823 tr, 57 d) | +0.012 (t +0.59, 11,236 tr, 61 d) | +0.011 (t +0.45, 15,558 tr, 61 d) |

## Described (no verdict)

**Distance to the round price / daily ATR (unsigned; higher = further from a round price):**

| source | group | trades | days | setups (20+) | slope | 95% CI | Day t | w/o best day | w/o top 2 days | avg R by third (low / mid / high) | best minus worst third (95% CI) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Live | USES | 5,292 | 53 | 20 | +0.020 | -0.016 to +0.055 | +1.10 | +0.014 | +0.009 | -0.174 / -0.148 / -0.120 | +0.054 (-0.021 to +0.129) |
| Live | NOT | 26,794 | 61 | 212 | -0.029 | -0.042 to -0.017 | -4.61 | -0.027 | -0.025 | -0.131 / -0.129 / -0.173 | -0.042 (-0.074 to -0.009) |
| Live Graveyard | USES | 2,331 | 44 | 13 | -0.055 | -0.098 to -0.013 | -2.61 | -0.044 | -0.035 | -0.201 / -0.201 / -0.278 | -0.077 (-0.174 to +0.020) |
| Live Graveyard | NOT | 13,776 | 50 | 86 | -0.040 | -0.062 to -0.017 | -3.50 | -0.034 | -0.031 | -0.082 / -0.110 / -0.183 | -0.101 (-0.143 to -0.059) |

**Mean R per zone of yesterday's range, turned to the trade's side** (setups with 20+ usable trades; "centred" = R minus the setup's own mean, so a zone is not credited with the setups that happen to trade there):

| source | group | zone | trades | share | sessions | setups | avg R | avg R centred within setup | Day t (centred) | avg R w/o best day | avg R w/o top 2 days |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Live | USES | beyond the level ahead | 90 | 2% | 19 | 3 | -0.240 | -0.013 | +1.02 | -0.275 | -0.297 |
| Live | USES | near half (towards the level ahead) | 314 | 6% | 30 | 12 | -0.014 | +0.012 | -0.23 | -0.051 | -0.076 |
| Live | USES | far half | 3,761 | 71% | 51 | 12 | -0.153 | +0.001 | -0.15 | -0.167 | -0.186 |
| Live | USES | beyond the level behind | 1,127 | 21% | 41 | 13 | -0.156 | -0.007 | +1.26 | -0.203 | -0.245 |
| Live | NOT | beyond the level ahead | 8,511 | 32% | 61 | 183 | -0.129 | +0.008 | +0.09 | -0.173 | -0.185 |
| Live | NOT | near half (towards the level ahead) | 5,871 | 22% | 61 | 198 | -0.154 | -0.009 | +0.89 | -0.164 | -0.173 |
| Live | NOT | far half | 5,462 | 20% | 61 | 198 | -0.143 | +0.001 | -1.19 | -0.161 | -0.168 |
| Live | NOT | beyond the level behind | 6,950 | 26% | 61 | 183 | -0.155 | -0.003 | +0.22 | -0.176 | -0.194 |
| Live Graveyard | USES | beyond the level ahead | 38 | 2% | 8 | 7 | -0.361 | +0.031 | +0.79 | -0.486 | -0.664 |
| Live Graveyard | USES | near half (towards the level ahead) | 230 | 10% | 21 | 5 | -0.068 | +0.018 | +0.45 | -0.092 | -0.106 |
| Live Graveyard | USES | far half | 1,919 | 82% | 38 | 10 | -0.220 | +0.000 | -0.10 | -0.230 | -0.236 |
| Live Graveyard | USES | beyond the level behind | 144 | 6% | 5 | 5 | -0.533 | -0.040 | -0.50 | -0.738 | -0.915 |
| Live Graveyard | NOT | beyond the level ahead | 3,005 | 22% | 50 | 78 | -0.147 | -0.009 | -1.01 | -0.166 | -0.179 |
| Live Graveyard | NOT | near half (towards the level ahead) | 2,958 | 21% | 50 | 85 | -0.077 | +0.039 | +1.16 | -0.090 | -0.100 |
| Live Graveyard | NOT | far half | 3,428 | 25% | 50 | 84 | -0.075 | +0.046 | +0.23 | -0.093 | -0.103 |
| Live Graveyard | NOT | beyond the level behind | 4,385 | 32% | 50 | 79 | -0.182 | -0.057 | -0.91 | -0.211 | -0.229 |

## Live Graveyard (separate, never pooled; described)

| reading | group | trades | days | setups (20+) | slope | 95% CI | Day t | p (unadjusted) | w/o best day | w/o top 2 days | avg R by third (low / mid / high) | best minus worst third (95% CI) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| room | USES | 2,331 | 44 | 13 | +0.009 | -0.043 to +0.061 | +0.35 | 0.725 | -0.016 | -0.023 | -0.199 / -0.284 / -0.197 | +0.002 (-0.152 to +0.156) |
| room | NOT | 13,776 | 50 | 86 | -0.037 | -0.095 to +0.021 | -1.27 | 0.211 | -0.025 | -0.013 | -0.104 / -0.085 / -0.187 | -0.083 (-0.224 to +0.058) |
| pos_side | USES | 2,331 | 44 | 13 | +0.001 | -0.064 to +0.066 | +0.03 | 0.974 | -0.014 | -0.032 | -0.226 / -0.221 / -0.234 | -0.008 (-0.129 to +0.113) |
| pos_side | NOT | 13,776 | 50 | 86 | +0.024 | -0.028 to +0.077 | +0.93 | 0.359 | +0.015 | +0.003 | -0.175 / -0.103 / -0.099 | +0.076 (-0.058 to +0.210) |

| source | group | cut | trades | sessions | setups | avg R | total R | Day t | avg R w/o best day | avg R w/o top 2 days | best day's share of total R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Live Graveyard | USES | all | 2,374 | 45 | 16 | -0.225 | -534.9 | -2.52 | -0.235 | -0.241 | n/a (total <= 0) |
| Live Graveyard | USES | before 12-02 | 2,136 | 29 | 12 | -0.252 | -539.0 | -2.76 | -0.262 | -0.266 | n/a (total <= 0) |
| Live Graveyard | USES | from 12-02 | 238 | 16 | 6 | +0.017 | +4.1 | -0.53 | -0.059 | -0.095 | over 100% (total R near zero) |
| Live Graveyard | NOT | all | 14,089 | 50 | 120 | -0.124 | -1742.9 | -5.82 | -0.128 | -0.136 | n/a (total <= 0) |
| Live Graveyard | NOT | before 12-02 | 9,899 | 29 | 72 | -0.123 | -1218.7 | -6.32 | -0.134 | -0.140 | n/a (total <= 0) |
| Live Graveyard | NOT | from 12-02 | 4,190 | 21 | 71 | -0.125 | -524.2 | -2.67 | -0.140 | -0.153 | n/a (total <= 0) |

## USES setups one by one (Live, 20+ trades; context only, no per-setup proposal)

| setup | kind | side | trades | sessions | avg R | total R | Day t | avg R w/o best day | avg R w/o top 2 days | median room (ATR) | median pos_side |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CWT14-failbrk-pdl-p10-long | FAILBRK_PD | long | 870 | 28 | -0.152 | -132.3 | -2.45 | -0.174 | -0.193 | +0.71 | -0.46 |
| CWT14-failbrk-pdl-p05-long | FAILBRK_PD | long | 675 | 14 | -0.129 | -87.3 | -1.72 | -0.161 | -0.191 | +0.72 | -0.45 |
| CWT14-failbrk-pdl-p10-lowvol-long | FAILBRK_PD | long | 514 | 28 | -0.110 | -56.6 | -0.92 | -0.140 | -0.168 | +0.72 | -0.46 |
| GEN-261021-02-BarRngATRge0p14-PDLdistlem0p045-OPEN-SPYgt0p5-t1s1-long | PD_DIST | long | 448 | 10 | -0.195 | -87.4 | -1.42 | -0.332 | -0.498 | +1.18 | -0.85 |
| CWT14-failbrk-pdl-p05-lowvol-long | FAILBRK_PD | long | 433 | 14 | -0.155 | -67.1 | -1.94 | -0.182 | -0.212 | +0.74 | -0.46 |
| CWT14-failbrk-pdl-p05-R2A-long | FAILBRK_PD | long | 433 | 9 | -0.154 | -66.7 | -3.07 | -0.161 | -0.171 | +0.76 | -0.46 |
| CWT14-failbrk-pdl-p05-R2A-short | FAILBRK_PD | short | 267 | 6 | -0.009 | -2.3 | -1.76 | -0.060 | -0.059 | +0.03 | +0.46 |
| CWT14-failbrk-pdl-p10-lowvol-long-WB3 | FAILBRK_PD | long | 258 | 18 | -0.135 | -34.8 | -2.62 | -0.242 | -0.270 | +0.74 | -0.46 |
| CWT14-failbrk-pdh-p10-short | FAILBRK_PD | short | 233 | 9 | -0.193 | -45.1 | -2.39 | -0.270 | -0.346 | +0.88 | -0.44 |
| CWT14-failbrk-pdh-p05-lowvol-short | FAILBRK_PD | short | 232 | 8 | -0.219 | -50.8 | -3.33 | -0.253 | -0.326 | +0.91 | -0.46 |
| GEN-261125-04-Ret15mATRlem0p16-Flow3lem1-PDLdistle0p14-LUNCH-QQQgt0p3-hold-long | PD_DIST | long | 215 | 12 | -0.355 | -76.2 | -3.86 | -0.364 | -0.379 | +1.12 | -0.80 |
| GEN-261125-05-RSI2ge100-PDLdistlem0p043-SMA20slopelem0p45-LAM-SPYgt0p5-holdtr-long | PD_DIST | long | 199 | 5 | +0.115 | +22.9 | -0.57 | -0.089 | -0.302 | +1.26 | -0.96 |
| GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short | PD_DIST | short | 107 | 11 | +0.213 | +22.7 | +0.95 | -0.011 | -0.181 | +1.73 | -1.50 |
| GEN-261019-05-RSIslopelem9-PDLdistle0p14-EMAdifflem0p46-OPEN-SPYltm0p5-t1s1-long | PD_DIST | long | 103 | 4 | -0.581 | -59.8 | -1.96 | -0.646 | -0.641 | +1.04 | -0.76 |
| CWT14-failbrk-pdh-p10-lowvol-short | FAILBRK_PD | short | 102 | 7 | -0.248 | -25.3 | -2.72 | -0.337 | -0.322 | +0.96 | -0.45 |
| GEN-261023-04-EMAdChglem0p028-PDHdistle0p074-EMAdifflem0p46-PM-QQQltm0p6-t1s1-long | PD_DIST | long | 71 | 10 | -0.361 | -25.6 | -1.51 | -0.378 | -0.391 | -0.09 | +0.66 |
| ST5-pdbrkup-short-mid-t05s1-FD | ST_PD | short | 57 | 13 | -0.124 | -7.1 | +0.88 | -0.185 | -0.334 | +0.89 | -0.53 |
| GEN-261022-10-EMAdChgge0p15-ORLdistge0p41-PDLdistle0p14-PM-BRoplt0p5-holdtr-short | PD_DIST | short | 49 | 16 | +0.064 | +3.2 | -0.28 | -0.041 | -0.158 | -0.05 | +0.54 |
| ST1-ordn-long-pm-t05s1-FD | ST_PD | long | 40 | 10 | -0.269 | -10.8 | -0.65 | -0.435 | -0.474 | +0.74 | -0.16 |
| NM-PM-gapdn-above-pdh-rvol-short | PD_DIST | short | 30 | 8 | -0.081 | -2.4 | +1.14 | -0.115 | -0.151 | +0.95 | -0.85 |

## Counts and limits

- **Configurations (this part): 16 planned** = 12 slopes (3 readings x USES / NOT x Live, Live Graveyard) + 4 zone tables (`pd_zone` x USES / NOT x Live, Live Graveyard): the Live and Graveyard two-thirds of PREREG's 24 for T3. Companion rows of the 4 primaries, planned as in I14: 8 (one trade per bet, same side-and-5-min-bar control). **[added]: 0.** Splits (era, side, to 12-24), thirds, USES minus NOT and the mean-R context tables are not configurations.
- Of the 8 non-primary slope rows with a slope, 3 reach |t| 2 unadjusted; about 1 would be expected by chance.
- One anchoring only (PREREG): daily-bar levels and ATR, 5-minute close. The live code sees the 5-minute frame a few seconds after the bar closes; the prior-day levels and the ATR here are from today's pull of the daily bars (split-adjusted; symbol-days changed by a later split dropped, counted above), not from the live morning's pull.
- Live window: 61 sessions at most, many setups and account rules changed inside it (table above). A slope here is an association inside our own trades, after each setup's entry rule has already selected them.
- Within-setup scaling: one sd of `room` is a different number of ATRs in each setup; thirds are cut within setup.

Files: `t3_live_main.csv` (all slopes), `t3_live_primary_checks.csv`, `t3_live_thirds.csv`, `t3_live_splits.csv`, `t3_live_zones.csv`, `t3_live_groups.csv`, `t3_live_per_setup.csv`, `t3_live_uses_minus_not.csv`, `t3_live_coverage.csv`, `t3_live_entry_coverage.csv`, `t3_live_entry_log.txt`, `t3_live_fetch_log.txt`, `t3_live_rules.csv`, `t3_live_rule_changes.csv`. Code: `../code/t3_live_rules.py`, `fetch_live.py`, `t3_entry.py`, `t3_live.py`, `t3_rule_changes.py`, `t3_live_report.py`.
