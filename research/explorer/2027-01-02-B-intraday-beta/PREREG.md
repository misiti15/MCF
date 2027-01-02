Educational only — not financial advice

# PREREG — B27: does a beta that includes today's morning forecast the afternoon beta better? (Explorer-B, 2027-01-02)

Written before any bar of this study was scored, then reviewed by a skeptic before scoring (last section). Read to write it: earlier notes, code, committed result files and the panel's shape / coverage files only.
**Measurement and diagnosis only.** Nothing here may become a gate, a filter on a live setup, a day-type switch, a hedge promotion or a seat change (rule 26). No new simulator (ENG1-A): event-study returns on bars.

## The question in plain words
Beta = how much a stock moves when SPY moves 1%. Every "beyond the market" number we publish subtracts beta x SPY's move, so a wrong beta leaves market inside the "stock-specific" part. B5 found that leftover. Q1 asks whether adding today's 09:50-11:00 bars gives a better afternoon beta; Q2 why B5 saw the leftover; Q3 whether old relative-strength results change; Q4 takes one frozen look at whether a "beta surprise" says anything about the afternoon.

## Known beforehand (from committed files, nothing recomputed)
| What | Number | Where |
|---|---|---|
| B5's "about 0.2 more beta" | **b = 0.2207** (2024-25: 0.172, 2026: 0.251) | `2026-12-24-B-failed-morning/results/t23_t2.csv`, rows "T2 primary" and "T2 per-period b" |
| What b is | **A gap between two groups, not a measured beta and not "leaders against their own history".** Per day-pair: mean hedged return (entry = open of the bar 2 after the trigger bar k, to the 15:55 open), signed with the turn, of the top fifth of F1 minus the bottom fifth (`code/t23_run.py` lines 21-25 `spread`). F1 = hedged move from the 09:50 open to SPY's **extreme bar** (not to 11:00), in ATR units, fifths inside beta fifths. b = straight-line slope (with intercept) of that gap on signed SPY return, over the **control pairs only**: up to 3 same-clock days per event that had not failed by bar k, same sign, extreme within ±0.10 ATR and >= 0.20 ATR; days repeat across pairs; 2024-25 and 2026 pooled (lines 26-27, called at line 52; the same slope in `code/t4_controls.py` lines 24, 28-29). So 0.22 = leaders carried about 0.22 more leftover beta than laggards: about +0.11 / −0.11 each if it is even-sided, which B5 did not check | B5 code, `code/build_tables.py` |
| B5's beta | NOT a daily beta: raw **5-minute** slope on SPY over the last 20 earlier panel sessions inside 45 calendar days (at least 10 sessions; else the slope of the 20 prior daily returns, at least 10), clipped 0.2-3 (`code/lib.py` lines 42-53); F1 line 58; hedge line 66; fifths lines 68-72. The topic line's "20-day history" means this | B5 code |
| B5 verdict number | leaders minus laggards beyond beta, 107 failed mornings: **−2.8 bp** (t −0.92) adjusted, +1.0 bp (t 0.38) raw; against same-clock controls −4.8 bp (t −1.35); cost about 33 bp | B5 NOTES.md |
| B5 half-shrunk beta check | b stayed 0.2248: shrinking toward 1 did not remove it | `t23_t2.csv` |
| B4 verdict number | leader minus laggard sector ETF, hedged: −1.25 bp a day (t −1.38); 2025-04..2026-12: −5.28 bp (t −2.33), netted cost 8.8 bp; beta = 5-minute slope, 60 sessions, clipped 0.2-2.5; source "10-year ETF bars" | `2026-12-24-B-sector-leaders/NOTES.md`, PREREG.md |
| B26 power note | a 40-day daily beta has a standard error of about 0.40 for one stock | `2027-01-01-B-market-share/PREREG.md` |

Honest expectation: 14 five-minute bars give a very rough beta for one stock (error near 0.8 on a quiet morning), so the morning can only help when SPY really moved. The selection story (Q2) is the likelier cause of B5's 0.22. Hope: a cleaner hedge for every later "beyond the market" study, at no cost.

