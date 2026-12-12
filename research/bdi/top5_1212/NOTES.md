Educational only — not financial advice.

# Top-20 conditions deep dive, 2026-12-12 (Saturday, week 12-07..12-11): 20 read live, 7 in depth; Part B (top-5 execution tune) not run

- **Live** = paper trades (rule 7): a diagnosis, not evidence. Every row re-priced on the **LR8 cost basis**
  (`mcf.costs.cost_r_lr8`). Journals of all 10 accounts as of the 12-11 close (copies in the BDI scratch, `runs.kind = 'paper'`),
  42,387 closed trades 10-06..12-11 (GEN rows kept in the file, excluded downstream), timestamps normalised to ET (0 date
  mismatches), cross-account duplicate signals counted once (`fetch_live.py`). SPY / daily bars: Alpaca market-data GET only.
- **2-year backtest (second opinion)** = the **round-5 engine base books** of `research/pockets_1205` (r5lib / evalx / bench10,
  ENG1-A, no new simulator), as-is parents, **T3 2021-01-04..2022-12-30** and **T2 2023-01-03..2024-09-13**, **LR8** column `r8`.
  The locked block 2024-11-01..2025-02-28 is outside both windows and asserted absent. Setups outside the round-5 inventory
  (ULT-HV1, MF3-open-flowsell-rsi5hi, MF1-945, RW6G1-FD) have no 2y list.
- **Configurations scored: 0.** Bucket reads only; no variant, no filter, no sizing change proposed. No change to config/, mcf/,
  docs/live/, the ledger or any account.
- Day type (SPY up / down / quiet open-to-close, ±0.25%) is hindsight: shown in the bucket files, never used as a condition.

## Rule changes in effect inside the live window (research/ledger.jsonl on claude/intraday-trading-system-witis4)
Everything listed in top5_1205 for 10-06..12-04, plus: **12-02 ARENA-U2** (one rulebook in every non-Graveyard account:
1R = 0.125% equity, 400 slots, -2R per-setup daily stop, SHOCK-V; Primary -> Testing H, On Deck -> Testing G; ARENA-MAP moves;
TOP30 priority), **12-03 HALT-SCALE-1202** (testing accounts: fixed -20R halt removed, per-setup -2R stop on closed + open R),
12-03 ROT-B4 (MF1-945 Testing F -> Graveyard), 12-07 L3-COPIES / Friday review 12-04 / SEATFILL-1204 / -1206 moves,
**12-09 ROT-B5**, 12-10 SEATFILL-1209, 12-11 HUNCH-V2 (Hunch only). The 12-11 Friday review moves take effect 12-14 (after the
window). R is per-trade risk, so the 1R resize moves $ not R; the stop / halt changes can cut a setup's worst days after
12-02. Each deep row shows the pre-ARENA (< 12-02) vs ARENA (>= 12-02) split.

## Part A — top-20 conditions
- Top 20 = `mcf.report.daily_post.leaderboard("2026-12-11")` (shrunk avg R = avg × n / (n + 20), all live records, >= 20 trades,
  GEN-* out). Rows: `research/bdi/top20/CONDITIONS.md` (2026-12-12 block). Outputs: `research/bdi/top20/live_summary_1212.csv`,
  `live_buckets_1212.csv`, `live_out_1212.txt`, `deep_out_1212.txt`, `hist_deep_buckets_1212.csv`.
- **Deep tonight (7, none deep in the 11-28 / 12-05 runs):** ULT-HV1-etf-late-pop-fade-short-X (new), MF3-open-flowsell-rsi5hi,
  MF1-945-flowsell-vwapup, RW6G1-ns2-up3-vwap2sd-short-FD (new), RW5-heat30-...-FD-WB4, L3-gap-slope-fromopen-FD,
  RW5-heat30-flowsell-rsi5pop-gapdn-short-FD. The other 13 were read live only (deep on 12-05: RWR4, CWT09, RW3-FD, NS1,
  NM-ETF; deep on 11-28 or earlier: the rest).

### Deep set — robustness (live, LR8)

| setup (acct) | n | sessions | avg R | w/o best day (share) | w/o top 2 days | day t | pre-ARENA / ARENA avg R (n) |
|---|---|---|---|---|---|---|---|
| ULT-HV1-etf-late-pop-fade-short-X (G) | 22 | 6 | +0.208 | +0.148 (12-09, 58% `1 day`) | +0.215 | 2.32 | +0.160 (11) / +0.255 (11) |
| MF3-open-flowsell-rsi5hi (C) | 154 | 29 | +0.008 | -0.030 (12-09, 443%) | -0.057 | 0.95 | -0.112 (125) / +0.526 (29) |
| MF1-945-flowsell-vwapup (Graveyard) | 65 | 27 | -0.005 | -0.173 (12-07) | -0.272 | 0.14 | -0.266 (43) / +0.505 (22, Graveyard) |
| RW6G1-ns2-up3-vwap2sd-short-FD (Graveyard) | 130 | 32 | -0.008 | -0.112 (12-09) | -0.178 | 0.16 | -0.075 (84) / +0.113 (46) |
| RW5-heat30-...-FD-WB4 (D) | 77 | 13 | +0.059 | -0.030 (12-09, 143%) | -0.095 | -0.00 | -0.006 (35) / +0.113 (42) |
| L3-gap-slope-fromopen-FD (H) | 586 | 40 | +0.051 | -0.003 (10-20, 105%) | -0.072 | -1.01 | +0.060 (479) / +0.013 (107) |
| RW5-heat30-...-gapdn-short-FD (H) | 310 | 43 | +0.061 | +0.001 (10-22, 98%) | -0.034 | 0.19 | +0.072 (258) / +0.009 (52) |

