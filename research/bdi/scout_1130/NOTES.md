Educational only — not financial advice

# Outside-ideas scout — 2026-11-30 (Monday, after the close; normal run, 1 idea tested)

After-close work was finished, so the test step ran (kept small: 1 test). Monday, so the sources that failed twice were retried once (weekly retry). Today's settled research is cited, not redone, and new ideas were deduped against it by mechanism: research/turns_1130 (no indicator calls the direction of a turn after costs), BDI SECDIR-1130 (sector-direction trading of big movers fails after costs), solo_1130 / pileup_1130 / vprimary_1130 (no single leaderboard setup holds up alone), lockin_1130 (lock-in rules are mostly a size cut). Costs of about 0.10-0.13R per lot are the main wall, so ideas with large gross moves per trade were preferred. Strictly read-only toward every source; no user names or personal data recorded.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST / PM (export API) | yes | 40 (8 new since 11-24) | Market impact, agent-role price forecasting, graph factor stat-arb, portfolio optimisation. No intraday US rule |
| Quantocracy | yes | 31 | New since 11-27: "True Backtesting" (method), Quantifiable Edges "persistent selling / washout" (daily), Fx2Owl "six days a month" momentum (monthly), FX carry, LLM-backtest cost audit, Minervini template (daily), YuRa "Gold PM fix reversal" (kept, GOLDFIX1) |
| Quantpedia | yes | 10 | Nothing new since 11-17 |
| Robot Wealth | yes | 12 | No post since 10-13 |
| Alpha Architect | yes (RSS) | 5 | New: "Noise Traders Matter!" (Norway household biases, cross-sectional, not intraday) |
| Elite Trader | yes | 15 | "Livermore Quad Chart - index, industry & two leaders" (sector confirmation; SECDIR-1130 failed), triangle-breakout journal (no spec), 0DTE ledger |
| Hacker News front page | yes (hnrss.org timed out; news.ycombinator.com/rss used) | 30 | No strategy items |
| TradingView ideas | yes | 34 tiles | Symbol tiles only |
| WebSearch (standard) | yes | 7 searches, ~110 links | intraday rule write-ups, new single-stock 2x ETFs (Anthropic IPO, GraniteShares / Tradr), closing-auction filings, intraday predictability papers, Rule 612 half-penny tick, IPO ORB, VWAP trader rules |
| One-off article hosts (yuratrading.com, fx2owl.com, quantifiableedges.com) | no | 0 | outside the session network; titles / list summaries only, not worked around |
| MCF own gaps | yes | backlog 1,217 lines | dedupe by mechanism |
| Monday retries | | | |
| Hacker News search (Algolia) | no | 0 | connection failed again (4 in a row); retry Monday 2026-12-07 |
| SSRN | no | 0 | 403 again (4 in a row); items still seen via WebSearch summaries |
| SEC / FINRA direct | no | 0 | connection failed again (3 in a row); notices via WebSearch |
| ETF issuers' pages (ProShares, Direxion, Tradr) | no | 0 | connection failed again (3 in a row); launches via WebSearch |
| Reddit | not tried | — | awaits the owner's REDDIT-YES |

Reachable 10 of 14 tried (all 4 Monday retries failed). Items about 192 + 7 web searches.

## Screened and dropped (cited, not re-tested)
- Quantifiable Edges "persistent selling → washout rally": a multi-day market-state gate; covered by round 6 (research/ultimate_1119/round6: ret5, breadth20, tr20 gates, 0 of 24 pass).
- Livermore quad (index + industry + two leaders confirm): sector-direction trading, failed today (SECDIR-1130).
- Minervini trend template / VCP: covered by cwt-c-c2-tight-base, sw-w3-mom-gap-near, lh-52wh-fail.
- Fx2Owl intramonth momentum (one week of the month): daily momentum; turn-of-month calendar covered (sw-w3-calendar-near, ex30-TM5).
- Lou-Polk-Skouras "Day destroys the night" (2026 version): market-level, quarterly; the intraday translations failed 11-25 (ONGATE1, TOWID1).
- Heston-Korajczyk-Sadka periodicity (2025 SSRN update): wi-same-halfhour closed by HKS950 (11-17).
- VWAP reclaim / bounce trader rules: covered (vwapReclaim family).
- New 2x single-stock ETFs on Anthropic: rebalancing-flow mechanism already failed (LETF1, 11-20). The IPO itself prompted IPO1 below.
- Rule 612 half-penny tick (compliance 2025-11-03) and odd-lot data (2026-05): market-structure note only. MCF's LR8 cost model uses fixed cushions (max $0.02 or 4 bps on stops), not tick-based spreads, so nothing to change; a realized-slippage check before/after 2025-11-03 would need live fills from that period. Not logged as a setup idea.

