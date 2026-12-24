"""B3 task 2 (descriptive, POST HOC detail of the PREREG 'Descriptive only' section, no new config): why is R so concentrated?
2-year screen, FIT days. t2_why.py <score dir> <results dir> <spy 1Min parquet>.  Educational only - not financial advice."""
import json, pickle, sys, warnings
from itertools import permutations
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import rankdata, spearmanr
from common import day_stats
warnings.filterwarnings("ignore")
D, OUT = Path(sys.argv[1]), Path(sys.argv[2])
z = np.load(D / "days.npz"); o = np.argsort(z["days"]); o = o[z["keep"][o]]; dd = z["days"][o]; fit = dd <= "2025-12-31"; o, dd = o[fit], dd[fit]
N, S, C = (z[k][:, o].astype(np.float32) for k in "NSC"); nf = len(dd)
sp = pickle.load(open(D / "specs.pkl", "rb")); side = np.array([s[1]["side"] for s in sp]); geom = np.array([s[4] for s in sp])
f = day_stats(N, S); el = ((f.n >= 60) & (f.days >= 20) & f.n.div(nf).between(1, 40)).to_numpy(); base = el & (f.avg > 0).to_numpy()
i = np.arange(len(N)); bi = np.where(N > 0, S, -np.inf).argmax(1)
f["tpd"] = f.n / f.days; f["eff_ratio"] = f.eff / f.days; f["best_R"] = S[i, bi]; f["best_n"] = N[i, bi]
f["loss_from_best"] = f.best_R / f.n; f["share_gross"] = f.best_R / np.where(S > 0, S, 0).sum(1)
f["top10pct_days_trades"] = -np.sort(-N, 1).cumsum(1)[i, np.maximum(np.ceil(.1 * f.days).astype(int) - 1, 0)] / f.n
f["best_day_trades_x"] = f.best_n / f.tpd; f["ctrl_part_of_best"] = C[i, bi] / f.best_R
f["sig"] = (f.avg / f.t) * np.sqrt(f.eff); f["n_per_eff"] = f.n / f.eff
q = [.05, .1, .25, .5, .75, .9, .95]; J = {"fit_days": nf, "eligible": int(el.sum()), "base": int(base.sum())}
rows = []
cols = ["n", "days", "eff", "eff_ratio", "tpd", "top10pct_days_trades", "share", "share_gross", "loss_from_best", "best_R", "best_day_trades_x", "ctrl_part_of_best", "avg", "wo1", "t", "sig"]
for g, m in (("BASE", base), ("ELIGIBLE", el)):
    for c in cols:
        v = f[c][m].dropna(); rows.append(dict(group=g, stat=c, k=len(v), mean=v.mean(), **{f"p{int(100*x)}": v.quantile(x) for x in q}))
T = pd.DataFrame(rows).round(4); T.to_csv(OUT / "t2_dist.csv", index=False); print(T.to_string())
b = f[base]; J["base_share_ge"] = {str(x): float((b.share >= x).mean()) for x in (.2, .5, 1, 2)}
J["base_wo1_le0"] = float((b.wo1 <= 0).mean()); J["base_t"] = {str(x): int((b.t >= x).sum()) for x in (1, 1.5, 2)}


# (b) rank regression on BASE
def r2(y, X):
    A = np.c_[np.ones(len(y)), X] if X is not None else np.ones((len(y), 1)); e = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]; return 1 - e @ e / ((y - y.mean()) @ (y - y.mean()))


def reg(ff, m, g):
    y = rankdata(ff.share[m]); gg = g[m]; Z = {"t": rankdata(ff.t[m])[:, None], "eff": rankdata(ff.eff[m])[:, None], "exit": np.stack([(gg == x) for x in np.unique(gg)[1:]], 1).astype(float)}
    R = lambda ks: r2(y, np.hstack([Z[k] for k in ks])) if ks else 0.
    sh = dict.fromkeys(Z, 0.)
    for p in permutations(Z):
        for k in range(3): sh[p[k]] += (R(p[:k + 1]) - R(p[:k])) / 6
    return {"full": R(list(Z)), "alone": {k: R([k]) for k in Z}, "last_in": {k: R(list(Z)) - R([a for a in Z if a != k]) for k in Z}, "shapley": sh}


J["rank_reg"] = reg(f, base, geom)
lt, ls = np.log(b.t), np.log(b.share); lb = ls + lt          # log share = log(best day / SE of the total) - log t
J["log_identity"] = {"var_log_share": float(ls.var()), "part_t": float(-np.cov(ls, lt)[0, 1] / ls.var()), "part_best_day_in_SE": float(np.cov(ls, lb)[0, 1] / ls.var()), "best_day_in_SE_quantiles": np.exp(lb).quantile([.1, .5, .9]).tolist(),
                     "rho_best_in_SE_vs_eff": float(spearmanr(lb, b.eff)[0])}
J["by_exit"] = {g: dict(k=int((geom[base] == g).sum()), share=float(b.share[geom[base] == g].median()), t=float(b.t[geom[base] == g].median()), eff=float(b.eff[geom[base] == g].median())) for g in np.unique(geom)}
J["share_by_t"] = {str(k): dict(k=len(v), med=float(v.median()), ge50=float((v >= .5).mean())) for k, v in b.share.groupby(pd.cut(b.t, [0, .25, .5, 1, 1.5, 2, 9]))}
J["share_by_eff"] = {str(k): dict(k=len(v), med=float(v.median()), ge50=float((v >= .5).mean())) for k, v in b.share.groupby(pd.cut(b.eff, [0, 10, 20, 30, 40, 60, 300]))}
xs = day_stats(N[base], (S - C)[base]); J["excess"] = {"avg_pos": int((xs.avg > 0).sum()), "share_med_if_pos": float(xs.share.median()), "share_ge50_if_pos": float((xs.share.dropna() >= .5).mean())}

