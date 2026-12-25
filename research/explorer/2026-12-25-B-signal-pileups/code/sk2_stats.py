"""B12 skeptic 2: attempts to break the headline statistics (everything here is POST HOC). Usage: python3 sk2_stats.py main | p2 | rings | multi | stocks | live. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd, lib
from scipy import stats as st
MODE = sys.argv[1]; RES = "../results/"; OUT = []; rng = np.random.default_rng(2)
def put(head, check, sample, m=np.nan, se=np.nan, t=np.nan, p=np.nan, lo=np.nan, hi=np.nan, n=np.nan, note=""): OUT.append(dict(post_hoc=True, headline=head, check=check, sample=sample, value=m, se=se, t=t, p=p, lo=lo, hi=hi, n=n, note=note))
def pr(head, check, sample, r, note=""): put(head, check, sample, *(r.get(k, np.nan) for k in ("mean", "se", "t", "p", "lo", "hi")), r.get("n", r.get("days")), note)
def save(): D = pd.DataFrame(OUT); D.to_csv(f"{RES}sk2_{MODE}.csv", index=False, float_format="%.5g"); pd.set_option("display.width", 260, "display.max_rows", 500, "display.max_colwidth", 75); print(D.drop(columns="post_hoc").round(3).to_string()); print(len(D), "rows")
def nw(x, L):
    """Newey-West error of the mean, events in date order"""
    x = np.asarray(x, float); n = len(x); e = x - x.mean(); v = (e @ e + 2 * sum((1 - j / (L + 1)) * (e[j:] @ e[:-j]) for j in range(1, L + 1))) / n ** 2 * n / (n - 1); s = v ** .5; t = x.mean() / s; return dict(mean=x.mean(), se=s, t=t, p=2 * st.t.sf(abs(t), n - 1), n=n)
def wmean(x, w): m = (w * x).sum() / w.sum(); u = w * (x - m) / w.sum(); n = len(x); s = np.sqrt((u ** 2).sum() * n / (n - 1)); return dict(mean=m, se=s, t=m / s, p=2 * st.t.sf(abs(m / s), n - 1), n=n)
def ols(y, X, d):
    """least squares, errors clustered by d; returns (b, se, t, R2)"""
    X = np.column_stack([np.ones(len(y)), X]); A = np.linalg.pinv(X.T @ X); b = A @ X.T @ y; e = y - X @ b; u = pd.DataFrame(X * e[:, None]).groupby(np.asarray(d)).sum().to_numpy(); G = len(u); s = np.sqrt(np.diag(A @ u.T @ u @ A) * G / (G - 1)); return b, s, b / s, 1 - e @ e / ((y - y.mean()) @ (y - y.mean()))
def wild(y, X, d, j=1, B=4999):
    """wild cluster bootstrap p (null imposed) for coefficient j; for few clusters"""
    X1 = np.column_stack([np.ones(len(y)), X]); g = pd.factorize(np.asarray(d))[0]; G = g.max() + 1; t0 = ols(y, X, d)[2][j]; Z = np.delete(X1, j, 1); f = Z @ np.linalg.lstsq(Z, y, rcond=None)[0]; e = y - f; A = np.linalg.pinv(X1.T @ X1); c = 0
    for _ in range(B):
        ys = f + e * rng.choice([-1, 1], G)[g]; b = A @ X1.T @ ys; r = ys - X1 @ b; u = np.column_stack([np.bincount(g, X1[:, k] * r, G) for k in range(X1.shape[1])]) @ A[:, j]; c += abs(b[j] / np.sqrt((u @ u) * G / (G - 1))) >= abs(t0) - 1e-9
    return c / B
if MODE != "live": E, B = lib.load(); ATR = (1e4 * lib.atr14() / lib.spy().groupby("date").open.first())      # 14-day ATR in bp of the open, known before the open
def ev(per=lib.MAIN): V = lib.with_match_vars(lib.events(E, periods=per), B); V["x"] = V.side * lib.fwd(V.date, V.minute); V["atr"] = V.date.map(ATR).to_numpy(); return V

if MODE == "main":
    V = ev(); R = ev(("RECENT",)); T = pd.read_csv(RES + "t2_trades.csv")
    for nm, v in (("FIT+CHECK", V), ("FIT", V[V.period == "FIT"]), ("CHECK", V[V.period == "CHECK"]), ("RECENT", R)):
        x, d = v.x.to_numpy(), v.date; dt = pd.to_datetime(d); r = lib.day_mean(x, d); pr("P1", "reproduce", nm, r, f"w/o best day {r['wo_best']:.2f}, spread {r['sd']:.1f}")
        for L in (1, 5, 10, 20): pr("P1", f"Newey-West {L} lags", nm, nw(x, L))
        for f in ("W", "M", "Q"): s = lib._t(x.mean(), (x - x.mean()) / len(x), dt.dt.to_period(f).astype(str)); pr("P1", f"clustered by {dict(W='week', M='month', Q='quarter')[f]}", nm, s | dict(n=s["days"]))
        a = [np.corrcoef(x[j:], x[:-j])[0, 1] for j in (1, 2, 3)]; put("P1", "autocorrelation lag 1 / 2 / 3 (note)", nm, a[0], note=" / ".join(f"{q:+.3f}" for q in a) + f"; noise band +-{1.96 / len(x) ** .5:.3f}")
        o = np.sort(x)[::-1]
        for k in (1, 2, 3, 5): pr("P1", f"without the {k} best days", nm, lib.day_mean(o[k:], np.arange(len(o) - k)))
        for k in (1, 3, 5): pr("P1", f"without the {k} best AND {k} worst days", nm, lib.day_mean(o[k:-k], np.arange(len(o) - 2 * k)))
        w = st.mstats.winsorize(x, (.05, .05)).data; pr("P1", "5% clipped each end", nm, lib.day_mean(w, d)); q = st.binomtest(int((x > 0).sum()), len(x)); put("P1", "share positive, sign test", nm, (x > 0).mean(), p=q.pvalue, n=len(x)); put("P1", "median, signed-rank p", nm, np.median(x), p=st.wilcoxon(x).pvalue, n=len(x))
        pr("P1", "each day in units of its ATR (x100), equal weight", nm, lib.day_mean(100 * x / v.atr, d)); pr("P1", "weighted by 1/ATR^2, bp", nm, wmean(x, 1 / v.atr.to_numpy() ** 2))
        m = {i: x[(v.id != i).to_numpy()].mean() for i in v.id.unique()}; k = min(m, key=m.get); pr("P1", "without the most helpful rule", nm, lib.day_mean(x[(v.id != k).to_numpy()], d[v.id != k]), f"{k}, {(v.id == k).sum()} days, {v.id.nunique()} lead rules, busiest leads {v.id.value_counts().iloc[0]} days")
        s = v.groupby("id").x.mean(); pr("P1", "each lead rule counts once", nm, lib.day_mean(s, s.index))
        mo = dt.dt.to_period("M").astype(str); s = pd.Series(x).groupby(mo.to_numpy()).sum(); k = s.idxmax(); pr("P1", "without the best month", nm, lib.day_mean(x[(mo != k).to_numpy()], d[mo != k]), f"{k}: {s[k] / s.sum() if s.sum() > 0 else np.nan:.0%} of total")
    x = V.x.to_numpy(); f = (V.period == "FIT").to_numpy(); a, b = lib.day_mean(x[f], V.date[f]), lib.day_mean(x[~f], V.date[~f]); s = np.hypot(a["se"], b["se"]); put("P1", "FIT minus CHECK", "FIT+CHECK", a["mean"] - b["mean"], s, (a["mean"] - b["mean"]) / s, 2 * st.norm.sf(abs(a["mean"] - b["mean"]) / s))
    Y = [V[V.year == y].x for y in sorted(V.year.unique())]; w = np.array([len(y) / y.var() for y in Y]); m = np.array([y.mean() for y in Y]); g = (w * m).sum() / w.sum(); q = (w * (m - g) ** 2).sum(); put("P1", "do the four years differ? (chi-square, 3 df)", "FIT+CHECK", q, p=st.chi2.sf(q, 3)); y2 = (V.year == "2022").to_numpy(); p, q = lib.day_mean(x[y2], V.date[y2]), lib.day_mean(x[~y2], V.date[~y2]); s = np.hypot(p["se"], q["se"]); put("P1", "2022 minus other years", "FIT+CHECK", p["mean"] - q["mean"], s, (p["mean"] - q["mean"]) / s, 2 * st.norm.sf(abs(p["mean"] - q["mean"]) / s))
    hi = (V.atr > V.atr.median()).to_numpy(); [pr("P1", f"{n} half by ATR", "FIT+CHECK", lib.day_mean(x[k], V.date[k]), f"{y2[k].mean():.0%} from 2022") for n, k in (("calm", ~hi), ("volatile", hi))]; k = ~y2; pr("P1", "volatile half, without 2022", "FIT+CHECK", lib.day_mean(x[hi & k], V.date[hi & k]))
    bb = [];                                                                                                          # blocks of 10 events
    for _ in range(10000): i = (rng.integers(0, len(x), 35)[:, None] + np.arange(10)).ravel()[:len(x)] % len(x); bb.append(x[i].mean())
    put("P1", "10-event block bootstrap, 95% range", "FIT+CHECK", x.mean(), np.std(bb), lo=np.quantile(bb, .025), hi=np.quantile(bb, .975), p=2 * min(np.mean(np.array(bb) <= 0), np.mean(np.array(bb) >= 0)))
    Q = lib.pool(E, B); f1 = lib.fwd(Q.date, Q.minute); P = lib.placebo(V, Q, 5000); r = (f1[P] * V.side.to_numpy()).mean(1); put("P1", "against 5,000 random draws of comparable bars (same year, clock, sign of last 30 min)", "FIT+CHECK", x.mean() - r.mean(), r.std(), p=2 * min((r >= x.mean()).mean(), (r <= x.mean()).mean()), note=f"random average {r.mean():+.2f}, spread {r.std():.2f}")
    # power
    for nm, sd, n, claim in (("P1", 45.13, 345, 5.3), ("P1 CHECK alone", 0, 127, np.nan)):
        s = lib.day_mean(V.x, V.date)["se"] if nm == "P1" else b["se"]; put(nm, "smallest effect seen 80% of the time at 5% / at the Holm step 2.5% (note)", "FIT+CHECK" if nm == "P1" else "CHECK", (1.96 + .8416) * s, s, note=f"Holm {(2.2414 + .8416) * s:.1f}; plan said {claim}")
    for n in T.setup.unique():
        for per in ("FIT", "CHECK", "FIT+CHECK", "RECENT"):
            z = T[(T.setup == n) & (T.period.isin(per.split("+")))].reset_index(drop=True); r = lib.day_mean(z.R, z.date); pr("setup " + n, "reproduce", per, r); pr("setup " + n, "Newey-West 5 lags", per, nw(z.R, 5)); o = np.sort(z.R)[::-1]; pr("setup " + n, "without the 3 best days", per, lib.day_mean(o[3:], np.arange(len(o) - 3)))
            g = lib.day_mean(z.net_bp, z.date); pr("setup " + n, "net bp per trade", per, g, f"80% power at t 2.23 needs {(2.23 + .8416) * g['se']:.1f} bp")
        z = T[(T.setup == n) & T.period.isin(lib.MAIN) & (T.year.astype(str) != "2022")]; pr("setup " + n, "without 2022", "FIT+CHECK", lib.day_mean(z.R, z.date))
    save()

if MODE == "p2":
    def match(V, Q, vars_, k, sd, sameyear=False, cap=1.0, bars=2):
        """k nearest pool bars, each from another day; own version because lib.excess fixes the weight at 1/5"""
        F = Q[vars_].to_numpy(float) / sd[vars_].loc[Q.period].to_numpy(); X = V[vars_].to_numpy(float) / sd[vars_].loc[V.period].to_numpy(); d = Q.date.to_numpy(); G = {}; o1 = []; dist = np.full(len(V), np.nan)
        for i, e in enumerate(V.itertuples()):
            j = np.flatnonzero((Q.period.to_numpy() == e.period) & (abs(Q.bar.to_numpy() - e.bar) <= bars) & (d != e.date) & ((Q.year.to_numpy() == e.year) | (not sameyear))); r = np.sqrt(((F[j] - X[i]) ** 2).sum(1)); o = np.argsort(r, kind="stable"); j, r = j[o], r[o]; u = np.sort(np.unique(d[j], return_index=True)[1])[:k]
            if len(u) == k and r[u].mean() <= cap: G[i] = j[u]; dist[i] = r[u].mean()
        return G, dist
    def score(V, Q, G, k, adj=None, unit=False):
        i = np.array(sorted(G)); J = np.array([G[a] for a in i]); s = V.side.to_numpy()[i]; x = V.x.to_numpy()[i]; y = s[:, None] * Q.f.to_numpy()[J]
        if unit: x = 100 * x / V.atr.to_numpy()[i]; y = 100 * y / Q.atr.to_numpy()[J]
        if adj: b = adj[0]; x = x - s * (V[adj[1]].to_numpy(float)[i] @ b); y = y - s[:, None] * (Q[adj[1]].to_numpy(float) @ b)[J]
        e = x - y.mean(1); r = lib._t(e.mean(), np.r_[(x - x.mean()), -(y - y.mean()).ravel() / k] / len(i), np.r_[V.date.to_numpy()[i], Q.date.to_numpy()[J].ravel()]); return r | dict(n=len(i)), e, i, J
    PRD = {}
    for tag, per in (("FIT+CHECK", lib.MAIN), ("RECENT", ("RECENT",))):
        V = ev(per); Q = lib.pool(E, B, per); Q["f"] = lib.fwd(Q.date, Q.minute); Q["atr"] = Q.date.map(ATR).to_numpy(); Q = Q[Q.atr.notna()].reset_index(drop=True); assert V.atr.notna().all(); sd = Q.groupby("period")[lib.MATCH].std(); sd[lib.MATCH] = lib.pool(E, B, per).attrs["sd"][lib.MATCH]; sd["atr"] = Q.groupby("period").atr.std()
        for nm, vs, k, sy, cap in [(f"{k} neighbours", lib.MATCH, k, False, 1.0) for k in (1, 5, 10, 20, 50)] + [("5 neighbours, no distance limit (all events kept)", lib.MATCH, 5, False, 9e9), ("5 neighbours, distance <= 0.5", lib.MATCH, 5, False, .5), ("5 neighbours, distance <= 0.25", lib.MATCH, 5, False, .25), ("5 neighbours, same calendar year", lib.MATCH, 5, True, 1.0), ("5 neighbours, also matched on ATR", lib.MATCH + ["atr"], 5, False, 1.0), ("20 neighbours, also matched on ATR", lib.MATCH + ["atr"], 20, False, 1.0)]:
            G, dist = match(V, Q, vs, k, sd, sy, cap); r, e, i, J = score(V, Q, G, k); pr("P2", nm, tag, r, f"left out {len(V) - len(i)}")
            if tag == "FIT+CHECK":
                for p in per: H = {a: g for a, g in G.items() if V.period[a] == p}; pr("P2", nm, p, score(V, Q, H, k)[0])
            if nm in ("5 neighbours", "5 neighbours, also matched on ATR", "1 neighbours", "20 neighbours"):
                for v in lib.MATCH + ["atr", "bar"]:                                                                 # balance: signed (setups' side) and size
                    a = V[v].to_numpy(float)[i]; b = Q[v].to_numpy(float)[J]; s = V.side.to_numpy()[i]; z = Q[v].std(); g = s * (a - b.mean(1)); put("P2 balance", f"{nm}: {v}", tag, a.mean() - b.mean(), note=f"raw event {a.mean():.3f} vs similar {b.mean():.3f}; signed gap {g.mean() / z:+.3f} spreads (t {g.mean() / g.std() * len(g) ** .5:.1f}); size gap {(abs(a).mean() - abs(b).mean()) / z:+.3f} spreads; corr {np.corrcoef(a, b.mean(1))[0, 1]:.2f}", n=len(i))
                a = abs(V.x.to_numpy()[i]).mean(); b = abs(Q.f.to_numpy()[J]).mean(); put("P2 balance", f"{nm}: size of the next 60 min, bp", tag, a - b, note=f"event {a:.1f} vs similar {b:.1f}")
            if nm == "5 neighbours":
                pr("P2", nm + ", ATR units x100", tag, score(V, Q, G, k, unit=True)[0]); bt = {}
                z = Q.sample(min(len(Q), 40000), random_state=1); X = np.column_stack([np.ones(len(z)), z[lib.MATCH].to_numpy(float)]); bt = np.linalg.lstsq(X, z.f.to_numpy(), rcond=None)[0][1:]; pr("P2", nm + ", leftover gaps adjusted by a line fitted on the pool", tag, score(V, Q, G, k, adj=(bt, lib.MATCH))[0], "slopes " + ", ".join(f"{a} {b:+.3f}" for a, b in zip(lib.MATCH, bt)))
                q = pd.Series(e, V.date.to_numpy()[i]).sort_values(ascending=False)
                for c in (1, 2, 3, 5): d = q.index[:c]; H = {a: g for a, g in G.items() if V.date[a] not in set(d)}; pr("P2", f"without the {c} best days", tag, score(V, Q, H, k)[0])
                m = pd.Series(e).groupby(V.id.to_numpy()[i]); t = {c: np.delete(e, m.indices[c]).mean() for c in m.indices}; c = min(t, key=t.get); H = {a: g for a, g in G.items() if V.id[a] != c}; pr("P2", "without the most helpful rule", tag, score(V, Q, H, k)[0], c)
                pr("P2", "matched events, pile move alone", tag, lib.day_mean(V.x[i], V.date[i])); dr = np.setdiff1d(np.arange(len(V)), i); pr("P2", "left-out events, pile move alone", tag, lib.day_mean(V.x[dr], V.date[dr]))
                for f in ("W", "M"): cl = lambda d: pd.to_datetime(pd.Series(d)).dt.to_period(f).astype(str).to_numpy(); x = V.x.to_numpy()[i]; y = (V.side.to_numpy()[i][:, None] * Q.f.to_numpy()[J]); pr("P2", f"clustered by {'week' if f == 'W' else 'month'}", tag, lib._t(e.mean(), np.r_[x - x.mean(), -(y - y.mean()).ravel() / k] / len(i), np.r_[cl(V.date.to_numpy()[i]), cl(Q.date.to_numpy()[J].ravel())]) | dict(n=len(i)))
                s0 = r["se"]; put("P2", "smallest effect seen 80% of the time (5%)", tag, 2.8016 * s0, s0); put("P2", "chance the 95% range lies inside +-5 bp if the truth is exactly 0", tag, max(0, 2 * st.norm.cdf(5 / s0 - 1.96) - 1)); lo90 = e.mean() - 1.645 * s0; put("P2", "90% range (two one-sided 5% tests of +-5)", tag, e.mean(), s0, lo=lo90, hi=e.mean() + 1.645 * s0)
        if tag == "FIT+CHECK":
            x = Q.f.to_numpy(); z = pd.get_dummies(Q.year, dtype=float); pr("P2", "regression on every pool bar + events: side x pile, controls = side-free last-30/day move/breadth, year, clock", tag, (lambda b, s, t, _: dict(mean=b[1], se=s[1], t=t[1], p=2 * st.norm.sf(abs(t[1])), n=len(V)))(*ols(np.r_[V.side * V.x, x], np.column_stack([np.r_[V.side, np.zeros(len(Q))]] + [np.r_[V[c], Q[c]].astype(float) for c in lib.MATCH] + [np.r_[V.year == y, Q.year == y].astype(float) for y in ("2022", "2023", "2024")] + [np.r_[V.bar, Q.bar] / 60.]), np.r_[V.date, Q.date])))
    save()

if MODE == "multi":
    D = pd.concat([pd.read_csv(RES + f) for f in ("t1_main.csv", "t1_cuts.csv")]); D = D[D.p.notna()]; D["tag"] = D.test + " | " + D["cut"] + " | " + D["sample"]; Z = pd.read_csv(RES + "t2_fit.csv"); S = pd.read_csv(RES + "t3_stocks.csv"); S = S[(S.part != "b2") & S.p.notna()]; L = pd.concat([pd.read_csv(RES + f) for f in ("t4_spy.csv",)]); L = L[L.p.notna()]; X = pd.read_csv(RES + "t1_recent.csv")
    F = pd.concat([pd.DataFrame(dict(name=D.tag, p=D.p, fam="index, FIT + CHECK")), pd.DataFrame(dict(name="setup FIT " + Z.setup, p=2 * st.t.sf(Z.day_t.abs(), Z.days - 1), fam="setups on FIT")), pd.DataFrame(dict(name=S["name"] + " | " + S.period, p=S.p, fam=np.where(S.period == "RECENT", "stocks, RECENT", "stocks, FIT + CHECK"))), pd.DataFrame(dict(name=X.test + " | " + X["cut"], p=X.p, fam="index, RECENT")), pd.DataFrame(dict(name=L.source + " | " + L.period + " | " + L.side, p=L.p, fam="Live SPY"))]).reset_index(drop=True)
    def bh(p): o = np.argsort(p); m = len(p); q = np.minimum.accumulate((p[o] * m / np.arange(1, m + 1))[::-1])[::-1]; r = np.empty(m); r[o] = np.minimum(q, 1); return r
    F["q_family"] = F.groupby("fam").p.transform(lambda s: bh(s.to_numpy())); F["q_all"] = bh(F.p.to_numpy()); m = ~F.fam.str.contains("RECENT|Live"); F.loc[m, "q_all_21_24"] = bh(F.p[m].to_numpy())
    for f, g in F.groupby("fam"): put("many looks", f, "", (g.p < .05).sum(), n=len(g), note=f"raw p < 0.05; {len(g) * .05:.1f} expected by chance; false-discovery share <= 10%: {(g.q_family <= .1).sum()}; lowest q {g.q_family.min():.3f} ({g.loc[g.q_family.idxmin(), 'name']})")
    put("many looks", "all tables together", "", (F.p < .05).sum(), n=len(F), note=f"q <= 10%: {(F.q_all <= .1).sum()}"); put("many looks", "2021-2024 only", "", (F.p[m] < .05).sum(), n=int(m.sum()), note=f"q <= 10%: {(F.q_all_21_24 <= .1).sum()}; lowest {F.q_all_21_24.min():.3f}")
    F.assign(post_hoc=True).sort_values("p").to_csv(RES + "sk2_fdr.csv", index=False, float_format="%.4g"); print(F.sort_values("p").head(25).round(4).to_string())
    a = F[F.name.str.startswith("P1 | main | FIT + CHECK")].p.iloc[0]
    for k in (2, 3, 5): put("P1", f"Holm / Bonferroni first step with {k} tests", "FIT+CHECK", a * k)
    save()

if MODE == "rings":
    """same events, different neighbours: is the comparison bars' average itself just noise?"""
    for tag, per in (("FIT+CHECK", lib.MAIN), ("RECENT", ("RECENT",))):
        V = ev(per); Q = lib.pool(E, B, per); sd = Q.attrs["sd"]; Q["f"] = lib.fwd(Q.date, Q.minute); C, G = lib.controls(V, Q, k=5); keep = np.flatnonzero((G.dist <= 1).to_numpy()); F = Q[lib.MATCH].to_numpy(float) / sd.loc[Q.period, lib.MATCH].to_numpy(); X = V[lib.MATCH].to_numpy(float) / sd.loc[V.period, lib.MATCH].to_numpy(); d, pe, b, yr, f = (Q[c].to_numpy() for c in ("date", "period", "bar", "year", "f"))
        A = {n: np.full((len(V), 50), -1) for n in ("any", "same year")}
        for i in keep:
            e = V.iloc[i]
            for n in A:
                j = np.flatnonzero((pe == e.period) & (abs(b - e.bar) <= 2) & (d != e.date) & ((yr == e.year) | (n == "any"))); r = ((F[j] - X[i]) ** 2).sum(1); j = j[np.argsort(r, kind="stable")]; j = j[np.sort(np.unique(d[j], return_index=True)[1])[:50]]; A[n][i, :len(j)] = j
        s = V.side.to_numpy()
        def ctl(n, a, z, lab):
            J = A[n][keep, a:z]; ok = J >= 0; y = s[keep][:, None] * np.where(ok, f[J], np.nan); m = np.nanmean(y); r = lib._t(m, ((y - m) / ok.sum())[ok], d[J][ok]); dist = np.sqrt(((F[J] - X[keep][:, None]) ** 2).sum(2))[ok].mean(); x = V.x.to_numpy()[keep]; pr("comparison bars alone", lab, tag, r | dict(n=len(keep)), f"average distance {dist:.2f}; piles minus these = {x.mean() - m:+.2f}")
        for a, z in ((0, 1), (0, 5), (5, 10), (10, 15), (15, 20), (0, 10), (0, 20), (0, 50)): ctl("any", a, z, f"neighbours {a + 1}-{z}, same matched events")
        ctl("same year", 0, 5, "neighbours 1-5 of the same year, same matched events"); ctl("same year", 0, 20, "neighbours 1-20 of the same year, same matched events")
    a, b, p, q = 8.347, 6.889, -12.059, 6.632; t = (a - p) / np.hypot(b, q); put("P3", "FIT minus CHECK of long-minus-short", "FIT+CHECK", a - p, np.hypot(b, q), t, 2 * st.norm.sf(abs(t)))
    save()

