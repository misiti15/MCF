Educational only — not financial advice

# KQ-18 Trend-or-chop hour — PRE-REGISTRATION REVIEW (adversarial, before any data)

Run 2027-01-01-16 KQ, lane Q, area KQ-18. Written 2027-01-01. REPORT ONLY: forecast scoring on bars is planned;
no trade, no R, no simulator. Nothing is proposed for the system.

**In plain words (5 lines).**
1. The plan was read against the traps KQ-01 fell into (its NOTES and both skeptic files). **No market data was
   read for this review: no pack downloaded, no E, no feature, no loss. Configurations scored: 0.**
2. No look-ahead and no target leak were found in any of the 16 candidates as written. The splits, the purge and
   the locked-block handling hold.
3. Six things could have let a false positive through or left the study without a verdict. All are fixed in
   PREREG.md: the two most flexible candidates were judged against too weak a baseline; the range control compared
   unlike models; the "thin name" filter was computed on an already-filtered sample and could have voided the
   study after the holdout was spent; the tick-tier artefact named as a falsifier was not in the pass bar; two
   baselines and the top-decile rule were ambiguous; a self-test could fail by chance.
4. 16 edits (R1-R16). Candidates stay at 16. No feature, window or threshold search added; two control baselines
   were made harder, one control comparison corrected, ambiguities closed.
5. Honest expectation unchanged: small effect or none. The pass bar is hard but reachable; "no lift" stays a
   valid result.

Files read: this run's `PREREG.md` (first version, commit d549b2e9), `SOURCES.md`, `DISPATCH.md`; KQ-01's
`NOTES.md`, `SKEPTIC_1.md`, `SKEPTIC_2.md`, `BUILD.md`, `PREREG.md` (definitions of E1-E7, FULL, floors);
`research/kestrel/REGISTRY.md` rows KQ-15 / 17 / 18 / 24. Files written: `PREREG.md` (edited), this file.

---

## 1. Problems found and fixed (most serious first)

