Educational only — not financial advice

# GW3 LONGCOVER — long setups that pay when the tape rises: **FAIL (0 of 12; no Live setup does the job either)**

BDI green-week wave, 2027-01-02 overnight. Pre-registration: `PREREG.md` (committed before any scoring).
Sources: Part 1 = **Live** (journal run 1, A–H + Gen, closed lots 12-02..12-31, 21 sessions, LR8 via `with_cost_r`).
Part 2 = **2-year backtest** (own bar engine, labelled as such: 1-min cache of 1,226 symbols 2024-09-16..2026-12-03
plus full-universe daily packs / Alpaca GET bars 12-04..12-31 for the same names; LR8 `lot_costs`; locked block
2024-11-01..2025-02-28 dropped at load and asserted). Rules in effect in the Live window: ARENA from 12-02 (1R = 0.125%,
−2R per-setup stop), HALT-SCALE-1202 (12-03), ROT-B8 / ACCEL-K12 / GY-MOVE-1228 and seat fills 12-28..12-30,
EXT-SL-1229 (12-30). Day-direction labels use the whole afternoon (hindsight): descriptive only, not a switch.

## In plain words
- Our longs don't cover the shorts. Across the 21 ARENA sessions the A–H long book made **+0.074R per lot on days SPY
  rose after 09:50 but −0.310R on days it fell** (1,396 vs 846 lots; −182R in total). Afternoon-up days +0.046R,
  afternoon-down days −0.346R. So when the tape rallies the longs win a little, and when it sinks they lose a lot.
  The short book is the mirror (+0.063 down days, −0.195 up days); long vs short book daily correlation −0.46.
- Of 42 Live long setups with ≥ 20 lots, 10 are positive on both up and afternoon-up days AND move against the
  short book, but only one of those 10 is positive without its best day: **GEN-261205-20 ORBfailUp LAM long (E)**
  — 49 lots / 10 days, avg +0.335, w/o best day +0.034, w/o top 2 −0.145, best-day share 92% (`1 day`), day t 1.27,
  up days +0.600, down days −0.247, corr with short book −0.26. Below reps (< 15 active days), so no verdict.
- Three new afternoon long mechanisms (12 configs) all **move against the short book as hoped (−0.12 to −0.60)**
  and all **lose money after costs on 2026 data they were not built on**. They are market-turn bets, not edges:
  strong on up days, badly negative on down days, and (M1, M3) no better than random names bought at the same minute.
- 12-31 shows the shape works on the day it's needed (M1b +12.7R on 10 lots, M3b +8.6R on 6), but over 2026 the
  same triggers fire as often on turns that fail. This is the upday_1127 result again (SQZ: corr −0.25/−0.32 with
  Primary, gross ≈ 0, fails random): paying ~0.05–0.10R of costs for a beta hedge.

## Part 1 — Live long setups (A–H + Gen, 12-02..12-31)
SPY direction after 09:50 (09:50 close → 15:59 close, ±0.20%): UP 7 / DOWN 10 / FLAT 4 sessions; afternoon (13:00 →
15:59, ±0.15%): PM-UP 9. Full table: `results/part1_long_setups.csv` (42 setups).

| Setup (acct) | Lots / days | Avg R | W/o best day | W/o top 2 | Best-day share | Day t | UP | DOWN | PM-UP | PM-DOWN | Corr w/ short book |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GEN-261205-20 ORBfailUp LAM long (E) | 49 / 10 | +0.335 | +0.034 | −0.145 | 92% | 1.27 | +0.600 | −0.247 | +0.658 | −0.876 | −0.26 |
| GEN-261202-02 BarRng MID long (Gen) | 130 / 9 | +0.067 | −0.145 | −0.357 | 272% | 0.39 | +1.197 | −0.433 | +0.351 | −0.607 | −0.52 |
| GEN-261020-09 EMAdChg MID long (D, Gen) | 130 / 11 | +0.013 | −0.139 | −0.184 | 1069% | 1.10 | +1.274 | −0.292 | +0.374 | −0.536 | −0.51 |
| ULT-22-wb4-wide-etf-long (C) | 50 / 16 | −0.010 | −0.053 | −0.099 | n/a | −0.44 | +0.160 | −0.121 | +0.150 | −0.202 | −0.38 |
| GEN-261029-01 ORBfailUp-WB1 (B) | 228 / 7 | −0.003 | −0.175 | −0.370 | n/a | −0.91 | +0.250 | −0.694 | +0.229 | −0.616 | −0.35 |
| CWT14-failbrk-orl-p10-long-WB5 (D) | 309 / 19 | −0.068 | −0.107 | −0.146 | n/a | −1.75 | +0.078 | −0.284 | −0.141 | −0.136 | −0.37 |
| **A–H long book (pooled)** | 2,582 lots | −0.071 | | | | | +0.074 | −0.310 | +0.046 | −0.346 | −0.46 |

