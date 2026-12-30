Educational only — not financial advice

# Kestrel-M v2 — results (2026-12-30): **FAIL (mechanical). The full model equals stop / target geometry alone (0.598 vs 0.600); the flag has no value in R (+0.018R, t 0.66).**

v2 = v0 / v1 with a new target: a yes / no label, "never worked" = the lot's best favourable excursion stays under
0.15R (journal `mfe_r` < 0.15). Source: **Live** only — 47,822 closed lots (paper fills), all ten journals incl.
Graveyard (as data), LR8 R after costs, identical signals once; 306 setups, 57 sessions 2026-10-06..12-24; Alpaca
SIP bars for features and the bar-rebuilt label. Labels are excursions over each lot's own holding period, not a
simulator. Pre-registration: `research/kestrel/runs/2026-12-30-KM-never-worked/PREREG.md` (commit 15eefa89;
pointer in `PLAN_V2.md`). **Configurations: 10 registered, 10 run** (6 fits + 1 null of 30 refits + 3 baselines);
2 comparison re-fits (v0, v1); 10 further post-hoc fit configurations by the skeptics, labelled, deciding nothing.
Report only; nothing reads it at run time. Rule-change context: ARENA from session 2026-12-02 sits inside the
out-of-sample window (19 sessions before, 17 from); LR8 basis on every row.

## In plain English
1. Out of sample (36 sessions, 11-04..12-24, 34,656 scored lots) the full model ranks never-worked lots at **0.598**
   (0.5 = coin flip, 1.0 = perfect; day t 8.73). The 8 stop / target / cost columns alone score **0.600**. The
   difference is −0.002 (day t −0.31; needed above zero with t ≥ 2.03). One column, the stop width in ATRs, scores
   0.608 with no model.
2. The flag does not reach R. The tenth of lots it flags each day lost −0.093R per lot (−0.099R w/o best day)
   against −0.133R for the rest: gap +0.018R (t 0.66) where −0.10R or worse was needed. Inside setups +0.014R.
3. Why: flagged lots have wide stops and near targets (median stop 2.30% against 1.27%; target 0.18R against
   0.78R). 48% of them never worked (24% overall), but those lose −0.33R each against −0.87R.
4. The class is real: 23.2% of lots never worked and lost −8,617R, 1.32 times the whole net loss; all other lots
   made +2,075R (+0.058R per lot, +0.052 w/o best day, day-clustered t 3.72). Knowing the label in advance would be
   worth about +0.20R per lot (an upper bound that uses the future).
5. The label had faults. The journal's excursion field counts prices from before the fill (421 lots) and 2.9% of
   lots have a target closer than 0.15R. Corrected, the score is 0.581 (still equal to geometry, 0.580) and
   "beats the setup's own never-worked record" falls from t 3.39 to t 1.63.

## v2 vs v1 vs v0 vs baselines (Live, OOS 36 sessions, 34,656 lots; OOS avg −0.129R per lot; never-worked rate 24.1%)
Flag = the tenth of lots a score calls worst inside each session. Gap = flagged − rest per session.

| score | AUC vs never-worked (day t) | flagged never-worked rate (base 23.7%) | rank corr. with LR8 R (day t) | flagged avg R | w/o best day | w/o top 2 days | best-day share | day-clustered t | gap vs rest, R (t) | gap inside setups, R (t) |
|---|---|---|---|---|---|---|---|---|---|---|
| **v2 `p_nw` full model (M1) — primary** | **0.598 (8.73)** | 47.4% (2.03×) | +0.052 (2.31): wrong sign | −0.093 | −0.099 | −0.104 | n/a | −5.40 | **+0.018 (0.66)** | **+0.014 (0.55)** |
| v2 `p_geo` geometry + cost only (M2) | 0.600 (10.67) | 45.7% (1.95×) | | −0.095 | −0.102 | −0.110 | n/a | −4.11 | +0.016 (0.58) | +0.015 (0.54) |
| v2 `p_known` geometry + setup rate + family (M3) | 0.599 (9.06) | 48.1% (2.06×) | | −0.124 | −0.138 | −0.144 | n/a | −4.41 | −0.010 (−0.30) | −0.014 (−0.41) |
| v2 `p_nogeo` no geometry (M4, diagnostic) | 0.558 (4.11) | 40.2% (1.70×) | +0.058 (2.50) | | | | | | +0.046 (1.53) | +0.040 (1.37) |
| setup's prior never-worked rate (B1) | 0.554 (4.70) | 40.4% (1.71×) | +0.048 (2.52) | −0.063 | −0.076 | −0.085 | n/a | −2.99 | +0.025 (0.77) | +0.063 (2.06) |
| **v1 `mhat60`, negated (re-fit; reproduces +0.027)** | 0.519 (1.85) | 26.0% | `mhat60` +0.013 (0.54) | −0.192 | −0.214 | −0.225 | n/a | −3.76 | −0.107 (−1.76) | −0.090 (−1.47) |
| **v0 `r_hat`, negated (re-fit; reproduces +0.0153)** | 0.482 (−1.29) | 19.5% | `r_hat` +0.014 (0.56) | −0.193 | −0.211 | −0.221 | n/a | −2.71 | −0.053 (−0.97) | |
| shuffled-label null, 30 refits | 0.517 (sd 0.013; max 0.540) | | | | | | | | | |
| random, 20 seeds (range) | 0.493..0.508 | | | | | | | | −0.018..+0.033 | −0.018..+0.032 |
| TRUE label as the flag (uses the future) | | | | −0.762 | −0.762 | −0.764 | n/a | −28.64 | −0.837 (−24.9) | −0.842 (−24.9) |

