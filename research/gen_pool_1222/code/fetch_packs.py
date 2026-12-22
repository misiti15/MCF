"""GEN-POOL-1222 step 0: rebuild the 2-year 1-minute cache (data/cache_hist/1Min/<SYM>.parquet, BarStore format) from the
repo's public release packs (bars2y-YYYY-MM = 2-year history, bars-YYYY-MM = live-session bars), lab universe only
(research/lab_symbols.txt), RTH only. No Alpaca calls. The locked block 2024-11..2025-02 is not in the packs and is
refused here anyway. Educational only - not financial advice.

    python research/gen_pool_1222/code/fetch_packs.py --stage DIR [--workers 6]
"""
import argparse, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[3]
LOCKED = ("2024-11-01", "2025-02-28")
OUT = ROOT / "data" / "cache_hist" / "1Min"


def assets():
    out = {}
    for p in (1, 2, 3):
        r = subprocess.run(["gh", "api", f"repos/misiti15/mcf/releases?per_page=100&page={p}"], capture_output=True, text=True)
        for rel in json.loads(r.stdout or "[]"):
            tag = rel["tag_name"]
            if not (tag.startswith("bars2y-") or tag.startswith("bars-")):
                continue
            for a in rel["assets"]:
                n = a["name"]
                if n.startswith("1min-") and n.endswith(".parquet"):
                    d = n[5:15]
                    if LOCKED[0] <= d <= LOCKED[1]:
                        continue
                    out.setdefault(d, (tag, n))     # first seen wins (2y and live packs never share a date)
    return dict(sorted(out.items()))


def one(args):
    d, tag, n, stage, syms = args
    dst = stage / f"{d}.parquet"
    if dst.exists():
        return d, "cached"
    tmp = stage / f"raw-{d}.parquet"
    url = f"https://github.com/misiti15/MCF/releases/download/{tag}/{n}"
    for _ in range(4):
        r = subprocess.run(["curl", "-sSfL", "--retry", "3", "-o", str(tmp), url], capture_output=True)
        if r.returncode == 0:
            break
    else:
        return d, "FAILED"
    t = pq.read_table(tmp)
    os.remove(tmp)
    df = t.to_pandas()
    df["symbol"] = df["symbol"].astype(str)
    df = df[df["symbol"].isin(syms)]
    ts = pd.to_datetime(df["ts"], utc=True).dt.tz_convert("America/New_York")
    hm = ts.dt.hour * 60 + ts.dt.minute
    df = df.assign(ts=ts)[(hm >= 570) & (hm < 960)]
    df = df[["symbol", "ts", "open", "high", "low", "close", "volume"]].sort_values(["symbol", "ts"])
    df.to_parquet(dst, index=False)
    return d, len(df)


def consolidate(stage, syms, chunk=150):
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(stage.glob("20*.parquet"))
    for i in range(0, len(syms), chunk):
        part = sorted(syms)[i:i + chunk]
        fr = [pd.read_parquet(f, filters=[("symbol", "in", part)]) for f in files]
        x = pd.concat(fr, ignore_index=True)
        for s, g in x.groupby("symbol", sort=False):
            g = g.drop(columns="symbol").set_index("ts").sort_index()
            g = g[~g.index.duplicated()]
            g.index.name = None
            g.astype({"volume": "float64"}).to_parquet(OUT / f"{s.upper().replace('/', '_')}.parquet")
        print("consolidated", i + len(part), "/", len(syms), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--consolidate-only", action="store_true")
    a = ap.parse_args()
    stage = Path(a.stage); stage.mkdir(parents=True, exist_ok=True)
    syms = {s.strip() for s in open(ROOT / "research" / "lab_symbols.txt") if s.strip()}
    if not a.consolidate_only:
        A = assets()
        print("packs", len(A), "dates", min(A), "..", max(A), flush=True)
        with ThreadPoolExecutor(a.workers) as ex:
            for k, (d, r) in enumerate(ex.map(one, [(d, t, n, stage, syms) for d, (t, n) in A.items()])):
                if k % 20 == 0 or r == "FAILED":
                    print(d, r, flush=True)
    consolidate(stage, syms)
    print("done")
