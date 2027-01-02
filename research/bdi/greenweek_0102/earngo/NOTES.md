Educational only — not financial advice.

# GW7 EARN-GO-2 — earnings reaction day, 1-minute triggers, structural stop, ride to 15:55 — RESULTS

Source: **2-year backtest** (1-minute SIP bars, 2024-09-16..2026-12-03, locked block 2024-11-01..2025-02-28 never
read; ULT-28 round-4 cost chassis on the LR8 basis, imported unchanged: 1c + 1 bp per side x time-of-day multiplier,
x1.5 before 10:30 on reaction days, +2c on stops, 5/8 bp borrow on shorts; Rule-201-aware short fills). Pre-registered
in PREREG.md (commit 23a0c1d41f, pushed before any scoring). **Configurations counted: 6** (3 rules x 2 sides).
Earnings lineage so far 292 configs -> sqrt(2 ln 292) = 3.37 (informational). Sessions: FIT 181, CHECK 296.
Engine note (ENG1-A): the trigger scan and stop-first walk are new code in earngo2.py (same fill rules as the ULT-28
walk); no other simulator was written. Universe = today's 1,226 names (survivorship: flatters longs, hurts shorts);
ETB flag is today's; earnings dates from yfinance (earnings_yf.parquet, sha b80cdc46, the file ULT-28 used).

## Prior work built on (not repeated)
EARN-GO / ULT-28 / RT-EARN (HOLD bar + 0.25-dATR brackets or 60-min cap: -0.070R, t -2.44, closed by EARN-CLOSE
11-19); Move Hunt earn-catalyst S1-S4 (2-year screen, t1s1 exits; next step it named = THIS test: structural stop,
rest-of-day exit); OD-D / EARN-ODD (owner "retest" 12-11: 1-minute, Rule-201-aware) = rule A-short here.

## Pre-registered results (avg R after costs; w/o best day; best-day share; w/o top-2 days; day-clustered t)
| config | n (/session) | avg R | w/o best day | share | w/o top 2 | day t | FIT / CHECK | random* | 09:51 population | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| A-long EG-CONT | 600 (1.26) | +0.024 | +0.013 | 48% | +0.003 | -0.37 | +0.069 / +0.003 | +0.167 | +0.025 | meets top-10 std (T1 only), **no edge** |
| A-short EG-CONT (= EARN-ODD retest) | 557 (1.17) | -0.007 | -0.025 | n/a | -0.040 | -1.25 | +0.051 / -0.036 | +0.122 | +0.019 | meets top-10 std (T1 only), **no edge** |
| B-long EG-FAILFADE | 328 (0.69) | -0.158 | -0.177 | n/a | -0.194 | -2.71 | -0.308 / -0.070 | +0.063 | — | REALLY BAD |
| B-short EG-FAILFADE | 352 (0.74) | -0.012 | -0.033 | n/a | -0.052 | -1.12 | +0.124 / -0.065 | +0.169 | — | debatable, no parent -> not admissible |
| C-long EG-GAPFAIL | 591 (1.24) | -0.082 | -0.094 | n/a | -0.106 | -1.47 | -0.156 / -0.047 | +0.076 | -0.139 | REALLY BAD |
| C-short EG-GAPFAIL | 567 (1.19) | -0.046 | -0.062 | n/a | -0.073 | -0.74 | -0.032 / -0.053 | +0.121 | -0.093 | REALLY BAD |
*Random = same symbol-day and side, random minute 09:51-11:31, same stop distance. It carries hindsight (it can enter
before the trigger on a day known to have triggered), so it flatters random; the clean comparison is the 09:51
no-trigger population (same stop rule). **Against either, no trigger adds anything.** 0 of 6 pass EDGE.

Reading: with the structural stop and rest-of-day exit the with-gap side is no longer a loser (A-long gross +0.063,
+0.024 after costs), but it is exactly what a 09:51 entry on the same population earns (+0.025): the ORB/VWAP trigger
is not timing anything. Fades against the gap (C) and failed-fade re-entries (B-long) lose, both halves.

