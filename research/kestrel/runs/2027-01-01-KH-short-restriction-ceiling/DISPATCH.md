Educational only — not financial advice

# KH-16 DISPATCH — how much of the day's big down-moves can a short seller take? (dispatcher / dedup, run 2027-01-01-14 KH)

Research only. **Nothing scored: 0 configurations tried, 0 outcome statistics computed.** 0 Alpaca requests, 0 MarcoFlow
requests. Written 2027-01-01 (market holiday). What was read: prior notes and code, release-asset listings, three
small bar files (schema, time span and two data-quality checks), the borrow-record branch (flag counts), the
universe-snapshot dates, and COUNTS of rows in the stored Live catalogue and of trigger name-sessions (Part 5).
No share of a move, no forward return, no R was computed or read from new data. This stage writes this file only.

## Verdict in 9 lines

1. **PROCEED. Not a duplicate: about 30% covered** (more than the claim note assumed, because KH-06's cost skeptic
   already counted restricted names on one list at one minute). Not a rule-26 topic while it stays a measurement;
   one fence: the passive-short proxy in lane C touches "limit-entry projects" (rule 26) and must stay a
   descriptive bound, never an entry proposal (Part 6).
2. Already known: on the KH-06 09:50 top-50 down list, 8.4% of names are restricted at 09:51 (2.4% carried from
   yesterday, 6.0% tripped that morning) against 3.0% of all names; 10.3% of flagged down-movers are restricted;
   0.8% trip in the 90 minutes after entry (bar study, 141 holdout sessions, bar proxy).
3. Already known: restricted rows are where paper shorts look best and cannot be filled (42-71% of the best
   earnings shorts, 2-year screen; +665 bp against −16 bp after up-halts, Explorer B19).
4. **Never done:** the restriction rebuilt by MINUTE on the day's 25 down-moves themselves: how many moves, and how
   much of their size, lies after the trip minute; same-day trip against day-2 carry-over; by move definition.
5. **Never done:** what a restricted name does next against an equal-size fall that stays just above the line.
6. **Never done:** a dated borrow flag on the down-movers. Dated flags exist for 58 Live sessions (Part 3d), which
   no Kestrel run has used; every earlier run applied one late snapshot backward.
7. Two build faults found in the existing flag (`ssr` in `build_kh04.py`, reused by KH-05 / KH-06): its "prior close"
   is the last minute bar of the prior session, not the official close (one session checked: 5.2% of names differ
   by more than 25 bp), and it has no re-trigger on day 2. KH-16 should rebuild it from the daily packs.
8. MCF's live path has NO restriction check. Only two research setups skip shorts under the line, at one minute
   (09:49 close), with no day-2 carry-over (Part 2, row 10).
9. Honest prior: in ATR-ranked lists of liquid names the restricted share is modest (about 10%); in %-ranked lists
   and in whole-universe lists it is large. "The ceiling barely moves for liquid names" is a valid, useful result.

## Part 1 — What was searched

| place | search words | hits |
|---|---|---|
| `research/kestrel/REGISTRY.md` | restriction, uptick, borrow, KH-16 | KH-16 (claimed), neighbours KH-19, KH-28; done P29 / P30 (borrow flips), E-B13, E-A9, E-A26; Explorer rows E-B28, E-B52, B73 (theirs) |
| `research/kestrel/KNOWLEDGE.md` | restriction, borrow, half-day, survivor, split, pack, catalogue | lines 93-97, 377-378, 443-447, 570-582, 598-600, 617-620, 636-654, 664-674 |
| `research/explorer/TOPICS.md` | uptick, borrow, restrict | B13 (done), B19 (done), B28, B52, B73 (open, theirs) |
| `research/backlog.jsonl` (1,320 lines) | ssr, rule 201, short-sale restriction, uptick | 3 rows, all parked: `mh-1209-earn-s1`, `mh-1209-earn-s4`, `mh-1209-od-d` |
| `research/` folders | ssr, short, borrow, etb | `movehunt_1209` (`verify/ssr.py`, `short-etb/`, `pack/etb.py`), `bdi/pod1022`, `shortcost_1127`, `primshorts_1126`, `lateqshort_1120`, `bdi/eu1103/preopen`, `overnight_1207` |
| code branch `origin/claude/intraday-trading-system-witis4` (affd70e0), `git grep` over `mcf/`, `config/`, `tests/` | ssr, short_restrict, restriction, uptick, rule 201, 0.90, easy_to_borrow | `mcf/strategies/research_setups.py` lines 118 and 132-150 only; borrow gate in `mcf/execution/runner.py` (1826-1832), `alpaca_broker.py` (76-115), `shadow.py` (597-602); `mcf/data/borrow_record.py` |

