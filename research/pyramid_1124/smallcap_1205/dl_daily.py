"""Daily bars (split-adjusted SIP) for the candidate list, two segments outside the locked block. Educational only."""
import time, sclib as L, pandas as pd
t = L.symbol_table(); t.to_parquet(L.SCD / "symbol_table.parquet", index=False)
syms = sorted(set(t.loc[t["drop"].isna(), "sym"].unique()) | {"SPY", "IWM"})   # SPY / IWM context only
t0 = time.time(); parts = []
for a, b in L.DSEG:
    d = L.daily(syms, a, b); parts.append(d); print(a, b, len(d), f"{time.time()-t0:.0f}s", L.STATS, flush=True)
d = pd.concat(parts, ignore_index=True)
assert not d.date.map(L.locked).any()
d.to_parquet(L.SCD / "daily.parquet", index=False)
print("syms with bars", d.sym.nunique(), "of", len(syms))
