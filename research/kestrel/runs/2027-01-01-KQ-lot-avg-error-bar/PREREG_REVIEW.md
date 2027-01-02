Educational only — not financial advice

# KQ-20 Error bar for avg R per lot — pre-registration review (design skeptic)

Run 2027-01-01-22 KQ, area KQ-20. Written 2027-01-02 before the first commit of PREREG.md and before any score.
Read: PREREG.md, SOURCES.md, DATA.md, CLAIM.md; KQ-02's SKEPTIC_2.md; KQ-16's PREREG_REVIEW.md. Re-opened the
primary source (arXiv 2308.10138, sections 2, 4.1, 4.2, 5) to check C1's formulas. Did arithmetic only: the b grids,
session-count moments from DATA.md section 2, normal-curve areas for the cell 8 floor, and the exact truth of the
new cell 13. **No method was run on any world, no R value was read, 0 configurations scored.** Fixes are already in
PREREG.md (section 14 lists them). Nothing outside this run folder was changed.

## In plain words

1. The biggest problem: one of the three "hard" test worlds could not be passed by anything. In that made-up world a
   giant losing day turns up about once in 61 sessions with no warning. In the 36.5% of panels where it has not
   turned up yet, the record looks perfectly quiet while the true average is −0.037R. Any error bar that is right
   on quiet records misses there about 38% of the time, so about 13.7% overall (target 5%, pass line 8%). The grade
   would have been FAIL before a single Live number was read.
2. Fixed by making that world a printed reference (it shows what no error bar can insure against) and adding a
   made-up hard world the method can win or lose on: session sizes follow a power law and the loss grows with size,
   so big-but-not-giant days carry a partial warning. Whether 61 sessions are enough there is not known.
3. The bar printed on the real record was not quite the procedure being calibrated (10 times more inner draws, and
   the method's own tuning step is noisier at the smaller number). A registered check now decides which one is read.
4. The primary method's formulas match the paper. One property was not stated: its width depends on the level of
   the average, and six of the eight original test worlds had a true average of zero or near zero. Now stated, with a companion print.
5. Smaller holes closed: random streams per world, a rebuild tolerance that could fail by luck, a grid value that
   depended on float rounding, an undefined BCa case, two vague check tolerances.

## Issues and resolutions

| # | Issue | Severity | Resolution (PREREG section 14 id) |
|---|---|---|---|
| 1 | **Placebo that cannot be passed.** Cell 8 (SYN-DLm) as a hard cell. k = 0 panels (36.5%) are exactly SYN-0 data with truth −0.03669; sd of the per-lot average there 0.0223 (60 regular sizes: mean 510.45, mean square 329,064; session shock 0.15, lot sd 1). Miss in those panels for half-width c·sd: 37.6% (c 1.96), 28.9% (2.2), 19.6% (2.5) → overall ≥ 13.7% / 10.6% / 7.2%. PASS (≤ 8.0%) needs c ≈ 2.45, P1 (≤ 10.0%) c ≈ 2.25; a studentised draw of 17-59 sessions gives about 2.0-2.1 on such data. PASS, P1 and P2 were all closed by construction | high | R1: reference cell, no bar; arithmetic in the prereg; falsifier F5 tests it |
| 2 | Removing cell 8 leaves no made-up pile-up world among the hard cells (cells 6-7 always contain the giant: the state where every method is conservative). The KQ-19 carry-in would be met in name only | high | R2: cell 13 SYN-PL (Pareto(2) sizes from 300, cap 6,834; μ(n) ramps 0 → −0.53 over 1,000..2,278 lots; truth −0.09281 exact). Shape chosen from lot COUNTS only; it is the paper's own kind of design |
| 3 | **Calibrated ≠ printed procedure**: M = 999 in worlds, 9,999 on real data; sup-distance noise about 0.06 vs 0.02, so b is chosen differently | medium | R3: registered M check, 2 counted reads, fixed decision rule |
| 4 | One generator per cell: not reproducible across cores; paired comparisons (P1's 3 points vs R0, F1, F2) need identical worlds | medium | R4: per-world seeds, draw calls fixed |
| 5 | T8: real-data C1 ends within 0.003R across different seeds; quantile and b-rule noise can exceed that → INFRA by luck | medium | R5: same-seed re-computation to 1e-6 |
| 6 | Unfaithful detail: interpolated quantile instead of the paper's inf-definition | low | R6 |
| 7 | Float hazard in the b grid (28.001); lower stop of the grid and ratio 0.9 are this prereg's own, only one was labelled | low | R7: listed values govern; both named |
| 8 | **C1 is level-dependent** (the paper's literal form: resampled numerator, full-sample N). θ_j − θ̂ carries θ̂ × (size noise). At b = 30 and the real sizes that term is not small next to the score term when θ̂ is about −0.15. Cells with truth 0 (3-6) cannot see it, cells 7-8 (about −0.04) barely | medium | R8: stated; C1e companion print; limit; cell 13 has truth −0.093, cells 1-2 the real level |
| 9 | BCa formula undefined for 1 − a·(z0 + z_α) ≤ 0 (possible with one session holding most of the skew) | low | R9 |
| 10 | T3 "mostly too high" is not a test; T4's ± 5 SE band would pass a harness with a real fault | low | R10 |
| 11 | **Average pass hiding a two-state mix** (KQ-02: 29% / 0.6%). The real record is in the conservative state, the ARENA-era record in the other | medium | R11: no extra bar; the split is mandatory next to every rate, in the PASS sentence and in any proposal |
| 12 | PROMISING could be read without the checks passing | low | R12 |

## Checked and found sound (no change)

- **Locked block.** Inputs start 2026-10-06; nothing near 2024-11-01..2025-02-28.
- **Look-ahead.** Nothing is fitted to R. Worlds resample whole sessions. The centre of each band is already
  published and no bar depends on it; bars are rates in worlds with a known truth.
- **Sources.** Live only, R after LR8; "Live, resampled sessions" and "made-up panel" labels; no simulator of
  trades (rule 31 not engaged).
- **Regime.** 12-02 as a labelled split; W-POST printed "cannot tell yet, not calibrated"; rule-change note on every
  table; stratified / block worlds left to KQ-21 as the claim says.
- **Multiple testing.** One primary, one joint AND bar; five others can reach PROMISING only and never PASS.
- **Estimator naming.** One estimand; every bar names method, cells and limits; one-sided rates have their own limits.
- **Outside method.** C1's θ_j, σ_j, σ̂ (no small-sample factor), the band from bootstrap critical values with the
  ordinary clustered SE, and the b rule (pair (b_ℓ, b_ℓ+1) → b_ℓ, ties → largest) match the paper's text.
- **Compute.** Sufficient statistics per session; under 45 minutes with the additions.
- **Rule 26 / scope.** An error bar only; no book choice, gate, weight or rank; winsorising is an interval device
  and stays out of the headline; no setup or account is named.

## Limits that remain (stated, not fixable here)

- Cells 1 and 2 share the same Live sessions; cell 13 is the only independent hard cell and its shape is made up.
- The RS cells may be as hard as cell 8 if the other large sessions carry no warning. That is a property of the
  Live record, not knowable without scoring; section 8 of the prereg says so, and the k-split will show it.
- The authors' theory is for many sessions with b/D → 0; at D = 61 and D = 40 the grid runs from D − 1 down to
  D/4. The method is being tested outside the range where it is promised to work.
- A resampled world cannot contain a kind of day the 61 sessions never held: every band is a floor.
- Rule / config changes inside the windows (ARENA 12-02 above all) are listed in PREREG section 2 and printed
  beside every table.
