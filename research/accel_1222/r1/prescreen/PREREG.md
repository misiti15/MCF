# PREREG — accel r1 / prescreen (Generator pre-screen before seating), 2026-12-22

Educational only — not financial advice. Research only: no orders, no config/setup/rotation change, no PR.

## Question
Using ONLY information knowable before a setup's first seat, could a pre-screen have refused seats to setups that
ended BAD while keeping the ones that did not? How many seat-sessions (and live R) would it have saved, and what
does it wrongly refuse?

## Honest disclosures written BEFORE scoring
1. **Prior knowledge.** FAC1218 (research/factory_1218, 12-18) already studied pre-live features on ALL 202 setups
   with >= 30 live trades (it saw the setups in my test part). Its findings (shorts' 2-year backtest has rank skill
   rho +0.47, longs none; cost per trade in R is the strongest warning; 2-year screen has no skill; late window and
   shorts a bit better; hold exits worse) shaped the candidate screens below. So the by-setup test part is a clean
   hold-out for any number I FIT, but NOT a blind test of the hypotheses themselves. Every result says so.
2. **Peek.** While checking data coverage I printed the BAD share by side on the verdicted setups
   (fit: long 0.90 / short 0.82; test: long 0.94 / short 0.73). That is a look at test labels for the side feature.
   S1 (side) is therefore contaminated and reported as such; no threshold below was chosen from it.
3. No 2-year backtest rerun here (bar data not on disk, disk tight): backtest features come from FAC1218's
   bt_per_setup.csv (2-year backtest, dates cut at 2026-10-05, engine research/bdi/1104/bt_all.py). It covers only
   setups that had >= 30 live trades by 12-18 (125). Missing backtest -> the screen PASSES the setup (no information),
   pre-registered.

## Data
- Labels: accel/truth verdicts.csv (Live, run 1, LR8 R after costs, 10-06..12-21). Main label BAD vs not-BAD
  (UNDECIDED + GOOD) on the 129 verdicted setups. Secondary: live avg R (all accounts) for setups with >= 30 live trades.
- Split: truth split.json by-setup part (fit 223 / test 103, parent groups kept together). Fit = choose thresholds /
  fit models; test = scored ONCE.
- Seats: setup_sessions.csv, testing accounts only (account != graveyard, seated == 1) = seat-sessions a screen saves.

## Features (pre-seat only)
From the code-branch config block (window, exit geometry, refire, min ADV, SPY/QQQ/breadth gates, prefilter,
time stop, GEN screen block) via FAC1218's build logic; FAC1218 2-year backtest (bt_avg, bt_avg_2xcost, bt_cost =
cost per trade in R); parent's live record before the setup's first live day; NEW: **sibling record** = live trades of
OTHER parent groups in the same (family group, side) dated BEFORE the setup's first seat (n, avg R).

## Screens (all decided here; thresholds from the FIT part only)
- S0 RANDOM: refuse the same share at random (expected values reported analytically).
- S1 SIDE: refuse every long. (contaminated, disclosure 2)
- S2 BT-SIDE: refuse longs; refuse shorts with bt_avg <= 0; short with no backtest passes.
- S3 COST: refuse if bt_cost > 67th percentile of bt_cost among FIT setups that have one; no backtest passes.
- S4 SIBLING: refuse if sibling n >= 100 trades AND sibling avg R <= -0.10 (C3-BAR2 prior); else pass.
- S5 MODEL: ridge (alpha 10, standardised) on live avg R of FIT setups with >= 30 trades; features: short, late
  (window start >= 13:00), open (start <= 10:30), hold geom, holdtr geom, prefilter/gate, refire, bt_cost, bt_avg_2xcost,
  sibling avg R (missing -> fit median + missing flag each). Refuse if prediction < median of out-of-fold (grouped
  5-fold by parent group) predictions on FIT.
- S6 GEN-SCREEN: GEN setups only: refuse if screen valid exp_r < FIT GEN median; non-GEN pass. (replication of "no skill")

## Metrics (test part, scored once)
Per screen on the verdicted test setups: refused share; BAD caught = refused BAD / all BAD (TPR); not-BAD wrongly
refused (FPR, and whether the 1 GOOD is refused); BAD share among refused vs base; one-sided Fisher exact p;
testing seat-sessions saved on BAD vs lost on not-BAD; live R of refused setups in testing accounts.
Secondary (all test setups with >= 30 live trades): mean live avg R kept vs refused, bootstrap 95% CI of the difference.
Same table on FIT (in-sample / out-of-fold for S5) for reference only.

## Firm bar (pre-registered)
A screen is a FIRM accelerator only if on the test part: TPR - FPR >= 0.20, FPR <= 0.25, Fisher p < 0.05, the GOOD
setup is kept, and the secondary difference CI excludes 0. With 8 not-BAD test setups, one setup moves FPR by 12.5
points; say so. Because of disclosure 1, even a pass is labelled "replication on a partly-seen set", not blind.

## Configurations
7 screens (S0..S6), 1 split, 1 label rule. Any extra analysis added after scoring is marked [added].
