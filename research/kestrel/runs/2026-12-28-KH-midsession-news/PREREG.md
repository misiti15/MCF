Educational only — not financial advice

# KH-02 Mid-session single-stock news — PRE-REGISTRATION

Run 2026-12-28 KH, lane H (Move Hunt), area KH-02. Written 2026-12-28 ~03:00 ET, committed and pushed BEFORE any
outcome is scored. RESEARCH ONLY: no setup, exit, config, rule or account is changed. Prior work and data scout:
`DISPATCH.md` in this folder.

**In plain words.**
1. A company headline arrives in the middle of the day and the stock has already moved. Does the move keep going
   for the next 5-60 minutes, more than the same-size move in a stock that had NO headline at that same minute?
2. The feed stamps headlines in 30-minute batches, so we can only act after the batch. The "move already made" is
   therefore measured over the whole batch window (about 37 minutes), and what happened before the stamp is shown.
3. 24 cells are fixed below, one of them is THE primary test. They are scored on 2026-05-13..09-30; at most 3
   finalists are scored ONCE on 2026-10-06..12-24.
4. We also count how many of each day's 50 biggest movers had such a headline before most of the move.
5. "No lift: a headline adds nothing to the move itself" is a valid result (the one narrow prior test, NEWSMID, failed).

Looked at before this file: news item fields, stamps, counts, symbol tags and headline WORDS (DISPATCH.md; the
stored 18-session headline log, for the keyword classes). No price outcome after any headline was read.
Configurations scored so far: 0. News-family count before this run: 147 (NEWSMID and earlier).

## 1. Question, mechanism, prior

**Question.** For a liquid US common stock with a first headline of the day stamped 09:50-15:00 ET and a move of
at least X daily-ATR over the batch window, is the market-adjusted move over the next 5 / 15 / 30 / 60 minutes and
to 15:55, in the direction of that move, larger than for no-news stocks with an equal move at the same minute?

**Mechanism (each part can fail).**
- *Slow absorption.* A real headline is new information; holders and funds act on it over tens of minutes, so the
  first reaction under-shoots and carries on. A same-size move with no news is mostly liquidity noise and gives
  part back. Prediction: event carry minus control carry > 0, larger for hard news (guidance, M&A, FDA, offering,
  contract) than for analyst lines, larger for the bigger move bucket, and not just in the last 5 minutes.
- *What falsifies it:* (a) excess <= 0 or inside noise; (b) the stamp is stale: the move is finished before
  `created_at` and nothing is left (NEWSMID: in 46% of events the busiest bar came > 5 minutes before the stamp);
  (c) the excess exists only before costs, or only on 1-2 days; (d) it is the same for "analyst" and "hard" news
  and for both move buckets (then it is the attention / volume, not the information).
- *Condition known at decision time (C3-MECH):* headline in the feed, the move already made, the clock, the prior
  day's ATR and dollar volume, and "not an earnings day". No day-type switch is tested.

**Prior (must not be contradicted silently).** Guild NEWSMID (Benzinga analyst actions, 23 sessions, 2 configs):
excess −0.024 ATR, day t −1.83, FAIL. STEADY-1201 round 3 B (07:00-11:00 news + reaction, no control): net +0.017R,
t 0.19, 0 of 3 pass. Explorer flat-days event C (big residual move + volume, no headline read): −0.38 bp before a
9.6 bp cost, −0.078R as a trade. New here: all headline types, ~160 sessions, an equal-move control, R, capture.

## 2. Data and source labels

| item | source label | note |
|---|---|---|
| Headlines | Alpaca news API (fiscal.ai items; GET only) | 2026-04-29..2026-12-24, pulled by symbol chunk, all hours, outside market hours; saved: id, created_at, updated_at, symbols, headline, url, source (scratch, not git) |
| 1-min bars, DEV | **2-year history bars** (`bars2y-YYYY-MM`) | sessions to 2026-10-05; survivor-biased tier (KNOWLEDGE §8) |
| 1-min bars, HOLDOUT | **Live session bars** (`bars-YYYY-MM`) | sessions from 2026-10-06 |
| Daily bars | each session's own `1day` pack, rows dated BEFORE the session | footer check min(ts) >= 2025-03-01 before loading; the session's own bar excluded. Locked block 2024-11-01..2025-02-28 never read |
| Earnings days | `research/earnings_cal_1222/earnings_calendar.csv` (`reaction_date`) | built from the same feed |

Every number is a **bar study** on those bar tiers, not Live trades. Stamps are 30-minute batches; `updated_at`
equals `created_at`; items seen in the stored log (2026-12-01..12-24) are used to check that a re-pull returns the
same ids and stamps.

