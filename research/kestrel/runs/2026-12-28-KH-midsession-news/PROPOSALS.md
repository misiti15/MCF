Educational only — not financial advice

# KH-02 Mid-session single-stock news — PROPOSALS (nothing here is applied)

Run 2026-12-28 KH. Every item is a proposal. No setup, exit, config, rule, workflow, account, ledger or backlog entry was changed by this run. Evidence: `NOTES.md` in this folder (verdict FAIL: a mid-session headline from the Alpaca / fiscal.ai feed adds nothing to an equal-size move; holdout excess +0.0017 ATR, day t +0.36, 1,032 events on 53 sessions; −0.085R after costs).

All numbers below are from a bar study (DEV on 2-year history bars, 2026-05-14..09-30, 93 sessions; HOLDOUT on Live session bars, 2026-10-06..12-23, 53 sessions), not Live trades. Costed numbers: engine "KH-02 bar-return event study with costs", LR8-strict 6.5 bp = 0.084R, 1R = 0.25 × ATR14.

**In plain words (5 lines).**
1. **No setup proposed.** Nothing survived: no headline type, side, size, time or delay shows a carry that pays a round trip.
2. One data tool is proposed: a news log that records when WE first saw each headline, polled during the session. The feed's own clock is a half-hourly sweep and was back-filled before 2026-10-18.
3. Three research follow-ups are proposed as new registry rows (KH-10, KH-11, KH-12), each a small pre-registered test on NEW sessions. All three are "who is in play" or lead questions, none is a trade yet.
4. Three measurement lessons are proposed for the shared memory (already added to `KNOWLEDGE.md` as dated lines).
5. Two flags for the owners of other files: the earnings calendar has a small look-ahead, and three older backlog ideas rest on this feed's stamps.

---

## A. Setup proposals

### A0. No setup proposed
- **Evidence:** P0 excess −0.0003 ATR on DEV (n 1,842, 93 sessions, avg +0.0003, w/o best day −0.0011, w/o top 2 days −0.0023, best-day share 425% of a near-zero total, day t −0.08) and +0.0017 ATR on HOLDOUT (n 1,032, 53 sessions, avg −0.0011, w/o best −0.0030, w/o top 2 −0.0044, best-day share n/a, day t +0.36). Trade form T1 after costs −0.079R (day t −4.60) and −0.085R (day t −3.51); the matched no-news stocks lose the same (−0.080R / −0.089R). 0 of 24 pre-registered cells passed on DEV.
- **What would have to be true to revisit:**
  1. A headline source whose time is known to us at the moment it arrives (item B1), with at least about 60 sessions of it. This feed's stamp is not that.
  2. On that clock, an excess over equal-move no-news stocks of at least one LR8-strict round trip (0.021 ATR, about 6.5 bp, 0.084R) with day t at the pre-registered bar, positive without the top 2 days, on new sessions. This study rules out anything above about 0.006 ATR for the present feed.
  3. A mechanism that names its condition at decision time (for example "company press release, stock already moving", item B4), fixed before scoring.
- **Not proposed, on purpose:** a "do not chase analyst-note moves" filter (the fade it rested on was an artefact: day t −2.15 becomes −1.06 with events pooled; and live per-setup filters from short samples are a rule-26 guardrail); any short-side tilt (the +0.004 ATR is the same in the no-news controls and under 1 bp); a fade of the move (−0.102R after costs, stop not modelled).

---

## B. Research and data proposals

### B1. First-seen news log, polled during the session (data tool; registry row KH-13)
- **What:** extend the idea of `research/steady_1201/newslog/log_news.py` so that the newest items are fetched every 15-60 seconds from about 09:00 to 16:05 ET and each item is stored once with `fetched_at` (the time we first saw it), id, `created_at`, symbol, headline, url. GET only; 1-4 requests a minute, far inside the market-hours limit of about 50 a minute. Proposal only: running it on a schedule is an ops / owner decision and no workflow was started. The skeptic's poller (`code/skeptic_leak_poll.py`) is a working sketch.
- **Why (evidence):**
  - Every item stamped before 2026-10-18 21:00 ET (98,960 of 133,634) was inserted into Alpaca in one id block on 2026-11-13: those stamps were never observable live (`SKEPTIC_LEAK.md` section 3).
  - At least 44% of 1,809 wire-linked DEV events are provably 30+ minutes old at the stamp, 29% four hours or more (`SKEPTIC_LEAK.md` section 2).
  - The current logger fetches once a day at about 16:35 ET, so its smallest lag for a 10:00-15:00 item is 125 minutes; it cannot say when a mid-session item became visible.
  - A live poll saw 9 new items 19-73 seconds after their stamp (pre-market batches only): the feed is readable within about 75 seconds, which nobody had measured.
- **What it buys:** after about 60 sessions, any news question (this one, KH-07, KH-10..12, the older backlog news ideas) can be asked on a clock we trust, and "how old is the story when we see it" gets a real number.
- **Cost / risk:** a few thousand small GETs a day, a few MB a month. No trading path touched.

