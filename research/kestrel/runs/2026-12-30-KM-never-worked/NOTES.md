Educational only — not financial advice

# KM-02 — Kestrel-M v2 "never-worked lots at entry" (2026-12-30)

**Verdict: FAIL (mechanical).** Never-worked lots can be ranked at entry, but only as far as the stop and target
distances already tell, and the flag has no value in R. Research only, report-only.

## In plain English (Live, paper fills, R after LR8 costs)
1. **The model adds nothing to the stop and target distances.** On a scale where 0.5 is a coin flip and 1.0 is
   perfect, the full 32-input model scores 0.598 and the 8 stop / target / cost facts alone score 0.600
   (difference −0.002, day t −0.31; it needed to be above zero with t ≥ 2.03). One column, the stop width in ATRs,
   scores 0.608 with no model at all.
2. **The flag is worth nothing in R.** The tenth of lots it flags each day lost −0.093R per lot (−0.099 w/o best
   day) against −0.133R for the rest: a gap of +0.018R (day t 0.66) where −0.10R or worse was needed.
3. **Why:** it flags lots with a wide stop and a near target. 48% of them never worked (24% overall), but those
   lose −0.33R each against −0.87R for an unflagged never-worked lot. It finds the cheap kind.
4. **The class itself is real and big:** 23% of lots never got 0.15R in favour and lost −8,617R, more than the
   whole net loss (−6,542R). Every other lot together made +2,075R (+0.058R per lot, +0.052 w/o best day).
5. **The label had faults, and one "pass" did not survive them.** The journal's excursion field counts prices from
   before the fill (421 lots) and 1,012 lots have a target closer than 0.15R. Corrected, the score falls from 0.598
   to 0.581, and "beats the setup's own never-worked record" falls from t 3.39 to t 1.63 (2.03 needed).

## 1. The question
MarcoFlow's biggest loss class was the trade that never worked (840 trades never more than +0.15% in favour lost
−$3,956, more than the whole book; MARCOFLOW_CONTEXT.md item 3; the unit there is 0.15 PERCENT, here 0.15R).
MCF tallies the class in autopsies (label precedent: research/oct7/autopsy/NOTES.md) and has never tried to see it
coming. At entry, do the facts known then flag lots whose best favourable excursion stays under 0.15R better than
(b) the stop / cost geometry and (c) the setup's own never-worked record, walk-forward? Do flagged lots lose more?

Prior results this run stands next to (dispatcher; none fits a walk-forward model on this label):
- Kestrel-M v0 (Live): win-probability head sorts win RATE but not R; v1 (Live): move target, FAIL.
- research/steady_1201/round5 (2-year backtest, not Live): meta-label gate 0 of 8, walk-forward AUC 0.49-0.53.
- docs/MARCOFLOW_ANALYSIS.md section 5 (MarcoFlow paper trades, in-sample): never-worked base rate 39.7%.
- research/guild/1109/obs-genlate (Live, longs only, 10-06..11-06): never-worked share 20.8% at 0.15R.
- research/giveback_1119 (time cut on never-worked lots): FAIL, −126R (t −0.62). Not reopened here.
- research/bdi/opp1014 (reversing at a never-worked stop, Live): −0.070R (t −3.56). Not reopened here.

## 2. What was done
- **Source: Live** lots only (paper fills, ten journals incl. Graveyard as data, identical signals once), R on the
  LR8 cost basis, plus Alpaca SIP bars (5-minute and daily; the leak skeptic also pulled 1-minute bars). Labels are
  excursions measured over each lot's own holding period. No simulator.
- **47,822 lots, 306 setups, 57 sessions 2026-10-06..12-24** (the v0 / v1 rows exactly). **Out of sample (OOS):
  36 sessions 2026-11-04..12-24, 34,811 lots, 8 walk-forward folds by session date; 34,656 scored** (155 lots have
  no journal `mfe_r`). OOS never-worked rate 24.1%; OOS avg R −0.129 per lot (−0.136 w/o best day, −0.141 w/o top
  2 days, best-day share n/a, day-clustered t −4.76).
