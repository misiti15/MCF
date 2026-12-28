"""KH-03 skeptic (LEAK) step 2: clock checks. Educational only - not financial advice.
(a) equity bar stamps (bar start? both DST regimes?), (b) crypto bars UTC -> ET and bar-start, by DST regime and in
the weeks next to each clock change, (c) where the spot move sits around IBIT shock minutes, (d) tier boundary
signatures (2-year history bars vs Live session bars). Trigger-against-trigger and bar-shape facts only; the one
follower number here (lag correlation by tier) is labelled. Bar study, not Live trades.
"""
import glob, json, os
import numpy as np, pandas as pd
from sk_lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}
W = World()
n = len(W.days)

# ------------------------------------------------------------------ (a) equity stamps
def us_dst(d):  # US daylight time: second Sunday of March .. first Sunday of November
    y = int(d[:4]); ts = pd.Timestamp(d)
    mar = pd.date_range(f"{y}-03-01", f"{y}-03-31", freq="W-SUN")[1]
    nov = pd.date_range(f"{y}-11-01", f"{y}-11-30", freq="W-SUN")[0]
    return mar <= ts < nov
bad = []; cnt = {"13:30": 0, "14:30": 0}
for f in sorted(glob.glob(f"{S}/meta/20*.json")):
    m = json.load(open(f)); hh = m["footer_min_utc"][11:16]; cnt[hh] = cnt.get(hh, 0) + 1
    exp = "13:30" if us_dst(m["session"]) else "14:30"
    if hh != exp or m["first_bar_et"] != "09:30:00":
        bad.append((m["session"], hh, m["first_bar_et"]))
OUT["equity_first_bar_utc"] = {"counts": cnt, "sessions_not_matching_US_clock_calendar": bad}
# opening burst sits in the bar stamped 09:30 (bar start) - volume of minute 0 vs minute 1 and vs the minute before
# the close; with bar-END stamps the opening cross would be in the bar stamped 09:31
def vol_ratio(sym):
    k = IX[sym]; v = W.V[:, k]
    return {"v0_gt_v1_share": float(np.mean(v[:, 0] > v[:, 1])), "median_v0_over_v1": float(np.nanmedian(v[:, 0] / v[:, 1])),
            "v389_gt_v388_share": float(np.mean(v[:, 389] > v[:, 388])), "median_v389_over_v388": float(np.nanmedian(v[:, 389] / v[:, 388]))}
OUT["opening_burst"] = {s: vol_ratio(s) for s in ("SPY", "QQQ", "IBIT", "COIN", "MSTR")}

# ------------------------------------------------------------------ (b) crypto stamps
parts = []
for f in sorted(glob.glob(f"{S}/crypto_full/*.parquet")):
    d = pd.read_parquet(f, columns=["symbol", "t", "o", "c", "n"]); assert d.t.min() >= pd.Timestamp("2025-03-01", tz="UTC")
    parts.append(d)
cr = pd.concat(parts).drop_duplicates(["symbol", "t"], keep="last")
utc_min = cr.t.dt.hour * 60 + cr.t.dt.minute
cr["day_utc"] = cr.t.dt.strftime("%Y-%m-%d")
# my own UTC -> ET: offset from the US clock calendar (not tz database) as a second route
off = cr.day_utc.map({d: (240 if us_dst(d) else 300) for d in cr.day_utc.unique()})
cr["m"] = utc_min - off - 570
cr = cr[(cr.m >= 0) & (cr.m < NM) & cr.day_utc.isin(W.si)]
spot = {s: np.full((n, NM), np.nan) for s in ("BTC/USD", "ETH/USD")}
spot_n = {s: np.full((n, NM), np.nan) for s in spot}
spot_o = {s: np.full((n, NM), np.nan) for s in spot}
for s, g in cr.groupby("symbol"):
    ii = g.day_utc.map(W.si).values; spot[s][ii, g.m.values] = g.c.values; spot_n[s][ii, g.m.values] = g.n.values
    spot_o[s][ii, g.m.values] = g.o.values
np.savez_compressed(f"{S}/skeptic_leak_spot.npz", btc=spot["BTC/USD"], eth=spot["ETH/USD"], btc_n=spot_n["BTC/USD"],
                    eth_n=spot_n["ETH/USD"], btc_o=spot_o["BTC/USD"], eth_o=spot_o["ETH/USD"])

def r1(c):
    r = np.full_like(c, np.nan); r[:, 1:] = np.log(c[:, 1:] / c[:, :-1]); return r