## Data and exclusions (as built; `code/panel_lib.py`, `results/panel_notes.md`)
- Source label: **2-year history bars** (stored SIP 1-minute packs made into 5-minute bars), event-study returns. 475 sessions built, **468 full** (2024-09-16..10-31 and 2025-04-01..2026-12-31). Q5 only: **Live**.
- **Locked block 2024-11-01..2025-02-28 is never read** (asserted in the loader, on every daily date and on the session date). March 2025 sessions are not built. A daily return spanning a gap is NaN in `d_ret`.
- Dropped by date (`panel_lib.HALF`, `CUT`): half days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24; cut-short files 2026-12-02, 2026-12-15. SPY has all 78 bars on every full session.
- **Daily history is shorter than 60:** `d_ret` holds at most 57 prior returns (median 54). The 20 sessions 2025-04-01..04-29 have 20-39. Daily bars are split-adjusted, not dividend-adjusted; 1,085 daily returns above 50% in size are kept (`drop_big=False` everywhere; the 0.2-3 clip bounds the damage; one robustness row repeats H2 and H3 with `drop_big=True`).
- Universe each day as in B5 (known before the open): 20-session dollar volume >= $25M, price >= $5, 14-session ATR >= 1%. **Common stocks only** in Q1-Q4 (B5's `lib.groups`, copied; it uses today's name lists, not point in time). ETFs are out of every test; they get one described row in Q1 (their beta is mechanical), counted. QQQ and IWM: sanity rows. SPY is the market.
- **09:50 price p0** = close of bar 3 if bar 3 printed, else the open of bar 4 if it printed, else the stock-day is dropped. p0 is a price level at 09:50, as in B5; no move before 09:50 is used.
- Stock-day dropped (counted by reason, never filled in) when: 09:30 open / previous close outside 0.6-1.6 (a data check, not a signal); no p0; fewer than 10 of bars 4..17 have a print; neither bar 17 nor bar 18 has a print; any forecaster of the common sample is missing. All of this is known by 11:05. Prices between prints = last print (`panel_lib.closes`); a bar with no print has return 0.
- **Common sample** = stock-days with H1 from 5-minute bars (10 or more earlier panel sessions), H2, H3, H4 and M1 all defined. So it runs 2024-09-30..10-31 (24 sessions) and 2025-04-30 onward: the shock week 2025-04-03..04-11 is outside Q1, Q2 and Q4 by construction. Q3 keeps B5's own days.
- **DEV** = common-sample sessions to 2025-12-31 (about 24 + 167 = 191). **SCORE-ONCE** = 2026 (247 full sessions), read once, after the DEV choices are written to `results/frozen.json`. 2026 was used by B4, B5 and others, so it is **not an untouched holdout**.

## The clock (bar j starts 09:30 + 5j minutes; 78 bars, 0..77; a time is named by the bar that ENDS at it)
| Piece | Bars |
|---|---|
| Morning window | p0 (09:50) to the close of bar 17 (11:00): 14 five-minute returns, bars 4..17 (`bar_returns(z, 3, 17)`, first one from p0) |
| Skipped | bar 18 (11:00-11:05), so no price is shared between forecast and truth |
| Afternoon truth | closes of bars 18, 23, 29, 35, 41, 47, 53, 59, 65, 71, 76 (11:05 .. 15:55): **10 steps** (25 min, eight of 30 min, 25 min) |
| Q4 trade | entry = open of bar 19 (11:05; no print = stock-day out of Q4, counted), exit = open of bar 77 (15:55), close of bar 76 if no print; SPY leg the same |
Every forecaster uses today's bars 4..17 and earlier sessions only: nothing after 11:00 and nothing before 09:50 today. Each stock step return is clipped at ±1,000 bp; SPY's is not.

