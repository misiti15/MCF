Educational only — not financial advice

# Kestrel-M v3 — results (2026-12-31): **FAIL. Inside a setup the model's rank skill is +0.018 / +0.023 (day t 1.40 / 1.92; 2.0 needed) and its best quarter is worth −0.010R / +0.008R against the setup's other lots (+0.05R needed).**

v3 = the v0 boosted trees asked a new question: inside one setup, on one session, does the score put the setup's
better lots above its worse ones? Target = LR8 R minus the setup's training-window mean; scoring on true R inside
(setup, session) cells of 5+ lots. Source: **Live** only — 47,822 closed lots (paper fills), all ten journals incl.
Graveyard (as data), R after LR8 costs (`trades.meta` basis), identical signals once; 306 setups, 57 sessions
2026-10-06..12-24; Alpaca SIP bars for features. No simulator. Pre-registration:
`research/kestrel/runs/2026-12-31-KM-within-setup/PREREG.md` with Addendum A (pointer in `PLAN_V3.md`).
**Configurations: 11 registered, 11 run** (7 fits + 2 nulls of 30 refits each + random + entry-order baseline; 536
fits); 8 further post-hoc fit configurations by the leak skeptic (368 fits), labelled, deciding nothing. Report
only; nothing reads it at run time. **A within-setup score is never a live per-setup filter (rule 26 STOP2).**
Rule-change context: ARENA from session 2026-12-02 sits inside the out-of-sample window (19 sessions before, 17
from); LR8 basis on every row.

## In plain English
1. Out of sample (36 sessions, 11-04..12-24; 1,576 cells, 31,301 lots, 243 setups) the rank skill inside setups is
   **+0.018** (day t 1.40) for the 24-input model and **+0.023** (t 1.92) for its inside-setup z-scored version
   (0 = coin flip; needed t ≥ 2.0 and Holm p ≤ 0.05; got 0.085 / 0.063).
2. It does not reach R: top quarter minus the rest inside the setup **−0.010R** (t −0.57) and **+0.008R** (t 0.54);
   +0.05R was needed and is ruled out (95% ranges end at +0.026R / +0.038R). Every top quarter loses: −0.143R and
   −0.129R per lot (−0.152 / −0.133 w/o best day).
3. The 8 stop / target / cost inputs alone rank better (**+0.043**, t 4.51; +0.030R, t 2.49). That is mostly entry
   friction per R of stop: +0.011 (t 1.17) on R from the decision's reference price; the R gap is one family
   (without GEN −0.011R); no win-rate gap; its top quarter averages −0.115R.
4. The full models trail the control only because of the two SPY-drift columns: lots of one session share one
   tape, so "with the tape so far" ranks below its setup-mates inside a cell (−0.114, t −9.98). With the two
   columns out (post-hoc) both models equal the control (+0.044 / +0.043).
5. Setups with a positive / negative gap: 89 / 80 and 85 / 84 of 169 (random scores: 44%..58% positive). A perfect
   within-setup ranker (uses the future) would open +1.055R per lot.

## v3 vs v2 vs v1 vs v0 vs baselines (Live, OOS 36 sessions; covered lots avg −0.131R, −0.140 w/o best day, −0.144 w/o top 2 days, day-clustered t −4.14)
Rank skill = lot-weighted rank correlation of score and LR8 R inside (setup, session) cells, per session; "order
out" = entry order taken out (the −2R latch decides which later lots exist). Gap = top quarter minus rest inside
the cell. Top-quarter columns are descriptive (the setup mix differs).

