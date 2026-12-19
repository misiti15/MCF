"""Lab frames for the sessions after the history2y cache, with the SAME pipeline as research/history2y/build_frames.py
(1-minute -> resample 5min -> mcf.research.setup_lab.build; adv20 from the 1-minute daily table), warm-up from
data/cache_hist (2026-08-01 .. 2026-11-04) + the new Alpaca bars (WBT/m1new). Writes WBT/frames_new/month=YYYY-MM/
part-<k>.parquet (rows with date >= KEEP_FROM only), then the lab context per month (context_from_frames).
Usage: cwd = engine root; python build_new.py KEEP_FROM [workers]. Educational only - not financial advice."""
import os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads
sys.path.insert(0, str(Path.cwd()))
from mcf.data.bars import resample  # noqa
from mcf.research.setup_lab import build  # noqa
from research.history2y.build_frames import daily_table  # noqa
WBT = Path(os.environ["WBT"]); OUT = WBT / "frames_new"
CACHE = Path("/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min"); TZ = "America/New_York"
KEEP = sys.argv[1] if len(sys.argv) > 1 else "2026-12-04"
KEEP_TO = os.environ.get("KEEP_TO", "9999")  # exclusive; lets the build run in disk-sized slices


def load(sym):
    parts = []
    p = CACHE / f"{sym}.parquet"
    if p.exists():
        d = pads.dataset(str(p), format="parquet"); fld = pads.field("__index_level_0__")
        b = d.to_table(filter=fld >= pd.Timestamp("2026-08-01", tz=TZ)).to_pandas()
        if "__index_level_0__" in b.columns:
            b = b.set_index("__index_level_0__")
        b.index = pd.DatetimeIndex(b.index).tz_convert(TZ)
        parts.append(b[b.index < pd.Timestamp("2026-12-04", tz=TZ)][["open", "high", "low", "close", "volume"]].astype(float))
    q = WBT / "m1new" / f"{sym}.parquet"
    if q.exists():
        b = pd.read_parquet(q); b.index = pd.DatetimeIndex(b.index).tz_convert(TZ)
        parts.append(b[b.index >= pd.Timestamp("2026-12-04", tz=TZ)].astype(float))
    if not parts:
        return pd.DataFrame()
    b = pd.concat(parts).sort_index()
    return b[~b.index.duplicated()]


def chunk(args):
    k, syms = args
    fr = []
    for s in syms:
        df = load(s)
        if df.empty or df.index.max() < pd.Timestamp(KEEP, tz=TZ):
            continue
        dd = daily_table(df, s)
        x = build({s: resample(df, "5min")}, log=lambda *_: None)
        if x is None or not len(x):
            continue
        x = x.reset_index(names="ts")
        x = x[[c for c in x.columns if not c.startswith(("win_", "r_long", "r_short"))]]
        x = x.merge(dd[["date", "adv20"]], on="date", how="left")
        x["adv20"] = x["adv20"].astype("float32")
        x = x[(x["date"].astype(str) >= KEEP) & (x["date"].astype(str) < KEEP_TO)]
        fr.append(x)
    if not fr:
        return k, 0
    x = pd.concat(fr, ignore_index=True)
    for c in x.columns:
        if x[c].dtype == np.float64:
            x[c] = x[c].astype("float32")
    mo = pd.to_datetime(x["date"]).dt.strftime("%Y-%m")
    for m, g in x.groupby(mo):
        p = OUT / f"month={m}"; p.mkdir(parents=True, exist_ok=True)
        g.to_parquet(p / f"part-{KEEP}-{k:03d}.parquet", index=False, compression="zstd")
    return k, len(x)


if __name__ == "__main__":
    syms = (WBT / "universe.txt").read_text().split()
    jobs = [(i // 40, syms[i:i + 40]) for i in range(0, len(syms), 40)]
    t0 = time.time(); n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as p:
        for k, r in p.imap_unordered(chunk, jobs):
            n += r; print(k, r, n, round(time.time() - t0), flush=True)
    if os.environ.get("NO_CTX"):
        sys.exit(0)  # slices reuse the full-month context already on disk (ctx_new_month=*.parquet)
    from mcf.strategies.lab_context import CONTEXT_COLS, context_from_frames
    for mdir in sorted(OUT.glob("month=*")):
        df = pads.dataset(str(mdir), format="parquet").to_table(columns=["symbol", "date", "tod", "fromOpen", "vwapDistPct"]).to_pandas()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        c = context_from_frames(df); c["date"] = c["date"].astype(str)
        for col in CONTEXT_COLS:
            c[col] = c[col].astype("float32")
        c.to_parquet(WBT / f"ctx_new_{mdir.name}.parquet", index=False)
        print("context", mdir.name, len(c), flush=True)
