"""T1 of I5 (PREREG.md; I3's t1.py with the relative-strength lists): each reading alone -> P(next 3-min bar up), walk-forward by month, 2-year backtest bars.
usage: t1.py PACK_DIR RESULTS_DIR SCRATCH_DIR        (PACK_DIR = the main pack, build_rs.py with END=2026-12-24; env DRY=1 = code test on a sample pack, see rslib.py)
Scored here (71 planned configurations; the lists come from the pack's meta.json):
  15 readings x (M1 label, first-minute "bounce" label, changed-closes "tie" label)   Holm over 15 inside each label; queue bar t >= 3.73 on M1 (the 20 x 15 queue bar printed next to it)
   6 reference rows x the same 3 labels                                              counted, outside Holm, cannot make a WEAK
   8 controls, M1 only: ret1, the per-ticker base rate, ctl_own950, ctl_fo, ctl_lr1, ctl_lr5, ctl_lr10, ctl_spy950
  + conditional: the ticker-rate second baseline for every reading that passes Holm (up to 15)  -> t1_over_ticker.csv
Then run t1_ret1.py (over ret1: 15 + 6) and t1_added.py (own-leg tables: 13; described cells).
Every row carries the day-clustered t, the day-and-ticker t and the skill without the best day and without the top 2 days.
Splits of the same predictions (no new fit): 5 time buckets, hindsight SPY day type, 3 name classes, "traded in the bar's last minute" (m_last_z present).
Writes RESULTS/t1_main.csv, t1_time.csv, t1_daytype.csv, t1_nameclass.csv, t1_lastmin.csv, t1_bins.csv, t1_over_ticker.csv, t1_counts.csv; SCRATCH/rows.npz, p_*.npy.
Educational only - not financial advice."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "2")
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L, rslib as RL
PK, RES, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); RES.mkdir(exist_ok=True, parents=True); OUT.mkdir(exist_ok=True, parents=True)
t0 = time.time(); pk = RL.load(PK); V = pk.valid; pos = lambda i: (np.searchsorted(V, i[0]), np.searchsorted(V, i[-1]) + 1)
R15, CAT, REF, CTRL, K = pk.m["rs"], set(pk.m["rs_cat"]), pk.m["rs_ref"], ["ret1", "ticker"] + pk.m["rs_ctl"], 2000; assert len(R15) == 15 and len(CTRL) == 8 and "m_last_z" in pk.m["base"]
F = [(m, pos(a), pos(b)) for m, a, b in pk.folds()]; T0, T1 = F[0][2][0], F[-1][2][1]; it = V[T0:T1]; assert sum(b[1] - b[0] for _, _, b in F) == T1 - T0
for m, a, b in F: assert pk.day[a[1] - 1] < pk.day[b[0]]                         # training ends on an earlier session than the test month
day, tod, sy = pk.day[T0:T1], pk.tod(it), pk.s(it); Y = {"M1": pk.y[V].astype(np.float64)}; sk = pk.skip[V]; Y["skip"] = np.where(np.isfinite(sk), (sk > 0).astype(float), np.nan)
rr_ = pk.ret[1][V]; Y["tie"] = np.where(rr_ != 0, Y["M1"], np.nan); ret1 = pk.ret[1][it]; ud = np.unique(day); _, spy, _ = L.daytype(pk); q = np.quantile(spy[ud], [1 / 3, 2 / 3]); dty = np.digitize(spy, q)[day]
ncl = RL.name_class(pk)[sy]; lastmin = np.isfinite(pk.f("m_last_z", it)).astype(int); QBAR, QBAR300 = 3.73, float(stats.t.isf(.025 / 300, max(len(ud) - 1, 2)))
print("rows valid", len(V), "test", T1 - T0, "test sessions", len(ud), "folds", [(m, len(np.unique(pk.day[a[0]:a[1]]))) for m, a, b in F], "SPY tercile cuts %", q.round(3), flush=True)
print("test rows without first-minute trade", int(np.isnan(Y["skip"][T0:T1]).sum()), "tie share M1", float((ret1 == 0).mean()), "| queue bar t", QBAR, "| 20 x 15 queue bar t", round(QBAR300, 2), flush=True)
np.savez(OUT / "rows.npz", idx=it, day=day.astype(np.int16), tod=tod.astype(np.int8), daytype=dty.astype(np.int8), nameclass=ncl.astype(np.int8), lastmin=lastmin.astype(np.int8), y=Y["M1"][T0:T1].astype(np.float32), y_skip=Y["skip"][T0:T1].astype(np.float32), dates=pk.dates)
# counts fixed in the PREREG (inputs only, no outcome): rs_hilo events on bars without a trade; name-days without a 09:50 anchor
g0 = pk.m["g0"]; fl = np.load(pk.d / "raw_filled.npy", mmap_mode="r")[:, g0:g0 + 121]; hl = np.load(pk.d / "rs_hilo.npy", mmap_mode="r"); d0 = ud.min(); ev = np.isfinite(hl[d0:]) & (np.asarray(hl[d0:]) != 0); un = np.asarray(fl[d0:]) != 0
p9 = np.load(pk.d / "raw_p950.npy", mmap_mode="r")[:, g0]; tr0 = np.isfinite(np.load(pk.d / "raw_c.npy", mmap_mode="r")[:, g0])
cnt = dict(test_sessions=len(ud), rs_hilo_events=int(ev.sum()), rs_hilo_events_on_untraded_bars=int((ev & un).sum()), name_days=int(tr0.sum()), name_days_without_0950_anchor=int((tr0 & ~np.isfinite(p9)).sum()), share_without_anchor=float((tr0 & ~np.isfinite(p9)).sum() / max(tr0.sum(), 1)))
pd.DataFrame([cnt]).to_csv(RES / "t1_counts.csv", index=False); print(cnt, flush=True)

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
    if x[:, 1].std() < 1e-9: return np.nan
    for _ in range(25):
        q_ = L.sig(x @ w); st = np.linalg.solve((x * (q_ * (1 - q_))[:, None]).T @ x, x.T @ (y - q_)); w += st
        if abs(st).max() < 1e-8: break
    return w[1]
SPLITS = (("time", tod, L.TOD), ("spy_day", dty, ["down third", "middle third", "up third"]), ("name_class", ncl, RL.NC), ("last_minute", lastmin, ["no trade in the bar's last minute", "traded in the bar's last minute"]))
def score(p, b0, y, tag):
    k = np.isfinite(y); p, b0, y, d, tk = p[k], b0[k], y[k], day[k], sy[k]; (B, G), (B0, G0) = L.bl(p, y), L.bl(b0, y); s = L.skill(B, B0, d); g = L.skill(G, G0, d)
    r = dict(tag, brier_skill=s["skill"], lo=s["lo"], hi=s["hi"], t=s["t"], p2=2 * stats.t.sf(abs(s["t"]), max(s["days"] - 1, 1)), **RL.robust(B0 - B, B0, d, tk), ll_skill=g["skill"], ll_lo=g["lo"], ll_hi=g["hi"], wo_best_day=s["wo_best_day"], best_day_share=s["best_day_share"], days_better=s["days_better"], n=s["n"], days=s["days"],
             base_oos=y.mean(), hit=((p > .5) == y).mean(), hit_majority=((b0 > .5) == y).mean(), share_guess_up=(p > .5).mean(), ece=L.ece(p, y), ece_base=L.ece(b0, y), calib_slope=calib(p, y), p_sd=p.std())
    sp = []
    for nm, z, lab in SPLITS:
        z = z[k]
        for j, lb in enumerate(lab):
            u = z == j
            if u.sum() < 2: continue
            a, e = L.skill(B[u], B0[u], d[u]), L.skill(G[u], G0[u], d[u]); sp.append(dict(tag, split=nm, bucket=lb, brier_skill=a["skill"], lo=a["lo"], hi=a["hi"], t=a["t"], **RL.robust((B0 - B)[u], B0[u], d[u], tk[u]), ll_skill=e["skill"], n=a["n"], days=a["days"], wo_best_day=a["wo_best_day"], best_day_share=a["best_day_share"], p_up=y[u].mean(), p_up_model=p[u].mean()))
    return r, sp
def lean(mask, y):
    """realised P(up) in mask minus the overall rate, points, day-clustered"""
    k = np.isfinite(y); m, y_, d = mask[k], y[k], day[k]; D = pk.day.max() + 1; f = lambda u: (np.bincount(d, u * y_, D), np.bincount(d, u, D)); a, n = f(m.astype(float)); A, N = f(np.ones(len(d))); r, R = a.sum() / max(n.sum(), 1), A.sum() / N.sum()
    e = (a - r * n) / max(n.sum(), 1) - (A - R * N) / N.sum(); G = (N > 0).sum(); return 100 * (r - R), 100 * np.sqrt((e ** 2).sum() * G / max(G - 1, 1)), 100 * r, int(n.sum()), e

main, spl, bins, P, C, X = [], [], [], {}, {}, {}
KIND = {**{v: "reading" for v in R15}, **{v: "reference" for v in REF}, **{v: "control" for v in CTRL}}
for v in R15 + REF + CTRL:
    x = pk.s(V) if v == "ticker" else pk.f(v, V)
    for lab in (("M1",) if v in CTRL else ("M1", "skip", "tie")):
        p, b0, c = fit(x, Y[lab], v in CAT, v == "ticker"); r, s = score(p, b0, Y[lab][T0:T1], dict(variant=v, label=lab, kind=KIND[v])); main.append(r); spl += s; np.save(OUT / f"p_{v}_{lab}.npy", p.astype(np.float32)); np.save(OUT / f"base_{lab}.npy", b0.astype(np.float32))
        if lab == "M1":
            P[v] = p; B0 = b0
            if v != "ticker":
                xt = x[T0:T1]; ys = Y["skip"][T0:T1]; yt = Y["M1"][T0:T1]; ks = np.isfinite(ys); mS = ys[ks].mean()
                for j in np.unique(c):
                    u = c == j; w = np.isfinite(xt[u]); l_, se, pu, n, _ = lean(u, yt)
                    bins.append(dict(variant=v, bin=int(j), missing=bool(not w.any()), x_mean=float(xt[u][w].mean()) if w.any() else np.nan, n=n, p_up_model=100 * p[u].mean(), p_up_real=pu, lean_pts=l_, lean_se=se, p_down_real=100 * (ret1[u] < 0).mean(), p_tie=100 * (ret1[u] == 0).mean(), mean_next_bp=float(ret1[u].mean()), p_up_firstmin_label=100 * ys[u & ks].mean() if (u & ks).any() else np.nan, lean_firstmin_pts=100 * (ys[u & ks].mean() - mS) if (u & ks).any() else np.nan))
        print(f"{v:13s} {lab:5s} " + ("ran (DRY)" if RL.DRY else f"skill {r['brier_skill']:+.4f}% [{r['lo']:+.4f},{r['hi']:+.4f}] t {r['t']:+.2f} 2way {r['t_day_ticker']:+.2f} ll {r['ll_skill']:+.4f} wo1 {r['wo_best_day']:+.4f} wo2 {r['wo_top2_days']:+.4f} hit {r['hit']:.4f}/{r['hit_majority']:.4f} slope {r['calib_slope']:.2f}") + f" {time.time()-t0:.0f}s", flush=True)
M = pd.DataFrame(main)
for lab in ("M1", "skip", "tie"): k = (M.kind == "reading") & (M.label == lab); assert k.sum() == 15; M.loc[k, "p_holm"] = RL.holm(M.loc[k, "p2"].to_numpy(), 15)       # Holm over the 15 readings, inside each label
M["pass_holm"] = (M.p_holm < .05) & (M.brier_skill > 0); k = (M.kind == "reading") & (M.label == "M1"); M["pass_queue_bar"] = k & (M.t >= QBAR); M["pass_queue_bar_20x15"] = k & (M.t >= QBAR300); M.to_csv(RES / "t1_main.csv", index=False, float_format="%.6g"); S = pd.DataFrame(spl)
for nm, f in (("time", "t1_time.csv"), ("spy_day", "t1_daytype.csv"), ("name_class", "t1_nameclass.csv"), ("last_minute", "t1_lastmin.csv")): S[S.split == nm].to_csv(RES / f, index=False, float_format="%.6g")
pd.DataFrame(bins).to_csv(RES / "t1_bins.csv", index=False, float_format="%.6g")
sec = []; y = Y["M1"][T0:T1]                                                    # second baseline: does the reading add to the ticker's own up-rate? (conditional: Holm passers only)
for v in (R15[:1] if RL.DRY else M[M.pass_holm & (M.label == "M1")].variant):          # DRY: one made-up passer, only to run this code path
    p = L.sig(L.logit(P["ticker"]) + L.logit(P[v]) - L.logit(B0)); r, _ = score(p, P["ticker"], y, dict(variant=v, label="M1", kind="over ticker rate")); sec.append(r); np.save(OUT / f"p2_{v}_M1.npy", p.astype(np.float32))
pd.DataFrame(sec).to_csv(RES / "t1_over_ticker.csv", index=False, float_format="%.6g")
if not RL.DRY:
    pd.set_option("display.width", 250); print(M[M.label == "M1"][["variant", "kind", "brier_skill", "lo", "hi", "t", "t_day_ticker", "wo_best_day", "wo_top2_days", "p_holm", "pass_holm", "pass_queue_bar", "pass_queue_bar_20x15"]].round(5).to_string())
print("configs", len(M) + len(sec), "(71 planned + ticker baselines", len(sec), ") done", round(time.time() - t0), "s")
