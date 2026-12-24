"""B4 task T1, FIT only: the 96-config grid, the FIT part of the primary test, descriptive tables. Returns in bp, R = bp / r_unit.
Educational only - not financial advice."""
import itertools, json
import numpy as np, pandas as pd
import lib
CS = {630: "10:30", 690: "11:30", 780: "13:00"}; HALT = ["2020-03-09", "2020-03-12", "2020-03-16", "2020-03-18"]; FULL = list("2017 2018 2019 2020 2021".split())
d = lib.load("FIT"); d = d[d.c.isin(CS) & (d.group == "CORE")].copy(); assert d.date.min() >= "2016-04-01" and d.date.max() <= "2021-12-31"
P = {l: lib.pick(d, l) for l in ("leader", "laggard")}; r2 = lambda x: round(float(x), 2)
days = np.array(sorted(d.date.unique())); mean = lambda s: r2(s.mean()) if len(s) else np.nan
# ---- 1. grid
rows, NET, GR = [], {}, {}
for c, leg, form, strong, hold, dr in itertools.product(CS, P, ("out", "hed"), (0, 1), ("60", "eod"), ("follow", "fade")):
    p = P[leg]; p = p[p.c == c]; p = p[p.z.abs() >= 2] if strong else p; p = p.set_index("date"); s = lib.side(leg, dr)
    g = s * lib.gross(p, form, hold); h = "_h" if form == "hed" else ""; full = p["cost" + h]; net = g - full; ok = net.notna(); net, g, p = net[ok], g[ok], p[ok]
    late = s * lib.gross(p, form, hold, "late") - full; imm = s * lib.gross(p, form, hold, "imm") - full; R = net / p.r_unit
    a, y = lib.summary(net), net.index.str[:4]; b, q = lib.summary(g), lib.summary(R); cnt = pd.Series(y).value_counts(); ym = net.groupby(y).mean()
    n = f"{CS[c]}|{leg}|{form}|{'strong' if strong else 'every'}|{hold}|{dr}"; NET[n], GR[n] = net, g
    rows.append(dict(config=n, cell=f"{leg}|{form}", trades=a["n"], per_year=r2(np.mean([cnt.get(k, 0) for k in FULL])), min_full_year=min(cnt.get(k, 0) for k in FULL),
        gross_bp=r2(g.mean()), gross_t=r2(b["t"]), sf_bp=r2((g - p["cost" + h + "_sf"]).mean()), full_bp=r2(a["mean"]), cost_bp=r2(full.mean()), full_t=r2(a["t"]), se=r2(a["se"]),
        detect_pass=r2(3.94 * a["se"]), gross_R=round((g / p.r_unit).mean(), 4), sf_R=round(((g - p["cost" + h + "_sf"]) / p.r_unit).mean(), 4), full_R=round(q["mean"], 4), full_R_t=r2(q["t"]),
        wo_best1=r2(a["wo1"]), wo_best2=r2(a["wo2"]), best_day_bp=r2(net.max()), best_share=r2(a["best_share"]), unseen_bp=mean(net[y <= "2020"]), y2021_bp=mean(net[y == "2021"]),
        spy_up_bp=mean(net[p.spy_day > 0]), spy_down_bp=mean(net[p.spy_day < 0]), late_bp=mean(late), imm_bp=mean(imm), no_halt_bp=mean(net[~net.index.isin(HALT)]), yrs_pos=f"{(ym > 0).sum()}/{len(ym)}"))
G = pd.DataFrame(rows); G["finalist"] = (G.full_bp > 0) & (G.min_full_year >= 40)
G["best_in_cell"] = G.index.isin(G.groupby("cell").full_t.idxmax()); G["finalist"] &= G.best_in_cell
def maxt(S, k=1000):   # flip whole days, same sign for every config that day
    X = pd.DataFrame(S).reindex(days).to_numpy(); m = np.isfinite(X); X = np.where(m, X, 0.); n = m.sum(0); F = np.random.default_rng(1224).choice([-1., 1.], (k, len(days)))
    mu = F @ X / n; sd = np.sqrt(((X ** 2).sum(0) - n * mu ** 2) / (n - 1)); return (mu / sd * np.sqrt(n)).max(1)
