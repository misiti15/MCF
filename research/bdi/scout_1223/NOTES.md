Educational only — not financial advice

# Outside-ideas scout — 2026-12-23 (Wednesday, after the close; full scan + test step, 2 ideas tested)

Full run (doubled holiday usage). Not Monday: sources on 2+ consecutive failures (HN front page, SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) skipped until Monday 12-28. Reddit still awaits REDDIT-YES (not tried). Strictly read-only toward every source; no user names or personal data recorded; downloads kept in their own scratch directory and parsed with `python3 -I`, nothing executed. Ideas deduped by mechanism against research/backlog.jsonl (1,304 lines before tonight), research/explorer/TOPICS.md / INDICATORS.md, and tonight's BDI PMDRIFT-1223 (late-day strong-name continuation, failed — not re-proposed). LONG ideas preferred. No config change, no live change.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes | 30 (+1 abstract) | New since 12-22: entropy/randomness tests, L2->L3 queue-position estimation (execution), contagion network. No 5-min rule. Quarter-hour-effect abstract (2607.09426) pulled after a WebSearch lead -> **QHOUR1** |
| Quantocracy daily list | yes | 45 | Nothing new since 12-22 except items already seen (IBS II = IBS1 family, failed 12-21; LETF flows; vol-managed momentum) |
| Quantpedia RSS | yes | 10 | IBS II (12-22, seen), RSI VIX hedge (daily) |
| Alpha Architect RSS | yes | 5 | 12-23 hidden Facebook friendships (monthly holdings, not tradable); 12-21 "Dip buying persists in leveraged single-stock funds" (RSS full text) -> **LETFDIP1** |
| Robot Wealth RSS | yes | 12 | No post since 2026-10-13 |
| Elite Trader RSS | yes | 15 | Year-end rule-breaking thread, cost-per-trade thread (no rule), 200-day / 50-200 SPY (daily), 0DTE ledger (options) |
| TradingView ideas page | yes | ~30 titles | Market tiles only |
| WebSearch (standard) | yes | 9 searches, ~140 links | below |
| HN front page, SSRN, HN search, SEC / FINRA direct, ETF-issuer pages | skipped | — | 2+ consecutive failures, retry Monday 12-28 |
| MCF own gaps | yes | backlog 1,304 lines + Explorer topics | dedupe by mechanism |
| Reddit | not tried | — | awaits REDDIT-YES |

Reachable 8 of 8 tried (+ own backlog). Items about 152 + 9 web searches.

### WebSearch read (summaries only)
- **Intraday rule write-ups:** OHL first-minutes rule, VWAP pullback, RSI(2) on 30-min bars, HOD-break after 11:15 "75% close within 1% of HOD" (TradingView script, no method) — all covered (bdi-rdt-r07-hod-break, RSHOD, VWAP reclaim, Connors lines); not kept.
- **Papers:** Gao-Han-Li-Zhou first/last half hour (intraday-momentum-paper, parked); Notre Dame EOD reversal (wi-eod-reversal); MDPI 2026 SPY/QQQ lunch-return -> last half hour (ETF-level regression; lunch reversal / last-half-hour lines exist); Haendler-Heston-Korajczyk-Sadka "Intra-day stock return periodicity puzzle" (SSRN 5749704, via summary: open periodicity from VWAP trading, close from MOC) — same-slot continuation already wi-same-halfhour (parked); **Quarter-Hour Effect (arXiv 2607.09426, crypto)** + Broussard-Nikiforov 2014 round-time clustering in US stocks -> kept as QHOUR1 (new: clock-boundary bar, not same-slot-yesterday).
- **Quiet / up-day ideas:** QuantRocket 2 PM trend-day template, Concretum/Zarattini noise-area — covered (t7-noise-band retired, ix-oe, wi-vwap-trend-etf). SentimenTrader "range halved" is commentary.
- **Market structure:** 23/5 trading on Nasdaq / NYSE Arca from 12-06 (already NIGHT1 / GAP23); no half-penny tick change found; NYSE ETP closing-auction NAV rule (Feb 2026, 16:00) and Cboe BZX LOC closing-auction behaviour — both after MCF's 15:55 exit; GraniteShares 3x BTC/ETH (crypto). Nothing new touching 09:50-15:55.

