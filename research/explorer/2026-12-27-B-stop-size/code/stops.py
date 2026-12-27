"""B17 stop-size paths (definitions = PREREG.md). Same entries, same exit rule, three stop widths, on B16's 5-minute cube.
python stops.py run old|new      -> trades_<rg>.parquet (one row per entry; columns per exit x stop). env B16_DATA (bars, cube, ev_*.parquet, fires_old.npz).
Bars numbered by START: 09:30 = 0, 15:55 = 77. Decision = close of bar k, entry = OPEN of bar k+1 (must have printed). Educational only - not financial advice."""
import os, pickle, sys
from multiprocessing import Pool
from pathlib import Path
import numba, numpy as np, pandas as pd
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parents[2] / "2026-12-27-B-edge-before-costs/code"))
import panel as P
D = Path(os.environ["B16_DATA"]); NB = 78; STOPS = (.25, .5, 1., np.inf); TAG = ("25", "50", "100", "none"); EXITS = ("H", "T"); TGT = .5     # H = hold to 15:55, T = target at a fixed 0.5 ATR for every stop

@numba.njit(cache=True)
def walk(o, h, l, c, mo, mc, t, k, side, atr, stop, tgt):
    """one row per entry: entry, exit price, exit bar, kind (0 flat, 1 target, 2 stop), both-hit flag, SPY entry, SPY exit"""
    n = len(t); X = np.full((n, 7), np.nan)
    for q in range(n):
        d, a, s = t[q], k[q] + 1, side[q]; e = o[d, a]
        if not (e > 0) or not (atr[q] > 0): continue
        st = e - s * stop * atr[q]; tg = e + s * tgt * atr[q]; last = a; hit = False
        for j in range(a, 77):
            if not (c[d, j] > 0): continue
            last = j; lo, hi = (l[d, j], h[d, j]); bad = (lo <= st) if s > 0 else (hi >= st); good = (hi >= tg) if s > 0 else (lo <= tg)
            if bad:
                gap = j > a and ((o[d, j] < st) if s > 0 else (o[d, j] > st))                      # opened beyond the stop: filled at that open
                X[q] = (e, o[d, j] if gap else st, j, 2, good and not gap, mo[d, a], mc[d, j]); hit = True; break
            if good: X[q] = (e, tg, j, 1, 0, mo[d, a], mc[d, j]); hit = True; break
        if not hit:
            if o[d, 77] > 0: X[q] = (e, o[d, 77], 77, 0, 0, mo[d, a], mo[d, 77])
            else: X[q] = (e, c[d, last], last, 0, 0, mo[d, a], mc[d, last])
    return X

def entries(rg, sym, days):
    """events (B16 list) + pool rules (B12 fires, old range only) as one table: src, fam, i, t, k, side"""
    e = pd.read_parquet(D / f"ev_{rg}.parquet"); e = e[~e.ev.isin([4, 16])]
    a = [pd.DataFrame(dict(src=np.int8(0), fam=(e.ev * 10 + (e.dir > 0)).astype("i2"), i=e.i.astype("i2"), t=e.t.astype("i2"), k=e.k.astype("i1"), side=e.dir.astype("i1")))]    # side = follow; fade is the mirror trade, walked separately
    if (D / f"fires_{rg}.npz").exists():
        z = np.load(D / f"fires_{rg}.npz"); names = open(HERE.parents[4] / "research/lab_symbols.txt").read().split(); pos = {s: n for n, s in enumerate(sym)}; ds = (pd.Timestamp("2020-01-01") + pd.to_timedelta(z["day"], unit="D")).strftime("%Y-%m-%d")
        i = np.array([pos.get(s, -1) for s in names])[z["sym"]]; t = pd.Index(days).get_indexer(ds); k = z["bar"].astype(int) + 3               # B12 bar = (label of the closed bar's END - 09:50)/5; see tests
        ok = (i > 0) & (t >= 0); sd = np.load(D / "pool_side.npy")[z["s"]]
        a.append(pd.DataFrame(dict(src=np.int8(1), fam=z["s"][ok].astype("i2"), i=i[ok].astype("i2"), t=t[ok].astype("i2"), k=k[ok].astype("i1"), side=sd[ok].astype("i1"))))
    return pd.concat(a, ignore_index=True)

