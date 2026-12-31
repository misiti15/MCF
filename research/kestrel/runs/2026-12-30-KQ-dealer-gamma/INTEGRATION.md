Educational only — not financial advice

# KQ-05 dealer gamma and afternoon momentum — integration (run 2026-12-30-KQ)

Inputs read: ANALYST_A.md, ANALYST_B.md, ANALYST_C.md, REPLICATION.md, SKEPTIC_1.md, SKEPTIC_2.md, PREREG.md and the
JSON files in `results/`. This note measures. It proposes no live switch, gate or day-type rule (rule 26: those are
ask-first items). Sources: trade rows = "2-year backtest" (this run's 1-minute bar script, LR8 costs in);
everything else = "measurement".

## 1. Numbers first

| item | value |
|---|---|
| **Run verdict (pre-registered bars only)** | **FAIL** — Block A FAIL, Block B FAIL, Block C FAIL. Not an infrastructure failure: data, signal, scoring and costs all replicate. |
| A1 primary, HOLDOUT (measurement, 247 sessions) | coefficient −0.0117, registered t −0.83, p 0.41 (bar: \|t\| >= 2.39 pass, 1.96 promising) |
| B1 primary, HOLDOUT (measurement, 247 sessions) | −1.7 points of agreement rate per 1 sd of the signal, t −0.39, p 0.70; sign opposite to DEV |
| C1 primary, HOLDOUT (measurement, 247 forecasts) | lift +2.42%, registered Clark-West t 1.89, one-sided p 0.029 (bar: 2.39 pass, 1.96 promising) |
| Designated trades, HOLDOUT (2-year backtest, LR8 in) | A10: 114 trades, −0.168R; B9: 64 trades, −0.082R. Both lose. |
| Multiple testing | Bonferroni over the 3 primaries: 0 pass. Benjamini-Hochberg (q 0.10) over the 18 gamma secondaries: 0 survivors, under either p-value convention. |
| Configurations tried, everything counted | **60** = 31 registered + 29 post hoc (1 analyst A, 5 skeptic 1, 23 skeptic 2). Plus 21 alternative-statistic looks at registered rows (section 6). Integration added 0. |
| Skeptic findings | 17 (9 + 8): 15 accepted, 2 accepted in part, 0 rejected outright. 0 change a verdict; 11 change a number or a sentence. |
| Analysts vs replication | 3 of 3 primaries equal to the printed digits on both blocks; 16 of 16 trade rows equal in skeptic 1's own trade loop. 4 small differences found, all explained (section 3); no bug. |
| My re-run (scratch copy, files on disk, 0 API requests) | `signal.py`, analysts A / B / C (DEV + HOLDOUT), `replicate.py`, `skeptic_1.py checks`, `skeptic_2.py`: signal and cuts byte-identical; every result JSON identical except a time stamp (C) and a file-listing section (skeptic 1). |

In plain words: a gamma estimate built from start-of-day, same-day-expiry SPY open interest does **not** tell
afternoon momentum from reversal. The one thing with a pulse is day size (call-heavy days had a somewhat smaller
rest-of-day range in both blocks), and it failed the bar set in advance, is weaker than first written, is about
half "yesterday's move", and uses a number this data feed does not deliver by 09:50.

## 2. Final agreed numbers

The registered statistic decides the verdict. Where a skeptic showed that statistic to be too kind, the honest
figure is shown next to it and the old reading is struck through. All regression and lift rows are measurements.

### Primaries

| test | block | n | estimate | registered t (p) | honest companion | w/o best day | best-day share | w/o top 2 days | bar met |
|---|---|---|---|---|---|---|---|---|---|
| A1 (day's move x gamma -> last half hour) | DEV | 352 | −0.0504 | Newey-West −3.08 (0.002) | ~~"t −3.08"~~ -> leverage-robust t **−1.86**; session-bootstrap p 0.17; without April 2025: −0.0117, t −0.53 | −0.0326 | 35% | +0.0074 | (DEV is not the bar) |
| A1 | HOLDOUT | 247 | −0.0117 | −0.83 (0.41) | leverage-robust t −0.60; bootstrap p 0.51 | +0.0009 | 107% | +0.0084 | no |
| B1 (agreement rate on gamma) | DEV | 352 | +0.0090 | +0.23 (0.82) | leverage-robust t +0.20 | −0.0018 | 120% | −0.0110 | (DEV is not the bar) |
| B1 | HOLDOUT | 247 | −0.0174 | −0.39 (0.70) | leverage-robust t −0.34; bootstrap interval −11.7 .. +8.4 points | −0.0052 | 70% | +0.0076 | no |
| C1 (range-forecast lift) | DEV | 232 | +2.72% | Clark-West 2.41 (one-sided 0.008) | dividend-corrected prior close: ~~+2.72%, t 2.41~~ -> **+2.30%, t 2.20**; without April 2025: +1.54%, t 1.80 | +2.30% | 15% | +1.89% | (DEV is not the bar) |
| C1 | HOLDOUT | 247 | +2.42% | 1.89 (one-sided 0.029) | ~~"missed by 0.07"~~ -> t 1.45 .. 2.16 over error lags 0-20; 1.50 without 2026-11-20; dividend-corrected 1.90; block-bootstrap chance of lift <= 0: 19% | +1.45% | 40% | +1.01% | no |

Day-clustered t = the registered t in each row (one row per session; Newey-West lag 5, as PREREG section 6 defines).

### Secondaries and reference rows, HOLDOUT (DEV in brackets)

Regression and lift rows (measurement):

| id | kind | n | estimate HOLDOUT (DEV) | t HOLDOUT (DEV) | p HOLDOUT | w/o best day | best-day share | w/o top 2 days |
|---|---|---|---|---|---|---|---|---|
| A2 | secondary | 247 | −0.0182 (−0.0736) | −1.02 (−2.96) | 0.308 | +0.0034 | 119% | +0.0182 |
| A3 | reference | 247 | −0.0117 (−0.0172) | −1.06 (−1.07) | 0.290 | −0.0054 | 54% | +0.0024 |
| A4 | reference | 247 | −0.0198 (−0.0087) | −1.78 (−0.32) | 0.075 | −0.0144 | 27% | −0.0096 |
| A5 | reference | 247 | −0.0102 (+0.0032) | −0.52 (+0.09) | 0.605 | +0.0031 | 130% | +0.0078 |
| A6 | secondary | 247 | −0.0035 (−0.0299) | −0.32 (−3.71) | 0.748 | +0.0079 | 326% | +0.0121 |
| A7 | secondary | 247 | −0.0074 (−0.0481) | −0.51 (−2.15) | 0.611 | +0.0082 | 211% | +0.0142 |
| A8a / A8b | reference, DEV only | 136 / 216 | (−0.0113 / −0.0597) | (−0.37 / −3.79) | not scored | (+0.0086 / −0.0360) | (177% / 40%) | (+0.0261 / +0.0239) |
| B2 | secondary | 246 | +0.0021 (+0.0306) | +0.04 (+0.68) | 0.968 | −0.0076 | 460% | −0.0157 |
| B3 | secondary | 247 | −0.2197 (−0.0623) | ~~−2.19~~ registered; leverage-robust **−0.98** (−0.54) | 0.029 registered; bootstrap 0.31 | −0.0166 | 92% | +0.0363 |
| B4 | reference | 247 | low − high +4.5 points (−2.1) | z +0.58 (−0.33) | 0.564 | n/a (two rates) | n/a | n/a |
| B5 | secondary | 247 | −0.0169 (+0.0121) | −0.54 (+0.51) | 0.590 | −0.0088 | 48% | −0.0006 |
| B6 | secondary | 247 | +0.0042 (+0.0203) | +0.09 (+0.48) | 0.925 | −0.0043 | 202% | −0.0128 |
| C2 | secondary | 247 | lift +0.31% (+1.00%) | 0.91 (1.68) | 0.182 one-sided | −0.10% | 134% | −0.48% |
| C3 | secondary | 247 | lift −1.11% (+4.45%) | 0.91 (2.89) | 0.181 one-sided | −0.58% | 48% | −0.10% |
| C4 | secondary | 247 | lift +2.46% (+3.02%) | 1.93 (2.53) | 0.027 one-sided | +1.43% | 42% | +0.99% |
| C5 | secondary | 247 | lift +2.38% (+1.56%) | 1.85 (1.71) | 0.032 one-sided | +1.52% | 36% | +1.14% |
| C6 | reference | 228 | 50.4% nearer the big strike (51.7%) | z +0.13 (+0.61) | 0.895 | pin edge −4.3 bp | n/a | −5.1 bp |
| C7 | secondary | 77 / 87 | +13.3 points (−2.9) | z +1.70 (−0.38) | 0.089 | n/a (two rates) | n/a | n/a |
| C8 | reference | 247 | lift +1.91% | 1.62 | 0.052 one-sided | +0.73% | 61% | +0.29% |

Trade rows (2-year backtest, LR8 in, R after costs; best-day share n/a everywhere because every total is negative):

| id | kind | block | n | avg R | w/o best day | day-clustered t | w/o top 2 days | regime-vs-rest p |
|---|---|---|---|---|---|---|---|---|
| A9 momentum 15:30 -> 15:59, all days | reference | DEV / HOLDOUT | 352 / 247 | −0.186 / −0.183 | −0.195 / −0.202 | −4.24 / −4.14 | −0.203 / −0.210 | n/a |
| A10 momentum, low gamma (designated) | secondary | DEV / HOLDOUT | 118 / 114 | −0.268 / −0.168 | −0.284 / −0.209 | −3.44 / −2.33 | −0.301 / −0.225 | 0.193 / 0.745 |
| A11 momentum, high gamma | secondary | DEV / HOLDOUT | 117 / 64 | −0.111 / −0.273 | −0.137 / −0.291 | −1.32 / −4.27 | −0.160 / −0.308 | 0.255 / 0.151 |
| A12 fade, high gamma | secondary | DEV / HOLDOUT | 117 / 64 | −0.098 / −0.017 | −0.136 / −0.036 | −1.18 / −0.25 | −0.157 / −0.054 | 0.438 / 0.474 |
| B7 momentum 12:00 -> 15:55, all days | reference | DEV / HOLDOUT | 352 / 247 | −0.026 / −0.067 | −0.035 / −0.076 | −0.73 / −1.65 | −0.043 / −0.084 | n/a |
| B8 momentum, low gamma | secondary | DEV / HOLDOUT | 118 / 114 | −0.011 / −0.061 | −0.024 / −0.081 | −0.18 / −0.86 | −0.037 / −0.098 | 0.761 / 0.892 |
| B9 momentum, high gamma (designated) | secondary | DEV / HOLDOUT | 117 / 64 | −0.006 / −0.082 | −0.032 / −0.097 | −0.08 / −1.64 | −0.055 / −0.112 | 0.701 / 0.776 |
| B10 fade, high gamma | secondary | DEV / HOLDOUT | 117 / 64 | −0.056 / −0.022 | −0.091 / −0.039 | −0.82 / −0.44 | −0.103 / −0.049 | 0.593 / 0.996 |
| #32 post hoc: fade 15:30 -> 15:59, all days | not registered | DEV / HOLDOUT | 352 / 247 | −0.044 / ~~−0.064~~ **−0.063** | −0.058 / −0.074 | −0.86 / −1.39 | −0.072 / −0.083 | n/a |

LR8 cost (checked by skeptic 1, one trade by hand): 2.0-2.2 bp on a time exit, about 5 bp on a stop exit; average
2.3-2.9 bp per trade. Median 1R = 20.7 bp (Block A) and 59.0 bp (Block B), so the cost is 11% and 3.6% of 1R.

### The one repeatable fact (no gamma in it; reference only)

sign(day's move from the prior close) x last-half-hour return, all valid days, before costs (measurement):

| block | n | avg bp | w/o best day | best-day share | day-clustered t | w/o top 2 days |
|---|---|---|---|---|---|---|
| DEV, registered 15:59 price | 352 | −3.26 | −3.55 | n/a | −2.57 | −3.73 |
| HOLDOUT, registered 15:59 price | 247 | −2.69 | −3.01 | n/a | −2.30 | −3.25 |
| DEV, to the official close (post hoc) | 352 | −2.60 | −3.03 | n/a | −1.95 | −3.33 |
| HOLDOUT, to the official close (post hoc) | 247 | −2.46 | −2.79 | n/a | −2.08 | −3.02 |

Agreed wording: ~~"about 3 bp, day t −2.3 to −2.6"~~ -> "2.5 to 3.3 bp against the day's move, day t −1.95 to
−2.57, depending on the closing price used". It is below the LR8 cost (the fade loses −0.044R / −0.063R). Not a
trade. It matches the earlier price-proxy failure (research/outsider_1222).

## 3. Analysts vs replication, per primary test

| test | analyst DEV / HOLDOUT | replication DEV / HOLDOUT | skeptic 1 own code | skeptic 2 own code | agree |
|---|---|---|---|---|---|
| A1 coefficient (t) | −0.0504 (−3.08) / −0.0117 (−0.83) | same | same | same | yes |
| B1 coefficient (t) | +0.0090 (+0.23) / −0.0174 (−0.39) | same | same | same | yes |
| C1 lift (Clark-West t) | +2.72% (2.41) / +2.42% (1.89) | same | same | same | yes |
| Signal (NGR), 599 sessions | — | max difference 0.0000005, 0 sign flips | same | — | yes |
| Trade rows A9-A12, B7-B10 | 16 rows | not covered | 16 of 16 equal | — | yes |

Four small differences between the codes, each traced to its cause (no bug in any of them):

| difference | values | cause | agreed |
|---|---|---|---|
| "Plain" loss-difference t for C1 (no Clark-West adjustment); not a registered statistic | replication and skeptic 1: 1.69 DEV / 1.17 HOLDOUT; analyst C and skeptic 2: 1.60 / 1.03 | the first pair divides by the plain standard error, the second by the Newey-West lag-5 error (`replicate.py` line 157 vs `analyst_C.py` line 198) | quote both: 1.60-1.69 DEV, 1.03-1.17 HOLDOUT. Either way far below 1.96. |
| C1 lift w/o best day / top 2, HOLDOUT | skeptic 1: +1.39% / +0.96%; the other three: +1.45% / +1.01% | skeptic 1 keeps the full baseline error in the denominator after dropping the day; the others recompute the ratio on the remaining days | +1.45% / +1.01% (ratio recomputed) |
| DEV tercile sizes | replication 117 / 118 / 117; analysts 118 / 117 / 117 | replication used the cut as printed (0.03200); the frozen cut is 0.0320045, and 2025-09-22 (NGR 0.032004) sits between them | the frozen file value (118 / 117 / 117). Moves one session in descriptive tercile tables; no test |
| Fade on all days, HOLDOUT | analyst A −0.064R (derived as a weighted mean); skeptic 1 direct run −0.0633R | rounding of the derived figure | −0.063R |

## 4. Skeptic findings: what was done with each

Severity: **major** = changes what may be claimed; **number** = changes a quoted number or sentence;
**cosmetic** = wording or bookkeeping; **clears** = a risk checked and found clean. "Re-run" = reproduced by me in
a scratch copy from the files on disk.

| # | finding | severity | action | number before -> after |
|---|---|---|---|---|
| S1-1 | The tested OI count (stamp D−1) is public before the open, but Alpaca's contracts endpoint showed the D−2 stamp at 23:14 ET on the session itself (1 observation) | major for any later use; none for the verdict | **Accepted in part.** The claim is restated. The inference "a live reader sees the stale count every day" is not accepted as fact: it rests on one evening (base rate of a stale day about 1%). No backtest number changes. | ~~"known at 09:50 ET"~~ -> "published before the open, but not shown to be available by 09:50 from this endpoint" |
| S1-2 | Ex-dividend days (9 valid sessions) sit in the raw prior close used for the morning-move control | number | **Accepted.** Re-run. Registered numbers keep the registered raw prior close; the dividend-corrected figure is quoted next to them. | C1 DEV lift ~~+2.72% (t 2.41)~~ -> +2.30% (t 2.20); C1 HOLDOUT 2.42% (1.89) -> 2.44% (1.90); A1 HOLDOUT −0.0117 (−0.83) -> −0.0113 (−0.79); B1 +0.0090 / −0.0174 -> +0.0102 / −0.0191 |
| S1-3 | The last-half-hour return stops at the 15:59 bar; the closing auction was 96 bp away on 2025-04-09 | number (DEV only) | **Accepted** as a sensitivity. Re-run. The 15:59 price was registered and stays the verdict basis. | A1 DEV −0.0504 (t −3.08) -> −0.0773 (t −3.35) to the official close; A1 HOLDOUT −0.0117 (−0.83) -> −0.0162 (−1.03); A4 DEV −0.0087 -> +0.0191; reversal ~~"about 3 bp"~~ -> 2.5-3.3 bp |
| S1-4 | Analyst A's "fade on all days" number was derived, not run | number | **Accepted.** Re-run directly; numbered #32 post hoc. | DEV −0.044R -> −0.044R; HOLDOUT ~~−0.064R~~ -> −0.063R |
| S1-5 | Does the OI count already contain the session's own trading? | clears | **Accepted.** Re-run. Slope of the OI centre on the session's own move +0.003 (t 0.17) and +0.002 (t 0.08); the control slope is −0.12 (t −4.6) and −0.27 (t −7.4). No look-ahead in either stamp era. | none |
| S1-6 | Bar labels, price points, clock changes, half days, locked block | clears | **Accepted.** 0 rows, stamps or look-backs in 2024-11-01..2025-02-28. | none |
| S1-7 | Costs and R | clears | **Accepted.** One correction of wording: the prereg's "about 2.0-2.2 bp round trip" is the time-exit cost only. | cost per trade ~~2.0-2.2 bp~~ -> 2.3-2.9 bp average once stop exits are in |
| S1-8 | Family check; `results/B_holdout.md` has a section added by hand | cosmetic | **Accepted.** The JSON numbers equal my re-run. | none |
| S1-9 | Order of events could not be proved from file times | cosmetic | **Resolved with evidence.** Git shows PREREG.md, signal.py and signal.csv committed and pushed at 04:05:42 UTC (commit 8203fb8b, "0 scored"); the committed files hash to PREREG.sha256; every result file is later (04:07-04:16 UTC). | none |
| S2-1 | The Newey-West t overstates the interaction regressions: one session holds up to 52% of the weight | number | **Accepted.** Re-run. The registered t stays the bar statistic (PREREG section 6); the leverage-robust t is the one to quote for strength of evidence. No bar is crossed in either direction. | A1 DEV t ~~−3.08~~ -> −1.86; A1 HOLDOUT −0.83 -> −0.60; A2 DEV −2.96 -> −2.79; B3 HOLDOUT ~~−2.19~~ -> −0.98; A1 DEV without April 2025: −0.0117, t −0.53 |
| S2-2 | C1 HOLDOUT "missed PROMISING by 0.07" hides how soft the statistic is | number | **Accepted.** Re-run. Wording in ANALYST_C.md corrected (appendix there). | ~~"narrowly", "short by 0.07 of a t"~~ -> t 1.45-2.16 over error lags 0-20; 1.50 without 2026-11-20; lift without top 5 days −0.18%; 2026 first half +5.75% vs second half −0.50%; chance of lift <= 0: 19% |
| S2-3 | About half of the C1 / C5 lift is the prior day's move | number | **Accepted.** Re-run. Post hoc, so it cannot lift or lower a verdict; it changes the reading of C5. | HOLDOUT lift with the prior day's return in the baseline: +2.14% (t 1.87) -> +0.99% (t 1.21); ALT1 +2.24% -> +1.04%. ~~"C5 shows it is not the morning move in disguise"~~ -> "not the morning move; about half is the prior day's move" |
| S2-4 | Benjamini-Hochberg family mixes one-sided (C2-C5) and two-sided p-values; C3 enters with a negative lift | cosmetic | **Accepted.** Both conventions shown in section 5. | survivors 0 -> 0 |
| S2-5 | "HOLDOUT scored once in one script run" was in fact four scripts (three analysts and the replication) | cosmetic | **Accepted in part.** Wording corrected. No evidence of a changed cut, list or rule: hashes match, the frozen cuts are in git before any score, and my re-run reproduces every file. This is a process deviation from PREREG section 5, stated here. | ~~"one script run"~~ -> "once per script, four scripts, no change between" |
| S2-6 | Configuration count; analyst A's un-registered number | cosmetic | **Accepted.** Count in section 6. | ~~31~~ -> 60 |
| S2-7 | Power and false-positive statements | cosmetic | **Accepted.** PREREG.md is frozen and is not edited; corrections live here. | chance of a false PROMISING ~~"about 1 in 8"~~ -> 1 in 8 to 1 in 6; trade standard error ~~0.09-0.13R~~ -> 0.06-0.09R; analyst C's ~~"found about half the time"~~ -> 47% for PROMISING-or-better, 31% for PASS |
| S2-8 | The last-half-hour reversal survives every check and is not gamma | clears | **Accepted.** Without April 2025: −2.95 bp, day t −2.53 (n 331). | none |

No finding was rejected outright. Two were accepted in part (S1-1: one observation is not a daily fact; S2-5: a
process deviation with no sign of harm).

## 5. Multiple testing, corrected outcome

- **Primaries (Bonferroni over 3, HOLDOUT):** needs two-sided p < 0.0167 (\|t\| >= 2.39; C1 one-sided t >= 2.39).
  A1 p 0.41, B1 p 0.70, C1 t 1.89. **0 of 3 pass.** None reaches the PROMISING line (1.96) either.
- **18 gamma secondaries (Benjamini-Hochberg, q 0.10, HOLDOUT):** smallest p-values against their thresholds:
  C4 0.027 (needs 0.0056), B3 0.029 (0.0111), C5 0.032 (0.0167), C7 0.089 (0.0222), A11 0.151 (0.0278), C3 0.181
  (0.0333). **0 survivors.** With every p two-sided: B3 0.029 (0.0056), C4 0.054, C5 0.064. **0 survivors.**
  Independently, B3 is 92% one session and its leverage-robust t is −0.98; C7 and A11 have the opposite sign on
  DEV; C3 has a negative HOLDOUT lift; every regime trade has a negative avg R.
- **Against all 60 configurations:** nothing is claimed from any post-hoc cut. For scale, a Bonferroni line over
  60 looks is p < 0.0008; the smallest registered HOLDOUT p is 0.027.

## 6. Configurations tried: full count

| who | what | count |
|---|---|---|
| PREREG.md | registered: 3 primary, 18 secondary, 10 reference (30 scoreable on DEV, 29 on the HOLDOUT) | 31 |
| Analyst A | fade 15:30 -> 15:59 on all valid days, derived from registered rows (#32) | 1 |
| Skeptic 1 | P1 OI centre vs the session's move by stamp era; P2 rank correlations by era; P3 primaries with a dividend-corrected prior close; P5 the #32 fade run directly (same rule as analyst A's, counted again as a separate run); P6 returns to the official close | 5 |
| Skeptic 2 | post hoc 32-47 in its own numbering (39-45 run for NGR and for ALT1) | 23 |
| Integration | none: only re-runs of existing scripts | 0 |
| **Total configurations** | | **60** (59 distinct rules) |

Not configurations, but extra looks at registered rows, listed so nothing is hidden (21): analyst C's 8 in-sample
sign fits (C2-C5 on both blocks; the registered sign rule needs them); the plain loss-difference t (2 versions);
the Newey-West small-sample factor (replication); White and leverage-robust t (2); Clark-West error lags 0, 1,
10, 20 (4); Clark-West t without the best day / top 2 days; lift without the top 5 days; block bootstrap; two
alternative Benjamini-Hochberg conventions. Before the freeze, with no outcome available: 5 signal definitions
built (4 tested), 2 signal builds.

## 7. Verdict per block and for the run (pre-registered bars only)

| block | PASS bar | PROMISING bar | found on the HOLDOUT | verdict |
|---|---|---|---|---|
| A — last half hour (Baltussen replication) | primary p < 0.0167, same sign as DEV, designated trade avg R > 0 and w/o best day > 0 | primary same sign with \|t\| >= 1.96, or a surviving secondary | A1 t −0.83 (same sign); A10 −0.168R, w/o best day −0.209R; 0 survivors | **FAIL** |
| B — afternoon continue or reverse | same | same | B1 t −0.39, opposite sign; B9 −0.082R, w/o best day −0.097R; 0 survivors | **FAIL** |
| C — range and pinning | Clark-West t >= 2.39, lift > 0 on both blocks, same coefficient sign | Clark-West t >= 1.96 with lift > 0 on both blocks, or a surviving secondary | t 1.89, lift +2.42% (DEV +2.72%), sign negative on both; 0 survivors | **FAIL** |
| **Run** | at least one block passes | at least one block promising | none | **FAIL** |

Power, as the prereg said beforehand: an effect of the published size would be found here only about 1 time in 3.
The null means "this slice of public open interest carries no usable direction signal on 247 sessions", not "the
paper is wrong". The trades were better powered than stated (standard error 0.06-0.09R) and still lost.

## 8. What is salvageable (measurement only; nothing here is a proposal)

1. **Direction: nothing.** The estimate does not sort afternoon momentum from reversal at 12:00, 13:00 or 15:30
   in any registered form. That closes the "real OI instead of a price proxy" question for this data source.
2. **Day size: a weak lean seen in both blocks, unproven.** Call-heavy days had a smaller 09:50 -> close range
   (coefficient −0.107 DEV, −0.144 HOLDOUT per 1 sd; negative in all 28 of skeptic 2's re-fits). It failed the
   registered bar, about half is the prior day's move, the gain sits in high-volatility days and the first half
   of 2026, and the feed did not show the number by 09:50 on the one evening checked. A re-test would need a new
   pre-registration with the prior day's return and range in the baseline, new sessions (2026 is now spent), and
   a logged 09:25 ET stamp check or another OI source first.
3. **Knowledge:** SPY's last half hour leaned 2.5-3.3 bp against the day's move in both blocks, below cost.
4. **Method lessons:** on interaction regressions of intraday returns the Newey-West t overstated the evidence
   1.5-2x when a crash week was in the sample (read the leave-two-out column, the session bootstrap and the
   leverage-robust t first); use a dividend-adjusted prior close for returns and the raw price against strikes;
   fix one p-value convention and require lift > 0 for a forecast survivor; score a holdout from one script.

## 9. Limits of this integration

- No new data was pulled and no new cut was run. The live-feed timing rests on skeptic 1's single probe.
- PREREG.md and `code/signal.py` were not edited (hashes still match PREREG.sha256). Corrections to the analyst
  notes were added as a dated appendix at the end of each ANALYST file; the original text above it is unchanged.
- KNOWLEDGE.md, REGISTRY.md, the backlog and the owner inbox were not touched (outside this task's folder).
- LR8 on bar prints leaves out the quoted spread (about 0.15-0.2 bp on SPY).

## 10. Files

- `INTEGRATION.md` — this note
- `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md` — each with an "Integration corrections" appendix
- `REPLICATION.md`, `SKEPTIC_1.md`, `SKEPTIC_2.md` — unchanged
- `code/analyst_A.py`, `code/analyst_B.py`, `code/analyst_C.py`, `code/replicate.py`, `code/skeptic_1.py`,
  `code/skeptic_2.py` — unchanged
- `results/` — A / B / C DEV and HOLDOUT files, `replication.json`, `skeptic_1.json`, `skeptic_1_probe.json`,
  `skeptic_2.json`
- `data/build_stats.json`, `data/signal_cuts.json`, `data/skeptic1_dividends.json`
