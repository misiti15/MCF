Educational only — not financial advice

# Outside-ideas scout — 2026-12-01 (Tuesday, after the close; normal run, 1 idea tested)

Tuesday: no weekly retry, so the four sources on 2+ consecutive failures (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) were skipped and Reddit still awaits REDDIT-YES. Settled research was cited, not redone, and new ideas were deduped against research/backlog.jsonl by mechanism: turns_1130 (no indicator calls the direction of a turn), lockin_1130 / pileup_1130 / solo_1130 / vprimary_1130, options_1201 (long calls on MCF signals do not beat random days), BDI SECDIR-1130 and SECPERSIST-1201 (sector-direction ideas fail), GOLDFIX1 (11-30, failed). Costs of about 0.10-0.13R per lot are the wall, so ideas with large gross moves per trade were preferred. Strictly read-only toward every source; no user names or personal data recorded.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | **no** | 0 | HTTP 403 from export.arxiv.org (with and without a browser user-agent); rss.arxiv.org refused by the session proxy. First failure; not worked around |
| Quantocracy | yes | 30 | New since 11-30: Portfolio Optimizer (Bitcoin 10-y CMA), Quanter Lab (factor sizing), Nikolai Alexander (shorting leveraged ETFs, daily; LETF1 covers), YuRa (Quasimodo FX H4), Jherek Healy (vol surface), Fx2Owl "Trading the news: is the move over in 30 minutes?" (macro release; covered by reddit-1106-dataday-wait-or-settle) |
| Quantpedia | yes | 10 | Nothing new since 11-17 |
| Robot Wealth | yes | 12 | No post since 10-13 |
| Alpha Architect | yes (RSS) | 5 | Nothing new since 11-30 |
| Elite Trader | yes | 15 | AI-bot day-trading video (luck vs skill), 0DTE ledger, binary-options win rates; no rule spec |
| Hacker News front page | yes | 30 | No strategy items |
| TradingView ideas | yes | 68 tiles | Symbol tiles only |
| WebSearch (standard) | yes | 8 searches, ~110 links | trader-interview rules, intraday predictability 2026, market-structure rule changes, first-hour backtests, Nasdaq 23/5 launch, first-hour → rest-of-day, December seasonality |
| MCF own gaps | yes | backlog 1,222 lines | dedupe by mechanism |
| Skipped (2+ failures, not Monday) | | | SSRN (4), HN search (4), SEC/FINRA direct (3), ETF-issuer pages (3) — retry Monday 2026-12-07; Reddit awaits REDDIT-YES |

Reachable 9 of 10 tried. Items about 175 + 8 web searches.

## Screened and dropped (cited, not re-tested)
- First-hour / first-half-hour SPY return predicts the rest of the day (Rogue Quant post, CXO, Gao et al.): parked as intraday-momentum-paper; live-intraday_momentum exists.
- Macro-release "is the move over in 30 minutes" (Fx2Owl): covered by reddit-1106-dataday-wait-or-settle.
- Volume-burst break + 15-minute hold (secondary write-up of another trader interview): burst families cover it.
- Shorting leveraged ETFs (Nikolai Alexander, Quantpedia 10-23): daily and short; LETF1 (11-20) covered the intraday rebalancing flow.
- Pattern-day-trader rule replacement (reported effective 2026-06-04, intraday-margin framework): account rule, not a setup; sources conflict, no change.
- FINRA overnight trade-reporting exception to 2027-12-31, ADF odd-lot changes: market-structure notes only.

## Ideas kept (5) — all in research/backlog.jsonl
1. **scout-1201-rangex1-inplay-range-newhigh-long (RANGEX1) — TESTED, FAIL 0 of 4, parked.** In-play-by-range new-high long (session range ≥ k × ATR, at the high, above the open, 10:00-13:00). From a secondary summary of a trader interview (universe = names with range > 2× normal).
2. **scout-1201-rangex2-inplay-range-pullback-long (RANGEX2) — idea (post-hoc from RANGEX1).** Same in-play trigger, enter on the first pullback (VWAP or 0.5 ATR off the high). Needs its own pre-registered test with a post-trigger-only random control.
3. **scout-1201-night1-nasdaq-night-session-inplay (NIGHT1) — idea.** Nasdaq's 23/5 night session (21:00-04:00 ET) is planned to start Sunday 2026-12-06 (pending SIP readiness). Night-session volume spike + confirming open as an earlier in-play flag, long at 09:50. Needs ≥ 60 sessions of night-session bars; also a before/after watch of the gap families (no change before evidence).
4. **scout-1201-taxloss1-december-ytd-loser-long (TAXLOSS1) — idea.** Late-December VWAP reclaim in deep YTD losers (tax-loss supply drying up). Not testable on the lab frames: the only unlocked December is 2025 (Dec 2024 is locked); needs Dec 2021-23 minute bars or Dec 2026 live data.
5. **scout-1201-uncmom1-open-volume-share-late-momentum-long (UNCMOM1) — idea.** 2026 paper (China A-shares): opening-half-hour volume share moderates first-half-hour → last-half-hour momentum; single-stock US translation, long at 15:25. Needs raw per-bar volume (lab frames carry volumeRatio only); small gross per trade is the risk against costs.

