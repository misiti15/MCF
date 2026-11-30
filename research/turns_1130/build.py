"""TURNS_1130 build (PREREG.md). Per symbol: clock-I stretch events (5-minute bars from 1-minute RTH bars) with indicator
state for bars k = 0..12 after the stretch bar, the turn label / label trade / forward returns at k = 0 and the setup
geometry outcome at every k; clock-D (daily) stretch events with indicators and labels. UP events are computed on
reflected prices (p' = K - p) so one code path gives the "pro-turn" orientation for both directions.
Locked block 2024-11-01..2025-02-28 filtered at load (pyarrow) and asserted absent.
Usage: python build.py OUTDIR [NSYM_LIMIT]. Educational only - not financial advice."""
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as pads
from numba import njit

TZ = "America/New_York"
LOCK = ("2024-11-01", "2025-02-28")
SRC = {"t1": Path("/home/user/MCF/data/cache_hist/1Min"), "t2": Path("/home/user/MCF/data/cache_fresh/1Min")}
STRETCH_I, M_I, KMAX = 1.0, 0.5, 12
STRETCH_D, M_D, HZ_D = 2.0, 1.0, 5
SPY5 = {}
SPYD = {}


def no_locked(dates):
    d = pd.Series(list(dates)).astype(str)
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "locked block row found"


def load(p):
    f = pads.field("__index_level_0__")
    flt = (f < pd.Timestamp(LOCK[0], tz=TZ)) | (f >= pd.Timestamp("2025-03-01", tz=TZ))
    b = pads.dataset(str(p), format="parquet").to_table(filter=flt).to_pandas()
    if "__index_level_0__" in b.columns:
        b = b.set_index("__index_level_0__")
    b.index = pd.DatetimeIndex(b.index).tz_convert(TZ)
    b = b[~b.index.duplicated()].sort_index()
    mm = (b.index.hour * 60 + b.index.minute).to_numpy() - 570
    b = b[(mm >= 0) & (mm < 390)]
    no_locked(np.unique(b.index.date.astype(str)))
    return b


@njit(cache=True)
def walk(o, h, l, c, i0, ie, stop, tgt):
    """long from o[i0]; stop-first on a bar touching both; gap through stop fills at the open, gap through target
    fills at the target (conservative). returns (px, kind 1=stop 2=target 0=time at c[ie])."""
    for i in range(i0, ie + 1):
        if o[i] <= stop:
            return o[i], 1
        if l[i] <= stop:
            return stop, 1
        if h[i] >= tgt:
            return tgt, 2
    return c[ie], 0


def rsi(c, n):
    d = np.diff(c, prepend=c[0])
    up = pd.Series(np.maximum(d, 0)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    dn = pd.Series(np.maximum(-d, 0)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        r = 100 - 100 / (1 + up / dn)
    r[dn == 0] = 100.0
    r[:n * 3] = np.nan
    return r


def indicators(o, h, l, c):
    """continuous-series indicators (state uses bars up to and including each bar)."""
    s = pd.Series(c)
    out = {"rsi2": rsi(c, 2), "rsi5": rsi(c, 5), "rsi14": rsi(c, 14)}
    macd = s.ewm(span=12, adjust=False).mean() - s.ewm(span=26, adjust=False).mean()
    hist = (macd - macd.ewm(span=9, adjust=False).mean()).to_numpy().copy()
    hist[:40] = np.nan
    out["hist"] = hist
    m = s.rolling(20).mean(); sd = s.rolling(20).std(ddof=0)
    lo = (m - 2 * sd).to_numpy(); hi = (m + 2 * sd).to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        out["pctb"] = (c - lo) / (hi - lo)
    out["bblo"] = lo
    ll = pd.Series(l).rolling(14).min().to_numpy(); hh = pd.Series(h).rolling(14).max().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        k = 100 * (c - ll) / (hh - ll)
    out["stk"] = k
    out["std"] = pd.Series(k).rolling(3).mean().to_numpy()
    return out


def daily_table(b):
    dates = b.index.date.astype(str)
    mm = (b.index.hour * 60 + b.index.minute).to_numpy() - 570
    tp = (b.high + b.low + b.close).to_numpy() / 3
    g = pd.DataFrame({"d": dates, "o": b.open.to_numpy(), "h": b.high.to_numpy(), "l": b.low.to_numpy(),
                      "c": b.close.to_numpy(), "v": b.volume.to_numpy(), "pv": tp * b.volume.to_numpy(),
                      "dv": (b.close * b.volume).to_numpy(), "m0": mm})
    D = g.groupby("d").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), v=("v", "sum"),
                           pv=("pv", "sum"), dv=("dv", "sum"), m0=("m0", "first"), n=("m0", "size"))
    D["vw"] = D.pv / D.v.where(D.v > 0)
    dt = pd.to_datetime(D.index)
    D["seg"] = np.r_[0, np.cumsum(np.diff(dt.values).astype("timedelta64[D]").astype(int) > 7)]
    gs = D.groupby("seg")
    pc = gs.c.shift(1)
    tr = np.maximum(D.h, pc) - np.minimum(D.l, pc)
    D["pc"] = pc
    D["atr"] = D.assign(tr=tr).groupby("seg").tr.transform(lambda x: x.shift(1).rolling(14, min_periods=14).mean())
    D["adv20"] = gs.dv.transform(lambda x: x.shift(1).rolling(20, min_periods=20).mean())
    D["segpos"] = gs.cumcount()
    return D


