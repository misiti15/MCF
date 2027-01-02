"""raw hits on the new frames (WBT/frames_new, sessions 2026-11-05 ..) + their lab context; CWT head rows from the new
1-minute bars. Usage: cwd = engine root; python sigraw_new.py. Educational only - not financial advice."""
import os, sys
from pathlib import Path
import pandas as pd, pyarrow.dataset as pads
sys.path.insert(0, str(Path(__file__).parent))
import wbcore as W
B = W.B
WBT = W.SP
out = Path(os.environ.get("RAWOUT", WBT / "rawnew")); out.mkdir(exist_ok=True)
TAG = os.environ.get("TAG", "")  # slice tag (comeback parents built in disk-sized slices)
inv = W.inventory()
mods = {st["setup"]: W.load_mod(st["setup"], st["module"]) for st in inv}
heads = []
for p in sorted((WBT / "m1new").glob("*.parquet")):
    b = pd.read_parquet(p); b.index = pd.DatetimeIndex(b.index).tz_convert(B.TZ)
    h = B.head_rows_from_1min(p.stem, b.astype(float))
    if len(h):
        heads.append(h)
H = pd.concat(heads, ignore_index=True)
for mdir in sorted((WBT / "frames_new").glob("month=*")):
    f = pads.dataset(str(mdir), format="parquet").to_table().to_pandas()
    f["date"] = pd.to_datetime(f["date"]).dt.date.astype(str); f["symbol"] = f["symbol"].astype(str)
    c = pd.read_parquet(WBT / f"ctx_new_{mdir.name}.parquet"); c["date"] = c["date"].astype(str)
    f = f.merge(c, on=["date", "tod"], how="left")
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    fx = B.with_head(f, H[H.date.isin(set(f.date))])
    o = W.raw_hits(f, fx, inv, mods)
    m = mdir.name.split("=")[1]
    o.to_parquet(out / f"raw_{m}n{TAG}.parquet", compression="zstd")
    print(m, len(o), o.date.min(), o.date.max(), flush=True)
