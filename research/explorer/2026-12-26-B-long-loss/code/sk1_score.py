"""B15 skeptic 1: per-lot match with lots.pkl, own P1-P8 (exact whole-day sign flips: all 2^17 patterns), stress readings of P5, 20 lots by hand from raw files. No import of build.py / lib15.py. Source: Live.
Educational only - not financial advice."""
import os, sqlite3
from itertools import product
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import t as TD
B = os.environ["B15"]; RES = Path(__file__).parents[1] / "results"; pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50); SENS = ["2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16", "2026-11-27", "2026-12-24"]; TR = ["2026-12-02", "2026-12-15"]
m = pd.read_pickle(B + "/sk1_lots.pkl"); o = pd.read_pickle(B + "/lots.pkl"); o["acct"] = o.account.map(lambda a: a if a == "mcf-data" else "mcf-data-" + a)
j = m.merge(o, on=["acct", "id"], how="outer", suffixes=("", "_o"), indicator=True); print("lot match", j._merge.value_counts().to_dict(), "split flag equal", (j.ok == j.split_ok).mean()); g = j[j.ok & j.split_ok]; C = []
for a, b in (("net", "r"), ("gross", "gross"), ("market", "market"), ("group", "group"), ("pick", "pick"), ("fill", "fill"), ("cost", "cost"), ("beta", "beta"), ("ret_sim", "ret_sim")):
    bb = b + "_o" if b + "_o" in g else b; e = (g[a] - g[bb]).abs(); C.append(dict(part=a, lots=len(g), within_1e6=(e < 1e-6).mean(), within_001=(e < .001).mean(), max_diff=e.max(), mean_mine=g[a].mean(), mean_theirs=g[bb].mean()))
C = pd.DataFrame(C); C.to_csv(RES / "sk1_match.csv", index=False); print(C.to_string())
u = m[m.ok].copy(); u["arena"] = u.day >= "2026-12-02"; u["mg"] = u.market + u.group; u["pg"] = u.pick + u.group; u["fx"] = u["fill"]
SG = np.array(list(product([1., -1.], repeat=16)))
def flip(s):
    s = np.asarray(s, float); k = len(s)
    if k <= 17: G = np.unique(SG[:, :k - 1], axis=0) if k < 17 else SG; v = np.abs(s[0] + G @ s[1:]); return (v >= abs(s.sum()) - 1e-9).mean()
    v = np.abs(np.random.default_rng(1).choice([-1., 1.], (50000, k)) @ s); return (1 + (v >= abs(s.sum()) - 1e-9).sum()) / 50001
def S(q, c):
    d = q.groupby("day")[c].agg(["sum", "count", "mean"]); T, n = d["sum"].sum(), d["count"].sum(); b = d["sum"].idxmax(); w = d["sum"].idxmin(); k = len(d); se = np.sqrt(((d["sum"] - T / n * d["count"]) ** 2).sum() * k / (k - 1)) / n
    return dict(n=n, days=k, avg=T / n, wo_best=(T - d["sum"][b]) / (n - d["count"][b]), share=d["sum"][b] / T if T > 0 else np.nan, day_t=d["mean"].mean() / d["mean"].std() * k ** .5, wo_worst=(T - d["sum"][w]) / (n - d["count"][w]), neg_days=int((d["sum"] < 0).sum()), se=se, p=flip(d["sum"]))
def two(A, P): a, p = S(A, "net"), S(P, "net"); se = np.hypot(a["se"], p["se"]); d = a["avg"] - p["avg"]; df = a["days"] + p["days"] - 2; return d, se, 2 * TD.sf(abs(d / se), df)
def same(A, P):
    a, p = (q.groupby("strategy").net.agg(["mean", "size"]) for q in (A, P)); z = a.join(p, lsuffix="a", rsuffix="p", how="inner"); z = z[(z.sizea >= 10) & (z.sizep >= 10)]; h = z.sizea * z.sizep / (z.sizea + z.sizep); h /= h.sum(); d = z.meana - z.meanp; v = 0
    for q, k in ((A, "a"), (P, "p")): q = q[q.strategy.isin(z.index)]; e = (q.net - q.strategy.map(z["mean" + k])) * q.strategy.map(h / z["size" + k]); e = e.groupby(q.day).sum(); v += (e ** 2).sum() * len(e) / (len(e) - 1); df = 0 if k == "a" else df; df += len(e)
    t = (d * h).sum() / v ** .5; return (d * h).sum(), v ** .5, 2 * TD.sf(abs(t), df - 2), len(z), int((d < 0).sum())
