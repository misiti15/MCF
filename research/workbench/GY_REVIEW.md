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
