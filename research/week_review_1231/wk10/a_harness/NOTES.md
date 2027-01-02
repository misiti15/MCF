Educational only — not financial advice.

# WK-10 A — 09:35–09:45 decision-frame harness: result

**Verdict on the pre-registered bar: GO** (bar 1 met; all 3 states meet bar 2). **What the GO is worth, in plain words:
there is plenty of move left at 09:50, and the 09:45 state tells us WHO will keep moving (about 2× the control rate) —
it does not tell us WHICH WAY, and a plain 09:50 entry in the state's direction loses −0.10 to −0.15R after costs, the
same as the control.** So this is a go for a research item on "in-play at 09:45" primitives, not a setup.

Source: 2-year history bars (1-minute cache + the lab's 09:50 frame row), 466 sessions 2024-10-01..2026-12-03, locked
block never read, ~830 names / session (adv20 ≥ $95M, ≥ $5, ETPs out). R numbers = E2 2-year screen (lab t1s1 labels at
09:50, production + time-of-day costs — the LR8 research cost formula). Backtest only: no live trades, so no live window
and no ledger rule change applies. PREREG.md committed first (9c1243c12). Configurations: 3.

## Number 1 — what is left at the 09:50 price (bar 1: ≥ 40%)
| Pre-09:50 catalogue moves (13,345 = 57.3% of 23,300) | Value |
|---|---|
| **≥ 0.5 ATR left from the 09:50 price (move's own window)** | **77.7%** — MET (per session 77.7%; 97% of sessions ≥ 40%) |
| Median left (own window / 09:50→11:20 / 09:50→15:55) | 0.76 / 0.78 / 0.91 ATR |
| ≥ 1.0 ATR left (own window) | 26.2% |
| Share of the move already done by 09:50 (median) | 36% |
| By decision time 09:35 / 09:40 / 09:45 | 71.6% / 85.2% / 96.0% |
| By half (≤ 2025-12 / 2026) | 75.8% / 79.5% |
| Same-minute control names (either side, 09:50→11:20) | 11.1% reach 0.5 ATR; median 0.20 ATR |
| 09:50 entry in the move's direction, hindsight list (ceiling, not a setup) | +0.669R (win 86.5%) vs control −0.076R |

The 2-year catalogue agrees with Live (57.3% decided before 09:50 here vs 62.9% Live, REVIEW 12-31). The low Live
capture of these moves (3.8%) is therefore not "the move is over by 09:50": about two thirds of it is still ahead.

## Number 2 — the three 09:45 states (bar 2: hit ≥ 1.5× control, day t ≥ 2)
Hit = reaches 0.5 ATR from the 09:50 price in the state's direction by 11:20.
| State (names / session) | Hit | Control | Ratio | Day t | Stricter t (vs 1.5× control) | Wrong-way hit | Right − wrong (t) | R at 09:50, state direction | Control R | Day t of R | w/o best day |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 DRIVE-HOLD (23.4) | 29.0% | 12.3% | **2.36** | 20.9 | 12.3 | 26.9% | +2.1 pts (1.83) | −0.100R (n 10,914) | −0.100R | −4.6 | −0.107 |
| S2 GAP-HOLD (53.0) | 19.5% | 12.4% | **1.58** | 11.0 | 1.42 | 18.3% | +1.2 pts (1.15) | −0.149R (n 24,705) | −0.099R | −5.5 | −0.159 |
| S3 FAILED-PUSH (13.2) | 25.2% | 12.6% | **2.00** | 15.2 | 7.3 | 26.2% | −1.0 pts (−0.87) | −0.122R (n 6,156) | −0.100R | −5.9 | −0.127 |

All three meet the bar in both halves except S2 in 2026 (ratio 1.47); long and short sides agree (score_out.txt).
Best-day share is not defined (totals are negative). One-big-day is not the issue here: the hit-rate lift is on
446–465 of 466 sessions.

## Honest reading
- The bar compares a directional hit with an unconditional control, and the states pick names that are already
  moving. The pre-registered side check shows it: the wrong-way hit rate is as high as the right-way one (S1 +2.1
  points, t 1.83; S3 the reversal read is slightly worse than its opposite). This repeats KNOWLEDGE.md §4 ("who moves
  is visible, which way is ~1.2 : 1") one frame earlier, with a cleaner number.
- No state makes money entered at 09:50 (t1s1, costs in). S1 equals its control; S2 and S3 are worse.
- Not tested here (on purpose, 3 configs only): whether the 09:45 state adds anything over the 09:50 K6 mover score
  (movehunt_1127, lift 4–5×). That is the first gate of the follow-up.
- Cited, not repeated: opendrive_1127 (early ENTRIES 0 of 24), PK-B `bdi-tod-open-0935-simple` (30 configs negative;
  no new config run — the owner's PK-B answer does not exist yet), greenweek gapup (day type ≤ 0.08R).

## What ships
- `research/queue.jsonl`: `mech-0935-harness` → done.
- `research/backlog.jsonl`: new idea `mech-0945-inplay-primitives` (copy: BACKLOG_PROPOSAL.json). Proposal only —
  nothing is exposed to the generator (rule 26: no GEN output without a mechanism). Its gates: (1) beat a K6-matched
  control, (2) a direction mechanism named before any setup is built, (3) entries ≥ 09:50.
- Yardstick for later: post-09:50 capture of pre-09:50 moves (Live, now 3.8% vs 9.7% for later moves).

Files: PREREG.md, build.py, score.py, score_out.txt, results.json, BACKLOG_PROPOSAL.json.
