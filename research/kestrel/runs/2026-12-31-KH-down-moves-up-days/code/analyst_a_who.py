# Educational only — not financial advice
"""KH-06 analyst A (lane A, WHO): rankers at 09:50 and 10:30 for the session's 25 anchored DOWN-movers.

Usage (the split name is the argument):
  PY=/home/user/kh06-scratch/venv/bin/python
  $PY analyst_a_who.py dev      # fit on DEV-fit (100 sessions), score DEV-score (175); writes ../analyst_a/dev_*
                                # and the frozen all-DEV coefficients ../analyst_a/frozen_coefs.json
  $PY analyst_a_who.py holdout  # refit on all 280 DEV sessions (must equal frozen_coefs.json), score the HOLDOUT
                                # once; writes ../analyst_a/holdout_*.  NOT run by analyst A.

`dev` opens ONLY universe06_dev.parquet and build/sessions.csv. `holdout` also opens universe06_holdout.parquet,
build/daytype_holdout.csv and (DA16) the stored catalogue's names to 2026-12-23.

Source of every number: bar study. DEV = 2-year history bars (2025-04-07..2026-05-21); HOLDOUT = 2-year history
bars to 2026-10-05 + Live session bars from 2026-10-06. Not Live trades, not a 2-year backtest. Recall only: no
simulator, no R, no costs enter this lane (lane C carries the trade form).

Cells: PREREG.md section 6 lane A (A1-A6, DA1-DA17) + the WHO MDE line first + labelled post-hoc rows (counted,
never finalists). Helpers follow ../2026-12-30-KH-afternoon-movers/code/analyst_a_who.py (fit_lr, day_t, nw_t).
"""
import csv, hashlib, json, math, os, sys, warnings
warnings.filterwarnings("ignore", category=FutureWarning)
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
DATA = os.environ.get("KH06_DATA", "/home/user/kh06-scratch")
OUT = os.path.join(RUN, "analyst_a")
FC = json.load(open(os.path.join(RUN, "build", "build_counts.json")))["feature_cols"]
RSF950, RDN950, RSF1030, RDN1030 = FC["RSF950"], FC["RDN950"], FC["RSF1030"], FC["RDN1030"]
KH04_FROZEN = os.path.join(RUN, "..", "2026-12-30-KH-repeat-movers", "frozen", "ranker_coefs.json")
DEV_T = math.sqrt(2 * math.log(139))   # 3.14
HOLD_T = 2.54
LOCK0, LOCK1 = "2024-11-01", "2025-02-28"
RAW = ["rs_spy", "rs_sec", "gap_s", "mo_s"]
FLAGS = ["common", "lev_inv", "hist_gap", "sec_mapped", "in_e1030", "class_known", "ssr_f", "ssr_f_1030"]
YS = ["y_dn950", "y_up950", "y_dn1030", "y_up1030", "y_dn950_pct"]


# ------------------------------------------------------------------------------------------------ statistics
def day_t(x):  # identical to mcf/analytics/robust.py day_t
    x = np.asarray(x, float); n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, L=5):  # carry t: Newey-West (Bartlett), 5 session lags, sessions in date order
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x)
    if n <= 2:
        return 0.0
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, min(L, n - 1) + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def stats(v, n=None):
    v = v.dropna().astype(float).sort_index()
    if len(v) < 3:
        return dict(n=n, sessions=int(len(v)), avg=float(v.mean()) if len(v) else np.nan)
    s = v.sort_values(ascending=False); tot = v.sum()
    return dict(n=None if n is None else int(n), sessions=int(len(v)), avg=float(v.mean()),
                wo_best=float(s.iloc[1:].mean()), wo_top2=float(s.iloc[2:].mean()), best_day=str(s.index[0]),
                best_share=float(s.iloc[0] / tot) if tot > 0 else np.nan, day_t=day_t(v.values),
                carry_t=nw_t(v.values), pos_days=float((v > 0).mean()), neg_days=float((v < 0).mean()),
                median=float(v.median()), worst_day=float(v.min()), sd=float(v.std(ddof=1)))


# ------------------------------------------------------------------------------------------------ rankers
def fit_lr(X, y):  # KH-04's fit_lr: plain L2, C = 1.0, no search, no re-weighting
    return LogisticRegression(C=1.0, max_iter=5000, tol=1e-8).fit(X, y)


def fit_tree(X, y):  # KH-04's one fixed tree setting (DA13 only)
    return HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200,
                                          l2_regularization=1.0, early_stopping=False, random_state=0).fit(X, y)


