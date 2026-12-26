"""B13 skeptic REBUILD: signals, next-minute path, costs, control and statistics written again from raw bars; imports nothing from lib.py, build.py or mcf.
RECENT bars come from the 1-minute cache, OLD bars from the raw 5-minute files. Usage: python sk_rebuild.py bars|run old|new ; python sk_rebuild.py compare | hand. Env B13_DATA, SK_TMP, MCF_ROOT. Educational only - not financial advice."""
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numba as nb, numpy as np, pandas as pd
REPO = Path(__file__).resolve().parents[4]; RAW = Path(os.environ["B13_DATA"]); TMP = Path(os.environ["SK_TMP"]); ONE = Path(os.environ["MCF_ROOT"]) / "data/cache_hist/1Min"; EARN = Path(os.environ["MCF_ROOT"]) / "research/bdi/earnings/data/earnings_yf.parquet"
OUT = Path(__file__).parents[1] / "results"; NAMES = (REPO / "research/lab_symbols.txt").read_text().split(); EPOCH = np.datetime64("2020-01-01"); ND = 2600
SPAN = {"old": ("2021-01-04", "2024-09-30"), "new": ("2024-10-01", "2026-12-23")}; WIN = dict(OPEN=(950, 1030), AM=(950, 1100), LAM=(1030, 1200), MID=(1100, 1300), LUNCH=(1130, 1400), PM=(1300, 1500), LATE=(1400, 1500))
EXITS = ["t05s1", "t1s1", "t1s05", "t05s05", "hold", "holdtr"]; UP = [.5, 1, 1, .5, 0, 0]; DN = [1, 1, .5, .5, 1, 1]; TR = [0, 0, 0, 0, 0, 1]; FL = np.array([20e6, 50e6, 95e6, 150e6]); CTX = ["breadth", "breadth_open", "spy_fo", "qqq_fo"]
def rules():
    p = pd.read_csv(REPO / "research/gen_pool_1222/pool.csv"); p = p[p.side == "short"]; return [(i, json.loads(s)) for i, s in zip(p.pool_id, p.spec_json)]
