# Educational only — not financial advice
"""KH-04 analyst A (WHO): repeat rate and added lift of catalogue history. DEV only.

Reads ONLY universe_dev.parquet / controls_dev.parquet (never the full or holdout files).
Source of every number: bar study on 2-year history bars (DEV 2025-04-07..2026-05-21). Not Live trades.
Cells: A1-A6, DA1-DA11, DA14, C2 of PREREG.md section 6, the WHO MDE line first, then labelled post-hoc cuts.

Run: /home/user/kh04-scratch/venv/bin/python analyst_a_who.py --data /home/user/kh04-scratch --out ../analyst_a
"""
import argparse, json, math, os, sys, warnings
warnings.filterwarnings('ignore', category=FutureWarning)  # sklearn 1.10 deprecation note on C (C = 1.0 kept, as registered)
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

BASE = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
BPR = [f + "_pr" for f in BASE]
MEM = [f"mem_{k}" for k in range(1, 6)]
DEV_T = 2.61


def day_t(x):
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def stats(per_session, n_events=None, label="", unit="pts"):
    """per_session: Series indexed by session (the day's value). Robust columns as registered."""
    v = per_session.dropna().astype(float)
    s = v.sort_values(ascending=False)
    tot = v.sum()
    out = dict(cell=label, unit=unit, n=None if n_events is None else int(n_events), sessions=int(len(v)),
               avg=float(v.mean()), avg_wo_best=float(s.iloc[1:].mean()), avg_wo_top2=float(s.iloc[2:].mean()),
               best_day=str(s.index[0]), best_day_share=float(s.iloc[0] / tot) if tot > 0 else float("nan"),
               day_t=day_t(v.values), pos_days=float((v > 0).mean()))
    return out


def clears(st):
    return bool(st["day_t"] >= DEV_T and st["avg"] > 0 and st["avg_wo_top2"] > 0 and st["best_day_share"] < 0.5)


def fit_lr(X, y):
    m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8)  # plain L2, C = 1.0, lbfgs, no re-weighting
    m.fit(X, y)
    return m


def recall_at(df, score, ycol, ks=(50, 100)):
    """Per session: movers among the K highest-scored eligible names / the day's movers. Ties A-Z."""
    t = df[["session", "symbol", ycol]].copy()
    t["s"] = score
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True])
    t["r"] = t.groupby("session").cumcount()
    g = t.groupby("session")
    tot = g[ycol].sum()
    out = {}
    for k in ks:
        hit = t[t.r < k].groupby("session")[ycol].sum()
        out[k] = (100.0 * hit / tot).reindex(tot.index)
        out[f"hits{k}"] = hit.reindex(tot.index)
    out["movers"] = tot
    return out


def feats(df, kind, memcols=MEM, cntcol="CNT5", bpr=BPR):
    cols = [df[c].values.astype(float) for c in bpr]
    names = list(bpr)
    if "H" in kind:
        cols.append(df["H_pr"].values.astype(float)); names.append("H_pr")
    if "R" in kind:
        for c in memcols:
            cols.append(df[c].values.astype(float)); names.append(c)
        cols.append(df[cntcol].values / 5.0); names.append(cntcol + "/5")
    return np.column_stack(cols), names


def run_rankers(df, ycol, kinds, memcols=MEM, cntcol="CNT5", bpr=BPR):
    fit = df[df.dev_part == "fit"]; sc = df[df.dev_part == "score"]
    res, coefs = {}, {}
    for kind in kinds:
        Xf, names = feats(fit, kind, memcols, cntcol, bpr)
        Xs, _ = feats(sc, kind, memcols, cntcol, bpr)
        m = fit_lr(Xf, fit[ycol].values.astype(int))
        res[kind] = recall_at(sc, m.decision_function(Xs), ycol)
        coefs[kind] = dict(intercept=float(m.intercept_[0]), **{n: float(c) for n, c in zip(names, m.coef_[0])})
    return res, coefs, sc


def a5(df, flag="REP5", ycol="y"):
    g = df.groupby("session")
    base = g[ycol].mean() * 100
    r = df[df[flag]].groupby("session")[ycol].mean() * 100
    return (r - base), r, base, int(df[flag].sum())


