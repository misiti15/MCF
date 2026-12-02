Educational only — not financial advice

# Outside-ideas scout — 2026-12-02 (Wednesday, after the close; normal run, 1 idea tested)

Wednesday: no weekly retry, so the four sources on 2+ consecutive failures (SSRN, HN search, SEC/FINRA direct, ETF-issuer pages) were skipped and Reddit still awaits REDDIT-YES. arXiv's export API recovered (HTTP 200) after its 12-01 failure. Focus asked for tonight: earnings-reaction-day intraday rules and sector-rotation longs (BDI 12-02 Move Hunt: 8 earnings event-day movers missed, a non-tech long rotation, steel shorts). Not repeated: GUX-1202, L22, `nightly-1202-gapdn-short-no-progress-exit` (needs the owner's yes). New ideas deduped against research/backlog.jsonl by mechanism. Strictly read-only toward every source; no user names or personal data recorded.

## Sources

| Source | Reachable | Items scanned | Notes |
|---|---|---|---|
| arXiv q-fin.TR / ST (export API) | yes (recovered) | 40 | 2611.39750 earnings price discovery outside regular hours (kept → EARNAH1); 2612.02302 pre-registered test of popular TA-script premises (finding, below); 2611.25762 trading before a committed rebalance (theory) |
| Quantocracy | yes | 30 | New since 12-01: Fx2Owl intramonth momentum (monthly), Quanter Lab Minervini template (daily), Investment Idiocy "true backtesting", Aperiodic BTC order-book imbalance (crypto). No intraday US-equity rule |
| Quantpedia | yes | 10 | Nothing new since 11-16 |
| Robot Wealth | yes | 12 | No post since 10-13 |
| Alpha Architect | yes (RSS) | 5 | Household noise-trader biases (11-30), insider-signal alpha gone by publication (11-27; touches INSBUY1 — the alpha decays before retail sees the filing) |
| Elite Trader | yes | 15 | RSI-5 timing claim, triangle-breakout journal, an earnings-trades journal; no rule spec |
| Hacker News front page | yes | 30 | No strategy items |
| TradingView ideas | yes | ~25 headlines | Chart calls only |
| WebSearch (standard) | yes | 7 searches, ~110 links | earnings-gap ORB, day-2 earnings continuation, PEAD first day, sector-rotation intraday catch-up, trader-interview rules, Nasdaq 23/5 status, 2026 intraday-predictability papers. www3.nd.edu (EOD-reversal paper) outside the session network — already in the backlog as wi-eod-reversal, not worked around |
| MCF own gaps | yes | backlog 1,229 lines | dedupe by mechanism |
| Skipped (2+ failures, not Monday) | | | SSRN (4), HN search (4), SEC/FINRA direct (3), ETF-issuer pages (3) — retry Monday 2026-12-07; Reddit awaits REDDIT-YES |

Reachable 10 of 10 tried. Items about 167 + 7 web searches.

## Screened and dropped (cited, not re-tested)
- Earnings-gap opening-range breakout / gap-and-go (TradingSim, NinjaTrader blog, QuantConnect forum): covered by ULT-28 EARN-GO (fail, check −0.048R) and CWT07 catalyst gap-and-go (parked).
- Day-2 earnings continuation (break of the reaction-day high; practitioner guides): covered by CWT10 pdh-breakout-day2 (72 configs, best catalyst long +0.096R, below bar).
- Good-news gap pullback buy (TJX example): CWT08 (parked).
- Intraday leader/laggard and sector rotation scripts (TradingView, Zeiierman): covered by bdi1028 leader-laggard, ex30-XS2, mh-1121 defensive RS, IGR1, SECDIR / SECPERSIST (all parked or idea). One new stock-level form tested tonight (ROTLAG1).
- End-of-day reversal of intraday losers (Notre Dame paper): already wi-eod-reversal.
- Nasdaq 23/5: still targeted for Sunday 2026-12-06 pending SIP readiness (24X backstop 2027-01-24 reported); NIGHT1 (12-01) covers it. No new notice found this week.

## Ideas kept (2) — both in research/backlog.jsonl
1. **scout-1202-rotlag1-rotation-day-laggard-long (ROTLAG1) — TESTED, FAIL 0 of 4, parked.** Rotation day (QQQ ≤ −0.20% from open and ≥ 50% of the universe above its open), 6-month laggard above open and VWAP, long 10:30-12:30.
2. **scout-1202-earnah1-afterhours-share-extension-long (EARNAH1) — idea.** After-close earnings reporters whose open gap is ≥ 1.5× the after-hours move (the morning extends the AH reaction); long the 09:50-11:00 break of the 15-minute high above VWAP; control = mornings that give the AH move back. Needs the C3-EARN calendar (not on disk in this checkout) and after-hours bars.

