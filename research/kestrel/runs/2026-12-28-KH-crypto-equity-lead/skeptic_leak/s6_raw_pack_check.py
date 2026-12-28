"""KH-03 skeptic (LEAK) step 6: the reduced grids against raw 1-minute packs (the dispatcher's sample packs, public
release assets already on disk), with my own UTC -> ET arithmetic (fixed offset from the US clock calendar, no tz
database). Checks minute placement of every listed symbol's bars on sample days in both clock regimes and both bar
tiers. Educational only - not financial advice. No outcome is computed.
"""
import glob, json, os
import numpy as np, pandas as pd, pyarrow.parquet as pq
S = "/home/user/kh03-scratch"                       # constants repeated here so the script runs isolated (python -I)
SYMS = sorted(set("COIN HOOD CRCL GLXY FIGR BLSH MARA RIOT CLSK HUT CIFR IREN WULF CORZ BTDR MSTR BMNR SBET BITX MSTU MSTX CONL "
                  "FBTC GBTC BITO ETHU IBIT ETHA SPY QQQ".split()))
NM = 390
HERE = os.path.dirname(os.path.abspath(__file__))

def us_dst(d):
    y = int(d[:4]); ts = pd.Timestamp(d)
    return pd.date_range(f"{y}-03-01", f"{y}-03-31", freq="W-SUN")[1] <= ts < pd.date_range(f"{y}-11-01", f"{y}-11-30", freq="W-SUN")[0]

out = []
for f in sorted(glob.glob(f"{S}/scout/packs/1min-*.parquet")):
    day = os.path.basename(f)[5:15]
    st = pq.ParquetFile(f).metadata
    i = pq.ParquetFile(f).schema_arrow.names.index("ts")
    lo = min(pd.Timestamp(st.row_group(r).column(i).statistics.min) for r in range(st.num_row_groups))
    assert lo >= pd.Timestamp("2025-03-01", tz="UTC"), (f, lo)                 # locked-block guard, footer only
    d = pd.read_parquet(f, filters=[("symbol", "in", SYMS)])
    ts = d.ts.dt.tz_convert("UTC")
    assert ts.dt.strftime("%Y-%m-%d").eq(day).all()
    m = (ts.dt.hour * 60 + ts.dt.minute - (240 if us_dst(day) else 300) - 570).to_numpy()
    z = np.load(f"{S}/bars/{day}.npz", allow_pickle=False)
    ix = {str(s): k for k, s in enumerate(z["syms"])}
    nb = nbad = miss = 0
    for sym, mm, o, c in zip(d.symbol.astype(str), m, d.open.to_numpy(float), d.close.to_numpy(float)):
        if not (0 <= mm < NM):
            continue
        nb += 1
        k = ix.get(sym)
        if k is None:
            miss += 1; continue
        if not (abs(z["O"][k, mm] - o) < 1e-9 and abs(z["C"][k, mm] - c) < 1e-9):
            nbad += 1
    grid_bars = int(np.isfinite(z["C"][[ix[s] for s in ix if s in SYMS]]).sum())
    out.append({"day": day, "regime": "summer" if us_dst(day) else "winter", "tier": "live" if day >= "2026-10-06" else "2y",
                "raw_bars_listed_symbols": nb, "grid_bars": grid_bars, "bars_at_a_different_minute_or_price": nbad, "symbol_missing": miss,
                "first_raw_utc": str(ts.min())[11:16], "last_raw_utc": str(ts.max())[11:16]})
df = pd.DataFrame(out)
print(df.to_string(index=False))
res = {"days": len(df), "summer_days": int((df.regime == "summer").sum()), "winter_days": int((df.regime == "winter").sum()),
       "live_tier_days": int((df.tier == "live").sum()), "raw_bars": int(df.raw_bars_listed_symbols.sum()),
       "mismatches": int(df.bars_at_a_different_minute_or_price.sum()), "grid_minus_raw_bars": int((df.grid_bars - df.raw_bars_listed_symbols).sum())}
print(res)
json.dump({"summary": res, "days": out}, open(f"{HERE}/s6_raw_pack_check.json", "w"), indent=1)
