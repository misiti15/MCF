"""I9 / T3 2-year screen, step 1: 1-min bars -> lab frames (build_frames.one_chunk of the code checkout, unchanged) and the 15:05-15:55 tail bars for the exit simulation
(research/bdi/cwt/test_b/prep.one, unchanged). No outcome is related to a reading here, and no market-data request is made: the bars are the coordinator's 1-min pull of Hunch's
200 names (BARS1 = ../../ind-vwap/code/fetch.py layout: <SYMBOL>.parquet, index t in New York time, open high low close volume, 09:30-15:59), which must cover each block.
usage: t3_screen_build_frames.py SCREEN_DIR b1|b2 BARS1 [n_chunks]        b1 = 2025-12-01..2026-03-31 (scored 2026-01, 02, 03); b2 = 2026-07-01..2026-09-15 (scored 2026-08, 09-01..15)
       DRY=1 t3_screen_build_frames.py SCREEN_DIR dry BARS1               the small local sample (see t3_screen_env.py)
env WORKERS (default 2), MCF_ROOT. Resumable: chunks already done are skipped. Names without a file in BARS1 are skipped and counted. Scores 0 configurations.
Educational only - not financial advice."""
import glob, os, shutil, sys, time
from multiprocessing import Pool
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_screen_env as SE  # noqa: E402
X, BLK, B1 = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); NJ = [int(a) for a in sys.argv[4:]]; A, Z, MON, OFF = SE.BLOCKS[BLK]; NY = "America/New_York"
BF, lib = SE.patch(X); import prep  # noqa: E402
EX = X / "extra"; _b = BF.build
def safe(d, log=None):
    try: return _b(d, log=log)
    except ValueError as e:
        if "No objects" in str(e): return None
        raise
BF.build = safe


def bars(syms):
    """{symbol: 1-min frame (tz-aware New York index, float64 columns)} for the block's days only"""
    lo, hi = pd.Timestamp(A, tz=NY), pd.Timestamp(Z, tz=NY) + pd.Timedelta(days=1); out = {}
    for s in syms:
        f = B1 / f"{s}.parquet"
        if not f.exists(): continue
        g = pd.read_parquet(f, filters=[("t", ">=", lo), ("t", "<", hi)])[["open", "high", "low", "close", "volume"]].astype("float64"); g.index = g.index.tz_convert(NY)
        g = g.sort_index(); g = g[~g.index.duplicated()]; g.index.name = None; assert not ((g.index >= "2024-11-01") & (g.index < "2025-03-01")).any(), "locked block"
        if len(g): out[s] = g
    return out


def job(j):
    k, syms = j; done = EX / f"done_{BLK}_{k}"
    if done.exists(): return k, -1, 0
    cd = X / "tmp" / f"{BLK}_{k}"; shutil.rmtree(cd, ignore_errors=True); (cd / "1Min").mkdir(parents=True); H = []; M = bars(syms)
    for s, g in M.items(): g.to_parquet(cd / "1Min" / f"{s}.parquet")
    BF.CACHE = cd; prep.CACHE = cd / "1Min"; r = BF.one_chunk((k, sorted(M))) if M else (k, 0)
    for s in sorted(M):
        a, _ = prep.one(s)
        if a is not None:
            a = a[(a.tod > 1500) & (a.date.dt.strftime("%Y-%m").isin(MON))]; H.append(a.assign(**{c: a[c].astype("float32") for c in "hlc"}).drop(columns="vwap"))
    shutil.rmtree(cd)
    for p in glob.glob(f"{BF.DATA}/frames/month=*/part-{k:03d}.parquet"):
        if p.split("month=")[1][:7] not in MON: os.remove(p)
        else:                                                      # same values, tighter encoding, cut at the last scored day (as I1 / I5)
            f = pd.read_parquet(p); f = f[f.date.astype(str) <= SE.LAST]; fl = [c for c in f if f[c].dtype == "float32"]; f.to_parquet(p, index=False, compression="zstd", compression_level=6, use_byte_stream_split=fl, use_dictionary=[c for c in f if c not in fl])
    if H: pd.concat(H).to_parquet(EX / f"ht_{BLK}_{k}.parquet", index=False)
    done.write_text(",".join(sorted(M))); return r[0], r[1], len(M)


if __name__ == "__main__":
    t = time.time(); SE.claim(X); (BF.DATA / "daily_parts").mkdir(parents=True, exist_ok=True); EX.mkdir(exist_ok=True); syms = SE.hunch200(); have = [s for s in syms if (B1 / f"{s}.parquet").exists()]
    print(SE.LABEL, "| block", BLK, A, "..", Z, "| scored months", MON, "| names with a bars file", len(have), "of", len(syms), flush=True); assert have, "no bars"
    if not SE.DRY:
        q = pd.read_parquet(B1 / "SPY.parquet", columns=["close"]).index; assert str(q.min().date()) <= str((pd.Timestamp(A) + pd.Timedelta(days=4)).date()) and str(q.max().date()) >= Z, f"BARS1 does not cover {A}..{Z} (SPY: {q.min()} .. {q.max()})"
    n = 15; J = [(OFF + i // n, syms[i:i + n]) for i in range(0, len(syms), n)]; J = J[:NJ[0]] if NJ else J; rows = 0
    with Pool(int(os.environ.get("WORKERS", "2")), maxtasksperchild=4) as p:
        for i, r in enumerate(p.imap_unordered(job, J)): rows += max(r[1], 0); print(i, r, round(time.time() - t), "s", flush=True)
    for p in glob.glob(f"{BF.DATA}/frames/month=*"):                 # warm-up months hold no parts any more
        if not os.listdir(p): os.rmdir(p)
    print("DONE", BLK, "frame rows", rows, "| frame months", lib.months(), "|", round(time.time() - t), "s | CONFIGS scored: 0")
