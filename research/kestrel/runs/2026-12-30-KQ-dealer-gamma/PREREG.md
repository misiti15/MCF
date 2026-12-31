Educational only — not financial advice

# KQ-05 Dealer gamma and afternoon momentum — pre-registration (run 2026-12-30-KQ)

Written 2026-12-31, **blind**: no return after 09:50 has been computed or looked at on any session, DEV or HOLDOUT.
The only numbers in this file come from `data/oi.csv.gz` and `data/facts.csv` (decision-time inputs). This run
**measures**. It does not propose a live switch, gate or day-type rule (rule 26: those are ask-first items).

## 1. Numbers first

| item | value |
|---|---|
| Sessions in the study window | 630 |
| Sessions with a valid signal (used in every test) | **599** = 352 DEV + 247 HOLDOUT |
| Excluded | 31: no trailing vol 20 (2025-03-04..03-31), half days 6, no OI 1 (2025-03-03, locked-block stamp), stale OI 4 (2024-03-08, 2024-05-06, 2024-06-07, 2024-06-10; rule in section 4) |
| Configurations registered | **31** (section 8): 3 primary tests, 18 gamma secondaries (one Benjamini-Hochberg family), 10 reference rows that cannot lift a verdict |
| Corrected threshold for a primary test | two-sided p < 0.0167 (Bonferroni over 3), i.e. \|t\| >= 2.39 |
| HOLDOUT power (247 sessions) | 80% power needs a partial R-squared of about 4.2%; the published effect (R-squared about 1.6%) would be found about 1 time in 3 (section 7) |
| Primary signal | **NGR** = (call gamma − put gamma) / (call gamma + put gamma) at the 09:50 price, range −1..+1 |
| NGR, DEV (measurement) | median +0.142, mean +0.105, sd 0.296, 71% of sessions above zero |
| NGR, HOLDOUT (measurement, inputs only) | median +0.049, mean +0.041, sd 0.297, 57% above zero |
| **Main caution found while building** | NGR moves with the morning: rank correlation **+0.73** with the prior close -> 09:50 move (section 4). Every primary test therefore controls for that move. |

## 2. Question and what is new

Does an estimate of SPY dealer gamma, known at 09:50 ET and built from public open interest (OI), tell afternoon
momentum from reversal (Baltussen, Da, Lammers, Martens 2021)? MCF already tested the price-proxy version and it
failed (2-year backtest, check block: 1,352 trades, −8.1 bp per trade, day t −4.82; first-half-hour -> last-half-hour
−6.8 bp, day t −4.1; research/outsider_1222). The only new part is the OI-based estimate.

Mechanism under test (falsifiable): dealers who are short gamma must trade with the move, which adds momentum late
in the day; dealers who are long gamma trade against it, which damps the range and pulls price toward heavy strikes.
The naive convention says call-heavy = dealers long gamma (high NGR), put-heavy = short (low NGR). So the predictions
are: low NGR -> more continuation; high NGR -> less continuation, smaller range, closer finish to the heavy strike.
Tests are two-sided because the sign convention is itself in doubt (SOURCES.md B1, C1).

## 3. Limitations, stated up front

1. **Start-of-day OI only.** Same-day (0DTE) positions opened after 09:30 are invisible, and they are most of the
   volume in these contracts.
2. **The dealer sign is assumed** (calls +, puts −). Public OI does not say who holds what; studies with real
   position data find dealers net long or near flat on expiry days.
3. **One slice of one product.** Only SPY, only the contracts expiring that day. No SPX index options, no futures
   options, no later expiries (their OI as of the day does not exist in this source).
4. **No implied volatility and no VIX.** Gamma uses trailing realised volatility, which lags on shock days.
5. **NGR is partly a price signal.** At 09:50 the spot has already moved; a rally puts it among call strikes. Rank
   correlation with the prior close -> 09:50 move is +0.73. Without a control the test would re-run the failed price
   proxy under a new name.
6. **Calendar load.** Gross gamma on Fridays is about 1.8x other days (DEV median $8.2bn vs $4.5-4.6bn per 1% move);
   NGR on monthly expiry days averages −0.00 (17 DEV sessions) vs +0.11 on other days.
7. **Regime drift.** NGR is lower in the HOLDOUT (mean +0.04 vs +0.11 on DEV). With the DEV cut points frozen the HOLDOUT
   splits 114 low / 69 mid / 64 high, not thirds.
