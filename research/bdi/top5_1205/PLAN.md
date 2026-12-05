# top5_1205 pre-declaration: execution variants of the top live setups (twenty-second run, Saturday weekly)

*Educational only - not financial advice.*

Written 2026-12-05 after the live ranking (`live_rank.py`, live paper trades only) and the Part A live bucket reads,
**before any T2 / T3 bench row below was scored**. Results go in `NOTES.md`; this file is not changed afterwards.

## 0. Context that decides how this is read
- Pyramid round 5 (`research/pyramid_1124/round5_1205/REPORT.md`): all 58 WB-TOP30 setups as-is are negative after
  LIVE-L costs on both clean windows (T2 2023-01..2024-09-13, T3 2021-01..2022-12); gross edge out of sample is about
  +0.00..+0.04R. Expectation tonight: one-knob execution variants will most likely fail. Optimism (owner 2026-11-04):
  look for the knob that turns gross edge into net edge, or the slice where a gross edge exists.
- Guardrails (rule 26): top-5 execution tunes are on the list, the scheduled run continues (C3-LEAN not approved), so
  the grid is small and pre-registered. Workbench hold (WB2) and the <= 2-change limit apply: every row below is ONE
  change. No live per-setup filter from short samples, no daily or cross-setup caps. "Meets / beats parent" is NOT a pass.
- Settled and not re-tested (top5_1128 section 0): wide stop (stop x1.5), hold-to-close arms, RW3/RW5 1.25x target,
  gap-up short switch.

## 1. Selection (live, rule 7: paper)
Sessions 2026-11-30, 12-01, 12-02, 12-03, 12-04. Testing H (Primary, key `primary`) + Testing G (On Deck, `testing`,
old Testing 1) + Testing A (`testing2`, old Testing 2) journals, `runs.kind = 'paper'`, timestamps normalised to ET,
R on the LR8 cost basis, S6 and GEN-* out, copies are their own setup. **ARENA from 12-02** (ledger 2026-12-02-arena-*):
one rulebook in every non-Graveyard account (1R = 0.125% equity, 400 slots, -2R per-setup stop on closed R, -20R halt,
SHOCK-V, CF 0.15R) and ARENA-MAP moved 26 setups between accounts, so the H / G / A mix of the 5 sessions is not the
mix of 11-28.

Live count (5 sessions): L3-fromopen-FD 91, ULT-05-withgap-cont-long 46, L3-fromopen-FD-WB4 44, RW3-FD 41, RW5-FD 40,
RW1-FD 31, CWT14-pdl-p10-lowvol-long-WB3 26, L3-rsi5hi-FD 24, RW3-RQa 24, ULT-13 13, MF4 11, NS1 11, ULT-07 9, CWT09-g10 9,
RW6G1-WB3 8, NM-AR-AM 6, CWT05 5, NS3V1 5, NM-ETF 5, NM-HL 5, MF2-WB3 5, ...

- **Out - tuned in the last 3 runs (top5_1128 / 1121 / 1110), no setup / exit change since:** L3-fromopen-FD (1110),
  RW3-FD (1110), RW5-FD (1110), L3-rsi5hi-FD (1121), MF4 (1121), RW3-RQa (1128), ULT-07 (1128), NM-HL (1128).
- **Out - pdl lineage exhaustively tuned:** CWT14-failbrk-pdl-p10-lowvol-long-WB3.
- **Out - not in the round-5 bench inventory (58 WB-TOP30 setups, `wbt/blocks_live.json`), so it cannot be scored on
  T2 / T3 tonight:** L3-fromopen-FD-WB4, RW1-FD, ULT-13, RW6G1-WB3, NM-AR-AM, NS3V1, MF2-WB3.
- **Scored (next eligible by live count):**
  1. ULT-05-withgap-cont-long (46; Testing H; **first top-5 tune**). Structural stop, no target, 45-minute time stop,
     window 10:15-14:00, ADV >= $20M, refire cooldown 0.
  2. NS1-rsidip-rsi5pop-long (11; Testing G). t05s1 long, 09:50-11:30, ADV >= $95M.
  3. CWT09-gapdn-vwaploss-g10-short (9; Testing G; **first top-5 tune**). Structural stop, no target (flat 15:55),
     10:30-15:00, ADV >= $1M.
  4. CWT05-flush-m05-v5-long (5; Testing H; **first top-5 tune**). t05s1 long, 09:50-15:00, ADV >= $95M.
  5. NM-ETF-late-dip-di-long (5; Testing H). t05s1 long, 14:00-15:00, ADV >= $95M. The ETF-STOP50 burst stop (11-30) is
     not modelled by the bench (as-is block geometry only).
  Below the first setup the live counts are 5-11 trades: those live reads are anecdotes.