## Test (pre-registered in the script header, committed and pushed in 754949446a before the run)

research/bdi/scout_1202/rotlag_bt.py → rotlag_bt_out.txt. E2 2-year screen on the lab frames (446 sessions, 3,218 non-ETP stocks; 98 sessions met the rotation gate inside 10:30-12:30), production + time-of-day costs, one trade per symbol-day, flat 15:55. Locked block 2024-11-01..2025-02-28 never read (lib.months() / lib.daily() exclude it; asserted).

Configs this run: **4**. Testing bar t ≥ 0.9 × max(1.5, sqrt(2 ln 4)) = **1.499**. Cumulative project count about 10,161 + 4 = **10,165**.

| Config | n | per session | avg R | t | w/o best day | TRAIN / VALID / LATE | WF months + | random post-trigger mean (pct) | Pass |
|---|---|---|---|---|---|---|---|---|---|
| q1/3 t1s1 | 15,825 | 35.5 | −0.146 | −3.25 | −0.159 | −0.036 / −0.225 / −0.094 | 24% | −0.105 (0%) | no |
| q1/10 t1s1 | 4,328 | 9.7 | −0.148 | −2.73 | −0.163 | −0.020 / −0.230 / −0.183 | 24% | −0.109 (0%) | no |
| q1/3 t1s05 | 15,825 | 35.5 | −0.130 | −4.52 | −0.140 | −0.063 / −0.173 / −0.129 | 12% | −0.108 (0%) | no |
| q1/10 t1s05 | 4,328 | 9.7 | −0.124 | −3.52 | −0.137 | −0.044 / −0.177 / −0.129 | 29% | −0.109 (3%) | no |

Controls (not counted): rotation-day **leaders** (top tercile) −0.078 / −0.079R; **non-rotation** laggards −0.079..−0.094R.

- **Every finalist reported; none passes; nothing qualifies for Testing.** Best-day share is not defined (total R negative). No DECISION card, no decisions.json entry.
- **What it learned (optimistic read, honest numbers):** on rotation days the laggard pick is the *worst* cell — worse than rotation-day leaders and worse than laggards on ordinary days. By the time the gate is true (10:30+) the catch-up has been priced; 12-02's rotation was decided 09:35-09:45 (BDI). Gate days fire ~35 entries per session, i.e. one index bet. The lead, if any, is earlier (09:50-10:15) and at sector level, not 6-month stock rank — logged in the card's test_needed, not run.
- **Regime flag (round5 / round6):** arXiv 2612.02302 (pre-registered test of popular TA-script premises) found its only rule-grid "passers" were one feature in both directions, an artifact of a window in which being invested paid, and channel breakouts reverted on both sides. That is the same shape as MCF's long-MR regime dependence (worked 2025-26, failed 2023-24): a long bias in the window, not a rule edge. Supports judging long setups against a same-window random-long baseline, which MCF already does.
- **Earnings flag:** arXiv 2611.39750 finds no change in how much of the earnings reaction is priced by the official open, and the open predicts the next close as well in 2026 as in 2017 — i.e. no average open-to-close drift on reaction days. Consistent with ULT-28 EARN-GO's fail; EARNAH1 conditions on the AH-to-open path instead.
- 11-19 failure modes (rootcause_1119): nothing new found tonight.
- Rule-change context: the backtest applies today's cost models and geometry to the whole window; no live setup is involved, so ledger changes inside the window (incl. 12-02 ARENA, HALT-SCALE-1202 from 12-03, 11-30 AV50 / ETF-STOP50) do not affect these figures. Lab data ends 11-04.

## Links
- https://arxiv.org/abs/2611.39750 ; https://arxiv.org/abs/2612.02302 ; https://arxiv.org/abs/2611.25762
- https://m.investing.com/analysis/why-leaders-lost-and-laggards-won-yesterday-200637504 (via WebSearch)
- https://www.quantconnect.com/forum/discussion/21814/ ; https://tradingsim.com/blog/day-trading-earnings-gaps/ ; https://louis-zhao101.github.io/analysis/ (via WebSearch summaries)
- https://www.nasdaq.com/23-5-trading ; https://databento.com/blog/us-equities-overnight-trading ; https://corpgov.law.harvard.edu/2026/10/21/nyse-arca-and-nasdaq-to-launch-extended-trading-what-companies-should-consider/
- https://quantocracy.com/ ; https://alphaarchitect.com/ (RSS) ; https://www.elitetrader.com/ (RSS) ; https://news.ycombinator.com/rss

Educational only — not financial advice.
