# PREREG — A2 session-input capsule pilot (Explorer-A, written 2026-12-23 ~17:50 ET)

Educational only — not financial advice. Research only: no orders, config, setup, exit, seat or workflow changes.
Engines are named: **Live** (paper, run 1), **FASTSIG-KA** (fastval_1222 lone-setup engine, quote-blind to the setup's own
family), **FASTSIG-LEAK** (same engine fed live's own quotes; ceiling only, never a result). LR8 costs in every R.

**Question.** If every input live used is archived each night, (1) what does that cost, (2) does a replay run only from the
archive work, and (3) does its trade match with live rise above 95% (extra <= 2%) for a setup that live did NOT record quotes for?

## Seen before writing
- fastval_1222 (report, KNOWNANSWER, TIMEMACHINE, CAPSULE_SPEC): KA lots 89.6% match / 11.6% extra; ~60% of the gap is the spread
  check; SIP at the decision second agrees with live's gate 90.4%, at live's own fetch second 97.7%; median lag 51 s.
- Structure only: row counts per day of quotes / polls / trades / signals, branch sizes, pack sizes and first / last bar. The release
  packs 1min-2026-12-02 and 1min-2026-12-15 stop at 12:02 and 10:43 ET (known since factory_1218, still not repaired); full ones
  were re-fetched to scratch, plus 12-23. No match, gate or R figure has been computed.
- Every quote row has the quote's own time (`qts`) and its age (`age_s`), so live's fetch second = qts + age_s is observable.

## Why recorded quotes alone cannot be the answer
Live records quotes only for signals that seated setups produced. A new setup has no rows. Feeding a setup its own recorded quotes is
the leak fastval found. The honest use of the capsule is the **clock**: which second live reached each place in the poll's order queue.

## Data split
- Sessions with recorded quotes: 11-18..12-23 (25). **CAL (20)** = all except the five below.
- **TEST (5) = 12-02, 12-15, 12-21, 12-22, 12-23**: no replay study has scored these (packs were partial or not yet published).
  Scored once, after the clock is frozen on CAL. 12-02 is the first ARENA day; show TEST with and without it.
- Graveyard is outside the match cover (as in fastval) but inside the size census.

## Tracks
- **T1 capsule build (INFRA).** Build one capsule per session for at least the 5 TEST sessions + 3 CAL sessions: bars, daily bars, priors,
  universe, setups, merged config, code sha, earnings, polls, quotes, borrow, journal slice, manifest with sha256. Report MB per item,
  build seconds, projected GB / year, and a completeness table for all 25 sessions (item x session, missing / partial flagged).
  Compare plain with de-duplicated (polls across accounts) storage.
- **T2 input audit (INFRA).** Read the live runner / prep / broker paths and list every external input a decision can depend on;
  mark each recorded / rebuildable / lost, with code line, and what it could change.
- **T3 clock (primary statistic = gate agreement).** Fetch second = decision + lag. Lag models, fitted on CAL, own family always hidden:
  K0 lag 0 (fastval KA) · K1 constant = CAL median lag · K2 capsule clock: interpolate from OTHER families' recorded fetch
  seconds in the same account + poll, by queue position; fallback K1. Queue position may use only what a replay knows
  (the runner's own processing order). Gate = runner spread rules (30 bps, 25% of stop distance). Quote = Alpaca SIP NBBO at that second.
  Reference (diagnostic): K* = live's true fetch second. Sample: all TEST rows with a recorded quote, up to 120 per account-session on CAL.
  Selection on CAL: higher gate agreement, ties (0.3 pt) to the simpler.
- **T4 end to end.** FASTSIG-KA on TEST, driven **only from the capsules**: arms KA-K0 (fastval's engine as is), KA-K1, KA-K2, and LEAK
  (ceiling). Population: every non-Graveyard parent enabled in the frozen setups that FASTSIG can run; if time is short, whole sessions are cut, never
  setups by result. First prove the port: reproduce at least 100 fastval CAL setup-sessions' lot match within 1 point, or explain.
  Also run >= 20 setup-sessions twice, from the capsule and from the live branches: outputs must be identical.
- **T5 what is left.** On TEST, split missing and extra lots by cause (spread gate, book, no signal, timing, borrow, cost filter), for the
  chosen arm and for LEAK. This gives the most any archive could fix.

## Pass bar
- **PASS**: chosen arm (frozen on CAL gate agreement) on TEST has lot match >= 95% AND extra <= 2%, the same scorer as fastval
  (setup + symbol + entry within 2 min), all scope, independently reproduced.
- **PROMISING**: chosen arm beats KA-K0 by >= 2 points of (match − extra), better on at least 4 of 5 sessions, but misses PASS.
- **FAIL** otherwise for the match claim. The capsule itself gets a separate INFRA verdict (size, cost, completeness, determinism).
- Session-clustered intervals with 5 clusters are weak: always print the five daily values and leave-one-out.
- R bias (all trades, matched) and setup-level sign are reported, not used for selection.
- LEAK >= 95% does not count as success. No conclusion about any setup's quality comes from this study.

Planned configurations: T3 4 (K0, K1, K2, K*), T4 4 arms, T1 2 layouts = 10. Every extra is labelled [added] and counted.
