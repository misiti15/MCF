Educational only — not financial advice

# KH-16 How much of the day's big down-moves can a short seller take? — PRE-REGISTRATION

Run 2027-01-01-14 KH, lane H (Move Hunt), area KH-16. Written 2027-01-01 about 15:00 ET (market holiday), committed
and pushed BEFORE any outcome is scored. RESEARCH ONLY: no setup, exit, config, rule, workflow or account is
changed; no order is placed. Prior work, dedup and data plan: `DISPATCH.md` in this folder. Template and tooling:
`../2026-12-31-KH-down-moves-up-days/` (KH-06), `../2026-12-30-KH-afternoon-movers/` (KH-05),
`../2026-12-30-KH-repeat-movers/` (KH-04).

**In plain words.**
1. A stock that trades 10% or more under yesterday's close cannot be sold short at the market for the rest of that
   day and all of the next day. Big fallers are exactly the names that trip this. So part of every "top 25
   down-moves" list was never available to a short seller.
2. We rebuild the restriction minute by minute from stored bars and measure, on each session's 25 biggest
   down-moves: how many rows, and how much of their size, sit under the restriction (tripped today, opened under
   the line, or carried over from yesterday's trip), and how many also fail the easy-to-borrow check of that day.
   The result is one honest number: the share of the down-move catalogue a market short could take at all.
3. We ask what a stock does right after it trips: stall (short selling pressure is removed) or keep falling (the
   news is still the news), against equal-size falls that stayed just above the 10% line, and against the mirror
   case of stocks rising 10% where no such rule exists.
4. We re-count the capture of two existing research short lists with the restriction and the dated borrow flag
   applied, and show one already-tested short form with and without those rows, for scale only. The honest prior
   for shorts is negative.
5. 80 statistic rows are fixed below: 8 gated tests (one primary cell per lane), 3 trade-form rows, the rest
   descriptive. This is a measurement: "the ceiling barely moves for liquid names" is a valid, useful result.

**Configurations scored so far = 0.** Looked at before this file: `DISPATCH.md` (row COUNTS of the stored Live
catalogue by decision time; COUNTS of trigger name-sessions from one daily pack; schema and two data-quality
checks on three bar files; borrow-file flag counts), KH-04 / 05 / 06 PREREG, NOTES and builder function names.
No restricted share of any list, no size share, no forward return, no R has been computed or read from new data.
Alpaca requests so far: 0. MarcoFlow requests: 0.

## 1. Question, mechanisms, prior

**Question.** (Q1, lane A) Of a session's 25 down-moves, what share of rows and of size is under the short-sale
restriction at the ideal entry, and what share of size lies after the trip, keeping carried / opened-under /
tripped-intraday apart? (Q2, lane A) How many rows also fail shortable + easy-to-borrow on that day's dated flag,
and what is left takeable? (Q3, lane B) After a trip, is the next 30 minutes a stall or a continuation against
matched falls just above the line? (Lane C) How much of the capture of existing research short lists survives?

**Mechanisms (each can fail).**
- *M1, the restriction bites late.* Most of a big faller's catalogue move comes before the trip: the best decision
  point is early in the fall and the −10% line is reached near its end, so an entrant at the decision is rarely
  blocked and the takeable ceiling is high. **Falsified** if the blocked share of size at the ideal entry (A1) is
  10 points or more, or the share of size under restriction (A2) is 15 points or more.
- *M2, restricted names stall.* With market shorts removed, selling pressure drops and the fall after the trip is
  smaller than an equal-size fall just above the line. *Rival, continuation:* whatever caused −10% keeps going and
  the restriction changes nothing visible. Registered two-sided. **Stall is falsified** if the matched difference
  (B1) is >= 0, inside noise, or no larger than the same difference at the +10% mirror, where no rule exists
  (then it is "a 10% move is a 10% move", not the restriction). **Continuation is falsified** the same way with
  the sign turned.
- *M3, day-2 carry-over removes repeat movers.* Yesterday's trippers are restricted all of today, and big movers
  repeat (KH-04: yesterday's list hits 11.05% against 3.98%). So carried names are over-represented on today's
  down list and are exactly the rows a short cannot take. **Falsified** if carried names are not on the list more
  often than other eligible names (A3 <= 0 or under +3 points).
- *M4, the loss lands on the best rows.* Restricted rows are where paper shorts look best (DISPATCH part 2, rows
  5, 7, 9, 13). So dropping them lowers the R of a research short list. **Falsified** if the traded form without
  the untakeable rows (C-T2) is not below the same form with them (C-T1). Measured for scale; no gate.
- *Condition known at the decision (C3-MECH).* Every restriction state uses bars that START before the decision
  or entry minute and prior sessions' daily bars; the borrow flag is the snapshot built that morning or earlier.
  Where a trade form is printed by day type, the only split is the 09:50 state `S950` = SPY 09:30 open to the
  09:49 close: above +0.10% up-state, below −0.10% down-state, else flat-state (KH-06's definition, thresholds
  not re-cut). It is a measurement split: no switch, gate or hedge is proposed.

**Prior (numbers and files in DISPATCH part 2).** On KH-06's 09:50 top-50 down list 8.4% of names were restricted
at 09:51 (2.4% carried, 6.0% tripped that morning) against 3.0% of all names (bar study, 141 holdout sessions, old
flag). KH-06's short of that list: −0.109R after LR8-strict on the holdout (5,585 trades, 141 sessions, day t
−2.83), −0.252R at the measured quote. Shorts on SPY-up days, Live: −0.471R (4,647 trades, 15 sessions).
**The honest prior for any short form here is negative**, and for the ceiling cut "about 10%, modest, on liquid
ATR-ranked lists; large on %-ranked and whole-universe lists".

## 2. Data and source labels

| item | source label | note |
|---|---|---|
| 1-min bars 2025-03-03..2026-10-05 | **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10` release assets) | all of DEV + the first 88 HOLDOUT sessions. Survivor-biased: collapsed and delisted names are missing, which UNDERSTATES triggers and the restricted share |
| 1-min bars 2026-10-06..12-23 | **Live session bars** (`bars-2026-10` .. `bars-2026-12`) | the last 53 HOLDOUT sessions; no survivor filter; always shown apart |
| Daily bars for the reference close | the `1day` pack of the SAME session (same tier label as its 1-min pack) | section 4. Sessions before 2025-05-20 use `1day-2025-05-20` (rows from 2025-03-03). **No `1day` pack dated before 2025-05-20 is opened** |
| ATR14, ADV20, eligibility | built from the 1-min packs as in KH-04 (`build_kh04.py`) | unchanged, so lists match KH-04 / 05 / 06 |
| Stored catalogue | **Live** (`research/bdi/moves/moves.csv`), prices from Live session bars | 37 sessions to 2026-12-23, by set (`all` / `tradable` / `lite-1m`), never pooled; rows after 12-23 not read |
| Dated borrow flag | `universe.csv` history on `mcf-data` (52 commit days 2026-10-07..12-23) | Live tier only; read from a scratch clone, never a filtered fetch in the worktree |
| Borrow files | `borrow/<day>.csv.gz` on `mcf-data-borrow` (16 files to 12-23) | second borrow source; PRIOR session's short and short-exempt volume = the only outside check of the proxy |
| Class label | `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` | one late-December snapshot, undated; `common` = class STOCK; unknown class (about 11% of rows) = not common |
| Frozen rankers | `../2026-12-31-KH-down-moves-up-days/frozen/ranker_coefs.json` (RDN950, RDN1030), `../2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json` (KH04F) | unrefit. Fitted on all 280 DEV sessions: in-sample on DEV; the holdout was scored once for them in KH-06 |
| Half-spreads | `../2026-12-30-KH-repeat-movers/skeptic_costs/04_half_spread_table_{dev,holdout}.csv` | 11:21 sample; understates 09:51 spreads, stated with every use |

Every number is a **bar study** on those tiers (lane A's stored-list rows: Live list, Live session bars). Not Live
trades, not the 2-year backtest, not a 2-year screen. Engine label for every R: **"bar study" (KH-04 bar-return
event study with costs; no new simulator, ENG1-A)**.

**Never read.** The locked block 2024-11-01..2025-02-28: the builder asserts min(ts) >= 2025-03-01 from the
parquet footer BEFORE reading rows of any file and reads `1day-2025-05-20` with a row filter on that date;
`bars2y-2024-*` is not opened. Sessions from 2026-12-24 (reserved for forward re-scores). Exchange restriction
lists and the FINRA host are blocked here: the proxy is NOT checked against an official list (section 4).

## 3. Sessions and split (by date only)

Good session = KH-05's definition (SPY >= 385 bars; >= 2,000 symbols with a bar after 15:00). Fixed exclusions as
scored days: half-days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27 and short packs 2026-12-02, 2026-12-15.
Their trips are still computed from what the pack holds for carry-over into 2025-07-07, 12-01, 12-26, 2026-11-30,
12-03, 12-16; carry from the two short packs is flagged "from a partial pack" (a trip after 12:02 / 10:43 ET is
invisible there; the daily-pack low of the next session's own `1day` pack is used, which does see it).

| block | dates | good sessions | use |
|---|---|---|---|
| warm-up | 2025-03-03..2025-04-04 | 25 | ATR14, ADV20, norms; never scored |
| **DEV** | 2025-04-07..2026-05-21 | 280 | all on 2-year history bars; analysts see only this block |
| purge | 2026-05-22..2026-05-29 | 5 | never scored |
| **HOLDOUT** | 2026-06-01..2026-12-23 | 141 = 88 (2-year history bars) + 53 (Live session bars) | scored ONCE, by one script (the Holdout step) |

- Nothing is fitted in this study (no ranker, no threshold search): DEV exists to run the code, fix nothing but
  bugs, print the measured MDE, and give a second reading. Every definition is fixed in THIS file.
- **Primary tier for lanes A and C = the 53 Live-tier HOLDOUT sessions** (true daily universe, dated borrow
  flags). They have no DEV leg on the same tier; the 88 HOLDOUT and 280 DEV sessions on 2-year history bars are
  shown beside, labelled survivor-biased, never pooled into a headline.
- **Primary block for lane B = all 141 HOLDOUT sessions** with a DEV leg (deviation 1, section 11).
- **Holdout status.** Scored once each by KH-02..KH-06 for other targets. One neighbour is already seen: KH-06's
  cost skeptic counted restricted names on its 09:50 top-50 list on this holdout (the 8.4% above, old flag).
  Row A13 is therefore labelled "partly seen"; everything else is unread for this target, not virgin.
- Rows that need the dated borrow flag (A14a-f, C1, C2c, C2d, C3, C4, C-T2, C-T3) exist only on the Live tier
  and only in the holdout pass. Session 2026-10-06 has no snapshot on or before it: out of those rows (52 sessions).

## 4. Definitions fixed now

### 4a. The restriction proxy (rule text from memory, DISPATCH part 4; not re-read, not verified against a list)

- **Reference close** `pc(s, name)` = the `close` of the row dated the previous trading date in the `1day` pack
  of session s (previous trading date = the previous date on which SPY has a row in that pack; half-days count).
  Never the 15:59 minute bar, never a price from another pack. For sessions before 2025-05-20 the pack is
  `1day-2025-05-20`; a name-session there whose pack close for day s differs from its own 15:59 bar close by more
  than 3% is flagged `basis_break` and left out of restriction tables, counted. No row on the previous date = no
  reference = out, counted.
- **Line** `L = 0.90 x pc` (no rounding). A print at or under L trips the rule (10% or more below).
- **Trip minute** `T` = the start minute of the first regular-hours 1-minute bar (09:30..15:59 ET) whose LOW <= L.
  Pre-market prints cannot trip the rule and are not in the packs.
- **Three states, kept apart in every table:**
  - `CARRY(s)` = yesterday tripped: in session s's own `1day` pack, the previous date's LOW <= 0.90 x the close
    of the date before it. Restricted for all of s. Cross-checked against the previous session's own minute pack
    (agreement printed as a count). A fresh trip today by a carried name (against yesterday's close) is the
    **day-2 re-trigger**: flagged `retrig`; it is what makes the name `CARRY` tomorrow. No date-before row =
    carry unknown, counted, treated as not carried.
  - `OPEN-UNDER` = not carried and the first bar's OPEN <= L. Restricted from 09:30.
  - `INTRADAY` = not carried, not opened under, T exists.
- **Restricted at minute m** (a sale at the open of the bar starting at m): `CARRY`, or `OPEN-UNDER`, or T < m.
  If T = m the sale at that bar's open is before the trip when the bar's open > L (not restricted) and after it
  otherwise. "After the trip" always starts at the open of the bar starting at T + 1 minute.
- **A held short survives a trip**: the rule stops new market shorts, it does not close positions. Every ceiling
  is shown two ways (blocked entry; size after the trip).
- **Ambiguous band**: trips whose deciding low is within 0.5% of L (either side: bad ticks, odd lots, ex-dividend
  reference adjustment are all unverified). Rows A10a / A10b recompute A1 with the line at 0.995 x L and 1.005 x L.
- **What the proxy cannot see** (stated with every result): the second inside the trip minute; whether the low
  was a qualifying print; the bid (a short above the bid is still legal); halts (a gap in bars is not a halt);
  locate and fee; how the broker handles a market short in a restricted name.
- **Validity check (build step, row A15, not an outcome of the study):** on the borrow-file days, short-exempt
  volume / short volume of the prior session in names the proxy calls restricted on that session against all
  other names. Ratio under 1.5 = "proxy unvalidated": the best verdict in every lane is then PROMISING.

### 4b. Easy-to-borrow (Live tier only)

- `BORROW_OK(s, name)` = `shortable` AND `easy_to_borrow` in `universe.csv` as committed on session day s. No
  commit that day (2026-10-13, 10-14, 10-23): the latest EARLIER commit, at most 5 calendar days back, flagged
  stale. Never a later snapshot. Name absent from the file = **unknown**, counted, shown in its own column and
  treated as NOT takeable in the strict ceiling.
- **Snapshot caveat.** One reading a day, built about 08:37-10:00 ET (snapshots built after 09:30 are counted);
  it is one broker's flag; it says nothing about locates running out intraday or borrow fees; the live path
  caches the same flag per session. The borrow-file flag is the second source (agreement printed at build).
- **Before 2026-10-07 no dated flag exists.** On 2-year history bars no borrow number is a result; where one is
  shown it is the 2026-10-07 snapshot applied backward and labelled so.
- `TAKEABLE(s, name, m)` = not restricted at minute m AND `BORROW_OK`. `common` is shown beside, never folded in
  (funds can be shorted and are covered by the rule).

### 4c. Universes and lists

- **U-liq** = KH-04's eligible set E(s) / KH-06's `E950(s)` unchanged (>= 20 prior daily bars, prior close >= $5,
  atr14 / prior close >= 1%, adv20 >= $75M minute-built, price-break screen, 09:30-09:49 coverage). Funds included.
- **U-wide** = in the pack, >= 20 prior daily bars, prior close >= $2, adv20 >= $20M minute-built, same
  price-break screen and coverage rule. Description only.
- Down lists, 25 names a session (catalogue definition `moves.py` v1 through `build_kh05.py cat_raw`: decision
  points every 5 minutes, decision price = close of the last bar starting before the decision minute, move = to
  the lowest 1-minute low in the next 90 minutes capped at the 15:54 bar, best decision point per name):
  - **D950** (primary list) = KH-06's `D25_950`: U-liq, decision points 09:50..15:30, ranked in atr14 units.
  - **CAT** = the stored definition rebuilt: U-liq, decision points 09:35..15:00, atr14 units.
  - **D950pct** = D950 ranked in % of the decision price. **W950pct** = the same on U-wide.
  - **DAYDN / DAYDNpct** = whole-day fall, prior close to the session low, top 25 of U-liq in atr14 units / in %.
  - **P-live** = stored Live catalogue down rows, by set. **U950** = KH-06's `U25_950` (up list; control only).
- Per list row: decision minute `t0`, extreme minute `t1`, size `S` = (decision price − extreme low) / atr14.
  **Ideal entry** = the open of the bar starting at t0 (all D950 rows: t0 >= 09:50).
  `BLOCKED` = restricted at t0. `S_after` = S if BLOCKED; else, if the name trips at T with t0 <= T < t1,
  max(0, min(decision price, open of the bar at T+1) − lowest low from T+1 to the window end) / atr14; else 0.
- **BLK(list)** per session = sum of S over BLOCKED rows / sum of S, in points. **RSIZE(list)** = sum of
  S_after / sum of S. Takeable ceiling (restriction only) = 100 − BLK; for an entrant who is late = 100 − RSIZE.
- For DAYDN lists S = (pc − session low) / atr14 and S_after = S if `CARRY` or `OPEN-UNDER`, else the part below
  the open of the bar at T+1; BLK is not defined there.
- Overlap check at build (names only): stored catalogue down rows decided at or after 09:50 found in D950. Under
  55%: results are worded "rebuilt down list" only and never "the Live Move Hunt catalogue".

## 5. Lanes and statistic rows

A gated cell's value is the mean of per-session values. "Null" is the value the day-clustered t is taken against.

### Lane A — the takeable ceiling (39 rows: 3 gated, 36 descriptive; no trade)

| # | row | definition | tier | null | bar |
|---|---|---|---|---|---|
| **A1 = P0-CEILING** | blocked size at the ideal entry | BLK(D950) | Live, 53 | 5 points | **>= 10 points** |
| A2 | size under restriction | RSIZE(D950) | Live, 53 | 5 points | >= 15 points |
| A3 | carry-over hits repeat movers (M3) | P(in D950 given `CARRY`) − P(in D950 given not `CARRY`) among U-liq names; sessions with >= 3 carried names | Live, 53 | 0 | >= +3 points |

Descriptive (no gate; none can become a finalist):
- A4a-d (4): share of D950 ROWS restricted at the ideal entry: total / `CARRY` / `OPEN-UNDER` / tripped before t0.
- A5 (1): share of D950 rows not blocked that trip between t0 and t1 (a held short rides through), with their
  share of size beside.
- A6a-c (3), the 09:50 view on CAT: share of CAT size in rows decided before 09:50 (before the system's first
  entry) / share of CAT size still ahead at 09:50 (for those rows: 09:49 close to the lowest low from 09:50 to
  the row's window end) / of that remaining size, the share in names restricted at 09:50.
- A7a-h (8): BLK and RSIZE on CAT, D950pct, W950pct (6); RSIZE on DAYDN and DAYDNpct (2).
- A8a-c (3): P-live, share of stored down rows restricted at their decision minute, per set (`all`, `tradable`,
  `lite-1m`; label Live list, Live session bars; rows decided before 09:50 shown apart inside each).
- A9a-b (2): A1 and A2 on `common` rows only.
- A10a-b (2): A1 with the line at 0.995 x L and at 1.005 x L (ambiguous band).
- A11 (1): A1 with the OLD flag (reference = last minute bar of the prior session, no re-trigger; KH-04 `ssr`):
  how much the two build faults move the number; count of trigger events that change.
- A12 (1): A1 on the 88 HOLDOUT sessions of 2-year history bars (DEV leg beside, from the analyst).
- A13 (1): restricted share of D950 rows at the ideal entry minus the restricted share of all U-liq names at
  09:50 (base rate; "partly seen").
- A14a-f (6), Q2, Live tier, 52 sessions: share of D950 rows not `BORROW_OK` / the same by size / rows both
  restricted at the entry and not `BORROW_OK` / **TAKE = size share of D950 that is `TAKEABLE` at the ideal
  entry (the final ceiling)** / share of rows with borrow unknown / not-`BORROW_OK` share among restricted rows
  minus among unrestricted rows.
- A15 (1): the short-exempt validity ratio of 4a.
- A16a-c (3), controls: A1 with the line at −8% and at −12% (how steep the ceiling is in the line; not the rule) /
  the up mirror: share of U950 size in rows at or above +10% over the prior close at their ideal entry (no rule
  exists there: shows how much of BLK is simply "the list is made of 10% movers").

### Lane B — stall or continue (27 rows: 2 gated cells, each two-sided; 25 descriptive)

**Events (all in U-liq unless stated; no control is defined by a future fact).**
- Trip event X: not `CARRY`, not `OPEN-UNDER`, trip minute T with 09:50 <= T <= 15:00.
- Control event for X: a same-session name of the same class group (`common` / not), not `CARRY`, whose FIRST
  cross of one of the lines −7.0, −7.5, −8.0, −8.5, −9.0, −9.5% happens at a minute within 30 minutes of T and
  inside 09:50..15:00, with that bar's low still above its own L. Per name the line whose fall in atr14 units
  (line x pc / atr14) is nearest X's (0.10 x pc / atr14); caliper 25%; the 3 nearest names (ties A-Z), with
  replacement across X. A control may trip later: it stays in, and the share that does is row B23. No control:
  X is dropped and counted.
- Outcome `c_h` = (open of the bar at event minute + 1 − close of the last bar starting <= event minute + h)
  / atr14. **Positive = the fall continues.** bp shown beside every row. Pair value = c_h(X) − mean c_h(controls);
  per session the mean over X.
- Mirror (up side, no rule): first bar whose HIGH >= 1.10 x pc (not opened above; yesterday's high under 1.10 x
  the close before it), controls on +7.0..+9.5%, same matcher; `c_h` signed so positive = the rise continues.
- Placebo line: the same design one step up the fall: event = first cross of −7%, controls on the lines −4.90,
  −5.25, −5.60, −5.95, −6.30, −6.65% (the same 0.70-0.95 fractions); nobody is restricted on either side.
- "Possible halt" = no bar in the 5 minutes after the event minute; shown with and without (B21).

| # | row | definition | block | side | bar |
|---|---|---|---|---|---|
| **B1 = P0-STALL** | trip against matched near-line falls | pair value at h = 30 minutes | HOLDOUT, 141 | two-sided (− stall, + continuation) | **absolute value >= 0.05 atr14** |
| B2 | day 2 | mean over `CARRY` names − mean over names whose yesterday low was in (0.90, 0.93] x the close before it, of (15:54 bar close − 09:49 bar close) / atr14; sessions with >= 2 names in each group | HOLDOUT, 141 | two-sided (+ bounce / stall, − continuation) | absolute value >= 0.10 atr14 |

Descriptive (no gate; none can become a finalist):
- B3-B6 (4): B1 at h = 5, 15, 60 minutes and to the 15:54 bar.
- B7-B12 (6), line ladder: mean c_30 after the first cross of −7, −8, −9, −10, −11, −12% (each its own event,
  from 09:50, not `CARRY`; no matching).
- B13 (1), ladder break: c_30(−10) − [2 x c_30(−9) − c_30(−8)].
- B14 (1), B2's mirror: yesterday's high >= 1.10 x the close before it against [1.07, 1.10), outcome signed for
  the rise.
- B15-B16 (2): B1 on `common` and on other names. B17-B18 (2): B1 for T in 09:50..10:29 and in 10:30..15:00.
- B19 (1), the 09:50 state: names already restricted today at 09:50 (`OPEN-UNDER` or T < 09:50) against
  same-session names whose low so far is 7.0-9.5% under pc, same matcher; outcome 09:50 open to the 10:19 bar close.
- B20 (1): B1 by bar tier (holdout pass). B21 (1): B1 without possible-halt events on either side.
- B22 (1): B1 on U-wide names outside U-liq. B23 (1): share of B1 controls that trip within 30 minutes.
- **B24 = NC-P** (1): the −7% placebo pair value at 30 minutes. **B25 = NC-M** (1): the +10% mirror pair value
  at 30 minutes. B26 (1): B1 − B25 per session (the restriction's own share of the effect).
- B27 (1): control against control (each X's first control against its other controls; must be about zero).

### Lane C — restriction- and borrow-aware capture of research short lists (14 rows: 1 gated, 3 trade forms, 10 descriptive)

The "research short screens" of the registry row = the frozen lists below. Past short studies' profit by
restriction is Explorer B73's topic and is not re-scored; Live short fills are B28's.

| # | row | definition |
|---|---|---|
| **C1 = P0-CAPTURE** | capture lost | per session: of D950 names in the top 50 of frozen RDN950 with >= 1R (0.25 atr14) of fall left after the 09:51 entry open, the share NOT `TAKEABLE` at the entry minute. Live tier, 52 sessions with >= 1 such name. Null 5 points, **bar >= 10 points** |
| C2a-d | the funnel, movers a session | on the list with >= 1R left / and not restricted at the entry / and `BORROW_OK` / and `common` (4 rows) |
| C3 | 10:30 leg | C2's final count for frozen RDN1030 on `D25_1030` at the 10:31 entry |
| C4 | nine-fact list | C2's final count for frozen KH04F top 50 at 09:51 |
| **C-T1** | trade form, KH-06 C1 reproduced | short the top-50 RDN950 events that were "shortable" by KH-06's own definition (`common`, undated `etb`, old `ssr`) on the Live tier |
| **C-T2** | trade form, takeable rows only | the same events restricted to `common` AND `TAKEABLE` at the entry minute (new proxy incl. carry and re-trigger; dated flag) |
| **C-T3** | the rows dropped | C-T1 events that are not `TAKEABLE`: R "if they could be sold". Never counted as takeable; it is the size of the paper-only part |
| C5 | trip after entry | share of C-T2 events that trip within the 90 minutes after entry (held through) |
| C6a-b | passive-short bound | restricted top-50 names at the entry minute: a resting sell at that minute's close counts as filled only if a later bar trades THROUGH it by max(2 cents, 0.03%) within 1 / 15 minutes: fill rate (2 rows) |
| C7 | fills pick the bounces | fall left after the fill minute for filled names − fall left after the entry minute for unfilled names, atr14 |

**Trade form (C-T1..T3; KH-04 `add_outcomes` / `add_costs_trades` as used by KH-06; engine label "bar study").**
One short per event. Entry = the open of the name's first bar starting 09:51..09:55 (none: dropped, counted);
no decision or entry before 09:50. 1R = 0.25 x atr14. Stop 1R on 1-minute highs from the entry bar (stop first;
gap through = the bar open; stop fill costed max($0.02, 4 bp) more). No target. Time exit = close of the last bar
starting <= entry + 89 minutes. **Costs on every number, in bp and R: LR8 via `mcf.costs` of the code branch
`origin/claude/intraday-trading-system-witis4` (affd70e0; the builder asserts its helper equals the module),**
beside it LR8-strict = 2 x (1 cent + 1 bp) + 1.4 bp and "at the quote" = LR8 + 2 x the 11:21 half-spread. Intraday
shorts pay no overnight fee; locate is the dated flag (caveat, not a cost). Each trade row shows n, sessions,
avg R, avg R w/o best day, w/o top 2 days, best-day share, day-clustered t, and is printed by `S950` state (a
split of a counted row). **No grid, no second exit, no new setup. The honest prior is negative (KH-06 C1 failed);
these rows give scale, they cannot PASS and cannot become a backlog card.**

**Fence (rule 26, "limit-entry projects" are ask-first).** C6 / C7 are a bound on what is reachable: no entry
rule, no setup card, no proposal. A result that argues for passive entries goes to the owner as a question that
names rule 26. Nothing here is a gate or filter on a live setup; "MCF's live path has no restriction check" is
reported as a finding, not changed.

**Total: 39 + 27 + 14 = 80 configurations** (8 gated tests: A1, A2, A3, B1 twice, B2 twice, C1; 3 trade-form
rows; the rest descriptive). Anything added later is "exploratory, post-hoc", counted, and cannot be a finalist.
Nothing is re-windowed or re-thresholded. Splits printed beside a counted row (tier, `S950` state, class) that
are not listed above are counted as extra rows in NOTES.

## 6. Statistics (every row)

n (rows or events), sessions, mean of per-session values, the value w/o best day and w/o top 2 days, best-day
share (largest session's share of the summed per-session values, over the null for gated cells), **day-clustered
t** (`mcf/analytics/robust.py day_t`) and beside it the carry t (Newey-West, 5 session lags). No per-row t. The
pooled (size-weighted over all sessions) value is printed beside every per-session mean: one Live session holds
about 10% of all triggers, so the two can differ and the per-session mean is the headline. 95% interval =
mean +/- 1.96 x the day-clustered standard error. Levels beside every difference. Tier on every holdout row.
Each analyst prints the measured MDE (2.49 x sd / sqrt(sessions)) of its primary cell on DEV before any mean.

## 7. Multiple testing

- **HOLDOUT bar: day-clustered t >= 2.50** (absolute value for the two-sided cells) = Bonferroni, one-sided 5%
  over the **8 gated tests** (A1, A2, A3, C1 one-sided; B1 and B2 two-sided, counted twice). The carry t must
  clear the same bar. All gated cells are always scored; there is no finalist selection.
- **DEV bar: 2.97** = sqrt(2 ln 82) (80 rows, the two two-sided cells counted twice), for any DEV row called
  "marked".
- Any other holdout row is description: a surprise needs an absolute t >= 3.2 and is a lead for a new
  pre-registration, never a result.

## 8. Verdict words for a measurement study

The ceiling numbers (A1, A2, TAKE, the funnel) are reported whatever the verdict. The words say how solid and
how large the measured thing is; **FAIL is a valid result and does not mean the run failed.**

| word | meaning here |
|---|---|
| **PASS** | the effect is there, at or over its size bar, and robust. Output = the measured number as a standing correction for Move Hunt capture tables, at most a backlog PROPOSAL for measurement plumbing; never a setup |
| **PROMISING** | at or over the size bar on the point estimate, but a robustness condition fails (named), or the proxy is unvalidated (A15). A named next step is required |
| **FAIL** | measured and under the bar: "small / no effect", with the 95% interval. If the interval still reaches the bar: "FAIL — small on this sample, a material cut not excluded" |
| **INFRA** | could not be measured as registered (counts, coverage, data checks below); no verdict for the lane |

**Lane A (only A1 decides; A2, A3 are secondary readings with the same wording).**
- P1. HOLDOUT Live-tier A1 >= 10 points with t >= 2.50 against the 5-point null.
- P2. Over the null without the best day and without the top 2 days; best-day share < 50%.
- P3. A10a (line at 0.995 x L) still >= 7.5 points. P4. A12 (2-year history bars, understated by survivorship)
  over the 5-point null on the point estimate. P5. A15 ratio >= 1.5.
- PASS = P1-P5 ("the restriction is a material cut of the ceiling": M1 falsified). PROMISING = P1 holds and any
  of P2-P5 fails. FAIL = P1 fails ("the ceiling barely moves on liquid ATR-ranked lists": M1 stands), with TAKE
  and the %-ranked / wide lists reported beside, since a FAIL on D950 can sit next to a large cut on W950pct.
- A3 (M3): "holds" if >= +3 points with t >= 2.50 and > 0 w/o best day and top 2; else "not shown".

**Lane B (only B1 decides; B2 is the day-2 reading with the same rules at its own bar).**
- S1. HOLDOUT absolute B1 >= 0.05 atr14 with absolute t >= 2.50; same sign on DEV.
- S2. Same sign without the best day and without the top 2 days; best-day share < 50%. S3. Same sign on both bar
  tiers (B20). S4. The mirror: absolute B25 under half of absolute B1, or of the opposite meaning, and B26 has
  B1's sign with absolute t >= 2.0. S5. The placebo B24 is under half of B1 in the same direction. S6. B27
  inside +/- 0.02 atr14. S7. Same sign without possible-halt events (B21).
- PASS = S1-S7, worded "stall" or "continuation" by sign. PROMISING = S1-S3 hold and any of S4-S7 fails, worded
  by what failed (S4: "a 10% move, not the rule"; S5: "deeper falls, not the line"; S7: "halts"). FAIL = any of
  S1-S3 fails: "no visible stall or continuation at the line".
- A lane-B PASS is a fact about restricted names. It is not a setup: the two long setups at the trigger failed
  (pod1022 rows 373, 396) and no new one is proposed.

**Lane C (only C1 decides).**
- K1. Live-tier C1 >= 10 points with t >= 2.50 against the 5-point null. K2. Over the null without the best day
  and the top 2 days; best-day share < 50%. K3. The restriction-only version (not restricted at the entry,
  borrow ignored) is over the null on the 88 sessions of 2-year history bars.
- PASS = K1-K3 ("research short lists overstate capture by a material amount"). PROMISING = K1 and one of K2,
  K3 fails. FAIL = K1 fails. C-T1..T3 carry no verdict; M4 is reported as "holds / not shown" from
  C-T2 − C-T1 per session with all the statistics of section 6.

**Run verdict** = the three lane verdicts side by side, lane A first; never averaged.

**INFRA (checked on COUNTS before any score).**
- All lanes: fewer than 270 DEV, 130 HOLDOUT or 50 Live-tier good sessions; any file with min(ts) before
  2025-03-01; under 97% of U-liq name-sessions with a reference close; `CARRY` from the session's own daily pack
  agreeing with the previous session's minute pack on under 98% of name-sessions; any restriction state that
  changes when bars starting at or after the minute it is read for, or later sessions, are removed; any scored
  session without 25 D950 rows.
- Lane A Q2 rows and C1: dated flag found for under 90% of D950 rows on the Live tier. A15: fewer than 10 usable
  borrow-file sessions (then "proxy unvalidated", best verdict PROMISING, not INFRA).
- A3: fewer than 35 Live-tier sessions with >= 3 carried names. A8: P-live rows are description at any count.
- B1: fewer than 300 HOLDOUT trip events with a control, fewer than 60 sessions, or more than 30% of trip events
  without a control. B2: fewer than 60 HOLDOUT sessions with >= 2 names in each group.
- C1: fewer than 35 sessions with a name in the denominator. Trade rows: more than 10% of events dropped for a
  missing entry / exit bar.
- Stored-catalogue overlap under 55%: "rebuilt down list" wording only.

## 9. Builder, analysts, holdout step

**Builder** (`code/build_kh16.py`, importing `build_kh06.py`, `build_kh05.py`, `build_kh04.py`, `build_kh03.py`;
scratch `/home/user/kh16-scratch`, under 4 GB: each raw pack reduced and deleted; borrow branches from a scratch
clone). Prints COUNTS only (sessions, names, reference coverage, trigger name-sessions, control availability);
never a restricted share of a list, a size share or a forward return. Writes per name-session: reference close,
states, trip minute, running-low facts, list membership and row fields, event and control tables, entry / exit
prices; outcome files as `*_dev` and `*_holdout`, the holdout ones opened only by the holdout script. Checks: the
INFRA counts; seam tests (packs cut at the read minute on >= 10 sessions: every state identical); 0 entries
before 09:51; the locked-block assertion; daily close against 15:59 close (count of names over 25 bp); the 1.5x
overnight-jump screen at the 2026-10-06 tier seam and for `1day-2025-05-20`; LR8 equal to `mcf.costs`; D950 row
counts against KH-06's BUILD.

**Analysts open only `*_dev` files.** A = lane A's restriction-only rows on DEV; B = lane B on DEV (matcher
counts, MDE, DEV legs); C = lane C's restriction-only rows and the trade rows with the undated flag on DEV,
labelled so. Failures first. No definition changes after an analyst has seen a DEV number, except a bug fix
stated in NOTES with its effect.

**Holdout step**: `code/holdout_kh16.py` is hashed into FROZEN.md, committed and pushed; THEN one run writes
`HOLDOUT.md` + `holdout/*.csv` for all 80 rows. No second look. Then skeptics and `NOTES.md`.

## 10. Controls, and what a skeptic will attack

**Negative controls (all counted above).** The +10% mirror where no rule exists (B25, B26, B14, A16c); the
placebo line one step up the fall (B24); lines at −8% and −12% for the ceiling (A16a-b); the ladder (B7-B13);
control against control (B27); the old flag (A11); the ambiguous band (A10); the untakeable rows shown apart (C-T3).

- **Leak:** a state read from the bar it is used on; the trip minute's own bar; a control defined by "never
  tripped that day"; a later borrow snapshot; the class snapshot as a look-ahead survivor filter; holdout files
  opened before the freeze; the locked block through an early `1day` pack.
- **Statistics:** one crash session carrying a share (764 of 7,304 Live-tier triggers sit in one session);
  per-session mean against pooled; matched pairs that differ in speed of fall or in halts; controls reused across
  events; funds and inverse products filling the lists; survivorship by tier; 8 tests against all rows printed.
- **Costs / reality:** the proxy against the short-exempt volume; ex-dividend references; a short above the bid
  being legal (the ceiling is for MARKET shorts); the dated flag being one broker's morning reading; spreads at
  09:51 in names near the line; fills on gapping stops.

## 11. Deviations from DISPATCH, stated before any score

1. **Lane B's primary block is all 141 HOLDOUT sessions, not the 53 Live-tier ones.** The pair difference is
   within-session and needs no borrow flag; 53 sessions would leave it underpowered. Both tiers must agree (S3).
2. **Four move definitions are kept as six lists, but only D950 is gated**; whole-day lists get the size-after-trip
   reading only (no decision minute exists there).
3. **The ladder uses one horizon (30 minutes)**; matched pairs carry the other horizons.
4. **Lane C scores the frozen rankers only** (no refit, no new list), three trade-form rows, one exit.

## 12. What this study will NOT do

No decision or entry before 09:50. No audit of Live short fills (Explorer B28), no re-score of past short studies
by restriction (B73), no threshold lists (B52). No new short or long setup at the trigger, no gate or filter on
any setup, no limit-entry proposal, no earlier exit on gap-down short fades, no day-type switch, hedge or sizing
tilt (rule 26). No read of the locked block or of sessions from 2026-12-24. No new simulator. No second look at
the holdout. No change to any setup, config, ledger, backlog, inbox, workflow or account. No order of any kind.
