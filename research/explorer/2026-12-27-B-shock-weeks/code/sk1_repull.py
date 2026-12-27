"""sk1: re-pull a random sample of 10-minute bars from Alpaca and compare with the stored ones. Educational only - not financial advice."""
import os, numpy as np, pandas as pd, net, sk1_rebuild as k
R = k.R; g = np.random.default_rng(77); sh = pd.read_csv(R + "/sk1_days.csv").date.unique()
pick = sorted(g.choice(sh, 30, replace=False)); sd = sorted(g.choice(sh, 20, replace=False)); B = k.bars(set(pick) | set(sd)); rows = []
jobs = [(d, "SPY") for d in pick] + [(d, "QQQ") for d in pick] + [(d, str(g.choice([s for s in B[d][0] if s not in ("SPY", "QQQ")]))) for d in sd]
by = {}
for d, s in jobs: by.setdefault(d, []).append(s)
for d, ss in by.items():
    o = pd.Timestamp(d + " 09:30", tz="America/New_York").tz_convert("UTC"); e = o + pd.Timedelta(minutes=389)
    r = net.pages("bars", ss, o.strftime("%Y-%m-%dT%H:%M:%SZ"), e.strftime("%Y-%m-%dT%H:%M:%SZ"), timeframe="10Min", adjustment="raw", asof=d)
    for s in ss:
        y = np.full((3, 39), np.nan)
        for q in r.get(s, []):
            i = int((pd.Timestamp(q["t"]) - o).total_seconds() // 600)
            if 0 <= i < 39: y[:, i] = q["o"], q["c"], q["v"]
        x = B[d][1][list(B[d][0]).index(s)]; dp = np.abs(x[:2] / y[:2] - 1) * 1e4
        rows.append((d, s, len(r.get(s, [])), int((np.isnan(x[0]) != np.isnan(y[0])).sum()), np.nanmax(dp) if np.isfinite(dp).any() else np.nan, np.nanmax(np.abs(x[2] / y[2] - 1)) if np.isfinite(y[2]).any() else np.nan))
r = pd.DataFrame(rows, columns="date sym bars nan_mismatch max_price_diff_bp max_vol_diff".split()); r.to_csv(R + "/sk1_repull.csv", index=False); print("requests", net.N[0]); print(r.describe().to_string()); print(r[(r.max_price_diff_bp > .01) | (r.nan_mismatch > 0) | r.max_price_diff_bp.isna()].to_string())
