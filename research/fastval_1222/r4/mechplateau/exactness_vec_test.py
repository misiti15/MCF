import sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fastval/r4/mechplateau")
import nb_lib as N, numpy as np, pandas as pd
df, idx = N.F.frame_cache(pd.Timestamp("2026-11-20").date())
syms = list(idx)[:300]
cols = [x for x in df.columns if x not in ("symbol", "ts")]
names = ["range_exp", "slope6_atr", "ret3_atr", "flow3", "macd_hist", "rsi", "adx7", "bars_since_lod", "dist_pdl_atr", "day_vs_prev_range", "eff6", "vwap_atr", "upper_wick", "new_lod", "orb_fail_up", "bear_div", "sma20_slope_pct", "ret_since950_atr", "rsiSlope", "volumeRatio", "rvol_day", "emaDiff_chg3", "flow_shift", "bb_pctb12", "from_pc_atr", "or_high_dist_atr", "or_low_dist_atr", "vwapReclaim", "dist_pdh_atr", "bars_since_hod"]
rows = np.concatenate([np.arange(*idx[s]) for s in syms]); sub = df.iloc[rows]
big = sub[cols].astype({k: "float64" for k in cols if str(sub[k].dtype) == "float32"}); big.index = pd.DatetimeIndex(sub["ts"])
big["symbol"] = sub["symbol"].to_numpy(); big["date"] = "2026-11-20"
t=time.time(); X = N._orig_compute(big, names=names, context=False); tv=time.time()-t
off=0; bad=0; t=time.time()
for s in syms:
    a,b = idx[s]; s1=df.iloc[a:b]; g=s1[cols].astype({k: "float64" for k in cols if str(s1[k].dtype) == "float32"}); g.index=pd.DatetimeIndex(s1["ts"])
    x = N._orig_compute(g, names=names, context=False)
    xs = X.iloc[off:off+(b-a)]; off += b-a
    A=x.to_numpy(float); B=xs.to_numpy(float)
    if not np.array_equal(np.isnan(A), np.isnan(B)) or not np.allclose(np.nan_to_num(A), np.nan_to_num(B), rtol=0, atol=0): bad+=1
tp=time.time()-t
print("symbols", len(syms), "mismatching symbols", bad, "vec s", round(tv,2), "per-symbol s", round(tp,2))
