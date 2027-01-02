Educational only — not financial advice

# GW12 stopscale — amendments (after PREREG.md, commit 7996dbc223)

- **P0 parity choice (allowed in PREREG):** entry minute = fill minute (parity0: exit-kind match 97.7%, re-walk avg gross
  +0.0106 vs Live −0.0155 = 0.026R apart, inside the 0.03R gate) over fill minute + 1 (97.6%, 0.030R). Picked on m = 1.0 only.
- **A1 (post hoc sensitivity, not a new config):** the walk fills exits at bar prices, so it skips the exit half-spread that
  Live pays (that is the 0.026R gap). results_xs.json / per_setup_xs.csv charge half the logged decision spread at every
  non-target exit on shares / m. Baseline then reads −0.053R per lot vs Live net −0.049R (better parity). Verdicts are the
  same under both; the pre-registered numbers lead.
- **A2:** Leg B read the single-part "R unit x1.25" copies' CHECK / 2-year numbers from wb_top30_1204/RESULTS.md only;
  wb_top25_1216 has no results file in the branch (its FIT screen is included).