- The pre-registered "already does the job" label picked GEN-261205-16 VWAPxDn LATE long (E; 27 lots / 5 days, avg
  +0.245) but it traded 1 lot on an UP day and correlates **+0.50** with the short book: it is a down-day long, not
  coverage. Honest count: **0 of 42** meet the job description with a usable record.
- Pattern: the longs with the strongest up-day numbers (GEN-261202-02, GEN-261020-09: +1.2R per lot on up days) have
  day t < 1.1 and are negative without their best day: they are beta, with a down-day cost bigger than the up-day gain.

## Part 2 — new long mechanisms (2-year backtest; 12 configs, top 10 names a day)
DEV = 2024-09-16..10-31 + 2025-03..2025-12; HOLD = 2026-01-02..12-03 (scored once); EXT = 12-04..12-31 (new bars).
Random = same day, same minute, same % stop and exit, random eligible common stock, 20 draws. LR8 costs; STRICT adds
2 bp a side. Full table `results/results.csv`; trades `results/selected_trades.csv.gz`.

| Cfg | DEV n / avg | HOLD n / days | HOLD avg (gross / strict) | W/o best day | W/o top 2 | Day t | Random mean / p95 | HOLD UP / DOWN | EXT n / avg | Corr SPY 13:00→close (HOLD) | Corr Live short book (10-26..12-31, 45 sess.) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1a PM-TURN th .25% 2R | 747 / −0.006 | 600 / 60 | −0.150 (−0.100 / −0.197) | −0.176 | −0.196 | −2.28 | −0.101 / −0.034 | −0.072 / −0.192 | 80 / +0.005 | +0.14 | −0.24 | FAIL |
| M1b th .25% flatten | 747 / +0.087 | 600 / 60 | −0.156 (−0.101 / −0.203) | −0.188 | −0.220 | −2.05 | −0.109 / −0.053 | −0.021 / −0.212 | 80 / −0.006 | +0.21 | −0.24 | FAIL |
| M1c th .40% 2R | 551 / +0.102 | 380 / 38 | −0.162 (−0.114 / −0.205) | −0.196 | −0.229 | −1.68 | −0.084 / −0.030 | +0.127 / −0.286 | 40 / −0.214 | +0.25 | −0.30 | FAIL |
| M1d th .40% flatten | 551 / +0.218 | 380 / 38 | −0.168 (−0.115 / −0.211) | −0.208 | −0.250 | −1.47 | −0.079 / +0.004 | +0.356 / −0.384 | 40 / −0.234 | +0.34 | −0.28 | FAIL |
| M2a FLUSH-HL 1.0 ATR 2R | 714 / +0.008 | 615 / 182 | −0.010 (+0.034 / −0.059) | −0.026 | −0.040 | −0.19 | −0.081 / −0.009 | +0.157 / −0.188 | 24 / +0.269 | +0.19 | −0.12 | FAIL |
| M2b 1.0 ATR flatten | 714 / +0.043 | 615 / 182 | −0.029 (+0.019 / −0.078) | −0.047 | −0.063 | −0.90 | −0.065 / +0.020 | +0.160 / −0.264 | 24 / +0.159 | +0.24 | −0.21 | FAIL |
| M2c 1.5 ATR 2R | 336 / +0.041 | 260 / 117 | −0.014 (+0.025 / −0.059) | −0.084 | −0.106 | −0.95 | −0.031 / +0.074 | +0.233 / −0.064 | 7 / −1.024 | +0.22 | −0.23 | FAIL |
| M2d 1.5 ATR flatten | 336 / +0.064 | 260 / 117 | +0.011 (+0.053 / −0.033) | −0.069 | −0.091 | −0.58 | −0.040 / +0.155 | +0.281 / −0.084 | 7 / −1.024 | +0.22 | −0.15 | FAIL |
| M3a OR-RECLAIM 2R | 2,202 / −0.066 | 2,252 / 229 | −0.099 (−0.063 / −0.139) | −0.106 | −0.112 | −3.76 | −0.086 / −0.059 | +0.060 / −0.291 | 152 / +0.004 | +0.47 | −0.54 | FAIL |
| M3b flatten | 2,202 / −0.043 | 2,252 / 229 | −0.096 (−0.059 / −0.136) | −0.105 | −0.114 | −3.26 | −0.069 / −0.031 | +0.097 / −0.323 | 152 / +0.027 | +0.50 | −0.59 | FAIL |
| M3c + RS 2R | 2,179 / −0.067 | 2,249 / 229 | −0.098 (−0.063 / −0.137) | −0.105 | −0.112 | −3.68 | −0.073 / −0.043 | +0.066 / −0.293 | 152 / −0.000 | +0.49 | −0.58 | FAIL |
| M3d + RS flatten | 2,179 / −0.042 | 2,249 / 229 | −0.095 (−0.059 / −0.135) | −0.104 | −0.113 | −3.22 | −0.069 / −0.040 | +0.101 / −0.325 | 152 / +0.022 | +0.52 | −0.60 | FAIL |

