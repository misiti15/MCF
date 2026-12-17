Educational only — not financial advice

# Outside-ideas scout — 2026-12-17 (Thursday, after the close; LIGHT SCAN, test step skipped)

Light scan — other after-close work running, test step (4) skipped: a long replay refresh and a recheck agent were still running, and the disk was ~98% full (~1.5-2 GB free). Owner condition 2026-11-19: "light scan only on tight-usage nights". Not Monday: sources on 2+ consecutive failures (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) skipped (next retry Monday 2026-12-21); Reddit still awaits REDDIT-YES (not tried). Strictly read-only toward every source; no user names or personal data recorded; downloads kept in their own scratch directory and parsed with `python3 -I`, nothing executed. Ideas deduped against research/backlog.jsonl (1,289 lines) by mechanism. LONG ideas and new mechanisms looked for first.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 20 | New since 12-16: 2612.26164 TickSSM 3 (nested multi-horizon order-flow forecasting, tick/LOB model, no rule), 2612.26143 (self-evolving agents with symbolic rules, method), 2612.25661 (oligopolistic Kyle models, theory), 2612.25552 (implied-vol surface field theory, options). No intraday rule for US stocks/ETFs |
| Quantocracy daily list | yes | 30 | New since 12-16: Talval "Is insider buying priced in before you see it?" (Form 4 timing; mechanism already INSBUY1, scout-1126-insider-cluster-buy-long), Algorithmic Advantage "What a backtest is really for" (method). Rest seen 12-16 |
| Quantpedia RSS | yes | 10 | Nothing new since 12-16 (RSI volatility timing, daily) |
| Alpha Architect RSS | yes | 5 | New 12-16: "Investors hate tail-risk beta" (cross-sectional, monthly; no intraday rule) |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | Gold BoE/ECB day call, 0DTE QQQ pick (options), "zero risk in the SP500" (claim), journals / P&L threads; no rule spec |
| Hacker News front page | **no** | 0 | HTTP 419 (rate limit) on two tries; one failure, not worked around |
| TradingView ideas page | yes | ~25 titles | Gold / index chart calls only; no rule spec |
| WebSearch (standard) | yes | 4 searches, ~70 links | see below |
| MCF own gaps | yes | backlog 1,289 lines | dedupe by mechanism |
| SSRN, HN search, SEC/FINRA direct, ETF-issuer pages | skipped | — | 2+ consecutive failures; not Monday; retry 2026-12-21 |
| Reddit | not tried | — | awaits REDDIT-YES |

Reachable 8 of 9 tried (+ own backlog). Items about 146 + 4 web searches.

### WebSearch read (summaries only)
- **Trader rules / interviews:** evergreen broker guides (opening-range breakout, breakout + 50% retracement) and VWAP first-pullback guides (separation from VWAP first, RVOL >= 1.5x same time of day, confirming candle). All already covered by existing families / backlog lines (28 backlog lines on VWAP pullback / RVOL); not new by mechanism.
- **New leveraged / inverse ETFs:** nothing beyond Tradr's 12-02 batch (MRVQ, VLOX, FCEX, Triple Threat baskets; noted 12-09 / 12-15 / 12-16). Housekeeping reminder stands: map MRVQ to MRVL by underlying at the next leveraged/inverse mapping refresh. Bloomberg Intelligence count: 340+ leveraged/inverse US launches in 2026 (226 in 2025) — context for the inverse/leveraged twin checks only.
- **Market structure:** no December 2026 closing-auction approval found. TXSE filings dated 12-01 (halt/resume rules for securities with certain corporate actions) and 12-02 (temporary overnight price bands) do not touch entries >= 09:50 or exits by 15:55.

## Ideas kept: 0

Nothing in this light scan was both new by mechanism and a concrete testable intraday rule for US stocks/ETFs. No backlog line added (backlog unchanged).

## Test step

tested: 0 (light scan — other after-close work running). Qualified 0. Configs 0.

## Flags
- Regime dependence (round5 / round6) and 11-19 failure modes (rootcause_1119): nothing found tonight that explains either.
- Rule-change context: no live figures are quoted here; ledger changes in effect around this date (ARENA 12-02, HALT-SCALE-1202 from 12-03, ROT-B5 from 12-09, ROT-B6 / GENMOVE-1214 from 12-15) do not touch this note.

## Yield
Last 10 runs (12-04 .. 12-17): 4 new testable ideas (1+1+2+0+0+0+0+0+0+0), 0 qualified. Scale-back rule (< 3 new testable ideas AND none qualified) does not trigger; no decision. Watch: the last seven runs added 0; if 12-18 and 12-21 also add 0, the window count falls to 2 on 12-21 and the decision is raised then.

## Links
- https://export.arxiv.org/api/query (q-fin.TR / ST) ; https://arxiv.org/abs/2612.26164 ; https://arxiv.org/abs/2612.26143 ; https://arxiv.org/abs/2612.25661 ; https://arxiv.org/abs/2612.25552
- https://quantocracy.com/ (Talval, Algorithmic Advantage titles via the list)
- https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://news.ycombinator.com/rss (419) ; https://www.tradingview.com/ideas/
- https://daytradingtoolkit.com/strategies/first-pullback-to-vwap-trend-strategy ; https://www.tradezella.com/blog/vwap-trading-strategy (via WebSearch summary)
- https://www.morningstar.com/news/pr-newswire/20261125ny05826/tradr-to-launch-six-new-leveraged-etfs ; https://hedgeweek.com/news/wall-street-sees-surge-in-leveraged-funds-as-new-3x-products-launch (via WebSearch summary)
- https://www.sec.gov/files/rules/sro/txse/2026/34-107021.pdf ; https://www.sec.gov/files/rules/sro/txse/2026/34-107028.pdf (via WebSearch summary, not fetched)

Educational only — not financial advice.
