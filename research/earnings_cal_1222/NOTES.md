Educational only — not financial advice

# earnings_cal_1222 — earnings / company-news calendar for MCF research (Tue 2026-12-22)

Research data only: no config, setup, exit, seat, rule, workflow, ledger, backlog or account change; Alpaca GET only
(news crawl before 16:05 ET at <= ~40 requests/min; bars only after 16:05). Pre-registration of the H3 split:
PREREG.md, commit e9480c0e, before any split was scored.

**Short version.** We now have an earnings calendar (7,750 events on 2,924 universe symbols, before/after-market timing)
and a per-symbol-per-session news count table, both for **2026-04-29..2026-12-22**, the full depth of the Alpaca news
feed in this account. Checked against the live Nasdaq lists, it finds 82.5% of their dates within 3 days, and 98% of
its own events match a Nasdaq date. **The H3 split answer is "no difference".** Earnings-driven drops were NOT where
round 1's news-drift edge lived. In all 4 configs the earnings group came out slightly WORSE than the other drops,
not better (−0.03..−0.13R, every 90% interval spans 0).

## 1. Sources (step 1)
| source | reachable | what it gave |
|---|---|---|
| Alpaca news `data.alpaca.markets/v1beta1/news` (GET) | yes | headlines + symbols + timestamp; provider fiscal.ai; **earliest article 2026-04-29** (nothing older in this account) — the calendar's depth |
| mcf-data (+ explore1 / livelab / gen / graveyard) `earnings/<day>.json` | yes (git show, data only) | the live blackout's Nasdaq lists, ±4 trading days, 2026-10-08..12-21 → 3,565 symbol-dates (2026-10-02..12-22), dates only, no timing. Used as the validation reference (nasdaq_ref.csv). 10 files were the news fallback and are skipped |
| api.nasdaq.com, www.sec.gov / efts / data.sec.gov (8-K item 2.02) | **no**: blocked by this environment's network policy (proxy 403) | — |
| public GitHub datasets | not used | gh is scoped to this repo, and I found no maintained dataset that covers 2026 |

Not reachable means older history (2024-10..2026-04) and the exchange's own before/after-market flag are missing.
Getting them would need api.nasdaq.com or sec.gov allowed for research sessions (PROPOSALS.md P3).

## 2. Earnings date table (step 2) — `earnings_calendar.csv`
Columns: symbol, event_ts_et, timing (BMO < 09:30 ET / INTRADAY / AMC >= 16:00 / NONTRADING = weekend or holiday),
reaction_date (first session that can trade on it), headline, n_hl, n_cand_sessions, picked_by, react_vol_ratio,
vol_confirmed (reaction-session volume >= 1.5x its 20-day average).
- Universe: mcf-data universe.csv (2026-12-21 build, 5,163 symbols). 179,735 articles crawled (3,609 requests).
- The feed tags many non-US tickers that collide with US symbols ('AEP' = Atlas Engineered Products, 'AIR' = Airbus,
  'ALSN' = ALSO, …). An article only counts for a symbol when its headline names that row's company (85.9% of tags
  pass). Share classes share events (GOOG → GOOGL, 64 rows).
- An event is a headline that reports results for a period (quarter, half or fiscal year). These do NOT count: date
  notices, calls, dividends, trial readouts, production updates, preliminary results and analyst notes.
- The feed also has stale or early items. For example, "Apple Reports Q2 2026 Financial Results" appears at 06:31 ET on
  04-30, but the real release came at 17:01. So candidates within 45 days form one quarter's event, and the reaction
  session is the candidate with the biggest volume spike (Alpaca SIP daily bars, universe, fetch_daily.py). That picks
  7,738 events; 12 fall back to the session with the most headlines. 87% of events had a single candidate session.
- Timing: AMC 3,564, BMO 3,283, INTRADAY 818, NONTRADING 85. fiscal.ai posts in ~30-minute batches, so a 09:00 release
  can show as 09:31 (INTRADAY). The reaction date is still the same session.
- Locked block 2024-11-01..2025-02-28: outside the feed's range, never touched.

## 3. News-count table (step 3) — `news_daily.csv.gz`
symbol, session, n_tagged (all feed tags), n_news (name-matched), n_earn. A session's news is everything from 16:00 ET
on the session before up to 16:00 ET that day; weekends and holidays roll into the next session. 122,398 rows, 3,237
symbols, 2026-04-29..12-22.

## 4. Validation (step 4) — `validation.txt`, `validation.json`
| check (window) | result |
|---|---|
| Nasdaq recall, 2,916 Nasdaq symbol-dates of common stocks, 10-06..12-18 | same day **71.6%**, ±1 day 80.5%, ±3 days **82.5%** |
| News precision, 2,633 news events for Nasdaq-covered symbols, same window | same day as Nasdaq **88.9%**, ±3 days **98.3%** |
| Price check: events with ONE candidate session (6,705; the volume pick played no part) | reaction session has the biggest volume of its 3-day window in **70.9%**; volume >= 2x average in 50.1% |
| Price check, all events (median volume / 20-day avg: day before / reaction / day after) | BMO 1.29 / **2.06** / 1.38; AMC 1.38 / **2.04** / 1.34; median abs move on reaction day ~4.2% vs ~1.7–2.0% the day before |
| Known names vs Nasdaq (Q4) | AAPL, MSFT, NVDA, AMZN, META, GOOGL, TSLA, JPM, WMT, ORCL, NFLX, COST, MU and NKE match; AVGO is one day late (news 12-10 20:01 vs Nasdaq 12-09 — the volume pick chose 12-11 over 12-10) |
| **Coverage** (common stocks with >= 1 event in the quarter) | universe Q2 77.8% (from 04-29) / Q3 82.9% / Q4 87.2%; lab symbols 84.4% / 92.0% / 91.6% |

