# B22 scout 1 — when short-dated option expiries were added (facts only)

Educational only — not financial advice. Research only. Nothing was scored here (0 configurations).
Written 2026-12-31. Sources: web search results (exchange notices, SEC / Federal Register filings, secondary articles) and 19 light Alpaca GET calls to the option-contracts list. No price bars were pulled.

**Limits of this scout, first.**
- This session could not open web pages directly (sec.gov, nasdaqtrader.com, nasdaq.com, interactivebrokers.com were blocked by the network settings). Dates below come from search-result summaries of those pages, not from reading the full notice. Where a date was also seen in Alpaca's contract list it is marked "seen in contract data".
- Most exchange notices give the *planned* listing date ("anticipates listing on..."). A planned date is marked medium, not high.
- "Expiry" here means a day on which options on that underlying expire. "Same-day option" (0DTE) = an option traded on its expiry day.

## Table

| Underlying | Weekday expiry added | First date | Source | Confidence |
|---|---|---|---|---|
| SPX (index, context) | Wednesday | listed 2016-02-23 | [Cboe press release](https://ir.cboe.com/news/news-details/2016/CBOE-to-List-SPX-Wednesday-Expiring-Weeklys-Options-02-01-2016/default.aspx) | medium (planned date) |
| SPY | Wednesday | listed 2016-08-30 (first plan was 08-16, moved) | [Cboe circular RG16-137](https://cdn.cboe.com/resources/regulation/circulars/regulatory/RG16-137.pdf) | medium (planned date; first expiry day unconfirmed) |
| SPY | Monday | listed 2018-02-16 | [Cboe release note](https://cdn.cboe.com/resources/release_notes/2018/Monday-Expiring-Weekly-Options-in-SPY.pdf) | medium (planned date; first expiry day unconfirmed) |
| QQQ | Monday | listed 2021-04-23, first expiry 2021-05-03 | [Nasdaq trader alert](https://nasdaqtrader.com/MicroNews.aspx?id=23), [MIAX alert](https://miaxglobal.com/alerts/2021/04/22/miax-exchange-group-options-markets-listing-monday-and-wednesday-weekly) | medium-high |
| QQQ | Wednesday | listed 2021-04-27, first expiry 2021-05-05 | same | medium-high |
| IWM | Wednesday | listed 2021-10-12 | [Nasdaq alert OTA2021-54](https://www.nasdaqtrader.com/MicroNews.aspx?id=OTA2021-54) | medium (first expiry day unconfirmed) |
| IWM | Monday | listed 2021-10-15 | same | medium (first expiry day unconfirmed) |
| SPX (index, context) | Tuesday / Thursday | listed 2022-04-18 / 2022-05-11 (SPX expires every weekday from then) | [Cboe press release](https://ir.cboe.com/news/news-details/2022/Cboe-to-Add-Tuesday-and-Thursday-Expirations-for-SPX-Weeklys-Options-04-13-2022/default.aspx) | high |
| SPY, QQQ | Tuesday | listed 2022-11-14, first expiry 2022-11-15 | [Cboe product update](https://cdn.cboe.com/resources/product_update/2022/Update-Cboe-Options-to-List-SPY-and-QQQ-Tuesday-and-Thursday-Expiring-Weekly-Options.pdf), SEC 34-96315 | medium-high |
| SPY, QQQ | Thursday | listed 2022-11-16, first expiry 2022-11-17 (every weekday from then) | same | medium-high |
| GLD, SLV, TLT, USO, UNG | Wednesday | listed 2023-11-21, first expiry 2023-11-29 | [Cboe product update](https://cdn.cboe.com/resources/product_update/2023/Cboe-Options-to-List-Wednesday-Expiring-Weekly-Options-on-Certain-ETPs.pdf) | high |
| IWM | Tuesday | listed 2024-04-16, first expiry 2024-04-23 | [Cboe product update](https://cdn.cboe.com/resources/product_update/2024/Cboe-Options-to-List-Tuesday-and-Thursday-Expiring-Weekly-Options-on-IWM.pdf) + Alpaca contract list | high (seen in contract data) |
| IWM | Thursday | first expiry 2024-04-25 (every weekday from then) | same | high (seen in contract data) |
| GLD, SLV, TLT | Monday | **unconfirmed** (rule filings Sept-Nov 2024; first listing day not found) | [Federal Register 2024-09-19](https://www.govinfo.gov/content/pkg/FR-2024-09-19/html/2024-21285.htm) | unconfirmed. The likely date sits next to or inside the locked block, so it was not probed and should not be used. |
| USO, UNG | Monday | none (Wednesday only as of Dec 2026) | [Federal Register 2026-12-18](https://www.govinfo.gov/content/pkg/FR-2026-12-18/pdf/2026-25767.pdf) | medium |
| **Single stocks:** NVDA, TSLA, AAPL, AMZN, META, MSFT, GOOGL, AVGO (+ the ETF IBIT) | Monday + Wednesday | SEC approval 2026-01-16 (Release 34-104624, Nasdaq ISE); listed 2026-01-26; first Monday expiry 2026-02-02, first Wednesday expiry 2026-02-04 | [Bloomberg](https://www.bloomberg.com/news/articles/2026-01-16/mag-7-stock-options-get-sec-nod-for-monday-wednesday-expiries), [Federal Register 2026-01-26](https://www.govinfo.gov/content/pkg/FR-2026-01-26/pdf/2026-01374.pdf), [explainer](https://hi2morrow.com/blog/which-stocks-and-etfs-have-monday-and-wednesday-options) + Alpaca contract list | approval high; first expiry high for NVDA and IBIT (seen in contract data), medium for the other seven (same launch group, not checked one by one) |
| AMD, MU, INTC | Monday + Wednesday | first Monday expiry 2026-07-13, first Wednesday 2026-07-15 (third-quarter review addition) | Alpaca contract list; [list as of 2026-08-20](https://squawkflow.com/learn/0dte-options-list) | high for AMD / MU (no Mon/Wed in 2026-03-23..04-24, none 06-22..07-10); medium-high for INTC (only 06-22 onward checked) |
| GLD | Thursday / Tuesday | first Thursday expiry 2026-08-20, first Tuesday 2026-08-25 (every weekday from then) | Alpaca contract list; SEC approval of the ETF two-tier scheme reported as 2026-08-12 by a [secondary source](https://squawkflow.com/learn/0dte-options-list) | first expiries high (seen in contract data); the approval date low-medium |
| Other ETFs in late 2026 (blogs name IBIT, XLF, SMH) | Tuesday / Thursday or Monday / Wednesday | **unconfirmed** | blogs disagree; Cboe filings of Dec 2026 ([example](https://www.govinfo.gov/content/pkg/FR-2026-12-18/pdf/2026-25767.pdf)) extend the scheme | unconfirmed; one Alpaca call per symbol would settle it |
| SPCX | Monday / Wednesday | **unconfirmed** (one blog only) | [tradytics](https://tradytics.com/learn/0dte-options-list) | unconfirmed |

Rules that matter for a test design:
- Single-stock Monday / Wednesday expiries are limited to "Qualifying Securities" (very large, very active names). The list is reviewed every quarter; a name that fails loses new listings from the second day of the next quarter.
- Exchanges skip a stock's Monday / Wednesday expiry around its earnings report (example given by a source: no NVDA expiry on 2026-08-26). Earnings days must be dropped from any test anyway.
- No stock has Tuesday or Thursday expiries. Only SPY, QQQ, IWM and (from Aug 2026) GLD-type "Tier 1" ETFs expire every weekday.
- Before 2026 no single stock had a non-Friday expiry. The Friday "Weeklys" programme (since 2010) is the only short-dated listing stocks had.

## Friday "Weeklys" for single stocks — is there a dated history?

- Cboe publishes only the *current* list ([Available Weeklys](https://www.cboe.com/available_weeklys)). No public dated history was found. Old copies may exist on web.archive.org; that site was not tested from this session (page fetches were blocked for other sites). **Not established.**
- **Alpaca can rebuild it, but only from January 2024.** `GET /v2/options/contracts?status=inactive&underlying_symbols=...&expiration_date_gte=...&expiration_date_lte=...` returns expired contracts with their expiry dates. What the 19 test calls showed:
  - 2024-01-12 expiries present (NVDA); 2023-12-29 and earlier: nothing (NVDA 2023-06, 2023-11, 2023-12; SPY 2022-11 all empty).
  - Several symbols per call work (PLUG, JBLU, ETSY, ZION, MTCH in one call; all five had every Friday in March 2024, so all five were in the Weeklys programme then).
  - The weekday pattern is exact: IWM shows its first Tuesday / Thursday expiries on 2024-04-23 / 04-25; NVDA and IBIT their first Monday / Wednesday on 2026-02-02 / 02-04; AMD, MU, INTC on 2026-07-13 / 07-15; GLD's first Thursday / Tuesday on 2026-08-20 / 08-25.
  - A stock with only the third-Friday date in a month = monthly-only; with every Friday = Weeklys. So "had Friday weeklies or not" is knowable per symbol per month from 2024-01.
  - Guard: never ask for expiry dates inside 2024-11-01..2025-02-28 (the test script raises if a range touches it).
- Before 2024: which stocks had Friday weeklies on a given date is **not knowable** from what this session can reach.

## Published research (one line each)

1. Baltussen, Da, Lammers, Martens, "Hedging demand and market intraday momentum" (J. Financial Economics 2021; [paper](https://www3.nd.edu/~zda/intramom.pdf)): across 60+ futures markets 1974-2020 the last 30 minutes continue the rest of the day's move, stronger when option dealers are short gamma (they must trade with the move). The mirror image of what B22 tests.
2. Dim, Eraker, Vilkov, "0DTEs: Trading, Gamma Risk and Volatility Propagation" ([SSRN 4692190](https://papers.ssrn.com/sol3/Delivery.cfm/4692190.pdf?abstractid=4692190&mirid=1)): in SPX same-day options, dealers are long gamma on average; more dealer gamma goes with lower later intraday volatility and stronger intraday reversal; negative gamma with momentum.
3. Adams, Dim, Eraker, Fontaine, Ornthanalai, Vilkov, "Do S&P500 Options Increase Market Volatility? Evidence from 0DTEs" (2025; [SSRN 5641974](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5641974)): with intraday futures data, larger dealer hedging needs predict stronger order-flow reversals, lower momentum returns and lower intraday volatility; most of it comes from expiring positions.
4. Brogaard, Han, Won, "How Does Zero-Day-to-Expiry Options Trading Affect the Volatility of Underlying Assets?" (2023; via [press coverage](https://www.fa-mag.com/news/zero-day-options-are-reordering-the-way-the-stock-market-behaves-73247.html)): the opposite sign — more same-day option volume goes with higher S&P 500 volatility. Seen only through press summaries.
5. Cboe, "0DTEs Decoded" ([Cboe insights](https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact)): customer flow is balanced, net dealer gamma is small and usually positive, so the usual effect is a mild dampening. A 2025 Princeton thesis ([link](https://theses-dissertations.princeton.edu/entities/publication/61115cd1-cb09-4a8b-9230-ff488fc2a386)) finds the dealer-hedging channel is not the main driver.

Reading: the literature is about the S&P 500 index, the sign is disputed, and nobody found has tested single stocks around the 2026 Monday / Wednesday launch.

## What can be tested with these dates (design notes for the next agents; nothing scored)

"Treated" = has the new expiry. "Control" = similar underlying without it. Decision time 09:50; move 09:50-13:00; reversal 13:00-15:55.

- **D1, single stocks 2026 (the cleanest test).** Treated: NVDA, TSLA, AAPL, AMZN, META, MSFT, GOOGL, AVGO from the first expiry 2026-02-02; AMD, MU, INTC from 2026-07-13. Three comparisons at once: (a) before vs after per stock; (b) treated vs large, active, Friday-only stocks (PLTR, NFLX, HOOD and similar were still Friday-only per one source; check each with one Alpaca call); (c) inside the treated names, Monday / Wednesday (an expiry that day) vs Tuesday / Thursday (none). The mechanism predicts extra reversal only in treated names, only after the date, and mostly on Monday / Wednesday. The July group is a second, later start that guards against a one-off market change in February. Weakness: 11 names, about 11 months, all very large stocks with heavy news; drop earnings days.
- **D2, IWM Tuesday / Thursday.** Between 2022-11-15 and 2024-04-22 SPY and QQQ had Tuesday / Thursday expiries and IWM did not; from 2024-04-23 IWM has them too. Compare IWM's Tuesday / Thursday reversal before and after, with SPY / QQQ as the unchanged control and IWM's own Monday / Wednesday / Friday as a second control. The after-window must skip the locked block.
- **D3, SPY / QQQ Tuesday / Thursday, 2022-11-15.** Before / after on Tuesday / Thursday with IWM as control (no Tuesday / Thursday until 2024-04). This is the date closest to the "after 2021" change seen in B4. SPX index options already expired daily from 2022-05-11, so the SPY date is not a clean "zero to one" switch for the S&P 500.
- **D4, QQQ and IWM Monday / Wednesday, May and Oct 2021.** SPY had them since 2016-2018, QQQ from 2021-05-03, IWM from mid-Oct 2021. Staggered start, but one event each.
- **D5, commodity / bond ETFs.** GLD, SLV, TLT, USO, UNG Wednesday from 2023-11-29; GLD Tuesday / Thursday from 2026-08-20. Controls: similar ETFs without them (to be checked in Alpaca). Do not use the 2024 Monday addition (date unconfirmed, next to the locked block).
- **D6, Friday weeklies vs monthly-only stocks, 2024-01 onward.** Cross-section only (no "before"); membership from Alpaca. Weak: weeklies stocks are the bigger, more active ones, so matching on size and volatility is essential.

## What is NOT knowable from here

- The B4 sector gap itself: sector ETFs (XLK, XLE, ...) had Friday-only expiries through at least mid-2026 (late-2026 additions unconfirmed), so the same-day-option story can only reach them indirectly, through S&P 500 index / SPY hedging spilling into sector members. A direct treated / control test on sectors is not possible.
- Which stocks had Friday weeklies on any date before 2024.
- Dealer positioning (who is long or short gamma) on any day. No open-interest-by-customer-type data here; the test can only use "expiry exists that day" as a stand-in.
- Exact first trading day (as opposed to the planned listing day) for SPY Wednesday 2016, SPY Monday 2018, IWM Monday / Wednesday 2021; first Monday date for GLD / SLV / TLT; the full list of ETFs added in Aug-Dec 2026; the fourth-quarter 2026 single-stock list.
- Whether the 10-year bar history covers a useful "before" for SPY Wednesday (2016-08-30); to be checked by the data agent.
