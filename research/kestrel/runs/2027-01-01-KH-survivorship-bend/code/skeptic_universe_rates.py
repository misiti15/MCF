"""KH-20 skeptic (universe / leak lens), step 2: own rebuild of every rate inside any universe mask, then
(a) check against the builder's columns, (b) corrected universes (renames the strict rule missed), (c) placebo:
drop random kept names on the same sessions as the real dropped names.  BAR STUDY: Live session bars and
2-year history bars, never mixed.  No R, no trade.  Educational only - not financial advice.
"""
import json, math, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF-research")
from mcf.analytics.robust import day_t

S = "/home/user/kh20-scratch/build"; SC = "/home/user/kh20-scratch/skeptic_universe"
RUN = "/home/user/MCF-research/research/kestrel/runs/2027-01-01-KH-survivorship-bend"
FACTS = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
co = json.load(open("/home/user/MCF-research/research/kestrel/runs/2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json"))["holdout"]["main"]["B"]
B0 = co["intercept"]; BC = np.array([co["coef"][f + "_pr"] for f in FACTS])

def topk(v, sym, k):
    o = np.lexsort((sym, -v)); m = np.zeros(len(v), bool); m[o[:k]] = True
    return m

def pct(v):
    return (pd.Series(v).rank(method="average").to_numpy() - 0.5) / len(v)

def rates(groups, keep, warm=5, full=True):
    """groups: list of (session, gidx, arrays) in date order; keep: dict session -> bool mask (or None = all).
    Returns per-session DataFrame of R1..R6 for that universe, catalogue and flags rebuilt inside it."""
    hist = {}; out = []
    for s, g, a in groups:
        k = keep[s] if keep is not None and s in keep else np.ones(len(a["sym"]), bool)
        sym, ent = a["sym"][k], a["ent"][k]
        n = len(sym)
        y = topk(a["mv_up"][k], sym, 25) | topk(a["mv_dn"][k], sym, 25)
        prior = [hist[g - j] for j in range(1, 6) if (g - j) in hist]
        rep = np.isin(ent, np.concatenate(prior)) if prior else np.zeros(n, bool)
        hist[g] = ent[y]
        r = dict(session=s, n_E=n, movers=int(y.sum()), n_rep=int(rep.sum()), rep_movers=int((rep & y).sum()), nlag=len(prior))
        r["R1"] = 100 * y.sum() / n
        r["R2"] = 100 * (rep & y).sum() / rep.sum() if rep.sum() and len(prior) == 5 else np.nan
        r["R3"] = r["R2"] / r["R1"]
        if full:
            P = np.column_stack([pct(a[f][k]) for f in FACTS])
            sc = B0 + P @ BC
            r["R6"] = 100 * (y & topk(sc, sym, 50)).sum() / y.sum()
            r["R5"] = ((y & topk(a["gap"][k], sym, 50)).sum() / y.sum()) / (50 / n)
            r["R4"] = ((y & topk(a["or20"][k], sym, 50)).sum() / y.sum()) / (50 / n)
        out.append(r)
    return pd.DataFrame(out).set_index("session")

def stat(d):
    d = np.asarray(d, float); d = d[np.isfinite(d)]; n = len(d); m = d.mean()
    sgn = 1 if m >= 0 else -1; o = np.sort(sgn * d)[::-1]
    t = day_t(d); b = [d[i:i + 5].mean() for i in range(0, n - n % 5, 5)]
    if n % 5 >= 3: b.append(d[n - n % 5:].mean())
    return dict(n=n, mean=m, t=t, block_t=day_t(b), wo1=sgn * o[1:].mean(), wo2=sgn * o[2:].mean(),
                best_share=(o[0] / o.sum() if o.sum() else float("nan")), zero=float((d == 0).mean()))

def load(tier):
    f = f"{S}/universe_{tier}.parquet"
    u = "t" if tier == "live" else "p"; v = ["sl", "sr"] if tier == "live" else ["pg"]
    cols = ["session", "symbol", "entity", "gidx", "mv_up", "mv_dn"] + FACTS + (["in_slist", "in_srebuild"] if tier == "live" else ["in_pgone", "hist_gap"])
    cols += [f"{c}_{w}" for w in [u] + v for c in ("y", "rep5", "top50_score", "top50_gap", "top50_or")]
    return pd.read_parquet(f, columns=cols).sort_values(["session", "symbol"]).reset_index(drop=True)