Best-day share is n/a wherever the flagged group's total R is negative (every score row). Secondary labels, own
fits: bar-rebuilt label 0.569 (t 6.17); MarcoFlow's price-unit label 0.657 (t 20.02; no geometry control was
registered for it).

## Pass bar (PREREG §8)
| test | needed | v2 (registered) | skeptic-corrected | pass |
|---|---|---|---|---|
| Leg 1: M1 AUC | > 0.5, day t ≥ 2.0 | 0.598, t 8.73 | 0.581, t 7.05 | yes |
| Leg 2: M1 − M2 | > 0, paired t ≥ 2.03 | −0.002, t −0.31 | +0.001, t 0.09 | **no** |
| Leg 3: M1 − B1 | > 0, paired t ≥ 2.03 | +0.044, t 3.39 (Holm 0.0017) | +0.024, t 1.63 with fits on the corrected label | yes as registered; not robust |
| M1 − M3 (combined baseline) | paired t ≥ 2.0 | −0.001, t −0.12 | −0.001, t −0.13 | no |
| Above all 30 null refits | | 0.598 vs max 0.540 | | yes |
| Bridge V1 (pooled) | ≤ −0.10R, t ≤ −2.0 | +0.018R, t 0.66; +0.031 w/o most negative session | unchanged | no |
| Bridge V2 (inside setups) | ≤ −0.05R, t ≤ −2.0 | +0.014R, t 0.55; +0.028 w/o most negative session | unchanged | no |
| Bridge V2b (setup-mates) same sign | | −0.013R, t −0.53 | | no |
| Brier skill | > 0 | +0.037 | | yes |

Leg 1 holds, leg 2 fails: FAIL (mechanical).

## Checks that held
- Blind replication (analyst B) matches every number it computed exactly; two skeptic re-fits reproduce the scores.
- Date fence, folds, purge, training-only family codes, point-in-time bar features, `signals.info` as the source,
  closed-before-entry setup records: all pass. Missingness (`stop_cost_r`) is by account, not a lot-level leak.
- Leg 2's "no lift" holds on three labels, with decision-time geometry, inside setups (+0.007, t 0.70), inside
  families, in both ARENA halves, both sides and with twins collapsed. Detectable edge 0.023 at 80% power.
- Session clustering is required: the same slope has t 22.8 with lots independent and 5.5 clustered by session.
- The null gives no leak signal: a whole-window shuffle sits at 0.500 (sd 0.011).

## Corrections for anyone building v3
- The journal `mfe_r` starts at the floor of the entry minute (pre-fill prints count: 421 OOS lots wrongly
  "worked"), sits below the lot's own gross exit on 20.7% of target exits (213 OOS lots wrongly "never-worked")
  and is empty on reconcile-closed lots. Start excursion labels after the entry minute and floor at the gross exit.
- A threshold in R is capped by the target: 1,012 lots have a target under 0.15R; 74% are "never worked" and 57%
  of those won. Leave them out or use a target-aware label.
- Five inputs are built from the fill (`stop_pct`, `stop_atr`, `tgt_r`, `log_price`, `dist_vwap_atr`). Pair them
  only with a label that starts after the fill.
- A shuffle inside each session keeps session mix (null at 0.517, 13 of 30 refits "significant"). Use a
  whole-window shuffle as the leak / noise null.
- A running setup rate is below 0.5 inside a setup (0.434) by arithmetic. Never use it as an inside-setup score.
- The loaders hand `signals.info` to `cost_r_lr8`, so 114 multi-part exits before 2026-11-12 are costed as one
  part (largest error 0.10R). Hand it the parsed `trades.meta`.
- Register a geometry-only control for every label, not only the primary.
- 23.3% of lots have a twin (same symbol, side, minute, another setup) and twins share the label 93.6% of the time.

## What v3 should try (lane M, REGISTRY rows)
1. KM-15: a target-aware "dead trade" label that starts after the fill, in price / ATR units, with a geometry
   control on every label.
2. KM-16: an audit and clean rebuild of the journal's excursion fields from 1-minute bars (tool).
3. KM-17: score the frozen v2 once on sessions from 12-28 (with KM-09 / KM-11): the ARENA-only R gap (−0.050R,
   t −1.20, 17 sessions) and the long / short split.
4. KM-18: how many independent lots are there? One row per twin group as the standard dataset (tool).

Files: `PLAN_V2.md`, `v2_build_dataset.py`, `v2_train.py`, `v2_results.json` (all registered metrics; its
`configs.post_hoc = 0` is superseded by the counts in NOTES.md §7); run folder
`research/kestrel/runs/2026-12-30-KM-never-worked/` (NOTES.md first).
