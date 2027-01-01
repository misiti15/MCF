Educational only — not financial advice

# KH-10 DISPATCH — news before 09:50 as a "who is in play" tag (dispatcher / dedup, run 2026-12-31-20 KH)

Research only. Nothing scored, **0 configurations tried**, 0 Alpaca requests, 0 MarcoFlow requests, 0 bar or news
downloads. Written 2027-01-01 (holiday, market closed). GitHub: 2 REST calls that list the asset NAMES of the
`bars-2026-12` release (no file opened). Row KH-10 was claimed and pushed in commit 24593eab. This stage commits
DISPATCH.md and PREREG.md only.

## Verdict in 8 lines

1. **PROCEED with KH-10. Not a duplicate: about 30% covered.** Not a rule-26 topic (Part 5).
2. Already known (the 30%): a live-ingested headline since the prior close sits on **41.6% of the day's 25
   down-movers and 41.0% of the 25 up-movers against 30.5% of matched controls** (+11.07 points, 44 sessions,
   w/o best day +10.51, w/o top 2 +9.94, best-day share 7%, day t 6.55, carry t 4.96); precision **3.4% against a
   2.12% base** on one side (KH-06 fact F3, bar study on Live session bars; matched on opening range, ATR % and
   liquidity only).
3. Also known: the recall of mid-session news is in the EARLY news (30.9% of movers vs 24.9% of other names had an
   item before the first window, day t 5.8, timing unchecked: KH-02); headline polarity gives no direction beyond
   the gap (NEWSDIR); a strong mark can add nothing at 50 names (own earnings: +7.80 points against controls,
   +0.00 points of recall@50: KH-06).
4. **Never done:** the headline added to the nine-fact 09:50 ranker (recall@50 / @25 / @100, and a re-order
   inside the list). KH-06's notes say so three times ("the lift over the price facts is KH-10's question and was
   not run").
5. **Never done:** the headline's precision inside equal gap x range x early-volume groups (KH-06 did not match
   on gap or on early volume), with a control-against-control placebo and a shifted-day placebo.
6. **Never done:** which headline times / kinds carry it, how many names it flags, what is left once results
   headlines are taken out, whether the flagged names are tradable.
7. Size warning: the tag is wide (about 308 of about 1,165 eligible names a session, 26%), so it is a weak
   re-weighting, not a short list. The honest prior is a gain of 0 to +1 point of recall@50.
8. Sample warning: only 43 fully live-ingested sessions exist before the reserved forward block (2026-10-20 ..
   2026-12-23). A clean "no lift" is a valid and useful result; a small true lift can only come out as PROMISING.

## Part 1 — What was searched

| place | search words | hits on the mechanism |
|---|---|---|
| `research/kestrel/REGISTRY.md` (336 lines, all rows) | headline, news, in play, in-play, catalyst, press release | KH-02, KH-06 (done); KH-10 itself; open neighbours KH-11, KH-12, KH-13, KH-19, KH-28, KH-29; prior P15, P16, P21, P42; Explorer rows E-B30, E-B40, E-B41 (theirs, not news-tag questions) |
| `research/kestrel/KNOWLEDGE.md` | news, headline, who-moves, recall@50 | lines 95, 100, 118-133, 148-161, 187-203, 402-412, 475, 489, 547, 558-572, 652 |
| `research/explorer/TOPICS.md` (181 lines) | same | B30 (day after a loud gap), B40 (scheduled macro numbers), B41 (stocks dragged by the index "without news of their own"): none reads a company headline as a feature; all THEIRS |
| `research/explorer/INDICATORS.md` (45 lines) | same | 0 hits |
| `research/backlog.jsonl` (1,320 lines, ids + titles) | headline, news, in play, catalyst, press release, pre-market | 31 titles matched and read; nearest in Part 2. All are rule setups or data notes; 0 measure a headline's lift over price facts for the mover list |
| `research/` folder names + NOTES / REPORT headlines | news, headline, gapnews, movehunt, earnings, steady, guild, scout, pmdir, overnight | `gapnews_1127`, `movehunt_1127`, `movehunt_1209`, `pmdir_1127`, `earnings_cal_1222`, `steady_1201/round3` + `newslog`, `guild/1111` (NEWSDIR, UNGAP), `guild/1112/newsmid`, `overnight_1207/OV-06`, `bdi/scout*` |

## Part 2 — Dedup table (nearest neighbours)

