"""FIT-only iteration with an internal expanding walk-forward: validation months 2025-05..09, each predicted by a model
trained on all FIT sessions before that month (2024-10 and 2025-03.. onward). Every (model spec x book) evaluated is
appended to out/configs_fit.jsonl and counted. CHECK / T2 are never loaded here.
Usage: python explore.py FIT.parquet SPEC [SPEC ...]   (specs in SPECS below). Educational only - not financial advice."""
import json
import sys
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

import common as C

warnings.filterwarnings("ignore")
LAB = {"y", "ret_bps", "daytype", "date", "sym", "sec", "t"}
CTXF = ["SPY_o", "SPY_d", "SPY_30", "SPY_vw", "QQQ_o", "QQQ_d", "QQQ_30", "QQQ_vw", "IWM_o", "IWM_d", "IWM_30", "IWM_vw",
        "VXX_o", "VXX_30", "VXX_lvl", "UVXY_o", "UVXY_30", "UVXY_lvl", "TLT_o", "TLT_30", "GLD_o", "GLD_30", "HYG_o",
        "HYG_30", "UUP_o", "UUP_30", "br_vwap", "br_up", "br_r30", "br_disp", "br_hilo"]
STOCKF = ["clv1", "rexp1", "ret1", "ret2", "ret5", "intr1", "on1", "intr5", "on5", "gap", "hi20", "lo20", "atr_pct",
          "r_open", "r_day", "r15", "r30", "vwd", "rpos", "drng", "or_w", "or_pos", "upv", "at_hi", "at_lo", "rvol", "sea1",
          "sea10", "sec_o", "sec_30", "sec_vw", "sec_rank", "rs_sec_o", "rs_sec_30", "rs_spy_o", "rs_peer_o", "rs_peer_30",
          "cs_r_open", "cs_r30", "cs_rs_sec_o", "cs_vwd", "cs_gap", "cs_ret5", "cs_intr1", "cs_on1"]
PRIOR = ["clv1", "rexp1", "ret1", "ret2", "ret5", "intr1", "on1", "intr5", "on5", "gap", "hi20", "lo20"]
SMALL = ["on1", "gap", "intr1", "or_w", "rs_sec_30", "rs_peer_30", "r30", "clv1", "ret5", "atr_pct"]
CONS = ["rs_sec_30", "rs_peer_30", "at_hi", "ret1", "drng", "on5", "hi20", "on1", "gap", "or_w", "intr1", "r30", "atr_pct"]
VAL = ["2025-05", "2025-06", "2025-07", "2025-08", "2025-09"]


def target(d, kind):
    y = d.y.clip(-3, 3)
    if kind == "cs":
        return y - y.groupby([d.date, d.t]).transform("mean")
    if kind == "raw":
        return y
    if kind == "csz":                     # cross-sectional z-score
        g = y.groupby([d.date, d.t])
        return (y - g.transform("mean")) / g.transform("std")


SPECS = {
    "hgb_all_pooled": dict(model="hgb", feats=STOCKF + CTXF + ["t"], tgt="cs", per_t=False),
    "hgb_all_pert": dict(model="hgb", feats=STOCKF + CTXF, tgt="cs", per_t=True),
    "hgb_stock_pooled": dict(model="hgb", feats=STOCKF + ["t"], tgt="cs", per_t=False),
    "ridge_stock_pert": dict(model="ridge", feats=STOCKF, tgt="cs", per_t=True),
    "ridge_small_pert": dict(model="ridge", feats=SMALL, tgt="cs", per_t=True),
    "hgb_small_pert": dict(model="hgb", feats=SMALL + ["SPY_o", "VXX_o", "br_up"], tgt="cs", per_t=True),
    "hgb_all_raw_pooled": dict(model="hgb", feats=STOCKF + CTXF + ["t"], tgt="raw", per_t=False),
    "hgb_prior_pooled": dict(model="hgb", feats=PRIOR + ["atr_pct", "t"], tgt="cs", per_t=False),
    "hgb_all_csz_pooled": dict(model="hgb", feats=STOCKF + CTXF + ["t"], tgt="csz", per_t=False, msl=1500, iters=150),
    "ridge_all_csz_pert": dict(model="ridge", feats=STOCKF + CTXF, tgt="csz", per_t=True, alpha=1000.0),
    "ridge_cons_csz_pert": dict(model="ridge", feats=CONS, tgt="csz", per_t=True, alpha=1000.0),
    "hgb_cons_csz_pooled": dict(model="hgb", feats=CONS + ["t", "SPY_o", "VXX_o", "br_up", "br_disp"], tgt="csz", per_t=False, msl=2000, iters=100),
    "net_hgb_all": dict(model="net", feats=STOCKF + CTXF + ["t", "price"]),
    "net_hgb_stock": dict(model="net", feats=STOCKF + ["t", "price"]),
    "hgb_all_csz_pert_shallow": dict(model="hgb", feats=STOCKF + CTXF, tgt="csz", per_t=True, msl=1000, iters=80),
}