- **Label (primary, by the registered L-RULE):** `nw_j` = journal `mfe_r` < 0.15. Missing on 2.68% of lots (limit
  5%); no exit-reason class above 10% missing (flatten 3.54%, target 2.90%, stop 2.01%, timestop 0%). Sessions
  10-06..10-12 have no `mfe_r` at all (the field entered the runner on 2026-10-13); they are training-only.
  Secondary: `nw_bar` (rebuilt from 5-minute bars that start after the fill) and `nw_pct` (MarcoFlow's form).
- **Model:** the v0 boosted trees as a classifier, v0's 30 entry-time features with the v1 corrections, plus the
  setup's prior never-worked count and shrunk rate. Entry fields from `signals.info`, never `trades.meta`.
- **Rule-change context:** ARENA from session 2026-12-02 (1R = 0.125% of equity, −2R per-setup stop everywhere,
  −20R halt, SHOCK-V, cost filter 0.15R) sits inside the OOS window (19 sessions before, 17 from). LR8 costs
  effective 2026-11-12; the LR8 basis is applied to every row.
- No session after 2026-12-24 was read (kept for the forward re-score, KM-09 / KM-11). The locked block was not
  read. Alpaca: GET only; builder 293 requests, leak skeptic 133, both under 25 per minute.
- Pre-registration: `PREREG.md` (commit 15eefa89), pushed before any label rate or score existed.

## 3. How big is the class? (Live; a description that uses the future)
| label | labelled lots | never-worked rate | per-session range |
|---|---|---|---|
| `nw_j` (primary) | 46,538 | 23.2% | 12.7%..42.9% |
| `nw_bar` | 47,822 | 26.4% | 16.2%..37.2% |
| `nw_pct` (never +0.15% of price) | 46,538 | 21.1% | 11.3%..29.5% |

The two excursion labels agree on 95.4% of lots (76.7% on lots in and out inside one 5-minute bar). At other
cut-offs: 16.8% at 0.10R, 34.5% at 0.25R.

| group (Live, LR8 R) | lots | sessions | total R | avg R | w/o best day | best-day share | w/o top 2 days | day-clustered t |
|---|---|---|---|---|---|---|---|---|
| never-worked, whole window (`nw_j`) | 10,807 | 53 | −8,617.2 | −0.797 | −0.797 | n/a (total negative) | −0.797 | −28.66 |
| all other lots, whole window | 35,731 | 53 | +2,074.8 | +0.058 | +0.052 | 15% | +0.047 | +3.72 |
| never-worked, whole window (`nw_bar`) | 12,606 | 57 | −10,702.9 | −0.849 | −0.849 | n/a | −0.850 | −37.67 |
| all other lots (`nw_bar`) | 35,216 | 57 | +4,064.8 | +0.115 | +0.110 | 9% | +0.106 | +6.57 |
| never-worked, OOS (`nw_j`) | 8,342 | 36 | −6,355.9 | −0.762 | −0.762 | n/a | −0.764 | −28.64 |
| all other lots, OOS | 26,314 | 36 | +1,887.2 | +0.072 | +0.064 | 16% | +0.057 | +3.66 |

- Never-worked lots are 23.2% of lots, 43.0% of gross losses and 1.32 times the whole net loss (−8,617R against
  −6,542R). 89.7% of them lose after costs. This is the first Live figure for both sides on this window.
- No side difference (longs 23.5%, shorts 22.9%); flat across the day (20%..26%); 13 of the 15 largest families
  sit at 17%..26%. ULT is the outlier at 54%, where each costs only −0.21R (wide stops: "drifted", not "stopped").
- The rate did not move with ARENA (23.5% before, 22.5% from).

## 4. Results (Live, OOS 36 sessions, 34,656 scored lots)

### Pass bar (PREREG section 8)
AUC: 0.5 = coin flip, 1.0 = perfect; mean of the per-session values; day t = t over the 36 sessions.

| item | needed | registered result | skeptic-corrected | pass |
|---|---|---|---|---|
| Leg 1: full model M1 AUC | > 0.5, day t ≥ 2.0 | 0.598, t 8.73; 32 of 36 sessions above 0.5; 0.595 / 0.592 w/o best 1 / 2 sessions | 0.581, t 7.05 on the corrected label (0.578 / 0.575); 0.552 (t 4.1) with target-capped lots also out | yes |
| **Leg 2: M1 − geometry + cost (M2)** | > 0, paired t ≥ 2.03 | **−0.002, t −0.31**, p 0.620 (Holm 0.620); 95% interval −0.019..+0.014 | +0.001, t 0.09; −0.014..+0.005 in every variant (largest t 0.58) | **no** |
| Leg 3: M1 − setup's prior rate (B1) | > 0, paired t ≥ 2.03 | +0.044, t 3.39, p 0.0009 (Holm 0.0017) | +0.032, t 2.36 (registered fits, corrected label); **+0.024, t 1.63 with fits trained on the corrected label**; +0.014, t 1.08 on the bar label with its own fits | yes as registered; **not robust** |
| **P1 (all three legs)** | | | | **no** |
| M1 − combined baseline (M3) | paired t ≥ 2.0 | −0.001, t −0.12 | −0.001, t −0.13 | no |
| M1 above all 30 shuffled-label refits | | 0.598 against a null maximum of 0.540 | holds (section 6) | yes |
| Bridge V1: flagged − rest, pooled | ≤ −0.10R, t ≤ −2.0, < 0 w/o most negative session | +0.018R, t 0.66; +0.031 w/o 2026-12-09 | unchanged | no |
| Bridge V2: the same inside setups | ≤ −0.05R, t ≤ −2.0, < 0 w/o most negative session | +0.014R, t 0.55; +0.028 w/o 2026-12-09 | unchanged | no |
| Bridge V2b: against setup-mates, same sign | | −0.013R, t −0.53 (V2 is positive) | | no |
| Brier skill against the base rate | > 0 | +0.037 pooled; per session +0.045, t 4.19 | | yes |

Leg 1 holds and leg 2 does not: **FAIL (mechanical)** by the registered mapping, with or without the corrections.

### v2 vs v1 vs v0 vs baselines
Flag = the tenth of lots a score calls worst inside each session (highest P(never-worked); lowest `r_hat` /
`mhat60`). Gap = flagged − rest per session; a warning flag that worked would be clearly negative.

| score | AUC vs never-worked (day t) | flagged never-worked rate (base 23.7%) | rank corr. with LR8 R (day t) | V1 gap, R (t) | V2 gap inside setups (t) | flagged avg R | w/o best day | w/o top 2 days | best-day share | day-clustered t |
|---|---|---|---|---|---|---|---|---|---|---|
| **v2 M1 `p_nw` full model — primary** | **0.598 (8.73)** | 47.4% (2.03×) | +0.052 (2.31): wrong sign | **+0.018 (0.66)** | **+0.014 (0.55)** | −0.093 | −0.099 | −0.104 | n/a | −5.40 |
| v2 M2 `p_geo` geometry + cost only | 0.600 (10.67) | 45.7% (1.95×) | | +0.016 (0.58) | +0.015 (0.54) | −0.095 | −0.102 | −0.110 | n/a | −4.11 |
| v2 M3 `p_known` geometry + setup rate + family | 0.599 (9.06) | 48.1% (2.06×) | | −0.010 (−0.30) | −0.014 (−0.41) | −0.124 | −0.138 | −0.144 | n/a | −4.41 |
| v2 M4 no geometry (diagnostic) | 0.558 (4.11) | 40.2% (1.70×) | +0.058 (2.50) | +0.046 (1.53) | +0.040 (1.37) | | | | | |
| B1 setup's prior never-worked rate | 0.554 (4.70) | 40.4% (1.71×) | +0.048 (2.52) | +0.025 (0.77) | +0.063 (2.06) | −0.063 | −0.076 | −0.085 | n/a | −2.99 |
| `stop_atr` alone, no fit (post-hoc) | 0.608 (11.5) | | | | | | | | | |
| **v1 `mhat60`, negated (re-fit)** | 0.519 (1.85) | 26.0% | `mhat60` +0.013 (0.54) | −0.107 (−1.76); −0.073 w/o 12-09 | −0.090 (−1.47) | −0.192 | −0.214 | −0.225 | n/a | −3.76 |
| **v0 `r_hat`, negated (re-fit)** | 0.482 (−1.29) | 19.5% | `r_hat` +0.014 (0.56) | −0.053 (−0.97) | | −0.193 | −0.211 | −0.221 | n/a | −2.71 |
| shuffled-label null N1, 30 refits | 0.517 (sd 0.013; 0.487..0.540) | | | | | | | | | |
| random, 20 seeds (range) | 0.493..0.508 | | | −0.018..+0.033 | −0.018..+0.032 | | | | | |
| TRUE label as the flag (uses the future) | 1.0 | 100% | | −0.837 (−24.9) | −0.842 (−24.9) | −0.762 | −0.762 | −0.764 | n/a | −28.64 |

Best-day share is n/a wherever the group's total R is negative. The v0 / v1 rows are re-fits with their own
settings on this dataset (they reproduce the published +0.0153 and +0.027); they are comparison fits, not v2
configurations. Rest-of-lots group for M1: 31,172 lots, −0.133R (−0.138 w/o best day, −0.146 w/o top 2 days, n/a,
day-clustered t −4.43).

- Paired AUC: M1 − M2 −0.002 (t −0.31); M1 − M3 −0.001 (t −0.12); M3 − M2 −0.002 (t −0.21); M1 − B1 +0.044
  (t 3.39); M2 − B1 +0.046 (t 4.51): geometry alone beats the setup's rate by as much as the full model does.
- v2 ranks the label far better than v0 or v1 (paired +0.116, t 7.14; +0.079, t 5.67), and none of the three
  ranks R in a usable way. v1's worst tenth has the most negative gap (−0.107R, t −1.76): not a registered cell.
- Secondary labels, own fits: `nw_bar` (M5) 0.569 (t 6.17); `nw_pct` (M6) 0.657 (t 20.02), with no geometry-only
  control registered for that label, so its 0.657 cannot be split into geometry and the rest.
- Same M1 fit against other cut-offs, no refit: 0.588 at 0.10R, 0.611 at 0.25R.
- Calibration: only the top tenth separates (predicted 54.6%, realised 49.2%); the other nine realise 19%..25%.

### Why the flag has no value in R
| group (Live, LR8 R) | lots | median stop % | median stop in ATRs | median target (R) | never-worked rate | avg R of its never-worked lots | never-worked lots that WON | lots above +1R |
|---|---|---|---|---|---|---|---|---|
| M1 flagged tenth | 3,484 | 2.30 | 0.40 | 0.18 | 47.6% | −0.33 | 33.3% | 1.6% |
| rest | 31,172 | 1.27 | 0.26 | 0.78 | 21.4% | −0.87 | 4.5% | 8.2% |

- A wide stop makes 0.15R a long way to travel; a near target closes the lot before it gets there. The label
  rises with both, and so does the score.
- In R, never-worked is worst where it is rarest. By fifth of stop width in ATRs (6,931 lots each), tightest to
  widest: never-worked rate 15.5% → 37.7%; avg R −0.190 (−0.214 w/o best day, −0.222 w/o top 2 days, n/a,
  day-clustered t −3.42) → −0.089 (−0.095, −0.098, n/a, −5.09).
- Splitting the pooled gap: more never-worked lots −0.246R; never-worked lots that lose less +0.259R; working
  lots that pay a little more +0.027R. A flag this precise on otherwise typical lots would cost −0.246R; the
  observed gap is 9.8 standard errors away from that.
- Against same-session setup-mates (84% of flagged lots have one): −0.015R (−0.023 w/o best day, −0.031 w/o top 2
  days, best-day share n/a, day t −0.53). The flag finds more never-worked lots inside a setup (47.1% against
  33.3% of mates), not worse R.
- Ceiling (uses the future): dropping every never-worked lot would leave +0.072R per lot OOS (+0.064 w/o best
  day, 16%, +0.057 w/o top 2 days, day t 3.66). Dropping the model's flagged tenth leaves −0.133R against −0.129R
  for all lots. It catches 19.9% of the class and removes −325R where a random tenth would remove about −449R.

### Where the label ranking sits (analyst C, post-hoc)
- Scrambling the geometry / cost group costs 0.061 of AUC (day t 9.25); setup form 0.013, clock 0.010, stock
  state 0.008, crowding 0.002, market state −0.005. The groups that would show foresight about the stock add
  nothing that can be told from noise.
- It lives in the widest fifth of stops (above 0.304 ATR): AUC 0.690 there, 0.51-0.52 in fifths 2-4. CWT14 scores
  0.685 (geometry alone 0.680); GEN, 39% of OOS lots, 0.537.
- Inside the 25 stop-width × spread cells: M1 0.560, geometry 0.562 (difference −0.002, t −0.16).
- Not a setup-identity effect: on pairs of lots from the same setup and session M1 scores 0.590 (t 8.45) and
  geometry 0.583 (t 9.69); M1 − M2 inside setups +0.007 (t 0.70).

## 5. What held, what broke
Two skeptics (leak / data lens: `SKEPTIC_LEAK.md`; statistics / value lens: `SKEPTIC_STATS.md`). Both ran; the
FAIL (mechanical) stands. Where they disagree with analyst A, the skeptics' numbers are used above.

**Held**
- Analyst B's blind replication (from PREREG + the dataset only) matches every number it computed to 12 decimals:
  M1, M2, M3, B1, the three legs, Brier, lift, the bridge and the flagged group. B did not replicate the 30-refit
  null (stopped by a time limit). Both skeptics' re-fits match analyst A's per-lot scores exactly.
- The date fence, the folds, the 1-session purge, training-only family codes, point-in-time bar features (200 lots
  × 8 columns rebuilt: 0 differences), `signals.info` as the source (47,822 of 47,822), and the closed-before-entry
  rule for the setup's record (2,799 of 2,800 equal; one tie).
- **Leg 2 is a tight null.** M1 does not beat geometry on the journal label, the corrected label, the bar label,
  with decision-time geometry, with capped lots out, with twins collapsed, on first lots per symbol-day, inside
  setups, inside families or in any slice (best case +0.005, t 0.58, apart from one post-hoc stratum: the widest
  stop fifth, +0.031, t 3.35, 1 of 10 strata looked at). An edge of 0.023 would have been seen 80% of the time.
- **The V1 bridge is a tight null for the 36-session blend:** the −0.10R bar is rejected (t 4.36, p 0.0001).
- The session is the right error unit: the same slope has t 22.8 by lot, 19.2 by symbol-day, 5.5 by session.
  Symbol-day clustering inside sessions changes nothing (M1 0.574..0.622).
- The shuffled-label null gives no leak signal (section 6). Missingness is not a leak: `stop_cost_r` is missing by
  account (Graveyard 99.5%, Gen 72%, Primary 52%, the other seven 0%), never inside a setup-session.

**Broke or corrected (the skeptics' wording wins)**
- **The journal label opens before the fill.** `Runner._excursions` measures from the floor of the entry minute,
  so prints before the fill count. 421 OOS lots (1.2%) are "worked" only through that bar; they are stop-outs
  (avg R −1.196, −1.198 w/o best day, −1.198 w/o top 2 days, best-day share n/a, day-clustered t −36.3). Fills in
  seconds 0-19 of the minute flip 0.2% of lots, later fills 1.6%: it is pre-fill, not a bounce.
- **Five inputs hold the fill** (`stop_pct`, `stop_atr`, `tgt_r`, `log_price`, `dist_vwap_atr`), so against that
  label they read where the fill landed. `p_nw` has rank correlation +0.26 with fill-versus-decision-price (day t
  18.9); the bar-label fit −0.01. With decision-time geometry instead (post-hoc): M1 0.568, M1 − M2 −0.009
  (t −0.95), M1 − B1 +0.014 (t 1.08). This also explains analyst A's worst-R lowest tenth: 28% of it is lots
  filled more than 0.15R better than the decision price (9% of all lots; 3,080 OOS lots, avg R −0.256, −0.290 w/o
  best day, −0.304 w/o top 2 days, n/a, day-clustered t −2.92), which the journal label wrongly calls worked.
- **The exit side is under-measured.** The journal MFE is below the lot's own gross exit on 20.7% of target
  exits. 213 OOS lots are "never-worked" yet banked 0.15R or more gross (avg R +0.241, +0.252 w/o best day,
  +0.246 w/o top 2 days, best-day share 10%, day-clustered t +11.1).
- **Part of the label is arithmetic.** 1,012 OOS lots (2.9%) have a target closer than 0.15R to the fill: 73.9%
  "never worked", 56.7% of those won, and they are 26% of the flagged tenth (avg R −0.112, −0.117 w/o best day,
  −0.119 w/o top 2 days, n/a, day-clustered t −3.70). This is why permuting `tgt_r` moves the AUC most (0.0245,
  over the 0.02 audit line): label arithmetic, not look-ahead and not a rewritten field. Without those lots M1 is
  0.570 (t 5.89); with the label "never worked AND lost" it is 0.561 against 0.562 for geometry.
- **Leg 3 is not robust.** +0.044 (t 3.39) as registered; +0.024 (t 1.63) with fits trained on the corrected label;
  Holm 0.0017 inside its registered two-test family but 0.14 across all 120 registered cells that carry a t. The
  setup's prior rate is also below 0.5 inside a setup (0.434, t −7.0: running-rate arithmetic), so it must not be
  used as an inside-setup score.
- **Analyst A's "tight-stop geometry … flagged lots that did work paid large R multiples" is the wrong way round.**
  Flagged lots have WIDE stops and near targets; 1.6% of them make more than 1R against 8.2% of the rest.
- **"Post-hoc cells: 0" in ANALYST_A.md / `v2_results.json` is not accurate:** the write-up cites 20 cells with a t
  that PREREG does not list, 8 with |t| ≥ 2 (among them `p_nw` against R +0.052, t 2.31, and the two setup-mate
  gaps for M2 / M3 below).
- **`r` is not LR8-exact on 114 lots** (65 OOS): multi-part exits before 2026-11-12 are costed as one part because
  the loaders (v0, v1, v2) hand `signals.info` to `cost_r_lr8`. Largest error 0.10R, net +0.04R; the bridge does
  not move.

**Open, not established**
- The R gap changes sign at ARENA: +0.078R before (t 2.62, 19 sessions), −0.050R from 2026-12-02 (t −1.20, 17
  sessions); difference p 0.018 raw, 0.37 after Holm over 24 slice cells. From ARENA alone the −0.10R bar is not
  rejected (p 0.12; 62% power). ARENA changes which lots exist; this is a rule-change effect on the lot mix, not a
  setup result, and it should not be read either way.
- Longs M1 − M2 +0.019 (t 1.94), shorts −0.020 (t −1.90); difference p 0.012 raw. Not established.

**Recorded so it is not later taken for news (post-hoc, decides nothing):** the setup-mate gap (V2b) is negative
at t ≤ −2 for four geometry-type scores (M2 −0.044, t −2.63; M3 −0.056, t −2.42; bar-label fit −0.072, t −3.33;
clean-label M1 −0.046, t −2.07) while V1 / V2 beside them are flat. It is a companion line read after the fact
across several scores. Any use as a per-setup skip would be a live filter from a short sample (guardrail STOP2:
0 of 31 passed, 8 of 31 worse, −58.2R, research/crunch/w4_conditions/RESULTS.md) and would need the owner first.

## 6. The null
- N1 as registered (labels shuffled inside each training session, 30 refits): mean 0.517, sd 0.013, range
  0.487..0.540; 13 of 30 reach day t ≥ 2.0 against 0.5. M1 (0.598) is above all 30 (empirical p 1/31 = 0.032) and
  6.3 null sd above the mean. These figures are analyst A's alone, plus one seed re-made exactly by a skeptic.
- N1 is not centred on 0.5 because the within-session shuffle keeps each session's rate and lot mix. Shuffling
  over the whole training window (post-hoc, 10 refits) gives 0.500 (sd 0.011; 0 of 10 with |t| ≥ 2). Not a leak.
- For later runs (KM-13): the within-session shuffle is a "session-mix" null; a leak / noise null needs the
  whole-window shuffle.

## 7. Configurations
- **Registered: 10. Run: 10** (6 fits M1-M6 + 1 null of 30 refits + 3 baselines; random = 20 seeds as a range;
  288 model fits). Nothing tuned; no threshold, feature set or setting added.
- **Comparison fits, not v2 configurations: 2** (v0 `r_hat`, v1 `mhat60` re-fits, 16 fits).
- **Post-hoc fit configurations, labelled, deciding nothing: 10** (152 fits). Leak skeptic 9 (72 fits: M1 and M2
  on the corrected label, M2 on the bar label, M1 and M2 with decision-time geometry on two labels, a two-cost-
  column fit, a missing-flags fit); statistics skeptic 1 (whole-window shuffle null, 80 fits).
- **Post-hoc reads without a new fit:** analyst A 20 unregistered cells; analyst B 2 sensitivities; analyst C 114
  descriptive cells; leak skeptic 13 no-fit scores and 42 re-score rows; statistics skeptic 3 target-cap reads and
  24 slice-difference cells. With this many cells a few |t| above 2 are expected by chance.
- Multiple testing over the 120 registered cells with a t: 53 have |t| ≥ 2 and 36 survive Holm at 0.05 (leg 1, the
  AUCs of M2-M6 and B1, Brier skill, top-decile lift). Leg 3 survives only inside its own two-test family.

## 8. Deviations from the pre-registration
1. BUILD_CHECKS section 6 crosses the label with LR8 R (the loss-share table); PREREG section 11 said the builder
   would not. No feature, setup or score is involved.
2. Row identity with v0 / v1 was checked against the v1 BUILD_CHECKS figures (47,822 lots; 1,862 fills outside
   their bar; 195 split-basis lots), not row for row: the v0 / v1 parquet files were not in this container.
3. Bars were pulled on 2026-12-30 (empty cache), so split adjustments are as of that date.
4. Four audit columns beyond PREREG section 11, none a model input; `mfe_bar_wide_r` carries the same floor as
   `mfe_bar_r`.
5. The pass bar uses the pooled Brier skill; the bridge rows use the 34,656 scored lots (choices PREREG left open,
   made before any score; analyst B's sensitivities change nothing).

## 9. Corrections for v3 (builder; v0 / v1 / v2 files stay as they are)
1. Start any excursion label at the first 1-minute bar after the entry minute and floor it at the gross exit.
2. Leave out, or score separately, lots whose target is closer than the label threshold; or use a target-aware
   label (never worked AND closed at a loss).
3. Pair fill-built inputs only with a label that starts after the fill; keep decision-time geometry next to them.
4. Register a geometry-only control for EVERY label (the price-unit label's 0.657 has none).
5. Hand `trades.meta` (parsed with `mcf.research.meta.entry_meta`) to `cost_r_lr8` so multi-part exits are costed
   as booked.
6. Use the whole-window shuffle as the leak / noise null; keep the within-session shuffle as a session-mix null.
7. Never use a running setup rate as an inside-setup score.

## 10. Limits
- 36 OOS sessions, one market stretch, 8 folds (the last is one early-close session, 296 lots); ARENA changes the
  lot mix mid-window. Halving any interval here needs about 144 sessions.
- Paper fills. Lots are a selected sample (only moments a setup fired) and overlap: 23.3% have a twin (same
  symbol, side and minute under another setup) and twins share the label 93.6% of the time.
- The corrected label is post-hoc and built from 1-minute bars only where the two existing labels disagree; about
  1% of lots stay ambiguous at the exit minute.
- The V2 bridge is underpowered for its own −0.05R bar (47% power); −0.05R is still rejected (p 0.009), −0.03R
  is not.
- The ceiling uses the future and ignores that removing lots changes slots, latches and halts.

## 11. Verdict: FAIL (mechanical)
Honest reading: MCF's entry-time features can say which lots are less likely to travel 0.15R, because that is
mostly a statement about how far 0.15R is and how near the target sits. They do not say which lots are dead
trades, and the flag carries no R. This is v0's and v1's result on a third target.

## 12. What next (hopeful, not inflated)
- The prize is real: the class is a quarter of the lots and the whole net loss, and the other three quarters are
  positive after costs (+0.058R per lot, day t 3.72). It is worth a cleaner question.
- The label, not the model, was the weak part. A target-aware, after-the-fill label in price or ATR units, with a
  geometry control on every label, tests MarcoFlow's idea cleanly (KM-15). The no-refit preview here (never worked
  AND lost: 0.561 against 0.562 for geometry) says to expect little from the same 30 columns.
- Fix the journal's excursion field at the reading end first (KM-16): other MCF reports read `mfe_r` too.
- Settle the ARENA-only R gap and the long / short split forward, once, with no refit (KM-17, with KM-09 / KM-11).
- Count lots honestly before the next fit: one row per twin group (KM-18).
- Files: `PREREG.md`, `BUILD_CHECKS.md`, `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `SKEPTIC_LEAK.md`,
  `SKEPTIC_STATS.md`, `PROPOSALS.md`, `results/`; model files `research/kestrel/model/v2_*`, `PLAN_V2.md`,
  `V2_RESULTS.md`.

Report only. No order, filter, gate, skip rule, exit, size, setup or config change follows from this run.