if MODE == "stocks":
    A = []; P5 = []
    for per in (lib.MAIN, ("RECENT",)):
        V = ev(per); mem = lib.members(V, E); y = lib.stock_excess(V, mem, 1); a = np.full(len(V), np.nan)
        for rg in V.rg.unique():
            C = np.load(lib.DATA / f"close5_{rg}.npy", mmap_mode="r"); z = np.load(lib.DATA / f"close5_{rg}_meta.npz"); ix = {d: i for i, d in enumerate(z["days"])}
            for i in np.flatnonzero(V.rg == rg): r = ix[V.day[i]]; w = V.bar[i]; g = z["adv"][r] >= 20e6; a[i] = V.side[i] * np.nanmean(C[r, w + 13][g] / C[r, w + 1][g] - 1) * 100
        V["y"] = y; V["a"] = a; P5.append(V)
        for rg in V.rg.unique():                                                                                       # every pile of any kind: basket and average stock, signed %
            z = np.load(lib.DATA / f"fires_{rg}.npz"); C = np.load(lib.DATA / f"close5_{rg}.npy", mmap_mode="r"); M = np.load(lib.DATA / f"close5_{rg}_meta.npz"); ix = {d: i for i, d in enumerate(M["days"])}; o = np.argsort(z["day"], kind="stable"); s_, d_, b_, y_ = (z[k][o] for k in ("s", "day", "bar", "sym")); e = E[(E.rg == rg) & (E.n >= 50) & (E.minute <= lib.LASTPILE) & E.period.isin(per)]
            for day, g in e.groupby("day"):
                l, h = np.searchsorted(d_, [day, day + 1]); c = np.asarray(C[ix[day]]); liq = M["adv"][ix[day]] >= 20e6
                for v in g.itertuples(): f = (c[v.bar + 13] / c[v.bar + 1] - 1) * 100; k = y_[l:h][(s_[l:h] == v.s) & (b_[l:h] == v.bar)]; A.append((v.date, v.period, v.id, v.side, v.kind, v.side * np.nanmean(f[k]), v.side * np.nanmean(f[liq])))
    V = pd.concat(P5, ignore_index=True); A = pd.DataFrame(A, columns="date period id side kind basket avg".split()); A["rest"] = A.basket - A.avg
    for nm, inc in (("FIT+CHECK", lib.MAIN), ("FIT", ("FIT",)), ("CHECK", ("CHECK",)), ("RECENT", ("RECENT",))):
        v = V[V.period.isin(inc)]; pr("P5", "reproduce, %", nm, lib.day_mean(v.y, v.date)); b, s, t, r2 = ols(v.y.to_numpy(), v.a.to_numpy(), v.date); put("P5", "after removing the basket's extra market exposure", nm, b[0], s[0], t[0], 2 * st.norm.sf(abs(t[0])), b[0] - 1.96 * s[0], b[0] + 1.96 * s[0], len(v), f"extra slope on the average stock {b[1]:+.2f} (t {t[1]:.1f})"); w = st.mstats.winsorize(v.y.to_numpy(), (.05, .05)).data; pr("P5", "5% clipped each end", nm, lib.day_mean(w, v.date)); pr("P5", "in ATR units (x100)", nm, lib.day_mean(1e4 * v.y / v.atr, v.date)); m = pd.to_datetime(v.date).dt.to_period("M").astype(str); pr("P5", "clustered by month", nm, lib._t(v.y.mean(), (v.y - v.y.mean()) / len(v), m) | dict(n=len(v)))
        g = A[A.period.isin(inc)]; r = lambda z: lib._t(z.rest.mean(), (z.rest - z.rest.mean()) / len(z), z.date) | dict(n=len(z)); pr("piles beyond the average stock", "all piles, %", nm, r(g), f"{g.date.nunique()} days"); b, s, t, r2 = ols(g.rest.to_numpy(), g.avg.to_numpy(), g.date); put("piles beyond the average stock", "after removing extra market exposure", nm, b[0], s[0], t[0], 2 * st.norm.sf(abs(t[0])), b[0] - 1.96 * s[0], b[0] + 1.96 * s[0], len(g), f"extra slope {b[1]:+.2f}")
        q = g.groupby("date").rest.mean(); pr("piles beyond the average stock", "each day once", nm, lib.day_mean(q, q.index)); q = g.groupby("id").rest.mean(); put("piles beyond the average stock", "each rule once, share of rules above zero", nm, q.mean(), n=len(q), note=f"{(q > 0).mean():.0%} of rules above zero")
        if nm == "RECENT": h = g[~g.date.str.startswith("2025-04")]; pr("piles beyond the average stock", "without April 2025", nm, r(h)); b, s, t, r2 = ols(h.rest.to_numpy(), h.avg.to_numpy(), h.date); put("piles beyond the average stock", "without April 2025, extra exposure removed", nm, b[0], s[0], t[0], 2 * st.norm.sf(abs(t[0])), b[0] - 1.96 * s[0], b[0] + 1.96 * s[0], len(h)); [pr("piles beyond the average stock", f"year {y}", nm, r(g[g.date.str[:4] == y])) for y in ("2025", "2026")]
    save()

