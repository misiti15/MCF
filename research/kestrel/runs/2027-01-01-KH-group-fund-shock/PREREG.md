Educational only — not financial advice

# KH-15 A group fund's shock as a direction-free "this group is in play" tag — PRE-REGISTRATION

Run 2027-01-01-09 KH, lane H (Move Hunt), area KH-15. Written 2027-01-01 (holiday, market closed), committed and
pushed BEFORE any outcome is scored. RESEARCH ONLY: no setup, exit, config, rule or account is changed; no trade
is proposed. Prior work, dedup and data plan: `DISPATCH.md` in this folder. Code to reuse:
`../2026-12-28-KH-crypto-equity-lead/code/` (KH-03), `../2026-12-30-KH-afternoon-movers/code/` (KH-05),
`../2026-12-30-KH-repeat-movers/code/` (KH-04), `../2026-12-28-KH-midsession-news/code/` (KH-02).

**In plain words.**
1. A group fund (semiconductors, biotech, gold miners, ...) makes a one-minute move three times its usual size,
   after 09:50, in a minute when the whole market (SPY) is NOT jolting. That tags the group's 20-50 stocks.
2. Question (a): are the tagged stocks more often among the 50 biggest movers of the next 90 minutes than the
   same stocks at ordinary minutes of the same session? Expected yes, and it proves little (a fund is the sum of
   its members, and volatility clusters).
3. Question (b), **the test that matters**: are they more often movers than OTHER stocks at that same minute
   that have made the same move so far, the shock minute included? Expected: 0 to +1 point on a 4% base, most
   likely no lift.
4. Then: how much of the day's 50 the tag can ever speak to, how early it is, whether the names are tradable.
5. **20 configurations** are fixed below: 1 primary (P0), 2 more that can change the verdict, 17 descriptive.
   "No lift over the stock's own move" is a valid result and the honest prior.

**Configurations scored so far = 0.** Looked at before this file: DISPATCH.md and the prior runs' published
numbers it lists; KH-05 `build/sessions.csv` (session list); the two stored member maps (row counts per fund, at
correlation cuts 0.3 / 0.4 / 0.5); the class file (row counts by kind); and **bar counts only** for 25 funds on 8
sample sessions (2025-04-15, 2025-07-15, 2025-10-15, 2026-01-15, 2026-04-15, 2026-07-15, 2026-09-15, 2026-11-12:
number of one-minute bars 09:50..15:54 and median volume per bar; section 4). No return, shock, label, hit rate
or lift has been computed by this run. Alpaca requests 0, MarcoFlow 0, GitHub asset downloads 8 (deleted).

## 1. Question, mechanism, prior

**Question.** Decision = the close of a fund's shock minute t (09:50 <= t <= 14:24 ET); the list of tagged names
is known at the open of minute t + 1. Is a tagged member more likely to be one of the 50 biggest movers (25 up +
25 down, either side) of the next 90 minutes than (a) the same members at ordinary minutes of the same session,
and (b) same-session, same-minute stocks outside the group with an equal own state? Who only. No direction. No
trade is gated.

**Mechanism (each part can fail).**
- *M1, group news.* Group-level news or flow (a sector headline, a commodity move, a large basket order)
  reprices every member. The fund's shock minute is the first public print of it. Members that have not moved yet
  still have their move to make, so they are over-represented among the next 90 minutes' biggest movers.
- *M0, the rival and honest prior.* The fund is the sum of its members: the members that will move have already
  moved in the shock minute, and their own tape says so. After matching on the member's own move, nothing is left
  (SX2: laggards of a moving fund 0.88x base; leaders 13x. KH-03: precision lift −0.18 / +0.10 points).
- *M2, the boring readings.* A market minute dressed as a group minute (SPY jolt); a busy clock minute (10:00
  data, 14:00 minutes); a volatile group on a volatile day; a stale print in a thin fund.
- **M1 is falsified** if P0 (section 8) is under +1.0 point or fails its t bar, or if the quiet-member row B2 is
  not above zero, or if the rotated-map placebo PB2 does at least half as well as P0. **M0 is the reading** if A1
  is clearly positive and P0 is not. **M2 is the reading** if the effect lives only on joint SPY minutes (J1) or
  equals PB2.
