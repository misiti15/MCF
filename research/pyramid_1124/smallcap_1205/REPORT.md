# SMALLCAP_1205 — small-cap / catalyst universe study: REPORT (2026-12-05)

Educational only — not financial advice. Research only: no config, ledger, assignment, account or order changes.
Engine label: **SC5 walk** (5-minute bars; disclosed ENG1-A deviation, PREREG section 3). Costs: **SC** (LIVE-L + quoted
small-cap spread) decides; LIVE-L, LR8 and gross shown. Locked block 2024-11-01..2025-02-28 never requested or read.

## Bottom line
- **BENCH PASS: 0 of 18 configs** (14 base + 4 refinements; GG0 information-only, not counted, never deployable).
  **No deploy stub. Nothing for the Sunday 18:07 seat fill.**
- One T3 finalist, **D2CL** (day-2 continuation long after a +15% / +2 ATR / 3x-volume day 1): T3 SC +0.083 but its
  record is one day (best day 95% of the R; w/o best day +0.004). Scored once: **T2 SC −0.336 (day t −2.33),
  2024-26 SC −0.341 (day t −2.91)**. Re-costed at real quotes, even its T3 is −0.056.
- **Small caps show no more gross edge than the bench names.** Raw-signal gross per trade, all configs pooled:
  T3 +0.023R, T2 −0.003R, 2024-26 −0.014R (median config: +0.031 / −0.003 / −0.001). Round 6 on the bench names:
  median T3 gross +0.012R. The 2021-22 mania gives a small positive tilt in T3 that is gone in 2023-26.
- **Costs are the wall.** Real NBBO at the actual trade times (CHK-Q) is ~3x the frozen spread table (entry 65 bps,
  exit 52 bps vs 20.5 bps model) — the pre-registered cost model was OPTIMISTIC for in-play moments, so every SC number
  below is, if anything, too kind. The arena 0.15R cost filter removes 80–99% of the signals of most configs.
- Round-6 lead retest (over-extension fade short, XF1 = X1b): T3 raw gross −0.004 (book +0.074), T2 +0.067, 2024-26
  +0.004 — it does not carry over to small caps after costs (book SC −0.026 / +0.056 / −0.075).

## Universe and data
| item | value |
|---|---|
| symbols | Alpaca assets active + inactive, NASDAQ/NYSE/AMEX common stock (ETFs/funds/warrants/units/rights/preferred out), bench_cache names (474) out, + delisted old tickers from Alpaca corporate actions |
| filter (point in time) | prior close $1–$50, ADV20 >= $2M, ATR14 available |
| distinct names in universe | 5,352 (T3 3,593; T2 3,164; 2024-26 4,050+) ; median 1,737–2,029 names per session |
| in-play name-days downloaded (5-min, 04:00–16:00) | T3 169,111 · T2 142,991 · 2024-26 175,221 (19% of universe name-days) |
| selection leak check | 3,000 random NON-selected universe name-days run through all 19 configs: **0 triggers** |
| daily bar vs RTH bars | daily H/L equal RTH H/L (median diff 0); daily open differs > 0.5% on 3% of name-days (1.2 vs 1.5 ATR margin covers it) |
| disk | 1.6 GB for all data (budget 15 GB); ~21 GB free on / at the end |

## Survivorship (what we could and could not get)
- Alpaca inactive list: 897 inactive-only common-stock symbols after filters; **436 had bars**, 461 had none in range
  (blank names / delisted before 2020-09 / unknown); 736 more inactive entries have mangled symbols (e.g. `_DELISTED`,
  dots) and cannot be fetched.
- Corporate actions patch: 4,325 old tickers found; 3,893 had bars; **1,714 kept** (merger acquirees + worthless
  removals, bars only before the delisting date); 3,102 name-change old tickers deliberately dropped (Alpaca maps their
  history onto the new ticker — verified on 13 pairs; keeping them would double count).