# best dates; the locked block is filtered out before it is read
import pyarrow.parquet as pq, pyarrow.dataset as ds
sc = pq.read_schema(sys.argv[3]); print(sc.names, sc.pandas_metadata and sc.pandas_metadata.get("index_columns"))
tc = next(c for c in sc.names if str(sc.field(c).type).startswith("timestamp")); tz = sc.field(tc).type.tz
import pyarrow as pa
k = lambda x: pa.scalar(pd.Timestamp(x, tz=tz), type=sc.field(tc).type)
fl = ((ds.field(tc) < k("2024-10-31 23:00")) | (ds.field(tc) >= k("2025-03-01"))) & (ds.field(tc) < k("2026-01-01"))
m1 = ds.dataset(sys.argv[3]).to_table(filter=fl).to_pandas(); m1 = m1 if tc in m1 else m1.rename_axis(tc).reset_index()
et = pd.to_datetime(m1[tc], utc=(tz is not None)); et = et.dt.tz_convert("America/New_York") if tz else et
m1["date"], m1["hm"] = et.dt.strftime("%Y-%m-%d"), et.dt.hour * 100 + et.dt.minute
m1 = m1[(m1.hm >= 930) & (m1.hm < 1600)].sort_values([tc]); assert not m1.date.between("2024-11-01", "2025-02-28").any()
cc = "c" if "c" in m1 else "close"; oc = "o" if "o" in m1 else "open"
spy = pd.DataFrame({"oc": m1.groupby("date")[cc].last() / m1.groupby("date")[oc].first() - 1, "late": m1.groupby("date")[cc].last() / m1[m1.hm <= 949].groupby("date")[cc].last() - 1}) * 100
spy = spy.reindex(dd); print("spy missing", spy.late.isna().sum())
def dates(m):
    r = pd.DataFrame({"specs": np.bincount(bi[m], minlength=nf), "long": np.bincount(bi[m & (side == "long")], minlength=nf), "short": np.bincount(bi[m & (side == "short")], minlength=nf)}, index=dd)
    r["pct"] = 100 * r.specs / m.sum(); return r
A, E = dates(base), dates(el); A["elig_pct"] = E.pct; A["spy_open_close_pct"] = spy.oc; A["spy_0950_close_pct"] = spy.late
A = A.sort_values("specs", ascending=False); A.index.name = "date"; A.round(3).query("specs > 0").to_csv(OUT / "t2_best_dates.csv"); print(A.head(10).round(2).to_string())
J["best_dates"] = {"distinct": int((A.specs > 0).sum()), "top1": float(A.pct.iloc[0]), "top3": float(A.pct.iloc[:3].sum()), "top10": float(A.pct.iloc[:10].sum()), "elig_top10_own": float(E.pct.nlargest(10).sum()), "elig_top10": E.pct.nlargest(10).round(2).to_dict()}
mv = spy.late.to_numpy()[bi]; sg = np.where(side == "long", 1, -1)
for g, m in (("base", base), ("eligible", el)):
    J["best_day_market_" + g] = {"with_side": float((mv * sg > 0)[m].mean()), "with_side_ge_0.3pct": float((mv * sg > .3)[m].mean()), "abs_move_med": float(np.nanmedian(np.abs(mv[m]))), "abs_move_med_all_days": float(np.nanmedian(np.abs(spy.late))), "n_long": int((side[m] == "long").sum()), "n_short": int((side[m] == "short").sum())}
bs = f[base].assign(side=side[base]); J["base_side"] = bs.groupby("side")[["share", "eff", "t"]].median().to_dict()

# day-resampled intervals (5-day blocks, eligibility and BASE redone in each draw)
rng = np.random.default_rng(20261224); P0 = np.flatnonzero((f.n >= 40) & (f.n <= 60 * nf)); Q = []
for _ in range(150):
    ix = ((rng.integers(0, nf, nf // 5 + 1)[:, None] + np.arange(5)) % nf).ravel()[:nf]; g = day_stats(N[P0][:, ix], S[P0][:, ix])
    e = ((g.n >= 60) & (g.days >= 20) & g.n.div(nf).between(1, 40)).to_numpy(); m = e & (g.avg > 0).to_numpy(); r = reg(g, m, geom[P0]) if m.sum() > 50 else None
    Q.append(dict(base=m.sum(), ge50=(g.share[m] >= .5).mean(), med=g.share[m].median(), eff_elig=g.eff[e].median(), ratio_elig=(g.eff / g.days)[e].median(), sig=((g.avg / g.t) * np.sqrt(g.eff))[e].median(), **({"R2_full": r["full"], **{"shap_" + k: v for k, v in r["shapley"].items()}} if r else {})))
Q = pd.DataFrame(Q); J["day_boot_95"] = {c: [float(x) for x in Q[c].quantile([.025, .5, .975])] for c in Q}
json.dump(J, open(OUT / "t2_why.json", "w"), indent=1); print(json.dumps(J, indent=1))
