Educational only — not financial advice

# KQ-05 Block A — analyst A report (Baltussen replication, last half hour, gamma interaction)

Run 2026-12-30-KQ. Everything below was run exactly as frozen in PREREG.md (sha256 checked before the run). DEV first,
then the HOLDOUT once (the script refuses a second HOLDOUT run). This is a measurement; it proposes no live switch or
gate (rule 26).

## Numbers first

- **Block A verdict: FAIL** by the prereg's bars.
- **Primary A1 (measurement).** Interaction of the day's move with the gamma signal (b3): DEV **−0.0504**, Newey-West
  t **−3.08** (352 sessions); HOLDOUT **−0.0117**, t **−0.83**, p 0.409 (247 sessions). Same sign, about a quarter of
  the size, far from the PROMISING bar (|t| >= 1.96) and the PASS bar (|t| >= 2.39).
- **The DEV result was two days, not a pattern.** Dropping 2025-04-04 and 2025-04-09 (the April 2025 tariff swing)
  turns the DEV coefficient from −0.0504 to **+0.0074**. Its bootstrap 95% interval already spans zero
  (−0.084 .. +0.037). On the HOLDOUT, dropping one day (2026-11-20) gives +0.0009.
- **Designated trade A10** (momentum on low-gamma days, because the DEV b3 is negative), 2-year backtest, LR8 in:
  DEV 118 trades **−0.268R**, day t −3.44; HOLDOUT 114 trades **−0.168R**, day t −2.33, avg R w/o best day −0.209,
  avg R w/o top 2 days −0.225. It loses in both blocks.
- **No gamma secondary can survive.** HOLDOUT p-values: A2 0.308, A6 0.748, A7 0.611, A10 0.745, A11 0.151, A12 0.474.
  Benjamini-Hochberg over the 18-test family at q = 0.10: even if all 12 secondaries of the other blocks ranked ahead,
  the best Block A value (0.151) would need to be <= 0.072. So none survives whatever blocks B and C show. All three
  regime trades also have a negative avg R after costs on the HOLDOUT.
- **What does repeat (no gamma in it, reference rows only):** the last half hour leans *against* the day's move, not
  with it. sign(ROD_pc) x LH: DEV −3.26 bp (day t −2.57), HOLDOUT −2.69 bp (day t −2.30) (measurement). The plain
  momentum trade A9 loses −0.186R (day t −4.24) on DEV and −0.183R (day t −4.14) on the HOLDOUT (2-year backtest).
  This agrees with the earlier price-proxy failure (research/outsider_1222: −8.1 bp, day t −4.82).
- Configurations run: **13 on DEV** (A1-A7, A8a, A8b, A9-A12 = prereg numbers 1-13), **11 on the HOLDOUT** (the same
  minus A8a / A8b, which are DEV-only by registration). None outside the prereg.

## DEV vs HOLDOUT, every configuration