| score | rank skill (day t) | w/o best 1 / 2 sessions | order out (t) | gap, R per lot (t) | gap w/o best / top 2 sessions; best-session share | top-quarter avg R | w/o best day | w/o top 2 days | best-day share | day-clustered t |
|---|---|---|---|---|---|---|---|---|---|---|
| **v3 W1, 24 inputs — primary** | **+0.0183 (1.40)** | +0.0141 / +0.0103 | +0.0289 (2.19) | **−0.0101 (−0.57)** | −0.0176 / −0.0233; n/a | −0.143 | −0.152 | −0.158 | n/a | −3.84 |
| **v3 W2, inputs z-scored inside the setup — primary** | **+0.0228 (1.92)** | +0.0191 / +0.0156 | +0.0338 (3.06) | **+0.0081 (0.54)** | +0.0030 / −0.0021; 64% | −0.129 | −0.133 | −0.141 | n/a | −3.95 |
| v3 W3, geometry + cost only (8 inputs; control) | +0.0427 (4.51) | +0.0394 / +0.0364 | +0.0490 (5.17) | +0.0301 (2.49) | +0.0265 / +0.0231; 14% | −0.115 | −0.126 | −0.132 | n/a | −2.75 |
| v3 W4, state only (16 inputs) | +0.0129 (0.92) | +0.0068 / +0.0021 | +0.0174 (1.33) | +0.0020 (0.13) | −0.0041 / −0.0079; 300% | −0.129 | −0.139 | −0.147 | n/a | −4.13 |
| v3 W5, fill-built geometry | +0.0324 (2.53) | +0.0279 / +0.0231 | +0.0392 (3.26) | +0.0029 (0.17) | −0.0063 / −0.0121; 309% | −0.123 | −0.134 | −0.144 | n/a | −3.98 |
| v3 W7, raw (not demeaned) target | +0.0061 (0.51) | +0.0025 / −0.0011 | +0.0207 (1.71) | −0.0121 (−0.82) | −0.0179 / −0.0232; n/a | −0.145 | −0.154 | −0.160 | n/a | −3.92 |
| **v0 `r_hat` (re-fit as published, W6), read inside setups** | +0.0352 (2.45) | +0.0285 / +0.0228 | +0.0453 (3.71) | +0.0132 (0.80) | +0.0070 / +0.0004; 49% | −0.109 | −0.117 | −0.122 | n/a | −3.92 |
| entry order, earlier = higher (B1, no fit) | +0.0230 (1.72) | +0.0189 / +0.0151 | 0 | +0.0218 (1.56) | +0.0159 / +0.0105; 29% | −0.120 | −0.126 | −0.131 | n/a | −2.99 |
| whole-window shuffled-target null, 30 refits | mean +0.0012 (sd 0.0115; max +0.021) | | | mean +0.0053 (sd 0.0156) | | | | | | |
| within-setup shuffled-target null, 30 refits | mean +0.0045 (sd 0.0081; max +0.021) | | | mean +0.0034 (sd 0.0128) | | | | | | |
| random, 20 seeds (range) | −0.020..+0.024 | | | −0.016..+0.022 | | | | | | |
| post-hoc: W1 / W2 without the two SPY columns | +0.0443 (3.66) / +0.0434 (4.13) | +0.0393, +0.0354 / +0.0395, +0.0357 | +0.0494 (4.28) / +0.0491 (5.01) | +0.020 (1.11) / +0.028 (2.13) | +0.013, +0.005; 38% / +0.023, +0.018; 21% | −0.124 / −0.125 | −0.127 / −0.132 | −0.131 / −0.137 | n/a | −3.64 / −2.82 |
| TRUE R as the score (uses the future) | | | | +1.055 (34.2) | +1.043 / +1.033; 4% | +0.637 | +0.635 | +0.625 | 6% | +19.1 |

Best-day share is n/a wherever the group's total R is negative (every model row). A best-session share above 100%
means the other sessions sum below zero. v1 and v2 were not re-fit for this measure; their published inside-setup
lines use the worst tenth of all lots, setup-demeaned (V2_RESULTS.md): v2 `p_nw` +0.014R (t 0.55), v2 geometry
+0.015R, v2 no-geometry +0.040R (t 1.37), v1 `mhat60` −0.090R (t −1.47). In that form (v3 secondary S2, top tenth
of all lots, mostly across setups, decides nothing) W2 shows +0.108R (t 3.01; +0.093 w/o best session) with a top
tenth that still averages −0.030R (−0.043 w/o best day, −0.052 w/o top 2 days, n/a, day t −0.73); W1 +0.007R, W3
+0.006R, W6 −0.001R.

Before / from ARENA: W1 rank skill +0.019 (1.30) / +0.017 (0.76), gap −0.018R / −0.001R; W2 +0.005 (0.33) /
+0.043 (2.43), gap −0.008R / +0.026R (0.98); W3 +0.019 (1.83) / +0.069 (4.94), gap +0.010R (0.64) / +0.052R
(3.00); entry order −0.002 / +0.051 (3.60). No top quarter is positive in either half.

