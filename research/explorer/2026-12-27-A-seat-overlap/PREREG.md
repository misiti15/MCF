Educational only — not financial advice

# A14 pre-registration: can we tell BEFORE seating a setup that it will repeat one we already run? (Explorer-A, 2026-12-27)

**Question.** From information available before a setup's first Live day (its rules, and its symbol-days in the 2-year screen), can we predict how
closely its Live daily results will move with those of another setup? Report only: no seat, cap, gate or rule change follows from this.

**Known before writing (not blind).**
- A1: Live daily mean-R correlation averages 0.25 inside a family (73 pairs, range about 0 to 0.55) and 0.00 across families (1,673 pairs), 12-02..12-22.
- A7: the 20 newest setups made 25 active days but only 5 net fresh ones.
- The Generator already skips a pick whose symbol-days overlap an enabled setup by > 60% (|A and B| / min, side ignored; roster checked on 2 sample months).
  Nobody has checked that number against Live.
- Counted, nothing scored: 8,722 pairs of older setups share >= 5 Live days; pairs with a setup new since 12-07: 267, but only **12 new setups** have >= 5 active days.
  No pair correlation, overlap or fit has been computed for this study.

## Data
- **Live**: `../2026-12-24-A-seat-use/data/` (paper, LR8 costs in, 2026-10-06..12-24, 57 sessions). Testing accounts; Graveyard left out of the main tests.
- **2-year screen**: every lab setup ever seated Live, run with its own module on lab frames rebuilt from the stored bar packs. First qualifying bar per stock-day, own exit geometry,
  production costs (screen costs, not LR8). Scored months: 2026-01..03, 2026-08, 2026-09-01..15. 2025-12 and 2026-07 are warm-up only.
  Locked block never read; the Apr-Jun and Sep 16-Oct 5 holdouts not used. No earnings blackout is applied (file not in the container). No profit claim is made from this data.
- Setups that are not `type: lab`, or have no config block now, can't be run on the frames. They are listed and left out.

## Definitions (fixed)
- **Live pair correlation** r = Pearson correlation of the two setups' daily mean R over days both traded, needing >= 5 common days; z = atanh(r), weight n - 3 (r clipped to +-0.95).
- **x1 signed overlap** = |A and B| / min(|A|,|B|) over symbol-days in the screen, times +1 same side, -1 opposite.
- **x2 screen correlation** = correlation of daily mean screen R over common days, shrunk by n/(n+10); 0 when n < 5.
- **x3 shared rules** = (Jaccard of the sets of columns the two setups' conditions use) x (window overlap / window union), times +1 same side, -1 opposite. Read from the rule text only.
- **Label baseline** = same family (`family` column; Generator setups: window + side), yes / no.

## Models (weighted least squares of z, intercept included, ridge penalty 1 on standardised inputs; no other tuning)
Label; Rule-60 (overlap > 0.60, side ignored, yes / no); Text (x3); Screen (x1, x2); **Both (x1, x2, x3) = primary**.

## Tests
- **P1, older setups:** setups first seated before 12-07, Live days 10-06..12-04. Cross-fit by setup: 5 random groups of setups (seed 1427); a pair is predicted only by a fit that saw neither
  of its setups. Score = weighted correlation of predicted and observed z.
- **P2, new arrivals (the real test):** "Both" fitted once on the P1 data, coefficients written to a file, then scored once on pairs with at least one setup first seated on or after 12-07,
  Live days 12-07..12-24.
- Uncertainty: bootstrap over setups (a pair counts by the product of its two setups' weights) and, separately, over sessions; the wider range is used. p: shuffle setup identities of the predictions, 2,000 times.
- **Power first:** before P2 is scored, simulate Live correlations with P1's coefficients as the truth at P2's real pairs and day counts, and state the chance of meeting bar B1.

## Bars
- **B1** P2 score > 0 with the 95% lower end > 0 and shuffle p < 0.05.
- **B2** P2 pairs with predicted correlation >= 0.20 show a mean Live correlation at least 0.15 above the rest, >= 15 flagged pairs from >= 5 new setups.
- **B3** P1: "Both" beats the Label baseline by >= 0.05 in score, lower end of the difference > 0.
- **B4** P2 slope of observed on predicted between 0.5 and 1.5.
- **PASS** = all four. **PROMISING** = B3 plus B1 or B2. **FAIL** = anything else. If the power for B1 is below 50%, a miss on B1 is written as "could not tell", not "no link".

## Described, no bar
- D1 **Ceiling:** how well does a pair's own earlier Live correlation (to 12-04) predict its later one (12-07..12-24)? No pre-seat forecast can be expected to do much better.
- D2 **The 60% rule:** Live correlation, Live same-stock-same-day share and blocked entries by band of screen overlap (0-20, 20-40, 40-60, 60%+). Is 60% where duplication starts?
- D3 **Same stocks, Live:** does screen overlap predict the Live overlap of stock-days (far less noisy than a correlation of 5-14 numbers)?
- D4 **Freshness:** for the arrivals of 12-07, 12-15, 12-17 and 12-21, predicted highest overlap with the seated book against the fresh share of their Live active days (A7's definition).

Planned configurations: 5 models x P1 + 1 x P2 + D1-D4 = 10. Everything else is labelled [added] and counted.

## Not allowed
No profit ranking, no early verdict on a setup, no cross-setup entry cap or gate proposal (rule 26), no Live per-setup filter, no locked block, no orders.
Rule changes in the window: ARENA 12-02 (0.125% size, -2R per-setup stop), halt scaling 12-03, lineup changes 11-16, 11-20, 12-07, 12-09, 12-10, 12-15, 12-17, 12-21; 12-24 is a half day.
