Educational only — not financial advice

# A7 seat-use audit — pre-registration (Explorer-A, 2026-12-24, written before any scoring)

**Question.** Since ARENA (12-02), how many testing seats sat empty, why, and how much *fresh* live information per week
would filling them have added? Does the bottleneck sit in room (slots), rules (the seat audit), or supply (no candidate)?

**Not a repeat.** A1 (2026-12-23-A-live-info-yield) asked where to put setups that already have a seat: closed, FAIL.
accel_1222 listed SUPPLYFUNNEL and SEATCEIL as not run. This study covers empty seats only.

**Already seen before writing this:** enabled counts per account-day; total trades and active setup-days per day; signal
totals by skip reason over the whole window; the nightly SEATFILL notes; no bench anywhere in 12-02..12-24.
Not seen: any rate for new arrivals, any audit forecast, any before / after fill comparison, any December poll timing.

## Data and definitions
- **Live** only (paper, run 1, LR8 costs), 12-02..12-24 (17 sessions; 12-24 is a half day: always show with and without).
  Built by build.py (same code as A1; rebuilt rows match A1 on all 9,796 shared rows).
- Testing A-H = primary (H), testing (G), testing2 (A), explore1 (B), livelab (C), testingd, testinge, testingf. Setup Generator is
  shown separately (no 25 cap). Graveyard excluded.
- **Seat** = a setup enabled in the frozen setups/<date>.json and not benched. **Cap** = 25 per account A-H from session 12-07
  (SEATS-25). The owner chose on 12-22 to HOLD at 25: this study never argues for 30.
- **Seat window** 12-07..12-24. Fit = 12-07..12-16 (8 sessions). Hold-out = 12-17..12-24 (6 sessions), scored once. It is
  time-ordered, not fully unseen (see above).
- **Resource skip** = lot cap, opposite side held, twin, max positions, slots, buying power, halt. Not counted: -2R stop, burst
  brake, cost / spread / borrow, "missed: triggered" (same as the nightly audit).
- **Audit rule** (owner): PASS if the last 5 sessions' resource skips <= 1% of signals, no setup loses > 5% of its signals
  (from 12-22 only setups with >= 10 signals), and no early halt. Free seats exist only in a passing account.
- **Active day** = a setup-day with >= 1 trade. **Fresh active day (strict)** = >= 1 trade in a symbol + side no other testing
  setup traded that day. **Fresh (loose)** = no other testing setup entered that symbol + side in the prior 10 minutes.
- **Arrival** = a setup's first enabled day in Testing A-H on or after 12-07 that is new to the whole arena (not a move from
  another live account; moves are reported separately).

## Tests
| # | Test | Bar |
|---|---|---|
| T1 | Seat ledger: empty seat-days, split by the audit in force (pass / fail / reserved or borderline); peak concurrent lots vs 400 slots; buying-power use where recorded | description |
| T2a | Does an audit FAIL predict trouble? For every account-night with 5 later sessions (or all that exist, >= 3): next resource-skip share > 1%, FAIL vs PASS | the audit "works" if FAIL accounts exceed 1% at least twice as often as PASS and the day-clustered 95% range excludes equal |
| T2b | Did real fills hurt neighbours? Every net addition of >= 3 setups to an account: incumbents' resource-skip share and active-day rate, 3-5 sessions before vs after, minus the same change in unfilled accounts | "fills are safe" if the upper 95% limit on extra skips is <= +0.5 points |
| T3 | Supply: per night, seats free under the audit vs candidates that were eligible under the admission rules then. Which bound: supply, audit, or batch cadence? | description, each empty seat-day given ONE cause |
| T4 | **Primary.** Fresh active days per week (strict) that filling the empty seats would add on the hold-out, using the arrival rate learned on fit arrivals only. Two cases: (i) seats the audit left free; (ii) every seat up to 25 | (i): **PASS** >= +10% over actual with 95% lower limit > 0; **PROMISING** +5% to +10%, or >= +10% with a range crossing 0; else **FAIL** |
| T5 | Can the runners carry it? Decision-poll compute time against the 200 s deadline, by seat count, A-H, 12-07..12-24 | carry = projected share of late decision polls at 25 seats <= 1% |

Also reported, no bar: what arrivals have made so far (avg R, w/o best day, best-day share, day t), because information that is
mostly bad verdicts still costs paper R; and arrivals per week that reach 15 active days AND 30 trades.

**Statistics.** Sessions are the cluster (bootstrap by session, 2,000 draws, seed 20261224); arrivals are resampled as a second
cluster in T4. Few clusters: say so, print ranges.
**Configurations planned: 14** (T1 1, T2a 1, T2b 2, T3 1, T4 2 cases x 2 fresh definitions + raw 2 = 6, T5 1, half-day exclusion 2).
Every extra cut is counted and marked exploratory.
**Skeptic.** Each scored track gets an independent re-computation with its own code; then one overall skeptic before any conclusion.
**Guardrails.** No trade cap, latch, cross-setup cap or early kill is studied. Blocked-signal R is never summed raw (rule 26).
Trades are not reps; active days are. Results go to PROPOSALS.md only; nothing in config, seats or rules changes.
