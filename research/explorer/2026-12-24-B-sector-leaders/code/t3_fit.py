"""B4 T3 (16 condition configs) and T3b (12 wider-list configs), FIT only. One trade per day per config, so the plain t is the day t.
Educational only - not financial advice."""
import os
import numpy as np, pandas as pd, lib
HALT = ["2020-03-09", "2020-03-12", "2020-03-16", "2020-03-18"]; FLAG = ["IYT", "IGV", "OIH"]
d = lib.load("FIT"); assert d.date.max() <= "2021-12-31" and set(d.split) == {"FIT"}
sig = pd.read_parquet(f"{lib.ROOT}/panel_sig.parquet", filters=[("date", "<=", "2021-12-31"), ("c", "==", 690)])  # signals only; warm-up needed for medians
med = lambda s: s.rolling(60, min_periods=60).median().shift(1)
sess = sorted(sig[sig.sym == "SPY"].date.unique())
core = sig[(sig.group == "CORE") & sig.elig].groupby("date").z.agg(["std", "size"])
disp = core["std"].where(core["size"] >= 8).reindex(sess); absspy = sig[sig.sym == "SPY"].set_index("date").spy_lead.abs().reindex(sess)
flag = lambda x, op: op(x, med(x)).where(x.notna() & med(x).notna())
dayc = {"a_spread_out": flag(disp, lambda x, m: x > m), "b_spy_quiet": flag(absspy, lambda x, m: x < m)}
def cond(p, k, leg):
    if k in dayc: return p.date.map(dayc[k])
    if k == "c_early_same_sign": return (p.early * (1 if leg == "leader" else -1) > 0).where(p.early.notna())
    return (p.relvol >= 1.2).where(p.relvol.notna())
def trades(leg, direction, c, names):
    p = lib.pick(d[d.c == c], leg, names); s = lib.side(leg, direction); p = p.copy()
    for e in ("e", "imm", "late"): p["g_" + e] = s * lib.gross(p, "hed", "eod", e)
    p["oih_fix"] = np.where((p.sym == "OIH") & (p.date.str[:4] == "2020") & (p.px < 30), 1e4 * 0.09 / p.px, 0.0)   # sensitivity: 2020 median spread ($0.10) is post 1:20 reverse split; $0.01 before it
    p["net"], p["net_sf"] = p.g_e - p.cost_h, p.g_e - p.cost_h_sf
    return p[p.net.notna()].sort_values("date")
def row(p):
    q = p.set_index("date"); a = lib.summary(q.net); y = q.net.groupby(q.index.str[:4]); n = y.size().reindex([str(k) for k in range(2017, 2022)], fill_value=0)
    return dict(days=a["n"], min_days_full_year=int(n.min()), gross_bp=q.g_e.mean(), gross_t=lib.summary(q.g_e)["t"], sf_bp=q.net_sf.mean(), sf_t=lib.summary(q.net_sf)["t"],
        net_bp=a["mean"], net_se=a["se"], net_t=a["t"], gross_R=(q.g_e / q.r_unit).mean(), sf_R=(q.net_sf / q.r_unit).mean(), net_R=(q.net / q.r_unit).mean(), cost_bp=q.cost_h.mean(),
        net_wo_best_day=a["wo1"], net_wo_best2=a["wo2"], best_day_share=a["best_share"], years_pos=f"{int((y.mean() > 0).sum())}/{y.ngroups}",
        net_unseen_2016_20=q.net[q.index < "2021"].mean(), net_wo_halt_days=q.net[~q.index.isin(HALT)].mean(), net_immediate_entry=(q.g_imm - q.cost_h).mean(), net_late_entry=(q.g_late - q.cost_h).mean(),
        qualifies=bool(a["mean"] > 0 and n.min() >= 40))
def diff(x, y): m = x.mean() - y.mean(); return m, m / np.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
out = []; twin = []; etf = []
for leg in ("leader", "laggard"):
    for di in ("follow", "fade"):
        t = trades(leg, di, 690, ("CORE",)); twin.append(dict(leg=leg, direction=di, **row(t)))
        for k in ("a_spread_out", "b_spy_quiet", "c_early_same_sign", "d_relvol_1.2"):
            w = cond(t, k, leg); on, off, al = t[w == True], t[w == False], t[w.notna()]
            r = dict(test="T3", c="11:30", leg=leg, direction=di, condition=k, **row(on))
            r.update(twin_days=len(al), twin_gross_bp=al.g_e.mean(), twin_net_bp=al.net.mean(), twin_net_t=lib.summary(al.net)["t"], off_days=len(off), off_gross_bp=off.g_e.mean(), off_net_bp=off.net.mean())
            r["on_minus_off_gross_bp"], r["on_minus_off_gross_t"] = diff(on.g_e, off.g_e); r["on_minus_off_net_bp"], r["on_minus_off_net_t"] = diff(on.net, off.net); out.append(r)
