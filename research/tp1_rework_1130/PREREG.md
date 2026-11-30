Educational only — not financial advice.

# TP1-REWORK-1130: thin opening print guard, pre-registration

Written Sun 2026-11-29 ~21:50 ET (2026-11-30 02:50 UTC), **before any config below was scored on the bench, and before
any of the three new variants was scored live**. Research only: no config, setup, exit, assignment or ledger change.
Owner (11-29): "Rework it and let's get it on the board for a decision after more research."

## What is already known (not re-run as discovery)
- BD&I 11-28 (`research/bdi/1128/rework`): TP1 live, 10 journals 10-23..11-27, 4,441 gap-down family lots: removes 188
  (4.2%) for **+43.6R**, +31.8R without the best day, 100th percentile vs same-day random; NEAR because one setup
  (L3-gap-slope-lowdist-FD, On Deck, 12 lots) got **−3.96R** worse against the 3R per-setup harm bar; no 2-year check.
- GAPDEF-1124: gap-*size* thresholds failed (cut L3 / RW7 winners). Not re-run.
- Exploration 11-27 (shorts autopsy, primshorts, rwout): no short is "special"; less short exposure = less loss.
  Hence the constant-cut control below is mandatory: a guard that only trades less must not count as a pass.

## Data (symbol-day level, identical for bench and live)
Alpaca market-data GET only (historical bars; no orders, no account endpoints, keys from the environment, never
written). Per symbol-day:
- `pc` prior regular-session close (SIP daily bar, raw); `o930`, `vw930`, `v930` = open, VWAP, volume of the 09:30 SIP
  1-minute bar (VWAP falls back to (H+L+C)/3 when missing or 0, as live);
- `gP = (o930/pc − 1)·100` (first-print gap), `gV = (vw930/pc − 1)·100` (first-minute VWAP gap), `d = gP − gV`;
- `atr% = ATR14 / pc · 100` (mean true range of the 14 prior raw daily bars);
- `vmed20` = median `v930` of the symbol's 20 prior available sessions (needs ≥ 10; the locked block is never read, so
  early-March-2025 windows use only the open sessions before it).
- The daily bar's open (`od`, consolidated open) is fetched as a descriptive check of "official open vs first print";
  it is **not** used by any config.
A lot whose symbol-day lacks `pc`, `o930` or `vw930` is kept (as live).

## Configs (4 in total; thresholds frozen; nothing fitted)
| config | skip a gap-down family lot when … | why (general, not setup-specific) |
|---|---|---|
| **TP1** (frozen live definition) | `sign(gP<0) ≠ sign(gV<0)` or `|d| > 1.0` pp | the first print and the first minute disagree about the gap |
| **TP1-D** directional | `gP < 0` and (`gV ≥ 0` or `d < −1.0`) | only a print that *overstates* the gap-down is a false gap-down; a gap that deepens in the first minute is real |
| **TP1-N** noise-scaled | (signs differ and `|d| > 0.1·atr%`) or `|d| > max(1.0, 0.5·atr%)` | a 1 pp first-minute swing is noise for a 6%-ATR name; scale the bar to the name's own volatility (spread data is not available for 2 years; ATR is the noise proxy) |
| **TP1-T** thin-volume | TP1 condition **and** `v930 < 0.5·vmed20` (TP1 unchanged when `vmed20` is missing) | apply the guard only where the opening minute is actually thin for that name |

Family: the gap-down short family — L3-gap-slope-fromopen / lowdist / rsi5hi, RW1, RW3, RW5, RW7, RW3S, NM-MF3 (bench:
the base setups with their live config block from their home account; live: every account copy and variant, identical
signals counted once, as GAPDEF / 1128). NM-ETF is in the bench run only for the Primary book and is never skipped.

## Engines
1. **Bench (2-year minute engine)**: `tp_bench.py` = bench10 unchanged (live masks, windows, min_adv, prefilters,
   refire chains, 1-minute exits), candidate level, entry ≥ $5, shorts ETB ≥ 0.9, **LIVE-L costs**
   (`research/primshorts_1126/cells_live.json`). Splits: **FIT** 2024-10 + 2025-03..09 (descriptive only — nothing is
   fitted), **CHECK** 2025-10-01..2026-11-04, **T2** 2023-01-03..2024-09-13. The locked block 2024-11-01..2025-02-28 is
   never read (bench10 guards + asserts in every script of this folder).
2. **Primary book (bench)**: `research/primshorts_1126/booksim.py` unchanged (≤ 77 lots, ≤ 30 per setup, ≤ 3 per
   symbol, burst brake 30/10 min, −2R per-setup latch, −20R halt on realised + open marks), Monday roster
   **RW3 + RW5 + NM-ETF, with and without L3-fromopen**; shorts LIVE-L, NM-ETF LR8 research. R/week = R/session × 5.
3. **Live**: 10 journals (`mcf-data*` branches), run 1, 10-23..last session (11-27; no session has traded since),
   R = pnl_adj / $ risk (LR8 live basis), the 1128 engine (`tp.py`) with the four configs. Label: live paper journals.

## Controls (per config, per split)
- **Same-day random skip**: 500 draws, each removing the same number of lots per (setup, day) as the config, uniformly
  among that setup-day's lots (live: per account-day, as 1128).
- **Constant cut**: scale every family lot by (1 − f), f = the config's removed share; ΔR_const = −f · ΣR.

## Success bars (all must hold for a PASS)
- **B1** CHECK and T2 each: ΔR > 0, removed avg R < kept avg R, day-clustered t of daily ΔR ≥ 2.0.
- **B2** CHECK and T2 each: ΔR ≥ 95th percentile of the same-day random skip and ΔR > ΔR_const.
- **B3** CHECK and T2 each: best-day share of ΔR < 50% and ΔR without the best day > 0.
- **B4** per setup (bench), CHECK and T2 each: setups better ≥ setups worse, and the largest single-setup worsening,
  scaled to 25 sessions (ΔR_setup · 25 / sessions in split), ≥ −3R. Raw sizes reported too.
- **B5** live: ΔR > 0, ΔR without best day > 0, best-day share < 50%, largest single-setup worsening ≥ −3R (unscaled).
- **B6** Primary book (bench), CHECK and T2, both rosters: ΔR/week ≥ 0 (the guard must not hurt the book).
Reported for every config whatever the outcome: per-setup better/worse counts with sizes, worst per-setup harm, day t,
avg R without best day / best-day share, red days, worst-5 days, R/week on the Primary roster, FIT.

## Verdict rule
- **PASS** (all of B1-B6) → draft config diff + ledger draft line under `draft/` for the Friday 12-04 decision window,
  effective Mon 12-07. If several configs pass, the one with the highest min(t_CHECK, t_T2).
- **SHADOW** (B1-B3 pass on both splits, and B4/B5/B6 miss by ≤ 1R or one t is in [1.5, 2.0)) → forward shadow first.
- **FAIL** otherwise: said plainly, with what can be salvaged.
Configs tried: 4 (this folder). Lineage: GAPDEF-1124 (3) + 1128 (2) + 4 = 9. Cumulative ≈ 9,790 + 4 (other agents tonight
not counted here).