def five_min(b):
    """5-minute bars per session (slot = minute // 5) plus the 1-minute index of each bar's last minute."""
    dates = b.index.date.astype(str)
    mm = (b.index.hour * 60 + b.index.minute).to_numpy() - 570
    v = b.volume.to_numpy(float)
    tp = (b.high + b.low + b.close).to_numpy() / 3
    starts = np.flatnonzero(np.r_[True, dates[1:] != dates[:-1]])
    dayid = np.cumsum(np.r_[True, dates[1:] != dates[:-1]]) - 1
    cpv = np.cumsum(tp * v); cv = np.cumsum(v)
    base_pv = cpv[starts][dayid] - (tp * v)[starts][dayid]; base_v = cv[starts][dayid] - v[starts][dayid]
    with np.errstate(divide="ignore", invalid="ignore"):
        vw1 = (cpv - base_pv) / (cv - base_v)
    vw1 = np.where(np.isfinite(vw1), vw1, b.close.to_numpy())
    df = pd.DataFrame({"d": dates, "s": mm // 5, "o": b.open.to_numpy(), "h": b.high.to_numpy(),
                       "l": b.low.to_numpy(), "c": b.close.to_numpy(), "v": v, "vw": vw1, "i1": np.arange(len(b))})
    F = df.groupby(["d", "s"], sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"),
                                              v=("v", "sum"), vw=("vw", "last"), i1=("i1", "last")).reset_index()
    return F


def slot_median(F):
    piv = F.pivot(index="d", columns="s", values="v")
    med = piv.rolling(20, min_periods=10).median().shift(1)
    return med


def feats_row(j, o, h, l, c, v, vw, R, g0, atr, med_row, slots, dopen, hrun, hidx):
    """indicator values at bar j of the session (global index g0 + j)."""
    g = g0 + j
    f = {}
    f["rsi2"] = R["rsi2"][g]; f["rsi5"] = R["rsi5"][g]; f["rsi14"] = R["rsi14"][g]
    f["rsi5_turn"] = R["rsi5"][g] - R["rsi5"][g - 1] if g >= 1 else np.nan
    f["vwap_dist"] = (c[j] - vw[j]) / atr
    rec = 0.0
    for i in range(max(1, j - 2), j + 1):
        if c[i] > vw[i] and c[i - 1] <= vw[i - 1]:
            rec = 1.0
    f["vwap_reclaim"] = rec
    md = med_row[slots[j]] if med_row is not None else np.nan
    f["vol_tod"] = v[j] / md if md and md > 0 else np.nan
    i3 = range(max(0, j - 2), j + 1)
    m3 = sum(med_row[slots[i]] for i in i3) if med_row is not None else np.nan
    f["vol3_tod"] = sum(v[i] for i in i3) / m3 if m3 and m3 > 0 else np.nan
    a = max(0, j - 5)
    vs = v[a:j + 1].sum()
    f["upvol6"] = v[a:j + 1][c[a:j + 1] > o[a:j + 1]].sum() / vs if vs > 0 else np.nan
    rng = h[j] - l[j]
    f["lwick"] = (min(o[j], c[j]) - l[j]) / rng if rng > 0 else 0.5
    f["engulf"] = float(j >= 1 and c[j] > o[j] and c[j - 1] < o[j - 1] and c[j] >= o[j - 1] and o[j] <= c[j - 1])
    f["higher_low"] = float(j >= 2 and min(l[j], l[j - 1]) > l[:j - 1].min())
    f["brk3"] = float(j >= 1 and c[j] > h[max(0, j - 3):j].max())
    f["macd_turn"] = (R["hist"][g] - R["hist"][g - 1]) / atr if g >= 1 else np.nan
    f["bb_pctb"] = R["pctb"][g]
    f["bb_reentry"] = float(g >= 1 and c[j - 1] < R["bblo"][g - 1] and c[j] > R["bblo"][g]) if j >= 1 else 0.0
    f["stoch_k"] = R["stk"][g]
    f["stoch_cross"] = float(g >= 1 and R["stk"][g] > R["std"][g] and R["stk"][g - 1] <= R["std"][g - 1])
    f["stretch_atr"] = (hrun - c[j]) / atr
    f["speed"] = float(j - hidx)
    f["tod"] = float(slots[j] * 5 + 5)
    f["dist_open"] = (c[j] - dopen) / atr
    return f


