Educational only — not financial advice

# A10 T1 census + T4 arithmetic (Explorer-A, 2026-12-25)

22 runs, 160 picks. Stages up to "picked" are **2-year screen**; seats, signals, trades and R are **Live** (LR8 costs, to 12-24). Counts only, no test.

**Problem for T2: 13 of the 22 runs already saw part of the planned forward window.** The run files say "valid 2026-01..2026-10-07", but that text is fixed. Their own numbers show 212 validation sessions (to 11-04: runs 11-25, 12-02, 12-04) and 232 (to 12-03: run 12-20, GENX 1-5, FILL 1-4), not 192. Of the picks' validation trades, 8% and 23% are after 10-07. Only the first 9 runs are clean from 10-08; the 3 are clean from 11-05, the other 10 from 12-04.

| Stage (pooled) | In | Out | Lost |
|---|---|---|---|
| Random draw -> legal | 72,121 | 66,139 | 8.3% |
| Legal -> not seen before (then + 504 lab seeds = 66,504 screened) | 66,139 | 66,000 | 0.2% |
| Screened -> rankable | 66,504 | 43,714 | 34.3% |
| Rankable -> tier 1 | 43,714 | 298 | **99.3%** |
| Tier 1 -> not stopped by overlap | 298 | 231 | 22.5% |
| -> picked (89 left when the batch was full; 18 more picks were not tier 1) | 231 | 142 | 38.5% |
| All picks -> seated (all 17 unseated are from GENX / FILL) | 160 | 143 | 10.6% |
| Seated -> first signal / first trade | 143 | 139 / 137 | 2.8% / 1.4% |
| Old enough (>= 15 sessions): seated -> 15 active days + 30 trades | 105 | 83 | 21.0% |

- **Too early: 38 setups** (first seat 12-07 or later, 14 sessions at most). 5 of them have no trade yet. They are not counted as losses.
- **No old setup was dropped unjudged.** The 22 not there yet all have 15 active days and still run; they lack trades (median 12.5). At their own pace, 30 trades take a median 75 sessions.
- **The 83 judged today** (config for 12-28): 33 testing, 36 Graveyard, 13 archived, 1 retired. Live avg R > 0 and w/o best day > 0: 12; also day t > 1: 3. Rule 24 counts enabled days. With 15 *traded* days (as accel_1222 counts) only 33 are judged, not 83.

| Live record | Setups | Trades | Avg R | w/o best day | w/o top 2 | Best-day share | Day t |
|---|---|---|---|---|---|---|---|
| Judged | 83 | 13,230 | -0.099 | -0.117 | -0.125 | n/a (negative) | -3.21 |
| Too early (one day, 12-15, carries half) | 33 | 828 | +0.122 | +0.065 | +0.020 | 53% | 0.88 |

**Time** (median, range): run 14 min (9-23); pick to seat 0 sessions (0-6); seat to signal 2 (0-30); signal to trade 0 (0-12); trade to clock 14 (3-38); seat to clock 15 (14-41). The seat-to-clock median covers finished setups only. Counting the rest, half are judged by session 21, 70% by 30, 82% by 40.
**Seat-days**: 4,292 in all (704 in the Graveyard). To the clock 1,710 = 20.6 per judged setup: 3.7 before a signal, 0.3 to a trade, 11.1 to day 15, 5.6 waiting for 30 trades. After the clock 1,481; not there yet 769; too early 332. All-in 51.7 per judged setup.

**T4 (arithmetic only).** Longest stage: first trade to clock. Largest seat use: the same stage; the 15-day rule sets the date for 41 setups, 30 trades for 42.
- *Twice the specs per run:* +14 min, about +13.5 tier 1, **0 extra picks and 0 extra judged** at the same batch size (89 tier-1 specs are already left over).
- *Twice the seats per week:* 12.7 -> 25.3 seated a week. Judged per week later: 4.9 -> 9.9 (by session 15), 8.9 -> 17.7 (by 30); nothing extra before session 15. If each is held 30 sessions it needs 152 standing seats, not 76; the 45 seats free on 12-24 would last 3.6 weeks if nobody leaves. Assumes later picks trade as often as October's.

**Cross-checks.** No differences: trades and traded days vs c20.json, active days vs arena_reps.json (to 12-18), seat and clock dates vs gen_latency.csv, seat dates vs ledger, states vs assignments. Differences: the registry has 14,994 of 15,000 GENX keys (the 6 unplaced picks are missing); 5 keys are in both 12-04 and GENX, so those specs were screened twice.
**Rule changes inside the window:** ARENA rulebook 12-02 (-2R per-setup stop); GENX / FILL picks are seated in testing, not the Generator account.
Files: run.py, results.json (per batch too), per_setup.csv (160 rows).
