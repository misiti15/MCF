"""I9 / T3 Live DRY-RUN helper, no API call: re-cuts the 1-min sample already on disk (code/fetch_sample.py layout: one parquet per symbol, split-adjusted) into fetch_live.py's layout,
so that t3_entry.py and t3_live.py (DRY=1) can be run end to end on more trades than the 60-symbol-day API slice. NOT for the real run: the bars are split-adjusted (the real pull is raw)
and the daily bars here are regular-session aggregates of the 1-min bars. It writes OUT/DRY_OFFLINE so the folder cannot be mistaken for a real pull.
usage: t3_dry_bars.py BARS1 OUT      Educational only - not financial advice."""
import sys
from pathlib import Path
import pandas as pd
B1, OUT = Path(sys.argv[1]), Path(sys.argv[2]); (OUT / "m1").mkdir(parents=True, exist_ok=True); (OUT / "p5").mkdir(exist_ok=True); (OUT / "DRY_OFFLINE").write_text("dry-run bars re-cut from the split-adjusted sample; not a real pull\n")
X = []
for p in sorted(B1.glob("*.parquet")):
    b = pd.read_parquet(p); assert str(b.index.min().date()) > "2025-02-28", "locked block"; b = b.rename(columns={"open": "o", "high": "h", "low": "l", "close": "c", "volume": "v"}).reset_index(); b.insert(0, "symbol", p.stem); X.append(b)
x = pd.concat(X, ignore_index=True); x["date"] = x.t.dt.strftime("%Y-%m-%d"); days = sorted(x.date.unique())
d = x.groupby(["symbol", "date"], as_index=False).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), v=("v", "sum")); d.to_parquet(OUT / "daily_raw.parquet", index=False); d.to_parquet(OUT / "daily_split.parquet", index=False)
x5 = x.set_index("t").groupby("symbol").resample("5min", label="left", closed="left").agg({"o": "first", "h": "max", "l": "min", "c": "last", "v": "sum"}).dropna(subset=["o"]).reset_index(); x5["date"] = x5.t.dt.strftime("%Y-%m-%d")
for i, dd in enumerate(days):
    x[x.date == dd].drop(columns="date").to_parquet(OUT / "m1" / f"{dd}.parquet", index=False)
    if i >= 2: x5[x5.date.isin(days[i - 2:i])].drop(columns="date").to_parquet(OUT / "p5" / f"{dd}.parquet", index=False)
print("DRY offline bars:", x.symbol.nunique(), "symbols,", len(days), "sessions", days[0], "..", days[-1], "->", OUT, "| CONFIGS scored by this command: 0")
