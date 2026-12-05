# Data sources for the three untestable ideas (2026-12-05)

Educational only — not financial advice. Read-only survey: Alpaca market-data GETs only, no sign-ups, no vendor contact.
Vendor prices come from search-result text only, because direct fetches of databento.com and iborrowdesk.com were blocked.
Treat every price as "check the vendor page" (read 2026-12-05). Configurations tried: 0.

## Top section
1. **Pre-market data is free and we already have it.**
   - Alpaca SIP 1-minute bars cover 04:00–09:30 ET (and 16:00–20:00), back to at least 2016.
   - Spot checks: AAPL 2021-03-01 had 290 pre-market bars (6.26M shares); GME 2021-01-27 had 331; AAPL 2016-01-04 had 220.
   - Thin names have few bars, because a bar exists only in a minute with trades (AMC 2016-01-04: 1 bar). Pre-market features must allow for empty minutes.
2. **Alpaca gives the official opening and closing auction prints free, back to 2016** (`/v2/stocks/auctions`). It does not give imbalance messages.
3. **Alpaca news on our account starts 2026-04-29.** It is no use for 2021–24 catalyst studies.
4. **Borrow:** there is no free day-by-day fee history.
   - Free stand-ins: FINRA daily short-sale volume (2018-08+) and FINRA short interest (twice a month).
   - Cheapest real history: iBorrowDesk (Interactive Brokers feed, since 2015), about $10/mo or $500/yr (third-party listing, unverified).
5. **Imbalance:** Databento sells Nasdaq NOII and NYSE imbalance history back to 2018-05, pay-as-you-go, with $125 in sign-up credit.
   - A closing-window test is estimated at $0–$600.
   - Trading it live needs a live feed, reported at $1,000+/mo.
6. **Value per dollar:** (1) pre-market volume, $0, 1–2 days to wire in; (2) borrow, free FINRA first; (3) imbalance, $0–$600 to test.

## Alpaca checks
| Request | Result |
|---|---|
| AAPL 2021-03-01 04:00–09:30 | 290 bars, 6,259,590 shares |
| AAPL 2018-03-01 / 2016-01-04 | 173 / 220 bars from 04:00 |
| GME 2021-01-27 | 331 bars, 15.9M shares |
| TSLA 2024-06-03 | 252 bars from 04:00 |
| AAPL 2021-03-01 16:00–20:00 | 238 bars, 19.8M shares |
| Auctions `/v2/stocks/auctions` | open and close cross price, size and venue, 2016+ |
| News `/v1beta1/news` | earliest item 2026-04-29 |

Notes:
- A request ending at 09:30 also returns the 09:30 bar; drop it.
- mcf/cli.py (~line 310) already fetches pre-market bars for charts.
- The research store is regular hours only. A backfill must skip the locked block 2024-11-01..2025-02-28.

## Borrow / short squeeze
| Source | History | Cost | Verdict |
|---|---|---|---|
| FINRA Reg SHO daily short-sale volume | 2018-08+, daily | Free | Use first (stand-in) |
| FINRA equity short interest | twice a month | Free | Use first |
| iBorrowDesk (Interactive Brokers fee, rebate, shares available) | 2015+, snapshots; delisted names may be missing | ~$10/mo; ~$500/yr archive (unverified) | Step 2 |
| Interactive Brokers FTP | current only | Free | Live-only |
| QuantConnect short availability | 2018+ daily | not listed | Locked into the platform |
| Ortex | short interest 2012+ | $49–$149/mo; API quote-only | Too costly for now |
| S3 Partners | 2015+ | quote-only (~$35k+/yr, third-party figure) | No |
| Fintel | unclear | ~$15–$95/mo | History depth unclear |

## Closing-auction imbalance
| Source | History | Cost | Verdict |
|---|---|---|---|
| Alpaca auction prints | 2016+ | $0 | Outcome only, no signal |
| Databento XNAS.ITCH (NOII) | 2018-05+ | per GB, $125 credit; est. $20–$100 for 15:50–16:00 Nasdaq, 2021–24 | Cheapest adequate |
| Databento XNYS.PILLAR | 2018-05+ | per GB; live via a Plus plan or NYSE licence (~$1,000+/mo) | Add only if the Nasdaq test is promising |
| NYSE TAQ / Nasdaq TotalView | long | quote-only | No |
| Massive (ex-Polygon) | live only | per plan | Can't backtest |

## Ranked recommendation
1. **Pre-market volume** (Alpaca, $0): backfill to a side table in 1–2 days. Unlocks ORB / gap-and-go filtered by pre-market relative volume. Odds ~10–15%.
2. **Borrow** (FINRA free first, then iBorrowDesk ~$10–$500): 2–3 days. Unlocks squeeze longs. Odds ~5–10%; squeezes are rare and dominated by a few big days.
3. **Auction imbalance** (Databento, ~$0–$600 to test): 3–5 days. Odds ~5%; a crowded edge dominated by high-frequency traders, and a live feed costs $1,000+/mo.

Sources (read 2026-12-05, via search results):
- Alpaca market-data API
- FINRA short-sale volume and short interest pages
- Interactive Brokers stock-loan FTP knowledge-base article
- tradingtoolsdirectory.com/tools/iborrowdesk
- QuantConnect, Ortex, FactSet S3, Fintel and Massive docs
- Databento XNAS.ITCH / XNYS.PILLAR / imbalance schema / data-credit pages
- NYSE TAQ order imbalances; Nasdaq NOII spec