## Q1 (primary): forecasting the afternoon beta
**Forecasters (every scored forecast is clipped 0.2-3; the pieces inside a blend are not clipped first):**
| Id | Definition |
|---|---|
| H1 | B5's baseline, a copy of `lib.Hist.look`: 5-minute slope over all bars of the last 20 earlier full panel sessions inside 45 days |
| H2 | daily close-to-close slope, last 20 prior sessions, at least 15 (`daily_beta(z, 20, 15)`) |
| H3 | daily slope on **all prior daily returns in the panel** (up to 57, median 54), at least 40 (`daily_beta(z, 60, 40)`). Called "long daily", not "60-day" |
| H4 | "same clock" history: slope (no intercept) on the same 10 afternoon steps pooled over the last 20 earlier full panel sessions inside 45 days (at least 10) |
| HIST | a + b x base. For each of H1..H4, a and b are the least-squares values that minimise E (below) on DEV; **base = the one with the lowest DEV E after its own fit**. The shrunk-history forecaster and the history-only rival of the blend |
| M1 | morning alone: slope with intercept on the 14 morning returns |
| M2 | morning alone, lead-lag adjusted: (covariance with SPY's same bar + previous bar + next bar) ÷ SPY variance, **all inside bars 4..17** (stock bars 5..16), so SPY's bar 18 is never used |
| BLEND | HIST + w x s, with **s = M1 − H1** (both raw 5-minute slopes, so the stale-price bias they share cancels; s limited to ±2) and w = 1 / (1 + κ x q), q = M1's own sampling variance (morning residual variance on 12 degrees of freedom ÷ SPY's centred morning sum of squares). The morning counts only when SPY moved and the stock tracked it cleanly. ONE number κ, the grid value with the lowest DEV E: 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 96, 192. A best κ at either end is reported as such; the grid is not extended |
| LIN | described only: c0 + c1 x HIST + c2 x M1, constants fitted on DEV by the same least squares |
Q3 only, where the common sample does not apply: HIST is built on H1 (daily fallback as B5: last 20 columns of `d_ret`, at least 10) with its own DEV fit, and s = 0 where H1 is a fallback.

**Truth.** One stock-day's realized beta is far too noisy to score against. Pooled criterion instead, for forecaster f on a set of days:
`E(f) = Σ_days [mean over stocks Σ_steps (stock step return − f x SPY step return)²] ÷ Σ_days Σ_steps (SPY step return)²` (no intercept)
E(f) − E(g) estimates the difference in **mean squared beta error** (in beta², weighted toward days when SPY moved); the stock's own noise cancels on average, not exactly, which is why it carries a standard error. Plain reading: 0.01 = a typical beta error of 0.10 removed = about 10 bp less market left in a hedged return on a 1% SPY afternoon.
**Stale prices (Epps effect).** At 5 minutes thin names look less tied to SPY than they are. Three guards, fixed now: the truth uses 30-minute steps; HIST's a and b re-level any history beta to that truth; the blend adds only the like-for-like surprise M1 − H1. The **primary** is repeated on 5-minute truth steps and on 5-minute steps with a lead-lag sum, described only. If M1 loses to M2 on the 30-minute truth by >= 0.01, say so: the morning piece is then handicapped by stale prices.
**Primary statistic.** Δ = E(HIST) − E(BLEND) on 2026, 30-minute steps, a, b, base and κ frozen from DEV. t = Δ ÷ standard error from redrawing whole days (5,000 draws, numerator and denominator both redrawn, nothing refitted; blocks of 5 sessions as a check).
**Pass line (all):** Δ >= **0.010** on 2026; day t >= 3.2 (Bonferroni, table below); Δ > 0 on DEV (in-sample there, labelled so); Δ > 0 without the 5 days with the largest SPY afternoon sum of squares; Δ > 0 on SPY-up mornings and on SPY-down mornings separately; Δ larger than the shuffled-surprise placebo's (below).
**Where a gain comes from (2 described rows, counted):** BLEND-day uses each day's mean of s for every stock (all betas rose or fell together that day); BLEND-stock uses s minus that mean (this stock against the others). Same κ. Only the second is a stock-level morning beta; the NOTES say which one carries Δ.
**Second criterion (must agree in direction, described):** each day stocks are cut into 10 groups by the forecast; the pooled realized afternoon beta of each group (30-minute steps, no intercept) is plotted against its mean forecast. Slope 1 and intercept 0 = well calibrated. Reported for H1, HIST, BLEND on 2026; also the pooled regression of step returns on HIST x SPY and (BLEND − HIST) x SPY together (a coefficient near 1 on the second term = the morning adds what the blend says it adds).
**Smallest effect the test can see:** 2.8 x the day-redraw standard error, printed beside every Δ. Guess before data: 0.003-0.006. Is 0.010 reachable? Only if the true same-day beta moves around HIST by about 0.3 or more; at 0.2 the best possible blend gains about 0.002 on a typical morning and about 0.01 on big SPY mornings. So a real but sub-0.010 gain is a likely outcome and reads PROMISING, not PASS. If the smallest visible effect is above 0.010 on 2026, a miss reads "cannot tell", not "no".
**Two checks the plan critic runs before any DEV fit (only these numbers are printed):**
1. *Planted:* stock afternoon steps are **simulated** as (H1 + 0.3 x s) x SPY's real step + random noise of the stock's ATR size; the code must return Δ = 0.09 x the SPY-weighted mean of s² within 20%. No real stock afternoon return is used.
2. *Shuffled placebo and noise:* with κ = 12 and H1 in place of HIST, s is shuffled between stocks of the same day and H1 fifth (200 shuffles). Printed: the placebo Δ (must be <= 0: a noise surprise can only hurt; if it is above 0 the criterion is broken and the study stops for repair) and its day-redraw standard error (the power figure). The real, unshuffled Δ is not printed at this stage.
Also shown: every forecaster against H1 (7 comparisons), and robustness rows of the primary: B5's four spread bands, thirds of SPY's afternoon sum of squares, the fifth of days with the largest SPY morning move.

