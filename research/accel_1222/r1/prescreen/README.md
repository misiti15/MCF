# accel r1 / prescreen: can a pre-seat screen keep eventual-BAD setups out of the arena? (2026-12-22)

Educational only — not financial advice. Research only (no orders, config, rotation or rule change). Labels are **Live**
(run 1, LR8 R after costs, 10-06..12-21, accel/truth). Backtest features are **2-year backtest** (FAC1218 rerun, dates
cut at 2026-10-05). Screen features are **2-year screen** (Generator). Rule changes in the window: LR8 basis 11-12,
ARENA rulebook 12-02 (-2R per-setup stop everywhere); setups are pooled across them.

## Answer first: NOT FIRM. No screen passed the pre-registered bar.
The test part is 43 verdicted setups (35 BAD / 8 not-BAD, 1 GOOD). Each screen was scored once.

| screen | refused | BAD caught | not-BAD wrongly refused | Fisher p | live avg R kept − refused (≥30 trades) [95% CI] | verdict |
|---|---|---|---|---|---|---|
| S2 BT-SIDE: refuse longs, plus shorts with a 2-yr backtest ≤ 0 | 72% | 28/35 (80%) | 3/8 (38%), GOOD kept | 0.028 | +0.22 [+0.11, +0.34] | fails FPR ≤ 25% |
| S5 ridge model (fit part only) | 53% | 21/35 (60%) | 2/8 (25%), GOOD kept | 0.081 | +0.07 [−0.03, +0.18] | fails p, CI |
| S3 cost per trade > fit p67 | 23% | 9/35 | 1/8 | 0.39 | +0.10 [−0.08, +0.24] | fails |
| S1 refuse longs (peeked, contaminated) | 37% | 15/35 | 1/8 | 0.11 | +0.10 [−0.01, +0.21] | fails |
| S4 sibling live record ≤ −0.10 (new) | 9% | 3/35 | 1/8 | 0.85 | −0.04 | no skill |
| S6 GEN 2-yr screen valid < median | 16% | 5/35 | 2/8 | 0.89 | +0.03 | no skill (replicates FAC1218) |

**Fit part disagrees with the test part.** On fit (86 verdicted, 74 BAD / 12 not-BAD), S2 wrongly refused 8 of 12
not-BAD setups (p 0.19). [added] Pooled over both parts, S2 caught 89/109 BAD but refused 11/20 not-BAD (55%).
Kept setups were not-BAD 31% of the time, against 11% for refused ones (p 0.013). S2 has no parameters fitted on these
data, but it comes from FAC1218, which saw all of these setups.

## What it would have saved (test part, testing-account seat-sessions, Graveyard excluded)
Total seats for the 103 test setups: 2,492.
- **S2** refuses 1,462 seats. That is 779 seats on eventual-BAD setups, 106 seats on not-BAD setups, and the rest
  on setups with no verdict yet. The refused setups lost −1,208R live in the testing accounts.
- **S5** refuses 1,200 seats: 678 BAD, 73 not-BAD, −889R.

The seat savings look large, but this is mostly because ~84% of verdicted setups end BAD whatever you do. Refusing
setups at random at S2's rate would also catch ~72% of BAD. The real gain is the lift: refused setups were BAD 90%
of the time against an 81% base rate on test, and 88% against 86% on fit.

## Reading
- The only pre-seat signal that survives both parts is a weak one: shorts with a positive 2-year backtest beat longs
  and backtest-negative shorts. That is FAC1218's finding again, not a new one.
- It is useful as a QUEUE ORDER (who gets a seat first). It is not a gate. As a gate it refuses roughly a third to
  half of eventual not-BAD setups.
- With 8 (test) / 20 (all) not-BAD setups, one setup moves the error rate by 12.5 / 5 points. Expect the wrong-refusal
  rate to sit anywhere from ~25% to ~60%.
- What would help most is a 2-year backtest for every setup BEFORE seating. Today only 125 of 326 have one, and only
  for setups that already had 30 live trades. The backtest is the only feature with signal (shorts), and the
  Generator's 2-year screen has none.
- **Proposal for the owner, not applied:** use S2 as a seat-priority tiebreak for new GEN shorts vs longs. A gate needs
  ~2x more not-BAD setups before it can be judged.

## Files
PREREG.md (written before scoring, with disclosures: FAC1218 prior knowledge, a side-by-verdict peek), features.py ->
features.csv (326 setups, pre-seat only), score.py -> results.csv, meta.json, test_predictions.csv. _prior/ = FAC1218
inputs (bt_per_setup.csv etc., from the research branch @ origin/claude/charming-mccarthy-i3rhhr). Rebuild: `git -C
/home/user/MCF archive origin/claude/intraday-trading-system-witis4 config | tar -x -C _code; python3 -I features.py;
python3 -I score.py` (then delete _code).
Configurations: 7 screens (S0..S6), 1 ridge alpha, 1 split, 1 label rule, plus 1 [added] pooled view.
