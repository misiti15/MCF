# Graveyard review — standard procedure (owner GY-REVIEW, 2026-12-04)
Educational only — not financial advice.

Owner: "Let's be very sure that any GY setups considered for archiving/retiring really are bad with limited promise for
doing better. The setups in GY with promise, let's send those to the workbench, tear off the negative aspects and make new
copies. Let's consider new conditions or rules to make them more efficient. This should be a standard procedure."

**When:** every Saturday, and before any Graveyard archiving or retirement.
**Data:** only the setup's Graveyard-period record: closed live lots in the Graveyard account, LR8 R after costs. Its record
before the Graveyard is reported next to it, but not mixed in.

## 1. Sort every Graveyard setup into one of three groups

| Group | Test (Graveyard-period record) | What happens |
|---|---|---|
| **Promise** | Any of: total R > 0 on ≥ 10 trades; last 5 traded sessions > +3R; Contender at any point in the Graveyard (≥ 20 trades, total R > 0, avg R w/o best day > 0) | Goes to the **Workbench** (step 2). The parent stays in the Graveyard, unchanged. |
| **Still learning** | < 20 Graveyard trades or < 5 traded sessions, and not Promise | Keeps running. Never archived. |
| **Archive candidate** | ALL of: ≥ 20 trades and ≥ 5 sessions; total R ≤ 0; avg R w/o best day < 0; last 10 sessions ≤ 0R; never a Contender in the Graveyard; AND a Workbench screen (step 3) finds no fix | Listed for the owner. **Archiving needs the owner's yes**, one setup at a time. |

A one-big-day bounce (best day ≥ 50% of the R) still counts as Promise. The Workbench's job is to find out what made that day
different and whether a condition can keep it.

## 2. Workbench for Promise setups ("tear off the negative aspects")
- Full Mechanic process (MECHANIC.md + RULES.md): a teardown of every part; the 5 worst and 5 best trades; what the green
  days had in common versus the red days (market state, gap, time window, SPY/QQQ direction, breadth, day type).
- Copies may add new gates, conditions or exit rules ("new conditions or rules to make them more efficient"), at most
  2 changed parts per copy, pre-registered, with configs counted.
- Pass rule unchanged: the copy meets or beats the parent on the later-session check AND on the 2-year backtest, and is not
  worse on avg R w/o best day or worst day by more than 0.02R / 10%. One day of evidence is never a pass.
- A pass goes to a testing account (Testing A–H), never the Graveyard, placed where it does not collide with that
  account's setups. Ledger entry, regenerated assignments and tests; after hours only.

## 3. Before anything is archived ("be very sure")
- Run the Workbench screen even on archive candidates: one diagnosis pass, and at most 2 pre-registered copies.
- Archive only if no copy passes AND the 2-year backtest of the parent is also negative after costs.
- Report each candidate to the owner with: Graveyard record, record before the Graveyard, 2-year backtest, the copies tried
  and why they failed. Archiving is reversible: a Graveyard setup is never deleted.

## First review, 2026-12-04 (gy_review_1204.csv; lots through 12-03)
- **Promise → Workbench (added to the WB-TOP30 round):**
  - GEN-261029-01 (+37.2R / 139 trades), GEN-261022-08 (+36.6R / 28), GEN-261022-01 (+33.9R / 235, last 5 sessions +118R),
    GEN-261027-03 (+14.6R / 25), NS2-sma50break-overbought-short (+8.6R / 80, 62% green), ST4-emadn-long-am-t1s05-FD
    (+7.5R / 28).
  - L3-gap-slope-rsi5hi-FD (+5.5R / 28, one session) is already on the round's list.
  - Most of these bounces are one big day (best day 81–100% of the R).
- **Archive candidates (owner decision after the step-3 screen; nothing archived yet):** heat_fade_short-FD (−174R / 681),
  CWT14-failbrk-orl-p05-long (−131R / 1,584), GEN-261029-03 (−27.9R / 150, 0% green sessions), CWT14-failbrk-pdl-p05-R2A-short
  (−16.2R / 163), RW6G1-ns2-up3-vwap2sd-short-FD (−7.3R / 68), GEN-261020-07 (−7.0R / 72), GEN-261027-02 (−7.0R / 23).
- **Still learning:** the rest, including 8 setups with no Graveyard trades yet.

## Weekly review, 2026-12-05 (gy_review_1205.csv; Graveyard lots through Fri 12-04; roster as of session 12-07, 43 setups)
Graveyard-period record only (closed live lots in the Graveyard account, LR8 R after costs, identical signals once); levels from
mcf/report/winning_setups.py. Graveyard stats are reported plainly, never as reasons to be excited. Workbench detail:
gy_review_1205/ (PREREG.md pushed before scoring, RESULTS.md).
- **Counts: Promise 9, Still learning 30, Archive candidate 4.**
- **Promise (9).** Already on the Workbench (1204 comeback round or 11-16): GEN-261029-01 (+37.2R / 139, best day 96%),
  GEN-261022-08 (+36.6R / 28, 98%), GEN-261022-01 (+29.7R / 246, best day 273% of the total), GEN-261027-03 (+14.6R / 25, 100%),
  NS2-sma50break-overbought-short (+8.8R / 81, Contender now), ST4-emadn-long-am-t1s05-FD (+1.1R / 34, Contender on 12-03),
  RW6G1-ns2-up3-vwap2sd-short-FD (-7.3R / 68; Contender in the Graveyard 11-12..11-24, so Promise by the test; its WB3 copy
  has run in Testing A since 11-17). **New this week, through the Workbench:** GEN-261019-01 Opening VWAP Cross-Up Buy (+6.7R / 11,
  one session) and MF1-945-flowsell-vwapup (+3.1R / 5, last 5 sessions > +3R).
- **Workbench (pre-registered, 199 configurations, 12 copies):** 2 copies meet the Workbench pass rule (MF1-WB1 no Friday entries;
  CWT14-orl-p05-WB1 gap up only), **0 pass the T3/T2 deploy bar** (MF1-WB1 T3 -0.391 / T2 -0.206; CWT14-orl-WB1 -0.162 / -0.148,
  LIVE-L). Nothing deployed; no PR.
- **Archive candidates (owner decision, one at a time; nothing archived):**

| Setup | Graveyard record (n / R / avg w/o best day / last 10) | Before the Graveyard (n / R / avg w/o best day) | Parent 2-year (n / avg / w/o best) | Parent T3 / T2 (LIVE-L avg) | Copies tried (step 3) | Step-3 result |
|---|---|---|---|---|---|---|
| heat_fade_short-FD | 694 / -181.7R / -0.324 / -108.4R | 352 / -43.7R / -0.198 | 36,070 / -0.048 / -0.052 (lab wrapper) | -0.159 / -0.180 | WB1 min_adv 250M; WB2 gap down only | no pass on CHECK; archive-ready, but it is a GY-ARCHIVE-20 Compass exemption (owner) |
| CWT14-failbrk-orl-p05-long | 1,737 / -183.9R / -0.125 / -87.4R | 363 / -76.9R / -0.233 | 44,402 / -0.078 / -0.080 | -0.151 / -0.152 | WB1 gap up only; WB2 t1s1 exits | WB1 meets the Workbench rule, fails T3/T2 (-0.162 / -0.148); Compass exemption (owner) |
| CWT14-failbrk-pdl-p05-R2A-short | 193 / -13.6R / -0.099 / -13.6R | 267 / -2.3R / -0.060 | 11,291 / -0.003 / -0.005 | -0.102 / -0.106 | WB1 SPY <= -0.3% from open; WB2 SPY <= 0 | no pass on CHECK; archive-ready |
| GEN-261020-07 Morning RSI-Slope Buy | 72 / -7.0R / -0.325 / -7.0R | 129 / -45.6R / -0.531 | 3,115 / +0.039 / -0.038 | -0.156 / +0.001 | WB1 SPY >= +0.3%; WB2 QQQ up from open | no pass; **parent 2-year is positive, so the step-3 archive condition is not met** (hold) |

- **Changes from 12-04:** GEN-261029-03 (150 trades, 4 sessions) and GEN-261027-02 (23 trades, 4 sessions) are Still learning
  (the archive test needs >= 5 sessions); RW6G1 is Promise (Contender in the Graveyard 11-12..11-24). Still learning includes 6
  setups with no Graveyard trades yet and ST1-ordn-long-pm-t05s1-FD (misses the archive test only on last 10 sessions +0.4R).

