Educational only — not financial advice.

# upshort_1222 — shorts that make money on up-market days (BDI, Tue 2026-12-22)

Research only, run during market hours: no config, setup, exit, ledger or account change. Goal (owner 2026-12-22):
short setups that stay profitable on days when SPY is UP, by catching stock-specific weakness. Shorts are fine, even
100%. Not more longs, not a market-direction switch, no rule that needs SPY or QQQ down. Pre-registration:
PREREG.md (committed 4c97f66ec8 before any scoring).

**Short version: nothing passed. 0 of 18 configs.** The live record and the 2-year screen say the same thing: on SPY-up
days a short starts about −0.2R in the hole (the random short), and intraday "this stock is weak" signals pick the
losers of the day no better than random. Only post-news drift (H3) beats random, by +0.03..+0.08R, and that is not
enough to turn positive. No DECISION; two parked backlog lines.

## 1. Live diagnosis (live paper, 2026-10-06..12-21, all accounts but the Graveyard, LR8 R, cross-account duplicates once)
Day type = SPY from the 09:50 reference to the close (owner anchor rule 11-14). 54 sessions: **15 up** (> +0.3%), 23
flat, 16 down. Open-to-close is shown beside it in live_by_daytype.csv (19 up / 18 flat / 17 down).
Rule context inside the window: ARENA rulebook from 12-02 (−2R per-setup stop on closed R in every account, −20R halt,
cost filter 0.15R); LR8 costs applied to every row, including rows before its 11-12 effective date.

| arena shorts | trades | avg R | day t |
|---|---|---|---|
| all, SPY-up days | 4,647 | **−0.471** (w/o best day −0.543) | −3.51 |
| all, flat days | 5,794 | −0.117 | −2.33 |
| all, down days | 5,341 | +0.148 | +1.81 |

- 111 short setups have >= 20 live trades (73 non-GEN). 81 have >= 10 trades on up days: **10 are positive on up days,
  1 is positive with and without its best up day** (MF2-open-rsimidhi-flowsell-FD, 10 trades on 3 sessions — too
  small, and −0.194R overall). Non-GEN: 6 of 62 positive, 1 of 62 both.
- Top shorts by up-day avg R (>= 10 up-day trades):

| setup | live n / avg / w/o best day | up n | up sessions | up avg R | up w/o best day | flat | down |
|---|---|---|---|---|---|---|---|
| MF2-open-rsimidhi-flowsell-FD | 187 / −0.194 / −0.393 | 10 | 3 | +0.917 | +0.795 | −0.693 | −0.090 |
| GEN-261023-06-…-SPYltm0p25-t1s05-short | 39 / +0.720 / +0.346 | 20 | 3 | +0.385 | −1.126 | +2.634 | +0.354 |
| NM-RWN5-ns3-mon-weakrs-short-WB3 | 35 / +0.323 / +0.011 | 32 | 1 | +0.352 | n/a (1 day) | +0.011 | — |
| GEN-261026-05-…-OPEN-…-hold-short | 109 / −0.463 / −0.787 | 30 | 4 | +0.268 | −1.151 | −0.889 | +0.173 |
| NM-RWN3-ns3-spyup-early-short | 29 / +0.277 / +0.096 | 10 | 1 | +0.266 | n/a (1 day) | −0.110 | +0.955 |
| CWT09-gapdn-vwaploss-g10-short | 48 / +0.120 / −0.025 | 13 | 6 | +0.254 | −0.505 | +0.161 | +0.011 |
| NM-RWN5-ns3-mon-weakrs-short | 55 / +0.170 / +0.390 | 44 | 1 | +0.115 | n/a (1 day) | +0.207 | +0.877 |
| GEN-261026-03-NewLOD-…-LUNCH-…-short | 58 / +0.336 / +0.117 | 12 | 4 | +0.094 | −0.959 | +0.426 | +0.021 |
| GEN-261029-06-…-LATE-QQQltm0p3-t1s1-short | 407 / +0.108 / +0.060 | 63 | 1 | +0.076 | n/a (1 day) | −0.141 | +0.217 |
| ST3-rsi5up-short-pm-t1s1-FD | 51 / +0.121 / +0.073 | 22 | 5 | +0.052 | −0.099 | +0.122 | +0.334 |

  Every positive up-day record rests on 1–6 up sessions and, where there is more than one, falls below zero without
  its best up day. NM-RWR4-ns2-up3-qqqup-slopedn-short has only 3 trades on 09:50-anchored up days: its QQQ-up-at-entry
  gate fires mostly on days that end FLAT from 09:50 (37 of 45 trades, +0.255R). "QQQ up at entry" is not the same as
  an up day.
- What the up-day shorts have in common (live_features.txt; all shorts on up days, then the same bucket on other days):
  - **Gap-down names are the worst shorts on up days**: gap <= −1.5% −0.62R (2,398 trades) vs +0.03..+0.08 on other
    days. Gapped-down names get bought back in an up tape.
  - Relative weakness at entry helps a little but never turns positive: symbol from-open minus SPY from-open <= −3%
    −0.14R; around 0 −0.54..−0.63R.
  - Time: 14:30+ entries are nearly flat on up days (−0.04R, 161 trades); everything before 14:30 is −0.36..−0.68R.
  - The prize exists: names that END the up day >= 3% weaker than SPY (known only after the fact) paid shorts +0.30R
    (347 trades). The job is to find them before the move.
  - Price level, day volume and ETF vs stock made no real difference (all −0.36..−0.58R).
  - Sector and earnings dates were not measured live (no sector map or earnings calendar in the journals); H3 uses a
    heavy-volume prior-day drop as the news proxy.

