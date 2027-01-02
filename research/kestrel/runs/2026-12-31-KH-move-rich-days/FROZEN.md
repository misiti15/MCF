Educational only — not financial advice

# KH-08 Move-rich days — FROZEN (before the one HOLDOUT pass)

Written 2027-01-02 ~06:50 ET by the WK-05 weekend resume (research/week_review_1231/WEEKEND_TASKS.md), from the
registered PREREG.md and the committed build. Every choice below was made on DEV-score (175 sessions, 2-year history
bars, bar-built counts) by `code/dev.py` -> `results/dev.json`. **No HOLDOUT target or lag has been read**
(`load()` leaves them NaN; `dev.py` asserts it). Configurations run on DEV: 59 registered less C6 and the
HOLDOUT-only views = A 34, B 14, C 10.

| target | N* (lowest DEV-score MAE of B0..B4, 1% tie rule) | final model F | shock week | DEV-score MAE: N* / F / B5 | thresholds |
|---|---|---|---|---|---|
| T1 N_atr | **B4** (first-20-minute count + trailing-60 median gap) 0.5553 | **ridge, alpha 100**, 34 inputs (VIXY kept) | kept (dropping it changes MAE 0.5283 -> 0.5304, under the 2% rule) | 0.5553 / 0.5283 / 0.5957 | X1 0.86 ATR, X_or 0.86 |
| T2 N_own | **B4** 0.3775 | **ridge, alpha 100**, 34 inputs (common-stock P and A facts) | kept (0.3558 -> 0.3539) | 0.3775 / 0.3558 / 0.3782 | X2 0.76 ATR, X_or common 0.82 |
| T3 N_pct (C5) | B2 (5-session mean) 0.3324 | F's recipe: ridge alpha 100 | kept | 0.3324 / 0.3232 / 0.3149 | X3 4.19% |
| T4 N_cost (C5) | B3 (HAR) 0.3364 | F's recipe: ridge alpha 100 | kept | 0.3364 / 0.2865 / 0.3071 | 2R after the LR8 round trip (label) |

Other DEV-score models (MAE, T1 / T2): ridge 1 0.5957 / 0.3936; ridge 10 0.5572 / 0.3660; Poisson 0.6948 / 0.4374;
tree 0.5625 / 0.4115. Alpha 100 is the edge of the registered grid; no alpha outside {1, 10, 100} was or will be run.

**DEV-score result, stated before the holdout (F vs N*):** T1 MAE ratio 0.952, day t (Newey-West 5) 1.08, Spearman
0.49; T2 MAE ratio 0.943, day t 0.78, Spearman 0.65. On DEV, F does NOT beat the first-20-minute count baseline by
the bar. Per PREREG section 7, F is frozen and scored once all the same; the bar does not move.

**Recipe on the HOLDOUT (unchanged from PREREG section 6):** monthly refit on the first good session of each month,
training = every good session from 2025-04-08 to 6 good sessions before the refit date, inputs standardised on the
training window, seed 808. One script: `code/holdout.py` (refuses a second run: it exits if `results/holdout.json`
exists).

**Hashes (sha256):** `code/holdout.py` 92da81d126b1c3292ef6242a16ef6bac73e20af3c1cf25dad558574397ac9cba;
`code/kh08_score.py` c64b7280dc08351cacfa8066131f5fb5336886ab4dd9641347b6877227e6cf50; `results/dev.json`
4d335679adac77e1906aef9410c6ccbf58cc3c53f538d3d4cbefd70ca12dd69c; `build/sessions.csv`
2c4df840921e6ee85c4fbc4c69566a5ab2d8a17e78d278465eab2aa585e59223; `build/holdout_targets.csv`
830b93a626c9b29f7ea4f3881f6a0b247b3271c8fc3db8027b3a9a00cdb4496c.

**Process deviations from PREREG section 10 (disclosed before the score):** the three analysts and three skeptics
were one scorer in one session (the original swarm run ended with nothing scored); the skeptic checks run are the
statistics ones in the script (Newey-West lag 0 / 5 / 10, block bootstrap, drop-top-2, by tier, share version,
with / without FOMC). The leak skeptic's raw-bar rebuild was NOT repeated: it relies on the build's own audit
(BUILD.md section 5: 0 changed cells on 4 cut packs). Interpretations fixed here: B4 and B5 on T2 use `a20_c`;
C2 needs at least 20 earlier forecasts; C6 counts names with `reaction_date` = the session and timing not INTRADAY.

Rule 26 fence unchanged: the output is one count forecast per session for a report line. Never a switch, a sizing
dial, a cap or a direction call.
