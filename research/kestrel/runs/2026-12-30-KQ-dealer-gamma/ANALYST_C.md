Educational only — not financial advice

# KQ-05 dealer gamma — analyst C: range forecast and pinning (Block C)

Run 2026-12-30-KQ. Block C exactly as frozen in `PREREG.md` (sha256 checked against `PREREG.sha256` before the
run). Every number below is a **measurement** on SPY 1-minute bars (SIP, raw prices). Block C has no trade version,
so there are no trades and no costs here. This block measures; it proposes no live switch, gate or day-type rule
(rule 26: those are ask-first items).

## Numbers first

| item | DEV | HOLDOUT (scored once) |
|---|---|---|
| Sessions / walk-forward forecasts | 352 / 232 | 247 / 247 |
| **C1 primary: lift of the range forecast from adding NGR** | **+2.72%** | **+2.42%** |
| C1 Clark-West t (bar: 2.39 pass, 1.96 promising) | +2.41 | **+1.89** (one-sided p 0.029) |
| C1 lift, bootstrap 95% interval | −0.43% .. +5.80% | −1.54% .. +6.36% |
| C1 lift w/o best day / w/o top 2 days | +2.30% / +1.89% | +1.45% / +1.01% |
| C1 best-day share of the lift | 15% | 40% (2026-11-20) |
| NGR coefficient, one fit on the block (log range per 1 sd of NGR) | −0.107 (t −2.05) | −0.144 (t −2.69) |
| Pinning C6: share of closes nearer the big-OI strike than its mirror | 51.7% (z +0.61) | 50.4% (z +0.13) |
| Pinning C7: high minus low gross-gamma days | −2.9 pts (z −0.38) | +13.3 pts (z +1.70, p 0.089) |

**Block C verdict by the prereg bars: FAIL on its own numbers** — narrowly. The HOLDOUT Clark-West t is 1.89; PASS
needs 2.39 and PROMISING route (i) needs 1.96. PROMISING route (ii) (a gamma secondary surviving
Benjamini-Hochberg across the 18-test family) cannot be settled inside this block: see "Verdict" below.

In plain words: on days when calls outweigh puts in the same-day-expiry open interest at the 09:50 price (high
NGR), the rest of the day's range came out smaller — about 10% smaller per 1 standard deviation of NGR on DEV and
about 13% on the HOLDOUT, after allowing for the first-20-minute range, trailing volatility and the morning move.
The sign matches the dealer-gamma story and it held in both blocks, but it improves a range forecast by only about
2.5% and that falls just short of the bar set in advance. Pinning to the largest-OI strike: nothing.

## Configurations run: 8 (prereg numbers 24-31), none outside the prereg

| # | id | kind | what | DEV run | HOLDOUT run |
|---|---|---|---|---|---|
| 24 | C1 | PRIMARY | log range 09:50 -> 15:59, expanding refit, NGR | yes | yes |
| 25 | C2 | secondary | log absolute 09:50 -> close move (+1 bp), NGR | yes | yes |
| 26 | C3 | secondary | log range, calendar dummies in baseline, gross-gamma percentile | yes | yes |
| 27 | C4 | secondary | log range, calendar dummies in baseline, NGR | yes | yes |
| 28 | C5 | secondary | log range, ALT1 (NGR at the prior close) | yes | yes |
| 29 | C6 | reference | close nearer K* than the mirror, all days | yes | yes |
| 30 | C7 | secondary | same, high vs low gross-gamma days | yes | yes |
| 31 | C8 | reference | C1 with a frozen DEV fit | not scoreable on DEV | yes |

Script runs: DEV twice (the second after a cosmetic change to a date stamp and one header line; the numbers were
checked identical), HOLDOUT once (`results/C_holdout_runlog.txt`). No cut point, model or list changed after the
HOLDOUT run.

## Test 1 — forecast lift (C1-C5, C8), DEV vs HOLDOUT

Target: log of (highest high − lowest low over 09:50..15:59) / the 09:50 open. Baseline: constant, log 09:30-09:50
range, log trailing vol, morning move g_s, |g_s|. Both models refitted before every session on all earlier valid
sessions, first forecast after 120 sessions. Lift = 1 − SSE(with signal) / SSE(baseline); above zero = the signal
helped. The day-clustered t is the Clark-West t with Newey-West lag 5 (one-sided test).

