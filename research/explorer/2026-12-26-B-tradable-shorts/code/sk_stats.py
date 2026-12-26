"""B13 skeptic, STATISTICS lens (E4, B13 one-off 5-minute simulator rows). Everything here is post hoc re-checking of results already scored; no new pick.
Usage: python sk_stats.py main | caps | funds | delay | extra. Outputs results/sk_stats_*. Educational only - not financial advice."""
import sys, json, os, numpy as np, pandas as pd, lib
B = 4000; pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40)
def get(rg):
    d = lib.load(rg, allow_old=True); d = d[d.ok & d.nx.notna()].copy(); d["base"] = d.m_g - d.m_c; d["ex"] = d.nx - d.base; d["exg"] = d.nx_g - d.m_g; d["exv"] = d.nx - d.v_g + d.v_c; d["exvg"] = d.nx_g - d.v_g; return d
def cube(d, col, ids, days):
    d = d.dropna(subset=[col]); r = pd.Categorical(d.id, categories=ids).codes; i = np.searchsorted(days, d.date.to_numpy(str)); S = np.zeros((len(days), len(ids))); N = S.copy(); np.add.at(S, (i, r), d[col].to_numpy(float)); np.add.at(N, (i, r), 1.); return S, N
def W(days, unit, seed=1, B=B):
    rng = np.random.default_rng(seed); p = pd.to_datetime(days); g = np.arange(len(days)) if unit == "D" else pd.factorize(p.to_period(unit).astype(str))[0]; m = g.max() + 1; return rng.multinomial(m, np.ones(m) / m, size=B).astype(float)[:, g]
def boot(w, S, N):
    with np.errstate(all="ignore"): return np.nanmean((w @ S) / (w @ N), 1)
