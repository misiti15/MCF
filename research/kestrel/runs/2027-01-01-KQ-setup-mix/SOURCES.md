Educational only — not financial advice

# KQ-16 setup-mix check for pooled Live cuts — outside sources

Run 2027-01-01-09 KQ, area KQ-16. Research only. This file records outside method sources and how the chosen method maps onto MCF data. No MCF number is computed here; the MCF figures quoted are the standing ones, with their files.

**How this was checked.** Read-only web search and fetch on 2027-01-01, no logins. Search worked. Direct page fetch worked for arxiv.org only; en.wikipedia.org, kellogg.northwestern.edu and ftp.cs.ucla.edu were not reachable from this session (outside its allowed network domains). Tags:

- **[paper read]** = the paper's own text was fetched and the method read there.
- **[search-confirmed]** = title / authors / venue and the headline claim confirmed from search results; the method detail is written from knowledge and is **not re-verified online**. Formulas must be re-derived and unit-tested in code (see "Checks the tool must pass"), not copied on trust.

The question behind the area: a pooled Live gap between two buckets of lots (before / after 13:00, blocked / taken, wide / tight stop, before / since ARENA) can come from two things: the same setups doing differently in the two buckets, or different setups filling the two buckets. The literature calls the second a composition (mix) effect; when it flips the sign it is Simpson's paradox.

---

## S1. Kitagawa — "Components of a Difference Between Two Rates"

- Evelyn M. Kitagawa. Journal of the American Statistical Association 50(272), 1168-1194, Dec 1955. Known in economics as the Kitagawa-Oaxaca-Blinder decomposition. Historical review that places it: Keiding & Clayton, "Standardization and Control for Confounding in Observational Studies: A Historical Perspective", Statistical Science 29(4), 529-558, 2014, https://arxiv.org/abs/1503.02853 (abstract page read).
- Tag: **[search-confirmed]** (citation; additive split of a crude-rate difference into a standardized-rate part and a composition part; both populations treated symmetrically by standardizing to the average of the two compositions). Formula below: **not re-verified online**.
- The ONE step we take: the **exact two-part split with averaged weights**. For buckets A and B and groups s:
  pooled gap = sum over s of avg-share(s) x (mean_A(s) - mean_B(s))  [inside-group part]
             + sum over s of avg-mean(s) x (share_A(s) - share_B(s))  [mix part],
  where share_A(s) = the fraction of bucket A's lots that are in group s, avg-share = (share_A + share_B)/2, avg-mean = (mean_A + mean_B)/2. The two parts add to the pooled gap exactly; there is no leftover interaction term because the weights are the two-bucket averages.
- Pitfall: the split is exact only for groups present in BOTH buckets. A group that appears in one bucket only has no inside-group gap; using either bucket alone as the standard changes the answer (the "index number" problem the averaged weights avoid). It is accounting, not cause: the mix part says how much of the gap goes with who is in the bucket, not why.
- Map to MCF: group = setup (then setup x time bucket); rate = avg R per lot after LR8 costs. Setups with lots in one bucket only go in a third, separately reported "no overlap" line (lots, R, share of the pooled gap), never silently dropped.

## S2. Bickel, Hammel, O'Connell — "Sex Bias in Graduate Admissions: Data from Berkeley"

- P. J. Bickel, E. A. Hammel, J. W. O'Connell. Science 187(4175), 398-404, 1975.
- Tag: **[search-confirmed]** (pooled 44% vs 35% admitted; department by department few units differ, about as many each way; pooled across departments "a small but statistically significant bias" the other way; cause = one group applying more to the departments that are harder for everyone).
- The ONE step we take: the **three prints side by side**: (1) the pooled gap, (2) the unit-by-unit tally (how many units show a gap each way, how many clear noise), (3) one combined inside-unit figure. None is shown without the other two.
- Pitfall: the inside-unit answer is not automatically "the truth": the paper's own conclusion is that the pooled gap is real but is produced earlier (which department people apply to). Both are facts about different questions.
- Map to MCF: this is exactly the KQ-01 skeptic-2 case: the tight-stop setups are the "hard departments" that fill one bucket. Tally = setups with the gap in the pooled direction / against it (as PROT-10 already states: 40 of 64 setups better wide), with a sign test, next to the pooled and inside-setup figures.

## S3. Gormley & Matsa — "Common Errors: How to (and Not to) Control for Unobserved Heterogeneity"

