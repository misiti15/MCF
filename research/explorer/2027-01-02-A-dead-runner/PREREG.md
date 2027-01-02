Educational only — not financial advice

# A25 PREREG — orders behind a dead runner (Explorer-A, run 2027-01-02-01)

Written before any scoring. Seen so far: A6's NOTES / PROPOSALS (45-a-day watchdog cap, "about 860 min per account"), the watchdog and
hand-over code, A23's DATA_MAP, and one 3-row list of watchdog runs on 12-30 (times only). No exposure or counterfactual number has been computed.

## Question
When no watchdog check is due to arrive, how much Live open risk sits there, what do the broker-side bracket legs (stop / target, DAY orders)
cover on their own, and what would a runner death in those minutes have looked like? Exposure audit only: no cap, config or code change.

## Data (all read-only)
- Live journals and polls of the 10 accounts (`mcf-data*` branches, `journal.db` run_id 1, `polls/<date>/`), sessions **2026-12-02..2026-12-31**
  (ARENA rulebook; 21 sessions, 12-24 a half day). The 9 testing accounts are ONE pool; the Graveyard is reported separately.
- GitHub run and job records of `watchdog.yml` and `trade.yml` for the same days (REST, GET).
- 1-minute SIP bars (Alpaca, GET, raw) for every symbol-day with a Live lot, plus the next session's first 30 minutes. Pulled outside 09:25-16:05 ET.
- Costs: LR8 (`mcf.costs`) on every R. 1R = 0.125% of equity; account R shown next to trade R.
- Locked block 2024-11-01..2025-02-28 is not touched (nothing here is near it).

## Definitions
- **Check**: a `watch (<account>)` job of watchdog.yml whose "Watchdog" step ran and succeeded; its time = that step's start.
- **Exposed minute**: a minute m in 09:35..flatten time with >= 1 Live lot open in that account (journal entry_time <= m < exit_time; polls `mtm.pos` as cross-check).
- **Time to rescue D(m)**: if the runner's last status write is at m, the first check at or after m + 15 min (`watchdog_dead_min`), minus m.
  Design value <= 25 min. No such check before close + 5 min = **no rescue**.
- **Unchecked minute** (primary): exposed minute with D(m) > 25 min or no rescue. A6's own count ("minutes after the last check of the day")
  is reproduced first for 12-01..12-23 and shown beside it.
- **Open risk at m**: lots open, gross notional ($ and % of equity), loss-to-stop in R on the journal (signal) stop from the last 1-min close, unrealised R.

## Dead-runner scenarios (engine label: "dead-runner what-if on Live lots, 1-min SIP bars"; not a simulator of entries)
Death grid: every 5th minute 09:35..15:55 (12:55 on the half day) per account-session that has an exposed minute there. Lots open at m are followed; entries after m are ignored (no claim about them).
- **S0 actual**: the lot's journal R, LR8.
- **S1 broker only**: after m the lot leaves only by its stop leg (journal stop; fill = worse of stop and bar open, + LR8 stop cost) or its target leg
  (only when traded THROUGH by max(2c, 0.03%)); legs are DAY orders, so a lot alive at the close is carried unprotected and marked at the next session's
  09:30 open (sensitivity: next-day 09:35 close; worst price of the first 30 min).
- **S2 watchdog as designed**: as S1 until m + 25 min, then market flatten at the next bar's open, LR8 costs.
- **S3 watchdog as it ran**: as S1 until the actual first check at or after m + 15 min (+1 bar), flatten there; no rescue = S1.
- Differences are per account-death (sum over that account's open lots): S1 − S0, S3 − S0, S3 − S2, S1 − S2, in trade R and account R.
  Reported: n, mean, median, 5th percentile, worst, share with overnight carry, carried notional % of equity, by time of day and by checked / unchecked.
  These are what-if exposures conditional on a death; they are never stated as "the gap cost us R" (rule 26: raw what-if sums).
- Stop basis caveat: the journal stop is the signal stop; breakeven / trail moves made before m are not in the journal. Sensitivity for Testing H only,
  where the broker order history (leg stop prices at m) is readable with the env key.
- **Realised deaths**: poll gaps > 15 min inside 09:35..flatten with lots open at the last poll, and trade jobs that ended early; what then happened
  (hand-over, guard restart, watchdog action, `health.outage_actions`). Gives deaths per account-session with a 95% interval. Expected cost = rate x mean difference, report only.

## Verdict rule (fixed now)
Pool = 9 testing accounts, all death-grid points with exposure.
- **INFRA** if watchdog job records, polls or bars are missing for more than 20% of account-sessions, so the numbers cannot be made.
- **PASS** ("the unchecked minutes are a real hole") if BOTH: (a) >= 10% of exposed death points are unchecked (D > 25 min or no rescue) under S3, AND
  (b) among all exposed death points the 5th percentile of S3 − S2 is worse than −2.0 account R, OR any S3 path carries > 10% of equity overnight unprotected.
- **FAIL** ("the broker legs cover it") if the 5th percentile of S1 − S2 is better than −1.0 account R AND no S1 path carries > 10% of equity overnight.
- **PROMISING** otherwise (a hole that is real in one dimension only), saying which.
A verdict says how large the exposure is. It is not a recommendation to change the cap; proposals go to PROPOSALS.md for the owner.

## Configurations (counted)
4 scenarios x 1 death grid x 1 stop basis = 4 planned. Planned sensitivities: overnight mark (3), Testing H broker-stop basis (1), A6-definition coverage (1).
Anything else is marked [added] in NOTES.md with its count.

## Process
Critic reviews this file (AMENDMENTS.md) before scoring. Then 3 data builders, 4 independent analyses, 4 independent re-derivations, 2 skeptics.
Agents never place, cancel or modify orders, never dispatch workflows, never commit or push, never print keys.
