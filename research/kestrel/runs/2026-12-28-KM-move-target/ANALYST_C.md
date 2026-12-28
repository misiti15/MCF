Educational only — not financial advice

# KM-01 analyst C — anatomy of move vs R (description of labels, 2026-12-28)

**What this is.** A description of the v1 labels and realised R on **Live** lots (paper fills; 47,822 lots, 306 setups,
57 sessions 2026-10-06..2026-12-24, all ten journals incl. Graveyard as data; OOS = the 36 sessions 2026-11-04..12-24,
34,811 lots). No model score is used, nothing is fitted, no configuration is added to the 11 registered ones.
**Nothing here is a setup, filter, exit or stop proposal**: every "what if the move had been kept" figure compares an
observed label with an observed R; no alternative exit is simulated (PREREG section 8; giveback_1119 FAIL; STOP2 (3)).
Tables beyond PREREG section 7's descriptive line are labelled description / post-hoc and decide nothing.

Script: `analyst_c.py` (this folder) -> `results/analyst_c.json` -> `analyst_c_render.py` -> this file. Input: scratch
`v1.parquet` (builder `research/kestrel/model/v1_build_dataset.py`). Conventions: day t = t of the per-session mean;
"w/o best day" drops the session with the largest total; best-day share only when the total is positive. Costs = LR8
(`r`). Move labels are the REPAIRED-basis columns (195 split lots repaired by the builder; sensitivity below). R-unit
moves have fat tails from tiny stops (range -97.7..+136.7R), so medians and a +/-3R clipped mean are shown next to raw
means.

**Rule-change context (ledger).** ARENA from session 2026-12-02 (1R = 0.125% of equity, -2R per-setup stop on closed R
everywhere, -20R halt, SHOCK-V, cost filter 0.15R) is inside the window; LR8 costs effective 2026-11-12 (LR8 basis
applied to every row here). The lot mix changes with those rules; a pre / post split is in section 2.

## Short answers
1. **The 60-minute move explains about a third of R.** Per-session Spearman of realised LR8 R on move60 (R units)
   = +0.642 (range 0.48..0.78 over 56 sessions), per-session R^2 = 0.36 (mean; 0.39 with both clipped at +/-3R).
   move30: Spearman +0.541, R^2 0.27. Two thirds of R's variance is the lot's own stop / target / exit timing
   and what happens after minute 60.
2. **On average the entries do NOT pick the direction before geometry and costs.** Mean signed move after entry is
   below zero at both horizons: move60 = -0.0181 ATR per lot (day t -3.64, w/o best day -0.0200, positive in 30% of
   sessions); move30 = -0.0152 ATR (day t -5.19). In R units move60 = -0.075R (median -0.050R), against a mean LR8
   cost of 0.048R. Of the average LR8 R of -0.139 per lot, direction is ~55%, costs ~35%, stop/target geometry ~10%.
3. **A perfect move60 forecast would be worth a lot.** Oracle top decile by the true move60 (ATR), within session,
   OOS: avg realised LR8 R = +0.760 per lot (w/o best day +0.748, best-day share 9%, day t +19.3), gap vs rest
   +0.949R. The bridge is wide open if the move is rankable: only about a third of the top-decile move is lost on the
   way to R.
4. **SPY-adjusting changes nothing material.** move60 SPY-adjusted = -0.0167 ATR (day t -4.84); the negative mean is
   stock-level, not market drift.

## 1. How much of R is the move (Live)

Per-session figures over sessions with >= 20 lots (56 of 57 all, 36 OOS). R^2 = squared Pearson within session; the pooled raw R^2 in R units is dragged down by a handful of tiny-stop lots, hence the clipped column.

| y ~ x | window | per-session Spearman (mean) | min..max | day t | per-session R^2 mean / median | same, both clipped +/-3 | pooled Spearman | pooled R^2 raw / clipped |
|---|---|---|---|---|---|---|---|---|
| r ~ move30_r | all | +0.541 | 0.37..0.71 | 52 | 0.268 / 0.279 | 0.298 | +0.573 | 0.170 / 0.301 |
| r ~ move60_r | all | +0.642 | 0.48..0.78 | 73 | 0.358 / 0.367 | 0.389 | +0.662 | 0.117 / 0.379 |
| r ~ move30_atr | all | +0.528 | 0.35..0.69 | 53 | 0.262 / 0.254 | 0.269 | +0.559 | 0.271 / 0.280 |
| r ~ move60_atr | all | +0.629 | 0.48..0.77 | 75 | 0.350 / 0.352 | 0.359 | +0.650 | 0.340 / 0.353 |
| r_gross ~ move30_r | all | +0.543 | 0.36..0.70 | 53 | 0.264 / 0.274 | 0.295 | +0.575 | 0.167 / 0.297 |
| r_gross ~ move60_r | all | +0.644 | 0.49..0.79 | 78 | 0.354 / 0.364 | 0.388 | +0.666 | 0.129 / 0.378 |
| r_gross ~ move30_atr | all | +0.531 | 0.33..0.68 | 53 | 0.264 / 0.256 | 0.270 | +0.563 | 0.271 / 0.280 |
| r_gross ~ move60_atr | all | +0.633 | 0.48..0.78 | 80 | 0.353 / 0.355 | 0.360 | +0.656 | 0.343 / 0.354 |
| r ~ move30_r | oos | +0.534 | 0.39..0.66 | 44 | 0.271 / 0.282 | 0.291 | +0.571 | 0.189 / 0.298 |
| r ~ move60_r | oos | +0.642 | 0.48..0.78 | 55 | 0.363 / 0.379 | 0.390 | +0.669 | 0.219 / 0.385 |
| r ~ move30_atr | oos | +0.521 | 0.35..0.66 | 44 | 0.260 / 0.250 | 0.266 | +0.557 | 0.272 / 0.280 |
| r ~ move60_atr | oos | +0.630 | 0.48..0.76 | 57 | 0.356 / 0.357 | 0.364 | +0.657 | 0.352 / 0.363 |

