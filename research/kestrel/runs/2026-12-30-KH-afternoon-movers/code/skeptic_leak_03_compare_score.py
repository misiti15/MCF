# Educational only — not financial advice
"""KH-05 leak skeptic, step 3: (a) the skeptic's raw-pack rebuild against the builder's universe12.parquet, row by
row; (b) the gated cells A1-A5 and B1 re-scored with the skeptic's own rankers, ranking, matcher and statistics on
the skeptic's own table; (c) the frozen weights against the skeptic's own fit.

Bar study on 2-year history bars and Live session bars; not Live trades, not a 2-year backtest. The holdout was
already scored once (HOLDOUT.md); this is the skeptic's re-computation, not a second look by the scorer.

Run: python skeptic_leak_03_compare_score.py --mine <dir with mine.parquet> --out <run>/skeptic_leak
"""
import argparse, json, math, os

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

DATA = "/home/user/kh05-scratch"
F9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
F12 = ["rng_am", "rrng_am", "rng_60", "rng_30", "rvol_am", "rvol_60", "vshare_60", "mv_open", "mv_950", "mv_pc",
       "dist_ext", "vwap_dist"]
SETS = {"R1200": F9 + F12, "R950": F9, "BCLK": ["atr_pct", "rr5", "ladv"]}


def tstat(x):
    x = np.asarray(x, float)
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else 0.0


def nw(x, L=5):
    x = np.asarray(x, float)
    n = len(x)
    e = x - x.mean()
    v = e @ e / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def summ(name, per, n=None, **kw):
    v = pd.Series(per).dropna().sort_index()
    s = np.sort(v.values)[::-1]
    sg = 1.0 if s.mean() >= 0 else -1.0
    o = np.sort(sg * v.values)[::-1]
    d = dict(cell=name, n=n, sessions=len(v), avg=float(s.mean()), wo_best=float(s[1:].mean()),
             wo_top2=float(s[2:].mean()), best_share=float(s[0] / s.sum()) if s.sum() > 0 else np.nan,
             wo_best_signaware=float(sg * o[1:].mean()), wo_top2_signaware=float(sg * o[2:].mean()),
             day_t=tstat(v.values), carry_t=nw(v.values), pos_days=float((v > 0).mean()))
    d.update(kw)
    return d


def fit(df, feats, ycol):
    m = LogisticRegression(C=1.0, max_iter=5000, tol=1e-10)
    X = df[[f + "_pr" for f in feats]].to_numpy(float)
    m.fit(X, df[ycol].to_numpy(int))
    return m


def ranks(df, score):
    """0-based rank within session, best first, ties A-Z."""
    o = np.lexsort((df.symbol.to_numpy().astype(str), -np.asarray(score, float), df.session.to_numpy().astype(str)))
    r = np.empty(len(df), int)
    ses = df.session.to_numpy().astype(str)[o]
    first = np.r_[True, ses[1:] != ses[:-1]]
    pos = np.arange(len(df)) - np.maximum.accumulate(np.where(first, np.arange(len(df)), 0))
    r[o] = pos
    return r


def rec(df, rk, ycol, K=50, within=None):
    y = df[ycol].to_numpy(bool)
    if within is not None:
        y = y & df[within].to_numpy(bool)
    tot = pd.Series(y.astype(float)).groupby(df.session.to_numpy()).sum()
    hit = pd.Series((y & (rk < K)).astype(float)).groupby(df.session.to_numpy()).sum()
    return 100 * hit / tot.where(tot > 0), tot


def controls(df, top):
    """B1: per event (top 50, valid, side != 0) the 5 nearest by |mv_950| among valid names outside the top 50 in
    the same session x rng_am quintile x ATR tercile (ties A-Z). Returns per-event frame."""
    out = []
    df = df.assign(_top=top)
    for (s, q, t3), g in df[df.validcl & (df.p_e > 0)].groupby(["session", "rng_am_q5", "atr_t3"], sort=False):
        ev = g[g._top & (g.side12 != 0)]
        pool = g[~g._top].sort_values("symbol", kind="mergesort")
        if not len(ev) or not len(pool):
            continue
        pm, pa, pr_ = pool.mv_950.to_numpy(), pool.adjcl.to_numpy(), pool.rawcl.to_numpy()
        for r in ev.itertuples():
            dd = np.abs(pm - r.mv_950)
            j = np.argsort(dd, kind="stable")[:5]
            out.append((s, r.symbol, r.tier, r.side12, r.side12 * r.adjcl, r.side12 * r.rawcl,
                        r.side12 * pa[j].mean(), len(j), r.m_e))
    e = pd.DataFrame(out, columns=["session", "symbol", "tier", "side", "own_adj", "own_raw", "ctl_adj", "n_ctl", "m_e"])
    e["e"] = e.own_adj - e.ctl_adj
    return e


