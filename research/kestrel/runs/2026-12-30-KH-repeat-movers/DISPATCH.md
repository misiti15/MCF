Educational only — not financial advice

# KH-04 DISPATCH — repeat movers (dispatcher / dedup, 2026-12-30 about 14:40-15:00 ET)

Research only. Nothing scored, no outcome read, 0 configurations tried. Market was open while this was written:
0 Alpaca requests, 0 bar downloads. Two read-only GitHub REST calls (release tag list, asset names of `bars-2026-12`).
Nothing committed by this stage.

## Verdict in 6 lines

1. **PROCEED. Not a duplicate: overlap about 30%.** Not a rule-26 guardrail topic.
2. No study in the repo has ever used "was in the mover catalogue on a prior session" as a feature. A word search
   for repeat / persistent / yesterday's movers across the registry, both Explorer lists, the backlog and every
   research NOTES / REPORT found 0 hits on the mechanism.
3. What IS known (the 30%): yesterday's range is a weak who-moves feature. MOVEHUNT_1127 K4 (prior-day range alone)
   puts 9.8% of top movers in a 50-name list against 4.7% random (lift 2.09, day t 11.0, 2-year history bars, CHECK
   276 sessions); OV-06 prior-day range / ATR top decile 1.77x (day t 3.13, 11 test sessions).
4. Also known: direction on the day after a big DAILY move does not pay as tested (SQZR1 day-2 fade 0 of 8;
   EC-DAY2 refuted; SECPERSIST fail; H3 news-drift short −0.039R but +0.039R better than a random short, t 2.42).
   None of these used catalogue membership, lags 2-5, or the count of prior appearances.
5. New parts: (a) catalogue-membership history as the feature, (b) its lift OVER ATR%, prior-day range, prior-day
   volume and the 09:50 features, (c) direction relative to the prior move by lag and by count.
6. Data is on hand: 458+ one-minute session packs 2025-03-03..2026-12-29 outside the locked block; about **425
   scorable sessions** after warm-up. No Alpaca pull is needed.

## Part 1 — What was searched

| place | search | hits on the mechanism |
|---|---|---|
| `research/kestrel/REGISTRY.md` (all rows) | repeat mover, persist, moved big, yesterday, prior-day range / volume / mover, in play, round9, day 2, multi-day, volatility cluster | only KH-04 itself; P38 / P42 (in-play, prior) and KM-14 (same-DAY catalogue membership as a lot fact, not history) |
| `research/kestrel/KNOWLEDGE.md` | catalogue, mover, in play, OV-06, repeat | lines 70-80 (who vs which way), 108-121 (KH-02 / KH-03 capture), 328-333 (57.7% overlap, dollar-volume floor) |
| `research/explorer/TOPICS.md` | same words | B9 (dup of Move Hunt), **B30 "day after a loud gap" (open, Explorer's row)**, B70 (yesterday's losers on rough days, open), B47 (first movers in a pile-up, open) |
| `research/explorer/INDICATORS.md` | same words | I16 prior-day high / low distance (open, a level, not a mover flag) |
| `research/backlog.jsonl` (titles) | same words | about 60 matching titles read; the nearest are in the table below |
| `research/` folder names + NOTES / REPORT / PREREG text | "repeat mover", "mover persist", "yesterday's movers", "prior-session movers", "catalogue history / member", `prev_mover`, `was_mover`, "names repeat", "recur" | 0 on the mechanism (the "recurring" hits in `research/bdi/*/NOTES.md` are recurring PATTERNS, not recurring names) |
| Named folders | `movehunt_1127`, `movehunt_1209` (+ `pack/README.md`, earn-catalyst, short-etb), `overnight_1207/OV-06`, `steady_1201/round9`, `kestrel/runs/2026-12-28-KM-move-target`, `bdi/moves/` (moves.py, precursors.py) | feature lists read; none has a lagged catalogue flag |

