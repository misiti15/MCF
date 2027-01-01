Educational only — not financial advice

# KH-15 DISPATCH — a group fund's shock as a direction-free "this group is in play" tag (dispatcher / dedup, run 2027-01-01-09 KH)

Research only. Nothing scored, **0 configurations tried**, 0 Alpaca requests, 0 MarcoFlow requests, 0 bar downloads.
Written 2027-01-01 (holiday, market closed). GitHub: 2 REST calls (release tag list; asset count and size of
`bars2y-2026-06`: 42 files, 423 MB; no file opened). Row KH-15 was claimed and pushed in commit e9f0c5dc. This stage
commits DISPATCH.md only; REGISTRY.md is not changed.

## Verdict in 8 lines

1. **PROCEED with KH-15. Not a duplicate: about 30% covered.** Not a rule-26 topic as a measurement (Part 4).
2. Already known (the 30%): ONE group. 3-sigma one-minute bitcoin-fund shocks sat next to **94 of 255** crypto-stock
   catalogue moves against **65.6** expected from random minutes of the same sessions (DEV, p < 0.001) and **51 of 97
   against 28.8** (holdout, p 0.0005); opposite-direction shocks "flagged" as many (91 / 46); precision lift nil
   (−0.18 / +0.10 points); the group is < 2% of the catalogue; the catalogue was INFRA (57.7% overlap) and the row
   was post-hoc (KH-03, bar study).
3. Also known: on days when an industry fund has moved far from its open, members already leading it go on to be
   same-side top-25 rest-of-day movers at **13-14x the base rate** (SX1), lone movers in a quiet sector 11.6-12.6x
   (SX4), laggards 0.88x (SX2): the lift sat with the name's OWN move, not with the fund (movehunt_1209, 2-year
   screen, 60 configurations, 0 pass as trades).
4. **Never done:** a one-minute fund shock as the trigger for 8-10 groups; the next-90-minutes mover label anchored
   at the shock; and the test that matters, **(b) lift over what each member's own move so far already says**.
5. **Never done:** the same with market-jolt minutes taken out (half of KH-03's bitcoin shocks were also SPY
   2-sigma minutes), and coverage: how many of the day's 50 the tag can speak to across all groups together.
6. Fences: KH-14 keeps SPY-jolt minutes and the beta out-run; KH-08 the per-day count; KH-24 the de-cloned list;
   KH-03's bitcoin group is reported apart (its holdout was already read). Part 5.
7. Reuse: KH-03's shock finder, same-session random-minute null and pack loader; KH-05 / KH-06's catalogue and
   own-move facts; two stored member maps. The old scratch folders are gone: bars must be pulled again (Part 6).
8. **Honest prior:** (a) over random minutes very likely positive but mostly volatility clustering; (b) over the
   member's own move **0 to +1 point of precision, most likely no lift**; coverage a few % of the 50. Part 7.

## Part 1 — what was searched

| where | key words | hits read |
|---|---|---|
| `research/kestrel/REGISTRY.md` (all lanes) | sector / group / theme fund, shock, jolt, peer, sympathy, industry, in play, spillover, lead-lag | KH-03, KH-05, KH-06, KH-08, KH-14, KH-24, KH-33, P26, P27, P42, E-B4, E-B14, E-B37, E-B41, E-B48, E-I13, KM-14, KM-22 |
| `research/explorer/TOPICS.md`, `INDICATORS.md` | same | B4 (done), B14 (done), B37, B41, B42, B48, B61, B78 (open, Explorer's), I13 (Explorer-Ind's) |
| `research/backlog.jsonl` titles (1,315+ lines) | same + semis / biotech / miners / basket / cluster | 75 title hits; 14 read in full (table below) |
| `research/` folder names (213) and NOTES / REPORT / RESULTS headlines | same | movehunt_1127, movehunt_1209/sector-index, bdi/mh4_1122, bdi/indexlink, bdi/ex30/peer, guild/1109 (SC2, QP1), guild/1111 (DISP1), hunch/v2_1209/features-context, pairs_1127 / residmap_1127, explorer/2026-12-24-B-sector-leaders |
| `research/kestrel/KNOWLEDGE.md` | same | lines of 2026-12-28 (KH-03), 12-30 (KH-05), 12-31 (KH-06) |

