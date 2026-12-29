# EXT-SL-1229 — 2-year screen of two outside ideas (strategy-ledger read) — PREREG

Educational only — not financial advice.

Owner 2026-12-29 (chat): "Add the 5 in for live testing", then "Screen first tonight" (owner override of the 12-28 research hold for these ideas). Ideas 1 and 2 of `NOTES.md` section 3 are screened tonight; ideas 3-5 go to the backlog as housekeeping (build after the hold ends, Thu 12-31 close).

**Written and pushed BEFORE any outcome was read.** Only signal COUNTS were looked at to size thresholds (no R column): `01_counts` step, generator panel 30,274,538 rows / 466 sessions (open history; locked block 2024-11-01..2025-02-28 never read).

Neither rule is the author's: his rules at level 3-5 are withheld. These are our readings of two general names, built only from existing MCF lab conditions (Setup Generator indicators, `type: lab` modules; no new engine).

## Engine and gate (same as the Setup Generator's 2-year screen)

- `mcf.research.generator.screen.evaluate` on the generator panel: first qualifying 5-minute bar per symbol-day in the window, production costs in, R = 0.25 x daily ATR, flat 15:55, earnings blackout as live, train = open months <= 2025-12, valid = 2026-01 on, day-clustered t. Thresholds = the generator's own train-quantile table (seed 20261229), rounded to 2 significant figures; never fit on outcomes.
- **Admit = tier 1:** train AND valid avg R > 0 after costs, with the generator's rank minimums (>= 30 train and >= 15 valid trades).
  Idea 2 also needs the generator's 1-40 trades/day band. Idea 1 trades two ETFs only (at most 2 trades a day), so the 1-40/day band cannot apply to it and is waived for idea 1 (stated here, before scoring).
- **At most ONE variant per idea is admitted:** the tier-1 variant with the best valid avg R (tie: more valid trades). No tier-1 variant -> the idea goes to `research/backlog.jsonl` as screened-failed with its numbers.
- Every variant is reported, pass or fail. Config count: 6 variants + 6 controls (controls are read-outs, never admitted).
- A screen pass is a 2-year screen number, NOT a tested edge (no locked holdout). Admission = a free testing seat, label "outside idea (strategy-ledger) — screened".

## Idea 1 — Midday flow day-hold, long SPY / QQQ (`EXT-SL-midday-flow-dayhold-long`)

Mechanism: on heavy-volume days, one-sided buying that has persisted to midday tends to continue into the close.
Lab module, `symbols: [SPY, QQQ]`, long, geom `hold` (stop 1R, no target, flat 15:55), window MID (bar closes 11:00-13:00), first qualifying bar per symbol-day.
Flow = `buyPressure` (signed volume share over 19 five-minute bars = a bar-level proxy, not true tape). Heavy volume = `rvol_day` (mean volume ratio since 09:50).

| Variant | Conditions |
|---|---|
| M1 | buyPressure >= 0.17 (q70) AND rvol_day >= 0.84 (q70) |
| M2 | M1 AND SPY above its open (`spy_fo > 0`) |
| M3 | buyPressure >= 0.26 (q80) AND rvol_day >= 0.84 (q70) |

Signal counts seen before scoring (train / valid first-bar trades): M1 142 / 121, M2 110 / 92, M3 109 / 98.
Control per variant (read-out only): the same rule without the flow condition (heavy-volume midday long), to separate "flow" from plain up-day drift.

## Idea 2 — Prior-day-filtered breakout, long in-play stocks (`EXT-SL-pdfilter-brk-long`)

Mechanism: an intraday breakout continues more often when it also clears yesterday's high (a second day of the same buyers).
Lab module, long, liquid names (adv20 >= $50M). Breakout = `new_hod == 1`; in play = `rvol_day >= 0.97` (q90); prior-day filter = `dist_pdh_atr <= 0` (close at or above the prior-day high); context `spy_fo > 0`.

| Variant | Window | Exit |
|---|---|---|
| B1 | AM (09:50-11:00) | hold |
| B2 | AM (09:50-11:00) | holdtr (1R trail once +1R) |
| B3 | LAM (10:30-12:00) | hold |

Signal counts seen before scoring (train / valid): AM 2948 / 3000 (12.8 a day), LAM 1693 / 1524 (6.9 a day).
Control per variant (read-out only): the same rule without the prior-day condition (the unfiltered in-play breakout). Prior to flag: `orb20_a` live 68 trades −0.159R (Graveyard).

## Results

Scored 2026-12-29 after the close, once, exactly as pre-registered (prereg commit d2aeda8bf6). Engine: 2-year screen (Setup Generator quick screen, costs in, locked block never read). 12 configurations scored: 6 variants + 6 controls. Not live numbers; no rule or config change falls inside the screen window (history to 2026-12).

