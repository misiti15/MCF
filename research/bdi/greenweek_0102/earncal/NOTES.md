Educational only — not financial advice.

# GW14 EARNCAL — earnings calendar refresh for 2027-01-04 .. 2027-02-27 (infra for GW7 / EG-BIGDN)

**Verdict: INFRA (partial).** No confirmed forward earnings calendar can be fetched from the research container:
both calendar hosts the repo uses are blocked by the proxy. What is saved here is a **stand-in**: 126 company-announced
dates parsed from Alpaca news + 11 Yahoo forward rows + 803 dates projected from last year's Q4 reports. It is good
enough to count signal days per week; it is NOT good enough to name the exact day for a given symbol
(about half of the projected dates land on the exact day, ~3 in 4 in the right week).

Research only: no orders, no config / setup / trading-code change, nothing outside this folder. The live files
(`state/earnings/<date>.json` on the data branches) and the research snapshot
(`research/bdi/earnings/data/earnings_yf.parquet`) were not touched. No backtest, 0 configurations.

## How the repo gets earnings dates today
| use | source | host | reachable here |
|---|---|---|---|
| Live 4-day blackout (`mcf/data/earnings.py`) | Nasdaq earnings calendar, one GET per date | `api.nasdaq.com` | **NO — proxy 403 "host not allowed"** |
| Live fallback (same file) | Alpaca news headlines mentioning earnings, PAST side only | `data.alpaca.markets` | yes |
| Research snapshot `earnings_yf.parquet` (ER study, ULT-28, GW7) | yfinance `get_earnings_dates`, run on GitHub Actions (`.github/workflows/earnings-data.yml`, `research/bdi/earnings/actions/fetch_earnings.py`), published to branch `research-data` | `finance.yahoo.com` / `query*.finance.yahoo.com` | **NO (blocked; workflow is manual-dispatch only, which this study may not do)** |

**To get a real refresh (either one):**
1. dispatch `earnings-data.yml` with `only = yf` (about 35 minutes; it publishes `earnings_yf.parquet` to `research-data`) — best, it also refreshes times of day and EPS; or
2. allow `api.nasdaq.com` in the research environment and loop `mcf.data.earnings._nasdaq` over 2027-01-04..02-27 (39 GETs).

Two corrections to GW7's note:
- The snapshot is **as of 2026-10-11**, not 12-04: the local file is byte-identical (git blob `845b3342`) to
  `research-data` commit `4b0ffae9` of 2026-10-11; 12-04 is only the date it was copied into the container. That is why
  it holds just 17 rows after 2027-01-01.
- Yahoo forward rows fetched during daylight time show 16:00 as 15:00 ET once the clocks change, so the loader's
  bmo/amc filter silently drops them ("dmh"). `build.py` maps 15:00 to after-close for forward rows.

## FYI — live blackout has been on the fallback since 2026-12-18 (system fault, not a trading decision)
`earnings/<date>.json` on `mcf-data` (61 files): `source: nasdaq, complete: true` through 2026-12-17; **every session
from 2026-12-18 to 2027-01-01 (11 files) is `source: alpaca-news, complete: false`**. On the fallback the blackout
knows only names with an earnings-like headline in the past 4 sessions; the **forward side (names reporting in the
next 4 sessions) is not excluded**, and headline matches are noisy. Harmless over the holidays (few reports); it
matters from the week of 01-11 (banks) and a lot from 01-25. Worth a look at why the Nasdaq call fails on Actions
before then. Nothing was changed here.

## What was built (files in this folder)
- `news_scan.py` — Alpaca news GET, 2026-11-20 .. 2027-01-02: 43,054 items read, 417 keyword matches
  (`news_matches.jsonl.gz`).
- `news_dates.py` -> `news_dates.csv` — 147 symbols whose release names a date inside the window ("X to report
  Q4 results on January 28, 2027"); 131 are in `data/universe.csv`; 5 dropped by the company-name check (foreign
  tickers that collide with a US symbol; ADP and WM are false drops and fall back to the projection) -> **126 used**.
  Only 9 releases state the time of day; otherwise the symbol's usual session is used; 56 rows have no known time
  (counted on the report date).