def intraday(F, D, K, sym, tag, refl, b1):
    """events for one direction. refl: prices already reflected if True (UP events)."""
    O, H, L, C, V, VW = (F[k].to_numpy(float) for k in ("o", "h", "l", "c", "v", "vw"))
    R = indicators(O, H, L, C)
    med = slot_median(F)
    o1, h1, l1, c1 = b1[:4]
    mm1 = b1[4]
    dates = F.d.to_numpy(); slots = F.s.to_numpy(); i1 = F.i1.to_numpy()
    starts = np.flatnonzero(np.r_[True, dates[1:] != dates[:-1]]); ends = np.r_[starts[1:], len(dates)]
    rows = []
    for s, e in zip(starts, ends):
        d = dates[s]
        if d not in D.index:
            continue
        r = D.loc[d]
        if not (r.adv20 >= 20e6) or not (r.atr == r.atr) or not (r.pc == r.pc) or r.pc < 5 or r.m0 != 0:
            continue
        if e - s < 70 or slots[s] != 0:
            continue
        atr = r.atr
        o, h, l, c, v, vw, sl = O[s:e], H[s:e], L[s:e], C[s:e], V[s:e], VW[s:e], slots[s:e]
        hrun = np.maximum.accumulate(h)
        tclose = sl * 5 + 5
        cand = np.flatnonzero((tclose >= 30) & (tclose <= 300) & (c <= hrun - STRETCH_I * atr))
        if not len(cand):
            continue
        je = cand[0]
        med_row = med.reindex(columns=range(78)).loc[d].to_numpy() if d in med.index else None
        # 1-minute session span
        day1 = np.flatnonzero(b1[5] == b1[5][i1[s]])
        lo1, hi1 = day1[0], day1[-1]
        iec = np.flatnonzero(mm1[lo1:hi1 + 1] <= 385)
        if not len(iec):
            continue
        ie = lo1 + iec[-1]
        dopen = o[0]
        for k in range(0, KMAX + 1):
            j = je + k
            if j >= len(c) or tclose[j] > 330:
                break
            ent_i = i1[s + j] + 1
            if ent_i > ie or b1[5][ent_i] != b1[5][i1[s]]:
                break
            hj = hrun[j]; hidx = int(np.flatnonzero(h[:j + 1] == hj)[-1])
            f = feats_row(j, o, h, l, c, v, vw, R, s, atr, med_row, sl, dopen, hj, hidx)
            ent = o1[ent_i]
            swing = l[:j + 1].min()
            stop = min(swing - 0.10 * atr, ent - 0.25 * atr)
            risk = ent - stop
            px, kd = walk(o1, h1, l1, c1, ent_i, ie, stop, ent + 2 * risk)
            rec = dict(symbol=sym, date=d, tag=tag, dirn="UP" if refl else "DOWN", k=k, atr=atr, adv20=r.adv20,
                       ent=(K - ent) if refl else ent, risk=risk, sR=(px - ent) / risk, skind=int(kd),
                       sx=(K - px) if refl else px, smin=int(mm1[ent_i]), **f)
            if k == 0:
                m = M_I * atr
                px2, kd2 = walk(o1, h1, l1, c1, ent_i, ie, ent - m, ent + m)
                rec.update(y=int(kd2 == 2), y3=int(kd2), ltR=(px2 - ent) / m, ltx=(K - px2) if refl else px2)
                for hz in (15, 30, 60):
                    ix = ent_i + hz - 1
                    ok = ix <= ie and b1[5][ix] == b1[5][ent_i]
                    rec[f"fw{hz}"] = (c1[ix] - ent) / atr if ok else np.nan
                    rec[f"fwbp{hz}"] = (c1[ix] - ent) / (K - ent if refl else ent) * 1e4 if ok else np.nan
            rows.append(rec)
    return rows