Sign: move60 > 0 on 46.4% of lots (move30: 45.0%); gross R > 0 on 50.1%, LR8 R > 0 on 49.3%; sign of move60 and of LR8 R agree on 76.8% of lots. Costs barely change the ranking (r vs r_gross rows are near-identical).

How the link depends on when the lot exited (pooled, description): the 60-minute move is nearly the whole story only for lots that exit near minute 60.

| holding time | lots | pooled Spearman(move60_r, LR8 R) | stop exits | target exits | avg gross R | avg LR8 R | move60 median (R) |
|---|---|---|---|---|---|---|---|
| <=5 min | 2,267 | +0.39 | 28% | 69% | -0.103 | -0.193 | +0.156 |
| 5-15 min | 4,531 | +0.66 | 41% | 56% | -0.150 | -0.210 | +0.016 |
| 15-30 min | 5,111 | +0.75 | 48% | 49% | -0.200 | -0.260 | -0.148 |
| 30-60 min | 8,413 | +0.88 | 43% | 37% | -0.202 | -0.250 | -0.124 |
| 60-120 min | 10,147 | +0.69 | 37% | 29% | -0.168 | -0.212 | -0.084 |
| >120 min | 17,327 | +0.42 | 21% | 15% | +0.058 | +0.020 | -0.032 |

### Conversion table: deciles of move60 (R units), all Live lots, pooled deciles

| decile | lots | move60 range (R) | move60 median | move60 mean | avg gross R | avg LR8 R | day t (LR8 R) | LR8 R w/o best day | best-day share | win % | stop | target | flatten | timestop | other | median hold (min) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4,783 | -97.74..-0.98 | -1.392 | -1.760 | -0.988 | -1.082 | -94.4 | -1.082 | n/a (total <= 0) | 5% | 95% | 5% | 0% | 0% | 0% | 24 |
| 2 | 4,781 | -0.98..-0.59 | -0.751 | -0.760 | -0.843 | -0.908 | -68.5 | -0.908 | n/a (total <= 0) | 10% | 78% | 7% | 12% | 2% | 0% | 60 |
| 3 | 4,782 | -0.59..-0.36 | -0.462 | -0.465 | -0.528 | -0.579 | -31.7 | -0.578 | n/a (total <= 0) | 22% | 48% | 14% | 34% | 3% | 1% | 111 |
| 4 | 4,782 | -0.36..-0.19 | -0.268 | -0.270 | -0.327 | -0.370 | -21.0 | -0.370 | n/a (total <= 0) | 31% | 34% | 18% | 44% | 4% | 1% | 134 |
| 5 | 4,784 | -0.19..-0.05 | -0.119 | -0.119 | -0.111 | -0.147 | -7.2 | -0.153 | n/a (total <= 0) | 44% | 21% | 24% | 47% | 6% | 2% | 130 |
| 6 | 4,780 | -0.05..+0.09 | +0.019 | +0.020 | +0.014 | -0.021 | -1.2 | -0.026 | n/a (total <= 0) | 55% | 16% | 29% | 47% | 6% | 2% | 123 |
| 7 | 4,782 | +0.09..+0.25 | +0.165 | +0.167 | +0.173 | +0.138 | +6.9 | +0.132 | 6% | 69% | 13% | 36% | 46% | 4% | 1% | 115 |
| 8 | 4,782 | +0.25..+0.46 | +0.346 | +0.348 | +0.330 | +0.296 | +12.8 | +0.288 | 6% | 78% | 11% | 48% | 38% | 3% | 1% | 93 |
| 9 | 4,782 | +0.46..+0.80 | +0.608 | +0.615 | +0.554 | +0.518 | +16.4 | +0.503 | 6% | 87% | 10% | 62% | 27% | 1% | 0% | 60 |
| 10 | 4,782 | +0.80..+136.65 | +1.180 | +1.472 | +0.818 | +0.768 | +24.7 | +0.756 | 6% | 92% | 10% | 75% | 15% | 0% | 0% | 29 |

Same table by deciles of move60 in ATR units (the primary target):

| decile | lots | move60 range (ATR) | move60 median (ATR) | move60 median (R) | avg gross R | avg LR8 R | day t | w/o best day | win % | stop | target | flatten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4,782 | -1.857..-0.252 | -0.344 | -1.334 | -0.949 | -1.027 | -76.4 | -1.027 | 6% | 90% | 6% | 3% |
| 2 | 4,782 | -0.252..-0.158 | -0.196 | -0.751 | -0.814 | -0.880 | -47.0 | -0.880 | 10% | 75% | 8% | 13% |
| 3 | 4,782 | -0.157..-0.097 | -0.124 | -0.470 | -0.534 | -0.586 | -30.7 | -0.586 | 22% | 49% | 14% | 33% |
| 4 | 4,782 | -0.097..-0.053 | -0.074 | -0.279 | -0.354 | -0.402 | -22.5 | -0.402 | 31% | 37% | 17% | 42% |
| 5 | 4,782 | -0.053..-0.014 | -0.033 | -0.123 | -0.141 | -0.184 | -9.2 | -0.189 | 43% | 25% | 23% | 46% |
| 6 | 4,783 | -0.014..+0.025 | +0.005 | +0.019 | +0.008 | -0.032 | -1.8 | -0.038 | 54% | 18% | 28% | 49% |
| 7 | 4,781 | +0.025..+0.067 | +0.045 | +0.171 | +0.170 | +0.132 | +6.2 | +0.124 | 66% | 15% | 34% | 46% |
| 8 | 4,782 | +0.067..+0.122 | +0.092 | +0.354 | +0.359 | +0.322 | +12.3 | +0.314 | 78% | 11% | 48% | 37% |
| 9 | 4,783 | +0.122..+0.209 | +0.159 | +0.609 | +0.578 | +0.543 | +11.0 | +0.528 | 88% | 9% | 62% | 27% |
| 10 | 4,781 | +0.209..+2.415 | +0.297 | +1.149 | +0.768 | +0.726 | +25.2 | +0.713 | 94% | 7% | 76% | 15% |

