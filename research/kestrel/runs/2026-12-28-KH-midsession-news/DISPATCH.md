Educational only — not financial advice

# KH-02 DISPATCH — mid-session single-stock news (dispatcher + data scout, 2026-12-28 ~02:40-03:00 ET)

Research only. Nothing scored, no outcome read, 0 configurations tried. 53 Alpaca news GETs (limit was 60), all
outside market hours, keys from env and never written. Probe files are in `/home/user/kh02-scratch/probe/` (not in git).

## Verdict in 6 lines

1. **PROCEED, overlap about 40%.** The question was asked once before in a narrow form and failed:
   guild **NEWSMID** (analyst actions only, 23 sessions) = −0.024 ATR against a matched no-news control, day t −1.83.
2. What is still new: every headline type (not only analyst notes), about 167 sessions instead of 23, a control
   matched on the SIZE of the move at the same clock time, and Move Hunt capture. None of that exists.
3. **The biggest data fact: the feed's time stamps are 30-minute batches.** 100% of 3,987 stored headlines and all
   2,521 probed ones are stamped in minutes :00-:05 or :30-:35 (one early day also :18-:19). "Stamped after 09:50"
   really means "in the 10:01 batch or later"; the story itself can be 0-30+ minutes older.
4. **The Benzinga items NEWSMID used are gone.** The feed now returns only source `fiscal.ai`, from 2026-04-29,
   including for October and November dates. NEWSMID cannot be re-run on its own source; only its 1,341 saved events remain.
5. The in-session batches are lumpy: big at 09:01 / 09:31, 11:01 / 11:31 and 14:01 / 14:31, almost nothing in the
   10:00 and 13:00 hours. So the study is in practice "after the 11:00 and 14:00 batches".
6. Pull plan: about **2,300 requests** by symbol chunk (lab stocks, all hours), 16 minutes at 150/min. Bars: 167
   one-minute packs, about 2.5 GB, from the release tags the KQ-01 builder already reads.

---

## Part 1 — Dedup confirmation

Searched: `research/kestrel/REGISTRY.md`, `KNOWLEDGE.md`, `research/explorer/TOPICS.md`, `INDICATORS.md`,
`research/backlog.jsonl` (16 titles with news / headline / catalyst / upgrade), `research/` folder names, and every
NOTES / REPORT / RESULTS / PLAN headline that mentions news (82 files).

### The nearest prior items

