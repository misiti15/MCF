Educational only — not financial advice

# Outside-ideas scout — 2026-12-07 (LIGHT SCAN, no tests)

**Mode:** light scan. Step 4 (testing) skipped: several heavy after-close jobs already ran tonight (nightly loop, consultant, BDI, audit, seat fill), and no kept idea has a clean, cheap test (the one new idea needs data that only starts existing from 2026-12-07). Nothing was tested; nothing qualified. Configurations tried: 0.

## Sources tried (Monday: the 2-failure sources retried once; Reddit awaits the owner's REDDIT-YES, not tried)
| Source | Reachable | Items |
|---|---|---|
| arXiv q-fin.TR/ST (export API) | y | 40 |
| Quantocracy daily list | y | 50 |
| Quantpedia RSS | y | 10 |
| Alpha Architect RSS | y | 5 |
| Robot Wealth RSS | y | 10 (no post since 2026-10-13) |
| Elite Trader RSS | y | 15 |
| Hacker News RSS | y | 30 (nothing trading-related) |
| TradingView ideas page | y | titles only, ~20 skimmed (chart calls, no rule specs) |
| WebSearch (standard) | y | 4 searches |
| SSRN (Monday retry) | n (HTTP 403) | – |
| HN search / Algolia (Monday retry) | n (host outside the session network) | – |
| SEC / FINRA direct (Monday retry) | n (host outside the session network) | – |
| ETF-issuer pages ProShares / Direxion (Monday retry) | n (host outside the session network) | – |
| One-off article hosts (nulliusresearch.substack.com, nikolai-alexander.com) | n (outside the session network; not worked around) | – |

Sources reachable: 9 of 13 tried. Items scanned: ~190 + 4 web searches.

## Kept (1 new idea → research/backlog.jsonl)
- **GAP23** (`scout-1207-gap23-night-session-gap-basis`): with Nasdaq / NYSE Arca 23/5 trading live from the evening of 2026-12-06 (night session 21:00-03:55 ET), split every gap-family trade by the night-session share of its gap (night move / gap vs prior 16:00 close, split at 0.5) and compare avg R after costs per family; forward only (>= 20 sessions, >= 150 gap-family trades, 1 configuration), with the pre-market share before 12-06 as control. Mechanism: a gap made in a thin, retail-heavy night session is a weaker information signal than one printed pre-market on news, so it should fade more. Also a watch item: gap setups' live results from 12-07 on sit across a market-structure change (rule-change context). Sources: Elite Trader thread "24 hour stock trading has begun" (https://www.elitetrader.com/et/threads/24-hour-stock-trading-has-begun.392376/), Nasdaq 23/5 page (https://www.nasdaq.com/23-5-trading), Databento explainer (https://databento.com/blog/us-equities-overnight-trading).

## Seen, not kept
- arXiv 2611.39750 "Earnings price discovery outside regular hours" (after-hours carries ~0.42 of the event return, stable over a decade; the apparent rise in the morning share is half stale pre-market prices) — context for EARNAH1 (already backlog); it weakens EARNAH1's "share is rising" premise, no new rule.
- arXiv 2612.02302 "Testing the premises behind popular TA scripts under pre-registration" — all null (Fibonacci, channels, ribbons, squeeze, HMM regimes); supports the GUARDRAILS stance on indicator GEN, no rule.
- arXiv 2612.04972 (LLMs extrapolate; realized NDX next-day coefficient on the daily return −0.083) — daily index reversal, day-type gate (guardrail), not kept.
- Quantocracy: Nullius "5-minute ORB: 72% claimed, 65.9% measured" (entry before 09:50, ORB family already backlog BEG-01; host blocked), Fx2Owl buy-the-dip 150 years / six-days-a-month momentum / month-end dollar (daily or FX), Nikolai Alexander Santa Claus rally (daily seasonal; December window already TAXLOSS1, a day gate is a guardrail item; host blocked), Quantpedia earnings-calendar SPY seasonality (already NEWSY1), Quantifiable Edges washout (already WASH1), YuRa gold PM fix (already GOLDFIX1, failed), Alpha Architect insider alpha gone (caution for INSBUY1), crowding / LLM-bias pieces, futures / FX / crypto / options / portfolio items — out of scope or duplicates.
- Elite Trader: NVDA missed 10-Q deadline (single-name news), 0DTE QQQ ledger (options), insider-data thread (INSBUY1), "8 strategies, 23 years: luck?" (no rule).
- WebSearch: stock-level end-of-day reversal (nd.edu EOD paper, already backlog wi-eod-reversal) and market intraday momentum (Gao-Han-Li-Zhou, Zarattini et al.; known); Zarattini-Aziz VWAP-on-QQQ reproduction assumes zero costs.
- Microstructure FYI (no setup idea): Tradr listed new leveraged funds on Cboe from 2026-12-02 (2x single-stock on VLO, FCEL, MRVL; "Triple Threat" three-name baskets; one −2x fund). If any enters the trading universe, the twin / stacking guard should map it to its underlying (housekeeping, not a setup). Source: https://www.morningstar.com/news/pr-newswire/20261125ny05826/tradr-to-launch-six-new-leveraged-etfs

## Yield rule
Last 10 runs (11-24 .. 12-07): 22 new testable ideas, 0 qualified. The scale-back rule (< 3 new testable ideas AND none qualified) does not trigger. No decision.

Educational only — not financial advice.