## Weekly review, 2026-12-12 (gy_review_2026-12-12.csv; Graveyard lots through Fri 12-11; roster as of session 12-14, 45 setups)
Graveyard-period record only (closed live lots in the Graveyard account, LR8 R after costs via mcf.costs.cost_r_lr8, identical signals once);
levels from mcf/report/winning_setups.py; day t and avg R w/o top 2 days from mcf/analytics/robust.py. Graveyard stats are reported plainly,
never as reasons to be excited. Workbench detail: gy_review_1212/ (PREREG.md pushed before scoring, commit 1ca676e777; RESULTS.md).
Rule-change context inside the window: 11-20 footrace / stop rounding, 12-02 ARENA U2 (-2R per-setup latch, 100 lots), 12-03 halt scale.
- **Counts: Promise 22, Still learning 18, Archive candidate 5.** Roster changes since 12-05: CWT14-failbrk-orl-p05-long, heat_fade_short-FD and
  CWT14-failbrk-pdl-p05-R2A-short archived (GY-ARCHIVE-1206, owner); GEN-261019-04 retired 12-11 (RETIRE-R3); arrivals include four Workbench copies
  at the Graveyard floor (ROT-B5, 12-08), three L3 copies (owner L3-COPIES), MF4-h40-open-flowsell, and from 12-14 CWT14-failbrk-pdl-p10-lowvol-long-WB3
  and orb20_a (no Graveyard trades yet).
- **Rules followed this round (noted):** C3-WB (CLAUDE.md, RULES.md rule 1) is respected: a losing parent with 100+ live trades (all accounts) gets
  no copies — new Promise setups in that state get the teardown only, archive candidates the diagnosis + parent 2-year only (the 1205 round had run
  copies on such parents). Small losing parents get ONE gate / threshold step per copy. The Workbench hold (WB2, owner 11-18): WB2 / WB2-OVERLAY
  not applied; GY_REVIEW (later owner rule) sends Promise setups to the Workbench and that is followed within C3-WB.
- **Promise (22)** — most bounces are one big day: 12-08/12-09 for the PM longs (SPY +0.6% at 09:50) and the 12-10 sell-off (SPY -2% open to close) for
  the shorts.

| Setup | GY n / R | avg R w/o best day | best-day share | day t | avg R w/o top 2 days | why Promise | Workbench |
|---|---|---|---|---|---|---|---|
| GEN-261022-08 | 56 / +51.5R | +0.487 | 70% | +2.32 | +1.000 | total>0 on >=10; last5>+3R; Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (0 of 3 pass) |
| GEN-261027-06 | 97 / +20.6R | -0.573 | 228% | -0.27 | -0.602 | total>0 on >=10; last5>+3R | new: teardown only (C3-WB: losing parent with 100+ live trades, no copies) |
| GEN-261026-02 | 57 / +15.5R | -0.434 | 165% | -0.44 | -0.447 | total>0 on >=10; last5>+3R | already on the Workbench: Workbench 11-16 (WB1-WB3) |
| GEN-261029-08 | 58 / +13.8R | +0.124 | 58% | +1.45 | -0.014 | total>0 on >=10; last5>+3R; Contender in GY | new: teardown only (C3-WB: losing parent with 100+ live trades, no copies) |
| GEN-261027-08 | 30 / +11.4R | -0.041 | 106% | +0.73 | -0.271 | total>0 on >=10; last5>+3R | already on the Workbench: Workbench 11-16 (WB1-WB2) |
| MF1-945-flowsell-vwapup | 22 / +11.1R | +0.061 | 91% | +0.45 | -0.246 | total>0 on >=10; last5>+3R; Contender in GY | already on the Workbench: GY 1205 (WB1 rule pass, fails T3/T2) |
| GEN-261022-06 | 52 / +10.8R | -0.318 | 173% | -0.28 | -0.334 | total>0 on >=10; last5>+3R | new: teardown only (C3-WB: losing parent with 100+ live trades, no copies) |
| GEN-261022-01 | 287 / +10.0R | -0.282 | 813% | -0.00 | -0.404 | total>0 on >=10 | already on the Workbench: WB-TOP30-1204 comeback (0 of 3 pass) |
| RW7-gapdn-bounce-early-short-FD-WB3 | 30 / +8.5R | +0.277 | 68% | – | – | total>0 on >=10; last5>+3R; Contender in GY | new: teardown only (C3-WB: losing parent with 100+ live trades, no copies) |
| MF2-open-rsimidhi-flowsell-FD-WB3 | 5 / +8.1R | +1.597 | 80% | – | – | last5>+3R | new: teardown only (C3-WB: derivative of a losing parent with 100+ live trades - MF2-open-rsimidhi-flowsell-FD, 217 trades -48.1R, retired) |
| GEN-261019-01 | 11 / +6.7R | – | 100% | – | – | total>0 on >=10; last5>+3R | already on the Workbench: GY 1205 (0 of 2 pass) |
| L3-gap-slope-fromopen-FD-RQa-1230 | 28 / +6.5R | +0.032 | 90% | +0.19 | -0.125 | total>0 on >=10; last5>+3R; Contender in GY | new: teardown only (C3-WB: losing parent with 100+ live trades, no copies) |
| GEN-261027-03 | 34 / +6.2R | -0.837 | 235% | -0.25 | -0.929 | total>0 on >=10; last5>+3R | already on the Workbench: WB-TOP30-1204 comeback (WB1 in Testing E, WB2 in Testing B) |
| NS2-sma50break-overbought-short | 90 / +5.1R | -0.023 | 137% | +0.66 | -0.092 | total>0 on >=10; Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (0 of 3 pass) |
| RW6G1-ns2-up3-vwap2sd-short-FD | 100 / +4.6R | -0.082 | 237% | +0.35 | -0.172 | total>0 on >=10; last5>+3R; Contender in GY | already on the Workbench: Workbench 11-16 (WB3 copy in Testing A since 11-17) |
| NM-ETF-late-dip-di-long-WB4 | 10 / +2.1R | -0.037 | 104% | +0.22 | -0.505 | total>0 on >=10 | Workbench 1212: WB1 FAIL; WB2 PASS (rule); deploy bar T3/T2: 0 pass; parent T3/T2 LIVE-L -0.030 / -0.094 |
| intraday_momentum | 10 / +1.2R | -0.043 | 133% | +0.63 | -0.085 | total>0 on >=10 | new: teardown only (built-in strategy, not a lab module; no new simulator, ENG1-A) |
| RW1-gapdn-bounce-flowsell-short-FD-WB3 | 10 / +0.9R | -0.523 | 334% | -0.68 | -1.258 | total>0 on >=10 | new: teardown only (C3-WB: losing parent with 100+ live trades, no copies) |
| GEN-261019-03 | 27 / +0.5R | -0.139 | 713% | -0.71 | -0.239 | total>0 on >=10 | Workbench 1212: WB1 FAIL; WB2 PASS (rule); deploy bar T3/T2: 0 pass; parent T3/T2 LIVE-L -0.025 / -0.131 |
| GEN-261027-07 | 33 / +0.5R | -0.103 | 512% | +0.67 | -0.185 | total>0 on >=10 | new: teardown only (C3-WB: losing parent with 100+ live trades, no copies) |
| ST4-emadn-long-am-t1s05-FD | 43 / -7.4R | -0.438 | – | -0.50 | -0.522 | Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (0 of 2 pass) |
| GEN-261029-01 | 254 / -70.0R | -0.594 | – | -0.87 | -0.828 | Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (WB1 passed the rule; runs in Testing B) |

- **Workbench 1212 (3 parents, 88 configurations, 6 single-gate copies; engine disk extended to 12-11 from the session packs):** 2 copies meet the
  Workbench rule — GEN-261019-03-WB2 (*ret3_atr <= -0.144*: CHECK +0.155 vs -0.182, 2Y +0.079 vs +0.062) and NM-ETF-late-dip-di-long-WB4-WB2 (*skip SPY
  >= 0.3% against the trade*: CHECK +0.378 vs +0.106 on 10 trades, 2Y +0.127 vs +0.134) — **0 pass the T3/T2 deploy bar** (-0.003 / -0.134 and
  -0.066 / -0.062 LIVE-L). Nothing deployed; no PR. intraday_momentum (built-in, not a lab module) got the teardown only.
- **Archive candidates (owner decision, one at a time; nothing archived):**

