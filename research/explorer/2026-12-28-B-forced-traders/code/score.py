"""B19 inference (PREREG.md). python score.py fit | power | check | all | selftest. Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd, lib
from scipy import stats as ss
P = __file__.rsplit("/", 2)[0] + "/results/"; T = ["T1a", "T1b", "T1c", "T1d", "T2", "T3a", "T3b", "T4a", "T4b"]; G = np.random.default_rng(19); TWO = {"T2", "T4a", "T4b"}
def trades(per):
    a = pd.read_parquet(f"{lib.D}/tr1_{per}.parquet"); H = pd.read_csv(P + "halts.csv"); a = a.merge(H[["date", "sym", "ok", "hs_in", "hs_out"]], on=["date", "sym"], how="left"); a = a[(a.role == "control") | (a.ok == True)]
    e = a.role == "event"; a.loc[e, "hs_in"] = a.hs_in.fillna(H.hs_in.mean()); a.loc[e, "hs_out"] = a.hs_out.fillna(H.hs_out.mean()); a.loc[~e, ["hs_in", "hs_out"]] = np.nan; c = 100 / a.px; a["cost"] = np.maximum((1 + c) * np.where(a.q < 60, 1.4, 1), a.hs_in.fillna(0)) + np.maximum(np.maximum(c, 1), np.nan_to_num(np.where(a.test.isin(["T1a", "T1b"]), a.hs_out, a.hs_in))) + .4 + 2 * a.beta
    return pd.concat([a, pd.read_parquet(f"{lib.D}/tr234_{per}.parquet")], ignore_index=True)
def days(x, t, col="r", etb=None):
    """day table of one test's trades: gross in the story direction, long / short legs (each as the profit of that leg), cost. etb = +1/-1: legs SOLD under that sign only from easy-to-borrow names"""
    x = x[np.isfinite(x[col])]; x = x[(x.side * etb > 0) | x.etb] if etb else x; g = (x.side * x[col]).groupby([x.date, x.side]).mean().unstack(); c = x.cost.groupby([x.date, x.side]).mean().unstack()
    for k in (-1.0, 1.0):
        for z in (g, c):
            if k not in z: z[k] = np.nan
    if t in TWO: g, c = g.dropna(), c.dropna(); m = (g[1.0] + g[-1.0]) / 2; k = (c[1.0] + c[-1.0]) / 2
    else: m = (x.side * x[col]).groupby(x.date).mean(); k = x.cost.groupby(x.date).mean()
    return pd.DataFrame(dict(m=m, cost=k, long=g[1.0], short=g[-1.0], n=x.groupby("date").size())).loc[m.index]
def tt(v): return v.mean() / v.std() * len(v) ** .5
def ct(v, k): m = v.mean(); s = (v - m).groupby(k).sum(); g = len(s); return m / (np.sqrt((s ** 2).sum() * g / (g - 1)) / len(v))
def flip(v):
    v = np.asarray(v, float); n = len(v)
    k = (np.arange(2 ** n)[:, None] >> np.arange(n) & 1).astype(np.int8) * 2 - 1 if n <= 20 else G.choice(np.array([-1, 1], np.int8), (100000, n)); return ((k @ v >= v.sum() - 1e-9).sum() + (n > 20)) / (len(k) + (n > 20))
def evmap(x): return x.drop_duplicates("date").set_index("date").ev
def unit(X, t):
    """main event trades with Q2020-03 set apart"""
    x = X[(X.test == t) & (X.role == "event") & (X.kind == "main")]; return x[x.ev != "Q2020-03"] if t == "T2" else x
def paired(X, t, sg):
    """event minus control, gross, frozen direction"""
    C = X[(X.test == t) & (X.role == "control") & (X.kind == "main")]; x = unit(X, t)
    if t[:2] == "T1": c = (C.side * C.r).groupby(C.hid).mean(); d = x.assign(d=sg * (x.side * x.r - x.hid.map(c))).dropna(subset=["d"]); return d.groupby("date").d.mean()
    f = lambda q: pd.Series({k: days(z, t).m.mean() for k, z in q.groupby("ev")}); d = (sg * (f(x) - f(C))).dropna(); assert len(d) == len(set(x.ev) & set(C.ev)); return d
