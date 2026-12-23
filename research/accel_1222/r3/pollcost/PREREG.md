# POLLCOST — pre-registration (written 2026-12-23 before any slope or timing is scored)

Educational only — not financial advice. Research only: no runner, repo, config or Alpaca writes. Code under study:
code branch `claude/intraday-trading-system-witis4` at a30fd344327ec636f9a9baecb0faf79dcd7a9b49 (2026-12-23 01:53 UTC),
copied read-only into scratch. Live journals / data branches read-only. Locked block never read.

## Question
How many CPU seconds does one more live setup add to a live poll, and so how many setups fit on one runner?
Every throughput projection so far rests on ~1.1 s / setup / poll from a 6-point fit (corr 0.43).

## M1 — poll-log measurement (Live runner, data branches, all accounts x all sessions with poll logs)
**Per-poll duration, exact from the loop code** (runner.run): each iteration takes `now` from the broker clock, runs the
poll, then sleeps `max(1, 63 - now.second)`. The poll log's `t` IS that `now`. So the busy time of poll k-1 is
`D[k-1] = t[k] - floor_minute(t[k-1]) - 63 s` (1-s resolution; includes step, sync/position checks, status write every
2 min, and the next broker-clock call). Fetch wall time = `ms[k-1]`. **Compute time C = D - ms/1000.**
Kept: consecutive records of one log day, both 09:35:00-15:50:00, 0 <= D <= 600 s. Dropped otherwise (counted).
Sanity check (not a gate): D's EMA vs the one `live_avg_ms` snapshot r1 recorded.

**Decision poll** = the poll whose last completed minute `lm` has minute % 5 == 4 (it completes a 5-minute lab bucket),
i.e. lab setups evaluate there. Non-decision = all others.

**Setups per account-day**: seated (enabled) setups from truth/seats.csv joined to the frozen setups/<date>.json type
(`lab` vs other). Shadow-only setups (Testing A fast lane) per day from the run-3 `shadow_session` rows, separate column.

**Primary model (pre-registered):** account-day means of C, separately for decision and non-decision polls:
`C_ad = b * N_ad + c * Wk_ad + account FE + date FE + e`, N = seated setups (all types), Wk = watchlist size / 1000.
Two-way fixed effects (slope identified from rotation-driven changes in N within an account), weighted by polls,
95% CI by date-cluster bootstrap (2,000 draws, seed 20261223). Secondary: lab and non-lab counts as separate slopes;
statsmodels MixedLM with random intercepts for account and date (variance components) as a robustness check.
**Hold-out:** fit on design dates < 2026-12-08; held-out dates 2026-12-08..2026-12-21 scored once:
(a) slope re-estimated on held-out alone, same sign and CI overlap; (b) predict held-out account-day means with the
design coefficients + design account FE + mean date effect; MAE vs an account-mean-only baseline.
Firm (M1) only if the held-out slope CI excludes 0 and agrees in sign with design.

## M2 — profile of the real code path (Session replay engine, mcf/replay/harness.py, exact=True = live path, no fast path)
Recorded store-bars session packs (1-minute SIP, full live universe) from the bars-2026-12 release (<= ~170 MB in total;
deleted at the end). Priors via the harness's own build_priors_for from the local packs (lookback packs that are not
downloaded are simply missing: profiles are approximate; identical for both arms, so fine for cost and identity, NOT a
fidelity claim). Window: polls 09:30 -> 10:45 ET (75 polls; setups' windows mostly open from 09:50).
N = 20 / 40 / 60 / 80 setups: a fixed seeded (sha256) order over the enabled setups of the account-days of the dev day
(all accounts pooled, Graveyard included as a source of setup definitions), first N taken. Per poll: wall and process CPU
time of runner.step, split by the cProfile/hook timers into: fetch (replay feed), contexts build, per-setup
eligible()/signals() loop, enter/realism/quote, manage, logging. Marginal cost = OLS slope of per-poll CPU on N
(decision and non-decision polls separately). Dev day 2026-12-11. Machine-speed calibration: replay at the account's own
N vs the live C of that account-day (ratio stated).

## Step 2 — exact-identity speedups (prototype, scratch only)
Chosen only AFTER profiling on the dev day (named in NOTES.md before the held-out run). **Pass bar:** on held-out days
2026-12-17 and 2026-12-18 (never used in development), the signal stream of the session replay is identical between old
and new code: every journaled signal row (setup, symbol, decision minute/bar_time, side, entry type, entry price, stop,
target, status, reason) and every trade row, compared as sorted tuples with exact float equality; 0 differences required.
Timing: >= 3 interleaved reps per arm (order alternated), process CPU per poll; report median and range.
If recorded inputs cannot reproduce a live poll exactly (fetch latency, real quotes, late bars), the claim is limited to
the replayed components (contexts + setup loop), stated as such.

## Deliverables / labels
s/setup/poll with CI (Live poll logs), before/after (Session replay), seat ceiling per runner at the 60 s cadence and
under the 200 s decision-poll deadline, reps arrivals/week only as a labelled PROJECTION (0.110 per seat-week).
Every configuration tried is counted in results.json. OOMs logged in NOTES.md.
