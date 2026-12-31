# Educational only — not financial advice
"""KH-06 analyst A — POST-HOC diagnostics (exploratory, counted, never finalists). DEV only by default.

  $PY analyst_a_posthoc.py dev      # fit DEV-fit, score DEV-score
  $PY analyst_a_posthoc.py holdout  # fit all DEV, score HOLDOUT (description only; not run by analyst A)

PH4 in-sample check: A1 scored on the FIT rows themselves (is the side-aware model better where it was fitted?).
PH5 folded side facts: the 11 signed percentiles replaced by their distance from the middle, 2 x |pr - 0.5|
    (magnitude, no side), same logistic; minus RSF950. Tests "extremes at either end", not "weak names".
PH6 side-specificity: among top-50 names that are on exactly one of D25_950 / U25_950, the share on the DOWN list,
    minus 50, for RDN950 and RSF950 and their difference.
Source: bar study on 2-year history bars (DEV). Recall only; no R.
"""
import json, os, sys
import numpy as np, pandas as pd
import analyst_a_who as A

mode = sys.argv[1]
assert mode in ("dev", "holdout")
dev = A.load("dev")
if mode == "dev":
    F, S = A.prep(dev[dev.dev_part == "fit"].reset_index(drop=True)), A.prep(dev[dev.dev_part == "score"].reset_index(drop=True))
else:
    F, S = dev, A.load("holdout")
rows = []
def add(cell, row, v, lhs, rhs, n):
    r = dict(block=mode, cell=cell, kind="post-hoc", row=row, lhs=float(lhs), rhs=float(rhs)); r.update(A.stats(v, n)); rows.append(r)

ca, cb = A.coefs_of(F, A.RDN950, "y_dn950"), A.coefs_of(F, A.RSF950, "y_dn950")
# PH4 in-sample
yf = F.y_dn950.values.astype(float)
ia, ib = A.recall(F, A.rank_in(F, A.score_with(F, ca)), yf), A.recall(F, A.rank_in(F, A.score_with(F, cb)), yf)
add("PH4", "IN-SAMPLE: A1 scored on the fit rows (overfit check, not a result)", ia - ib, ia.mean(), ib.mean(), len(F))
# PH5 folded
signed = [c for c in A.RDN950 if c not in A.RSF950 and c != "ssr_f"]
def fold(df):
    d = df.copy()
    for c in signed:
        d[c] = 2 * (d[c].astype(float) - 0.5).abs()
    return d
Ff, Sf = fold(F), fold(S)
cf = A.coefs_of(Ff, A.RDN950, "y_dn950")
ys = S.y_dn950.values.astype(float)
ra = A.recall(S, A.rank_in(S, A.score_with(S, ca)), ys); rb = A.recall(S, A.rank_in(S, A.score_with(S, cb)), ys)
rf = A.recall(S, A.rank_in(S, A.score_with(Sf, cf)), ys)
add("PH5", "FOLDED side facts (2 x |pr - 0.5|, magnitude only) + F9 + ssr_f, minus RSF950: recall@50 of D25_950", rf - rb, rf.mean(), rb.mean(), len(S))
add("PH5", "(beside) folded minus signed RDN950", rf - ra, rf.mean(), ra.mean(), len(S))
# PH6 side-specificity
dn, up = S.y_dn950.values, S.y_up950.values
one = dn ^ up
out = {}
for nm, c in (("RDN950", ca), ("RSF950", cb)):
    top = A.rank_in(S, A.score_with(S, c)) < 50
    m = top & one
    g = pd.DataFrame({"s": S.session.values[m], "d": dn[m].astype(float)}).groupby("s").d.agg(["mean", "size"])
    out[nm] = 100 * g["mean"] - 50
    add("PH6", f"top 50 of {nm}: of names on exactly one list, share on the DOWN list minus 50", out[nm], (100 * g["mean"]).mean(), 50, int(g["size"].sum()))
add("PH6", "(beside) RDN950 minus RSF950 down share", out["RDN950"] - out["RSF950"], out["RDN950"].mean(), out["RSF950"].mean(), None)
both = pd.Series((dn & up).astype(float)).groupby(S.session.values).sum()
t = pd.DataFrame(rows); A.show(t)
print("names on BOTH 25-lists a session: mean %.2f, median %.0f, max %.0f" % (both.mean(), both.median(), both.max()))
print("coef RDN950:", json.dumps({k: round(v, 3) for k, v in ca["coef"].items()}))
print("coef RSF950:", json.dumps({k: round(v, 3) for k, v in cb["coef"].items()}))
print("coef folded:", json.dumps({k: round(v, 3) for k, v in cf["coef"].items()}))
t["both_lists_mean"] = both.mean()
t.to_csv(os.path.join(A.OUT, f"{mode}_posthoc_rows.csv"), index=False, float_format="%.6g")
json.dump({"note": "Educational only — not financial advice. POST-HOC folded ranker, fitted on DEV-fit; exploratory.", "RDN950_folded": cf}, open(os.path.join(A.OUT, f"{mode}_posthoc_folded_coefs.json"), "w"), indent=1)
