# T2 input audit: what a live decision reads, and what survives the day

*Educational only, not financial advice. Research only. All numbers are **Live** operational measurements (paper, run 1),
2026-11-17..12-23; decision shares cover 11-18..12-23 without Graveyard (47,174 decisions). No replay match, gate or R
figure was computed: 0 configurations scored. Line numbers are for code branch a30fd344.*

Full table: `input_audit.csv` (38 inputs). Numbers: `results.json`. Rerun: `fetch_jobs.py`, `fetch_logs.py`, `measure_ops.py`,
`measure_bars.py`, `measure_universe.py`, `compare_code.py`, `make_table.py` (job list and logs are in scratch `t2_inputs/`, run the fetch scripts there; the two fetch scripts and `compare_code.py` use GitHub GETs).

**Rule changes inside the window:** ARENA rules from 12-02 (-2R setup stop everywhere, 400 slots, cost filter 0.15R), burst brake from 11-20.
So stop and halt shares before and after 12-02 are not comparable.

## Main table (the inputs that matter)
| input | status | can change | how often | closes with |
|---|---|---|---|---|
| Quote at the decision | recorded from 11-18, only for seated setups | spread skip | 15.4% of decisions are spread skips | SIP at the right second |
| Fetch second | recorded if a quote was fetched | which quote the gate sees | lag 16 / 54 / 110 s (p10 / p50 / p90) | reply time + queue number per row |
| Priors object | **lost** (Actions cache) | every ATR, ADV, rvol, gap filter | all sessions | one copy a day |
| Universe + ETB flags | recorded, but committed at 12:56-15:35 ET | names, rank, shorts | yesterday's file has ~288 wrong ETB flags, ~50 missing and ~47 extra names | commit at job start |
| Borrow list used live | partly | every short | ETB skips 11.7%; daily snapshot missing on 11 of 25 sessions | ETB list at first load |
| Bar pack | partial on 12-02, 12-15 | rest of the day | 2 of 25 | guard + repair |
| Poll clock | recorded | 1-minute setups | 24.2% of minutes are never the newest bar of a poll | nothing |
| Realized R behind the stops | in the poll log | -2R stop, halt | setup stop 21.1% of decisions since 12-02 | halted / stopped flags per poll |
| Hand-over gap | rebuildable | no entries | every day; p50 213 s, max 395 s | job record |
| Late start | recorded | first minutes | 5 of 26 sessions | job record |
| Code version | rebuildable (GitHub run) | anything | 13 of 26 sessions ran 2 commits; none changed trading code | sha in the job record |
| Signals dropped without a row | **lost** (count) | looks like replay error | not measurable today | counters per poll |

## Things that turned out small
- **Bars revised later:** 99.78% of 29,044 live decision closes equal the final pack. Late bars: 0.03%.
- **Borrow flips in the day:** the once-a-day snapshot (mostly 09:33-10:50 ET, 16:40 on 12-16) disagrees with live on 8 of 9,599 short decisions (0.08%).
- **Order rejections:** 6 of 47,174. Buying power: 0. Partial fills: 0 of 14,941 orders.
- **Equity:** read once per job; it sets the share count, not R.
- **Restarts after a crash:** 0 of 550 trade jobs failed.

## Findings worth acting on
1. **Order submit time is a second, better clock.** `orders.created_at` sits 0.11 s after the quote reply (p95 0.30 s, 14,941 orders). It covers
   submitted orders back to 10-06, so 17,984 orders in 31 sessions before the quote log also have a clock. It also gives
   the reply time where `age_s` was clipped to 0. It exists only for submitted orders.
2. **Afternoon jobs use another account's priors 90% of the time.** The cache key is `priors-<day>` with no account name
   (`trade.yml:142,153`); the first account to finish saves, the other nine fail to save. Effect is small: all accounts use the same universe
   filters. The one setup that reads `avg_move` (Graveyard `intraday_momentum`) can go silent after the hand-over if the saver did not build it.
3. **On late starts the universe contains today's unfinished daily bar** (`universe.py:85`: end = now - 20 min). On 12-03, 12-04, 12-17,
   12-18, 12-21 only 3-7% of prices equal the prior close (99.8-100% on other days). A rebuild from prior days will not match those files.
4. **The re-fetched 12-02 and 12-15 packs are on a later split basis**: COHX, GLTR, SITM, SNXX, WDCX, WULX on 12-02 and GLTR on 12-15
   (for example SNXX 2.06 traded, 16.48 re-fetched). Mixed with the original daily pack this makes false gaps. None had a live trade.

## Why the 12-02 and 12-15 packs are partial, and why nothing repairs them
- The nightly run is planned for 16:40 ET. GitHub started the 12-01 run at 12:00 ET on 12-02 and the 12-14 run at 10:43 ET on 12-15.
- `store-bars.yml:60` sets the end date to *today*, whatever the time. So the late run also built the session still trading.
- The run took the previous day's universe, because today's is committed only when the first job ends.
- `store-bars.yml:76` skips any day already on the release and `:86` never overwrites. A partial file therefore counts as done, for good.
- The 17:33 ET dispatch (since 12-04) does not prevent it: on 12-15 it ran after the partial file existed, and the code skips such a day.
- Fix (not applied): skip a day whose close + 20 min has not passed; treat a pack as stored only if its last bar is at the close;
  replace a partial asset. The other packs all run to the close.

## Signals that leave no row (`runner.py`)
- A market signal that is not on the newest bar of the poll. Affects 1-minute setups (11 of 182 non-Graveyard ones).
- A symbol / setup / minute already handled, and a repeat ETB skip after the first one that day.
- Nothing is evaluated while bars are stale, the kill switch is on, or the job is closing-only (after 15:50). None of the first two occurred.
- Names removed before the setup sees them: earnings, no priors, universe floor, in-play filter, top-N.

## Smallest set of extra records
| record | bytes a day (all accounts, gzip) | closes |
|---|---|---|
| Priors, one copy + sha256 per job | 13 MB, or ~2 MB as parquet (CAPSULE_SPEC figures, not re-measured) | priors, whose priors |
| Raw job logs | 0.27 MB (measured 12-22) | stop moves, fetch errors, restarts, environment |
| Nested broker orders at the close | 0.1-0.3 MB (estimate) | leg fills, cancels, stop moves |
| ETB list at first load, one copy + diffs | 11 KB per copy (measured); diffs < 2 KB (estimate) | borrow |
| Poll row: halted flag, stopped setups, failed batches, drop counters | 35-90 KB (estimate) | stops, silent drops |
| Quote row: reply time + queue number | ~6 KB (one lag field measured at 2.8 KB) | fetch second |
| Job record: sha, run id, start / end, equity, priors hash + builder, positions, pip freeze | ~6 KB (estimate) | code, restarts, equity, versions |
| Full merged config in the setups file | 3.4 KB (measured) | account, risk, cost blocks |
| Commit universe.csv and setups at job start | 0 | wrong-day universe, a first job that dies |
| Pack guard and repair | 0 | partial packs |

Total about 0.5-0.7 MB a day plus the priors copy. **Time limit:** GitHub job logs expire. Logs from 10-06 were still readable on 12-23;
the retention setting could not be read, and if it is the 90-day default the oldest go from about 01-04.

## Limits
- Late-bar and hole checks used the Testing H (`primary`) poll log only; four bad polls were followed forward.
- Bar revisions compare closes of decision bars; volume was compared only in the two partial packs (0.02-0.7% of bars changed).
- The borrow comparison covers 14 of 25 sessions, and the snapshot can be taken after some decisions.
- Library versions cannot be recovered. How often dropped signals occur is unknown.
