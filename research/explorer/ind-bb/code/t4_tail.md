
## 6. What was run, and counts
- Scripts: `code/t4.py` (fits; I12's `t4.py` with the reading list changed and the rows-where-the-reading-exists sums added), `code/t4_sum.py` (tables; I12's `t4_flip.py` logic), `code/t4_report.py` (this page). 1 core. No new simulator: `ielib.Bin1`, `ielib.Pack.folds`, `ielib.skill`.
- **Configurations scored in T4: 45.** Planned always: 15 readings x h = 2, 3 = **30**. Planned conditional: 7 T1 Holm passers x bar 2 alone, bar 3 alone = **14** (the plan allowed up to 30). **[added] 1:** `ret1` alone at h = 1 through this code as a pipeline check (+0.0639%, t 9.47, identical to T1's `ret1` control and to I12's figure on the same 336 sessions).
- Not counted: the 15 h = 1 fits are T1's fits run again (largest difference from `t1_main.csv` and `t1_months.csv`: 0.000000); months, halves, direction spreads, rows-where-the-reading-exists and companion metrics are splits of the same fits.
- **Not run:** bar 2 / bar 3 alone for the eight readings that did not pass Holm in T1 (by plan). I12's tie check (refit on rows where that bar's close changed) was not run: it was needed there to explain positive bar-2 / bar-3 skill, and here none of the 14 is positive.
- Labels: a tie counts as "not up" (Hunch's M1 label). h = 2 / 3 use 8,063,162 / 8,062,246 test rows (rows without a traded bar h later drop out); skill on the rows that have all three labels is in section 1 and does not differ.
- Files: `results/t4_horizon.csv` (per reading x label), `t4_months.csv` (per reading x label x month), `t4_flip.csv` (direction by month), `t4_halves.csv`. Per-cell sums are in scratch only.
- Section 5 fills itself when `python code/t4_report.py results` is run again after T2 has written `results/t2_months.csv`.