def fit_predict(spec, tr, te):
    X, Xt = tr[spec["feats"]].astype(float), te[spec["feats"]].astype(float)
    y = target(tr, spec["tgt"]).to_numpy()
    ok = np.isfinite(y)
    if spec["model"] == "hgb":
        m = HistGradientBoostingRegressor(max_iter=spec.get("iters", 200), learning_rate=0.04, max_leaf_nodes=15,
                                          min_samples_leaf=spec.get("msl", 400), l2_regularization=1.0, random_state=0)
        m.fit(X[ok], y[ok])
        return m.predict(Xt), m
    # ridge on cross-sectional ranks (stock features) / raw standardised (context)
    def prep(Z, ref):
        Z = Z.copy()
        mu, sd = ref.mean(), ref.std().replace(0, 1)
        Z = ((Z - mu) / sd).clip(-4, 4).fillna(0.0)
        return Z
    Xs, Xts = prep(X, X), prep(Xt, X)
    m = Ridge(alpha=spec.get("alpha", 100.0)).fit(Xs[ok], y[ok])
    return m.predict(Xts), m


def net_target(d, side, stop="10"):
    g, k, cL, cS, pc, w = C.trade_table(d, "P", stop, side)
    y = pd.Series(np.clip(g - cL, -2, 3), index=d.index)
    y[d[f"fP_{side}"].to_numpy() < 0] = np.nan
    return y


def oof_net(d, spec):
    """two models (long net R, short net R, passive stop 1.0 fills only); returns (predL, predS)."""
    d["ym"] = d.date.str[:7]
    out = {}
    for side in "LS":
        d["_y"] = net_target(d, side)
        pred = pd.Series(np.nan, index=d.index)
        for vm in VAL:
            tr = d[(d.ym < vm) & d._y.notna()]; te = d[d.ym == vm]
            X = tr[spec["feats"]].astype(float)
            m = HistGradientBoostingRegressor(max_iter=spec.get("iters", 150), learning_rate=0.04, max_leaf_nodes=15,
                                              min_samples_leaf=spec.get("msl", 1000), l2_regularization=1.0, random_state=0)
            m.fit(X, tr._y)
            pred[te.index] = m.predict(te[spec["feats"]].astype(float))
        out[side] = pred
    return out["L"], out["S"]


def oof(d, spec):
    d["ym"] = d.date.str[:7]
    pred = pd.Series(np.nan, index=d.index)
    for vm in VAL:
        tr = d[d.ym < vm]; te = d[d.ym == vm]
        if spec["per_t"]:
            for t in range(5):
                a, b = tr[tr.t == t], te[te.t == t]
                pred[b.index] = fit_predict(spec, a, b)[0]
        else:
            pred[te.index] = fit_predict(spec, tr, te)[0]
    return pred


def log(rec):
    with open("out/configs_fit.jsonl", "a") as f:
        f.write(json.dumps(rec, default=float) + "\n")


def show(name, s):
    keys = ["n", "r", "t", "gross", "cost", "tpd", "green_days", "green_weeks", "pos_months", "sharpe", "r_L", "r_S", "up", "down", "flat"]
    return name + " " + " ".join(f"{k}={s[k]:.3f}" if isinstance(s.get(k), float) else f"{k}={s.get(k)}" for k in keys)


BOOKS = [dict(K=10, mode="P", stop="10", gate=0.03, times=None), dict(K=20, mode="P", stop="10", gate=0.03, times=None),
         dict(K=10, mode="P", stop="10", gate=0.05, times=None), dict(K=20, mode="P", stop="10", gate=0.05, times=None),
         dict(K=10, mode="P", stop="05", gate=0.05, times=None), dict(K=10, mode="M", stop="10", gate=0.05, times=None)] + \
        [dict(K=10, mode="P", stop="10", gate=0.05, times=[t]) for t in range(5)]


if __name__ == "__main__":
    d = pd.read_parquet(sys.argv[1])
    C.no_locked(d.date.unique())
    for name in sys.argv[2:]:
        t0 = time.time()
        spec = SPECS[name]
        if spec["model"] == "net":
            p, ps = oof_net(d, spec)
            v = d[p.notna()].copy(); v["p"] = p[p.notna()]; v["ps"] = ps[p.notna()]
        else:
            p = oof(d, spec)
            v = d[p.notna()].copy(); v["p"] = p[p.notna()]; v["ps"] = -v["p"]
        days = sorted(v.date.unique())
        ic = v.groupby(["date", "t"]).apply(lambda g: g.p.corr(g.y, method="spearman"))
        print(f"== {name}: OOF rows {len(v)}, days {len(days)}, rank-IC mean {ic.mean():.4f} t {ic.mean() / ic.std() * np.sqrt(len(ic)):.2f}"
              f"  by t: " + " ".join(f"{t}:{ic.xs(t, level=1).mean():.3f}" for t in range(5)), flush=True)
        for bk in BOOKS:
            T = C.book(v, v.p.to_numpy(), score_s=v.ps.to_numpy(), **bk)
            s = C.dstats(T, days)
            tag = f"{name}|K{bk['K']}|{bk['mode']}|s{bk['stop']}|g{bk['gate']}|t{bk['times']}"
            print(show(tag, s), flush=True)
            log(dict(cfg=tag, stage="wf", ic=float(ic.mean()), **{k: s.get(k) for k in ("n", "r", "t", "gross", "cost", "green_days", "green_weeks", "sharpe")}))
        v[["date", "t", "sym", "p", "ps"]].to_parquet(f"/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/r4data/oof_{name}.parquet")
        print(f"   ({time.time() - t0:.0f}s)", flush=True)