if MODE == "live":
    import t4_live as L4
    T = pd.read_csv(L4.SRC + "trades.csv.gz"); T = T[~T.date.isin(L4.OFF)]; T["sec"] = L4.sec(T.entry_time); t, _ = L4.once(T[T.account != "graveyard"]); x, P = L4.piles(t); _, F = L4.spytab(P, "x", False); F = F[~F.late]
    d = F.groupby("date").spy60.mean(); pr("Live SPY", "reproduce, 48 events, bp", "all", lib.day_mean(F.spy60, F.date)); pr("Live SPY", "each day once", "all", lib.day_mean(d, d.index)); r = lib.day_mean(F.spy60, F.date); put("Live SPY", "smallest effect seen 80% of the time", "all", 2.8 * r["se"], r["se"]); a = F.sort_values("spy60").spy60.to_numpy(); pr("Live SPY", "without the 3 worst events", "all", lib.day_mean(a[3:], np.arange(len(a) - 3))); pr("Live SPY", "without the 3 best events", "all", lib.day_mean(a[:-3], np.arange(len(a) - 3)))
    for p in L4.PER:
        a = L4.cut(x, p); q = L4.cut(P, p); keys = set(zip(q.setup, q.side)); a = a[np.array([k in keys for k in zip(a.setup, a.side)], bool)]; w = a.groupby(["setup", "side"]); y = (a.r - w.r.transform("mean")).to_numpy(); z = (a.pile - w.pile.transform("mean")).to_numpy(float); b, s, tt, _ = ols(y, z, a.date); put("Live pile gap", "within setup, R; p from day-sign bootstrap (few days)", p, b[1], s[1], tt[1], wild(y, z, a.date), n=len(a), note=f"{a.date.nunique()} days, {a.date[a.pile].nunique()} with piles")
        k = a.date[a.pile].unique(); c = a[a.date.isin(k)]; D = pd.get_dummies(c.date, dtype=float).iloc[:, 1:]; S = pd.get_dummies(c.setup + c.side.astype(str), dtype=float).iloc[:, 1:]; b, s, tt, _ = ols(c.r.to_numpy(), np.column_stack([c.pile.to_numpy(float), D, S]), c.date); put("Live pile gap", "same setup AND same day", p, b[1], s[1], tt[1], 2 * st.t.sf(abs(tt[1]), len(k) - 1), n=len(c), note=f"{len(k)} days")
        J = a[a.pile].merge(P[L4.K + ["spy60", "late"]], on=L4.K); J = J[~J.late]; b, s, tt, r2 = ols(J.r.to_numpy(), J.spy60.to_numpy() / 10, J.date); put("Live R on SPY", "slope per 10 bp; p from day-sign bootstrap", p, b[1], s[1], tt[1], wild(J.r.to_numpy(), J.spy60.to_numpy() / 10, J.date), n=len(J), note=f"R2 {r2:.2f}, {J.date.nunique()} days"); g = J.groupby("date").r.mean(); pr("Live pile lots", "avg R, each day once", p, lib.day_mean(g, g.index)); pr("Live pile lots", "avg R, each lot once", p, lib.day_mean(J.r, J.date), f"lots on the busiest 3 days {J.groupby('date').size().nlargest(3).sum() / len(J):.0%}")
    save()
