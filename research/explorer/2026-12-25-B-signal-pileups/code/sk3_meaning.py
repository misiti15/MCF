"""B12 skeptic 3: is the pile only clock time, volatile weeks or the market gate; how large is the rule-selection tilt in the 2-year screen; what Live can show. All post hoc. Usage: python sk3_meaning.py match | tilt | live. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd, lib
from fires import CONTEXT, OPS, rules
E, B = lib.load(); R = rules(); RID = {r["id"]: r for r in R}; REC = ("RECENT",); rows = []
def add(test, cut, r, **k): rows.append(dict(test=test, cut=cut) | k | {a: r.get(a) for a in ("mean", "se", "t", "p", "lo", "hi", "days", "n", "left_out", "wo_best", "best_share")})
def save(nm): D = pd.DataFrame(rows); D.to_csv(f"../results/sk3_{nm}.csv", index=False, float_format="%.5g"); print(D.round(3).to_string())
def atrp():
    d = lib.spy().groupby("date"); c = d.close.last().shift(1); return (100 * lib.atr14() / c)
def gate_ok(r, b):
    """bars where the rule's market conditions were met at the bar AND one bar earlier, inside its window"""
    m = np.ones(len(b), bool)
    for c, o, v in r["conds"]:
        if c in CONTEXT: m &= OPS[o](b[c].to_numpy(np.float32), np.float32(v)) & OPS[o](b["p_" + c].to_numpy(np.float32), np.float32(v))
    return m
def match(EV, Q, sd, on, k=5, gate=False, year=False, rand=None):
    """like lib.controls, with extra matching variables, the rule's own gate switched on, the same calendar year, or a random pick instead of the nearest"""
    Q = Q.copy(); Q.attrs = {}; out = []; D = np.full(len(EV), np.nan); G = {b: g for b, g in Q.groupby("bar")}
    for i, e in enumerate(EV.itertuples()):
        g = pd.concat([G[b] for b in range(e.bar - 2, e.bar + 3) if b in G]); g = g[(g.period == e.period) & (g.date != e.date)]
        if year: g = g[g.year == e.year]
        if gate: g = g[gate_ok(RID[e.id], g)]
        if rand is not None: g = g.sample(frac=1, random_state=rand + i).assign(r=0.)
        else: s = sd.loc[e.period]; g = g.assign(r=np.sqrt(sum(((g[c] - getattr(e, c)) / s[c]) ** 2 for c in on))).sort_values("r", kind="stable")
        g = g.drop_duplicates("date").head(k)
        if len(g) == k: D[i] = g.r.mean(); out.append(g[["date", "minute"]].assign(ev=i))
    C = pd.concat(out)[["ev", "date", "minute"]].reset_index(drop=True); return C, pd.DataFrame(dict(dist=np.where(np.isnan(D), 99, D)))
