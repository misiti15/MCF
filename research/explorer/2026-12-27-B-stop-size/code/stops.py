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
    """one row per entry: entry, exit price, exit bar, kind (0 flat, 1 target, 2 stop), both-hit flag, SPY entry, SPY exit, late flag (no print from 15:55 on: next session's first open)"""
    n = len(t); X = np.full((n, 8), np.nan)
    for q in range(n):
        d, a, s = t[q], k[q] + 1, side[q]; e = o[d, a]
        if not (e > 0) or not (atr[q] > 0): continue
        st = e - s * stop * atr[q]; tg = e + s * tgt * atr[q]; X[q, 0] = e; X[q, 5] = mo[d, a]; done = False
        for j in range(a, 77):
            if not (c[d, j] > 0): continue
            lo, hi, op = l[d, j], h[d, j], o[d, j]; bad = (lo <= st) if s > 0 else (hi >= st); good = (hi >= tg) if s > 0 else (lo <= tg); px = 0.; kd = 0.; bo = 0.
            if j > a and s * (op - tg) >= 0: px = tg; kd = 1.                                     # opened beyond the target: the limit order fills first
            elif bad: px = op if (j > a and s * (op - st) < 0) else st; kd = 2.; bo = 1. if good else 0.  # opened beyond the stop: filled at that open
            elif good: px = tg; kd = 1.
            if kd > 0: X[q, 1] = px; X[q, 2] = j; X[q, 3] = kd; X[q, 4] = bo; X[q, 6] = mc[d, j]; X[q, 7] = 0.; done = True; break
        if done: continue
        X[q, 2] = 77.; X[q, 4] = 0.; X[q, 7] = 0.; X[q, 6] = mo[d, 77]; px = o[d, 77]
        if not (px > 0):
            X[q, 7] = 1.; px = np.nan
            for d2 in range(d + 1, min(d + 6, len(o))):
                if o[d2, 0] > 0: px = o[d2, 0]; break
        X[q, 1] = px; X[q, 3] = 2. if s * (px - st) <= 0 else 0.
    return X

def pool_rules():
    """200 pool rules minus failed-break (orb_fail_*) and coil (compress6_atr) rules: rule 26. Returns keep mask, side, group name"""
    p = pd.read_csv(HERE.parents[4] / "research/gen_pool_1222/pool.csv"); assert len(p) == 200; bad = p.spec_json.str.contains("orb_fail|compress6_atr"); return ~bad.to_numpy(), np.where(p.side == "long", 1, -1).astype("i1"), (p.mechanism_class + " " + p.side).to_numpy(), p.pool_id.to_numpy()

def entries(rg, sym, days):
    """src 0 events (B16 list), src 1 pool rules (old range only). Random control (src 2) is drawn in work(). fam = event*10 + up, or rule number"""
    e = pd.read_parquet(D / f"ev_{rg}.parquet"); e = e[~e.ev.isin([0, 4, 16])]
    a = [pd.DataFrame(dict(src=np.int8(0), fam=e.ev.astype("i2") * 10 + (e.dir > 0), i=e.i.astype("i2"), t=e.t.astype("i2"), k=e.k.astype("i1"), side=e.dir.astype("i1")))]   # side = follow; fade is walked as the mirror trade
    if rg == "old":
        z = np.load(D / "fires_old.npz"); keep, sd, _, _ = pool_rules(); assert z["s"].max() < 200; names = open(HERE.parents[4] / "research/lab_symbols.txt").read().split(); pos = {s: n for n, s in enumerate(sym)}; ds = (pd.Timestamp("2020-01-01") + pd.to_timedelta(z["day"], unit="D")).strftime("%Y-%m-%d")
        i = np.array([pos.get(s, -1) for s in names])[z["sym"]]; t = pd.Index(days).get_indexer(ds); k = z["bar"].astype(int) + 3               # B12 bar 0 = the bar that ENDS 09:50 = start number 3
        ok = (i > 0) & (t >= 0) & keep[z["s"]]; a.append(pd.DataFrame(dict(src=np.int8(1), fam=z["s"][ok].astype("i2"), i=i[ok].astype("i2"), t=t[ok].astype("i2"), k=k[ok].astype("i1"), side=sd[z["s"][ok]])))
    e = pd.concat(a, ignore_index=True); e["fam"] = e.fam.astype("i2"); return e

