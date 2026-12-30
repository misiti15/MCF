# Educational only — not financial advice
"""Educational only — not financial advice

KH-04 skeptic LEAK, part 1c: is the pack universe filter trailing-only (known before the open) or does it use the
session itself / later sessions?  SPY (always present) stands in for index funds that go in and out of the packs.
For window end offsets k (window = N sessions ending at t+k; k=-1 is "prior sessions only"), find the threshold on
SPY's mean true-range % that best separates present / absent days of IVV, VOO, VTI.  Reduced pack data only.
"""
import numpy as np, pandas as pd
S = "/home/user/kh04-scratch"
D = pd.read_parquet(f"{S}/skeptic_leak_daily_all.parquet")
st = pd.read_csv(f"{S}/sessions.csv")
ses = st.session.tolist()
spy = D[D.symbol == "SPY"].set_index("session").reindex(ses)
pc = spy.close.shift()
tr = np.fmax(spy.high - spy.low, np.fmax((spy.high - pc).abs(), (spy.low - pc).abs())) / pc
res = []
for sym in ["IVV", "VOO", "VTI"]:
    pres = pd.Series([s in set(D[D.symbol == sym].session) for s in ses], index=ses)
    for N in (10, 14, 20):
        for k in (-3, -2, -1, 0, 1, 2, 3):
            f = tr.rolling(N).mean().shift(-k)
            ok = f.notna()
            x, y = f[ok].to_numpy(), pres[ok].to_numpy()
            best = max(((y == (x >= th)).mean(), th) for th in np.unique(x))
            res.append((sym, N, k, round(best[0], 4), round(best[1], 5)))
r = pd.DataFrame(res, columns=["sym", "N", "k_end_offset", "acc", "thr"])
print(r.pivot_table(index=["sym", "N"], columns="k_end_offset", values="acc").to_string())
print(r[r.N == 14].to_string())
# entry / exit day activity for every symbol that goes in and out
D = D.merge(st[["session", "gidx" if "gidx" in st else "good"]], on="session")
si = {s: i for i, s in enumerate(ses)}
D["i"] = D.session.map(si)
D = D.sort_values(["symbol", "i"])
D["rng"] = (D.high - D.low) / D.close
g = D.groupby("symbol")
D["gap_prev"] = D.i - g.i.shift()
D["gap_next"] = g.i.shift(-1) - D.i
D["fwd_med"] = g.rng.transform(lambda v: v[::-1].rolling(10, min_periods=5).median()[::-1].shift(-1))
D["bwd_med"] = g.rng.transform(lambda v: v.rolling(10, min_periods=5).median().shift())
D["dv_fwd"] = g.dv.transform(lambda v: v[::-1].rolling(10, min_periods=5).median()[::-1].shift(-1))
D["dv_bwd"] = g.dv.transform(lambda v: v.rolling(10, min_periods=5).median().shift())
ent = D[(D.gap_prev >= 3) & (D.gap_next == 1)]
ext = D[(D.gap_next >= 3) & (D.gap_prev == 1)]
mid = D[(D.gap_next == 1) & (D.gap_prev == 1)]
for nm, x, c, dvc in (("entry day vs next 10", ent, "fwd_med", "dv_fwd"), ("mid day vs next 10", mid, "fwd_med", "dv_fwd"),
                 ("exit day vs prior 10", ext, "bwd_med", "dv_bwd"), ("mid day vs prior 10", mid, "bwd_med", "dv_bwd")):
    q = (x.rng / x[c]).replace([np.inf, -np.inf], np.nan).dropna()
    qd = (x.dv / x[dvc]).replace([np.inf, -np.inf], np.nan).dropna()
    print(f"{nm}: n {len(q)}  median range ratio {q.median():.3f}  share>1.5 {np.mean(q > 1.5):.3f} | median $vol ratio {qd.median():.3f} share>2 {np.mean(qd > 2):.3f}")
# same for big names only (dv >= 75M that day)
for nm, x, c, dvc in (("BIG entry day vs next 10", ent[ent.dv >= 75e6], "fwd_med", "dv_fwd"), ("BIG mid", mid[mid.dv >= 75e6], "fwd_med", "dv_fwd"),
                      ("BIG exit day vs prior 10", ext[ext.dv >= 75e6], "bwd_med", "dv_bwd"), ("BIG mid prior", mid[mid.dv >= 75e6], "bwd_med", "dv_bwd")):
    q = (x.rng / x[c]).replace([np.inf, -np.inf], np.nan).dropna()
    qd = (x.dv / x[dvc]).replace([np.inf, -np.inf], np.nan).dropna()
    print(f"{nm}: n {len(q)}  median range ratio {q.median():.3f}  share>1.5 {np.mean(q > 1.5):.3f} | median $vol ratio {qd.median():.3f} share>2 {np.mean(qd > 2):.3f}")