## Q2 (why): real same-day shift, or an artefact of sorting?
The artefact story: sorting on "moved more than beta says" while SPY trends picks stocks whose true beta is above a noisy estimate; they then keep moving with SPY. Fixed-clock version of B5's sort, every common-sample session: x = SPY's return p0 → close of bar 17, d = its sign; LEAD = (stock return − beta x SPY return, same span) x d ÷ (ATR ÷ p0); leaders = top fifth, laggards = bottom fifth, formed inside beta fifths. **Gap G** = slope with intercept, over days, of (leaders − laggards hedged return, close 18 → close 76) on SPY's return over the same span; standard error by redrawing days.
| Test | What it shows |
|---|---|
| D0 fixed-clock analogue | G with H1 on days with \|x\| >= 0.20 x SPY's ATR ÷ p0. **Not a replication** of 0.2207 (other days, other clock, no control pairs); the replication is Q3's. Guess 0.10-0.35; outside it, D0 is reported as it is and the code is re-checked by the skeptic, nothing is re-cut |
| D1, D2 other days | the same leader / laggard lists scored on the PREVIOUS and on the NEXT full panel session's afternoon (that day's own H1; at most 5 calendar days away, else the day is left out; G0 recomputed on the same days). A lasting beta error shows on both; a same-day shift on neither |
| D3 better history | sort and hedge with HIST |
| D4 blend hedge | sort with HIST, hedge with BLEND |
| D5-D7 SPY morning size | G (H1) inside thirds of \|x\| ÷ SPY's ATR (cut points from DEV). On flat mornings the sort cannot pick up beta error |
| D8 movers of either sign | flat third only: top fifth of \|own hedged morning move in ATR\| minus the middle fifth, inside H1 fifths; slope of the afternoon hedged return on SPY. Tests "stocks in play carry more beta", no sort on direction |
| D9, D10 sign | G (H1) on SPY-up and on SPY-down mornings |
D1-D4, D9, D10 use D0's days. **Read on 2026** (out of sample for HIST and BLEND); pooled and DEV shown beside, DEV marked in-sample for D3 and D4. If G0 (D0's gap) has day t below 3.2 on 2026 there is nothing to explain there: labels are then read on the pooled sample and marked "in-sample for D3 / D4".
**Reading, fixed now:** ESTIMATE ERROR if D3 <= G0/3. SELECTION OF LASTING BETA if D1 and D2 are both >= 2/3 of G0. SAME-DAY SHIFT if D1 and D2 are both <= G0/3 AND D3 >= 2/3 of G0 AND D4 <= G0/2. IN PLAY if D8 >= 0.10 with day t >= 3.2. One-sided if D9 and D10 differ by more than 2 standard errors of their difference. Anything else = MIXED, with the shares written out. More than one label can hold. Each label is "firm" when every inequality in it holds by more than 2 standard errors of the paired difference (same redrawn days), otherwise "leaning". The thirds and the sign cuts describe; they are not day-type switches (rule 26).

