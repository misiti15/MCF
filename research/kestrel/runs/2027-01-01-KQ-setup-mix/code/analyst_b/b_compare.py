"""Educational only - not financial advice.

KQ-16 analyst B, step 3: where B's rebuilt lot table differs from the built table data/study_lots.csv.gz
(match rate per lot and mean absolute difference per column). No average R by bucket is computed.
  PYTHONPATH=$S/pylib python3 b_compare.py <b_outdir> <run folder>
"""
import os, sys
import numpy as np, pandas as pd

BD, RUN = sys.argv[1], sys.argv[2]
B = pd.read_parquet(os.path.join(BD, "lots_b.parquet"))
A = pd.read_csv(os.path.join(RUN, "data", "study_lots.csv.gz"), keep_default_na=False, na_values=[""], low_memory=False)
m = B.merge(A, on=["acct", "id"], how="outer", suffixes=("_b", "_a"), indicator=True)
rows = [("lots in both / B only / built only", f"{(m._merge == 'both').sum()} / {(m._merge == 'left_only').sum()} / "
         f"{(m._merge == 'right_only').sum()}", "", "")]
m = m[m._merge == "both"]
for c, tol in (("r", 5e-4), ("r_gross", 5e-4), ("r_adjb", 5e-4), ("r_adjb", 0.01), ("r_adjb", 0.05),
               ("stop_pct", 5e-4), ("spread_frac", 5e-5)):
    a, b = m[c + "_a"].astype(float), m[c + "_b"].astype(float)
    k = a.notna() & b.notna()
    d = (a[k] - b[k]).abs()
    rows.append((f"{c} within {tol}", f"{100 * (d <= tol).mean():.2f}%", f"{d.mean():.6f}", f"{d.max():.4f}"))
for c in ("strategy", "symbol", "date", "hm", "tb3", "side_lbl", "graveyard", "arena_era", "tide3", "c1_third",
          "c3_third", "c2_core", "before13", "c4_tide"):
    a, b = m[c + "_a"].fillna("").astype(str), m[c + "_b"].fillna("").astype(str)
    rows.append((f"{c} equal", f"{100 * (a == b).mean():.2f}%", "", f"{int((a != b).sum())} lots differ"))
# C1 flag only matters on short lots; report it there too
sh = m[m.side_lbl_b == "short"]
rows.append(("c1_third equal (short lots)", f"{100 * (sh.c1_third_a.astype(str) == sh.c1_third_b.astype(str)).mean():.2f}%", "", ""))
sa = pd.read_csv(os.path.join(RUN, "data", "spy_days.csv"))
sb = pd.read_csv(os.path.join(BD, "spy_days_b.csv"))
j = sa.merge(sb, on="date", suffixes=("_a", "_b"))
rows.append(("session tide tag equal (61 sessions)", f"{100 * (j.tide3_a == j.tide3_b).mean():.2f}%",
             f"{(j.spy_0950_close_pct - j.pct).abs().mean():.6f}", f"{(j.spy_0950_close_pct - j.pct).abs().max():.4f}"))
W = pd.read_parquet(os.path.join(BD, "whatif_b.parquet"))
WA = pd.read_csv(os.path.join(RUN, "data", "w1_whatif_blocks.csv.gz"))
w = W.merge(WA, on=["acct", "id"], how="outer", suffixes=("_b", "_a"), indicator=True)
rows.append(("what-if blocks in both / B only / built only", f"{(w._merge == 'both').sum()} / "
             f"{(w._merge == 'left_only').sum()} / {(w._merge == 'right_only').sum()}", "", ""))
w = w[w._merge == "both"]
rows.append(("what-if r_multiple within 0.0005", f"{100 * ((w.r_multiple_a - w.r_multiple_b).abs() <= 5e-4).mean():.2f}%",
             f"{(w.r_multiple_a - w.r_multiple_b).abs().mean():.6f}", ""))
rows.append(("what-if dup_arena / hm equal", f"{100 * ((w.dup_arena_a.astype(bool) == w.dup_arena_b.astype(bool)) & (w.hm_a == w.hm_b)).mean():.2f}%", "", ""))
out = pd.DataFrame(rows, columns=["check", "match", "mean_abs_diff", "max_abs_diff_or_note"])
os.makedirs(os.path.join(RUN, "data", "analyst_b"), exist_ok=True)
out.to_csv(os.path.join(RUN, "data", "analyst_b", "rebuild_match.csv"), index=False)
print(out.to_string())
