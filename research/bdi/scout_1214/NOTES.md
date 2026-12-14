Educational only — not financial advice

# Outside-ideas scout — 2026-12-14 (Monday, after the close; LIGHT SCAN, test step skipped)

Light scan, test step (4) skipped: usage — tonight was a heavy after-close night (nightly loop, consultant, BDI, rotation re-score, Gen move, blocked-signal audit and seat fill all ran as agents; owner condition 2026-11-19: "light scan only on tight-usage nights"). Monday: the four sources on 2+ consecutive failures (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) were due their one weekly retry; the retry request was refused by this session's permission check before any request left the container, so they were **not attempted** and the refusal was not worked around (counted as a further failure; retry Monday 2026-12-21). Reddit still awaits REDDIT-YES (not tried). Strictly read-only toward every source; no user names or personal data recorded; downloads kept in their own scratch directory, parsed with `python3 -I`, nothing downloaded executed. Ideas deduped against research/backlog.jsonl (1,281 lines) by mechanism.

Tonight's context used as a filter: 12-14 was a gap-up (SPY +0.82% / QQQ +1.41% vs the prior close at 09:50) that sold off all day from the 09:50 anchor; index-up-gated longs lost (nightly-1214-upgate-below-0950-anchor) and the BDI gap-up-fail short GUFAIL-1214 failed its 2-year screen. Looked for LONG ideas and anything explaining gap-up-then-fade days with a concrete rule.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 12 | New since 12-11: 2612.18797 market making / informed trading / adverse selection (theory), 2612.14486 semantic dispersion in earnings calls vs stock reactions (multi-day, needs transcripts), 2612.13072 Walrasian theory. No intraday rule |
| Quantocracy daily list | yes | 50 | New since 12-11: Vertox Quant backtest-overfitting paper (method; echoes our configs-tried rule), Fx2Owl "knowing the news in advance" (thought experiment), Fx2Owl January barometer (annual), Financial Hacker "John Ehlers' last indicator" (indicator, no rule spec), Macrosynergy macro ML, Alpha Architect bond-ETF baskets. Nothing intraday |
| Quantpedia RSS | yes | 10 | Only "Quantpedia in November 2026" (digest) new since 12-08 |
| Alpha Architect RSS | yes | 5 | New: "Do ETF Baskets Move Bond Prices?" (bonds, daily). Not intraday equities |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | Bank-stock bear market thread, "crash starting?" thread, NVDA bid thread, 0DTE QQQ pick (options), indicator chat; no rule spec |
| Hacker News front page | yes | 30 | Nothing trading-related |
| TradingView ideas page | yes | ~25 titles | Index / FX / commodity / crypto / single-stock chart calls only |
| WebSearch (standard) | yes | 3 searches, ~37 links | see below |
| MCF own gaps | yes | backlog 1,281 lines | dedupe by mechanism |
| Monday retries (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) | not attempted | — | refused by the session's permission check; not worked around; retry 2026-12-21 |
| Reddit | not tried | — | awaits REDDIT-YES |

Reachable 9 of 9 tried (+ own backlog). Items about 169 + 3 web searches.

### WebSearch read (summaries only)
- **Market-structure news:** no December 2026 closing-auction change or new leveraged/inverse US-equity ETF found; most recent relevant filings are older (NYSE SR-NYSE-2026-11, Feb 2026: DMM auction price for ETP closing auctions; Nasdaq SR-NASDAQ-2025-047: ETP official closing price when the cross is < 1 round lot). Neither touches MCF's entries (>= 09:50) or exits (flat by 15:55). Nothing changes the leveraged/inverse mapping.
- **Trader interviews with explicit rules:** only generic VWAP / ORB / gap-and-go rule lists (stop below VWAP, partial at 1-2R, breakeven after partial) — all covered by existing families and lab exits. Not kept.
- **Gap-up fade / intraday reversal studies:** a 2026 thesis (US stocks 2011-2024: large overnight gap-ups give back part of the gain intraday, strongest in small illiquid names and high-uncertainty periods; authors call it structural, not exploitable after costs), a Concretum Group piece on fading abnormal gaps, the end-of-day last-30-minutes reversal paper (already backlog wi-eod-reversal), an anecdotal "28 intraday reversals in 3 months" blog. Gap-up intraday reversal has ~31 backlog lines (and GUFAIL-1214 failed tonight); not new by mechanism. Not kept. The "high-uncertainty periods" note is consistent with GUFAIL's result (works only on index-down / crash days) — a regime-dependence hint, already covered by round5/round6 and nightly-1214, no new rule.

## Ideas kept: 0

Nothing this light scan was both new by mechanism and a concrete testable intraday rule for US stocks/ETFs. No backlog line added.

## Test step

Skipped tonight (light scan, usage). Tested 0, qualified 0. Configs 0.

## Flags
- Regime dependence (round5 / round6) and 11-19 failure modes (rootcause_1119): the gap-reversal thesis ties gap-up give-back to high-uncertainty periods — the same day-type dependence MCF already logs; nothing new to test.
- Rule-change context: no live figures are quoted here; ledger changes in effect around this date (ARENA 12-02, HALT-SCALE-1202 from 12-03, ROT-B5 from 12-09, ROT-B6 / GENMOVE-1214 from 12-15) do not touch this note.

## Yield
Last 10 runs (12-01 .. 12-14): 12 new testable ideas (5+2+1+1+1+2+0+0+0+0), 0 qualified. Scale-back rule (< 3 new testable ideas AND none qualified) does not trigger; no decision. The last four runs added 0; if the next run adds 0 the window count drops to 7 (12-01's 5 leaves).

## Links
- https://arxiv.org/abs/2612.18797 ; https://arxiv.org/abs/2612.14486 ; https://arxiv.org/abs/2612.13072
- https://quantocracy.com/ ; https://www.vertoxquant.com/p/my-paper-on-backtest-overfitting ; https://fx2owl.com/research/knowing-the-news-in-advance ; https://financial-hacker.com/john-ehlers-last-indicator/ ; https://alphaarchitect.com/bond-etf-baskets/ (titles via Quantocracy / RSS)
- https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://news.ycombinator.com/rss ; https://www.tradingview.com/ideas/
- https://www.utupub.fi/bitstreams/88057d2a-1ee8-4c05-9592-c535a21b502c/download (via WebSearch summary)
- https://concretumgroup.substack.com/p/identifying-stocks-to-fade (via WebSearch summary)
- https://www3.nd.edu/~zda/EOD.pdf (via WebSearch summary; backlog wi-eod-reversal)
- https://www.sec.gov/rule-release/34-103341 ; https://listingcenter.nasdaq.com/assets/rulebook/nasdaq/filings/SR-NASDAQ-2025-047.pdf (via WebSearch summary)

Educational only — not financial advice.