def groups_of(U):
    G = []
    for s, x in U.groupby("session", sort=True):
        a = dict(sym=x.symbol.to_numpy().astype(str), ent=x.entity.to_numpy().astype(str), mv_up=x.mv_up.to_numpy(float), mv_dn=x.mv_dn.to_numpy(float), idx=x.index.to_numpy())
        for f in FACTS: a[f] = x[f].to_numpy(float)
        G.append((s, int(x.gidx.iloc[0]), a))
    return G

def mask(U, G, keeprow):
    k = np.asarray(keeprow, bool)
    return {s: k[a["idx"]] for s, g, a in G}

def builder_rates(U, w):
    x = U[U[f"y_{w}"].notna()]
    g = x.groupby("session")
    y = x[f"y_{w}"].astype(bool); rep = x[f"rep5_{w}"].astype(bool)
    r = pd.DataFrame({"n_E": g.size(), "movers": y.groupby(x.session).sum(), "n_rep": rep.groupby(x.session).sum(), "rep_movers": (y & rep).groupby(x.session).sum(),
                      "hit6": (y & x[f"top50_score_{w}"].astype(bool)).groupby(x.session).sum(), "hit5": (y & x[f"top50_gap_{w}"].astype(bool)).groupby(x.session).sum(),
                      "hit4": (y & x[f"top50_or_{w}"].astype(bool)).groupby(x.session).sum()})
    r["R1"] = 100 * r.movers / r.n_E; r["R2"] = 100 * r.rep_movers / r.n_rep; r["R3"] = r.R2 / r.R1
    r["R6"] = 100 * r.hit6 / r.movers; r["R5"] = (r.hit5 / r.movers) / (50 / r.n_E); r["R4"] = (r.hit4 / r.movers) / (50 / r.n_E)
    return r

