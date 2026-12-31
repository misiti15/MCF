Educational only — not financial advice

# KM-03 — skeptic, leaks and data lens (2026-12-31)

**The verdict FAIL stands and no look-ahead was found. Two readings beside it do not stand as written.**
(1) The 24-column primaries lose to the geometry + cost control only because of two columns (side × SPY drift):
without them both primaries equal the control exactly, so the honest wording is "nothing beyond geometry + cost",
not "state columns hurt". (2) The control's own "skill" (W3) is mostly the cost of getting in: refund the move from
the decision's reference price to the fill and three quarters of its rank skill is gone, and outside the
Graveyard journal its R gap is not distinguishable from zero.

Every number is **Live** (paper fills), R after LR8 costs (`trades.meta` basis), out of sample (OOS) 36 sessions
2026-11-04..2026-12-24, 8 walk-forward folds by session date, 1,576 (setup, session) cells of 5+ lots / 31,301
lots; day t = t of the per-session value. Rule-change context: ARENA from session 2026-12-02 sits inside the OOS
window (19 sessions before, 17 from); LR8 costs effective 2026-11-12 (LR8 basis on every row; rows before that
date are re-costed by the model, rows from it keep the booked cost). Research only, report only.
**A within-setup score is never a live per-setup filter (rule 26 STOP2); nothing below is one or proposes one.**
Script `skeptic_leak.py` (this folder); numbers in scratch
`/tmp/claude-0/-home-user-MCF/7797cdf6-46b3-5937-af25-612b7766e19a/scratchpad/km03/skeptic_leak/*.json`.
No Alpaca request was made (bar cache only); no session after 2026-12-24 and no locked-block row was read.

Words: ρ_d = lot-weighted rank correlation of score and R inside cells, per session; ρ° = the same with entry
order taken out (Addendum A1); G_d = top quarter minus rest inside the cell, R per lot; G° = its order-neutral
form. "w/o best / top 2" = the mean without the best one / two sessions; "share" = best session's share of the
sum (n/a when the sum is not positive).

## 1. Corrected / added headline numbers (mine win where they differ)

| item | analysts | mine | holds? |
|---|---|---|---|
| W1 ρ_d | +0.0183 (t 1.40) | **+0.0183 (t 1.40)**, own re-fit, largest per-lot score difference 0.0 | same |
| W2 ρ_d | +0.0228 (t 1.92) | **+0.0228 (t 1.92)**, own z-score code (training rows only), difference 0.0 | same |
| W3 ρ_d / G_d | +0.0427 (t 4.51) / +0.030R (t 2.49) | **the same**, own re-fit, difference 0.0 | same |
| Verdict | FAIL | **FAIL** (leg 1 raw: W1 t 1.40, W2 t 1.92; legs 2, 3 fail) | same |
| W1 without the 2 SPY columns (post-hoc) | not run | ρ_d **+0.0443 (t 3.66)**; w/o best / top 2 +0.0393 / +0.0354; ρ° +0.0494 (t 4.28); G_d +0.020R (t 1.11; +0.013 / +0.005; share 38%); minus W3: ρ_d +0.0016 (t 0.14), G_d −0.010R (t −0.55) | cannot change the verdict |
| W2 without the 2 SPY columns (post-hoc) | not run | ρ_d **+0.0434 (t 4.13)**; +0.0395 / +0.0357; ρ° +0.0491 (t 5.01); G_d +0.028R (t 2.13; +0.023 / +0.018; share 21%); G° +0.034R (t 2.95); minus W3: ρ_d +0.0007 (t 0.06), G_d −0.002R (t −0.13) | cannot change the verdict |
| "State columns add nothing and hurt" (A finding 1) | W1 − W3 −0.024 (t −1.75) | the whole deficit is `spy_vs_open` + `spy_vs_0950`; with them out the difference is +0.001 | **reworded** |
| W3 ρ_d on R before the LR8 cost model | C: "about half survives" (single columns) | fitted W3: **+0.0349 (t 3.66)**, G_d +0.027R (t 2.30; +0.024 / +0.021; share 15%): 82% / 91% survive | corrected |
| W3 with the entry slip refunded (R from the reference price, before costs) | not run | ρ_d **+0.0111 (t 1.17)**; +0.0067 / +0.0028; ρ° +0.0181 (t 2.05); G_d +0.013R (t 1.18; +0.009 / +0.006; share 33%) | **W3 weakened** |
| W3 outside the Graveyard journal (19,394 lots, 1,028 cells) | A: ρ_d +0.032 (t 2.69) | same ρ_d; **G_d +0.021R (t 1.25**; +0.015 / +0.009; share 30%); G° +0.026R (t 1.55) | **W3 gap weakened** |
| Whole-window shuffled-label null for W3 | not run (N1 is W1 only) | 20 refits: ρ_d mean +0.002, sd 0.0077, max +0.021; G_d mean 0.000, sd 0.0103, max +0.024; W3 is 1st of 21 on ρ_d, ρ°, G_d, G° | W3 is not noise |
| MDE (A: ρ_d 0.018, G_d 0.032R from random scores) | | re-fit nulls are wider than random scores: sd of the 36-session mean 0.0077-0.0107 (ρ_d), 0.010-0.015R (G_d) → MDE about **0.022-0.031** and **0.030-0.044R** | still under the +0.05R bar, by less |

