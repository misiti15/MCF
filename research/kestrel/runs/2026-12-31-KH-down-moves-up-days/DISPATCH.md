Educational only — not financial advice

# KH-06 DISPATCH — anatomy of big DOWN moves on SPY-up days (dispatcher / dedup, run 2026-12-31-02 KH)

Research only. Nothing scored, 0 configurations tried, 0 Alpaca requests, 0 MarcoFlow requests, 0 bar downloads.
Written about 02:45 ET, market closed. The only outcome-side numbers read are counts of decision times in the
stored Live Move Hunt catalogue (`research/bdi/moves/moves.csv`, rows to 2026-12-23), used to size the question
(Part 3). This stage commits this file only.

## Verdict in 8 lines

1. **PROCEED with KH-06. Not a duplicate: about 35% covered.** Not a rule-26 topic as long as it stays a
   measurement (fences in Part 4).
2. Already answered (the 35%): **trading shorts on up days fails**. 0 of 76 new short configurations passed in four
   studies (18 + 20 + 26 + 12), a random short on an up day starts −0.19R to −0.32R in the hole, and no single
   factor of a short TRADE turns it positive (116 cuts, all negative).
3. Also known: WHO moves big is visible at 09:50 without a side (23-28% of the day's 50 in a 50-name list), and
   WHICH WAY inside that list is a coin flip (13 rules, 48.3-50.8%).
4. **Never done:** take the catalogue's 25 down-movers themselves as the target and count how many a list made at
   09:50 or 10:30 holds (recall and precision against base), on up days against other days.
5. **Never done:** the catalyst profile of those down-movers (headline, earnings, earnings of a peer, sector
   weakness, weakness against the sector, prior-day drop) against matched names that did not fall.
6. Every earlier study started from a rule and asked whether its trades pay. KH-06 starts from the moves and asks
   what was knowable. That is the new part.
7. Size warning from the stored Live catalogue: on up days **65% of the 25 down-moves are decided before 09:50**
   (Part 3). The target must be a 09:50-anchored and a 10:30-anchored down list, not the whole-day list.
8. Honest prior: WHO-down will mostly be the side-free list plus a weak side tilt; the trade form fails. A clean
   "no lift" with the anatomy table is a useful result for the owner's 12-22 goal.

## Part 1 — What was searched

| place | search words | hits on the mechanism |
|---|---|---|
| `research/kestrel/REGISTRY.md` (all rows) | up day, up-day, down-move, counter-tape, against the tape, lone mover, SX4, stock-specific weakness | P14, P24, P25, E-B1, E-B2, E-B11 (done); KH-06 itself; open neighbours KH-10, KH-16, KH-18, KH-19, KH-24, KH-28, KQ-14, KM-08 |
| `research/kestrel/KNOWLEDGE.md` | same + survivorship, seam, hist_gap, restriction, borrow, half-day, back-fill | lines 80-81, 84-97, 189-191, 374-376, 445-451, 478-483, 498-503, 537 (open question 7 = this row) |
| `research/explorer/TOPICS.md` | same | B1 (done FAIL), B2 (dup), B11 (done FAIL), B13 (done FAIL); open and THEIRS: B28, B37, B48, B61, B73 |
| `research/explorer/INDICATORS.md` | relative strength, sector, day type | I5 relative strength since 09:50 (claimed, theirs); I11, I13 (open, theirs) |
| `research/backlog.jsonl` (1,319 lines, titles) | up day, down-move, lone mover, peer, sympathy, news drop, gap-down short, sector weak | 45 titles matched and read; nearest in Part 2. All are rule setups; 0 profile the catalogue's down-movers |
| `research/` folder names + NOTES / REPORT headlines | upshort, upday, movehunt, short, gapnews, earnings, sector | the folders in Part 2 |
| `research/bdi/moves/` | precursors | `precursors.py`: one-day quintile lifts by side, hindsight labels, never split by day type or aggregated |

## Part 2 — Dedup table (what each prior study answered, what it left open)

| # | Prior work (file) | What it did | Numbers | Covers which part of KH-06 | Not covered |
|---|---|---|---|---|---|
| 1 | `research/bdi/upshort_1222/NOTES.md`. Live 10-06..12-21 + 2-year screen, 18 configs | Live shorts by day type; 4 short ideas (lagging SPY + lost VWAP, failed prior-day high, news-drop drift, late laggard) | Live arena shorts on up days −0.471R (4,647 trades, 15 up sessions, w/o best day −0.543, day t −3.51). 2-year screen: random short on up days −0.263R (1R target) / −0.193R (0.5R target). 0 of 18 pass; only the news-drop proxy beats random (+0.03 to +0.08R). Gap-down names are the worst up-day shorts (−0.62R, 2,398 trades). The prize exists: names ending the day 3%+ weaker than SPY paid shorts +0.30R (347 trades, known only afterwards) | Trade form (C): yes. Factor profile of Live short TRADES: yes | Population is trades a rule took, not the day's 25 down-movers. No recall. Sector and earnings "not measured" (its own words) |
| 2 | `research/bdi/upshort_1222r2/NOTES.md`. 2-year screen, 20 configs | Sector map built; weaker-than-sector shorts; news-drop rework | 0 of 20. Sector laggard −0.068R (9,985 trades, w/o best day −0.073, w/o top 2 −0.078, day t −3.22); on up days −0.253R, excess over random +0.032 (t 1.48). Sector-relative news drop −0.029R (1,231 trades, day t −1.17, excess +0.052, t 2.52) | Sector-relative weakness as a short TRIGGER: yes | Sector weakness as a fact about the down-movers (how many had it, vs matched names): no |
| 3 | `research/bdi/upshort_1222r3/NOTES.md`. 2-year screen, 26 configs | Short + long sector fund or SPY | 0 of 26, all really bad; hedge costs 0.034-0.06R, 0.7-2.0x the edge | Hedged trade form: closed. Rule 26 (hedge): not reopened | — |
| 4 | Explorer B1 `research/explorer/2026-12-23-B-upday-short-edge/NOTES.md`. 2-year screen 479 sessions (138 up) + Live | Why 6 of 200 pool shorts made money on up days; 12 new shorts | The 6 = a few market-reversal mornings (2025-04-07 is the best day of five). 116 single-factor cuts all negative. Picking shorts by past up-day profit: −0.256R on VALID up days (day t −6.4). 0 of 12 new shorts pass. Live shorts opened in an up market −0.233R (5,229 trades, 34 sessions, day t −1.66) | Trade form and factor cuts of SETUP trades: yes | Same gap as row 1: setups, not movers |
| 5 | Explorer B13 `research/explorer/2026-12-26-B-tradable-shorts/NOTES.md` | 111 pool shorts on shortable names, older years | −0.128R after costs 2021-2024; 2 of 111 pass a health check where luck gives about 10 | "A short rule picked on recent years" is closed | — |
| 6 | `research/movehunt_1127/REPORT.md`, `research/gapnews_1127/REPORT.md`. 2-year history, frozen 09:50 score | Who moves (side-free); 13 direction rules + 5 setups on the top-50 list | 23% of the day's top movers in 50 names vs 4.7% random (day t 22.8); direction 48.3-50.8%, all t below 1.5, including strength vs a sector fund, gap side, VWAP side | WHO side-free: yes. WHICH WAY inside the list: yes (none) | Recall of the DOWN list by side; catalyst facts (headline, earnings, peers) were not among the 13 rules; no day-state split; no 10:30 |
| 7 | `research/movehunt_1209/REPORT.md` (+ `short-etb/`, `earn-catalyst/`, `sector-index/`). 314 configs | 20 setups on catching top-25 movers | 0 survivors. Earnings day about 12x for making the top 25 (side-free); direction clues 1.2 : 1. Earnings gap-down break short: refuted, 42-71% of rows under the short-sale restriction. Lone mover in a quiet sector short (SX4): +0.008R FIT, refuted; one variant tracked forward | Earnings as a who-moves fact: yes, side-free. Short setups on movers: closed | The down list by day state; peer earnings; headline; matched controls |
| 8 | KH-04 `research/kestrel/runs/2026-12-30-KH-repeat-movers/NOTES.md`. Bar study, 421 sessions | 09:50 nine-fact ranker, recall@50; repeat flags; trade form | Repeat rate 6.52% vs 3.98% (141 holdout sessions, day t 11.6); flags add −0.19 points; direction none (−0.0019 ATR, day t −0.57); −0.11 to −0.17R LR8-strict. 85.3% of holdout short rows survive borrow and the restriction | The side-free baseline and all the tooling | Nothing by side of the list or by day state |
| 9 | KH-05 `research/kestrel/runs/2026-12-30-KH-afternoon-movers/NOTES.md` | 12:00 ranker | +6.67 points recall@50 over the 09:50 facts (141 holdout sessions, w/o best day +6.36, w/o top 2 +6.19, best-day share 5%, day t 11.2); which way FAIL; trade FAIL. 20% of afternoon movers are funds; on 8 of 141 sessions half or more are index-fund clones | Template; the fund-clone warning | 09:50 / 10:30 down list |
| 10 | KH-02 `research/kestrel/runs/2026-12-28-KH-midsession-news/NOTES.md` | Mid-session headlines | Carry FAIL (−0.079R / −0.085R). Early news: 30.9% of movers vs 24.9% of other names had an item before the first window (day t 5.8, side-free, timing unchecked). Stamps are a half-hourly sweep, back-filled before 2026-10-18 | News feed quality and its traps | Headline before 09:50 / 10:30 on the DOWN list; KH-10 owns the general "in-play tag" question |
| 11 | `research/earnings_cal_1222/NOTES.md` | Earnings calendar 2026-04-29..12-22; earnings vs other news drops | 7,750 events, 2,924 symbols, 82.5% of Nasdaq dates found within 3 days. Earnings drops no better than other drops for the next-day short (−0.03 to −0.13R difference, all intervals span 0) | Data source; next-day drift after an earnings drop: closed | Same-day reaction and peers |
| 12 | `research/upday_1127`, `research/upday_1218`, `research/lateqshort_1120/REVIEW.md`, `research/primshorts_1126/REPORT.md`, `research/shortcost_1127/REPORT.md` | Up-day longs; one late short's hot streak; Primary shorts at live costs; cost zones | 0 of 16 and 0 of 3,358; late-short gain = the index drop it rode (left over +0.001R); every Primary short worse by about 0.035R at live costs; shorts with stops under 50 bp −0.34R | Context: short profit is mostly tide; tight stops are costly | Not about the down-movers |
| 13 | Backlog (status parked / failed / idea): `bdi-1222-upshort-h3-news-drift-short`, `bdi-1222r2-...`, `bdi-1222r3-...`, `bdi-1222-nngf-nonews-gapup-fade-short` (failed), `mh-1209-sx4`, `mh-1209-sx1`, `mh-1029-earnings-sympathy` (rework), `mh-1121-peer-cluster-laggard`, `bdi-1210-secgap-reject-short`, `cwt-a-a7-badnews-gapdown-bounce-short`, `ex30-PR2-decoupled-quiet-breakdown-short`, `scout-1226-peerspill2` (idea) | Single rule setups | None passed | Triggers are closed | None counts the down-movers a fact flags |

**Overlap by part.**
- Trade form, shorting on up days: about 85% known, all negative. KH-06 shows one form only (lane C).
- Factor profile of short TRADES on up days: known (rows 1, 4). Profile of the catalogue's DOWN-MOVERS: about
  15% (earnings 12x and early news 30.9% vs 24.9%, both side-free; the news-drop proxy).
- WHO, side-free at 09:50: known. WHO on the down list, by day state: 0%. At 10:30: 0%.
- WHICH WAY inside a mover list from price facts: about 70% known (none). From catalyst facts: unknown.
- **Total about 35%. Verdict: PROCEED.** The dispatcher's pre-read holds: the up-day studies tested short setups
  on a 1,156-name screen; none profiled the top-25 down-movers or measured recall.

## Part 3 — Size of the question

Stored Live catalogue, down side, sessions to 2026-12-23, up day = SPY 09:50 to close above +0.3%
(`research/bdi/upshort_1222/live_daytypes.csv`, 54 sessions 10-06..12-21: 15 up, 23 flat, 16 down). Decision-time
counts only:

| set | sessions | up sessions | down rows on up days | decided before 09:50 | 09:50-10:25 | 10:30-11:55 | 12:00 or later | caught by a setup |
|---|---|---|---|---|---|---|---|---|
| tradable | 23 | 6 | 136 | 89 (65%) | 21 | 17 | 9 | 11 |
| all | 22 | 5 | 125 | 84 (67%) | 14 | 17 | 10 | 8 |
| lite-1m | 14 (2 without a day type) | 3 | 75 | 49 (65%) | 10 | 8 | 8 | 6 |

- Two thirds of an up day's big down-moves start in the first 20 minutes, where the system never enters. Only
  about 4 to 6 of 25 are still to be decided at 10:30.
- So the target is the **down side of a 09:50-anchored list and of a 10:30-anchored list** (best 90-minute move
  per name from decision points at or after the anchor; `cat_raw(m_start, m_end, cap, ...)` in `build_kh05.py`
  already takes the window as a parameter). "How much of the whole-day move is gone by 09:50 / 10:30" is itself
  an anatomy number for lane B.
- Sessions available (estimates until the builder counts them): 421 scorable (280 DEV 2025-04-07..2026-05-21,
  141 HOLDOUT to 2026-12-23), about 29% up, so about 120 up sessions and about 40 in the holdout. News era
  (from 2026-04-29): about 165 sessions, about 48 up. Live-ingested news (from 2026-10-18): about 46 sessions,
  about 13 up. The news leg is thin; the earnings, sector and price legs are not.
- Sessions from 2026-12-28 are reserved for forward re-scores (KH-11, KH-14, KH-17, KH-21, KH-22, KQ-17, KM-09).
  All KH-06 windows end 2026-12-23.

## Part 4 — The sharpened question and three lanes

**Decision times 09:50 and 10:30 ET. Facts use bars to the 09:49 / 10:29 close and prior sessions. Any entry is the
open of the 09:51 / 10:31 bar or later.**

**Two kinds of "up day", never mixed in one table:**
- **Ex-post (description only):** SPY 09:50 to close above +0.3% (the upshort_1222 definition). Used to describe
  which down-moves happen on such days. Never a condition of a list or a trade.
- **Known at the decision (measurement only):** SPY 09:30-09:49 return, SPY against its open and its
  opening-range high at 09:50 / 10:30, share of names above their open. Results are reported by these states
  as named splits. No on/off switch is proposed (rule 26); whether any of them forecasts the close is KQ-14's
  question and stays open.

### Lane A — WHO: does a list made at 09:50 / 10:30 hold the day's down-movers?
- Target D25: the 25 down-side names of the anchored list, ATR units primary, % as the stale-ATR check.
- Rankers, walk-forward logistic in the KH-04 form (no learner search; that is KH-21):
  1. random; 2. the frozen side-free KH-04 nine-fact score (baseline: it should hold about half its movers on
  each side); 3. a down ranker = the same facts plus signed and catalyst facts (gap sign and size, move from the
  open, weakness against SPY and against the mapped sector fund, sector fund's own move, prior-day return and
  volume, 5-day run-up, earnings window, restriction state).
- **Primary cell:** recall of D25 in a 50-name list, ranker 3 minus ranker 2, per session, day-clustered t, all
  sessions. Then the same on the named decision-time states and, as description, on ex-post up / flat / down days.
- Also report precision vs base rate, and the count per session that are common stocks. On an up day inverse and
  bear funds (SQQQ, SOXS, volatility funds) fall mechanically and will fill the down list: report with and
  without fund clones. KH-24 (the list rebuilt without index clones) keeps its own question.
- Fences: no 12:00 leg (KH-05), no repeat flags as a new test (KH-04), KM-08's next-60-minute target stays with
  lane M, I5 (relative strength as a trigger) is the Indicator Explorer's.
- Mechanism: on a rising tape the names that fall are falling for their own reasons (a report, a headline, a
  sector rotation, a dilution), and such reasons leave marks before 09:50. Falsified if ranker 3 adds nothing
  over ranker 2 on up-state sessions.

### Lane B — ANATOMY: what did the down-movers have that matched names did not?
- For each D25 name, matched same-session controls of equal opening range, ATR % and liquidity that did not make
  the list (KH-04 / KH-05 matching bins). Per fact: share among down-movers, share among controls, ratio, per
  session, with n, sessions, w/o best day, w/o top 2 days, best-day share and day-clustered t.
- Facts: earnings since the prior close (before-market / after-market from the calendar); a same-sector peer
  reported and gapped down (sympathy); a company headline stamped before the decision (news era only, live-ingested
  sessions shown apart); gap sign and size; prior-day heavy-volume drop; prior 5-day run-up; sector fund down at
  the decision while SPY is up; weaker than its sector by the decision; under its opening-range low at 10:30;
  class (common stock, fund, leveraged / inverse); restricted or not easy to borrow at the decision.
- Two comparisons: down-movers vs matched controls (what marks them), and down-movers on up days vs down-movers
  on down days (ex-post, description: are they a different animal, e.g. more earnings, fewer index clones).
- Timing table: share of the whole-day down-move already made by 09:50 and by 10:30; share with at least 1 ATR
  left after each anchor.
- Fences: the headline fact is reported as a share on the down list only. KH-10's question (does a pre-09:50
  headline add to gap, range and volume for the side-free 50) is not answered here. The share of the move after
  the restriction trips is KH-16's. Counting move-rich days is KH-08's.