def row(X, t, sg):
    x = unit(X, t); d = days(x, t); g = sg * d.m; n = g - d.cost; ev = evmap(x).reindex(d.index); tr = sg * x.side * x.r - x.cost; l = days(x, t, "late"); se = days(x, t, etb=sg); o = dict(test=t, sign=int(sg), units=len(d), trades=len(x), move=g.mean(), cost=d.cost.mean(), net=n.mean(), t_gross=tt(g), t_net=tt(n), t_month=ct(g, d.index.str[:7]), p=flip(n))
    o["leg_long"], o["leg_short"] = sg * d.long.mean(), sg * d.short.mean(); o["net_wo_day"] = n.drop(n.idxmax()).mean(); o["net_wo_top2"] = n.sort_values()[:-2].mean(); o["best_day"] = n.idxmax(); o["best_share"] = n.max() / n.sum() if n.sum() > 0 else np.nan; o["net_late"] = (sg * l.m - l.cost).mean(); o["net_etb"] = (sg * se.m - se.cost).mean()
    o["per_trade_net"] = tr.mean(); o["per_trade_t"] = ct(tr, x.date); q = paired(X, t, sg); o["diff"], o["p_diff"], o["n_diff"] = q.mean(), flip(q), len(q); s = n.groupby(ev).mean(); o["ev_pos"] = f"{int((s > 0).sum())}/{len(s)}"; o["net_wo_ev"] = n[ev != s.idxmax()].mean()
    if t[:2] == "T3":
        f = days(X[(X.test == t) & (X.role == "event") & (X.kind == "fake")], t); h = (sg * (d.m - f.m) / 2).dropna(); fo = days(X[(X.test == t) & (X.role == "event") & (X.kind == "fakeonly")], t); fr = days(X[(X.test == t) & (X.role == "friday") & (X.kind == "main")], t); o["H"], o["p_H"], o["fakeonly"], o["friday"] = h.mean(), flip(h), sg * fo.m.mean(), sg * fr.m.mean()
    b = G.integers(0, len(g), (5000, len(g))); o["lo90"], o["hi90"] = np.quantile(g.to_numpy()[b].mean(1), [.05, .95]); return o
def show(R, f): R = pd.DataFrame(R); R.to_csv(f"{P}{f}.csv", index=False, float_format="%.4f"); print(R.set_index("test").T.to_string(float_format=lambda v: f"{v:.3f}")); return R
def fit():
    X = trades("FIT"); R = []
    for t in T:
        sg = np.sign(days(unit(X, t), t).m.mean()); o = row(X, t, sg); o["moves_on"] = bool(abs(o["t_gross"]) >= 1.5 and (t[:2] != "T1" or abs(o["t_month"]) >= 1.5) and o["net"] > 0 and o["net_wo_day"] > 0); R.append(o)
    R = show(R, "fit"); json.dump({a: int(b) for a, b in zip(R.test[R.moves_on], R.sign[R.moves_on])}, open(P + "frozen.json", "w")); print("FROZEN", open(P + "frozen.json").read())
def nunits(t):
    if t[:2] == "T1": H = pd.read_csv(P + "halts.csv"); H = H[(H.per == "CHECK") & H.ok & ((H.mv < 0) == (t in ("T1a", "T1c")))]; return H.date.nunique()
    e = lib.events(); return e[(e.test == t[:len("T3")] if t[:2] in ("T2", "T3") else e.test == t) & (e.role == "event") & (lib.period(e.date) == "CHECK")].date.nunique()
def power():
    X = trades("FIT"); F = json.load(open(P + "frozen.json")); m = max(len([t for t in F if t[:2] != "T4"]), 1); R = []
    for t in T:
        d = days(unit(X, t), t); n = nunits(t); a = .05 / m; q = paired(X, t, 1); z = lambda s, k, al: (ss.t.ppf(1 - al, k - 1) + ss.t.ppf(.8, k - 1)) * s / k ** .5; o = dict(test=t, check_units=n, sd=d.m.std(), cost=d.cost.mean(), needs_net=z(d.m.std(), n, a), needs_move=d.cost.mean() + z(d.m.std(), n, a), needs_diff=z(q.std(), max(len(q) * n // len(d), 3), .05)); o["underpowered"] = o["needs_move"] > 3 * o["cost"]; R.append(o)
    show(R, "power")
def check():
    F = json.load(open(P + "frozen.json"))
    if not F: print("nothing moved on"); return
    X = trades("CHECK"); R = [row(X, t, s) for t, s in F.items()]; q = sorted([i for i in range(len(R)) if R[i]["test"][:2] != "T4"], key=lambda i: R[i]["p"]); c = 0
    for k, i in enumerate(q): c = max(c, min(1, R[i]["p"] * (len(q) - k))); R[i]["holm"] = c
    for o in R:
        t = o["test"]; b = min(o["net"], o["net_wo_day"], o["net_late"], o["net_etb"], o["diff"]) > 0 and o["best_share"] < .5 and (t[:2] != "T1" or (o["per_trade_net"] > 0 and o["per_trade_t"] >= 1)) and (t[:2] != "T3" or o["H"] > 0)
        if t[:2] == "T4": a, z = map(int, o["ev_pos"].split("/")); b = b and a >= 4 and o["net_wo_ev"] > 0
        o["verdict"] = "PASS" if b and t[:2] != "T4" and o["holm"] < .05 and o["p_diff"] < .05 and (t[:2] != "T3" or o["p_H"] < .05) and o["per_trade_net"] > 0 else "PROMISING" if b and o["p"] < .15 else "FAIL"
    show(R, "check")
def all_():
    S = pd.read_csv(P + "fit.csv").set_index("test").sign; X = trades("CHECK"); show([row(X, t, S[t]) for t in T], "check_all")
def selftest():
    a = np.mean([flip(G.normal(0, 1, 30)) < .05 for _ in range(200)]); b = np.mean([flip(G.normal(.6, 1, 30)) < .05 for _ in range(200)]); print("null p<.05", a, "planted .6 sd found", b); assert abs(flip(np.ones(5)) - 1 / 32) < 1e-9
if __name__ == "__main__": {"fit": fit, "power": power, "check": check, "all": all_, "selftest": selftest}[sys.argv[1]]()
