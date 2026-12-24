Educational only — not financial advice

# Outside-ideas scout — 2026-12-24 (Christmas Eve, after the half-day close; normal scan + test step, 1 idea tested)

Normal run, kept lean. Not Monday: sources on 2+ consecutive failures (HN front page, SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) skipped until Monday 12-28. Reddit still awaits REDDIT-YES (not tried). Strictly read-only toward every source; no user names or personal data recorded; downloads kept in their own scratch directory and parsed with `python3 -I`, nothing executed. Ideas deduped by mechanism against research/backlog.jsonl (1,307 lines before tonight). Holiday week: sources were thin (most feeds unchanged since 12-23). No config change, no live change.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 30 | Only new since 12-23: proprietary-AMM LVR (crypto). Others (entropy tests, L2->L3 queue position, retail-trader wages, earnings-call semantic dispersion) seen or no rule |
| Quantocracy daily list | yes | 45 | New: futures-commission reconstruction, TradeStation execution (2/3) — no setup |
| Quantpedia RSS | yes | 10 | Nothing new since 12-22 (IBS II = IBS1 family, failed 12-21) |
| Alpha Architect RSS | yes | 5 | Nothing new since 12-23 |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | Holiday chatter, 0DTE ledger (options), journals — no rule |
| TradingView ideas page | yes | ~30 titles | Market tiles only |
| WebSearch (standard) | yes | 9 searches, ~130 links | below |
| HN front page, SSRN, HN search, SEC / FINRA direct, ETF-issuer pages | skipped | — | 2+ consecutive failures, retry Monday 12-28 |
| MCF own gaps | yes | backlog 1,307 lines | dedupe by mechanism |
| Reddit | not tried | — | awaits REDDIT-YES |

Reachable 8 of 8 tried (+ own backlog). Items about 147 + 9 web searches.

### WebSearch read (summaries only)
- **Gap-up / CAPTURE:** Nasdaq/Zacks "Breakaway Gap: Why it's the Top Setup of 2026" (gap above prior resistance, "buyable gap" / episodic pivot) + StockCharts ChartSchool (buy a break of the first-hour high after 10:30 for stocks opening above resistance) -> kept as **BRKGAP1** (new: the open clears the 20-session range; existing gap-and-go lines never condition on that). Gap-and-go / first-pullback education pages (TradeZella, TradingSim, LuxAlgo, CrossTrade) — covered (bdi-rdt-r04-gap-go, sat1031-open-gap-and-go-long, wi-vwap-first-pullback, bdi-reddit-premarket-levels).
- **Earnings:** Da-Wang-Zeng presidential-cycle PEAD (multi-day), Chan-Marsh overnight drift after extreme misses (overnight), Subrahmanyam "death of PEAD" — none intraday 09:50-15:55; not kept.
- **Quiet days / compression:** NR7 / NR4 (Crabel) — already nr7-orb and ex30-MC1; not kept.
- **Sector / lead-lag:** CXO sector lead-lag (monthly, none found), MDPI 2026 sector ETF overnight vs daytime — covered (sector-rs, mh-1209-sx1..4, bdi1130-secdir, ix-leadlag); not kept.
- **Papers:** Lou-Polk-Skouras intraday reversal of the overnight return (SPY level; overnight-reversal readings already in the backlog), MDPI 2026 China opening-volume -> last half hour (not US; intraday-momentum-paper parked). Not kept.
- **Market structure:** no December 2026 SEC / FINRA / Nasdaq tick-size or auction change found (June 2026 Reg NMS rollback proposal and tick-pilot cleanup filings only; 23/5 already NIGHT1 / GAP23). Nothing touching 09:50-15:55.

## Idea kept: 1 (LONG, new by mechanism, CAPTURE priority — gap-up days)

1. **scout-1224-brkgap1-breakaway-gap-range-break-long (BRKGAP1)** — tested -> FAIL (parked).

Only one new mechanism surfaced in a thin holiday scan, so the test step used 1 of the allowed 2 ideas.

## Test step — BRKGAP1 (1 idea, 4 configs)

Pre-registered in `scout_bt.py` (docstring and grid written before scoring; sha256 573f1d62…, unchanged before the single run). E2 2-year screen (lab frames + daily bars, `research/history2y/lib.py`, read-only), production + time-of-day costs, lab geometry t1s1 long, one trade per symbol-day, flat 15:55. Locked block 2024-11-01..2025-02-28 never read (asserted; the 20-session high window may not span the locked gap). Configs counted 4; day-t bar 1.499. **Mechanism control** (gate): the same rule on gap-ups of the same size whose open stays inside the 20-day range. Plus random entry 09:50-15:00 on the same symbol-days (200 draws). Output `scout_bt_out.txt`.

