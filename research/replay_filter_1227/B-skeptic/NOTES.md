# REPLAY-FILTER-1227 — swarm B (skeptic, independent code)

*Educational only — not financial advice. Research only. Predictor = Session replay per-setup aggregates (snapshot 09-01..10-21 from docs/live/replay.json @51d391b033, cost basis "production costs" of that time = pre-LR8; weekly 11-17..12-17 @62ba876db9). Outcome = Live (journals origin/mcf-data*, run kind paper, LR8 via mcf.costs.cost_r_lr8), later disjoint sessions only. Rule context: ARENA from 12-02 (split B outcome crosses it; X2/X3 split it). Locked block not read.*

Run: `python load.py <dir>/live.parquet` then `python score.py <dir> <out>` (dir holds snap.json, w1217.json). Output: results.json.

## Result: NO EVIDENCE on every configuration (0 of 15 pre-registered pass; 0 of 6 extras pass)

| config | elig | flag/kept | flagged − kept later Live avg R (EW) | mkt-adj | day-paired t | precision vs base | false discards |
|---|---|---|---|---|---|---|---|
| B F1 | 69 | 18/51 | **+0.076** (wrong sign) | +0.064 | +1.21 | 0.83 vs 0.88 | 2 of 3 good |
| B F2 | 69 | 36/33 | +0.004 | +0.008 | +0.43 | 0.94 vs 0.88 | 1 of 3 |
| B F3 | 69 | 18/51 | −0.013 | −0.024 | −0.17 | 1.00 vs 0.88 | 0 of 3 |
| B-new F1/F2/F3 | 1 | — | untestable (only 1 snapshot setup started live after 10-21) | | | | |
| A F1 | 56 | 14/42 | +0.170 | +0.169 | +0.77 | 0.57 vs 0.71 | 2 of 7 |
| A F2 | 56 | 29/27 | +0.093 | +0.053 | +0.63 | 0.66 vs 0.71 | 4 of 7 |
| A F3 | 56 | 19/37 | +0.087 | +0.048 | +1.23 | 0.63 vs 0.71 | 2 of 7 |
| A Live-bench F1/F2/F3 | 65 | 17/48, 32/33, 19/46 | +0.289 / +0.069 / +0.147 | | +1.03 / +1.04 / +2.43 | below base | 4–5 of 9 |
| B F1 cut 10/20/33% (sens) | 69 | 7/15/23 | +0.119 / +0.072 / +0.055 | | +2.25 / +1.11 / +0.91 | below base | 1–2 of 3 |

Group records (B F1, Live 10-22..12-24, 45 days): flagged 4,591 trades, −407R, avg −0.089, w/o best day −0.110, w/o top 2 −0.119, day t −2.64; kept 14,651 trades, −2,552R, avg −0.174, w/o best day −0.180, day t −4.50. Best-day share n/a (both totals negative).

## Skeptic findings
- **Base rate kills the gate in B:** 88% of eligible setups were later-bad live (avg R ≤ 0) whatever replay said; only 3 later-good setups, and F1 would have thrown out 2 of them.
- **Generator case not testable:** B-new has 1 setup; the snapshot setups were nearly all already live before 10-22. The "replay before live" question is unanswered by stored data.
- **Leakage in B:** 35 of 84 snapshot setups were `as_live` replays of 10-08..10-21 live sessions (predictor ≈ early live record, not an independent replay). Dropping them (X4) is the only config with the hoped-for sign: −0.056 EW, t −1.55, 9 flagged, precision 1.00 vs 0.89 (< +15pp), 1 later-good setup — fails bars 2 and 4; post-hoc, nominal at best.
- **Survivorship in A:** 133 setups with ≥ 10 replay trades had < 10 Live trades in 12-18..12-24 (34 of them F1-flagged) — the 5-session outcome window drops most of the sample; X5 (min 5 live) still wrong sign (+0.073).
- **Flips with window:** X2 (post-ARENA outcome only) EW −0.029 but market-adjusted +0.061, t −0.15; X3 (pre-ARENA) +0.086. Sign is not stable.
- Consistent with Fable 12-26: early laggards did not stay worse (mean reversion), here for replay too.

Configurations: 15 pre-registered + 6 extras (X1 min_live 20, X2 post-ARENA outcome, X3 pre-ARENA outcome, X4 excl as_live, X5 A min_live 5, X6 = duplicate of A F2) = 21 tried, all reported.

Verdict: **NOT SHOWN** — Session replay aggregates do not identify later-bad Live setups out of sample on the stored data. Clean test still requires replaying a Generator batch on past sessions BEFORE live and scoring after ≥ 15 active days (PREREG limits). Replay weight stays 0. Educational only — not financial advice.
