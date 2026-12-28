"""Skeptic T1/T4, step 1: own VWAP / band / cross / touch readings for all 200 names straight from 1-min bars (no pack, no ielib, no mcf code),
then compared with the pack; plus a truncated-bars recompute (plain python loop) for look-ahead. 2-year backtest bars.
usage: skeptic_t1_build.py SCRATCH RESULTS. Educational only - not financial advice."""
import json, sys; from pathlib import Path; import numpy as np, pandas as pd
S, RES = Path(sys.argv[1]), Path(sys.argv[2]); O = S / "sk1"; m = json.load(open(S / "pack/meta.json")); DT, SY = m["dates"], m["symbols"]; di = {d: i for i, d in enumerate(DT)}
HALF = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}; nd, ns = len(DT), len(SY)
lim = np.array([210 if d in HALF else 390 for d in DT]); names = ["vwap", "v_sd", "v_reclaim", "v_touch", "rec_lag", "c", "o", "m1c", "filled", "atr"]
G = {k: np.full((nd, 130, ns), np.nan, np.float32) for k in names}
def ff(a):
    i = np.where(np.isfinite(a), np.arange(a.shape[1]), -1); i = np.maximum.accumulate(i, 1); return np.where(i >= 0, np.take_along_axis(a, np.maximum(i, 0), 1), np.nan)
def crosses(e):
    s = np.sign(e); f = np.zeros_like(s); p = s[:, :-1]; q = s[:, 1:]; f[:, 1:] = np.where((q != p) & (q != 0) & np.isfinite(p) & np.isfinite(q), q, 0)
    r = f.copy()
    for k in (1, 2): z = np.zeros_like(f); z[:, k:] = f[:, :-k]; r = np.where(r == 0, z, r)
    return r
for j, s in enumerate(SY):
    x = pd.read_parquet(S / f"bars1/{s}.parquet"); ix = x.index.tz_convert("America/New_York"); mi = ix.hour * 60 + ix.minute - 570; d = pd.Series(ix.strftime("%Y-%m-%d")).map(di).to_numpy()
    k = np.isfinite(d) & (mi >= 0) & (mi < 390); k[k] &= np.asarray(mi)[k] < lim[d[k].astype(int)]; dd, mm = d[k].astype(int), np.asarray(mi)[k]; g = {}
    for a in ("open", "high", "low", "close", "volume"): g[a] = np.full((nd, 390), np.nan); g[a][dd, mm] = x[a].to_numpy(float)[k]
    v = np.nan_to_num(g["volume"]); tp = np.nan_to_num((g["high"] + g["low"] + g["close"]) / 3); r0 = tp[:, :1] * 0 + np.nanmean(np.where(v > 0, tp, np.nan), 1, keepdims=True); r0 = np.nan_to_num(r0); z = np.where(v > 0, tp - r0, 0)
    V = v.cumsum(1); V = np.where(V > 0, V, np.nan); mu = (v * z).cumsum(1) / V; var = (v * z * z).cumsum(1) / V - mu ** 2; vw = r0 + mu; sd = np.sqrt(np.maximum(var, 0)); past = np.arange(390)[None] < lim[:, None]
    c1 = ff(g["close"]); e3 = np.arange(130) * 3 + 2; c3 = g["close"].reshape(nd, 130, 3); fil = ~np.isfinite(c3).any(2); c = c1[:, e3]; w = vw[:, e3]; q = sd[:, e3]; ok = past[:, e3]
    h = np.where(fil, c, np.nanmax(np.where(np.isfinite(g["high"]), g["high"], -np.inf).reshape(nd, 130, 3), 2)); l = np.where(fil, c, np.min(np.where(np.isfinite(g["low"]), g["low"], np.inf).reshape(nd, 130, 3), 2))
    t = np.zeros((nd, 130)); a, b = c[:, :-1], w[:, :-1]; t[:, 1:] = np.where((a < b) & (h[:, 1:] >= w[:, 1:]) & (c[:, 1:] < w[:, 1:]), -1, np.where((a > b) & (l[:, 1:] <= w[:, 1:]) & (c[:, 1:] > w[:, 1:]), 1, 0))
    fo = np.take_along_axis(g["open"].reshape(nd, 130, 3), np.isfinite(c3).argmax(2)[..., None], 2)[..., 0]
    pc = pd.Series(c[ok]).shift().to_numpy(); H, Lw = h[ok], l[ok]; at = pd.Series(np.nanmax([H - Lw, abs(H - pc), abs(Lw - pc)], 0)).ewm(alpha=1 / 14, adjust=False).mean().to_numpy(); A = np.full((nd, 130), np.nan); A[ok] = at
    lag = crosses((c1 - vw)[:, e3 - 1])                                             # same reading, seen one minute BEFORE the bar close
    R = dict(vwap=w, v_sd=np.clip(np.where(q > 0, (c - w) / np.where(q > 0, q, 1), np.nan), -8, 8), v_reclaim=crosses(c - w), v_touch=t, rec_lag=lag, c=c, o=fo, m1c=c3[:, :, 0], filled=fil.astype(float), atr=A)
    for n in names: G[n][:, :, j] = np.where(ok, R[n], np.nan)