def q(x, a=.05): return np.nanpercentile(x, [100 * a / 2, 100 * (1 - a / 2)]).round(4).tolist()
def infl(S, N): n = N.sum(0); return (S - N * (S.sum(0) / n)) / n
def main():
    out = {}; C = {}
    for rg in ("old", "new"):
        d = get(rg); d = d[d.trad]; days = np.unique(d.date); ids = sorted(d.id.unique()); wk = {u: W(days, u) for u in "DWMQ"}; o = out[rg] = {}
        for c in ("nx_g", "nx", "base", "ex", "exg", "exv", "exvg"):
            S, N = cube(d, c, ids, days); n = N.sum(0); a = S.sum(0) / n; z = (S / n).sum(1) / len(ids); v = infl(S, N); C[rg, c] = S, N, days, ids; k = np.argsort(-z); se = np.sqrt((v.mean(1) ** 2).sum())
            r = dict(avg=a.mean(), t=a.mean() / se, **{"range_" + u: q(boot(wk[u], S, N)) for u in "DWMQ"}, wo_best=z.sum() - z[k[0]], wo_top5=z.sum() - z[k[:5]].sum(), best_share=z[k[0]] / z.sum(), rules_pos=int((a > 0).sum()))
            per = pd.to_datetime(days); r["best_week"] = float(pd.Series(z).groupby(per.to_period("W").astype(str)).sum().max()); r["best_month"] = float(pd.Series(z).groupby(per.to_period("M").astype(str)).sum().max()); mon = pd.Series(z).groupby(per.to_period("M").astype(str)).sum(); r["months_pos"] = f"{(mon > 0).sum()}/{len(mon)}"; o[c] = r
        print(rg, len(d), "\n", pd.DataFrame(o).T.to_string())
        u = d.drop_duplicates(["sym", "date"]); o["unique_symbol_days"] = [len(u), len(d)]; V = infl(*C[rg, "nx"][:2]); R = np.corrcoef(V.T); e = np.linalg.eigvalsh(R); o["eff_rules_net"] = e.sum() ** 2 / (e ** 2).sum(); V = infl(*C[rg, "ex"][:2]); e = np.linalg.eigvalsh(np.corrcoef(V.T)); o["eff_rules_excess"] = e.sum() ** 2 / (e ** 2).sum(); print({k: o[k] for k in ("unique_symbol_days", "eff_rules_net", "eff_rules_excess")})
    # joint null for many rules: day influences sign-flipped together across rules
    rng = np.random.default_rng(3)
    for rg in ("old", "new"):
        for c in ("nx", "ex", "exv"):
            S, N, days, ids = C[rg, c]; v = infl(S, N); se = np.sqrt((v ** 2).sum(0)); t = S.sum(0) / N.sum(0) / se; F = rng.integers(0, 2, (B, len(days))) * 2. - 1; T0 = (F @ v) / np.sqrt((F ** 2) @ (v ** 2)); mx = T0.max(1); cnt = (T0 >= 2).sum(1); i = int(np.argmax(t))
            out[rg][c + "_joint"] = dict(max_t=float(t.max()), rule=ids[i], p_family=float((mx >= t.max()).mean()), t_ge2=int((t >= 2).sum()), null_mean_ge2=float(cnt.mean()), p_count=float((cnt >= (t >= 2).sum()).mean())); print(rg, c, out[rg][c + "_joint"])
    # what each OLD fail can exclude, rule by rule
    S, N, days, ids = C["old", "nx"]; w = W(days, "D")
    with np.errstate(all="ignore"): D = (w @ S) / (w @ N); G = (w @ C["old", "nx_g"][0]) / (w @ C["old", "nx_g"][1])
    hi = np.nanpercentile(D, 97.5, axis=0); new = C["new", "nx"][0].sum(0) / C["new", "nx"][1].sum(0); out["rules_old_upper"] = dict(below0=int((hi < 0).sum()), below_005=int((hi < .05).sum()), below_010=int((hi < .1).sum()), below_recent_avg=int((hi < new).sum()), median_upper=float(np.median(hi))); print(out["rules_old_upper"])
    # classes: simultaneous upper bounds over 7, net and excess; month blocks
    m = get("old").drop_duplicates("id").set_index("id").mech.reindex(ids); wm = W(days, "M"); K = []
    for c, g in m.groupby(m):
        j = [ids.index(i) for i in g.index]; r = dict(cls=c)
        for col in ("nx", "ex", "exv", "nx_g"): S, N, _, _ = C["old", col]; x = boot(w, S[:, j], N[:, j]); y = boot(wm, S[:, j], N[:, j]); r[col] = np.mean(S[:, j].sum(0) / N[:, j].sum(0)); r[col + "_hi_7"] = np.percentile(x, 100 * (1 - .025 / 7)); r[col + "_hi_month"] = np.percentile(y, 97.5)
        K.append(r)
    K = pd.DataFrame(K); print(K.round(3).to_string()); K.round(5).to_csv(lib.RES / "sk_stats_classes.csv", index=False)
    # link: how much of the rule ranking repeats inside one period (odd against even weeks)? ceiling for the RECENT-OLD rho
    L = {}
    for c in ("nx", "nx_g", "ex"):
        A = {}
        for rg in ("old", "new"):
            S, N, dy, _ = C[rg, c]; wkno = pd.factorize(pd.to_datetime(dy).to_period("W").astype(str))[0]; rr = np.random.default_rng(5); x = []
            for _ in range(200):
                h = rr.integers(0, 2, wkno.max() + 1)[wkno] == 1
                with np.errstate(all="ignore"): x.append(pd.Series(S[h].sum(0) / N[h].sum(0)).corr(pd.Series(S[~h].sum(0) / N[~h].sum(0)), method="spearman"))
            A[rg] = float(np.nanmean(x)); a = S.sum(0) / N.sum(0); A[rg + "_all"] = pd.Series(a); se = np.sqrt((infl(S, N) ** 2).sum(0)); A[rg + "_sd_avg"] = float(a.std()); A[rg + "_mean_se"] = float(np.sqrt((se ** 2).mean()))
        A["rho"] = float(A.pop("old_all").corr(A.pop("new_all"), method="spearman")); L[c] = A; print(c, A)
    out["link"] = L
    # 3a: real power of the whole PASS checklist for the two survivors (trade R shifted by a constant so its true average = mu; weeks redrawn; flip p by normal approximation of the flip law)
    d = get("old"); d = d[d.trad]; P = []
    for i in json.loads((lib.RES / "survivors.json").read_text())["ids"]:
        g = d[(d.id == i)]; e = g.dropna(subset=["ex"]); dd = np.unique(g.date); a = pd.Series(g.nx.to_numpy()).groupby(g.date.to_numpy()).agg(["sum", "size"]).reindex(dd); x = e.groupby("date").ex.agg(["sum", "size"]).reindex(dd).fillna(0); n, Sx = a["size"].to_numpy(float), a["sum"].to_numpy(); nx, Se = x["size"].to_numpy(float), x["sum"].to_numpy(); av, ae = Sx.sum() / n.sum(), Se.sum() / nx.sum(); early = dd < "2023"
        for mu in (0., .1, .175, .3, .5):
            h, hp = 0, 0; rr = np.random.default_rng(9); R = 3000
            for _ in range(R):
                j = np.sort(rr.integers(0, len(dd), len(dd))); N, s = n[j], Sx[j] + (mu - av) * n[j]; T = s.sum(); z = T / np.sqrt((s ** 2).sum()); avg = T / N.sum(); t = avg / (np.sqrt(((s - avg * N) ** 2).sum()) / N.sum()); ok = z > 1.96; hp += ok; se_ = Se[j] + (mu - ae) * nx[j]; ea = se_.sum() / nx[j].sum(); te = ea / (np.sqrt(((se_ - ea * nx[j]) ** 2).sum()) / nx[j].sum()); b = s.max(); y = early[j]
                h += ok and t >= 1.5 and T - b > 0 and b / T < .5 and (s / N).mean() > 0 and ea > 0 and te >= 1.5 and s[y].sum() > 0 and s[~y].sum() > 0
            P.append(dict(rule=i, true_avg=mu, pass_flip_only=hp / R, pass_all_checks=h / R))
    P = pd.DataFrame(P); print(P.to_string()); P.to_csv(lib.RES / "sk_stats_power3a.csv", index=False)
    # is the RECENT filter better than luck? the same 6 checks on OLD, and on RECENT with each day's total flipped around zero
    def filt(x, cut):
        T, a, b = lib.table(x), lib.table(x[x.date < cut]), lib.table(x[x.date >= cut]); return T[(T.n >= 60) & (T.days >= 20) & (a.avg.reindex(T.index) > 0) & (b.avg.reindex(T.index) > 0) & (T.eq_day > 0) & (T.wo_best > 0) & (T.best_share < .5)].index.tolist()
    n0 = get("new"); n0 = n0[n0.trad]; out["filter_on_old"] = filt(d, "2023"); x = n0.assign(nx=n0.nx_g - .04); out["filter_recent_live_cost_004"] = filt(x, "2026"); x = d.assign(nx=d.nx_g - .04); out["filter_old_live_cost_004"] = filt(x, "2023")
    fs = []; u = np.unique(n0.date); mu = n0.groupby("id").nx.transform("mean"); rr = np.random.default_rng(11)
    for _ in range(100): f = pd.Series(rr.choice([-1., 1.], len(u)), u); fs.append(len(filt(n0.assign(nx=(n0.nx - mu) * n0.date.map(f)), "2026")))
    out["filter_recent_zero_edge"] = dict(mean=float(np.mean(fs)), p_ge2=float(np.mean(np.array(fs) >= 2)), p_ge1=float(np.mean(np.array(fs) >= 1))); print({k: out[k] for k in out if k.startswith("filter")})
    (lib.RES / "sk_stats_main.json").write_text(json.dumps(out, indent=1, default=float))