| Setup | Graveyard record (n / R / avg w/o best day / day t / w/o top 2 / last 10) | Before the Graveyard (n / R / avg w/o best day) | Parent 2-year E1 (n / avg / w/o best day) | Parent T3 / T2 (LIVE-L) | Copies tried (step 3) | Step-3 result |
|---|---|---|---|---|---|---|
| L3-gap-slope-fromopen-FD-WB4 | 24 / -1.2R / -0.240 / +0.26 / -0.407 / -1.2R | 223 / -166.9R / -0.777 (one -149.6R session) | 2,901 / -0.086 / -0.092 | -0.100 / -0.074 | none (C3-WB: 247 live trades, -168.1R) | **archive-ready**: parent negative on every backtest |
| MF4-h40-open-flowsell (Early Sellers, Strong Heat) | 34 / -1.5R / -0.104 / +0.12 / -0.157 / -1.5R | 115 / -8.0R / -0.165 | 1,991 / -0.060 / -0.066 | -0.124 / -0.236 | none (C3-WB: 149 live trades, -9.5R) | **archive-ready**: parent negative everywhere (its -FD sibling was retired 11-23) |
| GEN-261027-02 PM Gap-Up New-Low Buy (SPY up) | 32 / -11.7R / -0.416 / -1.91 / -0.437 / -11.7R | 42 / -16.9R / -0.418 | 524 / +0.113 / +0.085 | +0.084 / +0.086 | WB1 stretch from the open; WB2 window from 13:30 | no copy passes CHECK; **parent 2-year positive -> HOLD** |
| GEN-261029-03 PM Gap-Up Dip Buy (MACD falling) | 196 / -52.8R / -0.280 / -2.80 / -0.291 / -52.8R (0% green) | 88 / -41.8R / -0.509 | 4,493 / +0.053 / +0.019 | -0.026 / -0.141 | none (C3-WB: 284 live trades, -94.6R) | **parent 2-year positive -> HOLD** (T3/T2 negative) |
| GEN-261020-07 Morning RSI Surge Buy | 122 / -39.5R / -0.486 / -1.66 / -0.637 / -39.5R | 129 / -45.6R / -0.531 | 3,115 / +0.039 / -0.038 (1205) | -0.156 / +0.001 (1205) | 1205: WB1 SPY >= +0.3%, WB2 QQQ up (both fail) | **parent 2-year positive -> HOLD** (as 1205) |

- **Changes from 12-05:** last week's 3 archive-ready setups were archived by the owner on 12-06; this week 2 new ones are archive-ready (L3-WB4, MF4); GEN-261029-03 and GEN-261027-02 are now
  archive candidates by the record but held by the 2-year test; Promise grows from 9 to 22 (12-08..12-10 sessions).

## Weekly review, 2026-12-19 (gy_review_1219.csv; Graveyard lots through Fri 12-18; roster = the Graveyard as of session 12-18, 51 setups)
Graveyard-period record only (closed live lots in the Graveyard account, LR8 R after costs via mcf.costs.cost_r_lr8, identical signals once);
levels from mcf/report/winning_setups.py; day t and avg R w/o top 2 days from mcf/analytics/robust.py. Graveyard stats are reported plainly, never as
reasons to be excited. Workbench detail: gy_review_1219/ (PREREG.md pushed before scoring, commit 6bc0ed4f2d; RESULTS.md).
Rule-change context inside the window: 11-20 footrace / stop rounding, 12-02 ARENA U2 (-2R per-setup latch, 100 lots), 12-03 halt scale;
12-17 BAR-LEVELS-30-15 (reporting only: the winning_setups Rated bar is now >= 30 trades AND >= 15 sessions).
- **Contender test used.** This doc defines the Graveyard Contender as >= 20 trades, total R > 0, avg R w/o best day > 0 (the winning_setups level
  until 12-17). Since BAR-LEVELS-30-15 the code's Contender needs >= 30 trades and >= 15 sessions, under which no current Graveyard setup was ever a
  Contender. The doc's own definition is applied (it is the stricter test for archiving: 'be very sure'); both flags are in the CSV (ever_c20,
  ever_contender_3015). Five setups are Promise only through it (MF1, ST4, L3-RQa-1230, GEN-261029-08, GEN-261029-01) and are not archive candidates.
- **Counts (46 scored): Promise 24, Still learning 11, Archive candidate 11.** Also listed, not bucketed: 5 setups retired at the 12-18 Friday review
  (FRIDAY-1218 RETIRE-R3, terminal from 12-21: L3-gap-slope-fromopen-FD-WB4, MF4-h40-open-flowsell, NM-AR-AM-gapdown-capitulation-long,
  NS2-sma50break-overbought-short, CWT14-failbrk-pdl-p10-lowvol-long-WB3) and **14 incoming from session 12-21, no Graveyard record yet, not scored**:
  FRIDAY-1218 FOOTRACE-EXIT 8 (GEN-261125-04, GEN-261026-04, GEN-261020-08, MF2-open-rsimidhi-flowsell, RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230,
  RW3-gapdn-rsi5pop-flowsell-short-FD-WB4, GEN-261023-10, GEN-261019-08) and ROT-B7 6 (GEN-261028-01, CWT09-gapdn-bounce-g10-lowerhalf-short,
  ST7Q-rsi50dn-qqqbelowvwap-long-t1s1-FD, RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230, L3-gap-slope-rsi5hi-FD-WB5, NM-HL-T75-pm-long).
  ST1-ordn-long-pm-t05s1-FD left the Graveyard on 12-17 (ST1-REVIVE) and is not in the roster.
- **Promise (24)** — most bounces are one or two big days (12-08..12-10, 12-14, 12-16..12-18).

| Setup | GY n / R | avg R w/o best day | best-day share | day t | avg R w/o top 2 days | why Promise | Workbench |
|---|---|---|---|---|---|---|---|
| GEN-261022-08 | 115 / +29.2R | -0.074 | 123% | +1.51 | -0.232 | total>0 on >=10; Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (0 of 3 pass) |
| MF2-open-rsimidhi-flowsell-FD-WB3 | 22 / +21.9R | +0.882 | 68% | +0.99 | +0.143 | total>0 on >=10; last5>+3R; Contender in GY | GY 1212 teardown only (C3-WB: derivative of a losing parent with 100+ live trades) |
| GEN-261022-01 | 308 / +21.7R | -0.217 | 373% | +0.33 | -0.319 | total>0 on >=10 | already on the Workbench: WB-TOP30-1204 comeback (0 of 3 pass) |
| GEN-261027-07 | 60 / +19.0R | -0.007 | 101% | +0.82 | -0.118 | total>0 on >=10; last5>+3R; Contender in GY | GY 1212 teardown only (C3-WB: 132 live trades, -4.5R) |
| GEN-261021-02 | 43 / +15.7R | +0.042 | 94% | – | – | total>0 on >=10; last5>+3R; Contender in GY | **new**: teardown + parent 2Y only (C3-WB: 491 live trades, -71.7R); 2Y +0.101 |
| GEN-261026-02 | 66 / +15.4R | -0.313 | 165% | -0.63 | -0.504 | total>0 on >=10; last5>+3R | already on the Workbench: Workbench 11-16 (WB1-WB3) |
| RW7-gapdn-bounce-early-short-FD-WB3 | 49 / +12.8R | +0.242 | 45% | +0.81 | +0.167 | total>0 on >=10; last5>+3R; Contender in GY | GY 1212 teardown only (C3-WB) |
| GEN-261019-01 | 18 / +8.7R | +0.286 | 77% | +2.40 | +0.093 | total>0 on >=10; last5>+3R | already on the Workbench: GY 1205 (0 of 2 pass) |
| GEN-261022-06 | 61 / +8.6R | -0.297 | 217% | -0.73 | -0.325 | total>0 on >=10; last5>+3R | GY 1212 teardown only (C3-WB) |
| RW1-gapdn-bounce-flowsell-short-FD-WB3 | 20 / +7.6R | +0.251 | 50% | +0.33 | +0.087 | total>0 on >=10; last5>+3R; Contender in GY | GY 1212 teardown only (C3-WB) |
| NS5-sma50-flush-oversold-long | 12 / +6.9R | +0.462 | 73% | +1.29 | -0.229 | total>0 on >=10; last5>+3R | **new**: Workbench 1219, 2 copies (SPY not adverse; day range) -> 0 pass (both lose on 2Y) |
| GEN-261027-08 | 49 / +5.6R | -0.183 | 214% | -0.31 | -0.368 | total>0 on >=10; last5>+3R | already on the Workbench: Workbench 11-16 (WB1-WB2) |
| RW6G1-ns2-up3-vwap2sd-short-FD | 120 / +5.3R | -0.057 | 204% | +0.35 | -0.119 | total>0 on >=10; last5>+3R; Contender in GY | already on the Workbench: Workbench 11-16 (WB3 copy in Testing A) |
| GEN-261019-06 | 70 / +4.6R | -0.180 | 221% | -0.15 | -0.248 | total>0 on >=10; last5>+3R | **new**: teardown + parent 2Y only (C3-WB: 106 live trades, -4.6R); 2Y +0.114 |
| NM-ETF-late-dip-di-long-WB4 | 18 / +4.0R | +0.185 | 54% | +0.48 | -0.016 | total>0 on >=10 | GY 1212 Workbench (WB2 rule pass, fails T3/T2) |
| CWT13-vwapstretch-z075-short | 39 / +3.6R | -0.207 | 231% | +0.01 | -0.482 | total>0 on >=10; last5>+3R | **new**: Workbench 1219, 2 copies (SPY not adverse; ATR <= 4%) -> 0 pass |
| GEN-261027-06 | 165 / +2.9R | -0.386 | 1630% | -0.18 | -0.459 | total>0 on >=10; last5>+3R | GY 1212 teardown only (C3-WB) |
| GEN-261028-07 | 10 / +1.1R | -0.055 | 135% | -0.32 | -0.302 | total>0 on >=10 | already on the Workbench: WB-TOP30-1204 / WB night 1204 (WB1-WB4, 0 pass) |
| NM-RWR1-exh150-gapdn-spyup-pm-short | 13 / +0.2R | -0.085 | 633% | +0.63 | -0.200 | total>0 on >=10 | **new**: Workbench 1219, no gate met the FIT pick rule (22 configs) -> no copy; 2Y +0.133 |
| MF1-945-flowsell-vwapup | 39 / -11.1R | -0.623 | – | -0.04 | -0.827 | Contender in GY | already on the Workbench: GY 1205 (WB1 rule pass, fails T3/T2) |
| ST4-emadn-long-am-t1s05-FD | 52 / -13.1R | -0.483 | – | -1.04 | -0.548 | Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (0 of 2 pass) |
| L3-gap-slope-fromopen-FD-RQa-1230 | 60 / -13.6R | -0.381 | – | -1.34 | -0.460 | Contender in GY | GY 1212 teardown only (C3-WB) |
| GEN-261029-08 | 100 / -17.4R | -0.285 | – | -0.36 | -0.501 | Contender in GY | GY 1212 teardown only (C3-WB) |
| GEN-261029-01 | 414 / -64.3R | -0.296 | – | -0.86 | -0.514 | Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (WB1 in Testing B) |

