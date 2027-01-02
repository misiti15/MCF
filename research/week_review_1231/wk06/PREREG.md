Educational only — not financial advice

# WK-06 PREREG — Setup Generator tradability mask "TRAD1" (written 2027-01-02, before any masked run)

Source label for every number this mask produces: **2-year screen** (generator quick screen, open history only; the
locked block 2024-11-01..2025-02-28 is never read). Report only: seating keeps the CURRENT basis; the flag is OFF by
default; no live filter (PROT-19 / 20 / 22 / 32) is changed.

## The ONE configuration (no grid, no second variant; configs tried = 1)
A screen trade = the first qualifying 5-minute bar per symbol-day (unchanged). Under TRAD1 that first signal is
**dropped** (signal consumed, no later bar that day) when any of these holds at the signal bar:

1. **$5 minimum**: bar close < $5.00.
2. **Cost filter, EXACT** (same formula as `runner._realism`, limit 0.15R):
   (2 × ($0.01 + 1 bp × price) + $0.02) / stop distance > 0.15, stop distance = 0.25 × daily ATR × the geometry's stop
   (1.0 for t05s1 / t1s1 / hold / holdtr, 0.5 for t1s05 / t05s05).
3. **Spread, PROXY** (GW17 model, research/bdi/greenweek_0102/gates/spread_model.json, coefficients frozen as fitted
   on Live quotes 12-02..12-15): predicted median spread exp(mu) > min(30 bp, 25% of the stop distance in bp).
   Inputs: bar close, the panel's point-in-time adv20 (the fit used a static ADV), time of day.
   Known quality: AUC 0.756, over-blocks (predicted pass 71% vs actual 81%).
4. **Easy-to-borrow, PROXY, shorts only**: the symbol is not `shortable AND easy_to_borrow` in `data/universe.csv` as it
   stands at run time (one snapshot = hindsight; GW17 called this proxy weak).

Kept trades are scored on **LR8-basis R**: screen R minus the A10/B3 top-up
((1.4 bp for shorts | 0.2 bp for longs) + 3 bp on stop fills) / (0.25 × ATR in bp); stop fill = R ≤ −stop (every
holdtr trade counts as a stop fill, as in A10). Train / valid expectancy, day-clustered t, trades per day (1..40 for
tier 1, on kept trades), up / down session expectancy and the score all use the kept trades and LR8 R. Excess over
random keeps the engine-cost R against the unmasked same-minute baseline. Tier-1 rule, score formula, ranking, overlap
rule (on the UNMASKED signal symbol-days, same as today), `--min-long` and batch size are exactly the current ones.

## What is printed (next 2 batches)
Both pick lists side by side in the seat-fill note: current basis (seated) and TRAD1 basis (not seated), each pick
with side, PROT-17 family tag (ORB-fail trigger), and for seated picks the pre-live Session replay signal-days by SPY
day type (mcf/report/daytype.py: 09:50 → close, up / flat / down; weight 0, record only).

## Forward bar (owner's later decision; scored ONCE after both batches reach 10 sessions)
Masked-basis picks vs current-basis picks, on **Live**:
- blocked share of signals in the first 10 sessions at least **15 points lower**, AND
- share of picks that signal within their first 3 sessions **≥ 50%** (this week: 3 of 17).
Live avg R w/o best day, best-day share, day t and avg R w/o top 2 days are reported beside it, not used as the bar
at these reps. Only picks that are actually seated have a Live record: a masked-only pick has none unless the owner
seats it, so the bar is scored on seated picks that are ALSO on the masked list vs seated picks that are not.

## Caveats written before the first run
- Masking removes losers, so the masked tier 1 looks better on the screen **by construction**. Screen numbers under
  TRAD1 are never evidence of edge.
- GW17 (2-year backtest): the exact cost filter carries nearly all the gate lift (+0.029R of +0.030R); the spread
  proxy adds ~0 and over-blocks; the borrow proxy is weak. So TRAD1 is expected to act mostly through rule 2 and LR8.
- A10: a pick's screen score showed no visible link to its Live result (corr 0.01, 110 picks). TRAD1 is a reps /
  tradability fix, not an edge claim.
- Switching the pick basis, `--min-long` and the PROT-17 ORB-fail question are OWNER cards (research/week_review_1231/cards/WK-06-*.json).
