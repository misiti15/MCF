import json, os, importlib
import q_common as C
from q_common import *
def touch_px(sym, t, side, buy):  # buy=True -> ask
    b, a = q(sym, t); return a if buy else b
def entry_touch(df, d):
    return np.array([touch_px(s_, t + pd.Timedelta(seconds=d), sd, sd > 0) for s_, t, sd in zip(df.symbol, df.entry_utc, df.side)])
def flat_touch(df, d):
    return np.array([touch_px(s_, (pd.Timestamp(f"{dt} 15:55", tz=SM.NY) + pd.Timedelta(seconds=d)).tz_convert("UTC"), sd, sd < 0) for s_, dt, sd in zip(df.symbol, df.date, df.side)])
fit = {}
lv, pv = pairs("calibration"); risk = (lv.entry - lv.stop).abs(); s = lv.side
grid = {}
for d in (0, 15, 30, 45, 60, 75):
    e = entry_touch(pv, d); g = -(e - lv.entry) * s / risk
    grid[d] = {"gap_R": float(np.nanmean(g)), "med_abs_R": float(np.nanmedian(np.abs(g))), "bps_gap": float(np.nanmean(-(e - lv.entry) * s / lv.entry * 1e4))}
fit["entry_delay_grid"] = grid
d_e = min(grid, key=lambda d: grid[d]["med_abs_R"] + abs(grid[d]["gap_R"]))
# k_e (bps, adverse) so mean entry gap -> <= 0, rounded up to 0.5 bps
e = entry_touch(pv, d_e); k = 0.0
while True:
    ek = e * (1 + s * k / 1e4); gk = np.nanmean(-(ek - lv.entry) * s / risk)
    if gk <= 0 or k > 50: break
    k += 0.5
fit.update({"d_e": d_e, "k_e_bps": k, "entry_gap_after_fit_R": float(gk)})
fl = lv.exit_reason.astype(str).str.contains("flatten") & pv.exit_reason.astype(str).str.contains("flatten")
xg = {}
for d in (2, 5, 10, 20, 40, 50, 57, 65):
    x = flat_touch(pv[fl], d); xg[d] = float(np.nanmean((x - lv[fl].exit) * s[fl] / risk[fl]))
fit["flatten_delay_grid_gapR"] = xg
d_x = 57  # pre-registered: calibration median live flatten delay (q0: 56.7 s)
x = flat_touch(pv[fl], d_x); k = 0.0
while True:
    xk = x * (1 - s[fl] * k / 1e4); gk = np.nanmean((xk - lv[fl].exit) * s[fl] / risk[fl])
    if gk <= 0 or k > 50: break
    k += 0.5
fit.update({"d_x": d_x, "k_x_bps": k, "flatten_gap_after_fit_R": float(gk)})
json.dump(fit, open(os.path.join(V, "fit_calibration.json"), "w"), indent=1); print(json.dumps(fit, indent=1))
def variant(P, d_e, k_e, d_x=None, k_x=0.0):
    P = P.copy(); risk = (P.entry - P.stop).abs()
    e = entry_touch(P, d_e) * (1 + P.side * k_e / 1e4); e = np.where(np.isfinite(e), e, P.entry)
    P["r"] = P.r - P.side * (e - P.entry) / risk; P["entry"] = e
    if d_x is not None:
        m = P.exit_reason.astype(str).str.contains("flatten").values
        x = flat_touch(P[m], d_x) * (1 - P.side[m] * k_x / 1e4); x = np.where(np.isfinite(x), x, P.exit[m])
        P.loc[m, "r"] = P.r[m] + P.side[m] * (x - P.exit[m]) / risk[m]; P.loc[m, "exit"] = x
    return P
P = pred()
V4 = {"Q1_k0": variant(P, 0, 0.0), "Q1_fit": variant(P, d_e, fit["k_e_bps"]),
      "Q2_k0": variant(P, 0, 0.0, 2, 0.0), "Q2_fit": variant(P, d_e, fit["k_e_bps"], d_x, fit["k_x_bps"])}
for n, df in V4.items(): df.drop(columns=["entry_utc"]).to_parquet(os.path.join(V, f"pred_{n}.parquet"))
