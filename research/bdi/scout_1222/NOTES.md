Educational only — not financial advice

# Outside-ideas scout — 2026-12-22 (Tuesday, after the close; full scan + test step, 2 ideas tested)

Full run (holiday usage expanded). Not Monday: sources on 2+ consecutive failures (HN front page, SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) skipped until Monday 12-28. Reddit still awaits REDDIT-YES (not tried). Strictly read-only toward every source; no user names or personal data recorded; downloads kept in their own scratch directory and parsed with `python3 -I`, nothing executed. Ideas deduped against research/backlog.jsonl (1,302 lines before tonight) by mechanism, and against today's failed work (up-day shorts research/bdi/upshort_1222* + NNGF, earnings-drop split research/earnings_cal_1222, the 30-idea backlog rerun research/backlog_rerun_1222 incl. ORB / flags / FVG / Ichimoku / SuperTrend / VWAP reclaim). research/outsider_1222/ (the separate Outsider session) not read or touched. LONG ideas preferred. No config change.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 30 | Newest 12-21 (contagion network model), 12-19 retail-trader wage, LOB deep-learning, Kyle models, "Forecasting index rebalancing with private inventories" (daily, index events). No 5-min / >= 09:50 rule |
| Quantocracy daily list | yes | 40 | New since 12-21: Quantpedia "IBS seasonality and trend filters" (IBS family = IBS1, failed 12-21 -> not re-added), Ehlers' last indicator (indicator, no rule), YuRa "AlgoTradingHub templates: 6 tested, none passed", XLP mean reversion straddle (options), insider buying priced in (INSBUY1 exists) |
| Quantpedia RSS | yes | 10 | IBS part II (12-22), RSI-on-VIXM hedge (daily), earnings-calendar SPY seasonality (monthly) |
| Alpha Architect RSS | yes | 5 | LETF flows (seen 12-21), vol-managed momentum (monthly), tail beta flows |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | Chart reads (QQQ bounce), 0DTE ledger (options), "AI trend system loses most trades" (no spec), "uninformed buying" (discussion, no rule) |
| TradingView ideas page | yes | ~13 titles | Market tiles only |
| WebSearch (standard) | yes | 4 searches, ~55 links | below |
| HN front page, SSRN, HN search, SEC / FINRA direct, ETF-issuer pages | skipped | — | 2+ consecutive failures, retry Monday 12-28 |
| MCF own gaps | yes | backlog 1,302 lines | dedupe by mechanism |
| Reddit | not tried | — | awaits REDDIT-YES |

Reachable 8 of 8 tried (+ own backlog). Items about 125 + 4 web searches.

### WebSearch read (summaries only)
- **Trader rules:** interview summaries (forex.in.rs pages, social threads): first-30-min sharp rise -> pullback -> buy above the pullback candle high, 2:1 target — bull-flag / pullback mechanism, already failed in today's backlog rerun (flags); not kept.
- **Market structure:** no December 2026 closing-auction change found. Nasdaq 12-15 filing to list GraniteShares 3x long BTC / ETH ETFs (crypto, not MCF's universe); NYSE SR-NYSE-2026-11 ETP closing-auction NAV pricing (Feb 2026, 16:00 auction, after MCF's exit); Nasdaq Rule 4120 halt amendment for 23/5 (operative 12-06, already noted by earlier scouts).
- **Papers:** Nathan-Suominen-Tasa 2026 "Intramonth Momentum Cycle" (**kept -> MOMCYC1**); Lis-Ślepaczuk-Sakowski 2026 AAPL 1-15 min overreaction (one stock, no rule); Barbon-Zarattini-Aziz SPY intraday momentum (already in the backlog lineage).
- **Pre-holiday effect** (StockCharts ChartSchool, E*Trade, JFP 2015; **kept -> PREHOL1**, timely: 12-24 and 12-31 are pre-holiday sessions; 12-24 is a half day).

## Ideas kept: 2 (both LONG, both new by mechanism)

1. **scout-1222-momcyc1-month-end-momentum-long (MOMCYC1)** — last 6 sessions of the month, long the top momentum decile intraday. Nearest existing lines: lh-mom-* (multi-day holds), ex30-TM5 turn-of-month VWAP pullback (generic, not winners-only), scout-1127 MEREB1 (SPY vs TLT into the close). Tested -> FAIL (parked).
2. **scout-1222-prehol1-pre-holiday-long (PREHOL1)** — pre-holiday session long in ETF16 or LIQ300. No holiday-gated line in the backlog. Tested -> FAIL (parked; rare / day-gated, forward look possible).

## Test step — MOMCYC1 + PREHOL1 (2 ideas, 8 configs)

Pre-registered in `scout_bt.py` (docstring written before scoring; first-run sha256 7ef0cfc6…). E2 2-year screen (lab frames + daily bars, `research/history2y/lib.py`, read-only), production + time-of-day costs, lab geometry t1s1 long, one trade per symbol-day, flat 15:55. Locked block 2024-11-01..2025-02-28 never read (asserted). Configs counted 8; day-t bar 1.835. Controls: the same rule on the other sessions, bottom-decile twin (MOMCYC1), random entry 09:50-15:00 on the same symbol-days (200 draws). **One fix after the first run** (before any PREHOL1 trade was scored — it scored 0 sessions): the pre-registered half-day detector ("no 15:55 bar") cannot work because lab frames end at tod 1500 on every session; replaced by the NYSE early-close list (2025-07-03, 2025-12-24 dropped), final sha256 721513af…. Grid and gates unchanged. Output `scout_bt_out.txt`.

