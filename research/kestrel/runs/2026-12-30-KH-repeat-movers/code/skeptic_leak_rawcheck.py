# Educational only — not financial advice
"""Educational only — not financial advice

KH-04 skeptic LEAK, part 5: the builder's reduce step against RAW 1-minute packs, own per-symbol code.
Three sessions the builder's own check did not use: 2025-12-11 (DEV, 2-year history bars), 2026-08-18 (HOLDOUT,
2-year history bars), 2026-12-10 (HOLDOUT, Live session bars).  Public GitHub release assets only (no Alpaca).
Footer (min ts) is checked before the file is read; the pack is deleted afterwards.  Prints differences only.
"""
import os, sys, subprocess, json, datetime as dt
import numpy as np, pandas as pd, pyarrow.parquet as pq
S = "/home/user/kh04-scratch"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_leak")
URL = "https://github.com/misiti15/mcf/releases/download/{tag}/{name}"
DAYS = ["2025-12-11", "2026-08-18", "2026-12-10"]
res = {}
for day in DAYS:
    assert "2025-03-01" <= day <= "2026-12-23"
    tag = ("bars-" if day >= "2026-10-06" else "bars2y-") + day[:7]
    dest = f"{S}/raw/skeptic-1min-{day}.parquet"
    r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "-o", dest, URL.format(tag=tag, name=f"1min-{day}.parquet")])
    assert r.returncode == 0
    f = pq.ParquetFile(dest); i = f.schema_arrow.names.index("ts")
    mn = min(pd.Timestamp(f.metadata.row_group(k).column(i).statistics.min) for k in range(f.metadata.num_row_groups))
    assert str(mn.tz_convert("America/New_York").date()) == day, mn
    m = pd.read_parquet(dest); os.remove(dest)
    et = m.ts.dt.tz_convert("America/New_York")
    m["mm"] = et.dt.hour * 60 + et.dt.minute - 570
    m = m[(m.mm >= 0) & (m.mm < 390)].drop_duplicates(["symbol", "mm"], keep="last").sort_values(["symbol", "mm"])
    info = {"cols": list(m.columns), "n_rows": len(m), "seconds_nonzero": int((m.ts.dt.second != 0).sum())}
    # price grid: share of closes (>= $5) not on a half-cent grid = adjusted price basis
    px = m.close[m.close >= 5].to_numpy()
    info["share_close_off_halfcent_grid"] = float(np.mean(np.abs(px * 200 - np.round(px * 200)) > 1e-6))
    red = pd.read_parquet(f"{S}/daily/{day}.parquet").set_index("symbol")
    cat = pd.read_parquet(f"{S}/catraw/{day}.parquet").set_index("symbol")
    out = []
    for sym, x in m.groupby("symbol", sort=False):
        mm = x.mm.to_numpy(); o, h, l, c, v = (x[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
        ok = l > 0
        mm, o, h, l, c, v = mm[ok], o[ok], h[ok], l[ok], c[ok], v[ok]
        if not len(mm):
            continue
        d = {"symbol": sym, "open": o[0], "high": h.max(), "low": l.min(), "close": c[-1], "dv": (c * v).sum()}
        e = mm < 20
        d["n20"] = int(e.sum()); d["has_late5"] = bool(((mm >= 15) & (mm < 20)).any())
        d["o930"] = o[e][0] if e.any() else np.nan; d["hi20"] = h[e].max() if e.any() else np.nan
        d["lo20"] = l[e].min() if e.any() else np.nan; d["vol20"] = v[e].sum(); d["c950"] = c[e][-1] if e.any() else np.nan
        ent = np.flatnonzero((mm >= 21) & (mm <= 25))
        d["m_e"] = -1; d["p_e"] = np.nan; d["px90"] = np.nan
        if len(ent):
            me = mm[ent[0]]; d["m_e"] = int(me); d["p_e"] = o[ent[0]]
            w = np.flatnonzero(mm <= me + 89)
            last = mm[w[-1]]
            if last >= me + 85 and last >= me:
                d["px90"] = c[w[-1]]
        # best 90-minute move per side, decision points 09:50..15:00 every 5 minutes
        bu = bd = bpu = bpd = -np.inf
        for m0 in range(20, 331, 5):
            before = np.flatnonzero(mm < m0)
            if not len(before):
                continue
            dp = c[before[-1]]
            w = (mm >= m0) & (mm <= min(m0 + 89, 384))
            if w.sum() < 5:
                continue
            up, dn = h[w].max() - dp, dp - l[w].min()
            bu, bd, bpu, bpd = max(bu, up), max(bd, dn), max(bpu, up / dp), max(bpd, dn / dp)
        d["mv_u"], d["mv_d"], d["pmv_u"], d["pmv_d"] = (x if np.isfinite(x) else np.nan for x in (bu, bd, bpu, bpd))
        out.append(d)
    mine = pd.DataFrame(out).set_index("symbol")
    info["symbols_mine"], info["symbols_reduced"] = len(mine), len(red)
    info["symbol_set_equal"] = bool(set(mine.index) == set(red.index))
    J = mine.join(red, rsuffix="_r", how="inner").join(cat[["mv_u", "mv_d", "pmv_u", "pmv_d"]], rsuffix="_r")
    for k in ("open", "high", "low", "close", "dv", "n20", "has_late5", "o930", "hi20", "lo20", "vol20", "c950", "m_e", "p_e", "px90", "mv_u", "mv_d", "pmv_u", "pmv_d"):
        a, b = J[k].to_numpy(float), J[k + "_r"].to_numpy(float)
        bad = (np.isfinite(a) != np.isfinite(b)) | (np.isfinite(a) & np.isfinite(b) & (np.abs(a - b) > 1e-9 * np.maximum(1, np.abs(b))))
        info[f"diff_{k}"] = int(bad.sum())
    res[day] = info
    print(day, json.dumps(info))
json.dump(res, open(f"{OUT}/rawcheck.json", "w"), indent=1)
