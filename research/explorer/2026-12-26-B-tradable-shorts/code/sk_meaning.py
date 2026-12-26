"""B13 skeptic (meaning): is the plain reading right? POST HOC, description only. Rivals: market direction (average short at the same minute, SPY short with the same exit), volatility match, cost, ETB view, 2022, dispersion.
Tradable basis (nx fill, ETB, STOCK), rules weighted equally, 95% = 5,000 day redraws. Label: one-off 5-minute simulator (E4, B13). Educational only - not financial advice."""
import sys, json
import numpy as np, pandas as pd, lib, build
from scipy.stats import spearmanr
OUT = lib.RES; ROW = []
build._mult_v = np.vectorize(build._mult, otypes=[float])
def spy(rg):
    x, m = build.feats("SPY", rg, False); td = x.tod.to_numpy(np.int64); ds = x.ds.to_numpy(); q = np.flatnonzero(m); code = pd.factorize(ds)[0]; good = np.flatnonzero(td <= 1555)
    last = np.zeros(code.max() + 1, np.int64); last[code[good]] = good; end = last[code]; o, h, l, c = (x[z].to_numpy(float) for z in ("o", "high", "low", "close")); Rv = .25 * x.atr_d.to_numpy(float)[q]; one = np.ones(len(q)); F = []
    for g, (up, dn, tr) in build.GEO.items():
        G, C, K, E = build.path(o, h, l, c, td, end, q, Rv, one, one, up, dn, tr, True); F.append(pd.DataFrame(dict(date=ds[q], tod=td[q], geom=g, s_g=G, s_c=C + (1.4e-4 + 3e-4 * (K == 2)) * E / Rv)))
    F = pd.concat(F); e = c[end[q]]; day = pd.DataFrame(dict(date=ds[q], tod=td[q], down=(o[np.minimum(q + 1, len(o) - 1)] / e - 1) * 1e4)); return F.merge(day, on=["date", "tod"])
def get(rg):
    d = lib.load(rg, allow_old=True); d = d[d.ok & d.stock & d.nx.notna()].merge(spy(rg), on=["date", "tod", "geom"], how="left"); d["per"] = "OLD" if rg == "old" else "RECENT"
    for a in "mv": d[a] = d[a + "_g"] - d[a + "_c"]; d["xg_" + a] = d.nx_g - d[a + "_g"]; d["x_" + a] = d.nx - d[a]
    # cost known at entry (exit by market order, no stop): nx_c itself depends on the outcome (target exits cost nothing, stops cost extra), so filtering on nx_c looks ahead
    u = .01 / d.close + 1e-4; tier = np.where((d.gap.abs() >= 20) | (d.close < 5), 3., 1.); d["pre"] = (tier * u * (build._mult_v(d.tod) + 1) + 1.4e-4) / (d.atrp / 400)
    d["s"] = d.s_g - d.s_c; d["xg_s"] = d.nx_g - d.s_g; d["x_s"] = d.nx - d.s; return d
def ln(tab, per, what, d, cols, min_n=1, B=5000):
    d = d.dropna(subset=cols); p, X, R = lib.rule_boot(d, cols, min_n=min_n, B=B)
    for j, c in enumerate(cols):
        w = d.nx.to_numpy() if c == "nx" else d[c].to_numpy(); k = d.groupby("id").id.transform("size").to_numpy(); s = pd.Series(w / k).groupby(d.date.to_numpy()).sum() / len(R); n = pd.Series(1 / k).groupby(d.date.to_numpy()).sum() / len(R); inf = s - n * p[j]; D = len(s); b = s.idxmax()
        ROW.append(dict(table=tab, period=per, what=what, col=c, rules=len(R), n=len(d), days=D, avg=p[j], lo=np.nanpercentile(X[:, j], 2.5), hi=np.nanpercentile(X[:, j], 97.5), t=p[j] / np.sqrt((inf ** 2).sum() * D / (D - 1)), wo_best=(s.sum() - s[b]) / (1 - n[b]), share=s[b] / s.sum() if s.sum() > 0 else np.nan, best_day=b, rules_pos=int((R[c] > 0).sum())))
