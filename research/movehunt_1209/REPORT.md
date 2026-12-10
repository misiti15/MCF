Educational only — not financial advice.

# MOVEHUNT_1209: a swarm on catching the day's biggest moves (verdict: 0 survivors, 2 leads)

Owner request 12-09: "run a swarm into the concept of catching the day's biggest moves ... allow for creation of setups
based solely on this concept." Five hunting agents (earnings / catalyst, opening drive, sector / index, late day,
easy-to-borrow shorts) built 20 setups (31 finalist sides) on one shared data pack; a separate skeptic re-ran every MET / DEBATABLE finalist.

## Plain-English summary (5 lines)
1. **We can see WHO will move big at 09:50, not WHICH WAY.** Earnings day (~12x), a wide 09:30-09:50 range (~4x), gap,
   volume surge and ATR% pick the day's top-25 movers 2-17x better than chance; the best direction clues only tilt it ~1.2 : 1.
2. **No finalist makes money after costs once checked.** 314 configurations were scored; the skeptic REFUTED every
   MET / DEBATABLE finalist (true LR8 costs, per-session means, short-sale restriction, stop stress); the rest were already REALLY BAD.
3. **The entry triggers add nothing over a random bar** in the same names (89 of 90 opening-drive configs lost to random on
   FIT). The fixed 0.25-ATR lab exits also cut 1-ATR moves short; wide "ride the move" exits need 1-minute data not in this container.
4. **Capture would rise, but at a loss:** the finalists would have been in up to ~99 more Live-catalogue moves (5.2% -> ~14%),
   with setups that lose money in this engine. Nothing is deployed; no testing-arena admission and no owner decision is needed.
5. **Two leads go forward:** the earnings gap-down opening-range-break short (only with short-sale-restriction-aware fills,
   borrow as of the trade date and an owner call on the earnings blackout) and the SX4 lone-mover short (track forward only).

## How it was run
- **Engine / source:** 2-year screen (E2 lab frames, 5-min bars, `mcf.research.gates.lab_trades`), entry at the decision-bar
  close, lab brackets t1s1 / t05s1 / t1s05 / t05s05 (1R = 0.25 ATR), flat 15:55, one trade per symbol-day. LATE-DAY extended the
  frames to 15:55 with the existing headtail 5-min bars (EODREV1 pattern) and cross-checked with the pack harness.
- **Splits:** FIT = 149 sessions (2024-10, 2025-03..08); VALIDATE = 294 sessions (2025-09-01..2026-10-31), not used to pick;
  LIVE_OOS = 23 sessions 2026-11-02..12-03 **on the same 2-year screen frames** (not Live journals). The locked block
  2024-11-01..2025-02-28 was never read (0 rows in every trade file).
- **Live capture** = the Live Move Hunt catalogue (`research/bdi/moves/moves.csv`, primary set 11-02..12-03, 1,050 moves, 58 caught live = 5.5%).
- **Costs:** the harness labels itself LR8 but charges a flat 2c stop extra; the skeptic re-costed each trade on true LR8
  (max(2c, 4 bps)): -0.002 to -0.017R per trade. **FIT / VALIDATE / LIVE_OOS columns use the skeptic's LR8 numbers** unless marked *.
- **Configurations counted: 314** (EARN 40, OPEN-DRIVE 96, SECTOR-INDEX 60, LATE-DAY 70, SHORT-ETB 48) + controls + 1 smoke test.
  Try-count t bar sqrt(2 ln 314) = 3.39; best FIT+VALIDATE day-clustered t of any finalist = 1.45.
- Pre-registrations: `<family>/PREREG.md` (written before scoring). Full write-ups: `<family>/RESULTS.md`. Skeptic: `VERIFY.md`.
- No rule / config change inside the windows matters here (2-year screen, fixed lab exits); the live earnings blackout
  (`earnings_blackout_days: 4`) was in force over the whole Live window, so no live setup traded earnings names.

## Every finalist (2-year screen; avg R per trade after costs)
"VAL w/o best" = VALIDATE avg R without its best day; "share" = best day's share of VALIDATE total R (n.m. when total <= 0);
"day t" = day-clustered t on VALIDATE; "Live +" = extra Live-catalogue moves entered on the right side before the extreme.