| Config | n | Sessions | Avg R | Day t | w/o best day | w/o top 2 | Best-day share | TRAIN / VALID | Up / flat / down avg | Mechanism control | Random pct | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| g2 E0 (09:50, gap holding, above VWAP) | 2,112 | 354 | -0.104 | -0.62 | -0.116 | -0.125 | n/a | -0.165 / -0.080 | +0.077 / -0.212 / -0.155 | -0.085 | 0% | no |
| g2 E1 (10:35-11:30 first-hour-high break) | 1,342 | 303 | -0.007 | -1.20 | -0.027 | -0.046 | n/a | -0.012 / -0.060 | +0.128 / -0.028 / -0.219 | -0.070 | 0%* | no |
| g4 E0 | 938 | 268 | -0.109 | -1.17 | -0.118 | -0.126 | n/a | -0.148 / -0.069 | -0.028 / -0.214 / -0.029 | -0.141 | 4% | no |
| g4 E1 | 559 | 212 | -0.013 | -0.78 | -0.031 | -0.046 | n/a | +0.097 / -0.141 | +0.130 / -0.039 / -0.171 | -0.081 | 0%* | no |

Day types: lib.regimes (session median open->close; descriptive only). Best-day share n/a where the total is negative. *For E1 the random-entry benchmark is flattered by look-ahead (its symbol-days are chosen by a later high-of-day break, so random bars before the break ride that move: random mean +0.065 / +0.087); the E1 configs fail the other gates anyway (negative day t, avg w/o best day < 0, VALID < 0).

**Verdict: FAIL 0 of 4; parked.** Admission (CLAUDE.md testing admission): does not meet the top-10 standard; it is a new mechanism, not derived from a promising parent, so the "debatable" route does not apply. No DECISION.

- **What it learned (optimistic read, honest numbers):**
  - The range break is a real, if small, edge over an ordinary gap-up for the LATER entry: E1 beats the inside-range control by +0.06R (g2) and +0.07R (g4) — buying the first-hour-high break on a breakaway day is close to flat after costs (-0.007 / -0.013R), against -0.07 / -0.08R for inside-range gaps. The 09:50 entry gains nothing (g2 worse than control, g4 better).
  - It is still long beta: up days +0.08..+0.13R, down days -0.03..-0.22R, flat days negative. Not a COVERAGE fix for quiet/up tape on its own.
  - Possible next step (not proposed, not tested — would be a post-hoc lead): the E1 breakaway entry gated to SPY above its 09:50 anchor; flagged only, since index gates have failed repeatedly (regsw-1111, ROT/REGSW lines).

## Flags
- Regime dependence (round5 / round6): restated, not explained — breakaway longs win on up days and lose on down days, the same sign pattern as every long family tested this month.
- 11-19 failure modes (rootcause_1119): nothing new.
- Rule-change context: no live figures quoted; the screen applies today's cost model and lab geometry to the whole window, so ledger changes inside it (ARENA 12-02, HALT-SCALE-1202, ROT-B5..B7) do not affect these numbers. Lab data ends 2026-12-03.

## Yield
Last 10 runs (12-11 .. 12-24): 6 new testable ideas (0+0+0+0+0+0+1+2+2+1), 0 qualified. Scale-back rule (< 3 new testable ideas AND none qualified) does not trigger; no decision.

## Links
- https://export.arxiv.org/api/query (q-fin.TR / ST) ; https://quantocracy.com/ ; https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://www.tradingview.com/ideas/
- Via WebSearch summaries, not fetched: https://www.nasdaq.com/articles/breakaway-gap-why-its-top-setup-2026 ; https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/gap-trading-strategies ; https://www.nasdaq.com/articles/5-traits-breakaway-gaps-ceg-real-time-example ; https://accounting.wharton.upenn.edu/wp-content/uploads/2026/04/Presidential_PEAD-Mar-2026.pdf ; https://personal.lse.ac.uk/POLK/research/LPS_ClientelePerspectiveOnEquityPremium_20260603.pdf ; https://www.mdpi.com/2227-7072/14/2/47 ; https://www.mofo.com/resources/insights/260612-sec-proposes-landmark-rollback-of-core-regulation ; https://quantifiedstrategies.substack.com/p/nr7-trading-strategy-the-narrow-range-0f3

Educational only — not financial advice.
