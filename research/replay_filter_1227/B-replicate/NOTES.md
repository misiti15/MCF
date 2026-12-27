# REPLAY-FILTER-1227 — swarm B (independent replicate)

*Educational only — not financial advice. Research only. Follows ../PREREG.md; code written from scratch (did not read A-*/).*

Predictor = Session replay per-setup aggregates: split B snapshot 2026-09-01..10-21 (`62ba876db9^:docs/live/replay.json`, 84 setups, lab universe, pre-calibration engine, its own "production costs" — not re-costed to LR8, only aggregates exist); split A weekly as-live replay 11-17..12-17 (`origin/claude/replay-weekly-1217`). Outcome = Live (journal run kind paper, all accounts pooled by setup name, R after costs via `mcf.costs.with_cost_r`, LR8 basis), later disjoint sessions: B 10-22..12-24, A 12-18..12-24 (5 sessions). Eligibility >= 10 replay and >= 10 outcome trades. Market adjustment = minus same-session same-direction mean of all outcome trades. Rule-change context: ARENA from 12-02 / HALT-SCALE 12-03 inside B's outcome window.

| config | elig | flag/kept | flagged − kept later live avg R (eq / pooled / mkt-adj) | paired day t | flagged later avg R w/o best day | precision vs base | false discards | result |
|---|---|---|---|---|---|---|---|---|
| B F1 | 69 | 18/51 | +0.076 / +0.085 / +0.064 | +1.21 | −0.110 | 83% vs 88% | 2 of 3 | fail |
| B F2 | 69 | 36/33 | +0.004 / +0.054 / +0.008 | +0.43 | −0.147 | 94% vs 88% | 1 of 3 | fail |
| B F3 | 69 | 18/51 | −0.013 / +0.019 / −0.024 | −0.17 | −0.158 | 100% vs 88% | 0 of 3 | fail |
| B-new F1-F3 | 1 | — | not testable (1 eligible setup) | | | | | n/a |
| A F1 | 56 | 14/42 | +0.170 / +0.073 / +0.169 | +0.77 | −0.063 | 57% vs 71% | 3 of 9 | fail |
| A F2 | 56 | 29/27 | +0.093 / +0.077 / +0.053 | +0.63 | −0.082 | 66% vs 71% | 5 of 9 | fail |
| A F3 | 56 | 19/37 | +0.087 / +0.158 / +0.048 | +1.23 | −0.060 | 63% vs 71% | 4 of 9 | fail |
| A Live bench F1 | 61 | 16/45 | +0.229 / +0.141 / +0.242 | +0.85 | −0.007 | 50% vs 67% | 4 of 11 | fail |
| A Live bench F2 | 61 | 31/30 | +0.079 / +0.133 / +0.073 | +1.20 | −0.084 | 61% vs 67% | 6 of 11 | fail |
| A Live bench F3 | 61 | 18/43 | +0.177 / +0.271 / +0.068 | +2.97 | −0.020 | 50% vs 67% | 6 of 11 | fail |
| B F1 bottom 10% / 20% / 33% (descriptive) | 69 | 7 / 15 / 23 | +0.119 / +0.072 / +0.055 (eq) | +2.25 / +1.11 / +0.91 | | | | sensitivity only |

15 configurations, 0 pass, 0 PROMISING. Verdict: **NO EVIDENCE** — replay-flagged setups did not do worse later; in most configs they did slightly BETTER (mean reversion, consistent with Fable 12-26). Base rate of later-bad in B is 88%, so "most setups lose later" leaves little room for a filter to show precision. Group detail (total R, w/o best day, w/o top 2, day t; best-day share n/a when total R < 0) in results.json; per-setup tables in table_*.csv. Rerun: `python research/replay_filter_1227/B-replicate/run.py <repo root>` after fetching origin/mcf-data*.
