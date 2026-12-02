"""Part A - descriptive move map (no strategy claims).
1. Break-even underlying move (10:00 -> 15:30) for a long option bought at market at 10:00 and sold at market at
   15:30, by name x DTE bucket x target delta, from the MAP trades (real option bars, costs in): the favourable move
   at which a quadratic fit of net return on move crosses zero (fit on trades without model fallback).
2. How often that move happens: share of name-days whose NBBO-mid move 10:00 -> 15:30 reaches the break-even
   upward (calls) / downward (puts) / either way; and the share whose best excursion (1-minute highs/lows) reaches it.
3. Predictability at 09:45-12:00: target = mid move from the decision time to 15:30 >= k x ATR14 in a direction,
   k = the name's FIT break-even of the reference contract (0.5 delta, 3-7 DTE) in ATR units (frozen from FIT).
   Hit rate and lift over the base rate for pre-listed feature buckets.
    python partA.py SPLIT [--kfile partA_k.json] -> out/partA_SPLIT.json + printed tables
Educational only - not financial advice."""
import json
import sys
import numpy as np
import pandas as pd
import idlib as L
import stats as ST

OUT = L.HERE / "out"; OUT.mkdir(exist_ok=True)
GMARKS = [15, 30, 60, 90, 120, 150]


def pav(y):
    """isotonic (non-decreasing) fit by pool-adjacent-violators."""
    v, w, idx = [], [], []
    for i, yi in enumerate(y):
        v.append(float(yi)); w.append(1.0); idx.append([i])
        while len(v) > 1 and v[-2] > v[-1]:
            nv = (v[-2] * w[-2] + v[-1] * w[-1]) / (w[-2] + w[-1])
            v[-2:] = [nv]; w[-2:] = [w[-2] + w[-1]]; idx[-2:] = [idx[-2] + idx[-1]]
    out = np.empty(len(y))
    for vv, ii in zip(v, idx):
        out[ii] = vv
    return out


def breakeven(T):
    """T: MAP trades (MKT, no fallback on T1530) -> per name x DTE x delta: the favourable underlying move (in ATR14
    units and in %) at which the isotonic fit of net return on move first reaches 0."""
    rows = []
    for (n, b, dl), g in T.groupby(["name", "dte_b", "dl"]):
        if len(g) < 30:
            continue
        x = (g.mv1530 / g.atrp).to_numpy(float); y = g.T1530.to_numpy(float)
        o = np.argsort(x); x, y = x[o], y[o]
        f = pav(y)
        # block centres and values of the isotonic fit; BE = linear interpolation of the zero crossing
        blk = pd.DataFrame({"x": x, "f": f}).groupby("f", sort=True).x.median()
        vals, cen = blk.index.to_numpy(), blk.to_numpy()
        be_atr = float(np.interp(0.0, vals, cen)) if (vals.min() < 0 < vals.max()) else np.nan
        atrp = float(g.atrp.median())
        rows.append((n, b, dl, len(g), be_atr * atrp, be_atr, float((y > 0).mean()), float(y.mean()),
                     float(np.interp(0.0, x, f))))
    return pd.DataFrame(rows, columns=["name", "dte_b", "dl", "n", "be", "be_atr", "win", "mean_ret", "ret_at_0"])


def feature_buckets(F):
    """directional (+1 / -1 / 0) and magnitude (bool) feature columns at each decision row."""
    X = pd.DataFrame(index=F.index)
    X["gap_cont"] = np.where(F.gap_atr > 0.3, 1, np.where(F.gap_atr < -0.3, -1, 0))
    X["orb15"] = F.orb15
    X["vwap_side"] = np.sign(F.vwz).astype(int)
    X["ret_open_z1"] = np.where(F.z_ret > 1, 1, np.where(F.z_ret < -1, -1, 0))
    X["rs_z1"] = np.where(F.z_rs > 1, 1, np.where(F.z_rs < -1, -1, 0))
    X["compass_spy03"] = np.where(F.spy_o > 0.003, 1, np.where(F.spy_o < -0.003, -1, 0))
    agree = (F.orb15 != 0) & (np.sign(F.z_ret) == F.orb15) & (np.sign(F.vwz) == F.orb15) & \
        ((F.name == "SPY") | (np.sign(F.z_rs.fillna(0)) == F.orb15))
    X["mom4_agree"] = np.where(agree, F.orb15, 0)
    X["gap_fade"] = -X.gap_cont
    M = pd.DataFrame(index=F.index)
    M["rvol_gt1.5"] = F.rvol > 1.5
    M["absgap_gt0.5atr"] = F.gap_atr.abs() > 0.5
    M["prng_gt1.2"] = F.prng > 1.2
    M["fomc"] = F.fomc == 1
    M["cpi"] = F.cpi == 1
    for k, dname in enumerate(["mon", "tue", "wed", "thu", "fri"]):
        M[dname] = F.dow == k
    M["abs_ret_open_z_gt1"] = F.z_ret.abs() > 1
    return X, M