| # | Item (file) | What it did | Verdict numbers | What it did NOT cover |
|---|---|---|---|---|
| 1 | **Guild NEWSMID** (`research/guild/1114/newsmid/PLAN.md`, `newsmid_out.txt`, `newsmid_events.csv.gz`). **Not in the known-nearest list and the closest of all.** | Analyst up / down actions (upgrade, price-target change) published 10:00-14:30 ET, Benzinga items, lab names, 2026-10-08..11-09. Entry = first 5-min bar at least 1 minute after the stamp, exit 15:50. Control = no-news lab names at the same bar in the same thirds of pre-entry move and ATR%. 2 configs (follow / fade), one look. Source: 5-minute bar study, not Live trades. | **FAIL, closed.** 1,341 events, 23 sessions. Excess over control **−0.024 ATR, day t −1.83**; raw −0.021 (t −1.30); cost 0.033 ATR. Long leg excess −0.010 (t −0.65), short leg −0.040 (t −1.90). **In 46% of events the busiest 5-min bar came more than 5 minutes BEFORE the stamp.** Without best day / top 2 days / best-day share: not reported. | Only analyst actions (no contracts, FDA, M&A, guidance, offerings, product news). 23 sessions. Control matched on thirds of the move since 09:30, not on an equal-size recent move. No "headline plus price reaction" event. One exit (15:50), no 30-90 minute horizon. No R, no stop, no Move Hunt capture. Benzinga source, which is no longer served. |
| 2 | **Explorer B14 flat days, event C "own-news carry"** (`research/explorer/2026-12-26-B-flat-days/PREREG.md`, `NOTES.md`) | See the exact definition below. **It never read a headline.** | **FAIL.** Hedged 60-minute move on quiet tapes, 2021-2024: **−0.38 bp** before a 9.6 bp cost (3,366 events / 367 days, day t −0.15). As a trade (0.5 ATR stop, 1R target): 4,861 trades / 493 days, **−0.078R** after LR8-strict costs, day t −3.9, without best day −0.081. Long / short apart: +3.01 / +0.81 bp (2021-24), −6.10 / −2.08 bp (2025-26). | Real news. It is a price-and-volume proxy on quiet tapes only. It is the natural "equal-size move with unknown news" baseline, not a news test. |
| 3 | **STEADY-1201 round 3, part B** (`research/steady_1201/round3/REPORT.md`) | Headlines 07:00-11:00 ET (mostly pre-market) on an 80-name universe, plus a price reaction (15-min move ≥ 1σ, RVOL ≥ 2, VWAP side, close location), held 120-180 minutes. Source fiscal.ai, 2026-04-29..11-27. | **0 of 3 pass.** B09 (any 07-11 news, 180 m): gross +0.073R, net **+0.017R**, day t 0.19. B12 (pre-market news): net +0.002R, t 0.03, best day = 1,176% of the total. B10 (120 m): −0.065R, t −0.85. About 1.4 trades a day, 83 hold-out sessions. | Headlines after 11:00. 80 names only. No no-news control of equal size (so the +0.07R gross may be the reaction, not the news). No capture count. |
| 4 | **GAPNEWS_1127** (`research/gapnews_1127/REPORT.md`) | Direction of the 09:50 high-mover list from 13 price rules; despite the name it used **no headlines**. | **FAIL.** Hit rates 48.3-50.8%, all \|t\| < 1.5 out of sample; setups −0.061 to −0.124 R after costs. | Any news data; anything after 09:50 as the event. |
| 5 | **Guild NEWSDIR** and **UNGAP** (`research/guild/1111/NOTES.md`) | NEWSDIR: polarity of company headlines from 16:00 the day before to 09:45, as the 09:50-15:55 direction. UNGAP: gaps with no news. | NEWSDIR **+0.032 ATR, day t 1.18** vs gap baseline +0.028: closed ("direction already in the gap"). UNGAP: drift with the gap +0.039 ATR, t 1.49: closed. | Overnight and pre-open only; 60 names; 2026-08-04..11-06. |
| 6 | **Explorer B6 earnings-gap** (`research/explorer/2026-12-24-B-earnings-gap/NOTES.md`) and **Move Hunt earn-catalyst** (`research/movehunt_1209/earn-catalyst/RESULTS.md`) | B6: gap ≥ 5% on 5x early volume, entry 10:00. Earn-catalyst: 40 configs on earnings-day names. | B6 **FAIL**: 2,850 trades / 1,462 days, −0.017R, day t −1.03; move 33 bp, cost 32 bp. Earn-catalyst: no pick passes; best VALIDATE +0.025R; but 27% / 25% of earnings-day names are top-25 movers (about 10x the 2.64% base rate). | Both are pre-open events with a price proxy or a date. No intraday headline time. |
| 7 | **earnings_cal_1222** (`research/earnings_cal_1222/NOTES.md`) | Built the earnings calendar and a per-symbol, per-session news COUNT table from the same feed (179,735 articles, 3,609 requests). H3 split of news-drop shorts by earnings. | H3 split: "no difference" (−0.03 to −0.13R, every 90% interval spans 0). | Its stored table has counts per session only, **no time stamps**. No intraday use. |
| 8 | **BDI upshort_1222 H3 "news-drift"** (`research/bdi/upshort_1222/NOTES.md`) | Short the day AFTER a heavy-volume drop. No headlines. | 4 configs, −0.038 to −0.051R; beats a random entry by +0.03 to +0.08R. | It is a next-day price proxy. |

