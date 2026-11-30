"""LOCKIN-1130 Part 3 new lock-in setups (PREREG): N1-REVFADE, N2-PEAKHEDGE, N3-EARLYMOM, N4-EARLYFAST, on the 2-year bench
(SPY 1-minute closes from data/cache_hist + cache_fresh; P4 bench lots and base book) and, for the index setups, the live
window (Alpaca SPY 1-minute closes, GET only). Index costs LR8-IDX 2.7 bp round trip; stress +4 bp. Implementation details
fixed before scoring: grids are 1-minute closes (index 0 = 09:30 bar); the session open is the first bar's close; index
stops are tested on closes and fill at the stop; risk is floored at 0.10% of price (N1).
Usage: python newsetups.py BUILD_DIR LIVE_DIR OUTDIR. Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import Lots  # noqa: E402
from bench_base import load  # noqa: E402

B, LIVE, OUT = sys.argv[1:4]
C = load(); Z = np.load(f"{B}/base.npz"); I = np.load(f"{B}/idx.npz")
PC = np.load(f"{B}/pc.npy", mmap_mode="r"); PA = np.load(f"{B}/pa.npy", mmap_mode="r")
PER = C.groupby("date").per.first().to_dict()
dates = list(Z["dates"]); CU = Z["curve"].astype(float); NO = Z["nopen"].astype(int); NS = Z["nshort"].astype(int)
SPY = dict(zip(I["dates"], I["SPY"].astype(float)))
dayR = pd.Series(CU[:, -1], index=dates); SD = dayR[[PER[d] == "FIT" for d in dates]].std(); X25 = 0.25 * SD
COST, STRESS = 2.7e-4, 6.7e-4


def walk(g, i0, i1, side, entry, stop, target):
    for i in range(i0, i1 + 1):
        c = g[i]
        if side * (c - stop) <= 0:
            return stop, i
        if side * (c - target) >= 0:
            return target, i
    return g[i1], i1


def n1(g):
    if g is None or not np.isfinite(g[[0, 29, 30, 90]]).all():
        return None
    o, p = g[0], g[29]; m = p / o - 1
    if abs(m) < 0.004:
        return None
    side = -np.sign(m); entry = g[30]
    ext = g[:30].max() if side < 0 else g[:30].min()
    stop = ext * (1 + 1e-4) if side < 0 else ext * (1 - 1e-4)
    if abs(entry - stop) < 0.001 * entry:
        stop = entry * (1 - side * 0.001)
    target = entry + side * 0.5 * abs(p - o)
    x, _ = walk(g, 31, 90, side, entry, stop, target)
    rk = abs(entry - stop)
    return side * (x - entry) / rk - COST * entry / rk, side * (x - entry) / rk - STRESS * entry / rk


def n3(g):
    if g is None or not np.isfinite(g[[0, 14, 15, 45]]).all():
        return None
    o, p = g[0], g[14]; m = p / o - 1
    if abs(m) < 0.0025:
        return None
    side = np.sign(m); entry = g[15]; stop = o
    if side * (entry - stop) <= 0:
        return None
    target = entry + side * 0.5 * abs(p - o)
    x, _ = walk(g, 16, 45, side, entry, stop, target)
    rk = abs(entry - stop)
    return side * (x - entry) / rk - COST * entry / rk, side * (x - entry) / rk - STRESS * entry / rk


def score_idx(fn, grids, label):
    out = []
    for d, g in grids.items():
        r = fn(g)
        if r is not None:
            out.append(dict(setup=label, date=d, per=PER.get(d, "LIVE"), R=r[0], R_stress=r[1]))
    return out


# --- N2: beta of the book to SPY on FIT (R per 1% SPY per open short lot), 5-minute steps
xs, ys = [], []
for i, d in enumerate(dates):
    if PER[d] != "FIT" or d not in SPY:
        continue
    g = SPY[d]; cu = CU[i]
    for k in range(0, 385, 5):
        if NS[i, k] >= 1 and np.isfinite(g[k]) and np.isfinite(g[k + 5]):
            xs.append((g[k + 5] / g[k] - 1) * 100 * NS[i, k]); ys.append(cu[k + 5] - cu[k])
beta = float(np.polyfit(xs, ys, 1)[0])  # expected negative (SPY up hurts shorts)


def n2_day(i, d):
    g = SPY.get(d); cu = CU[i]
    if g is None or not np.isfinite(g).all():
        return 0.0, 0.0, None
    armed = False; pk = -np.inf; pkm = 0
    for k in range(0, 384):
        if cu[k] > pk:
            pk, pkm = cu[k], k
        if cu[k] >= X25:
            armed = True
        if not armed or NO[i, k] == 0 or NS[i, k] / NO[i, k] < 0.8:
            continue
        low = g[pkm:k + 1].min()
        if g[k] >= low * 1.002 and k > pkm:
            e = k + 1; size = -beta * NS[i, k]; entry = g[e]
            x = 385
            for j in range(e + 1, 386):
                if g[j] <= low:
                    x = j; break
            ret = (g[x] / entry - 1) * 100
            return size * ret - size * COST * 100, size * ret - size * STRESS * 100, k
    return 0.0, 0.0, None


n2rows = []
for i, d in enumerate(dates):
    h, hs, k = n2_day(i, d)
    n2rows.append(dict(setup="N2-PEAKHEDGE", date=d, per=PER[d], base=CU[i, -1], hedge=h, hedge_stress=hs, fired=k is not None,
                       peak=CU[i].max()))
N2 = pd.DataFrame(n2rows)

# --- N4: early-fast sleeve on base-taken P4 lots entered before 10:30
TAK = Z["taken"]; n4 = []
for d, ix in C.groupby("date").indices.items():
    g = C.iloc[ix]; L = Lots(g, PC, PA)
    for k in np.flatnonzero(TAK[ix] & (g.em.to_numpy() < 600)):
        mk = L.marks(k); j1 = L.xm[k] - L.em[k]; jt = 645 - L.em[k]
        hit = np.flatnonzero(mk[:max(min(j1, jt), 0)] >= 0.5)
        if len(hit) and hit[0] + 1 < j1:
            v = mk[min(hit[0] + 1, len(mk) - 1)]
        elif jt < j1:
            v = mk[min(max(jt, 0), len(mk) - 1)]
        else:
            v = L.r[k]
        n4.append(dict(setup="N4-EARLYFAST", date=d, per=PER[d], R=v, R_orig=L.r[k], R_stress=v - (0.02 if v != L.r[k] else 0)))
N4 = pd.DataFrame(n4)

# --- live index grids
IL = pd.read_parquet(f"{LIVE}/idx_live.parquet"); IL["ts"] = pd.to_datetime(IL.ts, utc=True).dt.tz_convert("America/New_York")
IL = IL[IL.symbol == "SPY"]; IL["d"] = IL.ts.dt.strftime("%Y-%m-%d"); IL["m"] = IL.ts.dt.hour * 60 + IL.ts.dt.minute - 570
LG = {}
for d, g in IL.groupby("d"):
    a = pd.Series(np.nan, index=range(390)); g = g[(g.m >= 0) & (g.m < 390)]; a.loc[g.m.to_numpy()] = g.close.to_numpy()
    LG[d] = a.ffill().bfill().to_numpy()
IDXR = pd.DataFrame(score_idx(n1, SPY, "N1-REVFADE") + score_idx(n3, SPY, "N3-EARLYMOM") +
                    score_idx(n1, LG, "N1-REVFADE") + score_idx(n3, LG, "N3-EARLYMOM"))
IDXR.loc[IDXR.date >= "2026-10-23", "per"] = "LIVE"


def tst(x):
    x = np.asarray(x, float)
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std(ddof=1) > 0 else np.nan


rows = []
for (s, p), x in IDXR.groupby(["setup", "per"]):
    best = x.R.max() / x.R.sum() if x.R.sum() > 0 else np.nan
    rows.append(dict(setup=s, per=p, n=len(x), avgR=x.R.mean(), t=tst(x.R), totR=x.R.sum(), avgR_stress=x.R_stress.mean(),
                     win=(x.R > 0).mean(), best_share=best))
for p, x in N4.groupby("per"):
    dd = x.groupby("date").apply(lambda q: (q.R - q.R_orig).sum())
    rows.append(dict(setup="N4-EARLYFAST", per=p, n=len(x), avgR=x.R.mean(), t=tst(x.groupby("date").R.sum()), totR=x.R.sum(),
                     avgR_stress=x.R_stress.mean(), win=(x.R > 0).mean(), best_share=np.nan,
                     orig_avgR=x.R_orig.mean(), d_vs_orig=x.R.mean() - x.R_orig.mean(), t_vs_orig=tst(dd)))
for p, x in N2.groupby("per"):
    nb = x.base + x.hedge; pk = x.peak >= X25
    best = x.hedge.max() / x.hedge.sum() if x.hedge.sum() > 0 else np.nan
    rows.append(dict(setup="N2-PEAKHEDGE", per=p, n=int(x.fired.sum()), avgR=x.hedge[x.fired].mean(), t=tst(x.hedge[x.fired]),
                     totR=x.hedge.sum(), avgR_stress=x.hedge_stress[x.fired].mean(), win=(x.hedge[x.fired] > 0).mean(), best_share=best,
                     dRday=x.hedge.mean(), w5_b=np.sort(x.base)[:5].sum(), w5_n=np.sort(nb)[:5].sum(),
                     red_b=int((x.base <= 0).sum()), red_n=int((nb <= 0).sum()), pkclose_b=x.base[pk].mean(), pkclose_n=nb[pk].mean()))
O = pd.DataFrame(rows)
os.makedirs(OUT, exist_ok=True); O.to_csv(f"{OUT}/newsetups.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
txt = f"FIT book beta to SPY: {beta:.3f} R per 1% SPY per open short lot; X(k0.25) {X25:.2f}R\n" + O.round(3).to_string(index=False)
open(f"{OUT}/newsetups_out.txt", "w").write(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