def init(rg):
    global A, ME, SP, EN; A = np.load(D / f"cube_{rg}.npy", mmap_mode="r"); ME = pickle.load(open(D / f"meta_{rg}.pkl", "rb")); SP = P.daily(A[0], ME["days"], ME["f"][0]); days = [x for x in ME["days"] if x not in P.HALF | P.BAD]
    EN = {i: g for i, g in entries(rg, ME["sym"], days).groupby("i")}

def work(i):
    if i not in EN: return None
    e = EN[i]; q = P.daily(A[i], ME["days"], ME["f"][i]); _, ok, beta, _ = P.detect(q, SP) ; t, k = e.t.to_numpy(np.int64), e.k.to_numpy(np.int64)
    base = ME["etb"][i] & (q["rawp"] >= 5) & (q["jump"] <= .4) & np.isfinite(q["atr"]) & (q["atr"] / q["pc"] <= .12) & (q["atr"] / q["pc"] >= .015) & np.isfinite(beta); keep = base[t] & (k < 76); e = e[keep].reset_index(drop=True); t, k = t[keep], k[keep]
    if not len(e): return None
    atr = q["atr"][t]; O, H, L, C = (q[x] for x in "ohlc"); mO, mC = SP["o"], P.ffill(SP["c"]); out = []
    for mirror in (1, -1):
        r = e.copy(); r["side"] = (e.side * mirror).astype("i1"); r["style"] = np.int8(mirror)
        if mirror < 0: m = (e.src == 0).to_numpy(); 
        else: m = np.ones(len(e), bool)
        r = r[m].reset_index(drop=True); s = r.side.to_numpy(np.int64); tt, kk, aa = t[m], k[m], atr[m]; b = beta[tt]
        for x, tg in zip(EXITS, (np.inf, TGT)):
            for st, tag in zip(STOPS, TAG):
                w = walk(O, H, L, C, mO, mC, tt, kk, s, aa, st, tg); ep = w[:, 0]; g = s * (w[:, 1] / ep - 1) * 1e4; r[f"g{x}{tag}"] = g.astype("f4"); r[f"h{x}{tag}"] = (g - s * b * (w[:, 6] / w[:, 5] - 1) * 1e4).astype("f4"); r[f"k{x}{tag}"] = np.nan_to_num(w[:, 3], nan=-1).astype("i1"); r[f"j{x}{tag}"] = np.nan_to_num(w[:, 2] - kk, nan=0).astype("i1")
                if x == "T": r[f"b{tag}"] = np.nan_to_num(w[:, 4]).astype("i1")
        cent = 1e4 / (q["pf"][tt] * ep)                                                                                     # one raw cent in bp of the entry price
        r["ep"] = ep.astype("f4"); r["cent"] = cent.astype("f4"); r["atrbp"] = (aa / ep * 1e4).astype("f4"); r["gap3"] = (np.abs(q["o"][tt, 0] / q["pc"][tt] - 1) >= .2); r["adv"] = q["adv"][tt].astype("f4"); out.append(r[np.isfinite(ep)])
    return pd.concat(out, ignore_index=True)

if __name__ == "__main__":
    rg = sys.argv[2]; import pyarrow as pa, pyarrow.parquet as pq; init(rg); n = len(ME["sym"]); days = np.array([x for x in ME["days"] if x not in P.HALF | P.BAD]); W = None; c = 0
    with Pool(4, initializer=init, initargs=(rg,)) as p:
        for r in p.imap(work, range(1, n), chunksize=8):
            if r is None: continue
            T = pa.Table.from_pandas(r, preserve_index=False); W = W or pq.ParquetWriter(D / f"trades_{rg}.parquet", T.schema, compression="zstd"); W.write_table(T); c += len(r)
    W.close(); np.save(D / f"days_{rg}.npy", days); print(rg, c, "rows", len(days), "days")
