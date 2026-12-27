"""B17 skeptic 2 (statistics), step 2: attacks on the answer rows and cells, all from sk2_sums.py output (own code). POST HOC. Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd
O = Path(os.environ["SK2"]); RES = Path(__file__).resolve().parents[1] / "results"; pd.set_option("display.width", 230, "display.max_columns", 40, "display.max_rows", 300)
EV = dict(zip(range(17), "random|ORB|day-high|yday-high|coil|1ATR day|10% day|gap3|gap filled|VWAP cross|VWAP stretch|thrust|vol no move|RSI exit|six-bar|news|pullback".split("|")))
Z = {r: dict(np.load(O / f"sums_{r}.npz")) for r in ("old", "new")}; LOOK = 0; out = []
nm = lambda c, z: f"pool: {z['names'][c-400]}" if 400 <= c < 500 else f"random {'long' if c > 500 else 'short'}" if c >= 500 else f"{EV[c//20]} {'up' if c%20//2 else 'down'} {'follow' if c%2 else 'fade'}"
def mi(s, n): N = np.maximum(n.sum(-1), 1); m = s.sum(-1) / N; return m, (s - m[..., None] * n) / N[..., None]
def se(u, L=10):                                                                             # day-clustered with Bartlett lags; L=0 is plain day clustering
    v = (u ** 2).sum(-1)
    for j in range(1, L + 1): v = v + 2 * (1 - j / (L + 1)) * (u[..., j:] * u[..., :-j]).sum(-1)
    return np.sqrt(np.maximum(v, 1e-30))
def boot(T, B, nb=4000, seed=3): g = np.random.default_rng(seed); s = g.integers(0, T, (nb, T // B + 1)); i = ((s[:, :, None] + np.arange(B)) % T).reshape(nb, -1)[:, :T]; return np.stack([np.bincount(r, minlength=T) for r in i]).astype(float)
def kind(z): c = z["cell"]; n = z["n"]; el = (n.sum(1) >= 300) & ((n > 0).sum(1) >= 150); return (c < 400) & el, (c >= 400) & (c < 500) & el
def put(a, **k): global LOOK; LOOK += 1; out.append(dict(test=a, **k))
print("=== 1. answer rows: replicate, weights, blocks, extremes")
for r in ("old", "new"):
    z = Z[r]; ev, po = kind(z); n = z["n"]; T = n.shape[1]; W = {B: boot(T, B) for B in (1, 5, 10, 20)}
    for g, k in (("events", ev), ("pool", po)):
        if not k.any(): continue
        for s in ("50", "100"):
            P = z[f"PH{s}"][k]; nk = n[k]; m, u = mi(P, nk); w = {"cell": (m.mean(), u.mean(0)), "trade": mi(P.sum(0), nk.sum(0))}
            dd = P.sum(0) / np.maximum(nk.sum(0), 1); ok = nk.sum(0) >= 3; mm = dd[ok].mean(); w["day"] = (mm, np.where(ok, dd - mm, 0) / ok.sum())
            for a, (m0, u0) in w.items():
                q = {f"se{B}": (u0 @ W[B].T).std() for B in W}; S = max(q.values()); put("answer", period=r, group=g, stop=s, weight=a, bp=m0, **q, tost_p=0, lo90=m0 - 1.645 * S, hi90=m0 + 1.645 * S, t_vs_plus2=(m0 - 2) / S, t_vs_minus2=(m0 + 2) / S)
            u0 = w["cell"][1]; o = np.argsort(u0); keepx = lambda x: np.delete(np.arange(T), x); j = lambda x: mi(P[:, keepx(x)], nk[:, keepx(x)])[0].mean()
            put("answer extremes", period=r, group=g, stop=s, bp=m.mean(), wo_best=j(o[-1:]), wo_worst=j(o[:1]), wo_best5=j(o[-5:]), wo_worst5=j(o[:5]), wo_both10=j(np.r_[o[:10], o[-10:]]), median_cell=np.median(m), cells_pos=(m > 0).mean(), best_day=z["days"][o[-1]], worst_day=z["days"][o[0]])
d = pd.DataFrame(out); print(d[d.test == "answer"].drop(columns=["test", "tost_p"]).iloc[:, :14].round(2).to_string()); print(d[d.test == "answer extremes"].dropna(axis=1).round(2).to_string())
print("=== 2. MAIN + RECENT pooled, events"); 
for s in ("50", "100"):
    a, b = [], []
    for r in ("old", "new"): z = Z[r]; k = (z["cell"] < 400); m, u = mi(z[f"PH{s}"][k], z["n"][k]); T = u.shape[1]; a.append(m.mean()); b.append(max((u.mean(0) @ boot(T, B).T).std() for B in (1, 5, 10, 20)))
    n1 = np.concatenate([Z[r]["n"][Z[r]["cell"] < 400] for r in ("old", "new")], 1); P1 = np.concatenate([Z[r][f"PH{s}"][Z[r]["cell"] < 400] for r in ("old", "new")], 1); m, u = mi(P1, n1); iv = np.array(b) ** -2.; pm = (np.array(a) * iv).sum() / iv.sum(); ps = iv.sum() ** -.5
    put("pooled", stop=s, bp=pm, se=ps, lo95=pm - 1.96 * ps, hi95=pm + 1.96 * ps, lo_bonf=pm - 2.6 * ps, hi_bonf=pm + 2.6 * ps, one_ratio=m.mean(), one_ratio_t=m.mean() / se(u.mean(0))); print({k: (round(v, 3) if not isinstance(v, str) else v) for k, v in out[-1].items()})
print("=== 3. cell by cell: price part, max-t line; direction (follow-fade)/2; symmetric part (follow+fade)/2; long vs short")
CE = []
for r in ("old", "new"):
    z = Z[r]; ev, po = kind(z); T = z["n"].shape[1]; W = boot(T, 10, 3000)
    for s in ("50", "100"):
        def line(m, u, what, names):
            S = np.maximum(se(u, 0), (u @ W.T).std(1)); t = m / S; mx = np.abs(u @ W.T / S[:, None]).max(0); crit = np.quantile(mx, .95); bad = [f"{names[i]} {m[i]:+.1f} (t {t[i]:.1f})" for i in np.argsort(-np.abs(t))[:4]]; Q = ((u @ W.T / S[:, None]) ** 2).sum(0); q0 = (t ** 2).sum(); tau2 = np.mean(m ** 2 - S ** 2)
            put("cells " + what, period=r, stop=s, tests=len(m), crit=crit, beyond=int((np.abs(t) > crit).sum()), t2=int((np.abs(t) > 1.96).sum()), max_p=float((mx >= np.abs(t).max()).mean()), omnibus_p=float((Q >= q0).mean()), rms_true_bp=np.sign(tau2) * abs(tau2) ** .5, simult_inside2=int(((np.abs(m) + crit * S) < 2).sum()), tost_inside2=int(((np.abs(m) + 1.645 * S) < 2).sum()), median_se=np.median(S), top="; ".join(bad)); return t, S
        k = np.flatnonzero(ev); m, u = mi(z[f"PH{s}"][k], z["n"][k]); N = [nm(c, z) for c in z["cell"][k]]; t, S = line(m, u, "event price", N)
        CE.append(pd.DataFrame(dict(c=z["cell"][k], name=N, period=r, stop=s, side=z["side"][k], bp=m, t=t)))
        assert (z["cell"][k][::2] + 1 == z["cell"][k][1::2]).all(); E2 = [x.rsplit(" ", 1)[0] for x in N[::2]]; line((m[1::2] - m[::2]) / 2, (u[1::2] - u[::2]) / 2, "direction", E2); line((m[1::2] + m[::2]) / 2, (u[1::2] + u[::2]) / 2, "symmetric", E2)
        sd = z["side"][k]; m1 = np.array([m[sd > 0].mean(), m[sd < 0].mean(), m[sd > 0].mean() - m[sd < 0].mean()]); u1 = np.stack([u[sd > 0].mean(0), u[sd < 0].mean(0), u[sd > 0].mean(0) - u[sd < 0].mean(0)]); line(m1, u1, "long / short / L-S", ["long", "short", "L-S"])
        if po.any(): m, u = mi(z[f"PH{s}"][po], z["n"][po]); line(m, u, "pool price", [nm(c, z) for c in z["cell"][po]])
d = pd.DataFrame(out); d = d[d.test.str.startswith("cells")].dropna(axis=1, how="all"); print(d.round(3).to_string())
CE = pd.concat(CE); print("=== 4. does a cell's price part repeat? correlation MAIN vs RECENT over cells")
for s in ("50", "100"):
    pv = CE[CE.stop == s].pivot(index="c", columns="period", values="bp"); rr = pv.corr().iloc[0, 1]; ds = pv.to_numpy(); dirx = (ds[1::2] - ds[::2]) / 2; symx = (ds[1::2] + ds[::2]) / 2; ns = []
    U = {}; 
    for r in ("old", "new"): z = Z[r]; k = z["cell"] < 400; _, u = mi(z[f"PH{s}"][k], z["n"][k]); U[r] = u @ boot(u.shape[1], 10, 3000, 7 if r == "old" else 8).T
    f = lambda A: (A[1::2] - A[::2]) / 2
    for lab, a, b, A, B in (("all 56", ds[:, 1], ds[:, 0], U["old"], U["new"]), ("direction 28", dirx[:, 1], dirx[:, 0], f(U["old"]), f(U["new"]))):
        c0 = np.corrcoef(a, b)[0, 1]; n0 = [np.corrcoef(A[:, i], B[:, i])[0, 1] for i in range(3000)]; put("repeat", stop=s, what=lab, corr=c0, null95=np.quantile(n0, .95), p_one=np.mean(np.array(n0) >= c0), same_sign=np.mean(a * b > 0)); print({k: (round(float(v), 3) if not isinstance(v, str) else v) for k, v in out[-1].items()})
CE.pivot(index=["c", "name", "side"], columns=["period", "stop"], values=["bp", "t"]).round(2).to_csv(RES / "sk2_cells.csv")
print("=== 5. pool: up-day / down-day arithmetic")
z = Z["old"]; ev, po = kind(z); up = z["spy"] > 0; R = []
for c in np.flatnonzero(po): n, P, G = z["n"][c], z["PH100"][c], z["PH50"][c]; R.append(dict(group=nm(z["cell"][c], z)[6:], n=int(n.sum()), up_share=n[up].sum() / n.sum(), up50=G[up].sum() / n[up].sum(), dn50=G[~up].sum() / n[~up].sum(), all50=G.sum() / n.sum(), up100=P[up].sum() / n[up].sum(), dn100=P[~up].sum() / n[~up].sum(), all100=P.sum() / n.sum()))
R = pd.DataFrame(R); print(R.round(2).to_string()); mean = R.mean(numeric_only=True); q = R.up_share; ident = q * R.up100 + (1 - q) * R.dn100 - R.all100; print("means", mean.round(2).to_dict(), "| identity max err", float(ident.abs().max()), "| one common up share would give", round(float((q.mean() * R.up100 + (1 - q.mean()) * R.dn100).mean()), 2), "| covariance term", round(float(((q - q.mean()) * (R.up100 - R.dn100)).mean()), 2)); LOOK += 1; R.to_csv(RES / "sk2_pool_updown.csv", index=False, float_format="%.3f"); w = R.n / R.n.sum(); print("trade weighted up/down pooled:", [round(float(z["PH100"][po][:, k].sum() / z["n"][po][:, k].sum()), 2) for k in (up, ~up)])
pd.DataFrame(out).to_csv(RES / "sk2_answer.csv", index=False, float_format="%.4f"); print("LOOKS", LOOK)