## Part 2 — nearest neighbours, with their numbers

Every number below is its source's, labelled by source. None is Live trades unless said.

| # | prior work (file) | what it asked | result | what it shares with KH-15 | what it leaves open |
|---|---|---|---|---|---|
| 1 | **KH-03** `research/kestrel/runs/2026-12-28-KH-crypto-equity-lead/NOTES.md` section 5, `SKEPTIC_STATS.md` (bar study, 2-year history bars + Live session bars) | Does a 3-sigma IBIT / ETHA minute lead 18 crypto stocks beyond beta? Capture shown for information | Lead FAIL (+1.8 / +2.0 bp, day t +0.91 / +0.68). Post-hoc: shocks flagged 94 of 255 catalogue moves vs 65.6 expected (DEV), 51 of 97 vs 28.8 (holdout); opposite-direction shocks 91 / 46; in the 30 min BEFORE a move starts 18 same vs 31 opposite, 20 vs 21; precision lift −0.18 / +0.10 points; 0.33-0.36 flagged movers a session (0.7% of the 50) | Same trigger form (3-sigma one-minute fund move after 09:50), same null (a), same catalogue family | One group of 8-10; catalogue INFRA; flag = "a shock within the move's window", not "member is a top-50 mover of the NEXT 90 minutes"; no control for the member's own move; post-hoc, never pre-registered |
| 2 | **SX1 / SX2 / SX4** `research/movehunt_1209/sector-index/RESULTS.md` (2-year screen, 60 configurations) | Trade members of an industry fund that is >= 0.5-0.75 ATR from its open and beyond SPY (leader, laggard, lone mover) | 0 of 60 pass (best VALIDATE day t 0.03). Forward lift to a same-side top-25 rest-of-day move: SX1 14x / 13x, SX4 12.6x / 11.6x, SX2 1.4x / 0.88x. Finalists in 3.1-3.8% of the day's top-25 moves; live catalogue +18 of 1,050 | Fund state as an "in play" mark for members; forward who-lift measured | Fund LEVEL from the open (a day state), not a one-minute shock; directional; lift sits where the name already leads (SX2 laggards: none), which is exactly KH-15's control (b) and was never separated |
| 3 | **KH-06** `research/kestrel/runs/2026-12-31-KH-down-moves-up-days/NOTES.md` (bar study) | What 09:50 / 10:30 knows about the 25 down-movers, incl. sector facts | 12 side-aware facts (incl. strength vs the sector fund, sector move) −0.79 points of recall@50 (141 holdout sessions, w/o best day −0.89, w/o top 2 −0.98, day t −1.52; DEV −1.37); sector-mapped names only +0.22 (t 0.41); "weaker than its sector" +2.45 points on the down list but no separation from the up list | Sector-fund facts added to a who-moves ranker | Fixed decision times (09:50 / 10:30), fund level not shock, asked for SIDE |
| 4 | **KH-05** `research/kestrel/runs/2026-12-30-KH-afternoon-movers/NOTES.md` (bar study) | 12:00 who-moves list | +6.67 points of recall@50 over the 09:50 facts (141 sessions, w/o best day +6.36, w/o top 2 +6.19, best-day share 5%, day t 11.2); fresh names only +1.31 (t 2.02); gain = the name's own range today | Defines the own-move baseline KH-15 must beat (today's range, volume, VWAP distance) | No group information at all |
| 5 | **KH-02** `research/kestrel/runs/2026-12-28-KH-midsession-news/NOTES.md` (bar study) | Mid-session headline, event-anchored | Headline name 4.69% vs 3.57% for an equal-move no-news name to be among the 50 biggest movers of the next 90 minutes (n 4,610, 93 sessions, w/o best day +1.11, w/o top 2 +1.01, best-day share 10%, day t 2.86; t 1.63 with tight matching) | **The label**: "among the 50 biggest movers of the next 90 minutes", event-anchored, matched on own move | A headline tag, not a group tag (KH-11 keeps its forward score) |
| 6 | **MH4 / mh-1121** backlog `mh-1102-open-group-move`, `mh-1121-peer-cluster-laggard` (`research/bdi/mh4_1122/REPORT.md`; 2-year backtest, 16 + 16 configurations) | Trade a name with / behind its peer group's opening move | All fail as trades (CHECK −0.037R, 7,698 trades, t −0.84); excess over a day-matched random +0.05..+0.17R (t up to 2.71) | "The group carries cross-sectional information" | Direction and R at 09:40-09:50, not who-moves after an intraday shock |
| 7 | **guild SC2** `research/guild/1109/sc2/PLAN.md`; **mh-1121-crypto-complex-follow** | IBIT 15-minute shock -> 9 crypto stocks at 30 / 60 min; IBIT 09:50 state -> members | 0 of 12; FIT +0.148R -> CHECK −0.157R (t −1.49) | Crypto group only | Direction, trades |
| 8 | **Explorer B4** `research/explorer/2026-12-24-B-sector-leaders/NOTES.md` | Sector funds leading / lagging SPY | −1.25 bp a day vs 13.4 bp cost, 0 of 124 rules | Sector funds as signals | The fund vs SPY, for direction; members never asked |
| 9 | **ix-leadlag** `research/bdi/indexlink/NOTES.md` | Stock follows a 1-minute SPY / QQQ move | Lead real (lag-1 corr 0.035) but 0.5-1.6 bp vs 6.2 bp cost, all 12 negative | One-minute fund move -> stocks | Index, direction, 1-15 minutes |
| 10 | **DISP1**, **bdi1130-secdir-k6**, **bdi1201-secpersist**, **ex30 PR1-PR5**, **mh-1029-earnings-sympathy** (backlog) | Sector-direction and sympathy trades | All fail / parked (SECDIR CHECK −0.056R, t −1.99; sympathy longs −0.047..−0.092R; DISP1 −0.028 ATR, t −0.70) | Group membership as information | All direction + R |

