# GW15 BIGDN-FALSIFY — is EG-BIGDN real? — PRE-REGISTRATION

Educational only — not financial advice. Research only: no order, config, setup, exit, seat or rule change.
Written 2027-01-02 (UTC) BEFORE any check below was run. Only GW7's published numbers (earngo/NOTES.md, diag.json)
were seen; no new trade was scored before this file was committed.

## Object under test (GW7 post-hoc lead, frozen exactly as GW7 defined it = "BASE")
Earnings reaction day (ULT-28 reaction_days: bmo -> report date, amc -> next session), prior close >= $10,
adv20 >= $30M, 3% <= |gap| < 25% and gap <= -10% (gap = 09:30 bar open / prior close - 1), easy-to-borrow (today's
flag), OR = 09:30..09:49 1-minute bars, short at the 09:51 bar OPEN if that open < ORmid (SSR-active -> fill at the
09:51 bar HIGH, must still be < stop), stop = ORmid (+2c on a stop fill, worse of bar open / stop), risk 0.15..1.5
dATR, else flat at the 15:54 bar close. Costs: ULT-28 round-4 chassis cost_R (LR8 basis, x1.5 before 10:30, borrow
5/8 bp). GW7: 2-year backtest n 125, +0.536R, w/o best day +0.460, w/o top 2 +0.402, day t 2.99.
BASE is re-run by this code first; it must reproduce GW7 within ±0.01R / ±2 trades or the study stops (INFRA).

## Falsification checks — 8 counted configurations (each a single fixed rule; nothing tuned)
Neighbourhood (one parameter moved at a time from BASE):
1. N-G8  gap <= -8%              2. N-G12 gap <= -12%
3. N-T46 decision 09:46: OR = 09:30..09:45, entry 09:46 open if < ORmid, stop = that ORmid
4. N-T56 decision 09:56: OR = 09:30..09:55, entry 09:56 open if < ORmid, stop = that ORmid
5. N-SHI stop = OR HIGH (09:30..09:49) instead of ORmid (entry still requires 09:51 open < ORmid)
Mechanism:
6. X-NOEARN same rule (BASE params) on NON-earnings gaps <= -10%: every symbol-day in the 1,226-name cache with
   the same price / adv / gap / ETB filters, symbol present in the earnings file (so coverage exists), and NO
   earnings report date within 5 calendar days before through 1 calendar day after the gap day (covers amc/bmo and
   dmh/unknown); cost chassis identical (reaction-day surcharge applied to these gap days too).
Fill / cost stress:
7. S-SKIP1 skip the first decision minute: entry at the 09:52 open (SSR -> 09:52 high), condition open < ORmid.
8. S-SSRX harsh Rule-201 fill: an SSR-active short fills at the HIGHEST high of the 09:51..09:53 bars (as if the
   order could only fill on an uptick inside a 3-minute window); trades whose fill would be >= stop are skipped.
Not counted (deterministic transforms / descriptions, no selection): 3x costs (r_gross - 3 x cost) on BASE and
every config; monthly table; symbol concentration; live-overlap count.

Lineage: earnings lineage 292 (GW7 NOTES) + GW7 6 + ~10 GW7 post-hoc slices + these 8 = 316 ->
sqrt(2 ln 316) = 3.39 (informational beside every t).

## Kill / survive bars (binding; "SURVIVES" needs ALL of C1, C3, C4; C2 is a mechanism read with one kill clause)
- C1 smoothness: every neighbour N-G8, N-G12, N-T46, N-T56, N-SHI has avg R >= +0.20, avg R w/o best day > 0,
  best-day share < 50% and day t >= 1.5. Any failure -> KILLED (spike).
- C2 mechanism (read, pre-stated):  X-NOEARN avg R > 0 with day t >= 1.5 -> "big gap-down continuation" (not
  earnings-specific); X-NOEARN <= 0 or t < 1.0 -> "earnings-specific"; between -> "unclear". Kill clause: if
  >= 50% of BASE symbol-days are also entry symbol-days of the live gap-down fade family (RW3*/RW5*/RW7* setups,
  any account, live journals, window where both exist) the lead is not new -> KILLED. (Expected ~0: the live 4-day
  earnings blackout keeps live setups off reaction days.) Overlap also reported for X-NOEARN.
  How it differs from RW gap-down fades (stated now): RW3/RW5/RW7 short gap-DOWN names into intraday pops (rsi5 pop,
  flow-sell) with t1s1 / tight exits — a fade of the bounce; BIGDN shorts continuation after the first 20 minutes
  failed to reclaim the OR midpoint and holds to the close.
- C3 stress: BASE at 3x costs avg R > 0 and day t >= 1.5; S-SKIP1 and S-SSRX each avg R > 0, w/o best day > 0,
  day t >= 1.5.
- C4 stability/concentration: top-5 symbols' share of BASE total R < 50% and BASE w/o top-5 symbols avg R > 0;
  no single calendar month > 35% of BASE total R; >= 60% of calendar months with >= 3 trades have positive total R.
- Every config reported with n, avg R, w/o best day, best-day share, w/o top 2 days, day-clustered t
  (mcf/analytics/robust.py), FIT (2024-09-16..10-31 + 2025-03-01..09-30) / CHECK (2025-10-01..2026-12-03).

## Outcome mapping
SURVIVES -> a SHADOW-ONLY forward-test proposal, "OWNER MUST ASK" (conflicts with EARN-CLOSE 2026-11-19 and the
4-day earnings blackout 2026-10-07). Otherwise KILLED, with the failing check named.

## Data
1-minute SIP bars (read-only cache /tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min),
2024-09-16..2026-12-03; locked block 2024-11-01..2025-02-28 filtered at read time and asserted absent. Daily
research/history2y/data/daily.parquet; earnings research/bdi/earnings/data/earnings_yf.parquet (GW7's file).
Source label for every number: 2-year backtest (except the live-overlap count: Live journals).