## Part 2 — Dedup table

| # | Prior work | What it did | What it answered | What it left open for KH-16 |
|---|---|---|---|---|
| 1 | Explorer **B28** (`research/explorer/TOPICS.md` line 134), open, theirs | Audit of LIVE shorts since 10-06 in restricted stocks: were paper fills possible at the recorded quotes, how much of the short record hangs on them | Nothing yet (not run) | Different population (Live trades a setup took, with quotes). KH-16 does not audit Live fills and must not take this topic |
| 2 | Explorer **B73** (line 179), open, theirs | Save shortable / borrow / restriction state at each signal minute for three months; first step: profit of past short STUDIES inside restricted names | Nothing yet | Population is study trades. KH-16's population is the day's down-moves and the trigger events. Do not re-score past short studies' profit by restriction (that is B73's first step) |
| 3 | Explorer **B13** / `research/explorer/2026-12-26-B-tradable-shorts/NOTES.md` | 111 pool shorts on easy-to-borrow common stocks, next-minute fills | 2 of 111 pass a health check, both fail 2021-24 (0.000R before, −0.128R after costs; 2-year screen + older years). Borrow list steady for shares: 98-99% still easy to borrow on each of 17 recorded days | No restriction flag at all. Gives `results/classes.csv` (1,226 names: class + ONE borrow snapshot) and `results/t1_borrow_days.csv` (17 days) |
| 4 | Explorer **B52** (line 158), open, theirs | Exchange delivery-failure (threshold) lists since 2021 as a dated stand-in for borrow trouble | Nothing yet | KH-16 must not use threshold lists. It uses MCF's own dated borrow flags (Part 3d) |
| 5 | Explorer B19 `research/explorer/2026-12-28-B-forced-traders/NOTES.md` | Shorts after up-halts | +665 bp under the restriction (198 trades) against −16 bp outside it (187 trades) | One trade family; shows the prize sits where a market short cannot fill |
| 6 | `research/bdi/pod1022/NOTES.md` rows 373, 396 (modules `pod-rule201-ssr-*.py`) | Two LONG setups: reclaim after the intraday trigger; day-2 opening-range break | Both fail (valid avg R −0.052 on 123 trades; −0.023 on 124; 2-year screen) | Trade forms on the long side. Not a measurement of stall or continue against matched falls; nothing on the short side |
| 7 | `research/movehunt_1209/VERIFY.md` finding 4 (`verify/ssr.py`) | Proxy at ONE minute: 09:50 low at or under 0.90 x prior close, or prior day closed down 10% or more | Flagged share of finalist short trades: 51% / 71% / 42%; best lead +0.109R inside restricted rows against +0.008R outside (2-year screen) | Proxy uses the prior day's CLOSE-to-close fall for day 2 (the rule uses the intraday low); not by minute; trades, not moves |
| 8 | `research/movehunt_1209/short-etb/` and `pack/etb.py` | Borrow rate per name from 50 universe snapshots 10-07..12-09 | `etb_rate.csv` (6,003 names); volatility funds are not borrowable | Averaged over dates, applied to 2024-26; no restriction |
| 9 | **KH-03** `runs/2026-12-28-KH-crypto-equity-lead/SKEPTIC_COSTS.md` F3 | Restriction rebuilt from regular-hours bars on crypto-stock short rows after down-shocks | 20.8% / 9.6% / 20.6% of holdout "easy-to-borrow" short rows restricted (13.0-15.5% on DEV); they were the worst rows | One family of rows; no timing of the trip against the move |
| 10 | **MCF setup code** `mcf/strategies/research_setups.py` (code branch) | `gap_continuation` (line 117): no short if the 09:49 close is at or under 0.90 x prior close. `gap_sma20` (line 147): short only if the 09:49 close is above 0.90 x prior close | Two setups, one minute, CLOSE not low, today only | No day-2 carry-over, no check after 09:49, nothing in `runner.py` / `shadow.py` / replay. Every other short setup can be paper-filled under the restriction. The live path gates only on `shortable and easy_to_borrow` (session-cached, `shorts.require_easy_to_borrow`) |
| 11 | **KH-04** `runs/2026-12-30-KH-repeat-movers` (`build_kh04.py` lines 430-432) | `ssr` = prior session's low at or under 0.90 x the close before it, OR today's low before the entry bar at or under 0.90 x prior close | 85.3% of holdout short rows survive borrow + restriction (about 49% with the live spread gate); restricted 3.7% against 2.9% | "Prior close" = last minute bar of the prior good session (no daily pack opened); after an excluded session it is two sessions old (KNOWLEDGE line 669); no day-2 re-trigger; one decision minute |
| 12 | **KH-05** `runs/2026-12-30-KH-afternoon-movers/NOTES.md` | Same flag at 12:01 | 12.3 flagged movers a session on bars, 9.1 pass the spread gate, 8.3 once down-movers that cannot be sold at the market go | A count at one minute on one list |
| 13 | **KH-06** `runs/2026-12-31-KH-down-moves-up-days/SKEPTIC_COSTS.md` sections 6-7 | Same flag on the 09:50 down list | The numbers in verdict line 2. Restricted list names, if they could be sold: +0.051R holdout (592 rows / 129 sessions, w/o best day +0.016, w/o top 2 −0.013, best-day share 69%, t 0.53), DEV −0.183R. Borrow: 24 of 1,159 names flipped in 5 days; cannot be dated back. "Not verified against an exchange list (host refused)" | Its own words: "the restriction ceiling by minute (KH-16)" is open. Decisions from 09:50 only, so the 62% of moves decided earlier are outside it |
| 14 | `research/movehunt_1209/REPORT.md` | 20 setups on top-25 movers, 314 configs | Live capture of catalogue moves about 5.5% (58 of 1,050); earnings gap-down short refuted, 42-71% restricted | No capture number is restriction-aware |
| 15 | `research/overnight_1207` OV-09 (REGISTRY P30) | Borrow flips and squeezes | Q1 FAIL, Q2 early | Flips, not the ceiling |

