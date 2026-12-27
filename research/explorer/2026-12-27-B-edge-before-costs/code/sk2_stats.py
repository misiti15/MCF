"""B16 skeptic 2 (statistics), post hoc. python sk2_stats.py ; env B16_DATA. Writes results/sk2_*.csv. Educational only - not financial advice."""
import gc, sys, time, warnings; import numpy as np, pandas as pd
from scipy.stats import norm
warnings.filterwarnings("ignore"); import score as S
RES = S.RES; HZ = S.HZ; pd.set_option("display.width", 220, "display.max_columns", 40, "display.max_rows", 200); T0 = time.time()
def say(*a): print(f"[{time.time()-T0:.0f}s]", *a, flush=True)
def nw(y, L=10):
    y = y[np.isfinite(y)]; n = len(y); u = y - y.mean(); v = u @ u + 2 * sum((1 - l / (L + 1)) * (u[l:] @ u[:-l]) for l in range(1, L + 1)); return y.mean(), max(v, 1e-12) ** .5 / n, n
def mats(e):
    cal = sorted(e.date.unique()); g = e[e.ev > 0].groupby(["date", "ev", "dir"]); n = g.size().unstack(["ev", "dir"]).reindex(cal).fillna(0); C = sorted(n.columns); N = n[C].to_numpy(float); o = {}
    for a in "hxd":
        for h in HZ: o[a, h] = g[f"{a}{h}"].sum().unstack(["ev", "dir"]).reindex(cal)[C].fillna(0).to_numpy()
    o["c"] = g["cost"].sum().unstack(["ev", "dir"]).reindex(cal)[C].fillna(0).to_numpy(); return cal, C, N, o