Regression rows (A1-A8): source = measurement; estimate = the tested coefficient (bp of last-half-hour return per bp
of the day's move per 1 sd of the signal; for A4 / A5 the plain slope); t = Newey-West, lag 5; "w/o best day" and
"w/o top 2 days" = the coefficient after dropping the one / two sessions whose removal moves it most toward zero
(the second is chosen after the first is out); best-day share = 1 − (coefficient w/o best day / coefficient), so a
value above 100% means the sign flips when one day is removed.
Trade rows (A9-A12): source = 2-year backtest (engine: this run's 1-minute bar script, LR8 costs, stop 1R); estimate
= avg R after costs; "test t" = A9 its own day t, A10-A12 the Welch t of regime days minus the same trade on all
other valid days. Best-day share is n/a when the total is not positive (true for every trade row).
Bootstrap = 10,000 session resamples, seed 20261230, percentile.

| # | block | n | estimate | t | p | bootstrap 95% CI | w/o best day | best-day share | w/o top 2 days |
|---|---|---|---|---|---|---|---|---|---|
| A1 | DEV | 352 | -0.0504 | -3.08 | 0.002 | -0.0837 .. +0.0366 | -0.0326 | 35% | +0.0074 |
| A1 | HOLDOUT | 247 | -0.0117 | -0.83 | 0.409 | -0.0408 .. +0.0298 | +0.0009 | 107% | +0.0084 |
| A2 | DEV | 352 | -0.0736 | -2.96 | 0.003 | -0.1272 .. +0.0190 | -0.0604 | 18% | -0.0381 |
| A2 | HOLDOUT | 247 | -0.0182 | -1.02 | 0.308 | -0.0576 .. +0.0601 | +0.0034 | 119% | +0.0182 |
| A3 | DEV | 352 | -0.0172 | -1.07 | 0.284 | -0.0425 .. +0.0263 | -0.0020 | 88% | +0.0087 |
| A3 | HOLDOUT | 247 | -0.0117 | -1.06 | 0.290 | -0.0330 .. +0.0139 | -0.0054 | 54% | +0.0024 |
| A4 | DEV | 352 | -0.0087 | -0.32 | 0.749 | -0.0660 .. +0.0327 | -0.0002 | 98% | +0.0062 |
| A4 | HOLDOUT | 247 | -0.0198 | -1.78 | 0.075 | -0.0506 .. +0.0075 | -0.0144 | 27% | -0.0096 |
| A5 | DEV | 352 | +0.0032 | +0.09 | 0.929 | -0.0731 .. +0.0477 | -0.0210 | 754% | -0.0346 |
| A5 | HOLDOUT | 247 | -0.0102 | -0.52 | 0.605 | -0.0648 .. +0.0305 | +0.0031 | 130% | +0.0078 |
| A6 | DEV | 352 | -0.0299 | -3.71 | 0.000 | -0.0516 .. +0.0276 | -0.0165 | 45% | +0.0101 |
| A6 | HOLDOUT | 247 | -0.0035 | -0.32 | 0.748 | -0.0226 .. +0.0298 | +0.0079 | 326% | +0.0121 |
| A7 | DEV | 352 | -0.0481 | -2.15 | 0.032 | -0.0837 .. +0.0457 | -0.0272 | 43% | +0.0157 |
| A7 | HOLDOUT | 247 | -0.0074 | -0.51 | 0.611 | -0.0371 .. +0.0385 | +0.0082 | 211% | +0.0142 |
| A8a | DEV | 136 | -0.0113 | -0.37 | 0.711 | -0.0768 .. +0.0953 | +0.0086 | 177% | +0.0261 |
| A8a | HOLDOUT | not scored (DEV-only diagnostic) | | | | | | | |
| A8b | DEV | 216 | -0.0597 | -3.79 | 0.000 | -0.1024 .. +0.0847 | -0.0360 | 40% | +0.0239 |
| A8b | HOLDOUT | not scored (DEV-only diagnostic) | | | | | | | |
| A9 | DEV | 352 | -0.186R | day t -4.24; test t -4.24 | 0.000 | -0.271 .. -0.098 | -0.195 | n/a | -0.203 |
| A9 | HOLDOUT | 247 | -0.183R | day t -4.14; test t -4.14 | 0.000 | -0.268 .. -0.093 | -0.202 | n/a | -0.210 |
| A10 | DEV | 118 | -0.268R | day t -3.44; test t -1.30 | 0.193 | -0.417 .. -0.118 | -0.284 | n/a | -0.301 |
| A10 | HOLDOUT | 114 | -0.168R | day t -2.33; test t +0.33 | 0.745 | -0.300 .. -0.018 | -0.209 | n/a | -0.225 |
| A11 | DEV | 117 | -0.111R | day t -1.32; test t +1.14 | 0.255 | -0.276 .. +0.057 | -0.137 | n/a | -0.160 |
| A11 | HOLDOUT | 64 | -0.273R | day t -4.27; test t -1.44 | 0.151 | -0.400 .. -0.147 | -0.291 | n/a | -0.308 |
| A12 | DEV | 117 | -0.098R | day t -1.18; test t -0.78 | 0.438 | -0.258 .. +0.070 | -0.136 | n/a | -0.157 |
| A12 | HOLDOUT | 64 | -0.017R | day t -0.25; test t +0.72 | 0.474 | -0.146 .. +0.112 | -0.036 | n/a | -0.054 |

What each row is: A1 primary (ROD from the prior close, NGR, morning-move controls). A2 the same from the 09:50 open.
A3 A1 without the morning-move controls. A4 / A5 plain slope of the last half hour on the day's move, no gamma (the
paper's replication). A6 A1 with ALT1 (NGR at the prior close). A7 A1 with ALT2 (OI imbalance, no option model).
A8a / A8b A1 on the "same day" stamp sessions (136) and the "D−1" stamp sessions (216). A9 momentum all days.
A10 momentum, low NGR. A11 momentum, high NGR. A12 fade, high NGR.

## Trades in more detail (2-year backtest, LR8 costs in)

| # | block | n | avg R after LR8 | avg R w/o best day | avg R w/o top 2 days | best-day share | day t | win rate | bp before cost | LR8 cost bp | stopped out |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A9 momentum, all days | DEV | 352 | −0.186 | −0.195 | −0.203 | n/a | −4.24 | 43% | −1.95 | 2.72 | 24% |
| A9 | HOLDOUT | 247 | −0.183 | −0.202 | −0.210 | n/a | −4.14 | 35% | −1.47 | 2.55 | 13% |
| A10 momentum, low NGR | DEV | 118 | −0.268 | −0.284 | −0.301 | n/a | −3.44 | 40% | −4.85 | 2.92 | 31% |
| A10 | HOLDOUT | 114 | −0.168 | −0.209 | −0.225 | n/a | −2.33 | 38% | −1.74 | 2.53 | 12% |
| A11 momentum, high NGR | DEV | 117 | −0.111 | −0.137 | −0.160 | n/a | −1.32 | 46% | +0.61 | 2.67 | 22% |
| A11 | HOLDOUT | 64 | −0.273 | −0.291 | −0.308 | n/a | −4.27 | 28% | −3.97 | 2.49 | 11% |
| A12 fade, high NGR | DEV | 117 | −0.098 | −0.136 | −0.157 | n/a | −1.18 | 43% | +0.62 | 2.57 | 19% |
| A12 | HOLDOUT | 64 | −0.017 | −0.036 | −0.054 | n/a | −0.25 | 52% | +2.19 | 2.35 | 6% |

- 1R (the stop distance) is about 20.5 bp (DEV median) / 21.6 bp (HOLDOUT median). The average LR8 cost is 2.3-2.9 bp
  per trade, above the prereg's "2.0-2.2 bp" because stopped trades pay the 4 bp stop charge.
- The regime ranking flips between blocks: on DEV momentum was least bad on high-NGR days (−0.111R) and worst on
  low-NGR days (−0.268R); on the HOLDOUT it is the other way round (−0.273R vs −0.168R). That is what noise looks like.
- No day had a zero signal return, so every valid session has one trade.

## The plain picture (measurement, descriptive, not a configuration)

sign(day's move from the prior close) x last-half-hour return, in bp, by NGR tercile (DEV cuts frozen):

| tercile | DEV n | DEV avg bp | DEV day t | DEV w/o best day | DEV w/o top 2 | HOLDOUT n | HOLDOUT avg bp | HOLDOUT day t | HOLDOUT w/o best day | HOLDOUT w/o top 2 |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 118 | −6.60 | −2.30 | −7.50 | −8.02 | 114 | −3.41 | −1.73 | −4.12 | −4.63 |
| mid | 117 | −2.74 | −1.66 | −3.23 | −3.53 | 69 | −1.09 | −0.51 | −1.85 | −2.59 |
| high | 117 | −0.42 | −0.23 | −0.91 | −1.32 | 64 | −3.14 | −1.86 | −3.74 | −4.10 |
| all | 352 | −3.26 | −2.57 | −3.55 | −3.73 | 247 | −2.69 | −2.30 | −3.01 | −3.25 |

Best-day share is n/a in every cell (totals are negative). Bootstrap intervals are in results/A_dev.md and
results/A_holdout.md, with the same table for A2, A6 and A7.

Two things to read from it:
1. The regression on DEV said "low gamma -> more momentum" (b3 < 0, the naive prediction), yet the plain table on DEV
   shows low-gamma days with the *most reversal* (−6.60 bp). The two disagree because the regression coefficient is
   set by a handful of very large days (April 2025), while the table counts every day once. A signal whose sign
   depends on how you look at it is not a signal.
2. On the HOLDOUT the terciles are flat (−3.41 / −1.09 / −3.14 bp): no ordering by gamma at all.

## Other checks that were registered

- **Morning-move control (A3 vs A1).** Without the control the DEV interaction is −0.0172 (t −1.07); with it −0.0504
  (t −3.08). On DEV the control *created* the significance (the paired term ROD x morning move is +0.0547, t +3.66,
  an offsetting pair fitted to the same outlier days). On the HOLDOUT that paired term is +0.0009 (t +0.07) and both
  versions give −0.0117.
- **Date-stamp diagnostic (A8a / A8b, DEV only).** "Same day" stamp sessions: −0.0113 (t −0.37, n 136). "D−1" stamp
  sessions: −0.0597 (t −3.79, n 216), but that half contains April 2025 and falls to +0.0239 without two days. So
  the split says nothing about the stamp assumption; it only shows again where the DEV number came from.
- **Paper replication without gamma (A4 / A5).** Slope of the last half hour on the day's move: DEV −0.0087
  (t −0.32) and +0.0032 (t +0.09); HOLDOUT −0.0198 (t −1.78) and −0.0102 (t −0.52). The paper's positive slope
  (momentum) does not appear in either block; if anything the sign is negative.
- **Alternative signals (A6, A7).** DEV −0.0299 (t −3.71) and −0.0481 (t −2.15); HOLDOUT −0.0035 (t −0.32) and
  −0.0074 (t −0.51). Same story as A1: both DEV values turn positive without the two April 2025 days.

## Verdict by the prereg's bars

| bar | needed | found | met |
|---|---|---|---|
| PASS: HOLDOUT primary p < 0.0167, same sign as DEV | \|t\| >= 2.39 | t −0.83, p 0.409, same sign | no |
| PASS: designated trade A10 on HOLDOUT, avg R > 0 and w/o best day > 0 | > 0 | −0.168R / −0.209R | no |
| PROMISING (i): HOLDOUT primary same sign, \|t\| >= 1.96 | 1.96 | 0.83 | no |
| PROMISING (ii): a Block A gamma secondary survives Benjamini-Hochberg (q 0.10, family of 18) | p <= 0.072 at the very best | smallest p 0.151 (A11), and its sign differs from DEV | no |

**Block A: FAIL.** The public-OI gamma estimate does not tell last-half-hour momentum from reversal on the 247
HOLDOUT sessions. The prereg said beforehand that an effect of the published size would be found only about 1 time
in 3 here, so this is "no usable signal in this slice of public OI", not proof that the paper's mechanism is absent.

## Salvage angle (honest)

- **Nothing in the gamma estimate itself** for the last half hour: the HOLDOUT terciles are flat and the DEV result
  rests on two days.
- **One stable fact, unrelated to gamma:** the last half hour of SPY leaned against the day's move by about 3 bp in
  both blocks (DEV −3.26 bp, day t −2.57, w/o best day −3.55, w/o top 2 −3.73; HOLDOUT −2.69 bp, day t −2.30,
  w/o best day −3.01, w/o top 2 −3.25; measurement, before costs). It is the opposite of the paper's momentum and it
  is **smaller than the LR8 cost** (2.3-2.9 bp plus stops): from the registered rows, the fade trade over all valid
  days works out to about −0.044R on DEV and −0.064R on the HOLDOUT after costs (weighted mean of A12 and its
  "other days" leg; 2-year backtest). So it is not a trade in SPY at market prices. Its use is as knowledge: MCF
  setups that hold SPY-direction exposure into the close should not expect late continuation of the day's move.
- **Lesson worth keeping for KNOWLEDGE.md:** an interaction regression with a morning-move control produced t −3.08
  on 352 sessions from two crash-week days; the leave-two-out column and the session bootstrap caught it before the
  HOLDOUT did. Read those two columns before the t.

## Not run (post-hoc ideas, for the record only)

1. A1 on DEV with April 2025 removed, or with winsorised returns (would be outcome-driven trimming).
2. A fade trade on all valid days as its own configuration, or a limit-order version that earns the spread (the
   second is a rule-26 ask-first topic: limit-entry projects).
3. Scaling ROD by the day's volatility (the paper standardises returns), which would damp the crash days.
4. Splitting by Friday / monthly expiry, where gross gamma is 1.8x larger.

## Caveats on my own work

- Newey-West and OLS are written by hand in numpy (statsmodels is not installed here), so they were not
  cross-checked against a library.
- "Top 2 days" for a coefficient is chosen greedily (worst day, then the worst of the rest), not by searching all
  pairs.
- Tercile cuts on DEV use all DEV signal values (inputs only), as the prereg states; the HOLDOUT cuts are strictly
  from the past. The HOLDOUT splits 114 / 69 / 64, so the high-NGR trade rows have only 64 trades.
- LR8 on bar prints leaves out the quoted spread (about 0.15-0.2 bp on SPY).
- The bar file was loaded whole and filtered to the block's valid sessions before any outcome was computed; no
  locked-block date is in it (asserted in the code).

## Files

- `code/analyst_A.py` — `dev`, `holdout` (once), `report`
- `results/A_dev.md`, `results/A_dev.json` — DEV, 13 configurations
- `results/A_holdout.md`, `results/A_holdout.json` — HOLDOUT, 11 configurations, scored once
- `results/A_side_by_side.md` — the comparison table above
- `ANALYST_A.md` — this report

## Integration corrections (added 2026-12-31 by the integration step; the text above is unchanged)

Full table: `INTEGRATION.md` section 4. Block A verdict unchanged: **FAIL**.

- A1 DEV "t −3.08" is the registered Newey-West t. One session holds 52% of the weight on that coefficient; the
  leverage-robust t is ~~−3.08~~ **−1.86** (session-bootstrap p 0.17). Without April 2025 the DEV coefficient is
  −0.0117 (t −0.53), the HOLDOUT value. A1 HOLDOUT: −0.83 registered, −0.60 leverage-robust (measurement).
- Fade on all valid days: it was derived, not run. Run directly it is post-hoc configuration #32 (2-year backtest,
  LR8 in): DEV 352 trades, avg −0.044R, w/o best day −0.058R, best-day share n/a, day t −0.86, w/o top 2 days
  −0.072R; HOLDOUT 247 trades, avg ~~−0.064R~~ **−0.063R**, w/o best day −0.074R, best-day share n/a, day t −1.39,
  w/o top 2 days −0.083R. "Configurations run: none outside the prereg" should read "one outside it (#32)".
- The last-half-hour reversal, to the official close instead of the 15:59 bar (post hoc, measurement): DEV −2.60 bp
  (day t −1.95), HOLDOUT −2.46 bp (day t −2.08). Quote it as ~~"about 3 bp"~~ "2.5 to 3.3 bp, day t −1.95 to −2.57".
- Dividend-corrected prior close (9 valid ex-dividend sessions; post hoc): A1 DEV unchanged, HOLDOUT −0.0113 (t −0.79).
