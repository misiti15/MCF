"""B12 analyst 3: do the piled stocks do anything beyond the average stock (P5), are pile signals better or worse than the same rule's ordinary ones, and how many rules pile up.
Pile = one rule, one 5-minute bar, >= 50 first signals; ordinary = the same rule's bars with < 10. All moves signed (+ = the rule's way), in %, before costs; t clustered by calendar date.
Usage: MCF_ROOT=.. B12_DATA=.. python t3_stocks.py [fit] (fit = FIT years only, used before the setup finalists were fixed). Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd, lib
COST = .10                                              # rough stock round trip in %, not measured here
E, B = lib.load(); R = lib.rules(); SIDE = np.array([r["side"] for r in R]); OUT = []; PER = {"FIT+CHECK": ("FIT", "CHECK"), "FIT": ("FIT",), "CHECK": ("CHECK",), "RECENT": ("RECENT",)}
FIT = sys.argv[1:] == ["fit"]; MAIN = ("FIT",) if FIT else lib.MAIN; TOP = "FIT" if FIT else "FIT+CHECK"
if FIT: PER = {"FIT": ("FIT",)}
def put(part, name, per, r, **k): OUT.append(dict(part=part, name=name, period=per, **{c: r.get(c) for c in ("mean", "se", "t", "p", "lo", "hi", "days", "n", "wo_best", "best_share")}, **k))

# (a) P5, exactly the shared helper
for grp in (MAIN,) if FIT else (MAIN, ("RECENT",)):
    V = lib.events(E, periods=grp); mem = lib.members(V, E); assert all(len(m) >= 50 for m in mem)
    for lag, nm in ((1, "P5 from the next close"), (0, "P5 from the signal close (bounce in it)")):
        x = lib.stock_excess(V, mem, lag)
        for p, inc in PER.items():
            k = V.period.isin(inc).to_numpy()
            if k.any() and set(inc) <= set(grp): put("a", nm, p, lib.day_mean(x[k], V.date[k]), missing=int(np.isnan(x[k]).sum()))
print("P5 done", flush=True)

# every first signal with its size N, the average stock's and SPY's move over the same 60 minutes
fr = []
for rg in ("old",) if FIT else ("old", "new"):
    z = np.load(lib.DATA / f"fires_{rg}.npz"); F = pd.DataFrame({k: z[k] for k in ("s", "day", "bar", "sym", "f60")}); T = lib.bars(rg)[["day", "bar", "date", "period", "minute", "all_f60"]]
    F = F.merge(T, on=["day", "bar"], how="inner"); F = F[F.period.isin(MAIN + (() if FIT else ("RECENT",)))]; F["N"] = F.groupby(["s", "day", "bar"]).sym.transform("size"); fr.append(F.assign(rg=rg))
F = pd.concat(fr, ignore_index=True); F["side"] = SIDE[F.s]; F["f60"] = F.f60.astype(np.float64)
F = F.merge(E[E.n >= 50][["rg", "s", "day", "bar", "kind"]], on=["rg", "s", "day", "bar"], how="left"); E = E[E.period.isin(F.period.unique())]; assert (F.kind.notna() == (F.N >= 50)).all(); print("signals", len(F), F.period.value_counts().to_dict(), flush=True)
# g60 = the move from the next 5-minute close (free of signal-bar bounce)
F["g60"] = np.nan; F["all_g60"] = np.nan
for rg in F.rg.unique():
    c = np.load(lib.DATA / f"close5_{rg}.npy", mmap_mode="r"); z = np.load(lib.DATA / f"close5_{rg}_meta.npz"); k = np.flatnonzero((F.rg == rg) & (F.minute <= lib.LASTPILE)); r = np.searchsorted(z["days"], F.day.to_numpy()[k]); b = F.bar.to_numpy()[k].astype(int); y = F.sym.to_numpy()[k]
    G = np.full((len(z["days"]), 61), np.nan)
    for d in range(len(z["days"])):
        w = np.asarray(c[d]); f = (w[13:74] / w[1:62] - 1) * 100; j = r == d; G[d] = np.nanmean(f[:, z["adv"][d] >= 20e6], axis=1) if (z["adv"][d] >= 20e6).any() else np.nan; F.loc[k[j], "g60"] = f[b[j], y[j]]
    F.loc[k, "all_g60"] = G[r, b]

# (c) who piles up, how much of all signals
for p, inc in PER.items():
    g = F[F.period.isin(inc)]; q = g[g.N >= 50]; f = q[q.kind == "fresh"]; per = q.groupby("s").size() / g.groupby("s").size().reindex(q.s.unique())
    OUT.append(dict(part="c", name="piles", period=p, signals=len(g), rules_with_signal=g.s.nunique(), rules_pile=q.s.nunique(), rules_fresh=f.s.nunique(), rules_ge5_pile_days=int((q.groupby("s").date.nunique() >= 5).sum()), rules_no_pile=343 - q.s.nunique(), piles=len(q.drop_duplicates(["s", "day", "bar"])), pile_days=q.date.nunique(), days=g.date.nunique(),
        share_pile=len(q) / len(g), share_fresh=len(f) / len(g), share_gate=(q.kind == "gate").sum() / len(g), share_window=(q.kind == "window").sum() / len(g), share_lt10=(g.N < 10).mean(), median_rule_share=per.median(), rules_over_half=int((per > .5).sum())))
allp = F[F.N >= 50].s.nunique(); print("rules that ever pile (all periods)", allp, "fresh", F[F.kind == "fresh"].s.nunique())

# (b) pile against the same rule's ordinary signals
def compare(D, col, weight):
    """mean over piles (weight=pile: each pile counts once; weight=signal: each stock once) of [pile signals minus that rule's own ordinary average in the same period], same rule mix on both sides"""
    D = D[np.isfinite(D[col])]; o = D[D.N < 10]; q = D[D.N >= 50]; a = o.groupby("s")[col].agg(["mean", "size"]); q = q[q.s.map(a["size"]).fillna(0) >= 30]
    if weight == "pile": q = q.groupby(["s", "date", "bar"], as_index=False)[col].mean()
    m = q.s.map(a["mean"]).to_numpy(); d = q[col].to_numpy() - m; W = q.groupby("s").size() / len(q); o = o[o.s.isin(W.index)]; io = -(o.s.map(W) / o.s.map(a["size"])).to_numpy() * (o[col].to_numpy() - o.s.map(a["mean"]).to_numpy())
    r = lib._t(d.mean(), np.r_[(d - d.mean()) / len(d), io], np.r_[q.date.to_numpy(), o.date.to_numpy()]); pr = pd.Series(d).groupby(q.s.to_numpy()).mean(); s = pd.Series(d).groupby(q.date.to_numpy()).sum(); k = q.date.to_numpy() != s.idxmax()
    lv = lib.day_mean(q[col], q.date); od = lib._t(m.mean(), -io, o.date); return r | dict(n=len(q), wo_best=d[k].mean(), days=q.date.nunique()), dict(pile=lv["mean"], pile_lo=lv["lo"], pile_hi=lv["hi"], ordinary=m.mean(), ord_lo=od["lo"], ord_hi=od["hi"], rules=len(pr), rules_worse=int((pr < 0).sum()), diff_in_costs=r["mean"] / COST)
K = F[F.minute <= lib.LASTPILE].copy()
for h, avg in (("f60", "all_f60"), ("g60", "all_g60")): K["tot_" + h] = K.side * K[h]; K["avg_" + h] = K.side * K[avg]; K["rest_" + h] = K["tot_" + h] - K["avg_" + h]
def grid(name, D, per, weight="pile", h="g60"):
    D = D[np.isfinite(D["rest_" + h])]
    for c in ("tot", "avg", "rest"): r, x = compare(D, f"{c}_{h}", weight); put("b", f"{name} | {c}", per, r, **x)
for p, inc in PER.items():
    D = K[K.period.isin(inc)]; grid("all piles, next close", D, p); grid("all piles, next close, each stock once", D, p, "signal"); grid("all piles, signal close", D, p, h="f60"); grid("fresh piles, next close", D[(D.N < 10) | (D.kind == "fresh")], p)
D = K[K.period.isin(MAIN)]; grid("long rules, next close", D[D.side > 0], TOP); grid("short rules, next close", D[D.side < 0], TOP); [grid(f"{k} piles, next close", D[(D.N < 10) | (D.kind == k)], TOP) for k in ("gate", "window")]; print("compare done", flush=True)

# (b2) how much of the basket's move is the index: same 60 minutes from the next close, unsigned
def slope(x, y, dates):
    x, y = np.asarray(x, float), np.asarray(y, float); u = x - x.mean(); b = (u * y).sum() / (u ** 2).sum(); e = y - y.mean() - b * u; r = lib._t(b, u * e / (u ** 2).sum(), dates); return r, 1 - (e ** 2).sum() / ((y - y.mean()) ** 2).sum()
q = K[(K.N >= 50) & np.isfinite(K.g60)]; P = q.groupby(["s", "date", "bar"], as_index=False).agg(period=("period", "first"), minute=("minute", "first"), side=("side", "first"), kind=("kind", "first"), n=("sym", "size"), basket=("g60", "mean"), avg=("all_g60", "first")); P["spy"] = lib.fwd(P.date, P.minute, 60, delay=5) / 100
V = lib.events(E, periods=MAIN + (() if FIT else ("RECENT",))); one = P.assign(o=-P.n).sort_values(["o", "s"]).merge(V[["date", "bar", "side"]], on=["date", "bar", "side"]).drop_duplicates("date")
o = K[(K.N < 10) & np.isfinite(K.g60)].sample(300000, random_state=12); o["spy"] = lib.fwd(o.date, o.minute, 60, delay=5) / 100
for p, inc in PER.items():
    for nm, D, y in (("each pile's basket on SPY", P, "basket"), ("fresh event of the day (largest rule) on SPY", one, "basket"), ("average stock on SPY, same bars", P, "avg"), ("single ordinary signal on SPY (300,000 sampled)", o, "g60")):
        D = D[D.period.isin(inc)]; r, r2 = slope(D.spy, D[y], D.date); put("b2", nm, p, r | dict(n=len(D), days=D.date.nunique()), r2=r2)
    D = P[P.period.isin(inc)]; r, r2 = slope(D.avg, D.basket, D.date); put("b2", "each pile's basket on the average stock", p, r | dict(n=len(D), days=D.date.nunique()), r2=r2)
    D = D.assign(k=np.sign(D.spy) == np.sign(D.basket)); put("b2", "share of piles whose basket moved the same direction as SPY", p, dict(mean=D.k.mean(), n=len(D), days=D.date.nunique()))
O = pd.DataFrame(OUT); O.to_csv("../results/t3_stocks%s.csv" % ("_fit" if FIT else ""), index=False, float_format="%.5g")
pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 400, "display.max_colwidth", 60, "display.float_format", "{:.3f}".format)
for p in ("a", "b", "b2", "c"): print(O[O.part == p].dropna(axis=1, how="all").drop(columns="part").to_string(index=False))