- Budget: every fact is a counted statistic row; set the multiple-testing bar from the row count in the PREREG
  (KH-03 lesson: count rows, not kinds of cut).

### Lane C — CAPTURE: what would shorting the flagged names have made?
- One pre-registered form, no grid: short the top N of lane A's frozen down ranker at the 09:51 and at the 10:31
  open, KH-04's trade form (`add_outcomes` / `add_costs_trades12` with the window moved; no new simulator), LR8,
  LR8-strict and the measured at-the-quote haircut. Easy-to-borrow common stocks only; restricted names out.
- Against a same-session random short in matched names (the −0.19R to −0.32R up-day hole from the 2-year screen
  is the reference) and against the side-free list shorted the same way.
- Capture count beside the R: of D25, how many were on the list, shortable, and had at least 1R left at the entry.
- Reported on all sessions and by decision-time state; ex-post up days as description only.
- Honest prior: negative after costs (rows 1-5 of Part 2). The value is the capture count and the size of the
  selection edge over a random short, not a setup. At most about 4 configurations.

### Do NOT repeat
- The up-day short triggers: lagging SPY + lost VWAP, failed prior-day high, news-drop drift and its reworks,
  late laggard, sector laggard, the hedge pair, the four B1 ideas, pool-short selection by past up-day profit.
