"""B12 referee: own recomputation of the points nobody had cross-checked or on which reviewers differed. Usage: python3 ref_check.py setups | index | stocks | live. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd, lib
from scipy import stats as st
MODE = sys.argv[1]; rows = []
def put(what, sample, kind, r=None, **k): rows.append(dict(what=what, sample=sample, kind=kind) | {a: (r or {}).get(a) for a in ("mean", "t", "p", "lo", "hi", "days", "n", "wo_best", "best_share")} | k)     # kind: repeat = an analyst's or skeptic's row redone; new = post hoc, mine
def done(): D = pd.DataFrame(rows); D.to_csv(f"../results/ref_{MODE}.csv", index=False, float_format="%.5g"); pd.set_option("display.width", 230, "display.max_rows", 300, "display.max_colwidth", 80); print(D.round(4).to_string()); print(D.kind.value_counts().to_dict())
E, B = lib.load(); MAIN, REC = lib.MAIN, ("RECENT",)

if MODE == "setups":            # the 12 setups on FIT with the two 2020 half days out of SPY's daily range; finalists elsewhere
    lib.HALF |= {"2020-11-27", "2020-12-24"}; import t2_setups as S; V = lib.events(E, periods=("FIT",)); old = pd.read_csv("../results/t2_fit.csv").set_index("setup")
    for n in S.SETUPS: t = S.run(V, n); put(n, "FIT", "new", lib.day_mean(t.R, t.date), before=old.avg_R[n], before_t=old.day_t[n])
    rows.sort(key=lambda r: -r["t"]); done()

if MODE == "index":
    x = lambda v, **k: v.side.to_numpy() * lib.fwd(v.date, v.minute, **k)
    # P4: rank correlation inside each calendar year, own code; size = share of the rule with the largest count
    e = E[(E.kind == "fresh") & (E.n >= 20) & (E.minute <= 890)].sort_values(["date", "bar", "n", "s"], ascending=[True, True, False, True]); top = e.groupby("date").head(1); two = e.merge(top[["date", "bar", "n", "side"]].rename(columns=dict(side="s1")), on=["date", "bar", "n"]); tie = set(two[two.side != two.s1].date); top = top[~top.date.isin(tie)]
    for nm, per in (("FIT + CHECK", MAIN), ("FIT", ("FIT",)), ("CHECK", ("CHECK",)), ("RECENT", REC)):
        v = top[top.period.isin(per)]; y = v.date.str[:4].to_numpy(); a = pd.Series(v.share.to_numpy()).groupby(y).rank(pct=True); b = pd.Series(x(v)).groupby(y).rank(pct=True); r, p = st.pearsonr(a, b); put("P4 rank correlation", nm, "repeat", dict(mean=r, p=p, n=len(v), days=len(v)))
    # cuts by own event picks
    def first(d, by=("date",)):
        d = d.sort_values(["date", "bar", "n"], ascending=[True, True, False]); d = d.drop_duplicates(list(by)); return d.reset_index(drop=True)
    ok = E[E.minute <= 890]
    for nm, per in (("FIT + CHECK", MAIN), ("RECENT", REC)):
        o = ok[ok.period.isin(per)]; b = o[o.n >= 50]
        for lab, v in (("first fresh", first(b[b.kind == "fresh"])), ("gate-release", first(b[b.kind == "gate"])), ("window-open", first(b[b.kind == "window"])), ("first fresh, N >= 100", first(o[(o.n >= 100) & (o.kind == "fresh")])), ("per day and side", first(b[b.kind == "fresh"], ("date", "side")))): put("P1 " + lab, nm, "repeat" if nm != "RECENT" or lab in ("first fresh", "gate-release", "window-open") else "new", lib.day_mean(x(v), v.date))
        v = first(b[b.kind == "fresh"])
        for h in (15, 30, 120, "close"): put(f"P1 exit {h}", nm, "repeat" if nm != "RECENT" else "new", lib.day_mean(x(v, h=h), v.date))
    # P2 by neighbours on ONE common event set, and the two versions of "also matched on the daily range"
    d = lib.spy().groupby("date"); A1, A2 = 1e4 * lib.atr14() / d.open.first(), 1e4 * lib.atr14() / d.close.last().shift(1)
    V = lib.with_match_vars(lib.events(E), B); Q = lib.pool(E, B); sd0 = Q.attrs["sd"]; Q.attrs = {}; Q["f"] = lib.fwd(Q.date, Q.minute); V["x"] = x(V); qd, qp, qb, qy = (Q[c].to_numpy() for c in ("date", "period", "bar", "year")); X = lib.MATCH
    allb = B[B.period.isin(MAIN) & (B.minute <= 890)]
    def near(vars_, sd, k, same=False):
        F = Q[vars_].to_numpy(float) / sd[vars_].loc[qp].to_numpy(); W = V[vars_].to_numpy(float) / sd[vars_].loc[V.period].to_numpy(); J = np.full((len(V), k), -1); D = np.full(len(V), 99.)
        for i, e in enumerate(V.itertuples()):
            j = np.flatnonzero((qp == e.period) & (abs(qb - e.bar) <= 2) & (qd != e.date) & ((qy == e.year) if same else True)); r = np.sqrt(((F[j] - W[i]) ** 2).sum(1)); o = np.argsort(r, kind="stable"); u = np.sort(np.unique(qd[j[o]], return_index=True)[1])[:k]
            if len(u) == k: J[i] = j[o[u]]; D[i] = r[o[u]].mean()
        return J, D
    def p2(J, keep):
        i = np.flatnonzero(keep); J = J[i]; k = J.shape[1]; s = V.side.to_numpy()[i]; a = V.x.to_numpy()[i]; y = s[:, None] * Q.f.to_numpy()[J]; e = a - y.mean(1); return lib._t(e.mean(), np.r_[a - a.mean(), -(y - y.mean()).ravel() / k] / len(i), np.r_[V.date.to_numpy()[i], qd[J].ravel()]) | dict(n=len(i), wo_best=np.delete(e, e.argmax()).mean(), best_share=e.max() / e.sum())
    N = {k: near(X, sd0, k) for k in (1, 3, 5, 7, 10, 20)}; SY = near(X, sd0, 5, True); K5 = N[5][1] <= 1; common = K5 & (N[20][1] <= 1) & (SY[1] <= 1); print("common events", common.sum())
    for k, (J, D) in N.items(): put(f"P2, {k} neighbours, on the 310 frozen events", "FIT + CHECK", "repeat" if k == 5 else "new", p2(J, K5)); put(f"P2, {k} neighbours, on the common events", "FIT + CHECK", "new", p2(J, common))
    put("P2, same year, own events", "FIT + CHECK", "repeat", p2(SY[0], SY[1] <= 1)); put("P2, same year, on the 310 frozen events", "FIT + CHECK", "new", p2(SY[0], K5 & (SY[1] < 99))); put("P2, same year, common events", "FIT + CHECK", "new", p2(SY[0], common))
    for lab, A in (("range / day's open (skeptic 2)", A1), ("range / prior close (skeptic 3)", A2)):
        V["a"] = V.date.map(A).to_numpy(); Q["a"] = Q.date.map(A).to_numpy()
        for l2, sp in (("spread over comparison bars", Q.groupby("period").a.std()), ("spread over all bars", allb.assign(a=allb.date.map(A)).groupby("period").a.std())): s = sd0.copy(); s["a"] = sp; J, D = near(X + ["a"], s, 5); put(f"P2 also matched on {lab}, {l2}", "FIT + CHECK", "repeat" if ("2" in lab) == ("comparison" in l2) else "new", p2(J, D <= 1))
    put("Holm over the frozen two: P1 / P2", "FIT + CHECK", "repeat", None, note=str({k: round(v, 4) for k, v in lib.holm(dict(P1=.024418, P2=.214922)).items()})); put("Holm over all five (stricter reading)", "FIT + CHECK", "new", None, note=str({k: round(v, 4) for k, v in lib.holm(dict(P1=.024418, P2=.214922, P3=.81408, P4=.13272, P5=.70392)).items()}))
    done()

if MODE == "stocks":            # pile minus the same rule's ordinary signals, and what SPY did after signals that were NOT in piles; own code
    side = np.array([r["side"] for r in lib.rules()]); T = []
    for rg in ("old", "new"):
        z = np.load(lib.DATA / f"fires_{rg}.npz"); s, d, b, y = (z[k].astype(np.int64) for k in ("s", "day", "bar", "sym")); C = np.load(lib.DATA / f"close5_{rg}.npy", mmap_mode="r"); M = np.load(lib.DATA / f"close5_{rg}_meta.npz"); u, inv, n = np.unique((s * 5000 + d) * 63 + b, return_inverse=True, return_counts=True); g = np.full(len(s), np.nan); a = np.full(len(s), np.nan); o = np.argsort(d, kind="stable"); ds = d[o]; BB = B[B.rg == rg]; good = set(BB.day)
        for r, day in enumerate(M["days"]):
            if day not in good: continue
            i = o[np.searchsorted(ds, day):np.searchsorted(ds, day + 1)]; i = i[b[i] <= 60]; c = np.asarray(C[r]); f = 100 * (c[13:74] / c[1:62] - 1); g[i] = f[b[i], y[i]]; liq = M["adv"][r] >= 20e6; h = np.nanmean(f[:, liq], axis=1); a[i] = h[b[i]]
        k = np.isfinite(g) & np.isfinite(a); m = np.bincount(inv[k], minlength=len(u)); q = pd.DataFrame(dict(s=u // 63 // 5000, day=u // 63 % 5000, bar=u % 63, size=n, m=m, g=np.bincount(inv[k], g[k], len(u)), a=np.bincount(inv[k], a[k], len(u)))); T.append(q.merge(BB[["day", "bar", "date", "period", "minute"]], on=["day", "bar"]))
    T = pd.concat(T, ignore_index=True); T = T[(T.minute <= 890) & (T.m > 0)]; T["sg"] = side[T.s]; T["tot"] = T.sg * T.g / T.m; T["avg"] = T.sg * T.a / T.m; T["rest"] = T.tot - T.avg; T["spy"] = T.sg * lib.fwd(T.date, T.minute)
    for nm, per in (("FIT + CHECK", MAIN), ("CHECK", ("CHECK",)), ("RECENT", REC)):
        t = T[T.period.isin(per)]; o, p = t[t["size"] < 10], t[t["size"] >= 50]; w = o.groupby("s").m.sum(); p = p[p.s.map(w).fillna(0) >= 30]
        for c in ("tot", "avg", "rest"):
            mu = (o[c] * o.m).groupby(o.s).sum() / w; e = p[c].to_numpy() - p.s.map(mu).to_numpy(); W = p.groupby("s").size() / len(p); q = o[o.s.isin(W.index)]; io = -(q.s.map(W) / q.s.map(w) * q.m * (q[c] - q.s.map(mu))).to_numpy(); r = lib._t(e.mean(), np.r_[(e - e.mean()) / len(e), io], np.r_[p.date, q.date]); sd = pd.Series(e).groupby(p.date.to_numpy()).sum(); r |= dict(n=len(p), days=p.date.nunique(), wo_best=e[p.date.to_numpy() != sd.idxmax()].mean(), best_share=sd.max() / sd.sum()); put(f"pile minus ordinary, {c}, %", nm, "repeat", r)
        def rate(t, lab, kind="new"):          # each rule equal, each signal equal inside a rule
            w = t.groupby("s").m.sum(); m = (t.spy * t.m).groupby(t.s).sum() / w; mm = m.mean(); inf = ((t.spy - t.s.map(m)) * t.m / t.s.map(w)).to_numpy() / len(m); put(f"SPY signed 60 min after {lab}, bp, each rule equal", nm, kind, lib._t(mm, inf, t.date) | dict(n=int(t.m.sum())))
        rate(t, "every signal", "repeat"); rate(t[t["size"] < 10], "signals in bars of < 10"); rate(t[t["size"] < 50], "signals in bars of < 50"); rate(t[t["size"] >= 50], "signals in piles"); pd_ = set(E[(E.n >= 50) & (E.minute <= 890)].date); rate(t[~t.date.isin(pd_)], "signals on days without any pile")
        big = p.groupby(["s", "date", "bar"]).size(); print(nm, "piles", len(p), "rules", p.s.nunique(), flush=True)
    done()

if MODE == "live":              # own dedupe (one row per setup, side, day, symbol, account-entry within 5 minutes) and own rolling count
    T = pd.read_csv("/home/user/MCF/research/explorer/2026-12-24-A-seat-use/data/trades.csv.gz"); T = T[~T.date.isin({"2026-11-27", "2026-12-24"}) & (T.account != "graveyard")]; e = pd.to_datetime(T.entry_time); T["sec"] = e.dt.hour * 3600 + e.dt.minute * 60 + e.dt.second; T = T.sort_values(["setup", "side", "date", "symbol", "sec"])
    q = T.groupby(["setup", "side", "date", "symbol"]); T["dup"] = (q.sec.diff() < 301) & (q.account.shift() != T.account); T["g"] = (~T.dup).cumsum(); L = T.groupby("g").agg(setup=("setup", "first"), side=("side", "first"), date=("date", "first"), symbol=("symbol", "first"), sec=("sec", "first"), r=("r", "mean")).reset_index(drop=True); print("lots", len(L), "merged", int(T.dup.sum())); L["pile"] = False; P = []
    for (s, w, d), g in L.groupby(["setup", "side", "date"]):
        if len(g) < 20: continue
        g = g.sort_values("sec"); c = g.sec.to_numpy(); y = g.symbol.to_numpy(); hit = np.zeros(len(g), bool); f = None
        for j in range(len(g)):
            k = (c > c[j] - 300) & (np.arange(len(g)) <= j)
            if len(set(y[k])) >= 20: hit |= k; f = c[j] if f is None else f
        if f is not None: P.append((s, w, d, f, int(hit.sum()))); L.loc[g.index[hit], "pile"] = True
    P = pd.DataFrame(P, columns="setup side date at lots".split()); F = P.sort_values("at").drop_duplicates(["date", "side"]).reset_index(drop=True); m = -(-F["at"] // 60).astype(int); f = F.side * lib.fwd(F.date, m); put("Live: SPY signed 60 min, bp, first pile per day and side", "10-06..12-23", "repeat", lib.day_mean(f, F.date), note=f"{len(P)} piles, {P.date.nunique()} days, {P.setup.nunique()} setups")
    K = set(zip(P.setup, P.side)); L = L[[k in K for k in zip(L.setup, L.side)]]
    for lab, a in (("pile lots", L[L.pile]), ("other lots of the same setups", L[~L.pile])): put("Live R: " + lab, "10-06..12-23", "repeat", lib.day_mean(a.r, a.date))
    w = L.groupby(["setup", "side"]); y = L.r - w.r.transform("mean"); z = L.pile - w.pile.transform("mean"); b = (y * z).sum() / (z ** 2).sum(); put("Live R: pile minus other lots, inside each setup", "10-06..12-23", "repeat", lib._t(b, z * (y - b * z) / (z ** 2).sum(), L.date) | dict(n=len(L))); done()