Every deep setup except ULT-HV1 has a record that rests on one day; only ULT-HV1 (6 sessions, 22 trades — far below the
15 active days / 30 trades verdict floor) stays positive without its top 2 days.

### Thrives when / struggles when (point-in-time conditions only)
1. **ULT-HV1** — thrives: flat-gap names (gap -1..+1%: +0.28R, n 9, 9 of 9 green); every trade is a 14:00+ short, 19 of 22 in
   leveraged ETFs. Struggles: ADV >= $1B (+0.09R, n 9). Two gap > +3% trades hold 90% of the losing R (too thin to act on).
2. **MF3-open-flowsell-rsi5hi** — thrives: SPY above its open at 10:00 (+0.34R, n 46; same side as the 11-04 read, then n 12);
   ETFs +0.20R (n 45). Struggles: SPY flat at 10:00 (-0.32R, n 52; 51% of losing R on 34% of trades); ATR% >= 5 (-0.72R, n 11).
3. **MF1-945-flowsell-vwapup** — thrives: single stocks (+0.18R, n 36); SPY below its open at 10:00 (+0.33R, n 21). Struggles:
   ETFs (-0.51R, n 27; 52% of losing R) and SPY flat at 10:00 (-0.48R, n 20). Skipping ETFs keeps only 58%: strangles.
   The +11.1R since 12-03 is Graveyard play (Graveyard is not on the ARENA rulebook).
4. **RW6G1-FD** — thrives: 13:00-14:00 (+0.22R, n 39); SPY above its open at 10:00 (+0.13R, n 83). Struggles: SPY flat at 10:00
   (-0.48R, n 27; 42% of losing R on 21%), 11:30-13:00 (-0.44R, n 22), gap < -3% (-0.27R, n 36).
5. **RW5-heat30-FD-WB4** — thrives: SPY above its open at 10:00 (+0.25R, n 47); ETFs (+0.32R, n 14). Struggles: SPY flat at
   10:00 (-0.44R, n 11) / at entry (-0.23R, n 12); flat gaps hold 72% of losing R on 53%. 2y (LR8): parent -0.098 (T2) /
   -0.060R (T3); 14:00+ is the only slice >= 0 on both windows (+0.018 / +0.040R, n 171 / 173); 13:00-14:00 worst
   (-0.165 / -0.113R).
6. **L3-gap-slope-fromopen-FD** — thrives: SPY above its open at 10:00 (+0.25R, n 285), compass UP at entry (+0.27R, n 125),
   09:50-11:30 entries. Struggles: SPY below its open at 10:00 (-0.24R, n 106), compass DOWN at entry (-0.46R, n 83), 13:00+
   (-0.38 / -0.25R, n 34 / 38). **2y does not confirm the SPY split** (above its open at signal -0.029 / -0.039R, T2 below
   +0.051R; parent -0.017 / -0.052R). By account: Testing H -0.04R (n 364) vs Testing G +0.20R (n 222).
7. **RW5-heat30-...-gapdn-short-FD** — thrives: ETFs (+0.39R, n 68); SPY below its open at entry (+0.23R, n 134). Struggles:
   compass DOWN at entry (-0.17R, n 60), 13:00-14:00 (-0.16R, n 61); stocks hold 92% of losing R on 76% of trades.
   **2y disagrees on SPY**: below its open at signal is its worst slice (-0.109 / -0.114R); parent -0.090 / -0.077R; 14:00+ the
   least bad (+0.001 / +0.039R).

### Filter screen (70% of trades / 90% of top-decile winners) — research-only
Passing skips on live (none proposed; GUARDRAILS: "live per-setup filters from short samples" and "gates on proven setups"
need the owner's OK first, and the 2y does not back them):
L3-FD skip compass DOWN (+0.051 -> +0.136R, keeps 86% / 97%; compass covers 24 recorded sessions only);
RW5-FD skip compass DOWN (+0.061 -> +0.118R, 81% / 94%); MF3 skip ATR% >= 5 (+0.008 -> +0.064R, 93% / 100%);
RW5-WB4 skip SPY flat at 10:00 (+0.059 -> +0.142R, 86% / 100%); ULT-HV1 skip gap > +3% (n 2, meaningless).
A recurring pattern worth a watch (not a filter): **the two Testing H gap-down shorts (RW3-FD, RW5-FD) do worse when the
compass reads DOWN at entry** (-0.12 / -0.17R, n 61 / 60): third weekly read in a row for RW5-FD (11-28, 12-05, 12-12),
second for RW3-FD. A possible reason (untested): by the time the compass confirms DOWN, the gap-down move may be spent.
Watch idea only.

### Top 3 "thrives when" (for the inbox)
1. L3-gap-slope-fromopen-FD: SPY above its open at 10:00, +0.25R (n 285) vs -0.24R below (n 106); 2y does not confirm.
2. RW5-heat30-...-FD: ETFs +0.39R (n 68) and SPY below its open at entry +0.23R (n 134); stocks hold 92% of losing R; 2y disagrees on SPY.
3. MF3-open-flowsell-rsi5hi: SPY above its open at 10:00, +0.34R (n 46) vs flat -0.32R (n 52); record leans on 12-09.

## Part B — top-5 execution tuning: NOT run
Skipped by design. "Top-5 execution tunes" are on the owner's GUARDRAILS stop-doing list (C3, 2026-11-18: flag the prior
result and ask first), and the Workbench hold (WB2, 2026-11-18) is in effect. **Prior result:** `research/bdi/top5_1205/NOTES.md`
— 0 of 60 one-knob configurations passed (10 beat their parent, none positive on both clean windows T3 / T2; cumulative top-5
count ~9,839). Running it again needs the owner's OK.