if sys.argv[1] == "match":
    A = atrp(); B["atrp"] = B.date.map(A); p = B[["day", "bar"] + list(CONTEXT)].copy(); p["bar"] += 1; B = B.merge(p.rename(columns={c: "p_" + c for c in CONTEXT}), on=["day", "bar"], how="left"); M = lib.MATCH
    for P, nm in ((lib.MAIN, "FIT + CHECK"), (REC, "RECENT")):
        Q = lib.pool(E, B, P); b = B[B.period.isin(P) & (B.minute <= 890)].copy(); b["l30"] = lib.l30(b.date, b.minute); sd = b.groupby("period")[M + ["atrp"]].std(); V = lib.with_match_vars(lib.events(E, periods=P), B); V["atrp"] = V.date.map(A)
        print(nm, "ATR% median on event days", round(V.atrp.median(), 3), "comparison pool", round(Q.atrp.median(), 3))
        for cut, kw in (("same clock only, random days", dict(on=[], rand=1)), ("same clock and year, random days", dict(on=[], rand=1, year=True)), ("plan's match", dict(on=M)), ("plan's match, same year", dict(on=M, year=True)), ("plan's match + SPY ATR%", dict(on=M + ["atrp"])), ("the rule's own gate already on, random days", dict(on=[], rand=1, gate=True)), ("plan's match + the rule's own gate already on", dict(on=M, gate=True)), ("plan's match + own gate + SPY ATR%", dict(on=M + ["atrp"], gate=True))):
            C, G = match(V, Q, sd, **kw); r, F = lib.excess(V, C, G); add("pile minus comparison, bp", cut, r, sample=nm, comparison=F.control.mean(), pile=F.signed.mean())
            if P == lib.MAIN and cut in ("plan's match + the rule's own gate already on", "plan's match + SPY ATR%"):
                for q in P: v = V[V.period == q].reset_index(drop=True); C, G = match(v, Q, sd, **kw); r, F = lib.excess(v, C, G); add("pile minus comparison, bp", cut, r, sample=q, comparison=F.control.mean(), pile=F.signed.mean())
        x = V.side * lib.fwd(V.date, V.minute)
        ok = V.atrp.notna(); add("P1 as % of SPY's daily range", "all", lib.day_mean((x / V.atrp)[ok], V.date[ok]), sample=nm)
        if P == lib.MAIN:
            for q in P: k = ok & (V.period == q); add("P1 as % of SPY's daily range", "all", lib.day_mean((x / V.atrp)[k], V.date[k]), sample=q)
            h = V.atrp > V.atrp.median()
            for q, k in (("calmer half of event days", ~h), ("wilder half of event days", h), ("wilder half, 2022", h & (V.year == "2022")), ("wilder half, not 2022", h & (V.year != "2022")), ("calmer half, 2022", ~h & (V.year == "2022"))): add("P1, bp", q, lib.day_mean(x[k], V.date[k]), sample=nm)
    # RECENT against 2021-24, event level
    V, W = lib.events(E), lib.events(E, periods=REC); a, b = (lib.day_mean(v.side * lib.fwd(v.date, v.minute), v.date) for v in (V, W)); d = b["mean"] - a["mean"]; s = np.hypot(a["se"], b["se"]); add("RECENT minus FIT + CHECK, P1 bp", "event", dict(mean=d, se=s, t=d / s, lo=d - 1.96 * s, hi=d + 1.96 * s)); save("match")