## Test (pre-registered in the script header, committed in dc98b01ced before the run)

research/bdi/scout_1201/rangex_bt.py → rangex_bt_out.txt. E2 2-year screen on the lab frames (446 sessions, 1,226 names), production + time-of-day costs, one trade per symbol-day, flat 15:55. Locked block 2024-11-01..2025-02-28 never read (lib.months() excludes it; asserted).

Configs this run: **4**. Testing bar t ≥ 0.9 × max(1.5, sqrt(2 ln 4)) = **1.499**. Cumulative project count about 10,157 + 4 = **10,161**.

| Config | n | per session | avg R | t | w/o best day | TRAIN / VALID / LATE | WF + months | random-entry mean (pct) | Pass |
|---|---|---|---|---|---|---|---|---|---|
| k1.25 t1s1 | 22,514 | 50.5 | −0.093 | −4.77 | −0.101 | −0.088 / −0.106 / −0.055 | 9% | +0.096 (0%) | no |
| k1.75 t1s1 | 5,896 | 13.2 | −0.114 | −4.62 | −0.130 | −0.119 / −0.114 / −0.081 | 9% | +0.081 (0%) | no |
| k1.25 t1s05 | 22,514 | 50.5 | −0.112 | −7.91 | −0.121 | −0.114 / −0.116 / −0.068 | 0% | +0.039 (0%) | no |
| k1.75 t1s05 | 5,896 | 13.2 | −0.124 | −5.40 | −0.143 | −0.120 / −0.134 / −0.105 | 9% | +0.025 (0%) | no |

- **Every finalist reported; none passes; nothing qualifies for Testing.** Best-day share is not defined (total R negative). No DECISION card.
- **What it learned (optimistic read, honest numbers):** buying the new high in range-expanded names nets about minus the cost (win rate 50% at 1R:1R, so the gross edge is ~0). The random long entries on the same symbol-days average +0.03..+0.10R — but that pool includes bars before the trigger, so it knows the day turns out in play (look-ahead) and is not a tradable baseline. The lead worth one fresh test is the entry, not the universe: RANGEX2 (pullback after the trigger, post-trigger-only random control), logged as a post-hoc idea.
- Regime flag (long MR worked 2025-26, failed 2023-24): nothing new tonight explains it.
- 11-19 failure modes (rootcause_1119): nothing new found tonight.
- Rule-change context: the backtest applies today's cost models and geometry to the whole window; no live setup is involved, so ledger rule changes inside the window (incl. 11-30 AV50 / ETF-STOP50, 11-27 Friday-review moves) do not affect these figures; ARENA Epoch 4 starts 12-02, after the window. Lab data ends 11-04.

## Links
- https://quantocracy.com/ ; https://fx2owl.com/research/news-release-30-minutes (title + list summary only) ; https://nikolai-alexander.com/research/shorting-leveraged-etfs.html (list summary only)
- https://www.forex.in.rs/lance-breitstein-insights ; https://www.forex.in.rs/momentum-catalyst-discipline (secondary summaries, via WebSearch)
- https://www.mdpi.com/2227-7072/14/2/47 (via WebSearch summary)
- https://www.nasdaqtrader.com/TraderNews.aspx?id=DN2026-8 ; https://www.marketsmedia.com/nasdaq-aims-to-debut-23-5-trading-on-6-december-2026/ ; https://www.jonesday.com/de/insights/2026/09/nyse-and-nasdaq-move-to-23hour-trading-day-overnight-session-is-an-evolution-but-not-yet-a-revolution
- https://roguequant.substack.com/p/i-found-a-one-hour-edge-in-the-s ; https://www.cxoadvisory.com/calendar-effects/stock-returns-around-thanksgiving ; https://quantpedia.com/thanksgiving-and-christmas-trading-strategies/
- https://www.finra.org/rules-guidance/rule-filings/sr-finra-2026-026
- https://alphaarchitect.com/ (RSS) ; https://www.elitetrader.com/ (RSS) ; https://news.ycombinator.com/rss

Educational only — not financial advice.