- **Workbench 1219 (5 parents with copies + 1 without a qualifying part, 148 FIT configurations + 5 parent-only 2-year runs, 10 single-gate copies; engine
  disk extended to 12-18):** 3 copies meet the Workbench rule (GEN-261027-09-WB2 *gap >= 2.4%*, GEN-261023-05-WB2 *breadth_open > 0.70*, GEN-261023-03-WB2
  *no Monday entries*) — **0 pass the T3/T2 deploy bar**. Nothing deployed; no PR. New Promise NS5 and CWT13-vwapstretch-z075-short: 0 of 2 each (both
  lose on the 2-year leg); NM-RWR1: no gate qualified on the fit half.
- **Archive candidates (11; owner decision, one at a time; nothing archived).** 10 are HELD because the parent's 2-year backtest is positive (the
  step-3 archive condition is not met); **1 is archive-ready: GEN-261023-03 Open Oversold Below-VWAP Short.** No Compass / high-volume big-day exemption applies.

| Setup | Graveyard record (n / R / avg w/o best day / day t / w/o top 2 / last 10) | Before the Graveyard (n / R / avg w/o best day) | Parent 2-year E1 (n / avg / w/o best day) | Parent T3 / T2 (LIVE-L) | Copies tried (step 3) | Step-3 result |
|---|---|---|---|---|---|---|
| GEN-261029-03 | 267 / -57.1R / -0.260 / -3.20 / -0.269 / -57.1R | 88 / -41.8R / -0.509 | 4,493 / +0.053 / +0.019 (1212) | -0.026 / -0.141 (1212) | none (C3-WB: 355 live trades, -98.9R) | **parent 2-year positive -> HOLD** (as 1212) |
| GEN-261027-02 | 54 / -14.3R / -0.288 / -2.14 / -0.298 / -14.3R | 42 / -16.9R / -0.418 | 524 / +0.113 / +0.085 (1212) | +0.084 / +0.086 (1212) | 1212: WB1 stretch from the open, WB2 window from 13:30 (both fail CHECK) | **parent 2-year positive -> HOLD** (as 1212) |
| GEN-261023-04 | 34 / -13.8R / -0.535 / -2.59 / -0.566 / -13.8R | 71 / -25.6R / -0.378 | 601 / +0.076 / +0.055 | – | none (C3-WB: 105 live trades, -39.5R) | **parent 2-year positive -> HOLD** |
| GEN-261023-03 | 26 / -12.8R / -0.607 / -3.13 / -0.733 / -12.8R | 35 / -10.1R / -0.385 | 1,736 / -0.011 / -0.046 | -0.301 / -0.150 | WB1 rsi5 <= 11.7 fails CHECK; WB2 no Monday rule pass, fails T3/T2 (-0.311 / -0.124) | **archive-ready**: parent negative on every backtest, no copy passes |
| GEN-261019-07 | 72 / -12.5R / -0.239 / -1.83 / -0.261 / -12.5R | 48 / -9.4R / -0.441 | 1,102 / +0.042 / +0.016 | – | none (C3-WB: 120 live trades, -22.0R) | **parent 2-year positive -> HOLD** |
| GEN-261020-07 | 168 / -8.1R / -0.246 / -0.62 / -0.372 / -8.1R | 129 / -45.6R / -0.531 | 3,115 / +0.039 / -0.038 (1205) | -0.156 / +0.001 (1205) | none now (C3-WB: 297 live trades); 1205 WB1 SPY >= +0.3%, WB2 QQQ up both fail | **parent 2-year positive -> HOLD** (as 1205 / 1212) |
| GEN-261026-06 | 55 / -8.1R / -0.265 / -0.62 / -0.325 / -8.1R | 96 / -26.8R / -0.442 | 1,119 / +0.040 / +0.009 | – | none (C3-WB: 151 live trades, -34.9R) | **parent 2-year positive -> HOLD** |
| GEN-261023-05 | 47 / -8.0R / -0.484 / -1.99 / -0.480 / -8.0R | 1 / -1.1R / – | 379 / +0.038 / -0.014 | +0.096 / +0.159 | WB1 SPY >= +0.3% fails 2Y; WB2 breadth_open > 0.70 rule pass, fails T3/T2 (T3 w/o best day -0.060) | **parent 2-year positive -> HOLD** |
| GEN-261027-03 | 63 / -7.2R / -0.559 / -1.08 / -0.573 / -7.2R | 50 / -16.3R / -0.438 | 851 / +0.123 / +0.018 (1204) | – | none now (C3-WB: 113 live trades, -23.5R); 1204 copies WB1 / WB2 passed and run in Testing E / B | **parent 2-year positive -> HOLD** |
| GEN-261027-09 | 20 / -4.7R / -0.418 / -1.82 / -0.669 / -4.7R | 46 / -21.4R / -0.651 | 1,275 / +0.049 / +0.005 | -0.113 / -0.103 | WB1 breadth < 0.4 fails; WB2 gap >= 2.4% rule pass, fails T3/T2 (-0.061 / -0.043) | **parent 2-year positive -> HOLD** |
| GEN-261019-03 | 36 / -1.3R / -0.155 / -1.10 / -0.223 / -1.3R | 61 / -11.2R / -0.377 | 1,743 / +0.062 / +0.020 (1212) | -0.025 / -0.131 (1212) | 1212: WB1 breadth_open 0.4 fails; WB2 ret3_atr -0.144 rule pass, fails T3/T2 | **parent 2-year positive -> HOLD** (as 1212) |

- **Changes from 12-12:** GEN-261027-02, GEN-261029-03 and GEN-261020-07 stay HOLD (2-year positive); L3-gap-slope-fromopen-FD-WB4 and MF4-h40-open-flowsell
  (archive-ready on 12-12) were retired by RETIRE-R3 at the 12-18 Friday review; 8 new archive candidates (7 held by the 2-year test, GEN-261023-03
  archive-ready); GEN-261019-03 and GEN-261027-03 moved from Promise to archive candidate (record turned negative), both held; Promise 22 -> 24 with
  6 new (GEN-261021-02, NS5, GEN-261019-06, CWT13-vwapstretch-z075-short, GEN-261028-07, NM-RWR1; GEN-261028-07 was already on the Workbench).
  Still learning includes GEN-261029-04 (-29.2R on 57 trades, 4 sessions) and GEN-261022-04 (-12.1R on 19 trades): below the archive test's reps.
