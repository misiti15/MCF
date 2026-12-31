Educational only — not financial advice

# B22 scout 2 — tools and prior work (2026-12-31, nothing scored, nothing committed)

Paths are relative to the repo root. "bp" = one hundredth of a percent. "R" = the risk unit of a trade.
Nothing here is a Live number. Source labels to use in B22: "10-year bars event study" or "Backtester".

## 1. B4, the finding B22 starts from (research/explorer/2026-12-24-B-sector-leaders)

- **Data:** Alpaca SIP 5-minute bars, raw prices, 09:30-16:00, 2016-01..2026-12-23. 11 sector ETFs (XLK XLF XLE XLI XLV XLY XLP XLU XLB XLRE XLC) plus SPY. 20 half days dropped.
- **Periods:** FIT 2016-04..2021-12. VALID 2022-01..2024-10. TEST 2025-04..2026-12-23. 2025-03 is warm-up. Locked block never requested.
- **How "the gap" was measured (PREREG.md "Signal", code/panel.py):**
  - Decision times c = 10:30, 11:30, 13:00.
  - Lead = ETF log return from the 09:50 bar's open to the close of the bar ending at c, minus beta x SPY's return over the same minutes.
  - beta = slope of 5-minute returns on SPY over the prior 60 sessions, clipped 0.2 to 2.5.
  - z = lead / its usual size (root mean square over the prior 60 sessions, with today's beta).
  - Leader = highest z (if above 0). Laggard = lowest z (if below 0). At least 8 ETFs with 95% bar coverage.
  - Entry = open of the bar at c + 5 minutes. Exit = open of the 15:55 bar.
  - **Gap = leader minus laggard, each beta-hedged, entry to 15:55, before costs, averaged over the three c per day.** t = Newey-West, 5 lags (lib.nw_t).
- **The numbers (10-year ETF bars, before costs, bp a day):** FIT +0.77 (t 0.62); 2016-20 alone +1.60 (t 1.14); VALID −2.89 (t −1.85); TEST −5.28 (t −2.33); all −1.25 (t −1.38, 2,578 days).
  - "+0.8 / −3.8" = 2016-21 +0.8 (t 0.6) against 2022-26 pooled −3.8 (t −2.9). **That split was made after looking** (skeptic cut, post hoc).
  - 2026 alone −10.2 bp (t −3.4). Without 2026 the later reversal is −2.05 bp (t −1.5). So "after 2021" leans heavily on 2026.
- **Costs:** per leg and round trip: LR8 entry 1 bp + exit max(1 cent, 1 bp) + one full quoted spread (measured, 5 random days a year) + fees. Pair cost 13.4 bp (9.9 with netted SPY hedges). Only about 3.6 bp of TEST's 11.4 is spread and fees.
- **R unit:** 1R = 0.25 x 14-session ATR. Gap = −0.015R against 0.385R of cost. In the Backtester run (t5) 1R = entry to a 0.5 x ATR stop.
- **Verdict:** FAIL, 173 scored, 0 of 124 rules passed. Betting on the gap closing in 2022-26 still loses 8.3 bp after full cost.
- **For B22:** B4 is 11 ETFs, not stocks, and its window is c -> 15:55, not 09:50-13:00 -> 13:00-15:55. Only the c = 13:00 leg is the same clock as B22.

## 2. Code to reuse (copy into our code/ folder; do not import across study folders)

**Fetching bars**
- `2026-12-28-B-forced-traders/code/net.py` — best starting point. `get(u, p)`: thread-local session, 8 retries, waits on 429. `pages(kind, syms, start, end, cap=None, **k)`: multi-symbol endpoint, feed="sip", limit 10000, follows page tokens, returns {symbol: rows}. **Locked-block guard built in:** `assert end[:10] < "2024-11-01" or start[:10] >= "2025-03-01"`.
- `2026-12-28-B-forced-traders/code/s3_bars.py` — `grid(day, sy, mins, nb, F, chunk, end)`: one request set per session for many symbols, regular hours only, into a float32 array [fields, bars]; saved as .npz per batch; restartable (skips days already on disk); `main()` asserts it is not market hours. 4 processes x 4 threads.
- `2026-12-24-B-sector-leaders/code/fetch.py` — per symbol and year, `get(sym, a, b, tf, adj)`, adjustment="raw" for 5-minute bars, plus daily raw and "all" (split-adjusted) bars for the ATR. Second guard after the pull: `assert not ((d.date >= "2024-11-01") & (d.date <= "2025-02-28")).any()`.
- `2026-12-25-B-spike-reversal/code/fetch.py` — slow, paced version (one request per 3.2 s). Use this style if anything must be fetched during market hours.
- `2026-12-28-B-forced-traders/code/s0_dead.py` and `s1_daily.py` — dead tickers (TWTR, SIVB, ATVI...) are missing from Alpaca's asset list but their bars exist; s0 finds them, s1 pulls daily adjusted + raw bars for all names. Needed so the stock sample is not only today's survivors.
- `2026-12-28-B-forced-traders/code/s2_elig.py` — eligible stocks per session from prior-day facts: price >= $5, 20-day dollar volume >= $30M, funds and ETFs removed by name (`FUND` pattern), bad corporate actions (`BAD`), share classes merged (`CLS`), shrunk 60-day beta (2/3 x beta + 1/3, clipped 0.2-3), `atrp` = 20-day ATR as a share of price, `etb` (today's easy-to-borrow flag), `dead`.

**Panels and half days**
- `2026-12-24-B-sector-leaders/code/panel.py` — signal columns and outcome columns written to separate files; `split_factor`, `atr14` (skips splits and the first day after the locked gap, 2025-03-03); `px_at` (open of the bar, else last close before it); half days found from SPY volume.
- `2026-12-25-B-spike-reversal/code/lib.py` — `HALF` (21 half days, 2016-2026), `bars(sym)` (full sessions only, guard inside), `wide(d, col)`, and the pattern "rolling memory restarts after the locked gap" in `events()`.
- `2026-12-27-B-edge-before-costs/code/panel.py` — numpy cube [symbol, field, day, bar] for a big universe: `cube`, `daily`, `roll`, `ffill`, `outcome` (hedged forward return from the next bar's open, plus "one bar later" entry), guard `assert not locked` in `one()`. Symbol classes come from `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` (kind, etb).

**Costs (LR8) and R**
- The source of truth is `mcf/costs.py`: `live_model(load_config())`, `lot_costs(side, entry, qty, parts, target, day, model)["total"]`. Entry 1 bp; market exit max(1 cent, 1 bp); stop max(2 cents, 4 bp); fees SEC $20.60 per $1M sold, TAF, CAT.
- `2026-12-24-B-sector-leaders/code/lib.py` `leg_cost(px, spread)` -> (full, spread + fees only) in bp, and its `__main__` block checks the formula against `mcf.costs.lot_costs` (copy that check).
- `2026-12-28-B-forced-traders/code/trades.py` `cost(p, beta, early)` = (1 bp + 1 cent) x 1.4 before 10:30 + max(1 cent, 1 bp) + 0.4 bp fees + beta x 2 bp for the SPY hedge. `2026-12-27-B-edge-before-costs/code/score.py` `load()` has the same line with x3 when the overnight gap is 20% or more.
- **Warning from B19 and B18:** measured half-spreads were 7.8 bp at 09:50, 10.6 at 10:00 and 5.9 at 13:00, against 1.7 to 3.1 assumed. Measure the spread for our names (`2026-12-24-B-sector-leaders/code/t4_quotes.py`: first 10 seconds of SIP quotes at the entry minute, median ask minus bid, fixed random days per year).
- R: event studies use 1R = 0.25 x ATR14 (B4 `lib.load`, `r_unit`). Backtester runs use the stop distance (B4 `code/t5_backtester.py`, `mcf.backtest.engine.Backtester`, class `B4(Strategy)`), label "Backtester".

**Averages and t-values**
- Equal-day: `forced-traders/code/score.py` `days(x, t, col)` (each day counts once; long and short legs averaged) and `tt(v)`.
- Equal-trade with day clustering: `score.py` `ct(v, k)`; `edge-before-costs/code/pooled.py` (4 lines: per-trade net, clustered by date, w/o best day).
- `sector-leaders/code/lib.py` `summary(s)` -> n, mean, se, t, w/o best day, w/o top 2 days, best-day share; `nw_t(x, lags=5)`.
- Project helpers: `mcf/analytics/robust.py` `day_t`, `by_day`, `wo_top_days(days, k=2)`, `day_t_daily`.
- Small samples: `forced-traders/code/score.py` `flip(v)` (sign-flip test) and `paired(X, t, sg)` (event minus matched control). Many tests at once: `edge-before-costs/code/score.py` `tband` (luck line for the largest |t|, 10-session blocks) and `boot_p`.

**Planted-effect checks**
- `sector-leaders/code/skeptic2_checks.py` lines 38-50: add +X bp to a copy of FIT and confirm the test finds it.
- `sector-leaders/code/t2_leadlag.py` line 42: outcomes moved as whole days to other dates (keeps clustering), plus a plant.
- `edge-before-costs/code/test_score.py`: fake events with known effects must come out PASS / RULED OUT as designed.
- `forced-traders/code/score.py` `selftest()` and `power()` (smallest visible effect, written before the second period is opened).

## 3. Prior related studies (cite, do not repeat)

- **KQ-05 dealer gamma** — `research/kestrel/runs/2026-12-30-KQ-dealer-gamma/` (NOTES.md, PROPOSALS.md). FAIL. Net gamma from same-day-expiry SPY option positions at 09:50 does not tell afternoon continuation from reversal: holdout 2026, 247 sessions, t −0.83 (bar 2.39) and t −0.39 with the sign opposite to development. Trades after LR8: −0.168R (114 trades, day t −2.33) and −0.082R (64 trades, day t −1.64). 60 configurations. SPY only; it spent 2026 as a holdout. Its morning move and gamma estimate correlate +0.73. Two cautions it raised: one session can hold half the weight of a regression (Newey-West t −3.08 against a robust −1.86), and the 15:59 bar is not the official close (96 bp apart on 2025-04-09).
- **outsider_1222 r03** (`research/outsider_1222/setups.csv`, r03_rod_momentum_gated) — FAIL. Late-day momentum with a price stand-in for dealer gamma: check block 1,352 trades, −8.1 bp per trade, day t −4.8. Also s38 opex pin: too few (46 trades). s33 / s34 sector ranks: FAIL.
- **B19 forced traders** (`research/explorer/2026-12-28-B-forced-traders/`) — monthly expiry Fridays, pull toward round strikes: +0.9 bp from 10:00 and −0.2 bp from 13:00 in 2021-26 against 5 to 6 bp of cost; ruled out at a tradable size. It had no option positions data.
- **options_1206** (`research/options_1206/REPORT.md`) — 206 cells, 0 passed. MCF readings predict the SIZE of the rest of the day (SPY range after 09:50: 0.70 ATR on quiet mornings, 1.06 on busy ones, t about 10), not the direction (0 of 34). Selling same-day SPY/QQQ premium: +4% to +7% before costs, −6% to −12% after.
- **options_hold_1206** (`research/options_hold_1206/REPORT.md`) — which expiry to buy for a move expected within 0-4 days; descriptive, no pass or fail; for a same-day move, 2-3 days to expiry. No direction test.
- **0DTE in the nightly scouts** (`research/bdi/scout_1125` .. `scout_1230` NOTES.md, 19 files) — every mention is an Elite Trader "0DTE ledger / 0DTE QQQ pick" thread or a Quantpedia options item, marked "options, no rule spec" or "out of scope". No scout produced a testable 0DTE idea.
- **Not found anywhere:** a test of single stocks with and without weekday or weekly expiries, before and after the listing date. B22 is new on that point. TOPICS.md row B22 is claimed by this run.

## 4. Bar cache and download time

- **No cache on this machine.** `data/` holds only `marcoflow_export` and `universe.csv` (18 MB). No parquet or npz files anywhere. `~/.cache` is empty. Scratch is empty. Free disk 59 GB (our limit: 4 GB).
- **Missing Python packages:** pyarrow, scipy, statsmodels, matplotlib. `pip install pyarrow scipy` resolves (dry run OK: pyarrow 27.0.0, scipy 1.18.1). Without pyarrow, save as .npz (as B19 did). pandas 3.0.5, numpy 2.5.3, requests present. 4 cores, 15 GB memory.
- **Timing test (02:00 ET, outside market hours; scratch `b22/timing_test.py`, `timing_test2.py`):**
  - One symbol, one month, 5-minute SIP raw: 2 requests, about 3,200 to 3,750 rows (these include pre- and after-market bars), 0.9 s.
  - Two symbols, one month: 4 requests, 7,671 rows, 2.0 s.
  - One session, 100 symbols, regular hours only: 3 to 4 requests, 5,700 to 7,000 rows, 1.4 to 1.7 s.
  - So: about 0.45 s a request and only about 2,000 rows a page (not 10,000). Rate limit header: 10,000 requests a minute.
- **Estimate for 2016-04..2026-12 (about 2,600 sessions, 78 bars each = about 200,000 regular-hours rows per liquid symbol):**
  - Per-session layout (B19 `s3_bars.grid`, regular hours only): about 100 requests per symbol. One stream = about 45 s per symbol. With 16 streams: about 3 s per symbol. **100 symbols about 5 minutes, 500 about 25-30 minutes, 1,000 about 1 hour, 3,000 about 3 hours.**
  - Per-symbol-and-year layout (B4 `fetch.get`): about 2.3 times the rows because extended hours come along; about 7 s per symbol with 16 streams. 500 symbols about 1 hour.
  - Disk: about 4 MB per symbol as float32 (o, h, l, c, v), 2.4 MB with o, c, v only. **500 symbols about 2 GB; 1,000 symbols hit the 4 GB limit** unless only o, c, v or only the needed bars (09:50, 13:00, 15:55 and a few around them) are kept.
- **Clock:** today (Thursday 2026-12-31) is a full session. Bulk pulls must be finished by 09:25 ET or wait until after 16:05 ET.

## 5. Rules that bind this study (docs/RESEARCH_RULES.md)

1. Rule 1: costs always in for anything called a trade (LR8, `mcf.costs`); next-bar entries.
2. Rule 2: split by date, pick on the early part, score the late part once. 2021-2026 holds older program holdouts and was already seen in B4 and KQ-05, so call it "scored once in this study", not untouched.
3. Rule 3: report every finalist, failures included, and the number of configurations tried (`results/configs_tried.md`).
4. Rule 4: count the multiple testing (N x 5% false hits expected); day-clustered statistics.
5. Rule 5: show results without the best day; say so if few days carry it.
6. Rule 6: beat the baseline: same side and same minutes at random, and same-time controls. Here the matched stocks without weekday expiries are that control.
7. Rules 13-14: failures first; n, window and standard error with every number; no rounding, re-labelling or re-windowing to cross a line.
8. Rule 19: the locked block 2024-11-01..2025-02-28 is never read; any setup idea must be positive after costs on up days and on down days separately (regime gates in `mcf/research/gates.py`).
9. Rule 23 (C3-BAR2): no promotion from this study. If a candidate is ever named, show the shrunk estimate n/(n+150) x avg + 150/(n+150) x (−0.10R) and best-day share below 50%.
10. Rules 26 and 38: no day-type switch, no filter on a live setup, no hedge promotion, no "meets parent on replay" as a pass; every cited trade shows day-clustered t and avg without the top 2 days next to avg without the best day.
