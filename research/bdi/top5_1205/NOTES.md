Educational only — not financial advice.

# Top-20 conditions + top-5 execution tune, 2026-12-05 (twenty-second run, Saturday weekly): 0 of 60 pass; 10 beat their parent, none is positive on both clean windows

- **Live** numbers are **paper** trades (rule 7): a diagnosis, not evidence. Every row is re-priced on the **LR8 cost basis**
  (`mcf.costs.cost_r_lr8`). Journals of all 10 accounts fetched by `gh api` tree -> blob (`fetch_live.py`), `runs.kind = 'paper'`,
  39,267 closed trades 10-06..12-04, cross-account duplicate signals counted once. **The journals mix UTC (+00:00) and ET offsets;
  every timestamp was normalised to ET before any time-of-day or day bucket** (0 rows whose stored date differs from the ET entry date).
  The journal copies were deleted after the run.
- **History** numbers are the **clean-window bench** (round-5 engine `research/pyramid_1124/round5_1205/r5lib.py`, ENG1-A: no new
  simulator), **T3 = 2021-01-04..2022-12-30** and **T2 = 2023-01-03..2024-09-13**, **LIVE-L costs decide** (LR8 and gross shown).
  The generator-mined 2024-26 windows were not scored. The locked block 2024-11-01..2025-02-28 was never read.
- **Parity:** all 8 parents rebuilt tonight equal round-5 lane 6 exactly on both windows (n equal, |d avg| = 0; `parity.csv`).
- **Configurations scored: 60** (12 one-knob rows x 5 setups), pre-declared in `PLAN.md` and pushed (0554837bd9) before any bench
  row was scored. Cumulative top-5 count ~9,779 + 60 = **~9,839**.
- **Result: 0 pass. No DECISION, no Testing proposal, no change to config/, mcf/, docs/live/, the ledger or any account.**
  5 parked lines (tag `top5-tune`) appended to `research/backlog.jsonl` (copies in `backlog_proposals.jsonl`).
- Context: pyramid round 5 found all 58 WB-TOP30 setups negative on both clean windows (gross edge ~0). Tonight confirms it
  for the 5 most-traded eligible setups: no one-knob execution change creates an after-cost edge.

## Rule changes in effect inside the stats windows (research/ledger.jsonl effective dates)
- **Part A live window 10-06..12-04:** everything listed in top5_1128 (10-28 Primary size ... 11-27 ROT-B3 / GEN seed), plus
  11-30 ETF-STOP50 / AV50 (NM-ETF) and the Friday review 11-27 moves, and **12-02 ARENA** (ARENA-U2 one rulebook: 1R = 0.125%
  equity, 400 slots, -2R per-setup stop on closed R, -20R halt, CF 0.15R; SHOCK-V; Primary -> Testing H, On Deck -> Testing G;
  ARENA-MAP 26 account moves; TOP30 priority; board shadows journal-only; T1X2). Every live window mixes rule regimes; all live R
  is on one cost basis (LR8); sizing changes move $ only.
- **Part B live window 11-30..12-04:** 11-30 ETF-STOP50 / AV50 + Friday-review moves; 12-02 the ARENA set above. **The ARENA
  account mix changed on 12-02**, so H / G / A carry different setups than in the 11-28 ranking.

## Part A — top-20 conditions (live all 20, clean-window 2y for 8)
- Rows: `research/bdi/top20/CONDITIONS.md` (2026-12-05 block). Outputs `live_*_1205.*`, `hist_bench_buckets_1205.csv`.
- Top 20 = leaderboard as of 12-04, >= 20 trades, GEN-* out. Deep tonight (live + T3/T2): ULT-05-long, NS1, CWT09-g10, CWT05,
  NM-ETF (the Part B five), RW3-FD, CWT14-orl-WB5, NM-RWR4. NS4-FD and CWT14-pdl-R2A-short are not in the bench inventory.
- **New 2y source:** the old bt_lab1104 lists (unchanged since 11-04) are replaced by the clean windows. That turns the 2y
  column from "in-sample second opinion" into an out-of-sample one.