| Family | Setup (finalist) | Configs | FIT | VALIDATE | LIVE_OOS (screen) | VAL w/o best | share | day t | Live + | Agent verdict | Skeptic |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EARN | S1-long earnings drift, pullback after 10:30 (G3 D0.25) | 10 | -0.011 | -0.141 | +0.202 (n41, 93% one day) | -0.139* | n.m. | -1.78 | +4 (S1 both sides) | DEBATABLE | REFUTED |
| EARN | S1-short (G3 D0.5) | (same 10) | +0.033 | -0.032 | -0.064 (n16) | -0.038* | n.m. | -0.45 | (S1) | MET T1 | REFUTED (42% under SSR) |
| EARN | S2-long failed gap-down, fade to prior close (G5 F2) | 10 | +0.131 | -0.105 | -0.213 (n10) | -0.116* | n.m. | -1.69 | +1 (S2) | DEBATABLE | REFUTED |
| EARN | S2-short failed gap-up (G5 F2) | (same 10) | -0.009 | -0.102 | n5 | -0.102* | n.m. | -1.45 | (S2) | DEBATABLE | REFUTED |
| EARN | S3-long new session high after 11:30, gap side | 10 | +0.058 | -0.040 | +0.127 (n35, 79% one day) | -0.045* | n.m. | -0.77 | +9 (S3) | MET T1 | REFUTED |
| EARN | S3-short new session low after 10:30 | (same 10) | -0.020 | -0.142 | +0.095 (n132) | -0.139* | n.m. | -1.75 | (S3) | DEBATABLE | REFUTED |
| EARN | S4-long day-after-earnings continuation (X8 pullback) | 10 | +0.046 | +0.016 | +0.067 (n15, 89% one day) | +0.007* | 75%* | -0.12 | +1 (S4) | MET T1 | REFUTED (per-session mean -0.038) |
| EARN | S4-short day 2 (X8 early) | (same 10) | +0.071 | -0.051 | +0.216 (n28) | -0.063* | n.m. | -1.06 | (S4) | MET T1 | REFUTED (71% under SSR) |
| OPEN-DRIVE | OD-A wide-range break long (G0.76 E10:30 t05s1) | 24 | -0.054* | -0.108* | -0.164* | -0.113* | n.m. | -5.43 | +31 | REALLY BAD | not re-run |
| OPEN-DRIVE | OD-A short (G0.76 E11:30 t1s1) | (same 24) | -0.061* | -0.038* | +0.030* | -0.045* | n.m. | -2.64 | +25 | REALLY BAD | not re-run |
| OPEN-DRIVE | OD-B drive held into 09:50, long (F2 S1 t1s05) | 24 | -0.023* | -0.080* | -0.130* | -0.084* | n.m. | -3.85 | +20 | REALLY BAD | not re-run |
| OPEN-DRIVE | OD-B short (F2 S1 t1s1) | (same 24) | -0.033 | +0.005 | -0.117 | +0.005* | 60%* | -1.03 (FIT -2.41) | +14 | DEBATABLE | REFUTED |
| OPEN-DRIVE | OD-C second leg long (P2 E11:30 t1s1) | 24 | -0.009 | -0.096 | +0.033 | -0.092* | n.m. | -0.96 | +4 | DEBATABLE | REFUTED |
| OPEN-DRIVE | OD-C short (P1 E11:30) | (same 24) | -0.064* | -0.056* | -0.100* | -0.059* | n.m. | -2.53 | +14 | REALLY BAD | not re-run |
| OPEN-DRIVE | OD-D gap held range break long, tradable (t1s05) | 24 incl. 6 addendum | -0.052* | -0.070* | -0.058* | -0.079* | n.m. | -3.67 | +10 | REALLY BAD | not re-run |
| OPEN-DRIVE | **OD-D gap-down range break short, earnings days (t1s05)** | (same 24) | 0.000 | +0.092 | +0.636 (n18; 11-05 = 10 trades) | +0.079* | 28%* | 1.32 (FIT+VAL 1.45) | +4 | DEBATABLE / near-miss | REFUTED — **lead** |
| SECTOR | SX1 sector-surge leader short (E0.5 L0.5 t1s1) | 16 | +0.089 | -0.092 | -0.132 | -0.090* | n.m. | -1.38 | +2 | DEBATABLE | REFUTED |
| SECTOR | SX2 sector catch-up laggard short (E0.5 G0.75) | 16 | -0.026 | -0.031 | -0.265 | -0.025* | n.m. | -0.87 | 0 | MET T1 | REFUTED (no selection) |
| SECTOR | SX3-B leveraged-fund trend ride long, 14:00-14:55 | 12 | +0.043 | -0.087 | +0.101 (191% one day) | -0.107* | n.m. | -1.21 | 0 | DEBATABLE | REFUTED |
| SECTOR | SX3-A same, 10:30-13:55 (runner-up) | (same 12) | +0.043 | +0.048 | +0.236 | +0.035* | 32%* | -0.19 | +9 | MET T1 | REFUTED (per-session mean -0.065; stacked inverse funds) |
| SECTOR | SX4 lone mover in a quiet sector, short (K1.0 V1.5) | 16 | +0.008 | -0.064 | +0.112 (217% one day) | -0.063* | n.m. | -1.39 | +16 | DEBATABLE | REFUTED |
| SECTOR | **SX4 short V2.5 (non-finalist, FIT n 66)** | (same 16) | +0.126 | +0.057 | +0.034 (n9) | +0.050* | — | -0.15 | — | MET T1 | REFUTED — **lead (track forward)** |
| LATE-DAY | LD1 late loser turn long | 16 | -0.266* | +0.016* | -0.209* | -0.012* | 176%* | -2.04 | +1 | REALLY BAD | not re-run |
| LATE-DAY | LD2 power-hour continuation short | 18 | +0.559 | -0.195 | -0.150 | -0.269* | n.m. | -4.56 | +1 | DEBATABLE (letter) | REFUTED |
| LATE-DAY | LD3 late squeeze long | 16 | +0.956 (490 of 537 on 2025-04-09) | -0.081 | n2 | -0.153* | n.m. | -0.64 | +1 | DEBATABLE (letter) | REFUTED |
| LATE-DAY | LD4 MOC-imbalance proxy short | 16 | +0.246 | -0.081 | -0.234 | -0.151* | n.m. | -1.95 | 0 | DEBATABLE (letter) | REFUTED |
| LATE-DAY | LD5 FOMC afternoon (exploratory) | 2 (+2 LD2 extras) | — | — | — | — | — | — | — | no verdict (< 15 days) | — |
| SHORT-ETB | SE-1 gap-up fully failed short | 12 | -0.091* | -0.039* | -0.283* | -0.053* | n.m. | -2.80 | +3 | REALLY BAD | not re-run |
| SHORT-ETB | SE-2 second-day distribution breakdown short | 12 | -0.102 | -0.032 | +0.280 (n66) | -0.026* | n.m. | -1.55 | +4 | DEBATABLE | REFUTED |
| SHORT-ETB | SE-3 crowded-momentum unwind short | 12 | -0.068* | -0.113* | -0.321* | -0.121* | n.m. | -3.34 | +3 | REALLY BAD | not re-run |
| SHORT-ETB | SE-4 vol-shock high-beta breakdown short | 12 | +0.021 | -0.118 | +0.095 | -0.122* | n.m. | -2.08 | +8 | DEBATABLE | REFUTED |