def dayavg(N, X): return np.where(N >= 3, X / np.where(N > 0, N, 1), np.nan)
def idx(T, B, nb, seed): g = np.random.default_rng(seed); s = g.integers(0, T, (nb, T // B + 1)); return ((s[:, :, None] + np.arange(B)) % T).reshape(nb, -1)[:, :T]
def boot_day(M, B, nb=1000, mode="block", wins=None, seed=5):
    X = M - np.nanmean(M, 0); T = len(X); g = np.random.default_rng(seed); I = idx(T, B, nb, seed); ok = np.isfinite(X); X0 = np.where(ok, X, 0); out = np.empty(nb)
    for b in range(nb):
        if mode == "wild": w = np.repeat(g.choice([-1., 1.], T // B + 1), B)[:T]; Y, k = X0 * w[:, None], ok
        else: Y, k = X0[I[b]], ok[I[b]]
        n = k.sum(0); m = Y.sum(0) / n
        if mode == "blockse":                                                      # standard error from sums of 10-day blocks (allows for day-to-day correlation)
            R = np.where(k, Y - m, 0); L = T // 10 * 10; se = np.sqrt((R[:L].reshape(-1, 10, R.shape[1]).sum(1) ** 2).sum(0)) / n
        else: se = np.sqrt(((Y ** 2).sum(0) / n - m ** 2) / (n - 1))
        out[b] = np.nanmax(np.abs(m / se))
    return float(np.quantile(out, .95))
def clus(X, N): m = X.sum(0) / N.sum(0); u = X - m * N; return m, np.sqrt((u ** 2).sum(0)) / N.sum(0)
def boot_clus(X, N, nb=1000, seed=6):
    m, _ = clus(X, N); Z = X - m * N; I = idx(len(X), 10, nb, seed); return float(np.quantile([np.max(np.abs(np.divide(*clus(Z[i], N[i])))) for i in I], .95))
def flat(o, a, N, f=lambda N, X: X): return np.stack([f(N, o[a, h]) for h in HZ], 2).reshape(len(N), -1)       # columns: event-direction major, horizon minor
main, rec, ver = (pd.read_csv(RES / f"{x}.csv") for x in ("main", "recent", "verdicts")); P = {}; K = {}
E10 = {}
for per, rg in (("MAIN", "old"), ("RECENT", "new")):
    e = S.load(rg, per); assert not e.date.between("2024-11-01", "2025-02-28").any(); P[per] = mats(e); K[per] = e[(e.ev == 10) & (e.dir == -1)].copy(); plc = {h: S.ts(S.days(e, f"h{h}")[[(0, 1), (0, -1)]].mean(axis=1).to_numpy()) for h in HZ}; say(per, len(e), "events", e.date.min(), e.date.max(), "placebo", {h: tuple(np.round(v[:2], 2)) for h, v in plc.items()}); del e; gc.collect()
out = []
for per, csv in (("MAIN", main), ("RECENT", rec)):
    cal, C, N, o = P[per]; v = csv[csv.ev > 0].reset_index(drop=True); key = [(c[0], "up" if c[1] > 0 else "down", h) for c in C for h in HZ]; v = v.set_index(["ev", "dir", "min"]).loc[key].reset_index(); T = len(cal)
    H, X = flat(o, "h", N, dayavg), flat(o, "x", N, dayavg); say(per, "days", T, "rebuilt day average, largest gap to csv", np.abs(np.nanmean(H, 0) - v.move).max())
    N4 = np.repeat(N, 4, 1); HS, XS = flat(o, "h", N), flat(o, "x", N); cd = np.repeat(np.nanmean(dayavg(N, o["c"]), 0), 4); ct = np.repeat(o["c"].sum(0) / N.sum(0), 4)
    ok = np.isfinite(H).sum(0) >= 60; m, xm = np.nanmean(H, 0), np.nanmean(X, 0); se = np.nanstd(H, 0, ddof=1) / np.isfinite(H).sum(0) ** .5; xse = np.nanstd(X, 0, ddof=1) / np.isfinite(X).sum(0) ** .5
    hs, xs = np.array([nw(y)[1] for y in H.T]), np.array([nw(y)[1] for y in X.T]); mt, st = clus(HS, N4); xt, sxt = clus(XS, N4); say("judged", ok.sum(), "NW se / plain se: median, max", np.round([np.median(hs / se), (hs / se).max()], 2), "excess kurtosis median/max", np.round([np.nanmedian(pd.DataFrame(H).kurt()), pd.DataFrame(H).kurt().max()], 1))
    def ro(c, s, xsx, mm=m, x=xm, cst=cd, other=None, oc=None): r = ok & (np.abs(mm) + c * s < cst) & (np.abs(x) + c * xsx < cst); return r & (np.abs(mt if other is None else other) < (ct if oc is None else oc))
    def sv(c, s): return (ok & (np.abs(m / s) > c) & (np.abs(m) > cd) & (np.sign(m) * mt > ct) & (np.sign(m) * xm > cd) & (np.sign(m) * xm / xse >= 2)).sum()
    J = H[:, ok]; q99 = np.nanquantile(J, .99, 0); q01 = np.nanquantile(J, .01, 0); base = ro(v.crit[0], se, xse); lines = [("study: csv", v.crit[0], se, xse)]
    for B in (5, 10, 20): lines.append((f"block {B}", boot_day(J, B), se, xse))
    lines += [("random signs, 10-day blocks", boot_day(J, 10, mode="wild"), se, xse), ("days clipped at 1/99%", boot_day(np.clip(J, q01, q99), 10), se, xse), ("block-robust SE", boot_day(J, 10, mode="blockse"), hs, xs), ("t line 5.0", 5., se, xse)]
    for n, c, s, xsx in lines: r = ro(c, s, xsx); out.append(dict(period=per, line=n, crit=c, ruled_out=r.sum(), of_base_kept=(r & base).sum(), beat_line=(ok & (np.abs(m / s) > c)).sum(), survive=sv(c, s)))
    ctl = boot_clus(HS[:, ok], N4[:, ok]); r = ok & (np.abs(mt) + ctl * st < ct) & (np.abs(xt) + ctl * sxt < ct); rboth = r & base; out.append(dict(period=per, line="each trade equal, day-clustered", crit=ctl, ruled_out=r.sum(), of_base_kept=rboth.sum(), beat_line=(ok & (np.abs(mt / st) > ctl)).sum(), survive=np.nan))
    r5 = ok & (np.abs(mt) + 1.96 * st < ct) & (np.abs(xt) + 1.96 * sxt < ct); out.append(dict(period=per, line="each trade equal, single-cell 95%", crit=1.96, ruled_out=r5.sum(), of_base_kept=(r5 & base).sum()))
    for f in (.5, .75, 1.5): out.append(dict(period=per, line=f"cost x{f}", crit=v.crit[0], ruled_out=(ok & (np.abs(m) + v.crit[0] * se < f * cd) & (np.abs(xm) + v.crit[0] * xse < f * cd) & (np.abs(mt) < f * ct)).sum()))
    t = v[["ev", "name", "dir", "min", "n", "days", "move", "t", "cost_day", "cost", "trade_avg", "wo_best", "best_share", "excess"]].copy(); t["trade_se"] = st; t["trade_t"] = mt / st; t["trade_crit"] = ctl; t["ruled_day"] = base; t["ruled_trade"] = r; t["nw_t"] = m / hs; P[per] += (t, m, se, mt, st, cd, ct, ok, H, v, base, r)
O = pd.DataFrame(out); print(O.round(3).to_string()); O.to_csv(RES / "sk2_lines.csv", index=False, float_format="%.4f")
A, B = P["MAIN"], P["RECENT"]; a, b = A[4], B[4]; Z = a.merge(b, on=["ev", "name", "dir", "min"], suffixes=("_main", "_rec")); vv = ver[ver.ev > 0]; print(vv.verdict.value_counts()); Z = Z.merge(vv[["ev", "dir", "min", "verdict"]])
RO = Z.verdict.str.startswith("RULED"); say("RULED OUT day-average lost when trades equal:", Z[RO & ~Z.ruled_trade_main][["ev", "name", "dir", "min", "move_main", "trade_avg_main", "trade_se_main", "cost_main"]].round(2).to_string())
q = Z[RO & (Z.days_rec >= 60)]; se = (q.move_rec / q.t_rec).abs(); say("RULED OUT cells in RECENT: judged", len(q), "of", RO.sum(), "| day avg inside cost", (q.move_rec.abs() < q.cost_day_rec).sum(), "| trade avg inside", (q.trade_avg_rec.abs() < q.cost_rec).sum(), "| both", ((q.move_rec.abs() < q.cost_day_rec) & (q.trade_avg_rec.abs() < q.cost_rec)).sum(), "| 95% single range inside", (q.move_rec.abs() + 1.96 * se < q.cost_day_rec).sum(), "| ruled out again on RECENT", q.ruled_day_rec.sum(), "| sig. outside cost", ((q.move_rec.abs() - q.cost_day_rec) / se > 1.645).sum(), "| largest (|move|-cost)/se", ((q.move_rec.abs() - q.cost_day_rec) / se).max())
print(q[(q.move_rec.abs() >= q.cost_day_rec) | (q.trade_avg_rec.abs() >= q.cost_rec)][["ev", "name", "dir", "min", "move_main", "move_rec", "t_rec", "cost_day_rec", "trade_avg_rec", "trade_t_rec", "days_rec", "wo_best_rec", "best_share_rec"]].round(2).to_string())
u = Z[~RO & Z.verdict.eq("UNDECIDED")]; say("UNDECIDED: |move|<cost in MAIN / RECENT", (u.move_main.abs() < u.cost_day_main).sum(), (u.move_rec.abs() < u.cost_day_rec).sum(), "of", len(u)); say("ruled out in both periods, trade-equal MAIN and RECENT", (RO & Z.ruled_trade_main & Z.ruled_trade_rec).sum(), "; day and trade MAIN", (RO & Z.ruled_trade_main).sum())
Z.to_csv(RES / "sk2_cells.csv", index=False, float_format="%.4f")
# pooled reversal
R = []; fl = lambda p, a: flat(P[p][3], a, P[p][2], dayavg)
for p in P:
    keys = [(c[0], c[1], h) for c in P[p][1] for h in HZ]; ev = np.array([k[0] for k in keys]); dr = np.array([k[1] for k in keys]); hz = np.array([k[2] for k in keys]); good = P[p][11]
    SETS = [("all", good), ("up events", good & (dr > 0)), ("down events", good & (dr < 0)), ("without E10", good & (ev != 10)), ("without E13, E08", good & ~np.isin(ev, [8, 13])), ("without E10 and E15", good & ~np.isin(ev, [10, 15]))] + [(f"{h} min", good & (hz == h)) for h in HZ]
    for nm, k in SETS:
        for a, lab in (("h", "move"), ("x", "vs average stock"), ("d", "entry 1 bar later")):
            M = fl(p, a)[:, k]; full = np.isfinite(M).sum(1) >= .5 * k.sum(); y = np.nanmean(M[full], 1); mm, s, n = nw(y); mu = np.nanmean(M, 0); r = dict(period=p, cells=k.sum(), group=nm, measure=lab, negative=(mu < 0).sum(), mean_of_cells=mu.mean(), pooled_day=mm, nw_t=mm / s, day_t=S.ts(y)[1], days=n)
            if nm == "all": I = idx(len(y), 10, 4000, 9); yc = y - mm; bt = yc[I].mean(1); r["boot_p"] = (np.abs(bt) >= abs(mm)).mean(); MC = np.where(np.isfinite(M), M - mu, np.nan); J = idx(len(M), 10, 1000, 8); cnt = np.array([(np.nanmean(MC[i], 0) < 0).sum() for i in J]); r["p_count"] = (cnt >= (mu < 0).sum()).mean(); r["null95_count"] = np.quantile(cnt, .95); w = np.sort(-y)[::-1]; r["wo_best"] = -w[1:].mean(); r["best_share"] = w[0] / w.sum()
            R.append(r)
R = pd.DataFrame(R); print(R.round(3).to_string()); R.to_csv(RES / "sk2_pooled.csv", index=False, float_format="%.4f")
g = Z[(Z.days_rec >= 60)].groupby(["ev", "name", "dir"]).agg(main=("move_main", "mean"), rec=("move_rec", "mean"), negm=("move_main", lambda x: (x < 0).sum()), negr=("move_rec", lambda x: (x < 0).sum())); print(g.round(2).to_string()); say("same sign both periods", (np.sign(Z.move_main) == np.sign(Z.move_rec)).sum(), "correlation of cells", np.corrcoef(Z.move_main, Z.move_rec)[0, 1].round(2))
# E10 DOWN, bought: + = profit side
Q = []; W = []
for h in (60, 120):
    s = {}
    for p in P:
        e = K[p]; e["g"] = -e[f"h{h}"]; e["net"] = e.g - e.cost; e["xs"] = -e[f"x{h}"] ; d = e.groupby("date").agg(g=("g", "mean"), net=("net", "mean"), xm=("xs", "mean"), n=("net", "size"), sn=("net", "sum"), sg=("g", "sum")); f = d[d.n >= 3]
        for nm, y in (("gross", f.g), ("net", f.net), ("net vs avg stock", f.xm - (f.g - f.net))): s[p, nm] = nw(y.to_numpy()) + (S.ts(y.to_numpy())[1],)
        for nm, c in (("trade gross", "sg"), ("trade net", "sn")): mm, x = clus(d[[c]].to_numpy(), d[["n"]].to_numpy(float)); s[p, nm] = (mm[0], x[0], len(d), mm[0] / x[0])
        srt = np.sort(f.net)[::-1]; bins = pd.cut(d.n, [0, 2, 5, 15, 50, 5000]); W += [dict(min=h, period=p, what=f"day with {b_} events", days=len(z), n=z.n.sum(), net_day=z.net.mean(), day_t=S.ts(z.net.to_numpy())[1], net_trade=z.sn.sum() / z.n.sum()) for b_, z in d.groupby(bins, observed=True)]
        top = d.sort_values("n", ascending=False); k10 = int(len(d) * .1); W.append(dict(min=h, period=p, what="busiest 10% of days: share of events", days=k10, n=top.n[:k10].sum(), net_day=top.net[:k10].mean(), net_trade=top.sn[:k10].sum() / top.n[:k10].sum(), share=top.n[:k10].sum() / d.n.sum(), corr=np.corrcoef(np.log(d.n), d.net)[0, 1])) 
        ge = np.random.default_rng(3)
        for how in ("first 5 by clock", "random 5 (not tradable)"):
            Y = []; TR = []
            for _ in range(20):
                z = e.assign(u=ge.random(len(e))); z = z.sort_values(["date", "k", "u"] if how[0] == "f" else ["date", "u"]).groupby("date").head(5); zz = z.groupby("date").net.agg(["sum", "size"]); Y.append(zz["sum"] / zz["size"]); TR.append((zz["sum"].sum() / zz["size"].sum(), *clus(zz[["sum"]].to_numpy(), zz[["size"]].to_numpy(float))[1], z.g.mean()))
            y = pd.concat(Y, axis=1).mean(axis=1); q_ = np.sort(y)[::-1]; tr = np.mean(TR, 0); mm, sx, n = nw(y.to_numpy()); W.append(dict(min=h, period=p, what=how, days=n, n=len(z), net_day=mm, day_t=S.ts(y.to_numpy())[1], nw_t=mm / sx, wo_best=q_[1:].mean(), best_share=q_[0] / q_.sum(), net_trade=tr[0], trade_t=tr[0] / tr[1], gross_trade=tr[2]))
        W.append(dict(min=h, period=p, what="no cap", days=len(f), n=len(e), net_day=f.net.mean(), day_t=S.ts(f.net.to_numpy())[1], wo_best=srt[1:].mean(), best_share=srt[0] / srt.sum(), net_trade=e.net.mean(), trade_t=s[p, "trade net"][3], gross_trade=e.g.mean()))
        yr = f.groupby(f.index.str[:4]).agg(net=("net", "mean"), g=("g", "mean"), days=("n", "size"), n=("n", "sum")); print(h, p, yr.round(1).T.to_string())
    for nm in ("gross", "net", "net vs avg stock", "trade gross", "trade net"):
        (m1, s1, n1, t1), (m2, s2, n2, t2) = s["MAIN", nm], s["RECENT", nm]; dd = m1 - m2; sd = np.hypot(s1, s2); w = np.array([n1, n2]) / (n1 + n2); pm = w @ [m1, m2]; ps = np.hypot(w[0] * s1, w[1] * s2); iv = np.array([s1 ** -2, s2 ** -2]); iv /= iv.sum()
        Q.append(dict(min=h, measure=nm, main=m1, main_se=s1, main_days=n1, main_t=m1 / s1, recent=m2, rec_se=s2, rec_days=n2, rec_t=m2 / s2, diff=dd, diff_se=sd, diff_t=dd / sd, diff_p=2 * norm.sf(abs(dd / sd)), pooled=pm, pooled_se=ps, pooled_t=pm / ps, invvar=iv @ [m1, m2], power_if_main=norm.sf(1.96 - m1 / s2), power_if_half=norm.sf(1.96 - m1 / 2 / s2), days_needed80=(2.8 * s2 / m1) ** 2 * n2, p_rec_above0_if_main=norm.cdf(m1 / s2), p_this_low_if_main=norm.cdf((m2 - m1) / s2)))
Q = pd.DataFrame(Q); print(Q.round(3).T.to_string()); Q.to_csv(RES / "sk2_e10.csv", index=False, float_format="%.4f"); W = pd.DataFrame(W); print(W.round(2).to_string()); W.to_csv(RES / "sk2_crowd.csv", index=False, float_format="%.4f"); print(Z[(Z.ev == 10) & (Z.dir == "down")].round(2).T.to_string()); say("done")