Best-day share is undefined wherever HOLD total ≤ 0 (all but M2d, whose HOLD total is +2.9R on 260 trades with the best
day 7.2x the total). Pre-registered checks passed per config are in `results.csv` `checks` (only the two correlation
checks pass everywhere; M2c/M2d also pass "down days ≥ −0.15").

What each says:
- **M1 PM-TURN** (buy the strongest names above VWAP when SPY turns up off a red-morning low after 11:00): DEV looked
  good (M1d +0.218, w/o best day +0.081, day t 1.30) but was no better than random names at the same minute (+0.202):
  it is the market turn, not the names. In 2026 the turns failed more often (−0.168) and the leaders did worse than
  random (−0.079). By half-year M1d: 2025H1 +0.468, 2025H2 +0.049, 2026H1 −0.194, 2026H2 −0.145.
- **M2 FLUSH-HL** (higher-low breakout after a ≥ 1–1.5 ATR flush, top-300 liquid names): the one mechanism that beats
  random names in BOTH blocks (DEV +0.064 vs −0.100; HOLD +0.011 vs −0.040 for M2d; +0.03 to +0.07R a trade), gross
  +0.02 to +0.05R — but costs take it to ~0 and it is negative without its best day. Rare (≈ 1–2 trades a day).
- **M3 OR-RECLAIM** (failed morning OR breakdown reclaimed after 12:30): the best hedge shape (−0.59 with the short
  book) and the worst trade: −0.10R, day t −3.3 to −3.8 in 2026, below random.

## Verdict and count
**FAIL: 0 of 12 pass; 0 PROMISING** (no HOLD config is positive without its best day). Configurations: 12 here; lineage
of up-tape longs 16 (upday_1127) + 3,358 (upday_1218) + 12 = 3,386, 0 passes. Half-days excluded; universe = 396
common stocks from a 2026-10 name snapshot (mild survivorship); target fills need a 3 bp / 2¢ trade-through.

## PROPOSALS (Testing admission candidates)
None. Nothing passes the admission rule (positive after costs on its own) AND negative correlation. Notes, not proposals:
1. **Lead only — M2 FLUSH-HL beats same-minute random names by ~+0.05R in both DEV and HOLD** (stock-level, not
   market). It is ~0 after LR8, so it is not a setup; a future study could ask whether an exit change (not a gate) lifts
   it. Not added to the backlog (research-only wave).
2. GEN-261205-20 ORBfailUp LAM long (Testing E) is the only Live long that currently looks like coverage; it has 10
   active days and a 92% best-day share. Let it build reps; no early verdict (rule 26).
3. Anything that picks or sizes longs "to cover the shorts" on the tape is a hedge / day-type construct: GUARDRAIL —
   owner must ask (rule 26: hedge promotions, day-type switches; prior: upday_1127 SQZ corr −0.32 but fails random,
   HEDGE-B 11-26).

## Green-day impact
None shown. Every long tested here that rises with the afternoon tape gives back more on down days than it earns on up
days, so adding it would swap red afternoon-rally days for red sell-off days at a cost of ~0.1R a trade.

## Files
`PREREG.md`; `code/` (spy_days, part1_live, build_ext, fetch_late (Alpaca GET only), common, pass0, pass1, score,
report); `results/` (part1_long_setups.csv, results.csv, selected_trades.csv.gz, spy_days.csv, m1_trig.csv).
