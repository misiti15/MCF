"""STEADY_1201 ROUND 4 build: daily-rank rows. For every universe stock, every session and each of 5 fixed decision
times (10:00, 10:30, 11:30, 13:00, 14:30 ET = close of the 1-minute bar index DM), point-in-time features (stock,
prior-day, opening range, same-time-of-day seasonality) plus the trade outcome of a hold-to-close bracket, long and
short, for two stop widths (0.5 / 1.0 x prior ATR20%) and two entry modes:
  M (market): fill at the next minute's open.
  P (passive limit): limit = the decision-bar close; filled only if a later bar within 10 minutes trades THROUGH the
    limit by >= 1 tick ($0.01): low <= limit - 0.01 (long) / high >= limit + 0.01 (short); fill price = the limit; no
    fill -> no trade (the outcome a market fill would have had is kept for the adverse-selection check).
  Exit: stop (gap-through fills at the bar open; a stop touched in the fill minute counts as hit), else the 15:54 bar
  close (~15:55, market exit).
Stage 2 adds cross-sectional context at the same decision minute: SPY/QQQ/IWM, the stock's mapped sector ETF and its
rank among the 11, peer relative strength, universe breadth, VXX/UVXY level and slope, TLT/GLD/HYG/UUP returns.
Locked block 2024-11-01..2025-02-28 is filtered at load and asserted absent. FIT is built first; CHECK and T2 are
built only after PREREG.md is committed.
Usage: python build.py SPLIT OUT.parquet. Educational only - not financial advice."""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as pads
from numba import njit

