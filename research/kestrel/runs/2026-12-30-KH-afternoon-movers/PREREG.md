Educational only — not financial advice

# KH-05 Afternoon movers from the 12:00 state — PRE-REGISTRATION

Run 2026-12-30 KH, lane H (Move Hunt), area KH-05. Written 2026-12-30 about 20:50 ET (market closed), committed
and pushed BEFORE any outcome is scored. RESEARCH ONLY: no setup, exit, config, rule or account is changed.
Prior work, dedup and data plan: `DISPATCH.md` in this folder. Template: `../2026-12-30-KH-repeat-movers/` (KH-04).

**In plain words.**
1. At 12:00 ET we rank every liquid stock and keep 50. How many of the afternoon's 50 biggest movers (25 up, 25
   down, best 90-minute move from 12:00 on) are in that list, compared with a list made from what was already
   known at 09:50?
2. Three plainer lists must also be beaten: random, "volatile liquid names" (known before the open) and "the
   names that ranged most this morning". Otherwise the result is only "volatility predicts volatility".
3. Direction is asked once: do the 50 ranked names continue or reverse their 09:50-12:00 move into the close?
   The honest prior is "neither" (every direction test in this family has failed).
4. One decision time (12:00). 48 configurations are fixed below: 6 gated cells, 35 descriptive rows, 2 trade
   forms, 5 capture rows. ONE primary test per lane. "No lift" is a valid result.

**Configurations scored so far = 0.** Looked at before this file: KH-04's PREREG / BUILD / NOTES / skeptic reports
and code, the DISPATCH of this run (which read decision-time COUNTS of the stored catalogue only), the late-day
PREREG's FOMC date list, the header of KH-04's half-spread table. No afternoon list, no afternoon membership
rate, no recall and no forward return after 12:00 has been computed or read by anyone.

## 1. Question, mechanisms, prior

**Question.** Decision time 12:00:00 ET. (WHO) Does a walk-forward logistic ranker on facts known at 12:00 put
more of the afternoon's 50 movers into a 50-name list than the same ranker on the nine 09:50 facts of KH-04,
and than three plain baselines? (WHICH WAY) From the 12:01 open to 15:55, do the ranked 50 move, SPY-hedged, in
the direction of their 09:50-12:00 move or against it, relative to matched names with an equal morning range?
(TRADE + CAPTURE) How many afternoon movers are flagged in advance, and what is the R after costs if the
direction cell is real?

**Mechanisms (each can fail).**
- *M1, information arrives during the morning.* Volume and range above a name's own clock-time norm between
  10:00 and 12:00 mark an order or news still being worked; such names keep moving after lunch.
  Falsified if the 12:00 ranker adds less than 2 points of recall@50 over the 09:50 facts (cell A1), or adds it
  only among names already on the morning list (A5 <= 0).
- *M2, volatility clusters inside the day.* A name that ranged wide all morning ranges wide in the afternoon.
  True but uninteresting: if the morning range alone matches the ranker (A2 below its floor) the result is
  worded "the afternoon list is this morning's movers" and is not a PASS.
- *M3, the afternoon has its own clock.* Scheduled 14:00 events change who moves. Tested only as a named split
  (FOMC sessions), never as a switch.
- *M4, direction (two rival stories, registered two-sided).* Continuation: institutional orders are worked
  through the day. Reversal: the lunch fade of the morning move (backlog `wi-lunch-reversal`).
  Both falsified if the hedged, control-adjusted move sits within noise of zero, exists only unhedged, or flips
  sign between DEV and HOLDOUT.
- *Condition known at decision time (C3-MECH):* bars that START at or before 11:59, prior sessions' daily bars.
  No day-type switch, no news, no fund-shock feature, no catalogue-history flag.

