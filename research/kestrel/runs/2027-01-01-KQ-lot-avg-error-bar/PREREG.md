Educational only — not financial advice

# KQ-20 Error bar for avg R per lot when one session dominates (tool) — PRE-REGISTRATION

Run 2027-01-01-22 KQ, lane Q, area KQ-20. Written 2027-01-02 (ET date of the run: 2027-01-01), to be committed and
pushed BEFORE any interval, standard error, t or false-alarm rate is computed. REPORT ONLY, and a statistics TOOL
study: the only thing it can ever propose is how an error bar is computed and printed. Nothing here is a gate, filter,
weight, rank, setup / account verdict or rule change. No setup is named or judged.
Outside methods: `SOURCES.md`. Data map: `DATA.md`. Claim and dedup: `CLAIM.md`.

**In plain words (5 lines).**
1. The owner reads books by total R and avg R per trade. That average is "all R ÷ all lots", so a session with 2,278
   lots (11-25) counts 5 times as much as a normal one. KQ-02 showed every usual error bar on it is too narrow: it
   misses the truth 11-13% of the time where 5% is promised.
2. We test 6 ways of drawing the error bar. The main one (chosen in advance) builds the bar from many redraws of
   FEWER sessions than we have, so the giant session is often left out and the bar learns how much it matters.
3. Each way is tried on thousands of "worlds" where we know the true average: our own sessions redrawn, our own
   sessions with signs flipped, and made-up panels with giant losing sessions. A good bar misses about 5%, and
   about equally on both sides. (One made-up world, where a giant losing day arrives with no warning at all, is
   shown as a reference only: arithmetic done before scoring shows no error bar built from the record can pass it.)
4. Then, and only then, each way prints its band for the arena's real avg R per lot (whole record, and before the
   12-02 ARENA rulebook; the 21 sessions since ARENA print as "cannot tell yet").
5. "No way reaches 5%; the widest honest band is a floor" is a valid result, defined in section 9 before we look.
   The pass bar may be out of reach for any method at 61 sessions (section 8); that is stated now, not afterwards.

**What was looked at before this file was written.** `CLAIM.md`, `SOURCES.md`, `DATA.md` (lot and session COUNTS only);
KQ-02's published `NOTES.md` / `PREREG.md` / `results/i_placebo_book.csv` (its false-alarm rates for the four old
tests, its post hoc 29% / 0.6% split, and the arena's avg R per lot by window: −0.141 / −0.173 / −0.027 on 57 / 40 /
17 sessions); KQ-16's and KQ-10's `PREREG_REVIEW.md` and KQ-16's `SKEPTIC.md` (prereg gaps, section 12). One timing
benchmark was run on MADE-UP numbers only (random sizes and totals, no MCF file read) to confirm the compute budget:
0.6 minutes per calibration cell at 4,000 worlds on one core. **No interval, SE or rate for any of the 6 methods below
has been computed on MCF data by anyone. Configurations scored so far: 0.** The centre of every band is already
published; what is fixed here is the methods, the worlds, the bars and the one-sided rates.
The pre-registration review (section 14, before scoring) added: the primary source re-opened (arXiv 2308.10138
sections 2, 4.1, 4.2, 5) to check C1's formulas line by line; arithmetic on the made-up recipes (session COUNTS and
normal-curve areas only: the cell 8 floor and the cell 13 truth, both in section 5). No method was run on any world.

---

## 1. Question and mechanism

**Question.** For the per-lot average θ = (sum of R) ÷ (number of lots) of a pool over D sessions, which 95% interval
is calibrated (misses the true value about 5% of the time, about 2.5% on each side) when one session carries most of
the session-level variance; and what band does each candidate give for the arena's real avg R per lot?

**Outside method (primary).** Chiang, Sasaki, Wang, "Genuinely Robust Inference for Clustered Data", arXiv 2308.10138
(arxiv.org), the **cluster score bootstrap**: a studentised bootstrap that draws b < D sessions. Baselines:
MacKinnon, Nielsen, Webb, "Fast and Reliable Jackknife and Bootstrap Methods for Cluster-Robust Inference", arXiv
2301.04527 (delete-one-cluster jackknife, CV3); Hesterberg, "What Teachers Should Know about the Bootstrap", arXiv
1411.5279 (bootstrap-t; one-sided miss rates); Owen, "Better bootstrap t confidence intervals for the mean", arXiv
2508.10083 (BCa); Tukey-McLaughlin winsorised-variance t for a trimmed mean (textbook form, NOT verified against a
primary source: checked in code, section 7). Diagnostics: MacKinnon, Nielsen, Webb, arXiv 2205.03288 / 2205.03285.

**Mechanism (falsifiable).** The usual session-clustered t is normal only when the largest session is negligible
(max n_d² / N → 0). With a giant session the t-ratio is skewed, and the clustered SE, the sign-flip bootstrap and the
ordinary bootstrap are too narrow on the side the giant session can push. A bootstrap that draws fewer sessions than
exist produces many resamples WITHOUT the giant session; the spread between resamples with and without it is what the
ordinary methods miss, so its critical values should be wider and lopsided in the right direction.

**Outside priors, written down so they can be checked (section 10):** CV3 jackknife about 7-11% (Sasaki-Wang Table
1); ordinary bootstrap-t no better than the t (Müller, arXiv 2007.07065: 17-18% in his mixture case at n = 50); BCa
under-covers (Owen); even the best published test shows 12% at n = 50 in the mixture case.

## 2. Data, source labels, windows

- **Source: Live** (journal run 1, kind `paper`, closed lots), **R after LR8 costs** (`r`; rule 32; journals never
  rewritten). Every resampled figure: **"Live, resampled sessions"**. Every made-up figure: **"made-up panel"**
  (session totals drawn from a stated formula; no trade, fill or exit is simulated; not a simulator under rule 31).
  No Shadow, Session replay or 2-year source is used. No Alpaca / MarcoFlow call. No bars.
