Educational only — not financial advice

# KH-02 SKEPTIC — look-ahead and timestamps

Separate adversarial pass, 2026-12-28 03:35-04:40 ET. Nothing committed. RESEARCH ONLY: no order, config, setup or
rule touched. Sources: bar study on **2-year history bars** (DEV 2026-05-14..09-30, 93 sessions) and on **Live session
bars** (HOLDOUT 2026-10-06..12-23, 53 sessions); headlines from the Alpaca news API (fiscal.ai items). Not Live trades.
Costed numbers are the builder's columns (engine "KH-02 bar-return event study with costs", LR8-strict 6.5 bp = 0.084R
mean on DEV P0 events, 6.6 bp = 0.084R on HOLDOUT; 1R = 0.25 x ATR14); I wrote no trade simulator.

**In plain words.**
1. The arithmetic is right. I rebuilt every DEV event, its move and its matched controls with my own code from the bars
   and the news table: all 5,432 events and every number agree to 16 decimals. The primary result (no lift) is confirmed
   on DEV and, exactly as frozen, on the HOLDOUT.
2. No look-ahead found in any feature, class, ATR, universe floor or control match that changes the result. Three small
   leaks exist (earnings filter, control entry up to 4 minutes late, session filter); removing each leaves the excess at
   zero.
3. The stamp is NOT when the market learned the news. Two new facts: (a) every headline stamped before 2026-10-18
   21:00 ET, which is all of DEV, was loaded into Alpaca in one block on 2026-11-13, so its stamps were never seen live;
   (b) at least 44% of the press-release-linked events are provably 30 minutes or more old at the stamp and 29% four
   hours or more, and the extra trading in headline names happens at the open, not at the stamp.
4. The analysts' own "stale stamp" evidence ("94% of the move was made before the stamp") is wrong as evidence: no-news
   controls show the same 94%. It is how the window is built (35 of its ~37 minutes lie before the stamp).
5. So the verdict "a headline adds nothing to an equal move" stands for THIS FEED AS STAMPED. It does not test the idea
   "new information is absorbed slowly", because the feed does not tell us when the information arrived.
6. One post-hoc lead, opposite to what staleness would suggest: press-release-linked events that are provably old
   carried on more than their controls on DEV (+0.034 ATR, day t +2.91), but after costs the trade is flat (+0.008R).

Code: `code/skeptic_leak.py` (stages `p0`, `rebuild`, `path`), `code/skeptic_leak_poll.py` (GET-only availability
poller). Scratch output: `/home/user/kh02-scratch/skeptic_leak/` (`p0_recompute.json`, `own_events_dev.parquet`,
`own_pool_dev.parquet`, `path_dev.parquet`, `news_seq.parquet`, `poll.jsonl`). One-off checks were run inline from
those tables and are described where used.

Holdout hygiene: I opened `events_holdout.parquet` and `controls_holdout.parquet` only to recompute P0 and D16 exactly as
frozen, plus the decision-time columns `created_at, m_s, news_id, absX, is_earn, n_ctrl_P` for a clock check and for
COUNTS by ingestion era. No holdout outcome was cut by era or by anything else. The independent rebuild, the activity
profiles and every new cell below are DEV only.

## 1. Claims, numbered

