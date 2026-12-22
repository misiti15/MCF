Educational only — not financial advice

# WB-QUEUE-1222 — pre-registration (written 2026-12-22 ~14:45 ET, before any replay or 2-year scoring)

Task (owner, 2026-12-22): prepare the Workbench tune queue for promising testing-arena setups (ODPREP: ONE tune, at most 2 changes,
pre-registered, a COPY `<parent>-WB<n>`). This is research only: no config, assignment or ledger change. The nightly seat fill places any passing copy.
Rules: CLAUDE.md (ODPREP, WB2 hold, tweaked copies are new setups), research/workbench/RULES.md ("C3-WB reform"),
docs/RESEARCH_RULES.md rule 36.

## 0. Conflict check: does the Workbench hold (WB2) block new tunes? **No.** Checked before any work.
Rule 36 (owner 2026-11-18): "The tunes already running get time to breathe; the WB2 protocol and paired overlays are NOT
applied." It holds (a) the existing tunes and (b) the WB2 / WB2-OVERLAY protocol. It does not stop the ONE ODPREP tune of a
setup that has never been tuned. The record shows new C3-WB tunes approved and run after the hold:
C3-WB5 (ledger 2026-11-19-c3-wb5), WB-TOP30-1204, Workbench 1212 (GY_REVIEW.md), WB-TOP25-1216 and WB-UNIVERSAL-1217.
This round therefore (a) tunes only never-tuned parents, (b) touches no existing copy, and (c) uses the C3-WB split protocol, not WB2.

## 1. Shortlist (live record, journals run_id 1, closed lots, identical signals once, LR8-basis pnl_adj, through 2026-12-21)
Pre-registered bar: a setup live in the testing arena now (Testing A-H, Setup Generator; Graveyard excluded) with live avg R > 0
and avg R w/o best day > 0 on >= 5 active days and >= 10 trades (the docs/live/expected.json "proven" + "rising" groups), and
**never tuned**: no `-WB<n>` copy anywhere, not a WB copy itself, and not screened in an earlier Workbench round (an earlier round
that found no qualifying part still used the ONE tune). Source: trunk docs/live/expected.json (generated 2026-12-22 12:13 ET).

**Every setup at the arena verdict reps (>= 15 active days AND >= 30 trades) has already had its ONE tune** (all 8 in the
"proven" group: 7 parents tuned in WB-TOP30-1204 / WB-NIGHT-1204 / WB-UNIVERSAL-1217, plus RW5-...-WB4, itself a copy). Of the 18 "rising" setups, 11 were already tuned or screened
and 1 is itself a copy (NM-ETF-late-dip-di-long-WB1). That leaves **6 never-tuned setups**, all with fewer than 15 active days:

| Parent | account now | live days / n | avg R | w/o best day | w/o top 2 | Day t | best-day share | up / flat / down (n, avg R) | flag |
|---|---|---|---|---|---|---|---|---|---|
| `GEN-261028-06-RSI5le13-VWAPatrlem0p15-DayRngVsPrevle0p34-MID-BRoplt0p35-hold-short` | Testing D | 8 / 35 | +0.483 | +0.201 | +0.053 | 1.62 | 67% (`1 day`) | 2 +1.29 / 5 -0.86 / 28 +0.66 | down-day heavy (80% of lots); up days untested (2) |
| `NM1-cwt09-g10-vwaploss-short` | Testing B | 11 / 16 | +0.340 | +0.278 | +0.220 | 2.64 | 28% | 1 +1.10 / 6 +0.42 / 9 +0.20 | rare trigger (gap <= -10%); has a derived variant C5-NMW-S-short (ORIGVAR-1218, Testing C) |
| `ULT-HV1-etf-late-pop-fade-short-X` | Testing G | 7 / 23 | +0.188 | +0.119 | +0.137 | 1.29 | 61% (`1 day`) | 0 / 13 +0.26 / 10 +0.09 | no up-day trades yet |
| `LD7-ns1-idxturn-holdtr-long` | Testing C | 8 / 13 | +0.137 | +0.052 | -0.057 | 1.34 | 71% (`1 day`) | 2 +0.39 / 8 +0.28 / 3 -0.42 | low reps (13 trades) |
| `GEN-261205-13-EMAdChgge0p05-RSI14le22-LUNCH-BRvwgt0p6-t05s1-short` | Testing B | 6 / 15 | +0.107 | +0.008 | -0.076 | 0.47 | 94% (`1 day`) | 7 -0.22 / 8 +0.39 / 0 | record carried by one day; no down-day trades |
| `ETFDISP-late-dip-hidisp-long` | Testing G | 10 / 19 | +0.060 | +0.008 | -0.055 | 0.95 | 88% (`1 day`) | 7 +0.08 / 8 +0.19 / 4 -0.24 | **not scorable on the Workbench engine** (below) |