OOS-only deciles of move60_r give the same shape (decile 1: LR8 R -1.090; decile 10: +0.818, day t +22.6, w/o best day +0.805).

Reading: R is the move squeezed at both ends. In the bottom decile the stop turns a median -1.39R move into -1.08R
(95% stop exits); in the top decile a median +1.18R move books +0.77R (75% target exits). In deciles 3-9 realised R
sits 0.03-0.11R BELOW the move, which is costs plus stops that fire on lots whose 60-minute move was small.
The mapping is monotone in every decile; nothing about the move is "hidden", it is compressed.

### Where a good move fails to become R, by exit reason

**All lots ("other" = scaled exits and spy_exit)**

| exit reason | lots | share | move60 median (R) | avg gross R | avg LR8 R | LR8 cost | median hold (min) | exited before min 60 | sum LR8 R | sum (move60 clipped +/-3 - LR8 R) |
|---|---|---|---|---|---|---|---|---|---|---|
| stop | 16,036 | 33.5% | -0.614 | -0.997 | -1.083 | 0.086 | 55 | 53% | -17,363 | +6,864 |
| target | 15,110 | 31.6% | +0.363 | +0.620 | +0.590 | 0.030 | 37 | 64% | +8,910 | -2,299 |
| flatten | 14,810 | 31.0% | +0.000 | +0.162 | +0.133 | 0.029 | 196 | 4% | +1,965 | -1,280 |
| timestop | 1,446 | 3.0% | -0.052 | -0.079 | -0.093 | 0.014 | 46 | 83% | -134 | +42 |
| other | 418 | 0.9% | -0.015 | -0.012 | -0.032 | 0.020 | 24 | 76% | -13 | +15 |

**Top decile of move60_r (move >= +0.80R; 4,782 lots)**

| exit reason | lots | share | move60 median (R) | avg gross R | avg LR8 R | LR8 cost | median hold (min) | exited before min 60 | sum LR8 R | sum (move60 clipped +/-3 - LR8 R) |
|---|---|---|---|---|---|---|---|---|---|---|
| target | 3,580 | 74.9% | +1.196 | +0.826 | +0.790 | 0.036 | 22 | 93% | +2,829 | +2,096 |
| flatten | 705 | 14.7% | +1.062 | +1.530 | +1.490 | 0.040 | 279 | 3% | +1,050 | -189 |
| stop | 467 | 9.8% | +1.240 | -0.298 | -0.478 | 0.181 | 53 | 51% | -223 | +930 |
| timestop | 16 | 0.3% | +0.978 | +0.665 | +0.639 | 0.025 | 46 | 81% | +10 | +8 |
| other | 14 | 0.3% | +1.339 | +0.374 | +0.322 | 0.052 | 10 | 100% | +5 | +18 |

**All lots with move60 > 0 (22,181 lots, 46.4%)**

| exit reason | lots | share | move60 median (R) | avg gross R | avg LR8 R | LR8 cost | median hold (min) | exited before min 60 | sum LR8 R | sum (move60 clipped +/-3 - LR8 R) |
|---|---|---|---|---|---|---|---|---|---|---|
| target | 11,443 | 51.6% | +0.541 | +0.663 | +0.632 | 0.031 | 34 | 70% | +7,234 | +654 |
| flatten | 7,421 | 33.5% | +0.257 | +0.438 | +0.407 | 0.031 | 210 | 4% | +3,020 | -327 |
| stop | 2,516 | 11.3% | +0.316 | -0.732 | -0.835 | 0.103 | 120 | 30% | -2,100 | +3,400 |
| timestop | 602 | 2.7% | +0.161 | +0.142 | +0.130 | 0.013 | 46 | 85% | +78 | +56 |
| other | 199 | 0.9% | +0.135 | +0.098 | +0.080 | 0.017 | 20 | 84% | +16 | +41 |

**All lots with move60 <= 0 (25,639 lots, 53.6%)**

| exit reason | lots | share | move60 median (R) | avg gross R | avg LR8 R | LR8 cost | median hold (min) | exited before min 60 | sum LR8 R | sum (move60 clipped +/-3 - LR8 R) |
|---|---|---|---|---|---|---|---|---|---|---|
| stop | 13,520 | 52.7% | -0.735 | -1.046 | -1.129 | 0.082 | 50 | 58% | -15,263 | +3,465 |
| flatten | 7,389 | 28.8% | -0.234 | -0.115 | -0.143 | 0.027 | 185 | 4% | -1,055 | -953 |
| target | 3,667 | 14.3% | -0.226 | +0.487 | +0.457 | 0.030 | 76 | 46% | +1,676 | -2,953 |
| timestop | 844 | 3.3% | -0.196 | -0.237 | -0.251 | 0.014 | 46 | 82% | -212 | -14 |
| other | 219 | 0.9% | -0.142 | -0.111 | -0.133 | 0.022 | 30 | 68% | -29 | -26 |