## Q3 (what changes): old numbers re-scored, only the beta changed. Run after `frozen.json`.
- **B5**: its code is copied into this study's `code/` (B5's folder is not edited) and run on this panel, sessions to 2026-12-23 only, `d_ret` cut to its last 20 columns. First reproduce with H1: the same 107 event days and trigger bars as `results/events.csv`, raw +1.0 bp, adjusted −2.8 bp, b 0.2207 (within 0.5 bp / 0.02); else NOT DONE, said plainly. Then with HIST, and with BLEND whose morning is bars 4..min(17, trigger bar) only: (a) sort and hedge with the same beta, (b) HIST sort with BLEND hedge ((b) is the clean one: in (a) the same morning feeds the sort and the beta). Reported: raw, leftover slope b, adjusted, by period, w/o best day.
- **All days** (no failure needed): leaders minus laggards at Q2's fixed clock, afternoon hedged return in bp, with H1, HIST, BLEND, by period.
- **B4**: only if all 11 sector ETFs are in this panel on 95% of B4's 2025-04..2026-12 days AND its own beta on this panel reproduces −5.28 bp within 1 bp; then HIST and BLEND (morning to min(11:00, decision time)). Otherwise NOT DONE. B4's 2016-2024 bars are not refetched.
- **"The conclusion changes" means:** B5's label under its own rule moves off NO EFFECT SEEN (pooled \|t\| >= 2 with the same sign in 2024-25 and 2026) on the raw number with the new beta, and the adjusted number agrees in sign; for B4 the gap changes sign or crosses its netted cost (8.8 bp). **"The number moves"** = a change of 3 bp or more (about 1 standard error) without a new label. **"The beta fix works"** = leftover \|b\| <= 0.07 (a third of 0.22) without any control-day correction. Even a new label reopens no rule unless the gap reaches half the cost (16 bp); B5's range was −9 to +3 bp, so that is unlikely and is said here first.

## Q4 (one frozen forward look, size before costs first)
**Mechanism.** On a day when a stock trades far more with the market than usual (basket, index and ETF flow, a macro day), its morning move beyond the market is more likely flow pressure than news about the company, so more of it should be given back; a stock that has come loose from the market has its own story, and its move should hold.
**Beta surprise** S = BLEND − HIST at 11:00 (= w x s, already shrunk). Fifths of S inside HIST fifths. Morning own move = return p0 → close 17 hedged with BLEND, in ATR units; winners / losers = top / bottom fifth of it inside the S fifth. Afternoon = entry to exit hedged with BLEND, bp, equal weight, one value per day. Bar 18 is skipped, so the bounce off the 11:00 print is not in the result.
| Config | Definition | Predicted |
|---|---|---|
| K1 | top S fifth: losers minus winners (give-back) | > 0 |
| K2 | bottom S fifth: losers minus winners | <= K1, near 0 or below |
| K3 | K1 − K2 (the mechanism itself) | > 0 |
| K4 | mean \|afternoon hedged move\| ÷ ATR%, top S fifth minus bottom S fifth, inside fifths of \|morning own move\| | < 0 (smaller own move); not a trade |
**Order:** gross size first, DEV first. Cost = B5's table (`2026-12-24-B-failed-morning/code/lib.py` `cost_bp`: LR8 entry 1 bp and market exit max($0.01, 1 bp), quoted-spread table by liquidity, dated fees, 1.2 bp borrow, SPY leg x beta; shorts only in easy-to-borrow names, today's flags), about 33 bp for the two sides. A config is **worth a cost line** only if its gross effect is >= 16 bp (half the cost) on DEV; then its after-cost number is shown, costs always in. No R figure is produced. DEV numbers go into `results/frozen.json`; 2026 is then read once for all four and all four are reported.
Smallest visible effect: 2.8 x SE printed; guess 6-12 bp a day, so a tradable 16 bp would show. No more configurations: no other cut-offs, clocks, exits or sorts.

