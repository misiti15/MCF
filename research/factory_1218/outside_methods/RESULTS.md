# Outside methods for fast, honest setup validation (study, 2026-12-19)

*Educational only - not financial advice. Read-only web study; no code, config or trading change. Source names per docs/GLOSSARY.md.*

Table: `ranking.csv` (same folder). Configurations tried: none (literature study, no numbers fitted).

## Where MCF starts (from repo, not new runs)
- research/src_value/NOTES.md (11-17): no non-live source ranks setups (Spearman ~0, 12/12 configs). 2-year screen optimistic +0.157R/trade, sign hit 34% vs 69% naive. 2-year backtest optimistic +0.06..+0.09R (15 setups). Session replay level about right (ratio 0.90, bias -0.03R, CI spans 0) but no rank skill.
- Replay refresh 12-17 (given): match 94.2%, extra trades 10.6%, bias +0.0226R (optimistic), daily corr 0.991 -> still below the 95% tier.
- Shadow: fills B (conservative), scoring not yet mature.
So the outside literature's main lesson already shows up in MCF's own data: **backtest levels are biased up and ranks are noise; what transfers is (a) calibrated simulation of the SAME live days and (b) pooling across similar setups.**

## Outside evidence (key numbers)
- Wiecki et al., "All that Glitters Is Not Gold" (888 Quantopian algos): backtest Sharpe predicts out-of-sample with R^2 < 0.025; gap grows with the number of backtests run; ML on backtest *behaviour* features reached hold-out R^2 = 0.17; last in-sample year most predictive.
- McLean-Pontiff 2016: anomaly returns -26% out-of-sample, -58% post-publication. Quantpedia (QuantConnect backtests): Sharpe -33% mean / -44% median out-of-sample.
- Liu, arXiv 2604.18821 (1,726 commercial strategies): pro-forma carries little into live; mostly launch-regime exposure.
- arXiv 2608.27734: search-aware evaluation (trial-count deflation + PBO + holdout) rejected every LLM-discovered strategy (budgets up to 100); a deliberately leaky Sharpe-35 oracle still PASSED DSR/PBO -> structural leakage guards matter more than statistics.
- Jensen-Kelly-Pedersen 2023 (JF, 153 factors): hierarchical Bayes lifts replication 35% -> 83%, lower false discovery at little power cost. Chen-Dim arXiv 2311.10685: empirical Bayes on 136k strategies beats the Harvey-Liu-Zhu FDR hurdle (which nearly all fail).
- Bailey-Borwein-Lopez de Prado-Zhu: CSCV estimates the probability of backtest overfitting with small error; DSR (2014) deflates for N trials and fat tails.
- Racing / bandits: F-race (Birattari; irace) drops candidates once Friedman + pairwise tests show them worse; top-two Thompson sampling (Russo) is within 2x of optimal best-arm allocation; mixture SPRT gives always-valid bounds under daily peeking.

## Top 8 for MCF (ranked by value / cost)
1. **Family empirical-Bayes shrinkage** - replace C3-BAR2's fixed prior (-0.10, k=150) with a data-estimated family prior and k (between-setup variance). A brand-new setup gets a day-0 estimate = its family's live mean, updated per live day. Files: mcf/analytics/robust.py, mcf/report/primary_candidates.py, mcf/report/footrace.py, research/reps2/nightly.py, research/src_value/score.py. 2-3 days. High. **Owner ask: changes rule 23 shrink.**
2. **Racing allocation of live reps** - top-two Thompson / F-race on day-clustered R decides who plays when slots bind (allocation only: no early kill). Files: research/reps2/nightly.py, mcf/rotation.py, docs/live/footrace.json, mcf/report/arena_reps.py. 2-4 days. High. **Owner ask if any early stop: rule 26 guardrail "early-kill verdicts < 15 active days / 30 trades".**
3. **Shadow every new setup from day 0** (parallel incubation, no slots) and score it with shadow_calib's held-out tiers. Files: mcf/execution/shadow.py, research/reps2/fastlane/lane.json, mcf/research/shadow_calib.py, config/effective_sessions.json. 1-2 days. High - the closest thing to "near-live" reps at scale. Weight stays 0 until measured (SRCV1); scope touches W3-PSHADOW / REPS2-LANE -> owner ask.
4. **Fill + trigger calibration from live fills** (implementation-shortfall log per fill; fit cost by spread bucket / time / family; chase the 10.6% extra trades, the biggest gap to 95%). Files: mcf/replay/livecal.py, mcf/replay/fast.py (parameters only, no new engine), research/replay_cal/. 2-3 days. Medium-high: reaching 95% unlocks 0.2 weight per the existing table.
5. **Search-aware deflation** - log every GEN / Workbench trial; deflate screen R by the expected max of N trials (DSR). Files: mcf/research/generator/screen.py, expect.py, summary.py, docs/live/generator_lab.json. 1 day. Medium; targets the +0.157R screen optimism.
6. **Meta-model on behaviour features** (screen R, last-12-month R, trade frequency, family, mechanism, trial count, replay R, best-day share) -> later live avg R, purged by time and grouped by setup. New research/src_value/meta.py. 2-3 days. Medium; N ~230 setups, overfit risk - result feeds #1's prior only if src_value's weight rule passes.
7. **CPCV + PBO** on the 2-year backtest for Workbench/GEN selection (locked block excluded). mcf/backtest/ splitter, research/workbench/RULES.md. 3-4 days. Medium-low given backtest rank skill ~0 so far.
8. **Session-block bootstrap** -> verdict probabilities (P(avg R > 0), P(> +0.05)) mapped to "amazing / viable / low / go". mcf/analytics/robust.py, mcf/report/footrace.py. 0.5-1 day. Low-medium, cheap, makes labels plain-English.

## Factory sketch (optimistic, honest)
Generate (trial-logged, leakage-guarded) -> 2-year screen, deflated, rejects only "really bad" -> Session replay of the live days (level check, calibrated) -> Shadow from day 0 (parallel reps) -> live arena reps allocated by racing -> verdict from the family-shrunk posterior. Every stage's weight is earned monthly by research/src_value/score.py, never assumed. Realistic expectation from the literature: off-live evidence can cut live reps needed (pooling + racing) and set a fair level, but will not replace live ranking soon; expect a ~25-45% haircut on any un-deflated backtest edge.

## Sources
https://papers.ssrn.com/abstract=2326253 ; https://papers.ssrn.com/abstract=2460551 ; https://en.wikipedia.org/wiki/Purged_cross-validation ; https://quantpedia.com/quantopians-academic-paper-about-in-vs-out-of-sample-performance-of-trading-alg/ ; https://quantpedia.com/?p=26147 ; https://www.gwern.net/doc/economics/2016-mclean.pdf ; https://arxiv.org/abs/2604.18821 ; https://arxiv.org/abs/2608.27734 ; https://arxiv.org/abs/2311.10685 ; https://alphaarchitect.com/2021/03/is-there-a-replication-crisis-in-finance/ ; https://cs.ubc.ca/labs/algorithms/Courses/CPSC536H-10/Materials/BirEtAl02.pdf ; https://arxiv.org/abs/1602.08448 ; https://arxiv.org/abs/1603.06560 ; https://statsig.com/blog/sequential-testing-explained ; https://markrbest.github.io/paper-vs-live ; https://arxiv.org/abs/1504.06397 ; https://arxiv.org/abs/2007.04838