mt, mg = maxt(NET), maxt(GR); G["p_maxt"] = [round((1 + (mt >= t).sum()) / 1001, 3) for t in G.full_t]; G.to_csv(f"{lib.RES}/t1_grid_fit.csv", index=False)
# ---- 2. primary, FIT part
def prim(entry, col=None):
    out = {l: P[l].set_index(["date", "c"]).pipe(lambda p: pd.DataFrame({"g": lib.gross(p, "hed", "eod", entry), "k": p.cost_h, "sf": p.cost_h_sf, "gR": lib.gross(p, "hed", "eod", entry) / p.r_unit, "kR": p.cost_h / p.r_unit, "sfR": p.cost_h_sf / p.r_unit})) for l in P}
    a, b = out["leader"], out["laggard"]; j = a.join(b, lsuffix="_a", rsuffix="_b", how="inner").dropna()
    return pd.DataFrame({"g": j.g_a - j.g_b, "k": j.k_a + j.k_b, "sf": j.sf_a + j.sf_b, "gR": j.gR_a - j.gR_b, "kR": j.kR_a + j.kR_b, "sfR": j.sfR_a + j.sfR_b, "lead": j.g_a, "lag": -j.g_b})
def line(x, nm, cut):
    m, se, t = lib.nw_t(x.g); s = lib.summary(x.g); K = x.k.mean(); lo, hi = m - 1.96 * se, m + 1.96 * se
    tag = "TOO SMALL TO TRADE" if lo > -K and hi < K else "TRADABLE SIZE" if lo > K or hi < -K else "SIZE UNRESOLVED"
    return dict(entry=nm, cut=cut, days=len(x), m_bp=r2(m), nw_se=r2(se), nw_t=r2(t), lo95=r2(lo), hi95=r2(hi), K_full=r2(K), K_sf=r2(x.sf.mean()), follow_full_bp=r2(m - K), fade_full_bp=r2(-m - K), follow_sf_bp=r2(m - x.sf.mean()), fade_sf_bp=r2(-m - x.sf.mean()),
        m_R=round(x.gR.mean(), 4), K_R=round(x.kR.mean(), 4), K_sf_R=round(x.sfR.mean(), 4), day_t=r2(s["t"]), wo_best1=r2(s["wo1"]), wo_best2=r2(s["wo2"]), wo_worst2=r2(np.sort(x.g)[2:].mean()), best_share=r2(s["best_share"]), leader_part=r2(x.lead.mean()), laggard_part=r2(x.lag.mean()), detect_2p8=r2(2.8 * se), tag=tag)
pr = []
for e, nm in (("e", "main"), ("imm", "immediate"), ("late", "late")):
    j = prim(e); a = j.groupby("date").mean(); y = a.index.str[:4]
    pr += [line(a, nm, "ALL FIT"), line(a[y <= "2020"], nm, "UNSEEN 2016-04..2020-12"), line(a[~a.index.isin(HALT)], nm, "FIT w/o 4 halt days")]
    pr += [line(j.xs(c, level="c"), nm, f"c={CS[c]}") for c in CS]
    if e == "e": pr += [line(a[y == k], nm, k) for k in sorted(set(y))]
pd.DataFrame(pr).to_csv(f"{lib.RES}/t1_primary_fit.csv", index=False)
# ---- 3. descriptive
A = pd.concat([p.assign(leg=l) for l, p in P.items()]); A["h"] = lib.gross(A, "hed", "eod"); A["h60"] = lib.gross(A, "hed", "60"); d["h"] = lib.gross(d, "hed", "eod"); el = d[d.elig]; E = []
def clus(g, col="h"):   # mean per pick, errors clustered by day (a per-day average would overweight days on which the ETF later left the rank)
    g = g.dropna(subset=[col]); m, u = g[col].mean(), g.groupby("date")[col].agg(["sum", "size"]); return m, m / (np.sqrt(((u["sum"] - m * u["size"]) ** 2).sum()) / len(g)), u.sort_values("sum")
for (l, s), g in A.groupby(["leg", "sym"]):
    m, t, u = clus(g); w = lambda z: r2(z["sum"].sum() / z["size"].sum()); base = el[el.sym == s]; mb, tb, _ = clus(base)
    E.append(dict(leg=l, sym=s, picks=len(g), share_of_picks=round(len(g) / (A.leg == l).sum(), 3), share_when_ranked=round(len(g) / len(base), 3), days=len(u), later_hedged_bp=r2(m), day_t=r2(t), wo_top2_days=w(u[:-2]), wo_bottom2_days=w(u[2:]),
        later_60m_bp=r2(g.h60.mean()), unseen_bp=r2(g[g.date < "2021"].h.mean()), all_times_ranked_bp=r2(mb), later_R=round((g.h / g.r_unit).mean(), 4), full_cost_bp=r2(g.cost_h.mean())))
