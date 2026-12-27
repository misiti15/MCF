Educational only — not financial advice

# A16 T3: how far a setup's record moves if its -2R daily stop had fired a moment earlier or later

**1. B2 is missed: 52 of 67 setups pass (77.6%, bar 90%).** Among the 42 setups with a knife day, 27 pass (64.3%, bar 80%). A setup passes if its stop range reaches at most 25% of its day-to-day standard error away from the Live figure.
**2. B3 is missed: 6 of 67 setups can change sign (9.0%, bar 5% = 3).** Four flip on avg R, two on avg R w/o best day.
**With B2 and B3 missed, the registered verdict is FAIL**: propose a report-only range beside the affected figures. This is about how the record is read, not about the stop.

**How strong is that?**
- The typical setup is fine: median reach is 0.06 standard errors (0.16 for setups with a knife day), and 25 setups have no knife day at all. The day-to-day noise is bigger than the stop range for 65 of 67.
- **The B2 miss depends on the stricter rule.** PREREG's own wording (half the width of the range) gives 61 of 67 (91.0%; 36 of 42 = 85.7% with a knife day), which would meet the bar. The amendment, fixed before any shifted list was built, takes the longer side of the range and binds.
- **B3 does not depend on that choice.** But 4 of the 6 flips are figures that already read zero (under 0.25 standard errors from it). The other two are below; on their own they would be inside the bar. So "setups that already read zero", with two exceptions, not "records are unreliable".
- **The offline side is not the whole cause.** On the earlier side alone (Live only) B2 is 60 of 67 (89.6%; 22 of 29 = 75.9%) and B3 has 4 flips: both still missed, narrowly.

## The six sign changes (offline trades enter only where the stop is later)
| Setup | Figure | Live | Stop range | Std errors from zero | Best day share | Day t |
|---|---|---|---|---|---|---|
| NM-AR-AM-gapdown-capitulation-long | avg R | -0.543 | -0.543 to +0.041 | 2.29 | n/a | -0.67 |
| GEN-261029-06 (short) | avg R w/o best day | -0.036 | -0.056 to +0.001 | 0.38 | 226% | 0.22 |
| MF3-open-flowsell-rsi5hi | avg R | +0.013 | -0.085 to +0.029 | 0.05 | 840% | 0.57 |
| GEN-261029-01-WB1 (long) | avg R | -0.003 | -0.016 to +0.045 | 0.01 | n/a | -0.91 |
| GEN-261205-14 (short) | avg R | -0.014 | -0.014 to +0.022 | 0.04 | n/a | -0.25 |
| NM-MF3-qqqdn-gapdn-FD | avg R w/o best day | -0.018 | -0.018 to +0.008 | 0.10 | 113% | 0.73 |

NM-AR is the one large case: 21 of its 30 trades came on 12-10 in one poll, just before the stop, after a 348 s gap between polls. Its avg R w/o best day stays negative in the range (-0.673 to -0.169). n/a = total R is not above zero.

## The 15 setups that miss B2
| Setup | Days / trades | Avg R | W/o best day | Best day share | Day t | Stop range | Reach / SE | Same, earlier side only (Live) |
|---|---|---|---|---|---|---|---|---|
| NM-AR-AM-gapdown-capitulation-long | 6 / 30 | -0.543 | -0.673 | n/a | -0.67 | -0.543 to +0.041 | 2.46 | 2.46 |
| GEN-261205-24 (short) | 6 / 64 | -0.010 | -0.040 | n/a | 0.58 | -0.086 to -0.010 | 1.50 | 0.21 |
| ULT-13-st7-sharp-long | 8 / 41 | -0.150 | -0.160 | n/a | -1.79 | -0.177 to -0.150 | 0.74 | 0.74 |
| NM-HL-T75-pm-long | 10 / 27 | -0.318 | -0.427 | n/a | -1.72 | -0.318 to -0.240 | 0.58 | 0.00 |
| GEN-261023-08 (long) | 6 / 30 | +0.189 | +0.006 | 98% | 1.02 | +0.135 to +0.273 | 0.48 | 0.30 |
| L3-gap-slope-rsi5hi-FD-WB5 | 11 / 70 | +0.014 | -0.022 | 228% | 0.05 | +0.014 to +0.054 | 0.46 | 0.00 |
| MF3-open-flowsell-rsi5hi | 12 / 51 | +0.013 | -0.121 | 840% | 0.57 | -0.085 to +0.029 | 0.40 | 0.00 |
| GEN-261022-10 (short) | 7 / 24 | +0.250 | +0.100 | 78% | -0.33 | +0.180 to +0.250 | 0.39 | 0.39 |
| GEN-261029-06 (short) | 7 / 150 | +0.024 | -0.036 | 226% | 0.22 | +0.011 to +0.060 | 0.39 | 0.39 |
| GEN-261125-04 (long) | 9 / 120 | -0.536 | -0.562 | n/a | -3.87 | -0.536 to -0.509 | 0.36 | 0.00 |
| GEN-261026-07 (short) | 6 / 118 | +0.023 | -0.071 | 374% | 0.35 | +0.016 to +0.066 | 0.33 | 0.05 |
| ULT-07-pm-volatile-dip-long | 8 / 36 | -0.257 | -0.278 | n/a | -1.91 | -0.271 to -0.256 | 0.27 | 0.27 |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 | 13 / 86 | +0.049 | -0.058 | 197% | 0.16 | +0.009 to +0.049 | 0.26 | 0.13 |
| RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | 13 / 75 | -0.102 | -0.157 | n/a | -2.05 | -0.122 to -0.090 | 0.26 | 0.06 |
| GEN-261022-05 (short) | 6 / 82 | +0.297 | +0.240 | 38% | 2.40 | +0.290 to +0.317 | 0.25 | 0.00 |