## Part 2 — Nearest prior work (numbers and files)

| # | Item (file) | What it did | Numbers | What it did NOT cover |
|---|---|---|---|---|
| 1 | **MOVEHUNT_1127** (`research/movehunt_1127/REPORT.md`, `PREREG.md`). Source: bar study on 2-year history bars (data/cache_hist, 1,226 names), not Live trades. | 8 rankers at 09:50 for the top 2% of remaining movers. K4 = prior-day (H − L) / ATR alone. K6 = logistic on 8 features, one of them the prior-day range. | K4 @50: CHECK 9.8% vs 4.7% random (lift 2.09, day t 11.0, 276 sessions); T2 21.6% vs 12.7% (lift 1.69, t 10.8, 427 sessions). K6 @50: 23.0% (lift 4.90, t 22.8). Prior-day range weight in K6 only +0.09 (range +0.44, RVOL +0.26). Controls: dollar volume 0.61x, ATR% 0.72x. Direction 49.2% / 49.5%. 14 configs. | One lag (yesterday), one feature (range). No catalogue membership, no lags 2-5, no count, no direction relative to yesterday's move. |
| 2 | **OV-06** (`research/overnight_1207/OV-06/NOTES.md`). Bar study on stored SIP 1-minute bars, 22 Move Hunt sessions (11 FIT / 11 TEST). | Top-decile lift of 09:50 features for the 09:50-anchored top 25 + 25. | TEST: prior-day range / ATR **1.77x** (day t 3.13); range / ATR 2.28x; RVOL 1.92x; earnings 3.54x; ATR % of price 0.58x. Stale-ATR caveat: with the label in % the range lift falls to 0.95x and ATR% jumps to 6.4x. Gap sign matches the move side 54%. 25 configs. | Same as above; 11 test sessions. Its stale-ATR finding is the main trap for KH-04 (see Part 4). |
| 3 | **STEADY_1201 round 9** (`research/steady_1201/round9/REPORT.md`, `PREREG.md`). Bar + quote study, 13,210 symbols incl. delisted. | In-play pool at 09:45 from \|gap\|, gap / ATR, opening and pre-market RVOL, prior-day range / ATR20 (`rx`); 6 frozen direction configs. | 0 of 6: −0.021 to −0.118R after LIVE-L costs (t −0.8 to −3.8). In-play selection halves cost per R (0.12R → 0.07R). 7,170 configs. | `rx` is one of five rank inputs, never reported alone; no mover history. |
| 4 | **MOVEHUNT_1209** (`research/movehunt_1209/REPORT.md`, `earn-catalyst/RESULTS.md`, `short-etb/RESULTS.md`, `VERIFY.md`). Source: 2-year screen. | 314 configs. EC-DAY2 (day after an earnings reaction, continuation) and SE-2 DIST2 (day 2 after a heavy-volume weak close, short). Pack has `prev_range_atr`, `prev_rvol`. | EC-DAY2 long VALIDATE +0.025R, n 207, best-day share 75%, day t −0.12, per-session mean −0.038: REFUTED; "day 2 is not a big-move day" (capture about 0.2%). Short: −0.051R, 71% of trades under the short-sale restriction. DIST2: FIT −0.102 / VALIDATE −0.032R, precision 1.8-2.1x base: REFUTED. | Earnings names and one daily pattern only; day 2 only; the trigger is a daily bar, not catalogue membership. |
| 5 | **SQZR1 day-2 jump fade** (backlog `scout-1123-day2-jump-fade`, `research/bdi/scout_1123/sqzr_bt_out.txt`; SI form in `research/rework_1205/REPORT.md`). 2-year screen. | Fade (or mirror long) at 09:50 the day after a close-to-close move of 8% / 15%. | 0 of 8. Best short +0.122R (n 782, t 1.38, w/o best day +0.045, best day 69%); excess over the day-matched 09:50 short only −0.002..+0.020R: "SPY direction, not the jump". Longs all negative. Crowded form: −0.326R (n 93, t −3.04): crowded jumpers kept rising. | Close-to-close jump, not an intraday 90-minute move; lag 1 only; fade only measured as a stop / target trade. |
| 6 | **H3 news-drift short** (backlog `bdi-1222-upshort-h3-news-drift-short`, `research/bdi/upshort_1222/NOTES.md`). 2-year screen. | Short the day after a heavy-volume drop of 4% / 7% on a pop below VWAP. | −0.039R (n 2,134, day t −1.63, w/o best day −0.047), but **+0.039R better than a same-minute random short (t 2.42)**, in all 4 configs. | The one hint that DOWN moves continue next day. Daily trigger, shorts only, lag 1. |
| 7 | **SECPERSIST** (backlog `bdi1201-secpersist-day2-sector`, `research/bdi/1201/`). | Day-2 sector follow-through on in-play members. | VALID −0.109R (n 2,659, t −3.46); worse than its one-day control by 0.049R. | Sector level, not the name's own history. |
| 8 | **CWT first red day / PDH breakout day 2** (backlog `cwt-a-a1-first-red-day-short`, `cwt-a-a3-pdh-breakout-day2`; `research/bdi/cwt/test_a/NOTES.md`). | Multi-day runners faded; yesterday's strong close continued. | 0 of 68 (best −0.031R); 14 of 72 above 0, best +0.096R (t 1.32, n 216), catalyst-free sets about −0.13R. | Daily patterns with level triggers. |
| 9 | **Kestrel KM-01 / KQ-01** (`research/kestrel/runs/2026-12-28-KM-move-target/NOTES.md`). Live lots. | 30 entry features vs the signed 60-minute move. | Signed: +0.027, day t 1.24 (FAIL). Size: +0.068, t 4.46. | No catalogue-history feature in the 30. KM-14 (open) lists SAME-day membership as a candidate fact. |
| 10 | Explorer **B30** (open, theirs): day 2 after a 5%+ gap on 5x volume, carry on or snap back from 09:50. | Not run yet. | — | Nearest open neighbour on WHICH WAY at lag 1. KH-04 must not become it: the event here is catalogue membership (an intraday 90-minute move), not a loud opening gap. |
| 11 | Backlog `sw-w5-movers-snapshot` (idea, 2026-10-09). | "Daily snapshot of movers to build an in-play history". | Never built; 0 configs. | Shows the idea was wanted and never tested. |