## 2–3. Hypotheses and results (2-year screen, label per GLOSSARY)
Engine: open lab frames (5-min, 09:50-15:00 decision bars), first hit per symbol-day, lab exits (stop 0.25 x daily
ATR = 1R), `mcf.research.gates.prod_r` costs + 1.2 bp borrow, universe adv20 >= $95M, >= $5, easy-to-borrow stocks
(no ETFs). FIT 2024-10 + 2025-03..09, CHECK 2025-10..2026-12. **Locked block 2024-11-01..2025-02-28 never read.** No
caps / latch / slot book (the bench10 1-minute engine is not in this container, so the top-10 benchmark Tier A was
not scorable). 466 sessions: 135 SPY-up, 221 flat, 110 down (09:50 -> close).
**Random short (same universe, every bar 10:00-15:00): up days −0.263R (t1s1) / −0.193R (t05s1); flat −0.078 / −0.070;
down +0.133 / +0.051.** That is the hole an up-day short starts in.

| hypothesis (finalist = best FIT avg) | configs | n | avg R | w/o best day | day t | excess vs random (t) | FIT / CHECK | up-day avg (w/o best) | up-day excess | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| H1 RSLAG-VWAPFAIL rs<=−1.0 t05s1 | 6 | 35,887 | −0.090 | −0.092 | −7.88 | −0.013 (−2.17) | −0.115 / −0.080 | −0.212 (−0.217) | −0.023 | REALLY BAD |
| H2 PDH-FAIL back>=0.10 t05s1 | 4 | 34,250 | −0.094 | −0.098 | −9.49 | −0.015 (−2.70) | −0.121 / −0.081 | −0.218 (−0.223) | +0.007 | REALLY BAD |
| H3 NEWS-DRIFT prior<=−4% t05s1 | 4 | 2,134 | −0.039 | −0.047 | −1.63 | **+0.039 (+2.42)** | −0.051 / −0.031 | −0.126 (−0.175) | **+0.032** | REALLY BAD by 0.001R (CHECK −0.031) |
| H4 LATE-LAGGARD rs<=−3.0 t1s1 | 4 | 21,298 | −0.079 | −0.085 | −3.51 | −0.006 (−0.43) | −0.063 / −0.083 | −0.196 (−0.203) | +0.004 | REALLY BAD |

All 18 configs (results.csv): H1 6/6 REALLY BAD (avg −0.087..−0.091; up days −0.20..−0.28; up-day excess −0.02..+0.02).
H2 4/4 REALLY BAD (−0.094..−0.105; up −0.22..−0.31; excess +0.01..+0.02). H3: 3 FAIL + 1 REALLY BAD (−0.038..−0.051;
up −0.09..−0.18; up-day excess **+0.03..+0.08 in all 4**; best on CHECK prior<=−7% t05s1 +0.006, n 1,167, up days
−0.093). H4 4/4 REALLY BAD (−0.074..−0.081; up −0.16..−0.20; excess ~0). Pass bar items met: none of the 18 has avg
R > 0 overall, none is positive on up days. Per-setup remedy effects: not applicable (no change to any live setup was
tested).

**What it means, in plain words.** A short taken on an up day loses about a fifth of an R before any signal is
applied, because the whole market drifts up into the close. "This stock is lagging", "it lost VWAP again", "it failed
back under yesterday's high", "it is pressing its low late" — in 5-minute bars each of these picks the day's losers
no better than chance. The one thing that did better than chance on every day type is a stock that was hit by news
yesterday (heavy-volume drop) and is still weak today — but its edge (+0.03..+0.08R) is smaller than the up-day hole.

**Where to look next (ideas, not tested, would each need their own pre-registration):** (a) the post-news drift family
with a different exit / timing, since it is the only edge over random; (b) a sector map so "laggard" means lagging its
own sector ETF rather than SPY (not available in the frames today); (c) shorts that skip gap-down names on up days are
an obvious filter, but that is a day-type gate on live setups (guardrail rule 26), so it would have to be a NEW setup's
entry rule; (d) live up-day sample is only 15 sessions — the 10 positive-on-up-day setups should simply keep collecting
reps.

## 4. Admission
None of the 18 qualifies (all fail the pre-registered PROMISING bar; 17 are REALLY BAD on the screen). **No DECISION**,
nothing for decisions.json. Backlog: `bdi-1222-upshort-h3-news-drift-short` (parked, 4 configs) and
`bdi-1222-upshort-h1h2h4-intraday-weakness-shorts` (parked, 14 configs). Goal note added to docs/BDI_CHARTER.md.

## Counts
Configs tried this study: **18** (H1 6, H2 4, H3 4, H4 4); the live diagnosis fits nothing. Every finalist is listed
above; every config is in results.csv. With 18 configs a Bonferroni-style bar is t ~2.8 (information only; none came
close on avg R).

Files: PREREG.md, live_fetch.py, live_diag.py (live_by_daytype.csv, live_daytypes.csv, live_features.txt), score.py
(results.csv, results.json). Journal and bar copies lived in the scratchpad and were deleted.
