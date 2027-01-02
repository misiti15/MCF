# WK-02 — Watchdog cover to the close (2027-01-02)

Educational only — not financial advice.

**Source for every number here:** GitHub Actions run records of `watchdog.yml` (REST, read-only, `created_at` in ET), sessions 2026-12-01..2026-12-31, plus a unit-test simulation of the helper loops (labelled "simulation"). No trading data, no R figures: this is an ops fix.

## What was checked (evidence re-verified, not copied)

- Not protected: `docs/PROTECTED.md` (both branches) has no row for the watchdog start cap; PROT-21/22/23 cover the latch / halt / burst brake only. Class NONE stands.
- `mcf/execution/handover.py`: `WATCHDOG_MAX_DISPATCHES = 45`, gap 8 min, window 09:35–16:06, ten loops (one per account in `session_guard.ACCOUNTS`), each waking every 10 min, staggered 1 min apart.
- **Last 10 sessions (12-17..12-31): the last in-window watchdog run was at or after 15:55 ET on 1 of 10 (12-30, 15:55:55).** Within ~12 min of 16:06 (15:52–15:55) on 5 of 10; 26–65 min short on the other 5.
- 12-31: last bot start 15:16 (the 46th), one scheduled run at 15:29, nothing after: 36 min uncovered to 16:06 (the task sheet's figure confirmed).
- December: the cap (45 bot starts) was reached on **16 of 22 sessions** (task sheet said 14 of 17; same picture, wider window). Time of the 45th start: 13:16 to 15:54.
- This week (12-28..12-31) strictly ">= 15:55" was 1 of 4, not 3 of 4; "within 12 min of the window end" was 3 of 4.

## Why 45 runs out

A loop wakes about every minute, so a new start happens as soon as the 8-min gap allows: one start every 8–9 min = **46–49 starts for 391 min** (simulation: 49, last start 15:59–16:01). 45 × 8 min = 360 min, which ends at ~15:35 — exactly the 15:33–15:39 endings seen on 12-17 / 12-18.

## Sessions

| session | runs in window | bot starts | time of 45th bot start | last bot start | last in-window run | minutes uncovered to 16:06 | max gap (min) | same-second pairs | starts a full day would need |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-01 | 46 | 46 | 15:11 | 15:11 | 15:11 | 54 | 9.4 | 6 | 53 |
| 2026-12-02 | 129 | 129 | 11:43 | 13:07 | 13:07 | 179 | 9.1 | 117 | 237 |
| 2026-12-03 | 44 | 43 | - | 15:49 | 15:49 | 16 | 9.5 | 2 | 47 |
| 2026-12-04 | 46 | 45 | 15:46 | 15:46 | 15:46 | 20 | 10.7 | 8 | 49 |
| 2026-12-07 | 32 | 31 | - | 14:21 | 15:33 | 32 | 71.9 | 1 | 42 |
| 2026-12-08 | 46 | 46 | 15:06 | 15:06 | 15:06 | 59 | 10.0 | 6 | 54 |
| 2026-12-09 | 45 | 45 | 15:54 | 15:54 | 15:54 | 11 | 9.6 | 0 | 46 |
| 2026-12-10 | 45 | 45 | 15:42 | 15:42 | 15:42 | 23 | 10.1 | 2 | 48 |
| 2026-12-11 | 46 | 45 | 14:59 | 14:59 | 15:33 | 32 | 33.6 | 6 | 54 |
| 2026-12-14 | 45 | 45 | 15:08 | 15:08 | 15:08 | 58 | 10.1 | 10 | 53 |
| 2026-12-15 | 47 | 46 | 14:36 | 14:36 | 15:33 | 32 | 57.1 | 15 | 60 |
| 2026-12-16 | 48 | 46 | 13:16 | 13:16 | 15:33 | 32 | 77.2 | 23 | 81 |
| 2026-12-17 | 46 | 45 | 15:39 | 15:39 | 15:39 | 26 | 9.6 | 4 | 48 |
| 2026-12-18 | 46 | 45 | 15:34 | 15:34 | 15:34 | 31 | 10.1 | 9 | 51 |
| 2026-12-21 | 49 | 47 | 13:56 | 13:56 | 15:33 | 32 | 60.3 | 20 | 70 |
| 2026-12-22 | 46 | 45 | 15:53 | 15:53 | 15:53 | 12 | 9.2 | 1 | 49 |
| 2026-12-23 | 41 | 40 | - | 15:54 | 15:54 | 12 | 10.1 | 1 | 43 |
| 2026-12-24 | 28 | 26 | - | 15:00 | 15:00 | 65 | 40.3 | 0 | 51 |
| 2026-12-28 | 43 | 43 | - | 15:54 | 15:54 | 12 | 11.5 | 0 | 44 |
| 2026-12-29 | 46 | 45 | 15:52 | 15:52 | 15:52 | 13 | 10.7 | 6 | 48 |
| 2026-12-30 | 45 | 44 | - | 15:55 | 15:55 | 10 | 10.0 | 0 | 47 |
| 2026-12-31 | 47 | 46 | 15:16 | 15:16 | 15:29 | 36 | 13.4 | 5 | 53 |

"Starts a full day would need" = that day's bot-start rate (up to its last bot start, big gaps removed) × 391 min. 12-02 (129 starts, 117 same-second pairs; ARENA deployment day, the cap did not bind) is an outlier and not used.

## Change (PR, live-path code)

- `WATCHDOG_MAX_DISPATCHES` 45 → 60. Gap (8 min), window, `act` mode and watchdog thresholds unchanged. Comment in `trade.yml` updated (45 → 60/day), no workflow logic change.
- New `tests/test_watchdog_cover_wk02.py` (simulation, 10 staggered loops on a virtual clock against the real `decide_watchdog` / `bot_dispatches`): 09:35–16:06 → 49 starts, no gap > 12 min, a start after 15:55, never capped, total < 60; the old cap of 45 is shown to stop before 15:55; 13:00 half day (27 starts, last 13:03; also with helpers left running to 16:06); 1 / 2 / 5 loops stay under the cap.
- Ledger: `2027-01-04-wk02-watchdog-cap` (kind ops).

## Two honest limits found while verifying

1. **Same-second pairs.** On many days two loops start the watchdog 1–6 s apart (neither sees the other's run yet), which burns two starts per lap. Needs per full day: 42–54 on 18 of 21 sessions, but **60 on 12-15, 70 on 12-21, 81 on 12-16**. So cap 60 would have lasted to the close on about 18–19 of 21 December sessions, not all. A clean follow-up (not in this PR, the task said cap only): skip a start when another bot start landed in the same few seconds / add a small per-account jitter, or take the cap to ~85. Recommend the de-dupe; it is a second small live-path change for the skeptic to look at.
2. **The trade jobs end at ~15:56–15:57 ET** (trade.yml run end 20:57Z on 12-28 / 12-30 / 12-31), and the loops die with them. With an 8-min gap the last start then lands somewhere in ~15:48–15:56, so "last run >= 15:55" is partly luck of phase even with no cap (12-23, 12-28, 12-30 were never capped and ended 15:54 / 15:54 / 15:55). The fair next-week measure is therefore: **no session capped, max in-window gap <= 12 min, last run >= 15:47 ET (within one 8–9 min lap of the jobs ending)**, and report the strict >= 15:55 count beside it.
3. Half day 12-24: 26 starts, last 15:00, four unexplained gaps of 17–40 min (not the cap). Left as an open diagnostic; next half day is months away.

## Measured next week (from the Actions run records, 5 sessions 01-04..01-08)

- bot starts per session and whether any decision was "capped" (target: 0 of 5 capped);
- last in-window run time (target >= 15:47 on 5 of 5; strict >= 15:55 count reported);
- max gap <= 12 min on 5 of 5; same-second pairs per session (to size the de-dupe follow-up).