def caps():
    """a cap of K RANDOM trades a rule-day has an exact expected result: weight min(n, K) on the day's mean; first-K = the K earliest signals"""
    R = []; E = []
    for rg in ("new", "old"):
        d = get(rg); d = d[d.trad].sort_values(["id", "date", "tod", "sym"], kind="stable"); 
        for lab, z in (("all", d), ("ex Apr 3-11 2025", d[~d.date.between(*lib.APR)])):
            if rg == "old" and lab != "all": continue
            days = np.unique(z.date); ids = sorted(z.id.unique()); w = W(days, "D", B=2000); A = {c: cube(z, c, ids, days) for c in ("nx", "nx_g", "base", "ex")}; rank = z.groupby(["id", "date"]).cumcount()
            for K in (1, 3, 5, 10, 20, 50, 100, 10 ** 9):
                r = dict(period=rg, cut=lab, cap=K if K < 1e9 else "none")
                for c, (S, N) in A.items():
                    with np.errstate(all="ignore"): M = np.where(N > 0, S / N, 0.)
                    N2 = np.minimum(N, K); S2 = M * N2; r[c] = (S2.sum(0) / N2.sum(0)).mean()
                    if c == "nx":
                        v = infl(S2, N2).mean(1); y = (S2 / N2.sum(0)).mean(1); r.update(n=int(N2.sum()), t=r[c] / np.sqrt((v ** 2).sum()), wo_best=y.sum() - y.max(), best_share=y.max() / y.sum() if y.sum() > 0 else np.nan, rules_pos=int((S2.sum(0) > 0).sum())); r["lo"], r["hi"] = q(boot(w, S2, N2))
                x = z[rank < K]; r["first_K"] = x.groupby("id").nx.mean().mean(); r["first_K_ex"] = x.groupby("id").ex.mean().mean(); R.append(r)
            eq = {c: np.nanmean(np.where(N > 0, S / np.where(N > 0, N, 1), np.nan), 0) for c, (S, N) in A.items()}; Q = dict(period=rg, cut=lab, **{"eq_day_" + c: v.mean() for c, v in eq.items()}, neg_net=int((eq["nx"] < 0).sum()), neg_at_cost_004=int((eq["nx_g"] < .04).sum()), eq_day_at_cost_004=float(eq["nx_g"].mean() - .04)); E.append(Q); print(Q)
            # is day size the future? size counts later signals; compare the FIRST signal's R on days that end up big / small, and with a size known at the time (signals so far)
            g = z.assign(rank=rank, size=z.groupby(["id", "date"]).nx.transform("size")); f = g[g["rank"] == 0]; f = f.assign(big=f["size"] > f.groupby("id")["size"].transform(lambda s: s.quantile(.9))); s = {("big" if k else "other"): lib.stats(h.nx, h.date) for k, h in f.groupby("big")}; print("first signal by final day size", {k: {a: round(b, 3) if not isinstance(b, str) else b for a, b in v.items()} for k, v in s.items()}); b1 = {("big" if k else "other"): (round(h.base.mean(), 3), round(h.ex.mean(), 3)) for k, h in f.groupby("big")}; print("their average short, excess", b1); g["same5"] = g.groupby(["id", "date", "tod"]).nx.transform("size"); print("signals in the same 5-min bar, share of trades in bursts of >=10:", round((g.same5 >= 10).mean(), 3))
            Q["first_big"], Q["first_other"] = s["big"]["avg"], s["other"]["avg"]; tb = []
            for a, b in ((1, 1), (2, 3), (4, 9), (10, 29), (30, 10 ** 6)):
                h = g[g.same5.between(a, b)]; st = lib.stats(h.nx, h.date); tb.append(dict(burst=f"{a}-{b}", **{k: st[k] for k in ("n", "days", "avg", "t", "wo_best", "best_share")}, excess=h.ex.mean()))
            tb = pd.DataFrame(tb).assign(period=rg, cut=lab); print(tb.round(3).to_string()); tb.round(5).to_csv(lib.RES / f"sk_stats_burst_{rg}{'_exApr' if lab != 'all' else ''}.csv", index=False)
        # one account: unique symbol-day (earliest signal of any rule), then at most M random names a day; weight min(n, M)
        a = d.sort_values(["date", "tod", "id"]).drop_duplicates(["date", "sym"])
        for lab, z in (("account", a), ("account ex Apr", a[~a.date.between(*lib.APR)])):
            if rg == "old" and "Apr" in lab: continue
            g = z.groupby("date").nx.agg(["mean", "size"]); print(rg, "names a day median/90%/max", g["size"].quantile([.5, .9, 1]).tolist())
            for M in (10, 50, 100, 200, 400, 10 ** 9):
                n = np.minimum(g["size"], M).to_numpy(float); s = (g["mean"] * n).to_numpy(); mu = s.sum() / n.sum(); t = mu / (np.sqrt(((s - mu * n) ** 2).sum()) / n.sum()); b = s.argmax(); R.append(dict(period=rg, cut=lab, cap=M if M < 1e9 else "none", n=int(n.sum()), nx=mu, t=t, wo_best=(s.sum() - s[b]) / (n.sum() - n[b]), best_share=s[b] / s.sum() if s.sum() > 0 else np.nan))
    R = pd.DataFrame(R); print(R.round(3).to_string()); R.round(5).to_csv(lib.RES / "sk_stats_caps.csv", index=False); pd.DataFrame(E).round(5).to_csv(lib.RES / "sk_stats_eqday.csv", index=False)
    # who carries the survivors and the pool
    d = get("new"); d = d[d.trad]; X = []
    for lab, z in (("pool", d), ("158", d[d.id == "POOL1222-158"]), ("067", d[d.id == "POOL1222-067"])):
        for u in ("D", "W", "M"):
            k = pd.to_datetime(z.date).dt.to_period(u).astype(str); s = z.groupby(k).nx.agg(["sum", "size"]).sort_values("sum", ascending=False); r = dict(who=lab, unit=u, units=len(s), total=s["sum"].sum()); [r.update({f"wo_top{j}": (s["sum"].sum() - s["sum"][:j].sum()) / (s["size"].sum() - s["size"][:j].sum())}) for j in (1, 2, 3)]; r["top1"] = s.index[0]; r["top1_share"] = s["sum"].iloc[0] / s["sum"].sum(); r["pos_units"] = (s["sum"] > 0).mean(); st = lib.stats(z.nx, k); r["t_clustered"] = st["t"]; X.append(r)
        st = lib.day_total(z.nx, z.date); print(lab, "flip p RECENT", lib.flip_p(st))
    X = pd.DataFrame(X); print(X.round(3).to_string()); X.round(5).to_csv(lib.RES / "sk_stats_conc.csv", index=False)
