# Educational only — not financial advice
"""KH-05 analyst A (WHO): which names make the afternoon's 50 movers, from the 12:00 state. DEV ONLY.

Reads ONLY universe12_dev.parquet / aftlist_dev.parquet / daylist_dev.parquet (never the full or holdout files).
Source of every number: bar study on 2-year history bars (DEV 2025-04-07..2026-05-21). Not Live trades, not a
2-year backtest. Rankers fitted on DEV-fit (100 sessions), scored on DEV-score (175 sessions), inner purge unused.
Cells: A1-A5, DA1-DA10, DA12-DA14, DA17-DA19 of PREREG.md section 7 (DA11, DA15, DA16 are holdout-pass only),
the WHO MDE line first, then labelled post-hoc cuts (counted, cannot pass).

Helpers copied from ../2026-12-30-KH-repeat-movers/code/analyst_a_who.py (fit_lr, recall_at, stats) and
skeptic_stats_2_baseline.py (nw_t, the one fixed tree setting). No simulator, no R: recall only.

Run: /home/user/kh05-scratch/venv/bin/python analyst_a_who.py --data /home/user/kh05-scratch --out ../analyst_a
"""
import argparse, json, math, os, sys, warnings
warnings.filterwarnings("ignore", category=FutureWarning)
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

F9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
F12 = ["rng_am", "rrng_am", "rng_60", "rng_30", "rvol_am", "rvol_60", "vshare_60", "mv_open", "mv_950", "mv_pc",
       "dist_ext", "vwap_dist"]
BCLK = ["atr_pct", "rr5", "ladv"]
DEV_T = math.sqrt(2 * math.log(49))  # 2.79: all 48 configurations, the two-sided B1 counted twice
KS = (25, 50, 100, 200)
KH04_FROZEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "2026-12-30-KH-repeat-movers",
                           "frozen", "ranker_coefs.json")


def pr(cols):
    return [c + "_pr" for c in cols]


def day_t(x):  # identical to mcf/analytics/robust.py day_t
    x = np.asarray(x, float); n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, L=5):  # "carry t": Newey-West (Bartlett), 5 session lags
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x)
    if n <= 2:
        return 0.0
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def stats(per_session, n=None, label="", unit="pts"):
    v = per_session.dropna().astype(float)
    s = v.sort_values(ascending=False)
    tot = v.sum()
    return dict(cell=label, unit=unit, n=None if n is None else int(n), sessions=int(len(v)), avg=float(v.mean()),
                avg_wo_best=float(s.iloc[1:].mean()), avg_wo_top2=float(s.iloc[2:].mean()), best_day=str(s.index[0]),
                best_day_share=float(s.iloc[0] / tot) if tot > 0 else float("nan"), day_t=day_t(v.values),
                carry_t=nw_t(v.values), pos_days=float((v > 0).mean()), median=float(v.median()),
                worst_day=float(v.min()))


def fit_lr(X, y):
    return LogisticRegression(C=1.0, max_iter=2000, tol=1e-8).fit(X, y)  # plain L2, C = 1.0, no re-weighting


def fit_tree(X, y):  # KH-04's one fixed tree setting (DA19 only)
    return HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200,
                                          l2_regularization=1.0, early_stopping=False, random_state=0).fit(X, y)


def recall_at(df, score, ycol, ks=KS, within=None):
    """Per session: movers among the K highest-scored eligible names / the day's movers (ties A-Z).
    `within` = a boolean column: count hits and movers only where it is true (the top K is still of ALL names)."""
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "y": df[ycol].values.astype(float),
                      "s": np.asarray(score, float)})
    if within is not None:
        t["y"] = t.y * df[within].values.astype(float)
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True])
    t["r"] = t.groupby("session").cumcount()
    tot = t.groupby("session").y.sum()
    out = {"movers": tot}
    for k in ks:
        hit = t[t.r < k].groupby("session").y.sum().reindex(tot.index).fillna(0.0)
        out[k] = (100.0 * hit / tot.where(tot > 0))
        out[f"hits{k}"] = hit
    return out


def split(df):
    return df[df.dev_part == "fit"], df[df.dev_part == "score"]


