"""B14 skeptic 2 (statistics), Parts 3 and 4: day-clustered and block ranges for net and gross R, upper bounds, comparator, Live quiet-loud placebo. All POST HOC. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib, warnings
warnings.filterwarnings("ignore"); S = lib.D.parent; e = pd.read_pickle(S / "t3_check_trades.pkl"); assert not e.date.between("2024-11-01", "2025-02-28").any(); out = []
def cl(x, c):
    """trade-weighted mean and its day-clustered / 10-day block SE (delta method)"""
    g = x.groupby("date")[c].agg(["sum", "size"]); a = g["sum"].sum() / g["size"].sum(); r = (g["sum"] - a * g["size"]).to_numpy(); N = g["size"].sum(); s1 = np.sqrt((r @ r) * len(g) / (len(g) - 1)) / N; b = np.add.reduceat(r, np.arange(0, len(r), 10)); return a, s1, np.sqrt((b @ b) * len(b) / (len(b) - 1)) / N
for v, d in e.groupby("ev"):
    for p, x in [("POOLED", d), *d.groupby("per")]:
        for sd, y in (("both", x), ("long", x[x.side == 1]), ("short", x[x.side == -1])):
            for c in ("r", "g", "dif"):
                a, s1, s10 = cl(y, c); s = max(s1, s10); m, t, n = lib.tstat(y.groupby("date")[c].mean()); q = y[c].clip(*y[c].quantile([.01, .99])); T = y.groupby("date")[c].sum(); out.append(dict(event=v, period=p, side=sd, col=c, n=len(y), days=n, tw=a, tw_t_day=a / s1, tw_t_block10=a / s10, lo=a - 1.96 * s, hi=a + 1.96 * s, eq_day=m, day_t=t, median=y[c].median(), wins1=q.mean(), wo_best=(T.sum() - T.max()) / (len(y) - (y.date == T.idxmax()).sum()), best_share=T.max() / T.sum() if T.sum() > 0 else np.nan))
o = pd.DataFrame(out); o.round(4).to_csv(lib.RES / "sk2_trades.csv", index=False); print(o[o.side == "both"].round(3).to_string()); print(o[(o.side != "both") & (o.period == "POOLED")].round(3).to_string()); print(o[(o.event == "A") & (o.side == "short")].round(3).to_string())
# Live: quiet minus loud inside setup, labels shifted by whole days
x = pd.read_pickle(S / "t4_x.pkl"); z = np.load(lib.D / "sig_new.npz", allow_pickle=True); days, tp = z["days"], z["tape"]; pos = {d: i for i, d in enumerate(days)}; x = x[x.slot != "none"].copy(); x["di"] = x.date.map(pos); x["k"] = x.slot.map({s: i for i, s in enumerate(lib.SLOT)}); L = np.sort(x.di.unique()); rk = {d: i for i, d in enumerate(L)}; ri = x.di.map(rk).to_numpy(); kk = x.k.to_numpy()
def wd(y, tape):
    m = np.isin(tape, (0, 2)); a = y[m]; q = tape[m] == 0; c = a.groupby(["setup", "side"]).ngroup().to_numpy(); r = a.r.to_numpy(); K = c.max() + 1; n1, n0 = np.bincount(c[q], minlength=K), np.bincount(c[~q], minlength=K); w = np.nan_to_num(n1 * n0 / (n1 + n0)); D = np.nan_to_num(np.bincount(c[q], r[q], K) / n1 - np.bincount(c[~q], r[~q], K) / n0); return (w * D).sum() / w.sum()
R = []
for nm, k in (("all", np.ones(len(x), bool)), ("long", (x.side == 1).to_numpy()), ("short", (x.side == -1).to_numpy()), ("GEN short", ((x.family == "GEN") & (x.side == -1)).to_numpy()), ("all w/o 11-25", (x.date != "2026-11-25").to_numpy()), ("loud+quiet to 12-01", (x.date <= "2026-12-01").to_numpy())):
    y = x[k]; ob = wd(y, tp[y.di, y.k]); sh = np.array([wd(y, tp[L[(ri[k] + j) % len(L)], kk[k]]) for j in range(1, len(L))]); R.append(dict(cut=nm, lots=len(y), quiet_minus_loud=ob, shifted_mean=sh.mean(), shifted_sd=sh.std(), p=(1 + (abs(sh - sh.mean()) >= abs(ob - sh.mean())).sum()) / (1 + len(sh)), visible80=2.8 * sh.std()))
R = pd.DataFrame(R); print(R.round(3).to_string()); R.round(4).to_csv(lib.RES / "sk2_live.csv", index=False)
q = x[x.tape.isin(["quiet", "loud", "mixed"])]
for t, g in q.groupby("tape"): print(t, "avg R", round(g.r.mean(), 3), "median", round(g.r.median(), 3), "clipped 1/99", round(g.r.clip(*g.r.quantile([.01, .99])).mean(), 3), "top 3 days share of lots", round(g.groupby("date").size().nlargest(3).sum() / len(g), 2), "effective days", round(len(g) ** 2 / (g.groupby("date").size() ** 2).sum(), 1), "of", g.date.nunique())