## Q5 (optional, description only, Live)
Only if a ready per-lot file with real entry and exit times exists (the KQ-09 `tools/build_madj.py` output or B26's build output; neither is committed today, and none is rebuilt here). For lots entered after 11:05: market part of R with BLEND against the prior-session beta, mean absolute difference per lot, correlation, and the difference in pool day totals. R after LR8; rule changes in the window named (LR8 11-12, burst brake 11-23, ARENA 12-02). No per-setup numbers, no "rest earns" verdict: that is B26's. If no file: NOT DONE.

## Planned configurations (every one reported; none added without a dated ADDENDUM.md entry)
| Part | Count | What |
|---|---|---|
| Q1 | 10 | BLEND vs HIST (the primary); 7 forecasters vs H1 (H2, H3, H4, HIST, M1, M2, BLEND); LIN vs HIST; ETF row |
| Q1 described repeats | 4 | primary on 5-minute steps and on 5-minute lead-lag steps; BLEND-day and BLEND-stock |
| Q2 | 10 | D1..D10 (D0 is the reference they are read against) |
| Q3 | 8 | B5 events: HIST, BLEND (a), BLEND (b); all days: HIST, BLEND, and H1 as a new number; B4: HIST, BLEND |
| Q4 | 4 | K1..K4 |
| **Total** | **36** | tests under the luck control |
| Not tests, also reported | 24 | DEV fitting tries, in-sample: 4 candidate bases for HIST + 14 κ values (18); checks: D0, B5 with H1, planted, shuffled placebo (4; B4's own-beta check is a fifth if B4 runs); second-criterion figure (1); H2/H3 without big daily returns (1) |
| Q5 | 3 | described cells, Live, only if a file exists |
**Luck control.** Bonferroni over all 36: a two-sided 5% needs day t >= **3.2** (p < 0.0014). Benjamini-Hochberg at 10% over the same 36 is shown beside it. Cuts by liquidity, period, SPY sign, SPY size and "without top days" are robustness rows of a counted configuration, never new findings.

## What is NOT done
No gate, no day-type switch, no filter or exit change on any live setup, no hedge promotion, no sizing tilt (rule 26). No setup is built, seated or proposed for a seat. No use of today's bars before 09:50. No Alpaca call (the panel came from the stored packs). No locked-block read. No per-setup Live verdict. No new leaderboard or dashboard column. B26's and B5's folders are not touched.

## Verdict for the study (Q1 decides; Q2-Q4 carry their own labels)
- **PASS** = Q1's pass line is met in full.
- **PROMISING** = Δ > 0 on DEV and on 2026 with 2026 day t >= 2, but under 0.010 or under t 3.2; OR the blend fails while HIST beats H1 by >= 0.010 on 2026 with day t >= 3.2 ("PROMISING, history fix"; written "re-levelling only" when the base is H1 itself, since then the gain is just a and b).
- **FAIL** = anything else. A FAIL with a smallest visible effect above 0.010 is written "FAIL, cannot tell".
- Q4 label: **LEAD** (K1 or K3 >= 16 bp gross on DEV and on 2026, same sign, 2026 day t >= 3.2, > 0 without the best day and without the best 2, best-day share < 50%, and K1 > 0 after full cost), **SMALL** (same sign in both periods with 2026 t >= 2, below 16 bp) or **NONE**.

## What a reader should do with each outcome
- **PASS:** PROPOSALS.md suggests BLEND (κ, base, a and b frozen) as the standard hedge in Explorer event studies that start after 11:00, and as an extra figure in market-adjusted-R **research tables only**. A research-tool change; the owner decides; nothing live and no dashboard changes.
- **PROMISING, history fix:** suggest HIST in place of the 20-session 5-minute beta in new studies; keep sorting inside beta groups.
- **FAIL:** keep the current beta and B5's two guards (sort inside beta groups, correct the leftover slope on control days). Drop intraday-beta work unless a new reason appears (for example 1-minute bars or quotes).
- **Q2** tells later studies which guard they need: a lasting error needs a better history beta; a same-day shift needs the blend; "in play" needs a control for the size of the morning move.
- **Q3:** if a conclusion changes, PROPOSALS.md asks for a dated pointer in the old NOTES.md; the old numbers stay as they were.
- **Q4 LEAD:** one backlog entry (`research/backlog.jsonl`) for the normal gates, with its mechanism; no seat. SMALL or NONE: written down, not re-tested with other cut-offs.

## Agents and order
This file → panel build (counts only) → skeptic review of this file (below) → plan critic (planted check, shuffled placebo and noise) → DEV fits and `results/frozen.json` → 2026 once (Q1, then Q2-Q4) → 2 skeptics (independent rebuild of Q1's primary and D0; statistics and meaning) → NOTES.md with every configuration counted. Any change after this point goes in ADDENDUM.md, dated, with its reason.

## Review before scoring (skeptic, 2027-01-02; nothing had been scored; only shape and coverage files were read)
1. **Leak closed: M2 used SPY's bar after 11:00.** Its "next bar" term for bar 17 was bar 18. Lead and lag now stay inside bars 4..17.
2. **Wrong-reason result closed: stale prices.** The blend pulled a re-levelled HIST toward a raw 5-minute M1, which reads low for thin names, so it could lose (or κ could hide it) for a reason that has nothing to do with the morning. The blend now adds the like-for-like surprise M1 − H1.
3. **Clip bias removed.** M1 was clipped at 0.2-3 before blending; with an error near 0.8 that lifts its average and fakes "more beta". Pieces are now blended raw (s limited to ±2) and only the final forecast is clipped.
4. **B5's 0.22 restated.** It is the leader-minus-laggard gap in leftover beta on matched control pairs, from the entry after the trigger, with F1 measured to SPY's extreme bar; not "0.2 above a stock's own history" and not a 20-day daily beta. File, row and line references were checked against B5's code and are right. D0 is renamed an analogue (it is not that number); its "stop if outside the band" rule, a fork, is gone. The true replication sits in Q3 and must also match the 107 events.
5. **Matched to the panel as built.** 468 full sessions to 2026-12-31; at most 57 daily returns, so H3 is "long daily" (at least 40) and is missing 2025-04-01..04-29, not "until June"; the common sample now requires H3 and starts 2025-04-30; 09:50 price and 15:55 price follow `panel_lib` (closes), with one rule for a missing 09:50 print; B5's daily fallback needs the last 20 columns of the 60-column `d_ret`; big daily returns and missing dividend adjustment are stated; the Alpaca clause is dropped.
6. **Terms pinned down.** How a, b, the base and κ are "fitted" (least squares on E, DEV only); the truth has no intercept; the "print in bars 17-18" rule; D1/D2's neighbouring session; which period Q2's labels are read on (2026, with a fallback) and a firm / leaning rule using standard errors; Q4's entry when bar 19 has no print; the B4 condition.
7. **Power made honest.** 0.010 needs true same-day beta movement of about 0.3; a smaller real gain is the likely case and reads PROMISING. The planted check now uses simulated returns (the old one would have computed a real blend result before the fit), and a shuffled placebo gives the noise figure and must not beat zero. The κ grid gains 96 and 192 so a small true movement does not sit on the grid edge.
8. **Counts completed.** 34 → 36 tests (BLEND-day and BLEND-stock split a gain into "all betas moved that day" and "this stock's beta moved"); the text no longer says "the whole table" is repeated when only the primary is; 18 in-sample fitting tries and the checks are listed. The t bar stays 3.2.
9. **Rule 26 and owner rules.** Day cuts are marked as description, not switches; the PASS proposal no longer adds a leaderboard column (owner: the leaderboard has many columns) and no old study folder is edited.
**Left open, stated rather than fixed:** (i) 2026 is not an untouched holdout; (ii) 5-minute bars cannot fully remove stale-price bias in M1 even like-for-like, since the morning is busier than the whole day that H1 uses; LIN and the M1-vs-M2 line show its size; (iii) common-stock and easy-to-borrow lists are today's, not point in time; (iv) B5's panel took each stock's own last 20 daily returns while this panel uses one shared date grid, so B5's fallback betas can differ slightly: the 0.5 bp / 0.02 tolerance decides; (v) the power guess 0.003-0.006 is a guess until the placebo run.