Top decile, the gap between the 60-minute move (clipped at +/-3R) and realised LR8 R is 0.60R per lot (2,863R over 4,782 lots):
- **Target capped: +0.44R per lot (73% of the gap).** 75% of these lots exit at the target (median target 0.50R over all target exits), 93% of them before minute 60, median hold 22 min: move median +1.20R, booked +0.79R.
- **Stopped although the 60-minute move was large: +0.19R per lot (32%).** 467 lots (9.8%), avg LR8 R -0.48 against a median move of +1.24R; half stopped before minute 60 (wiggle), half after it (the move was given back later).
- **Flatten at the close: -0.04R per lot** (these lots got MORE than the 60-minute move: avg LR8 R +1.49, held a median 279 min).
- **Costs: 0.051R per lot** (inside the figures above; the stop exits carry 0.18R each).
- Time stops and other exits: negligible (30 lots).

Both directions of the "wiggle", all lots (observed, not a what-if):
- Stopped BEFORE minute 60 while the 60-minute move ended positive ("stopped out before the move"): 754 lots (1.6% of all), LR8 R sum -804R, median move +0.50R.
- Stopped AFTER minute 60 on a lot whose 60-minute move was positive (move given back later): 1,762 lots (3.7%), -1,296R.
- The mirror image: target hit BEFORE minute 60 while the 60-minute move ended negative: 1,673 lots (3.5%), +611R; target hit after minute 60 on a negative-move60 lot: 1,994 lots, +1,064R.
- Target before minute 60 with the move ending above the booked R (capped): 5,320 lots (11.1%); stop before minute 60 with the move ending below the booked R (the stop saved R): 4,050 lots (8.5%).
- Of all 16,036 stop exits, 15.7% had a positive 60-minute move, 5.5% a move above +0.5R, 2.1% above +1R. Of all 15,110 target exits, 24% had a negative 60-minute move and 35% a move above the booked gross R.
- Lots with a positive move60 (46.4%): avg LR8 R +0.372; 22% of them still lose, 11% are stopped. Lots with a non-positive move60: avg LR8 R -0.581; 24% still win, 14% hit the target.
- Flatten exits (31% of lots, median hold 196 min) are a coin at minute 60 (move60 median +0.00R, 50% positive) and book +0.133R: their R is made after the label window.

So the geometry does not run one way. It caps the right tail (targets) and the left tail (stops), and "stopped, then
right" lots are outnumbered by "target, then wrong" lots. Net effect on the average, pooled: see section 2 (about
-0.02R per lot), small next to direction and costs.

## 2. The unconditional size of things (Live)

**All 57 sessions, 47,822 lots** (move labels missing on 2 lots)

| quantity | lots | mean per lot | median | day t | w/o best day | w/o top 2 days | best-day share | sessions > 0 |
|---|---|---|---|---|---|---|---|---|
| move 30 min (ATR) | 47,820 | -0.0152 | -0.0136 | -5.19 | -0.0162 | -0.0169 | n/a (total <= 0) | 19% |
| move 60 min (ATR) | 47,820 | -0.0181 | -0.0140 | -3.64 | -0.0200 | -0.0214 | n/a (total <= 0) | 30% |
| move 30 min (R units, no costs) | 47,820 | -0.0664 | -0.0495 | -4.36 | -0.0708 | -0.0741 | n/a (total <= 0) | 19% |
| move 60 min (R units, no costs) | 47,820 | -0.0753 | -0.0498 | -3.15 | -0.0826 | -0.0870 | n/a (total <= 0) | 32% |
| SPY-adjusted move 30 min (ATR) | 47,820 | -0.0134 | -0.0125 | -5.92 | -0.0146 | -0.0153 | n/a (total <= 0) | 11% |
| SPY-adjusted move 60 min (ATR) | 47,820 | -0.0167 | -0.0141 | -4.84 | -0.0180 | -0.0192 | n/a (total <= 0) | 19% |
| realised gross R (journal exit, no costs) | 47,822 | -0.0909 | +0.0049 | -5.11 | -0.0957 | -0.0992 | n/a (total <= 0) | 23% |
| realised R after LR8 costs | 47,822 | -0.1388 | -0.0169 | -7.83 | -0.1443 | -0.1478 | n/a (total <= 0) | 16% |
| LR8 cost per lot (gross R - LR8 R) | 47,822 | +0.0479 | +0.0307 | +25.58 | +0.0487 | +0.0481 | 4% | 100% |

**OOS 36 sessions (2026-11-04..12-24)** - this is PREREG section 7's descriptive line

| quantity | lots | mean per lot | median | day t | w/o best day | w/o top 2 days | best-day share | sessions > 0 |
|---|---|---|---|---|---|---|---|---|
| move 30 min (ATR) | 34,811 | -0.0147 | -0.0137 | -3.87 | -0.0161 | -0.0171 | n/a (total <= 0) | 22% |
| move 60 min (ATR) | 34,811 | -0.0193 | -0.0138 | -2.67 | -0.0220 | -0.0240 | n/a (total <= 0) | 33% |
| move 30 min (R units, no costs) | 34,811 | -0.0627 | -0.0491 | -3.53 | -0.0688 | -0.0726 | n/a (total <= 0) | 22% |
| move 60 min (R units, no costs) | 34,811 | -0.0794 | -0.0475 | -2.43 | -0.0898 | -0.0962 | n/a (total <= 0) | 33% |
| SPY-adjusted move 30 min (ATR) | 34,811 | -0.0117 | -0.0119 | -4.58 | -0.0133 | -0.0143 | n/a (total <= 0) | 11% |
| SPY-adjusted move 60 min (ATR) | 34,811 | -0.0152 | -0.0126 | -3.13 | -0.0169 | -0.0186 | n/a (total <= 0) | 22% |
| realised gross R (journal exit, no costs) | 34,811 | -0.0853 | -0.0167 | -2.95 | -0.0919 | -0.0966 | n/a (total <= 0) | 31% |
| realised R after LR8 costs | 34,811 | -0.1278 | -0.0419 | -4.77 | -0.1350 | -0.1397 | n/a (total <= 0) | 22% |
| LR8 cost per lot (gross R - LR8 R) | 34,811 | +0.0425 | +0.0281 | +23.77 | +0.0431 | +0.0420 | 7% | 100% |