Also seen and not overlapping: `steady_1201/newslog` (a logger, no study), `swarm1010/w5_sources` (data pull, "no
news rules yet"), swarm_1207 ("no major news could not be tested"), backlog ideas `news-catalyst`,
`orb-news-guard`, `bdi-1008-material-news-filter` (all pre-signal filters, status idea), explorer B40 (scheduled macro
numbers, open), B62 (SEC filing as the reason for a fall, open), KH-07 (intraday SEC filings, open).

### How flat-days defined "own-news carry" (exact)

From `research/explorer/2026-12-26-B-flat-days/PREREG.md`, Part 2, event C:

- **Event:** at a decision slot c (10:30, 11:00, …, 14:30), the stock's residual move from 09:50 to c has
  **|z| ≥ 2.5 and RVOL ≥ 2**. Residual = stock return − beta × SPY return (beta from 5-minute returns over the
  prior 60 sessions, clipped 0.2-2.5). z = residual ÷ its root mean square for the same clock window over the prior
  60 sessions. RVOL = volume 09:30→c ÷ its same-clock 20-session average. First slot per stock, side and day.
- **Trade:** with the move. Entry = open of the bar starting at c + 5 minutes; exit 60 minutes later.
- **Scored on quiet tapes only** (SPY move and range from 09:50 both at or below their 60-session median at c).
- **Number:** −0.38 bp hedged, before a 9.6 bp cost, FIT+CHECK 2021-04..2024-09, 3,366 events on 367 days;
  day t −0.15, without best day −1.02 bp; the most it could be worth is 5-6 bp. Trade version on CHECK + RECENT:
  −0.018R before costs, cost 0.060R, **−0.078R** after (4,861 trades / 493 days, day t −3.9, without best day
  −0.081; a same-minute average stock made −0.049, so C was worse than a random name). Without top 2 days and
  best-day share: not printed (total negative). Verdict FAIL.
- **"News" is only the name.** No headline was read; the stated mechanism was "attention stays on the few names
  that move". Its own NOTES say: "News, earnings, order flow … were not tested."

### Overlap and verdict

- With NEWSMID: about 35% (same idea, same control style; one headline type, 23 sessions, a dead source).
- With STEADY round 3 B: about 10% (news plus reaction, but pre-11:00 and no control).
- With flat-days C: about 5% (it is the no-news side of our comparison, on quiet tapes).
- **Total about 40%. Verdict: PROCEED**, on these conditions, so the run does not repeat NEWSMID:
  1. Cite NEWSMID's −0.024 ATR (t −1.83) and its 46% stamp-lag finding in the PREREG as the prior, and count the
     news family from its 147 configurations.
  2. Do the stamp-lag check first (NEWSMID's own lesson: "check the stamp lag on a sample BEFORE planning outcomes").
     With 30-minute batches it will almost certainly show the reaction before the stamp.
  3. Make the main event "headline batch plus the move already made", against no-news stocks with an equal-size
     move at the same clock time. That is the part nobody has measured.
  4. REGISTRY's why-new line for KH-02 does not mention NEWSMID or STEADY round 3 B; the note-writer should add them.

---

## Part 2 — Data scout

### What the news endpoint returns (GET `data.alpaca.markets/v1beta1/news`)

Probe: three full-window pulls (09:00-16:00 ET, 50 per page, capped at 17 pages a day) on 2026-12-17, 2026-08-12
and 2026-05-13, plus 4 single requests. 2,521 items in all.

| Fact | Number |
|---|---|
| Fields | `id, created_at, updated_at, headline, symbols, source, author, url, summary, content, images`. `summary` and `content` are short rewrites; `author` is always empty; `images` empty. |
| First item in the account | **2026-04-29 02:31 UTC** (asked from 2026-01-01). |
| Sources | **fiscal.ai 100%** on all three days and on 2026-10-20 and 2026-11-05. No Benzinga item is returned any more. |
| Items per session window | 721 on 08-12 (complete, last item 15:31). 12-17 and 05-13 hit the 850 cap at 14:02 and 14:19, so a full day is roughly **900-1,300**. |
| Items per session hour | 08-12: 09h 361, 10h 37, 11h 68, 12h 78, 13h 17, 14h 146, 15h 14. 12-17 (to 14:02): 09h 616, 10h 17, 11h 99, 12h 70, 13h 12, 14h 36+. 05-13: **nothing from 09:00 to 11:30**, then 11h 288, 12h 139, 13h 6, 14h 417+. |
| Stamp pattern | Minutes of the hour: :01-:04 and :31-:32 on 08-12 and 12-17; :00-:01, :18-:19, :30-:31 on 05-13. Stored log: 100% in :00-:05 or :30-:35. **Resolution is one batch per 30 minutes.** |
| Exactly one symbol | **100%** of items (2,521 of 2,521; also 3,987 of 3,987 in the stored log). |
| Symbols that are ours | In `data/universe.csv` (4,947 names): 45-66% of items. Common stock by its name there: 18-29%. **Lab stocks (the 1,021 kind STOCK names): 27-43% of items**, 201-275 lab symbols a day. The rest are foreign tickers (London, Stockholm, Toronto news wires). |
| Wrong-company tags | A known problem: 'GE' on a Gefran story, 'AIR' = Airbus. earnings_cal_1222 measured 87% of lab tags passing a company-name match; the other 13% must be dropped the same way. |
| created_at vs updated_at | **Identical on 100%** of items (probe and stored log). There is no first-seen or revision signal. |
| Duplicates | Same id: 0. Same headline: 0-0.2%. Same URL: 5.5-6.2% (one press release tagged to several companies). Per lab symbol-day: one item 75-86%, two or three 14-25%, four or more ≤ 1%. |
| Lab single-stock items stamped ≥ 09:50 | 167 on 143 symbols (08-12, full day); 80 on 72 symbols (12-17, to 14:02 only); 362 on 275 symbols (05-13, 11:30-14:19 only). Rough total over 167 sessions: **25,000-50,000 raw events before any filter.** |
| What the headlines are | Mostly low-value: awards, conference slots, dividends dates, partner press releases, and "X Adjusts Price Target on Y" analyst lines. A materiality filter is needed and must be fixed before outcomes. |
| How fast an item is available | Not measured at the minute level. The stored log's smallest gap between stamp and our fetch is 2.4 minutes, so an item can be seen within a few minutes of its batch; the median fetch was 7.1 hours later (the logger runs at night). |

### Stored news already in the repo

| Place | What is there | Usable for KH-02? |
|---|---|---|
| `research/steady_1201/newslog/data/news_YYYY-MM-DD.csv` | 18 sessions, **2026-12-01..12-24**, 3,987 items, 296 symbols (300 liquid stocks + ETFs), columns `id, created_at, updated_at, fetched_at, source, author, symbols, headline, url`. 222 items a session, **76 a session between 09:50 and 16:00**. All fiscal.ai. | Yes, as a cross-check that a re-pull returns the same ids and stamps (point-in-time test). Too short and too narrow to be the study data. |
| `research/swarm1010/w5_sources/data/news/` | **Not on disk and not in git** (only `pull_news.py` and SOURCES.md). It held 425,628 Benzinga items, 2024-10 and 2025-03..2026-10. The API no longer serves them. | No. Lost unless a copy exists elsewhere. |
| `research/earnings_cal_1222/news_daily.csv.gz` | 122,398 rows: symbol, session, n_tagged, n_news (name-matched), n_earn; 165 sessions 2026-04-29..12-22; 3,237 symbols. Lab stocks: 984 symbols, 111,266 tags, 97,130 name-matched, 395 symbol-sessions a session. The raw crawl went to a scratchpad and is gone. | Counts only, no times. Useful for "had any news that session" flags, for the earnings exclusion (`earnings_calendar.csv`, 7,750 events) and as a total to reconcile a new pull against. `crawl_news.py` is the crawler to copy. |
| `research/guild/1114/newsmid/newsmid_events.csv.gz` | 1,341 Benzinga analyst events with stamps, entry, control and outcome, 2026-10-08..11-09. | Prior result only. It holds outcomes, so it must not be used to tune anything. It could show how much later fiscal.ai stamps the same story than Benzinga did. |

### Request-count estimate for 2026-04-29..2026-12-24 (167 sessions)

- **Option A, by date window 09:00-16:00 ET, all symbols:** 15-26 pages a session × 167 = **about 3,700 requests**
  (range 2,500-4,400). More than half the items are foreign tickers we would throw away.
- **Option B, by symbol chunk (recommended):** the 1,021 lab stocks in 6 chunks of 200, whole period, all hours,
  50 per page. earnings_cal counted 111,266 lab tags to 12-22, so **about 2,300 requests** (2,230 pages plus chunk
  ends and two more sessions). It also brings the pre-market items, which the control needs ("no headline since
  the previous 16:00"). Add `updated_at` and `url` to the saved columns.
- Time: about 16 minutes at 150 a minute outside 09:25-16:05 ET; about 46 minutes at 50 a minute inside it.
  Check the ET clock first; a bulk pull belongs outside market hours.
- Not measured: whether `limit` above 50 is accepted (the three existing crawlers all use 50).

### Bar packs (from the KQ-01 builder, `runs/2026-12-27-KQ-vol-forecast/code/build_panel.py`)

- Release tags in repo `misiti15/mcf`: `bars2y-YYYY-MM` = **2-year history bars**, sessions to 2026-10-05;
  `bars-YYYY-MM` = **Live session bars**, from 2026-10-06. October 2026 is split over both tags (3 + 19 packs).
- Listing: one call per tag, `gh api repos/misiti15/mcf/releases/tags/<tag> --jq '.assets[]|"\(.name) \(.size)"'`
  (`list_assets`, cached in `<scratch>/meta/assets.json`).
- Assets: `1min-<YYYY-MM-DD>.parquet` and `1day-<YYYY-MM-DD>.parquet`, one each per session. Download with curl from
  `https://github.com/misiti15/mcf/releases/download/<tag>/<name>`, size checked against the listing (`download`).
- Size: about 15 MB per 1-minute pack (May 2026: 20 packs, 306 MB; December: 18 packs, 248 MB). The 167 sessions
  from 04-29 need about **2.5 GB**; reduce each pack and delete the raw file to stay under the 4 GB scratch limit.
  The KQ-01 scratch folder (`/home/user/kq01-scratch`) no longer exists, so nothing is cached.
- Known short packs: 2026-12-02 (ends 12:02) and 2026-12-15 (ends 10:43). Half-days in our window: 2026-11-27
  and 2026-12-24 (KQ-01's test: fewer than 2,000 symbols with a bar after 15:00). `load_minute_grid` gives dense
  symbol × 390 arrays; the median symbol has a bar in 274 of 390 minutes.
- Locked block: not relevant here (first session 2026-04-29). **Do not open 1day packs without the builder's
  footer check**; for ATR use daily bars built from the 1-minute packs of sessions from 2026-04-29 on, or the 1day
  packs of sessions after 2025-05-20 only, as KQ-01 did.

### Where the Move Hunt "catalogue move" is defined

- **Definition:** docstring of `research/bdi/moves/moves.py` (v1, owner 2026-10-29); the charter line is in
  `docs/BDI_CHARTER.md` ("Move Hunt, daily, BDI step 0a").
- **What it is:** universe = liquid names (prior average dollar volume ≥ $95M and the live `universe_ok` test);
  earnings-blackout names kept and flagged. Decision points = every 5-minute bar close 09:35..15:00 ET. Move = from
  that close to the highest high (long) or lowest low (short) of the 1-minute bars in the **next 90 minutes**,
  capped at 15:55, in daily-ATR units. Per symbol and side the best decision point is kept. **Catalogue = the top
  25 long and top 25 short symbols of the day.** "Caught" = a Live trade on the right side entered between
  30 minutes before the decision and the extreme.
- **Library:** `research/bdi/moves/moves.csv`, 3,000 rows, **38 sessions 2026-10-29..12-24** (sets `all`,
  `tradable`, `lite-1m`, `lite-5m`; median move 1.0-1.2 ATR, 3.8-4.5%). It includes decisions before 09:50.
- **For KH-02:** the library covers only 38 of the 167 news sessions. A capture count over the whole window needs
  the same definition recomputed from the 1-minute packs (decision points from 09:50 only, 15 ATR days from prior
  sessions), stated as a rebuild and checked against moves.csv on the 38 shared sessions.
- The other "top mover" definition, used by movehunt_1127 / gapnews: top 2% of eligible names by
  |last close − 09:49 close| ÷ ATR14 (`research/movehunt_1127/PREREG.md`, "Target"). Say which one is used.

### Problems the next agent should know

1. **Batch stamps.** A headline stamped 11:01 may describe something public at 10:35. Entry can only be after the
   batch; "carry on" must be measured from there, and the move before the stamp reported next to it.
2. **Lumpy hours.** Events will cluster at about 11:01-11:32 and 14:01-14:32. Same-clock controls are easy; an
   even spread over the session is not available.
3. **Early feed is irregular.** 2026-05-13 had no item between 09:00 and 11:30 and used :18 / :30 batches. Count
   items per session and batch before fixing the window; the first weeks may need to be dropped (decide before
   outcomes).
4. **Source change.** Benzinga gave real analyst stamps; fiscal.ai gives rewritten headlines in batches. Results
   are about this feed as we can receive it, which is the honest tradable definition.
5. **Noise share.** Most items are routine press releases. A fixed materiality lexicon, written before outcomes,
   is needed; each extra lexicon is a configuration.
6. Two of the three probe days were cut by the page cap (at 14:02 and 14:19), so their counts after 14:00 are
   lower bounds; only 2026-08-12 is a complete session window.
