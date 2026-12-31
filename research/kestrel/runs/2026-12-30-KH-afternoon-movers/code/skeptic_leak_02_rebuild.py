# Educational only — not financial advice
"""KH-05 leak skeptic, step 2: OWN rebuild of the universe E12(s), the 21 facts, the lists and the forward moves
from the skeptic's own reduce of the raw packs (skeptic_leak_01_reduce.py). Imports nothing from the builder.

Every trailing quantity (prior close, ATR14, ADV20, norms, beta, break hold) is gathered from the name's EARLIER
rows only (explicit index arithmetic i-1 .. i-n on the name's own rows), so this table cannot contain a later
session by construction. Source: bar study on 2-year history bars (to 2026-10-05) and Live session bars (from
2026-10-06). No Alpaca request. Writes <skl>/mine.parquet and <skl>/mine_sessions.csv.

Run: python skeptic_leak_02_rebuild.py --skl /home/user/kh05-scratch/skl
"""
import argparse, glob, json, os

import numpy as np
import pandas as pd
from scipy.stats import rankdata

EXCL = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-02", "2026-12-15", "2026-12-24"}
F9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
F12 = ["rng_am", "rrng_am", "rng_60", "rng_30", "rvol_am", "rvol_60", "vshare_60", "mv_open", "mv_950", "mv_pc",
       "dist_ext", "vwap_dist"]


def block(s):
    if "2025-04-07" <= s <= "2026-05-21":
        return "dev"
    if "2026-06-01" <= s <= "2026-12-23":
        return "holdout"
    if "2025-03-31" <= s <= "2025-04-04":
        return "warmup2"
    if "2026-05-22" <= s <= "2026-05-29":
        return "purge"
    return "warmup1"


def dev_part(s):
    if "2025-04-07" <= s <= "2025-08-29":
        return "fit"
    if "2025-09-02" <= s <= "2025-09-08":
        return "inner_purge"
    if "2025-09-09" <= s <= "2026-05-21":
        return "score"
    return ""


def prior_gather(x, k, n):
    """(rows, n) matrix of the n values before each row on the name's own rows (NaN where there are fewer)."""
    i = np.arange(len(x))[:, None] - np.arange(1, n + 1)[None, :]
    ok = (np.arange(1, n + 1)[None, :] <= k[:, None])
    return np.where(ok, x[np.maximum(i, 0)], np.nan), ok


def prior_mean(x, k, n, need=None, skipna=False):
    g, ok = prior_gather(x, k, n)
    if skipna:
        c = np.isfinite(g).sum(axis=1)
        with np.errstate(all="ignore"):
            m = np.nansum(g, axis=1) / c
        return np.where((k >= n) & (c >= (need or n)), m, np.nan)
    return np.where(k >= n, g.sum(axis=1) / n, np.nan)


def top25(v, sym):
    """Boolean: among finite v, the 25 largest (ties A-Z)."""
    out = np.zeros(len(v), bool)
    ix = np.flatnonzero(np.isfinite(v))
    o = ix[np.lexsort((sym[ix], -v[ix]))][:25]
    out[o] = True
    return out


