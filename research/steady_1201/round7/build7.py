"""STEADY_1201 ROUND 7 build ("everything stack"): daily-rank rows (300 stocks x session x 5 decision times 10:00 10:30
11:30 13:00 14:30, the round-4 rows and labels, research/steady_1201/round4/build.py imported unchanged) with every
indicator available, point in time at the decision minute:
  LIB  r7lib.indicators (64 indicators) on 1m, 5m, 15m, 60m and daily bars (daily = as of the prior close), plus
       session / level features (VWAP bands, opening ranges 5/15/30/60, pivots, prior-day / 2-day / 5-day levels, day
       high / low distance and age) and the round-4 stock features.
  XA   cross-asset at stock level: 60-day daily betas to SPY QQQ IWM, its sector ETF, VXX TLT GLD HYG UUP (prior days
       only), beta x that ticker's move from the open, the residual move, sector / peer relative strength, sector rank,
       SECDIR sector lead (sector ETF - SPY from the open) and SECPERSIST day-1 lead (prior session).
       Market-wide context (index / sector / VXX / TLT / GLD / HYG / UUP state, breadth) is kept unranked (CTX) for
       interactions only: a value shared by every stock at a decision time cannot rank stocks by itself.
  MCF  Market Compass (votes, W60 level, C30 level, GATE1 state, 30-min checkpoint, LEARN1 extras; vectorised
       mcf.report.compass_live.compute, checked against it in check_compass.py), Hunch (the 21 frozen inputs of
       mcf.hunch.data on 3-minute bars and a pooled logistic guess of the next 3-minute bar, refit every 20 sessions on
       the prior 120 sessions), turns_1130 frozen clock-I turn models (model_I_DOWN / model_I_UP, logistic) in a stretch
       state, MOVEHUNT K6 big-mover logit (its published coefficients, FIT standardisation), MCF lab-setup signals
       (setupsig.py: 181 enabled lab setups, counts by group and side, fired in the last 30 minutes / today) and
       C20sim / TOP30sim (the C20 board score rebuilt from each setup's simulated first-signal outcomes over the 60
       prior sessions; the live C20 / TOP30 come from live lots that exist only from 2026-10 and cannot be rebuilt).
Stock-level features are stored as cross-sectional percentile ranks (uint8, 255 = missing) per (date, decision time);
raw 1-minute bars are never stored. Locked block 2024-11-01..2025-02-28 filtered at load and asserted absent.
Usage: python build7.py SPLIT. Educational only - not financial advice."""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "round4"))
import build as R4  # noqa: E402  (round-4 loaders, matrices, labels, features; unchanged)
import r7lib as L  # noqa: E402
import setupsig as SS  # noqa: E402