Day type = SPY from the 09:50 reference to the close (up > +0.3%, down < -0.3%; trunk docs/live/spy_daytypes.json). Down-day-only
rule (up-day avg R <= -0.10 over >= 10 up-day trades while down-day avg R > 0): **none of the six qualifies**, because none has
>= 10 up-day trades. GEN-261028-06 is down-day heavy and its up-day behaviour is unknown.
Rule-change context inside the window: ARENA (U2) rulebook from session 2026-12-02 (1R = 0.125% equity, -2R per-setup latch on
closed R in every account, 400 slots); expected.json day-type columns added 2026-12-22 (display only).

**ETFDISP is excluded from validation.** Its module needs the daily market column `disp_prev` (prior-session dispersion). The
Workbench engine's frames carry only spy_fo / qqq_fo / breadth / breadth_open / qqq_vwap, so the module's fail-safe returns no
signal. Scoring it would need an engine change (ENG1-A: no new one-off simulators), so it stays in the queue as "not validated: engine".

## 2. Method (fixed now; WB-TOP25-1216 / WB-TOP30-1204 method unchanged except where stated)
- **Split (C3-WB rule 3).** Per parent: live traded sessions through 2026-12-21 in every non-Graveyard account; FIT = first
  ceil(D/2) traded sessions, CHECK = every session after the last FIT session through 2026-12-21 (split.json).
- **Menu: exit / frequency parts only.** All 5 scorable parents are PROVEN (live avg R > 0 and > 0 w/o best day), so C3-WB rule 1
  allows only the E parts of the fixed 1204 menu (code/parts.py, unchanged): exit geometry switches, R unit x1.25 / x0.8, trail
  0.75R (holdtr), time stops, refire on (parent avg R > 0) / off, SPY exit 0.3%. Each part carries the market mechanism written in
  code/mechanism.py before scoring; a pick without a mechanism is not a copy.
