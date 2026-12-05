import sys, pandas as pd, numpy as np, time
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/pk/code")
import features as F
T = pd.read_parquet("/tmp/claude-0/s/804116598332/scratchpad/pk/out/live_trades.parquet")
et = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
T["k"] = et.dt.hour * 60 + et.dt.minute - 570
t0 = time.time()
X = F.features(T[["symbol","date","k","side","entry"]], ["/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min", "/tmp/claude-0/s/804116598332/scratchpad/pk/b1204"], lo="2026-08-01")
T = pd.concat([T, X], axis=1)
print("secs", time.time() - t0, "coverage", X.stockcov.notna().mean(), X.spyret.notna().mean(), X.secret.notna().mean())
T.to_parquet("/tmp/claude-0/s/804116598332/scratchpad/pk/out/live_feat.parquet")