**Top "thrives when" findings**
1. **RW3-gapdn-rsi5pop-flowsell-short-FD (Testing H): deep gap-downs (gap < -3%).** Live +0.48R (n 42), third week in a row
   (+0.55 / +0.53 / +0.48R). **And it is the one RW3 slice positive on both clean windows: T3 +0.024R / T2 +0.057R (n 182)**, while
   the parent loses -0.124 / -0.177R. Only 7% of 2y trades, so it fails the 70% keep screen: a sizing / on-deck idea for a
   pre-registered study, never a filter (rule 26). Live record still rests on 10-22 (124%; w/o it -0.018R, w/o top 2 -0.085R, day t -0.22).
2. **CWT09-gapdn-vwaploss-g10-short (Testing G): 11:30-13:00 entries.** Live +0.99R (n 8); T3 +0.067 / T2 +0.235R (n 29). Tiny on
   both sides; its live record is one day (12-03, 138%). Watch only.
3. **NM-RWR4-ns2-up3-qqqup-slopedn-short (Testing E): 09:50-10:30** (live +0.60R, n 10); on the bench its only both-window-positive
   slice is ADV >= $1B (+0.004 / +0.076R, n 46). Live w/o best day +0.221R (11-12, 55%: `1 day`), w/o top 2 +0.047R, day t 2.05;
   the parent is T3 -0.175 / T2 +0.161 (regime-split).

**Other reads**
- **"SPY flat vs its open" is now confirmed out of sample as a loser state** for two big setups: RW3-FD's worst bench slice is SPY
  flat at the signal (-0.158 / -0.262R, n 517) and CWT14-orl-WB5's too (-0.170 / -0.152R, n 3,518). Live it is the largest loser
  cluster for NM-RWR4, NM-RWN4 and CWT14-pdl-R2A. This supports the on-deck per-setup *sizing* study (top5_1128), not a skip.
- **Live and bench disagree** on CWT05 (live worst ATR% 2-3.5 is its least-bad bench slice), NM-ETF (the live gap -3..-1% skip is
  flat-to-worse on T2) and ULT-05 (live worst 10:30-11:30 is not its bench worst; 11:30-13:00 is). Live wins only when it is a
  real live record; these are 5-46-trade live samples.
- **One-day records:** every positive top-20 record except CWT14-orl-WB5 (41%) and NM-RWN5 (61%, w/o top 2 still +0.22R) rests
  >= 50% on one session. The 7 at the bottom of the 20 have a negative total.

## Part B — top-5 execution tuning
**Selection** (PLAN.md section 1, Testing H + G + A, 11-30..12-04): ULT-05-withgap-cont-long (46, H), NS1-rsidip-rsi5pop-long
(11, G), CWT09-gapdn-vwaploss-g10-short (9, G), CWT05-flush-m05-v5-long (5, H), NM-ETF-late-dip-di-long (5, H). Rotated out:
tuned in the last 3 runs (L3-fromopen-FD 91, RW3-FD 41, RW5-FD 40, L3-rsi5hi-FD 24, RW3-RQa 24, MF4 11, ULT-07 9, NM-HL 5),
pdl lineage (CWT14-pdl-WB3 26), not in the bench (L3-fromopen-FD-WB4 44, RW1-FD 31, ULT-13 13, RW6G1-WB3 8, NM-AR-AM 6, NS3V1 5,
MF2-WB3 5). Below ULT-05 the live counts (5-11) are anecdotes.

### Live (paper, 11-30..12-04, LR8 R)
| setup | n | win | avg R | w/o best day (share) | avg win / loss | BE win | med MFE / MAE | losers never +0.2R | exits |
|---|---|---|---|---|---|---|---|---|---|
| ULT-05-long | 46 | 54.3% | +0.131 | -0.053 (12-03, 115%: `1 day`) | +0.37 / -0.16 | 29.7% | 0.20 / 0.16 | 19 of 21 | 46 time stop (45 min) |
| NS1 | 11 | 90.9% | +0.308 | +0.151 (12-02, 73%) | +0.42 / -0.82 | 66.2% | 0.42 / 0.33 | 1 of 1 | 10 target, 1 flatten |
| CWT09-g10 | 9 | 55.6% | +0.487 | -0.818 (12-03, 156%) | +1.58 / -0.87 | 35.7% | 2.16 / 0.33 | 4 of 4 | 6 flatten, 3 stop |
| CWT05 | 5 | 60.0% | +0.250 | +0.269 (12-02, 57%) | +1.17 / -1.12 | 49.1% | 0.21 / 1.14 | 1 of 2 | 3 target, 2 stop |
| NM-ETF | 5 | 60.0% | -0.128 | -0.219 | +0.29 / -0.75 | 72.4% | 0.28 / 0.23 | 0 of 2 | 1 target, 1 stop, 3 other |

