Educational only — not financial advice

# KH-06 Big DOWN moves on SPY-up days — PRE-REGISTRATION

Run 2026-12-31-02 KH, lane H (Move Hunt), area KH-06. Written 2026-12-31 about 03:00 ET (market closed), committed
and pushed BEFORE any outcome is scored. RESEARCH ONLY: no setup, exit, config, rule or account is changed.
Prior work, dedup and data plan: `DISPATCH.md` in this folder. Templates: `../2026-12-30-KH-afternoon-movers/`
(KH-05) and `../2026-12-30-KH-repeat-movers/` (KH-04).

**In plain words.**
1. Each session has 25 biggest down-moves (best 90-minute fall, counted from 09:50 on, and again from 10:30 on).
   At 09:50 and at 10:30 we rank every liquid name and keep 50. How many of the 25 are in the list when the
   ranker knows the SIDE facts (gap sign, weakness against SPY and against its sector fund, yesterday's drop),
   compared with the same ranker on side-free facts only?
2. What did those down-movers have that matched names did not (earnings, a peer's earnings, a headline, sector
   weakness, yesterday's heavy drop), and does a bad-earnings mark say WHICH WAY the big move goes?
3. One trade form: short the shortable common stocks on the list. The honest prior is negative (0 of 76 earlier
   short configurations on up days passed).
4. "SPY-up day" is used in two strictly separate forms: known only at the close (description) and a state known
   at the decision time (the only form a list or a trade may be split by). No switch, gate or hedge is proposed.
5. 138 configurations are fixed below: 8 gated cells (one primary per lane), 4 trade forms, the rest descriptive.
   "No lift" is a valid result.

**Configurations scored so far = 0.** Looked at before this file: DISPATCH.md of this run (decision-time COUNTS of
the stored Live catalogue only), KH-04 / KH-05 PREREG, NOTES and builder code, KH-05 `build/sessions.csv` (session
and block counts), the first three rows and column names of the earnings calendar, sector map, peer map and Live
day-type file. No down list, recall, membership rate, catalyst share or forward return has been computed or read.
Alpaca requests so far: 0.

## 1. Question, mechanisms, prior

**Question.** Decision times 09:50:00 and 10:30:00 ET. (WHO) Does a walk-forward logistic ranker with side-aware
facts hold more of the session's 25 anchored down-movers in a 50-name list than the same ranker on the nine
side-free 09:50 facts, on all sessions and on sessions whose decision-time state is "SPY up"? (ANATOMY) Which
dated or price facts known at the decision mark the down-movers against matched same-session names, with what
precision against the base rate, and does a bad-earnings mark separate the down list from the up list?
(CAPTURE) How many of the 25 are flagged, shortable and still have room, and what is the R after costs of
shorting the flagged names?

**Mechanisms (each can fail).**
- *M1, own reasons leave marks.* On a rising tape a name that falls is falling for its own reasons (a report, a
  headline, dilution, a sector rotation). Such reasons show before the decision as a gap down, weakness against
  SPY and against its own sector fund, or a heavy-volume drop yesterday. **Falsified** if the side-aware ranker
  adds less than 2 points of recall@50 over the side-free one (A1), or if the gain is <= 0 on decision-time
  up-state sessions (A3), or if it lifts the UP list as much as the down list (negative control NC1: then it is
  "who", not "which side").
- *M2, the tide (true but uninteresting).* Inverse and bear funds fall on an up tape by construction.
  **Falsified as the whole story** only if the gain survives on class-known common stocks (A5) and without the
  tide features (DA6). If it does not survive, the result is worded "index clones" and is not a PASS.
- *M3, bad news keeps going.* A name that reported since the prior close and trades under that close at the
  decision is more likely to make the down list than the up list afterwards (continuation of the reaction).
  Rival: the reaction is over by 09:50 and the name bounces. Registered two-sided. **Falsified** if the
  down-minus-up precision difference (B1) is within noise of zero or under 5 points.
- *M4, selection is not a trade.* Even a real down list is not shortable at a profit: big fallers trip the
  short-sale restriction, spreads are wide at 09:51 and a random short on an up tape starts −0.19R to −0.32R in
  the hole (2-year screen, `research/bdi/upshort_1222/NOTES.md`). **Falsified** if C1 clears its bar.
- *Condition known at decision time (C3-MECH):* bars that START at or before 09:49 (10:29 for the 10:30 leg),
  prior sessions' daily bars, a sector map fitted on 2023-10..2024-09, calendar and news rows time-stamped before
  the decision.

**Prior (numbers and files in DISPATCH.md part 2).** WHO side-free at 09:50: 23.7% of the day's 50 movers in 50
names on the holdout (KH-04, base 4.0%). WHICH WAY from 13 price rules inside the list: 48.3-50.8% (gapnews_1127).
Earnings day about 12 times for the top 25, side-free (movehunt_1209). Shorts on up days: Live −0.471R (4,647
trades, 15 sessions, w/o best day −0.543, day t −3.51). Stored Live catalogue: on ex-post up days 65% of the 25
whole-day down-moves are decided before 09:50, hence the anchored lists.

## 2. Data and source labels

| item | source label | note |
|---|---|---|
| 1-min bars to 2026-10-05 | **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10` release assets) | all of DEV + the first 88 HOLDOUT sessions; survivor-biased tier, which likely UNDERSTATES down-moves (delisted collapsers are missing) |
| 1-min bars from 2026-10-06 | **Live session bars** (`bars-2026-10` .. `bars-2026-12`) | the last 53 HOLDOUT sessions; always shown apart |
| Daily bars | built from the 1-min packs (09:30-15:59) | no `1day` pack opened |
| Stored catalogue | `research/bdi/moves/moves.csv` (Live Move Hunt catalogue) | names-only overlap count at build; rates only in the holdout pass; rows after 2026-12-23 never read |
| Sector map | `research/bdi/upshort_1222r2/sector_map.csv` (column `sector`, 17 funds; fit 2023-10-02..2024-09-30) | fitted before every scored session; unmapped names counted; the 17 funds' own bars come from the packs |
| Peer map | `research/movehunt_1209/sector-index/peermap.csv` | fit includes 2025-03..08, so it is used ONLY on sessions from 2025-09-09 and only in one descriptive row (peer earnings, alternative grouping); never a ranker feature |
| Earnings | `research/earnings_cal_1222/earnings_calendar.csv` (`event_ts_et`, `timing`) | usable from 2026-05-13: **HOLDOUT-only**, so never a ranker feature (deviation 1, section 11); 82.5% of dates found |
| News | Alpaca news via `../2026-12-28-KH-midsession-news/code/build_news.py` (GET, outside 09:25-16:05 ET only) | from 2026-04-29; stamps before 2026-10-18 21:00 ET were back-filled: headline rows are shown for live-ingested sessions apart; HOLDOUT-only |
| Borrow flag, fund class | `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` | December 2026 snapshot, undated: caveat on every short number; unknown class = not shortable, not a common stock |
| Half-spreads | `../2026-12-30-KH-repeat-movers/skeptic_costs/04_half_spread_table_{dev,holdout}.csv` (`hs_x`) | 11:21 sample; understates 09:51 spreads, stated with every use |

Every number is a **bar study** on those tiers: not Live trades, not a 2-year backtest. Engine label for every R:
**"KH-04 bar-return event study with costs"** (no new simulator). The locked block 2024-11-01..2025-02-28 is never
read: the builder asserts min(ts) >= 2025-03-01 on every file and no calendar / news row dated inside the block
is loaded; `bars2y-2024-*` is not opened.

## 3. Sessions and split (by date only; KH-05 `build/sessions.csv` reused)

Good session = KH-05's definition (fixed exclusions 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-02,
2026-12-15, 2026-12-24; SPY >= 385 bars; >= 2,000 symbols with a bar after 15:00).

| block | dates | good sessions | use |
|---|---|---|---|
| warm-up | 2025-03-03..2025-04-04 | 25 | ATR14, ADV20, betas, 20-session norms; never scored |
| **DEV** | 2025-04-07..2026-05-21 | 280 | |
| - DEV-fit | 2025-04-07..2025-08-29 | 100 | fits the rankers |
| - inner purge | 2025-09-02..2025-09-08 | 5 | not scored |
| - DEV-score | 2025-09-09..2026-05-21 | 175 | scores every DEV cell |
| purge | 2026-05-22..2026-05-29 | 5 | never scored |
| **HOLDOUT** | 2026-06-01..2026-12-23 | 141 (88 + 53 by tier) | scored ONCE from one script, rankers refitted on all 280 DEV sessions |

- **Holdout status.** Scored once each by KH-02..KH-05 for other targets; "unread for this target", not virgin.
  Sessions from 2026-12-28 are reserved for forward re-scores and are not opened.
- **Catalyst facts (earnings, peer earnings, headlines) exist only in the HOLDOUT.** They have no DEV leg, are
  defined completely in this file and are scored once. A catalyst result is therefore a single-block reading:
  the best lane-B verdict is PROMISING (section 8).
- The shock stretch 2025-04-07..04-11 lies in DEV-fit (row DA9 refits without it); 2026-04-02 is in DEV-score
  and is shown as a named day wherever it is the best day.

**Two forms of "up day" (never in one table).**
- **Ex-post (description only):** SPY last close before 09:50 to the last close of the session: > +0.30% = up,
  < −0.30% = down, else flat (the upshort_1222 definition). Known at 16:00. Used only to describe which
  down-moves happen on such days. Never a condition of a list, a ranker or a trade.
- **Decision-time state (measurement splits only):**
  - `S950` = SPY 09:30 open to the 09:49 close: > +0.10% = up-state, < −0.10% = down-state, else flat-state.
  - `S1030` = SPY 09:30 open to the 10:29 close: > +0.15% / < −0.15% / flat.
  - Alternative states (descriptive rows only): `BR950` = share of eligible names above their 09:30 open at
    the 09:49 close > 55%; `ORH1030` = SPY 10:29 close above its 09:30-09:49 high.
  Thresholds are fixed here and never re-cut. The builder prints the cross-table of decision-time state against
  the ex-post type as COUNTS (how often an up-state morning ends as an up day is description; whether a state
  forecasts the close is KQ-14's question and is not answered).

**Expected up-day counts and power (estimates; the builder prints the real counts before any score).**
- Ex-post up is about 29% of sessions: about 29 of 100 DEV-fit, **about 51 of 175 DEV-score, about 41 of 141
  HOLDOUT** (about 15 of them Live session bars). Decision-time up-state is expected at 30-40%: about 52-70
  DEV-score and 42-56 HOLDOUT sessions.
- Per-session differences between two real rankers had an sd of 5-8 points on a 50-name target (KH-05); on a
  25-name target expect 8-11 points. MDE (80% power, one-sided 5%) = 2.49 x sd / sqrt(sessions): **about 1.7-2.3
  points on 141 holdout sessions, but 3.0-4.2 points on about 45 up-state sessions.** The up-state cell (A3) can
  therefore confirm only a lift of about 4 points or more; it is gated on sign and robustness, not on t. Ex-post
  up-day rows on the Live tier (about 15 sessions) are description with no inference. Each analyst prints the
  measured MDE line (section 9) before any cell mean.

## 4. Universe, lists, targets (all fixed now)

**Eligible name.** `E950(s)` = KH-04's E(s) unchanged (in the pack; >= 20 prior daily bars; prior close >= $5;
atr14 / prior close >= 1%; adv20 >= $75M minute-built = the stored catalogue's $95M daily floor; price-break
screen with its hold, 15 sessions across the 2026-10-06 tier seam; >= 15 bars starting 09:30..09:49 and one
starting 09:45..09:49). `E1030(s)` = E950(s) plus >= 45 bars starting 09:30..10:29 and one starting 10:25..10:29.
Funds included as in the stored catalogue. Flags carried, never filters: `kind`, `class_known`, `common`
(class-known common stock), `lev_inv`, `etb`, `ssr` (prior session's low <= 0.90 x the close before it, or
today's low before the entry <= 0.90 x prior close), `hist_gap`, `shock`, `tier`, `sector`, `sec_mapped`.

**Anchored lists (catalogue definition `research/bdi/moves/moves.py` v1 through `build_kh05.py cat_raw`).**
Decision points every 5 minutes from the anchor to 15:30; decision price = the close of the last bar starting
before the decision minute; move = to the best low (down) / high (up) of bars starting in the next 90 minutes,
capped at the 15:54 bar, >= 5 bars in the window; in atr14 units; per name and side the best decision point.
- **D25_950 / U25_950** = top 25 down / up among E950(s), decision points 09:50..15:30.
- **D25_1030 / U25_1030** = top 25 down / up among E1030(s), decision points 10:30..15:30.
- **y_dn950, y_dn1030** = 1 if the name is in D25 of that anchor (targets). `y_up*` the same for U25 (negative
  control). `y_dn950_pct` = the same list ranked in % of the decision price (stale-ATR check).
- **DAYDN** (descriptive) = whole-day down move: 09:30 open to the session low, in atr14 units, top 25;
  used only for the timing table (share of the open-to-low fall already made by 09:49 / 10:29).
- Seam rule: every label price except the decision reference comes from bars starting at or after the anchor.

**Overlap check (names only, at build).** Of the stored catalogue's down-side rows decided at or after 09:50 on
common sessions to 2026-12-23, the share whose name is in D25_950. Below 55%: every sentence relating the result
to the Live Move Hunt catalogue is INFRA and results are worded "rebuilt down list" only.

## 5. Features and rankers

Every feature uses bars starting <= 09:49 (10:29 for the 10:30 leg) and prior good sessions; each is turned into
its percentile rank among the eligible names of the session (0-1; signed features keep their order, so a low rank
= weak); missing -> 0.5, counted. c = the 09:49 (10:29) close; pc = prior close; ret(x) = ln(c / pc) of x.

**F9, side-free (KH-04's nine, unchanged):** `atr_pct`, `ladv`, `prng`, `rr5`, `pdv`, `gap`, `or20`, `rvol20`,
`fo20`.

**S12, side-aware (new; all signed, in atr14 units unless stated):**
1. `gap_s` = (09:30 open − pc) / atr14.
2. `mo_s` = (c − 09:30 open) / atr14.
3. `rs_spy` = [ret(name) − beta x ret(SPY)] x pc / atr14 (beta as KH-04: 60 prior good sessions, clipped).
4. `rs_sec` = [ret(name) − ret(mapped sector fund)] x pc / atr14 (unmapped -> missing).
5. `sec_mv` = ret(mapped sector fund) − ret(SPY), in % (unmapped -> missing).
6. `tide` = beta x ret(SPY) x pc / atr14 (what the index alone implies for this name; carries the mechanical
   fall of inverse funds).
7. `pd_ret` = prior session close-to-close change / atr14.
8. `pd_drop` = min(pd_ret, 0) x (prior session volume / mean volume of the 20 sessions before it).
9. `ru5` = (pc − close 5 good sessions earlier) / atr14.
10. `vw_s` = (c − VWAP since 09:30) / atr14.
11. `lo_d` = (c − session low so far) / atr14.
12. `ssr_f` = 1 if `ssr` is already true at the decision, else 0 (binary, not ranked).

**T3, extra side-free facts for the 10:30 leg (so its baseline is not handicapped):** `rng_1030` = (high − low
of 09:30..10:29) / atr14; `rng_40` = (high − low of 09:50..10:29) / atr14; `rvol_1030` = volume 09:30..10:29 /
the name's mean of the same over the prior 20 good sessions. The 10:30 leg also adds signed `mv950_s` =
(c − last close before 09:50) / atr14 and `orl_s` = (c − low of 09:30..09:49) / atr14 to the side-aware set.

**Rankers.** Plain logistic regression, one row per eligible name-session, L2 with C = 1.0, no search, no
interactions, no re-weighting (KH-04's `fit_lr`). Every ranker is REFITTED on the target it is scored on.
- **RDN950** = F9 + S12 on y_dn950. **RSF950** = F9 only on y_dn950 (the side-free baseline, refitted on the
  down target so it is not handicapped: deviation 2, section 11).
- **RDN1030** = F9 + T3 + S12 (at 10:29) + `mv950_s` + `orl_s` on y_dn1030. **RSF1030** = F9 + T3 on y_dn1030.
- **KH04F** = KH-04's FROZEN side-free weights (`../2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json`,
  fitted on the two-sided 09:50 list over all 280 DEV sessions; in-sample on DEV-score, which favours it).
- **Random** = 50 / eligible names, analytic.
DEV: fitted on DEV-fit, scored on DEV-score. HOLDOUT: refitted on all 280 DEV sessions, coefficients written and
hashed at the freeze. recall@50 = down-movers among the 50 highest-scored names / 25 (ties A-Z). A WHO cell's
value = the per-session PAIRED difference in recall, in percentage points (4 points = one more down-mover).

## 6. Lane definitions

### Lane A — WHO (6 gated + 24 descriptive = 30)

| # | cell | per-session value | sessions | side | size floor |
|---|---|---|---|---|---|
| **A1 = P0-WHO** | side facts at 09:50 | recall@50(RDN950) − recall@50(RSF950) on y_dn950 | all | > 0 | **+2.0 points** (one more down-mover every two sessions) |
| A2 | side facts at 10:30 | recall@50(RDN1030) − recall@50(RSF1030) on y_dn1030 | all | > 0 | +2.0 points |
| A3 | up-state mornings | A1 on `S950` = up-state sessions | up-state | > 0 | > 0 (sign + robustness; underpowered for t) |
| A4 | against the frozen list | recall@50(RDN950) − recall@50(KH04F) on y_dn950 | all | > 0 | +2.0 points |
| A5 | common stocks | A1 with recall counted over D25 names that are `common` only (lists unchanged) | all | > 0 | > 0 |
| A6 | % label | A1 with both rankers refitted on y_dn950_pct | all | > 0 | > 0 |

Descriptive (no gate; none can become a finalist): DA1 levels: recall@50 and precision@50 of RDN, RSF, KH04F,
random at both anchors + coefficient tables (1) / DA2 A1 at recall@25 and @100 (2) / DA3 A1 and A2 by
decision-time state, up / flat / down (2) / DA4 A1 and A2 by EX-POST day type, up / flat / down, description
(2) / DA5 A1 by `BR950`; A2 by `ORH1030` (2) / DA6 A1 with `tide` and all `lev_inv` rows removed from fit and
score (1) / DA7 single-fact recall@50, ranked directly, no fit: `rs_spy`, `rs_sec`, `gap_s`, `mo_s` (4) /
DA8 holdout pass only: A1, A2, A5 by bar tier (1) / DA9 A1 refitted without 2025-04-07..04-11 (1) / DA10 A1
without `hist_gap` rows (1) / **DA11 = NC1** the mirror: recall@50 of the UP list, RDN950 − RSF950, both as
fitted on the down target (no refit); beside it, as description, an up ranker (F9 + S12 refitted on y_up950)
against F9 refitted on y_up950: is the gain side-specific (1) / **DA12 = NC2** today's RDN950 top 50 on the NEXT session's D25_950,
minus RSF950 the same way (multi-day / stale-ATR carry) (1) / DA13 robustness, not a learner search: A1 with
BOTH rankers as KH-04's one fixed tree setting (300 trees, rate 0.05, 15 leaves, min leaf 200) (1) / DA14
survivorship: P(y_dn950) and A1 for names absent from the last 20 packs vs survivors, DEV (1) / DA15 per
session: common stocks, funds and `lev_inv` names among D25 and among the top 50, by ex-post day type (1) /
DA16 holdout pass only: stored-catalogue down rows decided at or after 09:50 found in the top 50 of RDN950 vs
RSF950 (1) / DA17 A1 on sector-mapped names only (1).

### Lane B — ANATOMY (1 gated cell counted twice as two-sided, 1 mirror, 98 descriptive rows = 100)

**Matched control.** For each D25 name: same-session eligible names on NEITHER 25-list of that anchor, same
per-session quintile of `or20`, tercile of `atr_pct` and tercile of `ladv`; the 5 nearest by `or20` (ties A-Z);
fewer than 5 -> all; none -> the mover is dropped and counted (KH-04 `match_controls`).

**The 15 facts (binary, known at the decision; thresholds fixed here):**
| # | fact | definition | blocks |
|---|---|---|---|
| F1 | own earnings | a calendar event with prior session 16:00 <= `event_ts_et` < decision time | HOLDOUT |
| F2 | peer earnings | no F1, and a name with the same `sector` has F1 and trades >= 1 atr14 under its prior close at the decision | HOLDOUT |
| F3 | headline | a company news item stamped in [prior session 16:00, decision); live-ingested sessions (from 2026-10-19) shown apart from back-filled ones | HOLDOUT |
| F4 | gap down | `gap_s` <= −1.0 | both |
| F5 | gap up | `gap_s` >= +1.0 | both |
| F6 | heavy drop yesterday | `pd_ret` <= −1.0 and prior session volume >= 1.5 x its 20-session mean | both |
| F7 | run-up | `ru5` >= +3.0 | both |
| F8 | sector down, SPY up | ret(sector fund) < 0 and ret(SPY) > 0 at the decision | both |
| F9 | weaker than sector | `rs_sec` <= −0.5 | both |
| F10 | under VWAP | `vw_s` < 0 | both |
| F11 | at the low | 09:50: `lo_d` <= 0.10; 10:30: c under the low of 09:30..09:49 | both |
| F12 | not a common stock | not `common` (fund, leveraged / inverse, unknown class) | both |
| F13 | leveraged / inverse fund | `lev_inv` | both |
| F14 | restricted | `ssr` true at the decision | both |
| F15 | not easy to borrow | not `etb` (undated snapshot) | both |

**Row families (each row = one counted statistic; "both" facts are scored on DEV-score by analyst B and on the
HOLDOUT in the one holdout script; HOLDOUT-only facts only there):**
- BA (30) = 15 facts x 2 anchors: share among D25 − share among matched controls, per session; beside it the
  precision P(in D25 | fact) against the base rate 25 / eligible names and the count of D25 names with the fact.
- BB (30) = 15 facts x 2 anchors: share among D25 − share among U25 (does the fact say which side).
- BC (15) = 15 facts, 09:50 anchor: BA on decision-time up-state sessions (`S950`) minus BA on other sessions.
- BD (15) = 15 facts, 09:50 anchor: share among D25 on EX-POST up days vs on ex-post down days (description:
  are up-day down-movers a different animal).
- BT (4) = timing: for DAYDN names, the median share of the open-to-low fall made by 09:49 and by 10:29; the
  share of D25_950 and of D25_1030 names with >= 1 atr14 of fall after the next minute's open; all four by
  ex-post day type.
- **B1 = P0-WAY (gated, two-sided, HOLDOUT only).** Bad-earnings mark = F1 and c < prior close at 09:49.
  Per session with >= 3 marked names in E950: **(marked names in D25_950 − marked names in U25_950) / marked
  names**, in points. + = continuation (M3), − = bounce.
- B1m (1) = the mirror: good-earnings mark (F1 and c > prior close): (in U25 − in D25) / marked.
- B1 by decision-time state (1) and by ex-post day type (1); placebo P1 = B1 with the calendar shifted forward
  5 good sessions (1); placebo P2 = control-against-control for BA (each mover's first control against the
  other four) (1).
Fences kept: F3 is a share on the down list only (KH-10's question, the added lift of a headline over gap /
range / volume for the side-free 50, is not answered); F14 is a flag at the decision (KH-16's by-minute
restriction rebuild is not done); no count of big moves per day (KH-08); no list rebuilt without clones (KH-24).

### Lane C — CAPTURE (4 trade forms + 4 capture rows = 8)

**Trade form (KH-04's `add_outcomes` / `add_costs_trades`, the 10:31 leg through the windowed version in
`build_kh05.py add_costs_trades12`; same engine code).** One short per event. Entry = the open of the name's
first bar starting 09:51..09:55 (10:31..10:35); none -> dropped, counted. 1R = 0.25 x atr14. Stop 1R on 1-minute
highs from the entry bar (stop first; gap through -> the bar open; stop fill costed max($0.02, 4 bp) more). No
target. Time exit = the close of the last bar starting <= entry + 89 minutes (KH-04's 90-minute exit; no other
exit is tried). **Shortable event** = `common` and `etb` and not `ssr` at the entry; everything else is counted
and shown beside, never traded. Costs with every number, in bp and R: **LR8** (`mcf.costs`), **LR8-strict**
= 2 x (1 cent + 1 bp) + 1.4 bp, **at the quote** = LR8 + 2 x `hs_x` (11:21 table: understates 09:51; the costs
skeptic may replace it with a paced 09:51 / 10:31 quote sample). Borrow: intraday shorts pay no overnight fee;
locate availability is the undated `etb` snapshot (caveat, not a cost). Shadow fills B shown as the conservative
line. Not Live, not the MCF backtest engine.

| # | row | what |
|---|---|---|
| **C1 = P0-TRADE** | short the shortable events in the top 50 of RDN950 at the 09:51 open | avg R per session after LR8-strict and at the quote; beside it the excess over a matched random short (same session, shortable names outside the top 50, same `or20` quintile and `atr_pct` tercile, 5 nearest by `mo_s`) |
| C2 | the same at 10:31 with RDN1030 | as C1 |
| C3 | the side-free list: shortable events in the top 50 of RSF950 at 09:51 | as C1 (what the side facts add to a short) |
| C4 | the 10 highest-scored shortable events of RDN950 at 09:51 | as C1 |
| K1 | flagged in advance | D25 names in the top 50 / 100 of RDN vs RSF vs random, both anchors: movers a session |
| K2 | flagged and tradable | of D25: on the list -> `common` -> `etb` and not `ssr` -> still >= 1R of fall after the entry open; counts a session at each step |
| K3 | precision | D25 names among the top 50 and among its shortable events vs the base rate |
| K4 | tradability of the list | LR8 / LR8-strict / at-the-quote cost in bp and R, `ssr`, `etb`, `lev_inv`, `common` shares, median price: top 50 vs all eligible names |

C1-C4 are also printed by decision-time state and, as description, by ex-post day type (splits of counted
rows, not new configurations; no switch is proposed). The long side of C1's events is printed once on DEV as
the drift check (both directions with the same sign = group drift, not selection).

**Total: 30 + 100 + 8 = 138 configurations** (8 gated cells A1-A6, B1, C1; 4 trade forms; the rest descriptive).
Anything added later is labelled "exploratory, post-hoc", counted, and cannot be a finalist. Nothing is
re-windowed or re-thresholded.

## 7. Statistics (every row of every lane)

n, sessions, mean of per-session means, w/o best day, w/o top 2 days, best-day share, **day-clustered t**
(`mcf/analytics/robust.py day_t`) and beside it **carry t** (Newey-West, 5 session lags). No per-row t anywhere.
Levels are printed beside every difference. Tier (2-year history bars / Live session bars) on every holdout row.

## 8. Pass bars and verdicts

**t bars (day-clustered t; the carry t must clear the same bar wherever a bar is applied).**
- **DEV bar: 3.14** = sqrt(2 ln 139): all 138 configurations, the two-sided B1 counted twice.
- **HOLDOUT bar: 2.54** = Bonferroni, one-sided 5% over the 9 gated holdout tests (A1-A6, B1 twice, C1). All
  gated cells are ALWAYS scored on the holdout; there is no finalist selection.
- **Lane-B row bar: 3.03** = sqrt(2 ln 100), for any BA / BB / BC / BD row quoted as "marked".
- Any other holdout row is description: a surprise needs |t| >= max(3.2, sqrt(2 ln rows printed)) and is a lead
  for a new pre-registration, never a result.

**WHO — only A1 can produce the WHO verdict.**
- W1. HOLDOUT A1 >= +2.0 points with t >= 2.54; DEV-score A1 > 0 with t >= 3.14.
- W2. HOLDOUT A1 > 0 without the best day and without the top 2 days; best-day share < 50%.
- W3. HOLDOUT A1 > 0 on both bar tiers.
- W4. Not index clones: HOLDOUT A5 > 0 with t >= 2.54 and > 0 on DEV-score; DA6 > 0 on the HOLDOUT.
- W5. Not units or a weak baseline: A6 > 0 on both blocks; HOLDOUT A4 >= +2.0 points with t >= 2.54.
- W6. Up-state mornings: A3 > 0 on DEV-score AND on the HOLDOUT, each also > 0 without its best day.
- W7. Side-specific (NC1): on the HOLDOUT the same two down-fitted rankers scored on the UP list (recall@50 of
  U25_950, RDN950 − RSF950, no refit) gain less than half of A1.

| WHO verdict | rule |
|---|---|
| **PASS** | W1-W7 all hold. Output = a backlog PROPOSAL only (a down-side who-moves feature set for Move Hunt / Kestrel-M), with lanes B and C beside it |
| **PROMISING** | W1, W2, W3 hold and at least one of W4-W7 fails. Worded by what failed: W4 "index clones"; W5 "units / baseline"; W6 "not on up-state mornings"; W7 "who, not which side". A named next step is required |
| **FAIL** | any of W1, W2, W3 fails. If A1 > 0 with t >= 2.54 on the holdout but under +2.0 points: "FAIL — real but too small for a 50-name list" |

A2 (the 10:30 leg) is reported with the same W1-W3 wording as a secondary reading ("10:30 leg holds / does not
hold"); it cannot change the WHO verdict.

**ANATOMY / WHICH WAY — only B1. No DEV leg exists, so the best verdict is PROMISING.**
- Y1. HOLDOUT |t| >= 2.54 (two-sided; B1 counted twice in the bars). Y2. Same sign without the best day and
  without the top 2 days; best-day share < 50%. Y3. Same sign on both bar tiers. Y4. |B1| >= 5 points.
  Y5. The mirror B1m has the same meaning (continuation with continuation, bounce with bounce). Y6. Placebo P1
  is inside +/- 2 points.
- **PROMISING** = Y1-Y6 all hold; a forward re-score on sessions from 2026-12-28 is the required next step.
  **FAIL** = anything else (if Y1-Y3 hold and Y4 fails: "FAIL — a lean, too small to choose a side").
- BA / BB / BC / BD / BT are the anatomy table: reported in full, failures first, each row labelled "marked"
  only above the 3.03 row bar on the HOLDOUT (and with the DEV sign where a DEV leg exists). They produce no
  verdict.

**CAPTURE — only C1.**
- T1. HOLDOUT avg R after LR8-strict >= +0.05R with t >= 2.54, and > 0 on DEV-score. T2. HOLDOUT avg R at the
  quote > 0. T3. > 0 after LR8-strict without the best day and without the top 2 days; best-day share < 50%.
  T4. HOLDOUT excess over the matched random short >= +0.05R with t >= 2.54, > 0 on DEV-score, and > 0 without
  the best day and the top 2 days.
- **PASS** = T1-T4 (output = a backlog PROPOSAL with mechanism M1; nothing else). **PROMISING** = T4 holds and
  T1 or T2 fails, worded "a selection edge over a random short, not a trade". **FAIL** = T4 fails.
- K1-K4 are reported on both blocks as measurements whatever the verdict.

**Run verdict** = the three lane verdicts side by side, WHO first; the headline is the WHO verdict. Lanes are
never averaged. Use of any result as a day-type switch, a gate on proven setups, a hedge, a sizing tilt or an
earlier exit on gap-down short fades is rule-26 ask-first and is not proposed.

**INFRA (no verdict for the lane concerned; checked on COUNTS before any score).**
- All lanes: fewer than 90 DEV-fit, 150 DEV-score or 120 HOLDOUT good sessions; median E950(s) under 800 names;
  any scored session without 25 + 25 list names at either anchor; more than 10% of E950 name-sessions lost to
  the 10:30 coverage rule (10:30 leg only); any file with min(ts) before 2025-03-01; any feature that changes
  when bars starting at or after the decision minute, or later sessions, are removed.
- A3 / W6: fewer than 35 DEV-score or 30 HOLDOUT up-state sessions (W6 then counts as not met; best WHO verdict
  PROMISING).
- Sector facts (`rs_sec`, `sec_mv`, F2, F8, F9, DA17): sector-mapped share of E950 name-sessions under 60%, or
  any of the 17 funds missing from more than 5% of sessions. The features stay in RDN (missing -> 0.5) and the
  sector anatomy rows are labelled INFRA.
- B1: fewer than 60 HOLDOUT sessions with >= 3 marked names, or fewer than 600 marked name-sessions.
- F1 / F2 rows: fewer than 100 HOLDOUT sessions inside the calendar's range. F3 rows: fewer than 35
  live-ingested sessions (then F3 is INFRA; back-filled sessions are never a substitute).
- Lane C: fewer than 2,000 DEV-score or 1,500 HOLDOUT shortable events in C1; more than 10% of top-50 names
  dropped for a missing entry / exit bar; more than 20% of events without a matched control.
- Overlap with the stored catalogue under 55%: "rebuilt down list" wording only.

## 9. Builder, analysts, freeze

**Builder** (`code/build_kh06.py`, importing `build_kh05.py`, `build_kh04.py`, `build_kh03.py`;
`code/check_build06.py`; scratch `/home/user/kh06-scratch`, under 4 GB: raw packs deleted after each reduce).
Prints COUNTS only. Produces in `build/`, parquet outputs in scratch as full + `*_dev` + `*_holdout`:
- `universe06*`: one row per E950 name-session: ids, block, dev part, tier, flags, `in_e1030`, F9, S12, T3,
  `mv950_s`, `orl_s` at both decision times (raw and ranked), `sector`, the fund returns, beta; F4-F15 at both
  anchors; outcome columns: y_dn950, y_up950, y_dn1030, y_up1030, y_dn950_pct, best down / up move (ATR, %,
  decision minute, rank) per anchor, DAYDN fields and the fall made by 09:49 / 10:29, entry / exit prices and
  minutes for the 09:51 and 10:31 entries, hedged and raw moves, short and long trade R (before costs, LR8,
  LR8-strict, at the quote; cost in bp; stop flag).
- `dnlist950*`, `dnlist1030*`, `uplist950*`, `uplist1030*` (ranks 1-25 per session).
- `catalyst06_holdout`: F1, F2, F3 and the bad / good earnings marks per name-session (HOLDOUT only; the news
  pull runs only outside 09:25-16:05 ET, counted and disclosed; if it cannot run, F3 is INFRA).
- `sessions.csv` (KH-05's + `S950`, `S1030`, `BR950`, `ORH1030` states for ALL sessions; the ex-post day type
  for DEV sessions only in `sessions.csv`, the holdout's ex-post types in a separate `daytype_holdout.csv`
  opened only by the holdout script), `daystate_counts.json` (the count cross-tables), `sector_coverage.json`,
  `build_counts.json`, `check_build.json`, `BUILD.md`.
- Checks: INFRA counts; seam tests at 09:49 / 09:50 and 10:29 / 10:30 (packs cut on >= 10 sessions: every
  feature identical) and the later-sessions test; label prices only from bars starting at or after the anchor;
  0 entries before 09:51 / 10:31; locked-block assertion; names-only overlap with the stored catalogue; session
  and E950 row counts against KH-04's BUILD (280 / 141 sessions; 296,363 DEV rows); LR8 equal to `mcf.costs`;
  calendar and news rows all stamped before the decision they are attached to.

**Analysts open only `*_dev` files before the freeze.** A = lane A (`ANALYST_A.md`); B = the DEV legs of the
price / sector anatomy rows and the matcher (`ANALYST_B.md`); C = lane C + an independent rebuild of A1 (within
0.3 point) (`ANALYST_C.md`). Each prints its MDE line first: WHO = sd of the per-session recall@50 difference
between RSF950 and RSF950 plus one within-session-shuffled noise feature (20 seeds), and the sd of the real A1
difference; lane C = sd of a control-against-control placebo; MDE = 2.49 x sd / sqrt(sessions), for all sessions
and for up-state sessions. Failures first.

**Freeze** (`code/freeze_holdout.py`): refits RDN950, RSF950, RDN1030, RSF1030 and the y_pct pair on all 280 DEV
sessions; writes and hashes the coefficients (`frozen/ranker_coefs.json`); writes FROZEN.md with the holdout
script's sha256; commit + push; THEN one holdout run -> `HOLDOUT.md` + `holdout/*.csv`. The verdict rules above
are final. Then three skeptics and `NOTES.md`.

## 10. Controls, and what each skeptic will attack

**Placebos / negative controls (all counted above).** NC1 the up-list mirror (DA11); NC2 next-session carry
(DA12); the shuffled noise feature (MDE line); P1 calendar shifted 5 sessions; P2 control against control; the
matched random short and the long side of C1's events; the side-free list shorted (C3); DA6 without the tide.

- **Leak skeptic:** the 09:49 / 09:50 and 10:29 / 10:30 seams (features from bars at or after the decision;
  label prices before the anchor); `lo_d`, `vw_s` and `ssr` using the entry bar; earnings `INTRADAY` events and
  news stamps after the decision; back-filled news read as live; the sector map or peer map fitted inside scored
  dates; the ex-post day type leaking into a list, a ranker or a "decision-time" split; the holdout's day types
  or catalyst file opened before the freeze; the locked block; the 2026-10-06 price-basis seam; the class /
  borrow snapshot acting as a look-ahead survivor filter.
- **Statistics skeptic:** rebuild A1 and B1 from the builder files; weak-baseline check (RSF refitted; KH04F;
  the tree setting DA13); one-day and one-name carry (2025-04-07..04-11, 2026-04-02, clone days where one index
  move fills the down list); up-state sample size and whether A3 means anything; survivorship by tier; the
  139 / 100 / 9 test counts against all rows printed; day t against carry t; whether "marked" rows in lane B
  survive matching on gap as well; whether B1 is driven by a few earnings-season weeks.
- **Costs skeptic:** LR8 against LR8-strict against the quote at 09:51 (the 11:21 table understates it; a
  paced GET-only quote sample at 09:51 / 10:31 on C1 events is allowed to this skeptic only, outside market
  hours, under 60 requests a minute, counted and disclosed); the restriction tripping between the decision and
  the entry, and after entry on the best fallers; the undated borrow list; stop fills on gapping names; the
  capture count K2 after the live spread gate; whether the matched random short reproduces the −0.19R to
  −0.32R hole.

## 11. Deviations from DISPATCH, stated before any score

1. **Earnings window is not a ranker feature.** The calendar starts 2026-05-13 (6 DEV sessions), so it cannot be
   fitted walk-forward. Earnings, peer earnings and headlines are lane-B anatomy facts on the HOLDOUT only.
2. **The primary baseline is the side-free facts REFITTED on the down target (RSF950), not KH-04's frozen
   score.** A frozen two-sided score is a handicapped baseline for a down-only target (KH-04's weak-baseline
   lesson). The dispatcher's cell is kept as gated cell A4 and as condition W5.
3. **Lane B's gated cell is the which-way reading of a bad-earnings mark (B1),** because "earnings names move"
   is already known (about 12 times, side-free); the full movers-against-controls table is descriptive.
4. **Lane C has 4 trade forms, one exit (90 minutes).** No close exit, no hedge, no target.

## 12. What this study will NOT do

No decision or entry before 09:50. No 12:00 leg (KH-05), no repeat flags (KH-04), no next-60-minute target
(KM-08), no learner search (KH-21). No answer to KH-10, KH-16, KH-08, KH-24, KQ-14, Indicator I5 or Explorer
B28 / B37 / B48 / B61 / B73. No rebuild of any up-day short trigger or mover short setup listed in DISPATCH
"Do NOT repeat". No day-type switch, gate, hedge, sizing tilt or exit change. No read of the locked block. No
new simulator. No second look at the holdout. No change to any setup, config, ledger, backlog, inbox or account
by this run. A PASS only proposes a backlog card.