## Weekly review, 2026-12-26 (gy_review_2026-12-26.csv; Graveyard lots through Thu 12-24 — Fri 12-25 market holiday, 12-24 a half day; roster = the Graveyard as of the 12-26 trunk config, 63 setups)
Graveyard-period record only (closed live lots in the Graveyard account, LR8 R after costs via mcf.costs.cost_r_lr8, identical signals once);
levels from mcf/report/winning_setups.py; day t and avg R w/o top 2 days from mcf/analytics/robust.py. Graveyard stats are reported plainly, never as
reasons to be excited. Graveyard guests (`gy-guest`, testing setups hosted in the Graveyard account) are not Graveyard setups and are left out, as in
1212 / 1219. Workbench detail: gy_review_1226/ (PREREG.md pushed before scoring, commit 2997563118; RESULTS.md).
Rule-change context inside the window: 11-20 footrace / stop rounding, 12-02 ARENA U2 (-2R per-setup latch, 100 lots), 12-03 halt scale; 12-17
BAR-LEVELS-30-15 (reporting only). No setup / exit rule change for Graveyard setups 12-19..12-24 (ledger: GEN-WEEKLY-1220 / GEN-FILL-1221 placements,
FASTVAL-1222 research, ROT-B8 moves effective 12-28).
- **Contender test used:** this doc's definition (>= 20 trades, total R > 0, avg R w/o best day > 0), as 1219; both flags in the CSV.
- **Counts (60 scored): Promise 23, Still learning 20, Archive candidate 17.** Also listed, not scored: 3 incoming from session 12-28 (ROT-B8 Graveyard
  floor: SR-R9F-inplay-momentum-vote, GEN-261022-03, GEN-261202-03). No retirements since 12-19. 12-21 arrivals with no Graveyard trades yet:
  MF2-open-rsimidhi-flowsell, GEN-261023-10 (Still learning).
- **Promise (23)** — most bounces are one or two big days (12-08..12-10, 12-14, 12-16..12-18, 12-22, 12-23).

| Setup | GY n / R | avg R w/o best day | best-day share | day t | avg R w/o top 2 days | why Promise | Workbench |
|---|---|---|---|---|---|---|---|
| GEN-261027-06 | 196 / +31.4R | -0.107 | 149% | +0.27 | -0.386 | total>0 on >=10 | GY 1212 teardown only (C3-WB) |
| GEN-261022-08 | 131 / +29.9R | -0.057 | 120% | +0.98 | -0.179 | total>0 on >=10; Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (0 of 3 pass) |
| MF2-open-rsimidhi-flowsell-FD-WB3 | 27 / +17.4R | +0.197 | 85% | +0.12 | -0.436 | total>0 on >=10; Contender in GY | GY 1212 teardown only (C3-WB: derivative of a losing parent with 100+ live trades) |
| GEN-261022-01 | 333 / +16.9R | -0.215 | 479% | +0.28 | -0.307 | total>0 on >=10 | already on the Workbench: WB-TOP30-1204 comeback (0 of 3 pass) |
| GEN-261027-07 | 65 / +16.4R | -0.068 | 118% | +0.15 | -0.183 | total>0 on >=10; last5>+3R; Contender in GY | GY 1212 teardown only (C3-WB) |
| GEN-261021-02 | 43 / +15.7R | +0.042 | 94% | – | – | total>0 on >=10; last5>+3R; Contender in GY | GY 1219 teardown + parent 2Y only (C3-WB); 2Y +0.101 |
| GEN-261026-02 | 66 / +15.4R | -0.313 | 165% | -0.63 | -0.504 | total>0 on >=10; last5>+3R | already on the Workbench: Workbench 11-16 (WB1-WB3) |
| GEN-261019-01 | 19 / +9.4R | +0.334 | 72% | +3.54 | +0.188 | total>0 on >=10; last5>+3R | already on the Workbench: GY 1205 (0 of 2 pass) |
| GEN-261022-06 | 61 / +8.6R | -0.297 | 217% | -0.73 | -0.325 | total>0 on >=10; last5>+3R | GY 1212 teardown only (C3-WB) |
| NS5-sma50-flush-oversold-long | 16 / +8.0R | +0.367 | 63% | +1.57 | +0.105 | total>0 on >=10; last5>+3R | GY 1219 Workbench, 2 copies -> 0 pass (both lose on 2Y) |
| RW6G1-ns2-up3-vwap2sd-short-FD | 123 / +6.8R | -0.041 | 160% | +0.59 | -0.096 | total>0 on >=10; last5>+3R; Contender in GY | already on the Workbench: Workbench 11-16 (WB3 copy in Testing A) |
| NM-ETF-late-dip-di-long-WB4 | 19 / +4.3R | +0.194 | 50% | +0.69 | +0.027 | total>0 on >=10 | GY 1212 Workbench (WB2 rule pass, fails T3/T2) |
| GEN-261019-06 | 79 / +3.8R | -0.161 | 270% | -0.26 | -0.210 | total>0 on >=10; last5>+3R | GY 1219 teardown + parent 2Y only (C3-WB); 2Y +0.114 |
| GEN-261019-08 | 9 / +3.2R | -0.418 | 126% | – | – | last5>+3R | **new**: Workbench 1226, 2 copies (breadth <= 0.5; SPY < -0.1%) -> 0 pass (both fail avg R w/o best day on CHECK and 2Y); parent 2Y +0.076 |
| CWT13-vwapstretch-z075-short | 41 / +2.2R | -0.246 | 374% | -0.50 | -0.506 | total>0 on >=10; last5>+3R | GY 1219 Workbench, 2 copies -> 0 pass |
| RW7-gapdn-bounce-early-short-FD-WB3 | 85 / +1.5R | -0.065 | 379% | -0.10 | -0.141 | total>0 on >=10; Contender in GY | GY 1212 teardown only (C3-WB) |
| GEN-261028-07 | 12 / +0.0R | -0.167 | – | -0.65 | -0.388 | total>0 on >=10 | already on the Workbench: WB-TOP30-1204 / WB night 1204 (WB1-WB4, 0 pass) |
| RW1-gapdn-bounce-flowsell-short-FD-WB3 | 31 / +0.0R | -0.144 | – | -0.81 | -0.337 | total>0 on >=10; Contender in GY | GY 1212 teardown only (C3-WB) |
| L3-gap-slope-fromopen-FD-RQa-1230 | 60 / -13.6R | -0.381 | – | -1.34 | -0.460 | Contender in GY | GY 1212 teardown only (C3-WB) |
| GEN-261029-08 | 100 / -17.4R | -0.285 | – | -0.36 | -0.501 | Contender in GY | GY 1212 teardown only (C3-WB) |
| ST4-emadn-long-am-t1s05-FD | 58 / -17.5R | -0.514 | – | -1.43 | -0.571 | Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (0 of 2 pass) |
| GEN-261029-01 | 565 / -26.7R | -0.184 | – | -0.48 | -0.304 | last5>+3R; Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (WB1 in Testing B) |
| MF1-945-flowsell-vwapup | 69 / -37.8R | -0.747 | – | -0.87 | -0.857 | Contender in GY | already on the Workbench: GY 1205 (WB1 rule pass, fails T3/T2) |

- **Workbench 1226 (3 parents with copies + 4 parent-only 2-year runs, 76 FIT configurations, 6 single-gate copies; engine disk extended to 12-24 by a
  GET-only Alpaca SIP fetch):** 3 copies meet the Workbench rule (ULT-13-WB1 *breadth >= 0.5*, ULT-13-WB2 *SPY up from the open*, GEN-261022-04-WB2
  *sma20 distance >= 0.649%*) — **0 pass the T3/T2 deploy bar**. Nothing deployed; no PR. New Promise GEN-261019-08: 0 of 2 (both fail avg R w/o best day).
- **Archive candidates (17; owner decision, one at a time; nothing archived).** 13 are HELD because the parent's 2-year backtest is positive (the step-3
  archive condition is not met); **4 are archive-ready: GEN-261023-03 (as 1219), GEN-261027-08, L3-gap-slope-lowdist-FD-WB4, ULT-05-withgap-cont-short.**
  No Compass / high-volume big-day exemption applies (most trades per session: GEN-261029-03 25 with 0 days >= +10R; GEN-261020-07 18 with 1).