new, old = get("new"), get("old"); P = {"OLD": old, "RECENT": new}; T = {k: d[d.etb] for k, d in P.items()}; apr = T["RECENT"].date.between(*lib.APR)
# A rivals
C = ["nx_g", "nx_c", "nx", "m_g", "m", "v_g", "v", "s_g", "s", "xg_m", "x_m", "xg_v", "x_v", "xg_s", "x_s", "down"]
for k, d in T.items(): ln("A rivals", k, "all", d, C)
ln("A rivals", "RECENT", "without 2025-04-03..11", T["RECENT"][~apr], C)
for i in ("POOL1222-158", "POOL1222-067"):
    for k, d in T.items(): ln("A2 survivors", k, i, d[d.id == i], ["nx_g", "nx", "m_g", "v_g", "s_g", "s", "xg_v", "x_v", "x_s"])
# B years and SPY months (month type is hindsight)
for k, d in T.items():
    for y, g in d.groupby(d.date.str[:4]): ln("B years", k, y, g, ["nx_g", "nx", "m_g", "s_g", "xg_v", "x_v", "down"])
    b = pd.read_parquet(lib.DATA / ("5Min_old" if k == "OLD" else "5Min_new") / "SPY.parquet"); t = pd.DatetimeIndex(b.ts); u = b.close.groupby(t.strftime("%Y-%m-%d")).last(); r = u.groupby(u.index.str[:7]).last() / u.groupby(u.index.str[:7]).first() - 1; mt = d.date.str[:7].map(r)
    for a, z in (("SPY month down 3%+", mt <= -.03), ("SPY month -3..+3%", mt.abs() < .03), ("SPY month up 3%+", mt >= .03)):
        if z.any(): ln("B months", k, a + f" ({mt[z].index.size and d.date[z].str[:7].nunique()} months)", d[z], ["nx_g", "nx", "xg_v"])
# C cost
for k, d in T.items():
    for a, z in (("cost at entry <= 0.15R", d.pre <= .15), ("cost at entry <= 0.08R", d.pre <= .08), ("cost at entry <= 0.05R", d.pre <= .05), ("cost at entry > 0.15R", d.pre > .15), ("TRAP: realised cost <= 0.15R (looks ahead)", d.nx_c <= .15)): ln("C cost", k, a, d[z], ["nx_g", "nx_c", "nx", "x_v"])
    d["half"] = d.nx_g - .5 * d.nx_c; ln("C cost", k, "half cost", d, ["half"]); d["pubn"] = d["pub"]; ln("C cost", k, "pub basis (close fill, production cost)", d, ["pubn", "pub_g"])
    for a, z in (("daily range < 3%", d.atrp < 3), ("daily range 3-4.5%", d.atrp.between(3, 4.5)), ("daily range > 4.5%", d.atrp > 4.5)): ln("C volatility", k, a, d[z], ["nx_g", "nx_c", "nx", "xg_v"])
# D today's borrow list
for k, d in P.items():
    ln("D borrow", k, "ETB", d[d.etb], ["nx_g", "nx"]); ln("D borrow", k, "all shares, ETB or not", d, ["nx_g", "nx"]); ln("D borrow", k, "ETB, $500M+ a day", d[d.etb & (d.adv >= 5e8)], ["nx_g", "nx", "xg_v"]); ln("D borrow", k, "ETB, under $95M a day", d[d.etb & (d.adv < 95e6)], ["nx_g", "nx", "xg_v"])
    ln("D borrow", k, "not down 10% at entry", d[d.etb & (d.chg > -10)], ["nx_g", "nx"])