def score(df, M, label):
    rows, per = [], {}
    rk = {k: ranks(df, M["y"][k].decision_function(df[[f + "_pr" for f in SETS[k]]].to_numpy(float))) for k in SETS}
    rk["BMOV"] = ranks(df, df.rng_am.to_numpy(float))
    R = {k: rec(df, rk[k], "y")[0] for k in rk}
    n = len(df)
    for cell, a_, b_ in (("A1", "R1200", "R950"), ("A2", "R1200", "BMOV"), ("A3", "R1200", "BCLK")):
        rows.append(summ(cell, R[a_] - R[b_], n, lhs=float(R[a_].mean()), rhs=float(R[b_].mean()), block=label))
        per[cell] = R[a_] - R[b_]
    rp = {k: ranks(df, M["y_pct"][k].decision_function(df[[f + "_pr" for f in SETS[k]]].to_numpy(float)))
          for k in ("R1200", "R950")}
    p12, p95 = rec(df, rp["R1200"], "y_pct")[0], rec(df, rp["R950"], "y_pct")[0]
    rows.append(summ("A4", p12 - p95, n, lhs=float(p12.mean()), rhs=float(p95.mean()), block=label))
    f12, ft = rec(df, rk["R1200"], "y", within="fresh")
    f95, _ = rec(df, rk["R950"], "y", within="fresh")
    ok = ft >= 5
    rows.append(summ("A5", (f12 - f95)[ok], int(df.fresh.sum()), lhs=float(f12[ok].mean()), rhs=float(f95[ok].mean()),
                     block=label))
    per["A4"], per["A5"] = p12 - p95, (f12 - f95)[ok]
    ev = controls(df, rk["R1200"] < 50)
    b = ev.groupby("session").e.mean()
    rows.append(summ("B1", b, len(ev), block=label, entries_before_1201=int((ev.m_e < 151).sum()),
                     top50_rows=int((rk["R1200"] < 50).sum())))
    per["B1"] = b
    for k in ("R1200", "R950", "BMOV", "BCLK"):
        per["recall50_" + k] = R[k]
    return rows, per, rk, ev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mine", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    u = pd.read_parquet(os.path.join(a.mine, "mine.parquet"))
    u["session"] = u.session.astype(str)
    # ------------------------------------------------------------------ (a) against the builder's table
    cmp_cols = (["session", "symbol", "split", "y", "y_up", "y_dn", "y_pct", "am_y", "fresh", "carried", "wd_y",
                 "side12", "validcl", "adjcl", "rawcl", "atr14", "adv20", "beta", "prev_close", "c1159", "p_e", "m_e",
                 "norm_rng_am", "norm_vol_am", "norm_vol60", "rng_am_q5", "atr_t3", "hist_gap", "n_E12", "tier"]
                + F9 + F12 + [f + "_pr" for f in F9 + F12])
    b = pd.read_parquet(os.path.join(DATA, "universe12.parquet"), columns=cmp_cols)
    b["session"] = b.session.astype(str)
    j = u.merge(b, on=["session", "symbol"], how="outer", suffixes=("", "_b"), indicator=True)
    res = {"rows_mine": int(len(u)), "rows_builder": int(len(b)), "only_mine": int((j._merge == "left_only").sum()),
           "only_builder": int((j._merge == "right_only").sum())}
    both = j[j._merge == "both"]
    disc = {}
    for c in ("y", "y_up", "y_dn", "y_pct", "am_y", "fresh", "carried", "wd_y", "side12", "validcl", "rng_am_q5",
              "atr_t3", "hist_gap", "n_E12", "m_e", "split", "tier"):
        disc[c] = int((both[c].to_numpy() != both[c + "_b"].to_numpy()).sum())
    res["mismatched_cells_discrete"] = disc
    cont = {}
    for c in (["adjcl", "rawcl", "atr14", "adv20", "beta", "prev_close", "c1159", "p_e", "norm_rng_am", "norm_vol_am",
               "norm_vol60"] + F9 + F12 + [f + "_pr" for f in F9 + F12]):
        x, y_ = both[c].to_numpy(float), both[c + "_b"].to_numpy(float)
        nanmis = int((np.isfinite(x) != np.isfinite(y_)).sum())
        f = np.isfinite(x) & np.isfinite(y_)
        rel = np.abs(x[f] - y_[f]) / np.maximum(1e-12, np.maximum(np.abs(x[f]), np.abs(y_[f])))
        cont[c] = {"nan_mismatch": nanmis, "max_rel_diff": float(rel.max()) if len(rel) else 0.0,
                   "cells_rel_gt_1e-9": int((rel > 1e-9).sum())}
    res["continuous"] = cont
    res["worst_continuous_rel_diff"] = max(v["max_rel_diff"] for v in cont.values())
    res["total_nan_mismatch"] = sum(v["nan_mismatch"] for v in cont.values())
    json.dump(res, open(os.path.join(a.out, "01_rebuild_vs_builder.json"), "w"), indent=1)
    print("rows", res["rows_mine"], res["rows_builder"], "only", res["only_mine"], res["only_builder"])
    print("discrete mismatches", disc)
    print("worst rel diff", res["worst_continuous_rel_diff"], "nan mismatches", res["total_nan_mismatch"])
    # ------------------------------------------------------------------ (b) own fits and own scoring
    dev, hold = u[u.split == "dev"], u[u.split == "holdout"].copy()
    fitp, scp = dev[dev.dev_part == "fit"], dev[dev.dev_part == "score"].copy()
    M_dev = {yc: {k: fit(fitp, SETS[k], yc) for k in (SETS if yc == "y" else ("R1200", "R950"))} for yc in ("y", "y_pct")}
    M_all = {yc: {k: fit(dev, SETS[k], yc) for k in (SETS if yc == "y" else ("R1200", "R950"))} for yc in ("y", "y_pct")}
    fz = json.load(open(os.path.join(os.path.dirname(a.out.rstrip("/")), "frozen", "ranker_coefs.json")))
    cd = {}
    try:
        node = fz.get("holdout", fz)
        for setname, yc in (("main", "y"), ("pct", "y_pct")):
            for k, m in M_all[yc].items():
                fr = node[setname][k]
                mine = np.r_[m.intercept_[0], m.coef_[0]]
                theirs = np.r_[fr["intercept"], [fr["coef"][f + "_pr"] for f in SETS[k]]]
                cd[f"{setname}/{k}"] = float(np.abs(mine - theirs).max())
    except Exception as e:  # layout of the frozen file differs: report, do not guess
        cd = {"error": repr(e), "top_keys": list(fz.keys())[:10]}
    print("frozen weights vs own fit, max abs diff:", cd)
    rows_d, per_d, _, _ = score(scp, M_dev, "DEV-score (own DEV-fit rankers)")
    rows_h, per_h, rk_h, ev_h = score(hold, M_all, "HOLDOUT (own all-DEV rankers)")
    tiers = hold.drop_duplicates("session").set_index("session").tier
    extra = []
    for t_ in ("2y", "live"):
        for cell in ("A1", "A2", "A3", "A4", "A5", "B1"):
            x = per_h[cell]
            extra.append(summ(cell, x[tiers.reindex(x.index).values == t_], None, block=f"HOLDOUT tier {t_}"))
    tab = pd.DataFrame(rows_d + rows_h + extra)
    # the scorer's published numbers beside mine
    hs = pd.read_csv(os.path.join(os.path.dirname(a.out.rstrip("/")), "holdout", "holdout_scores.csv"), comment="#")
    pub = hs.set_index("cell").avg.to_dict()
    tab["published_holdout_avg"] = [pub.get(c) if b_.startswith("HOLDOUT (") else np.nan for c, b_ in zip(tab.cell, tab.block)]
    tab.to_csv(os.path.join(a.out, "02_cells_rebuilt.csv"), index=False)
    pd.DataFrame(per_h).to_csv(os.path.join(a.out, "02_holdout_per_session_rebuilt.csv"))
    json.dump({"frozen_vs_own_fit_max_abs_diff": cd}, open(os.path.join(a.out, "02_frozen_weights_check.json"), "w"), indent=1)
    pd.set_option("display.width", 250)
    print(tab[["cell", "block", "n", "sessions", "avg", "published_holdout_avg", "wo_best", "wo_top2", "best_share",
               "day_t", "carry_t", "pos_days"]].round(4).to_string())
    hold["rk_R1200"], hold["rk_R950"], hold["rk_BMOV"] = rk_h["R1200"], rk_h["R950"], rk_h["BMOV"]
    hold.to_parquet(os.path.join(a.mine, "mine_holdout_ranked.parquet"), index=False)


if __name__ == "__main__":
    main()
