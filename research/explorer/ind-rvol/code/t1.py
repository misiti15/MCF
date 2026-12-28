"""T1 of I3 (PREREG.md; I1's t1.py with new readings + tie check): each volume reading alone -> P(next 3-min bar up), walk-forward by month, 2-year backtest bars.
usage: t1.py PACK_DIR RESULTS_DIR SCRATCH_DIR. Educational only - not financial advice."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "2")
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L
PK, RES, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); RES.mkdir(exist_ok=True, parents=True); OUT.mkdir(exist_ok=True, parents=True)
R15 = ["vol20", "vol_tod", "q_cum14", "q_open20", "q_now5", "q_accel", "q_ratio5", "q_surge5", "q_day", "q_trend", "q_sgn", "q_dir", "q_climax", "q_spy", "q_mkt"]
CAT = {"q_climax"}; CTRL = ["ret1", "ticker"]; K = 2000
t0 = time.time(); pk = L.Pack(PK); V = pk.valid; pos = lambda i: (np.searchsorted(V, i[0]), np.searchsorted(V, i[-1]) + 1)
F = [(m, pos(a), pos(b)) for m, a, b in pk.folds()]; T0, T1 = F[0][2][0], F[-1][2][1]; it = V[T0:T1]; assert sum(b[1] - b[0] for _, _, b in F) == T1 - T0
for m, a, b in F: assert pk.day[a[1] - 1] < pk.day[b[0]]                         # training ends on an earlier session than the test month
day, tod, sy = pk.day[T0:T1], pk.tod(it), pk.s(it); Y = {"M1": pk.y[V].astype(np.float64)}; sk = pk.skip[V]; Y["skip"] = np.where(np.isfinite(sk), (sk > 0).astype(float), np.nan)
rr_ = pk.ret[1][V]; Y["tie"] = np.where(rr_ != 0, Y["M1"], np.nan); ret1 = pk.ret[1][it]; ud = np.unique(day); _, spy, _ = L.daytype(pk); q = np.quantile(spy[ud], [1 / 3, 2 / 3]); dty = np.digitize(spy, q)[day]
print("rows valid", len(V), "test", T1 - T0, "test sessions", len(ud), "folds", [(m, len(np.unique(pk.day[a[0]:a[1]]))) for m, a, b in F], "SPY tercile cuts %", q.round(3), flush=True)
print("test rows without first-minute trade", int(np.isnan(Y["skip"][T0:T1]).sum()), "tie share M1", float((ret1 == 0).mean()), flush=True)
np.savez(OUT / "rows.npz", idx=it, day=day.astype(np.int16), tod=tod.astype(np.int8), daytype=dty.astype(np.int8), y=Y["M1"][T0:T1].astype(np.float32), y_skip=Y["skip"][T0:T1].astype(np.float32), dates=pk.dates)

def fit(x, y, cat, tick):
    """walk-forward probabilities, bin codes and training base rate on the test rows (rows with NaN label are not fitted on / not scored)"""
    p, b0 = np.full(T1 - T0, np.nan), np.full(T1 - T0, np.nan); c = np.zeros(T1 - T0, np.int16)
    for _, a, b in F:
        xa, ya = x[a[0]:a[1]], y[a[0]:a[1]]; k = np.isfinite(ya); xa, ya = xa[k], ya[k]; s = slice(b[0] - T0, b[1] - T0); xb = x[b[0]:b[1]]
        if tick: base = ya.mean(); t = (np.bincount(xa, ya, 200) + K * base) / (np.bincount(xa, minlength=200) + K); p[s] = t[xb]; b0[s] = base
        else: M = L.Bin1(20, K, cat).fit(xa, ya); c[s] = M.code(xb); p[s] = M.t[c[s]]; b0[s] = M.base
    return p, b0, c
def calib(p, y):
    x = np.column_stack([np.ones(len(p)), L.logit(p)]); w = np.array([0., 1.])
    for _ in range(25):
        q_ = L.sig(x @ w); st = np.linalg.solve((x * (q_ * (1 - q_))[:, None]).T @ x, x.T @ (y - q_)); w += st
        if abs(st).max() < 1e-8: break
    return w[1]
def score(p, b0, y, tag):
    k = np.isfinite(y); p, b0, y, d = p[k], b0[k], y[k], day[k]; (B, G), (B0, G0) = L.bl(p, y), L.bl(b0, y); s = L.skill(B, B0, d); g = L.skill(G, G0, d)
    r = dict(tag, brier_skill=s["skill"], lo=s["lo"], hi=s["hi"], t=s["t"], p2=2 * stats.t.sf(abs(s["t"]), s["days"] - 1), ll_skill=g["skill"], ll_lo=g["lo"], ll_hi=g["hi"], wo_best_day=s["wo_best_day"], best_day_share=s["best_day_share"], days_better=s["days_better"], n=s["n"], days=s["days"],
             base_oos=y.mean(), hit=((p > .5) == y).mean(), hit_majority=((b0 > .5) == y).mean(), share_guess_up=(p > .5).mean(), ece=L.ece(p, y), ece_base=L.ece(b0, y), calib_slope=calib(p, y), p_sd=p.std())
    sp = []
    for nm, z, lab in (("time", tod, L.TOD), ("spy_day", dty, ["down third", "middle third", "up third"])):
        z = z[k]
        for j, lb in enumerate(lab): u = z == j; a, e = L.skill(B[u], B0[u], d[u]), L.skill(G[u], G0[u], d[u]); sp.append(dict(tag, split=nm, bucket=lb, brier_skill=a["skill"], lo=a["lo"], hi=a["hi"], t=a["t"], ll_skill=e["skill"], n=a["n"], days=a["days"], wo_best_day=a["wo_best_day"], best_day_share=a["best_day_share"], p_up=y[u].mean(), p_up_model=p[u].mean()))
    return r, sp
def lean(mask, y):
    """realised P(up) in mask minus outside-the-mask-free overall rate, points, day-clustered"""
    k = np.isfinite(y); m, y_, d = mask[k], y[k], day[k]; D = pk.day.max() + 1; f = lambda u: (np.bincount(d, u * y_, D), np.bincount(d, u, D)); a, n = f(m.astype(float)); A, N = f(np.ones(len(d))); r, R = a.sum() / n.sum(), A.sum() / N.sum()
    e = (a - r * n) / n.sum() - (A - R * N) / N.sum(); G = (N > 0).sum(); return 100 * (r - R), 100 * np.sqrt((e ** 2).sum() * G / (G - 1)), 100 * r, int(n.sum()), e

main, spl, bins, P, C, X = [], [], [], {}, {}, {}
for v in R15 + CTRL:
    x = pk.s(V) if v == "ticker" else pk.f(v, V)
    for lab in (("M1", "skip", "tie") if v in R15 else ("M1",)):
        p, b0, c = fit(x, Y[lab], v in CAT, v == "ticker"); r, s = score(p, b0, Y[lab][T0:T1], dict(variant=v, label=lab, kind="control" if v in CTRL else "reading")); main.append(r); spl += s; np.save(OUT / f"p_{v}_{lab}.npy", p.astype(np.float32)); np.save(OUT / f"base_{lab}.npy", b0.astype(np.float32))
        if lab == "M1":
            P[v] = p; B0 = b0
            if v != "ticker":
                xt = x[T0:T1]; ys = Y["skip"][T0:T1]; yt = Y["M1"][T0:T1]; ks = np.isfinite(ys); mS = ys[ks].mean()
                for j in np.unique(c):
                    u = c == j; w = np.isfinite(xt[u]); l_, se, pu, n, _ = lean(u, yt)
                    bins.append(dict(variant=v, bin=int(j), missing=bool(not w.any()), x_mean=float(xt[u][w].mean()) if w.any() else np.nan, n=n, p_up_model=100 * p[u].mean(), p_up_real=pu, lean_pts=l_, lean_se=se, p_down_real=100 * (ret1[u] < 0).mean(), p_tie=100 * (ret1[u] == 0).mean(), mean_next_bp=float(ret1[u].mean()), p_up_firstmin_label=100 * ys[u & ks].mean(), lean_firstmin_pts=100 * (ys[u & ks].mean() - mS)))
        print(f"{v:10s} {lab:5s} skill {r['brier_skill']:+.4f}% [{r['lo']:+.4f},{r['hi']:+.4f}] t {r['t']:+.2f} ll {r['ll_skill']:+.4f} wo {r['wo_best_day']:+.4f} hit {r['hit']:.4f}/{r['hit_majority']:.4f} slope {r['calib_slope']:.2f} {time.time()-t0:.0f}s", flush=True)
M = pd.DataFrame(main); k = (M.kind == "reading") & (M.label == "M1"); o = M[k].sort_values("p2").index; h = np.minimum(1, np.maximum.accumulate(M.loc[o, "p2"].to_numpy() * np.arange(15, 0, -1))); M.loc[o, "p_holm"] = h
k2 = (M.kind == "reading") & (M.label == "tie"); o2 = M[k2].sort_values("p2").index; M.loc[o2, "p_holm"] = np.minimum(1, np.maximum.accumulate(M.loc[o2, "p2"].to_numpy() * np.arange(15, 0, -1)))
M["pass_holm"] = (M.p_holm < .05) & (M.brier_skill > 0); M["pass_queue_bar"] = k & (M.t >= 3.73); M.to_csv(RES / "t1_main.csv", index=False, float_format="%.6g"); S = pd.DataFrame(spl)
S[S.split == "time"].to_csv(RES / "t1_time.csv", index=False, float_format="%.6g"); S[S.split == "spy_day"].to_csv(RES / "t1_daytype.csv", index=False, float_format="%.6g"); pd.DataFrame(bins).to_csv(RES / "t1_bins.csv", index=False, float_format="%.6g")
sec = []; y = Y["M1"][T0:T1]                                                    # second baseline: does the reading add to the ticker's own up-rate?
for v in M[M.pass_holm & (M.label == "M1")].variant:
    p = L.sig(L.logit(P["ticker"]) + L.logit(P[v]) - L.logit(B0)); r, _ = score(p, P["ticker"], y, dict(variant=v, label="M1", kind="over ticker rate")); sec.append(r); np.save(OUT / f"p2_{v}_M1.npy", p.astype(np.float32))
pd.DataFrame(sec).to_csv(RES / "t1_over_ticker.csv", index=False, float_format="%.6g")
le = []                                                                            # described: zones of volume since the open against normal
qv, qd = np.exp(pk.f("q_cum14", V)[T0:T1]), np.sign(pk.f("q_dir", V)[T0:T1]); ed = [0, .5, 1, 1.5, 2, 3, 5, np.inf]; ZL = ["<0.5x", "0.5-1x", "1-1.5x", "1.5-2x", "2-3x", "3-5x", ">5x"]
for j_, lb in enumerate(ZL):
    u0 = (qv >= ed[j_]) & (qv < ed[j_ + 1])
    for nm, z in (("all", np.ones(len(u0), bool)), ("up since open", qd > 0), ("down since open", qd < 0)):
        g = u0 & z
        for lab in ("M1", "skip", "tie"):
            a, se, pu, n, _ = lean(g, Y[lab][T0:T1]); le.append(dict(zone=lb, subset=nm, label=lab, p_up=pu, lean_pts=a, se=se, t=a / se, n=n, p_down=100 * (ret1[g] < 0).mean(), p_tie=100 * (ret1[g] == 0).mean(), mean_next_bp=ret1[g].mean()))
pd.DataFrame(le).to_csv(RES / "t1_zones.csv", index=False, float_format="%.6g")
print("configs", len(M) + len(sec), "done", round(time.time() - t0), "s")