**Overlap by part.** WHO, raw repeat rate: about 35% known (yesterday's range lifts 1.7-2.1x; catalogue history
untested). WHO, lift over known features: 0% known. WHICH WAY: about 30% known (lag-1 daily-move studies all
negative or SPY-driven; nothing on catalogue side, lags 2-5 or counts). **Total about 30%. Verdict: PROCEED.**

**Guardrail check (rule 26).** KH-04 is a measurement of who moves and which way. It is none of the listed
topics. Two fences for later stages: (1) a use of the flag as a gate on proven setups or a sizing tilt would be
rule-26 ask-first, so the run ends at a measurement or a backlog idea with a mechanism; (2) no day-type switch.

## Part 3 — Refined question

**Decision time 09:50 ET. Today's membership is the target, never a feature. Features use sessions t−1..t−5 only.**

### A. WHO — is a recent catalogue name more likely to be a mover today?
- **A1, repeat rate vs base.** P(name is one of today's 25 up + 25 down movers | it was in the catalogue on at
  least one of the last 5 sessions) against the base rate for every eligible name that day (about 50 / 1,230 = 4%).
  Split by lag (1, 2, 3, 4, 5) and by count of prior appearances (0, 1, 2, 3+ of 5).
- **A2, lift OVER what is already known.** The same rate inside equal groups of: ATR % of price, prior-day
  range / ATR, prior-day dollar volume / ADV20, 5-session realised range / ATR14 (the stale-ATR control),
  earnings window, and the 09:50 facts (09:30-09:50 range / ATR, RVOL at 09:50, gap). Then one walk-forward
  logistic: K6-style features with and without the history flag; report the change in top-50 capture and its
  day t. "No lift over the known features" is a valid result.