def a6(df, ycol="y"):
    d = df.assign(rep=df.CNT5 >= 1)
    c = d.groupby(["session", "rr5_q5", "or20_q5", "atr_t3", "rep"])[ycol].agg(["sum", "count"]).unstack("rep", fill_value=0)
    c.columns = [f"{a}_{'r' if b else 'o'}" for a, b in c.columns]
    ok = c[(c.count_r >= 1) & (c.count_o >= 3)].copy()
    ok["d"] = 100 * (ok.sum_r / ok.count_r - ok.sum_o / ok.count_o)
    ok["wd"] = ok.d * ok.count_r
    ok["pr"] = 100 * ok.sum_r; ok["po"] = 100 * ok.sum_o / ok.count_o * ok.count_r
    s = ok.groupby("session")[["wd", "count_r", "pr", "po"]].sum()
    out_share = 1 - ok.count_r.sum() / c.count_r.sum()
    return s.wd / s.count_r, s.pr / s.count_r, s.po / s.count_r, int(ok.count_r.sum()), float(out_share)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/home/user/kh04-scratch")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    f = os.path.join(a.data, "universe_dev.parquet")
    assert f.endswith("_dev.parquet")
    cols = (["session", "symbol", "dev_part", "split", "shock", "hist_gap", "lev_inv", "elig95", "kind",
             "y", "y_up", "y_dn", "y_pct", "y95", "REP5", "CNT5", "REP5_95", "CNT5_95", "REP5_full", "CNT5_full",
             "lag_last", "last_side", "H", "H_pr", "rr5_q5", "or20_q5", "atr_t3",
             "mv_u_atr", "mv_d_atr", "pmv_u", "pmv_d", "valid90"] + BASE + BPR + MEM
            + [f"mem95_{k}" for k in range(1, 6)])
    df = pd.read_parquet(f, columns=cols)
    assert set(df.split.unique()) == {"dev"} and df.session.max() <= "2026-05-21" and df.session.min() >= "2025-04-07"
    for c in ["y", "y_up", "y_dn", "y_pct", "y95", "REP5", "REP5_95", "REP5_full"] + MEM:
        df[c] = df[c].astype(bool)
    df = df.sort_values(["session", "symbol"]).reset_index(drop=True)
    R = {"source": "bar study on 2-year history bars, DEV 2025-04-07..2026-05-21 (not Live trades)",
         "rows": int(len(df)), "sessions": int(df.session.nunique())}
    rows = []  # the flat stats table
    configs = []

    def add(st, cfg=None, **extra):
        st.update(extra); st["clears_dev_bar"] = clears(st); rows.append(st)
        if cfg and cfg not in configs:
            configs.append(cfg)
        return st

    # ---------------- MDE line first (no repeat feature is used here) ----------------
    fit = df[df.dev_part == "fit"]; sc = df[df.dev_part == "score"]
    Xf, _ = feats(fit, "B"); Xs, _ = feats(sc, "B")
    mB = fit_lr(Xf, fit.y.values.astype(int))
    recB = recall_at(sc, mB.decision_function(Xs), "y")
    mde = {}
    sds50, sds100 = [], []
    for seed in range(20):
        rng = np.random.default_rng(1000 + seed)
        nf = rng.random(len(fit)); ns = rng.random(len(sc))  # iid uniform = shuffled-within-session noise percentile
        m = fit_lr(np.column_stack([Xf, nf]), fit.y.values.astype(int))
        r = recall_at(sc, m.decision_function(np.column_stack([Xs, ns])), "y")
        sds50.append(float((r[50] - recB[50]).std(ddof=1))); sds100.append(float((r[100] - recB[100]).std(ddof=1)))
    nS = sc.session.nunique()
    mde["sd_recall50_diff_seed0"] = sds50[0]; mde["sd_recall50_diff_median20"] = float(np.median(sds50))
    mde["sd_recall100_diff_median20"] = float(np.median(sds100))
    mde["sessions"] = int(nS)
    mde["mde_recall50_pts_seed0"] = 2.49 * sds50[0] / math.sqrt(nS)
    mde["mde_recall50_pts_median20"] = 2.49 * float(np.median(sds50)) / math.sqrt(nS)
    mde["mde_recall100_pts_median20"] = 2.49 * float(np.median(sds100)) / math.sqrt(nS)
    R["mde"] = mde
    print("WHO MDE (printed before any repeat number):", json.dumps(mde, indent=1)); sys.stdout.flush()

    # ---------------- A1-A3 (+DA11, C2): rankers, target CAT75 ----------------
    res, coefs, sc = run_rankers(df, "y", ["B", "BR", "BH", "BHR"])
    nsc = int(len(sc)); nmov = int(sc.y.sum())
    lv = {k: dict(recall50=float(res[k][50].mean()), recall100=float(res[k][100].mean())) for k in res}
    lv["random50"] = float((50 / sc.groupby("session").size() * 100).mean())
    R["ranker_levels"] = lv; R["coefs"] = coefs
    add(stats(res["BR"][50] - res["B"][50], nsc, "A1 P0-WHO B+R vs B recall@50"), "A1", movers=nmov)
    add(stats(res["BR"][100] - res["B"][100], nsc, "A2 B+R vs B recall@100"), "A2", movers=nmov)
    add(stats(res["BHR"][50] - res["BH"][50], nsc, "A3 B+H+R vs B+H recall@50"), "A3", movers=nmov)
    add(stats(res["BH"][50] - res["B"][50], nsc, "DA11 B+H vs B recall@50"), "DA11", movers=nmov)
    add(stats(res["BH"][100] - res["B"][100], nsc, "DA11 B+H vs B recall@100"), "DA11", movers=nmov)
    add(stats(res["BHR"][50] - res["B"][50], nsc, "DA11 B+H+R vs B recall@50 (shown beside)"), "DA11", movers=nmov)
    d = res["BR"][50] - res["B"][50]
    sh = sc.drop_duplicates("session").set_index("session").shock
    R["A1_wo_shock_note"] = "no shock session lies in DEV-score (shock = 2025-04-07..04-11 is in DEV-fit)"
    R["A1_shock_sessions_in_score"] = int(sh.reindex(d.index).sum())
    # C2 precision
    prB = 100 * res["B"]["hits50"] / 50; prBR = 100 * res["BR"]["hits50"] / 50
    base = sc.groupby("session").y.mean() * 100
    R["C2"] = dict(precision50_B=float(prB.mean()), precision50_BR=float(prBR.mean()), base_rate=float(base.mean()),
                   hits50_B=float(res["B"]["hits50"].mean()), hits50_BR=float(res["BR"]["hits50"].mean()),
                   movers_per_session=float(res["B"]["movers"].mean()))
    add(stats(prBR - prB, nsc, "C2 precision@50 B+R minus B"), "C2")
    add(stats(prBR - base, nsc, "C2 precision@50 B+R minus base rate"), "C2")

    # ---------------- A4: % label ----------------
    res4, coefs4, _ = run_rankers(df, "y_pct", ["B", "BR"])
    R["A4_levels"] = {k: float(res4[k][50].mean()) for k in res4}; R["coefs_pct_label"] = coefs4
    add(stats(res4["BR"][50] - res4["B"][50], nsc, "A4 B+R vs B recall@50, % label"), "A4", movers=int(sc.y_pct.sum()))

    # ---------------- A5, A6 (all 280 DEV sessions) ----------------
    dd, r, b, n = a5(df)
    R["A5"] = dict(rate_rep=float(r.mean()), rate_base=float(b.mean()), ratio_of_means=float(r.mean() / b.mean()),
                   mean_daily_ratio=float((r / b).mean()))
    add(stats(dd, n, "A5 raw repeat rate: P(y|REP5) - P(y|E)"), "A5", ratio=float(r.mean() / b.mean()))
    d6, pr6, po6, n6, out6 = a6(df)
    R["A6"] = dict(rate_rep=float(pr6.mean()), rate_matched_nonrep=float(po6.mean()),
                   ratio_of_means=float(pr6.mean() / po6.mean()), share_rep_outside_cells=out6)
    add(stats(d6, n6, "A6 matched repeat rate (rr5 q5 x or20 q5 x atr t3)"), "A6", ratio=float(pr6.mean() / po6.mean()))

    # ---------------- DA1 by lag ----------------
    da = []
    for k in range(1, 6):
        dd_, r_, b_, n_ = a5(df, f"mem_{k}")
        add(stats(dd_, n_, f"DA1 lag {k}: P(y|mem_{k}) - P(y|E)"), "DA1", ratio=float(r_.mean() / b_.mean()),
            rate=float(r_.mean()), base=float(b_.mean()))
    for k in range(1, 6):
        t = df.assign(fl=df.lag_last == k)
        dd_, r_, b_, n_ = a5(t, "fl")
        add(stats(dd_, n_, f"DA1 most recent appearance at lag {k} (lag_last={k})"), "DA1",
            ratio=float(r_.mean() / b_.mean()), rate=float(r_.mean()), base=float(b_.mean()))
    # ---------------- DA2 by count ----------------
    for lab, msk in [("0", df.CNT5 == 0), ("1", df.CNT5 == 1), ("2", df.CNT5 == 2), ("3+", df.CNT5 >= 3)]:
        t = df.assign(fl=msk)
        dd_, r_, b_, n_ = a5(t, "fl")
        add(stats(dd_, n_, f"DA2 CNT5 = {lab}: P(y|.) - P(y|E)"), "DA2", ratio=float(r_.mean() / b_.mean()),
            rate=float(r_.mean()), base=float(b_.mean()))
    # ---------------- DA3 recall of the day's movers by the flag ----------------
    mv = df[df.y]
    g = mv.groupby("session")
    rec_rep = 100 * g.REP5.mean(); rec_l1 = 100 * g.mem_1.mean()
    size_rep = df.groupby("session").REP5.sum(); size_l1 = df.groupby("session").mem_1.sum()
    nE = df.groupby("session").size()
    R["DA3"] = dict(recall_REP5=float(rec_rep.mean()), list_REP5_median=float(size_rep.median()),
                    list_REP5_share_of_E=float((size_rep / nE).mean() * 100),
                    recall_lag1=float(rec_l1.mean()), list_lag1_median=float(size_l1.median()),
                    list_lag1_share_of_E=float((size_l1 / nE).mean() * 100),
                    movers_per_session=float(g.size().mean()), eligible_median=float(nE.median()))
    add(stats(rec_rep - 100 * size_rep / nE, int(df.REP5.sum()), "DA3 share of today's movers that are REP5 minus REP5 share of E"), "DA3")
    add(stats(rec_l1 - 100 * size_l1 / nE, int(df.mem_1.sum()), "DA3 share of today's movers that are lag-1 members minus lag-1 share of E"), "DA3")
    # ---------------- DA4 inside quintiles of the 8 other baseline features ----------------
    da4 = []
    for fcol in [x for x in BASE if x != "rr5"]:
        q = np.minimum((df[fcol + "_pr"] * 5).astype(int), 4)
        t = df.assign(q=q)
        c = t.groupby(["session", "q"]).agg(n=("y", "size"), ya=("y", "mean"), nr=("REP5", "sum"))
        yr = t[t.REP5].groupby(["session", "q"]).y.mean()
        c["yr"] = yr; c = c[c.nr >= 1]
        c["d"] = 100 * (c.yr - c.ya); c["wd"] = c.d * c.nr
        s = c.groupby("session")[["wd", "nr"]].sum()
        st = add(stats(s.wd / s.nr, int(c.nr.sum()), f"DA4 A5 inside quintiles of {fcol} (weighted by repeats)"), "DA4_" + fcol)
        perq = c.groupby("q").apply(lambda x: pd.Series(dict(d=x.d.mean(), rate_rep=100 * x.yr.mean(), rate_all=100 * x.ya.mean(), n_rep=x.nr.sum())))
        for qq, rw in perq.iterrows():
            da4.append(dict(feature=fcol, quintile=int(qq) + 1, diff_pts=float(rw.d), rate_rep=float(rw.rate_rep),
                            rate_all=float(rw.rate_all), n_rep=int(rw.n_rep)))
    # rr5 itself, shown beside (part of the stale-ATR question; A6 is the gated version) -> counted post-hoc
    pd.DataFrame(da4).to_csv(os.path.join(a.out, "da4_quintiles.csv"), index=False)
    # ---------------- DA5 size of today's best move, repeats vs matched ----------------
    ctl = pd.read_parquet(os.path.join(a.data, "controls_dev.parquet"), columns=["session", "key", "symbol", "ctrl_symbol"])
    ctl = ctl[ctl.key == "90"]
    df["best_atr"] = np.fmax(df.mv_u_atr, df.mv_d_atr); df["best_pct"] = 100 * np.fmax(df.pmv_u, df.pmv_d)
    rep = df.loc[df.REP5, ["session", "symbol", "best_atr", "best_pct"]]
    j = ctl.merge(rep[["session", "symbol"]], on=["session", "symbol"]).merge(
        df[["session", "symbol", "best_atr", "best_pct", "CNT5"]].rename(columns={"symbol": "ctrl_symbol", "best_atr": "c_atr", "best_pct": "c_pct"}),
        on=["session", "ctrl_symbol"])
    assert (j.CNT5 == 0).all()
    cm = j.groupby(["session", "symbol"])[["c_atr", "c_pct"]].mean().reset_index()
    e = rep.merge(cm, on=["session", "symbol"])
    g = e.groupby("session")
    R["DA5"] = dict(rep_best_atr=float(g.best_atr.mean().mean()), ctrl_best_atr=float(g.c_atr.mean().mean()),
                    rep_best_pct=float(g.best_pct.mean().mean()), ctrl_best_pct=float(g.c_pct.mean().mean()), n=int(len(e)))
    add(stats(g.best_atr.mean() - g.c_atr.mean(), len(e), "DA5 today's best 90-min move, repeats minus matched, ATR", unit="ATR"), "DA5")
    add(stats(g.best_pct.mean() - g.c_pct.mean(), len(e), "DA5 today's best 90-min move, repeats minus matched, %", unit="% of price"), "DA5")
    # ---------------- DA6 CAT95 ----------------
    d95 = df[df.elig95].copy()
    for fcol in BASE:  # percentile among the $95M universe: (average rank - 0.5) / n
        gg = d95.groupby("session")[fcol]
        d95[fcol + "_pr95"] = (gg.rank(method="average") - 0.5) / gg.transform("size")
    m95 = [f"mem95_{k}" for k in range(1, 6)]
    for c in m95:
        d95[c] = d95[c].astype(bool)
    r95, c95, sc95 = run_rankers(d95, "y95", ["B", "BR"], m95, "CNT5_95", [x + "_pr95" for x in BASE])
    R["DA6_levels"] = {k: float(r95[k][50].mean()) for k in r95}
    add(stats(r95["BR"][50] - r95["B"][50], len(sc95), "DA6 A1 on CAT95 (B+R vs B recall@50)"), "DA6", movers=int(sc95.y95.sum()))
    dd_, r_, b_, n_ = a5(d95, "REP5_95", "y95")
    add(stats(dd_, n_, "DA6 A5 on CAT95"), "DA6", ratio=float(r_.mean() / b_.mean()), rate=float(r_.mean()), base=float(b_.mean()))
    # ---------------- DA7 CATFULL flag ----------------
    dd_, r_, b_, n_ = a5(df, "REP5_full")
    add(stats(dd_, n_, "DA7 A5 with prior membership from CATFULL (09:35 clock)"), "DA7", ratio=float(r_.mean() / b_.mean()),
        rate=float(r_.mean()), base=float(b_.mean()))
    # ---------------- DA8 without the shock sessions ----------------
    ns = df[~df.shock.astype(bool)]
    dd_, r_, b_, n_ = a5(ns)
    add(stats(dd_, n_, "DA8 A5 without 2025-04-07..04-11"), "DA8", ratio=float(r_.mean() / b_.mean()))
    d6_, p_, o_, n6_, _ = a6(ns)
    add(stats(d6_, n6_, "DA8 A6 without 2025-04-07..04-11"), "DA8", ratio=float(p_.mean() / o_.mean()))
    # ---------------- DA9 without leveraged / inverse funds ----------------
    nl = df[~df.lev_inv.astype(bool)]
    r9, c9, sc9 = run_rankers(nl, "y", ["B", "BR"])
    R["DA9_levels"] = {k: float(r9[k][50].mean()) for k in r9}
    R["DA9_note"] = ("rows of flagged leveraged / inverse funds removed (flag from a Dec-2026 file; unknown names kept); "
                     "movers = the day's catalogue names that remain; percentiles and flags unchanged")
    add(stats(r9["BR"][50] - r9["B"][50], len(sc9), "DA9 A1 without leveraged / inverse funds"), "DA9", movers=int(sc9.y.sum()))
    dd_, r_, b_, n_ = a5(nl)
    add(stats(dd_, n_, "DA9 A5 without leveraged / inverse funds"), "DA9", ratio=float(r_.mean() / b_.mean()))
    d6_, p_, o_, n6_, _ = a6(nl)
    add(stats(d6_, n6_, "DA9 A6 without leveraged / inverse funds"), "DA9", ratio=float(p_.mean() / o_.mean()))
    # ---------------- DA10 side table ----------------
    side = []
    bu = df.groupby("session").y_up.mean() * 100; bd = df.groupby("session").y_dn.mean() * 100
    for lab, msk in [("last_side up", df.last_side == 1), ("last_side down", df.last_side == -1), ("no history", df.last_side == 0)]:
        t = df[msk]; g = t.groupby("session")
        pu = g.y_up.mean() * 100; pdn = g.y_dn.mean() * 100
        side.append(dict(group=lab, n=int(len(t)), p_up=float(pu.mean()), p_dn=float(pdn.mean()),
                         base_up=float(bu.mean()), base_dn=float(bd.mean()),
                         same_minus_opp=float(((pu - pdn) if "up" in lab else (pdn - pu)).mean()),
                         same_minus_opp_t=day_t(((pu - pdn) if "up" in lab else (pdn - pu)).values)))
        if lab != "no history":
            add(stats((pu - pdn) if "up" in lab else (pdn - pu), len(t), f"DA10 {lab}: P(same-side mover) - P(opposite-side mover)"), "DA10",
                rate=float((pu if 'up' in lab else pdn).mean()), base=float((pdn if 'up' in lab else pu).mean()))
    pd.DataFrame(side).to_csv(os.path.join(a.out, "da10_side_table.csv"), index=False)
    # ---------------- DA14 single-feature recall@50 ----------------
    rnd = 100 * 50 / sc.groupby("session").size()
    R["DA14"] = {}
    for fcol in ["CNT5", "H", "rr5", "or20"]:
        r1 = recall_at(sc, sc[fcol].values.astype(float), "y")
        R["DA14"][fcol] = dict(recall50=float(r1[50].mean()), recall100=float(r1[100].mean()))
        add(stats(r1[50] - rnd, nsc, f"DA14 recall@50 of {fcol} alone minus random (50 / E)"), "DA14_" + fcol, rate=float(r1[50].mean()),
            base=float(rnd.mean()))
        add(stats(r1[50] - res["B"][50], nsc, f"DA14 recall@50 of {fcol} alone minus ranker B"), "DA14_" + fcol, rate=float(r1[50].mean()),
            base=float(res["B"][50].mean()))

    n_reg = len(configs)
    # ---------------- exploratory, post-hoc (counted; cannot be finalists) ----------------
    ph = []
    ng = df[~df.hist_gap.astype(bool)]
    rg, _, scg = run_rankers(ng, "y", ["B", "BR"])
    add(stats(rg["BR"][50] - rg["B"][50], len(scg), "POST-HOC PH1 A1 without hist_gap rows"), None, movers=int(scg.y.sum())); ph.append("PH1")
    dd_, r_, b_, n_ = a5(ng)
    add(stats(dd_, n_, "POST-HOC PH2 A5 without hist_gap rows"), None, ratio=float(r_.mean() / b_.mean())); ph.append("PH2")
    d6_, p_, o_, n6_, _ = a6(ng)
    add(stats(d6_, n6_, "POST-HOC PH3 A6 without hist_gap rows"), None, ratio=float(p_.mean() / o_.mean())); ph.append("PH3")
    # PH4: A1 by halves of DEV-score (stability)
    ss = sorted(d.index); h = len(ss) // 2
    add(stats(d.loc[ss[:h]], None, f"POST-HOC PH4 A1 first half of DEV-score ({ss[0]}..{ss[h-1]})"), None)
    add(stats(d.loc[ss[h:]], None, f"POST-HOC PH4 A1 second half of DEV-score ({ss[h]}..{ss[-1]})"), None); ph.append("PH4")
    # PH5: A2-style at K = 25 and 200 (list-size sensitivity of the added lift)
    fitd = df[df.dev_part == "fit"]
    XfB, _ = feats(fitd, "B"); XsB, _ = feats(sc, "B"); XfR, _ = feats(fitd, "BR"); XsR, _ = feats(sc, "BR")
    rb = recall_at(sc, fit_lr(XfB, fitd.y.values.astype(int)).decision_function(XsB), "y", ks=(25, 200))
    rr = recall_at(sc, fit_lr(XfR, fitd.y.values.astype(int)).decision_function(XsR), "y", ks=(25, 200))
    for k in (25, 200):
        add(stats(rr[k] - rb[k], nsc, f"POST-HOC PH5 B+R vs B recall@{k}"), None, rate=float(rr[k].mean()), base=float(rb[k].mean()))
    ph.append("PH5")
    # PH6: concentration - top 20 names' share of all repeat-flag name-sessions and of repeat hits
    rp = df[df.REP5]
    vc = rp.symbol.value_counts(); hc = rp[rp.y].symbol.value_counts()
    R["PH6_concentration"] = dict(names_with_flag=int(len(vc)), top20_share_of_flags=float(vc.head(20).sum() / vc.sum()),
                                  top20_names=vc.head(20).index.tolist(), top20_share_of_repeat_hits=float(hc.head(20).sum() / hc.sum()),
                                  top20_hit_names=hc.head(20).index.tolist(),
                                  kind_share_of_flags=(rp.kind.value_counts() / len(rp)).round(4).to_dict(),
                                  kind_share_of_E=(df.kind.value_counts() / len(df)).round(4).to_dict())
    ph.append("PH6")
    # PH7: A5 by half of DEV (2025-04..2025-10 vs later)
    dd, r, b, n = a5(df); ss = sorted(dd.index); h = len(ss) // 2
    add(stats(dd.loc[ss[:h]], None, f"POST-HOC PH7 A5 first half of DEV ({ss[0]}..{ss[h-1]})"), None)
    add(stats(dd.loc[ss[h:]], None, f"POST-HOC PH7 A5 second half of DEV ({ss[h]}..{ss[-1]})"), None); ph.append("PH7")

    R["configs_registered_scored"] = configs; R["n_registered"] = n_reg
    R["configs_posthoc"] = ph; R["n_posthoc"] = len(ph)
    T = pd.DataFrame(rows)
    T.to_csv(os.path.join(a.out, "who_cells.csv"), index=False)
    pd.DataFrame(coefs).to_csv(os.path.join(a.out, "ranker_coefs_dev_fit.csv"))
    pd.DataFrame({"B_r50": res["B"][50], "BR_r50": res["BR"][50], "BH_r50": res["BH"][50], "BHR_r50": res["BHR"][50],
                  "B_r100": res["B"][100], "BR_r100": res["BR"][100], "movers": res["B"]["movers"]}).to_csv(
        os.path.join(a.out, "recall_by_session.csv"))
    pd.DataFrame({"a5_diff": dd, "rate_rep": r, "base": b}).join(d6.rename("a6_diff")).to_csv(os.path.join(a.out, "rate_by_session.csv"))
    json.dump(R, open(os.path.join(a.out, "who_results.json"), "w"), indent=1, default=float)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80); pd.set_option("display.max_rows", 200)
    print(T[["cell", "n", "sessions", "avg", "avg_wo_best", "avg_wo_top2", "best_day_share", "day_t", "clears_dev_bar"]].round(3).to_string())
    print(json.dumps({k: v for k, v in R.items() if k not in ("coefs", "coefs_pct_label")}, indent=1, default=float))
    print(pd.DataFrame(coefs).round(3).to_string())
    print(pd.DataFrame(side).round(3).to_string())
    print(pd.DataFrame(da4).round(2).to_string())


if __name__ == "__main__":
    main()