def pr(v):
    f = np.isfinite(v)
    out = np.full(len(v), 0.5)
    if f.any():
        out[f] = (rankdata(v[f], method="average") - 0.5) / f.sum()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skl", default="/home/user/kh05-scratch/skl")
    ap.add_argument("--dst", default=None, help="where mine.parquet goes (default: --skl)")
    a = ap.parse_args()
    dst = a.dst or a.skl
    os.makedirs(dst, exist_ok=True)
    metas = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(a.skl, "red", "*.json")))]
    st = pd.DataFrame([{"session": m["session"], "spy_bars": m["spy_bars"], "n_late330": m["n_late330"],
                        "n_symbols": m["n_symbols"], "footer_min": m["footer_min"]} for m in metas])
    assert pd.to_datetime(st.footer_min).min() >= pd.Timestamp("2025-03-01", tz="UTC")
    st["good"] = (st.spy_bars >= 385) & (st.n_late330 >= 2000) & ~st.session.isin(EXCL)
    st["gidx"] = np.where(st.good, st.good.cumsum() - 1, -1)
    st["block"] = st.session.map(block)
    st.to_csv(os.path.join(dst, "mine_sessions.csv"), index=False)
    good = st[st.good].session.tolist()
    spy = {m["session"]: (np.array([np.nan if x is None else x for x in m["spy_open"]]),
                          np.array([np.nan if x is None else x for x in m["spy_close"]])) for m in metas}
    d = pd.concat([pd.read_parquet(os.path.join(a.skl, "red", f"{s}.parquet")).assign(session=s, gidx=i)
                   for i, s in enumerate(good)], ignore_index=True)
    d = d.sort_values(["symbol", "gidx"], kind="mergesort").reset_index(drop=True)
    sym = d.symbol.to_numpy().astype(str)
    code = np.unique(sym, return_inverse=True)[1]
    newsym = np.r_[True, code[1:] != code[:-1]]
    start = np.maximum.accumulate(np.where(newsym, np.arange(len(d)), 0))
    k = np.arange(len(d)) - start                      # number of the name's own earlier rows
    g = d.gidx.to_numpy()
    cl, hi, lo, op = (d[c].to_numpy(float) for c in ("d_close", "d_high", "d_low", "d_open"))
    pc = np.where(k >= 1, np.r_[np.nan, cl[:-1]], np.nan)
    pc2 = np.where(k >= 2, np.r_[np.nan, np.nan, cl[:-2]], np.nan)
    with np.errstate(all="ignore"):
        tr = np.fmax(hi - lo, np.fmax(np.abs(hi - pc), np.abs(lo - pc)))
        brk = np.abs(np.log(op / pc)) >= np.log(1.5)
        ogap = np.abs(np.log(op / pc))
    brk = np.where(np.isfinite(pc), brk, False)
    d["prev_close"], d["close_prev2"] = pc, pc2
    d["atr14"] = prior_mean(tr, k, 14)
    d["adv20"] = prior_mean(d.d_dv.to_numpy(float), k, 20)
    d["tr_prev"] = prior_mean(tr, k, 1)
    d["tr5_prev"] = prior_mean(tr, k, 5)
    d["dv_prev"] = prior_mean(d.d_dv.to_numpy(float), k, 1)
    d["vol20_mean20"] = prior_mean(d.vol20.to_numpy(float), k, 20)
    d["low_prev"] = prior_mean(lo, k, 1)
    d["n_daily"] = k
    gp, _ = prior_gather(g.astype(float), k, 20)
    d["span20"] = np.where(k >= 20, g - gp[:, 19], -1)
    d["norm_rng_am"] = prior_mean((d.hi_am - d.lo_am).to_numpy(float), k, 20, need=15, skipna=True)
    d["norm_vol_am"] = prior_mean(d.vol_am.to_numpy(float), k, 20)
    d["norm_vol60"] = prior_mean(d.vol60.to_numpy(float), k, 20)
    # largest overnight open-vs-prior-close jump on the name's prior 14 rows and today (post-hoc basis-break cut)
    og, _ = prior_gather(np.where(np.isfinite(ogap), ogap, 0.0), k, 14)
    d["max_ogap15"] = np.fmax(np.nanmax(og, axis=1), np.where(np.isfinite(ogap), ogap, 0.0))
    # price-break hold: last break on the name's rows up to and including today, by good-session index
    v = np.where(brk, code * 10000 + g, code * 10000 - 5000)
    lastbrk = np.maximum.accumulate(v) - code * 10000
    d["brk_hold"] = (g - lastbrk) <= 14
    # beta: prior 60 good sessions of close-to-close log returns on consecutive good sessions
    nG = len(good)
    us = np.unique(sym)
    P = np.full((nG, len(us)), np.nan)
    P[g, code] = cl
    with np.errstate(all="ignore"):
        R = np.log(P[1:] / P[:-1])
    R = np.vstack([np.full((1, len(us)), np.nan), R])
    x = R[:, int(np.searchsorted(us, "SPY"))]
    B = np.ones((nG, len(us)))
    for i in range(30, nG):
        w0 = max(0, i - 60)
        Y, X = R[w0:i], np.repeat(x[w0:i, None], len(us), axis=1)
        m = np.isfinite(Y) & np.isfinite(X)
        nn = m.sum(axis=0)
        with np.errstate(all="ignore"):
            mx = np.where(m, X, 0).sum(axis=0) / nn
            my = np.where(m, Y, 0).sum(axis=0) / nn
            sxy = np.where(m, (X - mx) * (Y - my), 0).sum(axis=0)
            sxx = np.where(m, (X - mx) ** 2, 0).sum(axis=0)
            b = sxy / sxx
        B[i] = np.where((nn >= 30) & np.isfinite(b), np.clip(b, -3, 4), 1.0)
    d["beta"] = B[g, code]
    # ---- eligibility E12(s)
    d = d[d.gidx >= 20]
    with np.errstate(all="ignore"):
        base = (d.n_daily >= 20) & (d.prev_close >= 5) & (d.atr14 / d.prev_close >= 0.01) & (d.adv20 >= 75e6)
    c950 = (d.n20 >= 15) & d.late5
    c12 = (d.n150 >= 120) & d.late5_12
    funnel = {"base": int(base.sum()), "break_hold": int((base & d.brk_hold).sum()),
              "no_0950_cover": int((base & ~d.brk_hold & ~c950).sum()),
              "kh04_eligible": int((base & ~d.brk_hold & c950).sum()),
              "no_1200_cover": int((base & ~d.brk_hold & c950 & ~c12).sum())}
    u = d[base & ~d.brk_hold & c950 & c12].copy()
    u["split"] = u.session.map(block)
    u["dev_part"] = u.session.map(dev_part)
    u["tier"] = np.where(u.session >= "2026-10-06", "live", "2y")
    u["hist_gap"] = u.span20 != 20
    atr, c = u.atr14, u.c1159
    with np.errstate(all="ignore"):
        u["atr_pct"] = atr / u.prev_close
        u["ladv"] = np.log(u.adv20)
        u["prng"] = u.tr_prev / atr
        u["rr5"] = u.tr5_prev / atr
        u["pdv"] = u.dv_prev / u.adv20
        u["gap"] = (u.o930 - u.prev_close).abs() / atr
        u["or20"] = (u.hi20 - u.lo20) / atr
        u["rvol20"] = np.where(u.vol20_mean20 > 0, u.vol20 / u.vol20_mean20, np.nan)
        u["fo20"] = (u.c950 - u.o930).abs() / atr
        rng = u.hi_am - u.lo_am
        u["rng_am"] = rng / atr
        u["rrng_am"] = np.where(u.norm_rng_am > 0, rng / u.norm_rng_am, np.nan)
        u["rng_60"] = (u.hi60 - u.lo60) / atr
        u["rng_30"] = (u.hi30 - u.lo30) / atr
        u["rvol_am"] = np.where(u.norm_vol_am > 0, u.vol_am / u.norm_vol_am, np.nan)
        u["rvol_60"] = np.where(u.norm_vol60 > 0, u.vol60 / u.norm_vol60, np.nan)
        u["vshare_60"] = np.where(u.vol_am > 0, u.vol60 / u.vol_am, np.nan)
        vwap = np.where(u.vol_am > 0, u.tpv_am / u.vol_am, np.nan)
        u["mv_open"] = (c - u.o930).abs() / atr
        u["mv_950_signed"] = (c - u.c950) / atr
        u["mv_950"] = u.mv_950_signed.abs()
        u["mv_pc"] = (c - u.prev_close).abs() / atr
        u["dist_ext"] = np.minimum(u.hi_am - c, c - u.lo_am) / atr
        u["vwap_dist"] = (c - vwap).abs() / atr
    u["side12"] = np.sign(u.mv_950_signed).fillna(0).astype(int)
    u = u.sort_values(["gidx", "symbol"], kind="mergesort").reset_index(drop=True)
    S = u.symbol.to_numpy().astype(str)
    cols = {f + "_pr": np.zeros(len(u)) for f in F9 + F12}
    lab = {n_: np.zeros(len(u), bool) for n_ in ("y_up", "y_dn", "yp_up", "yp_dn", "am_up", "am_dn", "y5_up", "y5_dn",
                                                 "yo_up", "yo_dn", "wd_up", "wd_dn")}
    A = u.atr14.to_numpy(float)
    raw = {c_: u[c_].to_numpy(float) for c_ in F9 + F12 + ["aft_u", "aft_d", "aftp_u", "aftp_d", "am_u", "am_d",
                                                           "aft5_u", "aft5_d", "aft0o_u", "aft0o_d", "wd_u", "wd_d"]}
    nE = np.zeros(len(u), int)
    for _, ix in u.groupby("gidx", sort=False).indices.items():
        nE[ix] = len(ix)
        for f in F9 + F12:
            cols[f + "_pr"][ix] = pr(raw[f][ix])
        s_, a_ = S[ix], A[ix]
        lab["y_up"][ix] = top25(raw["aft_u"][ix] / a_, s_)
        lab["y_dn"][ix] = top25(raw["aft_d"][ix] / a_, s_)
        lab["yp_up"][ix] = top25(raw["aftp_u"][ix], s_)
        lab["yp_dn"][ix] = top25(raw["aftp_d"][ix], s_)
        lab["am_up"][ix] = top25(raw["am_u"][ix] / a_, s_)
        lab["am_dn"][ix] = top25(raw["am_d"][ix] / a_, s_)
        lab["wd_up"][ix] = top25(raw["wd_u"][ix] / a_, s_)
        lab["wd_dn"][ix] = top25(raw["wd_d"][ix] / a_, s_)
        lab["y5_up"][ix] = top25(raw["aft5_u"][ix] / a_, s_)                    # post-hoc: decisions from 12:05
        lab["y5_dn"][ix] = top25(raw["aft5_d"][ix] / a_, s_)
        lab["yo_up"][ix] = top25(np.fmax(raw["aft0o_u"][ix], raw["aft5_u"][ix]) / a_, s_)   # post-hoc: 12:00 open ref
        lab["yo_dn"][ix] = top25(np.fmax(raw["aft0o_d"][ix], raw["aft5_d"][ix]) / a_, s_)
    for k_, v_ in {**cols, **lab}.items():
        u[k_] = v_
    u["n_E12"] = nE
    u["y"] = u.y_up | u.y_dn
    u["y_pct"] = u.yp_up | u.yp_dn
    u["am_y"] = u.am_up | u.am_dn
    u["y5"] = u.y5_up | u.y5_dn
    u["yo"] = u.yo_up | u.yo_dn
    u["wd_y"] = u.wd_up | u.wd_dn
    u["fresh"] = u.y & ~u.am_y
    u["carried"] = u.y & u.am_y
    u["rng_am_q5"] = np.minimum((u.rng_am_pr * 5).astype(int), 4)
    u["atr_t3"] = np.minimum((u.atr_pct_pr * 3).astype(int), 2)
    # ---- forward move, 12:01 entry to CLOSE, SPY-beta-hedged, ATR units (unsigned)
    me, mx = u.m_e.to_numpy(), u.m_x.to_numpy()
    se, sx = np.full(len(u), np.nan), np.full(len(u), np.nan)
    ses = u.session.to_numpy()
    for i in range(len(u)):
        if me[i] < 0:
            continue
        so, sc = spy[ses[i]]
        v_ = so[me[i]]
        if not np.isfinite(v_):
            j = me[i] - 1
            while j >= 0 and not np.isfinite(sc[j]):
                j -= 1
            v_ = sc[j] if j >= 0 else np.nan
        se[i] = v_
        if mx[i] >= 0:
            j = mx[i]
            while j >= 0 and not np.isfinite(sc[j]):
                j -= 1
            sx[i] = sc[j] if j >= 0 else np.nan
    with np.errstate(all="ignore"):
        lr = np.log(u.p_x.to_numpy(float) / u.p_e.to_numpy(float))
        ls = np.log(sx / se)
    u["validcl"] = np.isfinite(lr) & np.isfinite(ls)
    u["rawcl"] = lr * u.p_e / u.atr14
    u["adjcl"] = (lr - u.beta * ls) * u.p_e / u.atr14
    u.to_parquet(os.path.join(dst, "mine.parquet"), index=False)
    json.dump({"funnel": funnel, "rows_by_split": u.split.value_counts().to_dict(),
               "sessions_good": len(good), "sessions_by_block": st[st.good].block.value_counts().to_dict()},
              open(os.path.join(dst, "mine_counts.json"), "w"), indent=1)
    print(json.dumps(funnel), u.split.value_counts().to_dict(), len(good))


if __name__ == "__main__":
    main()