def daily_events(D, K, sym, tag, refl, spyd):
    o, h, l, c, v, vw = (D[k].to_numpy(float) for k in ("o", "h", "l", "c", "v", "vw"))
    R = indicators(o, h, l, c)
    seg = D.seg.to_numpy(); segpos = D.segpos.to_numpy(); dates = D.index.to_numpy()
    atrs = D.atr.to_numpy(); adv = D.adv20.to_numpy(); pcs = D.pc.to_numpy()
    n = len(c)
    hh10 = pd.Series(h).rolling(10).max().to_numpy()
    q = c <= hh10 - STRETCH_D * atrs
    vmed = pd.Series(v).shift(1).rolling(20, min_periods=20).median().to_numpy()
    rows = []
    for t in range(n):
        if not q[t] or (t >= 1 and q[t - 1] and seg[t - 1] == seg[t]):
            continue
        if segpos[t] < 40 or not (adv[t] >= 20e6) or not (atrs[t] == atrs[t]) or t + HZ_D >= n:
            continue
        if seg[t + HZ_D] != seg[t]:
            continue
        rp = (K - c[t]) if refl else c[t]
        if rp < 5:
            continue
        atr = atrs[t]
        f = {"rsi2": R["rsi2"][t], "rsi5": R["rsi5"][t], "rsi14": R["rsi14"][t],
             "rsi5_turn": R["rsi5"][t] - R["rsi5"][t - 1], "vwap_dist": (c[t] - vw[t]) / atr,
             "vwap_reclaim": float(c[t] > vw[t]), "vol_tod": v[t] / vmed[t] if vmed[t] > 0 else np.nan,
             "vol3_tod": v[t - 2:t + 1].sum() / (3 * vmed[t]) if vmed[t] > 0 else np.nan}
        vs = v[t - 4:t + 1].sum()
        f["upvol6"] = v[t - 4:t + 1][c[t - 4:t + 1] > o[t - 4:t + 1]].sum() / vs if vs > 0 else np.nan
        rng = h[t] - l[t]
        f["lwick"] = (min(o[t], c[t]) - l[t]) / rng if rng > 0 else 0.5
        f["engulf"] = float(c[t] > o[t] and c[t - 1] < o[t - 1] and c[t] >= o[t - 1] and o[t] <= c[t - 1])
        f["higher_low"] = float(l[t] > l[t - 1])
        f["brk3"] = float(c[t] > h[t - 1])
        f["macd_turn"] = (R["hist"][t] - R["hist"][t - 1]) / atr
        f["bb_pctb"] = R["pctb"][t]
        f["bb_reentry"] = float(c[t - 1] < R["bblo"][t - 1] and c[t] > R["bblo"][t])
        f["stoch_k"] = R["stk"][t]
        f["stoch_cross"] = float(R["stk"][t] > R["std"][t] and R["stk"][t - 1] <= R["std"][t - 1])
        f["stretch_atr"] = (hh10[t] - c[t]) / atr
        w = h[t - 9:t + 1]
        f["speed"] = float(9 - np.flatnonzero(w == w.max())[-1])
        d = dates[t]; d5 = dates[t - 5]
        cr, cr5 = (K - c[t], K - c[t - 5]) if refl else (c[t], c[t - 5])
        sp = spyd.get(d, np.nan) / spyd.get(d5, np.nan) - 1 if d5 in spyd else np.nan
        rs = (cr / cr5 - 1) - sp
        f["rs_spy"] = -rs if refl else rs
        # label: enter next open, +/-1 ATR within 5 sessions
        e = o[t + 1]; m = M_D * atr; stp, tg = e - m, e + m
        px, kd = c[t + HZ_D], 0
        for i in range(t + 1, t + HZ_D + 1):
            if i > t + 1 and o[i] <= stp:
                px, kd = o[i], 1; break
            if i > t + 1 and o[i] >= tg:
                px, kd = tg, 2; break
            if l[i] <= stp:
                px, kd = stp, 1; break
            if h[i] >= tg:
                px, kd = tg, 2; break
        rec = dict(symbol=sym, date=d, tag=tag, dirn="UP" if refl else "DOWN", atr=atr, adv20=adv[t],
                   ent=(K - e) if refl else e, y=int(kd == 2), y3=int(kd), ltR=(px - e) / m,
                   fw1=(c[t + 1] - e) / atr, fw3=(c[t + 3] - e) / atr, fw5=(c[t + 5] - e) / atr, **f)
        rows.append(rec)
    return rows


