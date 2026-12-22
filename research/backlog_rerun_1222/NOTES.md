Educational only — not financial advice

# BLR-1222 — backlog re-run: test desk + skeptic (GUILD-FIX option A)

Owner note (12-22, GUILD-FIX A confirmed): "Before dismissing it all, re-run all back-logged potential ideas to see if
anything is worth further discussion." Report only: no config, setup, exit, seat, rule, workflow, backlog, ledger or
Board change; no orders; no PR; no Alpaca calls (data came from this repo's release packs).

## Plain answer
1. **The backlog's 1,301 lines were all sorted.** 916 had already failed a recorded test, including 410 top-5
   execution tunes. 103 are already live or in testing. 115 sit on the rule-26 guardrail list, and 137 are not entry
   ideas or are blocked on data or the engine. That left **30 untested entry ideas**, and all 30 were scored.
2. **None of the 30 is worth a testing seat.** 282 configurations were scored on the 2-year screen with costs in:
   - 0 were positive on both the choice period (FIT) and the unseen period (CHECK).
   - Only 1 of 282 was positive on CHECK at all (+0.005R).
   - 26 of the 30 per-idea picks hit the pre-registered "really bad" line.
   - The typical config lost about −0.10R a trade, which is roughly the cost of trading with no edge.
3. **Classic patterns (ORB, flags, ABCD, ICT gaps, PSAR, Ichimoku, SuperTrend, Heikin-Ashi, VWAP reclaims, fib and
   value-area levels) do nothing after costs on 2 years of 1,200 names.** Most lose −0.09 to −0.12R per trade with
   day-clustered t from −5 to −14. That is a clear "no", not a "maybe".
4. **One near-miss to know about.** I08, the overreaction-fade long (buy a name sitting at its low after a wide-range,
   flat-net day, 10:30–15:00), is the only idea whose entry clearly beat random bars on the same symbol-days.
   - Margin over random: +0.43R on FIT and +0.31R on CHECK; both above the 95th percentile of 200 random draws.
   - Its own CHECK result was still −0.021R per trade (n 320, t −0.32), and FWD was −0.42R (n 14).
   - In short, it picks better bars on bad days but does not make money. Logged here, not proposed.
5. **Nothing needs an owner decision.** PROPOSALS.md lists **no admissions**. It names two things worth discussing: the
   earnings-blocked ideas, now that research/earnings_cal_1222 has a calendar, and the guardrail rows, which stay
   ask-first.

## How it was run
- **Triage:** `code/triage.py` sorts the lines automatically and `code/triage_final.py` applies the hand overrides, each
  with its reason. Output is in `inventory_final.csv` (every line with its status, source, whether it was ever scored,
  configs tried, bucket and reason) and `TRIAGE.md`.

  | bucket | lines |
  |---|---|
  | TESTED | 916 |
  | GUARD | 115 |
  | ACTIVE | 103 |
  | NOT-SETUP | 61 |
  | DESIGN | 41 |
  | SCORE | 30 |
  | DATA | 21 |
  | NON-INTRA | 7 |
  | ENGINE | 4 |
  | LOSER-COPY | 3 |

  Gates: mcf/research/backlog.py statuses, read as PARK1 (a gate miss = parked).
- **Engine (E2 2-year screen; no new simulator):**
  - Data: the 1-minute cache was restored from the repo's bars2y-* / bars-* release packs (`code/restore_cache.py`; 489
    sessions, 2024-09-16..2026-12-21, 1,226 lab symbols). Lab frames and context tables were rebuilt with the unchanged
    `research/history2y/build_frames.py --context`.
  - Entries and exits: `mcf.research.gates.lab_trades`. Lab geometries are t1s1 / t05s1 / t1s05 with 1R = 0.25 daily ATR.
    One trade per symbol-day, flat at 15:55.
  - Costs: production + time-of-day costs, plus the LR8 stop surcharge (max(2c, 4 bps)) and 1.2 bp borrow on shorts.
  - Universe: price ≥ $5, ADV20 ≥ $20M, shorts on easy-to-borrow names only.
  - Signals: `code/features.py`. Scoring: `code/score.py`.
- **Pre-registration:** `PREREG.md` was committed and pushed before any scoring (f23b5d4). It fixes 30 ideas, 282
  configurations and a try-count bar of t ≥ 3.36. Picks were chosen on FIT only (2024-10 and 2025-03..09). CHECK
  (2025-10-01..2026-11-04) and FWD (2026-11-05..12-21) were never used to choose.
