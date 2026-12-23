# TIMEMACHINE (fastval round 3) — pre-registration

*Educational only — not financial advice. Research only: no orders, no config / setup / exit changes, no PRs, nothing
written in /home/user/MCF (a detached sparse worktree of the code branch at decafa46d4 lives in `wt/`, removed at the
end). Data branches and releases are read only (local `git ls-tree/show`, GitHub REST GET, public release assets,
Alpaca market-data GET). The locked block 2024-11-01..2025-02-28 is never read (store.check_dates refuses it; nothing
here reaches before 2026-09). Written 2026-12-22 BEFORE any early-window score against live was computed.*

## Question
Can the exact inputs live had each session be recovered from git history + the bar releases ("input capsule"),
so the frozen fast stack can be run faithfully on sessions BEFORE 11-17 (the only 23 sessions used so far)?

## Target window
- Primary: 2026-10-22 .. 2026-11-16 (19 sessions: every session with a live poll log; the 11-02..11-16 part overlaps
  the livecal replay window). Scored as one cross-time block and by era (E1 10-22..10-30, E2 11-02..11-16).
- Secondary (reported separately, partial capsule — no poll log): 10-06 .. 10-21, only if time allows.
- Accounts: every account where the setup was enabled in the frozen setups snapshot of that session (setups/<d>.json).

## Capsule (faithful inputs; "C1")
| input | source |
|---|---|
| 1-minute bars of the session | release bars-YYYY-MM asset 1min-<d>.parquet (published nightly) |
| daily bars for priors | release asset 1day-<d>.parquet (the session's own nightly daily pack) |
| 5-minute profile history (24 calendar days) | release 1min packs of the prior sessions (bars2y packs before 10-06: lab universe only = partial) |
| priors | mcf.data.priors.build_priors (live code, unchanged) via store.build_priors_for(tag="live") on the above |
| universe + shortable / ETB flags | universe.csv as committed on the account's data branch before 09:30 ET that day (GitHub commits API, full history) |
| earnings blackout | earnings/<d>.json on the data branch |
| setups / exits / shorts / live as traded | setups/<d>.json on the data branch |
| account limits / risk / costs (rule era) | config/default.yaml + account yaml at the code commit before 09:30 ET (local history; GitHub API before 10-27) |
| poll clock, fetch ms, late bars | polls/<d>/ on the data branch |
| recorded quotes | quotes/<d>/ (from 11-18 only; earlier = modelled spreads, as in the known-good runs' fallback) |
| borrow | mcf-data-borrow borrow/<d>.csv.gz (from 11-04) + r1 etb_dated.csv |

## Frozen stack (no refit of anything)
- Stage 1: FASTSIG v1.1 lone run (r2/fastsig fs_lib.run_one, book=True = O2 frozen live book of the other setups),
  livecal params_v2 (polls, late bars, recorded quotes, fill weight, shortable flags of the day).
- T2g: entry time := the runner's decision time (signal ts, on the live poll clock) + 54.9 s (POLLTAPE LAG_G).
- E3r: drop a short when the latest borrow snapshot on/before the day says not shortable or not ETB, or r1
  etb_dated lists (day, symbol); re-admit FASTSIG what-ifs skipped only for not-shortable/ETB when a snapshot says ETB.
- Pricing, two arms fixed now:
  - PRIMARY "VA": R after costs (LR8 lot builder of fastsig fs_post) minus 0.036R (= FASTSIG P1, pairlearn A1).
  - SECONDARY "Q1": NBBO touch (Alpaca SIP quotes, GET) at the re-timed entry and at 15:55:57 for flatten exits,
    no constant; lots without a usable quote (or a quote > 3% off the replay price) fall back to VA.
- Scored with baseline/score_method.py (`score`, cover = the account-sessions run), scopes all and clean,
  which = calibration / holdout / all. The hold-out setups are never used to choose anything (nothing is chosen here).

## Pass test (cross-time, primary arm, which=all, scope=all, window 10-22..11-16)
match >= 90%, setup Pearson >= 0.90, all-trade setup-level bias <= 0, sign agreement >= 90%.
Also reported against the 4 fastval bars B1-B4 (B2 on all-trade level bias as the pass bar, matched-pair beside it).

## Ablations on known-good sessions (input-substitution table)
On 6 of the 23 known-good sessions (11-18, 11-24, 12-01, 12-04, 12-09, 12-15), all 24 setups, frozen stack, each
input replaced by its fallback one at a time:
- A0 reference (capsule as on 11-17+: live priors, universe.csv flags, recorded quotes, borrow, as-traded config)
- A1 priors: 5-minute history limited to the prior 10 calendar days (the R2 early-window condition)
- A2 universe: pack universe instead of universe.csv, no shortable flags of the day
- A3 quotes: recorded quotes off (modelled spreads; the pre-11-18 condition)
- A4 borrow: E3r off
- A5 rule era: today's (12-22) account limits / risk / costs instead of the as-traded config
Metric: change vs A0 in match, extra, setup-level bias, Pearson (vs live) and vs A0's own trades.

## Speed
Wall and CPU seconds per setup-session for one lone setup over all faithful sessions, frame-store and priors build
included (amortised and one-off shown separately). CWT09-style low-ADV setups: test a frame store with a 1M ADV floor.

## Reporting
Every configuration and every run is reported; numbers labelled by engine (FASTSIG / Live) and data source
(Session replay via FASTSIG on capsule inputs). LR8 cost basis throughout.

## Addendum A (written 2026-12-22 ~23:20 ET, after the ablation scores on 11-18 / 12-01 / 12-09 / 11-24 and a
## partial early-window diagnostic, BEFORE the full early-window score)
- Deviations (compute is shared with other agents; two priors builds were killed for lack of memory and rebuilt):
  the early window has 18 sessions (10-22..11-16), not 19. A0/A2/A3/A5 ran on 4 of the 6 planned sessions
  (11-18, 12-01, 12-09, 11-24). A1 ran on 3 (11-18, 12-01, 12-09). 12-04 and 12-15 were not run.
  A4 is a post-process of A0.
- Post-hoc extension K2 (diagnostic, selects nothing): the A0 capsule stack, unchanged, on 6 more known-good
  sessions (11-19, 11-20, 11-25, 12-02, 12-10, 12-16), to test whether the A0 result on 4 sessions holds up.
- Post-hoc speed test: a frame store with a 1M ADV floor for CWT09 on 11-18.
- The early-window pass test, pricing arms and eras are as pre-registered. The ledger-era split (L1 10-22..10-26,
  before the lab clock gate; L2 10-27..11-11; L3 11-12..11-16, LR8 costs and account halt) is an extra
  explanatory cut, added after the partial diagnostic showed that the extras cluster before 10-27.