**Prior (numbers and files in DISPATCH.md part 2).** 09:50 ranker: 23.7% of the day's movers in 50 names on the
holdout (KH-04, base 4.0%). Late-day rules at 14:00+: 3-12x base precision, no direction, all lose to random
bars. Direction at noon: pmdir_1127, B5, BDI1028-LLS, PMDRIFT, ASYMREV1, RANGEX1 all FAIL. Only 7-11% of
whole-day top-25 moves are decided at or after 12:00, so this is a measurement of a second list.

## 2. Data and source labels

| item | source label | note |
|---|---|---|
| 1-min bars to 2026-10-05 | **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10` release assets) | all of DEV + the first 88 HOLDOUT sessions; survivor-biased tier (names only while in the stored packs); the packs are themselves a trailing-volatility screen |
| 1-min bars from 2026-10-06 | **Live session bars** (`bars-2026-10` .. `bars-2026-12`) | the last 53 HOLDOUT sessions; always shown apart |
| Daily bars | built from the 1-min packs (09:30-15:59) | no `1day` pack opened |
| Stored catalogue | `research/bdi/moves/moves.csv` (Live Move Hunt catalogue) | names-only overlap count at build; rates only in the holdout pass (its dates are HOLDOUT dates); rows after 2026-12-23 never read |
| Borrow flag, fund class | `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` | December 2026 snapshot, undated: caveat; unknown class = not shortable, not leveraged (counted) |
| Earnings days | `research/earnings_cal_1222/earnings_calendar.csv` | from 2026-04-29 only: a holdout-pass cut, NOT a model feature (DISPATCH listed it among the facts; it cannot be fitted on DEV) |
| Midday half-spreads | `../2026-12-30-KH-repeat-movers/skeptic_costs/04_half_spread_table_{dev,holdout}.csv`, column `hs_x` | Alpaca SIP quotes sample at 11:21:00 on KH-04 repeat names, by price bucket x dollar-volume third; a cost input, not an outcome |

Every number is a **bar study** on those tiers: not Live trades, not a 2-year backtest. Alpaca requests planned
by builder and analysts: 0. Footer check before any read: min(ts) >= 2025-03-01. `bars2y-2024-*` is not used.
The locked block 2024-11-01..2025-02-28 is never read, also not for look-backs (histories start 2025-03-03).

## 3. Sessions and split (by date only)

Good session = a pack session not in the fixed exclusion list (2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27,
2026-12-02, 2026-12-15, 2026-12-24) that passes KH-04's FULL test (SPY >= 385 one-minute bars and >= 2,000
symbols with a bar after 15:00). Trailing windows count good sessions only.

| block | dates | good sessions (KH-04 build; the builder recounts) | use |
|---|---|---|---|
| warm-up | 2025-03-03..2025-04-04 | 25 | ATR14, ADV20, 20-session clock-time norms; never scored |
| **DEV** | 2025-04-07..2026-05-21 | 280 | |
| - DEV-fit | 2025-04-07..2025-08-29 | 100 | fits the rankers |
| - inner purge | 2025-09-02..2025-09-08 | 5 | not scored |
| - DEV-score | 2025-09-09..2026-05-21 | 175 | scores EVERY cell of lanes A, B and C |
| purge | 2026-05-22..2026-05-29 | 5 | never scored |
| **HOLDOUT** | 2026-06-01..2026-12-23 | 141 (88 + 53 by tier) | scored ONCE, rankers refitted on all 280 DEV sessions |

- **Honest status of the holdout.** Its sessions were scored once each by KH-02, KH-03 and KH-04 for other
  targets (news drift, crypto lead, the 09:50-anchored list). No afternoon-list statistic has been read on them.
  They are "unread for this target", not virgin: general facts learnt there (no direction; who-moves works)
  shaped this design.
- **No untouched tail is used.** Packs exist for 2026-12-28..12-30 (3 sessions); they are reserved for other
  areas' forward re-scores and are too few for a verdict. The window ends at 2026-12-23. A forward re-score of
  any lead found here needs its own pre-registration on sessions from 2026-12-28.
- The shock stretch 2025-04-07..04-11 lies in DEV-fit only (row DA10 refits without it).
- FOMC sessions (fixed list: late-day's dates + 2026-12-09): DEV-score 2025-09-17, 10-29, 12-10, 2026-01-28,
  03-18, 04-29 (6); HOLDOUT 2026-06-17, 07-29, 09-16, 10-28, 12-09 (5). Too few for any verdict: descriptive.

## 4. Universe, lists, target (all fixed now)

**Eligible name E12(s).** KH-04's E(s) unchanged (in the pack; >= 20 prior daily bars; prior close >= $5;
atr14 / prior close >= 1%; adv20 >= **$75M minute-built**, which equals the stored catalogue's $95M daily floor
because minute-summed dollar volume is 0.79 of daily; price-break screen |ln(open / prior close)| >= ln 1.5 with
its 14-session hold; 09:50 coverage: >= 15 bars starting 09:30..09:49 and one starting 09:45..09:49) **plus
12:00 coverage:** >= 120 one-minute bars starting 09:30..11:59 and one starting 11:55..11:59. Funds included as
in the stored catalogue. Flags carried, never filters: `lev` (leveraged / inverse fund), `hist_gap`, `shock`,
`fomc`, `tier`, `etb`, `ssr12` (prior session's low <= 0.90 x the close before it, or today's low before the
entry <= 0.90 x prior close).

**Afternoon list AFT (the target).** Catalogue definition `research/bdi/moves/moves.py` v1 as rebuilt by
`build_kh04.py`, anchored at 12:00: decision points every 5 minutes 12:00..15:30; decision price = the close of
the last bar starting before the decision minute (for 12:00: the 11:59 bar); move = to the best high (up) / low
(down) of bars starting in the next 90 minutes, capped at the 15:54 bar, >= 5 bars in the window; in atr14
units; per name and side the best decision point; **top 25 up + top 25 down among E12(s)**.
- **y = 1** if the name is in either top 25 (a name on both sides counts once). Why this target: it is the
  09:50-anchored list of OV-06 / KH-04 moved to 12:00, so recall numbers are comparable; ATR units keep cheap
  and dear names on one scale; 90 minutes is the catalogue's own horizon.
- **y_pct** (cell A4, the stale-ATR check): the same with moves ranked in % of the decision price.
- **y_net** (row DA14, descriptive): top 25 up + 25 down by the move from the 11:59 close to the last close at
  or before 15:54, in atr14 units.
- **Seam rule.** Every label price except the decision reference comes from bars starting at or after 12:00; a
  move that began at 11:30 and is still running is a feature, never part of the label.

**Morning list AM (known at 12:00; for "fresh vs carried" only, not a ranker feature).** Same definition with
decision points 09:50..11:30 and every window capped at the 11:59 bar; top 25 per side among E12(s).
*Carried* mover = y = 1 and on AM (either side); *fresh* mover = y = 1 and not on AM.
**Whole-day list DAY (descriptive, DA7).** Same definition, decision points 09:50..15:30, top 25 per side.

**Overlap check (names only, at build).** Of the stored catalogue's rows decided at or after 12:00 on common
sessions to 2026-12-23, the share whose name is in AFT's top 25 of that side. Below 55%: every sentence relating
AFT to the Live Move Hunt catalogue is INFRA and results are worded "rebuilt afternoon list" only.

## 5. Features and rankers

Every feature uses bars starting <= 11:59 of the session and prior good sessions only; each is turned into its
percentile rank among E12(s) that session (0-1); missing -> 0.5, counted. All are direction-free.

**F9, the 09:50 facts (KH-04's nine, unchanged):** `atr_pct`, `ladv`, `prng`, `rr5`, `pdv`, `gap`, `or20`,
`rvol20`, `fo20`.

**F12, the 12:00 facts (c = the 11:59 close; "norm" = the name's mean of the same quantity over the prior 20
good sessions):**
1. `rng_am` = (high − low of 09:30..11:59) / atr14.
2. `rrng_am` = that range / its norm (range so far against the name's own clock-time norm).
3. `rng_60` = (high − low of 11:00..11:59) / atr14.
4. `rng_30` = (high − low of 11:30..11:59) / atr14.
5. `rvol_am` = volume 09:30..11:59 / its norm.
6. `rvol_60` = volume 11:00..11:59 / its norm.
7. `vshare_60` = volume 11:00..11:59 / volume 09:30..11:59.
8. `mv_open` = |c − 09:30 open| / atr14.
9. `mv_950` = |c − last close before 09:50| / atr14.
10. `mv_pc` = |c − prior close| / atr14.
11. `dist_ext` = min(day high − c, c − day low) / atr14.
12. `vwap_dist` = |c − VWAP of 09:30..11:59| / atr14.

**Rankers.** Plain logistic regression of the target on the listed features, one row per eligible name-session,
L2 with C = 1.0, no search, no interactions, no re-weighting (KH-04's `fit_lr`). Every ranker is REFITTED on the
target it is scored on, on the same rows, so no baseline is handicapped (KH-04's weak-baseline lesson).
- **R1200** = F9 + F12 (the 12:00 state: everything known at 12:00).
- **R950** = F9 only (baseline 3: the 09:50 state carried forward to the afternoon target).
- **BCLK** = `atr_pct`, `rr5`, `ladv` (baseline 2: clock-and-ATR, known before the open).
- **BMOV** = `rng_am` alone, ranked directly, no fit (baseline 4: "already moving").
- **Random** (baseline 1) = 50 / names in E12(s), analytic.
DEV: fitted on DEV-fit, scored on DEV-score. HOLDOUT: refitted on all 280 DEV sessions; coefficients written and
hashed at the freeze. recall@K = today's movers among the K highest-scored names / today's movers (ties A-Z).
A WHO cell's value = the per-session PAIRED difference in recall, in percentage points.

## 6. WHICH WAY event, control, outcome; trade form

- **Event** = a name in the top 50 of R1200 on a scored session (DEV: the DEV-fit ranker on DEV-score sessions;
  HOLDOUT: the frozen ranker). **Side** = sign(c − last close before 09:50), the raw 09:50-12:00 move; zero ->
  dropped, counted.
- **Entry P_e** = the open of the name's first bar starting 12:01..12:05 (none -> dropped, counted); SPY at the
  same minute. **Exit (CLOSE)** = the close of the last bar starting <= 15:54; needs a bar starting 15:50..15:54.
- **Outcome.** `adj = side x [ln(P_x / P_e) − beta x ln(SPY_x / SPY_e)] x P_e / atr14` (beta as KH-04: 60 prior
  good sessions, >= 30 else 1.0, clipped [−3, 4]); raw = the same without the SPY term. + = continuation.
- **Matched control.** Names in E12(s) outside the top 50, valid entry and exit, same per-session quintile of
  `rng_am` and same tercile of `atr_pct`; the 5 nearest by |mv_950| (ties A-Z); fewer than 5 -> all; none ->
  the event is dropped and counted. The control takes the EVENT's side: **excess e = adj(event) − mean(side_i x
  hedged move of j)**. This removes what that side earned that afternoon in names with an equal morning range.
  Matching is done by analyst B with KH-04's matcher code on builder columns (the top 50 is not known at build).
- **Statistics (every row of every lane).** n, sessions, mean of per-session means, w/o best day (highest day
  dropped), w/o top 2 days, best-day share, day-clustered t (`mcf/analytics/robust.py day_t`), and next to it
  **carry t** = the same mean with a Newey-West variance, 5 session lags (KH-04's skeptic found plain day t about
  1.2-1.4 times too big for who-moves rates).
- **Trade form** — engine label **"KH-04 bar-return event study with costs", 12:01 entry** (the same engine code;
  not the MCF backtest engine, not Live; no new simulator). One trade per event at P_e; 1R = 0.25 x atr14; stop
  1R on 1-minute highs / lows from the entry bar (stop first; gap through -> the bar open; stop fill costed
  max($0.02, 4 bp) more); no target; time exit at CLOSE. **T-CONT** trades the side; **T-REV** the opposite.
  Long and short always apart; a short counts only when `etb` and not `ssr12` (all shorts shown beside). Costs
  with every number, in bp and R: **LR8** (`mcf.costs`), **LR8-strict** = 2 x (1 cent + 1 bp) + 1.4 bp, and
  **at the quote** = LR8 + 2 x `hs_x` of the row's price bucket x dollar-volume third (the 11:21 sample; 12.3 bp
  mean quoted spread on the holdout; extrapolated to 12:01 and to the exit, stated with every use). KH-04
  measured that bar studies under-charge about 3 times on this universe: the at-the-quote line is the one read.

## 7. Configurations (counted): 48

### Lane A — WHO (5 gated + 24 descriptive = 29)

| # | cell | per-session value | side | size floor |
|---|---|---|---|---|
| **A1 = P0-WHO** | 12:00 state over the 09:50 state | recall@50(R1200) − recall@50(R950), target y | > 0 | **+2.0 points** (one more mover a session in 50 names) |
| A2 | over "already moving" | recall@50(R1200) − recall@50(BMOV) | > 0 | +1.0 point |
| A3 | over clock-and-ATR | recall@50(R1200) − recall@50(BCLK) | > 0 | +2.0 points |
| A4 | % label | A1 with both rankers refitted on y_pct | > 0 | > 0 |
| A5 | fresh names | recall@50 counted over FRESH movers only, R1200 − R950 (sessions with >= 5 fresh movers) | > 0 | > 0 |

Descriptive (no gate; none can become a finalist or produce a verdict):
DA1 levels: recall@50 and precision@50 of R1200, R950, BCLK, BMOV, random; the coefficient tables (1) /
DA2 A1 at recall@25, @100, @200 (3) / DA3 KH-04's FROZEN 09:50 weights (`frozen/ranker_coefs.json`, ranker B,
fitted on the morning target) scored on y, against R950 and R1200 (1) / DA4 F12 alone against R950 (1) /
DA5 single-feature recall@50: `rvol_am`, `rng_60`, `mv_950` (3) / DA6 share of the afternoon 50 that are carried
vs fresh, recall@50 on carried movers, and P(y) for AM members vs others; the same share against KH-04's
09:50-anchored list (2) / DA7 the afternoon list inside the whole day: share of AFT's 50 on DAY's top 25 of the
same side, median move in ATR and % (AFT vs DAY), share of AFT's best decision points at 12:00-13:55 vs 14:00+ (1) /
DA8 A1 on FOMC sessions vs others (1) / DA9 A1, A2 without leveraged and inverse funds (1) / DA10 A1 with the
rankers refitted without 2025-04-07..04-11 (1) / DA11 holdout pass only: A1, A2, A5 by bar tier (1) / DA12 A1
without `hist_gap` rows (1) / DA13 recall@50 of up-movers and of down-movers apart (1) / DA14 A1 on y_net (1) /
DA15 holdout pass only: A1 for names inside vs outside an earnings window (1) / DA16 holdout pass only: share of
the STORED catalogue's rows decided at or after 12:00 found in the top 50 of R1200 vs R950 (1) / DA17
survivorship: P(y) and A1 for names absent from the last 20 packs vs survivors, DEV (1) / DA18 A1 on the $95M
minute-built floor (1) / DA19 robustness, not a learner comparison: A1 with BOTH rankers as KH-04's one fixed
tree setting (300 trees, rate 0.05, 15 leaves, min leaf 200); only the difference is reported (1).

### Lane B — WHICH WAY (1 gated + 11 descriptive = 12)

| # | cell | per-session value | side | size floor |
|---|---|---|---|---|
| **B1 = P0-WAY** | top 50 of R1200, 12:01 open to CLOSE | excess e (ATR) | two-sided | **\|e\| >= 0.05 ATR** (= 0.20R, about one at-the-quote round trip) |

Descriptive: DB1 continuation share (adj > 0) vs 50% and vs the control (1) / DB2 90-minute horizon (exit =
last bar starting <= entry + 89) (1) / DB3 own hedged and own raw move, no control (1) / DB4 control signed by
its OWN morning move (is any lean universe-wide rather than special to the ranked names) (1) / DB5 by tercile of
`mv_950` (1) / DB6 morning-up vs morning-down events (1) / DB7 without leveraged and inverse funds (1) / DB8
FOMC sessions vs others (1) / DB9 holdout pass only: by bar tier (1) / DB10 entry at the open of the first bar
starting 12:05..12:09 (1) / DB11 for names that DID make the afternoon list: share whose list side equals the
morning side (conditions on the outcome; description of the target only) (1).
No second direction cell, no grid, no SPY-direction, leader / laggard basket or failed-morning cut (settled:
pmdir_1127, BDI1028-LLS, B5).

### Lane C — TRADE FORM + CAPTURE (2 trade + 5 capture = 7)

| # | row | what |
|---|---|---|
| **C1 = P0-TRADE** | T-DIR | the trade form in the direction B1 fixes (T-CONT if B1's DEV mean > 0, else T-REV); avg R per session after LR8-strict and at the quote; long / short apart |
| C2 | the other direction | printed on DEV only, as the cost of trading the list the other way |
| K1 | flagged in advance | share of the afternoon 50 in the top 50 / 100 / 200 of R1200, against R950, BMOV, BCLK, random; movers a session |
| K2 | precision | movers among the top 50 vs the base rate |
| K3 | side | of flagged movers (y = 1 in the top 50): share whose afternoon move is on the morning side, vs the same for unflagged movers |
| K4 | what is left to take | flagged movers: the move from the 12:01 open to the best price of their list move, median in ATR and R, next to the three cost lines in R |
| K5 | tradability of the top 50 | LR8 / LR8-strict / at-the-quote cost in bp and R, `ssr12` share, `etb` share, `lev` share, price median, vs all of E12(s) |

**Reconciling DISPATCH ("a trade form only if the direction cell clears its bar") with three parallel analysts:**
on DEV analyst C prints both directions (C1, C2; 2 configurations) as a costed measurement. A trade form becomes
a CANDIDATE, and is scored on the holdout, only if B1 clears its DEV bar; otherwise no holdout R is computed.
Analyst C also re-implements A1 and B1 with its own code (A1 within 0.3 point, B1 within 0.002 ATR and n within
1%, else stop and reconcile before the freeze); a rebuild is not a new configuration.

**Total: 29 + 12 + 7 = 48 configurations** (6 gated cells + 35 descriptive + 2 trade + 5 capture). DISPATCH's
"about 12" = the 6 gated cells, the 2 trade forms and 4 named splits. Anything added later is labelled
"exploratory, post-hoc", counted, and cannot be a finalist. Nothing is re-windowed or re-thresholded.

## 8. Pass bars, freeze, verdicts

**t bars (day-clustered t; the carry t must clear the same bar wherever a bar is applied).**
- **DEV bar: 2.79** = sqrt(2 ln 49): all 48 configurations, the two-sided B1 counted twice.
- **HOLDOUT bar: 2.04** = sqrt(2 ln 8): the 8 holdout tests (A1-A5, B1 twice, C1). All 6 gated cells are ALWAYS
  scored on the holdout; there is no finalist selection.
- Any other holdout row is description: a surprise there needs |t| >= max(3.2, sqrt(2 ln rows printed)) and is
  a lead for a new pre-registration, never a result.

**WHO — only A1 can produce a WHO verdict. Conditions:**
- W1. HOLDOUT A1 >= +2.0 points with t >= 2.04; DEV-score A1 > 0 with t >= 2.79.
- W2. HOLDOUT A1 > 0 without the best day and without the top 2 days; best-day share < 50%.
- W3. HOLDOUT A1 > 0 on both bar tiers.
- W4. More than volatility: HOLDOUT A2 >= +1.0 point with t >= 2.04 and A3 >= +2.0 points with t >= 2.04; both
  > 0 on DEV-score.
- W5. Not units or composition: A4 > 0 on DEV-score and HOLDOUT; DA9's A1 > 0 on the HOLDOUT.
- W6. Fresh names: HOLDOUT A5 > 0 with t >= 2.04.

| WHO verdict | rule |
|---|---|
| **PASS** | W1-W6 all hold. Output = a backlog PROPOSAL only (a 12:00 who-moves list / feature set for Move Hunt and Kestrel-M), with this evidence and the direction result beside it |
| **PROMISING** | W1, W2 and W3 hold and at least one of W4, W5, W6 fails. Worded by what failed: W4 "the afternoon list is this morning's movers"; W5 "units / funds"; W6 "carried names only". A named next step is required |
| **FAIL** | any of W1, W2, W3 fails. If A1 > 0 with t >= 2.04 on the holdout but below +2.0 points: "FAIL — real but too small for a 50-name list" |

A2-A5 and every descriptive row are conditions or description; none of them can turn a FAIL into anything else.

**WHICH WAY — only B1. Conditions:**
- Y1. DEV-score |t| >= 2.79; HOLDOUT e has the DEV sign with |t| >= 2.04.
- Y2. HOLDOUT: same sign without the best day and without the top 2 days; best-day share < 50%.
- Y3. HOLDOUT: same sign on both bar tiers; own hedged move (DB3) has that sign with |t| >= 1.5; own raw move has
  that sign.
- Y4. Size: HOLDOUT |e| >= 0.05 ATR.

| WAY verdict | rule |
|---|---|
| **PASS** | Y1-Y4 all hold |
| **PROMISING** | Y1, Y2, Y3 hold and Y4 fails (a real lean, smaller than costs). A named next step is required |
| **FAIL** | anything else. If the DEV part of Y1 fails, B1 is still scored on the holdout as registered but the verdict is FAIL whatever the holdout shows |

**TRADE — only C1.**
- If the DEV part of Y1 fails: **FAIL ("no direction to trade")**; no holdout R is computed; K1-K5 are still
  reported on both blocks as measurements.
- Otherwise C1 is scored once on the holdout in the frozen direction. T1: avg R after LR8-strict >= +0.05R with
  t >= 2.04 and > 0 on DEV-score. T2: avg R at the quote > 0. T3: > 0 after LR8-strict without the best day and
  without the top 2 days; best-day share < 50%. All on one and the same side (long, or short with `etb` and not
  `ssr12`). **PASS** = T1-T3 (output = a backlog PROPOSAL with mechanism M4; nothing else). **PROMISING** = T1 and
  T3 hold, T2 fails. **FAIL** = otherwise.

**Run verdict** = the three lane verdicts side by side, WHO first; the headline is the WHO verdict. Lanes are
never averaged. Any use as a gate on proven setups, a sizing tilt or a day-type switch is rule-26 ask-first and
is not proposed.

**INFRA (no verdict for the lane concerned; checked on counts before any score):**
- fewer than 90 DEV-fit, 150 DEV-score or 120 HOLDOUT good sessions (all lanes);
- median E12(s) below 800 names; any scored session without 25 + 25 list names; more than 10% of KH-04-eligible
  name-sessions lost to the 12:00 coverage rule (all lanes);
- A5: fewer than 120 DEV-score or 100 HOLDOUT sessions with >= 5 fresh movers (A5 and W6 only: W6 then counts
  as not met and the best WHO verdict is PROMISING);
- lane B / C: fewer than 6,000 DEV-score or 5,000 HOLDOUT events; more than 10% of top-50 names dropped for a
  missing entry / exit bar or a zero side; more than 20% without a matched control;
- any file with min(ts) before 2025-03-01; any feature that changes when bars starting at or after 12:00, or
  later sessions, are removed (all lanes).

**Minimum detectable effect (printed BEFORE any cell mean).** WHO: sd of the per-session recall@50 difference
between R950 and R950 plus one noise feature shuffled within session; MDE (80% power, one-sided 5%) = 2.49 x sd
/ sqrt(sessions). WHICH WAY: sd of the per-session mean of a control-vs-control placebo (each event's first
matched control against the other four, event's side); MDE the same way, in ATR and R, next to the median
at-the-quote cost in R. If the MDE exceeds 0.05 ATR the run says "underpowered for a tradable lean".

## 9. Builder, analysts, freeze

**Builder** (KH-04 code reused: `build_kh04.py` list / reduce / assemble with the 12:00 anchor and the afternoon
window as parameters, `check_build.py`; scratch `/home/user/kh05-scratch`, under 4 GB). Prints COUNTS only.
Produces, each as a full file + `*_dev.parquet` + `*_holdout.parquet`:
- `universe12*`: one row per E12(s) name-session: ids, block, dev part, tier, flags, F9 and F12 (raw and
  ranked), signed morning moves, AM membership and side; outcome columns: y, y_pct, y_net, best up / down
  afternoon move (ATR, %, decision minute, rank), DAY membership, entry / exit prices and minutes (12:01 and
  12:05 entries; 90-minute and CLOSE exits), beta, hedged and raw moves, trade R long and short (before costs,
  LR8, LR8-strict, at the quote; cost in bp; stop flag).
- `aftlist*` (ranks 1-50 per session and side), `amlist*`, `daylist*`; `sessions.csv`; `build_counts.json`;
  `check_build.json`; `BUILD.md`.
- Checks: INFRA counts; the seam test (packs cut at the 11:59 bar on >= 10 sessions: every feature identical)
  and the later-sessions test; label prices only from bars starting >= 12:00; 0 entries before 12:01;
  independent recomputation of sample rows; the names-only overlap with the stored catalogue; session and
  eligible-row counts before the 12:00 coverage rule against KH-04's BUILD (280 / 141 sessions; 296,363 DEV
  rows); LR8 equal to `mcf.costs`.
**Analysts open only `*_dev` files before the freeze.** A = lane A; B = lane B; C = lane C + the rebuilds. Each
prints its MDE line first, every registered row with the full statistics columns, failures first.

**Freeze** (after the three DEV reports; `freeze_holdout.py` adapted): refits R1200, R950, BCLK and the y_pct
pair on all 280 DEV sessions; writes and hashes the coefficients; records B1's DEV sign and whether C1 runs and
in which direction; writes FROZEN.md with the holdout script's sha256; commit + push; THEN one holdout run ->
HOLDOUT.md. The verdict rules above are final: the freeze cannot re-read or amend them.

**Skeptics (separate passes; their numbers win):** leak (seam at 11:59 / 12:00, trailing norms, entry minute,
locked block, pack price-basis changes), statistics (carry, weak-baseline check DA19, one-day and one-name carry,
tiers, survivorship, multiple testing against all rows printed), costs (LR8 vs LR8-strict vs at the quote; the
11:21 table's fit to 12:01; `ssr12` / `etb` on shorts; a paced GET-only quote sample at 12:01 is allowed to the
costs skeptic only, outside market hours, under 60 requests a minute, counted and disclosed).

## 10. What this study will NOT do

No decision or entry before 12:00 (so none before 09:50). No second decision time (10:30 and the next-60-minute
target stay with KM-08). No learner search (KH-21 / KM-08). No catalogue-history flag, news or fund-shock
feature. No LD1-LD5 or other 14:00-15:30 rule setup; no rebuild of PMDRIFT, CWT46, RANGEX1, ASYMREV1, PMTURN,
RSHOD, WMTU. No SPY direction, sector or leader / laggard test. No range forecast by QLIKE. No read of the
locked block. No new simulator. No second look at the holdout. No gate, tilt, cap or switch. No change to any
setup, config, ledger, backlog or account by this run. A PASS only proposes a backlog card.