Explorer queue rows that touch the theme and stay **theirs** (not started, not taken): B37 (peers of a stock whose
rule fired), B41 (stocks that over- or under-move a sharp morning index move), B42 (are 6x jumps in gold / oil /
bond / China / small-cap funds given back: the FUND's own path), B48 (lone signals), B61, B78, I13 (sector fund vs
SPY leadership). None conditions member stocks' who-moves odds on a fund's one-minute shock.

## Part 3 — coverage estimate: about 30%

| piece of the KH-15 question | weight | covered | by |
|---|---|---|---|
| Does a fund shock sit next to member catalogue moves more than random minutes (a)? | 25% | about half (one group, both blocks, INFRA catalogue, post-hoc) | KH-03 |
| The same across 8-10 groups, pooled and per group | 20% | 0 | — |
| Lift over the member's own move so far (b) | 30% | about a quarter (SX1 vs SX2 hints the lift is the own move; KH-02 / KH-05 give the matched design and the baseline) | movehunt_1209, KH-02, KH-05 |
| Direction-free, next-90-minute event-anchored label; precision vs base and recall of the 50 | 15% | about a third (label and scoring exist; never applied to a group tag) | KH-02, KH-03 |
| Coverage of the 50 and market-jolt split | 10% | about a third (one group: < 2%; half of IBIT shocks are SPY jolts) | KH-03 |

Sum: 12 + 0 + 8 + 5 + 3 = **about 28-30%**. Same mechanism AND same population AND same horizon holds for one
group only. Under half: **not dup**, KH-15 keeps its claim; KH-16 is not claimed.

## Part 4 — rule-26 guardrail check

