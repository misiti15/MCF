Educational only — not financial advice

# SETUP PULSE 3 (1231): confirmation test on live trades — results

Research only. Nothing was switched on: no config, setup, exit, assignment or trading change, no orders, no PR, no
workflow. Pre-registration `PREREG.md` (commit 6da5e6a816, pushed before any live trade outcome was read; sha256 in
`PREREG.sha256`). **Configurations tried: 1.** Owner approval 2026-12-30 for this one confirmation; rule 26 = study only.

## Verdict: FAIL
**The rule "GEN long setups sit out entries after 10:30 on DOWN calls" did not confirm on live trades.**
It clears 2 of the 4 pre-set checks and misses 2:

| Check (verdict pool: Testing A–H + Setup Generator, Live, LR8 costs, 52 sessions 10-19..12-31) | Result | Bar | |
|---|---|---|---|
| Rule minus no-rule, total | **+212.6R** (+4.09R per session) | > 0 | ok |
| Day-clustered t | **1.01** | >= 1.5 | **miss** |
| Best-day share | **66%** (12-11: +140.4R) | < 50% | **miss** |
| Total without the top 2 days | **+18.7R** | > 0 | ok |

Without its best day the difference is +72.2R; without the top two it is +18.7R over 50 sessions — about zero.

**In plain words.** The Setup Pulse 2 lead said: when short setups are "priming" more than usual by 10:30 (a DOWN
call), the GEN long book has a poor rest-of-day. On live trades the opposite showed up. The GEN long book lost money
after 10:30 on **both** kinds of day, and it lost **more on UP-call days**:

| After-10:30 GEN long book (Live, LR8) | Sessions | Trades | R per session | Avg R per trade |
|---|---|---|---|---|
| DOWN-call days (the rule sits out) | 29 | 3,268 | −7.3 | −0.065 |
| UP-call days (the rule trades) | 23 | 3,047 | −26.2 | −0.198 |

So the "+212.6R" is not the reading finding bad days. It is what any sit-out rule shows on a book that loses on
average: skip trades from a losing book and the with/without difference is positive. The reading itself pointed the
wrong way (DOWN-call t after SPY-so-far **+0.90**; the lead needed it negative). This is a with/without difference in
the journal, **not "R saved"**: slots, the −2R per-setup stop, halts and the burst brake were not re-run.

