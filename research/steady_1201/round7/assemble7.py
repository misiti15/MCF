"""ROUND 7 assembly (called by build7.py, in memory): cross-asset stock features, Hunch pooled-logistic guess, K6,
C20sim / TOP30sim, compass x beta, then cross-sectional percentile ranks (uint8) per (date, decision time) and the
unranked market context. Writes $R7DATA/<split>_rows.parquet and out/features.json (feature -> group).
Point in time: betas use daily returns of the 60 sessions BEFORE the row's date; Hunch is refit every 20 sessions on
the 120 sessions before the block it predicts; C20sim / TOP30sim use setup outcomes of the 60 sessions before the date;
K6 is standardised with FIT-only statistics (out/k6_stats.json, written by the FIT build).
Educational only - not financial advice."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
K6COEF = {"gap": 0.029, "rvol": 0.258, "rng": 0.443, "mv": -0.224, "idio": 0.152, "pdr": 0.091, "dv": -0.085, "atrp": 0.044}
XA = ["SPY", "QQQ", "IWM", "VXX", "TLT", "GLD", "HYG", "UUP"]
HUNCH_TOD = [(30, 60), (61, 150), (151, 270), (271, 330), (331, 390)]


def betas(daily, stocks, smap, dates):
    """60-session beta of each stock's daily close-to-close return to X, using sessions strictly before each date."""
    R = daily.sort_index().pct_change().clip(-0.5, 0.5)
    out = {}
    for x in XA + ["SEC"]:
        b = {}
        for s in stocks:
            if s not in R:
                continue
            xs = smap.get(s) if x == "SEC" else x
            if xs not in R:
                continue
            y, z = R[s], R[xs]
            cov = y.rolling(60, min_periods=40).cov(z); var = z.rolling(60, min_periods=40).var()
            b[s] = (cov / var).shift(1)
        out[x] = pd.DataFrame(b)
    return out, R


def hunch_guess(htr, dec, dates_sorted):
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    from mcf.hunch.data import FEATURES as FE
    def todd(t):
        return np.stack([(t >= a) & (t <= b) for a, b in HUNCH_TOD], 1).astype(float)
    di = {d: i for i, d in enumerate(dates_sorted)}
    htr = htr.assign(_i=htr.date.map(di)); dec = dec.assign(_i=dec.date.map(di))
    p = np.full(len(dec), np.nan)
    for s0 in range(10, len(dates_sorted), 20):
        tr = htr[(htr._i >= s0 - 120) & (htr._i < s0)].dropna()
        te = (dec._i >= s0) & (dec._i < s0 + 20)
        if len(tr) < 5000 or not te.any():
            continue
        Xtr = np.c_[tr[FE].to_numpy(float), todd(tr.tod.to_numpy())]
        sc = StandardScaler().fit(Xtr)
        m = LogisticRegression(C=1.0, max_iter=300).fit(sc.transform(Xtr), tr.yup.to_numpy())
        Xte = dec.loc[te, FE].to_numpy(float)
        ok = np.isfinite(Xte).all(1)
        q = np.full(te.sum(), np.nan)
        if ok.any():
            q[ok] = m.predict_proba(sc.transform(np.c_[Xte[ok], todd(dec.loc[te, "tod"].to_numpy()[ok])]))[:, 1]
        p[te.to_numpy()] = q
    return p