def X_of(df, cols):
    X = df[cols].values.astype(float)
    assert not np.isnan(X).any(), "missing ranker input"
    return X


def coefs_of(F, cols, ycol):
    m = fit_lr(X_of(F, cols), F[ycol].values.astype(int))
    return dict(intercept=float(m.intercept_[0]), coef={c: float(w) for c, w in zip(cols, m.coef_[0])},
                fit_rows=int(len(F)), fit_sessions=int(F.session.nunique()), fit_pos=int(F[ycol].sum()), target=ycol)


def score_with(S, cf):
    return cf["intercept"] + sum(S[c].values.astype(float) * w for c, w in cf["coef"].items())


def rank_in(S, score):
    """0-based rank inside the session, highest score first, ties A-Z. S is sorted by session, symbol."""
    o = np.lexsort((S._sym.values, -np.asarray(score, float), S._ses.values))
    first = np.r_[0, np.flatnonzero(np.diff(S._ses.values[o])) + 1]
    start = np.repeat(first, np.diff(np.r_[first, len(o)]))
    rk = np.empty(len(o), int); rk[o] = np.arange(len(o)) - start
    return rk


def hits(S, rk, y, k):
    y = np.asarray(y, float)
    return pd.Series(np.where(rk < k, y, 0.0)).groupby(S.session.values).sum(), pd.Series(y).groupby(S.session.values).sum()


def recall(S, rk, y, k=50):
    h, t = hits(S, rk, y, k)
    return 100.0 * h / t.where(t > 0)


def prep(u):
    u = u.sort_values(["session", "symbol"]).reset_index(drop=True)
    u["_ses"] = pd.factorize(u.session)[0]
    u["_sym"] = pd.factorize(u.symbol, sort=True)[0]
    return u


def load(name):
    p = os.path.join(DATA, f"universe06_{name}.parquet")
    cols = sorted(set(["session", "symbol", "split", "dev_part", "tier", "kind", "gidx", "n_E950", "shock",
                       "in_last20_packs"] + FLAGS + YS + RDN950 + RDN1030 + RAW))
    u = pd.read_parquet(p, columns=cols)
    assert u.session.min() >= "2025-03-01" and not ((u.session >= LOCK0) & (u.session <= LOCK1)).any()  # locked block
    assert set(u.split.unique()) == {name}
    return prep(u)


def sessions_table(holdout):
    st = pd.read_csv(os.path.join(RUN, "build", "sessions.csv"), dtype=str).set_index("session")
    st = st[["S950", "S1030", "BR950", "ORH1030", "expost_type", "gidx", "tier"]].copy()
    if holdout:  # opened ONLY by the holdout pass
        dt = pd.read_csv(os.path.join(RUN, "build", "daytype_holdout.csv"), dtype=str).set_index("session")
        st.loc[dt.index, "expost_type"] = dt.expost_type
    return st


# ------------------------------------------------------------------------------------------------ the fits
def fit_all(F):
    """Every logistic ranker of lane A, fitted on the rows F. Returned as plain coefficient dicts."""
    F10 = F[F.in_e1030]
    C = {"RDN950": coefs_of(F, RDN950, "y_dn950"), "RSF950": coefs_of(F, RSF950, "y_dn950"),
         "RDN1030": coefs_of(F10, RDN1030, "y_dn1030"), "RSF1030": coefs_of(F10, RSF1030, "y_dn1030"),
         "RDN950_pct": coefs_of(F, RDN950, "y_dn950_pct"), "RSF950_pct": coefs_of(F, RSF950, "y_dn950_pct"),
         "RUP950": coefs_of(F, RDN950, "y_up950"), "RSFUP950": coefs_of(F, RSF950, "y_up950")}
    nolev = F[~F.lev_inv]
    C["DA6_RDN_notide_nolev"] = coefs_of(nolev, [c for c in RDN950 if c != "tide_pr"], "y_dn950")
    C["DA6_RSF_nolev"] = coefs_of(nolev, RSF950, "y_dn950")
    nos = F[~((F.session >= "2025-04-07") & (F.session <= "2025-04-11"))]
    C["DA9_RDN_noshock"] = coefs_of(nos, RDN950, "y_dn950"); C["DA9_RSF_noshock"] = coefs_of(nos, RSF950, "y_dn950")
    nog = F[~F.hist_gap]
    C["DA10_RDN_nogap"] = coefs_of(nog, RDN950, "y_dn950"); C["DA10_RSF_nogap"] = coefs_of(nog, RSF950, "y_dn950")
    mp = F[F.sec_mapped]
    C["DA17_RDN_mapped"] = coefs_of(mp, RDN950, "y_dn950"); C["DA17_RSF_mapped"] = coefs_of(mp, RSF950, "y_dn950")
    return C