Decomposition of the average LR8 R per lot, all lots (observed means; the +/-3R clipped move in brackets):

| step | R per lot | share of the loss |
|---|---|---|
| mean signed 60-minute move, R units, no costs | -0.075 (-0.069) | 54% (50%) |
| geometry: gross R minus the move (own stop / target / exit timing, incl. everything after minute 60) | -0.016 (-0.022) | 11% (16%) |
| realised gross R | -0.091 | |
| LR8 costs | -0.048 | 35% |
| realised LR8 R | -0.139 | 100% |

In other units: the mean signed move is -7.1 bps at 30 min (day t -3.79) and -9.5 bps at 60 min (day t -2.91, w/o best day -10.5); the LR8 cost is 5.0 bps = 0.0114 ATR = 0.048R per lot. The median stop is 0.26 ATR, so 1R is about a quarter of an ATR.

**Answer: no.** Before any stop, target or cost, the stock has on average moved AGAINST the lot's side 30 and 60 minutes
after the fill: 1.6x the LR8 cost at 60 minutes. The mean is negative in 81% of sessions at 30 min and 70% at 60 min; it is not one bad day
(no single session carries it; every total is negative, so best-day share does not apply).
Caveat that matters for reading this: P_ref is the paper entry FILL (PREREG section 4), so entry slippage / the
half-spread is inside the move. Part of the -0.018 ATR is the cost of getting in, not a wrong direction call; it cannot
be separated here without the quote at entry. For scale, the whole LR8 round-trip cost is 0.011 ATR, so slippage alone
is unlikely to account for all of a -0.018 ATR move. What the data cannot show is a positive pre-cost drift in the
entries' favour: there is none at either horizon.

### By side

| side | window | lots | move30 ATR (day t) | move60 ATR | day t | w/o best day | w/o top 2 | sessions > 0 | move60 R (median) | SPY-adj move60 ATR (day t) | gross R | LR8 R (day t; w/o best day) | cost R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| long | all | 25,544 | -0.0121 (-1.92) | -0.0120 | -1.16 | -0.0151 | -0.0180 | 46% | -0.057 (-0.037) | -0.0075 (-1.01) | -0.094 | -0.143 (-4.22; -0.158) | 0.049 |
| short | all | 22,276 | -0.0187 (-3.88) | -0.0251 | -2.85 | -0.0289 | -0.0321 | 39% | -0.096 (-0.066) | -0.0273 (-4.83) | -0.087 | -0.134 (-3.30; -0.160) | 0.047 |
| long | OOS | 18,071 | -0.0123 (-2.51) | -0.0142 | -1.59 | -0.0187 | -0.0231 | 47% | -0.057 (-0.032) | -0.0037 (-0.45) | -0.083 | -0.126 (-2.67; -0.147) | 0.043 |
| short | OOS | 16,740 | -0.0173 (-2.47) | -0.0248 | -1.63 | -0.0300 | -0.0343 | 42% | -0.104 (-0.066) | -0.0276 (-2.85) | -0.088 | -0.130 (-2.04; -0.164) | 0.042 |

Best-day share is not applicable in any row (every total is negative). Shorts are the weaker side on the move (day t -2.85 raw, -4.83 SPY-adjusted, all sessions); longs are negative but inside noise at 60 minutes (day t -1.16; -1.01 SPY-adjusted).

### Rule-change split and sensitivities (all description)

| cut | lots | sessions | move30 ATR (day t) | move60 ATR (day t; w/o best day) | move60 R mean / median | SPY-adj move60 ATR (day t) | gross R | LR8 R (day t; w/o best day) | cost R |
|---|---|---|---|---|---|---|---|---|---|
| all lots | 47,820 | 57 | -0.0152 (-5.19) | -0.0181 (-3.64; -0.0200) | -0.075 / -0.050 | -0.0167 (-4.84) | -0.091 | -0.139 (-7.83; -0.144) | 0.048 |
| before ARENA (to 2026-12-01) | 36,898 | 40 | -0.0175 (-4.63) | -0.0229 (-3.90; -0.0256) | -0.096 / -0.067 | -0.0204 (-4.91) | -0.114 | -0.164 (-9.29; -0.172) | 0.050 |
| ARENA (from 2026-12-02) | 10,922 | 17 | -0.0073 (-2.73) | -0.0020 (-0.26; -0.0050) | -0.007 / +0.001 | -0.0044 (-1.27) | -0.013 | -0.054 (-1.76; -0.065) | 0.041 |
| Graveyard journal dropped | 31,829 | 57 | -0.0186 (-4.73) | -0.0219 (-3.10; -0.0235) | -0.091 / -0.060 | -0.0182 (-3.60) | -0.095 | -0.141 (-6.18; -0.145) | 0.045 |
| split_fix = 1 lots dropped (195) | 47,625 | 57 | -0.0152 (-5.27) | -0.0181 (-3.67; -0.0200) | -0.075 / -0.050 | -0.0167 (-4.87) | -0.091 | -0.139 (-7.85; -0.144) | 0.048 |
| trunc_60 = 1 lots dropped (578) | 47,242 | 57 | -0.0152 (-5.19) | -0.0182 (-3.65; -0.0201) | -0.076 / -0.050 | -0.0168 (-4.80) | -0.091 | -0.139 (-7.81; -0.144) | 0.048 |
| first lot per symbol-day-side only | 28,013 | 57 | -0.0132 (-5.18) | -0.0152 (-4.19; -0.0163) | -0.066 / -0.043 | -0.0143 (-4.90) | -0.083 | -0.133 (-9.08; -0.136) | 0.050 |