| # | id | block | n | lift | Clark-West t | one-sided p | bootstrap 95% CI | lift w/o best day | best-day share | lift w/o top 2 days |
|---|---|---|---|---|---|---|---|---|---|---|
| 24 | C1 PRIMARY | DEV | 232 | +2.72% | +2.41 | 0.008 | −0.43% .. +5.80% | +2.30% | 15% | +1.89% |
| 24 | C1 PRIMARY | HOLDOUT | 247 | +2.42% | +1.89 | 0.029 | −1.54% .. +6.36% | +1.45% | 40% | +1.01% |
| 25 | C2 abs move | DEV | 232 | +1.00% | +1.68 | 0.047 | −0.85% .. +2.69% | +0.62% | 37% | +0.44% |
| 25 | C2 abs move | HOLDOUT | 247 | +0.31% | +0.91 | 0.182 | −2.25% .. +2.92% | −0.10% | 134% | −0.48% |
| 26 | C3 gross gamma | DEV | 152 | +4.45% | +2.89 | 0.002 | −0.92% .. +9.24% | +3.71% | 17% | +3.11% |
| 26 | C3 gross gamma | HOLDOUT | 247 | −1.11% | +0.91 | 0.181 | −5.58% .. +3.14% | −0.58% | 48% | −0.10% |
| 27 | C4 NGR + calendar | DEV | 232 | +3.02% | +2.53 | 0.006 | −0.19% .. +6.17% | +2.48% | 18% | +2.05% |
| 27 | C4 NGR + calendar | HOLDOUT | 247 | +2.46% | +1.93 | 0.027 | −1.62% .. +6.42% | +1.43% | 42% | +0.99% |
| 28 | C5 ALT1 | DEV | 232 | +1.56% | +1.71 | 0.044 | −1.50% .. +4.54% | +1.03% | 34% | +0.68% |
| 28 | C5 ALT1 | HOLDOUT | 247 | +2.38% | +1.85 | 0.032 | −0.92% .. +5.62% | +1.52% | 36% | +1.14% |
| 31 | C8 frozen fit (reference) | HOLDOUT | 247 | +1.91% | +1.62 | 0.052 | −2.29% .. +6.04% | +0.73% | 61% | +0.29% |

"w/o best day" = the lift after removing the one session (then two) whose removal moves it most toward zero; a
share above 100% means the sign flips without that one session. For C3 the "best day" is the day whose removal
most improves a negative lift.

What the table says:
- **C1 holds its size out of sample (+2.72% -> +2.42%) but not its significance (t 2.41 -> 1.89).** Every bootstrap
  interval of the lift includes zero. The Clark-West t is kinder than the bootstrap because it credits the bigger
  model for the noise of estimating one more coefficient; the plain reading is "small and not firmly above zero".
- One session, **2026-11-20, carries 40% of the HOLDOUT lift**; without the top two days the lift is +1.01%.
- The signal model was closer on only 50% of HOLDOUT days (53% on DEV): the gain comes from a minority of days.
- C4 is C1 again with two calendar dummies (not independent evidence). The calendar does not explain the effect.
- **C5 is the useful cross-check.** ALT1 is the same ratio taken at the prior close, known before the open and
  nearly free of the morning move (rank correlation −0.17). It gives the same HOLDOUT lift (+2.38%, t 1.85). So the
  NGR result is not just the morning move in disguise.
- **C3 (gross gamma size) failed out of sample**: +4.45% on DEV, −1.11% on the HOLDOUT. Its DEV fit was the
  strongest in the block (t −4.06) and it did not carry over. Lesson worth keeping: the "how much gamma" reading
  is unstable here; the "calls versus puts" reading is the steadier one.
- C2: NGR does not help forecast the size of the 09:50 -> close move (+0.31%, sign flips without one day).
- C8 (frozen fit) is weaker than the refit version (+1.91%), so the level drift of NGR did not manufacture the C1
  lift.

