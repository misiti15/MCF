# FASTVAL round 2 "POLLTAPE" - pre-registration

Written 2026-12-22 before any scoring (ceiling or method). Educational only - not financial advice. Research only:
no orders / config / setup / exit changes, no PRs, nothing written in /home/user/MCF (read-only `git ls-tree` /
`git cat-file` of data branches only), locked block 2024-11-01..2025-02-28 never read. Costs always in (LR8).

## What was learned before writing this (exploration, no scoring)
- Poll log (`polls/<date>/*.jsonl.gz`, every data branch, from 10-22): per poll `t` (poll time ET), `ms` (fetch wall
  time), `lm` (last completed minute), `late` {HHMM: symbols whose latest bar is older than lm}, `none`, `stale`, and
  `mtm` {rr closed R, ur open R, rs closed R per setup, pos [sym, setup, side, entry, mark, open R, frac]}.
  Polls are NOT every minute (gaps of 1-3 minutes happen).
- All 24 baseline setups are 5-minute-bucket ("lab", GX1) setups: live decision bars are minute = 4 mod 5 for
  89-100% of each setup's lots; live decides a median ~75 s after the decision bar opens (~15 s after bucket close).
  A bucket is evaluated once per symbol at the first poll whose latest bar completes it; if the symbol's latest bar
  at that poll already completes the NEXT bucket, the earlier bucket is never evaluated (lost).
- Live stops are broker-side bracket stops (exit times uniform within the minute), not poll-managed.
- Live quote snapshots (`quotes/`) exist only for signals live journaled (same as live_signals reasons) - using them
  for the scored setup itself would leak its own live decision, so they are used for diagnosis only, never as a gate.
- Borrow snapshots (`mcf-data-borrow`, Alpaca asset flags ~09:08 ET): 11-04, 11-05, 11-27, 11-30, 12-03, 12-04,
  12-07, 12-08, 12-09, 12-14, 12-16, 12-17, 12-18, 12-21 (11-17..11-25 have only the 11-05 snapshot before them).

## Step 1 - live-vs-live ceiling (measurement only, no selection)
(a) Shadow run 3 `mode=of_live` vs run 1, same setup + account + session, shadow-covered account-days 11-17..12-21,
all setups and the 24 baseline setups, scopes all / clean (clean = setup-days without a live account-resource skip,
same RESOURCE list as score_method). (b) BASE1 frozen twin (Primary run 3 `BASE1:<name>`) vs Primary run 1 and vs
Primary of_live shadow, its days. (c) same setup live in two accounts on one session (run 1). Each: match, extra,
matched R bias + session-clustered CI, entry time gap. The REFERENCE ceiling for "B1 as a fraction of the ceiling" is
(a) baseline24 on the same scope (it shares the live polls and bars exactly; only book and fills differ).

## Step 2 - poll-faithful re-clock as a data join (no engine rerun)
Input: the existing calibrated as-traded Session replay lots (r1/pairlearn/data/replay_trades_all.parquet = the
16,117 lots of r1/livepath; 9 accounts, 23 sessions 11-17..12-17) + their replay signals (bar_time) + replay what-if
rows for re-admission. Cover = the baseline replay cover (account, date). Components, each fixed now:

- **T (timing)**. decision bar b = replay signal `bar_time` (fallback floor(signal_time) - 1 min).
  - T0: replay times.
  - T1: re-time. p = first live poll of that account-day with p.lm >= b and the symbol's latest bar >= b (symbol not
    in `late` with an older minute, not in `none`). Entry time = p.t + LAG, LAG = median over CALIBRATION live
    submitted lots of (live entry_time - t of the live poll that decided it), the deciding poll found by the same rule
    from the live bar_time. No such poll -> lot dropped.
  - T2: T1 + drop "lost buckets": at p the symbol's latest bar is >= b + 5 (next bucket already complete) or
    p.t > b + 6 min.
  - T3: T2 using only non-stale polls.
- **E (shortability)** for SHORT lots, snapshot = latest borrow snapshot dated <= session date.
  - E0: none. E1: drop when the snapshot says shortable = 0 or easy_to_borrow = 0.
  - E2: E1 + fallback: when the snapshot is > 5 calendar days old, use r1 etb_dated.csv (skips of setups outside the
    24) instead. E3: E1 OR etb_dated.csv (union).
  - "r" suffix (E1r, E3r): also RE-ADMIT replay what-if rows skipped only for "not shortable/ETB" whose snapshot says
    shortable & ETB (re-timed by T like other lots).
  E grid: E0, E1, E2, E3, E1r, E3r.
- **Q (prices)**.
  - Q0: replay R.
  - Q1: entry re-priced at the Alpaca SIP NBBO touch (ask for buys, bid for sells) at the entry time (T-time, or replay
    time + 30 s under T0 as fitted in r1/vendors); flatten exits at the touch at 15:55 + 57 s (r1/vendors fit);
    R re-based on the original risk; k = 0 bps.
  - Q3: Q1 + one additive constant fitted on CALIBRATION so that the calibration trade-weighted all-trade level bias
    of the chosen T/E/B is 0, then - 0.005R pessimism margin.