def funds():
    O = []
    for rg in ("old", "new"):
        d = get(rg); d = d[d.etb & (d.kind != "INVERSE")]; days = np.unique(d.date); f = d[~d.stock]; s = d[d.stock]; a, b = lib.table(s), lib.table(f); ids = [i for i in a.index if i in b.index and a.n[i] >= 20 and a.days[i] >= 10 and b.n[i] >= 20 and b.days[i] >= 10]; print(rg, len(ids), f.sym.nunique(), "fund names; top 10 names' share of fund trades", round(f.sym.value_counts(normalize=True).head(10).sum(), 3))
        for c in ("nx_g", "nx"):
            A, N = cube(s[s.id.isin(ids)], c, ids, days); F, M = cube(f[f.id.isin(ids)], c, ids, days); r = dict(period=rg, col=c, d1=np.mean(A.sum(0) / N.sum(0) - F.sum(0) / M.sum(0)))
            for u in "DWM": w = W(days, u, B=2000); r["range_" + u] = q(boot(w, A, N) - boot(w, F, M))
            # days AND symbols redrawn together (few fund names, so names matter)
            rr = np.random.default_rng(4); x = []; sel = d[d.id.isin(ids)]; sy, si = np.unique(sel.sym, return_inverse=True); di = np.searchsorted(days, sel.date.to_numpy(str)); ri = pd.Categorical(sel.id, categories=ids).codes; st = sel.stock.to_numpy(); v = sel[c].to_numpy(float); k = ri + len(ids) * st
            for _ in range(400):
                wt = np.bincount(rr.integers(0, len(sy), len(sy)), minlength=len(sy))[si] * np.bincount(rr.integers(0, len(days), len(days)), minlength=len(days))[di]
                with np.errstate(all="ignore"): m = np.bincount(k, wt * v, 2 * len(ids)) / np.bincount(k, wt, 2 * len(ids))
                x.append(np.nanmean(m[len(ids):] - m[:len(ids)]))
            r["range_day_and_symbol"] = q(x); O.append(r); print(r)
    pd.DataFrame(O).to_csv(lib.RES / "sk_stats_funds.csv", index=False)
