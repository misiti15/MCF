Educational only — not financial advice

# Weekend tasks — progress (Sat 2027-01-02, from 06:05 ET)

Executed on Fable agents per the 12-31 owner request. Owner's 12-31 conflict question is unanswered → default: ship only Class NONE items; OWNER parts became Decision Desk cards (docs/live/decisions.json; drafts in cards/).

| id | Status | Shipped | Card(s) |
|---|---|---|---|
| WK-01 | done (prep) | refreshed footrace/arena_reps copies (wk01/), KQ-12 table (kq12/TABLE.md) | FRIDAY-DATE + RW7-REEVAL refreshed |
| WK-02 | shipped | PR misiti15/MCF#356 watchdog cap 45→60 (rule-27 review MERGE-OK) | — |
| WK-03 | (a) shipped, (b) card | PR misiti15/MCF#357 journal size alarm + free-disk line; (b) dry run 80.1→32.0 MB | JOURNAL-ARCH |
| WK-04 | shipped | PR misiti15/MCF#360 evening jobs from the EOD chain (rule-27 MERGE-OK); catch-up task updated to count chain runs | WK-D6 |
| WK-05 | shipped | Indicator Explorer prompt (finish first, 1 per run, checkpoints); 28 stale rows released; KH-08 FAIL, KQ-10 no edge, KQ-04 blocked (disk) | WK-D7 |
| WK-06 | shipped (flag off) | PR misiti15/MCF#362 tradability mask flag + pick tags (skeptic: byte-identical when off) | GEN-BASIS, GEN-SIDES, PROT17-ORB |
| WK-07 | done | 8.2 → 23 GB free (17 GB deleted, age-gated); wbt (13 GB) kept until 7 days old | — |
| WK-08 | shipped / in review | PRs misiti15/MCF#358 (seat audit), misiti15/MCF#363 (session tests) merged; misiti15/MCF#361 (replay timing) merging; misiti15/MCF#359 (latch label, live path) in rule-27 review; catch-up task uses session_guard --mode dry | PAIR-COPY |
| WK-09 | done | Compass control addendum hashed, split-half re-run, class list frozen (hashes before 01-04 open), −2R readout | PILE-SHADOW refreshed |
| WK-10 | done | A: 09:45 harness GO on bar but no direction (backlog idea only); B: K6 brake FAIL, parked | — |

Measured next week: watchdog last run ≥ 15:47 and no gap > 12 min (5/5); primary_candidates.json by ~16:30 ET (5/5); ops line journal sizes + free GB nightly; replay rows before_0900_et true; latch hits non-empty on "(open)" days; no duplicate trade run.

Follow-ups noted by reviews: watchdog post-flatten check (15:58+) still uncovered and same-second duplicate starts; compass catch-up 10-min timeout tight; tags import not fail-soft in the generator; news fallback has no time cap (PR 354).

Also shipped overnight 01-01/02 (green-week wave, research/bdi/greenweek_0102/PLAN.md): PR misiti15/MCF#354 earnings blackout reliability fix, PR misiti15/MCF#355 report-only columns. New cards from it: GATE-BT, EARN-ODD, OPTW-BLACK.