Context (measurement): the baseline itself is a decent forecast — it beats a running-mean forecast by 43% on DEV and
30% on the HOLDOUT. RMSE in log units, baseline -> with NGR: 0.4432 -> 0.4372 (DEV), 0.4272 -> 0.4220 (HOLDOUT). The
walk-forward NGR coefficient was negative at every one of the 479 refits.

### Sign check: NGR coefficient in one fit per block (regression-row figures as the prereg defines them)

Naive prediction: negative (high NGR -> smaller range). Units: log range per 1 sd of the signal (C3: per full
0..1 swing of the gross-gamma percentile). The day-clustered t is the Newey-West t, lag 5.

| id | block | n | coefficient | NW t | two-sided p | bootstrap 95% CI | w/o best day | best-day share | w/o top 2 days |
|---|---|---|---|---|---|---|---|---|---|
| C1 | DEV | 352 | −0.1071 | −2.05 | 0.040 | −0.2004 .. −0.0230 | −0.0956 | 11% | −0.0856 |
| C1 | HOLDOUT | 247 | −0.1441 | −2.69 | 0.007 | −0.2423 .. −0.0383 | −0.1114 | 23% | −0.1011 |
| C2 | DEV | 352 | −0.1537 | −1.89 | 0.059 | −0.3268 .. +0.0233 | −0.1281 | 17% | −0.1061 |
| C2 | HOLDOUT | 247 | −0.1489 | −1.21 | 0.225 | −0.3618 .. +0.1015 | −0.0944 | 37% | −0.0615 |
| C3 | DEV | 272 | −0.4276 | −4.06 | 0.000 | −0.6580 .. −0.1986 | −0.3985 | 7% | −0.3683 |
| C3 | HOLDOUT | 247 | −0.1095 | −0.76 | 0.448 | −0.3899 .. +0.1723 | −0.0495 | 55% | −0.0036 |
| C4 | DEV | 352 | −0.1117 | −2.11 | 0.035 | −0.2064 .. −0.0255 | −0.1001 | 10% | −0.0891 |
| C4 | HOLDOUT | 247 | −0.1423 | −2.70 | 0.007 | −0.2343 .. −0.0360 | −0.1121 | 21% | −0.1011 |
| C5 | DEV | 352 | −0.0554 | −1.80 | 0.072 | −0.1112 .. −0.0055 | −0.0478 | 14% | −0.0405 |
| C5 | HOLDOUT | 247 | −0.0868 | −2.42 | 0.015 | −0.1487 .. −0.0207 | −0.0652 | 25% | −0.0582 |

The C1 sign is the same (negative) on both blocks, and the in-sample coefficient is not carried by one or two
days. These in-sample t values are not the registered test (the walk-forward lift is) and cannot lift the verdict.

## Test 2 — pinning to the largest-OI strike (C6, C7), DEV vs HOLDOUT

K* = strike with the largest call + put OI inside one expected daily move of the 09:50 price; mirror = the same
distance on the other side. Sessions with K* within 5 bp of the 09:50 price are dropped (29 DEV, 19 HOLDOUT).

| # | id | block | n | share closing nearer K* | z (day-level) | two-sided p | bootstrap 95% CI | median D_K − D_M (bp; negative = nearer K*) |
|---|---|---|---|---|---|---|---|---|
| 29 | C6 all days vs 50% (reference) | DEV | 323 | 51.7% | +0.61 | 0.541 | 46.1% .. 57.3% | −4.7 (CI −14.1 .. +11.1) |
| 29 | C6 all days vs 50% (reference) | HOLDOUT | 228 | 50.4% | +0.13 | 0.895 | 43.9% .. 56.6% | −2.6 (CI −13.3 .. +13.1) |
| 30 | C7 high − low gross gamma | DEV | 120 / 67 | 50.8% vs 53.7% = −2.9 pts | −0.38 | 0.704 | −18.2 .. +11.9 pts | −4.3 vs −14.6 |
| 30 | C7 high − low gross gamma | HOLDOUT | 77 / 87 | 55.8% vs 42.5% = +13.3 pts | +1.70 | 0.089 | −1.5 .. +28.4 pts | −10.4 vs +21.5 |

Per-session "pin edge" = D_M − D_K in bp of the 09:50 price (positive = closed nearer K*):

