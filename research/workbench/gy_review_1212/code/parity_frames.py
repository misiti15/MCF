import sys, os, importlib.util, pandas as pd, numpy as np, pyarrow.dataset as pads
sys.argv = ["x", "2026-12-01"]; os.environ["KEEP_TO"] = "2026-12-04"
spec = importlib.util.spec_from_file_location("bn", os.environ["WBT"] + "/code/build_new.py"); bn = importlib.util.module_from_spec(spec); spec.loader.exec_module(bn)
from mcf.data.bars import resample
from mcf.research.setup_lab import build
from research.history2y.build_frames import daily_table
syms = ["AAPL", "SOXL", "TSLA", "JPM", "XLE", "PLTR", "KRE", "MSTR"]
ref = pads.dataset("research/history2y/data/frames/month=2026-12", format="parquet").to_table().to_pandas()
ref = ref[ref.symbol.astype(str).isin(syms)]
for s in syms:
    df = bn.load(s); dd = daily_table(df, s)
    x = build({s: resample(df, "5min")}, log=lambda *_: None).reset_index(names="ts").merge(dd[["date", "adv20"]], on="date", how="left")
    x = x[(x.date.astype(str) >= "2026-12-01") & (x.date.astype(str) < "2026-12-04")]
    r = ref[ref.symbol.astype(str) == s]
    m = x.merge(r, on=["date", "tod"], suffixes=("", "_r"))
    cols = [c for c in ["close", "rsi", "atr_d", "gap", "fromOpen", "vwapDistPct", "heat", "buyPressure", "adv20"] if c in x and c + "_r" in m]
    bad = {c: float(np.nanmax(np.abs(m[c].astype(float) - m[c + "_r"].astype(float)))) for c in cols}
    print(s, len(x), len(r), len(m), {k: round(v, 4) for k, v in bad.items()})
