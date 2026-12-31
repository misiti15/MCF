"""KM-03 analyst C - DIAGNOSTICS (descriptive, post-hoc, decide nothing).

    python research/kestrel/runs/2026-12-31-KM-within-setup/analyst_c.py <ds_v3.parquet> <v3_oos_scores.parquet> <out.json> [<cache/m5.parquet>] [--dry]

Source: Live lots (paper fills), R after LR8 costs (trades.meta basis), sessions 2026-10-06..2026-12-24 only
(fence at load). Every number this script prints is POST-HOC: nothing here was registered in PREREG.md and nothing
here changes analyst A's verdict. NO model is fitted here: the script only reads the registered walk-forward scores
(s_w1, s_w2, s_geo, s_state) and the dataset columns. The metrics are PREREG section 7 (P-RHO, P-GAP) and addendum A1
(order-neutral rho-o, G-o), re-implemented and checked against analyst A's headline.

A within-setup score is never a live per-setup filter (rule 26 STOP2). No per-setup row below is a verdict on a setup
or a list to filter from. Report only. Educational only - not financial advice.

--dry: plumbing test only - r is permuted over the whole window and the scores are random numbers.
"""
from __future__ import annotations

import hashlib
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, ".")
sys.path.insert(0, "research/kestrel/model")
import v3_build_dataset as v3  # noqa: E402

LAST = "2026-12-24"
ARENA = "2026-12-02"
MIN_CELL = 5
FEATS = list(v3.GEOD) + list(v3.STATE)            # the 24 W1 inputs
assert len(FEATS) == 24 and not set(FEATS) & set(v3.FORM_COLS) and not set(FEATS) & set(v3.FILL_BUILT)
SCORES = ["s_w1", "s_w2", "s_geo", "s_state"]
TOD = [(20, 30), (31, 60), (61, 120), (121, 240), (241, 400)]
COUNT = {}                                        # post-hoc cells looked at, by section


def count(section, n=1):
    COUNT[section] = COUNT.get(section, 0) + n


def tstat(x):
    x = np.asarray([v for v in x if np.isfinite(v)], float)
    if len(x) < 3 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def series_sum(s):
    """per-session series -> mean, day t, w/o best session, w/o top 2 sessions, best-session share, share > 0."""
    s = pd.Series(s, dtype=float).dropna()
    n = len(s)
    if n == 0:
        return {"sessions": 0, "mean": float("nan"), "t": float("nan")}
    o = s.sort_values(ascending=False)
    tot = float(s.sum())
    return {"sessions": int(n), "mean": float(s.mean()), "t": tstat(s),
            "wo_best": float(o.iloc[1:].mean()) if n > 1 else float("nan"),
            "wo_top2": float(o.iloc[2:].mean()) if n > 2 else float("nan"),
            "best_share": float(o.iloc[0] / tot) if tot > 0 else float("nan"),
            "pos_share": float((s > 0).mean())}


def group_robust(Q, y="r"):
    """lots, sessions, avg, w/o best day (largest day sum), best-day share, w/o top 2 days, day t (per-session mean)."""
    D = Q.groupby("date")[y].agg(["sum", "size", "mean"]).sort_values("sum", ascending=False)
    tot, n = float(D["sum"].sum()), int(D["size"].sum())
    wo = lambda X: float(X["sum"].sum() / X["size"].sum()) if len(X) and X["size"].sum() else float("nan")  # noqa: E731
    return {"lots": n, "sessions": int(len(D)), "avg": tot / n if n else float("nan"), "avg_wo_best_day": wo(D.iloc[1:]),
            "avg_wo_top2_days": wo(D.iloc[2:]), "best_day_share": float(D["sum"].iloc[0] / tot) if tot > 0 else float("nan"),
            "day_t": tstat(D["mean"])}