def c20sim(recs, mods, dates_sorted, W=60):
    """C20 board score per setup and date from the simulated first-signal outcomes of the W prior sessions."""
    rows = []
    for sym, rd, rk in recs:
        if len(rk):
            rows.append(pd.DataFrame({"date": rd, "si": rk[:, 0].astype(int), "tod": rk[:, 1], "r": rk[:, 2], "sym": sym}))
    T = pd.concat(rows, ignore_index=True).dropna(subset=["r"])
    T = T.sort_values(["si", "date", "tod", "sym"])
    T["ord"] = T.groupby(["si", "date"]).cumcount()
    T = T[T.ord < 20]
    agg = T.groupby(["si", "date"]).agg(r20=("r", "sum"), n20=("r", "size")).reset_index()
    di = {d: i for i, d in enumerate(dates_sorted)}
    nd = len(dates_sorted); ns = len(mods)
    Rm = np.zeros((nd, ns)); Nm = np.zeros((nd, ns))
    ii = agg.date.map(di).to_numpy()
    Rm[ii, agg.si.to_numpy()] = agg.r20.to_numpy(); Nm[ii, agg.si.to_numpy()] = agg.n20.to_numpy()
    cR = np.cumsum(np.r_[np.zeros((1, ns)), Rm], 0); cN = np.cumsum(np.r_[np.zeros((1, ns)), Nm], 0)
    i = np.arange(nd); lo = np.maximum(0, i - W)
    sR = cR[i] - cR[lo]; sN = cN[i] - cN[lo]            # sessions lo..i-1 (strictly before date i)
    C20 = sR / (sN + 20)
    C20[i < 20] = np.nan
    gy = np.array([m["group"] == "GY" for m in mods])
    top = np.zeros((nd, ns), bool)
    for d in range(nd):
        if d < 20:
            continue
        sc = np.where(~gy & (sN[d] >= 20), C20[d], -np.inf)
        o = np.argsort(-sc)[:30]
        top[d, o[np.isfinite(sc[o])]] = True
    return C20, top


def xs_rank(df, cols, key):
    """cross-sectional percentile rank (average ties) per key group -> uint8 (0..254), 255 = missing."""
    out = {}
    g = df.groupby(key, sort=False)
    for c in cols:
        r = g[c].rank(pct=True, method="average").to_numpy()
        out[c] = np.where(np.isfinite(r), np.floor(r * 254.999), 255).astype(np.uint8)
    return pd.DataFrame(out)