**Coverage by part.** Q1 (share of down-moves and of their size after the trip): about 25% (one list, one minute,
decisions from 09:50, faulty prior close). Q2 (how many also fail easy-to-borrow): about 35% (late snapshot only;
dated flags never used). Q3 (stall or continue against matched falls): about 15% (two long setups and one "if they
could be sold" row; no matched comparison). Lane C (restriction-aware capture): about 40%. **Total about 30%.**

## Part 3 — Data plan (each line checked by looking, 2027-01-01)

### 3a. Bar packs (public release assets, repo `misiti15/mcf`)

Listing from the GitHub API (25 releases; saved at `/home/user/kh16-scratch/meta/assets.json`). URL form:
`https://github.com/misiti15/mcf/releases/download/<tag>/<name>` with `curl -sSL --fail` (no key).
Access proved: `bars-2026-12/1day-2026-12-23.parquet` (4.37 MB), `bars-2026-12/1min-2026-12-23.parquet` (14.4 MB)
and `bars2y-2025-05/1day-2025-05-20.parquet` (footer only) downloaded.

| tier (label) | tags | sessions with a 1min pack | 1min size | 1day size | dates |
|---|---|---|---|---|---|
| 2-year history bars | `bars2y-2025-03` .. `bars2y-2026-10` | 401 | 5.79 GB (median 14.6 MB, 7.9-16.8) | 1.45 GB (median 3.8 MB) | 2025-03-03 .. 2026-10-05 |
| Live session bars | `bars-2026-10` .. `bars-2026-12` | 61 | 0.89 GB (median 15.2 MB, 3.3-17.5) | 0.26 GB (median 4.3 MB) | 2026-10-06 .. 2026-12-31 |
| not to be used | `bars2y-2024-09`, `bars2y-2024-10` | 34 | 0.5 GB with daily | | 2024-09-16 .. 2024-10-31 (before the locked block; no earlier run used them; leave out) |

- Schema (both kinds): `symbol, ts (UTC), open, high, low, close, volume`; pack facts in the parquet key `mcf_pack`
  (session, tier, universe source, `feed: sip`, **`adjustment: split`**, `fetched_at`).
- **1min packs hold regular hours only**: 09:30 to 15:59 ET (2026-12-23: 1,160,695 rows, 5,224 names, no bar
  outside). Pre-market prints cannot enter the proxy.
- **1day packs**: about 57 sessions back, including the session's own bar (2026-12-23 pack: 2026-10-05..12-23,
  5,234 names). `1day-2025-05-20` starts 2025-03-03 (footer statistics, rows not read; its `from` is 2025-03-01):
  official daily closes for 2025-03-03 onward exist WITHOUT opening any pack dated before 2025-05-20.
