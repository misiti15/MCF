# UP1218 Study B - does "SPY is up early" give LONG trades in stocks an edge after costs?
*Educational only - not financial advice. 2-year backtest (lab frames) and Live numbers are kept separate.*

Pre-registration: `PREREG.md` (written before scoring; no grid PREREG existed, so 6 states were declared here).
Configs tried: 46 (6 states x entry times at/after the decision time x 2 exits); t bar = sqrt(2 ln 46) = 2.77.
Data: 2-year backtest = research/history2y lab frames (1,226 names, adv20 >= $20M, price >= $5), 2024-10 + 2025-03..2026-12-03,
locked block 2024-11..2025-02 never read; 465 sessions. SPY/QQQ 1-min from the existing 1-min cache (+ the shared
up1218/data extra file for 12-04..12-18). Costs: LR8 per share (entry 1 bp, stop max(2c,4bp), market exit max(1c,1bp), target at limit).
"Random long" = buy EVERY universe name at the fixed time (the unconditional long). Exits: G1 = lab t1s1 (+1R/-1R, R = 0.25 daily
ATR, out by 15:55); G2 = hold to the close, R = 1 daily ATR (no stop). Splits: TRAIN 2024-10+2025-03..12 / VALID 2026-01..10-05 / FWD 10-06..12-03.

## States (SPY, vs the prior close)
S1 gap up and every 1-min close above prior close 09:30-10:00 (43% of days) · S2 above at 09:50 (56%) · S3 above the whole
09:30-09:50 (46%) · S4 above at ANY point in the first 30 min (69%) · S5 gap up and held a full hour to 10:30 (38%) ·
S6 at 09:50 above the prior close AND above the 09:30 open (34%).

## 1. 2-year backtest: every-name longs, state days vs other days (SPY; QQQ in the csv, same picture)
Baseline: a long in every name loses -0.05R (G1) / -0.012R (G2) per trade on an average day, at every entry time.

| State | Best entry / exit | State-day avg R | Other days | Diff | t (days) | TRAIN / VALID / FWD diff | Pass? |
|---|---|---|---|---|---|---|---|
| S1 gap+hold 30m | 10:30 G1 | -0.033 | -0.067 | +0.034 | 1.07 | +0.04 / +0.01 / +0.15 | no |
| S2 above 09:50 | 11:00 G1 | -0.037 | -0.071 | +0.034 | 1.04 | +0.01 / +0.05 / +0.06 | no |
| S3 held 20m | 10:30 G1 | -0.040 | -0.063 | +0.022 | 0.70 | -0.00 / +0.02 / +0.17 | no |
| S4 above any time | 13:00 G1 | -0.039 | -0.079 | +0.040 | 1.12 | +0.03 / +0.07 / -0.05 | no |
| S5 gap+hold 60m | 10:30 G1 | -0.045 | -0.057 | +0.012 | 0.37 | +0.03 / -0.03 / +0.09 | no |
| **S6 up vs close AND open** | 13:00 G1 | **+0.000** | -0.079 | **+0.079** | **2.44** | +0.10 / +0.08 / -0.04 | no (t < 2.77, avg not > 0) |
| S6 | 10:30 G1 | -0.006 | -0.077 | +0.071 | 2.15 | +0.09 / +0.05 / +0.08 | no |
| S6 | 10:00 G2 | +0.013 (w/o best day +0.003) | -0.025 | +0.038 | 1.65 | +0.04 / +0.04 / -0.00 | no |

- Every gap-and-HOLD rule (S1, S3, S5) adds almost nothing for stock longs; with hold-to-close (G2) they are slightly WORSE
  than other days (S5 13:00 G2: -0.022 vs -0.005, t -2.1). "Up early and stayed up" is already priced in by the time we may enter.
- 0 of 46 configs pass. The one real lead is S6 (up from yesterday's close AND trading above today's open at 09:50 - the
  same shape as Compass "confirmed UP"): it lifts every-name longs by +0.04 to +0.08R/trade, positive in TRAIN and VALID at
  every entry time, random-day base rate beaten (permutation p 0.01-0.04), but the state-day long is only break-even
  after costs (best +0.013R, ~0 without its best day) and FWD (12 days) is mixed. It removes most of the long loss; it does not create a profit by itself.

## 2. Live record (arena long trades, journals run_id 1, LR8, Graveyard excluded, 2026-10-06..12-18, 53 sessions, 15,229 longs, all entered >= 09:50)
| State | State days: days / trades / avg R / w/o best day / day t | Other days: days / avg R |
|---|---|---|
| S1 | 22 / 4,890 / -0.127 / -0.153 / -3.2 | 31 / -0.163 |
| S2 | 28 / 7,176 / -0.134 / -0.151 / -3.9 | 25 / -0.174 |
| S3 | 23 / 5,484 / -0.121 / -0.144 / -3.3 | 30 / -0.174 |
| S4 | 36 / 9,301 / -0.162 / -0.181 / -3.7 | 17 / -0.129 |
| S5 | 19 / 3,645 / -0.142 / -0.181 / -2.8 | 34 / -0.149 |
| S6 | 16 / 3,909 / -0.149 / -0.162 / -3.4 | 37 / -0.157 |
Arena longs lose ~-0.15R/trade on every kind of day; up-early days are only 0.01-0.05R less bad. Rule changes inside the window:
LR8 cost model 11-12 (all rows re-costed to LR8 here), ARENA rulebook 12-02 (1R = 0.125% equity, -2R per-setup stop everywhere).

## What it means (how this differs from what failed before)
- Matches COMPASS-RD-1126 ("nothing at entry predicts the close side" for setups) and Compass-5m (SPY "confirmed UP" is right
  79% about close vs OPEN, but the next hour is a coin flip): being up early tells you where SPY probably CLOSES relative to
  where it already is, not that a fresh long bought at 10:00+ makes money. The simple "above yesterday's close" rules carry ~no edge for longs.
- The most useful piece for the owner's long build-out is S6 (up vs close AND above the open at 09:50) as a FIRST FILTER: a
  long setup with its own edge should be tested with S6 on/off. It is not a setup by itself (break-even after costs).
- Next step suggestion: pre-register S6 as the up-day gate for the generator's long batch and score each generated long
  with/without it (configs counted); judge only on live active days (>= 15 / 30 trades).

Files: `results_backtest.csv` (all 92 rows SPY+QQQ), `results_live.csv`, `states.csv`, `states_live.csv`, `daytime.csv`,
scripts `states.py`, `entries.py`, `score.py`, `live.py`.