def lagc(x, y, k, lo=20, hi=385):   # corr(x[t], y[t+k]) over real consecutive bars
    a = x[lo:hi]; idx = np.arange(lo, hi) + k; ok = (idx >= 1) & (idx < NM)
    b = np.full(len(a), np.nan); b[ok] = y[idx[ok]]
    m = np.isfinite(a) & np.isfinite(b)
    return np.corrcoef(a[m], b[m])[0, 1] if m.sum() >= 200 else np.nan
pairs = {"BTC/USD~IBIT": (r1(spot["BTC/USD"]), r1(W.C[:, IX["IBIT"]])), "ETH/USD~ETHA": (r1(spot["ETH/USD"]), r1(W.C[:, IX["ETHA"]]))}
LAGS = (-61, -60, -59, -2, -1, 0, 1, 2, 59, 60, 61)
res = {}
for nm, (rs, rf) in pairs.items():
    tab = np.array([[lagc(rs[i], rf[i], k) for k in LAGS] for i in range(n)])
    dst = np.array([us_dst(d) for d in W.days])
    o = {}
    for tag, sel in (("all", np.ones(n, bool)), ("summer_time", dst), ("winter_time", ~dst),
                     ("week_after_2025-11-02", np.array([("2025-11-03" <= d <= "2025-11-07") for d in W.days])),
                     ("week_before_2025-11-02", np.array([("2025-10-27" <= d <= "2025-10-31") for d in W.days])),
                     ("week_before_2026-03-08", np.array([("2026-03-02" <= d <= "2026-03-06") for d in W.days])),
                     ("week_after_2026-03-08", np.array([("2026-03-09" <= d <= "2026-03-13") for d in W.days])),
                     ("week_before_2026-11-01", np.array([("2026-10-26" <= d <= "2026-10-30") for d in W.days])),
                     ("week_after_2026-11-01", np.array([("2026-11-02" <= d <= "2026-11-06") for d in W.days])),
                     ("EU_US_clock_gap_weeks", np.array([("2025-10-27" <= d <= "2025-10-31") or ("2026-03-09" <= d <= "2026-03-27")
                                                         or ("2026-10-26" <= d <= "2026-10-30") for d in W.days]))):
        t = tab[sel]; ok = np.isfinite(t[:, LAGS.index(0)])
        if ok.sum() == 0:
            continue
        best = np.array(LAGS)[np.nanargmax(t[ok], axis=1)]
        o[tag] = {"sessions": int(ok.sum()), **{f"lag{k:+d}": round(float(np.nanmedian(t[ok][:, j])), 3) for j, k in enumerate(LAGS)},
                  "lag0_best_share": float(np.mean(best == 0))}
    res[nm] = o
OUT["crypto_vs_fund_lag_corr (positive lag = spot leads the fund)"] = res

# ------------------------------------------------------------------ (c) spot around IBIT shock minutes
sig = W.sigma("IBIT"); k = IX["IBIT"]
elig = np.array([(d >= "2025-09-16") and d != "2026-03-12" for d in W.days])
rows = []
sp, spn = spot["BTC/USD"], spot_n["BTC/USD"]
for (i, t, side, z, r) in W.shocks("IBIT", sig, 3.0):
    if not elig[i] or W.block[W.days[i]] not in ("dev", "holdout"):
        continue
    c = sp[i]
    rr = {f"s{j:+d}": (np.log(c[t + j] / c[t + j - 1]) * side * 1e4 if np.isfinite(c[t + j]) and np.isfinite(c[t + j - 1]) else np.nan)
          for j in (-3, -2, -1, 0, 1, 2)}
    ci = W.C[i, k]
    ri = {f"f{j:+d}": np.log(ci[t + j] / ci[t + j - 1]) * side * 1e4 for j in (-3, -2, -1, 0, 1, 2)}
    rows.append({"session": W.days[i], "split": W.block[W.days[i]], "t": t, "absz": abs(z), "fund_bp": abs(r) * 1e4,
                 "spot_trades_t": spn[i, t], **rr, **ri})
