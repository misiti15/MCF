"""B15 PRIMARY: P1-P8 as pre-registered (whole-day sign flips P1-P5, P7; day-clustered t with days-2 df P6, P8; Holm over 8), main-cause checks, then S1 split table. Source: Live.
P7 day value = day's long pick total / all ARENA long lots - day's short pick total / all ARENA short lots (plan critic's wording, fixed before scoring).
Educational only - not financial advice."""
import numpy as np, pandas as pd
from scipy import stats
import lib15
from lib15 import stat, flip_p, holm
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
x = lib15.load(); x["mkt_grp"] = x.market + x.group; A = x[x.arena & (x.side == 1)]; P = x[~x.arena & (x.side == 1)]; SENS = lib15.EXCL; NM = [("P1", "r"), ("P2", "market"), ("P3", "group"), ("P4", "pick"), ("P5", "trading")]
def worst(q, c): s = q.groupby("date")[c].sum(); d = s.idxmin(); return d, q[q.date != d][c].mean()
def diff(a, p):
    sa, sp = stat(a.r, a.date), stat(p.r, p.date); d = sa["avg"] - sp["avg"]; se = np.hypot(sa["se"], sp["se"]); df = sa["days"] + sp["days"] - 2; return dict(n=sa["n"] + sp["n"], days=df + 2, avg=d, se=se, t=d / se, df=df, p=2 * stats.t.sf(abs(d / se), df))
def same(a, p, k=10):
    na, np_ = a.groupby("setup").size(), p.groupby("setup").size(); s = na.index[na >= k].intersection(np_.index[np_ >= k]); h = 1 / (1 / na[s] + 1 / np_[s]); h = h / h.sum(); a, p = a[a.setup.isin(s)], p[p.setup.isin(s)]; ma, mp = a.groupby("setup").r.mean(), p.groupby("setup").r.mean(); d = float(((ma - mp)[s] * h).sum()); v = 0
    for q, m, n in ((a, ma, na), (p, mp, np_)): e = ((q.r - q.setup.map(m)) * q.setup.map(h / n[s])).groupby(q.date).sum(); v += (e ** 2).sum() * len(e) / (len(e) - 1)
    df = a.date.nunique() + p.date.nunique() - 2; t = d / v ** .5; by = pd.DataFrame(dict(n_pre=np_[s], n_arena=na[s], pre=mp[s], arena=ma[s], weight=h)); by["diff"] = by.arena - by.pre; return dict(n=len(a) + len(p), days=df + 2, avg=d, se=v ** .5, t=t, df=df, p=2 * stats.t.sf(abs(t), df), setups=len(s), setups_worse=int((by["diff"] < 0).sum())), by
def p7(q):
    L, H = q[q.side == 1], q[q.side == -1]; l, h = L.groupby("date").pick.sum(), H.groupby("date").pick.sum(); d = l.index.intersection(h.index); v = l[d] / len(L[L.date.isin(d)]) - h[d] / len(H[H.date.isin(d)]); return v
R = []; NET = A.r.mean(); As = A[~A.date.isin(SENS)]
for k, c in NM:
    s = stat(A[c], A.date); wd, ww = worst(A, c); z = stat(As[c], As.date); pr = stat(P[c], P.date); R.append(dict(test=k, what=c, **s, p=flip_p(A[c], A.date), share_of_loss=s["avg"] / NET, worst_day=wd, wo_worst=ww, sens_days=z["days"], sens_n=z["n"], sens_avg=z["avg"], sens_p=flip_p(As[c], As.date), sens_share=z["avg"] / As.r.mean(), clip3=A[c].clip(-3, 3).mean(), neg_days=int((A.groupby("date")[c].sum() < 0).sum()), pre_avg=pr["avg"], pre_day_t=pr["day_t"]))