Under ARENA (17 sessions, 10,922 lots) the 60-minute move is flat (-0.002 ATR, day t -0.26; median +0.0002) and the
average LR8 R of -0.054 is essentially the LR8 cost (0.041R) plus a small geometry drag; the 30-minute move is still
negative (day t -2.73). Before ARENA the move was clearly negative (-0.023 ATR, day t -3.90). This is a different lot mix
(latch, halt, cost filter, lineup changes), 17 sessions, one market stretch: a description, not evidence that a rule
fixed direction. The split repair and the truncated lots change nothing. Dropping the Graveyard does not improve the
move (-0.022 ATR, day t -3.10): the negative drift is not a Graveyard artefact.

### Top 10 families by lot count (listed alphabetically, never ranked; all have >= 15 active days and >= 30 lots; no per-setup or per-family verdict)

| family | setups | lots | active days | long share | move30 ATR | move60 ATR | day t | w/o best day | w/o top 2 | best-day share | SPY-adj move60 ATR (day t) | move60 R mean / median | LR8 R | LR8 R day t | LR8 R w/o best day | cost R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CWT12 | 3 | 1,287 | 39 | 100% | +0.0017 | -0.0004 | +0.48 | -0.0050 | -0.0100 | n/a (total <= 0) | -0.0114 (+0.16) | +0.002 / -0.037 | -0.173 | -1.43 | -0.203 | 0.068 |
| CWT13 | 4 | 775 | 47 | 64% | -0.0270 | -0.0439 | -1.35 | -0.0535 | -0.0570 | n/a (total <= 0) | +0.0037 (-0.16) | -0.156 / -0.170 | -0.227 | -2.53 | -0.243 | 0.061 |
| CWT14 | 15 | 11,619 | 53 | 83% | -0.0157 | -0.0110 | -1.22 | -0.0148 | -0.0178 | n/a (total <= 0) | -0.0115 (-0.52) | -0.051 / -0.033 | -0.147 | -4.26 | -0.160 | 0.054 |
| GEN | 150 | 14,725 | 48 | 68% | -0.0089 | -0.0094 | -1.21 | -0.0119 | -0.0132 | n/a (total <= 0) | -0.0132 (-1.68) | -0.054 / -0.011 | -0.087 | -3.00 | -0.103 | 0.048 |
| L3 | 10 | 2,901 | 53 | 0% | -0.0494 | -0.0856 | -0.87 | -0.0933 | -0.0974 | n/a (total <= 0) | -0.0520 (-1.28) | -0.338 / -0.299 | -0.365 | -2.71 | -0.403 | 0.036 |
| NM | 15 | 920 | 45 | 46% | -0.0117 | -0.0062 | -0.20 | -0.0136 | -0.0177 | n/a (total <= 0) | +0.0031 (-0.05) | -0.018 / -0.030 | -0.044 | -0.93 | -0.090 | 0.027 |
| RW3 | 4 | 687 | 53 | 0% | -0.0050 | +0.0131 | +0.73 | +0.0061 | -0.0009 | 55% | +0.0031 (+0.46) | +0.063 / +0.007 | -0.044 | -0.76 | -0.081 | 0.045 |
| RW7 | 3 | 1,722 | 52 | 0% | -0.0137 | -0.0123 | -2.12 | -0.0169 | -0.0214 | n/a (total <= 0) | -0.0227 (-1.73) | -0.041 / -0.037 | -0.060 | -1.93 | -0.094 | 0.038 |
| ULT | 10 | 1,315 | 24 | 72% | -0.0059 | -0.0140 | -1.05 | -0.0240 | -0.0287 | n/a (total <= 0) | -0.0117 (-1.25) | -0.024 / -0.028 | -0.064 | -3.82 | -0.078 | 0.012 |
| heat_fade_short | 2 | 1,441 | 37 | 0% | -0.0183 | -0.0351 | -2.02 | -0.0444 | -0.0501 | n/a (total <= 0) | -0.0319 (-3.00) | +0.019 / -0.107 | -0.225 | -3.35 | -0.260 | 0.050 |

Reading (description only): none of the ten families shows a mean signed 60-minute move above zero that survives
dropping its two best days; nine of ten are negative per lot and the one positive (RW3, +0.013 ATR, day t +0.73, best
day 55% of the total) is within noise and turns negative w/o its top 2 days. Day t is the t of per-session means, so it
can differ in sign from the per-lot mean when a few busy sessions dominate (CWT12; heat_fade_short in R units, where
tiny-stop lots drive the mean: median -0.107R). Several families have a POSITIVE median LR8 R with a negative mean
(CWT12 +0.16, CWT14 +0.17, NM +0.19): more than half the lots win small at the target while the stops are about twice
as large, which is the geometry of section 1 seen from the family side.

## 3. The ceiling: a perfect forecast of the move (oracle, Live)

Within each session (>= 20 lots), top = lots at or above the session's 0.9 quantile of the TRUE label, rest = below (train.py's decile_gap with the label as the score). Y = realised LR8 R. This uses the future; it is an upper bound for reading the model's bridge, not a result.

