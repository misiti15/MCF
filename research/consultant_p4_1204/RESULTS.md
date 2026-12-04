Educational only — not financial advice

# Consultant Part 4 — overnight 2026-12-04 → 12-05: results

Research + housekeeping only. Nothing in setups, exits, risk or config was changed. Plan: `PLAN.md`, written before any
result was seen.

**Data.** Live journals (runs.kind = 'paper') of all 10 `mcf-data*` branches, pulled 12-04 ~17:30 ET with gh api.
- Period: 2026-10-06..2026-12-04, 39,267 lots after the identical-signal de-dup; 26,254 outside the Graveyard.
- R after costs on the LR8 basis (`mcf.costs.cost_r_lr8`).
- Entry and exit times converted from UTC to ET.

**Rules in effect inside the windows** (`research/ledger.jsonl`):
| Dates | Rule |
|---|---|
| 10-23..12-01 | ST-A: no per-setup stop in the testing accounts |
| 11-12 | LR8 cost model; per-setup caps 10 → 30 (B-F), Gen 48 → 150 |
| 11-17 | TSZ1: half-size lots, per-setup cap 100 |
| 11-23 | Burst brake (30 entries / 10 min) |
| from 12-02 | ARENA-1201: −2R per-setup stop in A–H, Primary renamed Testing H |
| from 12-03 | HALT-SCALE-1202: no fixed −20R halt in A–H, LATCH-OPEN, 2.5R × setups backstop |

These matter most for the pile-up and stop numbers below.

**Configurations tried tonight (consultant): 37.**
- W1: 8 pre-registered + 2 baselines.
- Persistence study: 15, post-hoc.
- Step-1 check: 1.
- Open-lot cap: 4 caps × 3 windows, counted as 4.
- Day type: 2 label schemes.
- Late-long check: 1.
- Ops checks: 5 descriptive.

---

## W1. Walk-forward test of the candidate-group picking rule (reporting only)

**Method.** Each session, members are picked from non-Graveyard lots dated before that session only. Their lots that
day are then scored.
- Scoring starts 10-27, the first session with ≥ 5 eligible setups under today's rule: 28 sessions to 12-04.
- "Live now" is approximated as "traded in the 5 sessions before".
- The Graveyard-origin filter is not applied back in time.