Three of them (GEN-261022-05, RW3-WB4, RW5-WB4) sit right at the line (0.25-0.26). Full names and every column are in `setups.csv`.

## Sensitivities (none changes B2 or B3 for the arena)
| Reading | B2 all | B2 with a knife day | Sign changes |
|---|---|---|---|
| **As registered** | **52/67 = 77.6%** | **27/42 = 64.3%** | **6 = 9.0%** |
| Without 12-02 and 12-15 | 51/67 = 76.1% | 25/41 = 61.0% | 6 = 9.0% |
| Without the half day 12-24 | 51/67 = 76.1% | 26/42 = 61.9% | 5 = 7.5% |
| Testing A-H only | 45/59 = 76.3% | 22/36 = 61.1% | 6 = 10.2% |
| Generator only | 8/9 = 88.9% | 4/5 (under 10 setups: could not tell) | 0 |
| Yardstick R less 0.05R | 52/67 = 77.6% | 27/42 = 64.3% | 6 = 9.0% |
| Earlier side only (Live only) | 60/67 = 89.6% | 22/29 = 75.9% | 4 = 6.0% |
| No unknown-mask signals | 56/67 = 83.6% | 26/37 = 70.3% | 5 = 7.5% |
| With S5 (booking gap) | 53/67 = 79.1% | 28/42 = 66.7% | 6 = 9.0% |
| Same version on all days | 54/67 = 80.6% | 29/42 = 69.0% | 6 = 9.0% |

So, unlike B1, B2 and B3 do **not** hang on the unknown mask. [added] Another random seed gives the same counts. [added] Setups with every version covered: 18 of 29 pass B2, 3 flips; setups with a version left out: 9 of 13, 3 flips.
[added] One shift at a time, setups moved by more than a quarter of a standard error: one poll earlier 2, later 5; 0.10R earlier 1, later 2; 0.25R earlier 5, later 4.

## Checks
- `days.csv.gz` is consistent: 1,082 setup-days x 10 versions; Live totals and counts match `trades.parquet` (6,966 trades, within 0.0001R); totals match `changed_lots.csv`; 130 knife days recomputed.
- `verify.py` lists every combination instead of drawing: 39 of the 42 setups with a knife day, no disagreement on pass or flip (largest gap in reach 0.02).

## Limits
- 5 to 17 days per setup, so the standard errors are themselves rough; a very small one (ULT-13: 0.035R) makes the bar tight.
- With one knife day, one version alone has at least a 1-in-7 chance, so the 5-95% range is simply its lowest to highest version. 13 of the 42 setups have a version left out for want of an offline R; their range may be too narrow.
- Yardstick less 0.05R is taken off each added trade's R; the later stop is not re-run with it. Added trades' open loss, the lot cap, burst count, account halt and other setups' reactions are not modelled (T2).
- In sensitivities the 67 setups stay fixed, so a few have under 5 days or 20 trades there.
- `extreme_lo` / `extreme_hi` put every knife day at its lowest / highest total R. The trade count moves too, so for avg R they need not bracket the stop range.
- Nothing here says a stop rule gained or cost R (rule 26).

## Files
`setups.csv` (67 rows), `results.json`, `record.py` (6 s), `verify.py`, `chart.py` -> `../charts/stop_range.png`. `t_cluster` = avg R / date-clustered SE; `day_t` = the repo's usual day t.
Configurations: 10 registered readings (main + 9 sensitivities) + 3 [added] (seed, covered split, single shifts) = 13.
Rule changes in the window: ARENA 12-02; HALT-SCALE-1202 from 12-03 (stop counts open losses in Testing A-H, not the Generator); lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.