| oracle ranks by | window | sessions | top-decile lots | top-decile avg LR8 R | day t | w/o best day | w/o top 2 days | best-day share | rest avg R | gap top - rest | gap day t | gap w/o best session | stop / target share in top |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **move60_atr (primary)** | oos | 36 | 3,507 | +0.760 | +19.3 | +0.748 | +0.734 | 9% | -0.202 | +0.949 | +22.0 | +0.933 | 9% / 62% |
| move60_r | oos | 36 | 3,504 | +0.790 | +19.5 | +0.779 | +0.763 | 9% | -0.206 | +0.992 | +24.1 | +0.978 | 11% / 61% |
| move30_atr | oos | 36 | 3,503 | +0.685 | +18.3 | +0.683 | +0.668 | 8% | -0.192 | +0.853 | +20.8 | +0.841 | 10% / 59% |
| move30_r | oos | 36 | 3,506 | +0.716 | +18.3 | +0.713 | +0.696 | 8% | -0.195 | +0.886 | +22.3 | +0.873 | 12% / 57% |
| move60_atr_adj (SPY-adjusted) | oos | 36 | 3,501 | +0.524 | +14.3 | +0.522 | +0.511 | 8% | -0.178 | +0.720 | +19.7 | +0.708 | 15% / 56% |
| realised LR8 R itself (absolute ceiling) | oos | 36 | 3,502 | +1.405 | +26.5 | +1.401 | +1.381 | 8% | -0.275 | +1.684 | +29.7 | +1.672 | 3% / 49% |
| move60_atr, top HALF instead of top decile | oos | 36 | 17,415 | +0.329 | +11.8 | +0.318 | +0.313 | 7% | -0.550 | +0.888 | +26.6 | +0.872 | 13% / 40% |
| move60_atr, BOTTOM decile | oos | 36 | 3,502 | -0.986 | -46.5 | -0.987 | -0.989 | n/a | -0.008 | -0.971 | -35.6 | -0.981 | 83% / 4% |
| **move60_atr (primary)** | all | 56 | 4,816 | +0.716 | +22.6 | +0.705 | +0.694 | 7% | -0.221 | +0.932 | +26.3 | +0.922 | 7% / 72% |
| move60_r | all | 56 | 4,811 | +0.753 | +23.4 | +0.744 | +0.731 | 7% | -0.225 | +0.980 | +28.4 | +0.971 | 9% / 70% |
| move30_atr | all | 56 | 4,812 | +0.663 | +22.4 | +0.660 | +0.648 | 6% | -0.212 | +0.852 | +25.8 | +0.845 | 8% / 69% |
| move30_r | all | 56 | 4,815 | +0.685 | +22.2 | +0.681 | +0.668 | 6% | -0.216 | +0.883 | +27.3 | +0.875 | 11% / 67% |
| move60_atr_adj (SPY-adjusted) | all | 56 | 4,809 | +0.537 | +20.1 | +0.536 | +0.528 | 6% | -0.204 | +0.765 | +25.5 | +0.758 | 11% / 67% |
| realised LR8 R itself (absolute ceiling) | all | 56 | 4,811 | +1.353 | +35.5 | +1.347 | +1.331 | 6% | -0.292 | +1.638 | +40.6 | +1.629 | 2% / 63% |
| move60_atr, top HALF instead of top decile | all | 56 | 23,918 | +0.326 | +16.7 | +0.318 | +0.314 | 5% | -0.588 | +0.923 | +36.2 | +0.914 | 12% / 49% |
| move60_atr, BOTTOM decile | all | 56 | 4,814 | -0.995 | -58.0 | -0.995 | -0.995 | n/a | -0.029 | -0.964 | -47.6 | -0.963 | 85% / 6% |

- A perfect move60 forecast (ATR), OOS: top decile books **+0.76R per lot after LR8 costs** (+0.80R gross), positive in all 36 sessions, against -0.20R for the rest and -0.128R for all OOS lots. Even with the direction known perfectly, 9% of those lots are stopped out.
- The absolute ceiling (ranking by realised R itself) is +1.40R, so a perfect 60-minute move forecast reaches about 54% of it: the rest is exits later than minute 60 and geometry.
- The median top-decile move is only 0.27 ATR (1.06R when ranked in R units): the "big" movers after entry are about one stop distance in an hour.
- The oracle also marks the other side: the bottom decile by move60 books -0.99R (83% stops), the top half +0.33R.

**Reading aid for the model result (post-hoc, not pre-registered, decides nothing).** A synthetic score with a chosen rank correlation to the true move60_atr within session (Gaussian copula on the within-session rank, 20 seeds, OOS lots, observed LR8 R, no exits simulated) gives this top-decile avg LR8 R:

| per-session Spearman of the score vs move60_atr | top-decile avg LR8 R (20-seed mean; min..max) | gap top - rest |
|---|---|---|
| +0.02 | -0.108 (-0.137..-0.081) | +0.024 |
| +0.05 | -0.080 (-0.112..-0.057) | +0.054 |
| +0.10 | -0.034 (-0.065..-0.005) | +0.104 |
| +0.19 | +0.062 (+0.038..+0.086) | +0.208 |
| +0.29 | +0.158 (+0.136..+0.177) | +0.311 |
| +0.48 | +0.348 (+0.314..+0.371) | +0.513 |
| +1.00 | +0.760 (+0.760..+0.760) | +0.949 |

Roughly linear: each +0.10 of rank correlation with the move is worth about +0.10R of top-decile-vs-rest gap, and
the top decile only turns positive after LR8 costs somewhere between +0.10 and +0.20 (about +0.14), because it starts
from the pool's -0.13R. The bridge bar's "gap >= +0.10R" corresponds to a move-rank correlation near +0.10 IF the
score's errors are unrelated to geometry (a real score can do better or worse than this noise model). For comparison,
v0's score had +0.015 against R.

## 4. SPY-adjusted mean signed move (Live)