| # | Prior work (file) | What it did | Numbers | Covers which part of KH-10 | Not covered |
|---|---|---|---|---|---|
| 1 | **KH-06 fact F3** `research/kestrel/runs/2026-12-31-KH-down-moves-up-days/NOTES.md` §3, `HOLDOUT.md` l.108, `SKEPTIC_LEAK.md` §2, §4. Bar study, Live session bars, 44 live-ingested sessions 2026-10-19..12-23 | Share of the 25 down-movers (and 25 up-movers) with a headline in [prior close, 09:50) against matched controls (opening-range quintile, ATR % tercile, liquidity tercile) | 41.6% of down-movers, 41.0% of up-movers, 30.5% of controls; +11.07 points (n 13,570 headline name-sessions, 44 sessions, w/o best day +10.51, w/o top 2 +9.94, best-day share 7%, day t 6.55 / carry 4.96); precision 3.37% down / 3.32% up vs base 2.12%; with stamps before the 09:30 batch only 3.44%; back-filled sessions shown apart (+7.41, 97 sessions, not a substitute) | The raw anatomy row: a headline marks movers, side-free. **Already seen on all 44 sessions** | Lift over the nine price facts (recall); matching on gap and early volume; placebo for "newsy name"; kinds / times; usability. Explicitly fenced off as KH-10 |
| 2 | **KH-02** `research/kestrel/runs/2026-12-28-KH-midsession-news/NOTES.md`, `ANALYST_B.md` §2, `SKEPTIC_LEAK.md` §2-3. Bar study, 422 configurations | Headlines stamped 09:50-15:00: carry against equal-size no-news moves; advance flagging of movers | Carry FAIL: −0.0003 ATR (DEV, 1,842 events, 93 sessions, day t −0.08), +0.0017 ATR (holdout, 1,032 events, 53 sessions, t +0.36); −0.079R / −0.085R after costs. Early news: 30.9% of movers vs 24.9% of other names had an item before the first window (day t 5.8; descriptive). Stamps: half-hourly sweep, 99.2% on the grid; every stamp before 2026-10-18 21:00 ET back-filled; 19-73 s stamp-to-seen lag on 9 pre-market items | Mid-session news: closed. The feed's traps and the pull code | Anything before 09:50 as a tag; any ranker |
| 3 | **P15 / OV-06** `research/overnight_1207/OV-06/NOTES.md`; **movehunt_1209** `research/movehunt_1209/REPORT.md` (314 configurations); **movehunt_1127** / **gapnews_1127** (P16) | Which 09:50 price / volume features flag the 90-minute top movers; direction rules on the list | OV-06: top-decile lifts vs a 5.2% base, range / ATR 4.1x, RVOL 3.0x, earnings flag 3.54x (18.3%, day t 3.41, 4% of movers caught). movehunt_1209: earnings day about 12x, wide 09:30-09:50 range about 4x; 0 of 20 setups survive. gapnews_1127: direction 48.3-50.8%, no headlines used | The price baseline (who, side-free) and earnings as a size flag | No headline read at all; no "over the price facts" test for any catalyst except earnings (KH-06: +0.00 at 50 names) |
| 4 | **Guild NEWSDIR** `research/guild/1111/NOTES.md` l.7; backlog `guild-1111-newsdir-headline-polarity` (parked); UNGAP `guild-1111-ungap-unexplained-gap-fade` (parked) | Headline polarity 16:00 prior -> 09:45 as 09:50-15:55 DIRECTION; fading gaps with no news | NEWSDIR +0.032 ATR, day t 1.18 vs gap-sign baseline +0.028 (1 configuration): direction already in the gap. UNGAP wrong sign, +0.039 ATR (t 1.49) | Direction from pre-open headlines: closed | Who moves (size, side-free); lift over range and volume |
| 5 | **Steady round 3 B** `research/steady_1201/round3/REPORT.md`, `PREREG.md` (B09, B12) | Traded 07:00-11:00 news reactions on about 80 names, 180-minute hold | FIT: B12 pre-market news +0.077, t 1.03; B09 any 07:00-11:00 news +0.038, t 0.54; no pass after costs; news history starts 2026-04-29 | A news-timed TRADE on a small universe: closed | A universe-wide tag; no trade is asked here |
| 6 | Backlog `scout-1205-premkt-rvol-inplay-950` (idea, 0 configurations) | Rank stocks in play by PRE-MARKET relative volume, trade the 09:30-09:50 range break | not run; needs pre-market bars | A different pre-open attention proxy (volume, not headlines) and a setup | Not a headline; not measured |
| 7 | Backlog `ov06-1208-0950-size-flags-watchlist` (idea, 0 configurations) | OV-06 size flags (earnings react day, range / ATR, RVOL) as a watchlist label on existing setups' Live R | not run | Uses the same price facts as a label | No headline |
| 8 | Backlog `news-catalyst`, `orb-news-guard`, `bdi-1008-material-news-filter`, `sw-w5-news-history`, `xa-1105-swing-sentiment-overlay`, `bdi-1222-nngf-nonews-gapup-fade-short` (parked), `cwt-a-a7/a8/a9` (parked) | Ideas or single rule setups with a news condition | None passed; most never run | — | None measures the tag |
| 9 | Open neighbours (NOT taken): KH-11 (mid-session headline, next 90 minutes, forward), KH-12 (old press release), KH-13 (first-seen clock), KH-19 (yesterday's list as a pre-open watchlist), KH-28 (capture on gate-passing names), **KH-29 (earnings names inside the top 50, list lengths 5-15)** | — | — | — | Fences in Part 4 |

**Overlap by part.**
- Raw "do movers have a headline more often": about 90% known (row 1). KH-10 re-reads it only as a levels row.
- Added recall over the price ranker: 0%.
- Precision inside equal gap x range x volume groups, with placebos: about 15% (row 1 matched on range only).
- Kinds / times / count / usability: about 10% (KH-06's leak skeptic: the mark is not carried by the 09:30 batch;
  earnings precision 20-22%).
- **Total about 30%. Verdict: PROCEED** (less than half covered; the covered part is the input, not the answer).

## Part 3 — Size of the question and the data that exists

- Live-ingested good sessions with Live session bars (KH-06 `build/sessions.csv`): **44** from 2026-10-19 to
  2026-12-23 (excluded: 2026-11-27 half-day, 2026-12-02 and 2026-12-15 short packs, 2026-12-24 half-day).
- The 2026-10-19 session's window starts Friday 2026-10-16 16:00, before the back-fill cut (2026-10-18 21:00 ET):
  its weekend stamps were never observable live. **It is dropped: 43 sessions, 2026-10-20 .. 2026-12-23.**
- Packs `1min-2026-12-28` .. `1min-2026-12-31` exist in the release (4 full-size files). They are **not opened**:
  sessions from 2026-12-28 are the forward block of KH-11, KH-14, KH-17, KH-21, KH-22, KQ-17, KM-09, KM-11 and
  KM-17, and KH-17 / KH-21 gate on the very recall@50 of the nine-fact ranker that KH-10 would print on them.
  Four more sessions would not change what KH-10 can detect (24 -> 28 holdout sessions: about +8% on the t statistic).
- Headline name-sessions: 13,570 on the 44 sessions (about 308 a session; eligible names median 1,163).
- Target size: 25 up + 25 down a session, about 45-50 distinct names, base rate about 4%.
- Baseline already fitted and frozen before any live-ingested session: KH-04 `frozen/ranker_coefs.json`, block
  `holdout.main.B` (nine facts, fitted on 280 sessions 2025-04-07..2026-05-21, 2-year history bars).
- News pull: scratch of earlier runs is gone; the builder re-pulls 2026-10-01..2026-12-24 with KH-02's
  `build_news.py` (GET only, about 1,000-1,200 requests, at most 130 a minute, counted).
- No stored per-name quote sample is in git (only summary tables), so the spread-gate row needs a paced sample
  by the costs skeptic or is reported "not done".

## Part 4 — Sharpened question, three lanes, fences

**Decision 09:50:00 ET. Features: bars that start at or before 09:49, prior sessions, and news items stamped in
[prior session close, 09:50). Direction is not asked. No trade is built.**

- **Lane A (added recall):** recall@50 (and @25 / @100) of "nine-fact score + headline" minus the nine-fact score
  alone, and a no-parameter re-order inside the top 100.
- **Lane B (matched precision):** P(mover | headline) minus P(mover | matched no-headline names of equal gap,
  opening range, early volume and baseline score), with control-against-control and shifted-day placebos.
- **Lane C (anatomy and usability):** what is left without results headlines; by stamp time, item count, kind;
  names flagged a session; overlap with the earnings mark; names the headline swaps into the list; spread gate.

Fences: KH-29 (precision of earnings names at list lengths 5-15 inside the top 50) is not redone; KH-11 / KH-12
(mid-session headlines) not touched; KH-13 (first-seen clock) not built; KH-19 (yesterday's list) and KH-04's
repeat flags not re-tested; no learner search (KH-21); no direction (P16, NEWSDIR); no trade form; sessions from
2026-12-28 not opened; locked block 2024-11-01..2025-02-28 never read.

## Part 5 — Rule-26 check and conflicts

- Not a guardrail topic: a measurement of WHO moves; no book choice, day-type switch, hedge, sizing tilt, trade
  cap, CWT variant, execution tune, -FD copy, stacked copy, gate on a proven setup, latency / streaming /
  limit-entry project, cross-setup cap, per-setup filter or earlier exit. No Guild / Reddit / Top-5 B work.
- A result may NOT be used as a filter or gate on existing setups (rule 26: live per-setup filters from short
  samples; gates on proven setups). A PASS proposes only a who-moves feature for Move Hunt / Kestrel-M, through
  the backlog, with a forward re-score as its required next step.
- Protected list: nothing touched. Conflict check (owner 2026-11-19): none found. Owner note on `sw-w5-news-history`
  ("data only, no news rules yet") is respected: KH-10 builds no rule.
- Source labels: every number will be a **bar study on Live session bars** with live-ingested Alpaca news stamps
  (baseline weights fitted on **2-year history bars**); not Live trades, not a 2-year backtest, no R.
