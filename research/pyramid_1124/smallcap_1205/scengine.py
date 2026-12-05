"""SMALLCAP_1205 SC5 walk (PREREG section 3; disclosed ENG1-A deviation, labelled SC5): signals from 5-minute RTH bars,
entry at the next bar open, pessimistic 5-minute exit walk, LR8 / LIVE-L / SC costs, testing-book filters.
Educational only - not financial advice.

    python scengine.py WINDOW CONFIGS(comma|all) OUT.parquet [ctrl]
"""
from __future__ import annotations
import json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import sclib as L

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round4_1204"))
import r4lib as L4  # noqa: E402  (livel_cost, lr8_cost, dstats: unchanged)

SPREAD = json.load(open(HERE / "out/spread_cells.json"))
PB = [1, 2, 5, 10, 20, 50.0001]; PBL = ["1-2", "2-5", "5-10", "10-20", "20-50"]
AB = [2e6, 5e6, 20e6, 1e18]; ABL = ["2-5M", "5-20M", "20M+"]
NB = 78          # RTH 5-minute bars, k = 0 (09:30) .. 77 (15:55)
FLAT = 76        # close of the 15:50 bar = 15:55
RISK = 125.0

# config: side, exit, decision-bar window [k0, k1] (decision at close of bar k = 09:35 + 5k)
CFG = {
    "GG1": (1, "holdtr", 3, 11), "GG0": (1, "holdtr", 0, 2), "FP1": (1, "holdtr", 3, 47), "XF1": (-1, "hold", 5, 29),
    "VL1": (-1, "hold", 5, 53), "VR1": (1, "holdtr", 5, 53), "HCL": (1, "t1s1", 3, 59), "HFS": (-1, "t1s1", 3, 59),
    "HCS": (-1, "t1s1", 3, 59), "HFL": (1, "t1s1", 3, 59), "D2CL": (1, "holdtr", 3, 11), "D2FS": (-1, "hold", 3, 17),
    "D2CS": (-1, "holdtr", 3, 11), "LSL": (1, "hold", 65, 65), "LSS": (-1, "hold", 65, 65),
}
EXTRA_CFG: dict = {}     # refinements (PREREG_ADD1): id -> (side, exit, k0, k1, cond_fn(X, f, base_masks), R x ATR)


def _d1u(f):
    return (f["pd_ret"] >= 0.15) and (f["pd_ret_atr"] >= 2.0) and (f["pd_vr"] >= 3.0) and (f["pd_clpos"] >= 0.7)


def _lsl(X, f, top, cvmin):
    c, hod, lod = X["c"], X["hod"], X["lod"]
    return (c - X["O"] >= 1.5 * f["atr"]) & (c >= hod - top * (hod - lod)) & (X["cv"] >= cvmin)


# PREREG_ADD1 (2026-12-05, committed before these were scored)
EXTRA_CFG.update({
    "D2CLa": (1, "holdtr", 3, 17, lambda X, f, m: m["D2CL"] & (X["O"] >= f["pc"]), 0.25),
    "D2CLb": (1, "hold", 3, 11, lambda X, f, m: m["D2CL"], 0.5),
    "LSLa": (1, "hold", 65, 65, lambda X, f, m: _lsl(X, f, 0.2, 0.5), 0.25),
    "LSLb": (1, "hold", 65, 65, lambda X, f, m: _lsl(X, f, 0.1, 0.5), 0.5),
})


