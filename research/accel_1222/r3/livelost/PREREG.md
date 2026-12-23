# PREREG — accel r3 / livelost (lost-signal audit of LIVE seats) — written 2026-12-23 BEFORE any scoring

Educational only — not financial advice. Measure only: no runner, repo, config, order or live writes. Journals read
read-only; poll logs / status.json / setups snapshots read from git objects of the data branches (no checkout, no download).

Seen so far (no outcomes): code of mcf/execution/runner.py `_step` and mcf/strategies/setups.py `lab_decision_buckets`,
`LabStrategy.eligible/generate` at decafa46d4; one testing2 poll-log chunk (12-11 10:08-10:14, which shows a skipped
10:10/10:11 latest minute); status.json key list; r2/shadowrepair PREREG/loaders.

## Mechanism being tested (from the code, fixed now)
- Live evaluates every seated setup on every non-stale poll, on the bars of that poll. A MARKET signal is acted on only
  when its decision bar is the LATEST bar of the poll (`sig.bar_index != last -> continue`).
- Lab setups (type lab, GX1 clock gate) decide a 5-minute bucket only on the poll whose latest bar is the bucket's 4th
  minute (HH:M4 / HH:M9), or, for a symbol with no 4th-minute bar, the next bar. If the poll loop's latest minute jumps
  over HH:M4 (e.g. latest 10:13 then 10:15), that bucket is never evaluated for any liquid symbol. Non-refire lab setups
  emit only the day's FIRST qualifying bar, so a lost first bar is not recovered later (it stays `bar_index != last`).
- Same for non-lab market-entry setups: a minute never latest at any poll can never trigger.