ROOT = HERE.parents[2]
OUTD = Path(os.environ.get("R7DATA", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/r7data"))
DM = R4.DM
DTOD = np.array([1000, 1030, 1130, 1300, 1430]); DMIN = np.array([600, 630, 690, 780, 870])
U = R4.U; SMAP = R4.SMAP
STOCKS = U["stocks"][:int(os.environ.get("R7_NSTOCK", "1000"))]; CTXS = U["index"] + U["sectors"] + U["xasset"]
XA_B = ["SPY", "QQQ", "IWM", "VXX", "TLT", "GLD", "HYG", "UUP"]
TURNS = json.load(open(ROOT / "research/turns_1130/fit_frozen.json"))["models"]
G = {}


def tf_bars(o, h, l, c, v, k):
    nd = o.shape[0]; n = 390 // k
    O = o[:, ::k][:, :n]; C = c[:, k - 1::k][:, :n]
    H = h[:, :n * k].reshape(nd, n, k).max(2); Lo = l[:, :n * k].reshape(nd, n, k).min(2); V = v[:, :n * k].reshape(nd, n, k).sum(2)
    return O, H, Lo, C, V


def h60(o, h, l, c, v):
    e = [0, 60, 120, 180, 240, 300, 360, 390]
    O = o[:, e[:-1]]; C = c[:, [x - 1 for x in e[1:]]]
    H = np.maximum.reduceat(h, e[:-1], axis=1); Lo = np.minimum.reduceat(l, e[:-1], axis=1); V = np.add.reduceat(v, e[:-1], axis=1)
    return O, H, Lo, C, V


def lib_at(O, H, Lo, C, V, idx, pre):
    F = L.indicators(O.ravel(), H.ravel(), Lo.ravel(), C.ravel(), V.ravel())
    ok = idx >= 0; ii = np.where(ok, idx, 0)
    return {f"{pre}_{k}": np.where(ok, a[ii], np.nan) for k, a in F.items()}


# ----------------------------------------------------------------------------------------------- pass 1 (breadth etc.)
def p1(sym):
    b = R4.load(sym, G["split"])
    if b is None or len(b) < 1000:
        return None
    ud, o, h, l, c, v = R4.matrices(b, 350 if sym not in U["xasset"] else 60)
    tp = (h + l + c) / 3
    with np.errstate(divide="ignore", invalid="ignore"):
        vw1 = np.cumsum(tp * v, 1) / np.cumsum(v, 1)
        O5, H5, L5, C5, V5 = tf_bars(o, h, l, c, v, 5)
        tp5 = (H5 + L5 + C5) / 3
        vw5 = np.cumsum(tp5 * V5, 1) / np.cumsum(V5, 1)
        e = np.arange(4, 390, 5)
        fo = C5 / o[:, :1] - 1
        out = dict(sym=sym, ud=ud, fo=fo.astype(np.float32), vw1=(C5 / vw1[:, e] - 1).astype(np.float32),
                   vw5=((C5 - vw5) / vw5 * 100).astype(np.float32),
                   up15=np.c_[np.full((len(ud), 3), np.nan), C5[:, 3:] > C5[:, :-3]].astype(np.float32),
                   dv=np.cumsum(C5 * V5, 1).astype(np.float32),
                   Cd=c[:, 389], Hd=h.max(1), Ld=l.min(1), Od=o[:, 0], DVd=(c * v).sum(1))
    return out


def lab_context(P):
    """per (date, tod) lab context (mcf.strategies.lab_context definitions over this universe) + breadth tables."""
    st = [P[s] for s in STOCKS if s in P and len(P[s]["ud"])]
    dates = sorted(set().union(*[set(x["ud"]) for x in st]))
    di = {d: i for i, d in enumerate(dates)}
    nd = len(dates)
    acc = {k: np.zeros((nd, 78)) for k in ("open", "vw1", "vw5", "up15", "dvu", "dva", "n", "n15")}
    for x in st:
        r = np.array([di[d] for d in x["ud"]], dtype=int)
        acc["open"][r] += x["fo"] > 0; acc["vw1"][r] += x["vw1"] > 0; acc["vw5"][r] += x["vw5"] > 0
        acc["n"][r] += 1
        u = np.nan_to_num(x["up15"], nan=0); acc["up15"][r] += u; acc["n15"][r] += np.isfinite(x["up15"])
        acc["dva"][r] += x["dv"]; acc["dvu"][r] += np.where(x["fo"] > 0, x["dv"], 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        B = dict(open=acc["open"] / acc["n"], vw1=acc["vw1"] / acc["n"], vw5=acc["vw5"] / acc["n"],
                 up15=acc["up15"] / acc["n15"], dvol=acc["dvu"] / acc["dva"])
    # daily: dispersion of the prior session (names with adv20 >= 95M through the prior session, >= 100 names)
    rets = pd.DataFrame({x["sym"]: pd.Series(x["Cd"], index=x["ud"]) for x in st}).reindex(dates)
    dv = pd.DataFrame({x["sym"]: pd.Series(x["DVd"], index=x["ud"]) for x in st}).reindex(dates)
    r1 = (rets / rets.shift(1) - 1).clip(-0.5, 0.5) * 100
    adv = dv.rolling(20, min_periods=5).mean()
    rr = r1.where(adv >= 95e6)
    disp = rr.std(axis=1, ddof=1).where(rr.notna().sum(axis=1) >= 100).shift(1)
    idx = {}
    for s in ("SPY", "QQQ", "IWM"):
        x = P[s]; r = pd.Index(x["ud"])
        idx[s] = dict(fo=pd.DataFrame(x["fo"], index=r).reindex(dates).to_numpy(), vw1=pd.DataFrame(x["vw1"], index=r).reindex(dates).to_numpy(),
                      vw5=pd.DataFrame(x["vw5"], index=r).reindex(dates).to_numpy())
    s = P["SPY"]; Hd = pd.Series(s["Hd"], s["ud"]); Ld = pd.Series(s["Ld"], s["ud"]); Cd = pd.Series(s["Cd"], s["ud"])
    tr = pd.concat([Hd - Ld, (Hd - Cd.shift(1)).abs(), (Ld - Cd.shift(1)).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14, min_periods=10).mean().shift(1)
    prng = ((Hd.shift(1) - Ld.shift(1)) / atr).reindex(dates).to_numpy()
    tods = np.array([(570 + 5 * k + 5) // 60 * 100 + (570 + 5 * k + 5) % 60 for k in range(78)])
    LC = pd.DataFrame({"date": np.repeat(dates, 78), "tod": np.tile(tods, nd),
                       "spy_fo": (idx["SPY"]["fo"] * 100).ravel(), "qqq_fo": (idx["QQQ"]["fo"] * 100).ravel(),
                       "breadth": B["vw5"].ravel(), "breadth_open": B["open"].ravel(), "qqq_vwap": idx["QQQ"]["vw5"].ravel(),
                       "spy_prng": np.repeat(prng, 78), "disp_prev": np.repeat(disp.to_numpy(), 78),
                       "spy_r20": np.repeat(idx["SPY"]["fo"][:, 3], 78)})
    return dates, B, idx, LC, disp


def compass(dates, B, idx):
    """vectorised mcf.report.compass_live.compute at each decision mark T (600 630 690 780 870); breadth over this
    universe's stocks (the live card uses research/hunch/universe200.txt)."""
    MARKS = list(range(585, 946, 15)); CPS = [585] + list(range(600, 931, 30))
    k = lambda T: (T - 570) // 5 - 1  # noqa: E731  (5-min bar index whose close is T)
    sg = lambda x: 0 if not np.isfinite(x) else int(np.sign(x))  # noqa: E731
    NAMES = {2: 2, 1: 1, 0: 0, -1: -1, -2: -2}
    rows = []
    for di, d in enumerate(dates):
        st = {}

        def state(T):
            if T not in st:
                j = k(T); f = idx["SPY"]["fo"][di, j]
                if not np.isfinite(f):
                    st[T] = None; return None
                vw = idx["SPY"]["vw1"][di, j]; q = idx["QQQ"]["fo"][di, j]; w = idx["IWM"]["fo"][di, j]
                bo = 0.5 if T == 585 else B["open"][di, j]
                s = sg(f)
                agree = s if (np.isfinite(q) and np.isfinite(w) and sg(q) == s and sg(w) == s) else 0
                bside = (1 if bo > 0.5 else (-1 if bo < 0.5 else 0)) if np.isfinite(bo) else 0
                st[T] = dict(fo=f, vw=vw, q=q, w=w, bo=bo, v_fo=s, v_vwap=sg(vw), v_breadth=bside, v_agree=agree)
            return st[T]

        def level(v, p, ok=True):
            if v >= 4 and p == 1 and ok:
                return 2
            if v >= 2:
                return 1
            if v <= -4 and p == -1 and ok:
                return -2
            if v <= -2:
                return -1
            return 0

        for t, T in enumerate(DMIN):
            y = state(T)
            if y is None:
                rows.append(dict(date=d, t=t)); continue
            mk = [m for m in MARKS if T - 60 < m <= T]
            ss = [state(m)["v_fo"] if state(m) else 0 for m in mk]
            pw = ss[-1] if ss[-1] != 0 and all(s == ss[-1] for s in ss) else 0
            votes = y["v_fo"] + y["v_vwap"] + y["v_breadth"] + y["v_agree"] + pw
            w60 = level(votes, pw, len(mk) >= 2)
            cp = max([c for c in CPS if 600 <= c <= T])
            i = CPS.index(cp); xs = [state(c) for c in CPS[max(0, i - 2):i + 1]]
            c30 = np.nan
            if all(x is not None for x in xs):
                s = [x["v_fo"] for x in xs]
                p2 = s[-1] if len(s) >= 2 and s[-1] == s[-2] else 0
                p3 = s[-1] if len(s) >= 3 and s[-1] == s[-2] == s[-3] else 0
                z = xs[-1]; c30 = level(z["v_fo"] + z["v_vwap"] + z["v_breadth"] + z["v_agree"] + p2, p3)
            yc = state(cp); g1 = 0
            if yc is not None:
                if yc["fo"] >= 0.0015 and yc["vw"] > 0 and yc["bo"] >= 0.5 and (yc["q"] > 0 or yc["w"] > 0):
                    g1 = 1
                elif yc["fo"] <= -0.0015 and yc["vw"] < 0 and yc["bo"] <= 0.5 and (yc["q"] < 0 or yc["w"] < 0):
                    g1 = -1
            kcp = max([c for c in CPS if 630 <= c <= T], default=None)
            chk = np.nan
            if kcp:
                f = state(kcp)["fo"]; chk = 1 if f >= 0.003 else (-1 if f <= -0.003 else 0)
            j = k(T)
            rows.append(dict(date=d, t=t, cmp_votes=votes, cmp_w60=NAMES[w60], cmp_c30=c30, cmp_gate1=g1, cmp_chk=chk,
                             cmp_persist=pw, cmp_breadth_open=y["bo"], cmp_breadth_vwap=B["vw1"][di, j],
                             cmp_breadth_15=B["up15"][di, j], cmp_breadth_dvol=B["dvol"][di, j]))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------- pass 2 (per stock)
def init(g):
    G.update(g)
    G["mods"] = SS.load_modules(SS.registry())


def hunch(b, ud):
    from mcf.hunch import data as HD
    b3 = HD.bars3(b)
    b3 = b3[b3.date.astype(str).isin(set(ud))]
    f = HD.own_features(b3)
    key = pd.MultiIndex.from_arrays([f["date"].astype(str), f["b"]])
    for nm in ("spy", "qqq"):
        cf = G["h3"][nm].reindex(key)
        f[f"{nm}_ret1"] = cf["bret"].to_numpy(); f[f"{nm}_fo"] = cf["fo_pct"].to_numpy()
    f["sector_ret1"] = f["spy_ret1"]
    for k, (lo, hi) in HD.CLIP.items():
        if k in f:
            f[k] = f[k].clip(lo, hi)
    f["date"] = f["date"].astype(str)
    nxt = f.groupby("date")["c"].shift(-1)
    f["yup"] = np.where(nxt.notna(), (nxt > f["c"]).astype(float), np.nan)
    FE = HD.FEATURES
    dec = f[f.b.isin([9, 19, 39, 69, 99])][["date", "b"] + FE].copy()
    dec["t"] = dec.b.map({9: 0, 19: 1, 39: 2, 69: 3, 99: 4})
    off = abs(hash(b.index[0])) % 12
    tr = f[(f.b >= 6) & (f.b <= 126) & (f.filled == 0) & (f.warmup == 0) & f.yup.notna() & ((f.b + off) % 12 == 0)]
    tr = tr[["date"] + FE + ["yup"]].copy()
    tr[FE] = tr[FE].astype(np.float16)
    return dec, tr


def turns(o5, h5, l5, c5, v5, vw5, O0, pc, atrd, spyfo):
    """turns_1130 frozen clock-I models at each decision 5-minute bar when the stock is in a stretch state."""
    import pickle
    if "TB" not in G:
        import importlib.util
        spec = importlib.util.spec_from_file_location("turns_build", ROOT / "research/turns_1130/build.py")
        G["TB"] = importlib.util.module_from_spec(spec); spec.loader.exec_module(G["TB"])
    TB = G["TB"]  # turns_1130 build (rsi, indicators)
    nd = o5.shape[0]; J = (DM + 1) // 5 - 1
    out = {k: np.full((nd, 5), np.nan) for k in ("turn_dn_p", "turn_up_p", "stretch_dn", "stretch_up")}
    for refl in (False, True):
        K = 3.0 * np.nanmax(h5) if refl else 0.0
        if refl:
            O, H, Lw, C, VW = K - o5, K - l5, K - h5, K - c5, K - vw5
        else:
            O, H, Lw, C, VW = o5, h5, l5, c5, vw5
        R = TB.indicators(O.ravel(), H.ravel(), Lw.ravel(), C.ravel())
        key = "I_UP" if refl else "I_DOWN"
        mdl = G["turnm"][key]; feats = TURNS[key]["features"]
        rows, pos = [], []
        for d in range(nd):
            if not (atrd[d] > 0):
                continue
            for t, j in enumerate(J):
                hr = H[d, :j + 1].max()
                st = (hr - C[d, j]) / atrd[d]
                out["stretch_up" if refl else "stretch_dn"][d, t] = st
                if st < 1.0:
                    continue
                g = d * 78 + j
                hidx = int(np.flatnonzero(H[d, :j + 1] == hr)[-1])
                f = dict(speed=float(j - hidx), rsi2=R["rsi2"][g],
                         macd_turn=(R["hist"][g] - R["hist"][g - 1]) / atrd[d] if g >= 1 else np.nan,
                         gap=(O0[d] / pc[d] - 1) * (-1 if refl else 1),
                         higher_low=float(j >= 2 and min(Lw[d, j], Lw[d, j - 1]) > Lw[d, :j - 1].min()),
                         stretch_atr=st, dist_open=(C[d, j] - O[d, 0]) / atrd[d])
                rows.append([f[k] for k in feats]); pos.append((d, t))
        if rows:
            p = mdl["lr"].predict_proba(pd.DataFrame(rows, columns=feats))[:, 1]
            for (d, t), pp in zip(pos, p):
                out["turn_up_p" if refl else "turn_dn_p"][d, t] = pp
    return out


def setup_feats(b, ud, adv20):
    from mcf.data.bars import resample
    from mcf.research.setup_lab import _outcomes_asym
    d5 = resample(b, "5min")
    f = SS.frame(d5)
    f["date"] = f.index.date.astype(str)
    lc = G["labctx"]
    m = f[["date", "tod"]].merge(lc, on=["date", "tod"], how="left")
    for c in ("spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap", "spy_prng", "disp_prev"):
        f[c] = m[c].to_numpy()
    adv = pd.Series(adv20, index=ud).reindex(f["date"]).to_numpy()
    tod = f.tod.to_numpy(); tmin = tod // 100 * 60 + tod % 100
    dates = f["date"].to_numpy()
    sym = G["sym"]
    outc = {}
    di = {d: i for i, d in enumerate(ud)}
    rowd = np.array([di.get(d, -1) for d in dates])
    nd = len(ud)
    groups = ["ACTIVE", "GEN", "GY"]
    cnt = {f"ss_{g}_{s}_{w}": np.zeros((nd, 5), np.float32) for g in groups for s in "LS" for w in ("n30", "day")}
    recs = []
    for si, md in enumerate(G["mods"]):
        if md.get("mod") is None:
            continue
        if md["symset"] is not None and sym not in md["symset"]:
            continue
        try:
            x = np.asarray(md["mod"].mask(f), bool)
        except Exception:  # noqa: BLE001
            continue
        lo, hi = md["window"] or (950, 1500)
        x &= (tod >= max(950, lo)) & (tod <= min(1500, hi)) & (rowd >= 0)
        if md["min_adv"] > 0:
            x &= adv >= md["min_adv"]
        pf = md.get("prefilter")
        if pf and pf.startswith(("gap_le:", "gap_ge:")):
            th = float(pf.split(":", 1)[1]); g = f.gap.to_numpy()
            x &= (g <= th) if pf.startswith("gap_le:") else (g >= th)
        hit = np.flatnonzero(x)
        if not len(hit):
            continue
        gk = md["geomk"]
        if gk not in outc:
            outc[gk] = _outcomes_asym(f, 0.25, 0.01, gk[0], gk[1])
        rr = outc[gk]["r_long" if md["side"] > 0 else "r_short"]
        hd = rowd[hit]; ht = tmin[hit]
        s = "L" if md["side"] > 0 else "S"
        for t, T in enumerate(DMIN):
            sel_day = ht <= T
            sel30 = sel_day & (ht > T - 30)
            dd = np.unique(hd[sel_day]); cnt[f"ss_{md['group']}_{s}_day"][dd, t] += 1
            dd = np.unique(hd[sel30]); cnt[f"ss_{md['group']}_{s}_n30"][dd, t] += 1
        # first signal of the setup-day (for C20sim): its tod and simulated R
        first = np.r_[True, hd[1:] != hd[:-1]]
        for i in hit[first]:
            recs.append((rowd[i], si, tmin[i], rr[i]))
    return cnt, np.array(recs, dtype=np.float64).reshape(-1, 4)


def p2(sym):
    G["sym"] = sym
    split = G["split"]
    b = R4.load(sym, split)
    if b is None or len(b) < 1000:
        return None
    ud, o, h, l, c, v = R4.matrices(b, 350)
    if len(ud) < 30:
        return None
    D = R4.daily(ud, o, h, l, c, v)
    F, C = R4.intraday(o, h, l, c, v, D)
    rp = np.stack([s * D["atrp"] for s in R4.STOPS], 1)
    GM, KM, GP, KP, FP = R4.labels(o, h, l, c, DM, rp, R4.PWIN, R4.EXIT_I)
    nd = len(ud); nt = 5
    X = {}
    dd = np.repeat(np.arange(nd), nt); tt = np.tile(np.arange(nt), nd)
    # ---- library on 1m / 5m / 15m / 60m / daily
    X.update(lib_at(o, h, l, c, v, dd * 390 + DM[tt], "m1"))
    X.update(lib_at(*tf_bars(o, h, l, c, v, 5), dd * 78 + (DM[tt] + 1) // 5 - 1, "m5"))
    X.update(lib_at(*tf_bars(o, h, l, c, v, 15), dd * 26 + (DM[tt] + 1) // 15 - 1, "m15"))
    ends = np.array([60, 120, 180, 240, 300, 360, 390])
    n60 = (ends[None, :] <= (DM[tt] + 1)[:, None]).sum(1)
    X.update(lib_at(*h60(o, h, l, c, v), np.where(n60 > 0, dd * 7 + n60 - 1, dd * 7 - 1), "h1"))
    Od, Hd, Ld, Cd, Vd = o[:, 0], h.max(1), l.min(1), c[:, 389], v.sum(1)
    X.update(lib_at(Od[:, None], Hd[:, None], Ld[:, None], Cd[:, None], Vd[:, None], dd - 1, "d1"))
    # ---- session / level features
    atr = D["atrp"] * D["pc"]  # prior ATR20 in price
    A = atr[dd]; Cx = c[dd, DM[tt]]
    tp = (h + l + c) / 3
    with np.errstate(divide="ignore", invalid="ignore"):
        cv = np.cumsum(v, 1); vw = np.cumsum(tp * v, 1) / cv; var = np.cumsum(v * tp * tp, 1) / cv - vw ** 2
        vwx = vw[dd, DM[tt]]; sdx = np.sqrt(np.maximum(var[dd, DM[tt]], 0))
        X["s_vwband"] = (Cx - vwx) / sdx
        for m in (5, 15, 30, 60):
            orh = h[:, :m].max(1)[dd]; orl = l[:, :m].min(1)[dd]
            ok = DM[tt] >= m - 1
            X[f"s_or{m}_pos"] = np.where(ok, (Cx - orl) / (orh - orl), np.nan)
            X[f"s_or{m}_brk"] = np.where(ok, np.where(Cx > orh, (Cx - orh) / A, np.where(Cx < orl, (Cx - orl) / A, 0.0)), np.nan)
        pH = R4.shift(Hd, 1, D["seg"]); pL = R4.shift(Ld, 1, D["seg"]); pC = D["pc"]
        P = (pH + pL + pC) / 3; R1 = 2 * P - pL; S1 = 2 * P - pH
        X["s_piv"] = (Cx - P[dd]) / A; X["s_r1"] = (Cx - R1[dd]) / A; X["s_s1"] = (Cx - S1[dd]) / A
        X["s_pdh"] = (Cx - pH[dd]) / A; X["s_pdl"] = (Cx - pL[dd]) / A; X["s_pdc"] = (Cx - pC[dd]) / A
        h2 = np.fmax(pH, R4.shift(Hd, 2, D["seg"])); l2 = np.fmin(pL, R4.shift(Ld, 2, D["seg"]))
        X["s_2dh"] = (Cx - h2[dd]) / A; X["s_2dl"] = (Cx - l2[dd]) / A
        h5 = R4.roll_prior(Hd, 5, 5, D["seg"], "max"); l5 = R4.roll_prior(Ld, 5, 5, D["seg"], "min")
        X["s_5dh"] = (Cx - h5[dd]) / A; X["s_5dl"] = (Cx - l5[dd]) / A
        hs = np.maximum.accumulate(h, 1); ls = np.minimum.accumulate(l, 1)
        X["s_hod"] = (Cx - hs[dd, DM[tt]]) / A; X["s_lod"] = (Cx - ls[dd, DM[tt]]) / A
        ih = np.array([np.flatnonzero(h[d, :m + 1] == hs[d, m])[-1] for d, m in zip(dd, DM[tt])])
        il = np.array([np.flatnonzero(l[d, :m + 1] == ls[d, m])[-1] for d, m in zip(dd, DM[tt])])
        X["s_age_hi"] = DM[tt] - ih; X["s_age_lo"] = DM[tt] - il
        r1m = np.diff(np.log(c), axis=1, prepend=np.log(o[:, :1]))
        rv = np.sqrt(np.cumsum(r1m ** 2, 1))
        X["s_rvol_px"] = rv[dd, DM[tt]] / D["atrp"][dd]
        X["s_rvol_px_rel"] = X["s_rvol_px"] / np.sqrt((DM[tt] + 1) / 390)
        X["s_tod_dv"] = np.log(cv[dd, DM[tt]] * Cx + 1)
        for k in R4.DFEAT:
            X[f"r4_{k}"] = D[k][dd]
        for k in R4.IFEAT:
            X[f"r4_{k}"] = F[k].ravel()
    # ---- Hunch
    dec, tr = hunch(b, ud)
    hk = pd.MultiIndex.from_arrays([np.asarray(ud)[dd], tt])
    dec = dec.set_index(["date", "t"]).reindex(hk)
    from mcf.hunch.data import FEATURES as HF
    for k in HF:
        X[f"hu_{k}"] = dec[k].to_numpy(float)
    # ---- turns
    o5, h5_, l5_, c5, v5 = tf_bars(o, h, l, c, v, 5)
    vw5 = vw[:, 4::5]
    tr_ = np.r_[np.nan, np.maximum(Hd[1:], Cd[:-1]) - np.minimum(Ld[1:], Cd[:-1])]
    atr14 = pd.Series(tr_).shift(1).rolling(14, min_periods=14).mean().to_numpy()
    T = turns(o5, h5_, l5_, c5, v5, vw5, Od, D["pc"], atr14, None)
    for k, a in T.items():
        X[f"tu_{k}"] = a.ravel()
    # ---- K6 inputs (09:50)
    p50 = c[:, 19]; dvd = (c * v).sum(1)
    adv20 = pd.Series(dvd).shift(1).rolling(20, min_periods=20).mean().to_numpy()
    v20 = v[:, :20].sum(1); v20m = pd.Series(v20).shift(1).rolling(20, min_periods=15).median().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        atrp14 = atr14 / D["pc"]
        K = dict(gap=np.abs(Od / D["pc"] - 1) / atrp14, rvol=v20 / v20m, rng=(h[:, :20].max(1) - l[:, :20].min(1)) / atr14,
                 mv=np.abs(p50 - Od) / atr14, r20=p50 / Od - 1, pdr=(pH - pL) / atr14, dv=np.log(adv20), atrp=atrp14)
    for k, a in K.items():
        X[f"k6in_{k}"] = a[dd]
    # ---- MCF lab setup signals
    adv_lab = pd.Series(dvd).shift(1).rolling(20, min_periods=5).mean().to_numpy()
    cnt, recs = setup_feats(b, ud, adv_lab)
    for k, a in cnt.items():
        X[k] = a.ravel()
    # ---- assemble
    sp = np.array([R4.split_of(d) for d in ud])
    keep = (sp == split) & np.isfinite(D["atrp"]) & np.isfinite(D["ret5"])
    kr = np.repeat(keep, nt)
    out = {"date": np.asarray(ud)[dd], "t": tt, "price": C.ravel().astype(np.float32), "atr_pct": D["atr_pct"][dd].astype(np.float32),
           "y": F["y"].ravel().astype(np.float32), "ret_bps": F["ret_bps"].ravel().astype(np.float32)}
    for si, s in enumerate(R4.STOPS):
        for sd, sn in enumerate("LS"):
            tag = f"{sn}{int(s * 10):02d}"
            out[f"gM_{tag}"] = GM[:, :, sd, si].ravel().astype(np.float32); out[f"kM_{tag}"] = KM[:, :, sd, si].ravel().astype(np.int8)
            out[f"gP_{tag}"] = GP[:, :, sd, si].ravel().astype(np.float32); out[f"kP_{tag}"] = KP[:, :, sd, si].ravel().astype(np.int8)
    for sd, sn in enumerate("LS"):
        out[f"fP_{sn}"] = FP[:, :, sd].ravel().astype(np.int16)
    lab = pd.DataFrame(out)[kr].reset_index(drop=True)
    lab.insert(0, "sym", sym)
    feat = pd.DataFrame({k: np.asarray(a, float) for k, a in X.items()}).astype(np.float32)[kr].reset_index(drop=True)
    feat = feat.replace([np.inf, -np.inf], np.nan).astype(np.float16, errors="ignore")
    rk = recs[recs[:, 0] >= 0] if len(recs) else recs
    rdates = np.asarray(ud)[rk[:, 0].astype(int)] if len(rk) else np.array([])
    daily = pd.DataFrame({"date": ud, "sym": sym, "Cd": Cd, "Od": Od})
    tr["sym"] = sym
    return lab, feat, (sym, rdates, rk[:, 1:] if len(rk) else rk), daily, tr


# ----------------------------------------------------------------------------------------------- main
def ctx_table(split):
    with Pool(4, initializer=G.update, initargs=({"split": split},)) as p:
        cx = [d for d in p.map(R4.ctx_rows, [(s, split) for s in CTXS]) if d is not None]
    return pd.concat(cx, axis=1)


def h3ctx(split):
    from mcf.hunch import data as HD
    out = {}
    for nm, s in (("spy", "SPY"), ("qqq", "QQQ")):
        b = R4.load(s, split)
        f = HD.own_features(HD.bars3(b))
        f["date"] = f["date"].astype(str)
        out[nm] = f.set_index(["date", "b"])[["bret", "fo_pct"]]
    return out


def main(split):
    t0 = time.time()
    G["split"] = split
    with Pool(4, initializer=G.update, initargs=({"split": split},)) as p:
        P = {x["sym"]: x for x in p.map(p1, STOCKS + CTXS) if x is not None}
    dates, B, idx, LC, disp = lab_context(P)
    CMP = compass(dates, B, idx)
    print("pass1", time.time() - t0, flush=True)
    daily_all = {s: pd.Series(P[s]["Cd"], index=P[s]["ud"]) for s in P}
    del P
    turnm = {k: __import__("pickle").load(open(ROOT / f"research/turns_1130/model_{k}.pkl", "rb")) for k in ("I_DOWN", "I_UP")}
    g = {"split": split, "labctx": LC, "h3": h3ctx(split), "turnm": turnm}
    with Pool(3, initializer=init, initargs=(g,)) as p:
        res = [r for r in p.imap(p2, STOCKS, chunksize=2) if r is not None]
    print("pass2", time.time() - t0, len(res), flush=True)
    lab = pd.concat([r[0] for r in res], ignore_index=True)
    feat = pd.concat([r[1] for r in res], ignore_index=True)
    recs = [r[2] for r in res]
    htr = pd.concat([r[4] for r in res], ignore_index=True)
    del res
    R4.no_locked(lab.date.unique())
    import assemble7
    if os.environ.get("R7_DEBUG"):
        import pickle
        pickle.dump((split, lab, feat, recs, htr, daily_all, CMP, LC, ctx_table(split), OUTD), open(OUTD / "dbg.pkl", "wb"))
    assemble7.assemble(split, lab, feat, recs, htr, daily_all, CMP, LC, ctx_table(split), OUTD)
    print("done", time.time() - t0, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
