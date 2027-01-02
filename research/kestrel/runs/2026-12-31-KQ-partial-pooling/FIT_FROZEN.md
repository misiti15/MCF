Educational only — not financial advice

# KQ-10 — FIT side frozen (before any HOLDOUT R is aggregated by any tag)

Written 2027-01-02 by the WK-05 weekend resume. Addendum A2 order of work, step (1): everything below was computed
from FIT sessions only (2026-10-06..12-01, 40 sessions, before ARENA; **Live**, R after LR8 costs, market-adjusted R
primary) and is committed and pushed before `code/holdout.py` runs. Panel hash checked on every load.

- `results/fit_frozen.json` sha256 9601cd64676cc3f49a12aa559ffbe42962aa5eef4e772dfe398868ddb62fa2ae — tests (a) with the three placebos, (b) with the
  A1.1 t-point bar and the 2,000-draw session bootstrap, FIT thetas / raw means / side grand means for every level,
  on the primary score, the raw score, S1 (Graveyard-journal lots out), S4 (FIT without 2026-11-25), S10 (beta 1).
- `results/calib_e.json` sha256 188efcbd2f5e9b60fb065ce66a77d6e971623d9b24ce83b52d87dcb6345ed1e2 — test (e), 500 worlds x 3.
- `code/holdout.py` sha256 3cd829c0981e9c1a6372dcab48230c3918fb948dcc5c46f59fedb67de86c325b; `code/kq10_lib.py` sha256 0f21b1406c16437705d9c910872e9fd6a2c052ed65b7a5bb3567e7532469b7ce.

FIT-side result, stated before the holdout: (a) NOT cleared at any level on the primary score (M1 tau 0.009 R at L1,
0 at L2, 0.041 R at L3; placebo p 0.40 / 1.0 / 0.067 on the label shuffle; none <= 0.0167 on all three placebos).
(b) flags with the A1.1 bar: L1 long fail, short fail, short flow; L2 7 groups; L3 4 groups — every one NEGATIVE.
(e) e1 met (nominal false alarms 4.8%), e2 met (any full rule-(b) pass in 1.6% of no-plant worlds).

Process deviations (disclosed before the holdout): one scorer instead of analysts A / B / C and two skeptics (the
swarm run stopped with 0 configurations scored). Analyst B's independent re-implementation is replaced by a
dense-covariance likelihood check of the closed-form M0 / M1 likelihoods (max difference 3e-13 over 15 points x 2
models); bootstrap and placebo refits use 3 optimiser starts (5 for the point fits). Not run: S2 (prior mean −0.10),
S3 (method of moments), S9 (one-stage fit). FIT lots entered 12-01 and closed 12-02 could not be dropped (the panel is
setup x session); counted as not applied.