- **A3, size.** Today's move from 09:50 in ATR AND in % (OV-06: labels in ATR flatter stale-ATR names).
- Report recall too: what share of today's 50 movers were in the catalogue in the last 5 sessions.

### B. WHICH WAY — relative to the prior move
- Sign of today's move from the 09:50 price (to +60 minutes and to 15:55; and which side made the best 90-minute
  move) relative to the side of the most recent catalogue move: continuation share vs 50%, and the mean signed move.
- By lag 1..5, by count of prior appearances, and by pattern: same side every time, both sides (a name that
  was an up AND a down mover), up-then-down. Up and down prior moves separately (H3 hints down moves continue;
  SQZR1 says jumps do not fade).
- Control: equal-volatility names with no catalogue history, same session, same side rule; SPY-hedged as well as
  raw, because SQZR1's whole result was SPY direction.
- Only if a cell clears the bar: one labelled bar-return event study (entry next bar open after 09:50, fixed
  exit), costs LR8 and LR8-strict, with n, sessions, avg, avg w/o best day, avg w/o top 2 days, best-day share
  and day-clustered t. Shorts: flag names under the short-sale restriction (prior close −10%) and not easy to
  borrow; many repeat down-movers will be both.

### Mechanisms to state in the PREREG (falsifiable)
- Persistence: news and repositioning take several sessions to work through; volatility clusters. Falsified if
  the lift disappears once 5-session realised range is matched.
- Direction: under-reaction (continuation) vs overshoot (reversal). Falsified if the continuation share sits
  within noise of 50% on the holdout or flips sign between DEV and holdout, as every direction clue has so far.

Suggested budget: at most about 12 configurations, one primary cell for A (lag 1-5 any, lift over the matched
control) and one for B (lag 1, continuation share), everything else descriptive.

## Part 4 — Data plan

**Bars (stored first; no Alpaca pull).** GitHub release assets `1min-<day>.parquet`, 25 tags checked today:

| tier | tags | sessions | label |
|---|---|---|---|
| 2-year history bars | `bars2y-2025-03` .. `bars2y-2026-10` (sessions to 2026-10-05) | about 401 | "2-year history bars" |
| Live session bars | `bars-2026-10` .. `bars-2026-12` (2026-10-06..12-29; last assets 12-28, 12-29 present) | about 59 | "Live session bars" |
| not used | `bars2y-2024-09`, `bars2y-2024-10` | about 43 | an island before the locked block: after 25 warm-up sessions only about 18 would score |
| absent | 2024-11..2025-02 | — | locked block: no tag exists; never requested |

- **Sessions.** 458 packs 2025-03-03..2026-12-24 (KH-03 build) + 2 (12-28, 12-29) = 460. Minus the 7 half-day /
  short packs KH-03 excluded (2025-07-03, 11-28, 12-24; 2026-11-27, 12-02, 12-15, 12-24) = about 453 good.
  Minus warm-up: 20 sessions for ADV20 / ATR14, then 5 catalogue sessions for the lags = 25. **Expected scored:
  about 425-428 sessions, first about 2025-04-07.** An excluded session is skipped in the lag count (lag = prior
  GOOD sessions), and that choice is written down before scoring.
- **Locked block.** The first March 2025 session has no usable prior session: histories start fresh at
  2025-03-03. Assert min time stamp >= 2025-03-01 in every reader, as KH-03 did.