- **Inputs (frozen; no session after 2026-12-31 is added, whatever arrives before scoring):**
  - `research/kestrel/runs/2027-01-01-KQ-setup-mix/data/study_lots.csv.gz`, sha256
    `31a34cc31330fe4ebd2d9e30dd3abac10116cd9faf27d6fd9cf1d62ed39854da` (49,368 lots counted once, 61 sessions).
  - `research/kestrel/runs/2026-12-28-KQ-shared-day-t/data/lots.csv.gz`, sha256
    `9e6fa7b6c1fd28442c2291318fc719fc03653f05522482acb849080a486f1546`, filter `dup == 0` (KQ-02's 57 sessions):
    used ONLY for the reproduction anchors in section 7.
  - The build stage writes `data/sessions.csv` (per window: `date, n, T, Q` = lots, sum r, sum r²) with its sha256.
- **Pool: ARENA** = every lot with `graveyard == 0` (Testing A-H + Setup Generator), one pool, no account leads
  (owner 2026-12-20). **Graveyard: not scored in this run** (deferred, section 11).
- **Locked block 2024-11-01..2025-02-28:** not touched; every input starts 2026-10-06.
- **Session** = ET date of the entry fill. Unit of resampling everywhere: the whole session.
- **Windows (regime boundary = the ARENA rulebook, effective session 2026-12-02):**

| Window | Sessions | Dates | Arena lots | Role |
|---|---|---|---|---|
| W-PRE | 40 | 2026-10-06..2026-12-01 | 24,865 | one rulebook era; calibrated; band printed |
| W-ALL | 61 | 2026-10-06..2026-12-31 | 32,905 | two rulebooks pooled, a labelled pool, never read as one regime; calibrated; band printed |
| W-POST | 21 | 2026-12-02..2026-12-31 | 8,040 | bands printed as **"cannot tell yet, not calibrated"**; no calibration run, no claim (section 11) |
| W-KQ02 | 57 | 2026-10-06..2026-12-24 | 31,831 | reproduction anchors only (reference method R0) |

- **Rule-change note carried on EVERY table:** "ARENA rulebook from session 12-02 (−2R per-setup stop on closed R in
  every arena account, 400 slots, SHOCK-V, 26 setups moved) is inside W-ALL; LR8 cost basis applied to the whole
  window (booked from 11-12, re-costed before); stacking / full-day windows 10-12..10-14; −2R per-setup stop on / off
  by account 10-20 / 10-23 / 10-29; burst brake 11-23 (11-25 happened with it on); HALT-SCALE 12-03; Friday Graveyard
  moves 12-07 / 12-14 / 12-21. Half days 11-27 and 12-24. Sessions 10-06..10-08 have 44 / 16 / 48 lots from one
  account." Dates after 12-02 are read from the code-branch ledger copy (312 entries), not the research-branch copy.
- No session is dropped, trimmed or re-weighted in any window (tiny sessions and half days stay in).

## 3. Estimand and notation (the same in every bar)

Sessions d = 1..D; n_d lots, T_d = sum of R; N = Σ n_d; **θ̂ = Σ T_d / N** (avg R per lot; the ONLY estimand of this
run). e_d = T_d − n_d·θ̂. Delete-one value θ̂_(d) = (ΣT − T_d) / (N − n_d). σ̂² = Σ e_d² / N² (no small-sample factor).
An interval [lo, hi] **misses too high** when lo > truth (the band sits above the truth) and **too low** when
hi < truth. Two-sided miss = too high + too low. Target 5.0% two-sided, 2.5% each side.
Quantiles: `numpy.quantile` default (linear). t quantiles: `scipy.stats.t.ppf` (2.0003 at 60 df, 2.0227 at 39,
2.0860 at 20, 2.0032 at 56).

## 4. The configurations: 6 interval methods (ONE primary) + 3 reference lines

Every choice below is fixed; none may be tuned after a score is seen.

**C1 (PRIMARY) — cluster score bootstrap, data-chosen b** (Chiang-Sasaki-Wang).
- For a given b, for j = 1..M: draw b sessions with replacement (uniform; counts w_d).
  θ_j = (D/b)·Σ w_d T_d / N (full-sample N). S_dj = T_d − n_d·θ_j. σ_j² = (D/b)²·Σ w_d S_dj² / N².
  t_j = (θ_j − θ̂) / σ_j. A draw with σ_j = 0 is invalid (dropped and counted).
