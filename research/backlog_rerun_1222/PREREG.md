Educational only — not financial advice.

# BLR-1222 — backlog re-run: pre-registration (written before any scoring)

Owner note (GUILD-FIX option A, confirmed 2026-12-22): "Before dismissing it all, re-run all back-logged potential
ideas to see if anything is worth further discussion." Research only: no config, setup, exit, seat, rule, workflow,
backlog or ledger change; no orders; no PR.

## 1. Inventory and triage (code/triage.py -> inventory.csv, triage_counts.json)
Every line of research/backlog.jsonl (1,301 at commit e1ae8a2) gets one bucket, first match wins:
ACTIVE (already live / testing / finalist / later stage), TESTED (parked / rework / failed with a recorded score),
GUARD (rule-26 guardrail list: flagged, not scored), LOSER-COPY (parent >= 100 live trades and live avg R <= 0,
docs/live/c20.json as of 12-21), NOT-SETUP (book / account mechanics, ops, reporting), DESIGN (parameter work on an
existing live setup = Workbench domain), NON-INTRA (swing / long-term / crypto), DATA (needs data the 2-year screen does
not have), SCORE (the rest). The automatic pass is then corrected by hand; every override is listed in TRIAGE.md with
its reason (e.g. "idea" rows whose notes already carry a 2-year score count as TESTED).

## 2. Engine and data (E2 2-year screen; no new simulator)
- Lab frames rebuilt with the unchanged pipeline `research/history2y/build_frames.py --context` from the 1-minute cache
  restored out of this repo's release packs (bars2y-* / bars-*, SIP, RTH, split-adjusted; `code/restore_cache.py`).
  No Alpaca calls. The locked block 2024-11-01..2025-02-28 has no packs: it is never downloaded or read (asserted).
  Caveat: the frames built here cover 2024-10..2026-12-21 for the 1,183 lab symbols that have packs (43 missing);
  early-March 2025 rows take their indicator warm-up from October 2024 bars (the gap is the locked block).
- Entries and outcomes: `mcf.research.gates.lab_trades` (first qualifying bar per symbol-day, entry at the decision-bar
  close, lab geometries t1s1 / t05s1 / t1s05 with 1R = 0.25 x daily ATR, flat 15:55, production + time-of-day costs).
- Cost basis for every number reported: lab_trades production cost **plus** the LR8 stop surcharge
  (max(2c, 4 bps) instead of the flat 2c on stop fills) and 1.2 bp borrow on shorts (the skeptic basis used in
  movehunt_1209). Label: "E2 2-year screen, LR8-basis".
- Extra per-bar columns (Ichimoku, PSAR, SuperTrend, Heikin-Ashi, FVG, opening range, prior-day volume profile, daily
  NR7 / SMA, raw bar volume, etc.) are computed from the same restored 5-minute bars in `code/features.py` using only
  bars up to and including the decision bar (daily items from prior sessions only) and joined on (symbol, date, tod).
- Universe for every idea: price >= $5, adv20 >= $20M (point-in-time, frames column), shorts only on names with
  easy-to-borrow rate >= 0.9 (research/movehunt_1209/pack/etb_rate.csv, the screen convention of rule 28).
- Splits: FIT = 2024-10 and 2025-03..2025-09 (choice of the config); CHECK = 2025-10-01..2026-11-04 (never used to
  choose); FWD = 2026-11-05..2026-12-21 (reported, labelled, never used to choose). T2 (2023-01..2024-09,
  data/cache_fresh) is not in this container: T2 is "not scorable" for every idea (see section 5).

## 3. Ideas and configurations (all counted; N = 282)
Defaults: window 09:50-15:00, geometries G = {t1s1, t05s1, t1s05} (3 each), one trade per symbol-day.
"Mirror" = the short side with every condition reversed. ATR = daily ATR (atr_d). OR20 = 09:30-09:50 range.