The four rules:
- **R0 (today's card):** ≥ 20 trades, avg R w/o best day > 0, ranked by C20.
- **R1:** R0 + best-day share < 50%.
- **R2:** R1 ranked by the C3-BAR2 shrunk estimate (full record, not the non-overlap record).
- **R3:** R0 ranked by the shrunk estimate.

| Rule | N | Lots | Total R | Avg R/lot | Median day | Green days | Worst day | Total w/o best day | Day t |
|---|---|---|---|---|---|---|---|---|---|
| Every non-GY setup | – | 19,483 | −3,342.9 | −0.172 | −91.3 | 18% | −1,202.4 | −3,409.5 | −2.77 |
| R0 today's rule | 10 | 1,331 | **−291.6** | −0.219 | −3.67 | 39% | −199.0 | −322.6 | −1.41 |
| R0 | 5 | 878 | −218.4 | −0.249 | −2.24 | 29% | −164.0 | −248.3 | −1.27 |
| R1 + best-day share < 50% | 10 (= 5) | 260 | −57.0 | −0.219 | 0.00 | 14% | −36.9 | −73.9 | −1.29 |
| R2 R1 ranked by shrunk | 10 (= 5) | 260 | −57.0 | −0.219 | 0.00 | 14% | −36.9 | −73.9 | −1.29 |
| R3 R0 ranked by shrunk | 10 | 1,743 | −548.7 | −0.315 | −3.67 | 39% | −424.2 | −579.7 | −1.28 |
| R3 | 5 | 915 | −117.4 | −0.128 | −3.67 | 36% | −52.4 | −147.4 | −1.42 |

Without 11-25, the L3 blow-up day (pre-ARENA, no −2R stop in testing):
| Rule | Total R | Avg R/lot | Day t |
|---|---|---|---|
| R0 N10 | −92.6 | −0.086 | −1.33 |
| R1 / R2 | −20.0 | −0.092 | −0.79 |
| R3 N5 | −65.0 | −0.076 | −0.98 |
| R3 N10 | −124.4 | −0.107 | −1.51 |
| Every setup | −2,140.5 | −0.124 | −4.84 |

Since ARENA (12-02..12-04, 3 sessions, too few to judge): R0 N10 **+11.1R** on 87 lots; R1 / R2 +2.8R on 63 lots.

**Reading.**
1. **No rule is positive walk-forward.** Today's card shows a positive history only because it applies today's members
   back over the window: hindsight membership, stated on the card.
2. **Picked from records through the prior day, the group lost:**
   - **−0.22R per lot**, median day −3.7R, green on 39% of days.
   - That is only slightly better than the average setup (−0.17R per lot overall; −0.12 without 11-25).
3. **The best-day-share filter (R1) mostly empties the group.**
   - It held 0-3 setups on every day (0 on 13 of 28 days), so N = 5 and N = 10 are identical.
   - Per lot it lost the same (−0.219R). It "won" on total R only because it traded 80% fewer lots.
   - Not a pass. Because it empties the group, it is not a usable rule today.
4. **Ranking by the shrunk estimate (R3) did not help.** Better at N = 5, worse at N = 10. That is noise, not signal.
5. **Where R0's losses came from:**
   - L3-gap-slope-lowdist-FD −144.4R over 9 member-days, mostly 11-25.
   - MF2-open-rsimidhi-flowsell-FD −29.4R.
   - GEN-261027-07 −24.0R on its one member-day.
   - RW5-heat30-FD −22.7R.
   - 75 of 207 member-days had no trade at all.

**Persistence check (post-hoc, 7 weekly origins, 389 setup-weeks).** Each metric at the Monday was compared with the same
setup's next-week avg R per lot (rank correlation):
- C20 −0.006; avg R −0.023; avg R w/o best day −0.010; shrunk −0.008; best-day share +0.049; day t −0.040;
  w/o top-2 days +0.013; last-10-session avg R −0.028.
- Weekly means were +0.04..+0.08, positive in 4 of 7 weeks.
- **No record metric predicts next week.** This confirms PILEUP-1130 (rho −0.18..+0.02 live) and P5 of Part 3
  (30-trade records vs the next 30: Spearman 0.03).
- Setups with w/o-best-day > 0 lost −0.199R/lot the next week (1,835 lots), against −0.095R for setups with avg ≤ 0.
- Without the 11-23 week the order flips (−0.035 vs −0.098): a weak relative edge, still negative in absolute terms.

**vetted_book.json (PR #298, coordinator input) agrees** (as-of-Monday picks, Live, LR8):
| Book | Weeks | Total R | Green weeks | Day t | Detail |
|---|---|---|---|---|---|
| 30/15 | 4 (11-09..11-30) | −322.5 | 1 of 4 | −1.30 | −18.9 / +9.4 / −295.4 / −17.6; first-20-lots R −35.2 / +2.4 / −106.1 / −11.0 |
| 20/8 | 6 | −365.3 | 0 of 6 | −1.45 | — |

Both books stay negative without the 11-23 week.

**Why selection on the past live record does not carry forward** (plain words):
1. **The field is losing.**
   - Every non-GY setup together lost −0.17R per lot walk-forward.
   - Picking the "best" of a field with no rank persistence returns the field's average, minus regression to the mean.
2. **The records are short and carried by one or two days.**
   - Only 1 of today's 10 candidates has a best-day share < 50%.
   - On the full live record, **0 of 258 setups** have ≥ 15 active days, ≥ 60 trades, avg R > 0 and avg R w/o best
     day > 0 together.
   - A 20-to-40-trade record that is +0.3R per lot is mostly its best day. That day does not repeat on schedule.
3. **Pile-ups decide the totals.**
   - Pile-up days (one setup taking 20-90 lots of the same bet) make the big records and the big losses (11-25, 12-02
     RW7).
   - A setup's sign is driven by how its pile-up days fell, not by its per-signal edge. See W3 leak 1.
4. **Rules changed under the records:** ST-A, the cap changes and TSZ1 all fall inside the window. A record built under
   one rulebook does not transfer to another.

**What selection rule would work (honest answer):**
- None tested on live data does yet. The fix is longer, cleaner samples, not a cleverer ranking.
- The owner's path-to-live gate (W2) already asks for this: ≥ 15 active days and ≥ 60 trades on the regime-clean
  ARENA record, best-day share < 50%, day t ≥ 1.5, plus 4 frozen Virtual-Primary weeks.
- The best evidence-backed tweak is to score records under one governing cap (C10, from PILEUP-1130: never worse than
  per-lot, top 10 lost −0.12 vs −0.19R/lot the next week).
- Recommendation for the candidate card:
  - Keep R0 as the display rule (no churn).
  - Add a **walk-forward line**: "picked from records through the prior day: R / avg / median day since 10-27". The
    owner then sees the honest number next to the hindsight number. Housekeeping, reporting only.
  - Do not adopt R1/R2 as the group rule: they empty the group.

Code: `code/` (load.py builds the lot table; wf.py, persist.py). Outputs: `out/wf_days.csv`, `out/persist.csv`.