- Sessions in the KH-04 / 05 / 06 frame (re-count in the build): 25 warm-up from 2025-03-03, **280 DEV**
  (2025-04-07..2026-05-21), 5 purge, **141 HOLDOUT** (2026-06-01..12-23) = 88 on 2-year history bars + **53 on Live
  session bars** (56 packs 2026-10-06..12-23 less 11-27, 12-02, 12-15).
- Sessions 2026-12-24 (half-day) and 12-28..12-31 (4 packs) are reserved for forward re-scores: not read.
- Disk: all 1min packs = 6.7 GB, over the 4 GB limit. Reduce session by session and delete each raw pack (KH-05
  did this in 2.9 GB + 0.5 GB venv). KH-16's reduce can be small: per name-session the prior close, the first
  minute at or under each line, the running low, and minute bars only for list names, trigger names and controls.
- Scratch now: `/home/user/kh16-scratch` 208 MB (venv with pyarrow, `meta/assets.json`, two 1day packs).
- The KH-04 / 05 / 06 scratch folders are gone; their builders (`build_kh03.py` download + LR8 helpers,
  `build_kh04.py` universe / daily facts / `add_outcomes`, `build_kh05.py` `cat_raw` / `add_costs_trades12`,
  `build_kh06.py` anchored lists + frozen rankers) are in the repo and re-run in about 17 minutes.

### 3b. Stored Live catalogue `research/bdi/moves/moves.csv` (source label: Live)

- 3,200 rows, 36 columns: `date, side, rank, symbol, decision, extreme, move_atr, move_pct, mae_before_atr,
  adv_musd, blackout, caught_by, n_right, r_captured, n_wrong, r_wrong, miss_reason, any_trade_today`, 14 state
  columns at the decision (`gap, fromOpen, vwapDistPct, rsi, rsi5, rvol, volumeRatio, buyPressure, heat,
  dist_hod_atr, dist_lod_atr, dist_pdh_atr, dist_pdl_atr, atr_pct_d`), `spy_fo, breadth, set, earnings_dates`.
- Definition (`moves.py`, v1): names with prior ADV at or above $95M and `universe_ok`; decision points = every
  5-minute bar close 09:35..15:00; move = decision close to the lowest 1-minute low (short side) in the next 90
  minutes, capped 15:55, in daily-ATR units; best decision per name and side; **top 25 per side**. Earnings-blackout
  names are kept and flagged. `decision` and `extreme` are clock times, so the trip minute can be placed against both.
- Sets: `all` (22 sessions 2026-10-29..12-02), `tradable` (23, ..12-03), `lite-1m` (18, 12-04..12-31; 14 to
  12-23), `lite-5m` (12-03 only, 14 down rows), `lite-1m-halfday` (12-24). **37 distinct sessions to 12-23.**
  The set changed on 12-03/04: report by set, never pooled.
- It has no restriction or borrow column and no prior close: both come from the packs and Part 3d.

### 3c. "Prior close", splits, dividends

- The rule's reference is the listing market's closing price of the prior day. Use the **close of the prior date's
  row in the SAME session's 1day pack** (same `fetched_at` as that session's 1min pack, so one price basis).
- One-session check (2026-12-23, 4,894 names with a 15:59 bar): the 15:59 bar's close differs from the daily close
  by a median 3.4 bp, 90th percentile 17 bp, 99th 62 bp; **5.2% of names by more than 25 bp**. The KH-04 flag used
  the minute close. Report how many trigger events change when the daily close replaces it.
- Same check: the daily low equals the lowest regular-hours 1-minute low within 1 bp for 99.3% of names (0.4%
  lower, 0.3% higher). Use the 1-minute lows for the trip minute; the daily bar only for the close.
