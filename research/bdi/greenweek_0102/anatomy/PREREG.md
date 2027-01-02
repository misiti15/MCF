Educational only — not financial advice

# GW1 — Green-day anatomy and feasibility: pre-registration

Written 2027-01-02 (UTC) BEFORE any per-session R was computed (only the journal schema and the membership-log
structure were looked at). Research only: no config, setup, exit, seat or rule change follows from this study.

## Data (source: **Live**, journal run 1, closed lots, R after costs on the LR8 basis via `mcf.costs.cost_r_lr8`)
- Journals: `journal.db` on the 9 state branches at their 2027-01-01 21:22 UTC heads: mcf-data (Testing H),
  -testing (G), -testing2 (A), -explore1 (B), -livelab (C), -testingd (D), -testinge (E), -testingf (F), -gen (Gen).
  Graveyard excluded.
- Window: ARENA sessions 2026-12-02 .. 2026-12-31 (every date with lots). Locked block not touched.
- SPY: Alpaca 1-minute bars (GET, account feed), 09:30–16:00 ET.

## Books (each scored per session)
1. **CAND10** — Primary-candidates top-10, membership as it stood the night before each session
   (`mcf.report.primary_candidates.pit_members` with `membership_log`; "recorded" nights 12-08..12-31, "rebuilt"
   walk-forward for 12-02..12-05 — reported separately). Lots of every non-Graveyard account, identical signals once
   (the card's own dedupe). Side variants at N = 5 / 8 / 12 are reported for the setup-count question only.
2. **AH** — pooled Testing A–H lots (each account's lots count; no cross-account dedupe, it is the real book).
3. **AHG** — AH + Gen.
4. **LONG / SHORT** — AH split by side.

## Per-session record
R, lots, green (R > 0), SPY 09:50 state (09:50 close vs 09:30 open, %), SPY 09:30–09:50 range (% of open),
SPY 09:50→13:00 %, SPY 13:00→close %, net side of lots ((long − short)/all), stop count (exit_reason 'stop' or
'breakeven'), top-3 contributing setups (largest contributions with the day's sign), R by entry window
(09:30–10, 10–11, 11–12, 12–13, 13–14, 14–16 ET).

## Part 1 (descriptive) — what separates green from red
For each book, for each of 7 features (the 4 SPY measures, net side, stop share, lots): mean on green vs red days,
Welch t, and Spearman rank correlation of day R with the feature. 5 books × 7 features = 35 comparisons; with
n ≈ 21 (17 for CAND10 recorded) nothing here is a test: |t| < √(2 ln 35) ≈ 2.67 is called noise. SPY measures
after 09:50 are known only after the fact (description, never a decision-time rule; KNOWLEDGE 2026-12-31 on
close-known day types).

## Part 2 (descriptive) — concentration of red days
For each red day of AH and CAND10: share of the day's net loss from the worst 1 / 3 / 5 setups (and how many setups
traded), and the R by entry window. Across red days: which setups recur among the worst 3; share of all red-day
loss from the 5 setups with the largest summed red-day loss. Setup statistics use `mcf/analytics/robust.py`
(avg R, w/o best day, best-day share, day t, w/o top 2 days).

## Part 3 (FEASIBILITY — method fixed here)
Target: P(green day) ≥ 0.80 (≈ 4 of 5). For each book B with daily R series x (n days):
- **F1 analytic (normal):** P(green) = Φ(μ/σ). 80% needs μ/σ ≥ 0.8416. Report observed μ, σ, skew, μ/σ, implied
  P(green), P(≥ 4 of 5 green in a week) = binomial(5, p), and the μ needed at the observed σ.
- **F1b skew-adjusted:** Cornish–Fisher 20th percentile with sample skew g: z* = −0.8416 + (z²−1)g/6 with z = −0.8416;
  μ needed = −σ·z*.
- **F2 decomposition:** day R = sum over setups active that day. From the setup-day panel of the book, estimate n
  (setups active per day, mean), m (mean setup-day R), s (sd of setup-day R), ρ (mean pairwise correlation of
  setup-day R across days, pairs with ≥ 8 common days, day-level and split into same-side / cross-side). Then
  μ/σ ≈ √n·(m/s)/√(1+(n−1)ρ). Report the m (per setup-day, and per lot at the observed lots per setup-day) needed
  for 80% at n = 5, 10, 20, 40 for the observed ρ and for ρ halved (the best a long/short balance could plausibly
  buy). Long/short balance is expressed ONLY as the cross-side correlation term at equal per-setup risk (flat risk;
  no sizing tilt is evaluated).
- **F3 bootstrap:** 20,000 resampled 5-session weeks drawn with replacement from the book's daily R (i.i.d. days;
  plus a 2-day moving-block variant); P(green day), P(≥ 4 of 5 green). Three centring scenarios:
  (a) observed mean; (b) shrunk mean — per-lot avg shrunk as C3-BAR2: n/(n+150)·avg + 150/(n+150)·(−0.10),
  times mean lots per day (n = lots in the window); (c) zero mean (no edge). Scenarios (b) and (c) shift the daily
  series by a constant. Seed 20270102.
- **Realism statement:** "next week" expectation = scenario (b) for CAND10 and AH (the honest forward prior),
  reported beside (a) and (c).
Configurations for Part 3: 5 books (CAND10, AH, AHG, LONG, SHORT) + CAND N = 5/8/12 (3) = 8 series × (F1, F1b, F3 ×
3 scenarios × 2 bootstrap variants) — all reported, none selected. This is a feasibility analysis, NOT a book
selection rule (C3-BAR2 / rule 23: never choose a book by green %; RESEARCH_RULES 41: green days are not judged while
the 20-session R per lot ≤ 0).

## Part 4 — levers
Up to 3 levers NOT on the rule-26 guardrail list, each with the Part 1–3 evidence behind it. Anything that lands on
a guardrail is listed as "GUARDRAIL — owner must ask" with the prior result, not proposed.

## Pass bar
None (measurement study). Verdict PROMISING only if some non-guarded lever shows a measurable route to a higher
P(green) under scenario (b); else FAIL for the 80% target, with the numbers.
