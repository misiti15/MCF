Educational only — not financial advice

# Outside-ideas scout — 2026-12-15 (Tuesday, after the close; LIGHT SCAN, test step skipped)

Light scan, test step (4) skipped: usage is tight tonight — several after-close agents already ran (owner condition 2026-11-19: "light scan only on tight-usage nights"). Not Monday: the sources on 2+ consecutive failures (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) were skipped (next retry Monday 2026-12-21); Reddit still awaits REDDIT-YES (not tried). Strictly read-only toward every source; no user names or personal data recorded; downloads kept in their own scratch directory, parsed with `python3 -I`, nothing downloaded executed. Ideas deduped against research/backlog.jsonl (1,283 lines) by mechanism. Looked for LONG ideas and new mechanisms first.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 15 | New since 12-14: 2612.21695 probabilistic mid-price forecasting from order-book representations (LOB/ML, no bar-level rule), 2612.21541 corporate-bond ML, 2612.20291 CDS-bond basis, 2612.20289 correlation geometry, 2612.19711 LOB simulation, 2612.19340 AI-trader price impact (theory), 2612.17923 LLM expected returns (monthly). No intraday rule |
| Quantocracy daily list | yes | 50 | New since 12-14: Algorithmic Advantage "What a backtest is really for" (lookback selection / method; echoes configs-tried). Rest seen 12-14. Nothing intraday |
| Quantpedia RSS | yes | 10 | Nothing new since 12-12 digest |
| Alpha Architect RSS | yes | 5 | Nothing new since 12-14 (bond-ETF baskets) |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | Lockup / DJT / NVDA 10-Q threads, 0DTE QQQ pick (options), "100% win rate without stops" (claim), pattern-education thread; no rule spec |
| Hacker News front page | yes | 30 | Nothing trading-related |
| TradingView ideas page | yes | ~30 titles | Only symbol / navigation titles parsed (index, FX, yields, crypto); no rule spec |
| WebSearch (standard) | yes | 3 searches, ~53 links | see below |
| MCF own gaps | yes | backlog 1,283 lines | dedupe by mechanism |
| SSRN, HN search, SEC/FINRA direct, ETF-issuer pages | skipped | — | 2+ consecutive failures; not Monday; retry 2026-12-21 |
| Reddit | not tried | — | awaits REDDIT-YES |

Reachable 9 of 9 tried (+ own backlog). Items about 167 + 3 web searches.

### WebSearch read (summaries only)
- **New leveraged/inverse ETFs:** Tradr's 12-02 batch (already noted 12-09: three "Triple Threat" baskets, 2x long VLO / FCEL, MRVQ = -2x MRVL) and Volatility Shares' 3x crypto / commodity trusts (12-10; not US-equity). Nothing new for the leveraged/inverse mapping beyond the 12-09 note; MRVQ should map to MRVL by underlying when the mapping is next refreshed (housekeeping, not an idea).
- **Market structure:** no December 2026 closing-auction change found; Nasdaq / NYSE Arca 23-hour trading from 12-06 is already in the backlog (NIGHT1, GAP23). Nothing touches entries >= 09:50 or exits by 15:55.
- **Trader rule specs:** VWAP-reclaim long (5-min close back above VWAP after trading below it, VWAP flat-to-rising, 10:00-14:00) and an ADX/volume-ranked 2x-bull-ETF variant with a self-reported 13-week backtest. VWAP reclaim has ~35 backlog lines and ADX ~28; not new by mechanism. Not kept.

## Ideas kept: 0

Nothing this light scan was both new by mechanism and a concrete testable intraday rule for US stocks/ETFs. No backlog line added.

## Test step

Skipped tonight (light scan, usage). Tested 0, qualified 0. Configs 0.

## Flags
- Regime dependence (round5 / round6) and 11-19 failure modes (rootcause_1119): nothing found tonight that explains either.
- Rule-change context: no live figures are quoted here; ledger changes in effect around this date (ARENA 12-02, HALT-SCALE-1202 from 12-03, ROT-B5 from 12-09, ROT-B6 / GENMOVE-1214 from 12-15) do not touch this note.

## Yield
Last 10 runs (12-02 .. 12-15): 7 new testable ideas (2+1+1+1+2+0+0+0+0+0), 0 qualified. Scale-back rule (< 3 new testable ideas AND none qualified) does not trigger; no decision. Watch: the last five runs added 0; if the next four runs also add 0 the window count falls to 2 (by 12-21) and the decision would be raised then.

## Links
- https://arxiv.org/abs/2612.21695 ; https://arxiv.org/abs/2612.19340 ; https://arxiv.org/abs/2612.17923
- https://quantocracy.com/ ; https://algoadvantage.substack.com/p/what-a-backtest-is-really-for (title via Quantocracy)
- https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://news.ycombinator.com/rss ; https://www.tradingview.com/ideas/
- https://www.morningstar.com/news/pr-newswire/20261125ny05826/tradr-to-launch-six-new-leveraged-etfs (via WebSearch summary)
- https://www.morganlewis.com/pubs/2026/12/nyse-arca-and-nasdaq-to-launch-23-hour-trading-sessions (via WebSearch summary)
- https://mphinance.github.io/mphinance/leveraged-screener/ ; https://www.tradezella.com/blog/vwap-trading-strategy (via WebSearch summary)

Educational only — not financial advice.