Not a guardrail topic as asked: who only, no trade, no setup, no account, no day-type switch, no sizing, no cap.
Lines the run must not cross, each with the prior number to flag if it is ever tempted:
- **No gate / filter on live setups from the tag** ("gates on proven setups", STOP2 "live per-setup filters from
  short samples"). A tag that passes goes to the registry as a measurement; any use is a Decision Desk question.
- **No latency / streaming project.** A one-minute tag is only usable if seen fast; the run states the decision
  minute it assumes (close of the shock bar + 1 minute, entry-free) and stops there. KH-03: 86-91% of the move is
  made 2 minutes after the shock.
- **No day-type on/off switch**: the tag is per group and per minute, never "trade / do not trade today".
- **GEN output without a mechanism**: the mechanism is stated (group-level news or flow reprices all members; a
  fund shock is the first public print of it) and falsified if lift (b) is nil.
- No trade form at all. Prior for anyone who wants one: KH-03 −0.061R to −0.100R after LR8-strict; SX 0 of 60.

## Part 5 — fences against open neighbours

| neighbour | it keeps | KH-15 must |
|---|---|---|
| **KH-14** (open, forward-only) market-jolt minutes | SPY >= 2-sigma minutes, highest-beta groups out-running beta over 5 minutes, jolt as a who-tag, scored once on sessions from 2026-12-28 | Split every fund shock by "SPY also >= 2 sigma in that minute or the one before" (known at the bar close). **Primary = fund-only shocks** (no SPY jolt), best on the fund's SPY-residual minute return; joint minutes are one reported row, not analysed further. No beta out-run, no drift, no direction. No session after 2026-12-23 |
| **KH-08** (claimed) move-rich days | Forecasting HOW MANY big moves a session has from 09:50 facts | Use only same-session controls (random minutes, matched names of the same session and minute), so a move-rich day cannot create the lift; never forecast a per-day count |
| **KH-24** (open) de-cloned list | Rebuilding the mover list with beta x SPY removed / one row per underlying and re-asking the standing rankers | Keep the standing catalogue definition. Members = common stocks only; the fund itself, its leveraged / inverse twins (SOXL, SOXS, LABU, NUGT, DUST, FAS, ...) and single-stock leveraged funds are never members and never count as hits. A "catalogue without funds" view is one sensitivity row at most |
| **KH-03** (done) | Bitcoin / ether driver, directional lead, the post-hoc capture row | Report the bitcoin group **apart**; it is not in the pooled primary (both blocks were already read for it). Do not re-test any drift |
| **KH-05 / KH-22 / KH-25** | 12:00 list and its forward re-score, fresh afternoon movers | Use their own-move facts as the baseline only; no fixed-clock list is rebuilt |
| **KH-11 / KH-33 / KH-10** | Headline tags (own, peer) | No news data at all |
| **Explorer B37 / B41 / B42 / B48 / I13** (theirs) | Stock-rule peers, index-dragged stocks, big fund jumps given back, lone signals, fund-vs-SPY leadership | Trigger is the fund's minute, outcome is member who-moves; never the fund's own later path, never a stock rule |

## Part 6 — what can be reused

**Data (stored, public release assets of misiti15/mcf; nothing downloaded yet).**
- 2-year history bars `bars2y-2025-03` .. `bars2y-2026-10`; Live session bars `bars-2026-10` .. `bars-2026-12`
  (one 1-minute pack a session; about 0.4 GB a month, about 9 GB raw in all: download, reduce, delete, as KH-03 /
  KH-05 did, to stay under 4 GB). Tags `bars2y-2024-09` / `-10` exist: **do not open** (task rule; and
  2024-11-01..2025-02-28 is the locked block, not on the release list anyway).
- **The prior scratch folders (`/home/user/kh03-scratch`, `kh05-scratch`) no longer exist.** Reduced grids,
  catalogues and sigma tables must be rebuilt (KH-05: reduce 7 minutes in 4 shards + 5 minutes of checks).
- Sessions: KH-05's table, 457 packs, 451 good; DEV 2025-03-31..2026-05-21, purge, HOLDOUT 2026-06-01..2026-12-23
  (141 good sessions); warm-up 2025-03-03..03-28; bad sessions listed in KH-05 BUILD.md (half-day 2026-11-27, short
  packs 2026-12-02, 2026-12-15). Last usable session **2026-12-23**.
- Fund bars are in the packs as ordinary tickers: KH-06 found all 17 sector funds present on 431 of 431 sessions.
  To verify in the build for the theme funds (SMH / SOXX, XBI / IBB, GDX, XLE / XOP, KRE, TAN, KWEB, IBIT, XHB,
  IGV, JETS, URA): presence per session and **minutes with a trade** (thin funds such as TAN, KWEB, URA may have
  many empty minutes; KH-03 found 42% of spot crypto bars empty). A fund failing a pre-set presence floor is dropped
  before any score, and counted.

**Code (reuse; no new one-off simulator: this row has no trade, so no simulator at all).**
- `research/kestrel/runs/2026-12-28-KH-crypto-equity-lead/code/build_kh03.py`: `list_assets`, `download`,
  `footer_range` (date guard before every read), `load_minute_grid`, `z_series` / `find_shocks` (trailing-sigma
  z, 1-minute form, K = 3, 31-minute refractory, bar start 09:50-15:25), `placebo_candidates`, `catalogue_raw` /
  `build_catalogue` (best 90-minute move per symbol and side on a 5-minute grid from 09:50, ATR14 units, top 25 a
  side), `build_priors` (prior-20-session sigma, beta, ATR). `check_build.py`: perturbation (no look-ahead) and
  independent-recomputation checks. It already builds `SPY_1m_K3` / `QQQ_1m_K3` shocks (826 / 843 DEV events) for
  the jolt split.
- `research/kestrel/runs/2026-12-30-KH-afternoon-movers/code/build_kh05.py` (`cat_raw`, session table, the own-move
  facts) and `skeptic_stats_common.py` (day-clustered t, w/o best day, w/o top 2, best-day share, carry t).
- `research/kestrel/runs/2026-12-28-KH-midsession-news/code/analyst_c.py` / `build_events.py`: the event-anchored
  "among the 50 biggest movers of the next 90 minutes" label and the equal-move matched control.
- Statistics conventions: `mcf/analytics/robust.py` (Day t, w/o top 2). `mcf.costs` is not needed (no R), but the
  spread-gate share of flagged movers can be quoted from KH-05 (26% of hits fail the live spread gate).

**The 90-minute mover label (two stored definitions; the PREREG must pick ONE as primary).**
- *Catalogue (KH-03 / KH-05 / KH-06):* per session, eligible names (price $5+, ATR 1%+, dollar volume floor $95M,
  $75M in KH-05 / KH-06), best 90-minute move per symbol and side from a 5-minute decision grid 09:50..15:30, ATR14
  units, 25 biggest up + 25 biggest down = the day's 50. KH-03's rebuild overlapped the stored live catalogue at
  57.7% with the $95M floor (INFRA) and 62.3% at $75M: use the KH-05 build ($75M), which passed.
- *Event-anchored (KH-02 / KH-11; the wording of the KH-15 row):* at the decision minute, rank every eligible name
  by |move| over the NEXT 90 minutes in ATR14 units; hit = in the top 50. Base rate about 50 / 1,165 = 4.3% of
  eligible names; KH-02 measured 3.57% for matched no-news names. This is the cleaner label for a minute-stamped
  tag (no "shock inside the move" credit, the flaw of KH-03's capture row) and is recommended as primary, with the
  day catalogue as the recall / coverage view.

**Group membership maps (both stored, both with a caveat).**
- `research/bdi/upshort_1222r2/sector_map.csv`: 1,156 names -> 17 funds (SMH 76, XBI 50, KRE 34, XLE 61, XHB 59,
  IGV 58, XRT 104, XLI 180, ... , 84 unmapped), **fitted 2023-10-02..2024-09-30: before every scored session,
  clean.** Has `corr`, `margin`, `resid_corr` for a "close member" cut. No gold miners, solar, China internet or
  bitcoin groups.
- `research/movehunt_1209/sector-index/peermap.csv` (+ `build_peermap.py`): 1,225 names -> 32 funds by residual
  daily correlation, with beta (SOXX 64 + SMH 24, XBI 27 + IBB 32, GDX 34 + GDXJ 23, KRE 84, XOP 30 + XLE 26 + OIH
  14, KWEB 19, IBIT 16, URA 21, JETS 39, ...). **Fitted on 2024-10 + 2025-03..08, which is inside the DEV block:
  look-ahead for DEV sessions before 2025-09.** Use it only for sessions from 2025-09-01, or re-fit it point-in-time
  with `build_peermap.py` (the better choice; 2024-10 must not be read under this run's rules). No solar group.
- KH-03's 18 crypto names (its PREREG) for the bitcoin group, reported apart.
- Class flags: `research/explorer/2026-12-26-B-tradable-shorts` classes (common / fund / leveraged; 13.8% of rows
  unclassified, and the `lev` flag misses UVIX, FNGU, NVDX: KH-05).

## Part 7 — honest prior and design warnings for the PREREG

- **(a) vs random minutes of the same session: expected positive** in most groups (KH-03: 1.4-1.8x the expected
  count for bitcoin). It is the weak test: volatility clusters, and a fund is the sum of its members, so a big
  member minute IS partly the fund minute.
- **(b) over the member's own move so far: expected 0 to +1 point of precision on a 4% base, most likely "no
  lift".** Reasons: SX2 laggards of a moving fund had 0.88x the base rate while leaders had 13x; KH-03's precision
  lift was −0.18 / +0.10 points; KH-02's headline lift fell from +1.23 to +0.88 points (t 1.63) under tight
  matching; KH-10's own-headline tag added nothing outside the price list (matched −0.18 points). A pass would need
  roughly +1 point at day t >= 2 on the holdout AND on DEV, w/o best day and w/o top 2 still positive.
- **Coverage is small by construction:** one group was < 2% of the catalogue (0.7-0.9 movers a session); 8-10 groups
  of 20-80 common-stock members might reach 10-20% of the 50 on paper, and the flagged share far less (KH-03: 0.33-0.36
  flagged movers a session). State the "movers the tag could ever speak to" ceiling before any lift.
- **Mechanical traps to pre-register against:**
  1. *The member is the shock.* NVDA moves SMH. Take the member's own shock-minute return out: control (b) must
     match on the member's move up to and INCLUDING the shock minute (own |z| that minute, move from the open, range
     so far, relative volume), and a row "members holding < 2% of the fund" or "fund return with the member left
     out" is not available without holdings, so use the own-minute match and say so.
  2. *Market minutes.* Half of IBIT shocks were SPY jolts. Primary on fund-only shocks (fence, Part 5).
  3. *Shock inside a move already running* (KH-03: same-direction shocks led only inside moves under way). The
     event-anchored next-90-minutes label and the own-move match remove it; show fresh members (own move so far
     under a fixed size) as their own row.
  4. *Clock.* Shocks cluster at 10:00 data and 14:00 Fed minutes; controls from the same minute of the same session
     (other groups' members with an equal own move), not from other days (KH-03's prior-session placebo had 19-46%
     power and lost 20% of events).
  5. *Thin funds:* a 3-sigma minute in a fund with empty minutes is a stale print. Floor on trades per minute.
  6. *Group choice is a configuration.* Fix the 8-10 funds and the member rule before any score; count every
     group x sigma x label variant. KH-03's holdout was read for bitcoin; for the other groups the holdout
     (2026-06-01..2026-12-23) is unread for this question and is scored once.
  7. *Counts are not independent:* one shock tags 20-80 members. Day-clustered t on one value a session; show w/o
     best day, w/o top 2 days, best-day share and the carry-adjusted t, per group and pooled.
- **Optimistic reading kept open:** a tag that adds nothing to precision can still be useful as a cheap "which
  20-80 names to watch this hour" list if its members' hit rate after a shock is well above base in absolute terms;
  report that absolute rate and the list width beside the lift, and say plainly that it is the own move doing it
  if so. Where a group shows lift (b) in both blocks, the next step is a registry row, not a setup.

## Part 8 — requests made by this stage

GitHub REST: 2 (release tag list; one release's asset count and size). Alpaca 0. MarcoFlow 0. Files opened from
the releases: 0. Locked block: not read. Sessions after 2026-12-23: not read. Configurations scored: 0.