- Share of universe name-days from delisted names: **T3 22.8%, T2 15.3%, 2024-26 5.6%** (983 / 611 / 235 + 343 names).
- NOT recoverable: names that left the exchange for OTC without a corporate-action record (listing-rule / bankruptcy
  delistings), names delisted inside the locked block (corp actions there are never queried), and any old ticker Alpaca
  no longer serves. These are mostly falling, distressed names.
- Bias direction: missing distressed names probably FLATTER the long configs (they would add losing longs) and slightly
  understate the shorts — but shorts are only taken on names with a 2026 easy-to-borrow snapshot, so **no delisted name
  is ever shorted** (borrow history unknown; this removes the names shorts would likely profit on). Measured on what we
  have, delisted names' raw gross is not systematically different (T3 long +0.038 vs active +0.030; T2 long −0.037 vs
  −0.015; 2024-26 long −0.009 vs 0.000; out/survivorship.json). Nothing suggests the missing names would turn a fail
  into a pass.

## Costs (PREREG section 4, frozen in PREREG_ADD_COST.md before any score)
- SC = LIVE-L (price < $5 priced with the $5–10 cells) + mean quoted spread of the (price x ADV) cell x (1 + 0.5 on a stop
  exit) / R-width; shorts + 1.2 bp borrow; ETB >= 0.9 (2026 snapshot) required for shorts.
- Spread cells (mean bps, sampled at 10:00 / 12:00 / 14:30 on in-play name-days): $1–2: 51–68; $2–5: 31–42; $5–10:
  18–43; $10–20: 13–49; $20–50: 14–58 (by ADV bucket).
- **CHK-Q (real NBBO at the trade times, all 2,485 T3 book trades):** realized spread 64.9 bps at entry / 51.9 at exit
  vs 20.5 bps modelled. SC with real quotes −0.183 vs −0.112 modelled. The clock-time sample misses that signals fire at
  the most volatile, widest-spread moments. A future small-cap test must cost at the signal-time quote.
- CHK-1M (1-minute re-walk of the same trades): gross −0.008 vs −0.010 on the 5-minute walk — the 5-minute walk is not
  the problem.

## Finalist and closest configs (SC decides; green % and median day are information only, rule 26)
| config | window | trades | tr/session | gross | LR8 | LIVE-L | SC (decides) | w/o best day | w/o top 2 | best-day share | day t | green-day % (info) | median day R (info) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D2CL | T3 | 54 | 0.107 | +0.197 | +0.167 | +0.137 | +0.083 | +0.004 | -0.070 | 0.949 | 0.42 | 48% | -0.055 |
| D2CL | T2 | 45 | 0.105 | -0.223 | -0.253 | -0.280 | -0.336 | -0.385 | -0.430 | — | -2.33 | 37% | -1.061 |
| D2CL | 2024-26 | 87 | 0.182 | -0.230 | -0.261 | -0.288 | -0.341 | -0.381 | -0.411 | — | -2.91 | 32% | -1.081 |
| D2CL | POOL T3+T2 | 99 | 0.106 | +0.006 | -0.024 | -0.052 | -0.108 | -0.152 | -0.194 | — | -0.85 | 43% | -0.497 |
| LSL | T3 | 28 | 0.056 | +0.180 | +0.155 | +0.126 | +0.069 | -0.106 | -0.243 | 2.477 | 0.2 | 35% | -1.112 |
| XF1 | T3 | 86 | 0.171 | +0.073 | +0.050 | +0.022 | -0.026 | -0.090 | -0.150 | — | -0.15 | 38% | -1.087 |
| GG1 | T3 | 92 | 0.183 | +0.041 | +0.022 | -0.014 | -0.068 | -0.123 | -0.163 | — | -0.53 | 45% | -0.066 |
| HFS | T3 | 116 | 0.231 | +0.032 | +0.018 | -0.030 | -0.073 | -0.098 | -0.116 | — | -0.87 | 51% | +0.054 |
| GG0 (info) | T2 | 201 | 0.471 | +0.161 | +0.141 | +0.114 | +0.071 | +0.052 | +0.035 | 0.267 | 0.92 | 51% | +0.059 |
| GG0 (info) | T3 | 244 | 0.485 | -0.026 | -0.043 | -0.076 | -0.120 | -0.149 | -0.167 | — | -1.54 | 43% | -0.309 |
BENCH verdict D2CL: FAIL — T2 SC < 0, T2 w/o best day < 0, T3 best-day share 95% (>= 50%), pooled day t −0.85 (< 2.0),
2024-26 < 0. LSL (+0.069 SC on T3) never became a finalist (28 trades < 50; best day 248% of R). GG0 (09:35–09:45 gap-and-go)
is information only: positive on T2 only (+0.071), negative on T3 (−0.120) and 2024-26 (−0.241); never deployable.

