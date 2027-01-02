"""I16 / T3 2-year screen, step 1: 1-min bars of Hunch's 200 names -> lab frames (research/history2y/build_frames.one_chunk unchanged) and the 15:05-15:55 tail (prep.one unchanged).
I14 ../../ind-bb/code/t3_screen_build_frames.py, code unchanged (the prior-day / round-number readings are the frame's own columns, taken in step 3). No outcome is related to a reading here.
[I14 change: env SCREEN_UNIVERSE = hunch200 (default) or lab (the full lab universe; BARS1 must then hold every lab name).]
usage: t3_screen_build_frames.py SCREEN_DIR b1|b2 BARS1 [n_chunks]      env WORKERS (default 2). Chunks already done are skipped. Educational only - not financial advice."""
import glob, os, shutil, sys, time
from multiprocessing import Pool
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_screen_env as SE  # noqa: E402
X, BLK, B1 = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); A, Z, MON, OFF = SE.BLOCKS[BLK]; NJ = [int(a) for a in sys.argv[4:]]; NY = "America/New_York"
BF, lib = SE.patch(X); import prep  # noqa: E402
EX = X / "extra"
_b = BF.build
def safe(d, log=None):
    try: return _b(d, log=log)
    except ValueError as e:
        if "No objects" in str(e): return None
        raise
BF.build = safe


def bars(syms):
    lo, hi = pd.Timestamp(A, tz=NY), pd.Timestamp(Z, tz=NY) + pd.Timedelta(days=1); out = {}
    for s in syms:
        f = B1 / f"{s}.parquet"
        if not f.exists(): continue
        g = pd.read_parquet(f, filters=[("t", ">=", lo), ("t", "<", hi)])[["open", "high", "low", "close", "volume"]].astype("float64"); g.index = g.index.tz_convert(NY)
        g = g.sort_index(); g = g[~g.index.duplicated()]; g.index.name = None; assert not ((g.index >= "2024-11-01") & (g.index < "2025-03-01")).any(), "locked block"
        if len(g): out[s] = g
    return out


def job(j):
    k, syms = j
    if (EX / f"done_{BLK}_{k}").exists(): return k, -1
    cd = X / "tmp" / f"{BLK}_{k}"; (cd / "1Min").mkdir(parents=True, exist_ok=True); H = []; M = bars(syms)
    for s, g in M.items(): g.to_parquet(cd / "1Min" / f"{s}.parquet")
    BF.CACHE = cd; prep.CACHE = cd / "1Min"; r = BF.one_chunk((k, sorted(M)))
    for s in sorted(M):
        a, _ = prep.one(s)
        if a is not None:
            a = a[(a.tod > 1500) & (a.date.dt.strftime("%Y-%m").isin(MON))]; H.append(a.assign(**{c: a[c].astype("float32") for c in "hlc"}).drop(columns="vwap"))
    shutil.rmtree(cd)
    for p in glob.glob(f"{BF.DATA}/frames/month=*/part-{k:03d}.parquet"):
        if p.split("month=")[1][:7] not in MON: os.remove(p)
        else:
            f = pd.read_parquet(p); f = f[f.date.astype(str) <= SE.LAST]; fl = [c for c in f if f[c].dtype == "float32"]; f.to_parquet(p, index=False, compression="zstd", compression_level=6, use_byte_stream_split=fl, use_dictionary=[c for c in f if c not in fl])
    if H: pd.concat(H).to_parquet(EX / f"ht_{BLK}_{k}.parquet", index=False)
    (EX / f"done_{BLK}_{k}").write_text("ok"); return r


if __name__ == "__main__":
    t = time.time(); UNI = os.environ.get("SCREEN_UNIVERSE", "hunch200"); u = SE.universe(X); assert UNI in ("hunch200", "lab") and u in (None, UNI); X.mkdir(parents=True, exist_ok=True); (X / "universe.txt").write_text(UNI)
    (BF.DATA / "daily_parts").mkdir(parents=True, exist_ok=True); EX.mkdir(exist_ok=True); syms = SE.symbols(X); n = 15; J = [(OFF + i // n, syms[i:i + n]) for i in range(0, len(syms), n)]
    if NJ: J = J[:NJ[0]]
    rows = 0
    with Pool(int(os.environ.get("WORKERS", "2")), maxtasksperchild=4) as p:
        for i, r in enumerate(p.imap_unordered(job, J)): rows += max(r[1], 0); print(i, r, round(time.time() - t), "s", flush=True)
    for p in glob.glob(f"{BF.DATA}/frames/month=*"):
        if not os.listdir(p): os.rmdir(p)
    print("DONE", BLK, UNI, "frame rows", rows, round(time.time() - t), "s")
