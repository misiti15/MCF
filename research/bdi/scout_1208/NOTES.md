Educational only — not financial advice

# Outside-ideas scout — 2026-12-08 (Tuesday, after the close; normal run, 1 idea tested)

Usage moderate tonight (other evening jobs done), so the test step ran on one idea with a small pre-declared grid. Tuesday: no weekly retry, so the four sources on 2+ consecutive failures (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) were skipped; Reddit still awaits REDDIT-YES. Not re-tested: today's BDI mechanisms (swing1208-L24, IDXLOW-DIP-LONG, both FAIL). New ideas deduped against research/backlog.jsonl by mechanism (ex30 TM4 is a stock-level 10:00 reversal with no macro calendar, so MAC10 is new). Strictly read-only toward every source; no user names or personal data recorded.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 40 | New since 12-07: 2612.11615 common-shock Hawkes calibration, 2612.11507 forecasting index rebalancing with private inventories (daily; IDXADD1 covers index flows), 2612.10372 RFQ inventory control, 2612.10349 event-contract position limits, 2612.09376 structural attention and sentiment. No intraday US-equity rule |
| Quantocracy daily list | yes | 45 | New: Beyond Passive automated execution (weekly portfolio), Harbourfronts drawdown recovery, Fx2Owl "Trading the news: is the move really over in 30 minutes?" (FX; fed MAC10), Fx2Owl yield-curve inversion, Nikolai Alexander shorting leveraged ETFs (daily decay), Tommi Johnsen insiders vs news (daily; INSBUY1), Aperiodic stock perps overnight (crypto venue) |
| Quantpedia RSS | yes | 10 | New 12-08: combining value and momentum signals destroys alpha (portfolio, out of scope); WTI-expiration ETF effects already screened 12-04 |
| Alpha Architect RSS | yes | 5 | New 12-07: "a positive average daily return can hide a loss" (volatility drag; a reminder that MCF judges total R / w/o best day, no rule) |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | ES journal, 0DTE QQQ ledger (options), NVDA 10-Q deadline (single-name news), WSJ feedback-loops thread; no rule spec |
| Hacker News front page | yes | 30 | Nothing trading-related |
| TradingView ideas page | yes | 24 titles | Gold / FX / crypto chart calls only |
| WebSearch (standard) | yes | 5 searches, ~60 links | 10:00 macro releases (CXO Advisory summary; kept → MAC10), Fx2Owl article (not found by search), afternoon VWAP continuation (only Zarattini-Aziz, known; no new paper), trader interviews with first-pullback rules (forex.in.rs summaries; VWAP / first-pullback families already covered), market-structure notices (nothing new for December) |
| MCF own gaps | yes | backlog 1,248 lines | dedupe by mechanism |
| Skipped (2+ failures, not Monday) | | | SSRN, HN search, SEC/FINRA direct, ETF-issuer pages — retry Monday 2026-12-14; Reddit awaits REDDIT-YES |

Reachable 9 of 9 tried (+ own backlog). Items about 210 + 5 web searches.

## Ideas kept (2) — both in research/backlog.jsonl
1. **scout-1208-mac10-macro-release-continuation (MAC10) — TESTED, FAIL 0 of 4, parked.** On 10:00 release days (ISM manufacturing = 1st session, ISM services = 3rd session, Conference Board confidence = last Tuesday; rule-based calendar, approximate by design), follow SPY's 10:00-10:05 bar (|move| >= 0.10 / 0.20%) in 16 index / sector SPDR ETFs whose own bar agrees, entry at the 10:05 bar close.
2. **scout-1208-mac10f-macro-release-fade (MAC10F) — idea, post-hoc, forward only.** Fade the large 10:00 release move after a 2-bar failure to extend (long side preferred). Seen in MAC10's data, so it may not be scored on the same 2-year window; rare (8 qualifying sessions in 2 years).

## Test (pre-registered in the script header, committed e60c38eb55 before the run)

research/bdi/scout_1208/mac10_bt.py → mac10_bt_out.txt. E2 2-year screen on the lab frames (466 sessions; 68 release sessions: ISM-M 23, ISM-S 23, CB-CONF 22), production + time-of-day costs, one trade per symbol-day, flat 15:55. Locked block 2024-11-01..2025-02-28 never read (lib.months() excludes it; asserted).

Configs this run: **4**. Testing bar day-clustered t >= 0.9 × max(1.5, sqrt(2 ln 4)) = **1.499**.

| Config | n (sessions) | avg R | day t | w/o best day | w/o top 2 days | long / short | TRAIN / VALID / LATE | non-release twin avg R | random pct | Pass |
|---|---|---|---|---|---|---|---|---|---|---|
| thr 0.10% t1s05 | 328 (25) | −0.133 | −1.37 | −0.177 | −0.222 | −0.067 / −0.192 | −0.062 / −0.224 / −0.424 | −0.045 | 64% (random mean −0.147) | no |
| thr 0.20% t1s05 | 116 (8) | −0.373 | −2.89 | −0.498 | −0.584 | −0.410 / −0.348 | −0.296 / −0.568 / −0.432 | −0.135 | 0% (−0.208) | no |
| thr 0.10% t1s1 | 328 (25) | −0.207 | −1.34 | −0.254 | −0.301 | −0.009 / −0.387 | −0.123 / −0.294 / −0.675 | −0.018 | 2% (−0.131) | no |
| thr 0.20% t1s1 | 116 (8) | −0.604 | −2.92 | −0.763 | −0.948 | −0.633 / −0.584 | −0.529 / −0.754 / −0.768 | −0.099 | 0% (−0.194) | no |

Best-day share is not defined (total R negative in every config).

- **Every finalist reported; none passes; nothing qualifies for Testing.** No DECISION card, no decisions.json entry.
- **What it learned (optimistic read, honest numbers):** the 10:00 macro jump does not carry on after 10:05 in ETFs — on release days the follow trade is worse than the same rule on ordinary days and worse than random later entries on the same symbol-days, i.e. the first-minute reaction tends to be given back. That is consistent with the source study's edge living in the first 1-2 minutes (out of reach for MCF's 5-minute bars and >= 09:50 entries, and a guardrail latency item). The fade side is logged as MAC10F, forward only, because it was seen in this data.
- **Regime flag (round5 / round6):** release days are a calendar day-type; MCF's long families should not be gated on them (a day-type switch is a guardrail item) — this is a note, not a proposal.
- 11-19 failure modes (rootcause_1119): nothing new.
- Rule-change context: the screen applies today's cost model and lab geometry to the whole window; no live setup is involved, so ledger changes inside the window (incl. 12-02 ARENA, HALT-SCALE-1202 from 12-03, ROT-B5 from 12-09) do not affect these figures. Lab data ends in early December 2026 (partial month).

## Links
- https://www.cxoadvisory.com/economic-indicators/trade-the-ten-oclock-news (via WebSearch summary)
- https://quantocracy.com/ (Fx2Owl https://fx2owl.com/research/news-release-30-minutes listed; host not opened — outside the session network on earlier runs)
- https://arxiv.org/abs/2612.11507 ; https://arxiv.org/abs/2612.11615
- https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ (RSS) ; https://www.elitetrader.com/ (RSS) ; https://news.ycombinator.com/rss ; https://www.tradingview.com/ideas/

Educational only — not financial advice.