Rule changes inside the Part B live window (research/ledger.jsonl effective dates): ETF-STOP50 / AV50 for NM-ETF and the
Friday review 11-27 moves (11-30); board shadows (journal-only), C20 reporting, ARENA-U2 rules, SHOCK-V, ARENA-RETIRE
(names), ARENA-MAP (26 moves), TOP30 priority, T1X2 (12-02). All live R is on the LR8 basis.

## 2. Bench, costs, windows
- Engine: the round-5 bench (`research/pyramid_1124/round5_1205/r5lib.py` over the WB-TOP30-1204 pipeline: raw hits ->
  first-hit / refire chain -> 1-minute exit walk -> testing book cap 100, <= 3 lots / symbol, CF 0.15R, -2R latch, ETB).
  No new simulator (ENG1-A). Raw hits: the round-5/6 T2 / T3 raw files (read-only); 1-minute bars: `bench_cache` (read-only).
- **Parity gate:** each parent rebuilt tonight must reproduce round-5 lane 6 (`out/lane6_roster.json`) n and LIVE-L avg
  on both windows (|d avg| <= 0.002R, n equal).
- Costs: **LIVE-L decides** (r5lib `costs`: primshorts_1126 live cells + 1.2 bp borrow on shorts); LR8 and gross shown.
- Windows: T3 2021-01-04..2022-12-30 (first window, "train") and T2 2023-01-03..2024-09-13 (second window, "valid").
  No other window is scored (the 2024-26 frames are generator-mined). Locked block 2024-11-01..2025-02-28 is never read.

## 3. Grid (one knob per row, relative to each parent; every row counts): 12 x 5 = **60 configurations**
| id | knob | notes |
|---|---|---|
| K01 | stop x0.75 (same $ risk) | |
| K02 | target x0.75 | no-target setups (ULT-05, CWT09): trail, trigger +1.0R, distance 1.0R |
| K03 | time stop 30 min if best < +0.25R | ULT-05 (has a 45-min time stop): time stop 30 min |
| K04 | time stop 60 min if best < +0.25R | ULT-05: time stop 60 min |
| K05 | window first half | ULT-05 < 12:08; NS1 < 10:40; CWT09 < 12:45; CWT05 < 12:25; NM-ETF < 14:30 |
| K06 | window second half | the complement of K05 |
| K07 | skip price < $20 | |
| K08 | SPY side: longs need SPY not below its open by > 0.10% at the signal; shorts SPY not above by > 0.10% | |
| K09 | ADV floor x1.2 | ULT-05 $24M, CWT09 $1.2M, others $114M |
| K10 | skip leveraged / inverse ETFs (universe-name type, as in Part A) | |
| K11 | re-entry rule | ULT-05: first signal per symbol-day only (no refire); others: refire on, cooldown 6 bars |
| K12 | live loser pattern tested as an opportunity (Part A / B live reads) | ULT-05 skip 10:30-11:30 entries; NS1 skip SPY above its open by > 0.10% at the signal; CWT09 skip entries before 11:30; CWT05 skip ATR% 2-3.5; NM-ETF skip gap -3..-1% |

## 4. Pass rule (all must hold; "beats the parent" alone is not a pass, rule 26)
1. LIVE-L avg R > 0 on **T3 and on T2**, each with >= 30 trades;
2. avg R w/o best day > 0 and best-day share < 50% on both windows;
3. pooled (T3 + T2) day-clustered t >= the study bar max(1.5, sqrt(2 ln 60)) = **2.86** (per-setup bar sqrt(2 ln 12) = 2.23
   shown for reference);
4. better than the parent on both windows;
5. a filter row (K05-K12) keeps >= 70% of the parent's trades and >= 90% of its top-decile winners (pooled), and beats
   >= 95% of 200 random same-size subsets of the parent's trades (random-entry control).
A passing row goes to `research/backlog.jsonl` (tag `top5-tune`) and, if it also meets the Testing bar, to the owner as a
DECISION for an additional Testing setup (never a replacement). Rows that beat the parent on both windows but fail the
rule go to the backlog as `parked`. Nothing is changed in config/, mcf/, docs/live/ or the ledger tonight.

## 5. Part A 2-year second opinion (descriptive only, tunes nothing)
The 8 deep setups (the 5 above + RW3-FD, CWT14-orl-p10-long-WB5, NM-RWR4) as-is on T3 + T2, LIVE-L R, the same
point-in-time buckets as live (SPY vs its open at the signal, time of day, gap, ADV, price, ATR%, type, side).
