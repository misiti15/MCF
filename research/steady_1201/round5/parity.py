"""T2 pipeline parity check: frames from Alpaca 5-minute bars (t2fetch / t2build.frame_of) vs the 2-year frames
(1-minute bars resampled) for a few symbols in 2025-07 (an open FIT month). Writes out/parity.json.
Educational only - not financial advice."""
import json, os, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as ds
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
os.environ["R5START"], os.environ["R5END"] = "2025-03-03", "2025-08-01"
import t2fetch, t2build
tmp = Path(tempfile.mkdtemp(dir="/dev/shm")); t2fetch._init(str(tmp)); t2build._init(str(tmp))
res = {}
for sym in ["AAPL", "AMD", "XLK", "SOFI", "F"]:
    t2fetch.START, t2fetch.END = "2025-03-03", "2025-08-01"
    print(t2fetch.fetch(sym))
    (x, _), _ = t2build.frame_of(sym)
    x = x[pd.Series(x.date).astype(str).str[:7].eq("2025-07").to_numpy()]
    ref = ds.dataset("/home/user/MCF/research/history2y/data/frames/month=2025-07").to_table(filter=ds.field("symbol") == sym).to_pandas()
    ref["date"] = pd.to_datetime(ref.date).dt.date
    m = x.merge(ref, on=["date", "tod"], suffixes=("", "_ref"))
    cols = ["close", "rsi", "rsi5", "vwapDistPct", "fromOpen", "gap", "atr_d", "heat", "flow3", "volumeRatio", "adv20"]
    res[sym] = {"rows_t2pipe": len(x), "rows_ref": len(ref), "matched": len(m),
                **{c: float(np.nanmedian(np.abs(m[c] - m[c + "_ref"]) / (np.abs(m[c + "_ref"]) + 1e-9))) for c in cols}}
    print(sym, res[sym])
json.dump(res, open(HERE / "out" / "parity.json", "w"), indent=1)