def delay():
    """Part 5 changes with week / month blocks and the +2-minute result without its best and worst days"""
    t = pd.read_parquet(os.environ["T5_TMP"] + "/t5_trades.parquet"); O = []
    for lab, z in (("all", t), ("ex Apr 3-11 2025", t[~t.date.between(*lib.APR)])):
        for who, y in (("pool", z), ("158", z[z.id == "POOL1222-158"]), ("067", z[z.id == "POOL1222-067"])):
            days = np.unique(y.date); ids = sorted(y.id.unique())
            for c in ("m1", "m2"):
                y = y.assign(df=y[c + "_g"] - y.m0_g); S, N = cube(y, "df", ids, days); v = (S / N.sum(0)).mean(1); k = np.sort(v); r = dict(cut=lab, who=who, step=c + "-m0", diff=v.sum(), wo_worst=v.sum() - k[0], wo_best=v.sum() - k[-1]); [r.update({"range_" + u: q(boot(W(days, u, B=2000), S, N))}) for u in "DWM"]; O.append(r)
    O = pd.DataFrame(O); print(O.round(4).to_string()); O.to_csv(lib.RES / "sk_stats_delay.csv", index=False)
def extra():
    o = {}; rr = np.random.default_rng(21)
    # excess against stocks of the SAME volatility, by class (OLD), and rule 085 / 148
    d = get("old"); d = d[d.trad]; days = np.unique(d.date); K = []
    for c, g in d.groupby("mech"):
        ids = sorted(g.id.unique()); r = dict(cls=c)
        for col in ("ex", "exg", "exv", "exvg"): S, N = cube(g, col, ids, days); a = (S.sum(0) / N.sum(0)).mean(); r[col] = a; r[col + "_t"] = a / np.sqrt((infl(S, N).mean(1) ** 2).sum())
        K.append(r)
    K = pd.DataFrame(K); print(K.round(3).to_string()); K.round(5).to_csv(lib.RES / "sk_stats_excess.csv", index=False)
    print("traded names' ATR% and cost against the average short:", {rg: (round(x.atrp.median(), 2), round(x.nx_c.mean(), 3), round(x.m_c.mean(), 3), round(x.v_c.mean(), 3)) for rg, x in (("old", d), ("new", get("new").query("trad")))})
    for i in ("POOL1222-085", "POOL1222-148"): g = d[d.id == i]; print(i, {c: {k: lib.stats(g[c], g.date)[k] for k in ("n", "avg", "t", "wo_best", "best_share")} for c in ("nx", "ex", "exv")})
    # rule ranking: spread of the rule averages against the spread that day noise alone would give
    for rg in ("old", "new"):
        x = get(rg); x = x[x.trad]; dy = np.unique(x.date); ids = sorted(x.id.unique()); w = W(dy, "D", B=1500)
        for c in ("nx", "nx_g", "ex"):
            S, N = cube(x, c, ids, dy); a = S.sum(0) / N.sum(0)
            with np.errstate(all="ignore"): D = (w @ S) / (w @ N) - a
            nv = np.nanmean(np.nanvar(D, 1)); print("rule spread", rg, c, "sd", round(a.std(), 4), "noise sd", round(nv ** .5, 4), "share of variance that is real", round(1 - nv / a.var(), 2)); o[f"real_share_{rg}_{c}"] = 1 - nv / a.var()
    # false-pass size of the exact sign-flip test on lumpy day totals: truth forced to a zero trade average, days redrawn
    for rg, x in (("old", d),):
        for i in ("POOL1222-158", "POOL1222-067"):
            g = x[x.id == i]; a = g.groupby("date").nx.agg(["sum", "size"]); s, n = a["sum"].to_numpy(), a["size"].to_numpy(float); s = s - s.sum() / n.sum() * n; h = []
            for m in range(600): j = rr.integers(0, len(s), len(s)); h.append(lib.flip_p(s[j], B=2000, seed=m) < .025)
            print("flip test size at 2.5%", i, np.mean(h), "skew of day totals", round(float(((s - s.mean()) ** 3).mean() / s.std() ** 3), 2)); o["flip_size_" + i] = float(np.mean(h))
        S, N = cube(x, "nx", sorted(x.id.unique()), days); mu = S.sum(0) / N.sum(0); Z0 = S - mu * N
        for c, g in x.groupby("mech"):
            j = [sorted(x.id.unique()).index(i) for i in g.id.unique()]; z = (Z0[:, j] / N[:, j].sum(0)).mean(1); h = []
            for m in range(400): k = rr.integers(0, len(z), len(z)); h.append(lib.flip_p(z[k], B=2000, seed=m) < .05 / 7)
            print("class flip size at 0.71%", c, np.mean(h))
    # RECENT against OLD: is the change bigger than noise?
    A = {}
    for rg in ("old", "new"):
        x = get(rg); x = x[x.trad]; dy = np.unique(x.date); ids = sorted(x.id.unique()); w = W(dy, "W", seed=5)
        for c in ("nx_g", "base", "m_g", "ex", "exv"): S, N = cube(x, c, ids, dy); A[rg, c] = (S.sum(0) / N.sum(0)).mean(), boot(w, S, N)
    for c in ("nx_g", "m_g", "ex", "exv"): print("RECENT minus OLD", c, round(A["new", c][0] - A["old", c][0], 3), q(A["new", c][1] - A["old", c][1]), "RECENT", round(A["new", c][0], 3), q(A["new", c][1]))
    # account view: one row per symbol-day, chosen at random instead of the earliest, and every rule row
    for rg in ("new", "old"):
        x = get(rg); x = x[x.trad]; x["rules"] = x.groupby(["sym", "date"]).id.transform("size")
        for lab, y in (("all rows", x), ("random row per symbol-day", x.sample(frac=1, random_state=1).drop_duplicates(["sym", "date"])), ("earliest row", x.sort_values(["date", "tod", "id"]).drop_duplicates(["sym", "date"])), ("symbol-days with 1 rule", x[x.rules == 1]), ("rows with 4+ rules", x[x.rules >= 4])): s = lib.stats(y.nx, y.date); print(rg, lab, {k: round(s[k], 3) for k in ("n", "days", "avg", "t", "eq_day", "wo_best", "best_share")}, "before costs", round(y.nx_g.mean(), 3), "cost", round(y.nx_c.mean(), 3))
        # 400-slot book, first come first served, 1 position a name (no slot is freed: strict)
        y = x.sort_values(["date", "tod", "id"]).drop_duplicates(["sym", "date"])
        for M in (50, 100, 400): z = y[y.groupby("date").cumcount() < M]; s = lib.stats(z.nx, z.date); print(rg, f"first {M} names a day", {k: round(s[k], 3) for k in ("n", "avg", "t", "wo_best", "best_share")})
    g = pd.read_csv(lib.RES / "t4_gen_days.csv"); print("Live Generator days", len(g), "equal-day", g.avg.mean(), "range", q(np.array([rr.choice(g.avg, len(g)).mean() for _ in range(5000)])), "trade avg range", q(np.array([(lambda k: k.total.sum() / k.n.sum())(g.iloc[rr.integers(0, len(g), len(g))]) for _ in range(3000)])))
    (lib.RES / "sk_stats_extra.json").write_text(json.dumps(o, indent=1, default=float))
if __name__ == "__main__": {"main": main, "caps": caps, "funds": funds, "delay": delay, "extra": extra}[sys.argv[1]]()