pd.DataFrame(E).sort_values(["leg", "picks"], ascending=[False, False]).to_csv(f"{lib.RES}/t1_by_etf_fit.csv", index=False)
q = el.dropna(subset=["h"]).copy(); q = q[q.groupby(["date", "c"]).sym.transform("size") >= 8]; k = ["date", "c"]; q["a"], q["b"] = q.groupby(k).z.rank(), q.groupby(k).h.rank()
q["a"] -= q.groupby(k).a.transform("mean"); q["b"] -= q.groupby(k).b.transform("mean"); q["ab"], q["aa"], q["bb"] = q.a * q.b, q.a ** 2, q.b ** 2
u = q.groupby(k)[["ab", "aa", "bb"]].sum(); ic = (u.ab / np.sqrt(u.aa * u.bb)).unstack(); I = []
for nm, x in [("mean of 3 c", ic.mean(axis=1))] + [(CS[c], ic[c].dropna()) for c in CS]:
    for cut, z in [("ALL FIT", x), ("UNSEEN", x[x.index < "2021"])] + ([(yy, x[x.index.str[:4] == yy]) for yy in sorted(set(x.index.str[:4]))] if nm[0] == "m" else []):
        m, se, t = lib.nw_t(z); I.append(dict(c=nm, cut=cut, days=len(z), rank_corr=round(m, 4), nw_se=round(se, 4), nw_t=r2(t), pct_days_pos=r2((z > 0).mean())))
pd.DataFrame(I).to_csv(f"{lib.RES}/t1_rankcorr_fit.csv", index=False)
nd = d.groupby(["c", d.date.str[:4]]).date.nunique(); S = []
for l, g in A.groupby("leg"):
    for c in CS:
        x = g[g.c == c]; st = x[x.z.abs() >= 2]; f = (st.date.str[:4].value_counts() / nd[c]).round(3)
        S.append(dict(leg=l, c=CS[c], sessions=int(nd[c].sum()), picked=len(x), strong=len(st), strong_share=round(len(st) / nd[c].sum(), 3), median_abs_z=r2(x.z.abs().median()), mean_lead_bp=r2(1e4 * x.lead.mean()), **{f"y{i}": v for i, v in f.sort_index().items()}))
pd.DataFrame(S).to_csv(f"{lib.RES}/t1_strong_freq_fit.csv", index=False)
B = G[G.best_in_cell]; J = dict(configs=len(G), positive_full=int((G.full_bp > 0).sum()), positive_sf=int((G.sf_bp > 0).sum()), maxt95_net=r2(np.quantile(mt, .95)), maxt95_gross=r2(np.quantile(mg, .95)), best_net_t=float(G.full_t.max()), best_gross_t=float(G.gross_t.max()),
    p_best_gross=round((1 + (mg >= G.gross_t.max()).sum()) / 1001, 3), best_per_cell=B[["config", "gross_bp", "sf_bp", "full_bp", "full_t", "full_R", "min_full_year", "finalist"]].to_dict("records"), finalists=G[G.finalist].config.tolist(), note="FIT only; educational only - not financial advice")
json.dump(J, open(f"{lib.RES}/t1_fit_summary.json", "w"), indent=1)
if __name__ == "__main__":
    pd.set_option("display.width", 300, "display.max_columns", 50, "display.max_rows", 200); print(json.dumps(J, indent=1)); print(B.T.to_string())
    print(G.sort_values("full_t", ascending=False).head(12)[["config", "trades", "min_full_year", "gross_bp", "gross_t", "sf_bp", "full_bp", "full_t", "p_maxt"]].to_string()); 
    for f in ("primary", "by_etf", "rankcorr", "strong_freq"): print(pd.read_csv(f"{lib.RES}/t1_{f}_fit.csv").to_string())
    print(d.groupby("c").elig.mean(), d.assign(y=d.date.str[:4]).pivot_table(index="sym", columns="y", values="elig").round(2))