## 3. Sessions, universe, exclusions (all known before the decision time)

- **Sessions.** 167 sessions 2026-04-29..12-24. Not scored: 2026-04-29..05-12 (feed warm-up: coverage history and
  early irregular batches); half-days 2026-11-27, 12-24; short packs 2026-12-02, 12-15; any session failing KQ-01's
  FULL test (SPY >= 385 one-minute bars and >= 2,000 symbols with a bar after 15:00); any session that is not
  NEWS-OK = at least 1 universe item stamped 09:00-10:05 ET AND at least 20 universe items stamped 10:00-14:35 ET
  in at least 3 half-hour batches (computed from news only; the list is written before outcomes).
- **Universe U.** The 1,021 `kind == STOCK` names of `research/lab_symbols.txt` ×
  `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` (US common stocks, no ETFs), and per session:
  `prev_close >= 5`, `dv_med20 >= $25M` (median close × volume, last 20 daily bars), `atr14 / prev_close >= 1%`,
  >= 21 daily bars, >= 30 one-minute bars before the decision minute, |ln(P_dec / prev_close)| <= ln 3.
  atr14 = `mcf/features.py atr(daily, 14)` on prior daily bars. Caveat: the 1,021-name list and its ETB flag are
  as of December 2026 (membership look-ahead / survivorship; skeptic item 6).
- **Earnings.** A symbol-session with `reaction_date` = the session is removed from events AND controls in every
  primary cell (earnings days are ~12x movers on their own); shown as one descriptive sub-cut.
- **Shorts.** Down-move events are shown for all names and for `etb == True` names (rule 28); a short-side lead
  counts only on the ETB cut. Borrow is a current flag, not dated: caveat.

## 4. Event (exact)

Bar stamps are bar STARTS; m = minutes from 09:30 ET. For an item with `created_at` = c:
- **Clean item.** Exactly one symbol, symbol in U, and the company-name match of
  `research/earnings_cal_1222/build_calendar.py` (`name_tokens`, `name_ok`) passes (drops ~13% wrong-company tags).
  Items sharing a URL with another symbol are kept only for name-matched symbols. Same id counted once.
- **First headline.** No other item TAGGED to the symbol (name-matched or not) stamped from the previous session's
  16:00 ET up to c − 10 minutes. All clean items of the symbol within 10 minutes after the first form ONE event
  (stamp = the earliest c). Later items that day are not events.
- **Window.** 09:50:00 <= c <= 15:00:00 ET (in practice the 10:01 to 14:31 batches).
- **Decision minute m_d** = the first 1-minute bar whose start is >= c + 60 seconds (c = 11:01:23 -> bar 11:03).
  **P_dec** = open of the symbol's first actual bar with m_d <= m <= m_d + 4; none -> event dropped and counted.