8. **Date-stamp convention.** 136 valid DEV sessions carry the "same day" OI stamp, 216 the "D−1" stamp (mean NGR
   +0.06 vs +0.13). They are assumed to be the same number under two labels; the whole HOLDOUT is "D−1", so the
   HOLDOUT verdict does not depend on that assumption. Input-only support (measurement): total same-day-expiry OI
   is level across the label change (median Mon-Thu about 365-410 thousand contracts under both labels), which
   argues against the "same day" stamp being an end-of-day count (that would include the day's 0DTE trading).
9. **Short sample, post-0DTE era.** A null here means "this public-OI slice carries no usable signal", not "the
   paper is wrong".
10. **Costs.** LR8 on bar prints leaves out the quoted spread (KNOWLEDGE.md 2026-12-28). SPY trades at a penny
    spread (about 0.15-0.2 bp), so the gap is small, but it is stated here.

## 4. The signal (implemented in `code/signal.py`, output `data/signal.csv`)

Inputs: `oi.csv.gz`, `facts.csv` only. The script never opens the minute bars.

- **Price** S = `px_0950` (close of the 09:49 bar: the last trade before 09:50:00).
- **Volatility** sigma = max(`rv20_ann`, **0.08**). The floor binds on 41 DEV and 3 HOLDOUT sessions.
- **Time to expiry** T = (370 / 390) / 252 years (09:50 -> 16:00 as a fraction of a 390-minute session, 252 sessions a
  year). Rate 0, no dividend.
- **Gamma per share** = phi(d1) / (S x sigma x sqrt(T)), d1 = [ln(S/K) + sigma^2 T / 2] / (sigma sqrt(T)). Same for
  calls and puts.
- **Dollar gamma per 1% move** of one contract line = gamma x OI x 100 x S^2 x 0.01. Blank OI = 0.
  `gex_call`, `gex_put` = sums over calls / puts expiring that session. `gex_net` = call − put (calls +, puts −).
  `gex_gross` = call + put.
- **PRIMARY signal: `ngr` = gex_net / gex_gross** (net / gross ratio, −1..+1). Chosen as primary because it needs no
  trailing window, is not inflated by Friday / monthly expiry size, and is comparable across price levels.
  In regressions it enters as `ngr_z` = (ngr − 0.105344) / 0.296082 (DEV mean and sd, frozen).
- **Regimes (frozen DEV terciles):** low = ngr <= **0.03200**; mid = up to **0.24411**; high = above. No separate
  sign split is tested (71% of DEV sessions are above zero, so "negative" is close to the low tercile already).
  The cuts use all DEV sessions, so on DEV a session's regime uses the signal values (never outcomes) of later DEV
  sessions; on the HOLDOUT the cuts are strictly from the past.
- **Unsigned companion: `gross_pct60`** = share of the previous 60 valid sessions with a smaller `gex_gross` (past
  sessions only, at least 40 needed; the window restarts after the locked block). Available on 272 DEV and all 247
  HOLDOUT sessions. Used only in C3 and C7. It is mostly a calendar reading (Friday gross gamma is about 1.8x other
  days), so C3 carries calendar dummies in its baseline.
- `ngr_pct60` (same trailing percentile of NGR) is written to the file but **not tested**: its rank correlation with
  NGR is 0.96, so it would be the same test twice.
- **ALT1 (robustness): `alt1_ngr_prior_close`** = the same ratio at S = prior close, T = 1/252. Known before the open
  and nearly free of the morning move (rank correlation with it −0.17; with NGR +0.43). DEV terciles 0.03647 /
  0.15652, mean 0.074169, sd 0.180847.
- **ALT2 (robustness): `alt2_oi_imbalance`** = (call OI − put OI) / (call OI + put OI) over strikes within one
  expected daily move of the 09:50 price (S x sigma / sqrt(252)); no option model. Rank correlation with NGR 0.98.
  DEV terciles 0.01945 / 0.28560, mean 0.117248, sd 0.356390.
- **Pin strike** K* = strike with the largest call + put OI inside that same band (ties: nearest to S, then lower).
  **Mirror** = 2S − K* (same distance from the 09:50 price, other side).
- **Morning-move control** g_s = ln(px_0950 / prior_close) / (sigma / sqrt(252)): a decision-time input.

Validity: a session is used only if it has OI (not locked, not thin), its OI is not stale, it has `rv20_ann`, and it
is a full day. **Stale OI rule (from the date stamp alone, no outcome):** the stamp is older than D−1 (2024-06-10),
or the stamp is D−1 while the feed still used the "same day" label, i.e. before 2024-09-23 (2024-03-08, 2024-05-06,
2024-06-07: one publication behind; 2024-05-06 shows 219 thousand contracts against about 400 thousand on its
neighbours, the same picture as 2024-06-10). Half days get a signal (T to 13:00) but are excluded from every test.

### Signal distribution (measurement; inputs only, no outcome)

| | n | min | 5% | 25% | median | 75% | 95% | max |
|---|---|---|---|---|---|---|---|---|
| NGR, DEV | 352 | −0.96 | −0.47 | −0.04 | +0.14 | +0.29 | +0.51 | +0.93 |
| NGR, HOLDOUT | 247 | −0.90 | −0.51 | −0.11 | +0.05 | +0.26 | +0.49 | +0.93 |
| ALT1, DEV | 352 | −0.81 | −0.23 | +0.00 | +0.11 | +0.19 | +0.30 | +0.88 |
| ALT1, HOLDOUT | 247 | −0.65 | −0.30 | −0.05 | +0.05 | +0.16 | +0.26 | +0.46 |
| ALT2, DEV | 352 | −1.00 | −0.61 | −0.07 | +0.16 | +0.35 | +0.65 | +0.98 |
| ALT2, HOLDOUT | 247 | −0.96 | −0.59 | −0.17 | +0.06 | +0.28 | +0.59 | +0.97 |
| Gross $bn per 1%, DEV | 352 | 1.07 | 1.85 | 3.86 | 4.84 | 6.18 | 10.0 | 15.9 |
| Gross $bn per 1%, HOLDOUT | 247 | 1.98 | 2.91 | 4.68 | 5.80 | 7.35 | 11.7 | 18.4 |
| Net $bn per 1%, DEV | 352 | −6.43 | −2.07 | −0.13 | +0.62 | +1.57 | +3.12 | +7.72 |
| Net $bn per 1%, HOLDOUT | 247 | −9.12 | −2.73 | −0.64 | +0.31 | +1.36 | +3.14 | +6.97 |
| sigma used, DEV | 352 | 0.080 | 0.080 | 0.095 | 0.120 | 0.148 | 0.445 | 0.537 |
| sigma used, HOLDOUT | 247 | 0.080 | 0.088 | 0.104 | 0.126 | 0.164 | 0.277 | 0.324 |

Regime counts with the frozen cuts: DEV 118 / 117 / 117; HOLDOUT 114 / 69 / 64 (low / mid / high). ALT1 on HOLDOUT
116 / 67 / 64; ALT2 112 / 76 / 59. NGR day-to-day autocorrelation +0.15 (lag 5: +0.11). The pin strike is a $5
multiple on 65% of sessions and a $10 multiple on 44%; it sits below the 09:50 price on 49%; median distance 34 bp
(DEV) / 39 bp (HOLDOUT); 48 sessions (29 DEV, 19 HOLDOUT) have it within 5 bp of the 09:50 price.

## 5. Blocks, prices, returns, costs

- **DEV** = 2024-03-01..2024-10-31 and 2025-03-03..2025-12-31 (352 valid sessions; 165 + 187).
  **HOLDOUT** = 2026-01-02..2026-12-29 (247 valid sessions), **scored once**: all 31 configurations in one script run,
  after the DEV results are written to `results/`. No code, cut, list or rule changes after that run. The locked
  block 2024-11-01..2025-02-28 is never read.
- Nothing is fitted on outcomes except the Block C regressions (walk-forward, below). Tercile cuts and z-scaling
  come from the DEV **signal** only and are frozen above.
- **Price points** (source: `spy_1min.csv.gz`, SIP, raw prices; all results labelled "2-year backtest" for trades and
  "measurement" for everything else):
  - P(t) for measurement = close of the bar starting one minute before t (last trade before t). So P1200 = close of
    the 11:59 bar, P1300 = 12:59, P1530 = 15:29, P1555 = 15:54. **PCL = close of the 15:59 bar** (the 16:00 bar holds
    after-close prints and is not used).
  - Returns that start at 09:50 start at **O0950 = open of the 09:50 bar** (first trade at or after the decision).
  - Trade entries = **open of the bar that starts at the entry time**; time exits = open of the bar at the exit time.
- **Returns** are log returns in bp. ROD_pc = ln(P1530 / prior close). ROD_50 = ln(P1530 / O0950).
  LH = ln(PCL / P1530). m12 = ln(P1200 / O0950), a12 = ln(P1555 / P1200); m13, a13 the same with 13:00.
- **Costs: LR8 only**, from `mcf.costs.lot_costs` with `costs.live_model` of /home/user/MCF/config/default.yaml
  (read-only), applied to every date. Exact call, one lot per trade: `lot_costs(side, entry, 100, [(100, exit_price,
  reason)], None, session, model)["total"] / 100` = cost per share, with side +1 long / −1 short, reason
  `"timestop"` for the time exit and `"stop"` for a stop exit, and the dated fee table as it stands in the config
  (regulatory fees are zero before their first `from` date). That is entry 1 bp + market exit max($0.01, 1 bp) +
  fees = about 2.0-2.2 bp round trip on SPY; a stop exit pays max($0.02, 4 bp) instead of the market-exit charge
  (about 5.0-5.2 bp round trip). Before-cost bp are shown next to after-cost R.
- **R.** 1R = the stop distance = entry price x sigma_used / sqrt(252) x sqrt(h / 390), h = planned holding minutes
  (the one-sigma move expected over the hold; about 21 bp for the 30-minute trade and 59 bp for the 12:00 trade at
  sigma 12%). The stop is live from entry: the first 1-minute bar (entry bar included) whose low (long) or high
  (short) reaches the stop exits at the stop price, or at that bar's open if it opens beyond the stop, and pays the
  LR8 stop cost. Bars checked for the stop: the entry bar up to the bar before the exit bar (15:58 for Block A,
  15:54 for Block B); the exit bar itself is not checked because the trade leaves at its open.
  R = (signed price change − LR8 cost per share) / stop distance. One trade per session at most.
  No trade when the signal return is exactly zero. The stop distance uses `sigma_used` from `data/signal.csv`.
- **Half days** are not in any test, so every 15:30 / 15:55 / 15:59 price point exists on every tested session
  (all 624 full days have 391 one-minute bars; checked on the bar labels only).

## 6. The three analyst blocks

Standard errors everywhere: one row per session, so the day-clustered t is the t of the per-session series;
regressions use **Newey-West (Bartlett) errors, lag 5**; p-values from the normal distribution. Every estimate also
gets a **session bootstrap** 95% interval (10,000 resamples of sessions with replacement, seed 20261230, percentile
method). Every trade row and every signal row shows: n, avg, avg w/o best day, best-day share of the total,
day-clustered t, avg w/o top 2 days (plus win rate, before-cost bp, after-cost R). Fixed meanings, so no analyst
chooses them:
- Trade rows: the six figures are on after-cost R, one row per session. Best-day share is shown only when the
  total is positive ("n/a" otherwise).
- Regression rows (a coefficient, not an average): n = sessions; "avg" = the coefficient; "w/o best day" and
  "w/o top 2 days" = the coefficient re-estimated after dropping the one session (then the two sessions) whose
  removal moves it most toward zero; "best-day share" = 1 − (coefficient w/o best day / coefficient);
  "day-clustered t" = the Newey-West t.
- Each gamma regression is also shown as a plain table: the per-session product sign(signal return) x outcome
  return in bp (A: sign(ROD) x LH; B: sign(m12) x a12) by NGR tercile, with the same six figures. This table is
  descriptive and is not a configuration.
- **Test statistic of a regime trade (A10-A12, B8-B10)**, used for its p-value: Welch t of the mean after-cost R of
  that trade on its regime days minus the mean after-cost R of the same-direction trade (momentum for A10, A11, B8,
  B9; fade for A12, B10) on all other valid days, two-sided, normal p. The trade's own six figures are shown beside
  it.

### Block A — Baltussen replication (last half hour)

- **A1 PRIMARY.** LH = a + b1 ROD_pc + b2 ngr_z + **b3 (ROD_pc x ngr_z)** + b4 g_s + b5 (ROD_pc x g_s) + e.
  Test: b3 = 0, two-sided. Naive prediction: b3 < 0 (more momentum when NGR is low).
- Secondaries: **A2** same with ROD_50 (MCF-anchored). **A3** A1 without the two g_s terms (shows what the control
  removes). **A4** plain slope of LH on ROD_pc, no gamma (replication of the paper). **A5** plain slope on ROD_50.
  **A6** A1 with ALT1. **A7** A1 with ALT2. **A8a / A8b** A1 on DEV only, fitted separately on the "same day"
  stamp sessions (136) and the "D−1" stamp sessions (216); diagnostic, two fits, cannot be scored on the HOLDOUT.
- Trade version (2-year backtest, LR8 in): decision at 15:30 on sign(ROD_pc); entry at the open of the 15:30 bar;
  exit at the open of the 15:59 bar; h = 29; stop 1R. **A9** momentum, all valid days (base rate). **A10**
  momentum, low NGR. **A11** momentum, high NGR. **A12** fade (opposite side), high NGR.
- Designated trade for the PASS bar: A10 if the DEV b3 is negative, A11 if it is positive.

### Block B — MCF-anchored afternoon: continue or reverse

- agree12 = 1 when m12 and a12 have the same sign, 0 when opposite; sessions with either exactly zero are dropped.
- **B1 PRIMARY.** agree12 = a + **b ngr_z** + c g_s + e (linear probability). Test: b = 0, two-sided. Naive
  prediction: b < 0. Reported next to the unconditional base rate of agree12.
- Secondaries: **B2** B1 with the 13:00 split (agree13). **B3** a12 = a + b1 m12 + b2 ngr_z + b3 (m12 x ngr_z) +
  b4 g_s + b5 (m12 x g_s); test b3. **B4** agreement rate in each NGR tercile vs the base rate; test = agreement
  rate in the low tercile minus the high tercile (two-proportion z), no control; the mean of sign(m12) x a12 per
  tercile is shown beside it (descriptive). **B5** B1 with ALT1. **B6** B1 with ALT2.
- Trade version: decision at 12:00 on sign(m12); entry at the open of the 12:00 bar; exit at the open of the 15:55
  bar; h = 235; stop 1R. **B7** momentum, all valid days. **B8** momentum, low NGR. **B9** momentum, high NGR.
  **B10** fade, high NGR.
- Designated trade for the PASS bar: B8 if the DEV b is negative, B9 if positive.

### Block C — volatility, range, pinning (no trade version)

- Target y = ln[(highest high − lowest low over the bars 09:50..15:59) / O0950].
- Baseline X0 = constant, ln[(high_0930_0950 − low_0930_0950) / px_0950], ln(sigma_used), g_s, |g_s|.
- **C1 PRIMARY.** Out-of-sample lift from adding ngr_z to X0. One expanding walk-forward for both blocks: ordinary
  least squares, both models refitted before every session on all earlier valid sessions (by date; earlier HOLDOUT
  sessions join the fit as they pass), first forecast after 120 sessions. DEV score = the 232 DEV forecasts;
  HOLDOUT score = the 247 HOLDOUT forecasts. Lift = 1 − SSE(with signal) / SSE(baseline). Test: Clark-West adjusted
  statistic for nested models, Newey-West lag 5, one-sided, threshold t >= 2.39 (stricter than the one-sided 2.13
  that Bonferroni would allow; kept on purpose). Naive prediction: negative coefficient (high NGR -> smaller
  range). Coefficient sign for the pass bar: DEV sign = coefficient of ngr_z in one fit on all 352 DEV sessions;
  HOLDOUT sign = the same specification fitted on the 247 HOLDOUT sessions alone (used for the sign only).
- Secondaries: **C2** target ln(|ln(PCL / O0950)| + 1 bp). **C3** C1 with `gross_pct60` instead of ngr_z (unsigned;
  on the sessions that have it, baseline scored on the same sessions, first forecast after 120 of those sessions;
  Friday and monthly-expiry dummies in the baseline, because gross gamma is largely a calendar reading). **C4** C1
  with Friday and monthly-expiry dummies added to the baseline. **C5** C1 with ALT1.
- Reference: **C8** C1 scored the frozen way (both models fitted once on all 352 DEV sessions, then 247 HOLDOUT
  forecasts with no refit). Shown because NGR's level drifts (HOLDOUT mean ngr_z about −0.22): a frozen fit can
  gain or lose "lift" from a level shift alone (KNOWLEDGE.md, stale-level lesson). Cannot lift a verdict.
- Pinning. D_K = |PCL − K*|, D_M = |PCL − mirror|. Sessions with K* within 5 bp of the 09:50 price are dropped
  (the two levels coincide). **C6** share of sessions with D_K < D_M, all valid days, vs 0.5 (z-test), plus the
  median of D_K − D_M in bp. **C7** the same share on days with gross_pct60 >= 2/3 vs days with gross_pct60 <= 1/3
  (difference of shares, two-proportion z). Known confound, stated now: K* is usually a round number and the mirror is not, so C6
  cannot separate an OI pin from a round-number pull, so C6 is a reference row; C7 (high vs low gamma, both round)
  is the cleaner read. C7's high-gamma group is mostly Fridays and monthly expiries; its Friday share is reported.

## 7. Multiple testing, pass bars, power

**Multiple testing.** 31 configurations in total, all reported, failures first, in three classes:
- **3 primaries** (A1, B1, C1), judged by Bonferroni: two-sided p < 0.05 / 3 = 0.0167 on the HOLDOUT (C1: one-sided
  Clark-West t >= 2.39).
- **18 gamma secondaries**, one Benjamini-Hochberg family at q = 0.10 on their HOLDOUT p-values: A2, A6, A7, A10,
  A11, A12, B2, B3, B5, B6, B8, B9, B10, C2, C3, C4, C5, C7. A survivor needs the same sign on DEV; a regime trade
  also needs its own HOLDOUT avg R after LR8 > 0 and avg R w/o best day > 0. A survivor is reported as "secondary
  survivor" and can lift a block to PROMISING at most, never to PASS.
- **10 reference rows**, reported with their p-values but outside the family and unable to lift any verdict,
  because they do not test the gamma estimate or do not control for the morning move: A3 (no control), A4, A5, A9,
  B7 (no gamma at all: base rates), A8a, A8b (DEV-only diagnostic), B4 (no control), C6 (round-number confound),
  C8 (frozen fit).

**Per block, fixed now:**

| verdict | Block A and Block B | Block C |
|---|---|---|
| **PASS** | HOLDOUT primary p < 0.0167 with the same sign as on DEV, AND the designated trade on the HOLDOUT has avg R after LR8 > 0 and avg R w/o best day > 0 | HOLDOUT Clark-West t >= 2.39, HOLDOUT lift > 0, DEV walk-forward lift > 0, same coefficient sign on DEV and HOLDOUT |
| **PROMISING** | not PASS, and one of: (i) HOLDOUT primary same sign as DEV with \|t\| >= 1.96; (ii) a gamma secondary of the block survives Benjamini-Hochberg (conditions above) | not PASS, and one of: (i) HOLDOUT Clark-West t >= 1.96 with lift > 0 and DEV lift > 0; (ii) a gamma secondary (C2, C3, C4, C5, C7) survives Benjamini-Hochberg with the same sign on DEV |
| **FAIL** | anything else | anything else |

How easy is PROMISING if nothing is there (computed now, no outcome): each primary clears (i) by luck about 2.5% of
the time and the secondary family adds at most about 5%, so a run with no real effect is still called PROMISING
roughly **1 time in 8**. PASS by luck: under 1%. A PROMISING here is weak evidence and must be written that way.

**Run verdict.** PASS if at least one block passes; PROMISING if none passes and at least one is promising; FAIL
otherwise. "No lift" is a valid result. A PASS or PROMISING is a **measurement**: at most a backlog card or a
feature for Kestrel-M for the owner to consider. A gamma switch or gate on existing setups is a rule-26 ask-first
item and is not proposed by this run. What would count as salvageable even on a FAIL of A and B: C1 / C3 as a
day-size input, or C7 as a late-day target level.

**Power (computed before any outcome).** HOLDOUT n = 247; corrected threshold |t| >= 2.39.
- Regression tests (A1, B3, C1): 80% power needs an expected t of 3.24, i.e. a partial correlation of about 0.21
  (partial R-squared about 4.2%); 50% power at 0.15 (2.3%). The published first-half-hour effect is R-squared about
  1.6% (search summary, unverified): expected t about 2.0, power about 34%. The interaction with gamma is a smaller
  piece of that, and the +0.73 link between NGR and the morning move roughly doubles its variance. **A true effect
  of the published size will probably not pass; only a large one can.**
- B1: with no control one sd of NGR must shift the agreement rate by about 10 points for 80% power; with the
  morning-move control about 15 points.
- Trades: with an R standard deviation near 1, the low regime (114 HOLDOUT trades) gives a standard error of about
  0.09R and the high regime (64) about 0.13R; day t >= 2 needs about +0.19R / +0.25R per trade after costs (roughly
  6-7 bp before costs on the 30-minute trade).
- DEV n = 352: |t| >= 2 needs a partial correlation of about 0.11.

## 8. Configurations (31)

| # | id | block | kind | what | signal |
|---|---|---|---|---|---|
| 1 | A1 | A | **PRIMARY** regression | LH on ROD_pc x ngr_z, with morning-move controls | NGR |
| 2 | A2 | A | secondary regression | same, ROD_50 | NGR |
| 3 | A3 | A | reference regression | A1 without controls | NGR |
| 4 | A4 | A | reference regression | LH on ROD_pc, no gamma | none |
| 5 | A5 | A | reference regression | LH on ROD_50, no gamma | none |
| 6 | A6 | A | secondary regression | A1 form | ALT1 |
| 7 | A7 | A | secondary regression | A1 form | ALT2 |
| 8 | A8a | A | reference, DEV only | A1 on "same day" stamp sessions | NGR |
| 9 | A8b | A | reference, DEV only | A1 on "D−1" stamp sessions | NGR |
| 10 | A9 | A | reference trade | momentum 15:30 -> 15:59, all days | none |
| 11 | A10 | A | secondary trade | momentum, low regime | NGR |
| 12 | A11 | A | secondary trade | momentum, high regime | NGR |
| 13 | A12 | A | secondary trade | fade, high regime | NGR |
| 14 | B1 | B | **PRIMARY** regression | agree12 on ngr_z + g_s | NGR |
| 15 | B2 | B | secondary regression | agree13 | NGR |
| 16 | B3 | B | secondary regression | a12 on m12 x ngr_z, with controls | NGR |
| 17 | B4 | B | reference rates | agreement, low vs high tercile, no control | NGR |
| 18 | B5 | B | secondary regression | B1 form | ALT1 |
| 19 | B6 | B | secondary regression | B1 form | ALT2 |
| 20 | B7 | B | reference trade | momentum 12:00 -> 15:55, all days | none |
| 21 | B8 | B | secondary trade | momentum, low regime | NGR |
| 22 | B9 | B | secondary trade | momentum, high regime | NGR |
| 23 | B10 | B | secondary trade | fade, high regime | NGR |
| 24 | C1 | C | **PRIMARY** forecast lift | log range 09:50 -> 15:59, expanding refit | NGR |
| 25 | C2 | C | secondary forecast lift | log absolute move | NGR |
| 26 | C3 | C | secondary forecast lift | log range, calendar dummies in baseline | gross_pct60 |
| 27 | C4 | C | secondary forecast lift | log range, calendar dummies in baseline | NGR |
| 28 | C5 | C | secondary forecast lift | log range | ALT1 |
| 29 | C6 | C | reference pinning | close nearer K* than mirror, all days | pin strike |
| 30 | C7 | C | secondary pinning | same, high vs low gross gamma days | gross_pct60 |
| 31 | C8 | C | reference forecast lift | C1 with a frozen DEV fit | NGR |

Count check: 3 primary + 18 secondary + 10 reference = 31. Signal definitions built: 5 (NGR, ALT1, ALT2,
gross_pct60, and ngr_pct60 which is written but not tested).

Signal builds run before the freeze: 2 (the author's, then the critic's rebuild with the stale-OI rule of
section 4); no outcome was available to choose between them. Any configuration added after the freeze must be
numbered 32+ and labelled "post hoc".

## 9. Decisions on the builder's open issues

1. **2025-03-03** (OI stamped inside the locked block, blanked): excluded.
2. **2024-06-10** (OI two sessions stale): excluded, with 2024-03-08, 2024-05-06 and 2024-06-07 (one publication
   stale) under the stamp rule of section 4.
3. **16:00 bar**: not used; the last regular price is the close of the 15:59 bar.
4. **09:50 price**: the signal uses `px_0950` (close of the 09:49 bar); returns and trades start at the open of
   the 09:50 bar.
5. **Half days** (6): excluded from every test.
6. **No trailing vol** (2025-03-04..03-31, 20 sessions): excluded; no fallback volatility.
7. **Date-stamp convention**: assumed the same number; checked by A8a / A8b on DEV.

## 10. Rules for the analysts

- Load `data/signal.csv` and keep `valid == 1`. Filter to `block == "DEV"` **before** computing any outcome; the
  HOLDOUT outcomes are computed only in the single final scoring run.
- No data pulls are needed (bars are on disk). Never read anything dated 2024-11-01..2025-02-28.
- Label every number: "2-year backtest" (trade rows on historical bars, engine: this run's bar script, LR8 costs)
  or "measurement". No new signal, cut point, horizon, stop or control beyond this file.
- An adversarial pass then tries to break the result (look-ahead in price points, the morning-move confound, one-day
  carry, calendar load, cost basis); its numbers win where it disagrees.

## 11. Files

- `PREREG.md` (this file)
- `code/signal.py` — the signal as registered (inputs: `oi.csv.gz`, `facts.csv`)
- `data/signal.csv` — 630 rows, one per session (0.16 MB); `data/signal_cuts.json` — frozen DEV cuts and scaling
- `PREREG.sha256` — sha256 of this file and of `code/signal.py` at the freeze

## 12. Critic changes before freeze

Made 2026-12-30 (evening ET) by a separate reviewer, blind: no return after 09:50 was computed. `code/signal.py`
was re-run and three sessions were recomputed by hand, strike by strike, with separate code (2024-07-17,
2025-08-14, 2026-10-07): call gamma, put gamma, NGR, ALT1, ALT2, pin strike and gross_pct60 all match the file to
six digits. Checks that needed no change: no OI stamp after its session (0 rows); one stamp per session; the 09:50
price equals the 09:49 bar close on all 630 sessions; trailing windows restart after the locked block; every full
day has 391 bars starting 09:30 (clock changes handled); 2025-03-03 has no prior close and is excluded.

1. **Stale OI rule widened (signal.py + sections 1, 4, 9).** 2024-03-08, 2024-05-06 and 2024-06-07 carry a D−1
   stamp inside the "same day" label era: one publication behind. Excluded by a stamp rule instead of one
   hard-coded date. Valid sessions 602 -> 599 (DEV 355 -> 352); cuts and scaling re-frozen (NGR terciles 0.03200 /
   0.24411, was 0.03313 / 0.24431).
2. **Reference rows cannot lift a verdict (section 7).** Before, a plain replication with no gamma in it (A4, A5,
   A9, B7), an uncontrolled test that re-runs the price proxy (A3, B4), the round-number pin (C6) or a DEV-only
   p-value (A8) could have made a block PROMISING. The Benjamini-Hochberg family is now the 18 gamma secondaries.
3. **PROMISING bar raised** from |t| >= 1.65 to 1.96 on the HOLDOUT primary; rule (ii) "|t| >= 2 on both blocks"
   removed (it is inside the new rule (i)); Block C (i) also needs DEV lift > 0. Chance of a false PROMISING stated
   (about 1 in 8).
4. **Regime-trade test statistic defined** (regime vs the same trade on other days, Welch t), plus own-R
   conditions for a trade survivor. Before, "their p-values" was undefined for trades.
5. **Block C scoring changed to an expanding refit** on both blocks; the frozen DEV fit is kept as reference C8.
   Reason: NGR's level drifts and a frozen fit can show lift from the level alone. Coefficient-sign check for the
   C1 pass bar defined. Clark-West threshold noted as one-sided 2.39.
6. **C3 baseline gets Friday and monthly-expiry dummies**; C7's calendar load is stated.
7. **Configuration count 29 -> 31**: A8 is two fits (A8a, A8b), C8 added. Signal definitions built (5) and builds
   run (2) stated.
8. **Free choices closed:** the exact LR8 call (lot size, exit reasons, fee dates); which bars the stop checks; B4
   and C7 test statistics; what "avg w/o best day" means for a regression coefficient; best-day share when the
   total is not positive; half-day handling of the 15:30+ price points.
9. Tercile cuts on DEV use later DEV signal values (inputs only): stated in section 4. Date-stamp limitation
   extended with the input-only OI-level check.
10. `code/signal.py` docstring pointed at section 3; the signal is section 4.