\* = the agent's own harness number (flat 2c stop cost, about 0.01R too kind), not re-costed by the skeptic. Day-clustered t
values are the agents'. Per-config numbers, "w/o top-2 days" and the random / post-trigger random controls are in each family's
RESULTS.md and grid files. Live + counts overlap across setups (union of all OD finalists = 99, EARN = 14, SECTOR <= 18, SE = 17).

**Admission check (CLAUDE.md "Testing admission"):** survivors that MET the top-10 standard: **0**. Survivors that are only
DEBATABLE: **0** (every DEBATABLE finalist was REFUTED). Nothing goes to a testing arena, there is no MH-DEBATABLE decision for
the owner, and no config, ledger or assignments change was made (no PR).

## What we learned: which big moves are knowable at 09:50+ and which are not
**Knowable (who moves):**
- **Earnings event days:** 27% / 25% of liquid event-day names are top-25 rest-of-day movers (long / short) on VALIDATE,
  ~10x the 2.64% base rate. Live: 454 of 1,350 live misses were earnings-blackout names.
- **A wide 09:30-09:50 range** (> 0.76 ATR, 3.1-3.9x), **gap > 2.3%**, **move from open > 1.7%**, **ATR% > 0.8**,
  **volume surge > 4.1** (2-3x each); the same finding as MOVEHUNT_1127 (K6 ranker, 4-5x lift).