def masks(X, f):
    """X: per-bar arrays for one name-day; f: daily features row. Returns {cfg: bool array over k}."""
    c, h, l, o = X["c"], X["h"], X["l"], X["o"]
    O, PC, A = X["O"], f["pc"], f["atr"]
    hod, lod, phod, plod = X["hod"], X["lod"], X["phod"], X["plod"]
    vw, cv = X["vwap"], X["cv"]
    k = np.arange(NB)
    gap_ok = (O / PC - 1 >= 0.10) and (O - PC >= 1.5 * A) and (X["pmv"] >= 0.10)
    m = {}
    newhi = c > phod
    m["GG1"] = gap_ok & newhi & (c > vw)
    m["GG0"] = m["GG1"]
    m["FP1"] = (hod - PC >= 2 * A) & (cv >= 0.5) & (X["hodk"] <= k - 2) & (hod - c >= 0.5 * A) & (hod - c <= 1.5 * A) \
        & (c >= vw) & (c > np.r_[np.inf, X["hf"][:-1]])
    m["XF1"] = (c - O >= 2.5 * A)
    m["VL1"] = (hod - O >= 1.5 * A) & (X["hodk"] <= 11) & (c < vw)
    m["VR1"] = (O - lod >= 1.5 * A) & (X["lodk"] <= 11) & (c > vw)
    dc = c - np.r_[np.nan, c[:-1]]
    vs = X["v"] / f["advsh20"]
    up = (dc >= 0.75 * A) & (vs >= 0.05) & (c - min(O, PC) >= 1.5 * A)
    dn = (-dc >= 0.75 * A) & (vs >= 0.05) & (max(O, PC) - c >= 1.5 * A)
    m["HCL"] = up; m["HFS"] = up; m["HCS"] = dn; m["HFL"] = dn
    d1u = (f["pd_ret"] >= 0.15) and (f["pd_ret_atr"] >= 2.0) and (f["pd_vr"] >= 3.0) and (f["pd_clpos"] >= 0.7)
    d1d = (f["pd_ret"] <= -0.15) and (f["pd_ret_atr"] <= -2.0) and (f["pd_vr"] >= 3.0) and (f["pd_clpos"] <= 0.3)
    m["D2CL"] = d1u & (c > vw) & newhi
    m["D2FS"] = d1u & (c < vw) & (c < O)
    m["D2CS"] = d1d & (c < vw) & (c < plod)
    rng = hod - lod
    m["LSL"] = (c - O >= 1.5 * A) & (c >= hod - 0.1 * rng) & (cv >= 1.0)
    m["LSS"] = (O - c >= 1.5 * A) & (c <= lod + 0.1 * rng) & (cv >= 1.0)
    for cid, spec in EXTRA_CFG.items():
        m[cid] = spec[4](X, f, m)
    return m


