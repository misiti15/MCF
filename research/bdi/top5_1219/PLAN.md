# top5_1219 pre-declaration: lean one-knob execution grid for the top live setups (Saturday weekly)

*Educational only - not financial advice.*

Written 2026-12-19 after the live ranking (`live_rank.py`, live paper trades only) and the Part A live bucket reads,
**before any T3 / T2 bench row below was scored**. Results go in `NOTES.md`; this file is not changed afterwards.

## 0. Context
- GUARDRAILS (CLAUDE.md, rule 26): "top-5 execution tunes", new CWT12/CWT14 variants, 3-5 stacked changes and **gates on
  proven setups** are on the stop list; the scheduled run continues lean (C3-LEAN not approved). Prior result
  (`research/bdi/top5_1205/NOTES.md`): 0 of 60 one-knob rows passed, 10 beat their parent, none positive on both clean
  windows. 12-12 run: Part B not run. Expectation tonight: most likely 0 passers. Optimism (owner 2026-11-04): look for
  the knob that turns gross edge into net edge.
- Therefore: every row is ONE change; **the three Testing H setups get exit / execution knobs only (no entry gate,
  no time-window cut)**; filter rows only for the two Testing A setups. Settled families are not re-tested (top5_1128 s0 /
  top5_1205 s0: wide stop x1.5, hold-to-close, RW3/RW5 target x1.25, gap-up short switch). No CWT12/CWT14 setup is in
  the five (none ranks there; if one had, it would be skipped and noted).
- Workbench hold (WB2) and the <= 2-change limit apply. Nothing is deployed; "meets / beats parent" is not a pass.

## 1. Selection (live, rule 7: paper)
Sessions 2026-12-14..12-18, Testing H (`primary`) + Testing G (`testing`) + Testing A (`testing2`) journals,
`runs.kind = 'paper'`, ET timestamps, LR8 R, S6 / GEN-* out, copies their own setup.
Live count: ULT-05-long 46, RW5-FD 37, RW3-FD 34, L3-fromopen-FD 33, RW3-FD-RQa-1230 22, NM-MF3 15, ST7-FD 11, ULT-07 9,
ULT-13 9, ST7-FD-WB1 7, CWT09-lowerhalf 6, ST3-FD 6, NM-HL 6, CWT09-g10 5, NM-ETF 4, ...
- **Out - tuned in the last 3 runs (12-12 none, 12-05, 11-28), no setup / exit change since:** ULT-05-long, NS1, CWT09-g10,
  CWT05, NM-ETF (12-05); RW3-FD-RQa-1230, ST7-FD, ULT-07, NM-HL, MF3 (11-28).
- **Out - not in the round-5 bench inventory (lane6 roster):** ULT-13, ST7-FD-WB1.
- **Scored:** 1. RW5-heat30-flowsell-rsi5pop-gapdn-short-FD (37, H; last tuned top5_1110). 2. RW3-gapdn-rsi5pop-flowsell-
  short-FD (34, H; 1110). 3. L3-gap-slope-fromopen-FD (33, H; 1110). 4. NM-MF3-qqqdn-gapdn-FD (15, A). 5. CWT09-gapdn-
  bounce-g10-lowerhalf-short (6, A; first top-5 tune; a CWT09 copy, not CWT12/14). Below #3 the live counts are anecdotes.

Rule changes inside the Part B live window (ledger effective dates): 12-15 GENMOVE-1214 / ROT-B6 (moves), 12-17 ST1-REVIVE,
WBDEPLOY-1216, BAR-LEVELS, MARKS-DROP3. None changes a scored setup's entry / exit block.

## 2. Bench, costs, windows
- Engine: the round-5 bench (`research/pyramid_1124/round5_1205/r5lib.py` via `evalx.build` + `score_trades`), as used by
  top5_1205 (ENG1-A, no new simulator). Raw hits / 1-minute bars: the round-5 T2 / T3 files (read-only).
- **Parity gate:** each parent rebuilt tonight must reproduce lane 6 (`out/lane6_roster.json`) n and LIVE-L avg on both
  windows (|d avg| <= 0.002R, n equal); a setup failing parity is reported, not scored.
- Costs: **LIVE-L decides** (r5lib `costs`); LR8 and gross shown.
- Split: T3 2021-01-04..2022-12-30 = TRAIN; T2 2023-01-03..2024-09-13 = VALID; the open / live window (10-06..12-18 paper)
  is read descriptively only (live counts are small). The 2024-26 frames are generator-mined and not scored. Locked block
  2024-11-01..2025-02-28 never read (asserted).

## 3. Grid (one knob per row). H trio 5 rows each, A pair 12 rows each: **39 configurations**
| id | knob | applies |
|---|---|---|
| K01 | stop x0.75 (same $ risk) | all 5 |
| K02 | target x0.75; no-target setup (CWT09-lh, structural): trail, trigger +1.0R, distance 1.0R | all 5 |
| K03 | time stop 30 min if best < +0.25R | all 5 |
| K04 | time stop 60 min if best < +0.25R | all 5 |
| K11 | re-entry: RW5 / RW3 / NM-MF3 / CWT09-lh refire on, cooldown 6 bars; L3 (refire on) first signal per symbol-day | all 5 |
| K05 | window first half (NM-MF3 < 12:25; CWT09-lh < 12:45) | A pair |
| K06 | window second half (complement) | A pair |
| K07 | skip price < $20 | A pair |
| K08 | SPY side: shorts need SPY not above its open by > 0.10% at the signal | A pair |
| K09 | ADV floor x1.2 (NM-MF3 $114M; CWT09-lh $1.2M) | A pair |
| K10 | skip leveraged / inverse ETFs | A pair |
| K12 | live loser pattern as an opportunity: NM-MF3 skip 10:30-11:30 entries (live -0.40R, n 18); CWT09-lh skip price $20-50 (live -0.48R, n 13) | A pair |

## 4. Pass rule (all must hold)
1. LIVE-L avg R > 0 on T3 and on T2, each >= 30 trades;
2. avg R w/o best day > 0 and best-day share < 50% on both windows;
3. pooled (T3 + T2) day-clustered t >= the study bar max(1.5, sqrt(2 ln 39)) = **2.71** (per-setup bars sqrt(2 ln 5) = 1.79,
   sqrt(2 ln 12) = 2.23 shown for reference);
4. better than the parent on both windows;
5. a filter row (K05-K10, K12) keeps >= 70% of the parent's trades and >= 90% of its top-decile winners (pooled), and beats
   >= 95% of 200 random same-size subsets of the parent's trades (random-entry control).
A passing row goes to `research/backlog.jsonl` (tag `top5-tune`, through `mcf/research/backlog.py` gates) and to the inbox as
a DECISION; rows that beat the parent on both windows but fail go to the backlog only if the gates accept them, else are
listed in NOTES.md. Nothing is changed in config/, mcf/, docs/live/ or the ledger.