def assemble(split, lab, feat, recs, htr, daily_all, CMP, LC, ctx, OUTD):
    import build7 as B
    smap = B.SMAP
    df = pd.concat([lab, feat.astype(np.float32)], axis=1)
    del feat
    df["sec"] = df.sym.map(smap)
    dates = sorted(df.date.unique())
    # ---- market context (unranked)
    C = {}
    for s in ("SPY", "QQQ", "IWM", "DIA"):
        for k in ("o", "d", "30", "vw", "lvl", "atr"):
            C[f"cx_{s}_{k}"] = ctx[f"{s}_{k}"]
    for s in ("VXX", "UVXY", "TLT", "GLD", "HYG", "UUP"):
        for k in ("o", "d", "30", "lvl"):
            C[f"cx_{s}_{k}"] = ctx[f"{s}_{k}"]
    for s in B.U["sectors"]:
        C[f"cx_{s}_o"] = ctx[f"{s}_o"]
    C["daytype"] = ctx["daytype"]
    CX = pd.DataFrame(C).reset_index()
    cm = CMP.copy()
    lcd = LC.groupby("date")[["spy_prng", "disp_prev", "spy_r20"]].first().reset_index()
    CX = CX.merge(cm, on=["date", "t"], how="left").merge(lcd, on="date", how="left")
    CX = CX.rename(columns={"spy_prng": "cx_spy_prng", "disp_prev": "cx_disp_prev", "spy_r20": "cx_spy_r20"})
    df = df.merge(CX, on=["date", "t"], how="left")
    key = [df.date, df.t]
    gb = df.groupby(["date", "t"])
    df["cx_br_vwap"] = gb.r4_vwd.transform(lambda x: (x > 0).mean())
    df["cx_br_up"] = gb.r4_r_day.transform(lambda x: (x > 0).mean())
    df["cx_br_r30"] = gb.r4_r30.transform("mean")
    df["cx_br_disp"] = gb.r4_r_open.transform("std")
    df["cx_br_hilo"] = gb.r4_at_hi.transform("mean") - gb.r4_at_lo.transform("mean")
    df["cx_br_rsi"] = gb.m5_rsi14.transform(lambda x: (x > 50).mean())
    df["cx_br_d50"] = gb.d1_sma50.transform(lambda x: (x > 0).mean())
    # ---- XA stock-level
    atr = df.atr_pct.astype(float)
    ropen = df.r4_r_open * atr                                  # % from the open
    sec_o = np.full(len(df), np.nan)
    for e in B.U["sectors"]:
        m = (df.sec == e).to_numpy()
        sec_o[m] = df.loc[m, f"cx_{e}_o"].to_numpy()
    X = {}
    X["xa_sec_o"] = sec_o
    X["xa_rs_sec_o"] = (ropen - sec_o) / atr
    X["xa_rs_spy_o"] = (ropen - df.cx_SPY_o) / atr
    X["xa_secdir_lead"] = sec_o - df.cx_SPY_o                    # SECDIR-1130 lead (sector ETF - SPY from the open)
    srank = df[[f"cx_{e}_o" for e in B.U["sectors"]]].rank(axis=1, pct=True)
    X["xa_sec_rank"] = np.array([srank.iat[i, B.U["sectors"].index(s)] if isinstance(s, str) and s in B.U["sectors"] else np.nan
                                 for i, s in enumerate(df.sec.to_numpy())])
    D = pd.DataFrame(daily_all)
    D.index = D.index.astype(str)
    Rd = D.sort_index().pct_change()
    lead1 = {e: (Rd[e] - Rd["SPY"]).shift(0) for e in B.U["sectors"] if e in Rd}   # day d-1's lead is known on day d
    pl = np.full(len(df), np.nan)
    prev_date = pd.Series(dates).shift(1)
    pmap = dict(zip(dates, prev_date))
    pd_ = df.date.map(pmap)
    for e, s in lead1.items():
        m = (df.sec == e).to_numpy()
        pl[m] = s.reindex(pd_[m]).to_numpy() * 100
    X["xa_secpersist_lead1"] = pl                                 # SECPERSIST-1201 day-1 lead (prior session)
    X["xa_secpersist_both"] = np.sign(pl) * np.sign(X["xa_secdir_lead"]) * np.minimum(np.abs(pl), 3 * np.abs(X["xa_secdir_lead"]))
    BT, _ = betas(D, B.STOCKS, smap, dates)
    for x in XA + ["SEC"]:
        bt = BT[x].stack()
        bt.index.names = ["date", "sym"]
        bv = bt.reindex(pd.MultiIndex.from_arrays([df.date, df.sym])).to_numpy()
        mv = sec_o if x == "SEC" else df[f"cx_{x}_o"].to_numpy()
        X[f"xa_beta_{x}"] = bv
        X[f"xa_bmove_{x}"] = bv * mv / atr
        X[f"xa_resid_{x}"] = (ropen - bv * mv) / atr
    X["xa_peer_o"] = (df.r4_r_open - df.groupby(["date", "t", "sec"]).r4_r_open.transform("mean")).to_numpy()
    X["xa_peer_30"] = (df.r4_r30 - df.groupby(["date", "t", "sec"]).r4_r30.transform("mean")).to_numpy()
    X["xa_vxx_corr"] = X["xa_beta_VXX"] * df.cx_VXX_30.to_numpy() / atr
    for k, a in X.items():
        df[k] = np.asarray(a, float)
    # ---- MCF: Hunch guess
    hu = df[["date", "t"] + [c for c in df.columns if c.startswith("hu_")]].copy()
    hu.columns = ["date", "t"] + [c[3:] for c in hu.columns[2:]]
    htr = htr.copy(); htr["tod"] = htr.tod.astype(float)
    alld = sorted(set(htr.date.unique()) | set(dates))
    df["mcf_hunch_p"] = hunch_guess(htr, hu, alld)
    # ---- MCF: K6
    stp = HERE / "out/k6_stats.json"
    k6 = pd.DataFrame({k: df[f"k6in_{k}"] for k in ("gap", "rvol", "rng", "mv", "pdr", "dv", "atrp", "r20")})
    k6["idio"] = (k6.r20 - df["cx_spy_r20"]).abs() / k6.atrp
    F8 = ["gap", "rvol", "rng", "mv", "idio", "pdr", "dv", "atrp"]
    Z = np.column_stack([np.log1p(k6[f].clip(lower=0)) if f != "dv" else k6[f] for f in F8])
    if split == "FIT":
        json.dump({"mu": np.nanmean(Z, 0).tolist(), "sd": np.nanstd(Z, 0).tolist(), "feats": F8}, open(stp, "w"))
    st = json.load(open(stp))
    Z = (Z - np.array(st["mu"])) / np.array(st["sd"])
    df["mcf_k6"] = Z @ np.array([K6COEF[f] for f in F8])
    # ---- MCF: setup signal aggregates, C20sim, TOP30sim
    mods = B.SS.load_modules(B.SS.registry())
    for g_ in ("ACTIVE", "GEN", "GY"):
        for w in ("n30", "day"):
            L_, S_ = df[f"ss_{g_}_L_{w}"], df[f"ss_{g_}_S_{w}"]
            df[f"ss_{g_}_net_{w}"] = L_ - S_
            df[f"ss_{g_}_agree_{w}"] = np.where(L_ + S_ > 0, (L_ - S_) / (L_ + S_), 0.0)
    dall = sorted(set(dates).union(*[set(r[1]) for r in recs]))
    C20, top = c20sim(recs, mods, dall)
    di = {d: i for i, d in enumerate(dall)}
    side = np.array([m.get("side", 0) for m in mods], float)
    rr = []
    for sym, rd, rk in recs:
        if len(rk):
            rr.append(pd.DataFrame({"sym": sym, "date": rd, "si": rk[:, 0].astype(int), "tmin": rk[:, 1]}))
    R = pd.concat(rr, ignore_index=True)
    R = R[R.date.isin(di)]
    R["di"] = R.date.map(di)
    R["c20"] = C20[R["di"].to_numpy(), R.si.to_numpy()]
    R["top"] = top[R["di"].to_numpy(), R.si.to_numpy()]
    R["side"] = side[R.si.to_numpy()]
    parts = []
    for t, T in enumerate(B.DMIN):
        x = R[R.tmin <= T]
        a = x.assign(c20w=x.side * np.nan_to_num(x.c20), tL=(x.top & (x.side > 0)).astype(float), tS=(x.top & (x.side < 0)).astype(float)) \
             .groupby(["sym", "date"]).agg(mcf_c20_net=("c20w", "sum"), mcf_top30_L=("tL", "sum"), mcf_top30_S=("tS", "sum")).reset_index()
        a["t"] = t
        parts.append(a)
    A = pd.concat(parts)
    df = df.merge(A, on=["sym", "date", "t"], how="left")
    for c in ("mcf_c20_net", "mcf_top30_L", "mcf_top30_S"):
        df[c] = df[c].fillna(0.0)
    df["mcf_top30_net"] = df.mcf_top30_L - df.mcf_top30_S
    df["mcf_cmp_beta"] = df.cmp_w60 * df.xa_beta_SPY
    df["mcf_cmp_votes_beta"] = df.cmp_votes * df.xa_beta_SPY
    df["mcf_gate1_beta"] = df.cmp_gate1 * df.xa_beta_SPY
    # ---- groups, ranks, save
    drop = [c for c in df.columns if c.startswith("k6in_")]
    df = df.drop(columns=drop)
    labcols = list(lab.columns) + ["sec", "daytype"]
    ctxcols = [c for c in df.columns if c.startswith(("cx_", "cmp_"))]
    stock = [c for c in df.columns if c not in labcols and c not in ctxcols and c not in ("t",)]
    stock = [c for c in stock if df[c].dtype != object]

    def grp(c):
        if c.startswith(("xa_",)):
            return "XA"
        if c.startswith(("hu_", "tu_", "ss_", "mcf_")):
            return "MCF"
        return "LIB"
    meta = {c: grp(c) for c in stock}
    meta.update({c: "CTX" for c in ctxcols})
    json.dump(meta, open(HERE / "out/features.json", "w"), indent=0)
    RK = xs_rank(df, stock, ["date", "t"])
    out = pd.concat([df[labcols].reset_index(drop=True), RK, df[ctxcols].astype(np.float32).reset_index(drop=True)], axis=1)
    out.to_parquet(OUTD / f"{split}_rows.parquet", index=False, compression="zstd")
    print(split, out.shape, out.date.nunique(), "days", len(stock), "stock features", len(ctxcols), "ctx", flush=True)