def init(rg):
    global A, ME, SP, EN; A = np.load(D / f"cube_{rg}.npy", mmap_mode="r"); ME = pickle.load(open(D / f"meta_{rg}.pkl", "rb")); SP = P.daily(A[0], ME["days"], ME["f"][0]); days = [x for x in ME["days"] if x not in P.HALF | P.BAD]
    EN = {i: g for i, g in entries(rg, ME["sym"], days).groupby("i")}

def work(i):
    q = P.daily(A[i], ME["days"], ME["f"][i]); _, _, beta, _ = P.detect(q, SP); U = np.array([x not in P.HALF | P.BAD for x in ME["days"]]); fac = ME["f"][i][U]
    base = ME["etb"][i] & (q["rawp"] >= 5) & (q["jump"] <= .4) & np.isfinite(q["atr"]) & (q["atr"] / q["pc"] <= .12) & (q["atr"] / q["pc"] >= .015) & np.isfinite(beta) & np.isfinite(fac)
    g = np.random.default_rng(1700 + i); t0 = np.flatnonzero(base & (q["adv"] >= 50e6) & (g.random(len(base)) < .5)); e = [pd.DataFrame(dict(src=np.int8(2), fam=np.int16(0), i=np.int16(i), t=t0.astype("i2"), k=g.integers(3, 66, len(t0)).astype("i1"), side=np.int8(1)))]
    if i in EN: e.append(EN[i])
    e = pd.concat(e, ignore_index=True); t, k = e.t.to_numpy(np.int64), e.k.to_numpy(np.int64); keep = base[t] & (k < 76) & ((e.src == 1).to_numpy() | (q["adv"][t] >= 50e6)); e = e[keep].reset_index(drop=True); t, k = t[keep], k[keep]
    if not len(e): return None
    atr = q["atr"][t]; O, H, L, C = (q[x] for x in "ohlc"); mO, mC = SP["o"], P.ffill(SP["c"]); out = []
    for mirror in (1, -1):                                                                   # -1 = fade of an event, or the short random control
        m = np.ones(len(e), bool) if mirror > 0 else (e.src != 1).to_numpy(); r = e[m].reset_index(drop=True); r["side"] = (r.side * mirror).astype("i1"); r["style"] = np.int8(mirror)
        s = r.side.to_numpy(np.int64); tt, kk, aa = t[m], k[m], atr[m]; b = beta[tt]
        for x, tg in zip(EXITS, (np.inf, TGT)):
            for st, tag in zip(STOPS, TAG):
                w = walk(O, H, L, C, mO, mC, tt, kk, s, aa, st, tg); ep = w[:, 0]; g_ = s * (w[:, 1] / ep - 1) * 1e4; r[f"g{x}{tag}"] = g_.astype("f4"); r[f"h{x}{tag}"] = (g_ - s * b * (w[:, 6] / w[:, 5] - 1) * 1e4).astype("f4"); r[f"k{x}{tag}"] = np.nan_to_num(w[:, 3], nan=-1).astype("i1"); r[f"j{x}{tag}"] = np.nan_to_num(w[:, 2] - kk, nan=0).astype("i1")
                if x == "T": r[f"b{tag}"] = np.nan_to_num(w[:, 4]).astype("i1")
                else: r[f"late{tag}"] = np.nan_to_num(w[:, 7]).astype("i1")
        r["cent"] = (100 / (fac[tt] * ep)).astype("f4"); r["atrbp"] = (aa / ep * 1e4).astype("f4"); r["gap3"] = q["jump"][tt] >= .2; r["late_entry"] = ~np.isfinite(ep); out.append(r)
    return pd.concat(out, ignore_index=True)

if __name__ == "__main__":
    rg = sys.argv[2]; import pyarrow as pa, pyarrow.parquet as pq; init(rg); n = len(ME["sym"]); days = np.array([x for x in ME["days"] if x not in P.HALF | P.BAD]); W = None; c = 0
    with Pool(4, initializer=init, initargs=(rg,)) as p:
        for r in p.imap(work, range(1, n), chunksize=8):
            if r is None: continue
            T = pa.Table.from_pandas(r, preserve_index=False); W = W or pq.ParquetWriter(D / f"trades_{rg}.parquet", T.schema, compression="zstd"); W.write_table(T); c += len(r)
    W.close(); np.save(D / f"days_{rg}.npy", days); print(rg, c, "rows", len(days), "days")
