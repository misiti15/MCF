# MCF data-source glossary (owner 2026-11-16)

Educational only — not financial advice.

Use these exact names in chat, briefs, dashboard labels and reviews. Never mix sources in one number without saying so.

| Term | What it is | Data | Counts toward promotion |
|---|---|---|---|
| **Live** | Real paper trades in the Alpaca accounts. Dollars = Alpaca P/L; R after costs. | Live broker fills | Yes (1.0 per session) |
| **Shadow** | Forward, signals-only run inside the live runner (run_id 3): same bars and decision points as live, no orders, fills at level B (harder than live). | Live data stream, forward only | Partial, once its weight is measured (SRC-VALUE) |
| **Session replay** | Past recorded sessions re-run through the live runner code (`mcf/replay`): production costs, trade-through limit fills. On days a setup actually traded live it can be scored against live (accuracy); on other days it is a what-if. | Recorded session bars (full universe from 10-06 once storage lands) | Partial (0.35 / 0.2 / 0 by held-out accuracy) |
| **2-year backtest** | The research engine run over ~2 years of Alpaca 1-minute bars (old cache: 1,226 symbols; the full-universe "2-year history" packs replace it once stored), costs in, locked block 2024-11-01..2025-02-28 never read. | Historical 1-minute bars | No — screening only, shown separately |
| **2-year screen** | The Setup Generator's quick pass of the 2-year backtest. Same data as the 2-year backtest; use "screen" only for the Generator's pass. | Same as above | No — screening only, shown separately |
| **2-year history** (bar storage tier) | The full-universe 1-minute bar packs for 2024-09-16..2026-10-05 (store-bars workflow, Releases `bars-<YYYY-MM>`; `docs/live/storage.json` progress "2-year history"). Universe rebuilt point-in-time per session with the live universe filters over every Alpaca asset on a major exchange, active and inactive (delisted names included, against survivorship). Locked block never stored. | Full-universe historical bars | Weight 0 (owner SRCV1 2026-11-17, was 0.175) — comparison only, kept separate |
| **Live session** (bar storage tier) | The full live universe's 1-minute bar packs of every live session from 2026-10-06 (universe.csv the live prep used that day), same releases. The source of session replay from 10-06. | Recorded session bars | As session replay |
| **2-year replay** *(planned)* | The live runner code run over the full-universe 2-year bar storage. Replaces the old 2-year backtest engine once it matches session replay on overlap days. | Full-universe historical bars | No — screening only until SRC-VALUE says otherwise |

Rules:
- Non-live sources are never blended into live counts by trade volume; each source has its own columns and a fixed comparison against live ("Screen vs live").
- Each non-live source's weight is set by measurement (SRC-VALUE: how well it predicted later live results — sign hit rate and size of optimism), re-measured as live data grows.

## Measurement terms (added 2026-12-26, Fable review; report-only)

| Term | What it is | Where |
|---|---|---|
| **Avg R ex-market** (BETA1) | Per setup: the intercept of a fit of trade R on SPY's move over each trade's holding window. One number per setup. | `mcf/analytics/market_beta.py`, dashboard column |
| **Market-adjusted R** | Per lot: R after costs minus side x beta x SPY's move over the lot's own holding window, in R (beta known before the session: per-symbol fit on prior sessions only, shrunk to a prior = signed leverage for known leveraged / inverse ETFs such as TQQQ +3 / SQQQ −3, else 1.0; corrected 12-27). Lots can then be pooled by day, side, family or account. A measurement, not a hedge and not a promotion rule. | `mcf/analytics/madj.py`, research/kestrel/fable_review_1226 |
| **Sessions needed** | Sessions until a true edge of X R per lot (per-day mean, sessions weighted equally) is seen at a two-sided 5% day-clustered test with 80% power (multiplier 1.96 + 0.84 = 2.80), from the sd of the per-day mean R (`sessions_needed`); its mirror `detectable_edge` is the honest error bar of a record. Corrected 12-27: the first version used t = 2, a ~50% chance, so its counts were about half. | `mcf/analytics/madj.py` |

Reading `trades.meta`: use `mcf.research.meta.entry_meta` (decision-time fields) and `exit_tokens` (appended at the exit,
outcome information). Never parse it with a cut at one suffix: rows with `;touch_fill` then fail and "missing" means
"hit its target".
