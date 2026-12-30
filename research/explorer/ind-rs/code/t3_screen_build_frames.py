"""I5 / T3 2-year screen, step 1: 1-min bars -> lab frames (build_frames.one_chunk unchanged), the 15:05-15:55 tail (prep.one unchanged) and the relative-strength legs per 5-min decision row
(rs_entry.py: last 1-min bar that had ended by the decision time; own950, fo, lr15). No outcome is related to a reading here.
usage: t3_screen_build_frames.py SCREEN_DIR b1|b2 hunch200 BARS1 [n_chunks]      the pre-registered screen: Hunch's 200 names from the coordinator's 1-min pull (no download)
       t3_screen_build_frames.py SCREEN_DIR b1|b2 lab [n_chunks]                 the full lab universe from SCREEN_DIR/stage (t3_screen_build_packs.py), as I1
env WORKERS (default 3). Chunks already done are skipped. Educational only - not financial advice."""
import glob, os, shutil, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import screen_env as SE, rs_entry as E  # noqa: E402
X, BLK, UNI = Path(sys.argv[1]), sys.argv[2], sys.argv[3]; A, Z, MON, OFF = SE.BLOCKS[BLK]; B1 = Path(sys.argv[4]) if UNI == "hunch200" else None; NJ = [int(a) for a in sys.argv[4 + (UNI == "hunch200"):]]
BF, lib = SE.patch(X); import prep  # noqa: E402
EX = X / "extra"; T5 = np.arange(20, 331, 5); TOD = ((570 + T5) // 60 * 100 + (570 + T5) % 60).astype("int16")      # the 09:50 .. 15:00 decision rows
_b = BF.build
def safe(d, log=None):
    try: return _b(d, log=log)
    except ValueError as e:
        if "No objects" in str(e): return None
        raise
BF.build = safe


def bars(syms):
    """{symbol: 1-min frame (tz-aware New York index, open, high, low, close, volume float64)} for the block's days"""
    lo, hi = pd.Timestamp(A, tz=E.NY), pd.Timestamp(Z, tz=E.NY) + pd.Timedelta(days=1); out = {}
    if UNI == "hunch200":
        for s in syms:
            f = B1 / f"{s}.parquet"
            if not f.exists(): continue
            g = pd.read_parquet(f, filters=[("t", ">=", lo), ("t", "<", hi)])[["open", "high", "low", "close", "volume"]].astype("float64"); g.index = g.index.tz_convert(E.NY); out[s] = g
    else:
        x = pd.concat([pd.read_parquet(f, filters=[("symbol", "in", syms)]) for f in sorted(glob.glob(str(X / "stage" / "*.zst"))) if A <= Path(f).stem <= Z], ignore_index=True); x["symbol"] = x.symbol.astype(str)
        for s, g in x.groupby("symbol", sort=True): out[s] = g.drop(columns="symbol").set_index("ts").astype({"volume": "float64"})
    for s, g in out.items():
        g = g.sort_index(); g = g[~g.index.duplicated()]; g.index.name = None; assert not ((g.index >= "2024-11-01") & (g.index < "2025-03-01")).any(), "locked block"; out[s] = g
    return {s: g for s, g in out.items() if len(g)}


def rs_rows(g):
    """relative-strength legs of one symbol at every decision row of the scored months"""
    day = g.index.strftime("%Y-%m-%d"); o = []
    for d, x in g.groupby(day):
        if d[:7] not in MON or d > SE.LAST: continue
        a = E.at(E.legs(x.index, x.open.to_numpy(), x.close.to_numpy(), d), E.day0(d) + T5 * E.M1); o.append(pd.DataFrame(dict(date=d, tod=TOD, own950=a.own950, fo=a.fo, lr15=a.lr15, c1=a.c)).astype({k: "float32" for k in ("own950", "fo", "lr15")}))
    return pd.concat(o, ignore_index=True) if o else None


def job(j):
    k, syms = j
    if (EX / f"rd_{BLK}_{k}.parquet").exists(): return k, -1
    cd = X / "tmp" / f"{BLK}_{k}"; (cd / "1Min").mkdir(parents=True, exist_ok=True); H, RD = [], []; M = bars(syms)
    for s, g in M.items():
        g.to_parquet(cd / "1Min" / f"{s}.parquet"); r = rs_rows(g)
        if r is not None: RD.append(r.assign(symbol=s))
    BF.CACHE = cd; prep.CACHE = cd / "1Min"; r = BF.one_chunk((k, sorted(M)))
    for s in sorted(M):
        a, _ = prep.one(s)
        if a is not None:
            a = a[(a.tod > 1500) & (a.date.dt.strftime("%Y-%m").isin(MON))]; H.append(a.assign(**{c: a[c].astype("float32") for c in "hlc"}).drop(columns="vwap"))
    shutil.rmtree(cd)
    for p in glob.glob(f"{BF.DATA}/frames/month=*/part-{k:03d}.parquet"):
        if p.split("month=")[1][:7] not in MON: os.remove(p)
        else:                                                      # same values, tighter encoding (disk budget), as I1
            f = pd.read_parquet(p); f = f[f.date.astype(str) <= SE.LAST]; fl = [c for c in f if f[c].dtype == "float32"]; f.to_parquet(p, index=False, compression="zstd", compression_level=6, use_byte_stream_split=fl, use_dictionary=[c for c in f if c not in fl])
    if H: pd.concat(H).to_parquet(EX / f"ht_{BLK}_{k}.parquet", index=False)
    pd.concat(RD).to_parquet(EX / f"rd_{BLK}_{k}.parquet", index=False, compression="zstd") if RD else pd.DataFrame(columns=["date", "tod", "own950", "fo", "lr15", "c1", "symbol"]).to_parquet(EX / f"rd_{BLK}_{k}.parquet", index=False)
    return r


if __name__ == "__main__":
    t = time.time(); assert UNI in ("hunch200", "lab"); u = SE.universe(X); assert u in (None, UNI), f"SCREEN_DIR was started with universe {u}"; X.mkdir(parents=True, exist_ok=True); (X / "universe.txt").write_text(UNI)
    (BF.DATA / "daily_parts").mkdir(parents=True, exist_ok=True); EX.mkdir(exist_ok=True); syms = SE.symbols(X); n = 15 if UNI == "hunch200" else 20; J = [(OFF + i // n, syms[i:i + n]) for i in range(0, len(syms), n)]
    if NJ: J = J[:NJ[0]]
    rows = 0
    with Pool(int(os.environ.get("WORKERS", "3")), maxtasksperchild=4) as p:
        for i, r in enumerate(p.imap_unordered(job, J)): rows += max(r[1], 0); print(i, r, round(time.time() - t), "s", flush=True)
    for p in glob.glob(f"{BF.DATA}/frames/month=*"):                 # warm-up months hold no parts any more
        if not os.listdir(p): os.rmdir(p)
    print("DONE", BLK, UNI, "frame rows", rows, round(time.time() - t), "s")
