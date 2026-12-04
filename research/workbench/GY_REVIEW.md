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
