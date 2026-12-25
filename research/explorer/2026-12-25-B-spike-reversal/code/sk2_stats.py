"""B11 skeptic 2: attack on the inference (both directions). EVERYTHING here is post hoc and cannot be a finding.
Reads results/t1_days.csv (row = index x day x trigger), the 5-minute bars, and re-runs the 24 setups on FIT ONLY (never non-finalists on CHECK).
Returns in bp before costs, + = spike reversed, unless a column says net R. One value per day.
Out: sk2_tests.csv (long table: block, look, sample, n, est, se, t, p ...), sk2_power.csv, sk2_finalists.csv.
Run: B11_DATA=<bars> python code/sk2_stats.py        Educational only - not financial advice."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, numpy as np, pandas as pd
from scipy import stats
rng = np.random.default_rng(22); rows = []
def add(block, look, sample, n, est, se=np.nan, t=None, p=None, note=""):
    t = est / se if t is None and se == se else t; p = 2 * stats.t.sf(abs(t), n - 1) if p is None and t is not None else p
    rows.append(dict(block=block, look=look, sample=sample, days=n, est=est, se=se, t=t, p=p, note=note))
def mt(block, look, sample, v, note=""):
    v = np.asarray(v, float); v = v[~np.isnan(v)]; add(block, look, sample, len(v), v.mean(), v.std(ddof=1) / len(v) ** .5, note=note)
SPL = {"FIT+CHECK": lambda i: i < "2024-11-01", "FIT": lambda i: i <= "2020-12-31", "CHECK": lambda i: (i > "2020-12-31") & (i < "2024-11-01"),
       "RECENT": lambda i: i >= "2025-03-01", "CHECK+RECENT": lambda i: i > "2020-12-31"}

def main():
    A = pd.read_csv(lib.RES + "/t1_days.csv"); A["date"] = A.date.astype(str)
    D = {s: lib.bars(s) for s in ("SPY", "QQQ")}; O = {s: lib.wide(d, "o") for s, d in D.items()}; C = {s: lib.wide(d, "c") for s, d in D.items()}
    # usual size (prior 20 sessions, RMS) of the entry-to-15:55 return at that entry minute; restarts after the locked gap
    R = {s: 1e4 * np.log(1 / O[s].div(C[s][lib.FLAT], axis=0)) for s in D}; V = {}
    for s in R:
        f = lambda x: np.sqrt((x ** 2).rolling(20, min_periods=20).mean().shift(1)); g = R[s].index >= "2025-03-01"; V[s] = pd.concat([f(R[s][~g]), f(R[s][g])])
    A["usual"] = [V[s].at[d, m] for s, d, m in zip(A.sym, A.date, A.entry_min)]; assert A.usual.notna().all()
    A["scaled"] = A.rev_bp / A.usual; A["scaled_adj"] = A.rev_adj_bp / A.usual; A["mult"] = A.z.abs()
    E = A[A.trigger.str.contains("k3")]; E25 = A[A.trigger.str.contains("2.5")]
    g = E.groupby("date"); P = g.agg(v=("rev_bp", "mean"), adj=("rev_adj_bp", "mean"), sc=("scaled", "mean"), sca=("scaled_adj", "mean"), u=("usual", "mean"), n=("sym", "size"), nd=("dir", "nunique"), shaky=("shaky", "first"), mult=("mult", "mean"))
    PR = P[P.index < "2024-11-01"]
    # ---- 1 overlap of SPY and QQQ
    two = E[E.date < "2024-11-01"].pivot(index="date", columns="sym", values="rev_bp").dropna(); same = P.loc[two.index].nd == 1
    add("1 overlap", "correlation of SPY and QQQ reversal, days both spike, same direction", "FIT+CHECK", int(same.sum()), two[same].corr().iloc[0, 1])
    ev = E[E.date < "2024-11-01"].rev_bp; mt("1 overlap", "WRONG way: 960 events as if independent", "FIT+CHECK", ev, "for contrast; days column = events")
    gs = E[E.date < "2024-11-01"].assign(d=lambda x: x.rev_bp - x.rev_bp.mean()).groupby("date").d.sum(); add("1 overlap", "event-weighted, clustered by day", "FIT+CHECK", len(gs), ev.mean(), (gs ** 2).sum() ** .5 / len(ev))
    for s in ("SPY", "QQQ"): mt("1 overlap", s + " alone", "FIT+CHECK", E[(E.sym == s) & (E.date < "2024-11-01")].rev_bp)
    mt("1 overlap", "without days SPY and QQQ spiked opposite ways", "FIT+CHECK", PR[PR.nd == 1].v)
    op = PR[PR.nd == 2].v; mt("1 overlap", "ONLY days SPY and QQQ spiked opposite ways", "FIT+CHECK", op, f"{op.sum() / PR.v.sum():.0%} of P1's total")
    # that group is defined with hindsight for the FIRST spike of the day (the later, opposite spike is itself the reversal). Split by order of arrival
    w = E[E.date.isin(op.index)].sort_values(["date", "close_min"]).groupby("date"); fi, la = w.first(), w.last(); gap = la.close_min - fi.close_min
    mt("1 overlap", "opposite days: first spike (hindsight: later opposite spike)", "FIT+CHECK", fi[gap > 0].rev_bp); mt("1 overlap", "opposite days: second spike (known at entry)", "FIT+CHECK", la[gap > 0].rev_bp)
    fr = [s * -1e4 * (np.log(O[y].at[d, m2] / O[y].at[d, m1])) for d, y, s, m1, m2 in zip(fi.index, fi.sym, fi.dir, fi.entry_min, la.entry_min)]
    mt("1 overlap", "opposite days: first spike, part earned before the second spike's entry", "FIT+CHECK", np.array(fr)[(gap > 0).values])
    mt("1 overlap", "opposite days: both spikes on the same bar", "FIT+CHECK", op[(gap == 0).values])
    pq = E[(E.date >= "2025-03-01")]; pq = pq[pq.groupby("date").dir.transform("nunique") == 2]; mt("1 overlap", "ONLY opposite days", "RECENT", pq.groupby("date").rev_bp.mean())
    qq = pq.sort_values(["date", "close_min"]).groupby("date"); g2 = qq.close_min.last() - qq.close_min.first(); mt("1 overlap", "opposite days: second spike (known at entry)", "RECENT", qq.rev_bp.last()[g2 > 0])
    sr = E[E.date < "2024-11-01"]; mt("1 overlap", "P1 in simple returns (log vs simple check)", "FIT+CHECK", (-sr.dir * (sr.exit / sr.entry - 1) * 1e4).groupby(sr.date).mean())
    mt("1 overlap", "single-index days", "FIT+CHECK", PR[PR.n == 1].v); mt("1 overlap", "both-index days", "FIT+CHECK", PR[(PR.n == 2)].v)
    x = PR.v - PR.v.mean(); cal = {d: i for i, d in enumerate(C["SPY"].index)}
    for lab, k in (("week", pd.to_datetime(PR.index).strftime("%G%V")), ("month", PR.index.str[:7]), ("quarter", [d[:4] + str((int(d[5:7]) - 1) // 3) for d in PR.index])):
        q = x.groupby(np.asarray(k)).sum(); G = len(q); add("1 overlap", f"P1 clustered by {lab}", "FIT+CHECK", len(x), PR.v.mean(), (G / (G - 1) * (q ** 2).sum()) ** .5 / len(x), note=f"{G} clusters")
    # ---- 2 heavy tails
    for sm, f in SPL.items():
        z = P[f(P.index)]; s = np.sort(z.v)
        for k in (0, 1, 2, 5): 
            if k: mt("2 tails", f"without best {k}", sm, s[:-k]); mt("2 tails", f"without worst {k}", sm, s[k:]); mt("2 tails", f"without best and worst {k}", sm, s[k:-k])
        w = stats.mstats.winsorize(s, (.05, .05)).data; mt("2 tails", "5% winsorised each side (plain se, a bit too tight)", sm, w)
        tm = stats.trim_mean(s, .1); h = int(.1 * len(s)); sw = stats.mstats.winsorize(s, (.1, .1)).data.std(ddof=1); add("2 tails", "10% trimmed mean (Yuen se)", sm, len(s), tm, sw / (.8 * len(s) ** .5))
        up = int((z.v > 0).sum()); add("2 tails", "sign test, share of days reversed", sm, len(z), up / len(z), p=stats.binomtest(up, len(z)).pvalue)
        upa = int((z.adj > 0).sum()); add("2 tails", "sign test after drift removal", sm, len(z), upa / len(z), p=stats.binomtest(upa, len(z)).pvalue)
        b = np.array([np.median(rng.choice(s, len(s))) for _ in range(4000)]); add("2 tails", "median, bp (bootstrap by day)", sm, len(z), np.median(s), b.std())
        add("2 tails", "signed-rank test (est = median)", sm, len(z), np.median(s), p=stats.wilcoxon(z.v).pvalue)
        mt("2 tails", "vol-scaled reversal, x usual entry-to-15:55 move", sm, z.sc); mt("2 tails", "vol-scaled, drift removed", sm, z.sca)
        wt = 1 / z.u ** 2; m = (wt * z.v).sum() / wt.sum(); add("2 tails", "inverse-variance weighted mean, bp (robust se)", sm, len(z), m, ((wt * (z.v - m)) ** 2).sum() ** .5 / wt.sum())
        m = (wt * z.adj).sum() / wt.sum(); add("2 tails", "inverse-variance weighted, drift removed, bp", sm, len(z), m, ((wt * (z.adj - m)) ** 2).sum() ** .5 / wt.sum())
        mt("3 drift", "P1 drift removed", sm, z.adj)
    for lab, a, b in (("without Feb-Apr 2020", "2020-02-20", "2020-04-30"), ("without Feb 2018", "2018-02-01", "2018-02-28"), ("without 2022", "2022-01-01", "2022-12-31")): mt("2 tails", lab, "FIT+CHECK", PR[~((PR.index >= a) & (PR.index <= b))].v)
    # ---- 3 drift control: base uses the same calendar year (looks ahead). Redo with prior-250-session base, and add the base's own noise by bootstrapping ordinary days
    U = E[(E.dir > 0) & (E.date < "2024-11-01")].copy()
    for s in D: 
        q = R[s].copy(); q[q.index.isin(E[E.sym == s].date)] = np.nan; tr = q.rolling(250, min_periods=60).mean().shift(1); al = q[q.index < "2024-11-01"].mean()
        i = U.sym == s; U.loc[i, "tr"] = [-(r - (tr.at[d, m] if d in tr.index else np.nan)) for r, d, m in zip(-U[i].rev_bp, U[i].date, U[i].entry_min)]
        U.loc[i, "allb"] = [-(r - al[m]) for r, m in zip(-U[i].rev_bp, U[i].entry_min)]
    mt("3 drift", "P2 raw (no drift removal)", "FIT+CHECK", U.groupby("date").rev_bp.mean()); mt("3 drift", "P2 base = prior 250 sessions", "FIT+CHECK", U.groupby("date").tr.mean()); mt("3 drift", "P2 base = all years pooled", "FIT+CHECK", U.groupby("date").allb.mean())
    u = U.groupby("date").rev_adj_bp.mean(); s = np.sort(u)
    for k in (1, 2, 5): mt("3 drift", f"P2 without best {k}", "FIT+CHECK", s[:-k]); mt("3 drift", f"P2 without worst {k}", "FIT+CHECK", s[k:]); mt("3 drift", f"P2 without best and worst {k}", "FIT+CHECK", s[k:-k])
    mt("3 drift", "P2 vol-scaled, drift removed", "FIT+CHECK", U.groupby("date").scaled_adj.mean())
    dn = E[(E.dir < 0) & (E.date < "2024-11-01")]; mt("3 drift", "down spikes, drift removed", "FIT+CHECK", dn.groupby("date").rev_adj_bp.mean()); mt("3 drift", "down spikes vol-scaled, drift removed", "FIT+CHECK", dn.groupby("date").scaled_adj.mean())
    bs = [] ; qd = {s: R[s][~R[s].index.isin(E[E.sym == s].date)] for s in D}; days = {y: [d for d in R["SPY"].index if d[:4] == y and d < "2024-11-01"] for y in sorted(U.date.str[:4].unique())}
    ud = U.date.unique(); gu = {d: x for d, x in U.groupby("date")}; r0 = {(s, y): qd[s][qd[s].index.str[:4] == y] for s in D for y in days}
    for _ in range(400):
        base = {}
        for y in days:
            pick = pd.Series(rng.choice(days[y], len(days[y]))).value_counts()
            for s in D: x = r0[s, y]; w = pick.reindex(x.index).fillna(0).values; base[s, y] = pd.Series(w @ x.fillna(0).values / w.sum(), x.columns)
        b = np.array([r + base[s, d[:4]][m] for s, d, r, m in zip(U.sym, U.date, U.rev_bp, U.entry_min)])
        dv = pd.Series(b).groupby(U.date.values).mean().values; bs.append(rng.choice(dv, len(dv)).mean())
    add("3 drift", "P2 with the drift estimate's own noise bootstrapped", "FIT+CHECK", len(u), u.mean(), np.std(bs))
    # ---- 4 stability
    y = PR.v.groupby(PR.index.str[:4]).agg(["mean", "std", "size"]); w = y["size"] / y["std"] ** 2; Q = (w * (y["mean"] - (w * y["mean"]).sum() / w.sum()) ** 2).sum()
    add("4 stability", "9 years equal? (chi2, 8 df)", "FIT+CHECK", len(PR), Q, p=stats.chi2.sf(Q, 8)); q = PR[PR.index.str[:4] != "2022"]; yy = y.drop("2022"); w = yy["size"] / yy["std"] ** 2; Q = (w * (yy["mean"] - (w * yy["mean"]).sum() / w.sum()) ** 2).sum()
    add("4 stability", "8 years without 2022 equal? (chi2, 7 df)", "FIT+CHECK", len(q), Q, p=stats.chi2.sf(Q, 7))
    a, b = PR[PR.index <= "2020-12-31"], PR[PR.index > "2020-12-31"]
    def diff(l, a, b): r = stats.ttest_ind(a, b, equal_var=False); add("4 stability", l, "FIT+CHECK", len(a) + len(b), a.mean() - b.mean(), t=r.statistic, p=r.pvalue)
    diff("P1 FIT minus CHECK", a.v, b.v); diff("P1 vol-scaled FIT minus CHECK", a.sc, b.sc)
    h = PR[PR.shaky.notna()]; cell = {(f, k): h[(h.index <= "2020-12-31") == f][lambda x: x.shaky == k].v for f in (True, False) for k in (0, 1)}
    m = (cell[True, 1].mean() - cell[True, 0].mean()) - (cell[False, 1].mean() - cell[False, 0].mean()); se = sum(c.var(ddof=1) / len(c) for c in cell.values()) ** .5; add("4 stability", "P4 gap: FIT minus CHECK", "FIT+CHECK", len(h), m, se)
    vv = PR.v.values; obs = max(abs(t) for t in (x.v.mean() / x.v.sem() for _, x in P[P.index < "2027"].groupby(P.index.str[:4]))); yr = P.index.str[:4].values; al = P.v.values; mx = []
    U1 = [np.flatnonzero(yr == k) for k in np.unique(yr)]
    sg = rng.choice([-1., 1.], (4000, len(al))) * al; T = np.stack([sg[:, i].mean(1) / (sg[:, i].std(1, ddof=1) / len(i) ** .5) for i in U1]); add("4 stability", "largest |t| of 11 years (2022) against sign flips", "all", len(al), obs, p=(np.abs(T).max(0) >= obs).mean())
    for k in ("sc", "v"): 
        a, b = h[h.shaky == 1][k], h[h.shaky == 0][k]; r = stats.ttest_ind(a, b, equal_var=False); add("4 stability", "P4 " + ("vol-scaled" if k == "sc" else "rank test (bp, est = median gap)"), "FIT+CHECK", len(h), a.mean() - b.mean() if k == "sc" else a.median() - b.median(), t=r.statistic if k == "sc" else None, p=r.pvalue if k == "sc" else stats.mannwhitneyu(a, b).pvalue)
    # ---- 5 dose
    G = E25.groupby("date").agg(v=("rev_bp", "mean"), sc=("scaled", "mean"), a=("rev_adj_bp", "mean"), mult=("mult", "mean"), size=("move", lambda x: 1e4 * x.abs().mean()), up=("dir", "mean")); H = G[G.index < "2024-11-01"]
    for lab, x, v in (("P3 as filed", H.mult, H.v), ("vol-scaled outcome", H.mult, H.sc), ("drift removed", H.mult, H.a), ("dose = raw size, vol-scaled outcome", H["size"], H.sc)):
        r = stats.spearmanr(x, v); add("5 dose", lab, "FIT+CHECK", len(H), r.statistic, p=r.pvalue)
    k = stats.kendalltau(H.mult, H.v); add("5 dose", "Kendall tau", "FIT+CHECK", len(H), k.statistic, p=k.pvalue)
    for lab, v in (("bp per 1x of multiple", H.v), ("usual moves per 1x", H.sc)):
        X = np.c_[np.ones(len(H)), H.mult]; bt = np.linalg.lstsq(X, v, rcond=None)[0]; e = v.values - X @ bt; I = np.linalg.inv(X.T @ X); se = (I @ (X.T * e ** 2) @ X @ I)[1, 1] ** .5; add("5 dose", "straight line, " + lab, "FIT+CHECK", len(H), bt[1], se)
    for lo, hi in ((2.5, 3), (3, 4), (4, 6), (6, 99)): z = H[(H.mult >= lo) & (H.mult < hi)]; mt("5 dose", f"bucket {lo}-{hi}x, bp", "FIT+CHECK", z.v); mt("5 dose", f"bucket {lo}-{hi}x, vol-scaled", "FIT+CHECK", z.sc)
    # ---- 6 the 30 wider cells + 5 primary horizons, one joint day-level sign flip (keeps all overlap between cells)
    HZ = [15, 30, 60, 120, "1555"]; M, names = [], []
    for lab, W, kk, sz in (("W15 k3", 15, 3, None), ("W15 k2.5", 15, 2.5, None), ("W15 k4", 15, 4, None), ("W15 k6", 15, 6, None), ("W30 k3", 30, 3, None), ("W30 k4", 30, 4, None), ("W15 1pct", 15, 0, .01)):
        e = pd.concat([lib.events(s, W, kk, D[s], sz) for s in D]); 
        for hz in HZ:
            e["r"] = [-r.dir * (C[r.sym].at[r.date, lib.FLAT if hz == "1555" else r.close_min + hz - 5] / O[r.sym].at[r.date, r.close_min] - 1) * 1e4 for r in e.itertuples()]
            M.append(e.groupby("date").r.mean()); names.append(f"{lab} {hz}")
        if lab == "W15 k6":
            z = M[-1]
            for sm, f in SPL.items(): mt("6 cells", "6x spike to 15:55", sm, z[f(z.index)])
            z = np.sort(z[z.index < "2024-11-01"]); mt("6 cells", "6x without best 2", "FIT+CHECK", z[:-2]); mt("6 cells", "6x without best 5", "FIT+CHECK", z[:-5])
    M = pd.concat(M, axis=1, keys=names); M = M[M.index < "2024-11-01"]
    maxt(M, "6 cells", "largest |t| of 35 cells (30 wider + 5 primary)"); maxt(M[[n for n in names if n.endswith("1555")]], "6 cells", "largest |t| of the 7 cells at 15:55")
    c = (H.mult >= 4).mean(); add("5 dose", "share of P3 days with a multiple of 4x or more (first-crossing trigger caps the dose)", "FIT+CHECK", len(H), c, note=f"median {H.mult.median():.2f}x, 95th pct {H.mult.quantile(.95):.2f}x")
    # ---- 8 live: 14 / 15 day values; exact-ish sign flips
    L = pd.read_csv(lib.RES + "/t4_live.csv"); L = L[L.table == "day"]
    for s in ("SPY", "QQQ"):
        q = L[L["index"] == s].pivot(index="day" if L.day.notna().all() else "date", columns="cut", values=["event", "diff"])
        for lab, v in (("with minus against, R", q["event"]["with"] - q["event"]["against"]), ("with minus baseline, R", q["diff"]["with"]), ("against minus baseline, R", q["diff"]["against"])):
            v = v.dropna().astype(float).values; fl = np.abs((rng.choice([-1, 1], (20000, len(v))) * v).mean(1)); n = len(v)
            add("8 live", f"{s} {lab} (sign-flip p)", "Live", n, v.mean(), v.std(ddof=1) / n ** .5, p=(fl >= abs(v.mean()) - 1e-12).mean(), note=f"baseline noise not in se; median {np.median(v):+.3f}; without best 2: {np.sort(v)[:-2].mean():+.3f}; {int((v > 0).sum())} of {n} positive")
    T = pd.DataFrame(rows); T["lo95"], T["hi95"] = T.est - 1.96 * T.se, T.est + 1.96 * T.se; T.round(4).to_csv(lib.RES + "/sk2_tests.csv", index=False)
    # ---- 9 what is ruled out: power from the actual spread, 90% ranges (two one-sided tests at 5%)
    Z = pd.read_csv(lib.RES + "/t1_primary.csv"); Z = Z[Z["sample"] == "FIT+CHECK"].set_index("test"); pw = []
    for t, pre in (("P1", 10), ("P2", 15), ("P4", 21)):
        r = Z.loc[t]; pw.append(dict(test=t, est=r.est, se=r.se, prereg_mde80=pre, actual_mde80=2.802 * r.se, actual_mde80_strictest_holm=(2.498 + .842) * r.se, power_at_prereg_mde=stats.norm.sf(1.96 - pre / r.se), power_at_3bp=stats.norm.sf(1.96 - 3 / r.se) + stats.norm.cdf(-1.96 - 3 / r.se), power_at_5bp=stats.norm.sf(1.96 - 5 / r.se), lo95=r.lo, hi95=r.hi, lo90=r.est - 1.645 * r.se, hi90=r.est + 1.645 * r.se, prob_true_gt_cost_2p2_flat_prior=stats.norm.sf((2.2 - r.est) / r.se), prob_true_lt_minus_cost=stats.norm.cdf((-2.2 - r.est) / r.se)))
    pd.DataFrame(pw).round(3).to_csv(lib.RES + "/sk2_power.csv", index=False)
    pd.set_option("display.width", 260, "display.max_rows", 400, "display.max_colwidth", 95); print(T.round(3).to_string()); print(pd.DataFrame(pw).round(2).T)
    finalists()

def tcol(X):
    n = np.isfinite(X).sum(-2); m = np.nansum(X, -2) / n; s = np.sqrt((np.nansum(X ** 2, -2) - n * m ** 2) / (n - 1)); return m / (s / n ** .5)
def maxt(M, block, look, draws=4000):
    X = M.values; t = tcol(X); j = np.abs(t).argmax(); mx = np.concatenate([np.abs(tcol(rng.choice([-1., 1.], (200, len(X), 1)) * X)).max(-1) for _ in range(draws // 200)])
    add(block, look, "FIT+CHECK", int(np.isfinite(X[:, j]).sum()), t[j], p=(mx >= abs(t[j])).mean(), note=f"{M.columns[j]}; 95th pct of luck {np.quantile(mx, .95):.2f}; median {np.median(mx):.2f}")

def finalists():
    """24 setups on FIT only: is the best day t (0.20) better than the best of 24 under luck? Flip the sign of every setup's gross R on a day together, costs stay."""
    import t3_setups as t3
    _, E, W3, F = t3.load(True); t = t3.run({n: t3.make_plan(E, W3, n)[0] for n in t3.SETUPS}, F); assert t.day.max() <= "2020-12-31"
    N, Gr = [t.groupby(["day", "strategy"])[c].mean().unstack()[list(t3.SETUPS)] for c in ("R", "gross_R")]; K = Gr - N; o = []; obs = np.sort(tcol(N.values))[::-1]
    ref = pd.read_csv(lib.RES + "/t3_fit.csv").set_index("setup").day_t; assert np.allclose(pd.Series(tcol(N.values), N.columns), ref[N.columns], atol=2e-3)
    def rec(null, X, C):
        b, b2, k, pos = [], [], [], []
        for _ in range(25):
            f = rng.choice([-1., 1.], (200, len(X), 1)); Y = f * X - C; T = tcol(Y); s = np.sort(T, -1); b.append(s[:, -1]); b2.append(s[:, -2]); pos.append((T > 0).sum(-1))
        b, b2, pos = map(np.concatenate, (b, b2, pos)); o.append(dict(null=null, observed_best_t=obs[0], observed_second_t=obs[1], luck_median_best_t=np.median(b), luck_95th_best_t=np.quantile(b, .95), p_best=(b >= obs[0]).mean(), p_second=(b2 >= obs[1]).mean(), observed_positive=int((obs > 0).sum()), luck_mean_positive=pos.mean(), days=len(X)))
    rec("no edge, costs paid (gross R flipped by day, costs kept)", Gr.values, K.values); rec("no edge even after costs (net R centred, then flipped)", (N - N.mean()).values, 0.); rec("gross R: best of 24 before costs", Gr.values, 0.)
    g = np.sort(tcol(Gr.values))[::-1]; o[-1].update(observed_best_t=g[0], observed_second_t=g[1], observed_positive=int((g > 0).sum()))
    b = np.concatenate([tcol(rng.choice([-1., 1.], (200, len(Gr), 1)) * Gr.values).max(-1) for _ in range(25)]); o[-1].update(p_best=(b >= g[0]).mean(), p_second=np.nan)
    # finalists: CHECK ranges, gross and net, trimmed; PASS bar needs t 2.52
    q = pd.read_csv(lib.RES + "/t3_trades.csv"); r = []
    for s in q.strategy.unique():
        for sm, f in SPL.items():
            x = q[(q.strategy == s) & f(q.day)].groupby("day")[["R", "gross_R"]].mean()
            for c in ("R", "gross_R"):
                v = np.sort(x[c].values); se = v.std(ddof=1) / len(v) ** .5; r.append(dict(setup=s, sample=sm, what="net R" if c == "R" else "before costs R", days=len(v), avg=v.mean(), t=v.mean() / se, lo95=v.mean() - 1.96 * se, hi95=v.mean() + 1.96 * se, median=np.median(v), wo_best1=v[:-1].mean(), wo_best2=v[:-2].mean(), wo_best5=v[:-5].mean(), wo_worst1=v[1:].mean(), wo_worst2=v[2:].mean(), wo_worst5=v[5:].mean(), avg_needed_80pct_power_at_t2p52=(2.52 + .842) * se))
    pd.concat([pd.DataFrame(o).assign(table="best of 24"), pd.DataFrame(r).assign(table="finalist trims")]).round(4).to_csv(lib.RES + "/sk2_finalists.csv", index=False)
    print(pd.DataFrame(o).round(3).T.to_string()); print(pd.DataFrame(r).round(3).to_string())
if __name__ == "__main__": main()
