Educational only — not financial advice

# Outside-ideas scout — 2026-12-18 (Friday, after the close; LIGHT SCAN, test step skipped)

Light scan (usage): tonight already ran the nightly loop, BDI (RS950 FAIL), the consultant, rotation ROT-B7, seat fill and a re-pick study, and the 19:17 brief is due; disk ~5 GB free. Owner condition 2026-11-19: "light scan only on tight-usage nights". Test step (4) skipped — nothing new by mechanism was found to test anyway. Not Monday: sources on 2+ consecutive failures (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) skipped (next retry Monday 2026-12-21); Reddit still awaits REDDIT-YES (not tried). Strictly read-only toward every source; no user names or personal data recorded; downloads kept in their own scratch directory and parsed with `python3 -I`, nothing executed. Ideas deduped against research/backlog.jsonl (1,289 lines) by mechanism. LONG / up-tape ideas looked for first; RS950 (relative strength vs SPY after 09:50) not re-added.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 25 | No submission newer than 12-16 (seen 12-17). Nothing new |
| Quantocracy daily list | yes | 30 | New since 12-17: Trading the Breaking podcast ("why did the trade lose money", method), Nikolai Alexander "XLP mean reversion: straddle strike" (options), YuRa "AlgoTradingHub templates backtested: 6 tested, none passed" (no rule worth adding), Vertox Quant backtest-overfitting paper (method), Fx2Owl "if you knew the news in advance" (thought experiment). No intraday rule spec |
| Quantpedia RSS | yes | 10 | Nothing new since 12-16 |
| Alpha Architect RSS | yes | 5 | New 12-18: "Can volatility management tame momentum crashes?" (monthly cross-sectional momentum; no intraday rule) |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | 0DTE QQQ pick (options), SPX spreads (options), journals; "Interactive Brokers introduces 24/7 US stock trading" (market structure; overnight only, does not touch 09:50-15:55) |
| Hacker News front page | **no** | 0 | HTTP 419 (rate limit) again — second consecutive failure; now skipped, retry Monday 2026-12-21; not worked around |
| TradingView ideas page | yes | ~24 idea links | BTC / gold / EURUSD chart calls only; no rule spec |
| WebSearch (standard) | yes | 3 searches, ~46 links | see below |
| MCF own gaps | yes | backlog 1,289 lines | dedupe by mechanism |
| SSRN, HN search, SEC/FINRA direct, ETF-issuer pages | skipped | — | 2+ consecutive failures; not Monday; retry 2026-12-21 |
| Reddit | not tried | — | awaits REDDIT-YES |

Reachable 8 of 9 tried (+ own backlog). Items about 141 + 3 web searches.

### WebSearch read (summaries only)
- **Trader rules / interviews:** only TradingView indicator write-ups (e.g. SPY 5-min: momentum lined up above VWAP, stop 1.5 ATR, 2R target, 15:55 time exit) and generic playbooks. VWAP / EMA-alignment / ATR-stop longs are already covered by existing families and backlog lines; not new by mechanism.
- **Up-day / afternoon research:** no 2026 paper on up-day afternoon continuation. Older work (Xu 2017 first-/last-two-hour momentum and reversal; the U-shape where both morning winners and losers earn in the last half-hour, gross of costs) is already in the backlog by mechanism (intraday-momentum / last-half-hour / EOD-reversal lines).
- **Market structure:** Nasdaq Rule 4120 regulatory-halt amendments tied to 23/5 trading (operative 12-06), TXSE corporate-action halt filing (12-01). Neither touches entries >= 09:50 or exits by 15:55; 23-hour trading is already covered (NIGHT1 / GAP23).

## Ideas kept: 0

Nothing was both new by mechanism and a concrete testable intraday rule for US stocks/ETFs. No backlog line added (backlog unchanged).

## Test step

tested: 0 (light scan, usage; no candidate). Qualified 0. Configs 0.

## Flags
- Regime dependence (round5 / round6) and 11-19 failure modes (rootcause_1119): nothing found tonight that explains either. The up-day loss pattern (book −83R on SPY-up days over the last 20 sessions) got no outside mechanism tonight.
- Rule-change context: no live figures are quoted here; ledger changes around this date (ARENA 12-02, HALT-SCALE-1202 from 12-03, ROT-B5 from 12-09, ROT-B6 / GENMOVE-1214 from 12-15, ROT-B7 from 12-21) do not touch this note.

## Yield
Last 10 runs (12-07 .. 12-18): 3 new testable ideas (1+2+0+0+0+0+0+0+0+0), 0 qualified. Scale-back rule (< 3 new testable ideas AND none qualified) does not trigger (3 is not < 3); no decision. Watch: the last eight runs added 0; if Monday 12-21 also adds 0, 12-07's 1 drops out, the count falls to 2 and the decision is raised then.

## Links
- https://export.arxiv.org/api/query (q-fin.TR / ST)
- https://quantocracy.com/ (titles via the list)
- https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://news.ycombinator.com/rss (419) ; https://www.tradingview.com/ideas/
- https://www.tradingview.com/script/8mQMofKy/ (via WebSearch summary)
- https://www.cxoadvisory.com/momentum-investing/intraday-stock-price-momentum-and-reversal-trading/ ; https://www.cxoadvisory.com/momentum-investing/when-to-look-for-momentum-and-reversal-intraday/ (via WebSearch summary)
- https://public-inspection.federalregister.gov/2026-24706.pdf ; https://www.sec.gov/files/rules/sro/txse/2026/34-107021.pdf (via WebSearch summary, not fetched)

Educational only — not financial advice.