| id | block | group | n | avg bp | avg w/o best day | best-day share | day-clustered t | avg w/o top 2 days |
|---|---|---|---|---|---|---|---|---|
| C6 | DEV | all | 323 | −2.4 | −3.1 | n/a | −0.60 | −3.7 |
| C6 | HOLDOUT | all | 228 | −3.2 | −4.3 | n/a | −0.64 | −5.1 |
| C7 | DEV | high gross gamma | 120 | −0.4 | −1.7 | n/a | −0.07 | −2.8 |
| C7 | DEV | low gross gamma | 67 | −4.4 | −7.9 | n/a | −0.48 | −9.9 |
| C7 | HOLDOUT | high gross gamma | 77 | +4.6 | +1.5 | 68% | +0.55 | −0.9 |
| C7 | HOLDOUT | low gross gamma | 87 | −18.7 | −20.9 | n/a | −2.09 | −22.7 |

What the table says:
- **No pin.** The close is nearer the big-OI strike than its mirror on about half the days in both blocks, even
  though that strike is a $5 multiple on 63% of tested DEV sessions (so there is no round-number pull either).
- C7 flips sign between blocks (−2.9 pts on DEV, +13.3 pts on the HOLDOUT) and so cannot survive: a survivor needs
  the same sign on DEV. The HOLDOUT gap comes from the low-gamma days closing *away* from the strike (−18.7 bp,
  day t −2.09), not from high-gamma days closing toward it (+4.6 bp, t +0.55, negative without the top 2 days).
- Calendar load as registered: the high-gamma group is 42% Fridays on DEV and 53% on the HOLDOUT (monthly expiry
  11% / 13%); the low-gamma group has no Fridays at all. The split is close to "Friday vs midweek".
- Likely reason for the null: the median distance from the 09:50 price to K* is 37 bp and the median 09:50 -> close
  move is 32 bp, and start-of-day OI misses the same-day positions opened after 09:30 (prereg limitation 1).

## Verdict for Block C (bars fixed in PREREG.md section 7)

| bar | needs | got | met |
|---|---|---|---|
| PASS | HOLDOUT Clark-West t >= 2.39, HOLDOUT lift > 0, DEV lift > 0, same coefficient sign | t +1.89, lift +2.42%, DEV lift +2.72%, sign negative on both | **no** (t short) |
| PROMISING (i) | HOLDOUT Clark-West t >= 1.96, lift > 0, DEV lift > 0 | t +1.89 | **no** (short by 0.07) |
| PROMISING (ii) | a gamma secondary (C2, C3, C4, C5, C7) survives Benjamini-Hochberg at q = 0.10 over the 18-test family, same sign on DEV | HOLDOUT p-values: C4 0.027, C5 0.032, C7 0.089, C3 0.181, C2 0.182 | **not inside this block** |

**Block C = FAIL on its own numbers.** Route (ii) needs the whole 18-test family, which spans Blocks A and B: C4
survives only if at least four of the 13 A / B secondaries have a HOLDOUT p below 0.027 (C4 would then rank 5th,
threshold 0.0278); C5 only if at least five p-values in the family sit below 0.032 (rank 6, threshold 0.0333).
With the five Block C p-values alone nothing survives (smallest 0.027 against a rank-1 threshold of 0.0056). The
p-values used for C2-C5 are the one-sided Clark-West p (the registered test for a forecast lift); C7 is two-sided.
C7 is out in any case (opposite sign on DEV); C3 has a negative HOLDOUT lift. The orchestrator should apply the
family rule with the A and B numbers; the adversarial pass wins where it disagrees.

## The honest salvage angle

Stated as a measurement, not as a rule or a proposal:

1. **NGR as a day-size input is the one thing here with a pulse.** Same sign and similar size in both blocks
   (lift +2.7% and +2.4%; coefficient −0.107 and −0.144 log units per sd, i.e. roughly 10-13% less range per sd of
   NGR), negative at every refit, not explained by the calendar (C4), by the morning move (C5: the pre-open
   version gives the same HOLDOUT lift) or by level drift (C8). It missed the PROMISING line by 0.07 of a t and
   the lift interval still includes zero, so it is "close, unproven", worth at most a note for the model-features
   list (Kestrel-M), for the owner to consider. It is a small gain on top of a baseline that already does most of
   the work.