def init(spy5, spyd):
    SPY5.update(spy5); SPYD.update(spyd)


def work(args):
    tag, sym = args
    try:
        b = load(SRC[tag] / f"{sym}.parquet")
    except Exception:  # noqa: BLE001
        return None
    if len(b) < 5000:
        return None
    D = daily_table(b)
    F = five_min(b)
    mm1 = (b.index.hour * 60 + b.index.minute).to_numpy() - 570
    dates1 = b.index.date.astype(str)
    dnum = np.cumsum(np.r_[True, dates1[1:] != dates1[:-1]])
    O1, H1, L1, C1 = (b[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    K = 3.0 * float(np.nanmax(H1))
    out_i, out_d = [], []
    for refl in (False, True):
        if refl:
            Fr = F.copy()
            Fr["o"], Fr["h"], Fr["l"], Fr["c"], Fr["vw"] = K - F.o, K - F.l, K - F.h, K - F.c, K - F.vw
            Dr = D.copy()
            Dr["o"], Dr["h"], Dr["l"], Dr["c"], Dr["vw"] = K - D.o, K - D.l, K - D.h, K - D.c, K - D.vw
            b1 = (K - O1, K - L1, K - H1, K - C1, mm1, dnum)
        else:
            Fr, Dr, b1 = F, D, (O1, H1, L1, C1, mm1, dnum)
        out_i += intraday(Fr, D, K, sym, tag, refl, b1)
        out_d += daily_events(Dr, K, sym, tag, refl, SPYD)
    I = pd.DataFrame(out_i); Dd = pd.DataFrame(out_d)
    if len(I):
        # gap and relative strength from original prices, negated for UP
        D2 = D[["o", "pc"]]
        gp = (D2.o / D2.pc - 1).to_dict()
        I["gap"] = I.date.map(gp) * np.where(I.dirn == "UP", -1, 1)
        F_c = F.set_index(["d", "s"]).c.to_dict(); F_o = D.o.to_dict()
        rs = []
        for d, tod in zip(I.date.to_numpy(), I.tod.to_numpy()):
            s = int(tod // 5 - 1); sp = SPY5.get(d)
            if sp is None or s not in sp[1]:
                rs.append(np.nan); continue
            rs.append((F_c[(d, s)] / F_o[d] - 1 - (sp[1][s] / sp[0] - 1)) * 100)
        I["rs_spy"] = np.array(rs) * np.where(I.dirn == "UP", -1, 1)
    if len(Dd):
        Dd["gap"] = Dd.date.map((D.o / D.pc - 1).to_dict()) * np.where(Dd.dirn == "UP", -1, 1)
    return I, Dd


def spy_tables():
    s5, sd = {}, {}
    for tag in ("t2", "t1"):
        b = load(SRC[tag] / "SPY.parquet")
        F = five_min(b)
        for d, x in F.groupby("d"):
            s5[d] = (x.o.iloc[0], dict(zip(x.s.to_numpy(), x.c.to_numpy())))
        D = daily_table(b)
        sd.update(D.c.to_dict())
    return s5, sd


if __name__ == "__main__":
    OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else None
    s5, sd = spy_tables()
    no_locked(s5.keys())
    jobs = [(tag, p.stem) for tag in ("t1", "t2") for p in sorted(SRC[tag].glob("*.parquet"))]
    if lim:
        jobs = jobs[:lim] + [j for j in jobs if j[0] == "t2"][:lim]
    I, Dd = [], []
    with Pool(4, initializer=init, initargs=(s5, sd)) as pool:
        for n, res in enumerate(pool.imap_unordered(work, jobs, chunksize=2)):
            if res is not None:
                if len(res[0]):
                    I.append(res[0])
                if len(res[1]):
                    Dd.append(res[1])
            if n % 100 == 0:
                print(n, len(jobs), flush=True)
    I = pd.concat(I, ignore_index=True); Dd = pd.concat(Dd, ignore_index=True)
    no_locked(I.date.unique()); no_locked(Dd.date.unique())
    for col in I.columns:
        if I[col].dtype == np.float64:
            I[col] = I[col].astype(np.float32)
    I.to_parquet(OUT / "intraday.parquet"); Dd.to_parquet(OUT / "daily.parquet")
    print("intraday rows", len(I), "events", int((I.k == 0).sum()), "daily events", len(Dd))
