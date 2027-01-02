# top5_0102 pre-declaration: lean one-knob execution grid for the top live setups (Saturday weekly)

*Educational only - not financial advice.*

Written 2027-01-02 after the live ranking (`live_rank.py`, live paper trades only) and the Part A live bucket reads,
**before any T3 / T2 bench row below was scored**. Results go in `NOTES.md`; this file is not changed afterwards.

## 0. Context
- GUARDRAILS (CLAUDE.md, rule 26): "top-5 execution tunes", new CWT12/CWT14 variants, 3-5 stacked changes and **gates on
  proven setups** are on the stop list; the scheduled run continues lean (C3-LEAN not approved) and no extra top-5 work is
  done beyond it. Prior results: `research/consultant_p3/RESULTS.md` (top-5 tunes: 0 live winners; nightly Part B 378
  variants, 0 to Testing); `research/bdi/top5_1219/NOTES.md` 0 of 39 pass (10 beat the parent, all still negative);
  `research/bdi/top5_1205/NOTES.md` 0 of 60; 12-26 and 12-12: Part B not run. Expectation tonight: most likely 0 passers.
  Optimism (owner 2026-11-04): look for the exit knob that turns a gross edge into a net edge - ST3-FD is the one setup
  here with a positive clean-window half (2y base book T3 +0.125R LR8) and a live record positive w/o its top 2 days.
- Therefore: every row is ONE change, **exit / execution knobs only** (all four scored setups sit in Testing H, the old
  Primary: no entry gate, no time-window cut, no live loser-pattern filter). Settled families are not re-tested: wide stop
  x1.5, hold-to-close, RW3/RW5 target x1.25, gap-up short switch (top5_1128 s0), "do not tighten the stop" is re-checked
  only on the first-time setup. No CWT12/CWT14 setup is in the list. Workbench hold (WB2) and the <= 2-change limit apply.
  Nothing is deployed; "meets / beats parent" is not a pass.

## 1. Selection (live, rule 7: paper)
Sessions 2026-12-24 (half day), 12-28, 12-29, 12-30, 12-31 (01-01 holiday). Testing H (`primary`) + Testing G (`testing`)
+ Testing A (`testing2`) journals, `runs.kind = 'paper'`, ET timestamps, LR8 R, S6 / GEN-* out, copies their own setup.
Live count: RW5-FD 46, RW3-FD 41, NM-MF3 22, ULT-05-long 22, L3-fromopen-FD 13, ST7-FD-WB1 2, NM-ETF 2, ST1-ordn-FD 2,
CWT05-flush-m05-v5 1, ST3-FD 1, RW6G1-FD-WB3 1, ST7-FD 1, ULT-HV1-X 1 (13 setups traded in the window).
- **Out - tuned in the last 3 runs (12-26 none, 12-19, 12-12 none), no setup / exit change since (ledger: moves only):**
  RW5-FD, RW3-FD, NM-MF3, L3-fromopen-FD (all 12-19).
- **Out - not in the round-5 bench inventory (lane6 roster, 58 setups):** ST7-FD-WB1, ST1-ordn-FD, RW6G1-FD-WB3, ST7-FD
  (Graveyard from 12-29, GY-MOVE-1228), ULT-HV1-X.