- Short setups on movers: earnings gap-down break, lone mover in a quiet sector, sector surge / catch-up,
  bad-news gap-down bounce, no-news gap-up fade.
- The 13 price-fact direction rules on the top-50 list; sector fund leadership (B4); spike-reversal mornings (B11).
- Any day-type switch, gate on a proven setup, hedge, or exit change on gap-down short fades (rule 26, STOP2).

## Part 5 — Data that exists

| what | where | note |
|---|---|---|
| 1-minute and daily bars | public release assets `bars2y-2025-03` .. `bars2y-2026-10` (2-year history bars, to 2026-10-05) and `bars-2026-10` .. `bars-2026-12` (Live session bars, from 2026-10-06) | label every number by tier |
| Builders to import | `research/kestrel/runs/2026-12-30-KH-afternoon-movers/code/build_kh05.py` (`cat_raw`, `add_costs_trades12`, `list_frame`), `research/kestrel/runs/2026-12-30-KH-repeat-movers/code/build_kh04.py` (sessions, daily facts, beta, universe, `add_outcomes`, `add_earnings`, nine facts, `ssr`, `etb`, `kind`, `lev_inv`), `research/kestrel/runs/2026-12-28-KH-crypto-equity-lead/code/build_kh03.py` (asset listing, download, LR8 helpers) | re-run recipe in KH-05 `BUILD.md` section 1, about 17 minutes |
| Scratch | `/home/user/kh06-scratch` | **the KH-04 / KH-05 scratch folders no longer exist: the reduce must be re-run.** KH-05 used 2.9 GB + 0.5 GB venv; limit here 4 GB, so delete raw packs after reducing |
| Stored Live catalogue | `research/bdi/moves/moves.csv` (41 sessions 2026-10-29..12-30, 25 per side; sets tradable / all / lite-1m) | names-only overlap check; rows after 12-23 reserved |
| Live day types | `research/bdi/upshort_1222/live_daytypes.csv` (10-06..12-21) | the builder should recompute SPY 09:50 to close for all sessions from the SPY minute grid |
| Sector map | `research/bdi/upshort_1222r2/sector_map.csv` (1,156 names, 1,072 mapped to 17 funds, fit 2023-10-02..2024-09-30, before every scored session) | names outside the 1,156 are unmapped: report coverage of the KH universe (about 1,000-1,100 names a session) first |
| Peer map | `research/movehunt_1209/sector-index/peermap.csv` (peer fund, correlation, beta) | check its fit window before use |
| Earnings | `research/earnings_cal_1222/earnings_calendar.csv` (7,750 events, timing BMO / AMC / INTRADAY, 2026-04-29..12-22) | empty before 2026-05-13; an INTRADAY event may come after the decision: use the event time, not the date |
| News | Alpaca news (GET, from 2026-04-29); puller `research/kestrel/runs/2026-12-28-KH-midsession-news/code/build_news.py` (133,634 items, 239 dates, about 22 minutes, outside market hours only); daily counts `research/earnings_cal_1222/news_daily.csv.gz`; first-seen log `research/steady_1201/newslog/data/` (21 files from 2026-12-01) | stamps before 2026-10-18 were back-filled |
| Costs | `mcf.costs` LR8 (`cost_r_lr8`); KH-04 / KH-05 strict and at-the-quote haircuts | costs in on every R |

