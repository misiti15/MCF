# FASTVAL round 3 / ANCHOR — pre-registration (written 2026-12-22, before any arm is scored)

*Educational only — not financial advice. Research only: no orders, config, setup or exit changes, no PRs. The locked
block 2024-11-01..2025-02-28 is never read. Nothing is written in /home/user/MCF. LR8 cost basis throughout.*

Goal: predict each setup's OWN replay error (replay avg R − live avg R) from things that exist before the setup trades,
so a new setup's fast replay (Session replay / FASTSIG output) can be turned into a live avg R estimate with an honest
interval — with no single global haircut.

## Data (all on disk; no new replay runs)
- Prediction source ("replay"): the calibrated as-traded Session replay lots `r1/livepath/replay_all_lots.parquet`
  (16,117 lots, 244 setups, 23 sessions 11-17..12-17, 9 accounts), joined 1:1 with `r1/pairlearn/data/
  replay_trades_all.parquet` for decision-time features (spread_bps, stop_cost_r, cap_qty, mae_r, mfe_r), and with
  `r1/pairlearn/data/replay_signals_all.parquet` for replay skip reasons (burst brake etc.). FASTSIG reproduces this
  replay at 99.7% signal identity (r2/fastsig), so a new setup's FASTSIG output is the same input.
- Live truth: run-1 lots of `baseline/_all_live.parquet` in the same account-date cover (baseline/tools/
  replay_aslive_cover.csv).