- **Scored (4; no fifth eligible setup traded in the window):**
  1. ULT-05-withgap-cont-long (22, H; last tuned 12-05). Structural stop, no target, 45-minute time stop, 10:15-14:00.
  2. NM-ETF-late-dip-di-long (2, H; 12-05). t05s1 long, 14:00-15:00.
  3. CWT05-flush-m05-v5-long (1, H; 12-05). t05s1 long, 09:50-15:00. A CWT05 setup, not CWT12 / CWT14.
  4. ST3-rsi5up-short-pm-t1s1-FD (1, H; **first top-5 tune**; #5 on the Part A top 20). t1s1 short, 09:50-15:00, no refire.
  Below #1 the 5-session live counts are 1-2 trades: anecdotes; the live description uses each setup's whole record.

Rule changes inside the Part B live window (ledger effective dates): 12-28 ROT-B8 (3 arena setups to the Graveyard),
GEN-WEEKLY-1227, ACCEL-LATESTART (alert only); 12-29 GY-MOVE-1228 (CWT05-m075-v3 and ST7-FD to the Graveyard),
GEN-EXTRA-1228; 12-30 GEN-EXTRA-1229. None changes a scored setup's entry / exit block; seat fills change who competes
for slots. After the window: ROT-B9 (no moves), SEATFILL-1231, WK02 watchdog cap (01-04), EARNFIX (01-05).

## 2. Bench, costs, windows
- Engine: the round-5 bench (`research/pyramid_1124/round5_1205/r5lib.py` via `evalx.build` + `score_trades`), as used by
  top5_1205 / top5_1219 (ENG1-A, no new simulator). Raw hits: the round-5 T2 / T3 files (read-only).
- **1-minute bars:** the round-5 T2 / T3 bar caches are no longer on disk. They are rebuilt tonight for exactly the
  symbol-days of the four setups' raw hits (4,735 symbol-days) with the same request as `research/history2y/download.py`
  (Alpaca market-data GET, SIP, split-adjusted, RTH, `rth(normalize())`), into a scratch cache (`build_cache.py`).
- **Parity gate:** each parent rebuilt tonight must reproduce lane 6 (`out/lane6_roster.json`) n and LIVE-L avg on both
  windows (|d avg| <= 0.002R, n equal). A setup failing parity is reported, not scored (a split since 12-05 can move a
  re-downloaded price series).
- Costs: **LIVE-L decides** (r5lib `costs`); LR8 and gross shown.
- Split: T3 2021-01-04..2022-12-30 = TRAIN; T2 2023-01-03..2024-09-13 = VALID; the open / live window (10-06..12-31 paper)
  is read descriptively only. The 2024-26 frames are generator-mined and not scored. Locked block
  2024-11-01..2025-02-28 never read (asserted; the rebuilt cache only holds dates <= 2024-09-13).

## 3. Grid (one knob per row): ST3-FD 9 rows, the other three 4 rows each = **21 configurations**
| id | knob | applies |
|---|---|---|
| K01 | stop x0.75 (same $ risk) | ST3-FD (the other three: scored 12-05, carried, not re-counted) |
| K02 | target x0.75 | ST3-FD (same) |
| K03 | time stop 30 min if best < +0.25R | ST3-FD (same) |
| K04 | time stop 60 min if best < +0.25R | ST3-FD (same) |
| K11 | re-entry: refire on, cooldown 6 bars | ST3-FD (same) |
| N01 | trail: trigger +0.5R, distance 0.5R (target kept where there is one) | all 4 |
| N02 | target x1.25; ULT-05 (no target): fixed target +2.0R | all 4 |
| N03 | time stop 45 min if best < +0.5R (ULT-05: its 45-minute stop applies only while best < +0.5R) | all 4 |
| N04 | time stop 90 min if best < +0.25R (ULT-05: its unconditional time stop 45 -> 90 min) | all 4 |

The N rows were not scored on 12-05 / 12-19. Rows K01-K04 / K11 of ULT-05-long, NM-ETF and CWT05 are read from
`top5_1205/results.csv` (same bench, same windows: deterministic repeats) and are not re-scored or re-counted.

## 4. Pass rule (all must hold)
1. LIVE-L avg R > 0 on T3 and on T2, each >= 30 trades;
2. avg R w/o best day > 0 and best-day share < 50% on both windows;
3. pooled (T3 + T2) day-clustered t >= the study bar max(1.5, sqrt(2 ln 21)) = **2.47** (per-setup bars sqrt(2 ln 9) = 2.10
   and sqrt(2 ln 4) = 1.67 shown for reference);
4. better than the parent on both windows.
Random-entry control: every row keeps the parent's entries (exit knobs; K11 adds re-entries of the same signals), so the
control is the parent itself plus, for K11, 200 random same-size subsets of the refire-on trade list.
A passing row goes to `research/backlog.jsonl` (tag `top5-tune`, through `mcf/research/backlog.py` gates) and to the inbox
as a DECISION; rows that beat the parent on both windows but fail are listed in NOTES.md and parked in the backlog (one
line per setup). C3-WB: no copy of a losing parent with 100+ live trades (ULT-05-long: 692 live trades, avg -0.036R - no
copy can be proposed from it whatever the bench says). Nothing is changed in config/, mcf/, docs/live/ or the ledger.