| Config | n | Sessions | Avg R | Day t | w/o best day | w/o top 2 | TRAIN / VALID | Up / flat / down avg | Other-sessions control | Random pct | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MOMCYC1 L182 E0 | 9,523 | 96 | -0.041 | -0.89 | -0.051 | -0.060 | +0.030 / -0.112 | +0.222 / -0.126 / -0.229 | -0.080 | 0% | no |
| MOMCYC1 L182 E1 | 8,289 | 96 | -0.032 | -1.65 | -0.042 | -0.052 | -0.013 / -0.054 | +0.209 / -0.065 / -0.291 | -0.085 | 0% | no |
| MOMCYC1 L365 E0 | 5,901 | 60 | -0.046 | -0.70 | -0.060 | -0.074 | +0.032 / -0.096 | +0.294 / -0.099 / -0.282 | -0.098 | 2% | no |
| MOMCYC1 L365 E1 | 4,997 | 60 | -0.045 | -1.76 | -0.058 | -0.071 | -0.044 / -0.055 | +0.245 / -0.055 / -0.337 | -0.092 | 2% | no |
| PREHOL1 ETF16 E0 | 224 | 14 | -0.037 | -0.19 | -0.102 | -0.167 | -0.049 / -0.148 | +0.430 / -0.429 / -0.689 | -0.131 | 98% | no |
| PREHOL1 ETF16 E1 | 198 | 14 | +0.095 | +0.11 | +0.028 | -0.035 | +0.064 / +0.024 | +0.483 / -0.265 / -0.582 | -0.129 | 100% | no |
| PREHOL1 LIQ300 E0 | 4,194 | 14 | +0.014 | +0.12 | -0.042 | -0.090 | -0.066 / -0.021 | +0.301 / -0.271 / -0.276 | -0.078 | 100% | no |
| PREHOL1 LIQ300 E1 | 3,735 | 14 | +0.032 | +0.03 | -0.019 | -0.062 | -0.027 / +0.018 | +0.275 / -0.224 / -0.292 | -0.076 | 100% | no |

Day types: lib.regimes (session median open->close; descriptive only). PREHOL1 sessions split 7 up / 5 flat / 2 down; MOMCYC1 L182 32 / 35 / 29. Best-day share: PREHOL1 ETF16 E1 73% (total +18.8R), LIQ300 E1 155%, LIQ300 E0 366% (totals small, carried by 2026-11-25); n/a where totals are negative.

**Verdict: FAIL 0 of 8; both parked.** Admission (CLAUDE.md testing admission): neither meets the top-10 standard; neither is derived from a promising parent (both are new mechanisms), so the "debatable" route does not apply; MOMCYC1 is below -0.03 on every config. No DECISION.

- **What it learned (optimistic read, honest numbers):**
  - MOMCYC1: the month-end window is ~0.04-0.05R better than the same momentum-long on other sessions (-0.032 vs -0.085 on L182 E1) — the paper's timing tilt shows up a little — but entering at 09:50 still loses to a random entry later on the same names, and the whole thing is long beta (+0.21..+0.29 on up days, -0.23..-0.34 on down days).
  - PREHOL1: pre-holiday longs beat other sessions by +0.1 to +0.2R and beat random entry at 98-100%, but on only 14 sessions with day t ~0 and the record carried by 1-2 days (2026-11-25). The edge is mostly that half of the pre-holiday sessions were up days. A forward look on the coming pre-holiday sessions (12-31 full session; 12-24 is a half day and out of scope) is cheap if the owner ever wants it — not proposed (rare day-gated, sample far below 15 active days).

## Flags
- Regime dependence (round5 / round6): both ideas are up-day longs whose sign follows the day type — they do not explain MCF's regime pattern, they restate it (long beta wins on up days). MOMCYC1's VALID (2026) is worse than TRAIN (2025) on 3 of 4 configs, like IBS1 on 12-21.
- 11-19 failure modes (rootcause_1119): nothing new.
- Rule-change context: no live figures quoted; the screen applies today's cost model and lab geometry to the whole window, so ledger changes inside it (ARENA 12-02, HALT-SCALE-1202 from 12-03, ROT-B5 from 12-09, ROT-B6 / GENMOVE-1214 from 12-15, ROT-B7 from 12-21) do not affect these numbers. Lab data ends early December 2026.

## Yield
Last 10 runs (12-09 .. 12-22): 3 new testable ideas (0+0+0+0+0+0+0+0+1+2), 0 qualified. Scale-back rule (< 3 new testable ideas AND none qualified) does not trigger (3 is not < 3); no decision. Watch: if the next runs add 0, the count stays 3 until 12-21's 1 drops out on the 9th run from now, which would raise the decision then.

## Links
- https://export.arxiv.org/api/query (q-fin.TR / ST) ; https://quantocracy.com/ ; https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://www.tradingview.com/ideas/
- https://alphaarchitect.com/momentum-cycle/ ; https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/the-pre-holiday-effect ; https://us.etrade.com/knowledge/library/perspectives/daily-insights/santa-claus-stock-rally ; https://arxiv.org/abs/2602.18912 ; https://www.sec.gov/files/rules/sro/nasdaq/2026/34-107181.pdf (via WebSearch summaries, not fetched)

Educational only — not financial advice.
