"""B13 Part 3: the frozen survivors, the 7 mechanism classes and the RECENT-OLD link, scored once on 2021-01..2024-09 (E4, B13 one-off 5-minute simulator).
Usage: python t3_old.py power | score (score refuses to run without the saved power file, or twice). T3_TEST=1 = dry run on RECENT into T3_OUT. Educational only - not financial advice."""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd, lib
TEST = os.environ.get("T3_TEST") == "1"; OUT = Path(os.environ["T3_OUT"]) if TEST else lib.RES; CUT = "2026-01-01" if TEST else "2023-01-01"; B = 5000
SV = json.loads((lib.RES / "survivors.json").read_text()); IDS = SV["ids"]; k = len(IDS); Z80 = .8416
def get():
    d = lib.load("new") if TEST else lib.load("old", allow_old=True)
    if not TEST: assert d.date.min() >= "2021-01-04" and d.date.max() <= "2024-09-30"
    d = d[d.ok & d.trad & d.nx.notna()].copy(); d["base"] = d.m_g - d.m_c; d["ex"] = d.nx - d.base
    c = pd.read_parquet(lib.DATA / ("5Min_new" if TEST else "5Min_old") / "SPY.parquet", columns=["ts"]).ts; c = np.unique(pd.DatetimeIndex(c).strftime("%Y-%m-%d")); a, b = ("2024-10-01", "2026-12-23") if TEST else ("2021-01-04", "2024-09-30")
    c = c[(c >= a) & (c <= b)]; c = c[lib.usable(c)]; assert set(d.date) <= set(c); return d, c
def cube(d, cols, rules, days):
    """day x rule totals of each column and the counts"""
    d = d.dropna(subset=cols); d = d[d.id.isin(rules)]; r = pd.Categorical(d.id, categories=rules).codes; i = np.searchsorted(days, d.date.to_numpy(str)); A = np.zeros((len(cols) + 1, len(days), len(rules)))
    for j, c in enumerate(cols): np.add.at(A[j], (i, r), d[c].to_numpy(float))
    np.add.at(A[-1], (i, r), 1.); return A
def infl(S, N):
    """day influences of (mean over rules of the rule average); their root sum of squares is the day-clustered standard error"""
    n = N.sum(0); return ((S - N * (S.sum(0) / n)) / n).mean(1)
def se(S, N): v = infl(S, N); a = (N.sum(1) > 0).sum(); return float(np.sqrt((v ** 2).sum() * a / max(a - 1, 1)))
def weights(days, week=False, seed=1):
    rng = np.random.default_rng(seed)
    if not week: return rng.multinomial(len(days), np.ones(len(days)) / len(days), size=B).astype(float)
    w = pd.factorize(pd.to_datetime(days).to_period("W").astype(str))[0]; m = w.max() + 1; return rng.multinomial(m, np.ones(m) / m, size=B).astype(float)[:, w]
def draws(W, S, N):
    with np.errstate(all="ignore"): return (W @ S) / (W @ N)
def rng95(x): return [float(z) for z in np.nanpercentile(x, [2.5, 97.5])]
def elig(d):
    g = d.groupby("id"); T = pd.DataFrame({"n": g.size(), "days": g.date.nunique()}); c = d.groupby(["id", "date"]).size(); T["eff_days"] = c.groupby("id").sum() ** 2 / (c ** 2).groupby("id").sum(); return T