- **Pick rule (unchanged).** A part qualifies when FIT n >= max(8, 40% of the parent's FIT n), FIT avg R >= parent + 0.02 and FIT
  avg R w/o best day >= parent's. Ranked by (avg gain + w/o-best gain); top 2 from different part groups = copies WB1, WB2; their
  combination = WB3 only if it beats both on FIT. At most 2 changed parts per copy.
- **Legs (identical pipeline for parent and copy).** CHECK = "Session replay (lab frames)" of the parent's CHECK sessions;
  2Y = "2-year backtest" 2024-10-01..2026-10-08 **minus 2025-03** (see the engine note), locked block 2024-11-01..2025-02-28 never
  read or requested. Costs in everywhere (LR8 basis + short borrow, bench10 add_r); testing book as live (100 lots per setup,
  <= 3 per symbol, stop-cost filter 0.15R, -2R per-setup daily latch, shorts ETB >= 90% from mcf-data-borrow 11-04..12-22, price >= $5).
- **Pass (C3-WB rule 4 / RULES.md 2026-11-16).** The copy meets or exceeds the parent's avg R (within 0.01R or >= 95%) on BOTH legs,
  and is not worse on avg R w/o best day or worst day by more than 0.02R / 10%; fewer than 10 CHECK trades = no evidence = FAIL.
  The final pass stays the paired shadow A/B in testing (40+ paired trades, 5+ sessions). Every configuration is counted.
- **Target account (twins apart).** A passing copy goes to a testing account that is not the parent's account, and not one that
  holds a twin or derived sibling (same family or symbols). The nightly seat fill places it after the close; this round writes no config.

## 2b. Target accounts (fixed before scoring; twins / family apart; Testing H (ex-Primary) is not used for new copies)
Source: trunk docs/live/assignments.json (session 2026-12-21) and config twin_group tags. Seats now: A 14, F 19, G 18, H 13,
E 22, C 23, D 22, B 24.
| Parent (account) | kept out of | target for a passing copy | alternate |
|---|---|---|---|
| NM1-cwt09-g10-vwaploss-short (B) | B parent; C (C5-NMW-S-short, derived from NM1); G (CWT09-gapdn-vwaploss-g10-short); F (its WB4 copy) | Testing A | Testing E |
| GEN-261028-06-...-MID-...-hold-short (D) | D parent | Testing E | Testing F |
| ULT-HV1-etf-late-pop-fade-short-X (G) | G parent + ETFDISP; H (NM-ETF-late-dip-di-long: same W list, opposite side); B (its WB1); C (ULT-22 wide ETF long); D (ULT-HV2 ETF snap long) | Testing A | Testing E |
| GEN-261205-13-...-LUNCH-...-t05s1-short (B) | B parent | Testing F | Testing E |
| LD7-ns1-idxturn-holdtr-long (C) | C parent (+LD2, LD6); B (LD1 = twin_group LD-NS1, LD3 idxturn); D / E / F (LD4 / LD8 / LD5 breadth-turn longs) | Testing A | Testing G |

## 3. Engine and data (rebuilt in this container; labels per rule 31)
The history2y lab frames are not in this container, so they are **rebuilt from GET-only Alpaca SIP 1-minute bars** (after 16:05 ET)
with the same per-symbol pipeline (research/history2y/build_frames.py == code/build_new.py: 1-minute -> 5-minute ->
mcf.research.setup_lab.build, adv20 from the 1-minute daily table; lab context per month by context_from_frames) for all 1,226
lab symbols over 2024-09-16..2024-10-31 and 2025-03-01..2026-12-21. Because the locked block is never downloaded, 2025-03 has no
proper warm-up and serves as warm-up only. It is left out of the 2Y leg; that leg is a deviation from 1216 and applies to parent and copy alike.
Engine code = WB-TOP25-1216 code/ (copied into code/), with three changes made before scoring:
1. **Module load name** (wbcore.load_mod): modules load as `lab_<setup name>`, the way the live LabStrategy loads them. The 1204/1216 loader
   replaced "-" by "_", and H5V-style modules choose their leg from the name suffix ("-X"). ULT-HV1-...-X would have run H5V's
   default leg F (a LONG ETF RSI collapse) instead of leg X (the short ETF late-pop fade it trades live). No earlier round scored an
   H5V parent (checked), so no past result is affected.
2. **Head rows** for the CWT09 trigger (NM1) are rebuilt from this round's 1-minute cache (code/headtail.py, bench10's
   head_rows_from_1min aggregation), because research/bdi/cwt/test_b/data/headtail.parquet is not in this container.
3. **Paths and dates**: frames / context / cache under the round's scratch dir; split and live record through 2026-12-21.

Copies, results and the queue: QUEUE.md, PROPOSALS.md, NOTES.md (after scoring). Configurations are counted in results.

## 4. Pre-registered copies (fixed 2026-12-22 ~16:50 ET, BEFORE scoring; chosen on the FIT half replay only)
FIT screen = Session replay of the FIT sessions, E menu (exit / frequency parts only; all 5 parents proven). 50 configurations
were screened: NM1 10, GEN-261028-06 9, ULT-HV1 10, GEN-261205-13 10, LD7 11. The raw output is in screen.json and the copies in prereg.json and copies/.

| parent | FIT parent (n, avg R) | copy | changes (<= 2) | mechanism |
|---|---|---|---|---|
| NM1-cwt09-g10-vwaploss-short | 22, +0.288 | none | no menu part passed the FIT screen; best avg t1s05 +0.491 lost w/o-best (0.171 vs 0.236) | - |
| GEN-261028-06-...-hold-short | 32, +0.715 (best day 91%) | -WB1 | R unit 0.25 -> 0.20 x daily ATR | see prereg.json `mechanism` |
| ULT-HV1-etf-late-pop-fade-short-X | 3, +0.483 | none | 3 FIT trades: no evidence to pick on | - |
| GEN-261205-13-...-t05s1-short | 5, +0.153 | none | no part beat the parent | - |
| LD7-ns1-idxturn-holdtr-long | 13, -0.186 (live FIT was positive; replay disagrees) | -WB1 / -WB2 / -WB3 | WB1 time stop 60 min; WB2 R unit 0.20; WB3 both | see prereg.json |

LD7 has three scored candidates, but ODPREP allows ONE tune per setup: at most one of them is queued, the best by CHECK avg R
among those that pass, and all three count as configurations. Module/stub parity (verify.py, 2026-09 + 2026-12): 8/8 OK, 0 mismatch.

Educational only — not financial advice
