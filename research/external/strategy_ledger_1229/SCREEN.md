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

(filled in after scoring)