## Every config on T3 (mining window, book = cost / capacity / ETB filters + −2R latch)
| config | signals | removed: cost / capacity / no-ETB | book trades | tr/session | gross | LR8 | LIVE-L | SC | w/o best day | w/o top 2 | day t | green % (info) | median day (info) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GG1 | 224 | 132 / 10 / 0 | 92 | 0.183 | +0.041 | +0.022 | -0.014 | -0.068 | -0.123 | -0.163 | -0.53 | 45% | -0.066 |
| GG0 (info only) | 404 | 159 / 8 / 0 | 244 | 0.485 | -0.026 | -0.043 | -0.076 | -0.120 | -0.149 | -0.167 | -1.54 | 43% | -0.309 |
| FP1 | 3668 | 3422 / 2279 / 0 | 241 | 0.479 | -0.035 | -0.062 | -0.092 | -0.149 | -0.185 | -0.206 | -1.83 | 40% | -0.978 |
| XF1 | 1507 | 1298 / 661 / 663 | 86 | 0.171 | +0.073 | +0.050 | +0.022 | -0.026 | -0.090 | -0.150 | -0.15 | 38% | -1.087 |
| VL1 | 3819 | 3355 / 2413 / 1586 | 221 | 0.439 | +0.022 | -0.000 | -0.029 | -0.076 | -0.133 | -0.175 | -0.78 | 38% | -0.729 |
| VR1 | 3532 | 3254 / 2610 / 0 | 255 | 0.507 | -0.009 | -0.033 | -0.063 | -0.117 | -0.216 | -0.256 | -1.19 | 36% | -0.798 |
| HCL | 1405 | 1091 / 229 / 0 | 304 | 0.604 | -0.093 | -0.107 | -0.150 | -0.195 | -0.210 | -0.221 | -3.5 | 42% | -0.555 |
| HFS | 1405 | 1104 / 229 / 780 | 116 | 0.231 | +0.032 | +0.018 | -0.030 | -0.073 | -0.098 | -0.116 | -0.87 | 51% | +0.054 |
| HCS | 650 | 481 / 207 / 316 | 84 | 0.167 | +0.011 | -0.005 | -0.043 | -0.079 | -0.105 | -0.130 | -0.77 | 50% | +0.007 |
| HFL | 650 | 470 / 207 / 0 | 174 | 0.346 | +0.009 | -0.004 | -0.044 | -0.083 | -0.106 | -0.124 | -1.12 | 46% | -0.121 |
| D2CL | 301 | 247 / 98 / 0 | 54 | 0.107 | +0.197 | +0.167 | +0.137 | +0.083 | +0.004 | -0.070 | 0.42 | 48% | -0.055 |
| D2FS | 688 | 509 / 270 / 360 | 72 | 0.143 | -0.149 | -0.175 | -0.202 | -0.245 | -0.293 | -0.327 | -1.98 | 34% | -1.081 |
| D2CS | 272 | 220 / 112 / 123 | 25 | 0.05 | -0.229 | -0.256 | -0.287 | -0.337 | -0.408 | -0.474 | -1.84 | 39% | -0.461 |
| LSL | 2413 | 2385 / 1898 / 0 | 28 | 0.056 | +0.180 | +0.155 | +0.126 | +0.069 | -0.106 | -0.243 | 0.2 | 35% | -1.112 |
| LSS | 2068 | 2027 / 1685 / 777 | 19 | 0.038 | -0.092 | -0.125 | -0.151 | -0.198 | -0.289 | -0.384 | -0.93 | 39% | -0.528 |
| D2CLa | 115 | 88 / 40 / 0 | 27 | 0.054 | +0.062 | +0.037 | +0.003 | -0.047 | -0.197 | -0.290 | -0.18 | 50% | -0.494 |
| D2CLb | 301 | 211 / 69 / 0 | 88 | 0.175 | -0.042 | -0.066 | -0.097 | -0.144 | -0.204 | -0.260 | -0.91 | 29% | -1.073 |
| LSLa | 6323 | 6267 / 5390 / 0 | 54 | 0.107 | -0.137 | -0.159 | -0.191 | -0.247 | -0.342 | -0.415 | -1.2 | 30% | -1.112 |
| LSLb | 4373 | 3972 / 3232 / 0 | 301 | 0.598 | +0.035 | +0.017 | -0.015 | -0.060 | -0.099 | -0.115 | -1.0 | 38% | -0.207 |
Base configs and refinements are defined in PREREG.md section 5 and PREREG_ADD1.md (D2CLa/b, LSLa/b).