## EARN-ODD retest (owner "retest", 12-11) — the skeptic's finding holds
A-short with conservative SSR fills (SSR-active shorts fill at the entry minute's HIGH): pooled -0.007R.
SSR-active names +0.102 (n 270; w/o best +0.086, share 17%, day t 1.13; FIT +0.188 / CHECK +0.061) vs no-SSR
-0.110 (n 287, day t -3.04). The OD-D gain lives only in names already down >= 10% — i.e. it is a gap-SIZE effect,
not the opening-range break. As a rule, OD-D/EARN-ODD does not survive; see the lead below.

## Post-hoc lead (NOT counted, found in the population control after scoring; diag.json)
**EG-BIGDN:** earnings reaction-day gap <= -10%, ETB, price below the 09:30-09:50 OR midpoint at 09:51 -> short at
the 09:51 open (SSR fill at the minute high), stop = OR midpoint, flat at the 15:54 close. No trigger.
- n 125 on 83 sessions (17% of sessions, max 4 / session), win 51%: **avg +0.536R, w/o best day +0.460, best-day share
  15%, w/o top 2 days +0.402, day t 2.99**; FIT +0.923 (39) / CHECK +0.361 (86); 2x costs +0.437 (t 2.52); gross +0.636.
- Plateau: gap <= -7% +0.218 (248, t 1.89), <= -8% +0.355 (197, t 2.44), <= -12% +0.577 (76), <= -15% +0.642 (38);
  the -10..-5% band loses (-0.127, n 269). Longs on gap >= +10% do NOT mirror it (-0.052, n 164).
- Seasons: 6 of 8 positive; **Jan-Feb-26 -0.178 (16) and Apr-May-26 -0.087 (17) negative**; signal-day green share 55%.
- Honest limits: chosen after looking (about 10 post-hoc slices; the 3.37 lineage bar is not met); ETB flag is
  today's (big losers may be hard to borrow on the day); SSR fills are a proxy (no quotes); Alpaca's handling of
  short orders under SSR is untested; survivorship cuts against shorts (conservative). Related but different prior
  results: daily ER "short after a negative reaction" (close entries, flat/negative, research/bdi/earnings/NOTES.md);
  OD-D addendum (09:55, gap >= 2.5%, 0.25-ATR brackets: negative on FIT).

## Testing admission
A-long and A-short meet the top-10 standard on T1 only (T2 not scored), but the standard's medians are negative, so
this means "backtests no worse than the top 10", not profitable; neither shows an edge and neither has a promising
parent. All six sit inside the live 4-day earnings blackout, whose exception was withdrawn by EARN-CLOSE (owner
2026-11-19). **No admission proposed.**

## January 2027 earnings season (signals per week)
- The calendar snapshot (fetched 2026-12-04) holds only 10 rows for 2027-01-08..02-26, so a forward count is not
  possible from it (**INFRA: refresh earnings_yf via actions/fetch_earnings.py / the earnings-data workflow before
  ~01-12**; I cannot dispatch workflows).
- Analog, Jan-Feb 2026 (839 eligible reaction days): per ISO week 3-9, A-long 4 / 1 / 11 / 14 / 19 / 14 / 11 trades
  on 2 / 1 / 4 / 5 / 4 / 3 / 4 signal days; EG-BIGDN 0 / 1 / 3 / 4 / 4 / 0 / 4 trades on 0-3 signal days per week.
  Peak weeks (late Jan - mid Feb): ~4-5 signal days/week for A-long, ~3 for EG-BIGDN. Trigger rate per eligible
  event: A ~8.5-8.9%, B ~5%, C ~8.5%, EG-BIGDN ~1.9%.

## Rule-change context
Backtest on one fixed chassis (no live rule change inside it). Live: the 4-day earnings blackout (owner 2026-10-07)
has been in force throughout, so no live setup trades these names; C3-EARN (11-18) exception withdrawn 11-19.

## Files
PREREG.md, earngo2.py (build / score), diag.py (post-hoc, not counted), scores.json, diag.json,
signal_trades.csv.gz (3,383 signal trades), PROPOSALS.md.