def main(sp, kfile=None):
    T = pd.read_parquet(L.DATA / f"trades_{sp}.parquet")
    T = ST.add_returns(T[(T.src == "MAP") & (T["style"] == "MKT") & (T.fb_T1530 == 0)].copy(), ["T1530"])
    BE = breakeven(T)
    res = {"split": sp, "be": BE.round(5).to_dict("records")}
    print(BE.pivot_table(index="name", columns=["dte_b", "dl"], values="be").mul(100).round(2).to_string())
    # reference k per name (0.5 delta, 3-7 DTE) in ATR units
    kpath = L.HERE / "partA_k.json"
    if sp == "FIT" and not kfile:
        ref = BE[(BE.dte_b == "3-7") & (BE.dl == 0.5)].set_index("name").be_atr
        json.dump({k: round(float(v), 4) for k, v in ref.items()}, open(kpath, "w"), indent=1)
    kref = json.load(open(kfile or kpath))
    # 2. frequency of a break-even move (10:00 -> 15:30, NBBO mids)
    Q = pd.read_parquet(L.DATA / f"umid_{sp}.parquet").pivot_table(index=["name", "date"], columns="g", values="mid")
    F = pd.read_parquet(L.DATA / f"feat_{sp}.parquet")
    F = F[F.g.isin(GMARKS)].copy()
    F["mid0"] = [Q.at[(n, d), g] if (n, d) in Q.index else np.nan for n, d, g in zip(F.name, F.date, F.g)]
    F["mid1530"] = [Q.at[(n, d), 360] if (n, d) in Q.index else np.nan for n, d in zip(F.name, F.date)]
    F["mvq"] = F.mid1530 / F.mid0 - 1
    F10 = F[F.g == 30].set_index("name")
    freq = []
    for r in BE.itertuples(index=False):
        x = F10.loc[[r.name]] if r.name in F10.index else None
        if x is None or not np.isfinite(r.be):
            continue
        freq.append((r.name, r.dte_b, r.dl, r.be, len(x), (x.mvq >= r.be).mean(), (x.mvq <= -r.be).mean(),
                     (x.mvq.abs() >= r.be).mean(), ((x.mfe_up >= r.be) | (x.mfe_dn <= -r.be)).mean()))
    FR = pd.DataFrame(freq, columns=["name", "dte_b", "dl", "be", "days", "p_up", "p_dn", "p_either", "p_mfe_either"])
    res["freq"] = FR.round(4).to_dict("records")
    print(FR.pivot_table(index="name", columns=["dte_b", "dl"], values="p_either").mul(100).round(0).to_string())
    # 3. predictability
    F["k"] = F.name.map(kref)
    F["thr"] = F.k * F.atr_pct
    F["y_up"] = F.mvq >= F.thr; F["y_dn"] = F.mvq <= -F.thr
    F = F[F.mvq.notna() & F.thr.notna()]
    X, M = feature_buckets(F)
    pred = []
    for g in GMARKS + ["all"]:
        sel = (F.g == g) if g != "all" else F.g.notna()
        Fg = F[sel]
        bu, bd = Fg.y_up.mean(), Fg.y_dn.mean()
        for col in X.columns:
            xg = X.loc[sel, col]
            up, dn = xg == 1, xg == -1
            nn = int(up.sum() + dn.sum())
            if nn < 20:
                continue
            hit = (Fg.y_up[up].sum() + Fg.y_dn[dn].sum()) / nn
            wrong = (Fg.y_dn[up].sum() + Fg.y_up[dn].sum()) / nn
            base = (up.sum() * bu + dn.sum() * bd) / nn
            # day-clustered t of (hit - base) per row
            z = np.r_[Fg.y_up[up].astype(float) - bu, Fg.y_dn[dn].astype(float) - bd]
            dts = np.r_[Fg.date[up], Fg.date[dn]]
            _, t = L.clustered_t(z, dts)
            pred.append(("dir", col, str(g), nn, round(hit, 4), round(base, 4), round(hit / base, 3) if base else None,
                         round(wrong, 4), round(float(t), 2) if t == t else None))
        ball = (Fg.y_up | Fg.y_dn).mean()
        for col in M.columns:
            mk = M.loc[sel, col]
            nn = int(mk.sum())
            if nn < 20:
                continue
            hit = (Fg.y_up | Fg.y_dn)[mk].mean()
            z = (Fg.y_up | Fg.y_dn)[mk].astype(float) - ball
            _, t = L.clustered_t(z, Fg.date[mk])
            pred.append(("mag", col, str(g), nn, round(hit, 4), round(ball, 4), round(hit / ball, 3), None,
                         round(float(t), 2) if t == t else None))
    P = pd.DataFrame(pred, columns=["kind", "feature", "g", "n", "hit", "base", "lift", "wrong_dir", "t"])
    res["pred"] = P.to_dict("records")
    res["base"] = {str(g): dict(up=round(F[F.g == g].y_up.mean(), 4), dn=round(F[F.g == g].y_dn.mean(), 4)) for g in GMARKS}
    json.dump(res, open(OUT / f"partA_{sp}.json", "w"), indent=0, default=str)
    print(P[P.g == "all"].to_string())


if __name__ == "__main__":
    kf = sys.argv[sys.argv.index("--kfile") + 1] if "--kfile" in sys.argv else None
    main(sys.argv[1], kf)