def coef_hash(C):
    return hashlib.sha256(json.dumps(C, sort_keys=True).encode()).hexdigest()


# ------------------------------------------------------------------------------------------------ the scorer
def score_block(F, S, C, st, block, holdout):
    rows, per = [], {}
    ses = pd.Index(sorted(S.session.unique()))
    sx = st.reindex(ses)
    nrow = len(S)
    extra = {}

    def add(cell, row, v, n=nrow, kind="descriptive", lhs=None, rhs=None, floor=None, posthoc=False, key=None, **kw):
        r = dict(block=block, cell=cell, row=row, kind="post-hoc" if posthoc else kind,
                 lhs=None if lhs is None else float(lhs), rhs=None if rhs is None else float(rhs), size_floor=floor)
        r.update(stats(v, n)); r.update(kw)
        bar = HOLD_T if holdout else DEV_T
        r["t_clears_bar"] = bool(r.get("avg", 0) > 0 and r.get("day_t", 0) >= bar and r.get("carry_t", 0) >= bar)
        rows.append(r)
        if key:
            per[key] = v
        return r

    def pair(Sx, a, b, y, k=50, within=None):
        """(per-session recall difference, lhs series, rhs series) of two score vectors on rows Sx."""
        yy = Sx[y].values.astype(float) if isinstance(y, str) else np.asarray(y, float)
        if within is not None:
            yy = yy * Sx[within].values.astype(float)
        ra, rb = recall(Sx, rank_in(Sx, a), yy, k), recall(Sx, rank_in(Sx, b), yy, k)
        return ra - rb, ra, rb

    sc = {k: score_with(S, C[k]) for k in ["RDN950", "RSF950", "RDN950_pct", "RSF950_pct", "RUP950", "RSFUP950"]}
    kz = json.load(open(KH04_FROZEN))["holdout"]["main"]["B"]
    sc["KH04F"] = score_with(S, kz)
    rk = {k: rank_in(S, v) for k, v in sc.items()}
    S10 = S[S.in_e1030].reset_index(drop=True); S10 = prep(S10)
    sc10 = {k: score_with(S10, C[k]) for k in ["RDN1030", "RSF1030"]}
    rk10 = {k: rank_in(S10, v) for k, v in sc10.items()}
    nE = S.groupby("session").size(); nE10 = S10.groupby("session").size()
    rnd, rnd10 = 100.0 * 50 / nE, 100.0 * 50 / nE10
    ydn = S.y_dn950.values.astype(float); ydn10 = S10.y_dn1030.values.astype(float)
    R = {k: recall(S, rk[k], ydn) for k in ["RDN950", "RSF950", "KH04F"]}
    R10 = {k: recall(S10, rk10[k], ydn10) for k in ["RDN1030", "RSF1030"]}
    a1 = R["RDN950"] - R["RSF950"]; a2 = R10["RDN1030"] - R10["RSF1030"]

    # ---------------- MDE line FIRST ----------------
    Xf = X_of(F, RSF950); Xs = X_of(S, RSF950); yf = F.y_dn950.values.astype(int)
    sds = []
    for seed in range(20):
        rng = np.random.default_rng(600 + seed)
        nf = np.empty(len(F)); nf[np.lexsort((rng.random(len(F)), F._ses.values))] = F.or20_pr.values
        ns = np.empty(len(S)); ns[np.lexsort((rng.random(len(S)), S._ses.values))] = S.or20_pr.values
        m = fit_lr(np.column_stack([Xf, nf]), yf)
        d = recall(S, rank_in(S, m.decision_function(np.column_stack([Xs, ns]))), ydn) - R["RSF950"]
        sds.append((float(d.std(ddof=1)), float(d[sx.S950.reindex(d.index).values == "up"].std(ddof=1)), float(d.mean())))
    up = sx.S950 == "up"; n_all, n_up = len(ses), int(up.sum())
    sd_n, sd_n_up = float(np.median([s[0] for s in sds])), float(np.median([s[1] for s in sds]))
    sd_r, sd_r_up = float(a1.std(ddof=1)), float(a1[up.values].std(ddof=1))
    mde = dict(sessions=n_all, up_state_sessions=n_up, sd_noise_median20=sd_n, sd_noise_up_median20=sd_n_up,
               noise_mean_diff_median20=float(np.median([s[2] for s in sds])),
               noise_mean_diff_range=[float(min(s[2] for s in sds)), float(max(s[2] for s in sds))],
               sd_real_A1=sd_r, sd_real_A1_up=sd_r_up,
               mde_noise_all=2.49 * sd_n / math.sqrt(n_all), mde_noise_up=2.49 * sd_n_up / math.sqrt(n_up),
               mde_real_all=2.49 * sd_r / math.sqrt(n_all), mde_real_up=2.49 * sd_r_up / math.sqrt(n_up))
    print(f"[{block}] WHO MDE line (before any cell mean; sd uses no mean):", json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in mde.items() if "mean" not in k}))
    sys.stdout.flush()
    extra["mde"] = mde

    # ---------------- gated cells ----------------
    nmov = int(ydn.sum())
    add("A1", "P0-WHO recall@50 of D25_950: RDN950 - RSF950, all sessions", a1, kind="gated", lhs=R["RDN950"].mean(),
        rhs=R["RSF950"].mean(), floor=2.0, movers=nmov, key="A1")
    add("A2", "recall@50 of D25_1030: RDN1030 - RSF1030, all sessions (E1030 rows)", a2, n=len(S10), kind="gated",
        lhs=R10["RDN1030"].mean(), rhs=R10["RSF1030"].mean(), floor=2.0, movers=int(ydn10.sum()), key="A2")
    add("A3", "A1 on S950 up-state sessions", a1[up.values], n=int(S.session.isin(ses[up.values]).sum()), kind="gated",
        lhs=R["RDN950"][up.values].mean(), rhs=R["RSF950"][up.values].mean(), floor=0.0, key="A3")
    add("A4", "recall@50 of D25_950: RDN950 - KH04F (KH-04 frozen two-sided weights)", R["RDN950"] - R["KH04F"],
        kind="gated", lhs=R["RDN950"].mean(), rhs=R["KH04F"].mean(), floor=2.0, movers=nmov, key="A4")
    d5, l5, r5 = pair(S, sc["RDN950"], sc["RSF950"], "y_dn950", within="common")
    cm = pd.Series(ydn * S.common.values).groupby(S.session.values).sum()
    add("A5", "A1 counted over D25 names that are common stocks (lists unchanged)", d5, kind="gated", lhs=l5.mean(),
        rhs=r5.mean(), floor=0.0, movers=int(cm.sum()), common_movers_per_session=float(cm.mean()),
        sessions_without_common_mover=int((cm == 0).sum()), key="A5")
    yp = S.y_dn950_pct.values.astype(float)
    rp_a, rp_b = recall(S, rk["RDN950_pct"], yp), recall(S, rk["RSF950_pct"], yp)
    add("A6", "A1 with both rankers refitted on the % label y_dn950_pct", rp_a - rp_b, kind="gated", lhs=rp_a.mean(),
        rhs=rp_b.mean(), floor=0.0, movers=int(yp.sum()), key="A6")

    # ---------------- DA1 levels ----------------
    lv = {}
    for nm, (Sx, rkx, yy, rn) in {"RDN950": (S, rk["RDN950"], ydn, rnd), "RSF950": (S, rk["RSF950"], ydn, rnd),
                                  "KH04F": (S, rk["KH04F"], ydn, rnd), "RDN1030": (S10, rk10["RDN1030"], ydn10, rnd10),
                                  "RSF1030": (S10, rk10["RSF1030"], ydn10, rnd10)}.items():
        h, t = hits(Sx, rkx, yy, 50)
        lv[nm] = dict(recall50=float((100 * h / t).mean()), precision50=float((100 * h / 50).mean()),
                      hits50_per_session=float(h.mean()), recall25=float(recall(Sx, rkx, yy, 25).mean()),
                      recall100=float(recall(Sx, rkx, yy, 100).mean()), random_recall50=float(rn.mean()),
                      base_rate_pct=float((100 * t / Sx.groupby("session").size()).mean()),
                      lift_vs_random=float((100 * h / t).mean() / rn.mean()))
        add("DA1", f"level: recall@50 of {nm} minus random (50 / eligible)", 100 * h / t - rn, n=len(Sx),
            lhs=(100 * h / t).mean(), rhs=rn.mean(), precision50=lv[nm]["precision50"])
    lv["eligible_median_950"] = float(nE.median()); lv["eligible_median_1030"] = float(nE10.median())
    extra["DA1_levels"] = lv
    # ---------------- DA2 ----------------
    for k in (25, 100):
        ra, rb = recall(S, rk["RDN950"], ydn, k), recall(S, rk["RSF950"], ydn, k)
        add("DA2", f"A1 at recall@{k}", ra - rb, lhs=ra.mean(), rhs=rb.mean())
    # ---------------- DA3 / DA4 / DA5 splits ----------------
    def split_rows(cell, label, d, la, lb, col, vals, Sx):
        for v in vals:
            m = (sx[col].reindex(d.index) == v).values
            add(cell, f"{label} | {col} = {v}", d[m], n=int(Sx.session.isin(d.index[m]).sum()), lhs=la[m].mean(), rhs=lb[m].mean())
    split_rows("DA3", "A1 by decision-time state", a1, R["RDN950"], R["RSF950"], "S950", ["up", "flat", "down"], S)
    split_rows("DA3", "A2 by decision-time state", a2, R10["RDN1030"], R10["RSF1030"], "S1030", ["up", "flat", "down"], S10)
    split_rows("DA4", "A1 by EX-POST day type (description)", a1, R["RDN950"], R["RSF950"], "expost_type", ["up", "flat", "down"], S)
    split_rows("DA4", "A2 by EX-POST day type (description)", a2, R10["RDN1030"], R10["RSF1030"], "expost_type", ["up", "flat", "down"], S10)
    split_rows("DA5", "A1 by breadth state", a1, R["RDN950"], R["RSF950"], "BR950", ["True", "False"], S)
    split_rows("DA5", "A2 by SPY above its opening-range high", a2, R10["RDN1030"], R10["RSF1030"], "ORH1030", ["True", "False"], S10)
    # ---------------- DA6 no tide, no leveraged / inverse ----------------
    Sn = prep(S[~S.lev_inv].reset_index(drop=True))
    d, la, lb = pair(Sn, score_with(Sn, C["DA6_RDN_notide_nolev"]), score_with(Sn, C["DA6_RSF_nolev"]), "y_dn950")
    add("DA6", "A1 without `tide` and without leveraged / inverse rows (fit and score)", d, n=len(Sn), lhs=la.mean(),
        rhs=lb.mean(), movers=int(Sn.y_dn950.sum()), key="DA6")
    # ---------------- DA7 single facts, ranked directly, weakest first ----------------
    for f in RAW:
        v = S[f].values.astype(float)
        lo = recall(S, rank_in(S, np.where(np.isnan(v), -np.inf, -v)), ydn)   # weakest (lowest) first; missing last
        add("DA7", f"single fact `{f}`, 50 weakest names: recall@50 minus random", lo - rnd, lhs=lo.mean(), rhs=rnd.mean(),
            minus_RSF950=float((lo - R["RSF950"]).mean()))
        hi = recall(S, rank_in(S, np.where(np.isnan(v), -np.inf, v)), ydn)
        add("DA7x", f"POST-HOC other end of `{f}`, 50 strongest names: recall@50 minus random", hi - rnd, lhs=hi.mean(),
            rhs=rnd.mean(), posthoc=True, minus_RSF950=float((hi - R["RSF950"]).mean()))
    # ---------------- DA8 tier (holdout pass only) ----------------
    if holdout:
        for cell, d, la, lb in (("A1", a1, R["RDN950"], R["RSF950"]), ("A2", a2, R10["RDN1030"], R10["RSF1030"]), ("A5", d5, l5, r5)):
            for t in ("2y", "live"):
                m = (sx.tier.reindex(d.index) == t).values
                add("DA8", f"{cell} on {'2-year history bars' if t == '2y' else 'Live session bars'}", d[m], n=None,
                    lhs=la[m].mean(), rhs=lb[m].mean())
    # ---------------- DA9 / DA10 / DA17 refits ----------------
    d, la, lb = pair(S, score_with(S, C["DA9_RDN_noshock"]), score_with(S, C["DA9_RSF_noshock"]), "y_dn950")
    add("DA9", "A1 refitted without 2025-04-07..04-11", d, lhs=la.mean(), rhs=lb.mean())
    Sg = prep(S[~S.hist_gap].reset_index(drop=True))
    d, la, lb = pair(Sg, score_with(Sg, C["DA10_RDN_nogap"]), score_with(Sg, C["DA10_RSF_nogap"]), "y_dn950")
    add("DA10", "A1 without `hist_gap` rows (fit and score)", d, n=len(Sg), lhs=la.mean(), rhs=lb.mean())
    Sm = prep(S[S.sec_mapped].reset_index(drop=True))
    d, la, lb = pair(Sm, score_with(Sm, C["DA17_RDN_mapped"]), score_with(Sm, C["DA17_RSF_mapped"]), "y_dn950")
    add("DA17", "A1 on sector-mapped names only (fit and score)", d, n=len(Sm), lhs=la.mean(), rhs=lb.mean(),
        movers=int(Sm.y_dn950.sum()))
    # ---------------- DA11 = NC1 mirror ----------------
    yup = S.y_up950.values.astype(float)
    ua, ub = recall(S, rk["RDN950"], yup), recall(S, rk["RSF950"], yup)
    r = add("DA11", "NC1: recall@50 of the UP list U25_950, RDN950 - RSF950 as fitted on the DOWN target (no refit)",
            ua - ub, lhs=ua.mean(), rhs=ub.mean(), key="NC1")
    r["nc1_over_A1"] = float(r["avg"] / a1.mean()) if a1.mean() else np.nan
    r["W7_less_than_half_of_A1"] = bool(r["avg"] < 0.5 * a1.mean())
    va, vb = recall(S, rk["RUP950"], yup), recall(S, rk["RSFUP950"], yup)
    add("DA11", "NC1 (beside, description): up ranker F9+S12 refitted on y_up950 minus F9 refitted on y_up950, UP list",
        va - vb, lhs=va.mean(), rhs=vb.mean(), key="NC1_up_refit")
    # ---------------- DA12 = NC2 next-session carry ----------------
    g = S.gidx.groupby(S.session).first(); nxt = {s: g.index[g.values == v + 1] for s, v in g.items()}
    nxt = {s: v[0] for s, v in nxt.items() if len(v)}
    dnset = set(zip(S.session[S.y_dn950], S.symbol[S.y_dn950]))
    def carry(rkx):
        t = S.loc[rkx < 50, ["session", "symbol"]]
        t = t[t.session.isin(nxt)]
        hit = [(nxt[s], y) in dnset for s, y in zip(t.session, t.symbol)]
        return 100.0 * pd.Series(hit, dtype=float).groupby(t.session.values).sum() / 25.0
    ca, cb = carry(rk["RDN950"]), carry(rk["RSF950"])
    add("DA12", "NC2: today's top 50 scored on the NEXT session's D25_950, RDN950 - RSF950", ca - cb, lhs=ca.mean(),
        rhs=cb.mean(), same_day_A1=float(a1.mean()))
    # ---------------- DA13 one fixed tree setting ----------------
    ta = fit_tree(X_of(F, RDN950), F.y_dn950.values.astype(int)).decision_function(X_of(S, RDN950))
    tb = fit_tree(X_of(F, RSF950), F.y_dn950.values.astype(int)).decision_function(X_of(S, RSF950))
    d, la, lb = pair(S, ta, tb, "y_dn950")
    add("DA13", "A1 with BOTH rankers as the one fixed tree setting (300 trees, 0.05, 15 leaves, min leaf 200)", d,
        lhs=la.mean(), rhs=lb.mean(), tree_RDN_minus_lr_RDN=float((la - R["RDN950"]).mean()),
        tree_RSF_minus_lr_RSF=float((lb - R["RSF950"]).mean()))
    # ---------------- DA14 survivorship (DEV only) ----------------
    if not holdout:
        ab = (~S.in_last20_packs.values).astype(float); sv = 1.0 - ab
        o = {}
        for nm, w in (("absent_from_last_20_packs", ab), ("survivors", sv)):
            ha, tt = hits(S, rk["RDN950"], ydn * w, 50); hb, _ = hits(S, rk["RSF950"], ydn * w, 50)
            o[nm] = dict(rows=int(w.sum()), movers=int(tt.sum()), p_y_dn950_pct=float(100 * tt.sum() / w.sum()),
                         pooled_recall50_RDN=float(100 * ha.sum() / tt.sum()), pooled_recall50_RSF=float(100 * hb.sum() / tt.sum()),
                         sessions_with_a_mover=int((tt > 0).sum()))
            d = (100 * ha / tt.where(tt > 0)) - (100 * hb / tt.where(tt > 0))
            add("DA14", f"A1 counted over D25 names that are {nm} (sessions with at least one such mover)", d,
                n=int(w.sum()), lhs=o[nm]["pooled_recall50_RDN"], rhs=o[nm]["pooled_recall50_RSF"],
                movers=o[nm]["movers"], p_y_dn950_pct=o[nm]["p_y_dn950_pct"])
        extra["DA14"] = o
    # ---------------- DA15 composition by ex-post day type ----------------
    comp = []
    fund = (S.class_known & ~S.common & ~S.lev_inv).values; unk = (~S.class_known).values
    for grp, m in (("D25_950", S.y_dn950.values), ("top 50 of RDN950", rk["RDN950"] < 50), ("top 50 of RSF950", rk["RSF950"] < 50),
                   ("all eligible", np.ones(len(S), bool))):
        t = pd.DataFrame({"session": S.session.values[m], "common": S.common.values[m], "plain_fund": fund[m],
                          "lev_inv": S.lev_inv.values[m], "class_unknown": unk[m]}).groupby("session").mean() * 100
        t["expost_type"] = sx.expost_type.reindex(t.index).values; t["S950"] = sx.S950.reindex(t.index).values
        for by in ("expost_type", "S950"):
            for v, gg in list(t.groupby(by)) + [("all", t)]:
                comp.append(dict(block=block, group=grp, split=by, value=v, sessions=int(len(gg)),
                                 common_pct=float(gg.common.mean()), plain_fund_pct=float(gg.plain_fund.mean()),
                                 lev_inv_pct=float(gg.lev_inv.mean()), class_unknown_pct=float(gg.class_unknown.mean())))
    extra["DA15"] = comp
    # ---------------- DA16 stored catalogue (holdout pass only; names and clock only) ----------------
    if holdout:
        mv = []
        with open(os.path.join(ROOT, "research", "bdi", "moves", "moves.csv"), newline="") as f:
            rd = csv.reader(f); hd = next(rd); ix = {k: hd.index(k) for k in ("date", "side", "symbol", "decision", "set")}
            for ln in rd:
                if ln[ix["date"]] > "2026-12-23":
                    continue
                mv.append({k: ln[i] for k, i in ix.items()})
        mv = pd.DataFrame(mv)
        mv = mv[(mv.side != "long") & mv["set"].isin(["all", "lite-1m"]) & (mv.decision >= "09:50") & mv.date.isin(set(ses))]
        key = pd.DataFrame({"session": S.session.values, "symbol": S.symbol.values, "a": rk["RDN950"], "b": rk["RSF950"]}).set_index(["session", "symbol"])
        j = mv.join(key, on=["date", "symbol"])
        j["ha"] = 100.0 * (j.a < 50); j["hb"] = 100.0 * (j.b < 50)   # a stored name outside E950 is a miss
        gg = j.groupby("date")[["ha", "hb"]].mean()
        add("DA16", "stored Live Move Hunt catalogue down rows decided >= 09:50 found in the top 50: RDN950 - RSF950",
            gg.ha - gg.hb, n=len(j), lhs=gg.ha.mean(), rhs=gg.hb.mean())
    # ---------------- post-hoc beside-rows (counted, never finalists) ----------------
    d, la, lb = pair(S, sc["RDN950"], sc["RSF950"], ydn * (1 - S.lev_inv.values.astype(float)))
    add("PH1", "POST-HOC A1 counted over D25 names that are NOT leveraged / inverse (lists unchanged)", d, lhs=la.mean(),
        rhs=lb.mean(), posthoc=True)
    add("PH2", "POST-HOC A4-style on S950 up-state sessions: RDN950 - KH04F", (R["RDN950"] - R["KH04F"])[up.values],
        lhs=R["RDN950"][up.values].mean(), rhs=R["KH04F"][up.values].mean(), posthoc=True)
    add("PH3", "POST-HOC baseline check: RSF950 (refitted on the down target) - KH04F", R["RSF950"] - R["KH04F"],
        lhs=R["RSF950"].mean(), rhs=R["KH04F"].mean(), posthoc=True)
    extra["per_session"] = pd.DataFrame({"A1": a1, "A2": a2.reindex(a1.index), "A4": R["RDN950"] - R["KH04F"], "A5": d5, "A6": rp_a - rp_b,
                                         "NC1": ua - ub, "RDN950": R["RDN950"], "RSF950": R["RSF950"], "KH04F": R["KH04F"],
                                         "RDN1030": R10["RDN1030"].reindex(a1.index), "RSF1030": R10["RSF1030"].reindex(a1.index),
                                         "random": rnd, "S950": sx.S950.values, "S1030": sx.S1030.values,
                                         "expost_type": sx.expost_type.values, "tier": sx.tier.values})
    return pd.DataFrame(rows), extra


