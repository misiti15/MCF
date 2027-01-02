Educational only — not financial advice.

# Top-20 conditions + lean top-5 exit grid, 2027-01-02 (Saturday; week 12-28..12-31, 01-01 holiday): 20 read live, 8 in depth; Part B 21 configurations, 0 pass

- **Live** = paper trades (rule 7): a diagnosis, not evidence. Every row is re-priced on the **LR8 cost basis**
  (`mcf.costs.cost_r_lr8`). Journals of the **nine non-GEN accounts** (Testing A-H + Graveyard) as of the 12-31 close
  (`git show origin/<branch>:journal.db`, scratch copies deleted after), `runs.kind = 'paper'`, 43,276 closed trades
  10-06..12-31 over 61 sessions (33,724 after S6 / GEN-* are dropped), ET timestamps (0 date mismatches), cross-account
  duplicate signals counted once (`fetch_live.py`). SPY / daily bars: Alpaca market-data GET only.
- **Top 20 (tonight's rule)** = shrunk avg R (avgR x n / (n + 20)) on all those live records, >= 20 trades, GEN-* out, setups
  enabled in any non-GEN account in `docs/live/assignments.json` as of session 2027-01-04, no_leaderboard rows out
  (`research/bdi/top20/conditions_live_0102.py`). The Graveyard journal is read again this week (12-26 left it out), but
  no Graveyard-seated setup ranks in the 20. RW6-ns2-up3-short-FD (Testing C, n 349, +0.079R, shrunk +0.074R) would rank
  #9 but is a Graveyard-origin `no_leaderboard` row and stays off, as on the dashboard.
- **2-year backtest (second opinion)** = the round-5 engine base books (ENG1-A, no new simulator), as-is parents, LR8
  column `r8`, **T3 2021-01-04..2022-12-30 / T2 2023-01-03..2024-09-13**, always written T3 / T2. Part B decides on
  LIVE-L costs (LR8 and gross shown). The locked block 2024-11-01..2025-02-28 is outside both windows and asserted absent;
  no holdout was scored. Setups outside the round-5 inventory (ULT-HV1-X, NM-RWN5 base) have no 2y list.
- Day type (SPY up / down / quiet open-to-close, ±0.25%) is hindsight: shown in `live_out_0102.txt`, never used as a condition.
- **Nothing changed** in config/, mcf/, docs/live/, the ledger or the workflows. No orders. No DECISION.

## Rule changes in effect inside the windows (research/ledger.jsonl)
- **Part A live window 10-06..12-31:** everything listed in top5_1226 / top5_1219 for 10-06..12-24 (incl. **12-02 ARENA-U2**:
  1R = 0.125% equity, 400 slots, -2R per-setup stop, SHOCK-V, Primary -> Testing H / On Deck -> Testing G; 12-03
  HALT-SCALE-1202; 12-21 FRIDAY-1218, ROT-B7, ORIGVAR-1218, GEN-WEEKLY-1220 / GEN-FILL-1221; 12-24 ACCEL-K12 and other
  research / ops entries), plus **12-28 ROT-B8** (3 arena setups to the Graveyard), GEN-WEEKLY-1227, ACCEL-LATESTART (alert
  only); **12-29 GY-MOVE-1228** (CWT05-flush-m075-v3-long and ST7-rsi50dn-long-pm-t1s1-FD to the Graveyard, owner),
  GEN-EXTRA-1228; 12-30 GEN-EXTRA-1229 (12 GEN seats). None changes an entry / exit block of a setup scored below; the
  seat fills change who competes for slots. R is per-trade risk, so resizes move $ not R; the -2R per-setup stop can cut
  a setup's worst days from 12-02. Deep rows split the record pre-ARENA / 12-02..12-20 / 12-21..12-27 / 12-28..12-31.
- **Part B live window 12-24..12-31** (12-24 half day, 12-28, 12-29, 12-30, 12-31): the 12-28..12-30 entries above.
- **After the windows:** ROT-B9 (no moves), SEATFILL-1231, WK02 watchdog cap (01-04); EARNFIX (01-05).

## Part A — top-20 conditions
Rows: `research/bdi/top20/CONDITIONS.md` (2027-01-02 block). Outputs in `research/bdi/top20/`: `live_summary_0102.csv`,
`live_buckets_0102.csv`, `live_out_0102.txt`, `deep_out_0102.txt`, `hist_deep_buckets_0102.csv`.
- In: CWT05-flush-m05-v5-long (#18). Out: NM-ETF-late-dip-di-long (shrunk -0.016R, 2 losers this week).
- Movers: ST3-FD #7 -> #5 (+1.24R on its one trade); RW3-FD #9 -> #15 (41 trades, -15.7R this week: its third red week
  in a row); L3-fromopen-FD #13 -> #11 on a quiet week (10 trades).
- **Deep tonight (8):** the three with the oldest deep read (12-12: RW5-FD, L3-fromopen-FD, ULT-HV1-X), RW5-FD-WB4 and
  CWT05 (no deep row since 12-05), NM-RWN5-WB3 (never deep), and the two records that stay positive without their top 2
  days (ST3-FD, NM-RWN5). With 12-19 and 12-26 every one of the 20 has a deep read inside three weeks.

### Deep set — robustness (live, LR8)

| setup (acct) | n | sessions | avg R | w/o best day (share) | w/o top 2 days | day t | eras pre-ARENA / 12-02..20 / 12-21..27 / 12-28..31 avg R (n) | 2y book T3 / T2 (n) |
|---|---|---|---|---|---|---|---|---|
| NM-RWN5-ns3-mon-weakrs-short-WB3 (G) | 35 | 3 | +0.323 | +0.011 (11-23, 100%) | -1.035 | -0.10 | +0.310 (33) / — / +0.535 (2) / — | +0.054 / -0.075 (34 / 18) |
| NM-RWN5-ns3-mon-weakrs-short (D) | 55 | 6 | +0.170 | +0.390 (11-23, 54%) | +0.294 | 0.99 | +0.156 (53) / — / +0.540 (2) / — | no list |
| ST3-rsi5up-short-pm-t1s1-FD (H) | 52 | 20 | +0.143 | +0.098 (12-11, 38%) | +0.061 | 1.63 | +0.050 (37) / +0.321 (13) / +0.170 (1) / +1.244 (1) | +0.125 / -0.129 (112 / 61) |
| ULT-HV1-etf-late-pop-fade-short-X (G) | 24 | 8 | +0.153 | +0.069 (12-09, 72%) | +0.027 | 0.18 | +0.160 (11) / +0.213 (12) / — / -0.631 (1) | no list |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD (H) | 417 | 56 | +0.026 | -0.020 (10-22, 170%) | -0.045 | 0.13 | +0.072 (258) / +0.035 (89) / -0.223 (27) / -0.106 (43) | -0.077 / -0.090 (1,411 / 1,369) |
| L3-gap-slope-fromopen-FD (H) | 647 | 50 | +0.018 | -0.035 (10-20, 264%) | -0.098 | -1.85 | +0.060 (479) / -0.034 (140) / -0.659 (18) / +0.011 (10) | -0.052 / -0.017 (2,224 / 1,189) |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 (D) | 149 | 24 | +0.017 | -0.043 (12-14, 336%) | -0.102 | 0.36 | -0.006 (35) / +0.149 (66) / -0.282 (20) / -0.054 (28) | -0.060 / -0.098 (973 / 887) |
| CWT05-flush-m05-v5-long (H) | 43 | 25 | -0.007 | -0.045 (total < 0) | -0.095 | -0.99 | -0.068 (26) / +0.058 (16) / — / +0.528 (1) | -0.104 / -0.008 (253 / 203) |

Across all 20: only four records stay positive without their top 2 days — NM-RWN5 (+0.294R, 6 sessions), ST3-FD (+0.061R),
NM-RWR4 (+0.040R) and ULT-HV1-X (+0.027R) — and only ST3-FD (1.63) and NM-RWR4 (1.78) have a day-clustered t >= 1.5. ST3-FD is
the only one of the 20 with a best-day share under 50% (38%). None of the eight deep setups has a 2y book positive on both
windows (ST3-FD: one good window, one bad).

### Thrives when / struggles when (point-in-time conditions only)
1. **ST3-rsi5up-short-pm-t1s1-FD** (short, Testing H) — thrives: SPY flat (within 0.10%) of its open at 10:00 (+0.45R, n 15,
   80% green) or at entry (+0.38R, n 13); entries before 13:00 (+0.30R, n 26). 2y: 13:00-14:00 is positive on both windows
   (+0.087 / +0.152R, n 23 / 19; live +0.11R, n 7), and SPY below its open at the signal (+0.099 / +0.183R, n 57 / 29; live
   +0.06R, n 24). Struggles: 14:00+ entries (-0.07R, n 19, none of the top-decile winners; 2y +0.184 / -0.288R: split) and
   $50-150 names (-0.14R, n 13; 2y -0.020 / -0.072R: negative on both). 34 of its 52 exits are end-of-day flattens at ~0R
   and 13 are targets at +1.02R: the t1s1 target is reached on one trade in four.
2. **NM-RWN5 and its WB3 copy** (Monday weak-RS shorts, Testing D / G) — thrive: SPY above its open at entry (+0.48R, n 23,
   83% green, every top-decile winner / WB3 +0.66R, n 12), and the WB3 2y book agrees on both windows (+0.057 / +0.253R,
   n 16 / 9, thin). Struggle: SPY below its open at entry (-0.15R, n 27; 71% of losing R on 49% / WB3 +0.08R, n 18), ADV
   $100-300M (-0.02R n 15 / +0.01R n 9; the 2y says the opposite). 6 and 3 sessions only; the WB3 record is one day (11-23).
3. **RW5-FD** (gap-down short, Testing H) — thrives: ETFs (+0.26R, n 86), SPY below its open at entry (+0.16R, n 201, 69% of
   the top-decile winners), ATR% >= 5 (+0.20R, n 87). The 2y **disagrees** on the SPY side (below its open at the signal is
   its worst slice, -0.114 / -0.109R). Struggles: **13:00-14:00 entries — live -0.08R (n 103) and 2y -0.162 / -0.163R
   (n 336 / 318): the one slice where live and both 2y windows agree**; compass UP at entry (-0.14R, n 88); SPY flat at
   entry (-0.18R, n 44). Last two weeks red (-0.223R n 27, -0.106R n 43).
4. **L3-gap-slope-fromopen-FD** (short, Testing H) — thrives: SPY above its open at entry (+0.15R, n 388, 71% of top-decile
   winners) or at 10:00 (+0.17R, n 312); entries before 13:00 (+0.06..+0.10R, n 551). Struggles: SPY below its open at
   entry (-0.23R, n 195), compass DOWN at entry (-0.43R, n 88), after 13:00 (-0.41R n 39 / -0.27R n 57), ATR% 3.5-5
   (-0.28R, n 68; 2y -0.092 / -0.032R). Its Testing H seat is -0.076R (n 425) against +0.200R (n 222) for the old On Deck
   record: same signal, different sessions. No 2y bucket is positive on both windows.
5. **RW5-FD-WB4** (Testing D) — thrives: ATR% >= 5 (+0.30R, n 51, 73% green), SPY above its open at 10:00 (+0.25R, n 70).
   Struggles: SPY below its open at 10:00 (-0.23R, n 53), ATR% < 2 (-0.32R, n 17). Live and 2y disagree on time of day
   (2y 13:00-14:00 worst on both windows, live +0.12R n 50), and the parent shows no SPY-at-10:00 tilt at all (+0.02 /
   +0.06R): treat the copy's SPY read as noise. One-day record (12-14, 336%).
6. **CWT05-flush-m05-v5-long** (long, Testing H) — thrives: ETFs (+0.56R, n 10, 10 of 10 green) and **gap-up names +1..+3%
   (+0.75R, n 7; 2y +0.135 / +0.016R, n 27 / 22: positive on both windows, thin)**. Struggles: single stocks (-0.25R, n 29;
   all of the losing R), flat-gap names (-0.23R, n 29; 2y -0.144 / -0.013R: negative on both). Total ~0.
7. **ULT-HV1-etf-late-pop-fade-short-X** (Testing G) — thrives: SPY above its open at 10:00 (+0.23R, n 19, 18 of 19 green),
   ADV < $1B (+0.32R n 6 / +0.26R n 7). Struggles: ADV >= $1B (-0.01R, n 11; all of the losing R). 24 trades, no 2y list:
   anecdote.

Recurring theme (watch only, unchanged since 11-28): the gap-down shorts (RW3 / RW5) want a weak tape at entry; the
"up-tape" shorts (NM-RWN3 / RWN5 / RWR3 / RWR4) and L3-fromopen want SPY above its open.

### Filter screen (70% of trades / 90% of top-decile winners) — research notes only, none proposed
Skips that pass on live (deep set): NM-RWN5-WB3 and NM-RWN5 skip ADV $100-300M (+0.323 -> +0.431R, 74% / 100%; +0.170 ->
+0.241R, 73% / 100%; the 2y says the opposite); ST3-FD skip $50-150 (+0.143 -> +0.238R, 75% / 100%; 2y negative on both but
n 43 / 25); ULT-HV1-X skip gap > +3% (92% / 100%, n 2 skipped); RW5-FD skip compass UP at entry (+0.026 -> +0.071R, 79% /
93%); L3-fromopen-FD skip compass DOWN at entry (+0.018 -> +0.089R, 86% / 97%); RW5-FD-WB4 skip ATR% < 2 (89% / 100%);
CWT05 skip gap -3..-1% (95% / 100%, n 2 skipped). The one 2y-backed struggle, RW5-FD 13:00-14:00, keeps 75% of trades but
only 88% of the top-decile winners: it fails the screen. "Live per-setup filters from short samples", "gates on proven
setups", "sizing tilts" and "day-type switches" are on the rule-26 Stop list (prior result: `research/consultant_p3/
RESULTS.md`, 0 live winners from this kind of tune), so all of these stay notes. On deck as a watch line only, and only
as a question for the owner if it keeps holding: ST3-FD (does the record keep holding w/o its top 2 days as it adds
sessions?) and the RW5-FD 13:00-14:00 slice.

### Top 3 "thrives when" (for the inbox)
1. ST3-FD (short, Testing H): SPY flat vs its open at 10:00 (live +0.45R, n 15) and entries before 13:00 (+0.30R, n 26) —
   the only top-20 record that holds without its top 2 days (+0.061R, best day 38%, day t 1.63); 2y split (+0.125 / -0.129R).
2. NM-RWN5 + WB3 (Monday shorts, Testing D / G): SPY above its open at entry (live +0.48R n 23 / +0.66R n 12); 2y agrees on
   both windows (+0.057 / +0.253R, thin); 6 / 3 sessions.
3. RW5-FD (Testing H): ETFs (+0.26R, n 86) and SPY below its open at entry (+0.16R, n 201); struggles at 13:00-14:00 on
   live and on both 2y windows (-0.08R; -0.162 / -0.163R).

## Part B — top-5 execution tuning (lean; GUARDRAILS flagged)
**Prior result** (rule 26): `research/consultant_p3/RESULTS.md` (top-5 tunes: 0 live winners; nightly Part B 378 variants, 0
to Testing); `research/bdi/top5_1219/NOTES.md` 0 of 39 pass; 12-26 not run. Tonight is the scheduled run only (C3-LEAN not
approved): a small grid pre-registered in `PLAN.md` (sha256 `0105c672…`, commit 94612d29a, pushed before any bench row),
exit / execution knobs only (all four setups sit in Testing H; no entry gate), no CWT12 / CWT14 setup, nothing extra.

**Selection** (Testing H + G + A, 12-24..12-31, GEN out; 13 setups traded): ULT-05-withgap-cont-long (22, H),
NM-ETF-late-dip-di-long (2, H), CWT05-flush-m05-v5-long (1, H), ST3-rsi5up-short-pm-t1s1-FD (1, H; first top-5 tune).
Rotated out: tuned on 12-19 with no setup / exit change since (RW5-FD 46, RW3-FD 41, NM-MF3 22, L3-fromopen-FD 13); not in
the bench inventory (ST7-FD-WB1 2, ST1-ordn-FD 2, RW6G1-FD-WB3 1, ST7-FD 1, ULT-HV1-X 1). Only four eligible setups traded,
so four are scored. Below #1 the 5-session counts are 1-2 trades, so the live table uses each setup's whole record.

### Live (paper, whole record 10-06..12-31, LR8 R) vs bench parent (LIVE-L)
| setup | live n (last 5 sessions) | live win | avg R | w/o best day | avg win / loss | BE win | med MFE / MAE | losers never +0.2R | bench win T3 / T2 | bench BE win T3 / T2 |
|---|---|---|---|---|---|---|---|---|---|---|
| ULT-05-long | 692 (22: 40.9% win, -0.114R) | 41.8% | -0.036 | -0.057 | +0.18 / -0.19 | 51.6% | 0.12 / 0.17 | 347 of 403 | 45.6 / 44.3% | 50.4 / 51.4% |
| NM-ETF | 70 (2: both lost, -0.27R) | 61.4% | -0.020 | -0.069 | +0.38 / -0.65 | 63.4% | 0.30 / 0.30 | 20 of 27 | 64.9 / 58.2% | 69.1 / 67.2% |
| CWT05-m05-v5 | 43 (1: +0.53R) | 65.1% | -0.007 | -0.045 | +0.55 / -1.04 | 65.5% | 0.37 / 0.59 | 7 of 15 | 62.8 / 69.0% | 75.2 / 75.6% |
| ST3-FD | 52 (1: +1.24R) | 59.6% | +0.143 | +0.098 | +0.60 / -0.53 | 46.9% | 0.53 / 0.35 | 14 of 21 | 54.5 / 39.3% | 49.1 / 50.5% |

- **ULT-05-long:** 655 of 692 live exits are its 45-minute time stop (avg -0.04R); wins and losses are both ~0.2R, so costs
  decide it. Losers mostly never work (347 of 403 under +0.2R MFE) and only 2 reached +0.5R: nothing to give back. Best
  slot 09:50-10:30 (+0.04R, n 164); worst SPY flat at entry (-0.09R, n 207). Side: long only.
- **NM-ETF:** wins +0.38R vs losses -0.65R needs a 63% win rate and gets 61%. 13 stops at -1.05R; losers cluster with SPY
  above its open at 10:00 (-0.22R, n 34) and below its open at entry (-0.13R, n 48). Average give-back of losers 0.78R.
- **CWT05:** 29 targets at +0.53R against 13 stops at -1.20R after costs; break-even 65.5% = its win rate.
  Losers cluster in single stocks and 09:50-10:30 (n 3).
- **ST3-FD:** the only one winning more than its break-even rate (59.6% vs 46.9%). 14 of 21 losers never reached +0.2R;
  3 reached +0.5R. Late entries (14:00+, n 19, -0.07R) have no time to reach the 1R target. Side: short only.
- Live win rates sit within ~4 points of the bench for the three longs; ST3-FD live (59.6%) is above both bench windows.

### Bench (T3 train / T2 valid, LIVE-L; `results.csv`; parity exact vs lane 6 for all 4 parents: `parity.csv`)
The round-5 T2 / T3 1-minute caches were no longer on disk, so the bars for the four setups' 4,735 raw-hit symbol-days were
re-downloaded with the `research/history2y/download.py` request (Alpaca GET, SIP, split-adjusted, RTH; `build_cache.py`;
scratch, deleted after). Every parent reproduces lane 6 exactly (n equal, avg to 4 decimals), so the rebuilt bars match.

| setup | parent T3 / T2 (n) | LR8 T3 / T2 | gross T3 / T2 | rows beating the parent on both windows (T3 / T2) | best row by pooled avg |
|---|---|---|---|---|---|
| ULT-05-long | -0.030 / -0.052 (2,163 / 1,119) | +0.015 / -0.000 | +0.032 / +0.020 | N02 fixed target +2R (-0.029 / -0.051: +0.002 / +0.001) | N02 -0.036 (parent -0.038) |
| NM-ETF | -0.053 / -0.103 (717 / 239) | +0.023 / -0.027 | +0.045 / -0.004 | N01 trail (-0.052 / -0.102: +0.001 / +0.000) | N02 target x1.25 -0.058 (-0.054 / -0.070) |
| CWT05-m05-v5 | -0.186 / -0.098 (253 / 203) | -0.104 / -0.008 | -0.057 / +0.041 | none | N03 -0.139 (-0.160 / -0.113) |
| ST3-FD | **+0.072** / -0.182 (112 / 61) | +0.125 / -0.129 | +0.163 / -0.070 | **K03 time stop 30 min (+0.084 / -0.109: +0.011 / +0.074)** | K03 +0.016 (parent -0.018) |

- **0 of 21 rows pass; 0 are positive after costs on both windows.** 3 beat their parent on both windows, two of them by
  0.001-0.002R. Best pooled day t of any row: ST3-FD K03 -0.12 (parent -0.74); every pooled t is negative. Study bar 2.47
  (N 21); per-setup bars 2.10 (ST3-FD) / 1.67.
- **ST3-FD** is the one parent with a positive clean window (T3 +0.072R LIVE-L, w/o best day +0.013R), but T2 is -0.182R
  on 61 trades and no exit knob turns T2 positive (best: K03 -0.109R, K11 refire -0.110R, N03 -0.130R). A tighter stop is
  the worst row again (K01: T3 -0.063R, d -0.135R). The 30-minute "not working, get out" stop helps both windows, as it did
  for all five setups on 12-19 — consistent, and still not an edge.
- **ULT-05-long** has a small gross edge on both windows (+0.032 / +0.020R) that LIVE-L costs (~0.06-0.07R) more than eat.
  Letting winners run (N03: the time stop only while best < +0.5R) makes it worse (-0.035 / -0.090R), as does a tighter
  trail (N01). C3-WB also bars any copy of it (692 live trades, avg -0.036R).
- **NM-ETF / CWT05:** target x1.25 and the longer time stops move one window up and the other down (NM-ETF N02 -0.001 /
  +0.033R; CWT05 N02 +0.019 / -0.010R, N03 +0.026 / -0.015R). Noise around a negative parent.
- **Remedies rule, per knob across the setups** (vs parent on each window; improve / worse on the pooled avg): N01 trail
  0.5R 1 / 3 (-0.031..+0.001R); N02 bigger target 3 / 1 (-0.026..+0.007R); N03 time stop 45 min if < +0.5R 3 / 1
  (-0.017..+0.008R); N04 time stop 90 min 0 / 3, 1 flat (-0.017..-0.000R). ST3-FD only: K03 +0.033R, K04 +0.001R, K11
  +0.007R, K02 -0.013R, K01 -0.080R. No knob helps every setup.
- Random-entry control: every row keeps the parent's entries, so the parent is the control; K11 (ST3-FD refire, 129 / 73
  trades) is worse than the parent in T3 and better in T2.
- Carried, not re-scored (same bench, same windows, `top5_1205/results.csv`): K01-K04 / K11 for ULT-05-long, NM-ETF, CWT05 —
  one row there beat its parent on both windows (ULT-05 K11 first signal only, -0.026 / -0.050R), none positive.
- **Backlog:** 4 parked lines `top5-0102-<setup>-exec` (tag `top5-tune`, `configs_tried` 4 / 4 / 4 / 9) appended to
  `research/backlog.jsonl` (copies in `backlog_proposals.jsonl`); the backlog finalist gate (train and valid exp R > 0) is
  not met by any row. Nothing deployed; **no DECISION**.
- Configurations: 21 tonight; cumulative top-5 count ~9,899 (12-19 note: ~9,878).

## Today's win (charter)
- ST3-FD is the only top-20 record tonight that clears all three one-big-day checks (positive w/o its top 2 days, best
  day 38%, day t 1.63), and it has one clean 2y window in the black (+0.072R LIVE-L, 2021-22). It is not
  proven — the 2023-24 window is -0.182R on 61 trades — but it is the record to keep feeding sessions.
- The rebuilt bar cache reproduces the round-5 lane-6 books exactly, so the bench can be re-run for any roster setup from
  the raw hits alone (`build_cache.py`, ~2 minutes for 4,735 symbol-days).
- One live "struggles" slice now has both 2y windows behind it: RW5-FD at 13:00-14:00.

## Files
`research/bdi/top5_0102/`: PLAN.md (+ PLAN.sha256), fetch_live.py, live_rank.py (+ live_rank.csv, live_top5.csv,
live_top5_detail.txt), build_cache.py, bench_0102.py, report_0102.py (+ results.csv, parity.csv, summary.json),
make_proposals_0102.py (+ backlog_proposals.jsonl). `research/bdi/top20/`: conditions_live_0102.py,
conditions_deep_0102.py and the `*_0102` outputs; CONDITIONS.md (2027-01-02 block).
Engine root for the bench = the code branch (06d5b2c09) with this branch's research tree laid over it (r5lib reads
`research/...` from the cwd); env WBT = the WB-TOP30 scratch dir, R5_T2 / R5_T3 = tonight's rebuilt scratch cache.
