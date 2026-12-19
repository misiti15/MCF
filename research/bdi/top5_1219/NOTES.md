Educational only — not financial advice.

# Top-20 conditions + lean top-5 execution grid, 2026-12-19 (Saturday, week 12-14..12-18): 20 read live, 7 in depth; Part B 39 configurations, 0 pass

- **Live** = paper trades (rule 7): a diagnosis, not evidence. Every row re-priced on the **LR8 cost basis** (`mcf.costs.cost_r_lr8`).
  Journals of all 10 accounts as of the 12-18 close (`git show origin/<branch>:journal.db`, copies in the scratch, deleted after),
  `runs.kind = 'paper'`, 46,192 closed trades 10-06..12-18 (GEN rows kept in the file, excluded downstream), ET timestamps
  (0 date mismatches), cross-account duplicate signals counted once (`fetch_live.py`). SPY / daily bars: Alpaca market-data GET only.
- **2-year backtest (second opinion)** = the round-5 engine (research/pyramid_1124/round5_1205 `r5lib` / `evalx`, ENG1-A, no new
  simulator), as-is parents, **T3 2021-01-04..2022-12-30 (train)** and **T2 2023-01-03..2024-09-13 (valid)**, always written T3 / T2.
  Part A buckets use the base-book LR8 column (`r8`); Part B decides on LIVE-L (shown with LR8 and gross). The locked block
  2024-11-01..2025-02-28 is outside both windows and asserted absent. The 2024-26 frames are generator-mined and not scored.
- Day type (SPY up / down / quiet open-to-close, ±0.25%) is hindsight: shown, never used as a condition.

