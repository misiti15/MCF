"""LOCKIN-1130 bench build: Primary's 4 setups (L3-fromopen, RW3, RW5, NM-ETF) bench10 candidate lots from the regsteer_1126
cand.parquet (r = LIVE-L after costs for shorts, LR8 research for NM-ETF), plus per-lot 1-minute paths from entry minute to
exit minute: close and the adverse extreme (high for shorts, low for longs), from data/cache_hist (>= 2024-09-16) and
data/cache_fresh (earlier). Also SPY / QQQ day grids (390 closes) for every bench date. Early-exit cost per lot = LIVE-L
'market' cost (calib_live.predict_R). Locked block 2024-11-01..2025-02-28 is filtered at read and asserted absent.
Usage: python build_paths.py CAND OUT. Educational only - not financial advice."""
import json, os, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.dataset as pads

H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + "/../..")
sys.path.insert(0, ROOT + "/research/primshorts_1126")
import calib_live as CLV  # noqa: E402
CAND, OUT = Path(sys.argv[1]), Path(sys.argv[2])
TZ = "America/New_York"; LOCK = ("2024-11-01", "2025-02-28")
HIST, FRESH = Path("/home/user/MCF/data/cache_hist/1Min"), Path("/home/user/MCF/data/cache_fresh/1Min")
P4 = ["L3-gap-slope-fromopen-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD",
      "NM-ETF-late-dip-di-long"]


def no_locked(dates):
    d = pd.Series(list(dates)).astype(str)
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "locked block row found"


def load(sym, src):
    p = src / f"{sym}.parquet"
    if not p.exists():
        return None
    f = pads.field("__index_level_0__")
    flt = (f < pd.Timestamp(LOCK[0], tz=TZ)) | (f >= pd.Timestamp("2025-03-01", tz=TZ))
    try:
        b = pads.dataset(str(p), format="parquet").to_table(filter=flt, columns=["high", "low", "close", "__index_level_0__"]).to_pandas()
    except Exception:
        return None
    if "__index_level_0__" in b.columns:
        b = b.set_index("__index_level_0__")
    b.index = pd.DatetimeIndex(b.index).tz_convert(TZ); b = b.sort_index()
    no_locked(np.unique(b.index.date.astype(str)))
    return b


def grids(b, dates):
    day = b.index.date.astype(str); out = {}
    mm_all = (b.index.hour * 60 + b.index.minute).to_numpy() - 570
    for d in dates:
        ix = np.flatnonzero(day == d)
        if not len(ix):
            continue
        mm = mm_all[ix]; ok = (mm >= 0) & (mm < 390)
        if not ok.any():
            continue
        g = np.full((3, 390), np.nan)
        for j, col in enumerate(("high", "low", "close")):
            g[j, mm[ok]] = b[col].to_numpy(float)[ix][ok]
        c = pd.Series(g[2]).ffill().bfill().to_numpy()
        h = np.where(np.isnan(g[0]), c, g[0]); lo = np.where(np.isnan(g[1]), c, g[1])
        out[d] = (h, lo, c)
    return out


def job(args):
    sym, T = args
    res = []
    for src, sub in ((HIST, T[T.date >= "2024-09-16"]), (FRESH, T[T.date < "2024-09-16"])):
        if not len(sub):
            continue
        b = load(sym, src)
        if b is None:
            continue
        G = grids(b, sorted(sub.date.unique()))
        for r in sub.itertuples():
            g = G.get(r.date)
            if g is None:
                continue
            a, z = int(r.em) - 570, min(int(r.xm), 959) - 570
            z = max(a + 1, z + 1)
            h, lo, c = g
            adv = h[a:z] if r.side < 0 else lo[a:z]
            res.append((r.Index, c[a:z].astype(np.float32), adv.astype(np.float32)))
    return res


def idx_grid(sym, dates):
    out = {}
    for src in (HIST, FRESH):
        b = load(sym, src)
        if b is None:
            continue
        for d, g in grids(b, dates).items():
            out[d] = g[2]
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    c = pd.read_parquet(CAND); c["date"] = c.date.astype(str)
    c = c[c.setup.isin(P4)].reset_index(drop=True)
    no_locked(c.date.unique())
    cells = json.load(open(ROOT + "/research/primshorts_1126/cells_live.json"))
    c["xc"] = CLV.predict_R(cells, c.entry.to_numpy(), c.risk.to_numpy(), np.array(["market"] * len(c)))
    paths = {}
    with Pool(3) as p:
        for res in p.imap_unordered(job, [(s, g) for s, g in c.groupby("symbol")], chunksize=8):
            for i, a, v in res:
                paths[i] = (a, v)
    miss = int((~c.index.isin(paths.keys())).sum())
    c = c[c.index.isin(paths.keys())].copy()
    off, n, A, V, pos = [], [], [], [], 0
    for i in c.index:
        a, v = paths[i]; off.append(pos); n.append(len(a)); A.append(a); V.append(v); pos += len(a)
    c["off"], c["n"] = off, n
    np.save(OUT / "pc.npy", np.concatenate(A)); np.save(OUT / "pa.npy", np.concatenate(V))
    c.reset_index(drop=True).to_parquet(OUT / "lots.parquet", index=False)
    dates = sorted(c.date.unique())
    I = {}
    for s in ("SPY", "QQQ"):
        g = idx_grid(s, dates)
        I[s] = np.array([g.get(d, np.full(390, np.nan)) for d in dates], dtype=np.float32)
    np.savez(OUT / "idx.npz", dates=np.array(dates), SPY=I["SPY"], QQQ=I["QQQ"])
    print("lots", len(c), "missing", miss, "floats", pos, c.groupby(["setup", "per"]).size().unstack().to_string())