- `build.py` -> `earnings_cal_2027Q1_projected.csv` (940 rows: symbol, report date, session, reaction day, basis,
  last close, 20-day dollar volume, easy-to-borrow now) + `weekly_counts.csv` + `summary.json`.
  Basis order: news-announced (126) > Yahoo forward row (11) > projection (803) = the symbol's Q4 report in
  2026-01-05..03-26 + 364 days (same weekday, same session; pushed to the next session on a holiday).
  Reaction day as in GW7 / ULT-28: before-open report -> that session; after-close report -> next session.
  Easy-to-borrow = Alpaca assets flag fetched tonight (2027-01-01); close and dollar volume = Alpaca daily bars
  through 2026-12-31. "GW7-eligible" = last close >= $10 and 20-day dollar volume >= $30M (GW7's event filter).

## Coverage
| | |
|---|---|
| Names with a date in the window | **940** |
| `data/universe.csv` (4,947 names incl. ETFs, built 2026-10-05) covered by the snapshot | 1,018 names = 20.6% of names, **74.6% of dollar volume** |
| Universe names meeting price >= $10 and ADV >= $30M (Oct figures, ETFs included) | 2,141; in the snapshot 1,001 (47%) |
| Snapshot names with no date in the window (off-cycle or March reporters) | 141 |
| Names added from news that the snapshot does not hold | 63 |
| Confirmed by a company release | 126 of 940 (13%); week of 01-04: 21 of 24, 01-11: 9 of 23, 01-18: 26 of 55, 01-25: 39 of 156 |

So the weekly counts below are a **floor** for the full universe: the snapshot is the 1,018-name lab list (the same
list GW7 tested), which is about half of the liquid names by count.

## How good is the projection? (same method, scored on seasons already in the snapshot; locked block never read)
| check | n | exact day | within 2 days | same week | within 7 days | same session | weekly count error (busy weeks) |
|---|---|---|---|---|---|---|---|
| Apr-Jun 2026 from Apr-Jun 2025 | 957 | 49% | 70% | 71% | 96% | 94% | 12% |
| Jul-Sep 2026 from Jul-Sep 2025 | 966 | 54% | 76% | 77% | 95% | 96% | 15% |
| **Jan-Feb 2027: news-announced vs projection** | 61 | 49% | 79% | 79% | 98% | — | — |
The third row is a genuine forward check on this season and agrees with the first two. Weekly totals are usable
(about +/-12-15%); single-symbol dates are not — confirm each name on the day (the live Nasdaq cache, once it is back).

## Weekly counts (reaction days, i.e. reported before the open or after the prior close)
| week of | sessions | names | before open | after prior close | time unknown | easy-to-borrow | GW7-eligible | GW7-eligible + ETB | confirmed by news |
|---|---|---|---|---|---|---|---|---|---|
| 01-04 | 4 | 24 | 6 | 7 | 11 | 23 | 12 | 12 | 21 |
| 01-11 | 5 | 23 | 17 | 2 | 4 | 23 | 19 | 19 | 9 |
| 01-18 (Mon holiday) | 4 | 55 | 27 | 13 | 15 | 54 | 50 | 50 | 26 |
| 01-25 | 5 | 156 | 86 | 54 | 16 | 151 | 144 | 143 | 39 |
| 02-01 | 5 | 216 | 106 | 106 | 4 | 214 | 209 | 208 | 18 |
| 02-08 | 5 | 176 | 92 | 83 | 1 | 173 | 170 | 168 | 7 |
| 02-15 (Mon holiday) | 4 | 122 | 47 | 74 | 1 | 120 | 118 | 117 | 2 |
| 02-22 | 5 | 168 | 63 | 101 | 4 | 163 | 150 | 148 | 4 |
| **total** | 37 | **940** | 444 | 440 | 56 | 921 (98%) | 872 | **865** | 126 |
Per session the GW7-eligible + ETB pool runs 1-68 names (median 24 on the 36 sessions that have any).
Weeks 01-04 and 01-11 are built mostly from confirmed dates; later weeks are mostly projected and will firm up as
companies announce (re-run `news_scan.py` -> `news_dates.py` -> `build.py`; about 10 minutes).
Cross-check: 872 eligible events here vs 839 eligible reaction days in Jan-Feb 2026 (GW7) — same size of season.

## EG-BIGDN (GW7's post-hoc lead) — what this calendar can and cannot say
EG-BIGDN = earnings reaction-day gap <= -10%, ETB, price below the 09:30-09:50 range midpoint at 09:51 -> short.
**The gap size and the 09:51 condition are only known on the day**, so the calendar gives the candidate pool
(the "GW7-eligible + ETB" column), not the signals. At GW7's rate of ~1.9% of eligible events (2-year backtest,
post-hoc, not a counted result) the pool implies roughly **0.2 / 0.4 / 1.0 / 2.7 / 4.0 / 3.2 / 2.2 / 2.8 trades per week,
about 16-17 for the season** — the same size as the 2026 analog (16 trades) — and nothing to speak of before the
week of 01-25. Jan-Feb 2026 was one of EG-BIGDN's two losing seasons (-0.178R, n 16; GW7 NOTES), so this count is a
sample-size estimate, not an expectation of profit. ETB is tonight's flag; a name that gaps down 10%+ can turn
hard-to-borrow that morning.

## Gaps / limits
- Not a confirmed calendar: 86% of rows are projections; see the accuracy table.
- Only the 1,018-name lab list + 63 news-found names; about half of the liquid universe is missing.
- Time of day: 56 rows unknown (counted on the report date; an after-close report would belong to the next session).
- News parsing keeps the first date in the text (normally the release date; the call can be a day later) and
  one-symbol stories only; 5 rows dropped by the name check.
- Price / dollar volume / ETB are as of 2026-12-31 / 2027-01-01, not of the reaction day.

## Rule-change context
No live rule is touched. The 4-day earnings blackout (owner 2026-10-07) is in force; EARN-CLOSE (owner 2026-11-19)
withdrew the earnings exception, so no live setup trades these names. EG-BIGDN remains "owner must ask" (GW7
PROPOSALS.md item 2).
