"""Forward-error decomposition (diagnostic, not a config): MSE = bias^2 + Var(early sampling) + Var(late sampling) + rest (drift / non-stationarity)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import truth
exec(open("analyze.py").read().split("res = {")[0])
out = {}
for name in ("A", "C"):
    cols = CFG[name]; pars = fit_beta(T[T.setup.isin(FIT)], cols); T["ra"] = adjust(T, cols, pars)
    for k in (5, 8):
        P = []
        for s, g in T[T.setup.isin(TEST)].groupby("setup"):
            days = sorted(g.date.unique())
            if len(days) < 10: continue
            e, l = g[g.date.isin(days[:k])], g[g.date.isin(days[k:])]
            P.append((e.r.mean(), e.ra.mean(), l.r.mean(), clvar(e, "r"), clvar(e, "ra"), clvar(l, "r")))
        P = np.array(P)
        for j, lab in ((0, "raw"), (1, "adj")):
            err = P[:, j] - P[:, 2]; mse = (err ** 2).mean(); b2 = err.mean() ** 2
            ve = P[:, 3 + j].mean(); vl = P[:, 5].mean()
            out[f"CV-{name}_k{k}_{lab}"] = {"mse": round(mse, 4), "bias2": round(b2, 4), "early_sampling_var": round(ve, 4),
                                           "late_sampling_var": round(vl, 4), "residual_drift": round(mse - b2 - ve - vl, 4)}
print(json.dumps(out, indent=1)); json.dump(out, open("decomp.json", "w"), indent=1)