- *Condition known at decision time (C3-MECH):* bars that START at or before t; prior sessions' daily bars; the
  member map fitted on prior months. No day-type condition is used or proposed.

**Prior.** (a) positive in most groups (KH-03 bitcoin: 1.4-1.8x the expected count). (b) 0 to +1 point. Coverage:
members of all 8 groups together perhaps 10-20% of the day's 50 on paper, flagged far less.

## 2. Data and source labels

| item | source label | note |
|---|---|---|
| 1-min bars to 2026-10-05 | **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10` release packs) | DEV and the first 88 HOLDOUT sessions; survivor-biased tier |
| 1-min bars from 2026-10-06 | **Live session bars** (`bars-2026-10` .. `bars-2026-12`) | the last 53 HOLDOUT sessions; always shown apart (tier seam 2026-10-06) |
| Daily bars | built from the 1-min packs (09:30-15:59) | no `1day` pack opened |
| Class flags | `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` (`kind`: STOCK 1,021, PLAIN 119, LEVLONG 39, COMBOND 26, INVERSE 21; `etb`) | December 2026 snapshot, undated: caveat. Unknown class = not a member, not a control |
| Half-spreads | `../2026-12-30-KH-repeat-movers/skeptic_costs/04_half_spread_table_{dev,holdout}.csv` (`hs_x`) | 11:21 quote sample by price bucket x dollar-volume third; a cost input for lane C only |
| Stored catalogue | `research/bdi/moves/moves.csv` | names-only overlap count at build; rows after 2026-12-23 never read |

Every number is a **bar study** on those two tiers. Not Live trades, not a 2-year backtest, not a Session
replay. Packs hold open / high / low / close / volume only: no quotes, no trade counts. Lane C's one trade form
carries **LR8** (`mcf.costs`) and the engine label "KH-04 bar-return event study with costs". No new simulator.
The builder asserts min(ts) >= 2025-03-01 on every file (footer check before the read), opens no `bars2y-2024-*`
pack, and asserts max(session) <= 2026-12-23. The locked block 2024-11-01..2025-02-28 is never read. Alpaca /
MarcoFlow requests planned for builder and analysts: 0.

## 3. Sessions and split (by date only; KH-05's table, unchanged)

Good session = KH-05's definition (fixed exclusions 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-02,
2026-12-15, 2026-12-24; SPY >= 385 bars; >= 2,000 symbols with a bar after 15:00). Trailing windows count good
sessions only. 457 packs, 451 good.

| block | dates | good sessions | use |
|---|---|---|---|
| warm-up | 2025-03-03..2025-04-04 | 25 | ATR14, ADV20, sigma, 20-session norms; never scored |
| **DEV-fit** | 2025-04-07..2025-08-29 | 100 | fits the own-state score M0 (section 6) and feeds the first member maps. **No shock is scored here** |
| inner purge | 2025-09-02..2025-09-08 | 5 | never scored |
| **DEV-score** | 2025-09-09..2026-05-21 | 175 | every configuration; analysts work here |
| purge | 2026-05-22..2026-05-29 | 5 | never scored |
| **HOLDOUT** | 2026-06-01..2026-12-23 | 141 (88 + 53 by tier) | scored ONCE from one script after the freeze; M0 refitted on all 280 DEV sessions |
| reserved | from 2026-12-28 | — | not opened (forward block of KH-11 / KH-14 / KH-17 / KH-21 / KH-22 and others) |

- The tariff-shock stretch 2025-04-07..04-11 lies in DEV-fit only.
- **Honest status of the holdout.** Its sessions were scored once each by KH-02..KH-06 and KH-10 for other
  targets. For the 8 pooled groups no fund-shock statistic has been read on them: "unread for this question",
  not virgin. For the bitcoin group KH-03 read both blocks: it is reported apart and is never in a gated number.
- **Power (estimates; each analyst prints the measured line first).** Expected 5-9 fund-only shocks a session,
  100-300 tagged member rows a session, base rate about 4.3%. Expected sd of the per-session paired difference
  3-4 points. MDE at 80% power, 141 sessions, bar 2.15: (2.15 + 0.84) x sd / sqrt(141) = 0.25 x sd =
  **0.75-1.0 point**. The size floor (+1.0 point) sits at the MDE: a true +1.0 lift passes about half the time.

## 4. Groups, funds, members (all fixed now)

**Eight pooled groups + bitcoin apart. One trigger fund a group; sibling funds only help assign members.**

| group | trigger fund | family (for member assignment) | bars 09:50..15:54 on the 8 sample sessions (365 possible) |
|---|---|---|---|
| SEMI semiconductors | SMH | SMH, SOXX | 365 on all 8 |
| BIO biotech | XBI | XBI, IBB | 365 on all 8 |
| GOLD gold miners | GDX | GDX, GDXJ | 365 on all 8 |
| ENER energy | XLE | XLE, XOP, OIH | 365 on all 8 |
| BANK regional banks | KRE | KRE | 365 on all 8 |
| CHINA China internet | KWEB | KWEB | 365 on all 8 |
| HOME homebuilders | XHB | XHB, ITB | 326-365 (thin: the presence floor decides per session) |
| SOFT software | IGV | IGV | 365 on all 8 |
| BTC bitcoin (apart) | IBIT | KH-03's 18 stocks (its PREREG section 4: EX + MIN + TRE) | 365 on all 8 |

Not used, fixed now: solar (TAN: 236-350 bars, fails any presence floor), oil services (OIH 189-333), URA, JETS,
XRT, XME, CIBR, ARKK, COPX (they stay in the assignment as competing funds). A group that fails its floor
(section 9) is dropped before any score, counted, **not replaced**. Choosing these 8 groups is part of the one
registered design; no other fund, trigger or group is tried.

**Member map (point in time, refitted monthly; `build_peermap.py` logic on pack-built daily bars).**
- For the sessions of calendar month M the map is fitted on the **last 120 good sessions ending at the last good
  session of month M − 1** (first scored month 2025-09: window 2025-03-10..2025-08-29).
- Daily return = close-to-close from pack-built daily bars; residual = return − SPY's return.
- Candidate funds (33): XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC SMH SOXX XBI IBB KRE XOP OIH GDX GDXJ IGV
  ITB XHB XRT XME KWEB ARKK URA JETS CIBR COPX IBIT TAN.
- A symbol with `kind` = STOCK and >= 60 returns in the window is assigned to the fund with the highest
  residual correlation. It is a **member of group g** if that fund is in g's family AND the correlation is
  **>= 0.40**. At most **50 members a group** (highest correlation first, ties A-Z).
- Per session a member must also be in E(s) (section 5) and have its own sigma (section 6).
- A name belongs to at most one group; KH-03's 18 bitcoin-group stocks are never members of a pooled group.
  Membership changes only at month starts.
- BTC group: KH-03's fixed list (written December 2026: membership hindsight, stated), same E(s) rule.
- Stored maps (`peermap.csv`, `sector_map.csv`) are NOT used for scoring; the builder prints the overlap of its
  2025-09 map with `peermap.csv` as a sanity count (expected member counts at 0.40 in that file: SEMI 68, BANK 65,
  HOME 58, ENER 54, GOLD 52, BIO 40, SOFT 35, CHINA 15, before the E(s) screen and the cap).

**Clones (KH-24 fence).** Members and matched controls are class-known common stocks (`kind` = STOCK) only. The
fund itself, its siblings, leveraged / inverse twins (SOXL, SOXS, LABU, LABD, NUGT, DUST, GUSH, DRIP, ...),
single-stock leveraged funds and every unknown-class symbol are never members, never controls and never count
as a hit. They **stay in the ranking universe** of the label (the standing catalogue definition), so a clone can
take one of the 50 places; this works against the tag and is stated, not corrected. No de-cloned list is built.

## 5. Universe and target (all fixed now)

**Eligible name E(s)** = KH-04's E(s), unchanged: in the pack; >= 20 prior daily bars; prior close >= $5;
atr14 / prior close >= 1%; adv20 >= $75M minute-built; price-break screen with its 14-session hold; >= 15 bars
starting 09:30..09:49 and one starting 09:45..09:49. Funds included as in the stored catalogue.

**Primary label y(s, t, i): event-anchored, the next 90 minutes (KH-02 / KH-11 form).** Minute index = bar start.
- Reference price = the close of name i's last bar starting at or before t.
- up = (highest high of bars starting t + 1 .. t + 90) − reference; down = reference − (lowest low of the same
  bars); both in atr14 units; at least 5 bars in the window, else the name is not ranked at t (counted).
- **y = 1 if the name is in the top 25 by up or the top 25 by down among the ranked names of E(s) at minute t**
  (a name on both counts once; ties A-Z). Base rate = names with y = 1 / ranked names, about 4.3%.
- Shock minutes are limited to **t <= 14:24**, so every window is a full 90 minutes and ends by the 15:54 bar.
- Every label price except the reference comes from bars starting after t.

**Coverage label (lane C only): the day catalogue** = KH-05's DAY list (`cat_raw`: decision points every 5
minutes 09:50..15:30, 90-minute windows capped at the 15:54 bar, atr14 units, best decision point per name and
side, top 25 up + top 25 down among E(s)), with each move's decision minute `m_dec` and extreme minute `m_ext`.
If its names-only overlap with the stored catalogue is under 55%, lane C says "rebuilt day list" only.

## 6. Shock, tag, own state (all fixed now)

**Shock (KH-03's 1-minute K = 3 form, `z_series` / `find_shocks`).** C(t) = close of the fund's bar starting at t.
- sigma = median, over the prior 20 good sessions, of each session's sd of the fund's 1-minute log returns on
  consecutive bars 09:50..15:54. Known before the open.
- z(t) = ln(C(t) / C(t − 1)) / sigma. **Shock at t if |z(t)| >= 3.0**, return not zero, 09:50 <= t <= 14:24.
- **Stale guard:** fund bars exist at t − 2, t − 1 and t, each with volume > 0.
- **Presence floor (per fund and session, known before the open):** median count of the fund's bars starting
  09:50..15:54 over the prior 20 good sessions >= 350 of 365; else the fund has no shocks that session (counted).
- **Refractory:** per fund, after a shock at t no new shock until t + 31 (first wins), before any split.
- **SPY jolt:** SPY |z| >= 2.0 (SPY's own sigma, same definition) at minute t or t − 1.
  **Fund-only shock = no SPY jolt (primary). Joint shock = with one (one reported row, J1).**
- **Decision** = the close of bar t. The tag list is usable from the open of bar t + 1. Nothing before 09:50.
- **Event** = one fund-only shock with >= 8 tagged members. **Unit** = one tagged member row (s, t, i): member of
  the group in month M, in E(s), ranked at t, own sigma available.

**Own state at the close of bar t (16 facts; bars starting <= t only; each turned into a percentile rank among
the ranked names of E(s) at that minute; missing -> 0.5, counted).**
- The nine 09:50 facts of KH-04 (fixed per session): `atr_pct`, `ladv`, `prng`, `rr5`, `pdv`, `gap`, `or20`,
  `rvol20`, `fo20`.
- Seven so-far facts (c = the name's last close at or before t; norm = its mean over the prior 20 good sessions):
  `rng_sofar` = (high − low, 09:30..t) / atr14; `rng_30` = (high − low, t − 29..t) / atr14; `mv_open` =
  |c − 09:30 open| / atr14; **`z1` = |ln(C_i(t) / C_i(t − 1))| / sigma_i, the member's own move IN the shock
  minute** (own sigma as for the fund; bar t or t − 1 missing -> 0); `rvol_sofar` = volume 09:30..t / norm at
  the same clock minute; `rvol_5` = volume t − 4..t / (norm daily volume / 78); `vwap_dist` = |c − VWAP
  09:30..t| / atr14.

**Own-state score M0.** Plain logistic regression of y on the 16 percentile facts (L2, C = 1.0, no search, no
interactions: KH-04's `fit_lr`). Rows = every ranked E(s) name at the grid minutes 09:50, 10:20, ..., 14:20
(10 a session). DEV-score uses M0 fitted on DEV-fit; HOLDOUT uses M0 refitted on all 280 DEV sessions,
coefficients written and hashed at the freeze. M0 never sees a fund, a group or a shock.

**Matched control (lane B; KH-04's `match_controls`).** Pool = ranked E(s) names at the SAME session and SAME
minute t with `kind` = STOCK, own sigma available, not a member of the unit's group, and not a member of any
group (BTC included) whose fund had a K = 3 shock at t − 30 .. t. Same bin of **`z1` (0-1, 1-2, 2-3, 3+) x
per-minute tercile of `rng_30` x per-minute tercile of `rvol_sofar`** (36 bins); the **5 nearest by M0 score**
(ties A-Z); fewer than 5 -> all; none -> the unit is dropped and counted. A control may serve several units.

**Random-minute control (lane A).** For event (g, s, t): minutes t' on the 5-minute grid 09:50..14:20 of the
same session with fund bars at t' and t' − 1, fund |z(t')| < 2, no K = 3 shock of that fund within 30 minutes of
t', and |t' − t| >= 31; the **6 nearest to t by clock** (ties earlier); none -> the event is dropped and counted.
Control value = the mean hit rate of the same members over those minutes. Stated bias: forward windows overlap
the shock's window, which pulls A1 toward zero.

## 7. The 20 configurations (counted)

Every difference is in percentage points of hit rate (y), one value per session, HOLDOUT and DEV-score shown
side by side and never pooled. Pooled = the 8 groups, fund-only shocks, unless the row says otherwise.

| # | cell | lane | per-session value | role |
|---|---|---|---|---|
| 1 | **P0 = B1** matched lift | B | mean over units of [y(unit) − mean y(its matched controls)]; the ratio of the two rates beside it | **PRIMARY** |
| 2 | A1 vs random minutes | A | mean over events of [members' hit rate at t − their hit rate at the control minutes]; levels beside: hit rate, base rate, ratio, events and tagged names a session | verdict cell (necessary) |
| 3 | B2 quiet members | B | P0 on units with `z1` < 1.0 AND `rng_30` below the per-minute median (the member has not moved yet) | verdict cell (wording) |
| 4 | PB1 matcher placebo | B | each unit's first control against its other controls | placebo; P0 is read NET of it |
| 5 | PB2 rotated-map placebo | B | P0 with each fund's shocks tagging the NEXT group's members in the fixed cycle SEMI -> GOLD -> SOFT -> ENER -> BIO -> BANK -> CHINA -> HOME -> SEMI; events where the tagged group's own fund has a K = 3 shock within 30 minutes are left out (counted) | placebo (same session, same minute) |
| 6 | J1 joint SPY-jolt minutes | B | P0 on joint shocks; A1 levels beside | descriptive (KH-14 fence: not analysed further) |
| 7 | D1 dose | B | P0 on events with fund \|z\| >= 4.0 (a subset, no new event list) | descriptive |
| 8 | C1 coverage | C | per session: (i) share of the day's 50 that are members of any of the 8 groups (ceiling); (ii) share tagged by a fund-only shock with m_dec − 90 <= t <= m_dec ("before the move"); (iii) with m_dec < t < m_ext ("inside the move"); (iv) of the 50 movers of the event label at shock minutes, the share that are tagged members. Counts a session beside every share; expected (ii) from the lane-A control minutes | descriptive |
| 9 | C2 lead time | C | for tagged hits: median minutes from t + 1 to the move's extreme; share of the reference-to-extreme move already made at the open of bar t + 2 and of bar t + 6; the same for matched-control hits | descriptive |
| 10 | C3 tradability | C | tagged names and tagged hits: share with LR8 round trip <= 0.15R (1R = 0.25 x atr14), median price, `atr_pct`, `hs_x` half-spread, share passing the live spread gate by the `hs_x` proxy (spread <= 30 bp and <= 25% of the stop), share `etb`. Per-name quotes: only if the costs skeptic pulls a sample (section 10), else "proxy only" | descriptive |
| 11 | C4 the one trade form | C | R after LR8 of the form below, tagged members minus their matched controls, long and short apart | descriptive, **not the gate** |
| 12-19 | G1-G8 by group | B | P0 inside SEMI, BIO, GOLD, ENER, BANK, CHINA, HOME, SOFT (A1 levels beside) | descriptive |
| 20 | BT bitcoin apart | B | P0 and A1 levels for the BTC group, fund-only IBIT shocks | descriptive; both blocks already read by KH-03 |

**C4, the one descriptive trade form (direction-free cannot be traded, so a side rule is needed; stated
plainly).** Side = the sign of the member's OWN move over the last 30 minutes, ln(C_i(t) / C_i(t − 30)); zero
or missing -> dropped, counted. It is NOT the fund's shock direction (KH-03 / KH-14 own that question). Entry =
the open of the member's bar t + 2 (t + 3 if absent, else dropped). 1R = 0.25 x atr14. Stop 1R on 1-minute highs
/ lows from the entry bar (stop first; gap through -> the bar open). No target. Time exit = the close of the last
bar starting <= t + 90. Costs in every number: **LR8** (`mcf.costs`), with LR8-strict and at-the-quote
(LR8 + 2 x `hs_x`) lines beside; a short counts only when `etb` (all shorts shown beside). Engine label "KH-04
bar-return event study with costs" (KH-05 `analyst_c_trade_capture.py`). It cannot produce a verdict, a setup
card or a backlog line. Prior for scale: KH-03 −0.061R to −0.100R.

Nothing else is registered: no other sigma level as an event list, no 5-minute shock, no residual-return shock,
no other horizon, no % label, no late-day shocks. Anything added later is "exploratory, post-hoc", counted, and
cannot be a finalist.

## 8. Statistics, pass bars, verdicts

**Every row:** n (units or events), sessions, mean of per-session values, **w/o best day, w/o top 2 days,
best-day share, day-clustered t** (`mcf/analytics/robust.py day_t`: t of the per-session values, ONE value a
session) and **carry t** (Newey-West, 5 session lags). No per-row t. Levels beside every difference. Best day
named. The 88 / 53 tier halves of the HOLDOUT shown beside every HOLDOUT row.

**t bars (day t AND carry t must clear it).**
- **Verdict bar 2.15** = Student t, one-sided 5% Bonferroni over the 3 verdict cells P0, A1, B2 (1.67% each),
  140 degrees of freedom; restated with the measured session count (2.16 at 100).
- Lead bar 1.66 = one-sided 5%, uncorrected (PROMISING only).
- Any of the 17 descriptive rows: a surprise needs |t| >= 3.1 (two-sided 5% Bonferroni over all 20) and is a
  lead for a new pre-registration, never a result.

**Conditions.**
- H1. HOLDOUT (P0 − PB1) >= **+1.0 point**, ratio of rates >= 1.20, day t and carry t of P0 >= 2.15.
- H2. HOLDOUT P0 > 0 without the best day and without the top 2 days; best-day share < 50%.
- H3. DEV-score (P0 − PB1) >= +0.5 point with day t >= 2.0.
- H4. Not the matcher or the minute: PB2 under half of P0 on the HOLDOUT.
- H5. A1 > 0 on the HOLDOUT with day t and carry t >= 2.15.
- H6. Quiet members: B2 > 0 on the HOLDOUT and on DEV-score.
- H7. Not one group: P0 > 0 in at least 5 of the scored groups on the HOLDOUT, and the pooled P0 stays > 0
  with its best group left out (arithmetic on rows 12-19, no new cell).

| verdict | rule |
|---|---|
| **PASS** | H1-H7 all hold. Meaning: the tag says who moves beyond the stock's own tape, on both blocks. Output = a registry row and a line in PROPOSALS.md (a who-moves feature for Move Hunt / Kestrel-M), worded "PASS on 141 sessions", with a forward re-score on sessions from 2026-12-28 as the required next step. No setup, no filter |
| **PROMISING** | H2 and H3 hold, HOLDOUT (P0 − PB1) >= +1.0 point, and EITHER t in [1.66, 2.15) OR H1 holds and one of H4-H7 fails (worded by what failed: "the minute, not the group", "only members already moving", "one group"). A named forward re-score is required |
| **FAIL** | anything else. If H5 holds and P0 fails: "FAIL — real against random minutes, but it is the member's own move". If P0 > 0 with t >= 2.15 but under +1.0 point: "FAIL — real but too small". If \|P0\| < 1.0 with t under 1.66: "FAIL — no lift over the own state (effects above the printed MDE are ruled out)" |
| **INFRA** | a floor of section 9 is missed: no verdict for the cells concerned |

The run verdict is the P0 verdict. Lane C is reported in full whatever it is, failures first: the absolute
post-shock hit rate and the list width are shown beside the lift, and if the hit rate is the own move the text
says so. Use of any result as a filter or gate on existing setups, a watchlist switch or a sizing tilt is rule-26
ask-first and is not proposed.

## 9. INFRA floors (checked on COUNTS before any score)

- Sessions: fewer than 160 DEV-score or 130 HOLDOUT good sessions; fewer than **120 DEV-score or 100 HOLDOUT
  sessions with >= 1 event**; median E(s) under 800; either side of the label with fewer than 25 names at more
  than 1% of event minutes.
- Events: fewer than **500 DEV-score or 400 HOLDOUT fund-only events**; fewer than 10,000 HOLDOUT units.
- Group floor (a group failing is dropped before any score, counted, not replaced): presence floor met on
  < 80% of scored sessions; median tagged members an event < 8; fewer than 40 fund-only events in either block.
  **Fewer than 5 of 8 groups left -> INFRA.** CHINA and HOME are the likely drops.
- Member map: a month without a map; a map using a session from month M or later; a member whose `kind` is not
  STOCK.
- Lane B: more than 20% of units without a matched control; PB2 with fewer than half of P0's units.
- Seams: any feature, shock, sigma or map that changes when bars starting after t (or later sessions) are
  removed; any label price from a bar starting at or before t other than the reference; any file with
  min(ts) < 2025-03-01 or a session after 2026-12-23.
- C1: day-list overlap with the stored catalogue under 55% -> "rebuilt day list" wording only.

## 10. Builder, analysts, freeze, skeptics

**Builder** (`code/build_kh15.py` importing `build_kh03.py`, `build_kh04.py`, `build_kh05.py`;
`code/check_build15.py`; scratch `/home/user/kh15-scratch`, under 4 GB, each raw pack deleted after its reduce).
Prints COUNTS only. Files (scratch unless stated):

| file | content | who may open it before the freeze |
|---|---|---|
| `members15.parquet` | month, group, symbol, best fund, residual correlation, rank, returns used | all (no outcome) |
| `shocks15_dev.parquet` | one row per fund shock, DEV-score: session, fund, group, t, side, z, return, sigma, SPY z at t and t − 1, `joint`, fund volume at t − 2..t, tagged members, event id | analysts |
| `units15_dev.parquet` | one row per tagged member (fund-only, joint, BTC, rotated placebo: `tag_kind`): ids, 16 facts raw + percentile, M0 score, matching bins, y, up / down in ATR, m_ext, share made at t + 2 / t + 6, trade-form columns (side, entry, exit, stopped, gross R, LR8 / strict / quote cost), `etb`, `hs_x` | analysts |
| `pool15_dev.parquet` | every class-known STOCK name ranked at each event minute, same columns, `pool_ok` | analysts |
| `ctrlmin15_dev.parquet` | per event and control minute: member hit count and member count | analysts |
| `daycat15_dev.parquet` | the day's 25 + 25 per session with m_dec, m_ext, group | analysts |
| `m0fit_devfit.parquet` | grid rows of DEV-fit (16 facts + y) | builder and freeze only |
| `locked/shocks15_holdout`, `units15_holdout`, `pool15_holdout`, `ctrlmin15_holdout`, `daycat15_holdout`, `m0fit_devscore` (.parquet) | the same for the HOLDOUT (M0 score column empty until the freeze) | **only `code/holdout.py`, after the freeze** |
| repo `build/sessions.csv`, `build/build_counts.json`, `build/member_counts.csv`, `build/check_build.json`, `frozen/m0_devfit.json`, `BUILD.md` | counts by block / group / month, checks, hashes, M0 (DEV-fit) coefficients | all |

Checks: INFRA counts; look-ahead perturbation on >= 10 sessions (bars after t cut: every feature, shock and tag
identical); independent recomputation of shocks, labels and one month's map; SPY K = 3 shock count against
KH-03's (826 DEV events on its window, same definition, by count on common sessions); E(s) rows against KH-05's
BUILD (within 0.5%); locked-block and max-session assertions; keys in no file or log.

**Analysts open only `*_dev` files before the freeze.** Failures first, MDE line first.
- **A** (`ANALYST_A.md`): row 2 with levels (precision against base, events and list width a session), by clock
  third and by group as description of row 2 only.
- **B** (`ANALYST_B.md`): rows 1, 3-7, 12-20; matching fairness table (units against controls on all 16 facts).
- **C** (`ANALYST_C.md`): rows 8-11 + an independent rebuild of the DEV-score P0 (within 0.2 point).

**Freeze** (`code/freeze_holdout.py`): refits M0 on all 280 DEV sessions, writes and hashes
`frozen/m0_alldev.json` and the sha256 of `code/holdout.py`; FROZEN.md; commit + push; THEN one holdout run ->
`HOLDOUT.md` + `holdout/*.csv`. A crash before any cell is printed may be fixed and disclosed; after the first
cell is printed the run is final. Then three skeptics and NOTES.md.

**Skeptics (their numbers win where they disagree).**
- *Leak:* map fitted on later sessions; sigma or norms using session s; bar t + 1 in a feature; class file as a
  survivor filter; HOLDOUT files opened before the freeze; locked block; sessions after 2026-12-23; stale fund
  prints (shock minutes whose fund volume is under 10% of its clock norm).
- *Statistics:* rebuild P0, A1, B2; the member is the shock (P0 with the three highest-`z1` members of each event
  removed, and with `z1` >= 2 units removed); moves already running (P0 by `rng_30` tercile); clock clusters
  (10:00-10:05, 14:00-14:05 events left out); one-day and one-week carry; tier seam; matching fairness; does PB1
  explain P0; the 3-cell bar against every row printed.
- *Costs / use:* C3 and C4 at the quote; a paced GET-only quote sample at t + 1 on tagged hits is allowed to this
  skeptic only (outside market hours, <= 60 requests a minute, <= 800 requests, counted); list width against
  hits per session; SSR / borrow flags.

## 11. Traps named by the dispatcher and where each is handled

| trap | handled by |
|---|---|
| The member is the shock | `z1` bin in the match + M0 (own move including the shock minute); B2 quiet members; statistics skeptic. Fund holdings are not available: stated |
| SPY-jolt minutes | primary on fund-only shocks; J1 is one row |
| Shock inside a move already running | event-anchored next-90-minutes label; `rng_30`, `rng_sofar`, `mv_open` in the match; B2 |
| Clock clustering | controls from the same session AND the same minute (P0, PB2); rank label has a fixed base at every minute |
| Stale prints in thin funds | presence floor, three-bar stale guard, TAN / OIH left out now |
| Group choice as configurations | 8 groups fixed here, per-group rows counted (12-19), dropped groups not replaced |
| One shock tags 20-50 members | one value a session for every t; carry t beside it |
| Move-rich days (KH-08 fence) | same-session controls only; no per-day count is forecast |

## 12. What this study will NOT do

No direction of the shock, no beta out-run, no drift (KH-03 / KH-14). No de-cloned catalogue (KH-24). No news
data. No fixed-clock list (KH-05 / KH-22). No gate, filter, switch, sizing use, setup card or backlog line. No
latency or streaming work: the tag is assumed readable one minute after the shock bar closes and the study
stops there. No read of the locked block or of sessions after 2026-12-23. No second look at the holdout. No
change to any setup, config, ledger, backlog, inbox, decision file or account.