| # | problem | how it would have hurt | fix in PREREG.md |
|---|---|---|---|
| 1 | **C15 and C16 were judged against B3, but they also receive B4's range inputs** | Range is forecastable (KQ-01, t 9+), and range moves E. C15 / C16 could clear gate t >= 3 against B3 on range information alone; the shape part then only had to clear t >= 2 (conditions 6 / 7). The family bar was weakest for the two most flexible candidates, and the validation ranking would have picked them for the wrong reason | R9: matched reference. C01-C14 vs B3, C15 vs B4, C16 vs B3G, for the validation ranking and for holdout conditions 1-5 |
| 2 | **Condition 6 (range control) compared a candidate WITHOUT range inputs to B4 WITH them** | Not like for like. A real shape signal could fail it (B4 simply knows more about the denominator), and a pass did not show that the lift survives once range is controlled: falsifier (b) was not actually tested | R13: nested twin k+R = B4's regressors + the finalist's features, against B4 (gate t >= 2.0 and a top-decile gap above 0). Control refit only, at most 3, counted. The old comparison is still printed, labelled "not nested" |
| 3 | **E8 (thin-name filter) was computed over VALID past windows only, and allowed 5 of 20 invalid** | Averaging n60 and ticks over windows already cut at n60 >= 45 and ticks >= 5 is biased up. In KQ-01's panel the 25th percentile of bars in the target hour was 49 and the 5th was 35 among eligible rows, so well over 5% of "eligible" rows here could have been not valid. The 5% INFRA limit was measured on the HOLDOUT: the study could have been voided after spending it. A large ex-post drop is also a selection on the outcome window | R1: statistics over all present sessions; a build-time check on FIT from bar counts and cent ranges only (no E) fixes one of two pre-set rungs (50 / 15, or 55 / 18 when more than 3% are not valid) and stops the run at stage 1 if more than 5% remain. Outcome-blind, recorded before any analyst starts |
| 4 | **The tick tier was a named falsifier (section 1 c) but not in the pass bar; survivorship and split adjustment were not mentioned** | A lift living only in low-cent-range names (E takes few values there) could PASS. The 2-year tier is near a survivors' list and is split-adjusted as of 2026-11: `ticks` is not the true step count for names that split later | R12: condition 4 also needs every tick tier and BOTH bar-source tiers (the Live tier has neither limit). R14: limits stated |
| 5 | **Today's activity was not in any baseline** | E is mechanically tied to the hour's bar count and cent range; both persist within the day. B3 / B4 knew only the 20-session level of bars. A "shape" feature can proxy "this name is busy / dead today" | R3: `bs_so` (share of minutes so far with a bar) added to B4 (and so to B3G, C15, C16 and the twins). Today's range was already spanned by B4's inputs + ln p0 |
| 6 | **Ambiguities that change numbers** | (a) B3G: with or without the clock? Without it C16 "beats" it on time of day. (b) Tier cuts per tau or pooled; ties at nb_own20 = 60; empty cells have no B2 forecast. (c) Top decile with tied forecasts (B0, B1, B2, C11, C12); "1.25 x the base rate (mean over sessions)" as a mean of ratios or a ratio of means. (d) "SPY must have a valid row" conditioned every row on SPY's OUTCOME hour. (e) C11's medians "over eligible rows" could have been read as valid rows (target-window information in a feature). (f) eff(W) on actual bars or the filled grid; m_noise validity. (g) Constant columns (C07's missing dummy at 09:50). (h) "pick 2 ... if not pick 1" | R2, R4, R5, R6, R7, R11, R12: each written out; see PREREG section 11 |
| 7 | **Estimator self-test could fail by chance** | 60 paths x 78 five-minute bars: standard error of the mean ratio about 0.013 against a band 0.96..1.02 around an expected 0.99. A correct formula fails a few times in 100 and the run stops as INFRA | R8: 200 paths |
| 8 | **C11 / C12 can never pass** | One number per (session, tau) cannot reorder stocks: top-decile precision = B3's, so condition 2 is impossible. Not a false-positive risk, but a finalist slot spent on them would waste a holdout read | R10: reported, ranked, not eligible as finalists; ceiling PROMISING stated |
| 9 | **Process traps from KQ-01** | Freeze by hash only; skeptic after the holdout; look-ahead check without a power test | R16: freeze by commit, skeptic before the holdout "must be able to block", the unit check must also show that past-window changes DO move the trailing features |
| 10 | **Holdout sentence inaccurate** | It said KQ-17 / KQ-24 had read the holdout; the REGISTRY shows both open. It did not say what is already known about those sessions | R15: corrected; known facts stated (quieter hours, realised / forecast 0.82; 09:50 odd for range estimators) |

---

## 2. Checked and left unchanged

| check | finding |
|---|---|
| Look-ahead in features (bars at or after T) | None as written. Every feature is defined on bars m <= m_t − 1 or on earlier K-sessions; p0 is the close of a bar stamped m_t − 5..m_t − 1 (stamps are bar starts, so the bar is closed); the decision times are multiples of 5 minutes, so every 5-minute bar used is complete. Filled grid is forward-only |
| Target / feature overlap | None. Target = bars m_t..m_t + 59. The 10:30 row's features contain the first 40 minutes of the 09:50 row's target: that is a different row and inference is per session, so it is not a leak |
| Trailing own-hour averages including today | `e_own20`, `e_prev`, E8, `m_noise`'s denominator all use "previous K-sessions": today is excluded. At 10:30 today's 09:50 hour is NOT in `e_own20` (it ends 10:49). The extended unit check (R16) tests this |
| Locked block through trailing windows | Longest look-back = 20 K-sessions + 21 daily bars. The first FIT session 2025-04-01 has exactly 21 warm-up sessions (2025-03-03..03-31) and 21 donor daily bars from 2025-03-03. Nothing can reach 2025-02-28. Asserts in every script kept |
| Half-days, short packs | Out of the calendar K entirely (no targets, skipped by trailing windows), as KQ-01, where skeptic 1 rebuilt this exactly. FULL uses the whole day: a data exclusion (5 scheduled half-days, 2 truncated downloads), not a market outcome |
| Splits and purge | By session date only; cut-offs, tiers, winsor limits and scalers from fitting rows only; set P frozen before the holdout file is opened. The purge does not cover the 20-session trailing window and need not (R15 explains) |
| Holdout contamination | Sensitivity checks on the holdout are in the one frozen pass and cannot change a verdict. The holdout file is separate; the builder may print feature-side counts only (R1 adds: not the valid-row count) |
| Zero range, few bars, stale names | valid needs n60 >= 45 and ticks >= 5, so no zero-range target; features are missing (with a dummy) on a zero range; E5 + E8 keep thin names out ex ante; S1 / S2 / S5 and `rw_ref.json` read the artefact directly |
| Pass bar too easy? | Gate t >= 3.0 on one number per session (smaller of plain and Newey-West) for <= 3 finalists chosen on separate data: adequate. One-sided Bonferroni for 16 on ~24 independent weeks is about 3.0. Size bar (25% precision against a ~20% base AND +2.0 points over the tier baseline) stops a tiny-but-significant MSE gain from passing |
| Pass bar impossible? | No. SOURCES' own random walks: a 1-sd-per-hour drift moves mean E from 0.51 to 0.62, which would clear it. It is hard: with R1-R13 a PASS needs 7 conditions incl. 3 + 3 + 3 + 2 subgroup means. A real effect at t >= 3 over 115 sessions should have positive subgroup means; PROMISING catches the rest |
| Configurations counted | 16 candidates, 6 baselines, 3 outputs, S1-S8: counted. Added to the counter: <= 3 control twins, 1 eligibility rung. GBT hyper-parameters, windows, block length fixed; no loop is left open |
| Level drift (KQ-01 F1: a frozen level went stale) | Here the level input `e_own20` is trailing, so it refreshes itself. A market-wide feature could still earn MSE on level alone, but condition 2 is purely cross-sectional, so level alone cannot PASS. S4 sizes it |
| Rule 26 / PROT-27 | Section 9 keeps the line: no day label, no setup R, no gate / switch / sizing use. Unchanged |

---

## 3. Open risks the builder and the stage-4 skeptic must watch (not fixable on paper)

1. **Eligibility will be well below KQ-01's 77%.** `tk_med20 >= 20` cents in an hour excludes most low-priced names
   at midday. The result will describe liquid, mid- and high-priced names. Report rows per rule, per tau and per
   price bucket before any score, and say so in the first lines of NOTES.
2. **Split-adjusted prices in the 2-year tier.** A later reverse split inflates the cent range of earlier sessions
   (a coarse true grid looks fine); a later forward split deflates it. Not detectable from these packs. The Live
   tier is clean; condition 4 needs it. Skeptic: compare the share of E exactly 0 or 1 by tier and by bar-source.
3. **Sub-penny prints / minimum price step.** If 1-minute bars carry sub-penny off-exchange prints, `ticks` is a
   range in cents, not a number of steps, and the rounded random-walk table is only a rough guide. If the minimum
   quote step changed inside the sample (not verified here), report before / after.
4. **Survivorship and donor sessions** affect FIT coefficients most (34 sessions use names still listed on
   2025-05-20). Both series share the rows, so it cannot favour a candidate directly; it can shift the population.
5. **Serial correlation.** KQ-01's daily gains had lag-1 0.41 (about 36 effective days of 115). The gate uses the
   smaller of two t values and S8 adds weekly blocks; quote the weekly t next to any headline.
6. **Many near-copies in the cross-section** (index ETFs, leveraged pairs). Handled by the per-session t, not by
   the row count; never quote a row-level t.
7. **The holdout's bars are not virgin.** Spent on range by KQ-01, read by other runs for other targets. Every
   holdout number must carry that sentence (section 2).

---

## 4. Frozen specification after review (summary)

- **Splits (by session date):** warm-up 2025-03-03..03-31; FIT 2025-04-01..12-31 (187 full sessions expected);
  VALIDATION 2026-01-02..06-30 (first 5 purged, 118 scored); HOLDOUT 2026-07-01..12-23 (first 5 purged, 115
  scored; 2-year history bars to 2026-10-05, Live session bars from 2026-10-06), scored ONCE. Locked block
  2024-11-01..2025-02-28 never read; nothing after 2026-12-24.
- **Unit / target:** (symbol, session, tau) at 09:50 / 10:30 / 11:30 / 13:00 / 14:30; E = |close − open| ÷
  (high − low) of bars m_t..m_t + 59; valid = 45+ bars and 5+ cents of range; events trend = E >= FIT q80(tau),
  chop = E <= FIT q20(tau).
- **Eligibility:** KQ-01's E1-E7 + E8 (15+ valid past hours of 20, mean bars >= 50 and median range >= 20 cents
  over all present past sessions; one pre-set tighter rung decided on FIT bar counts).