d6 = diff(A, P); R.append(dict(test="P6", what="net ARENA minus PRE", **d6, sens_avg=diff(As, P[~P.date.isin(SENS)])["avg"], sens_p=diff(As, P[~P.date.isin(SENS)])["p"]))
V = p7(x[x.arena]); Vs = p7(x[x.arena & ~x.date.isin(SENS)]); R.append(dict(test="P7", what="pick long minus short", n=int(x.arena.sum()), days=len(V), avg=V.sum(), se=(len(V) * V.var()) ** .5, t=V.sum() / (len(V) * V.var()) ** .5, p=flip_p(V.values, V.index), worst_day=V.idxmin(), wo_worst=V.drop(V.idxmin()).sum(), sens_avg=Vs.sum(), sens_p=flip_p(Vs.values, Vs.index)))
d8, by = same(A, P); d8s, _ = same(As, P[~P.date.isin(SENS)]); R.append(dict(test="P8", what="same setup, ARENA minus PRE", **d8, sens_avg=d8s["avg"], sens_p=d8s["p"]))
o = pd.DataFrame(R); o["p_holm"] = holm(o.p); part = o.test.isin(["P2", "P3", "P4", "P5"]); o["main_cause"] = np.where(part, (o.avg < 0) & (o.p_holm < .05) & (o.share_of_loss >= .5) & (o.wo_worst < 0) & (o.sens_avg < 0), None)
o.to_csv(lib15.RES / "a1_primary.csv", index=False); by.sort_values("weight", ascending=False).to_csv(lib15.RES / "a1_primary_p8_setups.csv"); print(o.set_index("test").T.to_string()); print("P8 n worse", d8["setups_worse"], "of", d8["setups"])
# P6 / P8 sensitivity and the parts' own change (described only)
P0 = P[P.date != "2026-11-25"]; print("P6 no 11-25", diff(A, P0)); print("P8 no 11-25", same(A, P0)[0]); c6 = []
for c in ("r", "market", "group", "mkt_grp", "pick", "fill", "cost", "trading"): c6.append(dict(part=c, **diff(A.assign(r=A[c]), P.assign(r=P[c]))))
c6 = pd.DataFrame(c6); c6.to_csv(lib15.RES / "a1_change_by_part.csv", index=False); print(c6.round(4).to_string())
# S1 table
S1 = []; PT = ["r", "gross", "market", "group", "mkt_grp", "pick", "state", "trigger", "fill", "cost", "trading"]
for sd, sn in ((1, "long"), (-1, "short")):
    for nm, m in (("PRE", ~x.arena), ("PRE no 11-25", ~x.arena & (x.date != "2026-11-25")), ("ARENA", x.arena), ("all", x.arena | True)):
        q = x[(x.side == sd) & m]
        for c in PT: S1.append(dict(side=sn, period=nm, part=c, **stat(q[c], q.date), clip3=q[c].clip(-3, 3).mean(), share_of_net=q[c].mean() / q.r.mean()))
S1 = pd.DataFrame(S1); S1.to_csv(lib15.RES / "a1_s1_split.csv", index=False); print(S1.round(4).to_string()); D = x[x.side == 1].groupby("date")[["r", "market", "group", "pick", "trading"]].agg("sum"); D["n"] = x[x.side == 1].groupby("date").size(); D.round(3).to_csv(lib15.RES / "a1_days_long.csv"); print(D[D.index >= "2026-12-02"].round(1).to_string())
f = lib15.RES / "a1_exit1_lots.csv"
if f.exists():
    y = x.merge(pd.read_csv(f), on="lot"); E = []
    for sd in (1, -1):
        for nm, m in (("PRE", ~y.arena), ("ARENA", y.arena)):
            q = y[(y.side == sd) & m]
            for c in ("market1", "group1", "pick1", "trading1"): E.append(dict(side=sd, period=nm, part=c, **stat(q[c], q.date), flip_p=flip_p(q[c], q.date), share_of_net=q[c].mean() / q.r.mean()))
    E = pd.DataFrame(E); E.to_csv(lib15.RES / "a1_exit1.csv", index=False); print(E.round(4).to_string())
