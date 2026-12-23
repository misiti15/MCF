# FASTVAL round 3 / ANCHOR: predicting each setup's own replay error

*Educational only, not financial advice. Research only: no orders, config, setup or exit changes, no PRs. The locked
block was never read. Nothing was written in /home/user/MCF. LR8 costs are in every number. Pre-registered in
PREREG.md, with Addendum A written before scoring. The hold-out was scored once by final.py.*

**Data:** Session replay (calibrated, as-traded) lots, 23 sessions 11-17..12-17, against live run-1 lots in the same
cover. Every arm is trained **leave-one-family-out**: the target's family, GEN included, is never in training.
Hyper-parameters were chosen on CAL16 targets only (select_cal16.json): A k=5 with the overlap term, B alpha=1,
C with the classifier.

## Headline rows: per-setup avg R vs live, scope all

| population | arm | setups | setup-level bias [95% CI] | trade-wtd | resid tau | cover 95% | Pearson | sign | sign, near 0 |
|---|---|---|---|---|---|---|---|---|---|
| WIDE | VA (r1 -0.036) | 75 | +0.002 [-0.013, +0.018] | -0.001 | 0.029 | 98.7% | 0.976 | 96.0% | 87.5% |
| WIDE | **H hybrid** | 75 | +0.009 [-0.007, +0.026] | +0.011 | 0.040 | 98.7% | 0.974 | 97.3% | 91.7% |
| WIDE | C surrogate | 75 | +0.012 [-0.002, +0.026] | +0.008 | 0.027 | 98.7% | 0.981 | 97.3% | 91.7% |
| GEN | VA | 100 | -0.022 [-0.043, -0.002] | -0.035 | 0.075 | 93% | 0.970 | 95% | 90.2% |
| GEN | **H** | 100 | -0.011 [-0.031, +0.009] | -0.019 | 0.074 | 93% | 0.972 | 95% | 90.2% |
| GEN | C | 100 | -0.014 [-0.034, +0.006] | -0.025 | 0.068 | 92% | 0.973 | 95% | 90.2% |
| EXT | **H** | 102 | -0.022 [-0.043, -0.003] | -0.020 | 0.074 | 91.2% | 0.964 | 93.1% | 89.6% |
| OLD8 | **H** | 8 | +0.057 [+0.026, +0.091] | +0.027 | 0.048 | 100% | 0.989 | 100% | 100% |
| OLD8 | VA | 8 | +0.040 [+0.013, +0.071] | +0.019 | | 100% | 0.991 | 87.5% | 75% |

All rows, including arms A and B, the STRICT regime, the clean scope and H+m, are in results.json under step2.

**Pre-registered PASS test:** every population needs |bias| <= 0.01, a 95% upper CI <= 0, 95%-interval coverage
>= 90% and sign agreement >= 90%. **No arm passes** (results.json PASS_all_populations).
- H fails on bias: WIDE has its upper CI above 0, GEN and EXT are too pessimistic, and OLD8 is optimistic.
- Coverage and sign pass for H on every population.

## Why it fails

Each setup's replay error cannot be predicted from anything known before the setup trades.
- Raw replay − live correlates with every covariate at |r| < 0.13: lots/session, extra share, transplant coverage,
  ETB, spread, book, burst.
- It is flat across live-lot quartiles: +0.023 / +0.023 / +0.011 / +0.023R.
- The arms remove little error. Residual tau is 0.027-0.040 on WIDE (VA 0.029) and 0.068-0.074 on GEN (VA 0.075).
- Session worth does not improve. GEN needs about 34 replay sessions to equal 20 live, and 60 replay sessions are worth
  about 29 live for GEN and about 44-48 on WIDE.
- The bias differences between populations (OLD8 +0.04 to +0.06, EXT -0.02 to -0.03) look like setup-level noise of
  tau 0.03-0.07 over small sets, not a covariate effect.
- On 8 setups, the bar of "|bias| <= 0.01 and upper CI <= 0" cannot be met by an unbiased method: the OLD8 CI
  half-width is about 0.03R.

## What did improve

- **Arm C** (trade-level live surrogate: P(live twin) and E[live − replay R]) is the best arm. It has the lowest tau
  and the best ranking, with Pearson 0.981 and 97.3% sign agreement on WIDE.
- **Near-zero sign agreement** (|live| < 0.15) on WIDE rose from 87.5% with VA to 91.7% with H and C.
- **Date split** (train on sessions <= 12-02, score later sessions, C only): WIDE +0.013 [-0.007, +0.033], Pearson
  0.954, sign 91%. That is no better than VA on the same late window: +0.011, 0.948, 91%.

## Verdicts (WIDE, H)

| rule | agreement | false PASS |
|---|---|---|
| C3-BAR2 shrunk | 100% | 0 of 74 |
| SIGN w/o best day | 94.7% | 3 of 68 (VA 2, C 1) |
| FOOTRACE | 96% | 2 of 4 live exits missed |

GEN and EXT: BAR2 98%, SIGN-WO 95%, and no FOOTRACE exits to judge.

## Step 3: shadow

A true never-live set does not exist on disk (Addendum A).

**Chain check** on the 191 setups that have both shadow and live: shadow − g (g = -0.034R from CAL16) reproduces live
at bias -0.013 [-0.029, +0.002], Pearson 0.956 and sign 91.6%. Shadow can therefore stand in as truth for never-live
setups, with a noise floor of about 0.07R MAE.

**LOWREP** (28 setups, labelled as a shadow-based estimate): H bias +0.037 [-0.033, +0.098], Pearson 0.87, sign 82%.
A is the closest arm at +0.011. All arms are noisy.

## Viability bars

- **B1:** replay trade identity is unchanged by a setup-level correction. WIDE is 89.5% match / 14.4% extra.
- **B2 (all-trade):** WIDE passes the ±0.01 band (+0.009 setup-level), but the upper CI is above 0, so it fails "never
  optimistic". GEN and EXT fail as too pessimistic, and OLD8 fails as optimistic.
- **B3:** passes on WIDE, GEN, EXT and OLD8 for H (Pearson 0.96-0.99, sign 93-100%).
- **B4:** the arms cost 0.02 s per setup, plus about 22 s nightly to refit all families. FASTSIG needs 5-20 s per
  setup-session, so 60 sessions take about 5-20 min per setup.

## Configurations

114 configurations, listed in results.json:
- CAL16 selection: 13 configs (A 8, B 3, C 2) plus 2 references.
- Final scoring: arms × populations × scopes.
- STRICT regime, date split and H+m.

Post-hoc diagnostic, labelled and selecting nothing: correlation of replay error with covariates and by lot quartile.

## Files

PREREG.md, prep.py, arms.py, select_cal.py, final.py, shadow_prep.py, results.json, select_cal16.json,
pred_lofo.csv, pred_strict.csv, intervals_lofo.csv, setups_scored.csv, data/.
