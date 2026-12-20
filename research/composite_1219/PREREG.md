# COMP1219 — composite score study: pre-registration

*Educational only — not financial advice. Research only: no setup / exit / config / rule change. Written and committed
BEFORE any formula is scored. Owner request 2026-12-19 ("a cumulative ... weighted equation that encompasses all testing
... run them in comparison against the most vetted and tested setups"). Source names per docs/GLOSSARY.md.*

## Question
Does any formula that combines every evidence source (2-year backtest, 2-year screen, 2-year replay sample, parent record,
family/side record, early Live, Session replay / Shadow) predict a vetted setup's LATER live avg R (after costs) better
than Live alone, and how many live days does it save?

## Data (frozen before scoring)
- Live: closed live lots, journal run 1, all 10 accounts, identical signals once, 2026-10-06..2026-12-18, LR8 R after
  costs (`research/factory_1218` live_trades.parquet, 46,192 lots, 53 sessions). Graveyard trades count in the record.
- 2-year backtest: factory_1218 rerun (dates cut 2026-10-05, locked block 2024-11-01..2025-02-28 never read).
- 2-year screen: factory_1218 `screen_src` / prelive features (GEN only).
- 2-year replay sample: `research/replay2y/per_setup.csv` (6-7 historic sessions).
- Parent record: prelive features `par_avg` (parent's live avg before the child's first day, as built by factory_1218).
- Session replay (11-17..12-18, `rruns/aslive`) and Shadow: same-day mirrors of live; they are NOT pre-live sources for
  setups that were live since October, so they enter only test S1 below.
- No new engine, no simulator, no locked-block data.

## Target set (the "most vetted")
- Main panel P25: every setup with >= 25 active live days (counts seen before scoring: 61; 51 with a backtest, 21 with a
  parent, 3 with a screen). Sensitivity: P20 (>= 20 days, 84) and P30 (>= 30 days, 26). Good and bad both included.
- Inputs at age k = the setup's first k active live days + pre-live sources. Outcome = the setup's active days 16..end
  (same outcome window for every age and every formula; P25 has >= 10 outcome days each). Outcome metrics: avg R per
  trade over those days, and avg R w/o best day.
- Ages k = 0 (pre-live only), 5, 10, 15. Live-only is also scored at every k = 1..15 to read "days saved".
- Leakage flags: GEN = mined (best of thousands on the screen), -WB / ULT / RQ = tuned on the backtest, -FD = full-day
  rebuild designed with the backtest. Reported as a sensitivity cut (formulas re-scored without mined/tuned).
- Survivorship: P25 is setups that SURVIVED to 25 days (the foot race seats leaders; FOOTRACE / RETIRE removed others).

## Formulas (32 per age, all reported; 4 ages -> 128 scored cells on P25)
Bias corrections (fixed from earlier studies, not re-fitted): 2-year backtest long -0.19, short -0.10 (factory_1218);
2-year screen -0.18; 2-year replay sample -0.01; Session replay -0.02 (replay_cal 12-18) and Shadow +0.047 (factory S1).
Day noise sigma_day = 0.61R (factory: SE of avg R ~ 0.61/sqrt(active days)).

1. Baselines (3): B0 live raw avg (k = 0 -> constant -0.10); B1 C3-BAR2 shrunk n/(n+150)*avg + 150/(n+150)*(-0.10)
   (current practice); B2 live day-clustered t (ranking only; level = B0).
2. Fixed weights (3): FW(k0) = (k0*pre + k*live)/(k0 + k), pre = mean of the available bias-corrected pre-live sources
   (backtest, screen, 2-year replay sample, parent avg), -0.10 if none; k0 in {5, 15, 30}.
3. Empirical Bayes (5 priors x 4 tau = 20): posterior = (m0/tau^2 + live/SE^2) / (1/tau^2 + 1/SE^2), SE = 0.61/sqrt(k).
   tau in {0.04, 0.07, 0.11, tau_hat}; tau_hat = method of moments (var of avg R minus mean day-clustered SE^2) on setups
   with >= 10 active days that are NOT in the scored panel, by epoch (10-06..11-16, 11-17..12-18) and pooled; pooled used.
   Priors m0: EB-side (time-honest side mean: other setups' live lots dated before the cutoff), EB-fam (time-honest
   family mean shrunk to the side mean with 20 days pseudo-weight), EB-bt (pooled mapping -0.096 + 0.52*bt capped at
   +0.05 where a backtest exists, else EB-side), EB-btshort (shorts with a backtest: mapping; longs: side mean — "shorts
   trust the backtest, longs don't"), EB-all (precision mix of the backtest mapping (var 0.04^2+0.06^2), the 2-year replay
   sample (bias-corrected, var 0.61^2/days), parent avg (var 0.61^2/20 + tau^2), and EB-fam (var tau^2)).
   Cutoff for the time-honest priors = the date of the setup's k-th active day (k = 0: its first live day).
4. Ridge (3 alphas {1, 10, 100} x 2 CV schemes = 6): features live avg_k, live w/o best_k, day t_k, log trades_k, side,
   bt avg (0 + missing flag), bt x short, bt at 2x costs, bt cost, 2-year replay sample avg (0 + flag), EB-fam prior.
   Leave-one-setup-out (LOSO) and leave-family-out (LOFO). Never in-sample.

## Scoring
- Spearman with outcome avg R and with outcome w/o best day; MAE vs outcome avg R; 80% band coverage (EB and FW only:
  pred +- 1.2816*sqrt(post_var + 0.61^2/outcome days)); sign accuracy (pred > 0 vs outcome > 0) with the base rate;
  keep-vs-graveyard: call GRAVEYARD if pred < -0.10, truth BAD if outcome avg <= 0 AND outcome w/o best day <= 0;
  accuracy and balanced accuracy.
- Bootstrap by setup (2,000) for every metric and for Delta(formula - B1) on the same resamples.
- Winner = best mean Spearman across ages 5/10/15 on P25 (k = 0 reported separately). "Beats live-only" only if the
  Delta Spearman 95% CI excludes 0 at that age; the best-of-32 selection is stated next to it, and the winner must also
  rank in the top 5 on P20 to be called robust.
- Days saved = smallest k' at which live-only (B1, B0) reaches the winner's Spearman at age k (k' from the 1..15 curve).
  Live-only at 30 days cannot be measured on a held-out outcome with this data (6 setups have >= 40 days): stated, not
  extrapolated as a result.

## Supplementary
- S1 (substitute test): Session replay days 11-17..12-03 vs live days 11-17..12-03 as the early record -> predict live
  12-04..12-18 (setups with >= 5 days in each half). Replay corrected -0.02R. Spearman + bootstrap.
- D1 (replay match diagnosis, read-only): weekly run 12-18 (`rruns/aslive`, 23 sessions x 9 accounts) vs live journals:
  every unmatched live lot and extra replay lot is classed by the live vs replay signal status at the same
  setup/symbol/side/decision minute (latch, halt, slots, max positions, burst brake, shortability, spread, cost filter,
  no signal on one side, minute +-1). Counts per account; fixes ranked by trades recovered.

Owner rules touched (stated, not changed): SRCV1 (non-live sources weight 0 toward minimums), C3-BAR2 shrunk estimate,
rule 26 guardrails ("replay/2-year 'meets parent' as a pass", "early-kill verdicts < 15 active days / 30 trades").

Educational only — not financial advice.