# ---------------------------------------------------------------------------------------------- cell metrics
def cell_stats(Q, col, cell=("strategy", "date"), min_cell=MIN_CELL, y="r"):
    """One row per eligible cell: n, rho (Spearman score vs r), rho_o (partial on entry order), k, gap (top k minus
    rest), gap_o (top k by the order-residual of the score rank). Lots with a missing score are left out first."""
    cell = list(cell)
    cols = list(dict.fromkeys(cell + ["date", "strategy", "family", col, y, "entry_time", "tie"]))
    Q = Q[np.isfinite(Q[col].astype(float))][cols].copy()
    Q["_s"] = Q[col].astype(float)
    g = Q.groupby(cell, sort=False)
    Q["_n"] = g[y].transform("size")
    Q = Q[Q["_n"] >= min_cell]
    g = Q.groupby(cell, sort=False)
    Q = Q[g[y].transform("nunique") > 1].copy()
    if not len(Q):
        return pd.DataFrame(columns=["date", "strategy", "family", "n", "rho", "rho_o", "k", "gap", "gap_o"])
    g = Q.groupby(cell, sort=False)
    for a, b in [("_s", "rs"), (y, "rr"), ("entry_time", "ro")]:
        Q[b] = g[a].rank(method="average")
        Q[b] -= (Q["_n"] + 1) / 2.0
    g = Q.groupby(cell, sort=False)
    Q["ss"], Q["yy"], Q["oo"] = Q.rs ** 2, Q.rr ** 2, Q.ro ** 2
    Q["sy"], Q["so"], Q["yo"] = Q.rs * Q.rr, Q.rs * Q.ro, Q.rr * Q.ro
    S = g[["ss", "yy", "oo", "sy", "so", "yo"]].transform("sum")
    bo_s = np.where(S.oo > 1e-12, S.so / S.oo.where(S.oo > 1e-12, 1), 0.0)
    bo_y = np.where(S.oo > 1e-12, S.yo / S.oo.where(S.oo > 1e-12, 1), 0.0)
    Q["es"] = Q.rs - bo_s * Q.ro
    Q["ey"] = Q.rr - bo_y * Q.ro
    Q["ese"], Q["eye"], Q["esy"] = Q.es ** 2, Q.ey ** 2, Q.es * Q.ey
    Q["k"] = np.floor(Q["_n"] / 4 + 0.5).clip(lower=1)
    # top k by score (ties: fixed random key), and by the order-residual of the score rank
    Q = Q.sort_values(cell + ["_s", "tie"], ascending=[True] * len(cell) + [False, True])
    Q["top"] = (Q.groupby(cell, sort=False).cumcount() < Q.k).astype(float)
    Q["es_r"] = Q.es.round(9)
    Q = Q.sort_values(cell + ["es_r", "tie"], ascending=[True] * len(cell) + [False, True])
    Q["top_o"] = (Q.groupby(cell, sort=False).cumcount() < Q.k).astype(float)
    Q["yt"], Q["yto"] = Q[y] * Q.top, Q[y] * Q.top_o
    g = Q.groupby(cell, sort=False)
    C = g.agg(date=("date", "first"), strategy=("strategy", "first"), family=("family", "first"), n=(y, "size"),
              ss=("ss", "sum"), yy=("yy", "sum"), sy=("sy", "sum"), ese=("ese", "sum"), eye=("eye", "sum"),
              esy=("esy", "sum"), k=("k", "first"), ysum=(y, "sum"), yt=("yt", "sum"), yto=("yto", "sum")).reset_index(drop=True)
    C["rho"] = np.where((C.ss > 1e-9) & (C.yy > 1e-9), C.sy / np.sqrt((C.ss * C.yy).clip(lower=1e-18)), 0.0)
    C["rho_o"] = np.where((C.ese > 1e-9) & (C.eye > 1e-9), C.esy / np.sqrt((C.ese * C.eye).clip(lower=1e-18)), 0.0)
    rest = (C.n - C.k).clip(lower=1)
    C["gap"] = C.yt / C.k - (C.ysum - C.yt) / rest
    C["gap_o"] = C.yto / C.k - (C.ysum - C.yto) / rest
    return C[["date", "strategy", "family", "n", "rho", "rho_o", "k", "gap", "gap_o"]]


def session_values(C):
    """lot-weighted rho / rho_o and k-weighted gap / gap_o per session."""
    if not len(C):
        return pd.DataFrame(columns=["rho", "rho_o", "gap", "gap_o", "cells", "lots"])
    C = C.assign(nr=C.n * C.rho, nro=C.n * C.rho_o, kg=C.k * C.gap, kgo=C.k * C.gap_o)
    D = C.groupby("date").agg(n=("n", "sum"), k=("k", "sum"), nr=("nr", "sum"), nro=("nro", "sum"), kg=("kg", "sum"),
                              kgo=("kgo", "sum"), cells=("n", "size"))
    return pd.DataFrame({"rho": D.nr / D.n, "rho_o": D.nro / D.n, "gap": D.kg / D.k, "gap_o": D.kgo / D.k,
                         "cells": D.cells, "lots": D.n})