## Pass bar (PREREG §8 + Addendum A)
| test | needed | W1 | W2 | pass |
|---|---|---|---|---|
| Leg 1: rank skill | > 0, day t ≥ 2.0, Holm p ≤ 0.05 | +0.0183, t 1.40, Holm 0.085 | +0.0228, t 1.92, Holm 0.063 | **no / no** |
| Leg 1 with entry order out (extra hurdle) | > 0, t ≥ 2.0 | +0.0289, t 2.19 | +0.0338, t 3.06 | yes / yes |
| Leg 2: model − geometry + cost (W3) | > 0, paired t ≥ 2.0 | −0.0244, t −1.75 | −0.0200, t −1.37 | no / no |
| Leg 3: gap | ≥ +0.05R, t ≥ 2.0, > 0 w/o best session | −0.0101R, t −0.57 | +0.0081R, t 0.54 | no / no |
| Above all 30 whole-window null refits | | 3rd of 31 | 1st of 31 | no / yes |
| Gap > 0 w/o top 2 sessions; in both ARENA halves; best-session share < 50% | | no; no; n/a | no; no; 64% | no / no |
| Rank skill > 0, twins collapsed; first lot per setup-symbol-session | | +0.022; +0.019 | +0.020; +0.024 | yes / yes |
| More than half of 169 setups with gap > 0 (also twins collapsed, also above the largest random share 58.0%) | | 52.7%; 50.3% | 50.3%; 47.1% | no / no |

Leg 1 holds for neither primary: FAIL.

## Checks that held
- Blind replication (analyst B) equals analyst A's per-lot scores to 1e-16; both skeptics' engines and re-fits
  match exactly.
- No look-ahead: features rebuilt after deleting every later bar are identical; quote fields equal `signals.info`
  on every lot; folds, purge, date fence and training-only setup statistics pass; missing values never vary inside
  a cell (except `or_pos`, 5 lots).
- The measures are unbiased under the null at the real cell sizes (2,000 within-cell permutations: mean 0.0000 /
  +0.0002R) and the day t is calibrated. Session clustering is required: a lot-level permutation p would have
  passed both primaries (0.0025 / 0.0010).
- Cost basis (v2 basis: unchanged), price basis, twins, repeat lots and special exits change nothing.
- The +0.05R gap is ruled out for both primaries (80% / 91% power); a +0.03R gap is not ruled out for W2.

## Corrections for anyone building v4
- **Shared tape inside a cell.** Lots of one (setup, session) cell share one SPY path; side × SPY drift ranks at
  −0.114 (t −9.98) inside cells and +0.80R per unit between a setup's sessions. Do not put a session-path column
  (SPY drift, running day counts, the clock) into a model scored inside cells without a path-neutral measure.
  v0-v2's inside-setup side lines carry the same fault.
- **Entry order.** The −2R latch decides which later lots exist; entry order alone "ranks" at +0.054 (t 3.69) on
  Graveyard-journal lots and +0.007 elsewhere. Always show the order-neutral form beside the raw one.
- **Rank skill on R can be the R unit.** A score that picks lots whose R sits nearer zero lifts a losing book's
  R without picking winners (W2: rank corr with |R| −0.046, t −4.46; win-rate gap 0). Register the win-rate gap and
  the |R| rank beside every R gap.
- **A geometry / friction score** must be read on R from the reference price and before costs as well as net, and
  with Graveyard-journal lots split out, before it is called rank skill.
- **Minimum detectable effect:** use the fitted score's own session spread or shuffled-target refits, not random
  scores (fitted scores are 1.4-2.0 times as spread). Shuffled-target nulls are needed for the control too.
- **The paper fill equals the decision quote on 69% of lots** (within 1 cent on 86%); "fill-built" inputs are
  mostly quote-built.
- `mcf.research.meta.entry_meta` does not exist; hand `trades.meta` to `cost_r_lr8` and reset `meta` to
  `signals.info` before building features (`v3_build_dataset.py` does this). 65 of the 114 corrected lots are OOS.
- A 36-session window finds a rank skill of about 0.035 four times in five; 0.027 needs 60-70 sessions.

## What v4 should try (lane M, REGISTRY rows)
1. KM-20: a shared-path-safe within-setup measure (tool), with the win-rate gap and |R| rank; re-read v0-v3.
2. KM-19: frozen v3 forward read, once, on sessions from 12-28: the geometry control and a no-fit friction rank,
   net / gross / from the reference price (with KM-09 / KM-11 / KM-17).
3. KM-21: a small ranker trained on cell-demeaned pairs with no clock, count or tape column (one configuration).
4. KM-22: names in play across setups: is there a symbol-day component shared by different setups' lots?

Files: `PLAN_V3.md`, `v3_build_dataset.py`, `v3_train.py`, `v3_results.json` (all registered metrics; post-hoc
counts are in NOTES.md §5); run folder `research/kestrel/runs/2026-12-31-KM-within-setup/` (NOTES.md first).