| # | backlog id | rule (decision bar close) | grid | configs |
|---|---|---|---|---|
| I01 | nr7-orb | prior session NR7 (NR4) range; first close > OR20 high (long) / < OR20 low (short); 09:50-11:30 | {NR7, NR4} x side x G | 12 |
| I02 | raschke-80-20 | prior close in top 20% of prior range, open > PDH, close back below PDH -> short; mirror long; 09:50-12:00 | side x G | 6 |
| I03 | wi-vwap-first-pullback | earlier today vwapDist >= k% (long) / <= -k%; first bar back within 0.1% of VWAP, volumeRatio < 1, trade in the trend direction; 10:00-14:00 | k {1, 2} x side x G | 12 |
| I04 | wi-red-to-green | gap <= -g%: first close back above the prior close with volumeRatio >= 1.5 -> long; mirror for gap >= +g%; 09:50-12:00 | g {1, 2} x side x G | 12 |
| I05 | wi-vwap-trend-etf | SPY, QQQ, IWM, DIA only: close crosses above VWAP + b% -> long; below VWAP - b% -> short (refire not used: first per day) | b {0.1, 0.2} x side x G | 12 |
| I06 | wi-lunch-reversal | 12:00-13:30, fromOpen <= -x% and rsi <= 30 and volumeRatio < 1 -> long; mirror short | x {2, 3} x side x G | 12 |
| I07 | wi-williams-volbo | first bar with (close - 09:30 open) >= k x ATR and volumeRatio >= 1 -> long; mirror; 09:50-14:00 | k {0.5, 0.8} x side x G | 12 |
| I08 | wi-overreaction-fade | session range >= r x ATR, abs(fromOpen move) <= 0.25 x session range, within 0.1 ATR of HOD -> short; of LOD -> long; 10:30-15:00 | r {1.5, 2.0} x side x G | 12 |
| I09 | wi-intraday-vcp | above open, within 0.05 ATR of HOD before the bar, prior 3 bars' mean range < 0.5 x the session's mean bar range, prior bar volumeRatio < 1, this bar volumeRatio >= v and a new HOD -> long; mirror; 10:00-15:00 | v {1.5, 2.0} x side x G | 12 |
| I10 | wi-ema-cross (control) | emaDiff turns positive this bar and close > VWAP -> long; mirror | side x G | 6 |
| I11 | bdi-art-squeeze-vol-rework | BB(20,2) width in its lowest q of the last 100 bars at the prior bar; close > upper band and volumeRatio >= 1.5 -> long; mirror; 09:50-12:00 | q {0.1, 0.2} x side x G | 12 |
| I12 | bdi-art-ichimoku-warmup | Ichimoku (9, 26, 52) on continuous 5-min bars: close crosses above the cloud top and close > VWAP -> long; mirror | side x G | 6 |
| I13 | bdi-art-parabolic-sar | PSAR (0.02, 0.2) flip on continuous 5-min bars, close on the VWAP side of the trade | side x G | 6 |
| I14 | bdi-art-volume-profile | prior-session volume profile (1-min volume by price, 70% value area): low within 0.05 ATR of VAL and close > VAL after the prior close was above VAL -> long; mirror at VAH | side x G | 6 |
| I15 | bdi-art-prior-day-fib | level L = PDL + f x (PDH - PDL); prior close above L, low within 0.05 ATR of L, close > L -> long; mirror from below | f {0.382, 0.618} x side x G | 12 |
| I16 | bdi-art-supertrend-eom | SuperTrend (10, 3) flip on continuous 5-min bars with EOM(14) of the same sign | side x G | 6 |
| I17 | bdi-reddit-orb-failed-break | a close beyond OR_k high (high >= OR_k high + 0.1 ATR) within the last 3 bars, this bar closes back inside -> short; mirror long at OR_k low; 09:50-11:30 | k {15, 20} x side x G | 12 |
| I18 | bdi-reddit-vwap-reclaim-hold | >= n consecutive closes below VWAP with the dip never below -0.75 ATR, then a close above VWAP with volumeRatio >= 1, then the first bar that tags VWAP (+0.05 ATR) and closes above -> long; mirror | n {3, 6} x side x G | 12 |
| I19 | bdi-reddit-bull-flag-pole | pole: close rose >= p x ATR over <= 3 bars with mean volumeRatio >= 1.5; flag 2-6 bars retracing <= 50% of the pole on lower mean volume; close above the flag high -> long; mirror | p {0.5, 1.0} x side x G | 12 |
| I20 | bdi-reddit-abcd | A = session low so far, B = high after A with B - A >= a x ATR, C = low after B retracing 38.2-78.6% of AB on lower mean volume; close > B -> long; mirror | a {0.75, 1.0} x side x G | 12 |
| I21 | bdi-reddit-pdhl-break-retest | an earlier close above level (PDH or OR20 high) within the last 24 bars; low within 0.05 ATR of the level and close above -> long; mirror at PDL / OR20 low | level {PD, OR20} x side x G | 12 |
| I22 | bdi-reddit-ict-fvg-retrace | 3-bar FVG (low[j] > high[j-2], middle-bar range >= 1.5 x its 20-bar mean) in the last 12 bars; first retrace with low <= gap midpoint and close > gap bottom -> long; mirror | window {full, 10-11 + 14-15} x side x G | 12 |
| I23 | bdi-reddit-level-sweep-reclaim | high >= level + 0.05 ATR and close < level -> short; mirror long; level = OR20 high/low or the prior 12-bar high/low | level {OR20, 12-bar} x side x G | 12 |
| I24 | bdi-reddit-vwap-double-bottom | two lows within 0.1 ATR of each other and within 0.15 ATR of VWAP, 3-12 bars apart, close above the high between them and above VWAP -> long; mirror | side x G | 6 |
| I25 | bdi-reddit-ha-vwap | first green Heikin-Ashi bar with no lower wick after >= 2 red HA bars, close > VWAP -> long; mirror | side x G | 6 |
| I26 | sat1024-pm-drift-continuation | 14:30-15:00, fromOpen >= x% and within 0.25 ATR of HOD -> long; mirror | x {1, 2} x side x G | 12 |
| I27 | sat1107-gapup-midday-lod-long | gap >= g% and this bar prints a new session low, 11:00-13:30 -> long | g {2, 4} x G | 6 |
| I28 | scout-1124-mr-long-turnover-split (TURN1) | down >= 0.75 ATR from the 09:30 open and below VWAP, 09:50-11:30, long; arm by turnover = session volume so far / (ADV20 shares x elapsed / 390): LOW < 1.0 / HIGH >= 2.0 | arm {LOW, HIGH} x G | 6 |
| I29 | scout-1201-rangex2-inplay-range-pullback-long (RANGEX2) | after the RANGEX1 trigger (session range >= 1.25 ATR, within 0.05 ATR of HOD, above the open, 10:00-13:00), the first later bar with low <= VWAP or close <= HOD - 0.5 ATR while above the open -> long | G | 3 |
| I30 | mh-1121-defensive-rs-weak-open (beta proxy) | SPY fromOpen <= -0.30% at the 09:50 bar; long the lowest-quintile 60-day beta names (daily, lagged one session) whose fromOpen > SPY's, at 09:50 (one bar) | G x {09:50 only} | 3 |