- **Calendar-known late days:** on the 14 FOMC days in the 2-year data, ~19 long / 27 short late moves per day beat the
  day's 25th-biggest move vs ~2.5 on other days; the 12-09 "late rebound" cluster was FOMC (gold / rate-sensitives), not laggard rebounds.

**Not knowable with what we have (which way / when):**
- **Direction:** the best direction bins (fromOpen, VWAP distance, sector-relative move, SMA20 distance) lean only
  1.2-1.25 : 1. Every "who moves" filter turned into a coin flip on side.
- **Entry timing:** breakout / drive / new-extreme / failed-gap triggers were no better than a random bar after the trigger;
  shorts on confirmation arrive after much of the fall (and 42-71% of the best earnings shorts were under the short-sale restriction).
- **Opening drive 09:35-09:45:** 819 of 1,350 live moves were decided before 09:50; by the owner's direction anchor the system
  does not enter there, and the pack has no 09:35-09:45 frames.
- **Late moves (after 14:00) are small:** median late top-25 move 0.59 ATR vs ~1.05 ATR for the whole day; only 10-11% make the day's top 25.
- **Market-beta shorts:** every short finalist was positive only on SPY-down days (hindsight label), the R01 failure mode.

**Practical takeaway:** use the 09:50 "who moves" score (earnings + opening range + gap + volume surge) as a priority or
universe layer under setups that already have a direction signal, not as an entry signal. The remaining ceiling is in the
earnings names (blackout) and in exits wide enough to ride a 1-ATR move.

## Leads and build items (not admissions)
1. **OD-D earnings gap-down opening-range-break short:** positive on VALIDATE in all 3 geometries; beats entering every such
   name at 09:55 by ~0.13R on FIT and VALIDATE. Re-test on the 1-minute bench engine with SSR-aware fills (or SSR names out),
   the LR8 stop cost and point-in-time borrow; running it at all needs the owner's call on the 4-day earnings blackout (C3-EARN).
2. **SX4 lone-mover short V2.5:** forward tracking only (~0.5 trades / session).
3. **Wide exits:** re-score S1-short, S3-long, S4-long, SX4 / SX1 shorts with a structural stop (opening range / session
   extreme) and a 1-2 ATR or trailing target; needs `data/cache_hist/1Min` (not in this container).
4. **MH-FOMC-PM:** calendar-known late big-move days with a separate direction mechanism (bond / dollar reaction 14:00-14:30);
   add the ~14 FOMC days in T2 to clear the 15-day minimum.
5. **Harness fixes:** true LR8 stop cost in `mcf.research.gates.prod_r` (currently a flat 2c extra); an SSR (Rule 201) flag in the
   harness and live code; a post-trigger random control as the default (the same-day RANDOM is hindsight-biased for late triggers).

## Files
- `pack/`: README (columns, base rates), `big_moves.csv.gz` (top-50 moves per side per session), `precursor_lift_fit.csv`,
  `live_capture.csv.gz`, `etb_rate.csv`, scripts (`build_pack.py`, `score_rule.py`, ...). The 109 MB `precursors.csv.gz` is not
  kept (rebuild with `build_pack.py`).
- `earn-catalyst/`, `open-drive/`, `sector-index/`, `late-day/`, `short-etb/`: PREREG.md, RESULTS.md, grids, finalist trades, scripts.
- `VERIFY.md`, `verify/`: skeptic re-computation (recompute / recost / SSR proxy).
- Script paths inside refer to the swarm scratch area; inputs are rebuildable from `pack/build_pack.py`.

Educational only — not financial advice.
