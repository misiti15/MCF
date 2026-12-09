Educational only — not financial advice

# Outside-ideas scout — 2026-12-09 (Wednesday, after the close; LIGHT SCAN, test step skipped)

Light scan — usage tight after the 12-09 deep dive (the large multi-agent deep dive and gap swarm ran today and the seat-fill agent was still running), so per the owner's condition ("light scan only on tight-usage nights") the test step was skipped. Wednesday: no weekly retry, so the four sources on 2+ consecutive failures (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) were skipped; Reddit still awaits REDDIT-YES. Not re-read: research/deepdive_1209. Strictly read-only toward every source; no user names or personal data recorded. Ideas deduped against research/backlog.jsonl (1,252 lines) by mechanism.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 25 | New since 12-08: 2612.13072 path-based (functional-data) strategy comparison (evaluation method, no rule), 2612.12087 limit-order fill timing vs adverse selection (order-book level; limit-entry work is a guardrail item), 2612.12276 Walras bourse theory. No intraday US-equity rule |
| Quantocracy daily list | yes | 40 | New: Quanter Lab "O'Neil's CAN SLIM, each letter tested" (daily / multi-week), Strategy Lab risk parity levered (portfolio), Fx2Owl "Buy the dip? a 150-year check" (daily index; MCF's dip-long lesson from BDI 12-08 / 12-09 is intraday and already logged), Unexpected Correlations "LLM stock picks nearly always say Buy" (no rule). Nothing intraday |
| Quantpedia RSS | yes | 10 | Nothing new since 12-08 (value + momentum separation; earnings-season SPY timing = NEWSY1 already) |
| Alpha Architect RSS | yes | 5 | New 12-09: "The Price of Bond-Market Protection" (bonds, out of scope) |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | ES journal, theta selling, 0DTE QQQ ledger (options), NVDA 10-Q deadline (single-name news), "is waiting a bigger edge"; no rule spec |
| Hacker News front page | yes | 30 | Nothing trading-related |
| TradingView ideas page | yes | ~32 titles | Index / FX / crypto / macro chart pages only |
| WebSearch (standard) | yes | 5 searches, ~75 links | see below |
| MCF own gaps | yes | backlog 1,252 lines | dedupe by mechanism |
| Skipped (2+ failures, not Monday) | | | SSRN, HN search, SEC/FINRA direct, ETF-issuer pages — retry Monday 2026-12-14; Reddit awaits REDDIT-YES |

Reachable 9 of 9 tried (+ own backlog). Items about 169 + 5 web searches.

### WebSearch read (summaries only)
- **Intraday relative-strength / first-pullback longs** (TradingView scripts, TradingMarkets first-pullback, a Wealth-Lab SPY-intraday-momentum adaptation with a stock-vs-SPY strength filter): community scripts, no verified numbers; the first-pullback / VWAP-pullback and RS-aligned breakout mechanisms are already in the backlog (BEG-01 ORB-15, RANGEX1/2, LPB, GUX). Not kept.
- **New leveraged / inverse products:** Tradr launched six Cboe-listed leveraged ETFs on 12-02 (inception 12-01), incl. its 2x short Marvell fund (MRVQ) and 2x long Valero / FuelCell single-stock funds plus three "Triple Threat" baskets. Relevance: one more inverse fund for the already-logged **inv-1120-inverse-buy-substitution** (buy the inverse fund when a short on its underlying is skipped for borrow), and new leveraged/inverse tickers the existing guards (inv-1120-short-skip-inverse-guard, bdi-1102-underlying-exposure-cap) must map to their underlying. No new mechanism; not kept as an idea (housekeeping note only: the inverse/leveraged mapping should include the 12-02 Tradr launches).
- **Easy-to-borrow-aware shorts:** Leonard (SSRN Aug 2026, via Alpha Architect 11-13): hard-to-short / high-loan-fee stocks show stronger short-term reversal, but most of it disappears after realized borrow costs (daily horizon). Hu-Jones-Zhang-Zhang (CBOE intraday short-sale flow 2015-2019) — the open-shorting-flow idea is already SHVOLI1. Reading for MCF (not a proposal): the 1,315 borrow-skipped short signals since 12-02 are likely concentrated where the edge would be eaten by borrow cost anyway, which supports the already-approved C3-MECH ETB-universe research rather than chasing the skipped signals. Not kept as a new idea.
- **Concretum "Identifying Stocks to Fade"** (May 2026, paywalled): large overnight gaps in single stocks revert intraday. Already covered by the gap-fade families (BEG-04 quiet gap fade, CWT01, SQZR1, MF/RW gap-down families). Not kept.
- **Market-structure notices (closing auction / rule changes, December 2026):** nothing new found; only older SEC approvals.

## Ideas kept: 0

Nothing this light scan was both new by mechanism and a concrete testable intraday rule. No backlog line added.

## Test step

Skipped tonight (light scan — usage tight after the 12-09 deep dive). Tested 0, qualified 0. Configs 0.

## Flags
- Regime dependence (round5 / round6) and 11-19 failure modes (rootcause_1119): nothing new.
- Rule-change context: no live figures are quoted here; ledger changes in effect around this date (ARENA 12-02, HALT-SCALE-1202 from 12-03, ROT-B5 from 12-09) do not touch this note.

## Links
- https://arxiv.org/abs/2612.13072 ; https://arxiv.org/abs/2612.12087
- https://quantocracy.com/
- https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ (RSS) ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://news.ycombinator.com/rss ; https://www.tradingview.com/ideas/
- https://www.morningstar.com/news/pr-newswire/20261125ny05826/tradr-to-launch-six-new-leveraged-etfs (via WebSearch summary)
- https://alphaarchitect.com/illiquidity-premium/ (via WebSearch summary)
- https://concretumgroup.substack.com/p/identifying-stocks-to-fade (via WebSearch summary, paywalled)
- https://tradingmarkets.com/?p=1584306 ; https://www.wealth-lab.com/Strategy/RunBacktestPublished?strategyID=97 (via WebSearch summary)

Educational only — not financial advice.