## Ideas kept (2) — both in research/backlog.jsonl
1. **scout-1130-goldfix1-london-pm-fix-fade (GOLDFIX1) — TESTED, FAIL 0 of 4, parked.** Fade the 09:30→fix move in GLD+SLV or GDX after the 15:00 London gold PM fix (10:00 ET; 11:00 ET in DST-mismatch weeks). New mechanism for MCF (benchmark-fix flow).
2. **scout-1130-ipo1-new-listing-orb-long (IPO1) — idea.** Long 30-min ORB in new listings, sessions 3-20 after the IPO (large daily ranges, incomplete price discovery). Not testable on the lab frames: the lab universe is today's liquid names (45 late joiners in 1,226, picked with hindsight), so a test needs an IPO calendar plus bars for every listing, delisted ones included.

## Test (pre-registered in the script header, committed in 098b2ab6b1 before the run)

research/bdi/scout_1130/goldfix_bt.py → goldfix_bt_out.txt. E2 2-year screen on the lab frames (446 sessions), production + time-of-day costs, t1s1 (stop 0.25 × daily ATR, 1R target, flat 15:55), one trade per symbol-day. Locked block 2024-11-01..2025-02-28 never read (lib.months() excludes it; asserted).

Configs this run: **6** (4 + 2 NONFIX +60-min controls). Testing bar t ≥ 0.9 × max(1.5, sqrt(2 ln 6)) = **1.704**. Cumulative project count about 10,084 + 6 = **10,090**.

| Config | n | avg R | t | w/o best day | TRAIN / VALID / LATE | long / short | random-bar pct | +1h control | Pass |
|---|---|---|---|---|---|---|---|---|---|
| METALS k0.25 | 198 | −0.158 | −1.90 | −0.170 | −0.191 / −0.066 / −0.348 | −0.173 / −0.145 | 26% | −0.187 | no |
| METALS k0.50 | 32 | −0.283 | −1.45 | −0.364 | −0.233 / −0.381 / −0.500 (1) | −0.249 / −0.339 | 10% | −0.187 | no |
| GDX k0.25 | 191 | −0.094 | −1.30 | −0.100 | −0.141 / +0.027 / −0.579 | −0.122 / −0.070 | 29% | −0.100 | no |
| GDX k0.50 | 55 | −0.298 | −2.24 | −0.322 | −0.376 / −0.018 / −1.096 (2) | −0.519 / −0.126 | 2% | −0.100 | no |
| control METALS +1h | 341 | −0.187 | −3.29 | −0.194 | −0.167 / −0.216 / −0.249 | −0.146 / −0.226 | 63% | — | control |
| control GDX +1h | 220 | −0.100 | −1.59 | −0.104 | −0.157 / −0.017 / −0.095 | −0.037 / −0.161 | 80% | — | control |

- **Every finalist reported; none passes; nothing qualifies for Testing.** No DECISION card.
- **What it learned (optimistic read, honest numbers):** the fix-time fade is only marginally better than the same fade an hour later (METALS −0.158 vs −0.187, GDX −0.094 vs −0.100), and both sides lose; the random-entry baseline on the same symbol-days is −0.07..−0.20R, so at a 0.25-ATR stop the metals ETFs give no post-fix reversal that clears costs. The FX-fix result does not carry over to US metals ETFs at 5-min resolution. GDX VALID was near flat (+0.027, k0.25), but TRAIN and LATE are negative, so there is no lead to follow. Next step for this family, if ever: 1-minute bars around the fix with a wider stop (bigger gross per trade), as a new pre-registered test, not a re-score.
- Regime flag (long MR worked 2025-26, failed 2023-24): nothing new tonight explains it.
- 11-19 failure modes (rootcause_1119): nothing new found tonight.
- Rule-change context: backtests apply today's cost models and geometry to the whole window; no live setup is involved, so ledger rule changes inside the window (incl. today's AV50 / ETF-STOP50 and the 11-27 Friday-review moves) do not affect these figures. Lab data ends 11-04.

## Links
- https://quantocracy.com/ ; https://yuratrading.com/blogs/gold-pm-fix-reversal (not opened) ; https://www.century.ae/en/gold-am-pm-fixing (fix times, via WebSearch)
- https://digital.wpi.edu/downloads/jm214q83x ; https://blog.traderspost.io/article/ipo-volatility-automation-trading-mega-ipos
- https://stocktwits.com/news-articles/business/others/tradr-s-leveraged-et-fs-on-anthropic-begin-trading-monday/cNbimI3R90s ; https://newsable.asianetnews.com/markets/graniteshares-introduces-2x-long-and-2x-short-anthropic-etfs-articleshow-syl19lu
- https://www.sec.gov/resources-small-businesses/small-business-compliance-guides/tick-sizes ; https://katten.com/insights/advisories/sec-revises-tick-size-access-fees-and-round-lot-definition-and-takes-steps-to-disseminate-odd-lot-and-other-better-priced-orders
- https://personal.lse.ac.uk/POLK/research/LPS_ClientelePerspectiveOnEquityPremium_20260603.pdf ; https://papers.ssrn.com/ab_id=5749704 (via WebSearch summaries)
- https://alphaarchitect.com/ (RSS) ; https://www.elitetrader.com/ (RSS) ; http://export.arxiv.org/api/query

Educational only — not financial advice.