- **Baselines (6):** B0 base rate; B1 clock; B2 clock x tier cell; **B3** cell + own 20-session E for that hour +
  liquidity, price, bars, ticks (the gate for C01-C14); **B4** = B3 + range inputs + today's bar share (gate for
  C15, control for all); **B3G** = C16's learner without the shape features (gate for C16).
- **Candidates (16):** C01-C03, C10, C13 efficiency so far / last 60 / last 30 / opening 20 min / same hour
  yesterday; C04-C06 Parkinson-vs-Rogers-Satchell (and Garman-Klass) drift share on 5-minute bars; C07-C09
  variance ratio 5 vs 30 min, sign-run share, move in noise units; C11-C12 market-wide and SPY (diagnostic, not
  finalists); C14-C15 linear combinations; C16 boosted trees.
- **Scoring:** squared error of E per row, one number per session d_s = MSE(reference) − MSE(candidate); gate t =
  smaller of day-clustered and Newey-West (5 lags); best-session share, w/o best and w/o top 2 sessions; top-decile
  precision within (session, tau) with shared ties.
- **Finalists:** at most 3 from validation by d against the matched reference.
- **PASS (holdout, all of):** 1 gate t >= 3.0; 2 top-decile trend precision >= 1.25 x base rate and >= reference
  + 2.0 points; 3 positive at 4 of 5 times; 4 positive in every liquidity third, bar tier, tick tier and both
  bar-source tiers; 5 positive w/o top 2 sessions and best-session share < 50%; 6 range-controlled twin beats B4
  (t >= 2.0, top-decile gap > 0); 7 C16 beats B3G (t >= 2.0). PROMISING = 1 holds, another fails. FAIL otherwise.
  INFRA = under 90 holdout sessions, over 10% not-full sessions, over 5% not-valid eligible rows (also checked at
  build), self-test fail, locked-block assert.

Counter after review: candidates 16, baselines 6, control twins <= 3, eligibility rung 1 used, sensitivity
checks 8, post-hoc additions 0, **scored so far 0**.
