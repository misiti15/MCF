Educational only — not financial advice

# Outside-ideas scout — 2026-12-21 (Monday, after the close; normal scan, 1 idea tested)

Normal scan. Usage: many after-close agents already ran tonight (nightly loop, consultant, BDI, audit, seat fill), so the test step was capped at ONE idea with a 4-config pre-declared grid. Monday: weekly retry of the sources on 2+ consecutive failures (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages, HN front page) — all failed again (below); none was worked around. Reddit still awaits REDDIT-YES (not tried). Strictly read-only toward every source; no user names or personal data recorded; downloads kept in their own scratch directory and parsed with `python3 -I`, nothing executed. Ideas deduped against research/backlog.jsonl (1,296 lines before tonight) by mechanism. No config change.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 30 | Newest 12-18 (LOB deep-learning mid-price models, Kyle-Back insider model). Nothing at MCF's 5-min / >= 09:50 horizon with a rule |
| Quantocracy daily list | yes | 35 | New: Quantpedia "Internal Bar Strength effect out of sample" (**kept -> IBS1**), Alpha Architect "Dip buying persists in leveraged single-stock funds" (not kept, below), Beyond Passive automated-execution series (method), Handelsmeisterei futures commissions, Quanter Lab PEG (fundamental) |
| Quantpedia RSS | yes | 10 | IBS article 12-21 (read: summary in the feed) |
| Alpha Architect RSS | yes | 5 | LETF-flows article 12-21 (read in the feed) |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | 24/7 IB trading (overnight only), 606-report homework (execution quality), 0DTE QQQ (options), 200-day/50-200 rules vs SPY (daily); no intraday rule spec |
| TradingView ideas page | yes | ~25 titles | Market tiles / chart calls only; no rule spec |
| WebSearch (standard) | yes | 3 searches, ~30 links | below |
| Hacker News front page | **no** | 0 | Monday retry: HTTP 419 (rate limit) again — 3rd consecutive failure; skip, retry Monday 12-28 |
| SSRN | **no** | 0 | Monday retry: HTTP 403 — 7th consecutive failure |
| HN search (Algolia), SEC / FINRA direct, ETF-issuer pages (ProShares, Direxion) | **no** | 0 | Monday retry: hosts outside the session network (proxy 403) — not worked around |
| MCF own gaps | yes | backlog 1,296 lines | dedupe by mechanism |
| Reddit | not tried | — | awaits REDDIT-YES |

Reachable 8 of 14 tried (+ own backlog). Items about 132 + 3 web searches.

### WebSearch read (summaries only)
- **Trader rules:** TradingView VWAP scripts (session VWAP mean reversion 09:45-15:15, stop beyond signal bar, exit at VWAP/band, flat 15:55) — VWAP reversion / reclaim already covered by existing families and backlog lines.
- **Market structure:** no December 2026 closing-auction rule change found (results 2011-2023 only).
- **Working papers:** Lou-Polk-Skouras 2026 "The day destroys the night" (intraday mean reversion to the prior overnight return) — already in the backlog by mechanism (gap-fade / overnight-intraday reversal lines); NBER 35840 asymmetric reversals (daily horizon); CESA WP 14 (15-min reversals, 2025) and the EOD-reversal paper (EODREV1 lineage) — not new.

## Ideas kept: 1

1. **scout-1221-ibs1-prior-day-ibs-etf-long (IBS1)** — prior-day Internal Bar Strength "buy the panic" long in 16 index / sector ETFs, intraday only (entry >= 09:50, flat 15:55). New by mechanism: daily close-location mean reversion as a next-session signal (nearest existing lines: ASYM1 prior-day SPY asymmetry *gate*, heat2-confluence-P feature set — neither is this rule). Tested tonight -> FAIL (parked).

Seen and not kept: Alpha Architect / Luo-Han-Zhang 2026 leveraged single-stock ETF flows (long-fund creations rise after the stock falls; daily-horizon, through authorized participants; the issuer's hedge flow lands at the 16:00 close, after MCF's exit — same mechanism family as scout-1120-letf-rebalance-close-long). IDXADD2 (S&P 500 add post-effective fade, today = first session after the 12-18 effective date) was logged by BD&I 12-19 and is not re-added.

## Test step — IBS1 (1 idea, 4 configs)