| Setup | Graveyard record (n / R / avg w/o best day / day t / w/o top 2 / last 10) | Before the Graveyard (n / R / avg w/o best day) | Parent 2-year E1 (n / avg / w/o best day) | Parent T3 / T2 (LIVE-L) | Copies tried (step 3) | Step-3 result |
|---|---|---|---|---|---|---|
| GEN-261023-03 | 30 / -11.1R / -0.494 / -2.22 / -0.607 / -11.1R | 35 / -10.1R / -0.385 | 1,736 / -0.011 / -0.046 (1219) | -0.301 / -0.150 (1219) | 1219: WB1 rsi5 <= 11.7 fails CHECK; WB2 no Monday rule pass, fails T3/T2 (-0.311 / -0.124) | **archive-ready** (as 1219): parent negative on every backtest, no copy passes |
| GEN-261027-08 | 77 / -16.3R / -0.449 / -1.00 / -0.579 / -16.3R | 110 / -17.1R / -0.257 | 852 / -0.013 / -0.119 | – | none now (C3-WB: 187 live trades, -33.4R); Workbench 11-16 WB1-WB2 (no pass) | **archive-ready**: parent 2-year negative, no copy allowed |
| L3-gap-slope-lowdist-FD-WB4 | 20 / -4.1R / -0.311 / -0.99 / -0.539 / -4.1R | 210 / -128.5R / -0.638 | 1,342 / -0.036 / -0.068 | – | none (C3-WB: 230 live trades, -132.5R) | **archive-ready**: parent 2-year negative, no copy allowed |
| ULT-05-withgap-cont-short | 80 / -2.1R / -0.028 / -1.27 / -0.030 / -2.1R | 235 / -28.3R / -0.186 | 3,492 / -0.056 / -0.064 | – | none (C3-WB: 315 live trades, -30.4R) | **archive-ready**: parent 2-year negative, no copy allowed |
| GEN-261019-03 | 40 / -3.2R / -0.195 / -1.33 / -0.259 / -4.4R | 61 / -11.2R / -0.377 | 1,743 / +0.062 / +0.020 (1212) | -0.025 / -0.131 (1212) | 1212: WB1 breadth_open 0.4 fails; WB2 ret3_atr -0.144 rule pass, fails T3/T2 | **parent 2-year positive -> HOLD** (as 1212 / 1219) |
| GEN-261019-07 | 85 / -14.4R / -0.221 / -1.97 / -0.236 / -14.4R | 48 / -9.4R / -0.441 | 1,102 / +0.042 / +0.016 (1219) | – | none (C3-WB: 133 live trades, -23.8R) | **parent 2-year positive -> HOLD** (as 1219) |
| GEN-261020-07 | 182 / -7.7R / -0.221 / -0.61 / -0.329 / -7.7R | 129 / -45.6R / -0.531 | 3,115 / +0.039 / -0.038 (1205) | -0.156 / +0.001 (1205) | none now (C3-WB: 311 live trades, -53.3R); 1205 WB1 SPY >= +0.3%, WB2 QQQ up both fail | **parent 2-year positive -> HOLD** (as 1205 / 1212 / 1219) |
| GEN-261022-04 | 22 / -12.8R / -0.634 / -2.83 / -0.722 / -12.8R | 52 / -21.5R / -0.469 | 700 / +0.083 / -0.041 | +0.098 / -0.211 | **1226**: WB1 no Monday fails CHECK; WB2 sma20 distance >= 0.649% rule pass, fails T3/T2 (T3 w/o best day -0.057; T2 -0.262) | **parent 2-year positive -> HOLD** |
| GEN-261023-04 | 35 / -13.7R / -0.407 / -2.11 / -0.535 / -13.7R | 71 / -25.6R / -0.378 | 601 / +0.076 / +0.055 (1219) | – | none (C3-WB: 106 live trades, -39.4R) | **parent 2-year positive -> HOLD** (as 1219) |
| GEN-261023-05 | 47 / -8.0R / -0.484 / -1.99 / -0.480 / -8.0R | 1 / -1.1R / – | 379 / +0.038 / -0.014 (1219) | +0.096 / +0.159 (1219) | 1219: WB1 SPY >= +0.3% fails 2Y; WB2 breadth_open > 0.70 rule pass, fails T3/T2 | **parent 2-year positive -> HOLD** (as 1219) |
| GEN-261026-06 | 55 / -8.1R / -0.265 / -0.62 / -0.325 / -8.1R | 96 / -26.8R / -0.442 | 1,119 / +0.040 / +0.009 (1219) | – | none (C3-WB: 151 live trades, -34.9R) | **parent 2-year positive -> HOLD** (as 1219) |
| GEN-261027-02 | 57 / -16.6R / -0.314 / -2.56 / -0.323 / -13.7R | 42 / -16.9R / -0.418 | 524 / +0.113 / +0.085 (1212) | +0.084 / +0.086 (1212) | 1212: WB1 stretch from the open, WB2 window from 13:30 (both fail CHECK) | **parent 2-year positive -> HOLD** (as 1212 / 1219) |
| GEN-261027-03 | 63 / -7.2R / -0.559 / -1.08 / -0.573 / -7.2R | 50 / -16.3R / -0.438 | 851 / +0.123 / +0.018 (1204) | – | none now (C3-WB: 113 live trades, -23.5R); 1204 copies WB1 / WB2 run in Testing E / B | **parent 2-year positive -> HOLD** (as 1219) |
| GEN-261027-09 | 23 / -6.1R / -0.421 / -2.00 / -0.623 / -6.4R | 46 / -21.4R / -0.651 | 1,275 / +0.049 / +0.005 (1219) | -0.113 / -0.103 (1219) | 1219: WB1 breadth < 0.4 fails; WB2 gap >= 2.4% rule pass, fails T3/T2 (-0.061 / -0.043) | **parent 2-year positive -> HOLD** (as 1219) |
| GEN-261029-03 | 275 / -61.4R / -0.270 / -3.64 / -0.279 / -56.7R | 88 / -41.8R / -0.509 | 4,493 / +0.053 / +0.019 (1212) | -0.026 / -0.141 (1212) | none (C3-WB: 363 live trades, -103.3R) | **parent 2-year positive -> HOLD** (as 1212 / 1219) |
| GEN-261029-04 | 61 / -27.0R / -0.511 / -1.03 / -0.674 / -27.0R | 41 / -14.1R / -0.426 | 1,351 / +0.010 / -0.027 | – | none (C3-WB: 102 live trades, -41.1R) | **parent 2-year positive -> HOLD** |
| ULT-13-st7-sharp-long | 28 / -1.7R / -0.086 / -0.04 / -0.090 / -1.7R | 71 / -9.6R / -0.155 | 2,189 / +0.008 / +0.003 | -0.056 / -0.083 | **1226**: WB1 breadth >= 0.5, WB2 SPY up from the open: both rule pass, both fail T3/T2 (-0.105 / -0.049; -0.070 / -0.091) | **parent 2-year positive (by a hair) -> HOLD** |

- **Changes from 12-19:** 6 new archive candidates (ULT-13, ULT-05, L3-gap-slope-lowdist-FD-WB4, GEN-261022-04, GEN-261029-04 reached the reps; GEN-261027-08
  fell from Promise); 3 of them archive-ready (ULT-05, L3-lowdist-WB4, GEN-261027-08), 3 held (2-year positive: ULT-13 +0.008, GEN-261022-04 +0.083,
  GEN-261029-04 +0.010). GEN-261023-03 is still archive-ready (no owner decision recorded yet). Promise 24 -> 23: GEN-261019-08 new (last 5 sessions
  > +3R on 9 trades); GEN-261027-08 -> archive candidate; NM-RWR1 -> Still learning (14 trades, -0.6R). Still learning includes GEN-261020-08 (-14.9R on
  26 trades, 2 sessions) and the RW3 / RW5 Remedy-Q and WB copies that arrived 12-21 (4 sessions each): below the archive test's reps.

## Weekly review, 2027-01-02 (gy_review_2027-01-02.csv; Graveyard lots through Thu 12-31 — Fri 01-01 market holiday; roster = the Graveyard as of the 01-02 trunk config, 62 setups)
Graveyard-period record only (closed live lots in the Graveyard account, LR8 R after costs via mcf.costs.cost_r_lr8, identical signals once);
levels from mcf/report/winning_setups.py; day t and avg R w/o top 2 days from mcf/analytics/robust.py. Graveyard stats are reported plainly, never as
reasons to be excited. Graveyard guests (`gy-guest`, 18 testing setups hosted in the Graveyard account) are not Graveyard setups and are left out, as
before. Workbench detail: gy_review_0102/ (PREREG.md pushed before scoring, commit a4bcc752e; RESULTS.md).
Rule-change context inside the window: 11-20 footrace / stop rounding, 12-02 ARENA U2 (-2R per-setup latch, 100 lots), 12-03 halt scale; 12-17
BAR-LEVELS-30-15 (reporting only). 12-28..12-31: ROT-B8 arrivals trade from 12-28; GY-MOVE-1228 (owner, from 12-29) moved CWT05-flush-m075-v3-long
and ST7-rsi50dn-long-pm-t1s1-FD in, retired MF1-945-flowsell-vwapup and intraday_momentum and archived ST4-emadn-long-am-t1s05-FD (those three are
out of the roster). No setup / exit rule change for Graveyard setups. ROT-B9 (from 01-04): no moves, so nothing is incoming.
- **Contender test used:** this doc's definition (>= 20 trades, total R > 0, avg R w/o best day > 0), as 1219 / 1226; both flags in the CSV.
- **Counts (62 scored): Promise 23, Still learning 19, Archive candidate 20.** CWT05-flush-m075-v3-long has no Graveyard trades yet (Still learning).
- **Not duplicated here:** the overdue weekly Friday review (FRIDAY-DATE / WK-01 card; GY-LIFE archive of GEN-261029-03; 7 RETIRE-R3 candidates) is
  with the owner on the Decision Desk. This review neither repeats nor pre-empts it; nothing below is archived or retired by this review.