Top groups stay negative on every score, variant included (descriptive, setup mix differs; avg R / w/o best day /
w/o top 2 days / best-day share / day-clustered t; 8,018 lots, 36 sessions): W1 without SPY −0.124 / −0.127 /
−0.131 / n/a / −3.64; W2 without SPY −0.125 / −0.132 / −0.137 / n/a / −2.82 (analyst A: W3 −0.115 / −0.126 /
−0.132 / n/a / −2.75).

## 2. Claims

| # | claim | result | numbers |
|---|---|---|---|
| 1 | Verdict FAIL: leg 1 holds for neither primary | **HELD** | exact reproduction with my own engine and my own re-fits (W1, W2, W3: per-lot difference 0.0; analyst B's blind scores equal A's to 1e-16) |
| 2 | No feature uses post-entry information | **HELD** | deletion test: bar features rebuilt after deleting every later bar (cuts 10:30 / 12:00 / 14:00; 11,692 / 30,809 / 42,214 lots) and every later daily bar (4 sessions, 3,495 lots): largest difference 0.0, no missing-pattern change; feature bar end > entry on 0 rows; `spy_vs_0950` present before 09:50 on 0 lots |
| 3 | Entry-time quote fields come from `signals.info`, never `trades.meta` | **HELD** | dataset `spread_bps` / `stop_cost_r` equal the signals row on 47,819 of 47,819 lots (3 have no row); one submitted signals row per order, 0 orders with two different `info`; signal row written before the fill on every lot (median 56 s, 1st percentile 11 s). In these journal heads `trades.meta` still carries the quote on all but 3 lots and agrees with `signals.info` on all 47,819, so the v0 rewrite leak is not present here either way |
| 4 | Folds, purge, date fence | **HELD** | 8 folds, train ends 2 sessions before the test block starts, last training exit before first test entry in every fold (24 lots are held overnight; none crosses a purge); dataset and bars end 2026-12-24; my journal read is SQL-fenced to 2026-10-06..2026-12-24 |
| 5 | Setup means / z-score statistics use training rows only; scoring uses no estimated mean | **HELD** | stored m(setup) vs a training-only recompute: difference 0.0 in all 8 folds; my own W2 transform from training rows reproduces `s_w2` with difference 0.0 |
| 6 | Missing values do not encode the outcome inside cells | **HELD** | no cell has a mix of missing and present for any of the 24 inputs except `or_pos` (5 lots, 4 cells). `stop_cost_r` (48.6% missing OOS) and `tgt_r_dec` (29.4%) are constant inside every cell. The builder's "missing flag carries a date" is too simple: it is mixed in all 36 OOS sessions (23%-87%) and is a setup / account flag. W3 without `stop_cost_r` is not weaker (row V1 below) |
| 7 | Cost basis does not move the result | **HELD** | on the v2 basis W1 +0.0183 (1.40), W2 +0.0228 (1.92), W3 +0.0427 (4.51); multi-part exits dropped (348 lots): +0.0192 / +0.0228 / +0.0432; sessions before 2026-11-12 dropped (30 sessions): W1 +0.0096 (0.70), W2 +0.0216 (1.58), W3 +0.0437 (4.01) |
| 8 | Price basis | **HELD** | split-repaired lots dropped (77): W1 +0.0182, W2 +0.0228, W3 +0.0429 |
| 9 | Whole-window shuffled-label re-fit of the primaries (own seeds, 10 each) | **HELD, thin** | W1 null mean +0.0039, sd 0.0107, max +0.0164 → real +0.0183 is 1st of 11 but only 1.3 null sd above the null mean; W2 null mean +0.0036, sd 0.0083, max +0.0156 → 2.3 null sd. On G_d both sit inside the null (W1 10th of 11, W2 7th of 11) |
| 10 | Permutation audit finds no leak-sized feature (A finding 3) | **HELD** | W1, permuted within session: `spread_bps` 0.018, `stop_pct_dec` 0.012, `ret5d_prior` 0.011 (the third is new; A's draw had it under the line); within cell: `spread_bps` 0.019, `stop_pct_dec` 0.011, and `spy_vs_0950` −0.011 (ρ_d RISES when it is shuffled, claim 14). W3: `stop_pct_dec` 0.026-0.028, `spread_bps` 0.025. Nothing near the v0 leak (+0.6). All three are decision-time fields (claims 2-3) |
| 11 | The negative link of decision-time scores with `slip_r` is cost arithmetic, not look-ahead (A finding 3) | **HELD** | inside cells `spread_bps` ranks with `slip_r` at +0.194 (t 21.0) and `stop_pct_dec` at −0.063 (t −5.7); the scores see only those. `slip_r` itself is positive (against the trade) on 63% of lots, median +0.036R |
| 12 | "The fill is not known at the decision" (PREREG 5, 11) | **WEAKENED** | the paper fill equals the quote stored in `signals.info` (ask for a long, bid for a short) on 69.3% of lots (67.4% OOS) and is within 1 cent on 86.4%; the reference price is a bar close about 1.3 minutes old and sits inside that quote on only 34%. The "fill-built" five are mostly quote-built, so W5 (ρ_d +0.032, t 2.53; G_d +0.003R) is close to a decision-time fit, not a look-ahead one |
| 13 | W3 "is the only score that ranks" (A 1, C idea 1) | **WEAKENED** | not noise (claim-9 form: 1st of 21, 5.2 null sd) and not the LR8 model (82% of ρ_d before costs). But (a) with `spread_bps` and `stop_cost_r` out it is +0.019 (t 2.23), G_d +0.021R (t 1.76): more than half is the quote's spread; (b) on R measured from the reference price it is +0.011 (t 1.17): the rest is mostly the reference-to-fill move, which in R is larger for wide spreads and tight stops; the partial rank correlation given `slip_r` is +0.036 (t 3.89), so the two reads bracket it at a quarter to four fifths surviving; (c) non-Graveyard G_d +0.021R (t 1.25). What W3 ranks is how expensive a lot is to get into, per R of stop |
| 14 | "State columns add nothing and hurt" / W1 lost to its own 8-column subset (A 1, C idea 3) | **BROKEN as worded** | the deficit is two columns. Permuting `spy_vs_0950` inside sessions RAISES W1's ρ_d by 0.009 and G_d by 0.035R. Re-fits without the two SPY columns: W1 +0.044 (t 3.66), W2 +0.043 (t 4.13), each equal to W3 (paired +0.002, t 0.14; +0.001, t 0.06). So the other 14 state columns add nothing to geometry + cost and take nothing away |
| 15 | Shared-tape fault (C finding 5: "small; changes no leg") | **CONFIRMED, not small** | side × SPY drift as a score inside cells: ρ_d −0.114 (t −9.98), G_d −0.136R (t −7.71); order-neutral −0.075 (t −8.25), −0.085R (t −4.91). It is what holds W1 at t 1.40. Post-hoc, with the SPY columns out, leg 1 would hold raw and order-neutral for both primaries, leg 2 would fail (difference zero) and leg 3 would fail (G_d +0.020R / +0.028R against the +0.05R bar): the word would be **FAIL (mechanical)** instead of FAIL. The registered verdict is not changed by a post-hoc fit |
| 16 | Entry-order (latch) effect "appears only from ARENA" (A finding 2) | **WEAKENED** | it is a Graveyard-journal effect: B1 ρ_d +0.054 (t 3.69; w/o best / top 2 +0.050 / +0.046), G_d +0.047R (t 2.19; +0.040 / +0.032; share 18%) on Graveyard lots (11,907 lots, 548 cells) vs +0.007 (t 0.43), +0.001R (t 0.03) on the other 19,394. W1's rank skill has the same split: +0.039 (t 2.35) Graveyard, +0.006 (t 0.44) elsewhere |
| 17 | Twins do not carry the result | **HELD** | one lot per twin group: W1 +0.022 (1.80), W2 +0.020 (1.77), W3 +0.045 (5.38), W3 G_d +0.043R (t 3.22; +0.038 / +0.033; share 14%); lots without any twin: W1 +0.024 (1.99), W2 +0.022 (2.00), W3 +0.049 (5.89). Same symbol, setup and session in two accounts within 2 minutes (the HH:MM key cannot merge them): 55 lots, none in the OOS window |
| 18 | Special exits / reconcile-closed lots | **HELD** | only stop / target / flatten exits (1,826 lots dropped): W1 +0.020 (1.50), W2 +0.027 (2.29), W3 +0.047 (4.74); journal excursion field empty (reconcile-closed proxy; 1,284 lots in the window, 155 in the OOS window) dropped: +0.019 / +0.023 / +0.043 |
| 19 | First lot per (setup, symbol, session) | **HELD** | W1 +0.019 (1.48), W2 +0.024 (2.07), W3 +0.044 (4.68) |
| 20 | G_d minimum detectable effect is under the bar, so leg 3 is not a sample-size miss | **HELD, thinner** | see section 1: 0.030-0.044R with the re-fit null sd instead of 0.032R |

W2's t of 2.29 (claim 18) and 2.07 (claim 19) are robustness lines, pre-declared as unable to upgrade; they show
how close to the line W2 sits, nothing more.

## 3. What the SPY columns do (the one finding that changes how the result reads)

Inside a (setup, session) cell every lot shares one SPY path. A lot entered while SPY is stretched in the lot's
favour has, against its cell-mates, less of that path left; so "with the tape so far" ranks BELOW its cell-mates
by construction of the comparison (C measured the same sign flip: −1.08R inside cells, +0.80R between a setup's
sessions). The fits learn the between-session sign from the training window and are marked down inside cells:

| score | ρ_d (t) | ρ_d given `spy_vs_0950` (t) | fit without the SPY columns: ρ_d (t), G_d (t) |
|---|---|---|---|
| W1 | +0.018 (1.40) | +0.034 (2.65) | +0.044 (3.66), +0.020R (1.11) |
| W2 | +0.023 (1.92) | +0.038 (3.63) | +0.043 (4.13), +0.028R (2.13) |
| W3 (has no SPY column) | +0.043 (4.51) | +0.042 (4.90) | — |
| W4 state only | +0.013 (0.92) | +0.022 (1.67) | not run |

Without-SPY fits by half (before / from ARENA): W1 ρ_d +0.024 (1.67) / +0.067 (3.55), G_d +0.002R (0.13) /
+0.039R (1.26); W2 ρ_d +0.023 (1.82) / +0.067 (4.20), G_d −0.006R (−0.39) / +0.066R (3.38). Non-Graveyard lots:
W1 +0.032 (2.03), W2 +0.037 (2.78); twins collapsed: +0.048 (4.27), +0.042 (4.18).
This is not a leak (the columns are point-in-time) and it is not a reason to read tape columns "the other way":
the comparison group is only known after the session. It is a fault of scoring lots entered at different times
of one session against each other, the same family as Addendum A1, and it applies to v0-v2's inside-setup side
lines too. Acting on a session's tape would be a day-type switch (rule 26, ask first); nothing is proposed.

## 4. Stricter-input re-fits (post-hoc, counted, decide nothing)

| variant | ρ_d (t) | w/o best / top 2 | ρ° (t) | G_d (t) | w/o best / top 2 | share | before / from ARENA ρ_d |
|---|---|---|---|---|---|---|---|
| V1: W3 without `stop_cost_r`, clock from the signal row (7 columns) | +0.052 (5.10) | +0.048 / +0.044 | +0.058 (5.47) | +0.040R (3.24) | +0.034 / +0.030 | 17% | +0.026 (2.92) / +0.082 (4.83) |
| V2: W3 without `spread_bps` and `stop_cost_r` (no quote field) | +0.019 (2.23) | +0.016 / +0.013 | +0.025 (2.52) | +0.021R (1.76) | +0.015 / +0.011 | 28% | +0.005 (0.62) / +0.035 (2.33) |
| V3: W1 without the 3 running lot counts and the clock | +0.030 (1.99) | +0.024 / +0.019 | +0.034 (2.51) | +0.016R (0.81) | +0.009 / +0.003 | 42% | +0.037 (1.85) / +0.022 (0.95) |
| V4: W1 without the 2 SPY columns | +0.044 (3.66) | +0.039 / +0.035 | +0.049 (4.28) | +0.020R (1.11) | +0.013 / +0.005 | 38% | +0.024 (1.67) / +0.067 (3.55) |

V1 says W3 does not lean on the calendar-like `stop_cost_r` flag or on the fill's clock. No variant reaches the
+0.05R bar over the window; every one is stronger from ARENA than before it.

## 5. What I did not break
- The date fence, the folds, the purge, the training-only means and z-scores, the point-in-time build.
- The `signals.info` source of the quote fields; the stop and target (journal = signal row on every lot).
- The cost basis, the price basis, twins, repeat lots, special exits, the 3 lots without a signal row (none in the
  OOS window).
- The FAIL verdict and "no top group is positive".

## 6. Configurations and fits (post-hoc, none pre-registered, none can upgrade a verdict)
- Model fits: **408** in completed sections: 40 to reproduce W1 / W2 / W3 (24) and to hold fold models for the
  permutation audit (16); 320 shuffled-label re-fits (W3 × 20, W1 × 10, W2 × 10, seeds `default_rng((9000 + i)
  × 100 + fold)`); 32 for V1-V4; 16 for the two without-SPY fits (one of them is V4 again). One earlier run of the
  without-SPY section was stopped for machine load before it wrote anything (at most 16 fits, no output read).
- New configurations: **5** feature sets (V1, V2, V3, V4, W2 without SPY) + 3 shuffled-label nulls.
- No-fit reads: about 230 (8 scores on gross and v2-basis R; 72 permutation rows; 26 missing-value rows; 13 split
  blocks × 4 scores; slip, quote and tape lines). None is multiplicity-corrected.
- Requests: 0 (bar cache and the ten journal files already in scratch; journals opened read-only).

## 7. For the next build (not done here; v0-v3 files untouched)
1. Do not put a session-path column (side × SPY drift, running day counts, the clock) into a model that is scored
   inside (setup, session) cells without a path-neutral metric; C's KM-20 is the tool, and it should come before
   any KM-19 / KM-21 read.
2. A geometry / friction score should be read on R from the reference price as well as from the fill, and with
   Graveyard lots split out, before it is called rank skill.
3. Treat the paper fill as the decision quote where they are equal (69% of lots); "fill-built" is the wrong label
   for those rows.

## 8. Limits
36 sessions, one market stretch, ARENA at session 20. Every line in sections 3-4 is post-hoc and was chosen after
analyst C's tape finding was known. "R from the reference price" is not an attainable outcome (nobody fills at a
stale bar close); it only separates entry friction from what happens after the fill. The Graveyard split uses
the journal a lot was read from after identical signals were counted once (first account in `BRANCHES` order), not
the setup's home. Paper fills. Graveyard figures are data here, not a case for any Graveyard setup.