Pre-registered in `ibs1_bt.py` (docstring, sha256 2d39f273d20c…, written before scoring). E2 2-year screen (lab frames + daily bars, `research/history2y/lib.py`, read-only), 466 sessions, production + time-of-day costs, lab geometry t1s1, one trade per symbol-day, flat 15:55. Locked block 2024-11-01..2025-02-28 never read (`lib.months()` / `lib.daily()` exclude it; asserted; the first March 2025 session gets no signal because its prior session is in the block). Grid thr {0.10, 0.20} x entry {E0 09:50 close, E1 first 09:50-11:00 close above VWAP}; configs counted 4; day-t bar 1.499. Controls: high-IBS twin (prior IBS >= 0.5) and random entry 09:50-15:00 on the same symbol-days (200 draws). Output `ibs1_bt_out.txt`.

| Config | n | Sessions | Avg R | Day t | w/o best day | w/o top 2 | TRAIN / VALID | Random pct | High-IBS twin | Pass |
|---|---|---|---|---|---|---|---|---|---|---|
| thr0.10 E0 | 769 | 239 | -0.106 | -3.51 | -0.124 | -0.135 | +0.006 / -0.214 | 90% | -0.122 | no |
| thr0.20 E0 | 1,460 | 323 | -0.120 | -3.11 | -0.131 | -0.140 | -0.078 / -0.164 | 86% | -0.122 | no |
| thr0.10 E1 | 678 | 225 | -0.084 | -3.12 | -0.101 | -0.113 | -0.037 / -0.129 | 92% | -0.134 | no |
| thr0.20 E1 | 1,291 | 307 | -0.108 | -3.40 | -0.118 | -0.128 | -0.073 / -0.157 | 82% | -0.134 | no |

Best-day share n/a (totals negative). **Verdict: FAIL 0 of 4; parked.** Admission (CLAUDE.md testing admission): not top-10 standard, and "really bad" (avg <= -0.05 with t <= -2 on every config), so not debatable either; no DECISION.

- **What it learned (optimistic read, honest numbers):** low prior-day IBS is only ~0.02-0.05R less bad than the high-IBS twin inside the next session — the published IBS edge lives mostly in the close-to-close / overnight hold, which MCF does not take, and the small intraday tilt does not cover ETF costs on t1s1 geometry. Post-hoc observation only (not an idea; not scorable on this window): broad-index ETFs (SPY, IWM, MDY) were the positive end and XLU / XLRE / XLF the worst; if a pre-2024-10 bar history is ever loaded, an index-only IBS check is a one-config look there.

## Flags
- Regime dependence (round5 / round6) and 11-19 failure modes (rootcause_1119): IBS1's TRAIN (2025) vs VALID (2026) split is worse in 2026 on every config, i.e. no help explaining MCF's long mean-reversion regime pattern.
- Rule-change context: no live figures quoted; the screen applies today's cost model and lab geometry to the whole window, so ledger changes inside it (ARENA 12-02, HALT-SCALE-1202 from 12-03, ROT-B5 from 12-09, ROT-B6 / GENMOVE-1214 from 12-15, ROT-B7 from 12-21) do not affect these numbers. Lab data ends early December 2026.

## Yield
Last 10 runs (12-08 .. 12-21): 3 new testable ideas (2+0+0+0+0+0+0+0+0+1), 0 qualified. Scale-back rule (< 3 new testable ideas AND none qualified) does not trigger (3 is not < 3); no decision. Watch: if 12-22 adds 0, 12-08's 2 drops out, the count falls to 1 and the decision is raised then.

## Links
- https://export.arxiv.org/api/query (q-fin.TR / ST) ; https://quantocracy.com/
- https://quantpedia.com/buy-the-panic-skip-the-euphoria-the-internal-bar-strength-effect-thirteen-years-later-2013-2026/
- https://alphaarchitect.com/leveraged-etf-flows/
- https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://www.tradingview.com/ideas/
- https://news.ycombinator.com/rss (419) ; https://papers.ssrn.com/ (403) ; hn.algolia.com, www.sec.gov, www.finra.org, www.proshares.com, www.direxion.com (outside the session network)
- https://personal.lse.ac.uk/POLK/research/LPS_ClientelePerspectiveOnEquityPremium_20260603.pdf ; https://www.nber.org/papers/w35840 ; https://www.tradingview.com/script/CzQ5lLHJ-VWAP-Strategy (via WebSearch summaries, not fetched)

Educational only — not financial advice.