## Part 6 — Known traps (KNOWLEDGE.md and prior skeptics)

1. **Locked block 2024-11-01..2025-02-28:** assert in code that no bar, news or daily row from it is read (the
   packs start 2025-03, the sector map's fit ends 2024-09-30).
2. **Survivorship:** the 2-year history tier holds only 1-8 now-inactive names a session; names that collapse and
   delist are exactly big down-movers, so that tier likely UNDERSTATES down-move rates. Report by tier; the Live
   session tier is the true universe.
3. **Tier seam 2026-10-06:** price basis differs across the seam (BITO, QID, RWM, SNDK open 50%+ away); keep the
   registered price-break hold (15 sessions). BITO also breaks at 2026-02-02 and 11-18.
4. **`hist_gap` rows** (names in the packs only on some days): 1.2-1.4% of rows, keep and flag as KH-04 did.
5. **Short-sale restriction and borrow:** a name 10% under its prior close cannot be market-shorted that day and
   the next. Big down-movers are the names that trip it (42-71% of the best earnings shorts; 11.4% of
   morning-down names). Lane C drops them; lanes A and B flag them. Easy-to-borrow status is today's list
   applied backward unless dated.
6. **Half days and short packs:** 2025-07-03, 11-28, 12-24, 2026-11-27, 12-24; packs cut at 2026-12-02 (12:02 ET)
   and 12-15 (10:43 ET). A SPY bar count alone misses a half day. 2025-11-28 reads "up" but was flat at 13:00.
7. **Inverse and leveraged funds** fall on up days by construction and are not class-known when new (UVIX, FNGU,
   NVDX). Show every lane A / B table with and without them.
8. **"Up day" leaks the future.** SPY 09:50 to close is known at 16:00. A down-mover on an up day is partly
   "a name with low beta that day". Keep the ex-post split as description and the decision-time split as the
   only one a list or trade may use.
9. **Up-day sample is small and lumpy:** 2025-04-07 and 2026-04-02 carried earlier "up-day short" results (spike
   then reversal, still labelled up from 09:50). Show results without the best day and without the top 2 days,
   and the 2025-04-02..04-11 stretch as a named split.
10. **News feed:** half-hourly sweep stamps, back-filled before 2026-10-18; "has a headline" before that date may
    not have been visible at the stamp. Earnings calendar finds 82.5% of dates.
11. **Stale ATR:** a wide opening range in ATR units partly reflects an old 14-day unit (in % labels the lift
    fell to 0.95x in OV-06). Keep the % label beside the ATR label.
12. **Minute-built dollar volume is 0.79 of the daily figure:** a $95M floor on it acts like about $120M; the
    rebuilt catalogue overlapped the stored one at 57.7% (KH-03) and 85.4% for afternoon rows (KH-05). State it.
13. **Day-clustered t only;** a per-row t is 2.2-2.4x too big inside shorts alone (KQ-02). One script scores
    the holdout, once.