- Todd A. Gormley, David A. Matsa. Review of Financial Studies 27(2), 617-661, 2014. DOI 10.1093/rfs/hht047.
- Tag: **[search-confirmed]** (abstract: demeaning the dependent variable by group, and adding the group mean of the dependent variable as a control, "produce inconsistent estimates and can distort inference"; the fixed-effects estimator is consistent). Detail below: **not re-verified online**.
- The ONE step we take: the inside-group figure is the **fixed-effects (within) estimator**: subtract the group mean from BOTH the outcome and the bucket flag, then regress; never subtract it from the outcome alone. For a two-bucket flag this equals a weighted average of each group's own gap with weights n_A x n_B / (n_A + n_B), so groups that sit almost wholly in one bucket count for almost nothing.
- Pitfall: "setup-adjusted R" (R minus the setup's average) compared across buckets is the wrong shortcut: it is biased toward the pooled answer whenever the bucket flag itself differs by setup, which is the very case we are testing. Second pitfall: with two sets of groups (setup and session) the shortcut errors compound; use real two-way effects or cells.
- Map to MCF: the helper returns two inside-setup numbers: the Kitagawa inside part (S1, mix-neutral, adds up) and the fixed-effects gap (this source, the most precise). If they disagree in sign, that is reported as "depends on which setups are weighted". It also prints the share of the bucket flag's variance that lies INSIDE setups; when that is small (stop-width terciles are nearly a setup property) the inside-setup test has little to work with and is labelled "cannot tell", not "no effect".

## S4. Alipourfard, Fennell, Lerman — "Can you Trust the Trend: Discovering Simpson's Paradoxes in Social Data"

- Nazanin Alipourfard, Peter G. Fennell, Kristina Lerman. WSDM 2018. arXiv 1801.04385: https://arxiv.org/abs/1801.04385
- Tag: **[paper read]** (PDF fetched, text extracted).
- The ONE step we take: the **systematic scan**. Fit the trend on all data; bin the conditioning variable; fit the same model inside each bin; compare the sign of the pooled trend with the average of the inside-bin signs; a pair (trend variable, conditioning variable) is flagged when they differ. Run it over every candidate pair rather than only where a reversal is suspected.
- Pitfalls it names: the bin width is a free choice (too small: too few samples for a meaningful fit; too large: the mix hides inside the bin), and the authors say a more principled binning and re-aggregation is still needed. A plain multivariate regression with the conditioning variable added misses cases where the inside-group slopes differ by group. The scan itself does not correct for how many pairs were tried.
- Map to MCF: the re-read is this scan with a FIXED list of cuts (declared before any number is read) and fixed bins: setup, then setup x the tod_1216 time buckets. No bin tuning. Every cut scanned counts as one configuration; the verdict bar is adjusted for the number of cuts.

## S5. Pearl — "Comment: Understanding Simpson's Paradox"

- Judea Pearl. The American Statistician 68(1), 8-13, 2014 (UCLA technical report R-414). With Armistead's reply in the same issue (68(1), 1-7).
- Tag: **[search-confirmed]** (no statistical criterion alone says which table to trust — attributed to Lindley & Novick 1981; the choice depends on the causal story; Armistead: examine any conditioning that produces a reversal before accepting either table). Rule below: **not re-verified online**.
- The ONE step we take: the **which-table rule**. Condition on the third variable when it is fixed before the "treatment" and influences both treatment and outcome; do NOT condition when the treatment changes it (a mediator) or when it is a common result of treatment and outcome.
- Pitfall: conditioning on the wrong thing manufactures a gap as easily as pooling hides one.
- Map to MCF: the setup is fixed before the lot exists and decides both the bucket (its trigger window, its stop rule, whether its names have wide spreads) and the payoff, so setup is a legitimate thing to condition on for the question "does the bucket matter for a given setup". Things decided after entry (exit reason, hold time, whether the -2R latch later fired) are never conditioning variables in this tool. For a gate (PROT-01) the pooled figure stays the right one for "what did the gate do to the book"; the inside-setup figure answers only "does the gate sort lots within a setup".

## S6. Petersen — "Estimating Standard Errors in Finance Panel Data Sets: Comparing Approaches"

- Mitchell A. Petersen. Review of Financial Studies 22(1), 435-480, 2009. NBER WP 11280.
- Tag: **[search-confirmed]** (residuals correlated across firms within a period = "time effect"; OLS errors biased; Fama-MacBeth errors, i.e. the t of the per-period estimates, are unbiased under a time effect; 42% of surveyed papers made no adjustment).
- The ONE step we take: with a shared-day shock, compute the figure **once per session and take the t of the per-session series** (this is MCF's day-clustered t, mcf/analytics/robust.py).
- Pitfall: few clusters. Cluster-based errors are unreliable with a small number of periods, and a per-period estimate needs both buckets present in that period.
- Map to MCF: each of the three figures (pooled, inside-setup, inside setup x time) is recomputed per session; Day t = t of that series; "w/o best day" and "w/o top 2 days" drop the sessions that contribute most to the gap. 61 sessions in all, about 20 since ARENA: the count of sessions that carry both buckets is printed beside every t.

---

## Method chosen for the study

**Kitagawa's exact two-part split (S1) as the accounting, with the fixed-effects inside-setup gap (S3) as the precise estimate, both judged by the per-session series (S6), and read with Pearl's which-table rule (S5).** S2 gives the layout (three prints + unit tally), S4 the discipline of scanning a fixed list.

### Mapping onto MCF data

- **Unit:** one Live lot, counted once (KQ-10 duplicate key, research/kestrel/runs/2026-12-31-KQ-partial-pooling/code/build_panel.py). **Outcome:** trade R after LR8 costs (mcf.costs cost_r_lr8 / with_cost_r). Source label on every number: Live. Graveyard lots in a separate table, never pooled with the arena.
- **Window:** 2026-10-06..2026-12-31 (61 sessions); the locked block is not in range. The ARENA rulebook change (session 2026-12-02) is inside the window: every cut is shown for the whole window and split before / since 12-02, and the "before vs since ARENA" cut is itself one of the cuts (there the mix question is which setups were trading in each period).
- **Helper output for a cut with buckets A, B:**
  1. Pooled: avg R in A, in B, gap, lots.
  2. Inside setup: Kitagawa inside part + mix part + no-overlap line (they add to the pooled gap, unit-tested); fixed-effects gap; setups for / against the pooled direction with a sign test; share of the bucket flag's variance inside setups.
  3. Inside setup x time bucket (tod_1216 buckets): the same, cells as groups. For the 13:00 cut the time bucket IS the cut, so level 3 uses setup x session there instead (same setup, same day, before vs after).
  4. For each of 1-3: Day t (t of the per-session gap), gap w/o best day, w/o top 2 days, best-day share, sessions carrying both buckets.
- **Cuts (fixed list, each = 1 configuration):** stop-width terciles (PROT-10, shorts), before / after 13:00 (PROT-08, gap-down core), spread gate blocked vs taken (PROT-01; blocked lots are not Live fills, so that cut keeps whatever source its standing number used and is labelled so, or is marked "not re-readable from Live"), tide cells side x SPY day direction since ARENA (STRENGTHS §6), before vs since ARENA (STRENGTHS §1). Any further standing cut found in KNOWLEDGE §3 / STRENGTHS is added to the list before numbers are read.
- **Verdict words per cut (set now):** "inside setups" if the Kitagawa inside part is at least half the pooled gap, same sign, and the fixed-effects gap has the same sign; "which-setup effect" if the mix part is more than half the pooled gap or the inside figure flips sign; "cannot tell" if under 20% of the flag's variance is inside setups or fewer than 15 sessions carry both buckets. Report only: protected items are re-measured, no change is proposed.

### Checks the tool must pass before any real number is read

1. Synthetic Berkeley-style data with a known zero inside-group gap and a built-in mix gap: tool returns inside part 0, mix part = pooled gap.
2. Synthetic data with a true inside gap and identical mix: mix part 0.
3. Inside part + mix part + no-overlap line = pooled gap to rounding, on real data.
4. Reproduce the known case: KQ-01 skeptic 2, pooled -0.059R vs -0.013R inside setups (research/kestrel/runs/2026-12-27-KQ-vol-forecast), on that run's own window.

### Pitfalls carried into the design

- **One-bucket setups** (S1): reported as their own line; a cut whose gap is mostly in that line is "which-setup" by definition.
- **Demeaning R only** (S3): not done anywhere.
- **Thin cells** (S4): setup x time cells with a handful of lots are kept in the weighted figures but the tally counts only cells with at least 10 lots in each bucket; the threshold is fixed here, not tuned.
- **Conditioning on outcomes** (S5): only pre-entry variables define groups.
- **Few sessions / one big day** (S6): Day t, w/o best day, w/o top 2 days and the both-bucket session count on every line.
- **Many cuts:** the number of cuts read is stated; with 5 cuts a single |Day t| near 2 is not evidence (Bonferroni bar about 2.6 for 5).
- **KQ-10 holdout:** no mechanism-group figures on 12-02..12-31; groups here are setups and setup x time cells only.
- **Inside-setup is not "true edge":** a mix effect is still a real fact about the book (which setups trade when); the tool says where a gap lives, not that it can be harvested.