- Borrow: `r2/polltape/data/borrow.parquet` (dated Alpaca snapshots from mcf-data-borrow, nearest earlier snapshot).
- Day type: scratchpad/ref_daytypes.csv (09:50 SPY bucket up / flat / down).
- Shadow (step 3): run-3 trades of the 10 account journals already on disk (scratchpad/prim/*.db), LR8 via
  mcf.costs.cost_r, the same way baseline/scripts/tool_shadow.py did it.

## Populations (fixed now; from r2/verdict/populations.json)
- CAL16 (selection set), WIDE (75 scorable hold-out), OLD8 (subset row of WIDE), EXT (102, lower-rep, closest to new
  generator setups), GEN = every GEN-family setup in WIDE ∪ EXT (reported as its own population),
  NEVERLIVE (step 3, defined below). A setup is scorable with >= 10 live and >= 10 replay lots in cover (scorer MIN_N).

## Training regime (primary): leave-one-family-out cross-fit (LOFO)
Family = r2/verdict lib.fam (GEN is ONE family; -FD / -WB twins share their parent's family).
For a target setup of family F, every arm is fitted on the scorable setups of CAL16 ∪ WIDE ∪ EXT that are NOT in F
(their replay lots and live lots). The target's own live record and every setup of its family are never seen. This is
what happens to a brand-new family; GEN is predicted with no GEN setup in training. Hold-out setups of OTHER families
act as training data for a target (cross-fitting); they are never used to SELECT anything.
Hyper-parameter selection: on CAL16 targets only (LOFO predictions), criterion J = mean |resid| + |mean resid|
(setup level, resid = pred − live avg R); ties (within 0.002) go to the simpler / first-listed config.
Secondary regime (reported, not primary): STRICT = training labels from CAL16 only (minus the target's family).

## Covariates (all computed from replay output, the borrow / day-type tables or OTHER setups' live tape — nothing
from the target's live record). Per setup: side (short share), mean entry minute from 09:30, exit mix (share target /
stop / flatten+eod / timestop+other), median stop_cost_r (spread in R units), median spread_bps, log median liquidity
cap (cap_qty × entry price), ETB-borderline share (shorts whose symbol is not easy-to-borrow on the nearest earlier
snapshot, or whose ETB flag changes within ±3 snapshots), log replay lots per traded session, burst share (replay
'burst brake' skips / replay signals of the setup), book load (median count of replay lots open in the same account at
entry), down-day share (trades on 09:50 SPY 'down' days), transplant coverage (share of replay lots with a live lot of
ANOTHER setup — not the setup or its -FD/-WB twins — same symbol + side within 2 min; FASTSIG's coverage idea), replay
avg R, replay day-clustered SE.

## Arms (each predicts a setup's live avg R in the cover from replay output only)
- **A BASELINE-ANCHOR.** Panel = baseline panel of top-traded setups = scorable CAL16 ∪ WIDE (>= 15 lifetime live
  sessions) outside the target family. d_k = replay_k − live_k. Distance = Euclidean on the z-scored covariates (z from
  the panel) minus w_ov × symbol-day Jaccard overlap (replay trade tapes). pred = replay_new − Σ w_k d_k over the k
  nearest, w_k ∝ 1/(dist_k + 0.5). Grid: k ∈ {3, 5, 10, 20} × w_ov ∈ {0, 2} = 8 configs. Native interval: pred ±
  z·sqrt(weighted var(d_k) + se_rep²).
- **B COVARIATE BIAS.** Weighted ridge (weights 1/(se_rep² + 0.03²)) of d on the z-scored covariates (intercept =
  shared bias, unpenalised). Grid: alpha ∈ {1, 10, 100} = 3 configs.
- **C LIVE-SURROGATE (meta-labelling, trade level).** Training lots of the training setups are matched 1:1 to their
  live lots (score_method._match, 2 min). Two gradient-boosted models (sklearn HistGradientBoosting, depth 3, lr 0.05,
  200 iters, min leaf 200, l2 1.0): P(replay lot has a live twin | features) and E[live R − replay R | twin, features].
  Lot features: side, entry minute, exit reason, replay r, mae_r, mfe_r, spread_bps, stop_cost_r, log liquidity cap,
  ETB-borderline flag, day type, book load at entry, setup lots in the prior 10 min (burst), transplant flag. Live-only
  lots (live had, replay did not) enter as a pooled rate ρ (live-only / matched) and offset δ (their mean R minus the
  setup's matched live mean) from training setups. Setup pred = [Σ p_i (r_i + g_i) + ρ Σ p_i · (m̂ + δ)] /
  [(1 + ρ) Σ p_i], m̂ = Σ p_i (r_i + g_i) / Σ p_i. Grid: C1 (classifier + regressor), C2 (regressor only, p ≡ 1) =
  2 configs. Splits are by family (LOFO) and, as a secondary check, by date (train on sessions <= 12-02, predict the
  target setups' lots after 12-02 against live after 12-02). Never by random lots.
- **H HYBRID (the pre-registered headline).** Equal-weight mean of the selected A, B and C predictions. No margin.
- Intervals for B, C and H: normalised jackknife+ conformal — nonconformity |resid_j| / sqrt(a² + se_rep_j²) over the
  LOFO predictions of scorable setups OUTSIDE the target's family, a = DL tau of those residuals; 80% and 95%.
- Secondary, labelled diagnostic: H + m, m = smallest 0.005R step making the CAL16 setup-level bias 95% upper CI <= 0.
  It is shown, never selected.

## Step 2 metrics (each population; scope all; WIDE also clean)
Setup-level bias (mean pred − live) with 95% CI (setup bootstrap 2,000, seed 7); trade-weighted bias (weights = live
lots) with weighted-bootstrap CI; share of setups optimistic; residual tau (DerSimonian-Laird with the day-clustered
paired SE, r2/verdict lib.paired_d); 80% / 95% coverage of live avg R; Pearson / Spearman; sign agreement overall, in
the |live avg R| < 0.15 zone and where |live| > 1 SE; verdicts (C3-BAR2 shrunk, FOOTRACE-EXIT, SIGN of avg R w/o best
day, RETIRE-R3) computed from replay lots shifted per setup by (pred − replay avg), confusion vs live, false PASS
counted; session worth per family (lib.worth on pred − live: M(60), replay sessions for 20 live).
**PASS test (per arm and H):** on EVERY population (WIDE, OLD8, EXT, GEN, CAL16 shown) |setup-level bias| <= 0.01R AND
95% upper CI <= 0 (never optimistic); 95%-interval coverage >= 90%; sign agreement >= 90% overall.
Viability bars: B1 = replay trade identity (unchanged by a setup-level correction; reported via score_method.score);
B2 = all-trade level bias (setup-level and trade-weighted) ±0.01R, never optimistic; B3 = setup Pearson >= 0.9 and sign
>= 90%; B4 = measured arm compute per setup + FASTSIG's measured 5-20 s per setup-session.

## Step 3 — never-live truth through shadow (shadow-based estimate, labelled as such)
NEVERLIVE = replayed setups NOT scorable against live (< 10 live lots in cover) with >= 10 shadow lots (run 3, any
mode) on cover account-dates. Truth proxy = shadow avg R − g, g = setup-level mean (shadow − live) over setups with
>= 10 shadow and >= 10 live lots in cover (outside NEVERLIVE). Arms are applied as fitted for the full pool (the
NEVERLIVE setups have no live label, so all families are available except their own family under LOFO). Reported:
bias, Pearson, sign agreement vs the shadow-based estimate, plus the raw shadow-vs-arm comparison. Also the
shadow-vs-live check on the setups that have both, by arm.

## Discipline
All hyper-parameter choices on CAL16 (13 configs: A 8, B 3, C 2). Hold-out populations scored ONCE by one final script
with the chosen configs; every arm, H, the STRICT regime, the date split and H+m are reported; nothing is picked after
the hold-out score. Every configuration is counted in results.json.

## Addendum A (2026-12-22, written after the data census and BEFORE any arm was scored on any population other than
CAL16 hyper-parameter selection)
The pre-registered NEVERLIVE set is EMPTY: the replay is as-traded, so every replayed setup was also live; the 51
replayed setups that are not scorable against live have 1-18 replay lots (median 6) and 1-14 shadow lots. True
never-live setups have no replay output on disk (that would need a new FASTSIG run on never-enabled generator setups:
stated as the next step). Step 3 is therefore reported as:
- (3a) LOWREP: non-scorable replayed setups with >= 5 replay and >= 5 shadow lots in cover (28 setups); truth proxy =
  shadow avg R − g, as above. Noisy by construction; reported, not passed or failed.
- (3b) Chain check: on the setups that have >= 10 shadow AND >= 10 live lots (191), how well does the shadow-based
  estimate (shadow − g, g fitted on CAL16 only) reproduce live (bias, Pearson, sign) — i.e. whether shadow can stand in
  for live truth for never-live setups at all; and each arm scored against the shadow-based estimate on the GEN subset
  with both, beside the same arm scored against live.