| # | claim (who) | verdict | my number |
|---|---|---|---|
| 1 | DEV P0 excess -0.0003 ATR, day t -0.08, n 1,842, 93 sessions (A, B, C) | **CONFIRMED** | own rebuild from bars + news: n 1,842, 93 sessions, day-mean -0.0003, avg +0.0003, w/o best day -0.0011, w/o top 2 days -0.0023, best-day share 425% (total near zero), day t -0.08 |
| 2 | Builder tables are right (BUILD checks: 4 rows recomputed) | **CONFIRMED, more widely** | own event finder: 5,432 of 5,432 DEV events, none missing or extra; X, D, 60-minute carry: largest difference 0; control means: 1e-16; control counts equal on every event. 106 events of 2026-07-15 recomputed from the re-downloaded raw 1-minute pack: 1e-16 |
| 3 | HOLDOUT P0 +0.0017 ATR, day t +0.36, n 1,032, 53 sessions; T1 -0.085R; raw minus LR8-strict -5.7 bp; D16 +0.0079, t +1.76 (holdout scorer) | **CONFIRMED** | identical: excess n 1,032, 53 sessions, day-mean +0.0017, avg -0.0011, w/o best -0.0030, w/o top 2 -0.0044, best-day share n/a, t +0.36. Raw carry +0.9 bp before cost, -5.7 bp after LR8-strict (t -2.37, w/o best -7.6, w/o top 2 -8.3). T1 after costs -0.085R (avg -0.095, w/o best -0.104, w/o top 2 -0.112, t -3.51), before costs +0.006R. D16 n 1,104, +0.0079, w/o best +0.0044, w/o top 2 +0.0033, best-day share 26%, t +1.76 |
| 4 | DEV T1 on P0 -0.079R after costs (t -4.60), +0.014R before; raw minus LR8-strict -4.9 bp (t -3.04) (A, C) | **CONFIRMED** | -0.0786R (avg -0.0757, w/o best -0.0858, w/o top 2 -0.0903, t -4.60); gross +0.0137R (best-day share 60%); -4.88 bp (t -3.04) |
| 5 | "94% of the batch-window move was made before the stamp ... matches PREREG falsifier (b), stale stamps" (A, C, holdout scorer: "stamps arrive after over 90% of the move") | **REFUTED as evidence** | P0 events: median share before the stamp 0.939. Their matched no-news controls: 0.939. All no-news names with a move >= 0.10 ATR at the same windows (220,507 rows): 0.949. Busiest 5-minute bar more than 30 minutes before the stamp: events 87%, controls 85%. The figure is produced by the window, not by the news |
| 6 | Stamps are stale (PREREG falsifier b) | **CONFIRMED, on other evidence** | section 2 |
| 7 | "Re-pull returns the same ids and stamps (0% differ)" so stamps are reproducible (BUILD) | **CORRECTED** (scope) | true for 2026-12-01..12-24 only. Every item stamped before 2026-10-18 21:00 ET (98,960 of 133,634; all of DEV; 9 of 53 HOLDOUT sessions, 252 of 1,032 HOLDOUT P0 events) sits in one Alpaca id block inserted on 2026-11-13 between 16:02 and 16:31 ET. Those stamps were never observable live (section 3) |
| 8 | The 971 re-pull-only December items may have "appeared late" (BUILD, open) | **RESOLVED: logger coverage** | the stored logger fetched once a day at about 16:35 ET. 758 items are stamped after that day's fetch, 212 on days with no fetch, 1 is stamped 16:31:40, four minutes before a fetch. No sign of back-dated insertion in December |
| 9 | "Stored log fetched_at − created_at, smallest seen 2.4 minutes: m_d reachable" (PREREG 11.3) | **CORRECTED** | the log cannot bound mid-session availability: for items stamped 10:00-15:00 the smallest lag is 125 minutes (one fetch a day). The 2.3-minute figure is the 16:31 batch. Direct measurement today (9 items): first seen 19-73 s after the stamp, so stamp + 60 s is borderline, stamp + 75 s is safe (section 3) |
| 10 | Decision time is after the stamp (BUILD) | **CONFIRMED** | entry-bar start minus `created_at`: minimum 60 s, median 92 s, maximum 353 s (DEV, 5,432 events). No entry before 10:02 |
| 11 | No look-ahead in features (BUILD perturbation check) | **CONFIRMED, with 3 small leaks** | section 4 |
| 12 | Controls are news-free (BUILD: 0 with an item that day) | **CONFIRMED within this feed** | section 5 |
| 13 | "Controls defined by no item up to the decision: -0.0001 (t -0.03)" (A) | **CONFIRMED** | own code: n 1,849, 93 sessions, -0.0001, avg +0.0008, w/o best -0.0005, w/o top 2 -0.0017, t -0.03 |
| 14 | `updated_at` equals `created_at`; all items single-symbol (BUILD) | **CONFIRMED** | 133,634 of 133,634. Consequence: one story about several companies arrives as several separate items; 15.8% of DEV event URLs are tagged to more than one symbol |
| 15 | Verdict FAIL: "a headline adds nothing to an equal-size move" (holdout scorer) | **STANDS, with a narrower meaning** | section 6 |

## 2. Is `created_at` when the market learned the news? No.

**(a) Press-release numbers (no price data).** 1,809 of 5,411 DEV non-earnings events link to a wire with a running
release number (PR Newswire 782, moomoo 529, GlobeNewswire 418, Investegate 80; rank correlation of number and stamp
0.993-0.99998). An event is "provably old by T" when at least 5 releases with a HIGHER number from the same wire were
already stamped T earlier in this feed. This is a lower bound and uses only items stamped before the event.