- **Split by date** (KH-02 / KH-03 layout): DEV 2025-04..2026-05-21, purge 5 sessions (equal to the longest lag,
  so no DEV feature reads a holdout session), HOLDOUT 2026-06-01 onward, scored once. The HOLDOUT block was
  already scored by KH-02 and KH-03 for other questions (headlines, crypto shocks); no repeat-mover statistic has
  been read on it. Sessions from 2026-12-28 are reserved by several forward re-scores (KH-11, KH-14, KQ-17, KM-09):
  simplest is to end at 2026-12-23 and leave them alone.
- **Shock stretch.** 2025-04-02..04-11 sits in the first scored weeks; show results with and without it.
- **Catalogue rebuild.** Reuse `research/kestrel/runs/2026-12-28-KH-crypto-equity-lead/code/build_kh03.py`
  (stages list / reduce / assemble; catalogue = best 90-minute move per symbol-side from 5-minute decision points,
  ATR14 units, top 25 per side; definition `research/bdi/moves/moves.py` v1). About 5 minutes of pack reading in 4
  shards, 1.1 GB scratch at KH-03; the KH-02 full-universe version held 367,566 symbol-side rows on 149 sessions
  (median 1,232 names a session). Scratch from KH-02 / KH-03 is gone; rebuild into `/home/user/kh04-scratch`.
- **Known catalogue issues (KNOWLEDGE lines 328-333).** Dollar volume summed from minute bars is 0.79 of the
  daily figure, so the $95M floor acts like about $120M and the rebuilt list overlapped the stored one only 57.7%
  (KH-03; 67.1% in KH-02's build; 62.3% with the floor scaled to $75M). Use daily bars for ADV20 or the scaled
  floor, decide before scoring, and report the overlap. Membership is rank-based, so a different universe changes
  who is "in": run the headline numbers on both floors.
- **Stored catalogue as a cross-check.** `research/bdi/moves/moves.csv`: 3,000 rows, 38 sessions 2026-10-29..
  12-24 (the Live Move Hunt catalogue). Too short to be primary (33 sessions with 5 lags); use it to confirm the
  raw repeat rate on the real list.
- **Two labels for today.** 62% of stored catalogue rows were decided before 09:50 (KH-02 BUILD). Prior-session
  membership may use the full catalogue (it is known by the close). Today's target should be the 09:50-anchored
  list (decision points from 09:50) as primary and the full catalogue as secondary, as OV-06 did.

**Traps to design out.**
1. **Stale ATR makes repeats mechanical.** Moves are ranked in ATR14 units. A name whose volatility just jumped
   stays "big in ATR" for days until ATR14 catches up. Match on 5-session realised range and show % labels (A2, A3).
2. **Volatile-name composition.** Some names are always near the list. Compare against the name's own long-run
   membership rate (computed walk-forward from earlier sessions only) as well as against the cross-section.
3. **Multi-day events.** Earnings (reaction day + day 2) and deal news create lag-1 repeats; flag the earnings
   window (`earnings_cal_1222` has a small look-ahead on 13% of rows: use the calendar date, not its reaction pick).
4. **Price adjustments.** Split-adjusted packs and breaks (BITO 2026-02-02, 10-06, 11-18) fake both a move and
   an ATR; drop 14 sessions after a break, and screen for overnight ratios near split fractions.
5. **Sparse minutes.** A liquid high-priced name can lack 16-41% of minute bars; require bar coverage at 09:50.
6. **Survivorship.** Packs hold the symbols that were pulled; count names present early and absent later, check
   against the delisted list round 9 used (13,210 symbols), and say what is missing. Repeat movers that were
   later delisted or acquired are exactly the names at risk.
7. **Leveraged / inverse funds.** They repeat by construction and mirror each other; report with and without.

**Costs (only for a B event study).** `mcf.costs` LR8 and LR8-strict, as KH-02 / KH-03; the source is a bar study
on 2-year history bars / Live session bars, never "Live trades".

**Market hours.** It is a trading day; any stage running 09:25-16:05 ET makes no Alpaca bulk pull. The plan
needs none.
