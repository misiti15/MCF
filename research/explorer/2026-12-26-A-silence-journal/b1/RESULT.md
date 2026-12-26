Educational only — not financial advice

# A12 bar B1: does a second reading find drop places the catalogue lacks?

**B1 = FAIL.** Needed 0, found **3**. Catalogue A (144 rows) was compared as first written with catalogue B (145 rows), against the live code at 31f8c704.
All sites are in `merged.csv` (156 rows: 136 in both, 8 only in A, 10 only in B, 2 in neither). No setup judged, no R scored.

## The 3 places A lacks (reachable, and they can change a silent seat's reason)
| | Place | What happens |
|---|---|---|
| M1 (B036) | `runner.py:1968` `restore()` at job start | The first `_sync_open` (373 -> 729) and the journal reads have no guard. An error ends the job before its first poll. A lists only the clock call and the constructor. |
| M2 (B043) | `runner.py:2012` `reconcile()` | `closed_orders_today` has no guard. It runs about every 2 minutes once the journal has an open order. |
| M3 (B044) | `runner.py:2013` `write_status()` | `build_status` calls `broker.positions()` with no guard, about every 2 minutes; a disk error ends the job too. |

All three end the job for every seat, so the reason becomes 8 NOT WATCHED or 5 LOST TRIGGER (cause: no poll). A already has that effect for other calls (A017, A042, A043), so no new reason number is needed.
A design that works from "which polls really happened" catches them without knowing the line. That softens the miss; it does not turn the bar into a pass.

**B-only, not counted:** B054 (needs an API format change; effect covered by A042), B085 (needs a pinned name with NaN ATR), B102 (module hides a missing context column; needs a config error, 0 of 229 lab seats on 12-24), B026 / B048 / B055 / B081 (no change of reason).

## A's wrong flag
A081 (`setups.py:522`, outside the window) says "would not change the reason". **Wrong; B092 is right.** If the window's last bucket is lost, `eligible` is false from then on and the old signal never comes back. Only an end-of-day sweep sees it.
It is not counted as a fourth miss because A lists the place. A reader who counts wrong flags gets 4; the verdict is the same.
Smaller: A055, A095 and A121 say "no", but a seat with a short name list goes silent if none of its names has a prior.

## The reverse: places B lacks (reachable, reason can change)
- A013 GitHub kills the job at 355 minutes or the machine is lost (B has only the lost journal rows).
- A018 unguarded account call in the runner's constructor.
- A101 index-dip: the traded fund's bars run a minute ahead of the index, so the signal is already old. The first trigger never changes, so the day is gone.
- A144 the final push returns early when nothing new is staged, so an earlier failed push is not retried.
- Only half covered in B: a rank that flips after the order is armed (A058, A104); breadth recomputed after the decision (A063). B073 wrongly says "no change" for a bucket marked done before it is evaluated (A069 is right).

## Neither reader lists
1. **GitHub starts the job late or not at all** (amendment 10 "job never started"). First poll was 09:46 on explore1 12-04, 09:54 on testingd 12-18 and 10:03 on testingf 12-03 (Live poll logs). Three test days are hit.
2. A workflow step before trading fails (checkout, Python set-up, pip install, clone of the state branch).

The bar compares B with A, so these are not in the 3. Both must go into the design: reason 5 or 8, cause "before first poll".

## Amendment 10 places
| Place | Ruling |
|---|---|
| `eligible` false | Both (A066 / B071 plus one row per class). Umbrella: the cause is needed, not the event. |
| `_bucket_done` | Both. Routine, but the bucket is marked before evaluation, so late data is never re-read (5, born later). |
| `_borrow_blocked` | Both. Works only after a row exists that day: seat not silent. |
| Refire cooldown | Both. A lost bar silences the next good one (5). |
| `max_signals_per_day` | Both. No effect today: these classes return at most one signal per name, refire seats have no cap. |
| `prefilter` | Both. 11 (gate off). |
| Heat `n % 5` | Real in the code, **not reachable**: 0 heat seats on 12-24. Lab seats use the clock bucket. |
| No prior | Both. 10. |
| `top_n` | Both. Off in every account. |
| In-play filter | Both. 10, and only if no other name is eligible. |
| Earnings list | Both. 10. It removes names; it is never a list a seat waits for. |
| `flatten_only` | Both. Start at 15:50 or later; all windows are closed by then. |
| Job never started | **Neither names it.** See above. |

## The "surprises", checked in the code
Marked (run): also shown with the real `PaperRunner` on two made-up names and a stub broker (`demo.py`; offline, not a replay).

1. **Job dies when one setup raises: TRUE (run).** No try in `_step`, `run` or `cmd_live`. The next job meets the same bars and may die again. Only shadow errors are caught.
2. **Order live without a signals row: TRUE (run).** `_enter` sends the order, then calls `_sync_open` (1887), then writes the order row and the signals row. When the positions call failed: 1 order at the broker, 0 order rows, 0 signals rows.
   The repo's wrapper retries only connection errors and timeouts; the Alpaca library retries codes 429 and 504; other server errors come straight through. The next job adds an order row from the broker, never a signals row, so the seat looks silent though it traded (reason 4).
3. **Shared priors cache: TRUE, it can really mix accounts; no harm seen.** Key `priors-<day>`, path `state/cache`, neither names the account; all ten jobs run on the default branch, so they share one cache.
   - The first pre-open jobs normally all miss and build their own. The first to save wins; every later job that day (hand-over, restart, late start) gets the winner's file and skips prep.
   - The accounts' universe filters are identical; only named (pinned) symbols differ: SPY, QQQ, IWM, DIA, TQQQ, SPXL, UPRO. All seven passed the normal filters on the 6 days checked (lowest daily range: DIA 1.43% on 12-18, floor 1.0%), so none needed its pin.
   - Watchlist size never changed within the day on 13 account-days of Live poll logs. That fits "no harm" but does not prove which file was loaded.
   - What is left: in a very calm market an index fund can fall under 1.0% and vanish from the afternoon job (first in line: the Graveyard's `intraday_momentum`, which decides at 15:29). One account's half-failed build can also spread to all ten. Named symbols may get a volume profile from 5-minute instead of 1-minute bars.
4. **One lost first hit silences the name: TRUE (run).** Without refire only the day's first hit is returned; if its poll was missed, the later on-time hit gives no row. With refire on, the same case traded. 204 of 229 lab seats have refire off on 12-24. It is per name: the seat still works on other names.
5. **LOAD_FAILURES read by nobody: TRUE for Live.** Only tests and old audit scripts read it; Live leaves one warning line in the job log. An unknown class is worse: no message and no entry.

## Limits
- "Reachable" is from reading the code. Nobody counted how often these API errors happen Live.
- The Graveyard state branch and most poll logs are not on disk; the cache check covers 13 account-days of the other accounts (no Testing H).
- Configurations: 0 replays. 6 small offline checks, all shown in `demo.py`.