if __name__ == "__main__":
    res = {}
    ses = pd.read_csv(f"{S}/sessions.csv")
    rep_ok = set(ses[ses.scored_repeat == True].session)
    # ---------------- LIVE ----------------
    U = load("live"); assert U.session.min() >= "2026-10-06"
    assert not U[["mv_up", "mv_dn"] + FACTS].isna().any().any()
    G = groups_of(U)
    T = rates(G, None); SL = rates(G, mask(U, G, U.in_slist)); SR = rates(G, mask(U, G, U.in_srebuild))
    chk = {}
    for nm, mine, w in (("t", T, "t"), ("sl", SL, "sl"), ("sr", SR, "sr")):
        b = builder_rates(U, w)
        rs = [s for s in mine.index if s in rep_ok]
        chk[nm] = {c: float(np.nanmax(np.abs(mine.loc[rs if c in ("R2", "R3") else mine.index, c] - b.loc[rs if c in ("R2", "R3") else mine.index, c]))) for c in ("R1", "R2", "R3", "R4", "R5", "R6")}
    res["own_vs_builder_live_maxabs"] = chk
    def cmpu(full, surv, sessions_rep):
        o = {}
        for c in ("R1", "R2", "R3", "R4", "R5", "R6"):
            ix = [s for s in full.index if (c not in ("R2", "R3")) or s in sessions_rep]
            d = full.loc[ix, c] - surv.loc[ix, c]
            o[c] = dict(full=float(full.loc[ix, c].mean()), surv=float(surv.loc[ix, c].mean()), rel=float(d.mean() / surv.loc[ix, c].mean()), **stat(d))
        return o
    res["L_slist_builder_rule"] = cmpu(T, SL, rep_ok)
    res["L_srebuild"] = cmpu(T, SR, rep_ok)
    # corrected S-LIST: INDV is a rename (INDV -> SUPN 2026-11-03, Alpaca corporate actions), a rebuild carries the entity
    keep_fix = U.in_slist | (U.symbol == "INDV")
    SLF = rates(G, mask(U, G, keep_fix)); res["L_slist_INDV_kept"] = cmpu(T, SLF, rep_ok)
    res["dropped_counts"] = {"slist": [int(U[~U.in_slist].entity.nunique()), int((~U.in_slist).sum())], "slist_fix": [int(U[~keep_fix].entity.nunique()), int((~keep_fix).sum())],
                             "slist_fix_repeat_sessions": int((~keep_fix & U.session.isin(rep_ok)).sum())}
    # single-name universes: drop ONE real dropped entity at a time
    one = {}
    for e in sorted(U[~U.in_slist].entity.unique()):
        X = rates(G, mask(U, G, U.entity != e)); c = cmpu(T, X, rep_ok)
        one[e] = {k: [c[k]["mean"], c[k]["t"]] for k in ("R1", "R3", "R5", "R6")}
    res["drop_one_entity"] = one
    # placebo: for every real dropped (entity, sessions) take a random kept entity eligible on >= 80% of those sessions and drop it there
    rng = np.random.default_rng(20270102)
    real = {e: set(x.session) for e, x in U[~U.in_slist].groupby("entity")}
    by_ent = U[U.in_slist].groupby("entity").session.apply(set)
    cand = {e: [k for k, v in by_ent.items() if len(v & ss) >= max(1, math.ceil(0.8 * len(ss)))] for e, ss in real.items()}
    res["placebo_candidates"] = {e: len(v) for e, v in cand.items()}
    ent = U.entity.to_numpy(); sess = U.session.to_numpy()
    pl = []
    NPL = 400
    for i in range(NPL):
        drop = np.zeros(len(U), bool)
        for e, ss in real.items():
            k = cand[e][rng.integers(len(cand[e]))]
            drop |= (ent == k) & np.isin(sess, list(ss))
        X = rates(G, mask(U, G, ~drop)); c = cmpu(T, X, rep_ok)
        pl.append({k: c[k]["mean"] for k in ("R1", "R2", "R3", "R4", "R5", "R6")} | {"rows": int(drop.sum())})
    pl = pd.DataFrame(pl); pl.to_csv(f"{RUN}/analyst_skeptic_universe_placebo.csv" if False else f"{SC}/placebo_live.csv", index=False)
    obs = res["L_slist_builder_rule"]
    res["placebo_live"] = {k: dict(obs=obs[k]["mean"], null_mean=float(pl[k].mean()), null_sd=float(pl[k].std()), p5=float(pl[k].quantile(.05)), p95=float(pl[k].quantile(.95)),
                                   two_sided_p=float(((pl[k] - pl[k].mean()).abs() >= abs(obs[k]["mean"] - pl[k].mean())).mean()), draws=NPL) for k in ("R1", "R2", "R3", "R4", "R5", "R6")}
    res["placebo_live"]["rows_mean"] = float(pl.rows.mean())
    del U, G
    # ---------------- 2Y ----------------
    U = load("2y"); assert U.session.min() >= "2025-04-07" and U.session.max() <= "2026-10-05"
    G = groups_of(U)
    skip = set(sorted(U.session.unique())[:5])      # own flags need 5 lists; the warm-up lists are not in the file
    ok2 = set(U.session.unique()) - skip
    P = rates(G, None); PG = rates(G, mask(U, G, U.in_pgone))
    chk = {}
    for nm, mine, w in (("p", P, "p"), ("pg", PG, "pg")):
        b = builder_rates(U, w); rs = sorted(ok2)
        chk[nm] = {c: float(np.nanmax(np.abs(mine.loc[rs if c in ("R2", "R3") else mine.index, c] - b.loc[rs if c in ("R2", "R3") else mine.index, c]))) for c in ("R1", "R2", "R3", "R4", "R5", "R6")}
    res["own_vs_builder_2y_maxabs"] = chk
    res["Y_pgone_builder_rule"] = cmpu(P, PG, ok2)
    variants = {"Y_pgone_PSKY_kept (rename PSKY->SKYD)": U.in_pgone | (U.symbol == "PSKY"),
                "Y_literal_rebuild (inactive CADE/CIVI/DNB are candidates; PSKY renamed)": U.in_pgone | U.symbol.isin(["PSKY", "CADE", "CIVI", "DNB"]),
                "Y_hist_gap_rows_removed_only": ~U.hist_gap.astype(bool)}
    for nm, k in variants.items():
        X = rates(G, mask(U, G, k)); res[nm] = cmpu(P, X, ok2) | {"dropped": [int(U[~k].entity.nunique()), int((~k).sum())]}
    d = U[~U.in_pgone]
    res["pgone_rows_by_name"] = d.groupby("symbol").agg(rows=("session", "size"), first=("session", "min"), last=("session", "max"), movers=("y_p", "sum"), hist_gap=("hist_gap", "sum")).reset_index().to_dict("records")
    res["sym_2y_has_SKYD_SUPN"] = {s: int((U.symbol == s).sum()) for s in ("SKYD", "SUPN", "PSKY", "PARA", "HZN", "BKH", "MSGK", "MSGS", "INDV")}
    json.dump(res, open(f"{RUN}/analyst_skeptic_universe.json" if False else f"{SC}/rates.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))
