# PILEUP-1130: how to weight pile-up days in setup records

*Educational only — not financial advice.* Research only. No config, setup, account, assignment or ledger change, no
orders, no Alpaca calls, no secrets.

- **Pre-registration:** `PREREG.md` (sha256 in `PREREG.sha256`), pushed as commit d21be6aab9 before any scoring.
- **Live data:** closed trades of every non-Graveyard account, run 1, LR8 R after costs, identical signals counted once
  (the leaderboard's `footrace.live_trades` basis, plus the entry minute: `live_load.py`), 2026-10-23..11-27.
  That is 18,007 lots, 217 setups and 1,682 setup-days. 11-30 was in session and is left out.
- **Bench data:** the SOLO-1130 engine (bench10 signals + 1-minute exits) for its 29 frozen candidates, rebuilt for T2
  (2023-01-03..2024-09-13, 427 sessions, 469 symbols; `engine.py ctx2 / t2`). RAW signals with no slot or per-setup cap,
  so each setup runs on its own. bench10 `add_r` costs. 33,681 lots. T2 is the one block that is out of sample for
  every candidate. The locked block 2024-11-01..2025-02-28 was never read.
- **Configurations:** 58 pre-registered + 39 post-hoc (11-25-removed rerun 28, day-rule comparison 3, cap effect 8) = 97.
  The cumulative count goes from about 9,985 to **about 10,082**.

## Rule changes inside the live window (`research/ledger.jsonl`)
These change how many lots a setup could take in a day, so read the results with them in mind:

| Date | Change |
|---|---|
| 10-23 | ST-A: no per-setup daily stop in Testing / Gen |
| 10-26 | GX2: Gen per-setup cap 16 → 48 |
| 10-30 | CF: cost filter in Testing |
| 11-12 | LR8 cost model; Testing B-F per-setup cap 10 → 30; Gen per-setup cap 48 → 150 |
| 11-17 | TSZ1: Testing A-F half-size lots, 2× slots, per-setup cap 100 |

Pile-up days became possible, and larger, after 11-12 and 11-17. Part of what looks like a setup's "pile-up habit" is
the account cap it ran under.

## The answer in plain words

1. **Keep pile-up days in the record, at a uniform governed weight. Do not drop them and do not count each day once.**
   - The fairest view found here scores every setup as if all accounts had the same limit of **10 lots per setup-day**
     (method C10: the first 10 lots by entry time, avg R × n / (n + 20)).
   - It is the only method that was never worse than today's per-lot ranking (A), in either dataset or on either target.
   - Live, it beat A at all 4 weekly origins on both targets. The mean rank correlation gain was +0.056 (SE 0.021) on
     T-ALL and +0.053 (SE 0.012) on T-CAP.
   - Live, its top 10 lost less the next week: −0.12R a lot against −0.19R for A.
   - On the bench it was +0.031 / +0.014 rho ahead of A. That is not significant.
2. **Be honest about the limit: no weighting predicts well.** The bar was not met.
   - The mean Spearman between a method's ranking and the next 1-2 weeks' results is −0.18 to +0.02 live and −0.01 to
     +0.11 on the bench.
   - Top-20 hit rates are 28-34%. The top 10 of every method lost money in the next period, live and on the bench.
   - Under the pre-registered rule no method beats A on both datasets, so there is **no clear winner**:
     - live, C10 is +0.050 / +0.047 (just under the 0.05 bar on T-CAP);
     - on the bench, B2 (daily R clipped to ±2R) is +0.086 / +0.076, but live it is worse than A (−0.06 / −0.08).
   - The recommendation of C10 is a judgement on top of that verdict. C10 is never worse, it is the most consistent, and
     it equals "the same governing rules for all setups".
   - Live records of 1-5 weeks do not rank setups reliably whatever the weighting. Sample length matters more than the
     weighting.
3. **Methods that did worse.** Counting each day once (B1) was the worst live (−0.12 / −0.18 rho). Dropping pile-up days
   (D) was no better than A. The flaw penalty (E: pile-up losses count, pile-up wins do not) was no better than A.

## Is pile-up a stable setup flaw?

**Partly. The habit is stable; the outcome is not.**

The tendency to pile up is a stable trait of a setup:

| Measure | Live | Bench T2 |
|---|---|---|
| Pile-up rate, first half vs second half (rho) | 0.28 | 0.67 |
| Chance of a pile-up next period, after one before | 39% (of 44) | 33% (of 287) |
| Chance of a pile-up next period, with none before | 14% (of 432) | 3% (of 288) |

Whether a pile-up day loses is not a setup trait. It follows the day:

| Measure | Live | Bench T2 |
|---|---|---|
| Lost on the next pile-up, after losing on a pile-up before | 60% | 57.5% |
| Lost on the next pile-up, with no pile-up loss before | 62% | 62.5% |
| Pile-up R per lot, half vs half (rho) | 5 setups only | −0.04 |
| Pile-up day has the same sign as most pile-ups that date | 67% | 74% |

- Live, 2026-11-25 alone is −997R of the −1,276R on pile-up days, and the top 3 dates hold 56% of pile-up lots.
- On the bench, pile-ups are spread over 118 dates (the top 3 hold 20%).

Pile-up days are somewhat worse per lot than the same setup's other days:

| Measure | Live | Bench T2 |
|---|---|---|
| Setups whose pile-up days are worse than their other days | 60% (of 57) | 65% (of 17) |
| Median gap, R per lot | −0.11 | −0.04 |
| R per lot, pile-up days vs other days | −0.251 vs −0.148 | n/a |

- **Reading.** The owner's "flaw" idea holds for exposure: a setup that fires 30-100 times on one day lacks a built-in
  limit, and it keeps doing so. It does not hold for the outcome: which pile-up days lose is mostly the market day.
- So the habit should count against the setup through exposure (the cap), symmetrically for wins and losses.
- A separate verdict on pile-up outcomes would mostly score market noise.
- The leaders show the other side. Most of today's top 25 made their R on pile-up days rather than lost it:
  - GEN-261022-05: +121R on 1 pile-up day, −21.8R on all its other days;
  - GEN-261020-09: +105R on pile-up days, −29R on the rest;
  - L3-gap-slope-fromopen-FD: +67R on pile-up days, −34R on the rest.

## Recommended leaderboard "true metrics" (proposal only; nothing in `mcf/` changes here)
- **Rank metric: capped score (C10).** It uses the first 10 lots per setup-day by entry time:
  avg R × n10 / (n10 + 20), LR8 after costs. Same shrink as today.
- **Displayed beside it:**
  1. Avg R, all lots as traded (today's number).
  2. Pile-up days (count).
  3. Pile-up lot share: lots on pile-up days ÷ all lots.
  4. **Flaw score**: signed R on pile-up days.
  5. R without pile-up days.
  6. The existing "Avg R w/o best day" and the `1 day` tag.
  7. The rule-change note for the window.
- **A "piles up" tag** when the setup has ≥ 2 pile-up days, or pile-up lot share ≥ 50%.
- **Pile-up day rule (simple):** a setup-day is a pile-up day when its lots are more than 20 **and** more than 3× that
  setup's median lots per traded day. The median is taken over the setup's record.
  - Live it flags 84 of 1,682 setup-days (5.0%) holding 28% of lots, on 21 dates. Those days lose −0.251R a lot,
    against −0.148R on all other setup-days.
  - The plain "> 20 lots" cut flags 232 days and 62% of lots. That catches the normal days of high-volume setups, so
    its gap is smaller (−0.201 vs −0.138).
  - The median rule cannot flag a setup whose whole record is one day. NM-RWN5-WB3 had 32 lots on its only day. The
    C10 cap handles that case anyway (rank 6 → 61).
- **Board preview** (`out/board_preview.csv`, live to 11-27, ≥ 20 lots): 20 of today's top 25 stay in the top 25 on C10.

  | Setup | Rank today | Rank on C10 |
  |---|---|---|
  | **Fall** | | |
  | GEN-261022-05 | 2 | 49 |
  | GEN-261027-10 | 10 | 117 |
  | NM-RWN5-WB3 | 6 | 61 |
  | NM-RWN5 | 11 | 55 |
  | L3-gap-slope-fromopen-FD | 19 | 36 |
  | **Rise** | | |
  | GEN-261020-10 | 22 | 2 (its flaw score is −45R; 1 pile-up day lost what the others made) |
  | GEN-261021-04 | 17 | 3 |
  | GEN-261023-02 | 28 | 4 |

## A uniform per-setup daily lot cap across ALL accounts (proposal only)
- **It would make records comparable.** Every setup's record would be built under the same limit.
- Today Primary has 30 per setup plus a −2R latch. Testing has 100 per setup and no stop since 10-23, and Gen has 150.
- On the cap's effect on results, read it plainly: **a cap makes records comparable, but it is not a remedy.** It does
  not raise the edge per lot.
- Effect of a cap of 10 per setup-day (`out/cap_effect.csv`):

  | | Live 10-23..11-27 | Bench T2 |
  |---|---|---|
  | Lots kept | 45% | 61% |
  | Total R | −3,154R → −1,264R | −3,020R → −1,959R |
  | R per lot | −0.180 → −0.161 | −0.090 → −0.095 |
  | Setups whose avg R moves | 58 better, 61 worse (of 124 touched) | 10 better, 7 worse (of 22 touched) |
  | Median change per touched setup | −0.003R | +0.004R |
  | Biggest single setup change | −0.66R / +0.53R | −0.10R / +0.08R |

- The R saved comes from taking fewer lots. It does not come from better lots.
- **Owner trade-off.** A cap of 10 cuts the exposure of high-volume setups only; low-activity setups are untouched, so
  playing-time rules are not affected. It does reduce how much any one setup shows on a good market day.
- A milder cap (20-30) keeps 63-74% of live lots with the same per-lot picture.
- Any live change needs a ledger entry and goes outside market hours.

## Post-hoc (not pre-registered)
- **With 11-25 removed:**
  - C10 is still the best rank metric: +0.066 / −0.001 rho against A +0.018 / −0.049.
  - Its top 10 next-period avg R is −0.088 against −0.139 for A.
  - Per-day weighting (B1 / B2) is still worse than A live.

## Files
- **Scripts:**
  - `live_load.py`: the live loader
  - `wf.py`: methods, walk-forward and stability
  - `paired.py`: paired difference against A
  - `posthoc_live.py`
  - `board_preview.py`
  - `capfx.py`
- **Outputs (`out/`):**
  - `*_wf_summary.csv`, `*_wf_cells.csv`, `*_wf_setups.csv`
  - `*_stability.json`
  - `paired_vs_A.csv`
  - `board_preview.csv`
  - `cap_effect.csv`
  - `live_posthoc_ex1125_summary.csv`
  - console `.txt` files
- **Rerun (cwd = repo checkout, WORK = scratch):**
  1. `PYTHONPATH=. python research/pileup_1130/live_load.py WORK/live_et.parquet`
  2. `python research/solo_1130/engine.py WORK ctx2`, then `python research/solo_1130/engine.py WORK t2`
  3. `python research/pileup_1130/wf.py live WORK/live_et.parquet OUT`
  4. `python research/pileup_1130/wf.py bench WORK/trades_t2.parquet ETB OUT`, with ETB = any `etb_rate.parquet` from
     earlier work

*Educational only — not financial advice.*