for n in names: np.save(O / f"{n}.npy", G[n])
o = []; P = lambda n: np.load(S / f"pack/{n}.npy", mmap_mode="r"); live = (G["filled"][:, 6:127] == 0) & (G["filled"][:, 7:128] == 0)
pl = (P("raw_filled")[:, 6:127] == 0) & (P("raw_filled")[:, 7:128] == 0); o.append(dict(what="rows live at b and b+1", mine=int(live.sum()), pack=int(pl.sum()), mismatch=int((live != pl).sum())))
for n, pn in (("c", "raw_c"), ("vwap", "raw_vwap"), ("v_sd", "v_sd"), ("v_reclaim", "v_reclaim"), ("v_touch", "v_touch"), ("atr", "raw_atr")):
    a = G[n][:, 6:127][live].astype(float); b = P(pn); b = (b[:, 6:127] if b.shape[1] == 130 else b)[live].astype(float); df = abs(a - b); tol = {"c": 1e-6, "vwap": 1e-5, "atr": 1e-3}.get(n); bad = df > (tol * abs(b) if tol else (.01 + .002 * abs(b)) if n == "v_sd" else .5)
    o.append(dict(what=n, mine=int(np.isfinite(a).sum()), pack=int(np.isfinite(b).sum()), mismatch=int(bad.sum()), max_abs_diff=np.nanmax(df), p999=np.nanquantile(df, .999)))
# look-ahead: only bars with time < close of bar b are kept, everything recomputed in a loop
rng = np.random.default_rng(11); nm = ["SPY", "AAPL", "SOXS", "MSTU", "AAL", "UVXY", "TSLA", "CLSK"] + [str(z) for z in rng.choice([z for z in SY if z not in ("SPY", "AAPL", "SOXS", "MSTU", "AAL", "UVXY", "TSLA", "CLSK")], 2, replace=False)]
ds = np.sort(rng.choice(nd, 40, replace=False)); bad = dict(vw=0, sd=0, rec=0, touch=0); n = 0; mx = [0., 0.]; pv, ps, pr, pt = P("raw_vwap"), P("v_sd"), P("v_reclaim"), P("v_touch")
for s in nm:
    x = pd.read_parquet(S / f"bars1/{s}.parquet"); j = SY.index(s); day = x.index.strftime("%Y-%m-%d")
    for i in ds:
        X = x[day == DT[i]]; last = 126 if lim[i] == 390 else 68
        for b in rng.choice(np.arange(6, last + 1), 12, replace=False):
            t0 = pd.Timestamp(DT[i] + " 09:30", tz="America/New_York"); T = X[(X.index >= t0) & (X.index < t0 + pd.Timedelta(minutes=3 * (int(b) + 1)))]    # truncated
            if not live[i, b - 6, j]: continue
            hist = []; sv = spv = 0.; pts = []; bar = {}
            for ts, r in zip(T.index, T.itertuples()):
                tp = (float(r.high) + float(r.low) + float(r.close)) / 3; sv += r.volume; spv += tp * r.volume; pts.append((tp, r.volume)); k = int((ts - t0).total_seconds() // 180); u = bar.get(k, [-1e9, 1e9, 0, 0]); bar[k] = [max(u[0], r.high), min(u[1], r.low), float(r.close), spv / sv]
            w = spv / sv; sd = (sum(q_ * (p_ - w) ** 2 for p_, q_ in pts) / sv) ** .5; pc = None; rec = 0; age = 99; tc = 0; cc = ww = None
            for k in range(int(b) + 1):
                if k in bar: H, Lo, cn, wn = bar[k]
                elif cc is None: continue
                else: H = Lo = cn = cc; wn = ww
                sg = np.sign(cn - wn); age += 1
                if pc is not None and sg != pc and sg != 0: rec, age = sg, 0
                tc = 0 if cc is None else (-1 if cc < ww and H >= wn and cn < wn else 1 if cc > ww and Lo <= wn and cn > wn else 0); pc, cc, ww = sg, cn, wn
            rec = rec if age <= 2 else 0; vs = np.clip((cc - w) / sd, -8, 8); a, q2 = float(pv[i, b, j]), float(ps[i, b - 6, j]); n += 1; mx = [max(mx[0], abs(a / w - 1)), max(mx[1], abs(q2 - vs))]
            bad["vw"] += abs(a / w - 1) > 1e-5; bad["sd"] += abs(q2 - vs) > .01 + .002 * abs(vs); bad["rec"] += rec != pr[i, b - 6, j]; bad["touch"] += tc != pt[i, b - 6, j]
o.append(dict(what=f"TRUNCATED recompute, {len(nm)} names x 40 sessions: {bad}", mine=n, pack=n, mismatch=sum(bad.values()), max_abs_diff=mx[1], p999=mx[0]))
D = pd.DataFrame(o); D.to_csv(RES / "skeptic_t1_parity.csv", index=False); print(D.to_string()); print(nm)