## Ideas kept: 2 (both LONG, both new by mechanism)

1. **scout-1223-qhour1-quarter-hour-boundary-bar-long (QHOUR1)** — long at the close of a strong 5-min bar that starts at :00/:15/:30/:45 (continuation, or buying a down-spike). Tested -> FAIL (parked).
2. **scout-1223-letfdip1-leveraged-fund-dip-flow-long (LETFDIP1)** — day after a <= -4% / -7% close, long stocks that have a long leveraged single-stock ETF (retail dip-buying flow hedged in the underlying). Tested -> FAIL (parked).

## Test step — QHOUR1 + LETFDIP1 (2 ideas, 8 configs)

Pre-registered in `scout_bt.py` (docstring written before scoring; first sha256 17a82dab…). E2 2-year screen (lab frames + daily bars, `research/history2y/lib.py`, read-only), production + time-of-day costs, lab geometry t1s1 long, one trade per symbol-day, flat 15:55. Locked block 2024-11-01..2025-02-28 never read (asserted). Configs counted 8; day-t bar 1.835. Each idea has a **mechanism control** (gate): QHOUR1 vs the same rule on non-boundary bars; LETFDIP1 vs the same rule in stocks without a leveraged fund. Plus random entry 09:50-15:00 on the same symbol-days (200 draws). **One change before any scoring:** the random-entry draw loop was vectorised (speed only; same draws per symbol-day, same seed) -> final sha256 898ee51b…. Grid and gates unchanged. Output `scout_bt_out.txt`.

| Config | n | Sessions | Avg R | Day t | w/o best day | w/o top 2 | Best-day share | TRAIN / VALID | Up / flat / down avg | Mechanism control | Random pct | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| QHOUR1 CONT k0.15 | 27,101 | 464 | -0.061 | -5.00 | -0.067 | -0.072 | n/a | -0.096 / -0.027 | +0.088 / -0.086 / -0.220 | -0.061 | 0% | no |
| QHOUR1 REV k0.15 | 27,780 | 464 | -0.068 | -3.10 | -0.070 | -0.073 | n/a | -0.097 / -0.027 | +0.126 / -0.057 / -0.224 | -0.082 | 100% | no |
| QHOUR1 CONT k0.30 | 2,285 | 366 | +0.021 | -2.02 | -0.052 | -0.134 | 320% | +0.041 / -0.028 | +0.255 / -0.194 / -0.170 | +0.060 | 22% | no |
| QHOUR1 REV k0.30 | 2,424 | 403 | -0.035 | -0.94 | -0.053 | -0.060 | n/a | -0.104 / +0.092 | +0.141 / -0.101 / -0.121 | -0.081 | 100% | no |
| LETFDIP1 J4 E0 | 6,334 | 436 | -0.105 | -2.47 | -0.117 | -0.128 | n/a | -0.066 / -0.091 | +0.159 / -0.066 / -0.438 | -0.075 | 0% | no |
| LETFDIP1 J4 E1 | 5,489 | 426 | -0.087 | -2.83 | -0.102 | -0.113 | n/a | -0.094 / -0.043 | +0.166 / -0.077 / -0.436 | -0.067 | 0% | no |
| LETFDIP1 J7 E0 | 2,533 | 327 | -0.141 | -3.37 | -0.161 | -0.178 | n/a | -0.124 / -0.126 | +0.134 / -0.099 / -0.507 | -0.121 | 0% | no |
| LETFDIP1 J7 E1 | 2,186 | 306 | -0.120 | -3.01 | -0.143 | -0.162 | n/a | -0.154 / -0.059 | +0.134 / -0.132 / -0.482 | -0.077 | 0% | no |