## Definitions
- Poll record: one line of polls/<day>/*.jsonl.gz on the account's data branch (fields t, lm, stale). Duplicates on t dropped.
- EVALUATED minute (account, day) = `lm` of a poll with stale == false. (Kill switch / flatten-only are not in the log;
  stated limit.) Tolerance: exact minute (a poll whose latest bar is that minute). This is the code's rule, not a choice.
- LAB DECISION BAR = minute HH:M4/HH:M9 whose bucket close (minute+1) lies in the setup's window (default 09:50-15:00,
  YAML `window` if set in the day's setups snapshot). Lab grid for account-level stats: 09:54 .. 14:59 bars (63 bars/day).
- NON-LAB DECISION BAR = every minute in the setup's empirical decision window = [min, max] of its own recorded decision
  minutes (signals of runs 1, 2, 3, any account, full window); setups with < 5 recorded signals use 09:50-15:55.
  (Their code windows are heterogeneous; this is an approximation and is labelled as such.)
- LOST BAR = decision bar not evaluated. Account-day lost share = lost / grid bars.
- Poll regime per account-day: median polls per 5-minute cycle (polls with lm in 09:50-15:00 / 63 cycles), rounded:
  <= 3 vs >= 4 (and the raw value).
- Validation (pre-registered sanity check, not a result): share of Live run-1 signal rows (any status, market entries,
  with bar_time) whose decision minute is an evaluated minute of that account-day. Expected ~100%; if < 97% the
  evaluated-minute reconstruction is declared unreliable and (a)-(c) are reported as indicative only.
  Cross-check: of_live shadow rows (run 3, mode of_live) decision minutes must also be evaluated minutes.

## Estimates
(a) lost-bar share of seated decision bars: by account, era (pre-ARENA < 12-02 / ARENA), regime; also weighted by
    seated setups (seat-bars). Day-clustered 95% CI (bootstrap over account-days within day clusters, 2,000 draws, seed 20261223).
(b) share of SILENT seat-sessions (truth setup_sessions, seated==1, trades==0, testing accounts, Graveyard reported apart)
    with >= 1 lost in-window decision bar. Days without a poll log -> excluded and counted.
(c) lost Live entries, per setup x account cell (pooled over its seat-sessions in the scored day set):
    rate_e = Live entries (trades) / evaluated decision bars; rate_s = all Live signal rows / evaluated decision bars.
    LOWER = sum rate_e x lost bars (entries only: gates, caps, latch and brake already inside the rate; first-hit
            semantics make this ~ observed x p/(1-p)), day-bootstrap 2.5% quantile.
    UPPER = sum rate_s x lost bars x 1 (every lost signal assumed to enter), day-bootstrap 97.5% quantile.
    Lost active sessions: a silent seat-session with expected lost entries lam gains activity with prob 1-exp(-lam);
    projected active rate = (active + sum silent (1-exp(-lam))) / seats, for lam from LOWER and UPPER.
    PROJECTION (labelled): reps-gate arrivals/week = 19.3 x (projected active rate / observed active rate), arena period.
    Live run 1, LR8 after costs. The R of lost entries is NOT estimated beyond: avg Live R of the same setup x account
    (stated, never added to any Live total).
- Unproven-bucket attribution (r2/shadowrepair, testing2 `only` mode): from every status.json version on the
  testing2 data branch for days 12-08..12-21 (and design days), read health.shadow deferred / every / cut-style fields;
  classify each day as deadline-deferral present / absent / unknown, and re-split the 'unproven' Live trades of
  r2 miss_holdout_t2.csv by day class. No inference beyond what the fields show.

## Hold-out
Design days: all scored days < 2026-12-08. Held-out days: 2026-12-08 .. 2026-12-21, scored ONCE with the rules above.
Partial 12-22 dropped. Concentration reported: share of held-out Live trades (and of lost bars) from the top 2 days.

## Firm bar (pre-registered)
FIRM if (1) validation >= 97%, (2) the held-out account-day lost-bar share has a day-clustered 95% CI excluding 0 and
the same sign (>0) as design days, and (3) the error is stated (bounds, concentration). A "material" loss = held-out
lost share of lab decision bars >= 5% OR projected active-rate gain (LOWER) >= 2% relative. If material: output is a
draft owner question citing rule 26 (latency/streaming on the STOP list) and rule 27 (live-path review), not a build.
The entry / active / arrivals numbers are PROJECTIONS and never firm by themselves.

## Configurations
Primary = above. Every variant (window rule, tolerance, regime cut) is counted in results.json.

## Clarification C1 (written after the validation check, BEFORE any lost-bar number was computed)
Validation result: 98.77% of Live run-1 market signal rows (n 114,746, account-days with poll logs) have their decision
minute among the account-day's evaluated `lm` minutes (shadow of_live 98.54%) -> passes the 97% bar. Stale polls: 0.002%.
Lab grid typo fixed: the window rule (bucket close 09:50..15:00) gives decision bars 09:49, 09:54, ..., 14:59 = 63 bars
(not "09:54..14:59"). Lab window per setup = bucket close HHMM in [max(950, lo), min(1500, hi)].
Added diagnostic (not a result change): each lost bar is tagged by the gap between the evaluated minutes around it:
"skip" (gap <= 3 min: a slow poll jumped over it) vs "stall" (gap > 3 min, incl. before the first / after the last poll).

## Amendment A1 (written AFTER the first scoring run, which showed design AND held-out numbers; disclosed as such)
Two corrections, neither chosen to move a number in a wanted direction:
1. 2026-11-27 was an early close (13:00 ET). The first run counted its 26 post-close lab bars as "lost" in all 10
   accounts. Fix: on 11-27 the grid and every seat window end at bucket close 13:00. Affects design days only.
2. Non-lab setups (486 of 8,706 seat-sessions, 5.6%): the latest-bar test does not apply to stop-entry setups
   (orb20_a, BEG-*, 7 of 17 non-lab setups), and their windows are empirical. They are reported separately as
   "minute coverage" (exposure, not a loss estimate) and excluded from the primary (a)-(c) numbers, which are lab-only.
   First-run figures (both day sets, lab+non-lab) are kept in res_bc_run1.json for the record.
Configs: run 1 (as pre-registered) + run 2 (A1). The per-symbol late-bar audit (symbars.py, tags HIT/LOSTP/ABSENT/
AMBIG/UNK, see the script header) was added before its output was seen; it is a third config.
