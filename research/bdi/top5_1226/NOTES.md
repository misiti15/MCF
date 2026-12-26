Educational only — not financial advice.

# Top-20 conditions deep dive, 2026-12-26 (Saturday; week 12-21..12-24, 12-24 a half day): 20 read live, 8 in depth; Part B skipped (rule-26 guardrail)

- **Live** = paper trades (rule 7): a diagnosis, not evidence. Every row re-priced on the **LR8 cost basis** (`mcf.costs.cost_r_lr8`).
  Journals of the **eight non-Graveyard, non-GEN accounts** (Testing A-H) as of the 12-24 close (`git show origin/<branch>:journal.db`,
  copies in the scratch, deleted after), `runs.kind = 'paper'`, 25,795 closed trades 10-06..12-24, ET timestamps (0 date mismatches),
  cross-account duplicate signals counted once (`fetch_live.py`). SPY / daily bars: Alpaca market-data GET only.
- **Top 20 (tonight's rule)** = shrunk avg R (avgR x n / (n + 20)) on all those live records, >= 20 trades, GEN-* out, setups enabled
  in a non-Graveyard account in `docs/live/assignments.json` as of session 12-28 (no_leaderboard rows out), ranked in
  `research/bdi/top20/conditions_live_1226.py` (not the dashboard call, which also reads the Graveyard: so RW6G1 drops out and a few
  n differ from the dashboard).
- **2-year backtest (second opinion)** = the round-5 engine base books (ENG1-A, no new simulator), as-is parents, LR8 column `r8`,
  **T3 2021-01-04..2022-12-30 / T2 2023-01-03..2024-09-13**, always written T3 / T2. The locked block 2024-11-01..2025-02-28 is outside
  both windows and asserted absent. Setups outside the round-5 inventory (NM-AMS-N1, NM-RWR3) have no 2y list.
- Day type (SPY up / down / quiet open-to-close, ±0.25%) is hindsight: shown, never used as a condition.

## Rule changes in effect inside the window (research/ledger.jsonl)
Everything in top5_1219 for 10-06..12-18 (incl. **12-02 ARENA-U2**: 1R = 0.125% equity, 400 slots, -2R per-setup stop, SHOCK-V,
Primary -> Testing H / On Deck -> Testing G; **12-03 HALT-SCALE-1202**), plus from **12-21: FRIDAY-1218** (8 FOOTRACE-EXIT moves,
6 RETIRE-R3), **ROT-B7** (6 arena setups to the Graveyard), ORIGVAR-1218, **GEN-WEEKLY-1220 / GEN-FILL-1221** (14 GEN seats filled);
12-24 ACCEL-K12 / ACCEL-LEDGER / FASTVAL-1222 / INV-1214 close (research / ops only). None changes an entry / exit block of a setup
scored below; seat moves change who competes for slots. R is per-trade risk, so resizes move $ not R; the -2R stop can cut a
setup's worst days after 12-02. Deep rows split the record pre-ARENA / 12-02..12-14 / 12-15..12-20 / 12-21..12-24. **After the
window:** ROT-B8 and ACCEL-LATESTART (12-28).

## Part A — top-20 conditions
Rows: `research/bdi/top20/CONDITIONS.md` (2026-12-26 block). Outputs in `research/bdi/top20/`: `live_summary_1226.csv`,
`live_buckets_1226.csv`, `live_out_1226.txt`, `deep_out_1226.txt`, `hist_deep_buckets_1226.csv`.
- New to the top 20: NM-AMS-N1-quiet-morning-short (Testing F), NM-RWR3-ns3-qqqup-early-short (Testing C). Out: RW6G1-ns2-up3-vwap2sd-
  short-FD (Graveyard, excluded by tonight's rule) and CWT05-flush-m05-v5-long (shrunk -0.013R, just below #20).
- **Deep tonight (8):** the six with the oldest deep read (12-05) — NM-RWR4, CWT09-gapdn-vwaploss-g10, CWT14-orl-p10-long-WB5,
  NM-ETF-late-dip, RW3-FD, NS1 — plus the two new ones (live only). With 12-12 and 12-19 that covers every one of the 20 in depth
  within three weeks except NM-RWN5-WB3 (3 sessions; live only, its parent was deep 12-19).

### Deep set — robustness (live, LR8)

| setup (acct) | n | sessions | avg R | w/o best day (share) | w/o top 2 days | day t | eras pre-ARENA / 12-02..14 / 12-15..20 / 12-21..24 avg R (n) | 2y book T3 / T2 (n) |
|---|---|---|---|---|---|---|---|---|
| NM-RWR4-ns2-up3-qqqup-slopedn-short (E) | 45 | 12 | +0.199 | +0.182 (11-12, 57%) | +0.020 | 1.56 | +0.148 (38) / +0.648 (6) / -0.546 (1) / — | -0.107 / +0.237 (159 / 55) |
| CWT09-gapdn-vwaploss-g10-short (G) | 49 | 25 | +0.124 | -0.018 (12-03, 112%) | -0.087 | 0.50 | +0.020 (29) / +0.350 (13) / -0.014 (5) / +0.509 (2) | -0.011 / -0.182 (180 / 186) |
| RW3-gapdn-rsi5pop-flowsell-short-FD (H) | 386 | 51 | +0.053 | -0.009 (10-22, 115%) | -0.055 | -0.29 | +0.082 (265) / +0.136 (69) / -0.305 (23) / -0.124 (29) | -0.051 / -0.095 (1,449 / 1,265) |
| NM-AMS-N1-quiet-morning-short (F) | 22 | 13 | +0.027 | -0.069 (12-04, 307%) | -0.142 | -0.34 | +0.038 (10) / +0.233 (8) / -1.045 (1) / -0.200 (3) | no list |
| CWT14-failbrk-orl-p10-long-WB5 (D) | 476 | 24 | +0.010 | -0.009 (12-21, 182%) | -0.033 | -1.13 | +0.081 (223) / -0.213 (131) / +0.128 (64) / +0.112 (58) | -0.029 / -0.042 (7,281 / 4,811) |
| NM-RWR3-ns3-qqqup-early-short (C) | 20 | 10 | +0.009 | -0.186 (11-06, 1916%) | -0.351 | -0.35 | +0.195 (17) / -1.049 (2) / — / -1.051 (1) | no list |
| NS1-rsidip-rsi5pop-long (G) | 51 | 23 | -0.008 | -0.063 (total < 0) | -0.114 | -0.62 | -0.075 (38) / +0.162 (10) / — / +0.278 (3) | -0.095 / +0.021 (130 / 68) |
| NM-ETF-late-dip-di-long (H) | 68 | 27 | -0.013 | -0.062 (total < 0) | -0.089 | 2.44 | -0.067 (55) / +0.283 (9) / -0.031 (3) / +0.387 (1) | +0.023 / -0.027 (717 / 239) |

Only NM-RWR4 stays positive without its top 2 days (+0.020R). The two big-record shorts (RW3-FD, CWT14-WB5) are both ~0 once their best
day is out. None of the eight has a 2y book positive on both windows. Day t >= 1.5: NM-RWR4 (1.56) and NM-ETF (2.44: many small green
days around one -12.6R day on 11-20, so its total is still negative).

### Thrives when / struggles when (point-in-time conditions only)
1. **NM-RWR4** (short) — thrives: SPY above its open at 10:00 (+0.27R, n 39, 90% green); 09:50-10:30 (+0.56R, n 11, 11 of 11 green);
   **ADV >= $1B (+0.14R, n 21) and the 2y agrees on both windows (+0.075 / +0.170R, n 31 / 15).** Struggles: SPY flat at 10:00
   (-0.25R, n 6; 50% of losing R on 13% of trades). No trades since 12-18.
2. **CWT09-gapdn-vwaploss-g10** (short) — thrives: **11:30-13:00 (+0.99R, n 8; 2y +0.089 / +0.269R, n 16 / 13 — positive on both
   windows, thin)**, SPY above its open at entry (+0.50R, n 15), single stocks (+0.29R, n 26). Struggles: leveraged ETFs (-0.35R, n 15;
   56% of losing R on 31%), compass unconfirmed at entry (-0.30R, n 15); 2y: SPY below its open at signal is its worst slice. One-day
   record (12-03).
3. **RW3-FD** (short, Testing H) — thrives: SPY below its open at 10:00 (+0.27R, n 129; 2y: the least-bad SPY slice on both windows),
   **gap < -3% (+0.42R, n 46; 2y +0.079 / +0.114R, n 120 / 62 — positive on both windows)**, ETFs (+0.23R, n 78). Struggles: ATR%
   2-3.5 (-0.10R, n 153; 50% of losing R on 40%), SPY flat at entry (-0.27R, n 44), flat-gap names -1..+1% (-0.08R, n 225). The last
   two weeks are red (-0.305R n 23, -0.124R n 29) — the gap-down short family's bad stretch (sat_1226: -52.8R this week).
4. **NM-AMS-N1** (short, new) — thrives: SPY below its open at 10:00 (+0.17R, n 14, 12 of 14 green), compass DOWN at entry (+0.25R, n 9).
   Struggles: $20-50 names (-0.37R, n 6), SPY above its open at 10:00 (-0.16R, n 6). 22 trades: anecdote.
5. **CWT14-orl-p10-long-WB5** (long) — thrives: SPY flat at entry (+0.13R, n 87, 83% green), gap < -3% (+0.17R, n 30); **2y disagrees on
   both** (SPY flat its worst slice, -0.087 / -0.066R). Struggles: SPY above its open at entry (-0.05R, n 169; 45% of losing R),
   gap > +3% (-0.15R, n 22). The ARENA 12-02..12-14 stretch (-0.213R, n 131) is the hole; since 12-15 +0.12R (n 122). No 2y bucket is
   positive on both windows. CWT14 lineage: report only, no variant work.
6. **NM-RWR3** (short, new) — thrives: SPY above its open at 10:00 (+0.39R, n 10). Struggles: SPY flat at 10:00 (-0.48R, n 6), $50-150
   names (-0.31R, n 7). One-day record (11-06); 3 straight -1R losers since 12-02.
7. **NS1** (long) — thrives: SPY flat at 10:00 (+0.27R, n 10, 9 green), ATR% 2-3.5 (+0.27R, n 9). Struggles: compass UP at entry (-0.45R,
   n 9), leveraged ETFs (-0.41R, n 10), 09:50-10:30 (-0.32R, n 9). 2y: no slice positive on both windows. Total ~0.
8. **NM-ETF-late-dip** (long, leveraged ETFs, 14:00+) — thrives: SPY flat at entry (+0.47R, n 8, 8 of 8 green; **2y: SPY flat at signal
   is its best slice on both windows, +0.092 / +0.038R**), SPY at or below its open at 10:00 (+0.17R n 25 / +0.28R n 9). Struggles:
   compass DOWN at entry (-0.46R, n 24; 85% of losing R on 35%), gap -3..-1% (-0.61R, n 13; 2y +0.03R on both: disagrees), SPY above its
   open at 10:00 (-0.22R, n 34). Testing H copy -0.125R (n 50) vs Testing A / C +0.25 / +0.37R (n 10 / 8): same signal, different
   sessions.

Recurring theme (watch only, unchanged since 11-28): the gap-down shorts (RW3 / RW5) do best in a weak tape and struggle with the
compass UP or SPY flat; the "up-tape" shorts (NM-RWR4 / RWR3 / RWN3 / RWN5) are the mirror image — they want SPY above its open.

### Filter screen (70% of trades / 90% of top-decile winners) — research notes only, none proposed
Skips that pass on live (deep set): NM-RWR4 skip ATR% 2-3.5 (+0.199 -> +0.230R, 96% / 100%); CWT09-g10 skip ADV $300M-1B (+0.124 ->
+0.177R, 94% / 100%); RW3-FD skip compass UP at entry (+0.053 -> +0.075R, 82% / 95%); NM-AMS-N1 skip $20-50 (+0.027 -> +0.177R,
73% / 100%); CWT14-WB5 skip gap > +3% (+0.010 -> +0.018R, 95% / 98%); NM-RWR3 skip SPY flat at 10:00 (+0.009 -> +0.219R, 70% / 100%);
NS1 skip leveraged ETFs (-0.008 -> +0.091R, 80% / 100%); NM-ETF skip gap -3..-1% (-0.013 -> +0.129R, 81% / 100%; failed on 2y in
top5_1205 K12). None has 2y backing on both windows, all are short live samples, and "live per-setup filters from short samples",
"gates on proven setups" and "sizing tilts" are on the rule-26 Stop list — so these stay notes. The two 2y-backed "thrives" slices
(RW3-FD gap < -3%, NM-RWR4 ADV >= $1B) are 12% and 47% of trades: an "on deck" watch line, not a sizing change (a sizing tilt needs
the owner first).

### Top 3 "thrives when" (for the inbox)
1. RW3-FD (gap-down short, Testing H): deep gap-downs, gap < -3% (live +0.42R, n 46) — 2y positive on both windows (+0.079 / +0.114R).
2. NM-RWR4 (up-tape short, Testing E): liquid names, ADV >= $1B (live +0.14R, n 21) — 2y positive on both windows (+0.075 / +0.170R);
   the only deep-set setup still positive w/o its top 2 days.
3. CWT09-gapdn-vwaploss-g10 (Testing G): late-morning entries 11:30-13:00 (live +0.99R, n 8) — 2y positive on both (+0.089 / +0.269R),
   thin on both sides; its whole record rests on 12-03.

## Part B — top-5 execution tuning: SKIPPED (rule-26 guardrail)
"Top-5 execution tunes" is on the owner's Stop list (CLAUDE.md GUARDRAILS 2026-11-18; `docs/RESEARCH_RULES.md` rule 26: flag the prior
result and ask the owner first). Prior result: **`research/consultant_p3/RESULTS.md`** — top-5 execution tunes covered 18 setups /
10,807 trades / **-1,418R, ~12.4M configurations, 0 live winners**; nightly Top-5 Part B produced **378 variants, 0 to Testing**. The
latest runs agree: `research/bdi/top5_1219/NOTES.md` 0 of 39 rows pass, `research/bdi/top5_1205/NOTES.md` 0 of 60. Not run tonight;
it would need the owner's go-ahead first. 0 configurations tried tonight.

## Files
`research/bdi/top5_1226/`: fetch_live.py, NOTES.md. `research/bdi/top20/`: conditions_live_1226.py, conditions_deep_1226.py and
the `*_1226` outputs; CONDITIONS.md (2026-12-26 block).
