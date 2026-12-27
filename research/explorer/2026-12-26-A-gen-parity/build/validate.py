"""Compares this rebuild (t1_classes/classes.csv.gz, calib.json here) with A11's committed tables, row by row. Offline recompute. Educational only — not financial advice."""
import json, sys; from pathlib import Path; import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; O = H.parent.parent / "2026-12-26-A-no-signal-day"; K = ["date", "account", "setup"]
a = pd.read_csv(O / "t1_classes/classes.csv.gz"); b = pd.read_csv(H / "t1_classes/classes.csv.gz"); m = a.merge(b, on=K, how="outer", suffixes=("_a11", "_new"), indicator=True); both = m[m._merge == "both"]; R = {"label": "Offline recompute; Educational only - not financial advice", "rows_a11": len(a), "rows_new": len(b), "both": len(both)}
for c in ("cls", "cls_raw"): R[c + "_match"] = [int((both[c + "_a11"] == both[c + "_new"]).sum()), len(both)]
num = [c for c in a.columns if c not in K + ["cls", "cls_raw"]]; R["column_equal"] = {c: int(((both[c + "_a11"] == both[c + "_new"]) | (both[c + "_a11"].isna() & both[c + "_new"].isna())).sum()) for c in num}
R["class_diffs"] = both[both.cls_a11 != both.cls_new][K + ["cls_a11", "cls_new", "n_hits_a11", "n_hits_new"]].to_dict("records")
R["counts_new"] = b.cls.value_counts().sort_index().to_dict(); R["counts_a11"] = a.cls.value_counts().sort_index().to_dict()
r0 = json.load(open(O / "t1_classes/results.json")); c0 = r0["calibration"]; c1 = json.load(open(H / "t1_classes/calib.json")); R["calib"] = {k: dict(a11=c0[k] if k in c0 else None, new=c1[k]) for k in ("journal_rows", "all", "same_bar", "unfound", "reverse_names", "reverse_journaled", "reverse_missing") if k in c1}
def leaves(x, p=""):
    if isinstance(x, dict): return {q: v for k, y in x.items() for q, v in leaves(y, p + "/" + str(k)).items()}
    return {p: x}
x, y = leaves({k: v for k, v in c0.items()}), leaves(c1); R["calib_leaves"] = [sum(x[k] == y.get(k) for k in x), len(x)]; R["calib_leaf_diffs"] = {k: [x[k], y.get(k)] for k in x if x[k] != y.get(k)}
cj = json.load(open(H / "t1_classes/classes.json")); R["hits_rows"] = dict(a11=r0["hits_rows"], new=cj["hits_rows"]); R["split_exact"] = cj["split_exact"]
f = lambda j: sorted((r["date"], r["account"], r["setup"], r["n_hits"]) for r in j); R["missed_days_equal"] = f(r0["missed_days"]) == f(cj["missed_days"])
json.dump(R, open(H / "results.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
