Educational only — not financial advice

# Outside-ideas scout — 2026-12-30 (Wednesday, after the close; moderate run, 1 idea tested)

Moderate run (other evening agents running: brief, seat fill), test step capped at 1 idea / 4 configs. The scout did not run 12-28 / 12-29 (owner's pause), so the Monday 12-28 retry of the 2+-failure sources (HN front page, SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) did not happen; not Monday tonight, so they stay skipped until Monday 2027-01-04. Reddit still awaits REDDIT-YES (not tried). Strictly read-only toward every source; no user names or personal data recorded; downloads kept in their own scratch directory and parsed with `python3 -I`, nothing executed. Ideas deduped by mechanism against research/backlog.jsonl (1,317 lines before tonight). No config change, no live change.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 40 (19 since 12-23) | Order-book state-space forecasting, multifractal spectra, PropAMM sandwich / LVR (crypto), "What Backtests Cannot See" (method), fill-model realism on Binance perps (crypto; a method reminder that fills drive market-making backtests), agent-safety architecture, sign-guided lasso — none an intraday stock rule |
| Quantocracy daily list | yes | 50 | New since 12-25: S&P 500 death-cross history (daily), financial turbulence switch (monthly; turbulence sensor already xa-1105), excessive leverage, year-end paper lists — no intraday setup |
| Quantpedia RSS | yes | 10 | New: "Top Ten Blog Posts 2026" (recap); IBS items = IBS1 (failed 12-21) |
| Alpha Architect RSS | yes | 5 | New: "News Beats the Factor Zoo" (monthly news factors, before costs), bubble warnings, 2027 allocation — no intraday rule |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | "System pauses at Fed minutes" (a pause question; minutes days ~8 a year, about 13 open sessions in the 2-year data — too few to test; FOMC afternoon already mh-1209-ld5), round-trip-cost arithmetic, 0DTE ledger (options), journals — no rule |
| TradingView ideas page | yes | ~21 titles | Market tiles only |
| WebSearch (standard) | yes | 10 searches, ~130 links | below |
| HN front page, SSRN, HN search, SEC / FINRA direct, ETF-issuer pages | skipped | — | 2+ consecutive failures; Monday 12-28 retry missed (pause); retry Monday 2027-01-04 |
| MCF own gaps | yes | backlog 1,317 lines | dedupe by mechanism |
| Reddit | not tried | — | awaits REDDIT-YES |

Reachable 8 of 8 tried (+ own backlog). Items about 153 + 10 web searches.

### WebSearch read (summaries only)
- **Intraday autocorrelation (CESA WP 14, Baule-Schlie-Zhou):** reversal at 15 minutes (already MIDREV1) but **continuation in larger stocks during market stress** — the untested opposite arm -> kept as **STRESSCONT1** and tested.
- **Analyst revisions, intraday event studies:** most of the reaction within ~20 minutes, then a further ~+18 bp (upgrades) / −44 bp (downgrades) over 2.5 hours; newswire timestamps often late -> kept as **UPG1** (stock-specific long source; needs rating timestamps, not tested).
- **Turn of the year:** tax-loss selling / January loser rebound papers and first-session news recaps — daily; already cwt-c-c5 (January loser rebound) and TAXLOSS1 (December reclaim). An intraday first-week-of-January version would have only January 2026 in the open data (January 2025 is in the locked block). Not kept.
- **Trader interviews:** VWAP reclaim with two closes, 38–50% pullback of the opening leg, time stop if no +0.5R in 10 / 20 minutes, strong-stock-strong-sector — all covered (wi-vwap-first-pullback, loop-1009 / sw-w4-book-exits, sector-rs / rw-t4_both_sectormf / mh-1209-sx). Not kept.
- **Strong / weak prior-day close (CXO, Kaufman "opening gaps and extreme closes"):** close-location = IBS1 (failed 12-21). Not kept.
- **Earnings peer spillover:** daily / event-window studies; mh-1029-earnings-sympathy and mh-1121-peer-cluster-laggard cover it. Not kept.
- **Market structure:** no December 2026 SEC / Nasdaq / NYSE change touching 09:50–15:55 found (tick-size / access-fee compliance pushed to November 2027; narrow NYSE auction reference-price filings; 23/5 already NIGHT1 / GAP23).

## Ideas kept: 2 (new by mechanism)

1. **scout-1230-stresscont1-largecap-stress-continuation (STRESSCONT1)** — tested -> FAIL (parked).
2. **scout-1230-upg1-analyst-upgrade-drift-long (UPG1)** — LONG, stock-specific; idea only (needs a point-in-time rating-action feed; forward tally until then).

## Test step — STRESSCONT1 (1 idea, 4 configs)

Pre-registered in `scout_bt.py` (docstring and grid written before scoring; sha256 8a9cd7bf…, unchanged, single run). Engine: E2 2-year screen (lab frames + context + daily bars, `research/history2y/lib.py`, read-only; 464 sessions 2024-10-02 .. 2026-12-03), production + time-of-day costs, lab geometry t1s1, one trade per symbol-day, flat 15:55, no extra borrow charge on the short arm. Locked block 2024-11-01..2025-02-28 never read (asserted). Configs counted 4; day-t bar 1.499.

Rule: 200 most liquid stocks; a 15-minute move of the stock minus SPY of at least 1.5 × the 15-minute ATR-equivalent, on the right side of VWAP, 10:05–15:00, traded in its direction. Stress S1 = |SPY from open| ≥ 0.50% at 09:50 (24 sessions); S2 = SPY ≤ −0.75% from open at the trigger bar (93 sessions had such a bar). Controls: A = same rule on non-stress sessions / bars; B = same rule + stress on smaller names (liquidity rank 601–1000); plus random entry 09:50–15:00 on the same symbol-days, same side (200 draws).

| Config | n | Sessions | Avg R | Day t | w/o best day | w/o top 2 | Best-day share | TRAIN / VALID | Up / flat / down avg | Control A (non-stress) | Control B (smaller names) | Random pct | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 long | 814 | 24 | +0.073 | −0.54 | +0.001 | −0.049 | 98% | +0.281 / −0.159 | +0.144 / −0.177 / −0.027 | −0.084 | +0.037 | 78% | no |
| S1 short | 650 | 24 | −0.063 | −2.69 | −0.157 | −0.234 | n/a | −0.092 / −0.237 | −0.160 / −0.245 / +0.232 | −0.072 | −0.129 | 18% | no |
| S2 long | 1,085 | 85 | −0.158 | −3.28 | −0.177 | −0.191 | n/a | −0.197 / −0.075 | −0.277 / −0.098 / −0.164 | −0.074 | −0.205 | 0% | no |
| S2 short | 1,142 | 69 | −0.081 | −3.76 | −0.133 | −0.191 | n/a | −0.117 / −0.166 | −0.664 / −0.393 / +0.048 | −0.071 | −0.147 | 0% | no |

Day types: lib.regimes (session median open→close; descriptive, hindsight). Best-day share n/a where the total is negative.

**Verdict: FAIL 0 of 4; parked.** Admission (CLAUDE.md testing admission): does not meet the top-10 standard; not "debatable" (3 of 4 configs are avg ≤ −0.05 with day t ≤ −2, and the one positive config is one day: 98% best-day share, day t −0.54, VALID −0.159); not derived from a promising parent. No DECISION.

- **What it learned (optimistic read, honest numbers):**
  - The paper's large-cap stress continuation does not show up after costs at MCF's horizon. The S1 long (+0.073R) looks better than its controls (−0.084 non-stress, +0.037 smaller names) but is one session's worth of R.
  - Useful for the short book: on SPY-down bars, a random short on those same large-cap symbol-days averaged **+0.143R**, while shorting right after a 15-minute idiosyncratic drop below VWAP averaged **−0.081R** (random pct 0%). Chasing a fresh 15-minute drop is the wrong bar to short even on a falling tape — the same sign as the reversal the paper finds in calm markets. A possible lead (not proposed, not tested, would be post-hoc): the opposite timing — short large caps on SPY-down bars after a 15-minute idiosyncratic bounce.
  - Relative-strength longs on SPY-down bars were the worst cell (−0.158R, day t −3.28, worse than non-stress −0.074): "holding up while the index falls" was not a buy signal here.

## Flags
- Regime dependence (round5 / round6): restated, not explained — the long arm wins on up days (+0.144) and loses on flat / down days; the short arm wins only on down days (+0.232 / +0.048) and loses heavily when the day turns up (−0.160 / −0.664).
- 11-19 failure modes (rootcause_1119): the S2 short result (shorting into a fresh drop on a weak tape loses to a random bar) fits the late-entry / chase pattern; nothing new otherwise.
- Rule-change context: no live figures quoted; the screen applies today's cost model and lab geometry to the whole window, so ledger changes inside it (ARENA 12-02, HALT-SCALE-1202, ROT-B5..B8, GY-MOVE-1228, ACCEL-K12) do not affect these numbers. Lab data ends 2026-12-03.

## Yield
Last 10 runs (12-15 .. 12-30): 8 new testable ideas (0+0+0+0+1+2+2+1+0+2), 0 qualified. Scale-back rule (< 3 new testable ideas AND none qualified) does not trigger; no decision.

## Links
- https://export.arxiv.org/api/query (q-fin.TR / ST) ; https://quantocracy.com/ ; https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://www.tradingview.com/ideas/
- Via WebSearch summaries, not fetched: https://www.fernuni-hagen.de/igas/docs/cesa_wp_14.pdf ; https://www.scheller.gatech.edu/directory/research/finance/lee/pdf/jump2-1-12.pdf ; https://core.ac.uk/download/132270865.pdf ; https://www.cxoadvisory.com/technical-trading/are-strong-or-weak-daily-closes-predictive/ ; https://www.traders.com/Documentation/FEEDbk_docs/2024/07/TradersTips.html ; https://daytradingtoolkit.com/strategies/strong-stock-strong-sector-strategy ; https://www.lehigh.edu/~xuy219/research/ToY.pdf ; https://pro.thestreet.com/market-commentary/tax-maneuvers-and-speculative-surge-highlight-a-messy-start-to-2026 ; https://www.findknowdo.com/node/660563 ; https://law.au.dk/en/current/allnews/news/artikel/reagerer-med-lynets-hast-regnskabsmeddelelsers-afsmitning-paa-markedet ; https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content

Educational only — not financial advice.
