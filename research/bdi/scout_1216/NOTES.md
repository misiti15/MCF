Educational only — not financial advice

# Outside-ideas scout — 2026-12-16 (Wednesday, after the close; LIGHT SCAN, test step skipped)

Light scan (usage), test step (4) skipped: other after-close work is still running tonight (a Workbench deploy PR in progress, a 1.2M-token Workbench swarm, the time-of-day study TOD-1216 and Compass 2.0 already ran). Owner condition 2026-11-19: "light scan only on tight-usage nights". Not Monday: sources on 2+ consecutive failures (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) skipped (next retry Monday 2026-12-21); Reddit still awaits REDDIT-YES (not tried). Strictly read-only toward every source; no user names or personal data recorded; downloads kept in their own scratch directory and parsed with `python3 -I`, nothing executed. Ideas deduped against research/backlog.jsonl (1,288 lines) by mechanism. LONG ideas and new mechanisms looked for first.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 20 | New since 12-15: 2612.23417 LEXICON (language-anchored factors, cross-sectional return prediction, not intraday). Rest seen 12-15 (LOB mid-price, bond ML, CDS basis, LOB simulation, LLM expected returns). No intraday rule |
| Quantocracy daily list | yes | 50 | New since 12-15: Vertox Quant "My paper on backtest overfitting" (method; echoes configs-tried / locked holdouts), Fx2Owl "If you knew the news in advance..." (thought experiment), Financial Hacker "John Ehlers' last indicator" (prediction filter, no rule spec), Fx2Owl January barometer (annual), Quanter Lab CAN SLIM (multi-week), Strategy Lab risk parity. Nothing intraday |
| Quantpedia RSS | yes | 10 | New 12-16: "Timing Volatility with RSI – a potential crisis hedge" (daily VIX-product timing; not intraday; RSI/volatility already in backlog) |
| Alpha Architect RSS | yes | 5 | New 12-15: factor-investing documentary (no rule) |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | NVDA 10-Q / AI-bubble threads, "AI-built trend system loses most trades" (no spec), 0DTE QQQ pick (options), "zero risk in the SP500" (claim); no rule spec |
| Hacker News front page | yes | 30 | Nothing trading-related |
| TradingView ideas page | yes | 13 titles | Symbol / macro titles only (yields, indices, GLD, SMH, IBIT); no rule spec |
| WebSearch (standard) | yes | 4 searches, ~56 links | see below |
| MCF own gaps | yes | backlog 1,288 lines | dedupe by mechanism |
| SSRN, HN search, SEC/FINRA direct, ETF-issuer pages | skipped | — | 2+ consecutive failures; not Monday; retry 2026-12-21 |
| Reddit | not tried | — | awaits REDDIT-YES |

Reachable 9 of 9 tried (+ own backlog). Items about 155 + 4 web searches.

### WebSearch read (summaries only)
- **Trader interviews with rules:** only evergreen guides (2:1 target off the stop, 38-50% pullback of the opening leg with a buy stop) — pullback-of-opening-leg entries are already covered by existing families; not new by mechanism.
- **New leveraged / inverse ETFs:** nothing beyond Tradr's 12-02 batch (VLOX, FCEX, MRVQ, three "Triple Threat" baskets; noted 12-09 / 12-15). Housekeeping reminder stands: map MRVQ to MRVL by underlying at the next leveraged/inverse mapping refresh.
- **Market structure:** no December 2026 SEC approval of a closing-auction or tick-size change found (TXSE auction proposal from April 2026, amended June, no approval seen). Nothing touches entries >= 09:50 or exits by 15:55.
- **Intraday predictability papers:** FMG DP961 (Lou-Polk-Skouras; seen 11-25), CESA WP14 negative intraday autocorrelation (seen 11-27), and Aleti-Bollerslev-Siggaard (Management Science 2025): lagged high-frequency factor-zoo returns forecast the market's next intraday return. The last is new to the backlog by name, but it is a fitted many-factor regression (no explicit entry / stop / exit rule) and not from the last 7 days; not kept tonight. Possible later lead for Market Compass (factor-ETF half-hour returns as a SPY direction input after 09:50) if a non-light run wants a concrete rule built from it.

## Ideas kept: 0

Nothing in this light scan was both new by mechanism and a concrete testable intraday rule for US stocks/ETFs. No backlog line added (backlog tests not re-run: backlog unchanged).

## Test step

tested: 0 (light scan). Qualified 0. Configs 0.

## Flags
- Regime dependence (round5 / round6) and 11-19 failure modes (rootcause_1119): nothing found tonight that explains either. FMG DP961's "intermediary risk tolerance negatively forecasts intraday returns" is a market-level regime reading, already seen 11-25; no rule.
- Rule-change context: no live figures are quoted here; ledger changes in effect around this date (ARENA 12-02, HALT-SCALE-1202 from 12-03, ROT-B5 from 12-09, ROT-B6 / GENMOVE-1214 from 12-15) do not touch this note.

## Yield
Last 10 runs (12-03 .. 12-16): 5 new testable ideas (1+1+1+2+0+0+0+0+0+0), 0 qualified. Scale-back rule (< 3 new testable ideas AND none qualified) does not trigger; no decision. Watch: the last six runs added 0; if the next three runs also add 0 the window count falls to 2 (12-03, 12-04, 12-07 drop out) and the decision would be raised then (by 12-21).

## Links
- https://arxiv.org/abs/2612.23417 ; https://export.arxiv.org/api/query (q-fin.TR / ST)
- https://quantocracy.com/ (Vertox Quant, Fx2Owl, Financial Hacker, Quanter Lab titles via the list)
- https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://news.ycombinator.com/rss ; https://www.tradingview.com/ideas/
- https://pubsonline.informs.org/doi/references/10.1287/mnsc.2023.01657 (factor-zoo intraday predictability, via WebSearch summary)
- https://www.fmg.ac.uk/sites/default/files/2026-07/DP961.pdf ; https://www.fernuni-hagen.de/igas/docs/cesa_wp_14.pdf (via WebSearch summary; hosts outside the session network, not fetched)
- https://www.morningstar.com/news/pr-newswire/20261125ny05826/tradr-to-launch-six-new-leveraged-etfs (via WebSearch summary)
- https://www.sec.gov/files/rules/sro/txse/2026/34-105837.pdf (via WebSearch summary)

Educational only — not financial advice.