TZ = "America/New_York"
LOCK = ("2024-11-01", "2025-02-28")
HERE = Path(__file__).resolve().parent
HIST = Path("/home/user/MCF/data/cache_hist/1Min"); FRESH = Path("/home/user/MCF/data/cache_fresh/1Min")
MD = Path(os.environ.get("R4DATA", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/r4data"))
DM = np.array([29, 59, 119, 209, 299])        # decision bar index: its close is 10:00 10:30 11:30 13:00 14:30
EXIT_I = 384                                  # 15:54 bar close (~15:55)
PWIN = 10                                     # passive fill window (minutes)
STOPS = (0.5, 1.0)
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}
U = json.load(open(HERE / "out/universe.json"))
SMAP = json.load(open(HERE / "out/sectormap.json"))["map"]
CTX = U["index"] + U["sectors"] + U["xasset"]


def split_of(d):
    if ("2024-10-01" <= d <= "2024-10-31") or ("2025-03-01" <= d <= "2025-09-30"):
        return "FIT"
    if "2025-10-01" <= d <= "2026-11-27":
        return "CHECK"
    if "2023-01-03" <= d <= "2024-09-13":
        return "T2"
    return "none"


def no_locked(dates):
    d = pd.Series(list(dates)).astype(str)
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "locked block row found"


def _read(path, lo, hi, sym=None):
    f = pads.field("__index_level_0__") if sym is None else pads.field("ts")
    flt = (f >= pd.Timestamp(lo, tz=TZ)) & (f < pd.Timestamp(hi, tz=TZ)) & \
          ((f < pd.Timestamp(LOCK[0], tz=TZ)) | (f >= pd.Timestamp("2025-03-01", tz=TZ)))
    if sym is not None:
        flt = flt & (pads.field("symbol") == sym)
    b = pads.dataset(str(path), format="parquet").to_table(filter=flt).to_pandas()
    if sym is not None:
        b = b.drop(columns="symbol").set_index("ts")
    elif "__index_level_0__" in b.columns:
        b = b.set_index("__index_level_0__")
    b.index = pd.DatetimeIndex(b.index).tz_convert(TZ)
    return b[["open", "high", "low", "close", "volume"]]


def load(sym, split):
    """1-minute RTH bars for the history a split needs (prior days included for daily features)."""
    parts = []
    if split == "T2":
        if (FRESH / f"{sym}.parquet").exists():
            parts.append(_read(FRESH / f"{sym}.parquet", "2022-10-01", "2024-09-14"))
        if sym in U["xasset"]:
            parts.append(_read(MD / "xa_t2.parquet", "2022-10-01", "2024-09-14", sym))
    else:
        rngs = [("2024-09-16", "2024-11-01"), ("2025-03-01", "2025-10-01")] if split == "FIT" else [("2025-03-01", "2026-11-05")]
        for lo, hi in rngs:
            if (HIST / f"{sym}.parquet").exists():
                parts.append(_read(HIST / f"{sym}.parquet", lo, hi))
            if sym in ("HYG", "UUP"):
                parts.append(_read(MD / ("xa_fit1.parquet" if lo < "2025" else "xa_hist.parquet"), lo, hi, sym))
        if split == "CHECK":
            parts.append(_read(MD / "tail.parquet", "2026-11-05", "2026-11-28", sym))
    parts = [p for p in parts if len(p)]
    if not parts:
        return None
    b = pd.concat(parts)
    b = b[~b.index.duplicated()].sort_index()
    mm = (b.index.hour * 60 + b.index.minute).to_numpy() - 570
    b = b[(mm >= 0) & (mm < 390)]
    no_locked(np.unique(b.index.date.astype(str)))
    return b


def matrices(b, minbars):
    dates = b.index.date.astype(str)
    mm = (b.index.hour * 60 + b.index.minute).to_numpy() - 570
    ud, di = np.unique(dates, return_inverse=True)
    keep = (np.bincount(di) >= minbars) & ~np.isin(ud, list(HALF))
    M = {}
    for k in ("open", "high", "low", "close", "volume"):
        a = np.full((len(ud), 390), np.nan)
        a[di, mm] = b[k].to_numpy(float)
        M[k] = a[keep]
    ud = ud[keep]
    c = pd.DataFrame(M["close"]).T.ffill().T.to_numpy()
    fo = pd.DataFrame(M["open"]).T.bfill().T.to_numpy()[:, :1]
    c = np.where(np.isnan(c), fo, c)
    miss = np.isnan(M["close"])
    o = np.where(miss | np.isnan(M["open"]), c, M["open"]); h = np.where(miss, c, M["high"]); lo = np.where(miss, c, M["low"])
    v = np.where(miss, 0.0, M["volume"])
    return ud, o, h, lo, c, v


def segments(ud):
    dt = pd.to_datetime(ud)
    return np.r_[0, np.cumsum(np.diff(dt.values).astype("timedelta64[D]").astype(int) > 7)]


def shift(x, k, seg):
    """x shifted k sessions back within the same contiguous segment (nan across a segment break)."""
    y = np.full_like(x, np.nan, dtype=float)
    if k < len(x):
        y[k:] = x[:-k] if k else x
        ok = np.r_[np.zeros(k, bool), seg[k:] == seg[:-k]] if k else np.ones(len(x), bool)
        y[~ok] = np.nan
    return y


def roll_prior(x, n, minp, seg, fn="mean"):
    """rolling stat over the n PRIOR sessions within the segment."""
    out = np.full(len(x), np.nan)
    for s in np.unique(seg):
        m = seg == s
        r = getattr(pd.Series(x[m]).shift(1).rolling(n, min_periods=minp), fn)().to_numpy()
        out[m] = r
    return out


@njit(cache=True)
def walk(o, h, l, c, f, side, entry, stop, ie):
    for i in range(f, ie + 1):
        if side > 0:
            if i > f and o[i] <= stop:
                return o[i], 1
            if l[i] <= stop:
                return stop, 1
        else:
            if i > f and o[i] >= stop:
                return o[i], 1
            if h[i] >= stop:
                return stop, 1
    return c[ie], 0


@njit(cache=True)
def labels(o, h, l, c, dms, risk_pct, pwin, ie):
    """for each day x decision bar x side (0 long, 1 short) x stop width: gross R and kind for market (M) and passive
    (P) entries, passive fill minute (-1 = no fill)."""
    nd = o.shape[0]; nt = len(dms); ns = risk_pct.shape[1]
    GM = np.full((nd, nt, 2, ns), np.nan); KM = np.full((nd, nt, 2, ns), -1)
    GP = np.full((nd, nt, 2, ns), np.nan); KP = np.full((nd, nt, 2, ns), -1)
    FP = np.full((nd, nt, 2), -1)
    for d in range(nd):
        for t in range(nt):
            m = dms[t]
            lim = c[d, m]
            for sd in range(2):
                side = 1 if sd == 0 else -1
                f = -1
                for i in range(m + 1, min(m + pwin, ie) + 1):
                    if (side > 0 and l[d, i] <= lim - 0.01) or (side < 0 and h[d, i] >= lim + 0.01):
                        f = i
                        break
                FP[d, t, sd] = f
                for k in range(ns):
                    rp = risk_pct[d, k]
                    if not (rp > 0):
                        continue
                    em = o[d, m + 1]; risk = rp * lim
                    st = em - side * risk
                    x, kd = walk(o[d], h[d], l[d], c[d], m + 1, side, em, st, ie)
                    GM[d, t, sd, k] = side * (x - em) / risk; KM[d, t, sd, k] = kd
                    if f >= 0:
                        st = lim - side * risk
                        x, kd = walk(o[d], h[d], l[d], c[d], f, side, lim, st, ie)
                        GP[d, t, sd, k] = side * (x - lim) / risk; KP[d, t, sd, k] = kd
    return GM, KM, GP, KP, FP


def daily(ud, o, h, l, c, v):
    seg = segments(ud)
    O0 = o[:, 0]; Cd = c[:, 389]; Hd = h.max(1); Ld = l.min(1)
    pc = shift(Cd, 1, seg)
    tr = np.maximum(Hd, np.nan_to_num(pc, nan=Hd)) - np.minimum(Ld, np.nan_to_num(pc, nan=Ld))
    trp = tr / Cd
    atrp = roll_prior(trp, 20, 10, seg)
    D = {"seg": seg, "O0": O0, "Cd": Cd, "pc": pc, "atrp": atrp}
    with np.errstate(divide="ignore", invalid="ignore"):
        D["clv1"] = shift((Cd - Ld) / (Hd - Ld), 1, seg)
        D["rexp1"] = shift(trp, 1, seg) / atrp
        D["ret1"] = (pc / shift(Cd, 2, seg) - 1) / atrp
        D["ret2"] = (pc / shift(Cd, 3, seg) - 1) / atrp
        D["ret5"] = (pc / shift(Cd, 6, seg) - 1) / atrp
        intr = Cd / O0 - 1; on = O0 / pc - 1
        D["intr1"] = shift(intr, 1, seg) / atrp
        D["on1"] = shift(on, 1, seg) / atrp
        D["intr5"] = roll_prior(intr, 5, 5, seg, "sum") / atrp
        D["on5"] = roll_prior(on, 5, 5, seg, "sum") / atrp
        D["gap"] = on / atrp
        D["hi20"] = (pc / roll_prior(Hd, 20, 10, seg, "max") - 1) / atrp
        D["lo20"] = (pc / roll_prior(Ld, 20, 10, seg, "min") - 1) / atrp
        D["atr_pct"] = atrp * 100
        D["c20"] = Cd / roll_prior(Cd, 20, 10, seg)          # used for VXX level (prior closes only below)
        D["c20p"] = shift(Cd, 1, seg) / roll_prior(Cd, 20, 10, seg)
    return D


def intraday(o, h, l, c, v, D):
    """features at each decision bar (nd x nt)."""
    nd = o.shape[0]; atrp = D["atrp"][:, None]
    C = c[:, DM]
    tp = (h + l + c) / 3
    cv = np.cumsum(v, 1); cpv = np.cumsum(tp * v, 1)
    F = {}
    with np.errstate(divide="ignore", invalid="ignore"):
        vw = np.where(cv[:, DM] > 0, cpv[:, DM] / cv[:, DM], C)
        Hs = np.maximum.accumulate(h, 1)[:, DM]; Ls = np.minimum.accumulate(l, 1)[:, DM]
        F["r_open"] = (C / D["O0"][:, None] - 1) / atrp
        F["r_day"] = (C / D["pc"][:, None] - 1) / atrp
        F["r15"] = (C / c[:, DM - 15] - 1) / atrp
        F["r30"] = (C / c[:, DM - 29] - 1) / atrp
        F["vwd"] = (C / vw - 1) / atrp
        F["rpos"] = (C - Ls) / (Hs - Ls)
        F["drng"] = (Hs - Ls) / D["pc"][:, None] / atrp
        orh = h[:, :30].max(1)[:, None]; orl = l[:, :30].min(1)[:, None]
        F["or_w"] = np.repeat((orh - orl) / D["pc"][:, None] / atrp, len(DM), 1)
        F["or_pos"] = (C - (orh + orl) / 2) / (orh - orl)
        upv = np.cumsum(np.where(c > o, v, 0.0), 1)[:, DM]
        F["upv"] = upv / cv[:, DM]
        F["at_hi"] = (C >= Hs).astype(float); F["at_lo"] = (C <= Ls).astype(float)
        cvd = cv[:, DM]
        seg = D["seg"]
        rv = np.full_like(cvd, np.nan)
        for t in range(len(DM)):
            rv[:, t] = cvd[:, t] / roll_prior(cvd[:, t], 10, 5, seg)
        F["rvol"] = rv
        # same-time-of-day seasonality: return from this decision bar to the 15:55 exit on prior sessions
        fwd = (c[:, EXIT_I][:, None] / C - 1) / atrp
        F["sea1"] = np.stack([shift(fwd[:, t], 1, seg) for t in range(len(DM))], 1)
        F["sea10"] = np.stack([roll_prior(fwd[:, t], 10, 5, seg) for t in range(len(DM))], 1)
        F["y"] = fwd                                          # LABEL (normalised return to the exit), never a feature
        F["ret_bps"] = (c[:, EXIT_I][:, None] / C - 1) * 1e4  # LABEL
    return F, C


DFEAT = ["clv1", "rexp1", "ret1", "ret2", "ret5", "intr1", "on1", "intr5", "on5", "gap", "hi20", "lo20", "atr_pct"]
IFEAT = ["r_open", "r_day", "r15", "r30", "vwd", "rpos", "drng", "or_w", "or_pos", "upv", "at_hi", "at_lo", "rvol", "sea1", "sea10"]


def stock_rows(args):
    sym, split = args
    b = load(sym, split)
    if b is None or len(b) < 1000:
        return None
    ud, o, h, l, c, v = matrices(b, 350)
    if len(ud) < 30:
        return None
    D = daily(ud, o, h, l, c, v)
    F, C = intraday(o, h, l, c, v, D)
    rp = np.stack([s * D["atrp"] for s in STOPS], 1)
    GM, KM, GP, KP, FP = labels(o, h, l, c, DM, rp, PWIN, EXIT_I)
    sp = np.array([split_of(d) for d in ud])
    keep = (sp == split) & np.isfinite(D["atrp"]) & np.isfinite(D["ret5"])
    nd, nt = len(ud), len(DM)
    out = {"date": np.repeat(ud, nt), "t": np.tile(np.arange(nt), nd), "price": C.ravel().astype(np.float32)}
    for k in DFEAT:
        out[k] = np.repeat(D[k], nt).astype(np.float32)
    for k in IFEAT + ["y", "ret_bps"]:
        out[k] = F[k].ravel().astype(np.float32)
    for si, s in enumerate(STOPS):
        for sd, sn in enumerate("LS"):
            tag = f"{sn}{int(s * 10):02d}"
            out[f"gM_{tag}"] = GM[:, :, sd, si].ravel().astype(np.float32); out[f"kM_{tag}"] = KM[:, :, sd, si].ravel().astype(np.int8)
            out[f"gP_{tag}"] = GP[:, :, sd, si].ravel().astype(np.float32); out[f"kP_{tag}"] = KP[:, :, sd, si].ravel().astype(np.int8)
    for sd, sn in enumerate("LS"):
        out[f"fP_{sn}"] = FP[:, :, sd].ravel().astype(np.int16)
    df = pd.DataFrame(out)
    df = df[np.repeat(keep, nt)]
    df.insert(0, "sym", sym)
    return df


def ctx_rows(args):
    """context ticker features at each decision bar (raw returns in %, not ATR units)."""
    sym, split = args
    b = load(sym, split)
    if b is None or len(b) < 1000:
        return None
    ud, o, h, l, c, v = matrices(b, 350 if sym not in U["xasset"] else 60)
    D = daily(ud, o, h, l, c, v)
    C = c[:, DM]
    tp = (h + l + c) / 3; cv = np.cumsum(v, 1); cpv = np.cumsum(tp * v, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        vw = np.where(cv[:, DM] > 0, cpv[:, DM] / cv[:, DM], C)
        X = {"o": (C / D["O0"][:, None] - 1) * 100, "d": (C / D["pc"][:, None] - 1) * 100, "30": (C / c[:, DM - 29] - 1) * 100,
             "vw": (C / vw - 1) * 100, "lvl": np.repeat(D["c20p"][:, None], len(DM), 1),
             "atr": np.repeat(D["atr_pct"][:, None], len(DM), 1)}
    nd, nt = len(ud), len(DM)
    df = pd.DataFrame({"date": np.repeat(ud, nt), "t": np.tile(np.arange(nt), nd)})
    for k, a in X.items():
        df[f"{sym}_{k}"] = a.ravel().astype(np.float32)
    # SPY day type (open -> close) for result splits only
    if sym == "SPY":
        r = (c[:, 389] / o[:, 0] - 1) * 100
        df["daytype"] = np.repeat(np.where(r > 0.3, "up", np.where(r < -0.3, "down", "flat")), nt)
    return df.set_index(["date", "t"])


def build(split, outp):
    with Pool(4) as p:
        st = [d for d in p.map(stock_rows, [(s, split) for s in U["stocks"]]) if d is not None]
        cx = [d for d in p.map(ctx_rows, [(s, split) for s in CTX]) if d is not None]
    df = pd.concat(st, ignore_index=True)
    ctx = pd.concat(cx, axis=1)
    no_locked(df.date.unique())
    # context features
    keep_ctx = {}
    for s in ("SPY", "QQQ", "IWM"):
        for k in ("o", "d", "30", "vw"):
            keep_ctx[f"{s}_{k}"] = ctx[f"{s}_{k}"]
    for s in ("VXX", "UVXY"):
        for k in ("o", "30", "lvl"):
            keep_ctx[f"{s}_{k}"] = ctx[f"{s}_{k}"]
    for s in ("TLT", "GLD", "HYG", "UUP"):
        for k in ("o", "30"):
            keep_ctx[f"{s}_{k}"] = ctx[f"{s}_{k}"]
    keep_ctx["daytype"] = ctx["daytype"]
    # sector ranks among the 11 by return from the open
    so = ctx[[f"{e}_o" for e in U["sectors"]]]
    srank = so.rank(axis=1, pct=True)
    C = pd.DataFrame(keep_ctx).reset_index()
    df = df.merge(C, on=["date", "t"], how="left")
    sec = df.sym.map(SMAP)
    idx = pd.MultiIndex.from_arrays([df.date, df.t])
    for k in ("o", "30", "vw", "atr"):
        tab = ctx[[f"{e}_{k}" for e in U["sectors"]]]
        tab.columns = U["sectors"]
        st_ = tab.stack()
        df[f"sec_{k}"] = st_.reindex(pd.MultiIndex.from_arrays([df.date, df.t, sec])).to_numpy().astype(np.float32)
    srank.columns = U["sectors"]
    df["sec_rank"] = srank.stack().reindex(pd.MultiIndex.from_arrays([df.date, df.t, sec])).to_numpy().astype(np.float32)
    atr = df.atr_pct.astype(float)
    df["rs_sec_o"] = (df.r_open - df.sec_o / atr).astype(np.float32)          # stock vs its sector, ATR units
    df["rs_sec_30"] = (df.r30 - df.sec_30 / atr).astype(np.float32)
    df["rs_spy_o"] = (df.r_open - df.SPY_o / atr).astype(np.float32)
    g = df.groupby(["date", "t", sec.rename("sec")])
    df["rs_peer_o"] = (df.r_open - g.r_open.transform("mean")).astype(np.float32)
    df["rs_peer_30"] = (df.r30 - g.r30.transform("mean")).astype(np.float32)
    gb = df.groupby(["date", "t"])
    df["br_vwap"] = gb.vwd.transform(lambda x: (x > 0).mean()).astype(np.float32)
    df["br_up"] = gb.r_day.transform(lambda x: (x > 0).mean()).astype(np.float32)
    df["br_r30"] = gb.r30.transform("mean").astype(np.float32)
    df["br_disp"] = gb.r_open.transform("std").astype(np.float32)
    df["br_hilo"] = (gb.at_hi.transform("mean") - gb.at_lo.transform("mean")).astype(np.float32)
    for k in ("r_open", "r30", "rs_sec_o", "vwd", "gap", "ret5", "intr1", "on1"):
        df[f"cs_{k}"] = gb[k].rank(pct=True).astype(np.float32)
    df["sec"] = sec.astype("category")
    df["sym"] = df.sym.astype("category")
    df.to_parquet(outp, index=False)
    print(split, df.shape, df.date.nunique(), "days", df.sym.nunique(), "syms", flush=True)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