def power(d, days):
    ids = sorted(pd.read_csv(lib.RES / "p2_rules.csv").id); assert len(ids) == 111; T = elig(d).reindex(ids).fillna(0); m = pd.read_csv(lib.ROOT / "research/gen_pool_1222/pool.csv").set_index("pool_id").mechanism_class; T["mech"] = m
    T["n_excess"] = d.dropna(subset=["ex"]).groupby("id").size(); T["elig3a"] = (T.n >= 60) & (T.days >= 30) & (T.eff_days >= 15); T["elig3b"] = (T.n >= 60) & (T.days >= 20)
    have = [i for i in ids if T.n[i] > 0]; S, N = cube(d, ["nx"], have, days)
    T["se"] = pd.Series({i: se(S[:, [j]], N[:, [j]]) for j, i in enumerate(have)}); T["need80_k"] = (abs(Z(.05 / k)) + Z80) * T.se; T["need80_329"] = 3.29 * T.se; C = []
    for c, g in T.groupby("mech"):
        e = list(g.index[g.elig3b]); r = dict(cls=c, rules=len(g), eligible=len(e), testable=len(e) >= 3)
        if e: j = [have.index(i) for i in e]; s = se(S[:, j], N[:, j]); r.update(n=int(N[:, j].sum()), days=int((N[:, j].sum(1) > 0).sum()), se=s, need80=3.29 * s)
        C.append(r)
    C = pd.DataFrame(C).set_index("cls"); assert len(C) == 7
    j = [i for i, x in enumerate(have)]; s = se(S, N); info = dict(sessions=len(days), rules_with_trades=len(have), eligible_3a_style=int(T.elig3a.sum()), eligible_3b=int(T.elig3b.sum()), k=k, median_class_need80=float(C.need80[C.testable].median()), median_3a_need80_k=float(T.loc[IDS].need80_k.median()), median_3a_need80_329=float(T.loc[IDS].need80_329.median()), se_all111=s)
    T.round(5).to_csv(OUT / "t3_power_rules.csv", index_label="id"); C.round(5).to_csv(OUT / "t3_power_classes.csv"); (OUT / "t3_power.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info)); print("3a rules\n", T.loc[IDS].round(3).to_string()); print("3b classes\n", C.round(3).to_string())
def Z(a): from statistics import NormalDist; return NormalDist().inv_cdf(a)
def score(d, days):
    P = pd.read_csv(OUT / "t3_power_rules.csv").set_index("id"); assert not (OUT / "t3_verdict.json").exists(), "already scored"; assert P.n.sum() == len(d)
    early = d.date < CUT; W, WW = weights(days), weights(days, True); y = d.date.str[:4]; T = lib.table(d)
    # every rule, description
    for c, q in (("gross", "nx_g"), ("cost", "nx_c")): T[c] = d.groupby("id")[q].mean()
    e = d.dropna(subset=["ex"]); X = lib.table(e, "ex"); T["excess"], T["excess_t"], T["excess_n"] = X.avg, X.t, X.n; T["base"] = e.groupby("id").base.mean(); T["gross_ex"] = (e.nx_g - e.m_g).groupby(e.id).mean()
    T["first"], T["second"] = d[early].groupby("id").nx.mean(), d[~early].groupby("id").nx.mean()
    for a in sorted(y.unique()): T["y" + a] = d[y == a].groupby("id").nx.mean()
    T["mech"], T["elig3a"], T["elig3b"] = P.mech, P.elig3a, P.elig3b
    # 3a
    p = {i: lib.flip_p(lib.day_total(d.nx[d.id == i], d.date[d.id == i])) if P.elig3a[i] else 1. for i in IDS}; h = lib.holm(p); A = T.reindex(IDS).copy(); A["p"], A["p_holm"] = pd.Series(p), pd.Series(h)
    S, N = cube(d, ["nx"], IDS, days); D = draws(W, S, N); A["lo"], A["hi"] = np.nanpercentile(D, [2.5, 97.5], axis=0)
    K = pd.DataFrame({"eligible": P.elig3a[IDS], "avg>0": A.avg > 0, "eq_day>0": A.eq_day > 0, "wo_best>0": A.wo_best > 0, "share<50%": A.best_share < .5, "holm<.05": A.p_holm < .05, "t>=1.5": A.t >= 1.5, "excess>0,t>=1.5": (A.excess > 0) & (A.excess_t >= 1.5), "2021-22>0": A["first"] > 0, "2023-24>0": A.second > 0}); A = A.join(K); A["PASS"] = K.all(axis=1)
    # 3b
    R, ZD, pb = [], {}, {}
    for c, g in P.groupby("mech"):
        ids = list(g.index[g.elig3b]); r = dict(cls=c, rules=len(g), eligible=len(ids), testable=len(ids) >= 3); pb[c] = 1.
        if ids:
            S, Sg, Sc, N = cube(d, ["nx", "nx_g", "nx_c"], ids, days); n = N.sum(0); z = (S / n).mean(1); Xs, Xn = cube(d, ["ex"], ids, days); zx = (Xs / Xn.sum(0)).mean(1); b = int(z.argmax()); keep = np.arange(len(days)) != b; q = d.id.isin(ids); sel = d[q]; ea = days < CUT
            if r["testable"]: pb[c] = lib.flip_p(z)
            dw = np.nanmean(draws(W, S, N), 1); ww = np.nanmean(draws(WW, S, N), 1); dm = sel.groupby("date").nx.mean()
            r.update(n=int(n.sum()), days=int((N.sum(1) > 0).sum()), avg=z.sum(), t=z.sum() / se(S, N), lo=rng95(dw)[0], hi=rng95(dw)[1], wk_lo=rng95(ww)[0], wk_hi=rng95(ww)[1], gross=(Sg.sum(0) / n).mean(), cost=(Sc.sum(0) / n).mean(), wo_best=z.sum() - z[b], wo_best_reavg=np.nanmean(S[keep].sum(0) / N[keep].sum(0)),
                     best_share=z[b] / z.sum() if z.sum() > 0 else np.nan, best_day=days[b], eq_day=T.eq_day[ids].mean(), eq_day_pooled=dm.mean(), excess=zx.sum(), excess_t=zx.sum() / se(Xs, Xn), first=z[ea].sum(), second=z[~ea].sum(), first_avg=T["first"][ids].mean(), second_avg=T.second[ids].mean(), rules_pos=int((T.avg[ids] > 0).sum()), p=pb[c]); ZD[c] = z
        R.append(r)
    C = pd.DataFrame(R).set_index("cls"); C["p"] = pd.Series(pb); C["p_holm"] = pd.Series(lib.holm(pb))
    Q = pd.DataFrame({"tested": C.testable, "avg>0": C.avg > 0, "holm<.05": C.p_holm < .05, "wo_best>0": C.wo_best > 0, "share<50%": C.best_share < .5, "eq_day>0": C.eq_day > 0, "excess>0,t>=1.5": (C.excess > 0) & (C.excess_t >= 1.5), "2021-22>0": C["first"] > 0, "2023-24>0": C.second > 0}); C = C.join(Q); C["SURVIVES"] = Q.all(axis=1); C["no_useful_edge"] = C.testable & (C.hi < .05)
    # 3c
    r0 = lib.load("new"); r0 = r0[r0.ok & r0.trad & r0.nx.notna()]; E = elig(r0); L = {}; rd = np.unique(r0.date); W2 = weights(rd, seed=2)
    for lab, ids in (("eligible both", [i for i in P.index if P.elig3b[i] and E.n.get(i, 0) >= 60 and E.days[i] >= 20]), ("all with trades", [i for i in P.index if P.n[i] > 0 and i in E.index])):
        o, n = cube(d, ["nx", "nx_g"], ids, days), cube(r0, ["nx", "nx_g"], ids, rd)
        for j, c in enumerate(("after costs", "before costs")):
            f = lambda a, b: pd.Series(a).corr(pd.Series(b), method="spearman"); x, w = o[j].sum(0) / o[-1].sum(0), n[j].sum(0) / n[-1].sum(0); a, b = draws(W[:2000], o[j], o[-1]), draws(W2[:2000], n[j], n[-1]); L[f"{lab}, {c}"] = dict(rules=len(ids), rho=float(f(x, w)), range=rng95([f(a[i], b[i]) for i in range(2000)]))
    # all rules together
    al = [i for i in P.index if P.n[i] > 0]; F = {}; S = cube(d, ["nx", "nx_g", "nx_c"], al, days); X = cube(d, ["ex", "base"], al, days)
    def one(lab, S, N, W=W): F[lab] = dict(rules=int((N.sum(0) > 0).sum()), avg=float(np.nanmean(S.sum(0) / np.where(N.sum(0) > 0, N.sum(0), np.nan))), range=rng95(np.nanmean(draws(W, S, N), 1)))
    with np.errstate(all="ignore"):
        one("before costs", S[1], S[-1]); one("cost", S[2], S[-1]); one("after costs", S[0], S[-1]); one("after costs, weekly blocks", S[0], S[-1], WW); M = np.where(S[-1] > 0, S[0] / S[-1], 0.); one("equal-day", M, (S[-1] > 0) * 1.); one("excess", X[0], X[-1]); one("average short, same minute", X[1], X[-1])
        for a in sorted(y.unique()): w = np.char.startswith(days.astype(str), a); one(a, S[0] * w[:, None], S[-1] * w[:, None]); one(a + " excess", X[0] * w[:, None], X[-1] * w[:, None])
        ei = [al.index(i) for i in al if P.elig3b[i]]; one("after costs, eligible rules", S[0][:, ei], S[-1][:, ei])
        z = (S[0] / S[-1].sum(0)).mean(1); F["day view of after costs"] = dict(n=int(S[-1].sum()), days=int((S[-1].sum(1) > 0).sum()), t=float(z.sum() / se(S[0], S[-1])), wo_best=float(z.sum() - z.max()), best_share=float(z.max() / z.sum()) if z.sum() > 0 else None, best_day=str(days[z.argmax()]))
    pos = {c: int((T[c] > 0).sum()) for c in ("avg", "gross", "eq_day", "wo_best", "excess")}; pos["avg, eligible"] = int((T.avg[T.elig3b] > 0).sum()); pos["t>=2"] = int((T.t >= 2).sum()); pos["t<=-2"] = int((T.t <= -2).sum())
    info = json.loads((OUT / "t3_power.json").read_text()); v = "PASS" if A.PASS.any() and not SV["none_survived"] else "PROMISING" if C.SURVIVES.any() else "FAIL"; under = v == "FAIL" and (info["median_class_need80"] > .1 or info["median_3a_need80_k"] > .1)
    T.round(5).to_csv(OUT / "t3_rules_old.csv"); A.round(5).to_csv(OUT / "t3_3a.csv"); C.round(5).to_csv(OUT / "t3_3b.csv"); pd.DataFrame(ZD, index=days).round(6).to_csv(OUT / "t3_class_days.csv")
    J = dict(verdict=v + (" / UNDERPOWERED" if under else ""), looks=dict(k=k, classes=7), link_3c=L, all_rules=F, rules_above_zero=pos); (OUT / "t3_verdict.json").write_text(json.dumps(J, indent=1)); print("3a\n", A.T.to_string()); print("3b\n", C.T.to_string()); print(json.dumps(J, indent=0))
if __name__ == "__main__":
    pd.set_option("display.width", 250); d, days = get(); {"power": power, "score": score}[sys.argv[1]](d, days)