2. **What it does not give:** direction. Block C says nothing about momentum versus reversal; that is Blocks A and
   B. A smaller-range reading is only useful to something that sizes targets or expects a quiet day.
3. **Drop the size-of-gamma reading (C3) and the pin (C6, C7)** in this public-OI form: one failed out of sample,
   the other shows nothing in either block.

## Not run (post-hoc ideas, for a future pre-registration only)

- NGR and ALT1 together in one model (does the 09:50 reading add anything to the pre-open one?).
- Lift by tercile or on the negative-NGR days only (is the effect all in the put-heavy tail?).
- A range target that starts later (e.g. 12:00 -> close), where dealer hedging is said to matter most.
- Pinning measured at 15:30 -> close instead of over the whole day, and on monthly-expiry days alone (30 sessions).
- The same test with a longer history once more HOLDOUT sessions exist: at 247 sessions the prereg's own power
  note says an effect this size (about 2.4% lift) would be found only about half the time.

## Method notes (choices the prereg left to the analyst, made before any HOLDOUT number existed)

- C2 target: ln(|09:50 -> close log move in bp| + 1).
- Lift rows are neither trade rows nor coefficients, so "w/o best day" was taken as the regression-row rule applied
  to the lift (drop the session that moves it most toward zero); the coefficient rows follow the prereg literally.
- Bootstrap: 10,000 resamples of forecast sessions (seed 20261230, percentile); for the lift, the two squared-error
  series are resampled together with the fitted forecasts held fixed.
- Newey-West: Bartlett weights, lag 5, no small-sample correction; p-values from the normal distribution.
- C6 ties (D_K = D_M) would count as "not nearer"; there were none.
- The HOLDOUT bars are not loaded at all in `dev` mode (sessions are filtered before any outcome is computed).

## Files

- `code/analyst_C.py` — `python code/analyst_C.py dev` then `python code/analyst_C.py holdout`
- `results/C_dev.md`, `results/C_dev.json` — DEV block
- `results/C_holdout.md`, `results/C_holdout.json`, `results/C_holdout_runlog.txt` — HOLDOUT, scored once
- `ANALYST_C.md` — this note

## Integration corrections (added 2026-12-31 by the integration step; the text above is unchanged)

Full table: `INTEGRATION.md` section 4. Block C verdict: **FAIL** (the family rule is now settled: 0 of 18
secondaries survive Benjamini-Hochberg, so route (ii) is not met). All numbers are measurements.

- ~~"narrowly"~~, ~~"missed the PROMISING line by 0.07 of a t"~~: true of the registered number (Clark-West t 1.89)
  and the wrong picture of the evidence. The HOLDOUT t runs 1.45 to 2.16 over error lags 0-20; it is 1.50 without
  2026-11-20; the lift without the top 5 days is −0.18%; first half of 2026 +5.75%, second half −0.50%; the
  block-bootstrap chance that the lift is <= 0 is 19%.
- ~~"C5 shows the NGR result is not just the morning move in disguise"~~ -> not the morning move, but about half
  is the prior day's move: with the prior day's return in the baseline the HOLDOUT lift falls from +2.14% (t 1.87)
  to +0.99% (t 1.21), and the same for ALT1 (+2.24% -> +1.04%). Post hoc.
- C1 DEV with a dividend-corrected prior close (9 valid ex-dividend sessions; post hoc): ~~+2.72%, t 2.41~~ ->
  +2.30%, t 2.20. HOLDOUT +2.44%, t 1.90. Without April 2025 the DEV lift is +1.54% (t 1.80).
- ~~"an effect this size would be found only about half the time"~~ -> 47% for PROMISING-or-better, 31% for PASS.
- "Known at 09:50": the D−1 open-interest count is published before the open, but Alpaca's contracts endpoint
  showed the D−2 stamp at 23:14 ET on 2026-12-30 (one observation). Availability by 09:50 from this feed is not shown.
- The plain loss-difference t quoted in two forms across the notes (1.60 / 1.03 with Newey-West errors, 1.69 / 1.17
  with plain errors) is the same series with two error estimates; neither is the registered test.