N = 18 ideas x 12 + 10 ideas x 6 + 2 ideas x 3 = **282** (score.py prints the count; it must equal 282; a rule
that cannot be built as written is reported "not built" and N stays 282). Try-count bar for a single best pick:
t >= sqrt(2 ln 282) = **3.36**.

## 4. Choice, pass rules, controls (fixed now)
- Per idea, the pick = the config with the highest FIT avg R among configs with FIT n >= 30. Every config is reported.
- **SCREEN PASS** (all on the pick): FIT avg > 0; CHECK n >= 30; CHECK avg R > 0; CHECK day-clustered t >= 1.5; CHECK avg
  R w/o best day > 0; CHECK best-day share of total R < 50%.
- **STRONG**: SCREEN PASS and FIT+CHECK day-clustered t >= 3.36 (try-count bar).
- **REALLY BAD** (top-10 PLAN, binding): FIT+CHECK avg <= -0.05 with day t <= -2, or avg < -0.03 on both FIT and CHECK
  (T2 not scorable).
- Top-10 benchmark Tier A legs on T1 (PLAN.md thresholds: combined avg >= -0.0383, check avg >= -0.0464, w/o best day
  >= -0.0674 / -0.0781, total R per session >= -0.4862 / -0.5218) are shown for information with the label "E2 screen vs
  the bench10 1-minute engine — cross-engine, not a pass". Tier A itself needs T2 (>= 20 trades): not scorable here.

## 5. Skeptic pass (step 4) on every SCREEN PASS
1. Random-entry control: same symbol-days, same side and geometry, entry bar drawn uniformly from the idea's window
   (bars at or after the signal bar excluded for post-trigger ideas), 200 draws; the pick must beat >= 95% of draws on
   CHECK avg R.
2. Leakage: (a) code audit by a separate skeptic agent of every feature the pick uses; (b) one-bar entry delay — the
   CHECK avg must not jump up; a collapse to below the random median is reported; (c) dates in every trade file are
   asserted outside the locked block.
3. FWD months reported (E2 forward); a sign flip is reported, not used to pass or fail.
4. Admission (CLAUDE.md testing admission 2026-11-19): a passing idea that is derived from a promising parent (top-10
   bench setup, or live avg R > 0 and > 0 w/o best day) can be proposed as "debatable / derived from <parent>"; a new
   mechanism with no promising parent needs Tier A, which needs T2 — so at most it is proposed for a T2 + 1-minute
   bench10 check, never straight to a seat. No copies / derivatives of a losing parent with 100+ live trades.

## 6. Out of scope here (listed, not scored)
GUARD rows are flagged for the owner with their prior result (rule 26). DATA / NON-INTRA / DESIGN / NOT-SETUP rows are
listed with the missing piece. Nothing here changes the backlog file; verdicts are in this folder only.