| | events | provably >= 30 min old | >= 2 h | >= 4 h | not provably old |
|---|---|---|---|---|---|
| all wire-linked DEV events | 1,809 | 44% | 39% | 29% | 55% |
| 11:00 batch | 243 | 53% | | 13% | |
| 14:00 batch | 1,327 | 43% | | 35% | |

Whole feed, weekdays, 14:00 batch: provably >= 4 h old 47% (PR Newswire, n 2,601), 36% (moomoo, n 2,019), 19%
(GlobeNewswire, n 1,534). The 14:00 batch is a sweep of the day so far. Caveat: PR Newswire and GlobeNewswire may
number a release when it is filed, not when it goes out; moomoo post numbers do not have that problem and agree.
URL date earlier than the stamp date: 2.6% in the 14:00 batch, 31% in the 09:00 batch.

**(b) Trading activity around the stamp** (DEV, all 5,415 non-earnings first-headline events in the universe, NO
condition on the move; each minute's dollar turnover over the same minute's mean for no-news universe names, so the
time of day cancels; day-clustered t of the log ratio in brackets).

| minutes from the stamp | turnover, event / no-news | abs 1-minute return, event / no-news |
|---|---|---|
| -270..-210 | 1.09 (t 6.2) | 1.04 |
| -90..-60 | 1.13 (t 8.3) | 1.03 |
| -30..-15 | 1.11 (t 6.6) | 1.02 |
| -5..0 | 1.13 (t 4.3) | 1.03 |
| 0..+2 | 1.06 (t 3.0) | 1.05 |
| +2..+5 (entry bar onwards) | 1.14 (t 5.4) | 1.05 |
| +5..+15 | 1.08 | 1.04 |
| +30..+60 | 1.05 | 1.03 |

- First 20 minutes of the session 1.18; open to stamp 1.10; stamp to close 1.02. Nothing happens at the stamp: the
  names were busier all morning and are normal afterwards.
- Same comparison inside the event's own dollar-volume and ATR tercile (5,411 events, 93 sessions): turnover so far
  1.09 (t +7.9); absolute move from the prior close to the decision 1.08 (t +5.1); absolute move in the batch window
  1.02 (t +1.1); absolute move from the decision to the close 1.00 (t +0.25); 90-minute range 1.03 (t +3.2).
- By batch: the 14:00 batch (3,916 events) is flat at 1.03-1.12 before and after. The small batches 10:00-13:30 (652
  events) are different: overnight gap 1.49, first 20 minutes 1.49, open to stamp 1.37, and a turnover bump at +2..+5
  minutes (1.82, t 6.0, against about 1.4 before), with the absolute move from decision to close BELOW normal
  (0.77-0.91 by batch). These names were in play from the open; a late bump exists but nothing follows it.
- Read with (a): a headline in this feed is mostly a marker for "this name was already a little busier today", and the
  size of that marker is small (9% more turnover). Many items are not market news at all (campaign launches, awards,
  sponsor mentions; 3.2% of DEV event URLs are index pages, 8.9% of event URLs had already appeared on another item
  more than 10 minutes earlier, 5.1% more than a day earlier).

## 3. Was the stamp observable at the decision time?

- **Back-fill.** Alpaca news ids run about 1 million a day in the live sequence. All 98,960 pulled items stamped
  2026-04-28..2026-10-18 16:01 ET have ids 122,197,089..122,438,048, in stamp order, wedged between the live items
  122,197,088 (stamped 2026-11-13 16:02:12 ET) and 122,469,077 (16:31:27 ET). Live ingestion of this source starts at
  2026-10-18 21:01 ET. So DEV (100%) and HOLDOUT sessions 10-06..10-16 (9 sessions, 252 P0 events) use stamps written
  by the vendor and loaded later; HOLDOUT from 10-19 (44 sessions, 780 P0 events) is live-ingested. Whether the
  back-filled set equals what a live reader would have seen at each stamp cannot be checked. The batch-hour mix is
  similar in both eras (14:00 batch 15.6% vs 16.1% of all items); the back-fill has a few irregular stamps (seconds
  0..59 past the half-hour and up to minute 29) that the live era does not have.
