"""GW16 part 2: candidate trades for Q1 NN-VWAP, Q2 OR-BOX, Q3 ETF-QUIET-DIP (PREREG.md part 2) + random-control
draws. GW16 bar engine = GW3 longcover bar-engine rules extended to shorts; LR8 costs (+1.2 bp borrow on shorts).
Usage: cd /home/user/MCF && python <this> <workdir>   (cache path fixed below). Educational only - not financial advice."""
import glob, os, sys, numpy as np, pandas as pd, yaml
from multiprocessing import Pool
sys.path.insert(0, "/home/user/MCF")
from mcf.costs import lot_costs  # noqa: E402
C = "/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min/"
WK = sys.argv[1] if len(sys.argv) > 1 else "."
LOCK0, LOCK1, END = "2024-11-01", "2025-02-28", "2026-12-04"
HALF = {"2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
MODEL = yaml.safe_load(open("/home/user/MCF/config/default.yaml"))["costs"]["live_model"]
FLAT_M = 385
ETFS = ['ARKG', 'ARKK', 'AVUV', 'CIBR', 'COPX', 'DIA', 'ERY', 'GDX', 'GDXJ', 'GDXU', 'IBB', 'ICLN', 'IGV', 'IHI', 'IJH', 'IJR', 'ITA', 'ITB', 'IVW', 'IWF', 'IWM', 'IWN', 'IWO', 'IWP', 'IWR', 'IYR', 'IYW', 'JETS', 'KBE', 'KBWB', 'KRE', 'LABD', 'MAGS', 'MDY', 'MGK', 'MTUM', 'NUGT', 'OIH', 'PSQ', 'QID', 'QLD', 'QQQ', 'QQQM', 'RWM', 'SCHA', 'SCHG', 'SCHH', 'SDOW', 'SDS', 'SILJ', 'SMH', 'SOXL', 'SOXQ', 'SOXS', 'SOXX', 'SPDN', 'SPMD', 'SPMO', 'SPSM', 'SPXL', 'SPXS', 'SPXU', 'SPY', 'SPYG', 'SQQQ', 'SSO', 'TECL', 'TNA', 'TQQQ', 'TZA', 'UDOW', 'UPRO', 'URA', 'VB', 'VDE', 'VFH', 'VGT', 'VLUE', 'VNQ', 'VO', 'VONG', 'VOOG', 'VTWO', 'VUG', 'XBI', 'XHB', 'XLB', 'XLC', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLRE', 'XLU', 'XLV', 'XLY', 'XME', 'XOP', 'XRT']


def load_sym(s):
    if not os.path.exists(C + s + ".parquet"): return None
    d = pd.read_parquet(C + s + ".parquet"); d.index = pd.DatetimeIndex(d.index).tz_convert("America/New_York")
    day = d.index.strftime("%Y-%m-%d")
    keep = ~((day >= LOCK0) & (day <= LOCK1)) & (day < END)
    d = d[keep]; day = day[keep]
    m = d.index.hour * 60 + d.index.minute - 570
    ok = (m >= 0) & (m < 390); d = d[ok]
    d = d.assign(day=day[ok], m=m[ok])
    assert not ((d.day >= LOCK0) & (d.day <= LOCK1)).any()
    return d


def grid(d):
    days, di = np.unique(d.day.values, return_inverse=True)
    shp = (len(days), 390)
    O = np.full(shp, np.nan); H = O.copy(); L = O.copy(); Cc = O.copy(); V = np.zeros(shp)
    mi = d.m.values
    O[di, mi] = d.open.values; H[di, mi] = d.high.values; L[di, mi] = d.low.values; Cc[di, mi] = d.close.values; V[di, mi] = d.volume.values
    Cf = pd.DataFrame(Cc).T.ffill().bfill().T.values
    miss = np.isnan(O); O[miss] = Cf[miss]; H[miss] = Cf[miss]; L[miss] = Cf[miss]
    return days, O, H, L, Cf, V


def sim(side, Ob, Hb, Lb, Cb, e, stop, tgt):
    thr = None if tgt is None else (tgt + side * max(0.02, 3e-4 * tgt))
    for j in range(e, FLAT_M + 1):
        if (side > 0 and Lb[j] <= stop) or (side < 0 and Hb[j] >= stop):
            return (min(stop, Ob[j]) if side > 0 else max(stop, Ob[j])), "stop"
        if thr is not None and ((side > 0 and Hb[j] >= thr) or (side < 0 and Lb[j] <= thr)):
            return tgt, "target"
    return Cb[FLAT_M], "flatten"


def cost_R(side, day, entry, px, why, tgt, risk, strict=False):
    c = lot_costs(side, entry, 100.0, [(100.0, px, why)], tgt, day, MODEL)["total"] / 100.0
    if side < 0: c += 1.2e-4 * entry
    if strict: c += 2e-4 * entry + 2e-4 * px
    return (side * (px - entry) - c) / risk


def book(side, day, e, Ob, Hb, Lb, Cb, stop, tgt):
    """-> dict or None (risk / cost filters)."""
    if e > FLAT_M: return None
    entry = Ob[e]; risk = side * (entry - stop)
    if not (risk > 0) or not (0.0025 <= risk / entry <= 0.03): return None
    if (max(0.02, 4e-4 * stop) + 1e-4 * entry) / risk > 0.15: return None
    if tgt is not None and side * (tgt - entry) <= 0: return None   # target already passed at the fill
    px, why = sim(side, Ob, Hb, Lb, Cb, e, stop, tgt)
    return dict(entry=entry, stop=stop, tgt=tgt, exit=px, why=why, stop_pct=risk / entry,
                tmult=(side * (tgt - entry) / risk) if tgt is not None else np.nan,
                R=cost_R(side, day, entry, px, why, tgt, risk), Rs=cost_R(side, day, entry, px, why, tgt, risk, True))


DT = None
def init():
    global DT
    dt = pd.read_parquet(os.path.join(WK, "daily.parquet"), columns=["day", "sym", "o", "pc", "atr14", "dv20", "top300"])
    DT = dt.set_index(["sym", "day"]).sort_index()


def prep(s):
    d = load_sym(s)
    if d is None or not len(d): return None
    days, O, H, L, Cc, V = grid(d)
    tp = (H + L + Cc) / 3; cv = np.cumsum(V, 1)
    vw = np.where(cv > 0, np.cumsum(tp * V, 1) / np.maximum(cv, 1e-9), Cc)
    return days, O, H, L, Cc, vw, np.maximum.accumulate(H, 1), np.minimum.accumulate(L, 1)


def one(s):
    try:
        el = DT.loc[s]
    except KeyError:
        return []
    etf = s in ETFS
    el = el[(el.top300 == True) | (etf & (el.dv20 >= 95e6))]  # noqa: E712
    if not len(el): return []
    P = prep(s)
    if P is None: return []
    days, O, H, L, Cc, vw, HI, LO = P
    rows = []
    for i, dy in enumerate(days):
        if dy in HALF or dy not in el.index: continue
        r = el.loc[dy]; atr = r.atr14; top = bool(r.top300); dv = r.dv20
        if not (atr > 0) or not np.isfinite(r.pc): continue
        Ob, Hb, Lb, Cb, vwb, HIb, LOb = O[i], H[i], L[i], Cc[i], vw[i], HI[i], LO[i]
        gap = abs(Ob[0] - r.pc) / atr
        done = set()
        def add(cfg, side, k, stop, tgt):
            if cfg in done: return
            b = book(side, dy, 5 * (k + 1), Ob, Hb, Lb, Cb, stop, tgt)
            if b is None: return
            done.add(cfg); rows.append(dict(day=dy, sym=s, cfg=cfg, side=side, m=5 * k + 4, dv=dv, **b))
        H5 = Hb.reshape(78, 5).max(1); L5 = Lb.reshape(78, 5).min(1); C5 = Cb.reshape(78, 5)[:, 4]
        if top and gap <= 0.30:   # Q1
            for k in range(11, 60):          # 5-min bar k ends 09:30 + 5(k+1) min: 10:30..14:30
                mm = 5 * k + 4; rng = HIb[mm] - LOb[mm]
                if not (0.30 * atr <= rng <= 0.80 * atr): continue
                up = C5[k] >= (H5[k] + L5[k]) / 2; dn = C5[k] <= (H5[k] + L5[k]) / 2
                for cfg, kk in (("Q1a", 0.30), ("Q1b", 0.45)):
                    if vwb[mm] - C5[k] >= kk * rng and up: add(cfg, 1, k, LOb[mm] - 0.05 * atr, vwb[mm])
                    elif C5[k] - vwb[mm] >= kk * rng and dn: add(cfg, -1, k, HIb[mm] + 0.05 * atr, vwb[mm])
        if top and gap <= 0.50:   # Q2
            orh, orl = Hb[:20].max(), Lb[:20].min(); w = orh - orl
            if 0.15 * atr <= w <= 0.60 * atr:
                hi_after = np.maximum.accumulate(Hb[20:]); lo_after = np.minimum.accumulate(Lb[20:])
                for k in range(8, 60):
                    mm = 5 * k + 4
                    if hi_after[mm - 20] > orh + 0.10 * w or lo_after[mm - 20] < orl - 0.10 * w: break
                    if H5[k] >= orh - 0.10 * w and C5[k] <= orh - 0.25 * w:
                        add("Q2a", -1, k, orh + 0.20 * w, (orh + orl) / 2); add("Q2b", -1, k, orh + 0.20 * w, orl + 0.10 * w)
                    elif L5[k] <= orl + 0.10 * w and C5[k] >= orl + 0.25 * w:
                        add("Q2a", 1, k, orl - 0.20 * w, (orh + orl) / 2); add("Q2b", 1, k, orl - 0.20 * w, orh - 0.10 * w)
                    if "Q2a" in done and "Q2b" in done: break
        if etf and dv >= 95e6:   # Q3
            for k in range(41, 66):          # bar end 13:00..15:00
                mm = 5 * k + 4; rng = HIb[mm] - LOb[mm]
                if not (0 < rng <= 0.80 * atr): continue
                if C5[k] < (H5[k] + L5[k]) / 2: continue
                for cfg, kk in (("Q3a", 0.25), ("Q3b", 0.40)):
                    if vwb[mm] - C5[k] >= kk * rng: add(cfg, 1, k, LOb[mm] - 0.05 * atr, vwb[mm])
    return rows


def rand_one(args):
    s, reqs = args
    P = prep(s)
    if P is None: return []
    days, O, H, L, Cc, vw, HI, LO = P
    ix = {d: i for i, d in enumerate(days)}; out = []
    for q in reqs:
        i = ix.get(q["day"])
        if i is None: continue
        e = q["m"] + 1; side = q["side"]; entry = O[i][e]
        stop = entry * (1 - side * q["stop_pct"]); tgt = None if not np.isfinite(q["tmult"]) else entry + side * q["tmult"] * q["stop_pct"] * entry
        px, why = sim(side, O[i], H[i], L[i], Cc[i], e, stop, tgt)
        out.append(dict(tid=q["tid"], draw=q["draw"], R=cost_R(side, q["day"], entry, px, why, tgt, q["stop_pct"] * entry)))
    return out


if __name__ == "__main__":
    init()
    f = os.path.join(WK, "cands.parquet")
    if not os.path.exists(f):
        syms = sorted(set(DT.index.get_level_values(0)[DT.top300.values]) | set(ETFS))
        syms = [s for s in syms if os.path.exists(C + s + ".parquet")]
        print("symbols", len(syms), flush=True)
        with Pool(4, initializer=init) as p:
            res = p.map(one, syms, chunksize=4)
        df = pd.DataFrame([r for x in res for r in x]); df.to_parquet(f)
    df = pd.read_parquet(f)
    # daily cap K=10 per config: earliest decision, ties by dv20
    df = df.sort_values(["cfg", "day", "m", "dv"], ascending=[True, True, True, False])
    df["rk"] = df.groupby(["cfg", "day"]).cumcount(); df = df[df.rk < 10].reset_index(drop=True); df["tid"] = np.arange(len(df))
    df.to_parquet(os.path.join(WK, "trades.parquet"))
    print(df.groupby("cfg").agg(n=("R", "size"), avg=("R", "mean")).round(4).to_string(), flush=True)
    # random control (20 draws) - universe = top300 (Q1/Q2) or ETF list (Q3) on that day
    rng = np.random.default_rng(20270102)
    dt = DT.reset_index()
    uni_s = dt[dt.top300 == True].groupby("day").sym.apply(list).to_dict()  # noqa: E712
    uni_e = dt[dt.sym.isin(ETFS) & (dt.dv20 >= 95e6)].groupby("day").sym.apply(list).to_dict()
    req = {}
    for t in df.itertuples():
        u = (uni_e if t.cfg.startswith("Q3") else uni_s).get(t.day, [])
        u = [x for x in u if x != t.sym]
        if not u: continue
        for dr in range(20):
            s = u[rng.integers(len(u))]
            req.setdefault(s, []).append(dict(tid=t.tid, draw=dr, day=t.day, m=t.m, side=t.side, stop_pct=t.stop_pct, tmult=t.tmult))
    with Pool(4) as p:
        res = p.map(rand_one, list(req.items()), chunksize=2)
    rd = pd.DataFrame([r for x in res for r in x]); rd.to_parquet(os.path.join(WK, "rand.parquet"))
    print("rand rows", len(rd))