A, P = u[u.arena & (u.side == 1)], u[~u.arena & (u.side == 1)]; AS, PS = A[~A.day.isin(SENS)], P[~P.day.isin(SENS)]; R = []
for k, c in (("P1", "net"), ("P2", "market"), ("P3", "group"), ("P4", "pick"), ("P5", "trading")): R.append(dict(test=k, **S(A, c), sens=S(AS, c)["avg"], sens_p=S(AS, c)["p"], loss_share=A[c].mean() / A.net.mean()))
d = two(A, P); ds = two(AS, PS); R.append(dict(test="P6", avg=d[0], se=d[1], p=d[2], sens=ds[0], sens_p=ds[2])); H = u[u.arena & (u.side == -1)]; v = A.groupby("day").pick.sum() / len(A) - H.groupby("day").pick.sum() / len(H); R.append(dict(test="P7", avg=v.sum(), days=len(v), p=flip(v))); e8 = same(A, P); s8 = same(AS, PS); R.append(dict(test="P8", avg=e8[0], se=e8[1], p=e8[2], n=e8[3], neg_days=e8[4], sens=s8[0], sens_p=s8[2])); print("P8 no 11-25", same(A, P[P.day != "2026-11-25"]))
R = pd.DataFrame(R); od = np.argsort(R.p.to_numpy()); q = np.empty(8); q[od] = np.minimum(1, np.maximum.accumulate(R.p.to_numpy()[od] * np.arange(8, 0, -1))); R["holm"] = q; T = pd.read_csv(RES / "a1_primary.csv"); R["a1_avg"], R["a1_p"], R["a1_holm"] = T.avg, T.p, T.p_holm; R.to_csv(RES / "sk1_primary.csv", index=False); print(R.round(4).to_string())
Q = {"ARENA long": A, "PRE long": P, "ARENA short": H, "PRE short": u[~u.arena & (u.side == -1)], "ARENA long, no cut lots": A[A.cut == 0], "ARENA long, no 12-02/12-15": A[~A.day.isin(TR)], "ARENA short, no 12-02/12-15": H[~H.day.isin(TR)], "ARENA long, no Gen": A[A.acct != "mcf-data-gen"], "ARENA long, stale 0": A[(A.stale == 0) & (A.cut == 0)]}; O = []
for nm, qq in Q.items():
    for c in ("net", "market", "group", "mg", "pick", "pg", "fill", "cost", "trading", "trading_mid", "trading_x1", "pick_x1", "pick_alt", "group_alt"): O.append(dict(group=nm, part=c, **S(qq, c)))
O = pd.DataFrame(O); O.to_csv(RES / "sk1_stress.csv", index=False); print(O.round(4).to_string()); print("cut lots", u.groupby(["day", "side"]).cut.sum().loc[lambda s: s > 0].to_dict(), "| last-bar staleness at exit, minutes q50/90/99", u[u.cut == 0].stale.quantile([.5, .9, .99]).tolist())
# mix split: stayers' within / mix, joined and left against the pooled PRE mean of stayers
a, p = (qq.groupby("strategy").net.agg(["mean", "size"]) for qq in (A, P)); st = a.index.intersection(p.index); print("setups stay/join/left", len(st), len(a) - len(st), len(p) - len(st)); print("left", S(P[~P.strategy.isin(st)], "net"), "\njoined", S(A[~A.strategy.isin(st)], "net"), "\nstay PRE", S(P[P.strategy.isin(st)], "net"), "\nstay ARENA", S(A[A.strategy.isin(st)], "net")); w = a["size"] / len(A); print("within (ARENA weights)", ((a["mean"] - p["mean"])[st] * w[st]).sum())
wd = A.groupby("day").net.sum().sort_values(); print("worst days", wd.head(4).round(1).to_dict(), "net without 12-10/12-11", S(A[~A.day.isin(["2026-12-10", "2026-12-11"])], "net")); print("group w/o 12-11", S(A[A.day != "2026-12-11"], "group"))
# joint day resampling: how firm is 'trading >= half of the loss'?
G = A.groupby("day")[["net", "trading"]].sum(); r = np.random.default_rng(3).integers(0, 17, (20000, 17)); n_, t_ = G.net.to_numpy()[r].sum(1), G.trading.to_numpy()[r].sum(1); print("resamples: net loss", (n_ < 0).mean(), "| net loss and trading >= half", ((n_ < 0) & (t_ <= .5 * n_)).mean())
# 20 lots by hand: raw journal row, raw bar rows
H20 = []; pk = pd.concat([A[A.cut == 0].sample(12, random_state=7), A[A.cut == 1].sample(2, random_state=7), P.sample(6, random_state=7)]).sort_values("day"); op = o.set_index(["acct", "id"])
for r in pk.itertuples():
    c = sqlite3.connect(f"file:{B}/j/{r.acct}.db?mode=ro", uri=True); k = c.execute("select symbol,side,entry_time,exit_time,entry,exit,stop,shares,pnl,pnl_adj from trades where id=?", (r.id,)).fetchone(); b = pd.read_parquet(f"{B}/bars/1min-{r.day}.parquet", filters=[("symbol", "in", [k[0], "SPY"])]); z = {}
    for s in (k[0], "SPY"): f = b[b.symbol == s].sort_values("ts"); z[s] = [f[f.ts + pd.Timedelta("1min") <= pd.Timestamp(tt).tz_convert("UTC")].close.iloc[-1] if (f.ts + pd.Timedelta("1min") <= pd.Timestamp(tt).tz_convert("UTC")).any() else f.open.iloc[0] for tt in k[2:4]]
    D = abs(k[4] - k[6]); gr = k[8] / (D * abs(k[7])); w = k[1] * k[4] / D; own = w * (z[k[0]][1] / z[k[0]][0] - 1); mk = w * r.beta * (z["SPY"][1] / z["SPY"][0] - 1); th = op.loc[(r.acct, r.id)]; H20.append(dict(day=r.day, sym=k[0], cut=r.cut, t0=k[2][11:19], t1=k[3][11:19], entry=k[4], exit=k[5], bar0=z[k[0]][0], bar1=z[k[0]][1], gross=gr, market=mk, fill=gr - own, d_gross=gr - th.gross, d_market=mk - th.market, d_fill=gr - own - th["fill"], net=th.r))
H20 = pd.DataFrame(H20); H20.to_csv(RES / "sk1_hand20.csv", index=False); print(H20.round(4).to_string())