- **`ADDENDUM.md`** (committed before scoring) records the changes made after the code audit:
  - 2025-03-03 is dropped, because its "prior session" is 2024-10-31 and that creates fake gaps.
  - The I30 beta no longer uses the return across the gap.
  - Labelled deviations kept as built: I01 is NR8/NR5, plus the I14, I24 and I29 details listed there.
- **Locked block:** 2024-11-01..2025-02-28 was never read. It is not in the packs, and this is asserted on bars,
  signals, frames and trades.
- **T2 (2023-01..2024-09):** not in this container, so the top-10 Tier A test is "not scorable" for every idea.

## Skeptic pass
- **Code audit by a separate skeptic agent:** no look-ahead in any of I01..I30.
  - Signals recomputed with the data cut at 16 intraday points on AAPL, SPY and MARA matched the full run on every code.
  - It found two data issues caused by the locked-block gap (fixed: A1, A2), a memory risk (fixed: A3) and minor spec
    loosenesses (labelled).
- **Random entries and a one-bar delay** (`code/skeptic.py`; same symbol-days, 200 draws), run on the three closest
  ideas:

  | pick | FIT avg / random median | pct | CHECK avg / random median | pct | CHECK one-bar delay |
  |---|---|---|---|---|---|
  | I08 overreaction-fade long t1s1 | +0.141 / −0.292 | 100% | −0.021 / −0.326 | 100% | −0.108 |
  | I04 red-to-green long (gap ≤ −2%) t1s1 | +0.184 / +0.092 | 99% | −0.126 / +0.132 | 0% | −0.041 |
  | I19 bull flag (1 ATR pole) long t1s1 | +0.084 / +0.178 | 0% | −0.300 / −0.016 | 0% | −0.148 |

  I04's FIT edge reversed on CHECK. I19 was below random on both periods. No pick reached the screen, so the leakage
  question never decides a verdict.

## Ranked table (all 30 ideas; E2 2-year screen, LR8-basis, R per trade after costs)
Full table with every column: `results/ranked.md`. All picks: `results/picks.csv`. Every configuration:
`results/configs.csv`.

Top 5 by CHECK avg:

| rank | idea | pick | FIT n / avg | CHECK n / avg (t) | CHECK w/o best day | T1 avg | FWD n / avg | verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | wi-overreaction-fade | long r ≥ 1.5 ATR, t1s1 | 256 / +0.141 | 320 / −0.021 (−0.32) | −0.036 | +0.051 | 14 / −0.417 | FAIL |
| 2 | wi-vwap-trend-etf | SPY/QQQ/IWM/DIA long b 0.2%, t1s1 | 475 / −0.019 | 768 / −0.098 (−2.01) | −0.104 | −0.068 | 94 / −0.009 | FAIL |
| 3 | wi-red-to-green | long gap ≤ −2%, t1s1 | 603 / +0.183 | 848 / −0.126 (−2.25) | −0.139 | +0.003 | 142 / −0.229 | FAIL |
| 4 | bdi-reddit-bull-flag-pole | long pole ≥ 1 ATR, t1s1 | 680 / +0.084 | 251 / −0.300 (−4.45) | −0.316 | −0.020 | 8 / +0.179 | FAIL |
| 5 | mh-1121-defensive-rs-weak-open (beta proxy) | long, t05s1 | 1,681 / −0.086 | 3,219 / −0.056 (−1.47) | −0.080 | −0.066 | 1,869 / −0.123 | REALLY BAD |

The other 25 ideas are all REALLY BAD, with CHECK between −0.059 and −0.131R. Across all 282 configs the medians are:

| side | FIT | CHECK | FWD |
|---|---|---|---|
| long | −0.087 | −0.106 | −0.116 |
| short | −0.153 | −0.098 | −0.034 |

## Caveats
- **Survivorship:** today's lab universe is applied to the past.
- **Engine limits:** the E2 exits are lab geometries on 5-minute bars, not the 1-minute bench10 engine with an account
  book, and ETB is a 2026 snapshot. Both limits make small edges harder to see, not easier.
- **Read with live context:** rule and config changes in the live system over this window (ledger) do not affect a
  2-year screen of new ideas. Backtests also predict live poorly (DECAY-1222, COMP1219), so a pass here would only
  have earned a T2 + 1-minute check, never a seat.

## Commits
- f23b5d4: pre-registration, inventory and triage (before scoring)
- 13ee913: addendum, code and final triage (merge commit; before scoring)
- results commit: see the git log on branch claude/charming-mccarthy-i3rhhr