- `adjustment: split`: prices are split-adjusted as of the pull, not dividend-adjusted. Inside one pack the prior
  close and the session's minutes share a basis, so a split does not fake a trigger. Across packs it can: 23 of 56
  Live packs were fetched the same day (later splits unadjusted); the 2-year packs were pulled on more than one
  date (BITI, DXD, QID, RWM, SNDK, BITO break at 2026-02-02, 10-06, 11-18). Never chain a prior close across packs
  without the 1.5x overnight-jump screen. Day-2 carry-over needs yesterday's trigger: compute it inside today's
  1day pack (yesterday's daily low against the close before it) and cross-check with yesterday's own minute pack.
- Ex-dividend days: the raw prior close holds the dividend. Whether a listing market adjusts the reference for a
  cash distribution is NOT verified here. No dividend file is stored. Treat events whose low is within 0.5% of the
  line as "ambiguous" and show every lane A number with and without them; year-end fund distributions make
  December the worst month for this.
- A name with no row on the prior date in the 1day pack (new listing, halt all day) has no reference: out, counted.

### 3d. Easy-to-borrow data and its dates

| source | dates | content | use |
|---|---|---|---|
| `universe.csv` history on `origin/mcf-data` | **58 commit days 2026-10-07..12-31** (52 to 12-23; missing 10-13, 10-14, 10-23 and holidays) | about 5,150 universe names: `shortable, easy_to_borrow, price, adv, tier, built_at` (built about 13:37-15:00 UTC = before or near the open) | the dated flag for the Live tier; `mcf/replay/livecal.py shortable_on` already reads it this way. Universe names only |
| `borrow/<day>.csv.gz` on `origin/mcf-data-borrow` | **21 files**: 2026-11-04, 11-05, 11-27, 11-30, 12-03, 12-04, 12-07..09, 12-14, 12-16..18, 12-21..24, 12-28..31 (16 to 12-23; 5 written late the same day) | about 12,000 listed names: `shortable, easy_to_borrow, borrow_status, margin_req_short`, plus the PRIOR session's consolidated short volume and **short-exempt volume** | wider than the universe; the short-exempt column is the only stored outside check of the bar proxy (exempt-marked volume should rise in restricted names). On 12-23: 4,783 easy, 7,238 hard |
| `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` | one late-December snapshot | 1,226 names: class (STOCK 1,021, PLAIN 119, LEVLONG 39, INVERSE 21, COMBOND 26) + `etb` | class label; its `etb` is the undated flag all KH runs used |
| `research/movehunt_1209/pack/etb_rate.csv` | mean of 50 snapshots 10-07..12-09 | 6,003 names | superseded by the dated snapshots |
| Live journals on `mcf-data*` | from 10-06 | skip rows with reason "not shortable/ETB" (once per setup / symbol / day) | Live evidence at signal time; B28 / B73 territory, cross-check only |
| Alpaca `GET /v2/assets` today | current state only, no history | | not called (0 requests); the 12-31 borrow file is one day old |

- **Before 2026-10-07 there is no dated borrow flag.** On the 2-year tier every borrow number is "today's list
  applied backward" and must be labelled so; Q2 can be answered honestly only on the Live tier.
- To read the snapshots without touching the shared repo's settings, clone `mcf-data` and `mcf-data-borrow` into
  scratch (`git clone --filter=blob:none --single-branch`). A filtered fetch inside the worktree changes the shared
  git config (see Housekeeping).
- **Exchange restriction lists and the FINRA file host are not reachable from this sandbox** (`nasdaqtrader.com`
  and `cdn.finra.org` refused by the session's network policy). The proxy cannot be checked against an official
  list here; the short-exempt column above is the substitute, 21 sessions.

### 3e. Sessions to exclude, survivorship

- Half-days 2025-07-03, 11-28, 12-24, 2026-11-27, 12-24; short packs 2026-12-02 (to 12:02 ET) and 12-15 (to 10:43
  ET). A trigger on an excluded session still restricts the NEXT session: compute the trip on those days from what
  the pack holds and flag carry-over into 2025-07-07, 12-01, 12-26, 2026-11-30, 12-03, 12-16 as "from a partial
  pack" (a trip after 12:02 / 10:43 on the short packs is invisible).
- Survivorship: a 2-year pack holds about 5-8 now-inactive names of about 4,300. Names that collapse and delist are
  the ones that trip the rule, so that tier UNDERSTATES trigger counts and the restricted share. The Live tier has
  no survivor filter (5,224 names on 12-23 from that day's universe file).
- Tier seam 2026-10-06: carry-over into the first Live session needs 10-05 from the 2-year tier; four names change
  price basis there. Take 10-05's trigger from the 10-06 pack's own 1day rows.
- Leveraged, inverse and volatility funds are NMS stocks and fall under the rule; they trip it often and many are
  not borrowable. 11% of rows have no class. Show every table for all names and for class-known common stocks.

## Part 4 — The rule (Regulation SHO Rule 201, 17 CFR 242.201), from memory, not re-read in this run

1. **Trigger.** A covered security (any NMS stock, funds included) trades at a price **10% or more below its prior
   day's closing price** as determined by its listing market. The listing market makes the call during **regular
   trading hours**; trades before 09:30 or after 16:00 do not trigger it.
2. **Duration.** From the trigger for the **rest of that day and the whole next trading day**, including extended
   hours while a national best bid is published. A new 10% fall on day 2 (against day 1's close) triggers again and
   carries into day 3.
3. **Effect.** Trading centres must prevent the execution or display of a short sale **at or below the current
   national best bid**. Short selling is not banned: a short may execute at a price ABOVE the best bid. In practice
   a market short that would hit the bid is not possible; a passive short resting above the bid (for example at the
   offer) can fill when a buyer lifts it.
4. **Exemptions** (orders marked "short exempt"): a broker may mark an order it has found to be priced above the
   best bid at submission; a short order displayed at a permitted price may execute later even if the bid moved;
   plus narrow cases (odd lots by market makers, some arbitrage, riskless principal, volume-weighted-price trades,
   syndicate over-allotment, seller's delivery delay). Long sales are untouched. Borrow / locate is a separate
   requirement and still applies.
5. Unverified here: how a listing market treats the reference price on an ex-dividend day; which prints count
   (odd lots, late or out-of-sequence trades); how Alpaca handles a market short in a restricted name (reject or
   re-price). The code comment says paper fills what a real book would not.

**What a bar proxy can see.** First regular-hours 1-minute bar whose LOW is at or under 0.90 x the prior close =
trip minute, to the minute. Opening print already under the line = restricted from 09:30 (one daily pack: 1,345
of 7,304 trigger name-sessions). Yesterday's trip = restricted all of today.

**What it cannot see.** (a) The second inside the minute: a bar's other prices may be before or after the trip, so
"after the trip" starts at the NEXT minute's open and the trip minute is reported as its own bucket. (b) Whether the
low was a qualifying print: a bad or excluded tick gives a false trip, an odd-lot-only print a miss; hence the
ambiguous band. (c) The bid: "above the best bid" needs quotes; bars give a trade-through proxy only. (d) Locate
availability and borrow fee on the day. (e) Halts: a down-halt often sits at the same minute; a gap in bars alone
is not a halt. (f) Trips during the missing part of a short pack.

## Part 5 — Sizing peek (counts only, no outcome)

**Stored Live catalogue, down side, sessions to 2026-12-23** (source: Live; decision-time counts):

| set | sessions | down rows | decided before 09:50 | 09:50-10:25 | 10:30-11:55 | 12:00 or later |
|---|---|---|---|---|---|---|
| all | 22 | 550 | 342 (62%) | 92 | 56 | 60 |
| tradable | 23 | 561 | 345 (61%) | 116 | 54 | 46 |
| lite-1m | 14 | 350 | 222 (63%) | 58 | 26 | 44 |
| lite-5m | 1 | 14 | 13 | 1 | 0 | 0 |

- 204 of the 1,475 rows are earnings-blackout names. Rows after 12-23 (4 sessions + the half-day) are reserved.
- Rebuilt catalogue (bar study): 25 down rows a session on about 421 scorable sessions = about 7,000 DEV and 3,500
  HOLDOUT rows, of which about 1,325 on the 53 Live-tier sessions; KH-06's rebuilt 09:50 list matched 88.9% of the
  stored down rows decided at or after 09:50.

**Trigger events** (source: Live session bars, the ONE daily pack of 2026-12-23, daily low against prior daily close;
53 sessions 2026-10-06..12-23 less the 3 excluded; counts of name-sessions, nothing about what followed):

| names | sessions | name-sessions | low at or under 0.90 x prior close | a session: median (min-max) | opened at or under the line | low in 0.90-0.93 | low in 0.93-0.95 |
|---|---|---|---|---|---|---|---|
| all pack names | 53 | 275,897 | 7,304 (2.6%) | 94 (30-764) | 1,345 | 7,986 | 12,616 |
| prior 20-day $ volume at or above $95M (needs 15 prior days inside the pack: the last 39 sessions) | 39 | 49,076 | 1,277 (2.6%) | 17 (2-213) | 228 | 1,514 | 2,438 |
| at or above $20M | 39 | 101,249 | 2,847 | 47 (11-420) | 557 | 3,198 | 5,115 |

- Lane B has enough events: about 1,300 liquid triggers and about 1,500 near-misses on 39 Live sessions, several
  times that on DEV. **One session holds 764 of the 7,304** (213 of 1,277 liquid): day-clustered statistics and
  the without-best-day lines are not optional here.
- Lane A on the stored Live list is thin (37 sessions, 14-23 per set): description beside the rebuilt list.
- A whole-universe list and the $95M list will give different ceilings (same 2.6% trigger rate a name-session,
  but the %-ranked top 25 of all names is mostly made of such falls). Both are needed and never pooled.

## Part 6 — Recommended design for the pre-registration

**Populations** (bar study unless labelled; decisions and entries from 09:50 ET; a move decided earlier is counted
as "before the system's first entry", never traded):
- **P-cat** = the rebuilt down list per session, four move definitions fixed in advance: (1) stored definition,
  ATR units, decisions 09:35..15:00 (`cat_raw`); (2) the 09:50-anchored ATR list (KH-06 `D25_950`); (3) the same two
  ranked in % (`prank_d`); (4) whole-day fall, prior close to the session low, top 25 in ATR and in %. Universe =
  the KH-04 eligible universe; a wider "$20M" universe as a named description row.
- **P-live** = stored Live catalogue down rows, by set, 37 sessions (label Live for the list, Live session bars for
  the prices).
- **P-trip** = every trigger event (first minute at or under the line) from 09:50, plus day-2 name-sessions, in
  the eligible universe; near-line controls as lane B defines.
- **Splits by date:** DEV 2025-04-07..2026-05-21 (2-year history bars), purge 5 sessions, HOLDOUT
  2026-06-01..12-23 scored once from one script. **Primary cell = the 53 Live-tier holdout sessions** (true daily
  universe, dated borrow flags). The 88 holdout sessions on 2-year history bars and all of DEV are reported beside
  it, labelled survivor-biased. DEV is used only to fix definitions (bands, matcher, horizons) since lane A fits
  nothing. Sessions from 2026-12-24 stay unread.

**Lane A — the takeable ceiling (measurement, no trade).** Per down-move row: decision minute t0, extreme minute t1,
size S (ATR and %), restriction state by minute (carried from yesterday / tripped today at minute T / never).
- A1 share of ROWS: restricted at t0 (split: carried from yesterday, opened under the line, tripped before t0);
  trips between t0 and t1; never restricted by t1.
- A2 share of SIZE after the trip: per row, the part of S lying below min(decision price, next-minute open after T);
  reported as size-weighted share and as the mean of per-row shares, per session then averaged.
- A3 the 09:50 view: the same with t0 replaced by max(t0, 09:50) — how much of the list's size is still ahead at
  09:50, and how much of THAT is in names already restricted at 09:50.
- A4 a held short is not affected by a later trip. Report two ceilings side by side: "entry must come after the
  trip" (blocked) and "entry before the trip, held through" (allowed), so the loss is not overstated.
- A5 (Q2) on the Live tier only: rows not `shortable and easy_to_borrow` on that day's universe snapshot; the
  overlap of borrow failure and restriction; a four-way table (takeable / restricted only / borrow only / both), in
  rows and in size. Names outside the universe file: unknown, counted. Borrow-file days as a second source.
- Every rate per session with n, sessions, the value w/o best day and w/o top 2 days, best-day share and
  day-clustered t (of the difference against the universe base rate where a comparison is made).
- Build checks first: trigger counts with the daily close against the 15:59 close; ambiguous-band share;
  short-exempt volume in proxy-restricted names against others on the 21 borrow-file sessions (validity check of
  the proxy, not an outcome of the study).

**Lane B — stall or continue.** No look-ahead in the control definition: "never reached the line that day" is a
future fact and may not define a control.
- B1 line ladder: the first minute a name's low crosses −7%, −8%, −9%, −10%, −11%, −12% from the prior close (each
  line its own event); forward return from the NEXT minute's open over 5 / 15 / 30 / 60 minutes and to 15:55, in bp
  and in ATR. The restriction predicts a break in the profile AT −10% against the smooth trend of the other lines.
- B2 matched pairs, same session, within 30 minutes: a trip event against a name crossing −7%..−9.5% with the same
  fall in ATR units, same class, same liquidity and price bucket, similar time since the open. Outcome as B1. Also
  the share of controls that trip later (description).
- B3 day 2: names restricted all day from yesterday against names that fell 7-9.9% yesterday; 09:50 to 10:50 / to
  15:55 return, and the opening 20 minutes as description.
- Sign convention: negative forward return = the fall continues. Report by class, by time of day (09:50-10:30,
  later), by opening-gap trips apart from intraday trips. Mechanism to test: with market shorts removed, selling
  pressure drops and the name stalls or bounces; the alternative is that the news that caused the fall dominates.
- Count every line x horizon x split as a statistic row and set the multiple-testing bar from that count.

**Lane C — restriction- and borrow-aware capture.**
- C1 re-score, frozen and unrefit: KH-06's down ranker (`frozen/ranker_coefs.json`, RDN950 / RDN1030 top 50) and
  KH-04's nine-fact list: of the day's down list, how many are on the list, AND easy to borrow (dated, Live tier),
  AND not restricted at the 09:51 / 10:31 entry, AND have at least 1 ATR left; beside the unrestricted count.
- C2 one traded form, no grid, for scale only: KH-06's lane C short (`add_outcomes` / `add_costs_trades12`, LR8,
  LR8-strict, at-the-quote haircut) with restricted and non-borrowable rows dropped against kept. Prior: negative
  (KH-06 lane C failed). Costs in on every R; n, sessions, w/o best day, w/o top 2, best-day share, day t.
- C3 passive-short feasibility proxy (description): for a restricted list name at the entry minute, a resting sell
  at that minute's close counts as filled only if a later bar trades THROUGH it by max(2 cents, 0.03%) (the shadow
  "fills B" convention) within 1 / 5 / 15 minutes; report fill rate, and the move left after the fill against the
  move of unfilled names (fills come on upticks, so they select the bounces). **Fence:** rule 26 lists limit-entry
  projects as ask-first. C3 is a bound on what is reachable, with no entry rule, no setup card and no proposal; a
  result that argues for passive entries goes to the owner as a question, naming rule 26.
- Do not audit Live short fills (B28), do not re-score past short studies by restriction (B73), do not use
  threshold lists (B52), do not test new short or long setups at the trigger (pod1022 rows 373 / 396 failed).

## Part 7 — Facts the pre-registration must respect

1. Prior close = the daily-pack close of the prior date from the same session's 1day pack; never the 15:59 bar,
   never chained across packs without the jump screen. No 1day pack dated before 2025-05-20 is opened.
2. Trip minute from regular-hours 1-minute lows; "after the trip" starts at the next minute's open; the trip
   minute is its own bucket.
3. Three restriction states kept apart everywhere: carried from yesterday, opened under the line, tripped intraday;
   plus the day-2 re-trigger.
4. A held short survives a trip: report blocked-entry and held-through ceilings side by side.
5. The proxy is unverified against any exchange list (hosts blocked); ambiguous band within 0.5% of the line shown
   with and without; short-exempt volume is the only outside check (21 sessions).
6. Dated borrow flags exist only from 2026-10-07 (universe names) and on 21 days (all listed names). Q2 is a
   Live-tier answer; anything earlier is labelled "today's list applied backward".
7. Primary cell = 53 Live-tier holdout sessions; 2-year history bars are survivor-biased in the direction that
   understates triggers. Tiers never pooled in one headline number.
8. Stored Live catalogue: 37 sessions, three sets with a definition change on 12-03/04; by set; 61-63% of its down
   rows are decided before 09:50.
9. Exclude the 7 half-day / short-pack sessions as scored days but compute their triggers for carry-over; flag
   carry-over from the two short packs as incomplete.
10. Funds are covered by the rule: tables for all names and for class-known common stocks; 11% of rows have no class.
11. One session holds about 10% of all Live-tier triggers: per-session averages, w/o best day, w/o top 2 days,
    best-day share, day-clustered t on every signal or trade form.
12. No control defined by a future fact. No decision or entry before 09:50. Locked block 2024-11-01..2025-02-28
    unread (assert the earliest stamp). Sessions from 2026-12-24 unread.
13. Count statistic rows, not kinds of cut; holdout outcome tables written only at the holdout step, from one script.
14. Costs (LR8, `mcf.costs`) on every traded number; lane C's R is for scale, not a setup.
15. Rule 26: no gate, no filter on a live setup, no limit-entry proposal; C3 is descriptive. MCF's live path having
    no restriction check is a finding to report, not something this run changes.
16. Disk 4 GB: reduce and delete each raw pack; the packs total 6.7 GB.

## Housekeeping

- A `git fetch --filter=blob:none origin mcf-data` run from the worktree (to list the universe snapshot dates) set
  `remote.origin.promisor=true` and `remote.origin.partialclonefilter=blob:none` in the shared repo config
  (`/home/user/MCF/.git/config`). The filter line was removed again at once; `promisor=true` was left in place so
  the blob-less pack it fetched stays readable. Normal fetches are unaffected. Later stages should use a scratch
  clone for the data branches.
- Nothing committed or pushed. No file outside this one was written in the repo.
