# RANK15-1220 pre-registration: a live sessions-and-trades ranking score (written before any scoring)

*Educational only — not financial advice.*

**Owner ask (2026-12-20):** "Create a different way. Maybe sessions and trades based. Thinking a minimum of 15 sessions
and not sure how many trades." Research only: display-only ranking; no config, rule or lineup change; deploys nothing.

## Data (fixed before scoring)
- Live only (journal run 1), all 10 accounts incl. Graveyard (the record follows the setup), sessions 2026-10-06..2026-12-18,
  identical signals counted once (strategy|symbol|date|entry minute), R = LR8 after costs (`mcf.costs.cost_r_lr8`,
  journals not rewritten). Same lot file as factory_1218 / rookie_1219 (46,192 lots, 294 setups).
- Session = active day (a session with >= 1 closed trade for that setup). `-WB` / `-FD` copies are their own setups.
- No Shadow, no Session replay, no simulator, no locked block (2024-11-01..2025-02-28 never read). The composite_1219
  baseline uses the factory_1218 2-year backtest feature file (`prelive/features.csv`, already produced; not re-run).

## Time-honest test
- Inputs = a setup's first S sessions (S = 15 primary, S = 20 check). Outcome = all its sessions after S.
- Panel = setups with >= S + 5 sessions (>= 5 outcome sessions). Sensitivity (1 config): >= S + 3.
- Outcomes: (1) later avg R per trade; (2) later R per session (later total R / later sessions). Secondary: later avg R
  w/o its best later day.
- Metrics per score: Spearman rho vs each outcome; 95% CI from 2,000 bootstrap resamples of setups (seed 1220); delta rho
  vs C3-BAR2 on the same resamples; decision accuracy = AUC of the score for "later avg R w/o best day > 0"; top-10:
  overlap with the true later top 10 (by later avg R) and the mean later avg R of the score's top 10 vs the panel mean.
- Primary metric for the verdict: rho vs later avg R per trade at S = 15, all trade minimums off; "beats noise" = rho CI
  above 0; "beats C3-BAR2" = delta CI above 0.

## Trade minimums (applied to the first S sessions)
none, >= 20, 30, 45, 60, 90, 120 trades, >= 2 and >= 3 trades/session (9 cuts). For each: setups qualifying (count and
share of the panel), and rho (CI) for the winning score and for C3-BAR2 inside the qualifying set. Recommended minimum =
the smallest cut whose rho is not lower than the no-minimum rho by more than 0.05 while losing the least coverage, unless a
higher cut raises rho by > 0.10 with a CI above 0 (then that cut). Current-setup coverage reported for each cut too.

## Scores (all inputs from the first S sessions; every one counted)
1. total R (= R per session x S: identical ranking at fixed S, reported once)
2. avg R per trade
3. session mean of per-session avg R (each session weighted equally)
4. median session R
5. % green sessions — METRIC ONLY (owner guardrail: never pick books by green %); not recommendable unless it clearly
   wins, and flagged then
6. avg R w/o best day
7. avg R w/o top 2 days
8. day-clustered t (t of per-session mean R, `day_t`)
9. trimmed session mean (session R totals, drop best and worst session)
10. session-mean lower bound (score 3 minus 1.28 x its day-clustered SE)
11-15. shrunk session mean, empirical Bayes: w = tau^2/(tau^2 + se^2), se^2 = var(per-session avg R)/S, prior = the
   time-honest side mean (other setups' lots of the same side before this setup's session S; -0.10 if < 50 lots);
   tau in {0.03, 0.05, 0.08, 0.12, 0.20} (5 configs)
16. shrunk session mean with tau chosen by 5-fold cross-validation over setups (grid above, best training-fold rho)
17. C3-BAR2 shrunk score n/(n+150)·avg + 150/(n+150)·(-0.10) (BASELINE)
18. composite_1219 winner: empirical Bayes, short-only 2-year backtest prior (min(-0.096 + 0.52 bt, 0.05) for shorts with
   a backtest, else time-honest side mean), tau 0.04, day noise 0.61 (BASELINE)
19. blend: score 16's form with the composite_1219 prior (short backtest prior, tau 0.04) on the session mean
Config count: 19 scores x 2 outcomes x 2 S x 9 trade cuts + 1 panel sensitivity; all reported in scores CSVs.

## Deliverables
NOTES.md (plain English), scores_S15.csv / scores_S20.csv, by_trade_min.csv, current_rank.csv (current setups with >= 15
sessions and the recommended minimum, by the winning score; total R, avg R, w/o best day, best-day share, day t, w/o top 2
days, current account), 1-2 PNG charts, scripts. Caveats to state: survivorship (panel = setups that lasted S + 5
sessions), one quarter, rule changes inside the window (LR8 11-12, BRAKE-BURST 11-23, ARENA 12-02, HALT-SCALE 12-03,
12-15 / 12-17 moves), and related rules touched (C3-BAR2, W1-BAR, FOOTRACE-EXIT, GY foot race ranking, REPS2-LANE).
