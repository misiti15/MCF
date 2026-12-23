"""Gate features shared exactly by engine and live: per (day, symbol) prior close / ADV / ATR% (live priors), gap
(first 1-minute bar open / prior close), ETF class (capsule universe names); per (day, 5-min bucket) SPY return from the
day's open to the last 1-minute close before the bucket. Educational only - not financial advice."""
import glob, gzip, json, pickle, re, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow.compute as pc
SP = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad")
KA = SP / "fastval/r4/knownanswer"
sys.path.insert(0, str(KA / "wt"))
days = sorted(p.name[5:15] for p in (SP / "rstore/packs").glob("1min-*") if p.name[5:15] >= "2026-11-17")
rows, spy = [], []
for d in days:
    with gzip.open(SP / f"rstore/priors/{d}.live.pkl.gz", "rb") as f:
        pri = pickle.load(f)
    t = pq.read_table(SP / f"rstore/packs/1min-{d}.parquet", columns=["symbol", "ts", "open", "close"]).to_pandas()
    t["symbol"] = t.symbol.astype(str)
    first = t.sort_values("ts").groupby("symbol").open.first()
    for s, p in pri.items():
        pc_ = getattr(p, "prev_close", np.nan)
        o = first.get(s, np.nan)
        rows.append((d, s, pc_, getattr(p, "adv", np.nan), (p.atr / pc_ * 100) if pc_ else np.nan,
                     (o / pc_ - 1) * 100 if pc_ and o == o else np.nan))
    sp = t[t.symbol == "SPY"].sort_values("ts")
    sp["ts"] = sp.ts.dt.tz_convert("America/New_York")
    o0 = float(sp.open.iloc[0])
    for b in pd.date_range(f"{d} 09:35", f"{d} 16:00", freq="5min", tz="America/New_York"):
        x = sp[sp.ts + pd.Timedelta(minutes=1) <= b]
        spy.append((d, b.strftime("%H:%M"), float(x.close.iloc[-1]) / o0 * 100 - 100 if len(x) else np.nan))
    print(d, len(pri), flush=True)
F = pd.DataFrame(rows, columns=["day", "symbol", "prev_close", "adv", "atr_pct", "gap"])
names = {}
for f in sorted(glob.glob(str(KA / "capsule/universe/*.csv.gz"))):
    u = pd.read_csv(f, usecols=["symbol", "name"])
    names.update(dict(zip(u.symbol.astype(str), u.name.astype(str))))
pat = re.compile(r"\bETF\b|\bETN\b|iShares|SPDR|ProShares|Direxion|\bDaily\b|\bFund\b|Select Sector|Invesco QQQ|Trust, Series", re.I)  # refined before any scoring
F["etf"] = F.symbol.map(lambda s: bool(pat.search(names.get(s, ""))) if s in names else np.nan)
F.to_parquet(KA / "data/feat_symday.parquet")
pd.DataFrame(spy, columns=["day", "bucket", "spy_ret"]).to_parquet(KA / "data/feat_spy.parquet")
print(F.shape, F.etf.value_counts(dropna=False).to_dict())
