"""SKEPTIC sk_repro4: is the modelled cost behind K (day price at 09:50) right? 60 random symbols: entry price from 1-min bars at the signal
bar's close vs the day price; and the panel's own implied entry cost (0.5 - r on +0.5R targets). 2-year screen. Educational only - not financial advice."""
import os, sys, numpy as np, pandas as pd, pyarrow.parquet as pq
PD, T3, M = os.environ["B3_PANEL"], sys.argv[1], os.environ["MCF_ROOT"] + "/data/cache_hist/1Min/"; L = lambda f: np.load(f"{PD}/{f}.npy", mmap_mode="r")
syms = pd.read_csv(f"{PD}/syms.csv", keep_default_na=False).symbol.to_numpy(); days = pd.read_csv(f"{PD}/days.csv", dtype=str).date.to_numpy(); sc, day, tod = np.asarray(L("sym_codes")), np.asarray(L("day")), np.asarray(L("a_tod")).astype(int); px = np.load(T3 + "/px.npy", mmap_mode="r")
g = np.random.default_rng(4); out = []
for c in g.choice(len(syms), 60, replace=False):
    f = M + syms[c] + ".parquet"
    if not os.path.exists(f): continue
    s = pq.ParquetFile(f).schema_arrow; ix = [n for n in s.names if str(s.field(n).type).startswith("timestamp")][0]; tz = s.field(ix).type.tz; ts = lambda x: pd.Timestamp(x, tz="America/New_York").tz_convert(tz)
    d = pq.read_table(f, columns=["close", ix], filters=[[(ix, "<", ts("2024-11-01"))], [(ix, ">=", ts("2025-03-01"))]]).to_pandas(); t = pd.DatetimeIndex(d[ix] if ix in d else d.index).tz_convert("America/New_York")
    assert not ((t >= "2024-11-01") & (t < "2025-03-01")).any()
    b = pd.DataFrame({"d": t.strftime("%Y-%m-%d"), "m": t.hour * 60 + t.minute + 1, "p": d.close.to_numpy()}); b = b[(b.m > 570) & (b.m <= 900)]; b["k"] = -(-b.m // 5) * 5; b = b.groupby(["d", "k"]).p.last()
    r = np.flatnonzero(sc == c); k = pd.MultiIndex.from_arrays([days[day[r]], tod[r] // 100 * 60 + tod[r] % 100]); out.append(pd.DataFrame({"row": r, "e": b.reindex(k).to_numpy()}))
D = pd.concat(out).sort_values("row"); r = D.row.to_numpy(); D["px"] = px[r]
for k in ("atr_d_pct", "gap", "r_long_t05s05", "r_short_t05s05"): D[k] = np.asarray(L("a_" + k)[r]).astype(float)
D["tod"] = tod[r]; mu = np.where(D.tod < 1030, 1.4, 1.); ec = lambda p: np.where((D.gap.abs() >= 20) | (p < 5), 3, 1) * (.01 + p * 1e-4) * mu / (.0025 * D.atr_d_pct * D.px)
D["ec_px"] = ec(D.px); D["ec_true"] = np.where((D.gap.abs() >= 20) | (D.e < 5), 3, 1) * (.01 + D.e * 1e-4) * mu / (.0025 * D.atr_d_pct * D.px)
print("rows", len(D), "entry price missing", D.e.isna().mean(), "entry/day price q", (D.e / D.px).quantile([.01, .5, .99]).round(4).tolist())
D = D[D.e.notna()]
for nm in ("ec_px", "ec_true"):
    for s in ("long", "short"):
        q = .5 - D[f"r_{s}_t05s05"]; m = (q > 0) & (q < .5) & ((q - D.ec_true).abs() < .05); e = (q - D[nm])[m]; print(nm, s, "targets", m.sum(), "mean diff %.5f median %.5f |diff|<.005 %.3f" % (e.mean(), e.median(), (e.abs() < .005).mean()))
D["dec"] = pd.qcut(D.ec_true, 10, labels=False); print(D.groupby("dec")[["ec_true", "ec_px"]].mean().round(4).T.to_string())