**Result: 0 of 6 variants are tier 1. Nothing admitted; both ideas go to the backlog as screened-failed (parked).** Best-day share is not shown because every total is negative.

### Idea 1 — Midday flow day-hold, long SPY / QQQ

| Variant | Train n / avg R (day t) | Valid n / avg R (day t) | All | Trades/day | Up / down / flat days | Avg R w/o best day | Tier 1 |
|---|---|---|---|---|---|---|---|
| M1 | 142 / -0.229 (t -2.57) | 121 / -0.005 (t -0.04) | 263 / -0.126 (t -1.66) | 0.564 | +0.28 / -0.73 / -0.13 | -0.155 | FAIL |
| M2 | 110 / -0.097 (t -0.97) | 92 / -0.024 (t -0.16) | 202 / -0.064 (t -0.73) | 0.433 | +0.26 / -0.81 / -0.20 | -0.102 | FAIL |
| M3 | 109 / -0.137 (t -1.32) | 98 / -0.157 (t -1.46) | 207 / -0.146 (t -1.96) | 0.444 | +0.17 / -0.76 / -0.12 | -0.165 | FAIL |
| M1-ctrl(no flow) | 252 / -0.092 (t -0.97) | 235 / -0.017 (t -0.16) | 487 / -0.056 (t -0.78) | 1.045 | +0.51 / -0.59 / +0.03 | -0.076 | control |
| M2-ctrl(no flow) | 136 / -0.105 (t -1.1) | 130 / +0.048 (t 0.35) | 266 / -0.030 (t -0.36) | 0.571 | +0.40 / -0.88 / -0.19 | -0.061 | control |

(The M3 control is the same rule as the M1 control.) Read: the bar-proxy flow condition did not help. With flow the day-hold is negative on both legs for all three; without it (heavy-volume midday long) it is about zero. It is an up-day bet: +0.17 to +0.28R on up days, −0.73 to −0.81R on down days. The "flow vs up-day drift" trap the author himself found (his L0233) shows here too. True signed tape flow is untested (we have only the bar proxy).

### Idea 2 — Prior-day-filtered breakout, long in-play stocks

| Variant | Train n / avg R (day t) | Valid n / avg R (day t) | All | Trades/day | Up / down / flat days | Avg R w/o best day | Tier 1 |
|---|---|---|---|---|---|---|---|
| B1 | 2948 / -0.095 (t -1.44) | 3000 / -0.162 (t -2.76) | 5948 / -0.129 (t -2.89) | 12.764 | +0.15 / -0.74 / -0.29 | -0.137 | FAIL |
| B2 | 2948 / -0.149 (t -3.17) | 3000 / -0.189 (t -3.84) | 5948 / -0.169 (t -4.95) | 12.764 | +0.03 / -0.56 / -0.30 | -0.178 | FAIL |
| B3 | 1693 / -0.152 (t -2.71) | 1524 / -0.089 (t -1.13) | 3217 / -0.122 (t -2.56) | 6.903 | +0.03 / -0.65 / -0.21 | -0.142 | FAIL |
| B1-ctrl(no pd) | 5051 / -0.132 (t -2.34) | 5409 / -0.128 (t -1.89) | 10460 / -0.130 (t -2.93) | 22.446 | +0.22 / -0.77 / -0.36 | -0.146 | control |
| B2-ctrl(no pd) | 5051 / -0.155 (t -3.48) | 5409 / -0.181 (t -3.62) | 10460 / -0.169 (t -5.01) | 22.446 | +0.09 / -0.61 / -0.36 | -0.181 | control |
| B3-ctrl(no pd) | 2502 / -0.191 (t -3.64) | 2363 / -0.074 (t -0.82) | 4865 / -0.134 (t -2.58) | 10.44 | +0.09 / -0.76 / -0.30 | -0.162 | control |

Read: the in-play new-high breakout loses after costs with or without the prior-day condition (−0.09 to −0.19R per trade), in line with our live breakout record (`orb20_a` −0.159R). The prior-day filter is a small help in two of the three pairs (B1 train −0.095 vs −0.132; B3 train −0.152 vs −0.191) and worse in valid for B1 / B3; it does not turn the rule positive. Also an up-day bet (down days −0.56 to −0.74R).

### What is salvageable (ideas only, nothing run)

- Idea 1 needs a real flow input, not the 19-bar proxy: it stays tied to the untested backlog idea `sw-w5-tape-orderflow`.
- Idea 2: the filter moved the number the right way on train; a stricter "yesterday closed strong" condition needs a prior-day close-location column the lab frame does not have yet.