- **Live era, order.** Among the 34,674 live-ingested items the id order matches the stamp order on 99.97%; 5 items
  were ingested 57 minutes to 18.5 hours after their stamp (e.g. the DoorDash / Instacart items of 2026-10-29).
- **Live era, lag, measured today.** `skeptic_leak_poll.py` polled the newest items every 15 seconds (4 GET a
  minute, 03:37-04:36 ET, outside market hours, about 240 requests, no error). 9 new items arrived in the 04:00 and
  04:30 batches; they were first seen 19-73 seconds after their `created_at` (median 30 s; two at 72-73 s). So a live
  reader gets an item within about 75 seconds. The study decides at the first bar starting >= 60 s after the stamp:
  for 24% of DEV P0 events that bar starts less than 75 s after the stamp, i.e. the entry may be up to one bar too
  early. D16 (+5 minutes) covers this and is also zero on DEV (+0.0005, t +0.11). Small sample, pre-market batches only.
- **PREREG INFRA wording.** "Item availability after the batch cannot be bounded" is true for the DEV block by the
  letter (back-filled). It does not change the outcome: DEV and HOLDOUT agree, the HOLDOUT is 83% live-ingested, and D16
  (+5 minutes) was run. I did not score the two holdout eras separately (that would be a new holdout cut).

## 4. Look-ahead in features, class, ATR, universe, matching

| item | finding |
|---|---|
| Reaction X, pre-stamp drift, fresh share, cost columns | use bars before the decision minute plus the entry bar's open. Own recomputation identical |
| Headline class | PREREG merges items up to 10 minutes after the first, which could reach past the decision. In the data: 0 of 5,432 DEV events have a merged item stamped after the decision. 66 events take their class from a later item of the same batch, all stamped before the decision |
| ATR14, prior close, dollar volume, beta, terciles | prior daily bars only (asserted for all 93 DEV sessions). The prior close matches the previous session's last 1-minute close within 0.5% on 96.9% of symbol-sessions, the session's own last close on 22% |
| Control entry | 6.6% of control rows enter 1-4 minutes after the event's decision minute, so their move is known late. With events and controls that have a bar AT the decision minute only: n 1,759, 93 sessions, -0.0009 ATR, avg -0.0003, w/o best -0.0012, w/o top 2 -0.0023, t -0.22 |
| Earnings filter | **small leak.** 1,026 of 7,750 calendar rows (13%) had the reaction session picked by that session's own volume. With the 7 earnings-flagged DEV events put back: n 1,849, +0.0003 ATR, avg +0.0008, w/o best -0.0005, w/o top 2 -0.0017, t +0.07 |
| Session filter NEWS-OK | uses the session's headlines up to 14:35 (4 DEV sessions dropped). Session-level, no effect on matching |
| Controls "no item until 16:00" | uses later news by design; the up-to-decision variant gives -0.0001 (t -0.03) |
| Universe | the 1,021-name list and the easy-to-borrow flag are as of December 2026: survivorship on DEV, not fixable here |
| Clock | DEV all in summer time. HOLDOUT stamp minute recomputed from `created_at`: 0 mismatches in 3,364 events, 34 sessions after the November change |

## 5. Is the control really news-free?

- Within this feed, yes: 0 items from the previous 16:00 to the session's 16:00 (builder check; my own matching picks
  the same controls on every event).
- 52% of P0 control rows had an item in the previous 3 calendar days. Using only controls with none: n 1,597, 93
  sessions, -0.0003 ATR, avg -0.0006, w/o best -0.0015, w/o top 2 -0.0024, best-day share n/a, t -0.07. Same answer.
- Earnings days are removed with the calendar above (built from this feed; a missed earnings date would leave an
  earnings mover among the controls; not measurable here).
- News outside this feed (other vendors are gone from the API) is unknowable. With controls picked for an equal move
  and headline names only 2-9% more active than no-news names, part of the control group is very likely "news the
  feed did not carry". That pulls the excess toward zero and cannot be repaired with this data.

## 6. Did a bad clock hide a real effect? (trying to break "no lift")

New DEV-only cells (post-hoc, none can be a finalist, none scored on the holdout). P0 size and horizon, event minus
matched control, ATR units.