E = pd.DataFrame(rows)
E.to_parquet(f"{S}/skeptic_leak_spot_at_shocks.parquet")
o = {}
for tag, e in (("all eligible P0 shocks", E), ("dev", E[E.split == "dev"]), ("holdout", E[E.split == "holdout"]),
               ("|z| >= 4", E[E.absz >= 4]), ("spot bar t has trades", E[E.spot_trades_t > 0]),
               ("spot bar t has no trade (quotes)", E[E.spot_trades_t == 0])):
    o[tag] = {"n": int(len(e)), "fund_shock_bp_mean": round(float(e.fund_bp.mean()), 1),
              **{f"spot_{j:+d}_mean_bp": round(float(e[f"s{j:+d}"].mean()), 2) for j in (-3, -2, -1, 0, 1, 2)},
              **{f"fund_{j:+d}_mean_bp": round(float(e[f"f{j:+d}"].mean()), 2) for j in (-3, -2, -1, 0, 1, 2)},
              "share_spot_move_t-1_bigger_than_t": float(np.mean(e["s-1"] > e["s+0"])),
              "share_spot_t+1_ge_half_fund_shock": float(np.mean(e["s+1"] >= 0.5 * e.fund_bp)),
              "share_spot_t-1_ge_half_fund_shock": float(np.mean(e["s-1"] >= 0.5 * e.fund_bp)),
              "share_spot_t_ge_half_fund_shock": float(np.mean(e["s+0"] >= 0.5 * e.fund_bp))}
OUT["spot_BTCUSD_signed_1min_returns_around_IBIT_3sigma_shock_minute_t (bp, + = shock direction)"] = o

# ------------------------------------------------------------------ (d) tier boundary signatures
def signature(sel):
    o = {}
    for s in ("IBIT", "SPY", "COIN", "MSTR", "MARA", "RIOT", "CIFR", "SBET", "FBTC"):
        kk = IX[s]; c, op = W.C[sel, kk], W.O[sel, kk]
        r = np.log(c[:, 21:385] / c[:, 20:384]); a, b = r[:, 1:].ravel(), r[:, :-1].ravel(); m = np.isfinite(a) & np.isfinite(b)
        gap = np.abs(np.log(op[:, 21:385] / c[:, 20:384])) * 1e4
        o[s] = {"bars_per_session": float(np.isfinite(c).sum(1).mean()), "ret_autocorr_lag1": round(float(np.corrcoef(a[m], b[m])[0, 1]), 3),
                "median_abs_open_vs_prev_close_bp": round(float(np.nanmedian(gap)), 2),
                "share_zero_1min_returns": round(float(np.mean(r[np.isfinite(r)] == 0)), 3),
                "median_bar_volume": float(np.nanmedian(W.V[sel, kk]))}
    return o
d = np.array(W.days)
OUT["tier_signatures"] = {"2y_last_40_sessions (to 2026-10-05)": signature(np.where(d <= "2026-10-05")[0][-40:]),
                          "live_first_40_sessions (from 2026-10-06)": signature(np.where(d >= "2026-10-06")[0][:40]),
                          "live_all": signature(np.where(d >= "2026-10-06")[0])}
# overnight ratio at the tier change for every listed symbol (adjusted history meets unadjusted live bars)
i0, i1 = W.si["2026-10-05"], W.si["2026-10-06"]
gaps = {}
for s in SYMS:
    kk = IX[s]; a = W.last_close(i0, kk, 389); b = W.O[i1, kk][np.isfinite(W.O[i1, kk])][0] if W.has[i1, kk].any() else np.nan
    gaps[s] = round(float(b / a), 4)
OUT["open_2026-10-06_over_close_2026-10-05"] = gaps
# follower lag correlation by tier (EXPLORATORY, 1 configuration): corr(IBIT r[t], miner-basket r[t+1]) per session
def basket(i, names):
    x = np.array([np.r_[np.nan, np.log(W.C[i, IX[s], 1:] / W.C[i, IX[s], :-1])] for s in names])
    c = np.isfinite(x).sum(0)
    return np.where(c >= 3, np.nansum(x, 0) / np.maximum(c, 1), np.nan)
ri = r1(W.C[:, IX["IBIT"]])
lg = {}
for tag, sel in (("dev", [i for i, x in enumerate(W.days) if W.block[x] == "dev"]),
                 ("holdout_2y", [i for i, x in enumerate(W.days) if W.block[x] == "holdout" and W.tier[x] == "2y"]),
                 ("holdout_live", [i for i, x in enumerate(W.days) if W.block[x] == "holdout" and W.tier[x] == "live"])):
    for gname, names in (("STK", STK), ("MIN", MIN), ("CTL_1x", CTL)):
        t = np.array([[lagc(ri[i], basket(i, names), kq) for kq in (-1, 0, 1, 2)] for i in sel])
        lg[f"{tag}_{gname}"] = {f"lag{kq:+d}": round(float(np.nanmedian(t[:, j])), 3) for j, kq in enumerate((-1, 0, 1, 2))}
OUT["IBIT_vs_group_1min_lag_corr_by_tier (EXPLORATORY; + lag = IBIT leads)"] = lg
json.dump(OUT, open(f"{HERE}/s2_timing.json", "w"), indent=1, default=str)
print(json.dumps(OUT, indent=1, default=str))