## What the rule would have skipped (verdict pool)
- **3,268 trades skipped**, avg −0.065R each (−0.024R without the rule's best day, −0.007R without its top two).
- **Winners missed: 1,542 trades worth +1,102.8R.** Losers avoided: 1,726 trades worth −1,315.3R. Net −212.6R.
- For scale: all live GEN long trades in the window = 7,256 (941 before 10:30, −236.8R; 6,315 after, −815.6R).

## Per-setup and per-account effect (remedies rule)
- 100 GEN long setups traded live; 90 had skipped trades. **62 better off sitting out (+405.2R together), 28 worse
  off (−192.6R together)**; median setup +1.24R. Largest help +58.2R (GEN-261125-04), +49.4R (GEN-261202-03);
  largest hurt −24.1R (GEN-261125-05), −20.5R (GEN-261220-03). Full list: `per_setup.csv`.
- By account: Setup Generator +172.5R (1,800 skipped trades), Testing A +36.5, B +13.9, F +13.2, H +8.6, D +7.7,
  C +4.6; **worse: Testing G −37.2, Testing E −7.3**. 81% of the total comes from one account.

## Graveyard — separate, never in the verdict
30 sessions (11-18..12-31), 20 DOWN / 10 UP: rule minus no-rule **+46.7R** (+1.56/session), day t **0.30**, one day
(12-11, +101.6R) is 217% of the total — **without it −54.8R, without the top two −104.7R**. 1,802 trades skipped:
849 winners (+718.6R) missed, 953 losers (−765.3R) avoided. Setups: 14 better off, 12 worse off. Same picture: FAIL.
All accounts incl. Graveyard, information only: +259.3R, t 0.74, best day 93%, without top two −85.9R.

## Why the lead did not carry over (honest reading)
- **The reading drifted, so the call stopped separating days.** D rose through December while its 20-session median
  lagged: 16 of the last 17 sessions were DOWN calls (29 of 52 overall). In December the call was close to "every day".
- **One day carries it.** 12-11 (−140.4R on the long book) is two-thirds of the total; the next (12-14) another 25%.
- **The history number came from a different engine.** Setup Pulse 2's −47 vs +80 R/day was the generator
  quick-screen engine on setups chosen on that same history, with no slots, latch or halt. Live, the same book is
  negative on both kinds of day.
- **Context only (seen data, not a tested configuration, no proposal):** a plain "SPY down 09:50→10:30" sit-out on the
  same trades shows +604.1R, t 1.77, best day 49%, without top two +243.6R — again mostly because the book loses on
  average (26 such days). The DOWN call and SPY-so-far correlate +0.34.
- Disclosed, not a verdict: the script also printed the stored-frames-only sub-window (10-19..12-03, 33 sessions,
  13 DOWN): +118.7R, t 1.53, best day 39%, without top two +29.0R. PREREG reserved that view for a parity problem
  and there was none, so it carries no weight; and inside it the book also lost more on UP-call days (−28.8 vs
  −9.1 R/session), so it does not support the reading either.

## Data and sources (docs/GLOSSARY.md names; never blended)
- **Trades: Live** only — closed journal trades of run kind `paper`, strategy `GEN-*`, long, 2026-10-13..12-31
  (first live GEN trade 10-19), from the ten mcf-data* branches as of 2026-12-31 ~21:00 UTC. R after costs on the one
  LR8 basis (`mcf.costs.with_cost_r`). No Shadow, what-if, Session replay or 2-year numbers are in any figure above.
- **Reading:** STOCK-1030 exactly as Setup Pulse 2 (163 GEN modules with >= 2 stock-level conditions, 107 long /
  56 short; DOWN = D above the median of the previous 20 sessions). Bars: stored **2-year history** frames to 12-03;
  12-04..12-31 rebuilt with the same pipeline from 1-minute SIP bars (GET only). Parity on the overlap 12-01..12-03:
  rebuilt D −0.049473 / −0.052203 / −0.031944 vs stored −0.049473 / −0.052202 / −0.031945, all three calls identical;
  0.16% of overlap rows differ in price (later split adjustments). The 10-13..12-03 calls reproduce Setup Pulse 2's
  35% DOWN share on those 37 sessions. Locked block 2024-11-01..2025-02-28 never read (data starts 2026-09).
- Deviations from PREREG: none in definitions. One coding fix before the scored run: live journal times are UTC and
  the first draft cut them as if they were New York time (every trade looked "after 10:30"); the PREREG definition
  (10:30:00 ET) is what `sp3_score.py` applies. The sub-window line above was printed although parity was clean.

## Rule / config changes inside the window (research/ledger.jsonl effective dates)
GEN results here span many rule changes, so the two day-groups are not on identical footing:
10-19..10-29 daily GEN seeds (10 setups each; generator paused after 10-29; new seeds 11-27, and GEN-2612xx ids
from December); 10-23 per-setup −2R stop latch, and that stop switched off in testing / Gen (ST-A) until 12-02;
10-26 Gen caps 80→200 slots; 10-30 cost filter 0.15R in testing; 11-12 LR8 cost model (all figures here are re-costed
to LR8), GEN graduation of 5 setups to Testing D/E/F, Gen sizing 3.8→1.8 buying power and 300 slots, account halt
120R→300R; 11-17 testing half-size lots (TSZ1); 11-19 C3-ROT family caps (6 GEN per account); 11-20 stop rounding;
11-23 burst brake; **12-02 ARENA-U2** (one rulebook: 1R = 0.125% equity, 400 slots, −2R per-setup stop everywhere,
−20R halt, SHOCK-V). 17 of the 29 DOWN-call days fall on or after 12-02 (the new rulebook); 19 of the 23 UP-call
days fall before it — the DOWN / UP comparison is partly an after / before 12-02 comparison.

## What happens next
Per PREREG a FAIL closes the lead: no re-cut, no other clock / threshold / subset, no field test asked for.
`shadow_log.py` (journal-only, run by hand, not wired to trading or workflows) can append the reading per session to
`reading_log.csv` (seeded 2026-09-01..12-31) if the record is wanted; its calls must not switch anything.

Files: `results.json`, `days.csv`, `days_graveyard.csv`, `per_setup.csv`, `spy_mom.csv`, `reading_log.csv`,
`sp3_reading.py`, `sp3_score.py`, `fetch_build.py`, `shadow_log.py`.

Educational only — not financial advice.