def summ(C, registered_guard=False):
    D = session_values(C)
    if registered_guard:                                   # PREREG session eligibility (>= 3 cells, >= 30 lots)
        D = D[(D.cells >= 3) & (D.lots >= 30)]
    out = {"cells": int(D.cells.sum()) if len(D) else 0, "lots": int(D.lots.sum()) if len(D) else 0,
           "sessions": int(len(D))}
    for m in ["rho", "rho_o", "gap", "gap_o"]:
        out[m] = series_sum(D[m]) if len(D) else {"sessions": 0, "mean": float("nan"), "t": float("nan")}
    return out


def md5key(s):
    return hashlib.md5(str(s).encode()).hexdigest()


def sign_test(pos, neg):
    n = pos + neg
    return float(stats.binomtest(pos, n, 0.5).pvalue) if n else float("nan")


def holm(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    run = 0.0
    for i, j in enumerate(o):
        run = max(run, (m - i) * p[j])
        adj[j] = min(1.0, run)
    return adj


def bh(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    run = 1.0
    for i in range(m - 1, -1, -1):
        j = o[i]
        run = min(run, p[j] * m / (i + 1))
        adj[j] = run
    return adj



def partial_cells(P, col, covs, y="r", base=None):
    """Per eligible cell: partial rank correlation of `col` with `y` given the ranks of `covs` (entry order is added
    by the caller as a covariate). Lots with a missing value in any used column are left out of that cell.
    Returns the per-session lot-weighted mean series (same weighting as P-RHO)."""
    use = [col, y] + list(covs)
    rows = []
    for (st, d), X in P.groupby(["strategy", "date"], sort=False):
        if base is not None and (st, d) not in base:
            continue
        X = X[np.isfinite(X[use].astype(float)).all(axis=1)]
        n = len(X)
        if n < MIN_CELL or X[y].nunique() < 2:
            continue
        Rk = X[use].astype(float).rank().to_numpy()
        A = np.column_stack([np.ones(n)] + [Rk[:, 2 + j] for j in range(len(covs))])
        res = Rk[:, :2] - A @ np.linalg.lstsq(A, Rk[:, :2], rcond=None)[0]
        v = (res ** 2).sum(axis=0)
        rho = float((res[:, 0] * res[:, 1]).sum() / np.sqrt(v[0] * v[1])) if v[0] > 1e-9 and v[1] > 1e-9 else 0.0
        rows.append((d, n, rho))
    C = pd.DataFrame(rows, columns=["date", "n", "rho"])
    C["nr"] = C.n * C.rho
    D = C.groupby("date").agg(n=("n", "sum"), nr=("nr", "sum"))
    out = series_sum(D.nr / D.n)
    out["cells"], out["lots"] = int(len(C)), int(C.n.sum())
    return out


def cluster_slope(x, y, g):
    """OLS slope through the origin of y on x with a session-clustered standard error."""
    sxx = float((x * x).sum())
    if sxx <= 0:
        return {"b": float("nan"), "t": float("nan")}
    b = float((x * y).sum() / sxx)
    e = y - b * x
    sc = pd.Series(x * e).groupby(np.asarray(g)).sum()
    G = len(sc)
    se = float(np.sqrt((sc ** 2).sum() * G / (G - 1)) / sxx)
    return {"b": b, "t": b / se if se > 0 else float("nan"), "clusters": int(G)}


# ---------------------------------------------------------------------------------------------- extra columns
def point_in_time_extras(T):
    """Two entry-time facts not among the 24 inputs, built ONLY from lots CLOSED before the lot's entry
    (exit_time < entry_time), same session. Single-feature read only, nothing fitted.
    sym_closed_r  = mean LR8 r of the same symbol's lots (other setups only) closed before the entry;
    book_recent_r = mean LR8 r of all lots of the same side closed in the 30 minutes before the entry (other setups)."""
    T = T.copy()
    T["sym_closed_r"] = np.nan
    T["book_recent_r"] = np.nan
    et = pd.to_datetime(T.entry_time, utc=True).astype("int64").to_numpy() // 10 ** 9
    xt = pd.to_datetime(T.exit_time, utc=True).astype("int64").to_numpy() // 10 ** 9
    r = T.r.to_numpy(float)
    strat = T.strategy.to_numpy()
    sc = np.full(len(T), np.nan)
    br = np.full(len(T), np.nan)
    pos = np.arange(len(T))
    for _, idx in T.groupby(["symbol", "date"], sort=False).indices.items():
        if len(idx) < 2:
            continue
        for i in idx:
            m = (xt[idx] < et[i]) & (strat[idx] != strat[i])
            if m.any():
                sc[i] = r[idx[m]].mean()
    for _, idx in T.groupby(["date", "side"], sort=False).indices.items():
        idx = np.asarray(idx)
        o = idx[np.argsort(xt[idx])]
        xs = xt[o]
        for i in idx:
            lo, hi = np.searchsorted(xs, et[i] - 1800, "left"), np.searchsorted(xs, et[i], "left")
            if hi > lo:
                j = o[lo:hi]
                j = j[strat[j] != strat[i]]
                if len(j) >= 5:
                    br[i] = r[j].mean()
    del pos
    T["sym_closed_r"], T["book_recent_r"] = sc, br
    return T


# ---------------------------------------------------------------------------------------------- main
def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    T = pd.read_parquet(args[0])
    T["date"] = T["date"].astype(str)
    assert T.date.max() <= LAST and T.date.min() >= "2026-10-06", "date fence"
    T = T.sort_values("lot_id").reset_index(drop=True)
    if dry:
        rng = np.random.default_rng(1)
        T["r"] = rng.permutation(T.r.to_numpy())
        days = sorted(T.date.unique())
        S = T.loc[T.date.isin(days[21:]), ["lot_id"]].copy()
        for i, c in enumerate(SCORES):
            S[c] = np.random.default_rng(10 + i).random(len(S))
    else:
        S = pd.read_parquet(args[1])
    have = [c for c in SCORES if c in S.columns]
    assert "lot_id" in S.columns and "s_w1" in have and "s_w2" in have, list(S.columns)[:20]
    T = point_in_time_extras(T)
    oos_ids = set(S.lot_id)
    P = T[T.lot_id.isin(oos_ids)].merge(S[["lot_id"] + have], on="lot_id", how="left", validate="1:1")
    assert len(P) == len(S) and P.date.max() <= LAST
    P = P.sort_values("lot_id").reset_index(drop=True)
    P["tie"] = np.random.default_rng(6000).random(len(P))          # PREREG addendum A2 tie key
    T["tie"] = np.random.default_rng(6001).random(len(T))          # whole-window single-feature reads (rho only)
    days = sorted(T.date.unique())
    oos_days = sorted(P.date.unique())
    train_only = T[~T.date.isin(oos_days)]
    R = {"source": "Live, LR8 R (trades.meta basis)", "dry": dry, "scores": have,
         "window": {"all_sessions": len(days), "oos_sessions": len(oos_days), "oos_first": oos_days[0],
                    "oos_last": oos_days[-1], "oos_lots": int(len(P)), "all_lots": int(len(T))}}
    print("OOS", len(P), "lots", len(oos_days), "sessions", oos_days[0], oos_days[-1], file=sys.stderr)

    # ---- 0. reproduce the registered headline (not a new cell)
    CS = {c: cell_stats(P, c) for c in have}
    R["headline_reproduced"] = {c: summ(CS[c], registered_guard=True) for c in have}
    base = CS["s_w1"]
    cov = base.groupby("strategy").n.sum()
    R["coverage"] = {"eligible_cells": int(len(base)), "covered_lots": int(base.n.sum()), "setups": int(len(cov)),
                     "k1_cells": int((base.k == 1).sum()), "top_lots": int(base.k.sum())}

    # ---- 1. oracle bound (USES THE FUTURE) and the rho -> gap exchange rate
    P["oracle"] = P.r
    CO = cell_stats(P, "oracle")
    orc = summ(CO, registered_guard=True)
    count("oracle", 1)
    # top / rest groups of the oracle (descriptive, setup mix differs)
    Q = P.merge(base[["date", "strategy", "k", "n"]], on=["date", "strategy"], how="inner")
    Q = Q.sort_values(["strategy", "date", "r", "tie"], ascending=[True, True, False, True])
    Q["top"] = Q.groupby(["strategy", "date"], sort=False).cumcount() < Q.k
    orc["top_group"] = group_robust(Q[Q.top])
    orc["rest_group"] = group_robust(Q[~Q.top])
    orc["all_covered"] = group_robust(Q)
    orc["by_arena"] = {"before": summ(CO[CO.date < ARENA]), "from": summ(CO[CO.date >= ARENA])}
    count("oracle", 2)
    # partial-skill ladder: score = a * z(rank r in cell) + noise ; 5 seeds per level
    g = Q.groupby(["strategy", "date"], sort=False)
    zr = (g.r.rank() - (Q.n + 1) / 2) / np.sqrt((Q.n ** 2 - 1) / 12.0)
    ladder = []
    for a in [0.0, 0.02, 0.05, 0.10, 0.20, 0.40]:
        vals = []
        for sd in range(5):
            Q["lad"] = a * zr + np.random.default_rng(7000 + sd).standard_normal(len(Q))
            s = summ(cell_stats(Q, "lad"), registered_guard=True)
            vals.append((s["rho"]["mean"], s["gap"]["mean"]))
        v = np.array(vals)
        ladder.append({"a": a, "rho": float(v[:, 0].mean()), "gap": float(v[:, 1].mean()),
                       "gap_sd_over_seeds": float(v[:, 1].std(ddof=1))})
        count("oracle", 1)
    orc["ladder"] = ladder
    x = np.array([l["rho"] for l in ladder])
    yv = np.array([l["gap"] for l in ladder])
    orc["gap_per_rho_slope"] = float((x * yv).sum() / (x * x).sum())
    R["oracle"] = orc

    # ---- 2. where the outcome variance sits (covered OOS lots; uses outcomes, descriptive)
    Q["rc"] = Q.r.clip(-3, 3)
    tot = float(((Q.rc - Q.rc.mean()) ** 2).sum())
    m_set = Q.groupby("strategy").rc.transform("mean")
    m_day = Q.groupby("date").rc.transform("mean")
    m_cell = Q.groupby(["strategy", "date"]).rc.transform("mean")
    m_sym = Q.groupby(["strategy", "date", "symbol"]).rc.transform("mean")
    ss_set = float(((m_set - Q.rc.mean()) ** 2).sum())
    ss_cell = float(((m_cell - m_set) ** 2).sum())
    ss_sym = float(((m_sym - m_cell) ** 2).sum())
    ss_within_sym = float(((Q.rc - m_sym) ** 2).sum())
    nsym = Q.groupby(["strategy", "date"]).symbol.nunique()
    ncell = Q.groupby(["strategy", "date"]).size()
    R["variance"] = {"lots": int(len(Q)), "sd_r_clipped": float(Q.rc.std()), "sd_r_raw": float(Q.r.std()),
                     "share_between_setups": ss_set / tot, "share_between_cells_within_setup": ss_cell / tot,
                     "share_between_symbols_within_cell": ss_sym / tot, "share_within_symbol_within_cell": ss_within_sym / tot,
                     "share_between_sessions_alone": float(((m_day - Q.rc.mean()) ** 2).sum()) / tot,
                     "within_cell_sd": float(np.sqrt((ss_sym + ss_within_sym) / (len(Q) - len(ncell)))),
                     "symbols_per_cell_median": float(nsym.median()), "lots_per_cell_median": float(ncell.median()),
                     "share_cells_all_distinct_symbols": float((nsym == ncell).mean()),
                     "noise_only_expect_between_symbols": float((nsym.sum() - len(nsym)) / len(Q)),
                     "noise_only_expect_between_cells": float((len(ncell) - Q.strategy.nunique()) / len(Q))}
    count("variance", 5)

    # ---- 3. splits of the registered scores (cell-level partitions reuse the same cells)
    setups = base.groupby("strategy").agg(lots=("n", "sum"), cells=("n", "size"), family=("family", "first"))
    terc = pd.qcut(setups.lots.rank(method="first"), 3, labels=["low", "mid", "high"])
    setups["tercile"] = terc
    R["tercile_bounds"] = {str(k): [int(v.lots.min()), int(v.lots.max()), int(len(v)), int(v.lots.sum())]
                           for k, v in setups.groupby("tercile", observed=True)}
    top30 = setups.sort_values("lots", ascending=False).head(30)
    fam_lots = base.groupby("family").n.sum().sort_values(ascending=False)
    fams = [f for f in fam_lots.index if fam_lots[f] >= 200]
    side_of = P.groupby("strategy").side.agg(lambda s: float(s.iloc[0]) if s.nunique() == 1 else 0.0)
    R["mixed_side_setups"] = int((side_of == 0).sum())
    out = {}
    for c in have:
        C = CS[c]
        o = {"all_no_guard": summ(C)}
        o["arena"] = {"before": summ(C[C.date < ARENA]), "from": summ(C[C.date >= ARENA])}
        count("arena", 2)
        o["tercile"] = {t: summ(C[C.strategy.map(setups.tercile) == t]) for t in ["low", "mid", "high"]}
        count("tercile", 3)
        o["family"] = {f: summ(C[C.family == f]) for f in fams}
        count("family", len(fams))
        # side and time of day: cells rebuilt on the subset's lots
        o["side"] = {}
        for nm, v in [("long", 1), ("short", -1)]:
            o["side"][nm] = summ(cell_stats(P[P.side == v], c))
            count("side", 1)
        o["tod"] = {}
        for lo, hi in TOD:
            o["tod"][f"{lo}-{hi}"] = summ(cell_stats(P[(P.mins_from_open >= lo) & (P.mins_from_open <= hi)], c))
            count("tod", 1)
        # twins collapsed: one lot per twin group (smallest md5 of lot_id), cells rebuilt
        K = P.assign(h=P.lot_id.map(md5key)).sort_values("h").drop_duplicates("twin_key", keep="first")
        o["twin_collapsed"] = summ(cell_stats(K, c), registered_guard=True)
        o["twin_collapsed"]["lots_kept"] = int(len(K))
        count("twin", 1)
        # cells by how far the score itself is spread inside the cell (does a confident cell rank better?)
        sd_cell = P.groupby(["strategy", "date"])[c].std().rename("ssd").reset_index()
        C2 = C.merge(sd_cell, on=["strategy", "date"], how="left")
        q = pd.qcut(C2.ssd.rank(method="first"), 3, labels=["low", "mid", "high"])
        o["score_spread"] = {t: summ(C2[q == t]) for t in ["low", "mid", "high"]}
        count("score_spread", 3)
        # the 30 busiest setups, one row each (description of the pooled score, never a setup verdict)
        rows = []
        for s, row in top30.iterrows():
            X = C[C.strategy == s]
            sm = summ(X)
            rows.append({"setup": s, "family": row.family, "lots": int(row.lots), "cells": int(row.cells),
                         "rho": sm["rho"]["mean"], "rho_t": sm["rho"]["t"], "rho_o": sm["rho_o"]["mean"],
                         "rho_o_t": sm["rho_o"]["t"], "gap": sm["gap"]["mean"], "gap_t": sm["gap"]["t"],
                         "gap_wo_best": sm["gap"].get("wo_best"), "gap_wo_top2": sm["gap"].get("wo_top2"),
                         "gap_best_share": sm["gap"].get("best_share"), "gap_o": sm["gap_o"]["mean"],
                         "gap_o_t": sm["gap_o"]["t"],
                         "rho_lotw": float((X.n * X.rho).sum() / X.n.sum()),
                         "rho_o_lotw": float((X.n * X.rho_o).sum() / X.n.sum())})
            count("top30", 1)
        B = pd.DataFrame(rows)
        st = {}
        for m in ["rho", "rho_o", "gap", "gap_o"]:
            pos, neg = int((B[m] > 0).sum()), int((B[m] < 0).sum())
            st[m] = {"pos": pos, "neg": neg, "sign_p": sign_test(pos, neg), "median": float(B[m].median()),
                     "t_ge_2": int((B[m + "_t"] >= 2).sum()), "t_le_m2": int((B[m + "_t"] <= -2).sum())}
        # the same count with twin copies of one family counted once (family-level sign among the 30)
        FB = B.groupby("family")[["rho", "rho_o", "gap", "gap_o"]].mean()
        st["family_level"] = {m: {"pos": int((FB[m] > 0).sum()), "neg": int((FB[m] < 0).sum()),
                                  "sign_p": sign_test(int((FB[m] > 0).sum()), int((FB[m] < 0).sum()))} for m in FB.columns}
        o["top30"] = {"rows": rows, "sign": st}
        # all families: sign count
        fs = {}
        for m in ["rho", "rho_o", "gap", "gap_o"]:
            v = pd.Series({f: o["family"][f][m]["mean"] for f in fams})
            fs[m] = {"pos": int((v > 0).sum()), "neg": int((v < 0).sum()), "sign_p": sign_test(int((v > 0).sum()), int((v < 0).sum())),
                     "t_ge_2": int(sum(o["family"][f][m]["t"] >= 2 for f in fams)),
                     "t_le_m2": int(sum(o["family"][f][m]["t"] <= -2 for f in fams))}
        o["family_sign"] = fs
        out[c] = o
    R["splits"] = out
    R["families"] = {f: int(fam_lots[f]) for f in fams}

    # ---- 4. single-feature within-setup rank correlation (no fit): OOS cells, and the 21 earlier sessions as a
    #         sign check (those sessions were training-only for every fold: an independent block for a single column)
    feats = FEATS + ["sym_closed_r", "book_recent_r"]
    rows = []
    for f in feats:
        co = cell_stats(P, f)
        so = summ(co)
        ct = cell_stats(train_only, f)
        stt = summ(ct)
        ca = cell_stats(T, f)
        sa = summ(ca)
        n = so["rho"]["sessions"]
        p = float(2 * stats.t.sf(abs(so["rho"]["t"]), n - 1)) if np.isfinite(so["rho"]["t"]) else 1.0
        po = float(2 * stats.t.sf(abs(so["rho_o"]["t"]), n - 1)) if np.isfinite(so["rho_o"]["t"]) else 1.0
        na = sa["rho_o"]["sessions"]
        pa = float(2 * stats.t.sf(abs(sa["rho_o"]["t"]), na - 1)) if np.isfinite(sa["rho_o"]["t"]) else 1.0
        rows.append({"feature": f, "registered_input": f in FEATS, "cells": so["cells"], "lots": so["lots"], "sessions": n,
                     "rho": so["rho"]["mean"], "rho_t": so["rho"]["t"], "p": p,
                     "rho_o": so["rho_o"]["mean"], "rho_o_t": so["rho_o"]["t"], "p_o": po,
                     "rho_o_wo_best": so["rho_o"].get("wo_best"), "rho_o_wo_top2": so["rho_o"].get("wo_top2"),
                     "rho_o_before": summ(co[co.date < ARENA])["rho_o"]["mean"],
                     "rho_o_before_t": summ(co[co.date < ARENA])["rho_o"]["t"],
                     "rho_o_from": summ(co[co.date >= ARENA])["rho_o"]["mean"],
                     "rho_o_from_t": summ(co[co.date >= ARENA])["rho_o"]["t"],
                     "gap_o": so["gap_o"]["mean"], "gap_o_t": so["gap_o"]["t"], "gap_o_wo_best": so["gap_o"].get("wo_best"),
                     "gap_o_wo_top2": so["gap_o"].get("wo_top2"), "gap_o_best_share": so["gap_o"].get("best_share"),
                     "early_sessions": stt["rho_o"]["sessions"], "early_lots": stt["lots"],
                     "early_rho_o": stt["rho_o"]["mean"], "early_rho_o_t": stt["rho_o"]["t"],
                     "all_sessions": na, "all_rho_o": sa["rho_o"]["mean"], "all_rho_o_t": sa["rho_o"]["t"], "p_all_o": pa})
        count("features", 4)
    F = pd.DataFrame(rows)
    for pc in ["p", "p_o", "p_all_o"]:
        F[pc + "_holm"] = holm(F[pc].to_numpy())
        F[pc + "_bh"] = bh(F[pc].to_numpy())
    F["sign_agrees_early"] = np.sign(F.rho_o) == np.sign(F.early_rho_o)
    R["features"] = F.to_dict("records")
    nz = F[(F.rho_o != 0) & (F.early_rho_o != 0)]
    R["features_sign"] = {"agree": int(nz.sign_agrees_early.sum()), "of": int(len(nz)),
                          "sign_p": sign_test(int(nz.sign_agrees_early.sum()), int((~nz.sign_agrees_early).sum())),
                          "rank_corr_oos_vs_early": float(stats.spearmanr(F.rho_o, F.early_rho_o).statistic)}
    count("features", 2)
    # entry order itself (B1 is registered; shown here only as the yardstick for the raw-rho column)
    P["s_early"] = -pd.to_datetime(P.entry_time, utc=True).astype("int64")
    R["entry_order_B1"] = summ(cell_stats(P, "s_early"), registered_guard=True)

    # ---- 4b. the same single-column read against R BEFORE costs (r_gross): is a column's rank cost arithmetic?
    gro = {}
    for f in feats:
        sg = summ(cell_stats(P, f, y="r_gross"))
        gro[f] = {"rho_o": sg["rho_o"]["mean"], "rho_o_t": sg["rho_o"]["t"], "gap_o": sg["gap_o"]["mean"],
                  "gap_o_t": sg["gap_o"]["t"], "gap_o_wo_best": sg["gap_o"].get("wo_best"),
                  "gap_o_wo_top2": sg["gap_o"].get("wo_top2"), "gap_o_best_share": sg["gap_o"].get("best_share")}
        count("features_gross", 1)
    R["features_gross"] = gro
    R["scores_gross"] = {}
    for c in have:
        sg = summ(cell_stats(P, c, y="r_gross"), registered_guard=True)
        R["scores_gross"][c] = {m: sg[m] for m in ["rho", "rho_o", "gap", "gap_o"]}
        count("features_gross", 1)

    # ---- 6. within-cell vs between-session slope of each column (covered lots; y = clipped r; x = percentile rank
    #         over covered lots, so b = R per lot for a move across the whole range). Session-clustered t.
    #         "between" = the cell mean against the setup's OOS mean (uses the whole OOS window: descriptive).
    elig = set(zip(base.strategy, base.date))
    Qc = P[[k in elig for k in zip(P.strategy, P.date)]].copy()
    Qc["yc"] = Qc.r.clip(-3, 3)
    wb = {}
    for f in feats:
        X = Qc[np.isfinite(Qc[f].astype(float))].copy()
        X["x"] = X[f].astype(float).rank(pct=True)
        gc = X.groupby(["strategy", "date"])
        gs = X.groupby("strategy")
        xc, yc_ = gc.x.transform("mean"), gc.yc.transform("mean")
        w = cluster_slope((X.x - xc).to_numpy(), (X.yc - yc_).to_numpy(), X.date)
        b = cluster_slope((xc - gs.x.transform("mean")).to_numpy(), (yc_ - gs.yc.transform("mean")).to_numpy(), X.date)
        wb[f] = {"within_b": w["b"], "within_t": w["t"], "between_b": b["b"], "between_t": b["t"], "lots": int(len(X)),
                 "share_of_x_variance_within_cell": float(((X.x - xc) ** 2).sum() / ((X.x - X.x.mean()) ** 2).sum())}
        count("within_between", 2)
    R["within_between"] = wb

    # ---- 7. shared-path check for the SPY columns (USES THE FUTURE: SPY's move over the lot's own holding time)
    if len(args) > 3:
        M = pd.read_parquet(args[3])
        M = M[(M.symbol == "SPY") & (M.date <= LAST)].copy()
        assert M.date.max() <= LAST
        M["end"] = (M.timestamp + pd.Timedelta(minutes=5)).dt.tz_convert("UTC").dt.tz_localize(None).astype("datetime64[ns]")
        M = M.sort_values("end")[["end", "close"]]
        for nm, tcol in [("spy_in", "entry_time"), ("spy_out", "exit_time")]:
            K = pd.DataFrame({"lot_id": P.lot_id, "t": pd.to_datetime(P[tcol], utc=True).dt.tz_localize(None).astype("datetime64[ns]")})
            K = pd.merge_asof(K.sort_values("t"), M.rename(columns={"close": nm}), left_on="t", right_on="end",
                              direction="backward", tolerance=pd.Timedelta(minutes=10))
            P[nm] = P.lot_id.map(K.set_index("lot_id")[nm])
        P["fwd_spy"] = (P.spy_out / P.spy_in - 1) * 100 * P.side
        P["o_rank"] = pd.to_datetime(P.entry_time, utc=True).astype("int64").astype(float)
        sp = {"fwd_spy_share": float(P.fwd_spy.notna().mean())}
        sp["spy_vs_0950_with_fwd_spy"] = partial_cells(P, "spy_vs_0950", ["o_rank"], y="fwd_spy", base=elig)
        sp["fwd_spy_with_r"] = partial_cells(P, "fwd_spy", ["o_rank"], base=elig)
        sp["spy_vs_0950_with_r_given_order"] = partial_cells(P, "spy_vs_0950", ["o_rank"], base=elig)
        sp["spy_vs_0950_with_r_given_order_fwd"] = partial_cells(P, "spy_vs_0950", ["o_rank", "fwd_spy"], base=elig)
        count("spy_path", 4)
        sp["scores"] = {}
        for c in have:
            sp["scores"][c] = {"given_order": partial_cells(P, c, ["o_rank"], base=elig),
                               "given_order_spy0950": partial_cells(P, c, ["o_rank", "spy_vs_0950"], base=elig),
                               "given_order_fwd_spy": partial_cells(P, c, ["o_rank", "fwd_spy"], base=elig),
                               "score_with_spy0950": partial_cells(P, c, ["o_rank"], y="spy_vs_0950", base=elig)}
            count("spy_path", 3)
        # hold time: how long are the lots of one cell exposed to the same tape?
        sp["hold_min_median"] = float(P.hold_min.median())
        R["spy_path"] = sp

    # ---- 5. extras coverage
    R["extras_cov"] = {"sym_closed_r_share_oos": float(P.sym_closed_r.notna().mean()),
                       "book_recent_r_share_oos": float(P.book_recent_r.notna().mean())}
    R["posthoc_cells"] = dict(COUNT)
    R["posthoc_cells_total"] = int(sum(COUNT.values()))
    json.dump(R, open(args[2], "w"), indent=1, default=float)
    print(json.dumps({"headline": {c: {m: [round(R["headline_reproduced"][c][m]["mean"], 4),
                                           round(R["headline_reproduced"][c][m]["t"], 2)] for m in ["rho", "rho_o", "gap", "gap_o"]}
                                   for c in have}, "posthoc_cells": R["posthoc_cells_total"]}, indent=1))


if __name__ == "__main__":
    main()
