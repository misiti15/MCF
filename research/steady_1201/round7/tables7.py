"""ROUND 7 tables from out/results.json -> out/tables.md (results, per-criterion misses, IC by group, top features).
Educational only - not financial advice."""
import json

import numpy as np
import pandas as pd

import common7 as K
from fit7 import subfam

R = json.load(open(K.HERE / "out/results.json"))
L = ["# ROUND 7 tables", "", "Educational only — not financial advice.", "",
     f"Cumulative trials used for the deflated Sharpe: {R['n_trials_cumulative']:,}", ""]
f = lambda x, d=4: "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:+.{d}f}" if isinstance(x, float) else str(x))  # noqa: E731
p = lambda x: "—" if x is None else f"{100 * x:.0f} %"  # noqa: E731
L += ["## Results (LIVE-L primary, market entry)", "",
      "| Config | Split | n | Trades/day | R | t | Gross | Cost | LR8+spr R | Green days | Green weeks | Pos months | Up / down / flat R | Best-day share | R w/o best day | R long / short | Random p95 | DSR | Strict | SOLID |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
def solid_b(s):
    """SOLID as in the round-7 brief: R > 0, t >= 2, >= 55 % green days, >= 60 % green weeks."""
    return (s.get("r") or -1) > 0 and (s.get("t") or -9) >= 2 and (s.get("green_days") or 0) >= 0.55 and (s.get("green_weeks") or 0) >= 0.60


cfgs = [k for k in R["splits"]["CHECK"] if k.startswith("R7")]
for c in cfgs:
    for sp in ("CHECK", "T2"):
        x = R["splits"][sp][c]; s = x["stats"]
        L.append(f"| {c} | {sp} | {s.get('n')} | {s.get('tpd', 0):.1f} | {f(s.get('r'))} | {f(s.get('t'), 2)} | {f(s.get('gross'))} | {f(s.get('cost'))} | "
                 f"{f(x['lr8'].get('r'))} | {p(s.get('green_days'))} | {p(s.get('green_weeks'))} | {p(s.get('pos_months'))} | "
                 f"{f(s.get('up'), 3)} / {f(s.get('down'), 3)} / {f(s.get('flat'), 3)} | {f(s.get('best_share'), 2)} | {f(s.get('r_wo_best'))} | "
                 f"{f(s.get('r_L'), 3)} / {f(s.get('r_S'), 3)} | {f(x['ctrl_p95'])} | {x['dsr'].get('dsr')} | {'PASS' if x['strict_pass'] else 'fail'} | {'PASS' if solid_b(s) else 'fail'} |")
L += ["", "## Per-criterion misses (✗ = missed)", "", "| Config | Split | " + " | ".join(R["splits"]["CHECK"][cfgs[0]]["strict"]) + " | " +
      " | ".join("SOLID " + k for k in R["splits"]["CHECK"][cfgs[0]]["solid"] if "Sharpe" not in k) + " |", "|---|---|" + "---|" * (len(R["splits"]["CHECK"][cfgs[0]]["strict"]) + len(R["splits"]["CHECK"][cfgs[0]]["solid"]) - 1)]
for c in cfgs:
    for sp in ("CHECK", "T2"):
        x = R["splits"][sp][c]
        L.append(f"| {c} | {sp} | " + " | ".join("✓" if v else "✗" for v in x["strict"].values()) + " | " + " | ".join("✓" if v else "✗" for k, v in x["solid"].items() if "Sharpe" not in k) + " |")
L += ["", "## IC by feature group (Spearman, cross-sectional per decision time, averaged per day; frozen FIT models)", "",
      "| Model | CHECK IC (t) | T2 IC (t) |", "|---|---|---|"]
for m in R["splits"]["CHECK"]["model_ic"]:
    a = R["splits"]["CHECK"]["model_ic"][m]; b = R["splits"]["T2"]["model_ic"][m]
    L.append(f"| {m} | {a['ic']:+.4f} ({a['t']:+.2f}) | {b['ic']:+.4f} ({b['t']:+.2f}) |")
A = pd.read_csv(K.HERE / "out/ic_fit_features.csv")
fc = R["splits"]["CHECK"]["feature_ic"]; ft = R["splits"]["T2"]["feature_ic"]
A["ic_check"] = A.feature.map(lambda c: fc.get(c, [np.nan])[0]); A["t_check"] = A.feature.map(lambda c: fc.get(c, [np.nan, np.nan])[1])
A["ic_t2"] = A.feature.map(lambda c: ft.get(c, [np.nan])[0]); A["t_t2"] = A.feature.map(lambda c: ft.get(c, [np.nan, np.nan])[1])
A["sub"] = A.feature.map(subfam)
g = A.groupby("group").agg(n=("feature", "size"), fit_mean_abs=("ic", lambda x: x.abs().mean()), check_mean_abs=("ic_check", lambda x: x.abs().mean()),
                           t2_mean_abs=("ic_t2", lambda x: x.abs().mean()),
                           same_sign_3=("feature", lambda s: int(((np.sign(A.loc[s.index, "ic"]) == np.sign(A.loc[s.index, "ic_check"])) & (np.sign(A.loc[s.index, "ic"]) == np.sign(A.loc[s.index, "ic_t2"])) & (A.loc[s.index, "t_check"].abs() >= 2) & (A.loc[s.index, "t_t2"].abs() >= 2)).sum())))
L += ["", "## Single-feature IC by group", "", "| Group | n | mean \\|IC\\| FIT | mean \\|IC\\| CHECK | mean \\|IC\\| T2 | same sign on all 3 with \\|t\\| ≥ 2 on CHECK and T2 |", "|---|---|---|---|---|---|"]
for k, r in g.iterrows():
    L.append(f"| {k} | {int(r.n)} | {r.fit_mean_abs:.4f} | {r.check_mean_abs:.4f} | {r.t2_mean_abs:.4f} | {r.same_sign_3} |")
sg = np.sign(A.ic)
A["score"] = np.minimum.reduce([A.t * sg, A.t_check * sg, A.t_t2 * sg])
top = A.sort_values("score", ascending=False).head(10)
L += ["", "## Top 10 features (ranked by the smallest same-sign |t| across FIT, CHECK and T2)", "",
      "| Feature | Group | FIT IC (t) | CHECK IC (t) | T2 IC (t) |", "|---|---|---|---|---|"]
for _, r in top.iterrows():
    L.append(f"| {r.feature} | {r.group} | {r.ic:+.4f} ({r.t:+.2f}) | {r.ic_check:+.4f} ({r.t_check:+.2f}) | {r.ic_t2:+.4f} ({r.t_t2:+.2f}) |")
A.to_csv(K.HERE / "out/ic_all_splits.csv", index=False)
open(K.HERE / "out/tables.md", "w").write("\n".join(L) + "\n")
print("\n".join(L))
