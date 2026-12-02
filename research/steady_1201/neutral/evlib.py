"""Load the event table, cost every exit variant (LIVE-L both legs; LR8 + quoted spread secondary), enforce one position
per stock at a time, and compute the day-clustered statistics. Educational only - not financial advice."""
import os, sys, glob
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ncommon as N
import gen_events as GE, gen_fixed as GX
FAM = {"ev": (GE.KS, GE.FS, GE.TS), "fx": (GX.KS, GX.FS, GX.TS)}


def variants(fam):
    KS, FS, TS = FAM[fam]
    return [(di, ki, fi, ti) for di in range(2) for ki in range(len(KS)) for fi in range(len(FS)) for ti in range(len(TS))]


KS, FS, TS = FAM["ev"]; VAR = variants("ev"); VIX = {v: i for i, v in enumerate(VAR)}
KIND = np.array(["market", "stop", "market"])  # time / stop / target: a pair target is closed with market orders
SPR = pd.read_csv(os.path.dirname(os.path.abspath(__file__)) + "/../mechanism/spreads_by_symbol.csv").set_index("symbol").med_bps


def load(splits=("FIT",), fam="ev"):
    fs = sorted(glob.glob(N.ND + f"/{fam}/*.parquet"))
    F = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    F["split"] = N.split_of(F.date)
    N.assert_unlocked(F.date.unique())
    F = F[F.split.isin(splits)].reset_index(drop=True)
    return F


def cost_matrix(F, model="LIVE-L", fam="ev", only=None):
    """Round-trip pair cost in bps of stock notional for every variant (rows x NV)."""
    KS = FAM[fam][0]; VA = variants(fam)
    out = np.full((len(F), len(VA)), np.nan, np.float32)
    for v, (di, ki, fi, ti) in enumerate(VA):
        if only is not None and v not in only:
            continue
        kd = KIND[F[f"k{v}"].values]
        if model == "LIVE-L":
            cs = N.leg_cost_bps(F.price.values, KS[ki] * F.s30_bps.values, kd)
            ch = N.leg_cost_bps(F.hprice.values, KS[ki] * F.h30_bps.values, kd)
        else:
            sp_s = F.sym.map(SPR).fillna(SPR.median()).values; sp_h = F.hedge.map(SPR).fillna(2.0).values
            cs = N.lr8_leg_bps(F.price.values, kd, sp_s); ch = N.lr8_leg_bps(F.hprice.values, kd, sp_h)
        out[:, v] = cs + np.abs(F.beta.values) * ch
    return out


def nonoverlap(sym, date, t, x):
    """Keep a trade only if the same stock is flat (entries sorted by stock, date, time)."""
    o = np.lexsort((t, date, sym)); keep = np.zeros(len(t), bool)
    ls, ld, lx = None, None, -1
    for i in o:
        if sym[i] != ls or date[i] != ld:
            ls, ld, lx = sym[i], date[i], -1
        if t[i] + 1 >= lx:
            keep[i] = True; lx = x[i]
    return keep


def dstats(r, dates, spy_ret=None):
    r = np.asarray(r, float); s = pd.Series(r).groupby(np.asarray(dates)).sum()
    out = dict(n=len(r), days=len(s), r=float(r.mean()) if len(r) else np.nan)
    if len(s) < 5:
        return out
    out["t"] = float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s))))
    out["gd"] = float((s > 0).mean())
    di = pd.to_datetime(s.index)
    w = s.groupby(di.to_period("W")).sum(); m = s.groupby(di.to_period("M")).sum()
    out["gw"] = float((w > 0).mean()); out["pm"] = float((m > 0).mean())
    tot = s.sum(); out["best"] = float(s.max() / tot) if tot > 0 else np.nan
    out["tpd"] = len(r) / len(s)
    out["r_wo_best"] = float((r.sum() - s.max()) / max(len(r) - 1, 1))
    if spy_ret is not None:
        sr = spy_ret.reindex(s.index)
        typ = np.where(sr >= 0.0025, "up", np.where(sr <= -0.0025, "down", "flat"))
        cnt = pd.Series(r).groupby(pd.Series(np.asarray(dates)).map(dict(zip(s.index, typ)))).mean()
        for k in ("up", "down", "flat"):
            out["spy_" + k] = float(cnt.get(k, np.nan))
    return out


def net_costs(F, kept, v, fam="fx", model="LIVE-L"):
    """Book-level hedge netting: stock legs pay their own LIVE-L cost; each hedge ETF is traded once per (date, minute,
    ETF) for the NET beta-notional of the trades entering (and again for those exiting) at that minute, half of the ETF's
    round-trip cost on each side, allocated to trades by |beta x notional|. Notional = 1R / stop width (risk-normalised).
    Returns (gross R, cost R) for the kept rows."""
    KS = FAM[fam][0]; key = variants(fam)[v]; k = KS[key[1]]
    G = F.loc[kept]
    side = np.where(key[0] == 0, -1, 1) * np.sign(G.zo.values if fam == "fx" else G.z.values)
    kd = KIND[G[f"k{v}"].values]
    w = k * G.u_bps.values
    if model == "LIVE-L":
        cs = N.leg_cost_bps(G.price.values, k * G.s30_bps.values, kd)
        ch = N.leg_cost_bps(G.hprice.values, k * G.h30_bps.values, kd)
    else:
        cs = N.lr8_leg_bps(G.price.values, kd, G.sym.map(SPR).fillna(SPR.median()).values)
        ch = N.lr8_leg_bps(G.hprice.values, kd, G.hedge.map(SPR).fillna(2.0).values)
    n = 1.0 / w                                   # notional per 1 bps-of-R
    hb = side * G.beta.values * n                 # signed hedge notional (ETF side is opposite; sign irrelevant for |net|)
    absb = np.abs(hb)
    df = pd.DataFrame(dict(date=G.date.values, t=G.t.values, x=G[f"x{v}"].values, h=G.hedge.values, hb=hb, ab=absb, ch=ch))
    ent = df.groupby(["date", "t", "h"]).agg(net=("hb", "sum"), tot=("ab", "sum"))
    ext = df.groupby(["date", "x", "h"]).agg(net=("hb", "sum"), tot=("ab", "sum"))
    fe = (ent.net.abs() / ent.tot).reindex(pd.MultiIndex.from_arrays([df.date, df.t, df.h])).values
    fx_ = (ext.net.abs() / ext.tot).reindex(pd.MultiIndex.from_arrays([df.date, df.x, df.h])).values
    etf_cost_R = absb * ch * 0.5 * (fe + fx_)      # this trade's share of the netted ETF trades, in R
    return G[f"g{v}"].values / w, cs / w + etf_cost_R
