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