# ---------------------------------------------------------------- bars
def fn(s): return s.replace("/", "_")
def mkbars(a):
    s, rg = a; f = (ONE if rg == "new" else RAW / "5Min_old") / f"{fn(s)}.parquet"
    if not f.exists(): return 0
    d = pd.read_parquet(f); t = pd.DatetimeIndex(d.index if rg == "new" else d.ts); loc = t.tz_localize(None); day = loc.values.astype("datetime64[D]"); assert not ((day >= np.datetime64("2024-11-01")) & (day <= np.datetime64("2025-02-28"))).any()
    mi = (loc.hour * 60 + loc.minute).to_numpy(); dn = (day - EPOCH).astype(int); k = dn * 288 + mi // 5; X = d[["open", "high", "low", "close", "volume"]].to_numpy(float); o = np.argsort(dn * 1440 + mi, kind="stable"); k, X = k[o], X[o]
    st = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); en = np.r_[st[1:], len(k)] - 1
    b = np.column_stack([k[st] // 288, k[st] % 288 * 5, X[st, 0], np.maximum.reduceat(X[:, 1], st), np.minimum.reduceat(X[:, 2], st), X[en, 3], np.add.reduceat(X[:, 4], st), np.add.reduceat(X[:, 3] * X[:, 4], st)]); np.save(TMP / f"bars_{rg}" / f"{fn(s)}.npy", b); return len(b)
# ---------------------------------------------------------------- features
@nb.njit(cache=True)
def roll(x, n, how):
    r = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        a = x[i - n + 1]
        for j in range(i - n + 2, i + 1):
            y = x[j]
            if np.isnan(y): a = np.nan; break
            a = a + y if how == 0 else (max(a, y) if how == 1 else min(a, y))
        r[i] = a
    return r
@nb.njit(cache=True)
def ema(x, n):
    k = 2 / (n + 1); r = x.copy()
    for i in range(1, len(x)): r[i] = r[i - 1] + k * (x[i] - r[i - 1])
    return r
def lag(x, k): r = np.full_like(x, np.nan); r[k:] = x[:-k]; return r
def srsi(c, n):
    d = c - lag(c, 1); g = roll(np.where(np.isnan(d), np.nan, np.maximum(d, 0)), n, 0); l = roll(np.where(np.isnan(d), np.nan, np.maximum(-d, 0)), n, 0); return np.where(np.isnan(g), np.nan, np.where(l == 0, 100., 100 * g / (g + np.where(l == 0, 1, l))))
def L2(M, k): r = np.full_like(M, np.nan); r[:, k:] = M[:, :-k]; return r
def R2(M, n): return np.stack([M] + [L2(M, j) for j in range(1, n)])
def since(F):
    r = np.full(F.shape, np.nan); a = np.full(len(F), np.nan)
    for j in range(F.shape[1]): a = np.where(F[:, j], j, a); r[:, j] = j - a
    return r
def base(b):
    """per-bar basics from raw bars: day bounds, gap, move from open, VWAP distance, daily ATR, trailing dollar volume"""
    dn, mi, o, h, l, c, v, dv = b.T; st = np.flatnonzero(np.r_[True, dn[1:] != dn[:-1]]); en = np.r_[st[1:], len(dn)] - 1; g = np.repeat(np.arange(len(st)), en - st + 1); H, Lo, C = np.maximum.reduceat(h, st), np.minimum.reduceat(l, st), c[en]
    pc = lag(C, 1); tr = np.fmax(H - Lo, np.fmax(abs(H - pc), abs(Lo - pc))); atr = pd.Series(tr).rolling(14, min_periods=10).mean().shift(1).to_numpy(); adv = pd.Series(np.add.reduceat(dv, st)).shift(1).rolling(20, min_periods=5).mean().to_numpy()
    q = (h + l + c) / 3 * v; cs, cv = np.cumsum(q), np.cumsum(v); z0, z1 = np.r_[0, cs][st][g], np.r_[0, cv][st][g]
    with np.errstate(all="ignore"): vw = (cs - z0) / (cv - z1); vd = (c - vw) / vw * 100
    return dict(g=g, st=st, en=en, H=H, L=Lo, pc=pc[g], atr=atr[g], adv=adv[g], open=o[st][g], fo=(c / o[st][g] - 1) * 100, gap=(o[st] / pc - 1)[g] * 100, vd=vd, tod=((mi + 5) // 60 * 100 + (mi + 5) % 60).astype(int), sl=((mi + 5 - 590) // 5).astype(int), pdh=lag(H, 1)[g], pdl=lag(Lo, 1)[g])
def feats(b, B):
    dn, mi, o, h, l, c, v, dv = b.T; A = np.where(B["atr"] > 0, B["atr"], np.nan); F = {}; ok = np.isfinite(B["atr"])
    with np.errstate(all="ignore"):
        F["rsi"] = srsi(c, 14); F["rsi5"] = srsi(c, 5); F["rsiSlope"] = F["rsi"] - lag(F["rsi"], 3); e9, e21 = ema(c, 9), ema(c, 21); F["emaDiff"] = (e9 / e21 - 1) * 100; macd = (ema(c, 12) - ema(c, 26)) / c * 100; F["volumeRatio"] = v / (roll(v, 20, 0) / 20); sg = np.sign(c - o) * v
        F["buyPressure"] = roll(sg, 19, 0) / roll(v, 19, 0); F["flow3"] = roll(sg, 3, 0) / roll(v, 3, 0); f9 = lag(roll(sg, 9, 0) / roll(v, 9, 0), 3); F["flow_shift"] = F["flow3"] - f9; vd = B["vd"]; pv = lag(vd, 3); F["vwapReclaim"] = 1. * ((vd > 0) & (pv <= 0)) - 1. * ((vd < 0) & (pv >= 0)); F["gap"] = B["gap"]
        m20, m50 = roll(c, 20, 0) / 20, roll(c, 50, 0) / 50; F["sma20_dist_pct"] = (c / m20 - 1) * 100; F["sma50_dist_pct"] = (c / m50 - 1) * 100; F["sma20_slope_pct"] = (m20 / lag(m20, 5) - 1) * 100; F["upper_wick"] = (h - np.maximum(o, c)) / np.where(h > l, h - l, np.nan); F["lower_wick"] = (np.minimum(o, c) - l) / np.where(h > l, h - l, np.nan)
        F["bear_div"] = 1. * ((h >= roll(h, 20, 1)) & (F["rsi"] < roll(F["rsi"], 20, 1) - 5)); F["bull_div"] = 1. * ((l <= roll(l, 20, 2)) & (F["rsi"] > roll(F["rsi"], 20, 2) + 5)); F["dist_pdh_atr"] = (B["pdh"] - c) / A; F["dist_pdl_atr"] = (c - B["pdl"]) / A; F["from_pc_atr"] = (c - B["pc"]) / A; F["fromOpen_atr"] = (c - B["open"]) / A; F["atr_d_pct"] = A / c * 100; F["bar_range_atr"] = (h - l) / A
        F["vwap_atr"] = (c - c / (1 + vd / 100)) / A
        # in-day part, 63 decision bars a day
        k = np.flatnonzero((B["sl"] >= 0) & (B["sl"] < 63) & ok & np.isfinite(F["rsi"])); gi, si = B["g"][k], B["sl"][k]; D = len(B["st"])
        def P(x): M = np.full((D, 63), np.nan); M[gi, si] = x[k]; return M
        hod = pd.Series(h).groupby(B["g"]).cummax().to_numpy(); lod = pd.Series(l).groupby(B["g"]).cummin().to_numpy(); C, H, Lw, a = P(c), P(h), P(l), P(A); X = {}; d1 = C - L2(C, 1); hd, ld = P(hod), P(lod)
        X["ret1"] = (C / L2(C, 1) - 1) * 100; X["ret3"] = (C / L2(C, 3) - 1) * 100; X["ret3_atr"] = (C - L2(C, 3)) / a; X["ret_since950_atr"] = (C - C[:, :1]) / a
        for n in (2, 7): s = R2(d1, n); up, dw = np.maximum(s, 0).sum(0), np.maximum(-s, 0).sum(0); X[f"rsi{n}"] = np.where(np.isnan(up), np.nan, np.where(dw == 0, np.where(up > 0, 100., 50.), 100 * up / np.where(up + dw > 0, up + dw, 1)))
        w = R2(C, 12); mu = w.mean(0); sd = np.sqrt(((w - mu) ** 2).mean(0)); sd = np.where(sd > 0, sd, np.nan); X["z12"] = (C - mu) / sd; X["bb_pctb12"] = .5 + X["z12"] / 4; X["day_pos"] = np.where(hd > ld, (C - ld) / (hd - ld), np.nan); E = P(F["emaDiff"]); X["emaDiff_chg3"] = E - L2(E, 3)
        M = P(macd); e = np.full(D, np.nan); hist = np.full_like(M, np.nan)
        for j in range(63): x = M[:, j]; f = np.isfinite(x); e = np.where(f, np.where(np.isfinite(e), .8 * e + .2 * x, x), e); hist[:, j] = np.where(f, x - e, np.nan)
        X["macd_hist"] = hist; u, w_ = H - L2(H, 1), L2(Lw, 1) - Lw; bad = np.isnan(u) | np.isnan(w_); pu = np.where(bad, np.nan, np.where((u > w_) & (u > 0), u, 0)); pd_ = np.where(bad, np.nan, np.where((w_ > u) & (w_ > 0), w_, 0)); pcl = L2(C, 1); tr = np.where(np.isnan(pcl), np.nan, np.maximum(H, pcl) - np.minimum(Lw, pcl)); T7 = R2(tr, 7).sum(0); pi, ni = R2(pu, 7).sum(0) / T7, R2(pd_, 7).sum(0) / T7; X["adx7"] = R2(100 * abs(pi - ni) / (pi + ni), 7).mean(0)
        t = np.arange(5, -1, -1) - 2.5; X["slope6_atr"] = np.tensordot(t, R2(C, 6), 1) / (t ** 2).sum() / a; pth = R2(abs(d1), 6).sum(0); X["eff6"] = np.where(pth > 0, abs(C - L2(C, 6)) / pth, np.nan); br = H - Lw; pr = L2(R2(br, 6).mean(0), 1); X["range_exp"] = np.where(pr > 0, br / pr, np.nan); pr_ = P(B["pdh"]) - P(B["pdl"]); X["day_vs_prev_range"] = np.where(pr_ > 0, (hd - ld) / pr_, np.nan); X["compress6_atr"] = (R2(H, 6).max(0) - R2(Lw, 6).min(0)) / a
        vr = P(F["volumeRatio"]); X["rvol_day"] = np.nancumsum(vr, 1) / np.maximum(np.isfinite(vr).cumsum(1), 1); S = np.sign(P(vd)); ch = np.isfinite(S) & np.isfinite(L2(S, 1)) & (S != L2(S, 1)); X["vwap_cross_n"] = np.where(np.isnan(S), np.nan, ch.cumsum(1)); z = ch.copy(); z[:, 0] = True; X["vwap_side_bars"] = S * (since(z) + 1)
        oh, ol = hd[:, :1], ld[:, :1]; X["or_high_dist_atr"] = (C - oh) / a; X["or_low_dist_atr"] = (C - ol) / a; X["orb_fail_up"] = np.where(np.isnan(C), np.nan, 1. * (np.maximum.accumulate(C > oh, 1) & (C < oh))); X["orb_fail_dn"] = np.where(np.isnan(C), np.nan, 1. * (np.maximum.accumulate(C < ol, 1) & (C > ol)))
        X["new_hod"] = np.where(np.isnan(C), np.nan, 1. * ((hd - C) / a <= 1e-9)); X["new_lod"] = np.where(np.isnan(C), np.nan, 1. * ((C - ld) / a <= 1e-9)); X["bars_since_hod"] = np.where(np.isnan(C), np.nan, since(X["new_hod"] == 1)); X["bars_since_lod"] = np.where(np.isnan(C), np.nan, since(X["new_lod"] == 1))
    return k, {**{n: x[k] for n, x in F.items()}, **{n: x[gi, si] for n, x in X.items()}}
@nb.njit(cache=True)
def trade(row, last, o, h, l, c, mi, tod, R, cent, tier, up, dn, tr):
    """short filled at the open of the bar right after the signal bar; returns gross R and full cost R"""
    G = np.full(len(row), np.nan); K = np.full(len(row), np.nan)
    for z in range(len(row)):
        i = row[z]; r = R[z]; e_ = last[z]
        if not r > 0 or i >= e_ or mi[i + 1] != mi[i] + 5: continue
        px = o[i + 1]; sp = px + dn * r; best = px; ex = -1.; stop = False; tgt = False
        for j in range(i + 1, e_ + 1):
            if h[j] >= sp: ex = max(sp, o[j]); stop = True; break
            if up > 0 and l[j] <= px - up * r: ex = px - up * r; tgt = True; break
            best = min(best, l[j])
            if tr > 0 and px - best >= tr * r: sp = min(sp, best + tr * r)
        if ex < 0: ex = c[e_]
        q = .01 * cent[z]; t = tod[i]; m = 1.4 if t < 1030 else 1.; k = (q + 1e-4 * px) * m
        if not tgt: k += q + 1e-4 * ex + (2 * q if stop else 0)
        G[z] = (px - ex) / r; K[z] = (tier[z] * k + 1.4e-4 * px + (3e-4 * px if stop else 0)) / r
    return G, K
def span(rg): return [int((np.datetime64(x) - EPOCH).astype(int)) for x in SPAN[rg]]
def ctx1(a):
    s, rg = a; f = TMP / f"bars_{rg}" / f"{fn(s)}.npy"
    if not f.exists(): return None
    b = np.load(f)
    if len(b) < 300: return None
    B = base(b); x, y = span(rg); r = srsi(b[:, 5], 14); k = np.flatnonzero((B["sl"] >= 0) & (B["sl"] < 63) & np.isfinite(B["atr"]) & np.isfinite(r) & (b[:, 0] >= x) & (b[:, 0] <= y)); key = b[k, 0].astype(int) * 63 + B["sl"][k]; return s, key, B["vd"][k] > 0, B["fo"][k] > 0, B["fo"][k].astype(np.float32) if s in ("SPY", "QQQ") else None
def ctx(rg):
    Z = np.zeros((3, ND * 63)); T = {}
    with Pool(2) as p:
        for r in p.imap_unordered(ctx1, [(s, rg) for s in NAMES], chunksize=16):
            if r is None: continue
            s, k, u, w, f = r; Z[0, k] += 1; Z[1, k] += u; Z[2, k] += w
            if f is not None: T[s] = np.full(ND * 63, np.nan, np.float32); T[s][k] = f
    with np.errstate(all="ignore"): np.save(TMP / f"ctx_{rg}.npy", np.stack([Z[1] / Z[0], Z[2] / Z[0], T["SPY"], T["QQQ"]]).astype(np.float32))
def f16(x): return np.asarray(x, np.float32).astype(np.float16)
def signals(cd, F, Cx, key, t, adv, w, floor):
    m = (t >= w[0]) & (t <= w[1]) & (adv >= floor)
    for n, op, v in cd:
        x = f16(Cx[CTX.index(n)][key] if n in CTX else F[n]); v = np.float16(v)
        with np.errstate(invalid="ignore"): m &= {"<=": x <= v, "<": x < v, ">=": x >= v, ">": x > v, "==": x == v}[op]
    return m
def chunk(a):
    no, rg, syms = a; Q = rules(); Cx = np.load(TMP / f"ctx_{rg}.npy"); er = pd.read_parquet(EARN, columns=["symbol", "date"]).dropna(); er["d"] = pd.to_datetime(er.date).values.astype("datetime64[D]"); fac = pd.read_parquet(RAW / f"factor_{rg}.parquet"); cl = pd.read_csv(OUT / "classes.csv", keep_default_na=False).set_index("symbol"); x0, x1 = span(rg); out = []; S = np.zeros((ND * 63, 4, 13))
    for s in syms:
        f = TMP / f"bars_{rg}" / f"{fn(s)}.npy"
        if not f.exists(): continue
        b = np.load(f)
        if len(b) < 300: continue
        B = base(b); k, F = feats(b, B); w = (b[k, 0] >= x0) & (b[k, 0] <= x1); k = k[w]; F = {n: x[w] for n, x in F.items()}
        if not len(k): continue
        day = b[k, 0].astype(int); e = er.d[er.symbol == s].to_numpy().astype("datetime64[D]"); bl = np.zeros(ND + 50, bool)
        for j in range(-4, 5):
            if len(e): z = (np.busday_offset(e, j, roll="forward") - EPOCH).astype(int); bl[z[(z >= 0) & (z < ND)]] = True
        lb = np.where(B["tod"] <= 1555, np.arange(len(b)), -1); last = np.maximum.reduceat(lb, B["st"])[B["g"]][k]; fs = fac[fac.symbol == s]; q = pd.Series(1., index=range(ND)); q.loc[(fs.date.to_numpy(str).astype("datetime64[D]") - EPOCH).astype(int)] = fs.f.to_numpy(); fc = q.to_numpy()[day]
        R = .25 * B["atr"][k]; cl_ = b[k, 5]; tier = np.where((abs(B["gap"][k]) >= 20) | (cl_ * fc < 5), 3., 1.); ok = ~bl[day] & (B["adv"][k] >= 20e6); t = B["tod"][k]; key = day * 63 + B["sl"][k]; adv = B["adv"][k]
        T = [trade(k, last, b[:, 2], b[:, 3], b[:, 4], b[:, 5], b[:, 1], B["tod"], R, 1 / fc, tier, float(u), float(d), float(r)) for u, d, r in zip(UP, DN, TR)]; c = cl.loc[s]; trad = str(c.etb) == "True" and c.kind == "STOCK"
        if trad:
            g = ok & np.isfinite(T[4][0]); fl = np.searchsorted(FL, adv[g], "right") - 1; V = np.column_stack([np.ones(g.sum())] + [x[0][g] for x in T] + [x[1][g] for x in T]); np.add.at(S, (key[g], fl), V)
        for id_, j in Q:
            m = np.flatnonzero(ok & signals(j["conds"], F, Cx, key, t, adv, WIN[j["window"]], j["min_adv"]))
            if len(m): m = m[np.unique(day[m], return_index=True)[1]]; G, K = T[EXITS.index(j["geom"])]; out.append(pd.DataFrame(dict(id=id_, sym=s, day=day[m], tod=t[m], g=G[m], c=K[m], etb=str(c.etb) == "True", kind=c.kind, trad=trad, fi=int(np.searchsorted(FL, j["min_adv"])), gi=EXITS.index(j["geom"]), key=key[m])))
    pd.concat(out).to_parquet(TMP / f"t_{rg}_{no}.parquet"); return S
def run(rg):
    if not (TMP / f"ctx_{rg}.npy").exists(): ctx(rg)
    J = [(i, rg, NAMES[i::40]) for i in range(40)]; S = 0; t0 = time.time()
    with Pool(2) as p:
        for x in p.imap_unordered(chunk, J): S = S + x
    d = pd.concat([pd.read_parquet(TMP / f"t_{rg}_{i}.parquet") for i in range(40)], ignore_index=True); A = S[:, ::-1].cumsum(1)[:, ::-1]; k, fi, gi = d.key.to_numpy(), d.fi.to_numpy(), d.gi.to_numpy(); n = A[k, fi, 0]
    with np.errstate(all="ignore"): d["mg"] = np.where(n >= 5, A[k, fi, 1 + gi] / n, np.nan); d["mc"] = np.where(n >= 5, A[k, fi, 7 + gi] / n, np.nan)
    d["date"] = (EPOCH + d.day.to_numpy()).astype(str); d["mn"] = n; d.drop(columns=["key"]).to_parquet(TMP / f"sk_{rg}.parquet"); print(rg, len(d), round(time.time() - t0), "s")
# ---------------------------------------------------------------- comparison and own statistics
def usable(x): h = {"2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24", "2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"}; return ~(x.isin(h) | ((x >= "2025-03-03") & (x <= "2025-03-21")))
def st1(x, col="r"):
    """n, days, mean, day-clustered t, equal-day mean, without best day, best-day share, one group"""
    g = x.groupby("date")[col].agg(["sum", "size"]); n = g["size"].sum(); m = g["sum"].sum() / n; D = len(g); b = g["sum"].idxmax(); r = g.drop(b); u = g["sum"] - m * g["size"]
    return dict(n=int(n), days=D, avg=m, t=m / (np.sqrt((u ** 2).sum() * D / (D - 1)) / n) if D > 1 else np.nan, eq_day=(g["sum"] / g["size"]).mean(), wo_best=r["sum"].sum() / r["size"].sum() if D > 1 else np.nan, share=g["sum"].max() / g["sum"].sum() if g["sum"].sum() > 0 else np.nan, best=b)
def mine(rg): d = pd.read_parquet(TMP / f"sk_{rg}.parquet"); d["r"] = d.g - d.c; return d
def redraw(X, Y=None, B=3000):
    """95% range of the mean over rules of (rule average in X) - (rule average in Y); days redrawn together"""
    ds = sorted(set(X.date) | (set(Y.date) if Y is not None else set())); rng = np.random.default_rng(99); I = rng.integers(0, len(ds), (B, len(ds))); W = np.stack([np.bincount(i, minlength=len(ds)) for i in I]).astype(float)
    def f(Z, c): p = Z.assign(o=1.).pivot_table(index="date", columns="id", values=[c, "o"], aggfunc="sum").reindex(ds).fillna(0); return (W @ p[c].to_numpy()) / (W @ p["o"].to_numpy())
    with np.errstate(all="ignore"): return lambda c: np.nanpercentile(np.nanmean(f(X, c) - (f(Y, c) if Y is not None else 0), 1), [2.5, 97.5])
def compare():
    pd.set_option("display.width", 220); rep = {}; keep = {}
    for rg in ("new", "old"):
        d = mine(rg); q = pd.read_parquet(RAW / f"trades_{rg}.parquet"); q = q[["id", "sym", "date", "tod", "nx_g", "nx_c", "m_g", "m_c", "m_n", "etb", "kind"]]; j = d.merge(q, on=["id", "sym", "date"], how="outer", suffixes=("", "_a"), indicator=True); b = j[j._merge == "both"]; s = b[b.tod == b.tod_a]
        rows = [];
        for i, g in j.groupby("id"): z = g[(g._merge == "both") & (g.tod == g.tod_a)]; rows.append(dict(period=rg, id=i, mine=int((g._merge != "right_only").sum()), theirs=int((g._merge != "left_only").sum()), same=len(z), max_gross=(z.g - z.nx_g).abs().max(), max_cost=(z.c - z.nx_c).abs().max(), max_ctrl=((z.mg - z.mc) - (z.m_g - z.m_c)).abs().max()))
        R = pd.DataFrame(rows); keep[rg] = R; rep[rg] = dict(mine=len(d), theirs=len(q), dup_mine=int(d.duplicated(["id", "sym", "date"]).sum()), same_bar=len(s), other_bar=int((b.tod != b.tod_a).sum()), only_mine=int((j._merge == "left_only").sum()), only_theirs=int((j._merge == "right_only").sum()), gross_diff_gt_1e6=int(((s.g - s.nx_g).abs() > 1e-6).sum()), cost_diff_gt_1e6=int(((s.c - s.nx_c).abs() > 1e-6).sum()), nan_mismatch=int((s.g.isna() != s.nx_g.isna()).sum()), ctrl_diff_gt_1e4=int((((s.mg - s.mc) - (s.m_g - s.m_c)).abs() > 1e-4).sum()), etb_kind_mismatch=int(((s.etb != s.etb_a) | (s.kind != s.kind_a)).sum()))
    pd.concat(keep.values()).round(7).to_csv(OUT / "sk_rebuild_match.csv", index=False)
    # survivor filter
    n = mine("new"); n = n[usable(n.date) & n.trad & n.r.notna()]; T = pd.DataFrame({i: {**st1(g), "fit": g.r[g.date < "2026"].mean(), "valid": g.r[g.date >= "2026"].mean(), "excess": (g.r - g.mg + g.mc).mean()} for i, g in n.groupby("id")}).T
    T["ok"] = (T.n >= 60) & (T.days >= 20) & (T.fit > 0) & (T.valid > 0) & (T.eq_day > 0) & (T.wo_best > 0) & (T.share < .5); T.to_csv(OUT / "sk_rebuild_new_rules.csv", index_label="id"); rep["survivors"] = list(T.index[T.ok.astype(bool)])
    p2 = pd.read_csv(OUT / "p2_rules.csv").set_index("id"); rep["p2_max_abs_diff"] = {a: float((T[a].astype(float) - p2[b]).abs().max()) for a, b in dict(n="n", days="days", avg="avg", t="t", eq_day="eq_day", wo_best="wo_best", share="best_share", fit="fit", valid="valid", excess="excess").items()}
    # OLD
    o = mine("old"); o = o[usable(o.date) & o.r.notna()]; o["ex"] = o.r - o.mg + o.mc; A = o[o.trad]; U = pd.DataFrame({i: {**st1(g), "gross": g.g.mean(), "cost": g.c.mean(), "excess": g.ex.mean(), "ex_t": st1(g[g.ex.notna()], "ex")["t"], "y2122": g.r[g.date < "2023"].mean(), "y2324": g.r[g.date >= "2023"].mean()} for i, g in A.groupby("id")}).T; U.to_csv(OUT / "sk_rebuild_old_rules.csv", index_label="id"); print(U.loc[["POOL1222-158", "POOL1222-067", "POOL1222-148", "POOL1222-198"]].to_string())
    f = redraw(A); rep["old_all111"] = {c: [float(A.groupby("id")[k].mean().mean()), *map(float, f(k))] for c, k in (("gross", "g"), ("cost", "c"), ("net", "r"))}; rep["old_all111"]["excess"] = float(A.groupby("id").ex.mean().mean()); rep["old_n_days"] = [len(A), A.date.nunique()]
    me = pd.read_csv(REPO / "research/gen_pool_1222/pool.csv").set_index("pool_id").mechanism_class; rng = np.random.default_rng(5); C = []
    for c, ids in me[me.index.isin(U.index)].groupby(me).groups.items():
        x = A[A.id.isin(ids)]; z = (x.r / x.groupby("id").r.transform("size")).groupby(x.date).sum() / len(ids); s_ = z.to_numpy(); fl = (rng.choice([-1, 1], (10000, len(s_))) @ s_ >= s_.sum()).mean(); r = redraw(x)("r"); C.append(dict(cls=c, rules=len(ids), n=len(x), avg=s_.sum(), lo=r[0], hi=r[1], wo_best=s_.sum() - s_.max(), gross=x.groupby("id").g.mean().mean(), excess=x.groupby("id").ex.mean().mean(), rules_pos=int((U.avg[ids] > 0).sum()), p=fl))
    C = pd.DataFrame(C); C.round(5).to_csv(OUT / "sk_rebuild_old_classes.csv", index=False); print(C.round(4).to_string())
    for i in ("POOL1222-158", "POOL1222-067"): z = A[A.id == i].groupby("date").r.sum().to_numpy(); rep["flip_p " + i] = float((rng.choice([-1, 1], (20000, len(z))) @ z >= z.sum()).mean())
    for rg, x in (("old", o), ("new", None)):                                       # D1
        if x is None: x = mine("new"); x = x[usable(x.date) & x.r.notna()]
        F = x[(x.kind != "STOCK") & (x.kind != "INVERSE") & x.etb]; X = x[x.trad]; e = lambda y: (lambda g: set(g.index[(g.r.size() >= 20).to_numpy() & (g.date.nunique() >= 10).to_numpy()]) if 0 else set(k for k, w in g if len(w) >= 20 and w.date.nunique() >= 10))(y.groupby("id")); ids = e(X) & e(F); X, F = X[X.id.isin(ids)], F[F.id.isin(ids)]; h = redraw(X, F); rep["D1_" + rg] = dict(rules=len(ids), n=[len(X), len(F)], **{c: [float((X.groupby("id")[k].mean() - F.groupby("id")[k].mean()).mean()), *map(float, h(k))] for c, k in (("gross", "g"), ("net", "r"))}, legs=[float(X.groupby("id").r.mean().mean()), float(F.groupby("id").r.mean().mean())])
    (OUT / "sk_rebuild_summary.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep, indent=1))
def slow(b, i, R, cent, tier, tod, up, dn, tr, thr=0.):
    """plain-Python path of one short, written a second time; thr = how far a bar must trade through the target (0 = touch)"""
    day = [r for r in b[i + 1:i + 80] if r[0] == b[i, 0] and r[1] <= 950]; px = day[0][2]; sp = px + dn * R; low = px; why, ex = "flat", day[-1][5]
    for r in day:
        if r[3] >= sp: why, ex = "stop", max(sp, r[2]); break
        if up and r[4] <= px - up * R - max(thr, 0) * max(.02 * cent, .0003 * px): why, ex = "target", px - up * R; break
        low = min(low, r[4])
        if tr and low <= px - tr * R: sp = min(sp, low + tr * R)
    k = (.01 * cent + .0001 * px) * (1.4 if tod < 1030 else 1); k += {"target": 0, "flat": .01 * cent + .0001 * ex, "stop": .03 * cent + .0001 * ex}[why]; return px, ex, why, (px - ex) / R, (tier * k + (.00014 + (.0003 if why == "stop" else 0)) * px) / R
def hand():
    """15 random trades per rule and period (6 rules): features recomputed on bars cut off at the signal bar, earlier bars of the window checked, path walked in plain Python; then all survivor trades with a trade-through target"""
    Q = dict(rules()); ids = [f"POOL1222-{x}" for x in ("158", "067", "148", "198", "006", "074")]; H = []; V = []
    for rg in ("new", "old"):
        q = pd.read_parquet(RAW / f"trades_{rg}.parquet"); q = q[q.id.isin(ids) & q.nx_g.notna() & (q.kind == "STOCK") & q.etb & usable(q.date)]; pick = q.groupby("id").sample(15, random_state=12); Cx = np.load(TMP / f"ctx_{rg}.npy"); fac = pd.read_parquet(RAW / f"factor_{rg}.parquet").set_index(["symbol", "date"]).f
        for kind, X in (("hand", pick), ("thr", q[q.id.isin(ids[:2])])):
            for s, g in X.groupby("sym"):
                b = np.load(TMP / f"bars_{rg}" / f"{fn(s)}.npy"); B = base(b)
                for r in g.itertuples():
                    dn = int((np.datetime64(r.date) - EPOCH).astype(int)); i = int(np.flatnonzero((b[:, 0] == dn) & (B["tod"] == r.tod))[0]); j = Q[r.id]; ge = EXITS.index(j["geom"]); fc = float(fac.get((s, r.date), 1.)); R = .25 * B["atr"][i]; tier = 3. if abs(B["gap"][i]) >= 20 or b[i, 5] * fc < 5 else 1.
                    if kind == "thr":
                        z = [slow(b, i, R, 1 / fc, tier, r.tod, UP[ge], DN[ge], TR[ge], t) for t in (0, 1)]; V.append(dict(period=rg, id=r.id, date=r.date, touch=z[0][3] - z[0][4], through=z[1][3] - z[1][4], theirs=r.nx_g - r.nx_c)); continue
                    cut = b[:i + 1]; Bc = base(cut); k, F = feats(cut, Bc); w = b[k, 0] == dn; F = {n: x[w] for n, x in F.items()}; k = k[w]; m = signals(j["conds"], F, Cx, dn * 63 + Bc["sl"][k], Bc["tod"][k], Bc["adv"][k], WIN[j["window"]], j["min_adv"]); px, ex, why, G, K = slow(b, i, R, 1 / fc, tier, r.tod, UP[ge], DN[ge], TR[ge])
                    H.append(dict(period=rg, id=r.id, sym=s, date=r.date, tod=r.tod, R=R, factor=fc, entry=px, exit=ex, why=why, gross=G, cost=K, their_gross=r.nx_g, their_cost=r.nx_c, fires_on_cut_bars=bool(m[-1]), fired_earlier=bool(m[:-1].any())))
    H = pd.DataFrame(H); H["match"] = ((H.gross - H.their_gross).abs() < 1e-6) & ((H.cost - H.their_cost).abs() < 1e-6) & H.fires_on_cut_bars & ~H.fired_earlier; H.round(5).to_csv(OUT / "sk_rebuild_hand.csv", index=False); print(H.groupby(["period", "id"]).match.agg(["size", "sum"]).to_string()); print(H.why.value_counts().to_dict(), "factor not 1:", int((H.factor != 1).sum())); print(H[~H.match].to_string())
    V = pd.DataFrame(V); print("max diff touch vs theirs", (V.touch - V.theirs).abs().max()); W = pd.DataFrame([dict(period=a, id=i, fill=c, **st1(g, c)) for (a, i), g in V.groupby(["period", "id"]) for c in ("touch", "through")]); W.round(4).to_csv(OUT / "sk_rebuild_through.csv", index=False); print(W.round(3).to_string())
if __name__ == "__main__":
    a = sys.argv
    if a[1] == "bars":
        (TMP / f"bars_{a[2]}").mkdir(parents=True, exist_ok=True)
        with Pool(2) as p: print(sum(p.imap_unordered(mkbars, [(s, a[2]) for s in NAMES], chunksize=16)))
    elif a[1] == "run": run(a[2])
    elif a[1] == "compare": compare()
    elif a[1] == "hand": hand()