- **Promise (23)** — most bounces are one or two big days (12-08..12-10, 12-14, 12-16..12-18, 12-22, 12-23).

| Setup | GY n / R | avg R w/o best day | best-day share | day t | avg R w/o top 2 days | why Promise | Workbench |
|---|---|---|---|---|---|---|---|
| GEN-261022-08 | 131 / +29.9R | -0.057 | 120% | +0.98 | -0.179 | total>0 on >=10; Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (0 of 3 pass) |
| GEN-261026-02 | 77 / +18.0R | -0.174 | 142% | -0.48 | -0.312 | total>0 on >=10 | already on the Workbench: Workbench 11-16 (WB1-WB3) |
| GEN-261027-07 | 72 / +17.3R | -0.040 | 111% | +0.15 | -0.125 | total>0 on >=10; Contender in GY | GY 1212 teardown only (C3-WB) |
| GEN-261022-01 | 381 / +15.9R | -0.188 | 510% | +0.17 | -0.251 | total>0 on >=10 | already on the Workbench: WB-TOP30-1204 comeback (0 of 3 pass) |
| GEN-261021-02 | 43 / +15.7R | +0.042 | 94% | – | – | total>0 on >=10; last5>+3R; Contender in GY | GY 1219 teardown + parent 2Y only (C3-WB); 2Y +0.101 |
| GEN-261027-06 | 274 / +13.6R | -0.149 | 345% | -0.15 | -0.322 | total>0 on >=10; last5>+3R | GY 1212 teardown only (C3-WB) |
| MF2-open-rsimidhi-flowsell-FD-WB3 | 38 / +10.1R | -0.198 | 147% | -0.28 | -0.561 | total>0 on >=10; Contender in GY | GY 1212 teardown only (C3-WB: derivative of a losing parent with 100+ live trades) |
| GEN-261022-06 | 69 / +9.7R | -0.214 | 192% | -0.49 | -0.271 | total>0 on >=10 | GY 1212 teardown only (C3-WB) |
| GEN-261019-01 | 19 / +9.4R | +0.334 | 72% | +3.54 | +0.188 | total>0 on >=10; last5>+3R | already on the Workbench: GY 1205 (0 of 2 pass) |
| GEN-261019-08 | 15 / +4.7R | +0.087 | 85% | +0.79 | -0.069 | total>0 on >=10; last5>+3R | GY 1226 Workbench, 2 copies (breadth <= 0.5; SPY < -0.1%) -> 0 pass; parent 2Y +0.076 |
| GEN-261019-06 | 79 / +3.8R | -0.161 | 270% | -0.26 | -0.210 | total>0 on >=10; last5>+3R | GY 1219 teardown + parent 2Y only (C3-WB); 2Y +0.114 |
| NM-ETF-late-dip-di-long-WB4 | 23 / +2.7R | +0.039 | 78% | +0.25 | -0.124 | total>0 on >=10; Contender in GY | GY 1212 Workbench (WB2 rule pass, fails T3/T2) |
| CWT13-vwapstretch-z075-short | 41 / +2.2R | -0.246 | 374% | -0.50 | -0.506 | total>0 on >=10; last5>+3R | GY 1219 Workbench, 2 copies -> 0 pass |
| NS5-sma50-flush-oversold-long | 31 / +1.6R | -0.152 | 324% | -0.26 | -0.276 | total>0 on >=10 | GY 1219 Workbench, 2 copies -> 0 pass (both lose on 2Y) |
| RW6G1-ns2-up3-vwap2sd-short-FD | 133 / +1.1R | -0.089 | 1010% | +0.29 | -0.148 | total>0 on >=10; Contender in GY | already on the Workbench: Workbench 11-16 (WB3 copy in Testing A) |
| RW1-gapdn-bounce-flowsell-short-FD-WB3 | 39 / +0.9R | -0.085 | 416% | -0.40 | -0.210 | total>0 on >=10; Contender in GY | GY 1212 teardown only (C3-WB) |
| RW7-gapdn-bounce-early-short-FD-WB3 | 105 / -0.3R | -0.072 | – | -0.51 | -0.128 | Contender in GY | GY 1212 teardown only (C3-WB) |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230 | 32 / -4.3R | -0.244 | – | +0.81 | -0.287 | last5>+3R | **new**: teardown + parent 2Y only (C3-WB: 103 live trades, -14.5R); 2Y -0.058 (w/o best day -0.066, 1,951 trades) |
| GEN-261027-09 | 24 / -4.8R | -0.338 | – | -1.26 | -0.506 | last5>+3R | already on the Workbench: GY 1219 (WB1 breadth < 0.4 fails; WB2 gap >= 2.4% rule pass, fails T3/T2 -0.061 / -0.043); parent 2Y +0.049 |
| GEN-261020-07 | 185 / -6.9R | -0.211 | – | -0.47 | -0.316 | last5>+3R | already on the Workbench: GY 1205 (WB1 SPY >= +0.3%, WB2 QQQ up: both fail); no copies now (C3-WB: 314 live trades, -52.5R); parent 2Y +0.039 |
| L3-gap-slope-fromopen-FD-RQa-1230 | 67 / -12.6R | -0.318 | – | -1.26 | -0.383 | Contender in GY | GY 1212 teardown only (C3-WB) |
| GEN-261029-08 | 100 / -17.4R | -0.285 | – | -0.36 | -0.501 | Contender in GY | GY 1212 teardown only (C3-WB) |
| GEN-261029-01 | 565 / -26.7R | -0.184 | – | -0.48 | -0.304 | last5>+3R; Contender in GY | already on the Workbench: WB-TOP30-1204 comeback (WB1 in Testing B) |

- **Workbench 0102 (1 parent with copies + 5 parent-only 2-year runs, 22 FIT configurations, 2 single-gate copies; engine disk extended to 12-31 by a
  GET-only Alpaca SIP fetch):** **0 copies meet the Workbench rule** (ULT-07-WB1 *window from 14:30* CHECK -0.186 vs -0.094; ULT-07-WB2 *daily ATR <= 4%*
  CHECK -0.141 vs -0.094), so nothing went to the T3/T2 deploy bar. Nothing deployed; no PR. New Promise RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230
  (last 5 sessions +3.2R on a -4.3R record): no copies (C3-WB: 103 live trades, -14.5R); parent 2Y -0.058; teardown: loses on SPY-up days (50 trades
  -20.7R), about +6R on flat / down days.
- **Archive candidates (20; owner decision, one at a time; nothing archived).** 12 are HELD because the parent's 2-year backtest is positive (the step-3
  archive condition is not met); **8 are archive-ready: 4 as 1226 (GEN-261023-03, GEN-261027-08, L3-gap-slope-lowdist-FD-WB4, ULT-05-withgap-cont-short)
  and 4 new (ULT-07-pm-volatile-dip-long, CWT13-vwapstretch-z075-long, RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230, RW3-gapdn-rsi5pop-flowsell-short-FD-WB4).**
  No Compass / high-volume big-day exemption applies (most trades per session: GEN-261029-03 23 with 0 days >= +10R; GEN-261020-08 16 with 0).