Day types: lib.regimes (session median open->close; descriptive only). Best-day share n/a where the total is negative. (The CONT k0.30 positive average sits beside a negative day t because a few big up days carry many trades: best day 320% of total R.)

**Verdict: FAIL 0 of 8; both parked.** Admission (CLAUDE.md testing admission): neither meets the top-10 standard; neither is derived from a promising parent (both new mechanisms), so the "debatable" route does not apply; LETFDIP1 is <= -0.087 on every config with t <= -2.4 ("really bad"). No DECISION.

- **What it learned (optimistic read, honest numbers):**
  - QHOUR1: in US large caps the quarter-hour boundary bar is not special — CONT k0.15 is identical to the non-boundary control (-0.061 vs -0.061). The REV side beats its control by ~0.01-0.05R and beats a random entry on the same (bad) symbol-days, i.e. buying a down-spike is less bad than buying later the same day, but still loses. The crypto paper's clock effect does not carry over at 5-min resolution (might live at 1-min, which MCF's lab frames do not have).
  - LETFDIP1: the leveraged-fund flow is real in the paper, but on the tape it is swamped by the names' beta: stocks with a leveraged fund do 0.02-0.04R WORSE than other stocks the day after a drop, and every entry loses to a random later entry. Useful negative: "retail will buy the dip via 2x funds" is not a long setup for the underlying.
  - Both ideas are again up-day longs whose sign follows the day type (up +0.09..+0.26, down -0.12..-0.51); neither helps on down days, and neither is an up/quiet-day short fix for tonight's −53R short loss.

## Flags
- Regime dependence (round5 / round6): restated, not explained — long entries win on up days and lose on down days whatever the trigger (clock boundary or flow story).
- 11-19 failure modes (rootcause_1119): nothing new.
- Look-ahead: LETFDIP1's fund list is the 2026-10-05 universe (many funds launched during 2025-26); it can only flatter the rule, and the rule still fails.
- Rule-change context: no live figures quoted; the screen applies today's cost model and lab geometry to the whole window, so ledger changes inside it (ARENA 12-02, HALT-SCALE-1202, ROT-B5 12-09, ROT-B6 / GENMOVE-1214 12-15, ROT-B7 12-21) do not affect these numbers. Lab data ends 2026-12-03.

## Yield
Last 10 runs (12-10 .. 12-23): 5 new testable ideas (0+0+0+0+0+0+0+1+2+2), 0 qualified. Scale-back rule (< 3 new testable ideas AND none qualified) does not trigger; no decision.

## Links
- https://export.arxiv.org/api/query (q-fin.TR / ST) ; https://arxiv.org/abs/2607.09426 ; https://quantocracy.com/ ; https://quantpedia.com/feed/ ; https://alphaarchitect.com/feed/ (incl. https://alphaarchitect.com/leveraged-etf-flows/ via RSS text) ; https://robotwealth.com/feed/ ; https://www.elitetrader.com/ (RSS) ; https://www.tradingview.com/ideas/
- Via WebSearch summaries, not fetched: https://papers.ssrn.com/ab_id=5749704 ; https://rpc.cfainstitute.org/research/cfa-digest/2014/07/intraday-periodicity-in-algorithmic-trading-digest-summary ; https://www.mdpi.com/2227-7072/14/2/47 ; https://www3.nd.edu/~zda/EOD.pdf ; https://www.quantrocket.com/codeload/trend-day/trend_day/Part2-Moonshot-Backtest.ipynb ; https://daytradingtoolkit.com/strategies/high-of-day-break-momentum-strategy ; https://www.morganlewis.com/pubs/2026/12/nyse-arca-and-nasdaq-to-launch-23-hour-trading-sessions ; https://www.cboe.com/notices/content/?id=56287

Educational only — not financial advice.