## Gross map on every window (DIAG-A, information only; raw = every signal before the book filters)
| config | T3 raw gross (t) | T2 raw gross (t) | 2024-26 raw gross (t) | T3 book SC | T2 book SC | 2024-26 book SC |
|---|---|---|---|---|---|---|
| D2CL | +0.133 (1.56) | -0.002 (-0.04) | -0.042 (-0.76) | +0.083 | -0.336 | -0.341 |
| D2CLa | +0.089 (0.73) | +0.016 (0.19) | -0.001 (-0.01) | -0.047 | -0.271 | -0.419 |
| D2CLb | +0.043 (0.43) | -0.073 (-0.86) | +0.011 (0.09) | -0.144 | -0.154 | +0.149 |
| D2CS | +0.015 (0.21) | +0.093 (1.16) | +0.036 (0.58) | -0.337 | +0.074 | -0.005 |
| D2FS | -0.062 (-1.0) | -0.119 (-1.89) | +0.003 (0.07) | -0.245 | -0.385 | -0.288 |
| FP1 | +0.031 (1.35) | +0.015 (0.67) | +0.041 (1.48) | -0.149 | -0.000 | -0.095 |
| GG0 | +0.026 (0.43) | +0.172 (2.71) | -0.117 (-2.94) | -0.120 | +0.071 | -0.240 |
| GG1 | +0.017 (0.21) | -0.003 (-0.04) | -0.173 (-3.28) | -0.068 | -0.014 | -0.327 |
| HCL | -0.177 (-6.53) | -0.136 (-4.87) | -0.128 (-3.09) | -0.195 | -0.112 | -0.194 |
| HCS | -0.022 (-0.56) | -0.065 (-2.13) | -0.048 (-1.66) | -0.079 | -0.114 | -0.032 |
| HFL | -0.042 (-1.06) | -0.015 (-0.48) | -0.021 (-0.72) | -0.083 | -0.072 | -0.113 |
| HFS | +0.047 (1.72) | +0.041 (1.43) | -0.006 (-0.15) | -0.073 | -0.153 | -0.119 |
| LSL | +0.047 (0.81) | -0.096 (-3.15) | -0.000 (-0.01) | +0.069 | -0.204 | +0.024 |
| LSLa | +0.042 (0.71) | -0.022 (-0.6) | +0.036 (0.61) | -0.247 | -0.262 | +0.005 |
| LSLb | +0.031 (0.79) | -0.038 (-1.2) | -0.021 (-1.17) | -0.060 | -0.079 | -0.091 |
| LSS | +0.051 (1.15) | -0.051 (-1.43) | +0.026 (0.55) | -0.198 | +0.316 | +0.024 |
| VL1 | +0.004 (0.11) | +0.089 (2.3) | -0.105 (-1.02) | -0.076 | -0.321 | -0.266 |
| VR1 | +0.061 (1.9) | +0.041 (1.39) | +0.015 (0.61) | -0.117 | -0.065 | -0.090 |
| XF1 | -0.004 (-0.09) | +0.067 (1.28) | +0.004 (0.08) | -0.026 | +0.056 | -0.075 |
No config has a positive raw gross with day t >= 2 in two windows. The two t >= 2 positives (GG0 T2 +0.172, VL1 T2
+0.089) flip sign in another window. The shock-continuation long (HCL) is reliably NEGATIVE (t −6.5 / −4.9 / −3.1):
chasing a 5-minute shock bar in small caps loses even before costs (the fade side, HFS, is ~0, not a mirror profit).