def prep(g, f):
    """g: 5-minute bars of one name-day (m = minutes from 09:30 ET to bar start). -> per-bar arrays or None."""
    pm = g[g.m < 0]
    r = g[(g.m >= 0) & (g.m < 390)]
    if not len(r) or r.m.min() > 10:
        return None
    k = (r.m.to_numpy() // 5).astype(int)
    o = np.full(NB, np.nan); h = o.copy(); l = o.copy(); c = o.copy(); v = np.zeros(NB)
    o[k], h[k], l[k], c[k], v[k] = r.o, r.h, r.l, r.c, r.v
    O = float(r.o.iloc[0])
    cf = pd.Series(c).ffill().to_numpy()
    hf = np.where(np.isnan(h), cf, h); lf = np.where(np.isnan(l), cf, l)
    hod = np.fmax.accumulate(hf); lod = np.fmin.accumulate(lf)
    hod = np.maximum(hod, O); lod = np.minimum(lod, O)
    phod = np.r_[O, hod[:-1]]; plod = np.r_[O, lod[:-1]]
    hodk = np.array([int(np.argmax(hf[:i + 1] >= hod[i] - 1e-9)) for i in range(NB)])
    lodk = np.array([int(np.argmax(lf[:i + 1] <= lod[i] + 1e-9)) for i in range(NB)])
    tp = np.where(np.isnan(h), 0, (hf + lf + cf) / 3)
    cvol = np.cumsum(v)
    vwap = np.where(cvol > 0, np.cumsum(tp * v) / np.where(cvol > 0, cvol, 1), O)
    rngs = pd.Series(np.where(np.isnan(h), np.nan, h - l)).rolling(6, min_periods=1).mean().to_numpy()
    return dict(o=o, h=h, l=l, c=cf, v=v, O=O, hod=hod, lod=lod, phod=phod, plod=plod, hodk=hodk, lodk=lodk,
                vwap=vwap, cv=cvol / f["advsh20"], pmv=float(pm.v.sum()) / f["advsh20"], atr5=rngs, hf=hf, lf=lf)


def walk(X, k, side, ex, R):
    """entry at the open of the first bar after k; returns (entry, exit, kind, entry_bar, exit_bar) or None."""
    o, h, l, c = X["o"], X["h"], X["l"], X["c"]
    j0 = next((j for j in range(k + 1, FLAT + 1) if not np.isnan(o[j])), None)
    if j0 is None or (ex == "t1s1" and j0 > min(FLAT, k + 12)):
        return None
    e = float(o[j0]); stop = e - side * R; tgt = e + side * R if ex == "t1s1" else None
    thr = max(0.01, 0.0003 * e)
    best = e; last = FLAT if ex != "t1s1" else min(FLAT, k + 12)
    for j in range(j0, last + 1):
        if np.isnan(h[j]):
            continue
        if side > 0:
            if o[j] <= stop: return e, float(o[j]), "stop", j0, j
            if l[j] <= stop: return e, stop, "stop", j0, j
            if tgt is not None and h[j] >= tgt + thr: return e, tgt, "target", j0, j
            if ex == "holdtr":
                best = max(best, h[j])
                if best >= e + R: stop = max(stop, best - R)
        else:
            if o[j] >= stop: return e, float(o[j]), "stop", j0, j
            if h[j] >= stop: return e, stop, "stop", j0, j
            if tgt is not None and l[j] <= tgt - thr: return e, tgt, "target", j0, j
            if ex == "holdtr":
                best = min(best, l[j])
                if best <= e - R: stop = min(stop, best + R)
    return e, float(c[last]), "market", j0, last


def cell(price, adv):
    pi = np.clip(np.searchsorted(PB, price, side="right") - 1, 0, 4)
    ai = np.clip(np.searchsorted(AB, adv, side="right") - 1, 0, 2)
    return f"{PBL[pi]}|{ABL[ai]}"


ETB = None


def one_day(args):
    day, syms, cfgs = args
    global ETB
    if ETB is None:
        e = pd.read_parquet("/tmp/claude-0/s/804116598332/scratchpad/borrow/etb_rate.parquet")
        ETB = set(e.index[e.rate >= 0.9])
    p = L.SCD / "b5" / f"{day}.parquet"
    if not p.exists():
        return [], 1
    b = pd.read_parquet(p)
    b["sym"] = b.sym.astype(str)
    try:
        F = DF.loc[day]
    except KeyError:
        return [], 0
    rows = []
    for sym, g in b[b.sym.isin(syms)].groupby("sym", sort=False):
        f = F.loc[sym]
        X = prep(g.sort_values("m"), f)
        if X is None:
            continue
        M = masks(X, f)
        for cid in cfgs:
            side, ex, k0, k1 = (CFG.get(cid) or EXTRA_CFG[cid][:4])
            mk = M[cid]
            ks = [k for k in range(k0, k1 + 1) if mk[k] and not np.isnan(X["h"][k])]
            if not ks:
                continue
            k = ks[0]
            rm = EXTRA_CFG[cid][5] if cid in EXTRA_CFG else 0.25
            R = max(rm * f["atr"], float(X["atr5"][k]))
            w = walk(X, k, side, ex, R)
            if w is None:
                continue
            e, x, kind, j0, j1 = w
            rows.append((day, sym, cid, side, k, j0, j1, e, x, kind, R, f["pc"], f["adv20"], float(X["c"][k] * X["v"][k]),
                         sym in ETB, f["src"]))
    return rows, 0


DF = None


def init(win, ctrl):
    global DF
    cols = ["date", "sym", "pc", "atr", "adv20", "advsh20", "pd_ret", "pd_ret_atr", "pd_vr", "pd_clpos", "uni", "sel", "win", "src"]
    d = pd.read_parquet(L.SCD / "dfeat.parquet", columns=cols)
    if ctrl:
        cs = pd.read_parquet(L.SCD / "ctrl_sample.parquet"); cs["ctrl"] = True
        d = d.merge(cs, on=["date", "sym"], how="inner")
    else:
        d = d[d.uni & d.sel & (d.win == win)]
    assert not d.date.map(L.locked).any()
    DF = d.set_index(["date", "sym"]).sort_index()


def costs(t):
    t = t.copy()
    t["gross"] = t.side * (t.x - t.e) / t.R
    t["wbps"] = t.R / t.e * 1e4
    px = np.maximum(t.e.to_numpy(float), 5.0)           # < $5 priced with the $5-10 LIVE-L cells (PREREG 4)
    bor = np.where(t.side < 0, 1.2 / t.wbps, 0.0)
    t["livel"] = t.gross - L4.livel_cost(px, t.wbps.to_numpy(float), t.kind.to_numpy()) - bor
    t["lr8"] = t.gross - L4.lr8_cost(t.e.to_numpy(float), t.wbps.to_numpy(float), t.kind.to_numpy(), t.side.to_numpy()) - bor
    sp = np.array([SPREAD[cell(p, a)]["mean_bps"] for p, a in zip(t.pc, t.adv20)])
    t["spread_bps"] = sp
    t["sc"] = t.livel - sp * np.where(t.kind == "stop", 1.5, 1.0) / t.wbps
    est = L4.livel_cost(px, t.wbps.to_numpy(float), np.array(["stop"] * len(t))) + bor + 1.5 * sp / t.wbps
    t["est_cost"] = est
    t["f_cost"] = est > 0.15
    t["notional"] = RISK / t.R * t.e
    t["f_cap"] = t.notional > 0.01 * t.bar_dv
    t["f_etb"] = (t.side < 0) & ~t.etb
    return t


def book(t, col="sc"):
    """testing-book filters: cost / capacity / ETB, <= 100 open, per-config -2R daily latch on closed R."""
    t = t[~(t.f_cost | t.f_cap | t.f_etb)].sort_values(["cfg", "date", "j0", "sym"])
    keep = []
    for (cid, day), g in t.groupby(["cfg", "date"], sort=False):
        closed = []; openx = []
        for i, r in zip(g.index, g.itertuples()):
            cr = sum(rr for xj, rr in closed if xj < r.j0)
            nopen = sum(1 for xj in openx if xj >= r.j0)
            if cr <= -2.0 or nopen >= 100:
                continue
            keep.append(i); closed.append((r.j1, getattr(r, col))); openx.append(r.j1)
    return t.loc[keep]


def run(win, cfgs, out, ctrl=False, workers=4):
    init(win, ctrl)
    need = DF.reset_index().groupby("date").sym.apply(list)
    jobs = [(d, set(s), cfgs) for d, s in need.items()]
    rows, miss = [], 0
    with Pool(workers, initializer=_winit, initargs=(win, ctrl)) as p:
        for r, m in p.imap_unordered(one_day, jobs, chunksize=4):
            rows += r; miss += m
    t = pd.DataFrame(rows, columns=["date", "sym", "cfg", "side", "k", "j0", "j1", "e", "x", "kind", "R", "pc", "adv20",
                                    "bar_dv", "etb", "src"])
    if len(t):
        t = costs(t)
    t.to_parquet(out, index=False)
    print(win, "days", len(jobs), "missing files", miss, "signals", len(t), flush=True)
    return t


def _winit(win, ctrl):
    init(win, ctrl)


if __name__ == "__main__":
    win, cf, out = sys.argv[1], sys.argv[2], sys.argv[3]
    ctrl = len(sys.argv) > 4 and sys.argv[4] == "ctrl"
    cfgs = list(CFG) if cf == "all" else cf.split(",")
    run(win, cfgs, out, ctrl)