for c in (630, 690, 780):
    for leg in ("leader", "laggard"):
        for di in ("follow", "fade"):
            t = trades(leg, di, c, ("CORE", "EXT")); u = trades(leg, di, c, ("CORE",)); vc = t.sym.value_counts(normalize=True); top = vc.index[0]
            x = t[t.sym != top]; f = t[t.sym.isin(FLAG)]; g = t[~t.sym.isin(FLAG)]; hh = f"{c//60}:{c%60:02d}"
            out.append(dict(test="T3b", c=hh, leg=leg, direction=di, condition="CORE+EXT", **row(t), core_only_days=len(u), core_only_gross_bp=u.g_e.mean(), core_only_net_bp=u.net.mean(),
                top_etf=top, top_etf_share=vc.iloc[0], net_wo_top_etf=x.net.mean(), net_t_wo_top_etf=lib.summary(x.net)["t"], net_bp_oih_cost_fixed=(t.net + t.oih_fix).mean(), net_t_oih_cost_fixed=lib.summary((t.net + t.oih_fix).set_axis(t.date))["t"], sf_bp_oih_cost_fixed=(t.net_sf + t.oih_fix).mean(), flagged_share=len(f) / len(t), flagged_net_bp=f.net.mean(), net_wo_flagged=g.net.mean(), net_t_wo_flagged=lib.summary(g.net)["t"]))
            if di == "follow":
                for s, z in t.groupby("sym"): etf.append(dict(c=hh, leg=leg, sym=s, days=len(z), share=len(z) / len(t), follow_gross_bp=z.g_e.mean(), follow_net_bp=z.net.mean(), fade_net_bp=(-z.g_e - z.cost_h).mean(), cost_bp=z.cost_h.mean(), flagged=s in FLAG))
T = pd.DataFrame(out); assert len(T) == 28 and (T.test == "T3").sum() == 16
T["best_in_leg_test"] = T.groupby(["test", "leg"]).net_t.transform("max") == T.net_t; T["best_in_leg"] = T.groupby("leg").net_t.transform("max") == T.net_t
T.round(4).to_csv(f"{lib.RES}/t3_fit.csv", index=False); pd.DataFrame(twin).round(4).to_csv(f"{lib.RES}/t3_twin_fit.csv", index=False); E = pd.DataFrame(etf); E.round(4).to_csv(f"{lib.RES}/t3b_etf_share_fit.csv", index=False)
if __name__ == "__main__":
    pd.set_option("display.width", 260, "display.max_columns", 60, "display.max_rows", 200); a = ["c", "leg", "direction", "condition"]
    print(d.groupby("group").cost_h.apply(lambda s: s.isna().mean()), sig.groupby("group").atr.apply(lambda s: s.isna().mean()))
    print(pd.DataFrame(twin).round(2).T); X = T.round(2)
    print(X[a + "days min_days_full_year gross_bp gross_t sf_bp sf_t net_bp net_se net_t gross_R sf_R net_R cost_bp".split()]); print(X[a + "net_wo_best_day net_wo_best2 best_day_share years_pos net_unseen_2016_20 net_wo_halt_days net_immediate_entry net_late_entry qualifies best_in_leg_test best_in_leg".split()])
    print(X[X.test == "T3"][a + [k for k in X if k.startswith(("twin", "off", "on_"))]]); print(X[X.test == "T3b"][a + "core_only_days core_only_gross_bp core_only_net_bp top_etf top_etf_share net_wo_top_etf net_t_wo_top_etf flagged_share flagged_net_bp net_wo_flagged net_t_wo_flagged".split()])
    print(E.pivot(index="sym", columns=["leg", "c"], values="share").round(3)); print(E[E.flagged].round(2))
    for leg in ("leader", "laggard"):   # sanity of the day conditions
        t = trades(leg, "follow", 690, ("CORE",)); print(leg, {k: (cond(t, k, leg).isna().sum(), round(cond(t, k, leg).astype(float).mean(), 3)) for k in ("a_spread_out", "b_spy_quiet", "c_early_same_sign", "d_relvol_1.2")})
