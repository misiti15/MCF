"""KM-03 skeptic (LEAKS and DATA): tries to break the Kestrel-M v3 "within-setup ranking" result, whichever way it
points. Report only. A within-setup score is never a live per-setup filter (rule 26 STOP2).

    python research/kestrel/runs/2026-12-31-KM-within-setup/skeptic_leak.py <journal dir> <bar cache dir> \
        <ds_v3.parquet> <v3_oos_scores.parquet> <out dir> [section ...]

Sections (each writes <out dir>/<section>.json; none can upgrade a verdict):
  repro    own cell engine on analyst A's stored scores (P-RHO, order-neutral, P-GAP), net / v2-basis / gross R
  folds    date fence, folds, purge, training-only setup means; own re-fit of W1 / W2 / W3 vs the stored scores
  journal  raw journals: entry-time fields vs signals.info, what trades.meta would have leaked, signal time,
           fill vs the decision quote, exit-reason / meta tokens, near-duplicate lots
  pit      point-in-time: features rebuilt with every later bar deleted must not change
  missing  does a missing value encode the outcome inside cells
  perm     feature-permutation audit (PLAN.md Addendum A form) for W1 and W3, within session and within cell
  nulls    POST-HOC whole-window shuffled-label re-fits: W3 x 20, W1 x 10, W2 x 10 (own seeds)
  variants POST-HOC re-fits with stricter decision-time inputs (W3 / W1 variants)
  splits   twins, near-duplicates, Graveyard vs not, multi-part exits, special exits, split repairs
Source: Live (paper fills), LR8 R (trades.meta basis), sessions 2026-10-06..2026-12-24 only (SQL fence), OOS 36
sessions. No Alpaca request (bar cache only). Locked block 2024-11-01..2025-02-28 never read.
Educational only - not financial advice. Research only: no orders, nothing on the trading path.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingRegressor

sys.path.insert(0, ".")
sys.path.insert(0, "research/kestrel/model")
import build_dataset as v0  # noqa: E402
import v3_build_dataset as v3  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

FIRST, LAST, ARENA = "2026-10-06", "2026-12-24", "2026-12-02"
HP = dict(learning_rate=0.05, max_iter=200, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.0,
          early_stopping=False, random_state=0)
GEOD, STATE = list(v3.GEOD), list(v3.STATE)
F_W1 = GEOD + STATE
FITS_DONE = {"n": 0}


def fit(X, y):
    FITS_DONE["n"] += 1
    return HistGradientBoostingRegressor(**HP).fit(X, y)


# ------------------------------------------------------------------ own cell engine (not analyst A's code)
def tstat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 3 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def _res(a, ro):
    x = ro - ro.mean()
    v = (x * x).sum()
    a0 = a - a.mean()
    return a0 - (a0 @ x) / v * x if v > 1e-12 else a0


def _corr(a, b):
    a, b = a - a.mean(), b - b.mean()
    d = np.sqrt((a @ a) * (b @ b))
    return float(a @ b / d) if d > 1e-12 else 0.0


class Engine:
    """(setup, session) cells of >= min_n lots with a non-constant net R; session eligible with >= 3 cells / 30 lots.
    Cells are fixed by `r` (net); `y` may be another outcome column on the same cells."""

    def __init__(self, P, mask=None, min_n=5, keys=("date", "strategy")):
        Q = P if mask is None else P[mask]
        cells = []
        for key, g in Q.groupby(list(keys), sort=True):
            if len(g) < min_n or np.ptp(g["r"].to_numpy(float)) == 0:
                continue
            cells.append((key[0], g.index.to_numpy(), rankdata(g["entry_time"].astype("int64").to_numpy())))
        d = pd.Series([c[0] for c in cells])
        n = pd.Series([len(c[1]) for c in cells])
        a = n.groupby(d).agg(["size", "sum"])
        ok = set(a.index[(a["size"] >= 3) & (a["sum"] >= 30)])
        self.cells = [c for c in cells if c[0] in ok]
        self.P = P
        self.lots = int(sum(len(c[1]) for c in self.cells))
        self.sessions = sorted({c[0] for c in self.cells})

    def run(self, s, y=None, tie=None):
        """per-session rho_d, order-neutral rho, G_d (top quarter - rest) and order-neutral G."""
        y = self.P["r"].to_numpy(float) if y is None else y
        tie = self.P["tie"].to_numpy(float) if tie is None else tie
        rows = []
        for d, pos, ro in self.cells:
            x, yy = s[pos], y[pos]
            n = len(pos)
            k = max(1, int(np.floor(n / 4 + 0.5)))
            rx, ry = rankdata(x), rankdata(yy)
            rho = _corr(rx, ry)
            ax, ay = _res(rx, ro), _res(ry, ro)
            rho_o = _corr(ax, ay) if (np.ptp(ax) > 1e-9 and np.ptp(ay) > 1e-9) else 0.0
            o1 = np.lexsort((tie[pos], -x))[:k]
            gap = yy[o1].mean() - (yy.sum() - yy[o1].sum()) / (n - k)
            o2 = np.lexsort((tie[pos], -np.round(ax, 9)))[:k]
            gap_o = yy[o2].mean() - (yy.sum() - yy[o2].sum()) / (n - k)
            rows.append((d, n, k, rho, rho_o, gap, gap_o))
        E = pd.DataFrame(rows, columns=["date", "n", "k", "rho", "rho_o", "gap", "gap_o"])
        out = {}
        for c, w in (("rho", "n"), ("rho_o", "n"), ("gap", "k"), ("gap_o", "k")):
            out[c] = (E[c] * E[w]).groupby(E["date"]).sum() / E[w].groupby(E["date"]).sum()
        return pd.DataFrame(out)

    def summ(self, s, y=None, full=True):
        S = self.run(s, y)
        o = {"sessions": int(len(S)), "lots": self.lots, "cells": len(self.cells)}
        for c in S:
            v = S[c].to_numpy()
            o[c] = round(float(v.mean()), 5)
            o[c + "_t"] = round(tstat(v), 2)
            if full:
                sv = np.sort(v)
                o[c + "_wo_best"] = round(float(sv[:-1].mean()), 5)
                o[c + "_wo_top2"] = round(float(sv[:-2].mean()), 5)
                tot = v.sum()
                o[c + "_best_share"] = round(float(sv[-1] / tot), 3) if tot > 0 else None
                pre, post = S[c][S.index < ARENA].to_numpy(), S[c][S.index >= ARENA].to_numpy()
                o[c + "_pre"] = [round(float(pre.mean()), 5), round(tstat(pre), 2), len(pre)] if len(pre) > 2 else None
                o[c + "_post"] = [round(float(post.mean()), 5), round(tstat(post), 2), len(post)] if len(post) > 2 else None
        return o


def partial(E, s, ctrl, y=None):
    """lot-weighted per-session mean of the within-cell partial rank correlation of score and outcome given `ctrl`."""
    y = E.P["r"].to_numpy(float) if y is None else y
    rows = []
    for d, pos, _ in E.cells:
        rc = rankdata(ctrl[pos])
        ax, ay = _res(rankdata(s[pos]), rc), _res(rankdata(y[pos]), rc)
        rows.append((d, len(pos), _corr(ax, ay) if (np.ptp(ax) > 1e-9 and np.ptp(ay) > 1e-9) else 0.0))
    X = pd.DataFrame(rows, columns=["date", "n", "rho"])
    v = ((X.rho * X.n).groupby(X.date).sum() / X.n.groupby(X.date).sum()).to_numpy()
    return {"rho_given_ctrl": round(float(v.mean()), 5), "t": round(tstat(v), 2)}


def short(o):
    keys = ["sessions", "cells", "lots", "rho", "rho_t", "rho_o", "rho_o_t", "gap", "gap_t", "gap_o", "gap_o_t"]
    return {k: o[k] for k in keys + [k for k in ("rho_wo_best", "rho_wo_top2", "gap_wo_best", "gap_wo_top2", "gap_best_share") if k in o]}


def robust(Q, y="r"):
    """avg R, w/o best day, w/o top 2 days, best-day share, day-clustered t (mcf/analytics/robust.py form)."""
    if not len(Q):
        return None
    g = Q.groupby("date")[y].agg(["sum", "size", "mean"])
    o = g.sort_values("sum", ascending=False)
    tot = g["sum"].sum()
    return {"lots": int(len(Q)), "sessions": int(len(g)), "avg_r": round(float(tot / len(Q)), 4),
            "avg_wo_best_day": round(float(o["sum"].iloc[1:].sum() / max(1, o["size"].iloc[1:].sum())), 4),
            "avg_wo_top2_days": round(float(o["sum"].iloc[2:].sum() / max(1, o["size"].iloc[2:].sum())), 4),
            "best_day_share": round(float(o["sum"].iloc[0] / tot), 3) if tot > 0 else None,
            "day_t": round(tstat(g["mean"].to_numpy()), 2)}


# ------------------------------------------------------------------ data
def load(ds, scores):
    T = pd.read_parquet(ds)
    assert T.date.max() <= LAST and T.date.min() >= FIRST and len(T) == 47822 and T.lot_id.is_unique
    assert not ((T.date >= v0.LOCK_START) & (T.date <= v0.LOCK_END)).any()
    P = pd.read_parquet(scores)
    assert P.date.max() <= LAST and P.date.nunique() == 36 and P.lot_id.is_unique
    extra = [c for c in T.columns if c not in P.columns]
    P = P.merge(T[["lot_id"] + extra], on="lot_id", how="left", validate="1:1")
    assert P.index.equals(pd.RangeIndex(len(P)))
    return T, P


def folds_of(T):
    days = sorted(T.date.unique())
    out = []
    for s in range(21, len(days), 5):
        out.append((s, days[:s - 1], days[s:s + 5]))
    return out


def y_dm(tr, w=20):
    yc = tr["r"].clip(-3, 3)
    gm = yc.mean()
    n = yc.groupby(tr["strategy"]).transform("size").astype(float)
    a = yc.groupby(tr["strategy"]).transform("mean")
    return yc - (n / (n + w) * a + w / (n + w) * gm)


def zscore(tr, te, cols):
    """own W2 transform: mean / sd from TRAINING rows; setup (>= 30 values) -> family (>= 30) -> all rows."""
    Ztr, Zte = pd.DataFrame(index=tr.index), pd.DataFrame(index=te.index)
    for c in cols:
        if c == "side":
            Ztr[c], Zte[c] = tr[c], te[c]
            continue
        am, asd = tr[c].mean(), tr[c].std(ddof=1)
        gs = tr.groupby("strategy")[c].agg(["count", "mean", "std"])
        gf = tr.groupby("family")[c].agg(["count", "mean", "std"])
        for D, Z in ((tr, Ztr), (te, Zte)):
            cs = D["strategy"].map(gs["count"]).fillna(0).to_numpy()
            cf = D["family"].map(gf["count"]).fillna(0).to_numpy()
            mu = np.where(cs >= 30, D["strategy"].map(gs["mean"]), np.where(cf >= 30, D["family"].map(gf["mean"]), am))
            sd = np.where(cs >= 30, D["strategy"].map(gs["std"]), np.where(cf >= 30, D["family"].map(gf["std"]), asd))
            sd = np.where(sd >= 1e-9, sd, asd)
            Z["z_" + c] = np.clip((D[c].to_numpy(float) - mu.astype(float)) / sd.astype(float), -5, 5)
    return Ztr, Zte


def refit(T, P, feats, target=None, zs=False, perm_seed=None, keep_models=False, Talt=None):
    """walk-forward re-fit; returns the OOS score aligned to P (and the fold models). target: fn(tr) -> y."""
    X = T if Talt is None else Talt
    s_out = pd.Series(np.nan, index=P["lot_id"].to_numpy())
    models = {}
    for s, trd, ted in folds_of(T):
        assert max(trd) < min(ted) and ted[0] > trd[-1]
        tr, te = X[X.date.isin(trd)], X[X.date.isin(ted)]
        y = (y_dm(tr) if target is None else target(tr)).to_numpy()
        if perm_seed is not None:
            y = np.random.default_rng(perm_seed * 100 + s).permutation(y)
        if zs:
            Xtr, Xte = zscore(tr, te, feats)
        else:
            Xtr, Xte = tr[feats], te[feats]
        m = fit(Xtr, y)
        s_out.loc[te["lot_id"].to_numpy()] = m.predict(Xte)
        if keep_models:
            models[s] = m
    out = s_out.to_numpy(float)
    assert np.isfinite(out).all()
    return (out, models) if keep_models else out


# ------------------------------------------------------------------ sections
def sec_repro(T, P, E, a):
    out = {"coverage": {"cells": len(E.cells), "lots": E.lots, "sessions": len(E.sessions)}}
    for c in ("s_w1", "s_w2", "s_geo", "s_state", "s_fill", "r_hat_v0", "s_raw", "s_early"):
        s = P[c].to_numpy(float)
        out[c] = {"net": E.summ(s), "v2basis": short(E.summ(s, P["r_v2basis"].to_numpy(float), full=False)),
                  "gross": E.summ(s, P["r_gross"].to_numpy(float))}
    # what the cost model alone contributes: rank the lots by the cost in R (r_gross - r), lower cost = higher
    cost = (P["r_gross"] - P["r"]).to_numpy(float)
    out["cost_r"] = {"mean": round(float(cost.mean()), 4), "median": round(float(np.median(cost)), 4),
                     "score_minus_cost_net": short(E.summ(-cost, full=False)),
                     "score_minus_cost_gross": short(E.summ(-cost, P["r_gross"].to_numpy(float), full=False))}
    for c in ("s_w1", "s_w2", "s_geo"):
        out["cost_r"]["rankcorr_" + c + "_with_minus_cost_inside_cells"] = short(E.summ(P[c].to_numpy(float), -cost, full=False))
    return out


def sec_folds(T, P, E, a):
    out = {"folds": []}
    days = sorted(T.date.unique())
    assert len(days) == 57 and days[0] >= FIRST and days[-1] <= LAST
    for s, trd, ted in folds_of(T):
        tr, te = T[T.date.isin(trd)], T[T.date.isin(ted)]
        out["folds"].append({"fold": s, "train": [trd[0], trd[-1], len(trd)], "purged": days[s - 1], "test": [ted[0], ted[-1], len(ted)],
                             "train_last_exit": str(tr.exit_time.max()), "test_first_entry": str(te.entry_time.min()),
                             "train_lots": len(tr), "test_lots": len(te),
                             "stored_fold_matches": bool((P.loc[P.date.isin(ted), "fold"] == s).all())})
        assert tr.exit_time.max() < te.entry_time.min()
        # stored training mean of the setup equals a training-only recompute
        yc = tr["r"].clip(-3, 3)
        st = yc.groupby(tr["strategy"]).agg(["size", "mean"])
        n = te["strategy"].map(st["size"]).fillna(0.0)
        m = n / (n + 20) * te["strategy"].map(st["mean"]).fillna(yc.mean()) + 20 / (n + 20) * yc.mean()
        stored = P.set_index("lot_id").loc[te.lot_id, "m_setup_train"].to_numpy()
        out["folds"][-1]["m_setup_max_abs_diff_vs_train_only"] = float(np.abs(stored - m.to_numpy()).max())
    out["oos_lots"] = int(len(P))
    out["overnight_lots"] = int((T.exit_time.dt.strftime("%Y-%m-%d") != T.date).sum())
    w1, m1 = refit(T, P, F_W1, keep_models=True)
    w3, m3 = refit(T, P, GEOD, keep_models=True)
    w2 = refit(T, P, F_W1, zs=True)
    for nm, mine, col in (("W1", w1, "s_w1"), ("W3", w3, "s_geo"), ("W2", w2, "s_w2")):
        d = np.abs(mine - P[col].to_numpy(float))
        out["refit_" + nm] = {"max_abs_diff_vs_stored": float(d.max()), "rank_corr": float(stats.spearmanr(mine, P[col]).statistic),
                              "mine": short(E.summ(mine, full=False))}
    # deliberate leak, to show the engine and the fold code CAN see one: setup mean taken over train + test rows
    out["positive_control_true_r_as_score"] = short(E.summ(P["r"].to_numpy(float), full=False))
    out["fits"] = FITS_DONE["n"]
    return out


def read_journals(jdir):
    parts = []
    for acct, br in BRANCHES.items():
        p = jdir / ("journal.db" if br == "mcf-data" else f"{br}.db")
        con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        x = pd.read_sql("SELECT t.id, t.strategy, t.symbol, t.side, t.date, t.signal_time, t.entry_time, t.exit_time, t.entry, "
                        "t.stop, t.target, t.exit, t.exit_reason, t.meta AS trade_meta, t.broker_order_id, t.mfe_r, t.mae_r "
                        "FROM trades t JOIN runs r ON r.id = t.run_id WHERE t.run_id = 1 AND r.kind = 'paper' "
                        "AND t.exit_time IS NOT NULL AND t.date <= ? AND t.date >= ?", con, params=(LAST, FIRST))
        s = pd.read_sql("SELECT broker_order_id, info, ref_price, entry_type, entry_price, stop AS s_stop, target AS s_target, ts, "
                        "status FROM signals WHERE run_id = 1 AND broker_order_id IS NOT NULL AND day <= ? AND day >= ?", con,
                        params=(LAST, FIRST))
        con.close()
        s = s[s.status == "submitted"]
        s["n_sig_rows"] = s.groupby("broker_order_id")["ts"].transform("size")
        s["n_sig_info"] = s.groupby("broker_order_id")["info"].transform("nunique")
        x = x.merge(s.drop_duplicates("broker_order_id"), on="broker_order_id", how="left")
        x["lot_id"] = acct + ":" + x["id"].astype(str)
        parts.append(x)
    J = pd.concat(parts, ignore_index=True)
    assert J.date.max() <= LAST
    return J


def _js(m):
    m = str(m or "")
    i = m.rfind("}")
    try:
        return json.loads(m[:i + 1]) if i >= 0 else {}
    except Exception:  # noqa: BLE001
        return {}


def sec_journal(T, P, E, a):
    J = read_journals(a["jdir"])
    out = {"journal_rows_in_window": int(len(J))}
    J = J[J.lot_id.isin(set(T.lot_id))].merge(T[["lot_id", "r", "spread_bps", "stop_cost_r", "ref_price", "stop_pct_dec", "slip_r",
                                                 "stop_dist", "r_gross", "atr_pct_prior"]].rename(
        columns={"ref_price": "ds_ref", "spread_bps": "ds_spread", "stop_cost_r": "ds_scr"}), on="lot_id", validate="1:1")
    out["lots_matched"] = int(len(J))
    I, M = J["info"].map(_js), J["trade_meta"].map(_js)
    J["i_spread"] = I.map(lambda d: d.get("spread_bps")).astype(float)
    J["i_scr"] = I.map(lambda d: d.get("stop_cost_r")).astype(float)
    J["i_bid"], J["i_ask"] = I.map(lambda d: d.get("bid")).astype(float), I.map(lambda d: d.get("ask")).astype(float)
    J["i_qage"], J["i_bage"] = I.map(lambda d: d.get("quote_age_s")).astype(float), I.map(lambda d: d.get("bar_age_min")).astype(float)
    J["m_spread"] = M.map(lambda d: d.get("spread_bps")).astype(float)
    keys = {}
    for d in I:
        for k in d:
            keys[k] = keys.get(k, 0) + 1
    out["signals_info_keys"] = dict(sorted(keys.items(), key=lambda kv: -kv[1]))
    tok = {}
    for m in J["trade_meta"]:
        m = str(m or "")
        for t in m[m.rfind("}") + 1:].split(";"):
            if t:
                t = t.split("=")[0]
                tok[t] = tok.get(t, 0) + 1
    out["trades_meta_tokens"] = tok
    out["ds_spread_equals_signals_info"] = {"both_nan": int((J.ds_spread.isna() & J.i_spread.isna()).sum()),
                                            "one_nan": int((J.ds_spread.isna() ^ J.i_spread.isna()).sum()),
                                            "max_abs_diff": float((J.ds_spread - J.i_spread).abs().max())}
    out["ds_stop_cost_equals_signals_info"] = {"one_nan": int((J.ds_scr.isna() ^ J.i_scr.isna()).sum()),
                                               "max_abs_diff": float((J.ds_scr - J.i_scr).abs().max())}
    out["signals_rows_per_order"] = {"orders_with_>1_submitted_row": int((J.n_sig_rows > 1).sum()),
                                     "orders_with_>1_distinct_info": int((J.n_sig_info > 1).sum())}
    # what trades.meta WOULD have leaked (the v0 bug), and proof that the dataset does not carry it
    J["meta_has_spread"] = J.m_spread.notna()
    g = J.groupby("exit_reason").agg(lots=("r", "size"), meta_keeps_quote=("meta_has_spread", "mean"),
                                     ds_has_spread=("ds_spread", lambda v: v.notna().mean()), avg_r=("r", "mean"))
    out["by_exit_reason"] = g.round(4).reset_index().to_dict("records")
    out["trades_meta_contamination_if_used"] = {"quote_missing_in_meta": robust(J[~J.meta_has_spread]),
                                                "quote_present_in_meta": robust(J[J.meta_has_spread])}
    out["dataset_spread"] = {"missing": robust(J[J.ds_spread.isna()]), "present": robust(J[J.ds_spread.notna()])}
    both = J.m_spread.notna() & J.i_spread.notna()
    out["meta_vs_info_spread_where_both"] = {"lots": int(both.sum()), "max_abs_diff": float((J.m_spread - J.i_spread)[both].abs().max())}
    # times: signal row, journal signal_time, fill
    et = pd.to_datetime(J["entry_time"], utc=True, format="mixed")
    ts = pd.to_datetime(J["ts"], utc=True, format="mixed")
    st = pd.to_datetime(J["signal_time"], utc=True, format="mixed")
    lag, lag2 = (et - ts).dt.total_seconds(), (et - st).dt.total_seconds()
    J["lag_sig_fill_s"] = lag
    out["signal_row_ts_to_fill_s"] = {"n": int(lag.notna().sum()), "negative": int((lag < 0).sum()),
                                      **{f"q{int(q * 100)}": round(float(lag.quantile(q)), 1) for q in (0.01, 0.25, 0.5, 0.75, 0.99)}}
    out["journal_signal_time_to_fill_s"] = {"negative": int((lag2 < 0).sum()),
                                            **{f"q{int(q * 100)}": round(float(lag2.quantile(q)), 2) for q in (0.01, 0.5, 0.99)}}
    out["exit_before_entry"] = int((pd.to_datetime(J["exit_time"], utc=True, format="mixed") < et).sum())
    out["stop_differs_from_signal"] = int(((J.stop - J.s_stop).abs() > 1e-9).sum())
    out["target_differs_from_signal"] = int(((J.target - J.s_target).abs() > 1e-9).sum())
    out["ref_price_differs_from_ds"] = int(((J.ref_price - J.ds_ref).abs() > 1e-9).sum())
    out["entry_type"] = J.entry_type.value_counts(dropna=False).to_dict()
    # the "fill": is it the decision-time quote (ask for a long, bid for a short)?
    q = np.where(J.side > 0, J.i_ask, J.i_bid)
    dq = (J.entry - q).abs()
    out["fill_vs_decision_quote"] = {"have_quote": int(np.isfinite(q).sum()), "fill_equals_quote": int((dq < 1e-6).sum()),
                                     "within_1c": int((dq <= 0.0100001).sum()),
                                     "share_equal": round(float((dq < 1e-6).sum() / np.isfinite(q).sum()), 4),
                                     "quote_age_s_median": float(J.i_qage.median()), "bar_age_min_median": float(J.i_bage.median()),
                                     "ref_inside_quote_share": round(float(((J.ref_price >= J.i_bid - 1e-9) & (J.ref_price <= J.i_ask + 1e-9)).mean()), 4)}
    # slip_r = move from the reference bar close to the fill: where is it, and does it carry the outcome inside cells
    X = P[["lot_id"]].merge(J[["lot_id", "lag_sig_fill_s", "i_qage", "i_bage"]], on="lot_id", how="left")
    eq = pd.Series((dq < 1e-6).to_numpy(), index=J.lot_id).reindex(P.lot_id).fillna(False).to_numpy()
    out["oos_fill_equals_quote_share"] = round(float(eq.mean()), 4)
    sl = P["slip_r"].fillna(0).to_numpy(float)
    out["slip_r_as_score_minus"] = short(E.summ(-sl, full=False))
    out["slip_r_as_score_minus_gross"] = short(E.summ(-sl, P["r_gross"].to_numpy(float), full=False))
    for c in ("s_w1", "s_w2", "s_geo", "s_fill"):
        out["rankcorr_" + c + "_with_slip_r"] = short(E.summ(P[c].to_numpy(float), sl, full=False))
    out["rankcorr_spread_with_slip_r"] = short(E.summ(P["spread_bps"].fillna(P.spread_bps.median()).to_numpy(float), sl, full=False))
    out["rankcorr_stop_pct_dec_with_slip_r"] = short(E.summ(P["stop_pct_dec"].to_numpy(float), sl, full=False))
    lg = X["lag_sig_fill_s"].fillna(X["lag_sig_fill_s"].median()).to_numpy(float)
    out["signal_to_fill_lag_as_score"] = short(E.summ(lg, full=False))
    # near-duplicates the HH:MM key cannot merge: same setup, symbol, session in two accounts, entries <= 2 minutes apart
    D = T.sort_values(["strategy", "symbol", "date", "entry_time"])
    gap = D.groupby(["strategy", "symbol", "date"])["entry_time"].diff().dt.total_seconds()
    prev_acct = D.groupby(["strategy", "symbol", "date"])["acct"].shift(1)
    nd = (gap <= 120) & (prev_acct != D["acct"])
    out["near_duplicates"] = {"lots_<=120s_after_same_setup_symbol_other_account": int(nd.sum()),
                              "in_oos": int((nd & D.date.isin(set(P.date))).sum()),
                              "same_setup_symbol_session_repeat_lots": int((T.sym_seq > 0).sum())}
    a["near_dup_ids"] = set(D.lot_id[nd])
    out["mfe_missing_by_exit_reason"] = J.groupby("exit_reason")["mfe_r"].apply(lambda v: int(v.isna().sum())).to_dict()
    J["special"] = J.mfe_r.isna()
    a["mfe_missing_ids"] = set(J.lot_id[J.special])
    return out


def sec_pit(T, P, E, a):
    """Point-in-time by deletion: rebuild the bar features after deleting every later bar; nothing may change."""
    out = {}
    T0, _ = v3.load_trades(a["jdir"])
    T0 = v0.journal_feats(v0.meta_feats(T0))
    D = pd.read_parquet(a["cache"] / "daily.parquet")
    B = pd.read_parquet(a["cache"] / "m5.parquet")
    assert D.date.max() <= LAST and B.date.max() <= LAST and D.date.min() > v0.LOCK_END
    full = v0.daily_feats(T0.copy(), D)
    dcols = ["prev_close", "atr_pct_prior", "adv20_prior", "vol20_prior", "ret5d_prior", "gap_pct", "gap_atr", "log_adv", "stop_atr"]
    res = {}
    for c in ("2026-10-20", "2026-11-13", "2026-12-02", "2026-12-18"):
        D2 = D[D.date <= c].copy()
        D2.loc[D2.date == c, ["high", "low", "close", "volume"]] = np.nan       # only the open of day c is known
        sub = v0.daily_feats(T0[T0.date == c].copy(), D2)
        ref = full[full.date == c].set_index("lot_id").loc[sub.lot_id]
        res[c] = {"lots": int(len(sub)), "max_abs_diff": float(np.nanmax(np.abs(sub[dcols].to_numpy(float) - ref[dcols].to_numpy(float)))),
                  "nan_pattern_differs": int((sub[dcols].isna().to_numpy() != ref[dcols].isna().to_numpy()).sum())}
    out["daily_features_with_later_days_deleted"] = res
    icol = ["dist_vwap_atr", "from_open_atr", "range_pos", "range_so_far_atr", "or_pos", "rvol_so_far", "spy_vs_open", "spy_vs_0950"]
    hm = B["timestamp"].dt.strftime("%H:%M")
    tm = full["entry_time"].dt.strftime("%H:%M")
    res = {}
    for cut in ("10:30", "12:00", "14:00"):
        Bc = B[hm < cut].copy()                                                  # bars that END at or before the cut
        sub = full[tm < cut].copy()
        f1 = v0.intraday_feats(sub.copy(), Bc).set_index("lot_id")
        f2 = v0.intraday_feats(sub.copy(), B.copy()).set_index("lot_id").loc[f1.index]
        res[cut] = {"lots": int(len(sub)), "max_abs_diff": float(np.nanmax(np.abs(f1[icol].to_numpy(float) - f2[icol].to_numpy(float)))),
                    "nan_pattern_differs": int((f1[icol].isna().to_numpy() != f2[icol].isna().to_numpy()).sum())}
        if cut == "14:00":
            ds = T.set_index("lot_id").reindex(f2.index)
            cc = [c for c in icol if c != "dist_vwap_atr"]
            out["rebuilt_equals_dataset"] = {"lots": int(len(f2)), "max_abs_diff": float(np.nanmax(np.abs(f2[cc].to_numpy(float) - ds[cc].to_numpy(float))))}
    out["intraday_features_with_later_bars_deleted"] = res
    out["feat_bar_end_after_entry"] = int((T.feat_bar_end > T.entry_time).sum())
    out["lot_counts_are_running"] = {
        "setup_lots_today_before_equals_rank_in_cell": bool((T.sort_values(["entry_time"], kind="mergesort").groupby(["date", "strategy"]).cumcount()
                                                             .reindex(T.index) == T.setup_lots_today_before).all())}
    out["spy_vs_0950_missing_before_0950"] = {"present_before_20min": int((T.spy_vs_0950.notna() & (T.mins_from_open < 20)).sum()),
                                              "missing_from_20min": int((T.spy_vs_0950.isna() & (T.mins_from_open >= 20)).sum())}
    return out


def sec_missing(T, P, E, a):
    out = {}
    inel = np.zeros(len(P), bool)
    for _, pos, _ in E.cells:
        inel[pos] = True
    for c in F_W1 + ["ref_missing", "sig_missing"]:
        na = (P[c].isna() if c in F_W1 else P[c] == 1).to_numpy()
        vary = sum(1 for _, pos, _ in E.cells if 0 < na[pos].sum() < len(pos))
        o = {"missing_share_oos": round(float(na.mean()), 4), "missing_covered_lots": int(na[inel].sum()), "cells_where_it_varies": int(vary)}
        if na[inel].sum() >= 30:
            o["missing"] = robust(P[inel & na])
            o["present"] = robust(P[inel & ~na])
        if vary >= 20:
            o["missing_flag_as_score"] = short(E.summ(na.astype(float), full=False))
        out[c] = o
    # stop_cost_r: the missing flag is a calendar flag; does the session share explain it?
    g = P.groupby("date")["stop_cost_r"].apply(lambda v: v.isna().mean())
    out["stop_cost_r_missing_share_by_session"] = {"min": float(g.min()), "max": float(g.max()),
                                                   "sessions_all_missing": int((g == 1).sum()), "sessions_mixed": int(((g > 0) & (g < 1)).sum())}
    return out


def sec_perm(T, P, E, a):
    out = {}
    cellid = np.full(len(P), -1)
    for i, (_, pos, _) in enumerate(E.cells):
        cellid[pos] = i
    for nm, feats in (("W1", F_W1), ("W3", GEOD)):
        sc, models = refit(T, P, feats, keep_models=True)
        base = E.summ(sc, full=False)
        res = {}
        for f in feats:
            row = {}
            for how in ("session", "cell"):
                dr, dro, dg = [], [], []
                for seed in ((0,) if how == "session" else (0, 1, 2)):
                    rng = np.random.default_rng(seed)
                    Q = P[feats].copy()
                    v = Q[f].to_numpy(float).copy()
                    if how == "session":
                        for _, ix in P.groupby("date").indices.items():
                            v[ix] = rng.permutation(v[ix])
                    else:
                        for _, pos, _ in E.cells:
                            v[pos] = rng.permutation(v[pos])
                    Q[f] = v
                    s2 = np.empty(len(P))
                    for s, m in models.items():
                        ix = np.flatnonzero((P.fold == s).to_numpy())
                        s2[ix] = m.predict(Q.iloc[ix])
                    r2 = E.summ(s2, full=False)
                    dr.append(base["rho"] - r2["rho"])
                    dro.append(base["rho_o"] - r2["rho_o"])
                    dg.append(base["gap"] - r2["gap"])
                row[how] = {"drop_rho": round(float(np.mean(dr)), 4), "drop_rho_o": round(float(np.mean(dro)), 4),
                            "drop_gap": round(float(np.mean(dg)), 4)}
            res[f] = row
        out[nm] = {"base": short(base), "features": res,
                   "over_0.01_session": [f for f in feats if abs(res[f]["session"]["drop_rho"]) > 0.01],
                   "over_0.01_cell": [f for f in feats if abs(res[f]["cell"]["drop_rho"]) > 0.01]}
    out["fits"] = FITS_DONE["n"]
    return out


def sec_nulls(T, P, E, a):
    out = {}
    for nm, feats, zs, n, col in (("W3", GEOD, False, 20, "s_geo"), ("W1", F_W1, False, 10, "s_w1"), ("W2", F_W1, True, 10, "s_w2")):
        rows = []
        for i in range(n):
            s = refit(T, P, feats, zs=zs, perm_seed=9000 + i)
            r = E.summ(s, full=False)
            rows.append(r)
            print("null", nm, i, r["rho"], r["rho_t"], r["gap"], flush=True)
        real = E.summ(P[col].to_numpy(float), full=False)
        o = {"refits": n}
        for k in ("rho", "rho_o", "gap", "gap_o"):
            v = np.array([r[k] for r in rows])
            o[k] = {"null_mean": round(float(v.mean()), 5), "null_sd": round(float(v.std(ddof=1)), 5), "null_min": round(float(v.min()), 5),
                    "null_max": round(float(v.max()), 5), "real": real[k], "real_rank_of": [int((v >= real[k]).sum()) + 1, n + 1],
                    "null_day_t_abs>=2": int(sum(abs(r[k + "_t"]) >= 2 for r in rows))}
        out[nm] = o
    out["fits"] = FITS_DONE["n"]
    return out


def sec_variants(T, P, E, a):
    """POST-HOC re-fits (counted; decide nothing): stricter decision-time inputs."""
    out = {}
    X = T.copy()
    X["mins_sig"] = (X["sig_ts"].dt.hour * 60 + X["sig_ts"].dt.minute - 570).where(X["sig_ts"].notna(), X["mins_from_open"]).astype(float)
    geo_strict = ["stop_pct_dec", "stop_atr_dec", "tgt_r_dec", "log_price_dec", "spread_bps", "mins_sig", "side"]
    v = {
        "V1 W3 without stop_cost_r (its missing flag is a calendar flag) and with the signal-row clock": geo_strict,
        "V2 W3 without spread_bps and stop_cost_r (no quote-time field at all)": ["stop_pct_dec", "stop_atr_dec", "tgt_r_dec", "log_price_dec", "mins_sig", "side"],
        "V3 W1 without the three running lot counts and the clock (entry-order carriers)":
            [c for c in F_W1 if c not in ("day_lots_before", "setup_lots_today_before", "sym_lots_today_before", "mins_from_open")],
        "V4 W1 without spy_vs_open / spy_vs_0950 (shared tape path)": [c for c in F_W1 if not c.startswith("spy_")],
    }
    for nm, feats in v.items():
        s = refit(T, P, feats, Talt=X)
        out[nm] = {"features": len(feats), **E.summ(s)}
        print(nm, short(out[nm]), flush=True)
    out["fits"] = FITS_DONE["n"]
    return out


def sec_splits(T, P, E, a):
    out = {}
    cols = {"W1": "s_w1", "W2": "s_w2", "W3": "s_geo", "B1": "s_early"}

    def block(mask):
        e = Engine(P, mask)
        if len(e.sessions) < 10:
            return {"sessions": len(e.sessions), "note": "too few eligible sessions"}
        return {k: short(e.summ(P[c].to_numpy(float))) for k, c in cols.items()}

    gy = (P.acct == "graveyard").to_numpy()
    out["graveyard_lots_only"] = block(gy)
    out["non_graveyard_lots_only"] = block(~gy)
    out["graveyard_share_of_covered"] = round(float(gy[np.concatenate([c[1] for c in E.cells])].mean()), 4)
    import hashlib
    h = P["lot_id"].map(lambda s: hashlib.md5(s.encode()).hexdigest())
    keep = (h == h.groupby(P["twin_key"]).transform("min")).to_numpy()
    out["twins_collapsed"] = block(keep)
    out["no_twin_lots_only"] = block((P.twin_n == 1).to_numpy())
    out["first_lot_per_setup_symbol_session"] = block((P.sym_seq == 0).to_numpy())
    nd = P.lot_id.isin(a.get("near_dup_ids", set())).to_numpy()
    out["near_duplicates_dropped"] = {"dropped": int(nd.sum()), **block(~nd)}
    out["multi_part_exits_dropped"] = {"dropped": int((P.has_exit_parts == 1).sum()), **block((P.has_exit_parts == 0).to_numpy())}
    sp = P.exit_reason.isin(["spy_exit", "timestop"]) | P.exit_reason.str.startswith("scaled")
    out["only_stop_target_flatten_exits"] = {"dropped": int(sp.sum()), **block(~sp.to_numpy())}
    mm = P.lot_id.isin(a.get("mfe_missing_ids", set())).to_numpy()
    out["journal_mfe_missing_(reconcile-closed)_dropped"] = {"dropped": int(mm.sum()), **(block(~mm) if mm.sum() else {})}
    out["split_repaired_dropped"] = {"dropped": int((P.split_fix == 1).sum()), **block((P.split_fix == 0).to_numpy())}
    out["no_signal_row_dropped"] = {"dropped": int((P.sig_missing == 1).sum())}
    pre = (P.date < "2026-11-12").to_numpy()
    out["sessions_before_2026-11-12_dropped (re-costed rows)"] = {"dropped": int(pre.sum()), **block(~pre)}
    # exit mix by score: does the top quarter differ by HOW lots exit (descriptive)
    return out


def sec_slip(T, P, E, a):
    """Is the rank skill of the decision-time scores carried by where the fill landed (slip_r, audit-only)?"""
    out = {}
    sl = P["slip_r"].fillna(0).to_numpy(float)
    g = P["r_gross"].to_numpy(float)
    for c in ("s_w1", "s_w2", "s_geo", "s_fill"):
        s = P[c].to_numpy(float)
        out[c] = {"net_given_slip_r": partial(E, s, sl), "gross_given_slip_r": partial(E, s, sl, g),
                  "net_given_spread_bps": partial(E, s, P["spread_bps"].fillna(0).to_numpy(float)),
                  "net_given_stop_pct_dec": partial(E, s, P["stop_pct_dec"].to_numpy(float)),
                  "net_given_atr_pct_prior": partial(E, s, P["atr_pct_prior"].fillna(0).to_numpy(float))}
    # R measured from the decision reference price instead of the fill (takes the fill's luck out of the outcome)
    ref = P["ref_price"].where(P["ref_price"].notna(), P["entry"])
    r_ref = (P["side"] * (P["exit"] - ref) / (ref - P["stop"]).abs()).replace([np.inf, -np.inf], np.nan)
    ok = r_ref.notna() & (P["has_exit_parts"] == 0)
    out["r_from_reference_price_gross"] = {"lots_ok": int(ok.sum()), "note": "single-part exits; other lots keep r_gross"}
    y2 = np.where(ok, r_ref.clip(-10, 10), g)
    for c in ("s_w1", "s_w2", "s_geo", "s_fill", "s_early"):
        out["r_from_reference_price_gross"][c] = short(E.summ(P[c].to_numpy(float), y2))
    for nm, col, sign in (("spread_bps (low = top)", "spread_bps", -1), ("stop_pct_dec (high = top)", "stop_pct_dec", 1),
                          ("atr_pct_prior (high = top)", "atr_pct_prior", 1)):
        x = sign * P[col].fillna(P[col].median()).to_numpy(float)
        out[nm] = {"net": short(E.summ(x, full=False)), "gross": short(E.summ(x, g, full=False)),
                   "gross_from_reference": short(E.summ(x, y2, full=False))}
    return out


def sec_tape(T, P, E, a):
    """POST-HOC re-fits (counted; decide nothing): the primaries without the two side x SPY path columns, paired
    against the stored geometry control W3. Inside a (setup, session) cell every lot shares one SPY path, so a lot
    entered while SPY is stretched in its favour has, against its cell-mates, less of that path left."""
    out = {}
    no_spy = [c for c in F_W1 if not c.startswith("spy_")]
    w3 = E.run(P["s_geo"].to_numpy(float))
    for nm, zs in (("W1 without spy_vs_open / spy_vs_0950", False), ("W2 without spy_vs_open / spy_vs_0950", True)):
        s = refit(T, P, no_spy, zs=zs)
        S = E.run(s)
        o = E.summ(s)
        o["one_sided_p_rho"] = float(stats.t.sf(o["rho_t"], len(S) - 1))
        for c in ("rho", "rho_o", "gap", "gap_o"):
            d = (S[c] - w3[c]).to_numpy()
            o["minus_W3_" + c] = [round(float(d.mean()), 5), round(tstat(d), 2)]
        e2 = Engine(P, (P.acct != "graveyard").to_numpy())
        o["non_graveyard_lots"] = short(e2.summ(s, full=False))
        import hashlib
        h = P["lot_id"].map(lambda x: hashlib.md5(x.encode()).hexdigest())
        e3 = Engine(P, (h == h.groupby(P["twin_key"]).transform("min")).to_numpy())
        o["twins_collapsed"] = short(e3.summ(s, full=False))
        top = np.zeros(len(P), bool)
        tie = P["tie"].to_numpy(float)
        for _, pos, _ in E.cells:
            k = max(1, int(np.floor(len(pos) / 4 + 0.5)))
            top[pos[np.lexsort((tie[pos], -s[pos]))[:k]]] = True
        o["top_group"] = robust(P[top])
        out[nm] = o
        print(nm, short(o), o["minus_W3_rho"], o["minus_W3_gap"], flush=True)
    # the fault itself, no fit: side x SPY drift as a score inside cells, and what it does to the stored scores
    for c in ("spy_vs_0950", "spy_vs_open"):
        x = P[c].fillna(0).to_numpy(float)
        out[c + "_as_score"] = short(E.summ(x, full=False))
        for sc in ("s_w1", "s_w2", "s_geo", "s_state"):
            out[f"{sc}_given_{c}"] = partial(E, P[sc].to_numpy(float), x)
    out["fits"] = FITS_DONE["n"]
    return out


SECTIONS = {"tape": sec_tape, "slip": sec_slip, "repro": sec_repro, "folds": sec_folds, "journal": sec_journal, "pit": sec_pit, "missing": sec_missing,
            "perm": sec_perm, "nulls": sec_nulls, "variants": sec_variants, "splits": sec_splits}


def main():
    jdir, cache, ds, scores, outd = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5])
    want = sys.argv[6:] or list(SECTIONS)
    outd.mkdir(parents=True, exist_ok=True)
    T, P = load(ds, scores)
    E = Engine(P)
    assert len(E.cells) == 1576 and E.lots == 31301 and len(E.sessions) == 36
    a = {"jdir": jdir, "cache": cache}
    if "splits" in want and "journal" not in want:
        want = ["journal"] + want
    for nm in want:
        res = SECTIONS[nm](T, P, E, a)
        (outd / f"{nm}.json").write_text(json.dumps(res, indent=1, default=str))
        print("==", nm, "done; fits so far", FITS_DONE["n"], flush=True)


if __name__ == "__main__":
    main()