## Rule changes in effect inside the windows (research/ledger.jsonl)
Everything listed in top5_1212 for 10-06..12-11 (incl. **12-02 ARENA-U2**: 1R = 0.125% equity, 400 slots, -2R per-setup stop,
SHOCK-V, Primary -> Testing H / On Deck -> Testing G; **12-03 HALT-SCALE-1202**), plus: 12-14 FRIDAY-1211 moves, **12-15 GENMOVE-1214,
ROT-B6, GEN-BATCH-10** (moves; seat changes in A / C / F), OPS-POLL-A1214 (shadow scan only), **12-17 ST1-REVIVE, WBDEPLOY-1216**
(moves), MARKS-DROP3 and BAR-LEVELS-30-15 (reporting only). None changes an entry / exit block of a setup scored below; R is
per-trade risk, so the resizes move $ not R; the -2R stop can cut a setup's worst days after 12-02. Deep rows split the record
pre-ARENA / 12-02..12-14 / 12-15..12-16 / 12-17+. **After the window:** FRIDAY-1218 and ROT-B7 (effective 12-21) move
CWT09-gapdn-bounce-g10-lowerhalf-short (Part B #5) and the RW3 / RW5 Remedy-Q / WB copies to the Graveyard; the scored RW3-FD,
RW5-FD and L3-FD parents are unchanged.

## Part A — top-20 conditions
- Top 20 = `mcf.report.daily_post.leaderboard("2026-12-18")` (shrunk avg R, all live records, >= 20 trades, GEN-* out, all
  accounts incl. Testing H). Rows: `research/bdi/top20/CONDITIONS.md` (2026-12-19 block). Outputs: `research/bdi/top20/`
  `live_summary_1219.csv`, `live_buckets_1219.csv`, `live_out_1219.txt`, `deep_out_1219.txt`, `hist_deep_buckets_1219.csv`.
- New to / back in the top 20 since 12-12: CWT14-failbrk-orl-p10-long-WB5, CWT05-flush-m05-v5-long. Out: MF3-open-flowsell-rsi5hi
  and MF1-945-flowsell-vwapup.
- **Deep tonight (7, the ones with the oldest deep read — 11-28 or earlier):** NS4-pm-vwap-reclaim-oversold-short-FD (last deep 11-10),
  ST3-rsi5up-short-pm-t1s1-FD, NM-MF3-qqqdn-gapdn-FD, NM-RWN4-ns2-spyup05-notfri-short, NM-RWN3-ns3-spyup-early-short,
  NM-RWN5-ns3-mon-weakrs-short, CWT12-flag-s1-long. With 12-12 (7) and 12-05 (8) this covers all 20 deep within three weeks;
  NM-RWN5-WB3 (2 sessions, no trades since 11-30) stays live-only, its 2y list is shown as a proxy for the RWN5 parent.

### Deep set — robustness (live, LR8)

| setup (acct) | n | sessions | avg R | w/o best day (share) | w/o top 2 days | day t | eras: pre-ARENA / 12-02..14 / 12-15+ avg R (n) | 2y parent T3 / T2 (LR8) |
|---|---|---|---|---|---|---|---|---|
| NS4-pm-vwap-reclaim-oversold-short-FD (F) | 83 | 28 | +0.015 | -0.049 (12-11, 414%) | -0.112 | 0.23 | -0.081 (59) / +0.149 (20) / +0.753 (4) | no list |
| ST3-rsi5up-short-pm-t1s1-FD (H) | 50 | 18 | +0.120 | +0.071 (12-11, 47%) | +0.024 | 1.20 | +0.050 (37) / +0.547 (8) / -0.042 (5) | +0.125 / -0.129 (112 / 61) |
| NM-MF3-qqqdn-gapdn-FD (A) | 117 | 23 | +0.057 | -0.045 (10-22, 167%) | -0.108 | -0.77 | +0.011 (86) / +0.306 (25) / -0.313 (6) | -0.084 / -0.084 (560 / 471) |
| NM-RWN4-ns2-spyup05-notfri-short (D) | 59 | 5 | +0.104 | -0.123 (11-12, 154%) | -0.272 | -1.16 | +0.223 (40) / -0.072 (16) / -0.543 (3) | +0.037 / -0.039 (339 / 103) |
| NM-RWN3-ns3-spyup-early-short (B) | 29 | 11 | +0.277 | +0.096 (11-06, 73%) | -0.036 | 0.66 | +0.240 (26) / +0.595 (3) / — | -0.069 / +0.044 (70 / 38) |
| NM-RWN5-ns3-mon-weakrs-short (D) | 53 | 5 | +0.156 | +0.356 (11-23, 61%) | +0.223 | 0.68 | +0.156 (53) / — / — | WB3 copy +0.054 / -0.075 (34 / 18) |
| CWT12-flag-s1-long (C) | 43 | 26 | -0.009 | -0.083 (11-20) | -0.117 | 0.06 | -0.048 (37) / +0.538 (3) / -0.079 (3) | -0.050 / -0.077 (564 / 451) |

Only ST3-FD and NM-RWN5 stay positive without their top 2 days, and none is near the 15 active days + 30 trades verdict floor
except ST3-FD (18 sessions, 50 trades) and CWT12 (26 / 43, flat). Day-clustered t is under 1.5 for all seven.

### Thrives when / struggles when (point-in-time conditions only)
1. **NS4-FD** — thrives: gap -3..-1% (+0.37R, n 18); SPY below its open at 10:00 (+0.39R, n 11). Struggles: compass unconfirmed at
   entry (-0.54R, n 17); SPY above its open at 10:00 (-0.12R, n 50; 57% of losing R); 14:00+ (-0.18R, n 31); ETFs 0 of 8 green (thin).
   Hindsight: down days +0.49R vs quiet -0.29R. Its record is one day (12-11).
2. **ST3-FD** — thrives: SPY flat at 10:00 (+0.39R, n 14, 11 green); ADV >= $1B (+0.38R, n 12). Struggles: SPY below its open at
   10:00 (-0.02R, n 32; 78% of losing R), price $50-150 (-0.17R, n 12). **2y disagrees on SPY** (below at signal +0.099 / +0.183R);
   2y 13:00-14:00 positive on both windows (+0.087 / +0.152R); 2y 09:50-10:30 worst (-0.57 / -0.54R, n 8 / 8).
3. **NM-MF3** — thrives: 11:30-13:00 (+0.25R, n 59), SPY above its open at 10:00 (+0.20R, n 44), ETFs (+0.33R, n 17). Struggles:
   10:30-11:30 (-0.40R, n 18; 31% of losing R on 15%), SPY flat at entry (-0.58R, n 9). 2y: SPY above at signal the least-bad slice
   (+0.008 / +0.004R) — same side as live; 11:30-13:00 not confirmed (-0.040 / -0.148R). Hindsight: down days +0.27R, up days -0.44R.
4. **NM-RWN4** — thrives: ETFs (8 of 8 green, +0.33R), ADV >= $1B (+0.12R, n 23), gap < -3% (+0.18R, n 30). **2y ADV >= $1B is
   positive on both windows (+0.130 / +0.167R, n 67 / 28).** Struggles: ATR% 3.5-5 (-0.19R, n 9); stocks hold 100% of losing R.
   Record = 11-12 (154%); ARENA-era -0.07R (n 16).
5. **NM-RWN3** — thrives: SPY above its open at 10:00 (+0.50R, n 13); ADV >= $1B (+0.36R, n 13). Struggles: ADV $100-300M (-0.33R,
   n 9). **2y says the opposite on ADV** ($100-300M best +0.120 / +0.359R; $300M-1B worst -0.373 / -0.176R).
6. **NM-RWN5** — thrives: SPY above its open at entry (+0.48R, n 23); 10:30-11:30 (+0.68R, n 11). Struggles: SPY below its open at
   entry (-0.17R, n 26; 71% of losing R). No trades since 11-30.
7. **CWT12-flag-s1-long** — thrives: SPY below its open at entry (+0.30R, n 16, 14 green), **14:00+ (+0.17R, n 14; 2y +0.115 / +0.046R,
   n 101 / 81: positive on both windows)**, 2y ADV >= $1B (+0.090 / +0.041R). Struggles: SPY above its open at entry (-0.22R, n 19;
   66% of losing R); 10:30-11:30 (-0.48R, n 7); 2y 09:50-10:30 (-0.245 / -0.234R). CWT12 lineage: report only, no variant work.

### Filter screen (70% of trades / 90% of top-decile winners) — research-only, none proposed
Live skips that pass the screen (GUARDRAILS: "live per-setup filters from short samples" / "gates on proven setups" need the
owner first, and none has 2y backing): NS4-FD skip compass unconfirmed (+0.015 -> +0.157R, 80% / 100%; compass = 29 recorded
sessions); ST3-FD skip price $50-150 (+0.120 -> +0.212R, 76% / 100%); NM-MF3 skip SPY flat at entry (+0.057 -> +0.111R,
92% / 100%); NM-RWN4 skip ATR% 3.5-5 (+0.104 -> +0.158R, 85% / 100%); NM-RWN3 skip SPY flat at entry (+0.277 -> +0.403R,
90% / 100%); NM-RWN5 skip ADV $100-300M (+0.156 -> +0.225R, 72% / 100%); CWT12 skip SPY below its open at 10:00 (-0.009 ->
+0.099R, 74% / 100%). The NM-MF3 live loser slice (10:30-11:30) was scored on the bench tonight as Part B K12: it did not help
(-0.008R on T2) — a fourth instance of a live loser pattern not transferring (cf. top5_1205 K12).
Recurring (watch only): **RW5-FD struggles with the compass UP at entry** (-0.17R, n 71) and its RW3 twin does best with SPY below
its open at 10:00 (+0.34R, n 106) — the same theme as the 11-28 / 12-05 / 12-12 reads (the gap-down shorts work in a weak tape).

### Top 3 "thrives when" (for the inbox)
1. NM-RWN4: liquid names, ADV >= $1B (live +0.12R, n 23) — and the 2y agrees on both windows (+0.130 / +0.167R); record rests on 11-12.
2. CWT12-flag-s1-long: 14:00+ entries (live +0.17R, n 14) — 2y positive on both windows (+0.115 / +0.046R); whole record ~0.
3. ST3-FD: SPY flat at 10:00 (live +0.39R, n 14); steadiest record of the 20 (w/o top 2 days +0.024R, day t 1.20); 2y disagrees on SPY.

## Part B — top-5 execution tuning (lean; GUARDRAILS flagged)
**Prior result** (rule 26): `research/bdi/top5_1205/NOTES.md` — 0 of 60 one-knob rows passed (10 beat their parent, none
positive on both windows); 12-12 not run. Tonight's run was scheduled to continue lean (C3-LEAN not approved), so the grid is
small and pre-registered (`PLAN.md`, sha256 `96b16687…`, written before any bench row), the three Testing H setups got exit /
execution knobs only (no entry gate: "gates on proven setups" is on the stop list), and no CWT12 / CWT14 setup was in the five.

**Selection** (Testing H + G + A, 12-14..12-18, GEN out): RW5-heat30-flowsell-rsi5pop-gapdn-short-FD (37, H), RW3-gapdn-rsi5pop-
flowsell-short-FD (34, H), L3-gap-slope-fromopen-FD (33, H), NM-MF3-qqqdn-gapdn-FD (15, A), CWT09-gapdn-bounce-g10-lowerhalf-short
(6, A). Rotated out: tuned in the last 3 runs (ULT-05-long 46, RW3-FD-RQa 22, ST7-FD 11, ULT-07 9, NM-HL 6, CWT09-g10 5, NM-ETF 4,
NS1, CWT05); not in the bench inventory (ULT-13 9, ST7-FD-WB1 7). Below #3 the live counts are anecdotes; CWT09-lowerhalf moves to
the Graveyard on 12-21 (ROT-B7, after the plan was written).

### Live (paper, 12-14..12-18, LR8 R) vs bench parent (LIVE-L)
| setup | live n | live win | avg R | w/o best day | avg win / loss | BE win | med MFE / MAE | losers never +0.2R | bench win T3 / T2 | bench BE win |
|---|---|---|---|---|---|---|---|---|---|---|
| RW5-FD | 37 | 56.8% | +0.070 | -0.251 (12-14, 313%) | +0.78 / -0.86 | 52.5% | 0.46 / 0.75 | 12 of 16 | 46.8 / 45.3% | 56.5% |
| RW3-FD | 34 | 55.9% | -0.045 | -0.305 | +0.73 / -1.03 | 58.4% | 0.49 / 0.71 | 10 of 15 | 48.5 / 45.5% | 56.1 / 56.4% |
| L3-fromopen-FD | 33 | 42.4% | -0.189 | -0.512 | +0.58 / -0.75 | 56.7% | 0.58 / 0.63 | 6 of 19 (8 reached +0.5R) | 49.2 / 52.2% | 55.0 / 55.7% |
| NM-MF3 | 15 | 60.0% | +0.224 | -0.313 (12-14, 156%) | +0.90 / -0.79 | 46.7% | 0.49 / 0.49 | 5 of 6 | 46.6 / 46.9% | 56.3 / 57.2% |
| CWT09-lowerhalf | 6 | 66.7% | +0.179 | +0.117 | +0.56 / -0.59 | 51.1% | 0.58 / 0.70 | 2 of 2 | 39.3 / 25.4% | 43.9 / 48.8% |

- Loser shapes: RW5 / RW3 losers mostly never work (12 of 16, 10 of 15 under +0.2R MFE): entry selection, not give-back. L3-FD is the
  exception — 8 of 19 losers reached +0.5R first (give-back), and its live losers cluster at 09:50-10:30 (13 trades, -0.72R).
  Time of day: RW5 and RW3 lost at 10:30-11:30 this week (-0.30R n 21 / -0.35R n 19) and won at 13:00-14:00 (+0.60R n 14 / +0.50R n 8);
  bench says 09:50-10:30 is their worst slot (T3 -0.37 / -0.33R). All five are shorts.
- Live win rates: RW5 / RW3 sit ~9-11 points above the bench, L3-FD ~8 below (5 sessions only; not a verdict).

### Bench (T3 train / T2 valid, LIVE-L; `results.csv`, parity exact vs lane 6 for all 5 parents: `parity.csv`)
| setup | parent T3 / T2 (n) | LR8 T3 / T2 | gross T3 / T2 | rows beating the parent on both windows (T3 / T2) |
|---|---|---|---|---|
| RW5-FD | -0.153 / -0.174 (1,411 / 1,369) | -0.077 / -0.090 | -0.009 / -0.010 | K11 refire cd 6 (-0.152 / -0.174, +0.001 / +0.000) |
| RW3-FD | -0.124 / -0.177 (1,449 / 1,265) | -0.050 / -0.095 | +0.013 / -0.017 | K03 time stop 30 (-0.115 / -0.175) |
| L3-fromopen-FD | -0.103 / -0.063 (2,224 / 1,189) | -0.052 / -0.017 | -0.005 / +0.046 | K04 time stop 60 (-0.096 / -0.046) |
| NM-MF3 | -0.154 / -0.163 (560 / 471) | -0.084 / -0.084 | -0.021 / -0.007 | K03 (-0.143 / -0.134), K05 first half (-0.144 / -0.160), K09 ADV x1.2 (-0.148 / -0.155) |
| CWT09-lowerhalf | -0.093 / -0.403 (173 / 193) | -0.074 / -0.382 | -0.021 / -0.328 | K04 (-0.091 / -0.368), K07 skip < $20 (-0.064 / -0.397), K10 skip lev ETFs (-0.082 / -0.399), K11 refire cd 6 (-0.009 / -0.300) |

- **0 of 39 rows pass; 0 are positive after costs on both windows.** 10 beat their parent on both windows, all still negative.
  Best pooled day t of any row: L3-FD K11 -0.48 (keeps 37%: strangles); every row's pooled t is negative. Study bar 2.71 (N 39).
- None of the five has a gross edge on both windows (best: L3-FD T2 +0.046 gross, RW3 T3 +0.013): LIVE-L costs (~0.07-0.15R a
  trade) sit on top of a ~zero gross. An exit knob cannot create an edge the entry does not have.
- **Remedies rule, per knob across the setups** (pooled avg vs parent, improve / worse at 0.001R): **K03 time stop 30 min 5 / 0
  (+0.002..+0.060R) and K04 time stop 60 min 5 / 0 (+0.001..+0.020R)** — the only knobs that help every setup (12-05: K03 3 / 2);
  K01 tighter stop 0 / 5 (-0.025..-0.044R; settled: do not tighten); K02 smaller target / trail 1 / 4; K11 re-entry 2 / 1 (L3 first
  signal only -0.044R; CWT09-lh refire +0.096R but still -0.160R); K12 live loser-pattern skips 0 / 2. K05-K10 (A pair only) 1 / 1 or 1 / 0.
  The "cut a trade that has not worked by 30-60 minutes" result is consistent but small (+0.01-0.06R on books at -0.06..-0.40R).
- Random-entry control (filter rows): best K09 NM-MF3 89.5th pct, K06 CWT09-lh 92nd (keeps 28%) — none >= 95th.
- **Backlog:** 5 parked lines `top5-1219-<setup>-exec` (tag `top5-tune`, `configs_tried` 5 / 12) in `research/backlog.jsonl`;
  backlog finalist gate (train and valid exp R > 0) not met by any row. Nothing deployed; no DECISION.
- Configurations: 39 tonight; cumulative top-5 count ~9,878 (12-05 note: ~9,839).
- CWT12 / CWT14 variant tuning: skipped by rule (none ranked in the five; CWT14-orl-WB5 and CWT12 appear only in Part A).

## Files
`research/bdi/top5_1219/`: PLAN.md (+ PLAN.sha256), fetch_live.py, live_rank.py (+ live_rank.csv, live_top5.csv,
live_top5_detail.txt), bench_1219.py, report_1219.py (+ results.csv, parity.csv, summary.json), make_proposals_1219.py
(+ backlog_proposals.jsonl). `research/bdi/top20/`: conditions_live_1219.py, conditions_deep_1219.py and outputs.
Engine root for the bench = the code branch + this branch's research tree (r5lib reads `research/...` from the cwd); env
WBT / R5_T2 / R5_T3 = the round-5 scratch caches (read-only).
