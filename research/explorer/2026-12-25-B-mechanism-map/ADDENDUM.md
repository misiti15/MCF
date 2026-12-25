Educational only — not financial advice

# ADDENDUM — B8 (2026-12-25). Everything here came after the pre-registration was pushed (8901c76c)

1. **T3 unit slip, fixed.** Setup #1 (target +1R / stop 0.5R) is booked Live in stop distances, but the panel counts in 0.25-ATR units, so its Live R was twice too large.
   Found by an analysis agent. Pooled Live slope: −0.299R before, **−0.223R** after (t −2.17, 5 of 15 signs right both times). No verdict changes. The variants in `results/sk3_*.csv` were run before the fix.
2. **The random comparator (T4b) could not do its job.** Only 4 of 2,000 fresh random rules passed the screen filter, all long. So "T2 above the same-side random median" could not be met by any short.
   No verdict depends on it, since no setup passed T1. The 200 pool rules were used instead (post hoc). `above_random` in t2_knock.csv is meaningless for shorts.
3. **The weighting of the pooled T1 slope was not written in PREREG.** The code pushed before scoring used equal weights. Precision weights give about zero, so both are reported.
4. `market` and `rest` in t1_dose.csv mix clipped and unclipped R. Use `t6_map.csv` for the split.
5. Overflowed R values (stocks with almost no daily range) were set to missing before any score. The first Live run stopped on a setup-name match, fixed before it produced a number.
6. Post hoc work: the market / stock split against look-alikes, the VWAP-cross follow-up (`p1_*`), and the skeptics' variants (`sk1`–`sk4`).