- **B (book)** rebuilt at the logged live poll times of that account-day, on the predicted lots of each setup.
  - B0: none (the replay's own latch/halt stay as they are).
  - B1: per-setup -2R latch on CLOSED predicted R (from 12-02 every account; before 12-02 Primary only); entries after
    the first poll with closed R <= -2 are dropped.
  - B2: B1 on closed + OPEN marks (open lots marked at each poll's lm close from the 1-minute session packs).
  - B3: B2 + account -20R halt taken from the live `mtm` record of that account (rr + ur <= -20 at a poll, from 12-02;
    an environment input: the account's book as live had it).
  Note: B1-B3 are applied on top of the replay's own latch (the replay lots are already as-traded).

Grid = T(4) x E(6) x Q(3) x B(4) = 288 configurations, all scored on CALIBRATION, scopes all and clean, all reported.

## Selection (calibration only, scope all)
Maximise J = match - extra. Ties (|dJ| < 0.001) broken by the smallest |trade-weighted all-trade level bias|, then by
the smaller number of components. The chosen configuration is scored ONCE on the HOLD-OUT (scopes all and clean).
No refit afterwards. Q3's constant is fitted on calibration only for the chosen T/E/B.

## Scoring (shared scorer baseline/score_method.py + additions)
- B1: match >= 95% and extra <= 2%; also as a fraction of the step-1 ceiling (match / ceiling match; extra - ceiling extra).
- B2 PASS BAR = all-trade level bias: trade-weighted (mean pred R - mean live R over ALL lots in scope) AND setup-level
  (mean over setups of pred avg R - live avg R): |bias| <= 0.01R and not significantly optimistic (session bootstrap
  95% CI lower bound <= 0, 1,000 resamples of sessions, seed 7). Matched-pair bias (score_method r_bias) shown beside it.
- B3: setup Pearson >= 0.9 and sign agreement >= 90% (score_method); plus Spearman with a 95% bootstrap CI over setups
  (2,000 resamples), and sign agreement restricted to setups with |live avg R| > 1 day-clustered SE.
- B4: seconds per setup-session measured for the join itself; the replay engine cost (r1) is reported beside it.

## Step 3 (conditional)
If the chosen configuration leaves > 50% of the calibration "which-bar" timing misses (missing / extra lots with a
same setup+symbol+session counterpart > 2 min away), classify each remaining timing miss with the poll log:
"poll cadence" (live never evaluated the replay's bucket: lost / not visible) vs "same bucket evaluated live, different
outcome" (data / bar revisions). Run mcf/replay/harness.py with the logged poll clock and late-list masking on one or
two calibration account-sessions only if compute allows (monkeypatch in the scratchpad). Databento (~$199/mo
receive-time data) is justified only if the second class dominates.

## Step 4
The latch / halt rebuild is B1-B3 above; also reported: how often the rebuilt latch fires on the same setup-days as
live's "setup daily loss limit" skips (agreement), and how often the mtm-rebuilt halt matches live "halted" skips.

## Addendum A (written after the step-1 ceiling and the join build, BEFORE any method configuration was scored)
Two facts found while building the join (out/join_diag.json), no method scoring involved:
1. The poll rule in T1 reproduces live's own deciding poll for 100% of 3,579 calibration live lots (rule poll t ==
   journal signal ts), and lost buckets are ~0.1% of replay lots: poll cadence almost never moves a lab setup to
   another bucket.
2. Live fills are NOT at poll time + a constant: orders of one poll are submitted one after another, so the live
   entry lands poll t + 21 s (p10) / 62 s (median) / 126 s (p90). 10%+ of live lots fill > 2 min after their poll,
   which by itself breaks the 2-minute match window for a replay that enters at poll time.
So T gains a per-poll QUEUE-LAG option (suffix q): entry time = poll t + median (live entry - poll t) of the live lots
of setups OUTSIDE the 24 decided at that same poll in that account (an environment input: the account's own order
queue), falling back to the calibration global median (54.9 s) when no such lot exists. Suffix g = the global median
as in the original T1. T grid becomes T0, T1g, T2g, T3g, T1q, T2q, T3q (7). Grid = 7 x 6 x 3 x 4 = 504 configs.
Under Q1 the NBBO touch is taken at the re-timed entry time itself (no extra +30 s, since the lag already is the
live fill delay); under T0 it stays replay time + 30 s (r1/vendors fit). Selection rule unchanged.

## Addendum B (after the calibration grid, BEFORE the hold-out was scored)
Calibration grid done: 504 configurations x 2 scopes (out/grid_calibration.json). By the pre-registered rule
(max J on calibration/all; ties by |trade-weighted level bias|, then fewer components) the CHOSEN configuration is
**T2g + E3r + Q0 + B2** (J 0.8508; T3g and B3 tie exactly and have more components). It is scored on the hold-out
ONCE (scopes all and clean) as the primary result.
Disclosed weakness of the rule: Q changes which trades exist only through the latch (B2), so the rule picked Q0 by a
J gap of 0.004 that comes from latch interplay, not from fidelity, and Q0 keeps the replay's +0.05R level optimism.
Therefore two SECONDARY hold-out scores of the same T/E/B are also reported, labelled secondary (not the
pre-registered choice, no pass claimed from them): Q1 (NBBO touch) and Q3 (Q1 + calibration constant -0.0260R, which
already includes the 0.005R margin). Nothing is refit on the hold-out. Step 3 condition: the chosen configuration
removes 69% of the calibration which-bar timing misses (8.8% -> 2.7% of live lots), so the > 50%-remaining condition
is NOT met and the harness re-run is not required; the remaining misses are classified with the poll log instead.