- Band: [θ̂ − ĉ(0.975)·σ̂, θ̂ − ĉ(0.025)·σ̂], ĉ(p) = the paper's critical value inf{t : share of valid t_j ≤ t is
  ≥ p} = `numpy.quantile(t, p, method="inverted_cdf")` (C1 and C2 only; this overrides section 3's default).
- Draw call (so a second build with the same seed gets the same draws):
  `w = rng.multinomial(b, numpy.full(D, 1.0 / D), size=M)`, one call per grid point.
- b grid: b_ℓ = min(⌈0.9^ℓ · D^0.99⌉, D − 1) for ℓ = 0, 1, 2, ... while b_ℓ ≥ ⌈D/4⌉, duplicates removed (Python
  `math.ceil` on the float). By that rule: D = 61 → 59, 53, 48, 43, 39, 35, 32, 29, 26, 23, 21, 19, 17 (13 values);
  D = 40 → 39, 35, 32, 29, 26, 23, 21, 19, 17, 15, 14, 13, 11, 10 (14); D = 21 → 20, 19, 17, 15, 14, 13, 11, 10, 9,
  8, 7, 6 (12); D = 57 (anchors, R0 only: no grid needed). **The listed values govern** (checked in review with
  Python floats; 0.9^7 · 61^0.99 = 28.001, so a different float routine could give 28 instead of 29). Two
  adaptations of the authors' Algorithm 1, both this prereg's and fixed here: ratio 0.9 instead of 0.99 (0.99
  repeats integers at our D), and the grid stops at ⌈D/4⌉ (the authors give no lower stop).
- Choice of b (authors' Algorithm 1): independent draws for every grid point; for consecutive grid points
  (b_ℓ, b_ℓ+1) compute the two-sample sup distance between the empirical CDFs of their t_j; choose the b_ℓ (the LARGER
  of the pair) with the smallest distance; ties → largest b. The smallest grid point can never be chosen.
- M = 999 per grid point inside calibration worlds. Real-data bands: see "Which M the real-data band uses" in
  section 5 (the b choice is noisier at M = 999, so the band read on real data must be the procedure that was
  calibrated, or one shown to calibrate the same).
- **Known property (review):** this is the authors' literal form (checked against their section 4.1). Because N is
  the full-sample lot count while the numerator is resampled, θ_j − θ̂ = (D/b)·Σ w_d e_d / N + θ̂·((D/b)·Σ w_d n_d / N
  − 1): the second term is session-SIZE noise times the LEVEL of θ̂, so the band is not unchanged when a constant is
  added to every lot's R. It vanishes in truth-0 worlds (cells 3-6), is small in cells 7-8 (truth about −0.04)
  and is present at the real level (cells 1, 2, 13). The form is kept (it is the outside method); a no-bar companion print C1e (section 6 item 7) shows its size.
- The b rule is part of the method: it is re-run inside every world. The 13-14 grid values are not separate
  configurations; the chosen b is reported (distribution over worlds; value on the real data).

**C2 — cluster score bootstrap, fixed b = ⌈D/2⌉** (31 at D = 61, 20 at D = 40, 11 at D = 21). Same formulas, own draws.
Sensitivity to the b rule.

**C3 — delete-one-session jackknife (CV3), t(D − 1).** V3 = ((D − 1)/D)·Σ (θ̂_(d) − θ̂)². Band θ̂ ± t(0.975, D − 1)·√V3.
Also printed (no bar): CV3J (centred at the mean of θ̂_(d)) and √V3 / σ̂.

**C4 — ordinary session bootstrap-t, b = D.** Draw D sessions with replacement
(`rng.multinomial(D, numpy.full(D, 1.0 / D), size=M)`); θ* = ΣT* / Σn* (the resample's own
lot count); Ŝ* = sqrt(Σ (T*_d − n*_d θ*)²) / Σn*; t* = (θ* − θ̂)/Ŝ*; band [θ̂ − q(0.975)·σ̂, θ̂ − q(0.025)·σ̂].
M as in C1. Draws with Ŝ* = 0 invalid.

**C5 — BCa.** Uses C4's draws of θ*. z0 = Φ⁻¹(p0), p0 = (#{θ* < θ̂} + 0.5·#{θ* = θ̂}) / M, clipped to
[1/(M + 1), M/(M + 1)]. a = Σ u_d³ / (6·(Σ u_d²)^1.5), u_d = mean(θ̂_(·)) − θ̂_(d). Levels
α̃ = Φ(z0 + (z0 + z_α)/(1 − a·(z0 + z_α))) for α = 0.025, 0.975; band = those quantiles of θ* (section 3 default
quantile). Edge rules: each α̃ is clipped to [1/(M + 1), M/(M + 1)]; if 1 − a·(z0 + z_α) ≤ 0 for a level, that
level is set to the clip end on its own side (1/(M + 1) for α = 0.025, M/(M + 1) for α = 0.975) and the world is
counted in an "edge" column; if Σ u_d² = 0 then a = 0.

**C6 — trimmed / winsorised session scores (Tukey-McLaughlin), 5% each tail.** INTERVAL DEVICE ONLY: never a
smoothing of a book, never a ranking weight (CLAIM edge; rule 26). ψ_d = D·e_d / N. g = ⌈0.05·D⌉ (4 at D = 61, 2 at
40, 2 at 21). Centre θ̂_tr = θ̂ + mean of ψ with the g lowest and g highest dropped. s_w = sample sd (divisor D − 1)
of ψ with the g lowest set to the (g + 1)-th lowest and the g highest set to the (g + 1)-th highest.
SE = s_w / ((1 − 2g/D)·√D). Band θ̂_tr ± t(0.975, D − 2g − 1)·SE. It is scored against the TRUE PER-LOT mean of each
world (the run's only estimand); its centre shift θ̂_tr − θ̂ is printed.

**Reference lines (printed beside the methods; they cannot earn a grade and are never "the band"):**
- **R0** — the usual session-clustered t (KQ-02's CR1): SE = sqrt(D/(D − 1)·Σ e_d²)/N, band θ̂ ± t(0.975, D − 1)·SE.
  The known-failing baseline every method is compared with.
- **R1** — the day-weighted average (mean of T_d / n_d) with its plain Day t band. A DIFFERENT figure (one vote per
  session), calibrated in KQ-02 (4.30 / 4.85%); printed so the reader sees both. Not re-calibrated here.
- **R2** — the oracle length per calibration cell: the 97.5% minus the 2.5% quantile of (θ̂_world − truth_world) over
  the cell's worlds: the length a fixed-width band would need for 95%. Each method's median length is shown as a
  multiple of it.

**Count.** Interval configurations: **6** (C1-C6), ONE primary (C1). Each is scored on the 9 calibration cells of
section 5 (6 × 9 = **54** registered rates, each reported as two-sided / too high / too low) and read once on 3
windows (6 × 3 = **18** registered bands). Counted as method × window × world: **72**. Registered companion reads
(counted, no grade): C1 at M = 9,999 on cells 1 and 2 (2 rates, the M check of section 5); C1e on 3 windows (3
bands). Total registered reads of an interval method: **77**. Reference reads (not configurations): R0 on 9 cells
+ 2 anchor cells + 1 harness cell + 3 bands; R1 3 bands; R2 9 lengths. Anything else is "post hoc, not
pre-registered", is counted, and moves no bar.

## 5. Calibration worlds (the test bed: 9 cells, fixed)

K = **10,000** worlds per cell. In every world each method runs exactly as in section 4 (including C1's b choice).
Expected noise of a rate near 5%: ±0.22 point (1 SE); near 10%: ±0.30.

| Cell | World | Window / D | How a world is made | Truth | Label |
|---|---|---|---|---|---|
| 1 | RS — whole-session redraw | W-ALL, 61 | draw D sessions (n_d, T_d) with replacement from the window | the window's real θ̂ | Live, resampled sessions |
| 2 | RS | W-PRE, 40 | same | W-PRE's real θ̂ | Live, resampled sessions |
| 3 | SF — whole-session sign flip | W-ALL, 61 | every session kept once; T_d × (±1), independent fair signs; n_d unchanged | 0 | Live, resampled sessions |
| 4 | SF | W-PRE, 40 | same | 0 | Live, resampled sessions |
| 5 | SYN-0 — no giant session | 61 | 61 regular sessions | 0 | made-up panel |
| 6 | SYN-D0 — giant session, no loss attached | 61 | 60 regular + exactly 1 giant, giant mean 0 | 0 | made-up panel |
| 7 | SYN-DL1 — exactly one giant losing session | 61 | 60 regular + exactly 1 giant, giant mean −0.53 | 2,278 × (−0.53) ÷ the panel's N (varies by panel) | made-up panel |
| 8 | SYN-DLm — giant losing sessions at rate 1 in 61, NO warning (**reference only, no bar**: see below) | 61 | each of 61 sessions is giant with probability 1/61 (mean −0.53), else regular | p·G·μ_G / (p·G + (1 − p)·n̄), p = 1/61, G = 2,278, μ_G = −0.53, n̄ = 510.45 → −0.03669 | made-up panel |
| 13 | SYN-PL — power-law session sizes, loss grows with size (the outside method's own setting; **the made-up hard cell**) | 61 | every session: size from the capped Pareto below; mean μ(n) falls from 0 at 1,000 lots to −0.53 at 2,278 lots | E[n·μ(n)] / E[n] = −54.50855 / 587.33015 → **−0.09281** (exact sum over sizes 300..6,834) | made-up panel |

(The cell numbers are also the seed indices; 9-12 are taken by the anchors, the harness and the algebra panel, so
the ninth calibration cell is number 13.)

**Made-up session recipe (cells 5-8).** Regular size: drawn with replacement from the 60 real W-ALL arena session lot
counts other than 11-25 (`DATA.md` section 2; counts only; mean 510.45). Giant size: 2,278. Session total
T_d = n_d·(μ_d + s_d) + sqrt(n_d)·z_d, with s_d ~ Normal(0, 0.15²) (session shock), z_d ~ Normal(0, 1) (lot noise,
lot sd 1.0R), μ_d = 0 for regular sessions and as stated for the giant. Where the two numbers come from (published
figures only): 0.15 ≈ the spread of session means implied by KQ-02's Day t (0.121 × √57 ÷ 6.18 = 0.148); −0.53 =
11-25's −1,202.4R ÷ 2,278 lots. Both are fixed here and not re-fitted.

**Cell 13 recipe (SYN-PL; added in review, fixed here).** Size n_d = min(⌈300 · U^(−1/2)⌉, 6,834), U uniform on
(0, 1] (`U = 1.0 - rng.random(D)`): a Pareto with exponent 2 and minimum 300 (the edge of the authors' range
1.1-2.0, where the usual t just stops being safe), capped at 3 × 2,278. From counts only: median 424 (real W-ALL 469), mean 587 (real 539), 9.0% of
sessions ≥ 1,000 lots (real 4 of 61), 1.74% ≥ 2,278 (about 1 in 58; real 1 in 61), 34.4% of panels hold no session
≥ 2,278. Session mean μ(n) = −0.53 · clip((n − 1,000) / 1,278, 0, 1). T_d = n_d·(μ(n_d) + s_d) + sqrt(n_d)·z_d with
the same s_d, z_d as above. The ramp is a made-up shape: no MCF session total other than 11-25's published one was
looked at to choose it. Its point: big-but-not-giant sessions carry a partial warning, which is the only thing a
method can learn from; whether that is enough at 61 sessions is NOT known (no method was run on it).

**Why cell 8 carries no bar (review; arithmetic from the recipe alone, no method run).** In the 36.5% of cell 8
panels with no giant session the data are exactly a SYN-0 panel, yet the truth is −0.0367. The sd of the per-lot
average in such a panel is 0.0223 (from the 60 regular sizes: mean 510.45, mean square 329,064). A band of
half-width c × that sd misses in those panels with probability Φ-area 37.6% (c = 1.96), 28.9% (c = 2.2), 19.6%
(c = 2.5). So ANY method that is near 5% in SYN-0 (cell 5) reads ≥ about 13.7% in cell 8, and reaching 8.0% needs
c ≥ about 2.45, i.e. a band a quarter wider than needed everywhere else (about 1.4% in SYN-0). No method on the
list widens a quiet, homogeneous record by a quarter. As a hard cell it would have fixed the grade at FAIL before
any data were read (and P1's 10.0% needs c ≥ about 2.25). It stays as a printed reference with its k-split: it
shows what "a pile-up day arrives with no warning" costs, which no error bar can insure against.

**Why these worlds.** RS keeps the real link between session size and outcome and the real skew; the giant session
appears 0, 1, 2+ times (36.5% / 37.1% / 26.4% of worlds at D = 61). SF is symmetric by construction and flatters
symmetric intervals (Müller): kept for comparability with KQ-02 and as a no-harm check only. SYN-D0 / SYN-DL1 /
SYN-DLm / SYN-PL are the carried-in requirement from KQ-19 (a made-up panel with a session the size of 11-25):
a method that only works on well-behaved panels cannot pass, because SYN-PL is a hard cell.
Block worlds (sessions kept in runs) are NOT run: serial / regime structure is KQ-21 (section 11).

**Registered split of the RS cells (a report, not new worlds).** Each RS world is tagged k = number of copies of the
window's largest session (11-25 in both windows): k = 0, k = 1, k ≥ 2. Every method's rates are printed for each tag.
(KQ-02's 29% / 0.6% split was post hoc; here it is registered.) SYN-DLm gets the same split by its number of giant
sessions, and SYN-PL by its number of sessions with ≥ 2,278 lots.

**Seeds (one generator PER WORLD, so the result does not depend on core count or world order).**
`numpy.random.default_rng(numpy.random.SeedSequence([2027010122, cell, stream, k]))`, cell = 1..8 and 13 (section
5), 9-10 (anchors), 11 (harness); k = world index 0..K − 1; stream 0 = making world k, stream 1 = the methods'
inner draws in world k (used in the order C1 grid points high to low, C2, C4 / C5). Every method and R0 sees the
same worlds ("same worlds" in the bars means this). Real-data bands: `SeedSequence([2027010122, 100 + w, c])`,
w = 1 W-ALL, 2 W-PRE, 3 W-POST; c = configuration number (C1e uses c = 7); draws in the same order with the draw
calls of section 4. Independent rebuild (section 7): base 2027010123, same layout, K = 4,000.

**Which M the real-data band uses (review; decided by a registered check, not by taste).** The calibrated procedure
is "M = 999 per grid point". With 999 draws the sup distance between two grid points has noise of about 0.06, so
the chosen b is partly luck; at M = 9,999 it is steadier, which makes it a slightly DIFFERENT procedure.
- M check (2 counted reads): C1 re-run at M = 9,999 on worlds k = 0..1,999 of cells 1 and 2 (inner seeds
  `[2027010122, cell, 2, k]`), compared with C1 at M = 999 on the same 2,000 worlds.
- If the two-sided rates differ by ≤ 1.5 points in BOTH cells: the real-data C1, C2, C4, C5 bands are read at
  M = 9,999 (less Monte-Carlo noise in the ends).
- Otherwise: the real-data bands are read at M = 999 with the registered seed (the procedure exactly as
  calibrated), and the M = 9,999 bands are printed beside them as "not the calibrated procedure".
- Either way the stability print (no bar) is shown: the real-data C1 and C2 bands re-run 20 times at M = 999 (seeds
  `[2027010122, 200 + w, c, rep]`), min / max of each end and of the chosen b. The M check is run with the
  calibration cells, before `results/verdict.json`; it cannot change a grade.

**Compute.** About 1.5 minutes per cell on one core at K = 10,000 (benchmark on made-up numbers); 9 cells + 2
anchor cells + harness under 25 minutes on one core; the M check adds about 6 (2 cells × 2,000 worlds × 10 times
the draws); under 45 including the rebuild; 4 cores available. No reduction of K, M or the grid is allowed; if the budget
is exceeded the run waits, it does not shrink.

## 6. What is printed

1. **Calibration table** (one row per method and reference R0, one block per cell): two-sided miss, too high, too
   low, median band length, median length ÷ R2, share of invalid draws; for C1 the distribution of the chosen b.
2. **Split table** for cells 1, 2, 8, 13: the same rates for k = 0 / 1 / ≥ 2, with the share of worlds in each.
3. **Band table** (real data; W-ALL, W-PRE, W-POST marked "cannot tell yet, not calibrated"): θ̂, lots, sessions,
   each method's lower and upper end and length, R0's band, R1's figure and band, C6's centre shift, C1's chosen b.
4. **Diagnostic line on every table:** D, N, L_max = max n_d / N (flag when ≥ 5/D), max n_d² / N,
   V_s = (1/(D·L̄²))·Σ(L_d − L̄)², the top session's share of Σ e_d², √V3 / σ̂.
5. **Rule 38 line for the arena pool per window** (Live, R after LR8): lots, active days, avg R, avg R w/o best day,
   best-day share ("n/a" when total R ≤ 0), day-clustered t, avg R w/o top 2 days (`mcf/analytics/robust.py` copy).
6. Source label and the rule-change note of section 2 on every table. "Educational only — not financial advice"
   first line of every report file.
7. **C1e (companion print, no bar, never "the band", not calibrated):** C1 run on the session scores instead of the
   totals (T_d replaced by e_d = T_d − n_d·θ̂, giving θ_j = θ̂ + (D/b)·Σ w_d e_d / N and S_dj = e_d − n_d·(θ_j − θ̂)),
   same grid, b rule and M as the real-data C1 band. Printed beside C1 for the 3 windows with the ratio of lengths:
   it shows how much of C1's width comes from the level-times-size-noise term of section 4.
8. **With ANY grade, next to every calibration rate of cells 1, 2, 13:** the k = 0 and k ≥ 1 rates. The real record
   holds 11-25 (a k = 1 record); W-POST holds no such session (a k = 0 record). A rate that is 5% only as a mix of
   "almost never misses when the pile-up day is in the record" and "misses often when it is not" is written in
   those words.

**Which band is "the" arena band in the write-up (decided now):** on PASS, C1's. On any other verdict, all 6 are
shown and the headline is the ENVELOPE (lowest lower end, highest upper end) of C1, C3 and C4, labelled "a floor,
not a calibrated band". C5 and C6 never enter the headline (C5 is predicted too narrow; C6 has a shifted centre).

## 7. Checks that must pass before any bar is read (else INFRA)

| # | Check | Pass when |
|---|---|---|
| T1 | Panel | W-ALL 32,905 lots / 61 sessions; W-PRE 24,865 / 40; W-POST 8,040 / 21; 11-25 = 2,278 lots, −1,202.4R (±0.05); W-KQ02 31,831 / 57, θ̂ −0.141 (±0.0005), W-PRE θ̂ −0.173 (±0.0005) |
| T2 | R0 reproduces KQ-02's session-clustered lot t | W-KQ02 −4.18, W-PRE −4.33 (±0.01) |
| T3 | R0 reproduces KQ-02's false alarms on W-KQ02 (cells 9 RS, 10 SF; K = 10,000) | RS two-sided 13.2% ± 1.5 points with too high > too low (the band sits above the truth more often than below); SF 3.6% ± 1.5 points |
| T4 | Harness: R0 on SYN-EQ (cell 11: 61 sessions of exactly 500 lots, regular recipe, truth 0), where R0 is the ordinary t-test exactly | two-sided 4.3-5.7% (about ± 3 SE at K = 10,000), each side 1.9-3.1% |
| T5 | Algebra: on ONE made-up lot-level panel (SYN-D0 recipe with lots drawn one by one, seed `[2027010122, 12, 0]`) the closed forms of R0, C3 (CV3) and C1's θ_j, σ_j for one fixed draw equal a generic matrix OLS-on-a-constant routine (cluster sandwich; refit leaving each session out; the paper's matrix form) | relative difference ≤ 1e-9 |
| T6 | C6 formula against an open implementation (`scipy.stats.mstats.trimmed_mean`, `trimmed_stde`) on a fixed made-up vector | ≤ 1e-9. If it fails or cannot be run: C6 is reported "formula unverified" and is void for every bar; NOT an INFRA for the run |
| T7 | Invalid draws | ≤ 1% in every cell and method |
| T8 | Independent rebuild (second analyst or skeptic, own code, own seeds, K = 4,000) of C1, C3 and R0 on cells 1, 2, 13 (the hard cells) | every two-sided rate within 1.5 points of the first build (own seeds). Real-data C1 and C3 ends: re-computed with the FIRST build's registered seeds and the draw calls of section 4, equal to 1e-6, same chosen b (a different-seed comparison of C1's ends would mix in the b rule's Monte-Carlo noise and could read INFRA by luck; that noise is what the stability print shows) |

Order of work: T1-T7 → the 9 calibration cells and the M check → verdict written to `results/verdict.json` → the band script (a
separate script that is not run before the verdict file exists) → T8 → skeptic. The skeptic's numbers win where they
differ; an unexplained disagreement beyond T8's tolerance is INFRA.

## 8. Attainability, stated before scoring

From figures KQ-02 already published (post hoc there): in redrawn worlds that miss 11-25 the old bar false-alarms
about 29%, in worlds that hold it about 0.6%; 36.5% of worlds miss it, so about 11 points of the 13.2% come from
worlds where the data at hand hold no giant session at all. A method can only reach 8% in the RS cells if it cuts
the miss in k = 0 worlds to about 20% or less (0.365 × 20% + 0.635 × 0.6% ≈ 7.7%), using nothing but the next-largest
sessions as a warning. The sources promise this only as D grows. **Prior stated now: PASS is unlikely (roughly 1 in
6); PROMISING or FAIL with a labelled floor is the expected product.** (Review: the 1-in-6 prior was written when
cell 8 was a hard cell; the arithmetic in section 5 shows PASS and P1 were then out of reach for every method
whatever the data said. With cell 13 in its place the bars can be met or missed by what the methods do; the prior
is left as written and is not re-estimated.) A grade below PASS therefore does NOT mean
"the per-lot average is useless": it means its error bar cannot be certified at this record length. The informative
outputs whatever the grade: the k-split, each method's gap to R0, the envelope band, and the diagnostic line.

## 9. Bars (numeric; estimator = the per-lot average θ̂ of section 3 in every bar; arena pool; rates compared unrounded, boundaries inclusive)

"Hard cells" = cell 1 (RS, W-ALL), cell 2 (RS, W-PRE), cell 13 (SYN-PL). "No-harm cells" = cells 3, 4, 5, 6, 7.
Cell 8 (SYN-DLm) is a reference cell: printed for every method, in no bar (section 5 says why).

**INFRA** — any of T1-T5, T7, T8 fails and cannot be repaired without changing a registered choice. No verdict on the
methods is read.

**PASS** — ALL of, for configuration **C1** only:
1. in each hard cell, two-sided miss within **3.0-8.0%**;
2. in each hard cell, too-high miss ≤ **5.5%** and too-low miss ≤ **5.5%**;
3. in each no-harm cell, two-sided miss ≤ **8.0%** (no lower bound there: SF and SYN-DL1 are known to read
   conservative);
4. T1-T8 pass.

**PROMISING** — not PASS, T1-T8 pass, and either:
- **P1 (C1 improves but does not reach the bar):** C1's two-sided miss ≤ **10.0%** in each hard cell, AND at least
  **3.0 points below R0's** in each of cells 1 and 2 (same worlds), AND each side ≤ **8.0%** in each hard cell, AND
  ≤ 8.0% two-sided in each no-harm cell; or
- **P2 (a non-primary method meets the full bar):** one of C2, C3, C4, C5, C6 meets PASS conditions 1-3. It is named
  as a candidate for a confirmatory run on new sessions; it is never graded PASS here (5 non-primary methods looked
  at; section 10). C6 can use P2 only if T6 passed.

**FAIL (tool)** — neither PASS nor PROMISING nor INFRA. Product: "no interval on the per-lot average is certified at
61 sessions"; the envelope band labelled a floor; no proposal.

No other reading lifts a grade. In particular: a method calibrated only on k ≥ 1 worlds, only on one window, only on
the made-up cells, or only two-sided with one side above its limit, is reported by name as a descriptive outcome
("holds when the record contains a pile-up day", etc.) and stays at the grade the bars give. Nor does a PASS
hide a split: a PASS is worded "calibrated on average over records with and without a pile-up day", with C1's
k = 0 and k ≥ 1 rates of cells 1, 2 and 13 and its cell 8 rate in the same sentence (section 6 item 8).
Nothing is re-windowed,
re-seeded or re-run at another K to cross a line. W-POST carries no bar.

**Proposals.** Only on PASS: one entry in `PROPOSALS.md` (print C1's band, with its k = 0 miss rate and the
diagnostic line, beside avg R per lot in research tables;
any change to leaderboard / brief / rule 38 columns is an ask-first item for the owner, who has said the leaderboard
already has many columns). On PROMISING or FAIL: `PROPOSALS.md` reads "No proposals".

## 10. Multiple testing, and what would falsify

- One primary method and ONE joint bar (an AND over 3 hard and 5 no-harm cells; cell 8 in none): no choice among
  methods or cells can produce a PASS. The 5 non-primary methods can reach PROMISING only. With 5 methods × 3 hard
  cells the chance
  that a truly 9%-miss method lands ≤ 8.0% in all three by simulation noise is under 1 in 10,000 (1 SE ≈ 0.29 point).
- The 3.0-8.0% band is KQ-02's, unchanged; at K = 10,000 a truly 5% method leaves it with negligible probability.
- Reported, whatever the grade, every method's three rates in all 9 cells (failures first), and the total number of
  figures computed outside this list.

**Falsifiers of the mechanism (each reported as met / not met):**
- F1: C1's two-sided miss is NOT at least 1.0 point below C4's (b = D) in cells 1 and 2 → "drawing fewer sessions"
  buys nothing here.
- F2: C1's miss in k = 0 worlds is NOT at least 5.0 points below R0's in cells 1 and 2 → the blind spot (a record
  with no pile-up day) is not addressed by this method.
- F3: C1 exceeds 8.0% in SYN-0 or SYN-D0 → the method harms the easy case.
- F4: R0 reads 3.0-8.0% in cell 13 (SYN-PL) → the made-up hard cell does not reproduce the problem; it is then
  reported as "not a hard test" (it still counts in the bars as written, and a PASS is then worded as resting on
  the two RS cells, which share the same Live sessions).
- F5 (check of the review's arithmetic): R0 reads below 11.0% in cell 8, or any of C1-C6 reads ≤ 8.0% there while
  reading ≥ 3.0% in cell 5 → the "no method can pass cell 8" arithmetic of section 5 was wrong; reported as such
  (no grade changes: the cells' roles were fixed before scoring).
**Priors to be checked (no grade):** C3 7-11% in the RS cells; C4 within 2 points of R0; C5 above R0; C6 too low /
too high rates unequal with a centre shift of the giant session's sign.

## 11. Deferred (not in this run)

1. A calibrated band for the ARENA-era record alone: 21 sessions now; no calibration claim before 30+ ARENA-era
   sessions (2027-01-14 at the earliest). W-POST bands print as "cannot tell yet, not calibrated".
2. Whether a record spanning 12-02 needs a stratified read, block / serial worlds and regime-aware resampling: KQ-21.
   Here 12-02 is a labelled split only.
3. Any change to leaderboard / brief / rule 38 columns: `PROPOSALS.md` only, only on PASS, ask-first.
4. The Graveyard pool; sides (long / short); families; single setups; setup-level bands. Not scored. No setup named.
5. Müller's robust t (needs the author's tables, not portable this run); WCR-S (a sign-flip variant KQ-02 saw fail);
   other winsorising levels; other b rules; lot-level clipping.
6. Regression slopes with a heavy session: KQ-23.

## 12. Prereg gaps of earlier runs, and how each is closed here

| Earlier gap | Closed by |
|---|---|
| KQ-02: estimator not named in the FAIL line / bar 1 (graded FAIL on it) | one estimand only (section 3); every bar names it, the configuration and the cells |
| KQ-02: window not named in two bars | each bar lists its cells; each cell has one window |
| KQ-02: "mean over pooled classes" undefined | no pooled classes; one pool |
| KQ-02: no PROMISING case for a near miss | P1 / P2 numeric; "no other reading lifts a grade" |
| KQ-02: one-sided rates hidden (two-way t 5.7% / 0.2%) | each side has its own limit in PASS and P1 |
| KQ-02: made-up panels had no giant session; the 29% / 0.6% split was post hoc | cells 6-8; the k-split is registered |
| KQ-02: formulas from memory | 7 sources opened in full; T5 checks the algebra; C6 (memory-only) has T6 and is void if unverified |
| KQ-10: main test almost unpassable, found only in review | section 8 states attainability and the prior before scoring |
| KQ-10: a null could be graded PROMISING | P1 needs a 3-point paired gain over R0 AND ≤ 10% AND side limits AND no-harm |
| KQ-16: pass bar met by structure, not data | every bar is a measured rate in worlds with a known truth |
| KQ-16: analyst freedom (ties, quantiles, breakpoints) | quantile rule, tie rule, grid, g, M, K, seeds, draw order fixed |
| KQ-16: the only real check was optional | T1-T5, T7, T8 are mandatory; failure = INFRA |
| KQ-16: registered placebo read INFRA on a mis-specified check | T4 uses a world where R0 is exact by construction; T3's tolerance is stated against published values |
| KQ-16: a single-account cut could lead | arena as one pool; no account figure appears |

## 13. Limits known now

- A resampled world cannot contain a kind of session the 61 never held: every band here is a floor, not a ceiling.
- W-PRE is 40 of W-ALL's 61 sessions and holds 11-25: the two RS cells are not independent evidence (the bar is an
  AND, so this cannot help a method pass).
- W-ALL pools two rulebooks; nothing like 11-25 has occurred under ARENA (largest session since: 607 lots). Whether
  pile-up days still belong to the process is not answered here (KQ-21).
- Calibration uses M = 999 inner draws; the real bands use M = 9,999 only if the M check of section 5 agrees;
  the stability print shows the difference.
- Four of the nine cells have a true average of 0 and two about −0.04; C1's level-dependent term (section 4) is
  exercised at a realistic level only in cells 1, 2 and 13 (truths about −0.14, −0.17, −0.09). C1 is not certified for a book whose average is far from that
  range.
- Cell 13's size law and loss ramp are made up. Passing it says the method copes with a graded size-loss link at 61
  sessions; cell 8 shows the no-warning case that nothing copes with.
- All methods change the ERROR BAR only. Avg R, total R and the concentration columns stay the primary read.
- Amendments: only BEFORE scoring, in a dated "Amendment" section that tightens or clarifies; the registered text is
  never edited. After scoring, every new choice is "post hoc" and moves no bar; deviations are listed in NOTES.md.

## 14. Review changes (before scoring)

Pre-registration review, 2027-01-02, before the first commit of this file and before any score (details and the
attack list: `PREREG_REVIEW.md`). The text above already carries these changes; this list says what moved. The
review ran no method on any world and read no R value; it re-opened the primary source and did arithmetic on the
made-up recipes and on session counts. Configurations scored so far: still 0.

| # | Gap found | Change made | Where |
|---|---|---|---|
| R1 | **A hard cell nobody could pass.** In cell 8 (giant losing day at rate 1 in 61, no warning) 36.5% of panels are an ordinary quiet record with a truth of −0.037. Arithmetic: any method near 5% on quiet records reads about 13.7% there; 8.0% needs a band a quarter wider than needed everywhere else. PASS and P1 were decided (FAIL) before scoring, whatever the Live data said | Cell 8 becomes a printed reference with no bar; the floor arithmetic is written down; F5 checks that arithmetic | 5, 9, 10 |
| R2 | With cell 8 out, no made-up panel with a pile-up day was left in the hard set (cells 6-7 always hold the giant, where every method reads conservative) | New hard cell 13, SYN-PL: Pareto(2) session sizes capped at 6,834, loss growing with size to −0.53 at 2,278 lots; truth −0.09281 computed exactly. This is the outside method's own simulation setting (power-law cluster sizes). Cells 8 → 9; rates 48 → 54 | 5, 4 count |
| R3 | **Calibrated procedure ≠ printed procedure.** Worlds used M = 999, real bands M = 9,999; the b rule is visibly noisier at 999, so the two can choose different b | Registered M check (C1 at M = 9,999 on 2,000 worlds of cells 1 and 2, 2 counted reads) decides which M the real bands use; the other is printed beside it, labelled | 4, 5 |
| R4 | One random stream per cell: results depended on world order and core count; "same worlds" for the paired P1 / F1 / F2 comparisons was not guaranteed | One generator per world and stream; exact draw calls written | 4, 5 |
| R5 | T8 compared real-data C1 ends across DIFFERENT seeds within 0.003R: Monte-Carlo noise of the b rule could read INFRA by luck | Real-data ends re-computed by the second build with the first build's seeds, equal to 1e-6; rates still with own seeds | 7 |
| R6 | C1 critical value used numpy's interpolated quantile; the paper defines inf{t : CDF ≥ p} | C1 / C2 use `method="inverted_cdf"` | 4 |
| R7 | Grid rule on floats "governs": 0.9^7 · 61^0.99 = 28.001 (28 or 29 by rounding luck); the lower stop ⌈D/4⌉ was not named as this prereg's own choice | Listed grid values govern; both adaptations of Algorithm 1 named | 4 |
| R8 | **Faithfulness check of the primary.** Formulas re-read against arXiv 2308.10138 sections 2, 4.1, 4.2: they match (full-sample inverse factor, scores around the resample's own estimate, no small-sample factor in σ̂, b rule). Consequence not stated before: the band depends on the LEVEL of the average (size noise × θ̂), and 6 of the 8 original cells had a truth of 0 or near 0 | Property stated; companion print C1e (score form, 3 windows, no bar, counted); limit added; cell 13 has a non-zero truth | 4, 6, 13 |
| R9 | BCa undefined when 1 − a·(z0 + z_α) ≤ 0 | Edge rules and an "edge" count | 4 (C5) |
| R10 | T3 "mostly too high" not a number; T4's band (3.9-6.1%) was ± 5 SE for a check that is exact by construction | T3: too high > too low; T4: 4.3-5.7%, sides 1.9-3.1% | 7 |
| R11 | **A pass that is a mix of two states.** KQ-02: 29% misses without 11-25 in the record, 0.6% with it. An average of 5-8% could be the same mix, and the real record is in the "with" state, W-POST in the "without" state | No new bar (the unconditional rate is what a 95% interval promises), but the k = 0 / k ≥ 1 rates must sit next to every rate of cells 1, 2, 13, in the PASS sentence and in any proposal | 6, 9 |
| R12 | PROMISING did not say the checks must pass; T8's rebuild covered cell 8, which is no longer a hard cell | "T1-T8 pass" added to PROMISING; T8 rebuilds cells 1, 2, 13 | 9, 7 |

Counts after review: 6 interval configurations (unchanged), ONE primary (unchanged); 54 registered rates + 18
bands = 72, plus 5 counted companion reads (M check 2, C1e 3) = 77. Bars unchanged in their numbers (3.0-8.0%,
5.5% a side, 8.0% no-harm, P1 10.0% / 3.0 points / 8.0% a side); what changed is which made-up cell is hard.

Checked and left as written: locked block (inputs start 2026-10-06); source labels; no look-ahead (nothing is
fitted; worlds resample whole sessions; the centre of each band was already published and no bar depends on it);
regime handling as a labelled split with W-POST uncalibrated (KQ-21 owns the stratified read); one primary with a
joint AND bar and PROMISING-only for the other five; compute (under 45 minutes); rule 26 (an error bar only; the
winsorised arm is an interval device and is kept out of the headline); the attainability statement for the RS
cells; R1 (day-weighted) as a different figure, never "the band".

Educational only — not financial advice.