`move*_atr_adj` = side x [(stock return over the window) - (SPY return over the same window)] x P_ref / ATR$ (beta 1, PREREG section 4).

| cut | lots | move30 raw ATR (day t) | move30 SPY-adj ATR | day t | w/o best day | move60 raw ATR (day t) | move60 SPY-adj ATR | day t | w/o best day | w/o top 2 | sessions > 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all lots | 47,820 | -0.0152 (-5.19) | -0.0134 | -5.92 | -0.0146 | -0.0181 (-3.64) | -0.0167 | -4.84 | -0.0180 | -0.0192 | 19% |
| OOS | 34,811 | -0.0147 (-3.87) | -0.0117 | -4.58 | -0.0133 | -0.0193 (-2.67) | -0.0152 | -3.13 | -0.0169 | -0.0186 | 22% |
| long | 25,544 | -0.0121 (-1.92) | -0.0086 | -1.98 | -0.0099 | -0.0120 (-1.16) | -0.0075 | -1.01 | -0.0098 | -0.0115 | 40% |
| short | 22,276 | -0.0187 (-3.88) | -0.0190 | -5.77 | -0.0201 | -0.0251 (-2.85) | -0.0273 | -4.83 | -0.0291 | -0.0301 | 23% |
| long, OOS | 18,071 | -0.0123 (-2.51) | -0.0053 | -1.50 | -0.0070 | -0.0142 (-1.59) | -0.0037 | -0.45 | -0.0067 | -0.0091 | 42% |
| short, OOS | 16,740 | -0.0173 (-2.47) | -0.0187 | -4.16 | -0.0202 | -0.0248 (-1.63) | -0.0276 | -2.85 | -0.0301 | -0.0314 | 28% |
| before ARENA | 36,898 | -0.0175 (-4.63) | -0.0146 | -4.90 | -0.0162 | -0.0229 (-3.90) | -0.0204 | -4.91 | -0.0222 | -0.0240 | 12% |
| ARENA | 10,922 | -0.0073 (-2.73) | -0.0094 | -4.33 | -0.0106 | -0.0020 (-0.26) | -0.0044 | -1.27 | -0.0063 | -0.0086 | 35% |
| Graveyard dropped | 31,829 | -0.0186 (-4.73) | -0.0149 | -4.62 | -0.0160 | -0.0219 (-3.10) | -0.0182 | -3.60 | -0.0197 | -0.0209 | 28% |
| first lot per symbol-day-side | 28,013 | -0.0132 (-5.18) | -0.0122 | -5.63 | -0.0133 | -0.0152 (-4.19) | -0.0143 | -4.90 | -0.0155 | -0.0163 | 19% |

Best-day share is not applicable in any row (every total is negative).
- The book was close to balanced in lot count (53% long) and SPY's average 60-minute return after an entry was -1.0 bps; side x SPY averaged -1.0 bps at 60 min (-0.7 at 30). The market explains about 1 bp of the -9.5 bps mean move.
- Removing SPY leaves the mean almost unchanged (-0.0181 -> -0.0167 ATR at 60 min) and makes it MORE consistent across sessions (day t -3.64 -> -4.84; positive in 19% of sessions instead of 30%), because the market's day-to-day swing was noise around a stock-level drift against the entries.
- By side: longs lose about a third of their negative move to SPY (-0.0120 -> -0.0075 ATR, day t -1.01: longs were on average entered into a slightly falling tape); shorts do not change (-0.0251 -> -0.0273, day t -4.83).
- The oracle ranked by the SPY-adjusted move still books +0.52R in the top decile OOS (vs +0.76R for the raw move): about 70% of the ceiling is stock-level.

## What this means for reading KM-01 (no verdict here)
- **The bridge exists in the labels.** R is a monotone, compressed function of the 60-minute move (Spearman +0.64, a third of the variance). If M2 ranks the move at all, section 3's table says how much R that should buy; if P1 passes and the bridge fails, the place to look is the 10% of top-decile lots that are stopped and the 75% that are capped, not costs.
- **The target is not degenerate.** The mean signed move is small and negative (-0.018 ATR against a per-lot sd near 0.2), so a model cannot pass by predicting a constant or a side; any lift has to come from ranking lots.
- **Hopeful part:** the spread between lots is large next to costs (top oracle decile +0.76R, bottom -0.99R, cost 0.04R), under ARENA the average move is already flat, and the conversion from move to R is orderly. The raw material for a ranking signal is there if the features carry any.
- **Sober part:** averaged over 47,822 Live lots the entries have no positive drift at 30 or 60 minutes, before stop, target and LR8 costs, with or without SPY, on either side and in none of the ten largest families.

## Limits
- Paper fills; the move is measured from the paper entry fill, so entry slippage is inside it. 5-minute closes: the effective horizon is a median 58.7 min (28.7 for move30).
- Lots are a selected sample (only moments a setup fired) and overlap heavily within a session (28,013 distinct symbol-day-side entries); session clustering is the headline everywhere, and the first-lot-per-symbol-day-side row gives the same picture.
- One market stretch, 57 sessions; the ARENA split has 17 sessions. Lot mix changes with latch / halt / burst brake / lineup.
- Graveyard lots are a third of the sample (15,991); they are data here, not a verdict (dropping them changes nothing).
- Pooled deciles in R units: the extreme deciles' MEAN move is driven by tiny-stop lots (43 lots with a stop under 0.1% of price); medians and the ATR-unit table are the safer read.
- Exit-reason breakdowns condition on the outcome; they describe where R and the move part ways, they do not say what a different stop or target would have earned. No exit, stop, target or filter change is proposed; any step that way would need the owner first (rule 26 STOP2; giveback_1119).