## Configs tried and multiple testing
18 scored configs (14 base + 4 refinements, 2 families x 2) + GG0 information-only = 19 run. Lineage before this study
~609 (rounds 1–6); now ~627. One T3 finalist out of 18 at the +0.15 gross bar is what noise produces; T2 removed it.

## Rule-change context
No MCF rule change applies inside a bench window (historical replay of fixed rules). The LR8 fee rates (SEC from
2026-04-04, TAF 2026-01-01) are applied uniformly in r4lib.lr8_cost; the ARENA rulebook (2026-12-02) arena rules
(0.15R cost filter, −2R latch, 0.125% risk) are applied to every window.

## Data hygiene and disclosures
- Locked block: no daily, 5-minute, 1-minute, quote or corporate-action request touches 2024-11-01..2025-02-28
  (asserted in sclib.get callers); daily features are computed per segment so nothing spans the gap; 2025 trades start
  once 20 post-gap sessions exist (~2025-03-31).
- Timestamps: Alpaca bar times are UTC bar starts; converted to minutes from 09:30 ET of the same date (pd.Timestamp
  with tz America/New_York). Decision = close of bar k, entry = open of bar k+1: no feature uses a bar after the decision.
  Daily features use sessions < d only.
- ENG1-A: a new minimal walk (SC5) was needed (no lab frames for these names); it is labelled everywhere; its 1-minute
  re-walk agrees within 0.002R.
- Addendum clock times in PREREG_ADD1 / ADD2 ("~10:40", "~10:55 ET") were mis-estimated; the commit times
  (0a45c05 PREREG, PREREG_ADD_COST, e831dc2 ADD1, b018cbd ADD2) are authoritative and each precedes the scores it covers.
- A bug in the first DIAG run (duplicate row index after concatenating two trade files, which let the book keep extra
  rows) was caught and fixed before any DIAG number was recorded; verdict numbers come from summ.py (single files,
  unaffected).
- Alpaca market-data GETs + one read-only /v2/assets GET only; no orders, no account endpoints, no MarcoFlow calls; no
  secrets written.

## What this means / next steps (backlog, not actions)
1. The small-cap universe does not rescue the search: gross edge ~0 out of the mania years, and spreads at signal time
   (~50–65 bps) are a multiple of what the bench names pay. Simple intraday conditional rules on 5-minute bars do not
   clear costs here either.
2. If small caps are ever revisited, the only honest version costs every trade at the signal-time NBBO and needs data
   we lack (point-in-time borrow / short interest, halts, news/catalyst tags). The 2026 ETB snapshot cannot stand in for
   2021–24 borrow.
3. Keep the rule: mine one window, confirm on the other, check on 2024-26; never call T3-only results evidence.

Files: PREREG.md (+ .sha256), PREREG_ADD_COST.md, PREREG_ADD1.md, PREREG_ADD2.md, sclib.py, dl_daily.py, dl_corp.py,
build_daily.py, dfeat.py, dl_b5.py, cost_calib.py, scengine.py, summ.py, diag.py, checks.py, out/*.json, out/diag_map.csv,
STATUS.md. Data (not in git): scratchpad scd/ (1.6 GB).