if sys.argv[1] == "tilt":
    T = []; NS = len(R); side = np.array([r["side"] for r in R])
    for rg in ("old", "new"):
        z = np.load(lib.DATA / f"fires_{rg}.npz"); b = B[B.rg == rg]; mx = int(b.day.max() + 1) * 63; al, sp, ok = (np.full(mx, np.nan) for _ in range(3)); k = b.day.to_numpy() * 63 + b.bar.to_numpy(); al[k] = b.all_f60; q = b[b.minute <= 890]; sp[q.day * 63 + q.bar] = lib.fwd(q.date, q.minute, 60) / 100
        s, d, br, f = z["s"].astype(np.int64), z["day"].astype(np.int64), z["bar"].astype(np.int64), z["f60"].astype(np.float32); key = d * 63 + br; m = key < mx; s, d, key, f = s[m], d[m], key[m], f[m]; m = np.isfinite(f) & np.isfinite(sp[key]) & np.isfinite(al[key]); s, d, key, f = s[m], d[m], key[m], f[m]; g = s * 5000 + d; u, inv, n = np.unique(g, return_inverse=True, return_counts=True); sg = side[u // 5000]
        T.append(pd.DataFrame(dict(s=u // 5000, day=u % 5000, n=n, stock=sg * np.bincount(inv, f) / n, market=sg * np.bincount(inv, al[key]) / n, spy=sg * np.bincount(inv, sp[key]) / n)))
    T = pd.concat(T, ignore_index=True); T["date"] = T.day.map({d: lib.date(d) for d in T.day.unique()}); T["period"] = T.date.map(lib.period); T["pick"] = T.stock - T.market; T["src"] = T.s.map(lambda i: R[i]["src"]); T["id"] = T.s.map(lambda i: R[i]["id"]); T["born"] = T.id.str.extract(r"GEN-(\d{6})")[0]; T = T[T.period != "OCT24"]
    def wmean(t, c):
        """average per signal within each rule, then every rule equal; t clustered by day (contributions around each rule's own mean)"""
        N = t.groupby("s").n.sum(); keep = N[N >= 30].index; t = t[t.s.isin(keep)]; N = t.s.map(N); mu = (t.n * t[c]).groupby(t.s).sum() / t.groupby("s").n.sum(); return lib._t(mu.mean(), t.n * (t[c] - t.s.map(mu)) / N / len(mu), t.date) | dict(n=len(mu)), mu
    for nm, t in (("all 343 rules", T), ("200 pool rules", T[T.src == "POOL"]), ("143 GEN modules", T[T.src == "GEN"])):
        for c in ("stock", "market", "pick", "spy"):
            r0, m0 = wmean(t[t.period.isin(lib.MAIN)], c); r1, m1 = wmean(t[t.period == "RECENT"], c)
            add("signed 60 min, % (equal weight per rule)", c, r0, sample="FIT + CHECK", rules=nm, positive=(m0 > 0).mean()); add("signed 60 min, % (equal weight per rule)", c, r1, sample="RECENT", rules=nm, positive=(m1 > 0).mean()); d, s = r1["mean"] - r0["mean"], np.hypot(r0["se"], r1["se"]); add("signed 60 min, % (equal weight per rule)", c, dict(mean=d, se=s, t=d / s, lo=d - 1.96 * s, hi=d + 1.96 * s), sample="RECENT minus FIT + CHECK", rules=nm); j = pd.concat([m0, m1], axis=1).dropna(); rows[-1]["rank_corr"] = j.corr("spearman").iloc[0, 1]
    # after the modules were written: sessions no selection saw
    t = T[(T.src == "GEN") & (T.born < "261101")]; bd = "20" + t.born.str[:2] + "-" + t.born.str[2:4] + "-" + t.born.str[4:]; 
    for c in ("stock", "market", "pick", "spy"):
        for nm, k in (("RECENT before the module was written", (t.period == "RECENT") & (t.date < bd)), ("after it was written, to 2026-12-23", t.date > bd)): r, m = wmean(t[k], c); add("90 GEN modules written in Oct 2026, signed 60 min %", c, r, sample=nm, rules="90 October modules", positive=(m > 0).mean())
    # is the gap one stormy month, or a few crowded days?
    for c in ("stock", "market", "pick", "spy"):
        r, m = wmean(T[(T.period == "RECENT") & (T.date.str[:7] != "2025-04")], c); add("signed 60 min, % (equal weight per rule)", c, r, sample="RECENT without April 2025", rules="all 343 rules", positive=(m > 0).mean())
        for p, k in (("FIT + CHECK", T.period.isin(lib.MAIN)), ("RECENT", T.period == "RECENT")): r, m = wmean(T[k].assign(n=np.where(T[k].n > 0, 30, 0)), c); add("same, each rule-day counts once", c, r, sample=p, rules="all 343 rules", positive=(m > 0).mean())
    save("tilt")
if sys.argv[1] == "live":
    L = pd.read_csv("../results/t4_piles.csv"); L = L[~L.graveyard]; print(L["def"].value_counts()); O = L[L["def"] == "opened"]; print("live pile setups", O.setup.nunique(), "of them in the study's rule list", O.setup[O.setup.str[:13].isin({i[:13] for i in RID})].nunique(), "| share of piles before 09:55", round((O.minute < 595).mean(), 3), "| before 10:00", round((O.minute < 600).mean(), 3))
    F = O[O.first_of_day_side]; print("first-of-day events", len(F), "before 09:55", (F.minute < 595).sum(), "| names median, max", O.names.median(), O.names.max(), "| >= 50 names", (O.names >= 50).sum())
    P = E[(E.period == "RECENT") & E.date.between("2026-10-06", "2026-12-23") & (E.n >= 50) & (E.minute <= 890)]
    hit = [((P.date == v.date) & (P.side == v.side) & ((P.minute - v.minute).abs() <= 10)) for v in F.itertuples()]; print("live events with ANY replay pile >= 50, same side, within 10 min:", sum(h.any() for h in hit), "| with a FRESH one:", sum((h & (P.kind == "fresh")).any() for h in hit), "of", len(F))
    V = lib.events(E, periods=REC); V = V[V.date >= "2026-10-06"]; r = lib.day_mean(V.side * lib.fwd(V.date, V.minute), V.date); print("replay events on the Live dates:", {k: r[k] for k in ("mean", "t", "lo", "hi", "days")}, "| days shared with Live events", len(set(V.date) & set(F.date)))
    add("replay P1 on the Live dates, bp", "2026-10-06..12-23", r); add("Live, first pile per day and side, bp", "opened lots", lib.day_mean(F.spy60, F.date)); V = lib.events(E); k = V.mech != ""; add("P1 FIT + CHECK, bp", "events led by a pool rule (GEN modules left out)", lib.day_mean((V.side * lib.fwd(V.date, V.minute))[k], V.date[k])); save("live")
    f = F.assign(x=F.spy60); s = lib.day_mean(f.x, f.date)["se"]; print("smallest Live effect with 80% power, bp:", round(2.8 * s, 1))