### B2. News before 09:50 as a "who is in play" tag at the first decision time (registry row KH-10)
- **What:** at the 09:50 decision, does "has a headline since yesterday's close" (overnight, pre-market, first 20 minutes) raise the chance of being one of the day's 50 big movers OVER AND ABOVE what the gap, the 09:30-09:50 range and early volume already say? Recall of the 50, precision vs base, and the added lift inside equal gap / range / volume groups. Direction not asked.
- **Evidence line:** on DEV, 30.9% of daily movers had an item before the first event window vs 24.9% of other names (day t 5.8); top-25 rate 4.2% with such an item vs 3.2% without (lift 1.33, day t 5.7); 19 of the 50 daily movers have an early item and 31 of 50 moves start before 10:30 (`ANALYST_B.md` section 2; descriptive, timing against the move not checked, not re-checked by a skeptic). Headline names trade 18% more than no-news names in the first 20 minutes (`SKEPTIC_LEAK.md` section 2).
- **Honest limit:** most of this may already be inside the gap and volume features of the existing 09:50 mover score (movehunt_1209, OV-06). The test is whether the headline adds anything to them. Stamps before 2026-10-18 are back-filled, so the scored block should be live-ingested sessions.

### B3. Headline as a tag for "moves big in the next 90 minutes", forward test (registry row KH-11)
- **What:** pre-register the one lead that survived the statistics skeptic and score it ONCE on new sessions from 2026-12-28 (at least 40): is a mid-session headline name more likely than a no-news name with an equal move, equal turnover and equal liquidity to be among the 50 biggest movers of the next 90 minutes? No direction, no trade.
- **Evidence line:** DEV 4.69% vs 3.57%, difference +1.23 points (n 4,610, 93 sessions, avg +1.11, w/o best day +1.01, w/o top 2 days +0.92, best-day share 10%, day t 2.86; above all 400 label shuffles). It drops to +0.88 points, day t 1.63 (n 3,373) with tight turnover and liquidity matching, is below the 3.4-3.5 bar for the roughly 420 numbers looked at, and was not scored on the holdout (`SKEPTIC_STATS.md` section 6).
- **Honest limit:** about 1 extra mover per 90 headline names; recall is tiny (headline names are 0.5% of names at a window). Even if real it only widens a watch-list for setups that bring their own direction.

### B4. Old company press release on a stock that is moving now (registry row KH-12)
- **What:** pre-register one cell on new, live-ingested sessions: first headline links to a press-release wire, the release is provably at least 30 minutes old at the stamp (a higher-numbered release from the same wire was stamped earlier; known at decision time), the stock has moved >= 0.10 ATR; excess over equal-move no-news stocks at 60 minutes and the trade form after costs.
- **Evidence line:** DEV, post-hoc, 1 of 18 cells the skeptic added: excess +0.0338 ATR (n 258, 82 sessions, avg +0.0298, w/o best day +0.0263, w/o top 2 days +0.0242, best-day share 15%, day t 2.91); first half of DEV +0.044, second half +0.024. As a trade +0.105R before costs and **+0.008R after** (avg +0.010, w/o best −0.024, w/o top 2 −0.033, best-day share 347%, day t +0.17) (`SKEPTIC_LEAK.md` section 6).
- **Honest limit:** flat after costs as it stands; about 2.8 events a session, so about 90 sessions are needed for 250 events; a second form (>= 4 hours old, n 152, +0.041R after costs, t +0.62) must not be added as a second try.

### B5. Do not re-cut the spent holdout
- The sessions 2026-10-06..12-23 were scored once on P0. The leads in B2-B4 were found on DEV. Any follow-up must use sessions from 2026-12-28 onward (which are also all live-ingested).

---

## C. Measurement lessons proposed for the shared memory (added to `KNOWLEDGE.md` as dated lines)

1. **Run every "descriptive proof" on the controls too.** "94% of the move came before the stamp" was read as proof of stale stamps by three reports; the no-news controls show 93.9%. Evidence: `SKEPTIC_LEAK.md` claim 5.
2. **Check a vendor's id sequence before trusting a historical stamp.** A run of ids wedged between two live items of one afternoon is a back-fill. Evidence: `SKEPTIC_LEAK.md` section 3.
3. **An equal-weighted day t on thin sessions needs a pooled, session-clustered twin.** ANALYST fade t −2.15 -> −1.06; best cell +1.41 -> +0.49. Evidence: `SKEPTIC_STATS.md` claims 8-9.

---

## D. Flags for the owners of other files (no file outside this folder was changed for these)

1. **Earnings calendar (`research/earnings_cal_1222`):** 1,026 of 7,750 rows (13%) had the reaction session picked by that session's own volume — a small look-ahead for any study that uses `reaction_date` as a same-day filter. In this run it moved nothing (7 events; P0 with them put back +0.0003 ATR, t +0.07). Evidence: `SKEPTIC_LEAK.md` section 4.
2. **Older backlog ideas that read this feed** (`news-catalyst`, `orb-news-guard`, `bdi-1008-material-news-filter`, `sw-w5-news-history` in `research/backlog.jsonl`; not edited): any test of them on stamps before 2026-10-18 is not point-in-time, and the Benzinga items they were written for are no longer returned by the API. They should wait for B1.
3. **`KNOWLEDGE.md` open question 4** ("do catalysts that arrive DURING the session give direction?") now has a first answer for headlines: no, on this feed. KH-03 (crypto shocks) and KH-07 (SEC filings) are still open.
4. **Reuse warning for bar-gap tests:** in the 1-minute packs a liquid high-priced name can have no bar in 16-41% of minutes (GRMN), in both bar tiers. A gap is a halt only if it is 5+ minutes on a name that normally prints every minute. Evidence: `SKEPTIC_COSTS.md` section 3.