| cell | n | sessions | day-mean | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| wire-linked events, all | 598 | 92 | +0.0151 | +0.0136 | +0.0121 | +0.0106 | 13% | +1.72 |
| ... not provably old | 331 | 90 | +0.0067 | +0.0006 | -0.0019 | -0.0041 | 421% | +0.58 |
| ... provably >= 30 min old | 258 | 82 | +0.0338 | +0.0298 | +0.0263 | +0.0242 | 15% | +2.91 |
| ... provably >= 4 h old | 152 | 68 | +0.0420 | +0.0345 | +0.0284 | +0.0247 | 18% | +2.23 |
| no wire number (aggregator pages, analyst lines) | 1,244 | 93 | -0.0060 | -0.0061 | -0.0077 | -0.0093 | n/a | -1.29 |

- The "fresh" half shows nothing, so fresher stamps did not uncover a hidden carry. The lift sits in the OLD
  press-release half: event carry +0.026 ATR (t +2.27), controls -0.008 (t -1.20); first half of DEV +0.044 (t +3.05,
  130 events), second half +0.024 (t +1.33, 128 events); down moves +0.040, up moves +0.020; 142 PR Newswire, 71
  moomoo, 40 GlobeNewswire; 151 in the 14:00 batch, 65 in the 11:00 batch.
- As a trade (T1, builder engine, LR8-strict 0.084R plus stop cost): provably >= 30 min old: +0.105R before costs,
  **+0.008R after** (avg +0.010, w/o best day -0.024, w/o top 2 -0.033, best-day share 347%, day t +0.17, n 258, 82
  sessions). >= 4 h old: +0.041R after costs (avg +0.058, w/o best +0.006, w/o top 2 -0.008, best-day share 89%, t
  +0.62, n 152, 68 sessions). Not a pass on any reading.
- Weight: 1 of 18 cells I added, on top of 201+ in the family; found after the fact; the "provably old" flag is known
  at the decision time (it uses only earlier-stamped items). A possible reading: a company release that is hours old
  AND a stock that is moving now is a real, slow story, while aggregator and analyst lines are not. It needs its own
  pre-registration and new sessions; the spent holdout must not be re-cut for it.

## 7. What survives

1. **The numbers.** Every primary figure in ANALYST_A/B/C and HOLDOUT.md that I recomputed is exact.
2. **The verdict, re-worded.** Entering after this feed's stamp on a stock that has moved >= 0.10 ATR adds nothing over
   an equal no-news move (DEV -0.0003 ATR, t -0.08; HOLDOUT +0.0017, t +0.36) and loses about one round-trip cost as
   a trade (-0.079R / -0.085R). It survives every look-ahead repair I tried (-0.0009..+0.0003 ATR).
3. **What does NOT survive.** (i) "94% / over 90% of the move is made before the stamp" as proof of stale stamps: it
   is the same for no-news names. (ii) Reading the result as a test of slow absorption of new information: the feed is
   a 30-minute batch rewrite, at least 44% of press-release items are provably 30+ minutes old, and all DEV stamps were
   back-filled. (iii) "Stamps reproducible" beyond December. (iv) "m_d reachable" from the stored log (the live poll says 19-73 s, so about a
   quarter of entries may be one bar early; the +5-minute rebuild is also zero).
4. **Stale stamps: true, for a different reason.** No change in activity at the stamp; excess turnover is largest at
   the open (+18%), +10% up to the stamp, +2% after it.
5. **Open point for the orchestrator.** By the letter of PREREG section 10 the DEV block meets the INFRA clause
   ("availability cannot be bounded"). I recommend keeping FAIL for "this feed as stamped" and adding that caveat, not
   re-labelling: both eras agree and the live-ingested part is 44 of 53 holdout sessions.
6. **Lead (post-hoc, not evidence).** Old press-release events with a current move, section 6: +0.034 ATR excess
   before costs, flat after costs.

Configurations added by this pass: 18, all DEV, all post-hoc (controls without prior-3-day items 1; at-the-minute
entries 1; earnings events put back 1; wire cells 5; halves and side of one cell 3; T1 on the wire cells 5; own
re-score of P0 and of the up-to-decision controls 2). Activity profiles are descriptive (no direction, no return
test). Holdout tests added: 0.

Problems: wire pages could not be fetched (network policy), so original wire clock times were not read; staleness is
a lower bound from release numbers. The reduced bar files were verified against one re-downloaded raw pack only
(2026-07-15). Daily packs were not re-opened (prior-close check done through the 1-minute files instead).