- **Stamp minute m_s** = the minute containing c. Reference prices: `P_s` = close of the last actual bar with
  m <= m_s − 1; `P_0` = close of the last actual bar with m <= m_s − 36 (the session's 09:30 open if none).
- **Batch-window move (the "reaction", market-adjusted, ATR units):**
  `X = [ln(P_dec / P_0) − beta × ln(SPY_dec / SPY_0)] × P_dec / atr14`. Because one batch covers ~30 minutes, the
  reaction is measured across the whole batch window, not only the 1-3 minutes after the stamp.
  Parts, stored separately: **pre-stamp drift** `D = P_0 -> P_s` and **post-stamp reaction** `R = P_s -> P_dec`.
- **beta** = OLS slope of the symbol's daily close-to-close returns on SPY's over the prior daily bars in the pack
  (>= 30 bars, else 1.0), clipped 0.2-2.5.
- **Direction** side = sign(X). **Size** |X| >= 0.10 ATR (bucket S1: 0.10-0.20; S2: >= 0.20). The typical next-hour
  RANGE at 11:30 is 0.23 ATR (KQ-01), so 0.10 net in ~37 minutes is a clear move. Events with |X| < 0.10 are
  "headline only" rows (descriptive, section 7).
- **Headline class** (first match in this order, case-insensitive, on the headline; multi-item events take the
  highest class present). Fixed now; no edits after outcomes:
  1. EARN: `results|earnings|guidance|outlook|forecast|preliminary|raises full|lowers full|revenue|quarter`
  2. MNA: `acqui|merger|to be acquired|takeover|tender offer|buyout|stake in|divest|spin-off|spin off|to buy `
  3. OFFER: `offering|private placement|convertible|notes due|prices \$|pricing of|at-the-market|buyback|repurchase`
  4. FDA: `fda|phase [1-3i]|clinical|trial|topline|approval|clearance|ema |chmp|data readout|study`
  5. LEGAL: `lawsuit|class action|subpoena|investigation|probe|sec charges|recall|settle|antitrust|doj`
  6. ANALYST: `price target|upgrade|downgrade|initiates|coverage|maintains|reiterates|rating|outperform|overweight|underweight`
  7. DEAL: `contract|award|order|agreement|partnership|collaborat|launch|selected|wins|signs|license|supply|expands`
  8. OTHER: everything else.
  Class sets used in the grid: **ALL** (1-8); **HARD** = 1-5 + 7; **ANALYST** = 6.

## 5. Control (exact)

For each event (symbol i, session s, m_d, X_i) the candidates are symbols j with ALL of:
- j in U that session, not an earnings symbol-session, j != i;
- **no item tagged to j** (name-matched or not) from the previous session's 16:00 ET to this session's 16:00 ET;
- **feed-covered:** at least 1 item tagged to j in the 30 calendar days before the session;
- X_j computed over the IDENTICAL clock window (same m_s − 36, m_s, m_d, own P_dec rule), sign(X_j) = sign(X_i),
  and `0.8 <= |X_j| / |X_i| <= 1.25`;
- same per-session tercile of `dv_med20` and of `atr14 / prev_close` (terciles over that session's U).
The **5 nearest** by | |X_j| − |X_i| | are taken (ties: symbol A-Z); fewer than 5 -> all; none -> the event is
dropped and counted (no widening). Control outcome = mean over the matched controls. A control can serve several
events. "No headline in this feed" is not "no news" (Benzinga items are gone): any contamination pulls the excess
toward zero, stated as a caveat. Volume is deliberately NOT matched in the primary (more volume is part of what a
headline does); section 7 has the volume-matched check.

## 6. Outcomes, costs, the one trade form

- **Carry** for horizon h in {5, 15, 30, 60 minutes, CLOSE}: exit price `P_h` = close of the last actual bar with
  m <= m_d + h − 1 (CLOSE: m <= 384, the 15:54 bar; all 60-minute windows end by 15:35).
  `raw_h = side × ln(P_h / P_dec)`; `adj_h = side × [ln(P_h / P_dec) − beta × ln(SPY_h / SPY_dec)]`.
  Reported in bp and in ATR units (× P_dec / atr14). **Primary = adj in ATR units.**
- **Excess** `e_h = adj_h(event) − mean adj_h(its controls)`. Per-session mean of e_h -> mean over sessions,
  day-clustered t (`mcf/analytics/robust.py day_t`), w/o best day, w/o top 2 days, best-day share, n, sessions.
- **Costs (stated with every after-cost number, in bp and R).** Round trip, market in and market out:
  LR8 (`mcf.costs`: entry 1 bp + market exit max($0.01, 1 bp) + SEC / TAF / CAT fees) and the stricter
  **LR8-strict = 2 × (1 cent + 1 bp) + 1.4 bp** used by explorer B14; the gate uses LR8-strict. Measured spread
  proxy shown next to it: median (high − low) / close of the 1-minute bars m_d − 10..m_d − 1 (half of it per side).
  The after-cost number is the EVENT's own carry minus cost (the excess is not tradable; no hedge cost is charged
  on adj, so raw after cost is the honest trade number).
- **One trade form T1 (engine label: "KH-02 bar-return event study with costs" — not the MCF backtest engine, not
  Live):** enter at P_dec in the direction of X; 1R = 0.25 × atr14 (PROT-27 standard); stop at 1R checked on
  1-minute highs / lows from bar m_d (stop first, gaps through filled at the bar open), stop fill costed
  max($0.02, 4 bp) more; no target; time exit at the 60-minute price P_60; LR8-strict costs. R = net move / 1R.
  Scored on the primary cell's events and on each finalist's (with its own horizon as the time exit); the same
  for the matched controls as reference.

## 7. Grid (counted) and the primary test

**Primary cells: 2 sizes × 4 horizons × 3 class sets = 24** (follow direction only).
- size: |X| >= 0.10 ; |X| >= 0.20 ATR
- horizon: 15 ; 30 ; 60 minutes ; CLOSE
- class set: ALL ; HARD ; ANALYST
Statistic in every cell: mean per-session excess e_h (adj, ATR units) and its day-clustered t.

**THE PRIMARY TEST (P0):** class ALL, |X| >= 0.10 ATR, h = 60 minutes, excess over the matched control,
market-adjusted, ATR units, one-sided (follow), day-clustered t. Everything else is secondary.

**Secondary / descriptive (no gate, cannot become finalists): 17 rows.**
- D1-D8 each single headline class at P0's size and horizon.
- D9 h = 5 minutes at P0 (is it all in the first bars?).
- D10 long events / D11 short events / D12 short events on ETB names, at P0.
- D13 "headline only": all first-headline events with |X| < 0.10, side = sign(X), vs same-minute no-news names in
  the same |X| band (does a headline without a move mean anything?).
- D14 volume-matched control: as section 5 plus the same per-session tercile of the turnover ratio
  (share volume 09:30..m_d − 1 × P_dec ÷ dv_med20; a same-clock RVOL would need bar history before 04-29).
- D15 earnings symbol-sessions at P0. D16 decision delayed by 5 minutes (m_d + 5; aggregator-lag check) at P0.
- D17 "fresh" split: P0 events by the share of |X| made in the last 10 minutes before m_d (>= 50% vs < 50%),
  each half against its own controls.
Plus trade form T1 (1) and capture (2 counts, section 8). A cell with large NEGATIVE t is reported as a "fade
lead", post-hoc, needing its own pre-registration; it cannot pass here.
**Total configurations this run: 24 primary + 17 descriptive + 1 trade form + 2 capture = 44.** Any addition is
logged "post-hoc" and cannot be a finalist. News-family count after the run: 147 + 44 = 191.

## 8. Move Hunt capture

- **Catalogue rebuild** (definition: `research/bdi/moves/moves.py` docstring, v1): names with 20-day average
  dollar volume >= $95M among all symbols passing the section 3 price / ATR floors (not only lab stocks); decision
  points = every 5-minute close **from 09:50** to 15:00; move = decision close to max high (long) / min low (short)
  of the next 90 minutes of 1-minute bars, capped 15:55, in atr14 units; best decision per symbol-side; catalogue =
  top 25 long + top 25 short per session. Check: on the 38 sessions of `research/bdi/moves/moves.csv` the rebuilt
  lists must share >= 60% of names with the stored `all` set (stored set includes pre-09:50 decisions); below that
  the capture part is INFRA.
- **C1 recall.** A catalogue move (symbol, side, extreme time t_x, size M) is *headline-flagged* when the symbol
  had a first-headline event (any |X|, any class, non-earnings) with m_d < t_x and the move still to come,
  side × (extreme − P_dec) / atr14, is >= 0.5 × M ("before the bulk of the move"). Reported: flagged / 50 per
  session (mean, day t vs the base rate below), also direction-matched for |X| >= 0.10 events (side = move side).
- **C2 precision.** Label for any (symbol, m_d): forward 90-minute move from P_dec (capped 15:55), either side, in
  ATR units >= that session's 25th-ranked catalogue move on that side. Precision = share of events with label 1;
  base rate = the same share for no-news, feed-covered, catalogue-universe names at the same m_d; and for the
  matched controls. Lift = precision / base rate per session, mean and day-clustered t. Shown for headline-only
  and for |X| >= 0.10 events, and the R of T1 on flagged names. Capture is descriptive: no verdict hangs on it.

## 9. Splits, stages, freeze rule

| block | sessions | use |
|---|---|---|
| warm-up | 2026-04-29..05-12 (10) | feed coverage only, never scored |
| DEVELOPMENT | 2026-05-13..09-30 (97 before exclusions) | all 44 configurations |
| purge | 2026-10-01..10-05 (3) | never scored (also the bar-tier break) |
| HOLDOUT | 2026-10-06..12-24 (57; 53 after half-days / short packs) | scored ONCE |

Stage 1 build (news pull, event + control tables; the holdout outcome columns are written to a separate file no
one opens). **Stage 2 stamp-lag check FIRST, on DEV, with no forward outcome** (section 11, items 1-3). Stage 3
DEV scores. Stage 4 skeptic. Stage 5 freeze: finalists + the holdout script committed and pushed. Stage 6 ONE
holdout run.
**Freeze rule.** DEV bar for a cell: day t >= 2.52 (= sqrt(2 ln 24)), excess > 0 without the top 2 days, best-day
share < 50%, >= 150 events on >= 40 sessions. Finalists = the up to 3 passing cells with the highest day t (at
most one per class set). P0 is ALWAYS scored on the holdout. If no cell passes, the holdout is scored once on P0
only. Holdout tests k = 1 + finalists other than P0 (<= 4). Descriptive rows D1-D17, T1 and capture are run on the
holdout in the same single pass for the frozen cells only.

## 10. Pass bars and verdict

Multiple-testing bar: day-clustered t >= max(1.5, sqrt(2 ln N)); N = 24 on DEV (2.52), N = k on HOLDOUT
(k = 1, 2, 3: 1.50; k = 4: 1.67). A cell **PASSES on the holdout** only if ALL hold:
1. excess e_h > 0 with day t >= the bar;
2. excess > 0 without the best day AND without the top 2 days; best-day share < 50%;
3. the event's own RAW carry minus LR8-strict cost > 0, and T1 avg R after costs > 0 (both with w/o-best-day > 0);
4. same sign on DEV and HOLDOUT; >= 100 holdout events on >= 30 sessions;
5. not explained by stale stamps: the excess is still > 0 on D16 (5-minute delay).

- **PASS:** P0 or a finalist meets 1-5. Output = a backlog PROPOSAL only (mechanism + this evidence); nothing applied.
- **PROMISING:** conditions 1, 2 and 4 hold but 3 or 5 fails (real carry, too small for costs or lag-sensitive);
  or holdout excess > 0 with day t >= 1.5 below the bar. Named next step required.
- **FAIL:** otherwise ("a headline adds nothing to an equal move"). Still report what is salvageable (class,
  side, capture lift).
- **INFRA (no verdict):** fewer than 60 scored DEV or 30 scored HOLDOUT sessions; fewer than 300 DEV events at P0;
  more than 30% of P0 events without a control; stamps not reproducible against the stored log (> 2% of shared
  ids differ); or item availability after the batch cannot be bounded.
- **Minimum detectable effect (analysts fill BEFORE any event mean is printed):** T = scored sessions per block;
  sd = standard deviation of the per-session mean excess (first estimate from control-vs-control placebo pairs);
  MDE at 80% power, one-sided 5% = 2.49 × sd / sqrt(T), in ATR units, bp and R (÷ 0.25). State whether an excess
  of the size of the round-trip cost is visible at all; if MDE > 2 × cost in ATR units the run says "underpowered".

## 11. Timestamp-honesty and skeptic checklist (separate pass; its numbers win)

1. **Is the move done before `created_at`?** Share of |X| made before the stamp (D / X); share of events whose
   busiest 5-minute volume bar of the session-so-far is > 5 and > 30 minutes before the stamp; time of the largest
   1-minute |return| relative to c. No forward data. Compare with NEWSMID's 46%.
2. **`updated_at` and re-pull.** Any item with updated_at != created_at; same ids / stamps as the stored
   2026-12-01..12-24 log; items appearing only in one of the two.
3. **Aggregator lag.** Stored log `fetched_at − created_at` (smallest seen 2.4 minutes): is m_d (c + 1 minute)
   reachable? Read P0 next to D16 (+5 minutes). Does the same story exist earlier (same URL / headline on another
   symbol or an earlier batch)?
4. **Look-ahead.** Controls need "no item until 16:00" (uses later news by design, both for cleanliness): re-score
   P0 with controls defined by "no item up to m_d" only. P_dec needs a bar within 5 minutes; tercile cut points
   and ATR use prior days; the session's own daily bar excluded; UTC -> ET across the November DST change.
5. **Matching quality.** Mean |X|, ATR%, dollar volume, price, m_d and D / X of events vs controls; placebo:
   control-vs-control excess must be ~0 (day t inside ±1.5).
6. **Universe.** December-2026 name list on May-September sessions (survivorship); the 2-year history tier holds
   almost no dead names; DEV vs HOLDOUT is also a bar-tier change.
7. **Wrong-company tags, duplicates.** 100 random events read by eye (headline vs company; class correct?);
   error rate reported; classes are NOT edited afterwards.
8. **One-day / one-name carry.** Best day, top 2 days, top 5 symbols' share of the total; lumpy batches
   (11:01 / 14:01): excess per batch hour.
9. **Costs.** LR8 vs LR8-strict vs spread proxy by price bucket; T1 stop fills on 1-minute bars (same-bar stop
   and exit: stop first).
10. **Multiple testing.** 44 configurations this run (24 gated), family 191; only <= 4 cells meet the holdout.
11. **Holdout hygiene.** One run, script hash in the report, any crash before output logged.

## 12. What this study will NOT do

No sentiment / polarity model, no language model on headlines, no day-type switch, no stop / exit / sizing tune,
no change to any setup, no re-look at the holdout, no entries before 09:50. A PASS only proposes a backlog card.
