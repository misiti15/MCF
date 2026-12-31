"""Kestrel-M v3 "within-setup ranking": the registered main run (KM-03, analyst A).

    python research/kestrel/model/v3_train.py <ds_v3.parquet> <out.json> <oos_scores.parquet>

Pre-registration (binding, with Addendum A): research/kestrel/runs/2026-12-31-KM-within-setup/PREREG.md.
Only the registered configurations are run: 7 fits (W1-W7) + 2 nulls (N1, N2; 30 refits each) + B0 (20 random
seeds) + B1 (entry order, no fit) = 11. Nothing is tuned.
Source: Live lots (paper fills), R after LR8 costs (trades.meta basis); sessions 2026-10-06..2026-12-24 only.
Not a simulator. v0 / v1 / v2 files are imported, never edited.
REPORT ONLY. A within-setup score is never a live per-setup filter (rule 26, STOP2).
Educational only - not financial advice.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time

import numpy as np
import pandas as pd
import sklearn
from scipy import stats
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingRegressor

sys.path.insert(0, ".")
sys.path.insert(0, "research/kestrel/model")
import build_dataset as v0b  # noqa: E402
from train import BLOCK, HP, MIN_TRAIN, PURGE, prep, tstat  # noqa: E402
from v3_build_dataset import DEC_COLS, FEATURES, FILL_BUILT, FORM_COLS, GEOD, STATE  # noqa: E402

FIRST_ALLOWED, LAST_ALLOWED = "2026-10-06", "2026-12-24"
ARENA, EARLY_CLOSE = "2026-12-02", ["2026-11-27", "2026-12-24"]
SHRINK_M, SHRINK_R150, N_NULL, N_RAND = 20, 150, 30, 20
MIN_CELL, MIN_SESS_CELLS, MIN_SESS_LOTS, MIN_SESSIONS, MIN_SETUP_LOTS = 5, 3, 30, 20, 30
GAP_BAR = 0.05
F_W1 = GEOD + STATE                                                    # 24 columns, PREREG section 5
F_W3, F_W4 = list(GEOD), list(STATE)
F_W5 = [dict(zip(DEC_COLS, FILL_BUILT)).get(c, c) for c in F_W1]       # fill-built in place of decision-time
F_W6 = FEATURES + ["fam_code"]                                         # v0 as published (form columns included)
Z_COLS = [c for c in F_W1 if c != "side"]
F_W2 = [("z_" + c) if c != "side" else c for c in F_W1]
BANNED = set(FORM_COLS) | {"fam_code", "fam_code_v0", "strategy", "family", "acct", "symbol"}
OUTCOME = {"r", "r_v2basis", "r_gross", "exit", "exit_time", "exit_reason", "hold_min", "slip_r", "has_exit_parts"}
for _f in (F_W1, F_W2, F_W3, F_W4, F_W5):
    assert not (set(_f) | {c[2:] for c in _f if c.startswith("z_")}) & (BANNED | OUTCOME), _f
assert len(F_W1) == 24 and len(set(F_W1)) == 24 and len(F_W5) == 24 and set(FILL_BUILT) <= set(F_W5)
assert not set(F_W1) & set(FILL_BUILT) and not OUTCOME & set(F_W6)
assert HP == dict(learning_rate=0.05, max_iter=200, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.0,
                  early_stopping=False, random_state=0)
FITS = {"s_w1": "W1", "s_w2": "W2", "s_geo": "W3", "s_state": "W4", "s_fill": "W5", "r_hat_v0": "W6", "s_raw": "W7"}
MAIN = list(FITS) + ["s_early"]


# ------------------------------------------------------------------ fitting
def fit(X, y):
    return HistGradientBoostingRegressor(**HP).fit(X, y)


def setup_mean(tr, w, clip):
    """m(setup) = n/(n+w) * setup mean + w/(n+w) * mean of all training rows; training rows only."""
    y = tr["r"].clip(-3, 3) if clip else tr["r"]
    gm = float(y.mean())
    st = y.groupby(tr["strategy"]).agg(["size", "mean"])
    return gm, st


def apply_mean(D, gm, st, w):
    n = D["strategy"].map(st["size"]).fillna(0.0).astype(float)
    a = D["strategy"].map(st["mean"]).fillna(gm).astype(float)
    return n / (n + w) * a + w / (n + w) * gm


def zfit(tr):
    out = {}
    for c in Z_COLS:
        out[c] = (tr.groupby("strategy")[c].agg(["count", "mean", "std"]), tr.groupby("family")[c].agg(["count", "mean", "std"]),
                  float(tr[c].mean()), float(tr[c].std()))
    return out


def zapply(D, zs):
    """z inside the setup with TRAINING statistics; < 30 non-missing values -> family; family < 30 -> all rows;
    sd < 1e-9 (or undefined) -> the all-rows sd; clipped to +-5; missing stays missing. sd is ddof 1."""
    Z = pd.DataFrame({"side": D["side"].to_numpy()}, index=D.index)
    lvl = {}
    for c in Z_COLS:
        g, f, am, asd = zs[c]
        cs = D["strategy"].map(g["count"]).fillna(0).to_numpy(float)
        cf = D["family"].map(f["count"]).fillna(0).to_numpy(float)
        us, uf = cs >= 30, (cs < 30) & (cf >= 30)
        mu = np.where(us, D["strategy"].map(g["mean"]).to_numpy(float), np.where(uf, D["family"].map(f["mean"]).to_numpy(float), am))
        sd = np.where(us, D["strategy"].map(g["std"]).to_numpy(float), np.where(uf, D["family"].map(f["std"]).to_numpy(float), asd))
        sd = np.where(sd >= 1e-9, sd, asd)
        assert asd >= 1e-9 and np.isfinite(mu).all() and np.isfinite(sd).all(), c
        Z["z_" + c] = np.clip((D[c].to_numpy(float) - mu) / sd, -5, 5)
        lvl[c] = (int(us.sum()), int(uf.sum()), int((~us & ~uf).sum()))
    return Z[F_W2], lvl


def walk_forward(T):
    days = sorted(T.date.unique())
    preds, models, folds = [], {}, []
    for s in range(MIN_TRAIN + PURGE, len(days), BLOCK):
        t0 = time.time()
        test_days, train_days = days[s:s + BLOCK], days[:s - PURGE]
        assert max(train_days) < min(test_days) and max(test_days) <= LAST_ALLOWED
        tr, te = T[T.date.isin(train_days)].copy(), T[T.date.isin(test_days)].copy()
        assert not set(tr.lot_id) & set(te.lot_id) and tr.date.max() < te.date.min()
        yc = tr["r"].clip(-3, 3)
        gm, st = setup_mean(tr, SHRINK_M, True)
        m = apply_mean(tr, gm, st, SHRINK_M)
        y_dm = yc - m
        # demeaning check (skeptic 2): recomputed from the fold frame by a second route, training rows only
        n2 = tr.groupby("strategy")["r"].transform("size").astype(float)
        a2 = yc.groupby(tr["strategy"]).transform("mean")
        assert np.allclose(m, n2 / (n2 + SHRINK_M) * a2 + SHRINK_M / (n2 + SHRINK_M) * float(yc.mean()))
        fm = {}
        for name, feats in [("s_w1", F_W1), ("s_geo", F_W3), ("s_state", F_W4), ("s_fill", F_W5)]:
            fm[name] = fit(tr[feats], y_dm)
            te[name] = fm[name].predict(te[feats])
        zs = zfit(tr)
        Ztr, _ = zapply(tr, zs)
        Zte, lvl = zapply(te, zs)
        fm["s_w2"] = fit(Ztr, y_dm)
        te["s_w2"] = fm["s_w2"].predict(Zte)
        te["s_raw"] = fit(tr[F_W1], yc).predict(te[F_W1])                         # W7
        trc = tr.assign(dist_vwap_atr=tr["dist_vwap_atr_v0"], fam_code=tr["fam_code_v0"])      # W6: v0 as published
        tec = te.assign(dist_vwap_atr=te["dist_vwap_atr_v0"], fam_code=te["fam_code_v0"])
        te["r_hat_v0"] = HistGradientBoostingRegressor(categorical_features=[F_W6.index("fam_code")], **HP).fit(
            trc[F_W6], yc).predict(tec[F_W6])
        Xtr, Xte, yv, grp = tr[F_W1], te[F_W1], y_dm.to_numpy(), tr["strategy"]
        nul = {}
        for i in range(N_NULL):                                                   # N1: whole-window permutation
            rng = np.random.default_rng(3000 + i)
            nul[f"s_n1_{i:02d}"] = fit(Xtr, rng.permutation(yv)).predict(Xte)
        for i in range(N_NULL):                                                   # N2: permuted inside each setup
            rng = np.random.default_rng(4000 + i)
            ysh = y_dm.groupby(grp, sort=True).transform(lambda v: rng.permutation(v.to_numpy()))
            nul[f"s_n2_{i:02d}"] = fit(Xtr, ysh.to_numpy()).predict(Xte)
        te = pd.concat([te, pd.DataFrame(nul, index=te.index)], axis=1)
        te["m_setup_train"] = apply_mean(te, gm, st, SHRINK_M)
        gm150, st150 = setup_mean(tr, SHRINK_R150, False)                         # S2: v2's r_dm (unclipped, weight 150)
        te["r_dm"] = te["r"] - apply_mean(te, gm150, st150, SHRINK_R150)
        te["setup_train_lots"] = te["strategy"].map(st["size"]).fillna(0).astype(int)
        te["fold"] = s
        preds.append(te)
        models[s] = fm["s_w1"]
        folds.append({"fold": s, "test_first": test_days[0], "test_last": test_days[-1], "train_last": train_days[-1],
                      "train_rows": int(len(tr)), "test_rows": int(len(te)), "train_mean_clipped_r": gm,
                      "train_setups": int(len(st)), "test_lots_setup_0_train": int((te.setup_train_lots == 0).sum()),
                      "test_lots_setup_1_29_train": int(((te.setup_train_lots > 0) & (te.setup_train_lots < 30)).sum()),
                      "w2_test_values_by_level_setup_family_all": {c: lvl[c] for c in ("stop_pct_dec", "stop_cost_r", "tgt_r_dec")}})
        print("fold", test_days[0], "..", test_days[-1], "train", len(tr), "test", len(te), f"{time.time() - t0:.0f}s", flush=True)
    return pd.concat(preds, ignore_index=True), models, folds


# ------------------------------------------------------------------ cell engine
def pcorr(a, b):
    a, b = a - a.mean(), b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 1e-12 else 0.0


def resid(a, ro):
    """residual of a on rank(o) (least squares with intercept); a - mean when rank(o) is constant."""
    x = ro - ro.mean()
    v = (x * x).sum()
    a0 = a - a.mean()
    return a0 - ((a0 * x).sum() / v) * x if v > 1e-12 else a0


class Cells:
    """(setup, session) cells over a subset of the OOS frame P. Eligibility: >= min_n lots and non-constant
    outcome (lot counts and the outcome only: the same cells for every score). Scores are global arrays over P."""

    def __init__(self, P, mask=None, min_n=MIN_CELL, ycol="r", keys=("date", "strategy"), sess_rule=True):
        Q = P if mask is None else P[mask]
        self.cells, self.P = [], P
        for key, g in Q.groupby(list(keys), sort=True):
            n = len(g)
            y = g[ycol].to_numpy(float)
            if n < min_n or np.ptp(y) == 0:
                continue
            pos = g.index.to_numpy()
            ro = rankdata(g["entry_time"].astype("int64").to_numpy())
            ry = rankdata(y)
            self.cells.append({"date": key[0], "strategy": key[1], "pos": pos, "n": n, "k": max(1, int(np.floor(n / 4 + 0.5))),
                               "y": y, "ry": ry, "ro": ro, "ryres": resid(ry, ro), "tie": g["tie"].to_numpy()})
        C = pd.DataFrame({"date": [c["date"] for c in self.cells], "strategy": [c["strategy"] for c in self.cells],
                          "n": [c["n"] for c in self.cells], "k": [c["k"] for c in self.cells]})
        if sess_rule and len(C):
            a = C.groupby("date")["n"].agg(["size", "sum"])
            ok = set(a.index[(a["size"] >= MIN_SESS_CELLS) & (a["sum"] >= MIN_SESS_LOTS)])
            keep = C.date.isin(ok).to_numpy()
            self.cells = [c for c, k in zip(self.cells, keep) if k]
            C = C[keep].reset_index(drop=True)
        self.C = C
        self.pos = np.concatenate([c["pos"] for c in self.cells]) if self.cells else np.array([], int)
        self.cov = {"cells": int(len(C)), "sessions": int(C.date.nunique()) if len(C) else 0, "lots": int(C.n.sum()) if len(C) else 0,
                    "top_lots": int(C.k.sum()) if len(C) else 0, "setups": int(C.strategy.nunique()) if len(C) else 0}

    def eval(self, s, tops=False):
        """per cell: rho, order-neutral rho, gap, order-neutral gap, rank corr of the score with entry order."""
        m = len(self.cells)
        rho, rho_o, gap, gap_o, rso = (np.zeros(m) for _ in range(5))
        top, top_o = [], []
        for i, c in enumerate(self.cells):
            x = s[c["pos"]]
            rx = rankdata(x)
            rho[i] = pcorr(rx, c["ry"])
            rxres = resid(rx, c["ro"])
            rho_o[i] = pcorr(rxres, c["ryres"]) if (np.ptp(rxres) > 1e-9 and np.ptp(c["ryres"]) > 1e-9) else 0.0
            rso[i] = pcorr(rx, c["ro"])
            n, k, y = c["n"], c["k"], c["y"]
            tot = y.sum()
            o1 = np.lexsort((c["tie"], -x))[:k]
            gap[i] = y[o1].mean() - (tot - y[o1].sum()) / (n - k)
            o2 = np.lexsort((c["tie"], -np.round(rxres, 9)))[:k]
            gap_o[i] = y[o2].mean() - (tot - y[o2].sum()) / (n - k)
            if tops:
                top.append(c["pos"][o1])
                top_o.append(c["pos"][o2])
        E = self.C.assign(rho=rho, rho_o=rho_o, gap=gap, gap_o=gap_o, rso=rso)
        return (E, np.concatenate(top), np.concatenate(top_o)) if tops else E


def sess(E, col, w):
    return (E[col] * E[w]).groupby(E["date"]).sum() / E[w].groupby(E["date"]).sum()


def halves(x):
    a, b = x[x.index < ARENA], x[x.index >= ARENA]
    return {"before_ARENA": {"mean": float(a.mean()) if len(a) else None, "t": tstat(a), "sessions": int(len(a))},
            "from_ARENA": {"mean": float(b.mean()) if len(b) else None, "t": tstat(b), "sessions": int(len(b))}}


def ser_sum(x):
    """summary of a per-session series (rho_d or G_d)."""
    n, t = len(x), tstat(x)
    o = x.sort_values(ascending=False)
    tot = float(x.sum())
    return {"sessions": int(n), "mean": float(x.mean()), "t": t,
            "p_one_sided": float(stats.t.sf(t, n - 1)) if n > 2 and np.isfinite(t) else float("nan"),
            "share_pos": float((x > 0).mean()), "mean_wo_best": float(o.iloc[1:].mean()), "mean_wo_top2": float(o.iloc[2:].mean()),
            "best_session": str(o.index[0]), "best_session_share_of_sum": float(o.iloc[0] / tot) if tot > 0 else None,
            "min": float(x.min()), "max": float(x.max()), "sd": float(x.std(ddof=1)), **halves(x)}


def paired(a, b):
    d = (a - b).dropna()
    t, n = tstat(d), len(d)
    return {"mean": float(d.mean()), "t": t, "sessions": int(n), "share_pos": float((d > 0).mean()),
            "p_one_sided": float(stats.t.sf(t, n - 1)) if n > 2 and np.isfinite(t) else float("nan"), **halves(d)}


def group_robust(Q, y="r"):
    """lots, sessions, avg, w/o best day (largest day sum), w/o top 2 days, best-day share, day-clustered t
    (t of the per-session mean R: mcf/analytics/robust.py form)."""
    if not len(Q):
        return {"lots": 0}
    D = Q.groupby("date")[y].agg(["sum", "size", "mean"]).sort_values("sum", ascending=False)
    tot, n = float(D["sum"].sum()), int(D["size"].sum())
    wo = lambda X: float(X["sum"].sum() / X["size"].sum()) if len(X) and X["size"].sum() else None  # noqa: E731
    return {"lots": n, "sessions": int(len(D)), "total": tot, "avg": tot / n, "avg_wo_best_day": wo(D.iloc[1:]),
            "avg_wo_top2_days": wo(D.iloc[2:]), "best_day": str(D.index[0]),
            "best_day_share": float(D["sum"].iloc[0] / tot) if tot > 0 else None, "day_t": tstat(D["mean"]),
            "green_days": float((D["sum"] > 0).mean())}


def group3(Q):
    return {**group_robust(Q), "before_ARENA": group_robust(Q[Q.date < ARENA]), "from_ARENA": group_robust(Q[Q.date >= ARENA])}


def score_block(CE, P, s, full=True):
    """all primary metrics of one score on one cell set."""
    if full:
        E, top, top_o = CE.eval(s, tops=True)
    else:
        E = CE.eval(s)
    S = {"rho": sess(E, "rho", "n"), "rho_o": sess(E, "rho_o", "n"), "gap": sess(E, "gap", "k"), "gap_o": sess(E, "gap_o", "k"),
         "order_corr": sess(E, "rso", "n")}
    out = {k: ser_sum(v) for k, v in S.items()}
    if full:
        rest = np.setdiff1d(CE.pos, top)
        out["top_group_descriptive_setup_mix_differs"] = group3(P.loc[top])
        out["rest_group_descriptive_setup_mix_differs"] = group3(P.loc[rest])
        out["top_group_order_neutral_descriptive"] = group3(P.loc[top_o])
        out["cells_gap_pos"] = int((E.gap > 0).sum())
        out["cells_gap_neg"] = int((E.gap < 0).sum())
        out["cells_rho_pos"] = int((E.rho > 0).sum())
        out["cells_rho_neg"] = int((E.rho < 0).sum())
    return out, S, E


def by_group(E, key, min_lots=MIN_SETUP_LOTS):
    """per setup (or family) with >= 30 covered lots: lot-weighted mean rho_c and top-vs-rest gap (k-weighted)."""
    G = pd.DataFrame({"lots": E.groupby(key)["n"].sum(), "top_lots": E.groupby(key)["k"].sum(), "cells": E.groupby(key).size(),
                      "rho": (E.rho * E.n).groupby(E[key]).sum() / E.groupby(key)["n"].sum(),
                      "rho_o": (E.rho_o * E.n).groupby(E[key]).sum() / E.groupby(key)["n"].sum(),
                      "gap": (E.gap * E.k).groupby(E[key]).sum() / E.groupby(key)["k"].sum(),
                      "gap_o": (E.gap_o * E.k).groupby(E[key]).sum() / E.groupby(key)["k"].sum()})
    return G[G.lots >= min_lots]


def group_read(G):
    out = {"groups": int(len(G))}
    for c in ("gap", "rho", "gap_o", "rho_o"):
        v = G[c]
        pos, neg = v[v > 0], v[v < 0]
        out[c] = {"pos": int(len(pos)), "neg": int(len(neg)), "zero": int((v == 0).sum()), "share_pos": float((v > 0).mean()),
                  "median": float(v.median()), "q25": float(v.quantile(0.25)), "q75": float(v.quantile(0.75)),
                  "median_pos": float(pos.median()) if len(pos) else None, "median_neg": float(neg.median()) if len(neg) else None}
    w = G.gap * G.top_lots
    out["spread_inside_cells_not_R_available"] = {"sum_gap_x_top_lots_pos_side": float(w[w > 0].sum()),
                                                  "sum_gap_x_top_lots_neg_side": float(w[w < 0].sum()),
                                                  "top_lots_pos_side": int(G.top_lots[G.gap > 0].sum()),
                                                  "top_lots_neg_side": int(G.top_lots[G.gap < 0].sum())}
    return out


def cluster_ts(P, CE, s):
    """slope of (r - cell mean) on the centred within-cell percentile rank of the score: t with lots independent,
    clustered by symbol-day and by session. The first two are OVERSTATED (lots are not independent)."""
    x, y = np.zeros(len(P)), np.zeros(len(P))
    for c in CE.cells:
        rx = rankdata(s[c["pos"]]) / c["n"]
        x[c["pos"]], y[c["pos"]] = rx - rx.mean(), c["y"] - c["y"].mean()
    Q = P.loc[CE.pos, ["date", "symbol"]].assign(x=x[CE.pos], y=y[CE.pos])
    sxx = float((Q.x ** 2).sum())
    b = float((Q.x * Q.y).sum() / sxx)
    Q["u"] = Q.x * (Q.y - b * Q.x)
    se = lambda keys: float(np.sqrt((Q.groupby(keys)["u"].sum() ** 2).sum()) / sxx)  # noqa: E731
    return {"slope_R_per_full_rank_range": b, "t_by_lot_OVERSTATED": b / (float(np.sqrt((Q.u ** 2).sum())) / sxx),
            "t_by_symbol_day_OVERSTATED": b / se(["date", "symbol"]), "t_by_session": b / se(["date"]), "lots": int(len(Q))}


def slip_corr(P, CE, s):
    """lot-weighted per-session mean of the within-cell rank correlation of the score with slip_r (audit)."""
    rows = []
    sl = P["slip_r"].to_numpy(float)
    for c in CE.cells:
        v = sl[c["pos"]]
        ok = np.isfinite(v)
        if ok.sum() >= 5 and np.ptp(v[ok]) > 0:
            rows.append((c["date"], int(ok.sum()), pcorr(rankdata(s[c["pos"]][ok]), rankdata(v[ok]))))
    D = pd.DataFrame(rows, columns=["date", "n", "rho"])
    x = sess(D, "rho", "n")
    return {"mean": float(x.mean()), "t": tstat(x), "sessions": int(len(x)), "cells": int(len(D))}


def short(b):
    return {"rho": b["rho"]["mean"], "rho_t": b["rho"]["t"], "rho_o": b["rho_o"]["mean"], "rho_o_t": b["rho_o"]["t"],
            "gap": b["gap"]["mean"], "gap_t": b["gap"]["t"], "gap_wo_best": b["gap"]["mean_wo_best"],
            "gap_o": b["gap_o"]["mean"], "gap_o_t": b["gap_o"]["t"], "sessions": b["rho"]["sessions"]}


# ------------------------------------------------------------------ main
def main():
    src, out_json, out_pq = sys.argv[1], sys.argv[2], sys.argv[3]
    T = pd.read_parquet(src)
    T = T[(T.date >= FIRST_ALLOWED) & (T.date <= LAST_ALLOWED)].reset_index(drop=True)          # date fence at load
    assert T.date.max() <= LAST_ALLOWED and T.date.min() >= FIRST_ALLOWED and len(T) == 47822
    assert T.entry_time.dt.strftime("%Y-%m-%d").max() <= LAST_ALLOWED
    assert not ((T.date >= v0b.LOCK_START) & (T.date <= v0b.LOCK_END)).any()
    assert (T.feat_bar_end.isna() | (T.feat_bar_end <= T.entry_time)).all()
    assert T.lot_id.is_unique and T.r.notna().all() and np.isfinite(T[F_W1].to_numpy(float)[~T[F_W1].isna().to_numpy()]).all()
    T["fam_code_v0"] = prep(T)["fam_code"].values                              # W6 only: v0's whole-data top-40 code (flagged)

    t_start = time.time()
    P, models, folds = walk_forward(T)
    N = len(P)
    assert P.index.equals(pd.RangeIndex(N)) and P.date.nunique() == 36 and len(folds) == 8
    # A2 tie key: default_rng(6000).random(N) assigned to the OOS lots sorted by lot_id ascending
    key = np.empty(N)
    key[np.argsort(P["lot_id"].to_numpy(), kind="stable")] = np.random.default_rng(6000).random(N)
    P["tie"] = key
    for i in range(N_RAND):                                                    # B0: rows in the OOS frame order (fold, entry_time)
        P[f"rand_{i:02d}"] = np.random.default_rng(5000 + i).random(N)
    P["s_early"] = -P["entry_time"].astype("int64").astype(float)              # B1: earlier = higher (ranks = -o inside any cell)
    P = P.copy()
    sc = {c: P[c].to_numpy(float) for c in MAIN + [f"s_n{j}_{i:02d}" for j in (1, 2) for i in range(N_NULL)]
          + [f"rand_{i:02d}" for i in range(N_RAND)]}
    sc["true_r"] = P["r"].to_numpy(float)

    CE = Cells(P)
    inc = np.zeros(N, bool)
    inc[CE.pos] = True
    P["in_eligible_cell"] = inc
    allc = P.groupby(["date", "strategy"]).size()
    res = {"source": "Live lots (paper fills; 10 journals incl. Graveyard as data, run 1, identical signals once); r = LR8 R after "
                     "costs on the trades.meta basis; not a simulator",
           "report_only": "A within-setup score is never a live per-setup filter (rule 26 STOP2). No per-setup number here is a "
                          "verdict on a setup.",
           "prereg": "research/kestrel/runs/2026-12-31-KM-within-setup/PREREG.md (with Addendum A)", "sklearn": sklearn.__version__,
           "hp": HP, "features": {"W1": F_W1, "W2": F_W2, "W3": F_W3, "W4": F_W4, "W5": F_W5, "W6": F_W6, "W7": F_W1},
           "rows_total": int(len(T)), "sessions_total": int(T.date.nunique()), "rows_oos": N, "sessions_oos": int(P.date.nunique()),
           "oos_first": P.date.min(), "oos_last": P.date.max(), "folds": folds,
           "configs": {"registered": 11, "run": 11, "post_hoc": 0,
                       "detail": "7 fits W1-W7 + N1 and N2 (30 refits each) + B0 (20 random seeds) + B1 (entry order, no fit)",
                       "model_fits_total": 8 * (7 + 2 * N_NULL)},
           "implementation_choices_not_fixed_by_prereg": [
               "N1 / N2: default_rng(3000 + i) / default_rng(4000 + i) is created fresh in every fold",
               "N2 permutes y_dm inside each setup in groupby (sorted setup id) order with that one generator",
               "W2 sd is the sample sd (ddof 1)",
               "B0 random scores are drawn over OOS rows in fold order, each fold sorted by entry_time (stored in the scores file)",
               "P-GAP ties: the lower tie key ranks first; order-neutral residuals are rounded to 1e-9 before the tie key applies",
               "S2 uses the top tenth by score (score >= the session's 0.9 quantile), higher = better",
               "latch split (A1.6): a cell 'reached -2R' when the running sum of r of ALL OOS lots of that setup and session "
               "(one row per identical signal, ordered by exit_time) is <= -2 at any point; the real latch is per account"],
           "rule_change_context": "ARENA from session 2026-12-02 inside the OOS window (19 sessions before, 17 from); LR8 costs "
                                  "effective 2026-11-12 (LR8 basis on every row)",
           "coverage": {**CE.cov, "oos_cells_all": int(len(allc)), "oos_setups_all": int(P.strategy.nunique()),
                        "share_of_oos_lots": CE.cov["lots"] / N, "guard_sessions_needed": MIN_SESSIONS,
                        "guard_ok": bool(CE.cov["sessions"] >= MIN_SESSIONS),
                        "covered_group": group3(P[inc]), "left_out_group": group3(P[~inc]), "all_oos_group": group3(P)}}

    # ---- every main score on the primary cells
    blocks, SS, EE = {}, {}, {}
    for c in MAIN:
        blocks[c], SS[c], EE[c] = score_block(CE, P, sc[c])
    res["scores"] = {c: {"id": FITS.get(c, "B1"), **blocks[c]} for c in MAIN}
    res["by_session"] = {c: {k: SS[c][k].round(5).to_dict() for k in ("rho", "rho_o", "gap", "gap_o")} for c in MAIN}

    # ---- B0 and the minimum detectable effect (printed first)
    rb = [score_block(CE, P, sc[f"rand_{i:02d}"], full=False)[0] for i in range(N_RAND)]
    n_s = CE.cov["sessions"]
    mult = float(stats.t.ppf(0.975, n_s - 1) + stats.t.ppf(0.80, n_s - 1))
    b0, mde = {}, {}
    for k in ("rho", "rho_o", "gap", "gap_o"):
        v = np.array([r[k]["mean"] for r in rb])
        se0 = float(np.median([r[k]["sd"] / np.sqrt(r[k]["sessions"]) for r in rb]))
        b0[k] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "min": float(v.min()), "max": float(v.max()),
                 "day_t_range": [float(min(r[k]["t"] for r in rb)), float(max(r[k]["t"] for r in rb))], "values": [float(x) for x in v]}
        mde[k] = {"SE0": se0, "MDE": mult * se0, "multiplier": mult}
    res["B0_random"], res["MDE"] = b0, mde
    res["MDE"]["note"] = ("gap MDE above the +0.05R bar" if mde["gap"]["MDE"] > GAP_BAR else "gap MDE at or below the +0.05R bar") + \
        ": a leg-3 miss is read as 'not shown at this sample size', not 'shown absent'"

    # ---- nulls
    for j, name in ((1, "null_N1_whole_window"), (2, "null_N2_within_setup")):
        nb = [score_block(CE, P, sc[f"s_n{j}_{i:02d}"], full=False)[0] for i in range(N_NULL)]
        out = {"refits": N_NULL}
        for k in ("rho", "rho_o", "gap", "gap_o"):
            v = np.array([r[k]["mean"] for r in nb])
            tt = np.array([r[k]["t"] for r in nb])
            out[k] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "min": float(v.min()), "max": float(v.max()),
                      "refits_day_t>=2": int((tt >= 2.0).sum()), "values": [float(x) for x in v]}
            for m_ in ("s_w1", "s_w2"):
                x = blocks[m_][k]["mean"]
                out[k][f"{m_}_rank_from_top_of_31"] = int((v >= x).sum()) + 1
                out[k][f"{m_}_above_all"] = bool(x > v.max())
                out[k][f"{m_}_z"] = float((x - v.mean()) / v.std(ddof=1))
        res[name] = out

    # ---- paired comparisons
    pc = {}
    for a, b in [("s_w1", "s_geo"), ("s_w2", "s_geo"), ("s_w1", "s_w2"), ("s_w1", "s_state"), ("s_w1", "s_fill"),
                 ("s_w1", "r_hat_v0"), ("s_w1", "s_raw"), ("s_w1", "s_early"), ("s_w2", "s_early")]:
        pc[f"{a}_minus_{b}"] = {k: paired(SS[a][k], SS[b][k]) for k in ("rho", "rho_o", "gap", "gap_o")}
    res["paired"] = pc

    # ---- per-setup / per-family reading (describes the pooled score; never a setup verdict, never a filter list)
    fam_of = P.drop_duplicates("strategy").set_index("strategy")["family"]
    ps, per_setup_rows = {}, []
    for c in MAIN:
        E = EE[c].assign(family=EE[c]["strategy"].map(fam_of))
        G = by_group(E, "strategy")
        ps[c] = {"by_setup": group_read(G), "by_family": group_read(by_group(E, "family"))}
        per_setup_rows.append(G.reset_index().assign(score=c))
    shares = {"setup_gap": [], "setup_rho": [], "family_gap": []}
    for i in range(N_RAND):
        E = CE.eval(sc[f"rand_{i:02d}"])
        G = by_group(E, "strategy")
        shares["setup_gap"].append(float((G.gap > 0).mean()))
        shares["setup_rho"].append(float((G.rho > 0).mean()))
        shares["family_gap"].append(float((by_group(E.assign(family=E["strategy"].map(fam_of)), "family").gap > 0).mean()))
    ps["B0_share_pos_20_seeds"] = {k: {"min": min(v), "max": max(v), "mean": float(np.mean(v)), "values": v} for k, v in shares.items()}
    res["per_setup"] = ps

    # ---- robustness cell sets (skeptic 4, 5) and secondary S1
    md5 = P["lot_id"].map(lambda s: hashlib.md5(s.encode()).hexdigest())
    twin_keep = (md5 == md5.groupby(P["twin_key"]).transform("min")).to_numpy()
    big10 = set(T.strategy.value_counts().index[:10])
    hr = P.entry_time.dt.hour
    subsets = {"twins_collapsed": dict(mask=twin_keep), "first_lot_per_setup_symbol_session": dict(mask=(P.sym_seq == 0).to_numpy()),
               "longs": dict(mask=(P.side > 0).to_numpy()), "shorts": dict(mask=(P.side < 0).to_numpy()),
               "graveyard_dropped": dict(mask=(P.acct != "graveyard").to_numpy()),
               "entries_from_15:00_dropped": dict(mask=(hr < 15).to_numpy()),
               "early_close_sessions_dropped": dict(mask=(~P.date.isin(EARLY_CLOSE)).to_numpy()),
               "split_repaired_dropped": dict(mask=(P.split_fix != 1).to_numpy()),
               "ten_largest_setups_dropped": dict(mask=(~P.strategy.isin(big10)).to_numpy()),
               "S1_cells>=10": dict(min_n=10), "S1_cells>=20": dict(min_n=20),
               "cost_basis_r_v2basis_as_outcome": dict(ycol="r_v2basis")}
    rob, CS = {}, {}
    for name, kw in subsets.items():
        C2 = Cells(P, **kw)
        CS[name] = C2
        o = {"coverage": C2.cov}
        S2 = {}
        for c in ("s_w1", "s_w2", "s_geo", "s_early"):
            b, S2[c], _ = score_block(C2, P, sc[c], full=False)
            o[c] = short(b)
        for m_ in ("s_w1", "s_w2"):
            o[f"{m_}_minus_s_geo"] = {k: {kk: paired(S2[m_][k], S2["s_geo"][k])[kk] for kk in ("mean", "t")} for k in ("rho", "rho_o", "gap")}
        rob[name] = o
    res["robustness"] = rob
    tw = {}
    for m_ in ("s_w1", "s_w2"):
        G = by_group(CS["twins_collapsed"].eval(sc[m_]), "strategy")
        tw[m_] = {"setups": int(len(G)), "gap_pos": int((G.gap > 0).sum()), "gap_neg": int((G.gap < 0).sum()),
                  "share_gap_pos": float((G.gap > 0).mean())}
    res["per_setup"]["twins_collapsed"] = tw

    # ---- secondary lines S2-S4 (raw t, decide nothing)
    s2 = {}
    for c in MAIN:
        q = P.groupby("date")[c].transform(lambda v: v.quantile(0.9))
        f = P[c] >= q
        g = (P[f].groupby("date")["r_dm"].mean() - P[~f].groupby("date")["r_dm"].mean()).dropna()
        s2[c] = {"gap_mean": float(g.mean()), "t": tstat(g), "sessions": int(len(g)), "gap_wo_best": float(g.sort_values().iloc[:-1].mean()),
                 "top_tenth": group_robust(P[f])}
    res["S2_top_tenth_all_lots_r_dm"] = s2
    CB = Cells(P, min_n=20, keys=("fold", "strategy"), sess_rule=False)
    s3 = {"block_cells": int(len(CB.C)), "lots": int(CB.C.n.sum())}
    for c in MAIN:
        E = CB.eval(sc[c])
        x = (E.rho * E.n).groupby(E["date"]).sum() / E.n.groupby(E["date"]).sum()   # 'date' holds the fold here
        xo = (E.rho_o * E.n).groupby(E["date"]).sum() / E.n.groupby(E["date"]).sum()
        s3[c] = {"mean": float(x.mean()), "t_8_blocks": tstat(x), "blocks_pos": int((x > 0).sum()), "values": [float(v) for v in x],
                 "order_neutral_mean": float(xo.mean()), "order_neutral_t": tstat(xo)}
    res["S3_block_cells_descriptive_only"] = s3
    s4 = {}
    for c in MAIN:
        rows = []
        for cl in CE.cells:
            order = np.lexsort((cl["tie"], sc[c][cl["pos"]]))                    # ascending score, tie key
            rk = np.empty(cl["n"])
            rk[order] = np.arange(1, cl["n"] + 1)
            fifth = np.floor(5 * (rk - 0.5) / cl["n"]).astype(int)
            rows.append(pd.DataFrame({"date": cl["date"], "fifth": fifth, "d": cl["y"] - cl["y"].mean()}))
        Q = pd.concat(rows, ignore_index=True)
        D = Q.groupby(["date", "fifth"])["d"].mean().unstack("fifth")
        s4[c] = {str(k): {"lots": int((Q.fifth == k).sum()), "mean_r_minus_cell_mean": float(Q.d[Q.fifth == k].mean()),
                          "day_t": tstat(D[k].dropna())} for k in range(5)}
    res["S4_fifths_inside_cells_0=lowest_score"] = s4

    # ---- skeptic checks (pre-listed; none can upgrade a verdict)
    sk = {}
    base = blocks["s_w1"]["rho"]["mean"]
    rngp, perm = np.random.default_rng(0), {}
    for f in F_W1:
        Q = P[F_W1 + ["date", "fold"]].copy()
        Q[f] = Q.groupby("date")[f].transform(lambda v: rngp.permutation(v.to_numpy()))
        s = np.zeros(N)
        for fo, m in models.items():
            mk = (Q.fold == fo).to_numpy()
            s[mk] = m.predict(Q.loc[mk, F_W1])
        b = score_block(CE, P, s, full=False)[0]
        perm[f] = {"rho": b["rho"]["mean"], "drop": base - b["rho"]["mean"], "rho_o": b["rho_o"]["mean"],
                   "drop_rho_o": blocks["s_w1"]["rho_o"]["mean"] - b["rho_o"]["mean"]}
    sk["1_permutation_audit_W1"] = {"base_rho": base, "features_moving_rho_by>0.01": [k for k, v in perm.items() if abs(v["drop"]) > 0.01],
                                    "by_feature_sorted": dict(sorted(perm.items(), key=lambda kv: -kv[1]["drop"]))}
    sk["1_slip_r_rank_corr_inside_cells"] = {c: slip_corr(P, CE, sc[c]) for c in MAIN}
    sk["1_point_in_time"] = "asserted on every row: feat_bar_end <= entry_time; no form / identity / outcome column in W1-W5, W7, nulls"
    sk["2_demeaning"] = {"training_means_training_rows_only": "asserted per fold (recomputed by a second route)",
                         "W1_minus_W7": pc["s_w1_minus_s_raw"]}
    dif = (P.r - P.r_v2basis).abs() > 1e-12
    dT = (T.r - T.r_v2basis).abs() > 1e-12
    sk["3_cost_basis"] = {"lots_differ_all": int(dT.sum()), "lots_differ_oos": int(dif.sum()),
                          "lots_differ_oos_in_eligible_cells": int((dif & P.in_eligible_cell).sum()),
                          "oos_sessions_with_a_difference": int(P.date[dif].nunique()),
                          "W1_on_v2_basis": rob["cost_basis_r_v2basis_as_outcome"]["s_w1"],
                          "W2_on_v2_basis": rob["cost_basis_r_v2basis_as_outcome"]["s_w2"]}
    sk["4_twins"] = {"oos_lots_with_twin_share": float((P.twin_n > 1).mean()), "lots_kept_after_collapse": int(twin_keep.sum()),
                     "cluster_t": {c: cluster_ts(P, CE, sc[c]) for c in ("s_w1", "s_w2", "s_geo", "s_early")}}
    sk["6_family_code"] = "no v3 fit (W1-W5, W7, nulls) uses a family code; W6 uses v0's whole-data top-40 code (published behaviour, flagged)"
    ub = score_block(CE, P, sc["true_r"])[0]
    sk["7_upper_bound_true_r_USES_THE_FUTURE"] = {"gap": ub["gap"]["mean"], "gap_t": ub["gap"]["t"], "gap_o": ub["gap_o"]["mean"],
                                                  "top_avg_r": ub["top_group_descriptive_setup_mix_differs"]["avg"],
                                                  "rest_avg_r": ub["rest_group_descriptive_setup_mix_differs"]["avg"]}
    # A1.6: cells whose setup reached -2R closed that session vs not (conditions on the outcome: descriptive only)
    Q = P.sort_values("exit_time")
    hit = (Q.groupby(["date", "strategy"])["r"].cumsum() <= -2.0).groupby([Q["date"], Q["strategy"]]).any()
    lat = P.set_index(["date", "strategy"]).index.map(hit).to_numpy(bool)
    a16 = {"cells_reached_-2R": int(sum(hit.get((c["date"], c["strategy"]), False) for c in CE.cells)), "cells_eligible": len(CE.cells),
           "note": "conditions on the outcome; descriptive only; one row per identical signal, the real latch is per account"}
    for name, mk in (("cells_setup_reached_-2R", lat), ("cells_setup_did_not_reach_-2R", ~lat)):
        C2 = Cells(P, mask=mk)
        a16[name] = {"coverage": C2.cov, **{c: short(score_block(C2, P, sc[c], full=False)[0]) for c in ("s_w1", "s_w2", "s_geo", "s_early")}}
    sk["A1_6_latch_split"] = a16
    sk["A1_6_rank_corr_of_score_with_entry_order_inside_cells"] = {c: {"mean": blocks[c]["order_corr"]["mean"], "t": blocks[c]["order_corr"]["t"]}
                                                                   for c in MAIN}
    res["skeptic"] = sk

    # ---- pass bar and verdict (PREREG section 8 + Addendum A1.4 / A2)
    p = {m_: blocks[m_]["rho"]["p_one_sided"] for m_ in ("s_w1", "s_w2")}
    lo, hi = sorted(p, key=p.get)
    holm = {lo: min(1.0, 2 * p[lo])}
    holm[hi] = min(1.0, max(holm[lo], p[hi]))
    res["holm_adjusted_p"] = holm
    b0max = res["per_setup"]["B0_share_pos_20_seeds"]["setup_gap"]["max"]
    legs, verdicts = {}, {}
    for m_ in ("s_w1", "s_w2"):
        B, pg = blocks[m_], pc[f"{m_}_minus_s_geo"]
        l1raw = bool(B["rho"]["mean"] > 0 and B["rho"]["t"] >= 2.0 and holm[m_] <= 0.05)
        l1o = bool(B["rho_o"]["mean"] > 0 and B["rho_o"]["t"] >= 2.0)
        l2raw = bool(pg["rho"]["mean"] > 0 and pg["rho"]["t"] >= 2.0)
        l2o = bool(pg["rho_o"]["mean"] > 0 and pg["rho_o"]["t"] >= 2.0)
        l3raw = bool(B["gap"]["mean"] >= GAP_BAR and B["gap"]["t"] >= 2.0 and B["gap"]["mean_wo_best"] > 0)
        l3o = bool(B["gap_o"]["mean"] > 0)
        sh = ps[m_]["by_setup"]["gap"]["share_pos"]
        L = {"leg1_raw_rho>0_t>=2_holm<=0.05": l1raw, "leg1_order_neutral_rho>0_t>=2": l1o, "leg1": l1raw and l1o,
             "leg2_raw_M-W3_rho>0_paired_t>=2": l2raw, "leg2_order_neutral_M-W3>0_paired_t>=2": l2o, "leg2": l2raw and l2o,
             "leg3_raw_gap>=0.05_t>=2_wo_best>0": l3raw, "leg3_order_neutral_gap>0": l3o, "leg3": l3raw and l3o,
             "rho_above_all_30_N1": res["null_N1_whole_window"]["rho"][f"{m_}_above_all"],
             "gap>0_wo_top2_sessions": bool(B["gap"]["mean_wo_top2"] > 0),
             "gap>0_both_ARENA_halves": bool(B["gap"]["before_ARENA"]["mean"] > 0 and B["gap"]["from_ARENA"]["mean"] > 0),
             "best_session_share_of_gap<50%": bool(B["gap"]["best_session_share_of_sum"] is not None and B["gap"]["best_session_share_of_sum"] < 0.5),
             "rho>0_twins_collapsed": bool(rob["twins_collapsed"][m_]["rho"] > 0),
             "rho>0_first_lot_per_symbol": bool(rob["first_lot_per_setup_symbol_session"][m_]["rho"] > 0),
             "setup_share_gap>0_above_half": bool(sh > 0.5), "setup_share_above_half_twins_collapsed": bool(tw[m_]["share_gap_pos"] > 0.5),
             "setup_share_above_largest_B0_share": bool(sh > b0max)}
        legs[m_] = L
        extra = all(v for k, v in L.items() if not k.startswith("leg"))
        if not res["coverage"]["guard_ok"]:
            v = "FAIL (not testable at this cell size)"
        elif not l1raw:
            v = "FAIL"
        elif not l1o:
            v = "FAIL (entry-order / latch selection)"
        elif not L["leg2"]:
            v = "FAIL (mechanical)"
        elif L["leg3"] and extra:
            v = "PASS (report signal)"
        else:
            v = "PROMISING"
        verdicts[m_] = v
    better = max(("s_w1", "s_w2"), key=lambda m_: blocks[m_]["rho"]["t"])
    res["pass_bar"], res["verdict_by_model"], res["better_primary_by_rho_day_t"] = legs, verdicts, better
    res["verdict"] = verdicts[better]
    res["verdict_failed_parts"] = [k for k, v in legs[better].items() if not v]
    res["runtime_s"] = time.time() - t_start

    json.dump(res, open(out_json, "w"), indent=1, default=str)
    keep = (["lot_id", "date", "fold", "strategy", "family", "symbol", "acct", "side", "entry_time", "exit_time", "exit_reason",
             "mins_from_open", "split_fix", "twin_key", "twin_n", "sym_seq", "slip_r", "r", "r_v2basis", "r_gross", "r_dm",
             "m_setup_train", "setup_train_lots", "tie", "in_eligible_cell"] + MAIN
            + [f"s_n{j}_{i:02d}" for j in (1, 2) for i in range(N_NULL)] + [f"rand_{i:02d}" for i in range(N_RAND)])
    O = P[keep].copy()
    O["R"] = O["r"]
    O.to_parquet(out_pq)
    pd.concat(per_setup_rows, ignore_index=True).to_csv(out_pq.replace(".parquet", "") + "_per_setup.csv", index=False)
    print(json.dumps({"MDE": res["MDE"], "coverage": {k: v for k, v in res["coverage"].items() if not k.endswith("group")},
                      "scores": {c: short(blocks[c]) for c in MAIN}, "holm": holm, "pass_bar": legs, "verdicts": verdicts,
                      "verdict": res["verdict"], "runtime_s": res["runtime_s"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