What is missing: about 17% of Nasdaq dates. Most are smaller names with no results headline in the feed, or ones
whose headline wording the classifier rejects. Known noise: rehash articles, some odd events (e.g. NFLX 07-23), and the
odd wrong day when the day after the release trades more volume. Treat `vol_confirmed = False` events (27%) with care.

## 5. H3 split (step 5; PREREG.md) — `split_results.csv`, `split_results.json`, `split_trades.csv`
Engine: **2-year screen engine on rebuilt frames.** The open lab frames are not in this container. They were rebuilt
in the scratchpad with the repo's own pipeline (download.py fetch + build_frames.py one_chunk, imported unchanged;
1-minute SIP bars 2026-02-17..12-21 for 1,226 lab symbols, 0 failures). Round 1's score.py `month()` / `dstat()` were
imported unchanged: lab exits, `prod_r` + 1.2 bp borrow, first hit per symbol-day, same-minute random baseline. Scored
sessions 2026-05-01..2026-12-18 (148 sessions with H3 trades). Rule context: the screen applies no live rules, so the
ARENA change of 12-02 does not touch these numbers.

| primary: prior<=−4% t05s1 | n | sess | avg R | w/o best day | w/o top 2 | day t | excess vs random (t) | SPY-up n / avg |
|---|---|---|---|---|---|---|---|---|
| all | 761 | 148 | −0.065 | −0.095 | −0.106 | −1.75 | −0.004 (−0.11) | 161 / −0.261 |
| **EARN** (drop session = earnings reaction) | 244 | 79 | −0.085 | −0.102 | −0.112 | −1.83 | −0.013 (−0.28) | 59 / −0.227 |
| not EARN | 517 | 134 | −0.055 | −0.107 | −0.120 | −1.04 | +0.001 (+0.02) | 102 / −0.281 |
| · other news | 253 | 110 | −0.034 | −0.084 | −0.097 | −0.56 | +0.021 (+0.40) | 52 / −0.355 |
| · no news | 264 | 92 | −0.076 | −0.129 | −0.146 | −1.27 | −0.018 (−0.29) | 50 / −0.205 |
| **EARN − not EARN** (day-block bootstrap 90%) | | | −0.030 [−0.140, +0.098] | | | | −0.014 [−0.129, +0.115] | |

All 4 configs, EARN minus not-EARN avg R (excess), with 90% intervals:
- −4% t1s1: −0.036 (−0.017), intervals [−0.155, +0.109] / [−0.140, +0.127]
- −4% t05s1: −0.030 (−0.014)
- −7% t1s1: −0.132 (−0.098), [−0.290, +0.060] / [−0.261, +0.099]
- −7% t05s1: −0.082 (−0.055), [−0.220, +0.093] / [−0.199, +0.118]

Every interval contains 0, so the pre-registered verdict is **NO DIFFERENCE**. The −7% "not earnings" rows are
slightly positive (+0.027..+0.034R, n 286), but they turn negative without their best day (best-day share 1.75–2.34),
so they are not a lead. 32% of H3's drops were earnings reactions. Neither group is positive on SPY-up days. The
EARN-WIDE info split (reaction on P or P−1) reads the same.

**In plain words.** We guessed that round 1's "stock got hit by news yesterday" edge came from earnings: post-earnings
drift is a well-known effect. In these 8 months it didn't. Stocks that dropped on earnings did no better as next-day
shorts than stocks that dropped on other news or on no news, and maybe a little worse. Two caveats. The sample is
small (244 earnings trades). And in this window the whole H3 family had no edge over the random short (−0.004R), unlike
round 1's 2-year screen (+0.039R). So there was little edge here to split in the first place.

Configs this step: 4 (× 3 groups), no new entry rule. Cumulative for the up-day short line: 18 (round 1) + 0 new rules.

## Files
- In git: PREREG.md; crawl_news.py; nasdaq_ref.py → nasdaq_ref.csv (0.3 MB); fetch_daily.py; build_calendar.py →
  earnings_calendar.csv (1.0 MB), news_daily.csv.gz (0.4 MB); validate.py → validation.txt / .json;
  rebuild_frames.py; score_split.py → split_results.csv / .json, split_trades.csv (0.25 MB). Total about 2 MB.
- Not in git (scratchpad, deleted at session end; rebuild with the scripts): raw news JSONL (32 MB:
  `crawl_news.py universe.csv <dir>`), universe daily bars (`fetch_daily.py`), the 1-minute cache and rebuilt frames
  for 2026-02..12 (4.7 GB: `rebuild_frames.py <dir> download` then `build`, ~35 + 5 min after 16:05 ET).
- How to use the dataset: join `earnings_calendar.csv` on (symbol, reaction_date) for "earnings session". For "a known
  earnings release lies between yesterday's close and today", use timing + event_ts_et. `news_daily.csv.gz` on
  (symbol, session) gives the news count.