def lr_scores(df, cols, ycol, fit_mask=None, model="lr"):
    f, s = split(df)
    if fit_mask is not None:
        f = f[fit_mask.reindex(f.index).values]
    X = f[cols].values.astype(float)
    m = (fit_lr if model == "lr" else fit_tree)(X, f[ycol].values.astype(int))
    sc = m.decision_function(s[cols].values.astype(float))
    co = None
    if model == "lr":
        co = dict(intercept=float(m.intercept_[0]), **{c: float(v) for c, v in zip(cols, m.coef_[0])})
    return s, sc, co


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/home/user/kh05-scratch")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    f = os.path.join(a.data, "universe12_dev.parquet")
    assert f.endswith("_dev.parquet")
    cols = (["session", "symbol", "dev_part", "split", "tier", "shock", "fomc", "hist_gap", "lev", "elig95",
             "in_last20_packs", "n_E12", "y", "y_up", "y_dn", "y_pct", "y_net", "y95", "carried", "fresh", "am_y",
             "k4_y", "aft_mv_u_atr", "aft_mv_d_atr"] + F9 + F12 + pr(F9) + pr(F12))
    df = pd.read_parquet(f, columns=cols)
    assert set(df.split.unique()) == {"dev"} and df.session.max() <= "2026-05-21" and df.session.min() >= "2025-04-07"
    assert set(df.tier.unique()) == {"2y"}
    for c in ["y", "y_up", "y_dn", "y_pct", "y_net", "y95", "carried", "fresh", "am_y", "k4_y", "shock", "fomc",
              "hist_gap", "lev", "elig95", "in_last20_packs"]:
        df[c] = df[c].astype(bool)
    df = df.sort_values(["session", "symbol"]).reset_index(drop=True)
    fit, sc = split(df)
    nS = sc.session.nunique(); nsc = len(sc)
    R = {"note": "Educational only — not financial advice",
         "source": "bar study on 2-year history bars, DEV 2025-04-07..2026-05-21 (not Live trades, not a 2-year backtest)",
         "rows": int(len(df)), "fit_rows": int(len(fit)), "fit_sessions": int(fit.session.nunique()),
         "score_rows": int(nsc), "score_sessions": int(nS), "dev_t_bar": DEV_T,
         "missing_pr_cells": int(df[pr(F9) + pr(F12)].isna().sum().sum())}
    assert fit.session.max() < "2025-09-02" and sc.session.min() >= "2025-09-09"
    rows, configs = [], []

    def add(st, cfg, cond=None, **extra):
        st.update(extra); st["config"] = cfg
        st["t_clears_dev_bar"] = bool(st["avg"] > 0 and st["day_t"] >= DEV_T and st["carry_t"] >= DEV_T)
        st["dev_condition"] = cond or "none (descriptive)"
        rows.append(st)
        if cfg not in configs:
            configs.append(cfg)
        return st

    # ---------------- MDE line FIRST (R950 vs R950 + one noise feature) ----------------
    Xf = fit[pr(F9)].values.astype(float); Xs = sc[pr(F9)].values.astype(float); yf = fit.y.values.astype(int)
    m0 = fit_lr(Xf, yf); r0 = recall_at(sc, m0.decision_function(Xs), "y")
    sds = []
    for seed in range(20):
        rng = np.random.default_rng(1200 + seed)
        m = fit_lr(np.column_stack([Xf, rng.random(len(fit))]), yf)
        r = recall_at(sc, m.decision_function(np.column_stack([Xs, rng.random(len(sc))])), "y")
        sds.append(float((r[50] - r0[50]).std(ddof=1)))
    R["mde"] = dict(sessions=int(nS), sd_seed0=sds[0], sd_median20=float(np.median(sds)), sd_max20=float(np.max(sds)),
                    mde_pts_seed0=2.49 * sds[0] / math.sqrt(nS), mde_pts_median20=2.49 * float(np.median(sds)) / math.sqrt(nS))
    print("WHO MDE (printed before any cell mean):", json.dumps(R["mde"])); sys.stdout.flush()

    # ---------------- main rankers on y ----------------
    S, coefs = {}, {}
    _, S["R1200"], coefs["R1200"] = lr_scores(df, pr(F9 + F12), "y")
    _, S["R950"], coefs["R950"] = lr_scores(df, pr(F9), "y")
    _, S["BCLK"], coefs["BCLK"] = lr_scores(df, pr(BCLK), "y")
    S["BMOV"] = sc.rng_am.values.astype(float)
    _, S["F12only"], coefs["F12only"] = lr_scores(df, pr(F12), "y")
    kz = json.load(open(KH04_FROZEN))["holdout"]["main"]["B"]
    S["KH04frozenB"] = kz["intercept"] + sum(sc[c].values.astype(float) * w for c, w in kz["coef"].items())
    coefs["KH04frozenB (fitted by KH-04 on the 09:50-anchored target, all 280 DEV sessions)"] = dict(intercept=kz["intercept"], **kz["coef"])
    rec = {k: recall_at(sc, v, "y") for k, v in S.items()}
    rnd = (100.0 * 50 / sc.groupby("session").size())
    nmov = int(sc.y.sum())
    R["coefs"] = coefs

    def d(a_, b_, k=50, r=rec):
        return r[a_][k] - r[b_][k]

    # ---------------- gated cells ----------------
    add(stats(d("R1200", "R950"), nsc, "A1 P0-WHO recall@50 R1200 - R950, target y"), "A1",
        "W1 DEV part: > 0 with day t and carry t >= 2.79", movers=nmov, lhs=float(rec["R1200"][50].mean()),
        rhs=float(rec["R950"][50].mean()), size_floor=2.0)
    add(stats(d("R1200", "BMOV"), nsc, "A2 recall@50 R1200 - BMOV (already moving)"), "A2", "W4 DEV part: > 0",
        movers=nmov, lhs=float(rec["R1200"][50].mean()), rhs=float(rec["BMOV"][50].mean()), size_floor=1.0)
    add(stats(d("R1200", "BCLK"), nsc, "A3 recall@50 R1200 - BCLK (clock-and-ATR)"), "A3", "W4 DEV part: > 0",
        movers=nmov, lhs=float(rec["R1200"][50].mean()), rhs=float(rec["BCLK"][50].mean()), size_floor=2.0)
    # A4: % label, both rankers refitted
    _, s4a, c4a = lr_scores(df, pr(F9 + F12), "y_pct"); _, s4b, c4b = lr_scores(df, pr(F9), "y_pct")
    r4 = {"R1200": recall_at(sc, s4a, "y_pct"), "R950": recall_at(sc, s4b, "y_pct"),
          "BMOV": recall_at(sc, S["BMOV"], "y_pct")}
    R["coefs_pct_label"] = {"R1200": c4a, "R950": c4b}
    add(stats(r4["R1200"][50] - r4["R950"][50], nsc, "A4 recall@50 R1200 - R950, % label (both refitted on y_pct)"), "A4",
        "W5 DEV part: > 0", movers=int(sc.y_pct.sum()), lhs=float(r4["R1200"][50].mean()), rhs=float(r4["R950"][50].mean()),
        size_floor=0.0)
    # A5: fresh movers only
    rf = {k: recall_at(sc, S[k], "y", within="fresh") for k in ["R1200", "R950", "BMOV", "BCLK"]}
    ok5 = rf["R1200"]["movers"] >= 5
    R["A5_sessions_ge5_fresh"] = int(ok5.sum()); R["A5_fresh_movers_per_session"] = float(rf["R1200"]["movers"].mean())
    add(stats((rf["R1200"][50] - rf["R950"][50])[ok5], nsc, "A5 recall@50 over FRESH movers, R1200 - R950"), "A5",
        "W6 is a holdout condition; DEV reading: > 0", movers=int(sc.fresh.sum()), lhs=float(rf["R1200"][50][ok5].mean()),
        rhs=float(rf["R950"][50][ok5].mean()), size_floor=0.0)

    # ---------------- DA1 levels ----------------
    lv = {}
    for k in ["R1200", "R950", "BCLK", "BMOV"]:
        lv[k] = dict(recall50=float(rec[k][50].mean()), precision50=float((100 * rec[k]["hits50"] / 50).mean()),
                     hits50=float(rec[k]["hits50"].mean()), recall25=float(rec[k][25].mean()),
                     recall100=float(rec[k][100].mean()), recall200=float(rec[k][200].mean()))
        add(stats(rec[k][50] - rnd, nsc, f"DA1 recall@50 of {k} minus random (50 / E12)"), "DA1", movers=nmov,
            lhs=float(rec[k][50].mean()), rhs=float(rnd.mean()))
    base = 100 * sc.groupby("session").y.mean()
    lv["random"] = dict(recall50=float(rnd.mean()), precision50=float(base.mean()), hits50=float((50 * base / 100).mean()))
    lv["movers_per_session"] = float(rec["R1200"]["movers"].mean()); lv["eligible_median"] = float(sc.groupby("session").size().median())
    R["DA1_levels"] = lv
    # ---------------- DA2 ----------------
    for k in (25, 100, 200):
        add(stats(d("R1200", "R950", k), nsc, f"DA2 A1 at recall@{k}"), "DA2_" + str(k), movers=nmov,
            lhs=float(rec["R1200"][k].mean()), rhs=float(rec["R950"][k].mean()))
    # ---------------- DA3 ----------------
    add(stats(d("R950", "KH04frozenB"), nsc, "DA3 recall@50 R950 (refitted on y) - KH-04 frozen 09:50 weights"), "DA3",
        movers=nmov, lhs=float(rec["R950"][50].mean()), rhs=float(rec["KH04frozenB"][50].mean()))
    add(stats(d("R1200", "KH04frozenB"), nsc, "DA3 recall@50 R1200 - KH-04 frozen 09:50 weights"), "DA3", movers=nmov,
        lhs=float(rec["R1200"][50].mean()), rhs=float(rec["KH04frozenB"][50].mean()))
    # ---------------- DA4 ----------------
    add(stats(d("F12only", "R950"), nsc, "DA4 recall@50 F12 alone - R950"), "DA4", movers=nmov,
        lhs=float(rec["F12only"][50].mean()), rhs=float(rec["R950"][50].mean()))
    add(stats(d("R1200", "F12only"), nsc, "DA4 (beside) recall@50 R1200 - F12 alone"), "DA4", movers=nmov,
        lhs=float(rec["R1200"][50].mean()), rhs=float(rec["F12only"][50].mean()))
    # ---------------- DA5 ----------------
    for fc in ["rvol_am", "rng_60", "mv_950"]:
        r1 = recall_at(sc, sc[fc].values.astype(float), "y")
        add(stats(r1[50] - rnd, nsc, f"DA5 recall@50 of {fc} alone minus random"), "DA5_" + fc, movers=nmov,
            lhs=float(r1[50].mean()), rhs=float(rnd.mean()))
        add(stats(rec["R1200"][50] - r1[50], nsc, f"DA5 (beside) recall@50 R1200 minus {fc} alone"), "DA5_" + fc, movers=nmov,
            lhs=float(rec["R1200"][50].mean()), rhs=float(r1[50].mean()))
    # ---------------- DA6 carried vs fresh ----------------
    g = sc.groupby("session")
    mv = sc[sc.y].groupby("session")
    sh_car = 100 * mv.carried.mean(); sh_k4 = 100 * mv.k4_y.mean()
    p_am = 100 * sc[sc.am_y].groupby("session").y.mean(); p_oth = 100 * sc[~sc.am_y].groupby("session").y.mean()
    p_k4 = 100 * sc[sc.k4_y].groupby("session").y.mean(); p_nk4 = 100 * sc[~sc.k4_y].groupby("session").y.mean()
    rc = {k: recall_at(sc, S[k], "y", within="carried") for k in ["R1200", "R950", "BMOV"]}
    amsz = g.am_y.sum()
    R["DA6"] = dict(share_carried_pct=float(sh_car.mean()), share_fresh_pct=float(100 - sh_car.mean()),
                    carried_per_session=float(mv.carried.sum().mean()), fresh_per_session=float(mv.fresh.sum().mean()),
                    share_carried_min=float(sh_car.min()), share_carried_max=float(sh_car.max()),
                    am_list_names_per_session=float(amsz.mean()),
                    p_y_am_members=float(p_am.mean()), p_y_others=float(p_oth.mean()), base=float(base.mean()),
                    recall50_carried={k: float(rc[k][50].mean()) for k in rc},
                    recall50_fresh={k: float(rf[k][50].mean()) for k in rf},
                    share_on_kh04_0950_list_pct=float(sh_k4.mean()), kh04_list_names_per_session=float(g.k4_y.sum().mean()),
                    p_y_kh04_members=float(p_k4.mean()), p_y_non_kh04=float(p_nk4.mean()))
    add(stats(p_am - p_oth, int(sc.am_y.sum()), "DA6a P(y | on the morning list) - P(y | not on it)"), "DA6a",
        lhs=float(p_am.mean()), rhs=float(p_oth.mean()))
    add(stats(rc["R1200"][50] - rc["R950"][50], nsc, "DA6a recall@50 over CARRIED movers, R1200 - R950"), "DA6a",
        movers=int(sc.carried.sum()), lhs=float(rc["R1200"][50].mean()), rhs=float(rc["R950"][50].mean()))
    add(stats(p_k4 - p_nk4, int(sc.k4_y.sum()), "DA6b P(y | on KH-04's 09:50-anchored list today) - P(y | not)"), "DA6b",
        lhs=float(p_k4.mean()), rhs=float(p_nk4.mean()))
    # how many top-50 names are AM-list members (composition of the ranked list; part of DA6a)
    for k in ["R1200", "R950", "BMOV"]:
        t = pd.DataFrame({"session": sc.session.values, "symbol": sc.symbol.values, "s": S[k], "am": sc.am_y.values})
        t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True]); t["r"] = t.groupby("session").cumcount()
        R["DA6"].setdefault("top50_names_on_am_list", {})[k] = float(t[t.r < 50].groupby("session").am.sum().mean())
    # ---------------- DA7 the afternoon list inside the whole day ----------------
    al = pd.read_parquet(os.path.join(a.data, "aftlist_dev.parquet")); dl = pd.read_parquet(os.path.join(a.data, "daylist_dev.parquet"))
    ss = set(sc.session.unique())
    al = al[al.top25.astype(bool) & al.session.isin(ss)]; dl = dl[dl.top25.astype(bool) & dl.session.isin(ss)]
    on_day = 100 * ((al.wd_rank >= 1) & (al.wd_rank <= 25)).groupby(al.session).mean()
    early = 100 * (al.m_dec < 270).groupby(al.session).mean()
    at12 = 100 * (al.m_dec == 150).groupby(al.session).mean()
    day_pm = 100 * (dl.m_dec >= 150).groupby(dl.session).mean()
    R["DA7"] = dict(aft_on_day_top25_same_side_pct=float(on_day.mean()), aft_on_day_min=float(on_day.min()), aft_on_day_max=float(on_day.max()),
                    aft_median_move_atr=float(al.groupby("session").move_atr.median().mean()),
                    day_median_move_atr=float(dl.groupby("session").move_atr.median().mean()),
                    aft_median_move_pct=float(100 * al.groupby("session").move_pct.median().mean()),
                    day_median_move_pct=float(100 * dl.groupby("session").move_pct.median().mean()),
                    aft_decided_1200_1355_pct=float(early.mean()), aft_decided_1400_plus_pct=float(100 - early.mean()),
                    aft_decided_at_1200_exactly_pct=float(at12.mean()),
                    day_list_decided_at_or_after_1200_pct=float(day_pm.mean()), sessions=int(al.session.nunique()),
                    list_rows=int(len(al)))
    configs.append("DA7")
    # ---------------- DA8 FOMC ----------------
    fm = sc.drop_duplicates("session").set_index("session").fomc
    a1 = d("R1200", "R950")
    R["DA8_fomc_sessions"] = sorted(fm[fm].index.tolist())
    add(stats(a1[fm.reindex(a1.index).values], int(sc.fomc.sum()), "DA8 A1 on FOMC sessions (6: too few for any verdict)"), "DA8",
        lhs=float(rec["R1200"][50][fm.reindex(a1.index).values].mean()), rhs=float(rec["R950"][50][fm.reindex(a1.index).values].mean()))
    add(stats(a1[~fm.reindex(a1.index).values], int((~sc.fomc).sum()), "DA8 A1 on all other sessions"), "DA8",
        lhs=float(rec["R1200"][50][~fm.reindex(a1.index).values].mean()), rhs=float(rec["R950"][50][~fm.reindex(a1.index).values].mean()))

    # ---------------- subset variants: rows removed, rankers refitted, movers = the list names that remain ----------------
    def variant(sub, ycol, c12, c9, label, cfg, bmov=False, model="lr", fit_mask=None, **kw):
        s_, x12, _ = lr_scores(sub, c12, ycol, fit_mask, model); _, x9, _ = lr_scores(sub, c9, ycol, fit_mask, model)
        ra, rb = recall_at(s_, x12, ycol), recall_at(s_, x9, ycol)
        add(stats(ra[50] - rb[50], len(s_), label), cfg, movers=int(s_[ycol].sum()), lhs=float(ra[50].mean()),
            rhs=float(rb[50].mean()), **kw)
        if bmov:
            rm = recall_at(s_, s_.rng_am.values.astype(float), ycol)
            add(stats(ra[50] - rm[50], len(s_), label.replace("A1", "A2")), cfg, movers=int(s_[ycol].sum()),
                lhs=float(ra[50].mean()), rhs=float(rm[50].mean()))
        return ra, rb

    P12, P9 = pr(F9 + F12), pr(F9)
    R["DA9_lev_rows_score"] = int(sc.lev.sum()); R["DA9_lev_movers_score"] = int((sc.lev & sc.y).sum())
    R["DA9_note"] = ("rows of flagged leveraged / inverse funds removed (flag from a Dec-2026 snapshot; unknown names kept); "
                     "movers = the afternoon-list names that remain; percentiles unchanged; both rankers refitted")
    variant(df[~df.lev], "y", P12, P9, "DA9 A1 without leveraged / inverse funds", "DA9", bmov=True)
    nshock = ~df.shock
    R["DA10_shock_fit_sessions_removed"] = int(fit[fit.shock].session.nunique())
    variant(df, "y", P12, P9, "DA10 A1, rankers refitted without 2025-04-07..04-11", "DA10", fit_mask=nshock)
    R["DA12_hist_gap_rows_score"] = int(sc.hist_gap.sum())
    variant(df[~df.hist_gap], "y", P12, P9, "DA12 A1 without hist_gap rows", "DA12")
    # ---------------- DA13 up / down movers apart (same top 50) ----------------
    for lab, col in [("up", "y_up"), ("down", "y_dn")]:
        ra, rb = recall_at(sc, S["R1200"], col), recall_at(sc, S["R950"], col)
        add(stats(ra[50] - rb[50], nsc, f"DA13 recall@50 of {lab}-movers, R1200 - R950"), "DA13", movers=int(sc[col].sum()),
            lhs=float(ra[50].mean()), rhs=float(rb[50].mean()))
    # ---------------- DA14 net-move label ----------------
    variant(df, "y_net", P12, P9, "DA14 A1 on y_net (11:59 close to 15:54 close, both refitted)", "DA14")
    # ---------------- DA17 survivorship (in_last20_packs uses LATER data: description only) ----------------
    ab = ~sc.in_last20_packs
    pa = 100 * sc[ab].groupby("session").y.mean(); ps = 100 * sc[~ab].groupby("session").y.mean()
    R["DA17"] = dict(absent_rows_score=int(ab.sum()), absent_names=int(sc[ab].symbol.nunique()), absent_movers=int((ab & sc.y).sum()),
                     p_y_absent=float(pa.mean()), p_y_survivors=float(ps.reindex(pa.index).mean()),
                     sessions_with_absent_rows=int(len(pa)))
    for k in ["R1200", "R950"]:
        t = pd.DataFrame({"session": sc.session.values, "symbol": sc.symbol.values, "s": S[k], "y": sc.y.values, "ab": ab.values})
        t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True]); t["r"] = t.groupby("session").cumcount()
        R["DA17"][f"pooled_recall50_absent_movers_{k}"] = float(100 * (t[(t.r < 50) & t.ab].y.sum()) / max(1, t[t.ab].y.sum()))
        R["DA17"][f"pooled_recall50_survivor_movers_{k}"] = float(100 * (t[(t.r < 50) & ~t.ab].y.sum()) / t[~t.ab].y.sum())
    add(stats(pa - ps.reindex(pa.index), int(ab.sum()), "DA17 P(y | absent from the last 20 packs) - P(y | survivor)"), "DA17",
        lhs=float(pa.mean()), rhs=float(ps.reindex(pa.index).mean()))
    variant(df[df.in_last20_packs], "y", P12, P9, "DA17 A1 on survivors only (absent names removed)", "DA17")
    # ---------------- DA18 $95M minute-built floor ----------------
    d95 = df[df.elig95].copy()
    for fc in F9 + F12:
        gg = d95.groupby("session")[fc]
        d95[fc + "_pr95"] = (gg.rank(method="average") - 0.5) / gg.transform("size")
    R["DA18_eligible_median"] = float(d95[d95.dev_part == "score"].groupby("session").size().median())
    variant(d95, "y95", [c + "_pr95" for c in F9 + F12], [c + "_pr95" for c in F9], "DA18 A1 on the $95M minute-built floor (y95)", "DA18")
    # ---------------- DA19 one fixed tree setting, both rankers ----------------
    ta, tb = variant(df, "y", P12, P9, "DA19 A1 with BOTH rankers as the fixed tree setting", "DA19", model="tree")
    R["DA19_note"] = "robustness only, not a learner comparison: tree levels are not reported, only the difference"

    n_reg = len(configs)
    # ---------------- exploratory, post-hoc (counted; cannot pass, cannot be finalists) ----------------
    ph = []
    half = sorted(a1.index)[len(a1) // 2]
    add(stats(a1[a1.index < half], None, f"POST-HOC PH1 A1, first half of DEV-score (before {half})"), "PH1"); ph.append("PH1")
    add(stats(a1[a1.index >= half], None, f"POST-HOC PH1 A1, second half of DEV-score (from {half})"), "PH1")
    _, sp, cp = lr_scores(df, pr(F9 + ["rng_am"]), "y"); rp = recall_at(sc, sp, "y")
    add(stats(rp[50] - rec["R950"][50], nsc, "POST-HOC PH2 recall@50 F9 + rng_am only - R950 (how much of A1 is the morning range)"), "PH2",
        lhs=float(rp[50].mean()), rhs=float(rec["R950"][50].mean())); ph.append("PH2")
    add(stats(rec["R1200"][50] - rp[50], nsc, "POST-HOC PH2 recall@50 R1200 - (F9 + rng_am): what the other 11 noon facts add"), "PH2",
        lhs=float(rec["R1200"][50].mean()), rhs=float(rp[50].mean()))
    R["coefs"]["POST-HOC F9+rng_am"] = cp
    for r_ in rows:
        if r_["config"].startswith("PH"):
            r_["t_clears_dev_bar"] = False; r_["dev_condition"] = "post-hoc: cannot pass"

    R["configs_registered_scored"] = configs[:n_reg]; R["n_registered_scored"] = n_reg
    R["configs_posthoc"] = ph; R["n_posthoc"] = len(ph)
    R["not_scored_on_dev"] = ["DA11 (holdout pass only)", "DA15 (holdout pass only)", "DA16 (holdout pass only)"]

    out = pd.DataFrame(rows)
    first = ["config", "cell", "unit", "n", "sessions", "movers", "lhs", "rhs", "avg", "avg_wo_best", "avg_wo_top2",
             "best_day", "best_day_share", "day_t", "carry_t", "pos_days", "median", "worst_day", "size_floor",
             "t_clears_dev_bar", "dev_condition"]
    out = out[[c for c in first if c in out.columns] + [c for c in out.columns if c not in first]]
    out.to_csv(os.path.join(a.out, "who_cells.csv"), index=False)
    per = pd.DataFrame({f"recall50_{k}": rec[k][50] for k in rec})
    per["random50"] = rnd; per["movers"] = rec["R1200"]["movers"]
    for k in (25, 100, 200):
        per[f"recall{k}_R1200"] = rec["R1200"][k]; per[f"recall{k}_R950"] = rec["R950"][k]
    per["fresh_movers"] = rf["R1200"]["movers"]; per["recall50_fresh_R1200"] = rf["R1200"][50]; per["recall50_fresh_R950"] = rf["R950"][50]
    per["recall50_pct_R1200"] = r4["R1200"][50]; per["recall50_pct_R950"] = r4["R950"][50]
    per["share_carried"] = sh_car; per["fomc"] = fm.reindex(per.index)
    per.to_csv(os.path.join(a.out, "recall_by_session.csv"))
    cf = pd.DataFrame(R["coefs"]).T
    cf.to_csv(os.path.join(a.out, "ranker_coefs_dev_fit.csv"))
    json.dump(R, open(os.path.join(a.out, "who_results.json"), "w"), indent=1, default=float)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90); pd.set_option("display.max_rows", 200)
    print(out[["config", "cell", "sessions", "lhs", "rhs", "avg", "avg_wo_best", "avg_wo_top2", "best_day_share", "day_t",
               "carry_t", "pos_days", "t_clears_dev_bar"]].round(3).to_string(index=False))
    for k in ["DA1_levels", "DA6", "DA7", "DA17"]:
        print(k, json.dumps(R[k], indent=1, default=float))
    print("A5 sessions >= 5 fresh:", R["A5_sessions_ge5_fresh"], "| registered scored:", n_reg, configs[:n_reg], "| post-hoc:", len(ph))
    print(cf.round(3).to_string())


if __name__ == "__main__":
    main()