Live vs bench win% (T3 / T2 parent, LIVE-L): ULT-05 54.3 vs 45.6 / 44.3%; NS1 90.9 vs 62.3 / 69.1%; CWT09 55.6 vs 50.0 / 35.5%;
CWT05 60.0 vs 62.8 / 69.0%; NM-ETF 60.0 vs 64.9 / 58.2%. ULT-05's live losers almost never work (19 of 21 never reach +0.2R) and
its time stop decides every exit: the failure mode is entry selection, not give-back.

### Bench (clean windows, LIVE-L; `results.csv`)
| setup | parent T3 / T2 (n) | gross T3 / T2 | w/o best day T3 / T2 | beat parent on both | best row (T3 / T2) |
|---|---|---|---|---|---|
| ULT-05-long | -0.030 / -0.052 (2,163 / 1,119) | +0.032 / +0.020 | -0.035 / -0.058 | K11 first signal per symbol-day | K11 -0.026 / -0.050 |
| NS1 | -0.171 / -0.058 (130 / 68) | -0.065 / +0.058 | -0.189 / -0.072 | K01 stop x0.75, K03 time stop 30, K04 time stop 60 | K01 -0.144 / +0.002 |
| CWT09-g10 | -0.031 / -0.209 (180 / 186) | +0.025 / -0.148 | -0.068 / -0.239 | K04 time stop 60, K05 first half, K08 SPY side | K03 -0.038 / -0.088 (T2 only) |
| CWT05 | -0.186 / -0.098 (253 / 203) | -0.057 / +0.041 | -0.292 / -0.112 | K08 SPY side | K08 -0.163 / -0.068 |
| NM-ETF | -0.053 / -0.103 (717 / 239) | +0.045 / -0.004 | -0.063 / -0.122 | K05 first half (14:00-14:29), K10 skip lev ETFs | K05 -0.027 / -0.080 |

- **0 of 60 rows are positive after costs on both windows; 0 pass.** Best pooled t of any row: NM-ETF K10 +0.34 (keeps 10% of
  trades: strangles); every other row has a negative pooled day t. Study bar 2.86 (N 60), per-setup bar 2.23 (N 12).
- **The 10 rows that beat their parent on both windows** are still negative everywhere; the filter rows among them fail the
  no-strangling screen (CWT09 K08 keeps 71% / 54% top-decile, CWT05 K08 64% / 35%, NM-ETF K05 50% / 62%, K10 10% / 1%) or the
  random-subset control (best 92nd pct, CWT05 K10, which does not beat the parent on T2). All parked in the backlog.
- **Remedies rule, per knob across the 5 setups** (pooled d avg vs parent, improve / worse at 0.001R):
  K05 window first half 5 / 0 (+0.003..+0.024R) — the only knob that helps every setup, and K06 second half is 0 / 5: **earlier
  in each window is better for all five** (but still negative). K03 time stop 30 min 3 / 2 (NS1 +0.036, CWT09 +0.058; ULT-05
  -0.010 when shortened from 45). K01 tighter stop 3 / 2. K02 smaller target / trail 1 / 4. K12 live loser-pattern skips 2 / 3
  (CWT05 -0.065: the live pattern is wrong on the bench) — **live loser patterns from short samples did not transfer**.
- **ULT-05** has a real but small gross edge (+0.032 / +0.020R) that LIVE-L costs (~0.06-0.07R a trade on a 45-minute hold) erase.
  No exit knob moves gross enough (best K01 +0.046 / +0.024 gross). A cost-wall setup like round 5 lane 2.
- **CWT09** T2 is the problem (-0.209); the 30-minute time stop cuts T2 losses to -0.088 but costs T3 a little. Regime-split.

## Today's win (charter)
- RW3-FD's deep-gap-down condition held live a third week **and** is the first RW3 slice found positive on both clean windows
  (+0.024 / +0.057R). It is small (7% of trades), but it is out-of-sample evidence pointing at where this family's edge lives,
  and a concrete input for the on-deck sizing study.
- "Earlier in the window" improved all five setups (K05 5 / 0, K06 0 / 5): a cross-family timing pattern worth one
  pre-registered study when the roster has a setup with positive gross edge.