# E mirror long: exits with equal target and stop, arithmetic only (long gross = - short gross)
for k, d in T.items(): z = d[d.geom.isin(["t1s1", "t05s05"])].copy(); z["long"] = -z.nx_g - z.nx_c; ln("E mirror long", k, "t1s1 + t05s05 rules", z, ["nx_g", "nx", "long"])
R = pd.DataFrame(ROW)
# F do single rules carry anything lasting? rank links and true spread
def per(d, c): return d.dropna(subset=[c]).groupby("id")[c].mean()
F = []; o, n = T["OLD"], T["RECENT"]; cuts = {"OLD 2021-22 vs 2023-24": (o[o.date < "2023"], o[o.date >= "2023"]), "RECENT FIT vs VALID": (n[n.date < "2026"], n[n.date >= "2026"]), "RECENT vs OLD": (n, o), "RECENT without April vs OLD": (n[~n.date.between(*lib.APR)], o)}
for w, (a, b) in cuts.items():
    for c in ("nx_g", "nx", "nx_c", "xg_m", "x_m", "xg_v", "x_v"):
        x, y = per(a, c), per(b, c); i = x.index[(a.groupby("id").size().reindex(x.index) >= 60)].intersection(y.index[(b.groupby("id").size().reindex(y.index) >= 60)]); top = x[i].nlargest(len(i) // 4).index
        F.append(dict(link=w, col=c, rules=len(i), rho=spearmanr(x[i], y[i])[0], top_quarter_later=y[top].mean(), rest_later=y[i.difference(top)].mean()))
for k, d in T.items():
    for c in ("nx_g", "nx", "xg_v", "x_v"):
        q = d.dropna(subset=[c]); _, _, r = lib.rule_boot(q, [c], min_n=60, B=2); tb = lib.table(q[q.id.isin(r.index)], c); se = tb.avg / tb.t; F.append(dict(link=f"spread of rule averages, {k}", col=c, rules=len(r), sd=tb.avg.std(), noise_sd=float(np.sqrt((se ** 2).mean())), true_sd=float(np.sqrt(max(tb.avg.var() - (se ** 2).mean(), 0)))))
F = pd.DataFrame(F)
# G day link with SPY, stock against fund fade, bunching, missing names
G = {}
for k, d in T.items():
    z = d.dropna(subset=["s_g", "m_g"]); Z = z.groupby("date")[["nx_g", "m_g", "s_g", "nx"]].agg("sum"); n_ = z.groupby("date").size(); D = Z.div(n_, axis=0); G[k + " day corr pool gross vs SPY short / avg short"] = [float(D.nx_g.corr(D.s_g)), float(D.nx_g.corr(D.m_g))]
    b = np.polyfit(D.s_g, D.nx_g, 1, w=np.sqrt(n_)); G[k + " trade-weighted slope, intercept on SPY short"] = [float(x) for x in b]; tb = lib.table(d); G[k + " rule mean: trade avg, equal-day, bunching"] = [float(tb.avg.mean()), float(tb.eq_day.mean()), float((tb.avg - tb.eq_day).mean())]
    a = lib.load("old" if k == "OLD" else "new", allow_old=True); f = a[a.ok & a.etb & a.nx.notna() & ~a.stock & (a.kind != "INVERSE")]; G[k + " gross, pooled by trade: stock, fund"] = [float(d.nx_g.mean()), float(f.nx_g.mean())]
g = float(R[(R.table == "A rivals") & (R.period == "OLD") & (R.col == "nx")].avg.iloc[0]); G["OLD: avg net R that missing dead names need for a zero total, if they are 5/10/20% of all trades"] = [float(-g * (1 - s) / s) for s in (.05, .1, .2)]
G["looks"] = dict(cells=len(R), links=len(F)); R.round(4).to_csv(OUT / "sk_meaning_rows.csv", index=False); F.round(4).to_csv(OUT / "sk_meaning_links.csv", index=False); (OUT / "sk_meaning.json").write_text(json.dumps(G, indent=1))
pd.set_option("display.width", 220, "display.max_rows", 500, "display.max_columns", 30); print(R.round(3).to_string()); print(F.round(3).to_string()); print(json.dumps(G, indent=1))