| Setup | Graveyard record (n / R / avg w/o best day / day t / w/o top 2 / last 10) | Before the Graveyard (n / R / avg w/o best day) | Parent 2-year E1 (n / avg / w/o best day) | Parent T3 / T2 (LIVE-L) | Copies tried (step 3) | Step-3 result |
|---|---|---|---|---|---|---|
| CWT13-vwapstretch-z075-long | 20 / -4.8R / -0.569 / -2.07 / -0.803 / -3.8R | 82 / -38.5R / -0.527 | 1,502 / -0.029 / -0.036 | – | none (C3-WB: 102 live trades, -43.3R) | **archive-ready**: parent 2-year negative, no copy allowed |
| ULT-07-pm-volatile-dip-long | 27 / -7.9R / -0.305 / -3.88 / -0.299 / -7.9R | 50 / -9.4R / -0.207 | 1,846 / -0.088 / -0.098 | – | **0102**: WB1 window from 14:30 (CHECK -0.186 vs -0.094), WB2 daily ATR <= 4% (CHECK -0.141 vs -0.094): both fail CHECK | **archive-ready**: parent negative on CHECK and 2-year, no copy passes |
| RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230 | 50 / -9.7R / -0.226 / -1.00 / -0.264 / -9.7R | 89 / -21.2R / -0.337 | 2,539 / -0.052 / -0.058 | – | none (C3-WB: 139 live trades, -30.9R) | **archive-ready**: parent 2-year negative, no copy allowed |
| RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | 76 / -19.0R / -0.268 / -2.56 / -0.327 / -19.0R | 135 / -14.3R / -0.133 | 3,035 / -0.039 / -0.047 | – | none (C3-WB: 211 live trades, -33.3R) | **archive-ready**: parent 2-year negative, no copy allowed |
| ULT-05-withgap-cont-short | 86 / -1.8R / -0.025 / -1.01 / -0.027 / -1.8R | 235 / -28.3R / -0.186 | 3,492 / -0.056 / -0.064 (1226) | – | none (C3-WB: 321 live trades, -30.1R) | **archive-ready** (as 1226): parent 2-year negative, no copy allowed |
| L3-gap-slope-lowdist-FD-WB4 | 22 / -3.3R / -0.239 / -0.80 / -0.412 / -3.5R | 210 / -128.5R / -0.638 | 1,342 / -0.036 / -0.068 (1226) | – | none (C3-WB: 232 live trades, -131.7R) | **archive-ready** (as 1226): parent 2-year negative, no copy allowed |
| GEN-261023-03 | 30 / -11.1R / -0.494 / -2.22 / -0.607 / -11.1R | 35 / -10.1R / -0.385 | 1,736 / -0.011 / -0.046 (1219) | -0.301 / -0.150 (1219) | 1219: WB1 rsi5 <= 11.7 fails CHECK; WB2 no Monday rule pass, fails T3/T2 (-0.311 / -0.124) | **archive-ready** (as 1226): parent negative on every backtest, no copy passes |
| GEN-261027-08 | 87 / -23.6R / -0.487 / -1.35 / -0.602 / -23.6R | 110 / -17.1R / -0.257 | 852 / -0.013 / -0.119 (1226) | – | none now (C3-WB: 197 live trades, -40.6R); Workbench 11-16 WB1-WB2 (no pass) | **archive-ready** (as 1226): parent 2-year negative, no copy allowed |
| GEN-261020-08 | 78 / -70.8R / -0.984 / -2.19 / -1.056 / -70.8R | 31 / -10.9R / -0.371 | 125 / +0.378 / +0.151 | – | none (C3-WB: 109 live trades, -81.7R) | **parent 2-year positive -> HOLD** |
| GEN-261019-03 | 45 / -1.6R / -0.127 / -1.03 / -0.186 / -2.1R | 61 / -11.2R / -0.377 | 1,743 / +0.062 / +0.020 (1212) | -0.025 / -0.131 (1212) | 1212: WB1 breadth_open 0.4 fails; WB2 ret3_atr -0.144 rule pass, fails T3/T2 | **parent 2-year positive -> HOLD** (as 1226) |
| ULT-13-st7-sharp-long | 40 / -2.5R / -0.080 / -0.32 / -0.087 / -2.4R | 71 / -9.6R / -0.155 | 2,189 / +0.008 / +0.003 (1226) | -0.056 / -0.083 (1226) | 1226: WB1 breadth >= 0.5, WB2 SPY up from the open: both rule pass, both fail T3/T2 (-0.105 / -0.049; -0.070 / -0.091) | **parent 2-year positive (by a hair) -> HOLD** (as 1226) |
| GEN-261026-06 | 69 / -3.4R / -0.128 / -0.05 / -0.230 / -3.4R | 96 / -26.8R / -0.442 | 1,119 / +0.040 / +0.009 (1219) | – | none (C3-WB: 165 live trades, -30.3R) | **parent 2-year positive -> HOLD** (as 1226) |
| GEN-261027-03 | 63 / -7.2R / -0.559 / -1.08 / -0.573 / -7.2R | 50 / -16.3R / -0.438 | 851 / +0.123 / +0.018 (1204) | – | none now (C3-WB: 113 live trades, -23.5R); 1204 copies WB1 / WB2 run in Testing E / B | **parent 2-year positive -> HOLD** (as 1226) |
| GEN-261023-05 | 47 / -8.0R / -0.484 / -1.99 / -0.480 / -8.0R | 1 / -1.1R / – | 379 / +0.038 / -0.014 (1219) | +0.096 / +0.159 (1219) | 1219: WB1 SPY >= +0.3% fails 2Y; WB2 breadth_open > 0.70 rule pass, fails T3/T2 | **parent 2-year positive -> HOLD** (as 1226) |
| GEN-261022-04 | 26 / -9.2R / -0.523 / -1.46 / -0.581 / -8.2R | 52 / -21.5R / -0.469 | 700 / +0.083 / -0.041 (1226) | +0.098 / -0.211 (1226) | 1226: WB1 no Monday fails CHECK; WB2 sma20 distance >= 0.649% rule pass, fails T3/T2 (T3 w/o best day -0.057; T2 -0.262) | **parent 2-year positive -> HOLD** (as 1226) |
| GEN-261019-07 | 85 / -14.4R / -0.221 / -1.97 / -0.236 / -14.4R | 48 / -9.4R / -0.441 | 1,102 / +0.042 / +0.016 (1219) | – | none (C3-WB: 133 live trades, -23.8R) | **parent 2-year positive -> HOLD** (as 1226) |
| GEN-261023-04 | 44 / -18.9R / -0.443 / -2.67 / -0.546 / -18.9R | 71 / -25.6R / -0.378 | 601 / +0.076 / +0.055 (1219) | – | none (C3-WB: 115 live trades, -44.6R) | **parent 2-year positive -> HOLD** (as 1226) |
| GEN-261027-02 | 62 / -19.2R / -0.331 / -2.94 / -0.340 / -12.4R | 42 / -16.9R / -0.418 | 524 / +0.113 / +0.085 (1212) | +0.084 / +0.086 (1212) | 1212: WB1 stretch from the open, WB2 window from 13:30 (both fail CHECK) | **parent 2-year positive -> HOLD** (as 1226) |
| GEN-261029-04 | 61 / -27.0R / -0.511 / -1.03 / -0.674 / -27.0R | 41 / -14.1R / -0.426 | 1,351 / +0.010 / -0.027 (1226) | – | none (C3-WB: 102 live trades, -41.1R) | **parent 2-year positive -> HOLD** (as 1226) |
| GEN-261029-03 | 280 / -65.4R / -0.281 / -3.87 / -0.290 / -53.0R | 88 / -41.8R / -0.509 | 4,493 / +0.053 / +0.019 (1212) | -0.026 / -0.141 (1212) | none (C3-WB: 368 live trades, -107.2R) | **parent 2-year positive -> HOLD** (as 1226) |

- **GEN-261020-08 (HOLD, with a caveat).** Worst Graveyard record of the period: -70.8R on 78 trades in 5 sessions (worst day -36.7R on 12-30). Its
  2-year leg is positive (+0.378, w/o best day +0.151) but on only 125 trades: the E1 lab universe holds few of the broad-index ETFs it buys live
  (E1 CHECK 23 trades vs 90 live). Diagnosis: same-minute bursts on low-volatility index ETFs with a 0.5R stop that costs about -1.5R per stop after
  costs (50 stops -73.7R). Held by the rule as written; the 2-year number is thin evidence for it.
- **Changes from 12-26:** 5 new archive candidates reached the reps (ULT-07, CWT13-vwapstretch-z075-long, RW3-...-RQa-1230, RW3-...-WB4, GEN-261020-08):
  4 archive-ready, 1 held. GEN-261027-09 and GEN-261020-07 moved from archive candidate to Promise (last 5 sessions > +3R; both already on the
  Workbench, 1219 / 1205). Promise stays 23: + RW5-...-RQa-1230 (new), GEN-261027-09, GEN-261020-07; - ST4 (archived) and MF1 (retired) by GY-MOVE-1228,
  GEN-261028-07 -> Still learning (16 trades, -1.0R). The 4 setups archive-ready on 12-26 are still archive-ready (no owner decision recorded).
  Still learning includes GEN-261026-05 (-4.1R on 21 trades, 4 sessions) and L3-gap-slope-rsi5hi-FD-WB5 (-2.8R on 14 trades): below the archive test's reps.
Educational only — not financial advice.
