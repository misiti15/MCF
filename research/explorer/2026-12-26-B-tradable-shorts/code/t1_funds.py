"""B13 Part 1: how much of the pool's short edge was funds? Waterfall (RECENT), D1 = ETB stocks minus ETB funds within rule (OLD main, RECENT beside it), classes, plus post hoc: bunching by day size (RECENT) and borrow-list stability.
D1 and the classes on OLD never print a single rule's OLD score. One-off 5-minute simulator (E4, B13). Usage: B13_DATA=.. BORROW=.. python t1_funds.py new|old|bunch|borrow. Educational only - not financial advice."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd, lib
B = 5000; ALL = 111
def mats(d, col, ids, days):
    """days x rules sums and counts of one column"""
    k = d[col].notna(); d = d[k]; r = pd.Categorical(d.id, categories=ids).codes; i = np.searchsorted(days, d.date.to_numpy(str)); S = np.zeros((len(days), len(ids))); N = S.copy(); np.add.at(S, (i, r), d[col].to_numpy(float)); np.add.at(N, (i, r), 1.); return S, N
def weights(D, seed=1): return np.random.default_rng(seed).multinomial(D, np.ones(D) / D, size=B).astype(float)
def ravg(M, W=None):
    S, N = M
    with np.errstate(all="ignore"): return S.sum(0) / N.sum(0) if W is None else (W @ S) / (W @ N)
def ci(x): return [round(float(v), 4) for v in np.nanpercentile(x, [2.5, 97.5])]
def line(name, x, col, extra=None): s = lib.stats(x[col], x.date); return dict(group=name, basis=col, **{k: s[k] for k in ("n", "days", "avg", "t", "eq_day", "wo_best", "wo_top2", "best_share", "best_day")}, **(extra or {}))

def waterfall(d):
    p = pd.read_csv(lib.ROOT / "research/gen_pool_1222/pool.csv").set_index("pool_id"); ids = sorted(d.id.unique()); assert len(ids) == ALL; days = np.unique(d.date.to_numpy(str)); W = weights(len(days))
    g = d[d.ok]; s = g[g.nx.notna() & g["pub"].notna()]; F = s[s.stock]; E = s[s.etb]; T = s[s.trad]
    steps = [("published in pool.csv (2-year screen)", None, None), ("rebuilt, all names, all days to 12-21", d[d.date <= "2026-12-21"], "pub"), ("bad days out (adds 12-22/23)", g, "pub"), ("same trades with a next-minute fill", s, "pub"),
             ("next-minute fill, before costs", s, "nx_g"), ("next-minute fill and full cost", s, "nx"), ("non-ETB out", E, "nx"), ("funds out = tradable basis", T, "nx"),
             ("[fund step first] funds out, published basis", g[g.stock], "pub"), ("[fund step first] funds out, next-minute fill and full cost", F, "nx"), ("[fund step first] then non-ETB out", T, "nx"), ("[side] funds only, all, next-minute fill and full cost", s[~s.stock], "nx"), ("[side] tradable basis, before costs", T, "nx_g"), ("[side] signal-close fill, before costs, same trades", s, "pub_g")]
    M = {}; rows = []; prev = None
    for name, x, c in steps:
        if x is None: rows.append(dict(step=name, equal_rule=p.all_exp_r[ids].mean(), rules_pos=int((p.all_exp_r[ids] > 0).sum()), n=int(p.all_n[ids].sum()))); prev = None; continue
        m = mats(x, c, ids, days); a = ravg(m); bt = np.nanmean(ravg(m, W), 1); st = lib.stats(x[c], x.date); r = dict(step=name, equal_rule=np.nanmean(a), rules_pos=int((a > 0).sum()), n=st["n"], ci=ci(bt), trade_avg=st["avg"], day_t=st["t"], wo_best=st["wo_best"], best_share=st["best_share"], total_R=float(x[c].sum()))
        if prev is not None and not name.startswith("["): r["change"] = np.nanmean(a) - prev[0]; r["change_ci"] = ci(bt - prev[1])
        rows.append(r); prev = (np.nanmean(a), bt)
    # fund step with ranges, in both orders
    def pair(x, y, c, nm): a, b = mats(x, c, ids, days), mats(y, c, ids, days); rows.append(dict(step="[change] " + nm, change=np.nanmean(ravg(b)) - np.nanmean(ravg(a)), change_ci=ci(np.nanmean(ravg(b, W), 1) - np.nanmean(ravg(a, W), 1))))
    s = s.assign(pub_c=s.pub_g - s["pub"], d_fill=s.nx_g - s.pub_g); s["d_cost"] = s.pub_c - s.nx_c
    for c, nm in (("d_fill", "fill moved to the next minute, before costs"), ("d_cost", "dearer costs (borrow, SEC, stop slip, real cents per share)")): m = mats(s, c, ids, days); rows.append(dict(step="[change] " + nm, change=np.nanmean(ravg(m)), change_ci=ci(np.nanmean(ravg(m, W), 1))))
    pair(g, g[g.stock], "pub", "funds out, done first, published basis"); pair(s, F, "nx", "funds out, done first, full cost"); pair(s, F, "nx_g", "funds out, done first, before costs"); pair(E, T, "nx", "funds out, done last, full cost"); pair(E, T, "nx_g", "funds out, done last, before costs")
    return pd.DataFrame(rows)

def classes(d, rg):
    s = d[d.ok & d.nx.notna()]; q = {"all": s}; k = s.kind.where(~s.stock, "STOCK") + np.where(s.etb, " ETB", " not ETB"); out = []
    for name, x in [("all", s), ("STOCK ETB", s[s.trad]), ("fund ETB ex INVERSE", s[~s.stock & s.etb & (s.kind != "INVERSE")]), ("fund any", s[~s.stock])] + sorted((a, b) for a, b in s.groupby(k) if a != "STOCK ETB"):
        a = x.groupby("id").nx.agg(["mean", "size"]); a = a[a["size"] >= 20]["mean"]
        for c in (("pub", "nx_g", "nx") if rg == "new" else ("nx_g", "nx")): out.append(line(name, x, c, dict(period=rg, share_trades=len(x) / len(s), share_total=x[c].sum() / s[c].sum(), total_R=x[c].sum(), cost=x.nx_c.mean(), rules20=len(a), equal_rule_nx=a.mean())))
    return pd.DataFrame(out)

def d1(d, rg):
    s = d[d.ok & d.nx.notna()]; days = np.unique(s.date.to_numpy(str)); W = weights(len(days)); rows = []; A = s[s.trad]; per = {}
    def elig(x): g = x.groupby("id").agg(n=("nx", "size"), k=("date", "nunique")); return set(g.index[(g.n >= 20) & (g.k >= 10)])
    for nm, f in (("ETB funds ex INVERSE (D1)", s[~s.stock & s.etb & (s.kind != "INVERSE")]), ("ETB PLAIN", s[s.etb & (s.kind == "PLAIN")]), ("ETB LEVLONG", s[s.etb & (s.kind == "LEVLONG")]), ("ETB COMBOND", s[s.etb & (s.kind == "COMBOND")]), ("ETB INVERSE (3 names), apart", s[s.etb & (s.kind == "INVERSE")]), ("INVERSE, ETB or not, apart", s[s.kind == "INVERSE"])):
        ids = sorted(elig(A) & elig(f))
        if len(ids) < 3: rows.append(dict(period=rg, funds=nm, version="trade average", rules=len(ids))); continue
        a, b = A[A.id.isin(ids)], f[f.id.isin(ids)]; both = pd.MultiIndex.from_frame(a[["id", "date"]]).unique().intersection(pd.MultiIndex.from_frame(b[["id", "date"]]).unique()); am, bm = (z[pd.MultiIndex.from_frame(z[["id", "date"]]).isin(both)] for z in (a, b))
        def add(ver, c, X, Y):
            u, v = ravg(X), ravg(Y); D = u - v; z = np.nanmean(ravg(X, W) - ravg(Y, W), 1); rows.append(dict(period=rg, funds=nm, version=ver, basis={"nx_g": "before costs", "nx": "after costs", "nx_c": "cost"}[c], rules=int(np.isfinite(D).sum()), n_stock=int(X[1].sum()), n_fund=int(Y[1].sum()), stock=np.nanmean(u), fund=np.nanmean(v), D1=np.nanmean(D), lo=ci(z)[0], hi=ci(z)[1], rules_stock_better=int((D > 0).sum()))); return D
        for c in ("nx_g", "nx", "nx_c"):
            D = add("trade average", c, mats(a, c, ids, days), mats(b, c, ids, days))
            if c == "nx" and "D1" in nm: per = pd.Series(D, ids)
            if c == "nx_c": continue
            add("matched rule-days, trade average", c, mats(am, c, ids, days), mats(bm, c, ids, days))
            f1 = lambda z: mats(z.groupby(["id", "date"], as_index=False)[c].mean(), c, ids, days); add("matched rule-days, each day once", c, f1(am), f1(bm))
    o = pd.DataFrame(rows); return o, per

def bunch(d):
    """post hoc, RECENT, tradable basis: trade average = equal-day average + cov(day size, day mean) / mean day size"""
    x = d[d.ok & d.trad & d.nx.notna()].sort_values(["id", "date", "tod", "sym"]).copy(); x["m"] = x.m_g - x.m_c; x["ex"] = x.nx - x.m; g = x.groupby(["id", "date"]); x["size"] = g.nx.transform("size"); x["rk"] = g.cumcount(); x["tmin"] = x.tod // 100 * 60 + x.tod % 100
    R = []
    for i, r in x.groupby("id"):
        q = r.groupby("date").agg(n=("nx", "size"), S=("nx", "sum"), mu=("nx", "mean"), m=("m", "mean")).sort_values("n", ascending=False); k = max(1, int(round(.1 * len(q)))); t = q.head(k); b = q.iloc[k:]
        R.append(dict(id=i, n=len(r), days=len(q), avg=r.nx.mean(), eq_day=q.mu.mean(), bunch_part=((q.n - q.n.mean()) * (q.mu - q.mu.mean())).mean() / q.n.mean(), top10_trades=t.n.sum() / len(r), top10_avg=t.S.sum() / t.n.sum(), rest_avg=b.S.sum() / b.n.sum(), rank_corr=q.n.corr(q.mu, method="spearman"), med_day=q.n.median(), max_day=q.n.max(), one_trade_days=(q.n == 1).mean(), day_win=(q.mu > 0).mean(), eq_day_ex=r.groupby("date").ex.mean().mean(), ex=r.ex.mean(), eq_day_gross=r.groupby("date").nx_g.mean().mean()))
    R = pd.DataFrame(R).set_index("id"); assert np.allclose(R.avg, R.eq_day + R.bunch_part); R.round(4).to_csv(lib.RES / "t1_bunch_rules.csv")
    # rule-days by size inside the rule: 10 equal groups of days, then equal-rule means with day redraws
    rd = x.groupby(["id", "date"]).agg(n=("nx", "size"), nx=("nx", "mean"), m=("m", "mean"), ex=("ex", "mean")).reset_index(); rd["dec"] = rd.groupby("id").n.transform(lambda v: np.ceil(v.rank(method="first", pct=True) * 10)).astype(int); days = np.unique(x.date); W = weights(len(days)); ids = sorted(rd.id.unique()); out = []
    x = x.merge(rd[["id", "date", "dec"]], on=["id", "date"])
    def grp(kind, lab, y, unit):
        s = lib.stats(y.nx, y.date); m = ravg(mats(y, "nx", ids, days), W); out.append(dict(split=kind, group=lab, unit=unit, n=s["n"], days=s["days"], share_trades=len(y) / (len(rd) if unit == "rule-day" else len(x)), rules=y.id.nunique(), equal_rule=y.groupby("id").nx.mean().mean(), ci=ci(np.nanmean(m, 1)), avg=s["avg"], t=s["t"], wo_best=s["wo_best"], best_share=s["best_share"], avg_short=y.m.mean(), excess=y.ex.mean()))
    for k in range(1, 11): grp("day size inside the rule, tenths of days", k, x[x.dec == k], "trade")
    for k in (1, 5, 10, 25, 50, 0): y = x if k == 0 else x[x.rk < k]; grp("first k signals of each rule-day", k or "all", y, "trade")
    e = np.array([0, 1, 5, 10, 25, 50, 100, 1e9]); 
    for a, b in zip(e[:-1], e[1:]): y = x[(x.rk >= a) & (x.rk < b)]; grp("signal's place in its rule-day (known live)", f"{int(a)+1}-{'up' if b > 1e8 else int(b)}", y, "trade")
    for lab, y in (("all days", x), ("no 2025-04-03..11", x[~x.date.between(*lib.APR)])):
        big = y.dec == 10; grp("April 2025 check: largest tenth of days", lab, y[big], "trade"); grp("April 2025 check: other nine tenths", lab, y[~big], "trade"); grp("April 2025 check: place 101-up", lab, y[y.rk >= 100], "trade")
    grp("each rule-day once", "all", rd, "rule-day"); pd.DataFrame(out).round(4).to_csv(lib.RES / "t1_bunch_groups.csv", index=False)
    # whole pool by calendar day: tenths of days by number of pool trades
    c = x.groupby("date").agg(n=("nx", "size"), nx=("nx", "sum"), m=("m", "mean"), ex=("ex", "mean"), rules=("id", "nunique")); c["avg"] = c.nx / c.n; c["dec"] = np.ceil(c.n.rank(method="first", pct=True) * 10).astype(int); z = c.groupby("dec").agg(days=("n", "size"), trades=("n", "sum"), total_R=("nx", "sum"), day_avg=("avg", "mean"), days_pos=("avg", lambda v: (v > 0).mean()), avg_short=("m", "mean"), rules=("rules", "mean")); z["trade_avg"] = z.total_R / z.trades; z["share_trades"] = z.trades / z.trades.sum(); z["share_R"] = z.total_R / z.total_R.sum(); z.round(4).to_csv(lib.RES / "t1_bunch_days.csv")
    tb = c.sort_values("nx", ascending=False); print("best days", tb.head(8)[["n", "nx", "m"]].round(2).to_string(), "total", round(c.nx.sum()), "share of pool trades on busiest 10% of days", round(z.share_trades.iloc[-1], 3), "day-level corr of day avg with avg short", round(c.avg.corr(c.m), 3))
    print("rules", len(R), "avg>0", (R.avg > 0).sum(), "eq_day<0", (R.eq_day < 0).sum(), "eq_day before costs<0", (R.eq_day_gross < 0).sum(), "eq_day excess<0", (R.eq_day_ex < 0).sum(), "top10%>rest", (R.top10_avg > R.rest_avg).sum(), "rank corr>0", (R.rank_corr > 0).sum()); print(R.mean().round(4).to_dict()); print(R.median().round(4).to_dict()); print(pd.DataFrame(out).round(4).to_string()); print(z.round(4).to_string()); print("spearman day size vs avg short (pool days)", round(c.n.corr(c.m, method="spearman"), 3), "vs day avg", round(c.n.corr(c.avg, method="spearman"), 3), "vs excess", round(c.n.corr(c.ex, method="spearman"), 3))

def borrow(d):
    L = {f.name[:10]: pd.read_csv(f, keep_default_na=False, usecols=["symbol", "easy_to_borrow", "borrow_status", "shortable"]).drop_duplicates("symbol").set_index("symbol") for f in sorted(Path(os.environ["BORROW"]).glob("*.csv.gz"))}
    c = pd.read_csv(lib.RES / "classes.csv", keep_default_na=False); tr = c.symbol[c.tradable.astype(str) == "True"].tolist(); assert len(tr) == 1011 and len(L) == 17; non = c.symbol[(c.kind == "STOCK") & (c.tradable.astype(str) != "True")]; fe = c.symbol[(c.kind != "STOCK") & (c.etb.astype(str) == "True")]; rows = []; E = {}
    for k, v in L.items(): v.index = v.index.str.replace("/", "."); e = v.easy_to_borrow.astype(str).isin(["1", "True"]); E[k] = e; z = e.reindex(tr); rows.append(dict(day=k, etb=int((z == True).sum()), share=(z == True).mean(), listed_not_etb=int((z == False).sum()), missing=int(z.isna().sum()), non_etb_stocks_now_etb=int((e.reindex(non) == True).sum()), etb_funds_still=int((e.reindex(fe) == True).sum()), funds=len(fe), names_off=" ".join(np.array(tr)[(z != True).to_numpy()])))
    r = pd.DataFrame(rows); r.to_csv(lib.RES / "t1_borrow_days.csv", index=False); Z = pd.DataFrame({k: e.reindex(tr) == True for k, e in E.items()}); print(r.drop(columns="names_off").round(4).to_string()); print("ETB on all 17", Z.all(axis=1).sum(), "on none", (~Z.any(axis=1)).sum(), "on/off changes a day", (Z.astype(int).diff(axis=1).abs().sum()).tolist()); print("off most", (~Z).sum(axis=1).sort_values(ascending=False).head(25).to_dict())
    x = d[d.ok & (d.date >= "2026-11-04") & d.nx.notna()].copy(); days = sorted(E); x["ref"] = [max(k for k in days if k <= z) for z in x.date]; x["rec"] = x.date.isin(days); x["now"] = [bool(E[a].get(s, False)) for a, s in zip(x.ref, x.sym)]; out = []
    for nm, y in (("all names, recorded days", x[x.rec]), ("tradable basis, recorded days", x[x.rec & x.trad]), ("all names, last record carried on", x), ("tradable basis, last record carried on", x[x.trad])):
        for lab, w in (("all", y), ("ETB that day", y[y.now]), ("NOT ETB that day", y[~y.now])): out.append(line(nm + ": " + lab, w, "nx", dict(share=len(w) / len(y))))
    o = pd.DataFrame(out); o.round(4).to_csv(lib.RES / "t1_borrow_trades.csv", index=False); print(o.round(4).to_string())

if __name__ == "__main__":
    a = sys.argv[1]; pd.set_option("display.width", 250); d = lib.load("old" if a == "old" else "new", allow_old=a == "old")
    if a == "bunch": bunch(d)
    elif a == "borrow": borrow(d)
    else:
        if a == "new": w = waterfall(d); w.round(5).to_csv(lib.RES / "t1_waterfall.csv", index=False); print(w.round(4).to_string())
        c = classes(d, a); c.round(5).to_csv(lib.RES / f"t1_classes_{a}.csv", index=False); print(c[c.basis != "pub"].drop(columns=["period", "wo_top2"]).round(3).to_string())
        o, per = d1(d, a); o.round(5).to_csv(lib.RES / f"t1_d1_{a}.csv", index=False); print(o.round(4).to_string())