def jd(o):
    return json.dumps(o, indent=1, default=lambda x: None if (isinstance(x, float) and np.isnan(x)) else (x.item() if hasattr(x, "item") else str(x)))


def show(t):
    c = [x for x in ["cell", "kind", "row", "n", "sessions", "lhs", "rhs", "avg", "wo_best", "wo_top2", "best_share", "day_t", "carry_t", "pos_days"] if x in t.columns]
    with pd.option_context("display.width", 260, "display.max_colwidth", 95, "display.max_rows", 200, "display.float_format", "{:.2f}".format):
        print(t[c].to_string(index=False))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    assert mode in ("dev", "holdout"), "usage: analyst_a_who.py dev|holdout"
    os.makedirs(OUT, exist_ok=True)
    dev = load("dev")
    assert dev.session.max() <= "2026-05-21" and dev.session.min() >= "2025-04-07" and set(dev.tier.unique()) == {"2y"}
    fz = os.path.join(OUT, "frozen_coefs.json")
    if mode == "dev":
        F, S = dev[dev.dev_part == "fit"], dev[dev.dev_part == "score"]
        assert F.session.nunique() == 100 and S.session.nunique() == 175 and F.session.max() < "2025-09-02" and S.session.min() >= "2025-09-09"
        F, S = prep(F.reset_index(drop=True)), prep(S.reset_index(drop=True))
        C = fit_all(F)
        rows, ex = score_block(F, S, C, sessions_table(False), "DEV-score (2-year history bars)", False)
        show(rows)
        rows.to_csv(os.path.join(OUT, "dev_rows.csv"), index=False, float_format="%.6g")
        ex.pop("per_session").to_csv(os.path.join(OUT, "dev_per_session.csv"), float_format="%.6g", index_label="session")
        pd.DataFrame(ex.pop("DA15")).to_csv(os.path.join(OUT, "dev_da15_composition.csv"), index=False, float_format="%.6g")
        open(os.path.join(OUT, "dev_fit_coefs.json"), "w").write(jd({"note": "Educational only — not financial advice. Fitted on DEV-fit (100 sessions, 2-year history bars); used to score DEV-score only.", "coefs": C}))
        cfgs = sorted(set(rows.cell))
        ex.update(note="Educational only — not financial advice", source="bar study, 2-year history bars, DEV-score 2025-09-09..2026-05-21",
                  dev_t_bar=DEV_T, fit_rows=len(F), score_rows=len(S), cells=cfgs,
                  registered_rows_run=int((rows.kind != "post-hoc").sum()), posthoc_rows_run=int((rows.kind == "post-hoc").sum()))
        open(os.path.join(OUT, "dev_results.json"), "w").write(jd(ex))
        # frozen artefact: every ranker refitted on ALL 280 DEV sessions (no outcome of any other block is read)
        CA = fit_all(dev)
        assert dev.session.nunique() == 280
        open(fz, "w").write(jd({"note": "Educational only — not financial advice. Logistic regression L2 C=1.0 on per-session percentile "
                                        "features, fitted on all 280 DEV sessions (2-year history bars, 2025-04-07..2026-05-21). "
                                        "For ONE holdout pass.", "sha256_of_coefs": coef_hash(CA), "coefs": CA}))
        print("frozen coefs sha256", coef_hash(CA))
    else:
        fr = json.load(open(fz))
        C = fit_all(dev)
        mx = max(abs(C[k]["coef"][c] - fr["coefs"][k]["coef"][c]) for k in C for c in C[k]["coef"])
        assert mx < 1e-6 and set(C) == set(fr["coefs"]), f"refit differs from frozen coefficients ({mx})"
        C = fr["coefs"]
        H = load("holdout")
        assert H.session.min() >= "2026-06-01" and H.session.max() <= "2026-12-23" and H.session.nunique() == 141
        rows, ex = score_block(dev, H, C, sessions_table(True), "HOLDOUT (2-year history bars to 2026-10-05 + Live session bars)", True)
        show(rows)
        rows.to_csv(os.path.join(OUT, "holdout_rows.csv"), index=False, float_format="%.6g")
        ex.pop("per_session").to_csv(os.path.join(OUT, "holdout_per_session.csv"), float_format="%.6g", index_label="session")
        pd.DataFrame(ex.pop("DA15")).to_csv(os.path.join(OUT, "holdout_da15_composition.csv"), index=False, float_format="%.6g")
        ex.update(note="Educational only — not financial advice", hold_t_bar=HOLD_T, frozen_sha256=fr["sha256_of_coefs"])
        open(os.path.join(OUT, "holdout_results.json"), "w").write(jd(ex))


if __name__ == "__main__":
    main()
