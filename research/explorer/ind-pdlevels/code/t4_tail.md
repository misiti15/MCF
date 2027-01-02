
## 6. What was run, and counts
- Scripts: `code/t4.py` (fits; ind-bb's `t4.py` with the reading list changed), `code/t4_sum.py` (tables), `code/t4_report.py` (this page). 1 process. No new simulator: `ielib.Bin1`, `ielib.Pack.folds`, `ielib.skill`.
- **Configurations scored in T4: 38.** Planned always: 15 readings x h = 2, 3 = **30**. Planned conditional: 4 T1 Holm passers x bar 2 alone, bar 3 alone = **8** (the plan allowed up to 30). **[added]: 0.**
- Not counted: the 15 h = 1 fits are T1's fits run again (largest difference from `t1_main.csv` and `t1_months.csv`: 0.000000); months, halves, direction spreads, rows-where-the-reading-exists and companion metrics are splits of the same fits. The `ret1` row in section 2 is read from T1's `t1_months.csv`, not refitted.
- **Not run:** bar 2 / bar 3 alone for the eleven readings that did not pass Holm in T1 (by plan). A tie check (refit on rows where that bar's close changed) for `rn_atr` / `rn_cross` was not run: it is outside the plan and would be [added]; the tie reading above is a description of the tables.
- Direction groups: top against bottom fifth cut on training rows; for a category, values above the most common one against values below it (`on_round`: yes against no). Fixed in `t4.py` before the run. For `pd_break` this pools a break with a failed break of the same side.
- Labels: a tie counts as "not up" (Hunch's M1 label). h = 2 / 3 use 8,063,162 / 8,062,246 test rows, bar 2 / bar 3 alone 8,063,162 / 8,057,981 (rows without a traded bar later drop out); skill on the rows that have all three labels is in section 1 and does not differ.
- Files: `results/t4_horizon.csv` (per reading x label), `t4_months.csv` (per reading x label x month), `t4_flip.csv` (direction by month), `t4_halves.csv`. Per-cell sums are in scratch only (`/home/user/ie/t4/`).
- Section 5 fills itself when `python code/t4_report.py results` is run again after T2 has written all 16 months to `results/t2_months.csv`.
