"""B16 panel (definitions = PREREG.md). 5-minute bars numbered by START: b = (minutes - 570) / 5, 09:30 = 0, 09:50 = 4, 15:55 = 77.
A decision at bar k uses bars <= k (its close); entry = open of bar k+1; exit = open of bar k+1+h, h = 3, 6, 12, 24. k = 4 (closes 09:55) .. 51 (closes 13:50).
python panel.py cube old|new ; python panel.py events old|new [cut]   env B16_DATA. Outcomes go to a separate file. Educational only - not financial advice."""
import os, pickle, sys, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve(); ROOT = HERE.parents[4]; D = Path(os.environ["B16_DATA"]); NB = 78; K0, K1 = 4, 51; HZ = (3, 6, 12, 24)
HALF = {"2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
BAD = {"2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"}; W, MINW = 60, 50

def symbols():
    k = pd.read_csv(ROOT / "research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv", keep_default_na=False); k = k[k.kind == "STOCK"]
    return ["SPY"] + [s for s in k.symbol if s != "SPY"], dict(zip(k.symbol, k.etb.astype(str) == "True"))
def one(a):
    s, rg, days = a; f = D / f"5Min_{rg}" / f"{s.replace('/', '_')}.parquet"
    if not f.exists(): return None
    d = pd.read_parquet(f).drop_duplicates("ts"); t = d.ts.dt.tz_convert("America/New_York"); u, q = np.unique(t.dt.tz_localize(None).to_numpy().astype("datetime64[D]"), return_inverse=True); ds = u.astype(str)[q]; b = ((t.dt.hour * 60 + t.dt.minute - 570) // 5).to_numpy()
    assert not ((ds >= "2024-11-01") & (ds <= "2025-02-28")).any(), "locked block"
    i = pd.Index(days).get_indexer(ds); k = (i >= 0) & (b >= 0) & (b < NB); o = np.full((5, len(days), NB), np.nan, np.float32); o[4] = 0
    for j, n in enumerate(("open", "high", "low", "close", "volume")): o[j, i[k], b[k]] = d[n].to_numpy()[k]
    return o
def cube(rg):
    S, etb = symbols(); spy = pd.read_parquet(D / f"5Min_{rg}/SPY.parquet"); days = [x for x in sorted(spy.ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d").unique()) if x <= "2026-12-23"]
    A = np.lib.format.open_memmap(D / f"cube_{rg}.npy", "w+", np.float32, (len(S), 5, len(days), NB))
    with Pool(4) as p:
        for i, r in enumerate(p.imap(one, [(s, rg, days) for s in S], chunksize=8)):
            if r is None: A[i, :4] = np.nan; A[i, 4] = 0
            else: A[i] = r
    f = pd.read_parquet(D / "factor.parquet"); f = f[f.date.isin(days) & f.symbol.isin(S)].pivot(index="symbol", columns="date", values="f").reindex(index=S, columns=days).to_numpy(np.float64)
    pickle.dump(dict(sym=S, etb=np.array([etb.get(s, False) or s == "SPY" for s in S]), days=days, f=f), open(D / f"meta_{rg}.pkl", "wb")); print(rg, A.shape, days[0], days[-1])

def ffill(x): i = np.where(np.isfinite(x), np.arange(x.shape[-1]), 0); np.maximum.accumulate(i, axis=-1, out=i); return np.take_along_axis(x, i, -1)
def roll(x, w, mn):
    """mean over the w rows BEFORE each row (axis 0); nan where fewer than mn valid"""
    k = np.isfinite(x); z = np.zeros_like(x[:1], np.float64); c = np.concatenate([z, np.cumsum(np.where(k, x, 0), 0, dtype=np.float64)]); n = np.concatenate([z, np.cumsum(k, 0)])
    hi = np.arange(len(x)); lo = np.maximum(hi - w, 0); m = n[hi] - n[lo]; return np.where(m >= mn, (c[hi] - c[lo]) / np.maximum(m, 1), np.nan)
def daily(X, days, fac):
    """prior-day facts per usable day, computed on the full calendar (half days cut at 13:00)"""
    o, h, l, c, v = (np.array(x, np.float64) for x in X); hd = np.array([x in HALF for x in days])
    for x in (o, h, l, c): x[hd, 42:] = np.nan
    dc = pd.Series(ffill(c)[:, -1]).ffill().to_numpy(); dh, dl = np.nanmax(h, 1), np.nanmin(l, 1); lag = lambda x: np.r_[np.nan, x[:-1]]; pc = lag(dc)
    jump = np.abs(o[:, 0] / pc - 1); tr = np.fmax(dh, pc) - np.fmin(dl, pc); tr[jump > .4] = np.nan; dv = np.nansum(c * v, 1); dv[dv <= 0] = np.nan
    U = np.array([x not in HALF | BAD for x in days]); atr, adv = roll(tr[:, None], 20, 20)[:, 0], roll(dv[:, None], 20, 20)[:, 0]
    return dict(o=o[U], h=h[U], l=l[U], c=c[U], v=v[U], pc=pc[U], ph=lag(dh)[U], pl=lag(dl)[U], pssr=(lag(dl) <= .9 * lag(pc))[U], jump=jump[U], atr=atr[U], adv=adv[U], rawp=(pc * lag(fac))[U], pf=lag(fac)[U])
def rsi(c):
    """Wilder 14 on closes joined across days"""
    x = pd.Series(c.ravel()).ffill(); d = x.diff(); g, s = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(), (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean(); return (100 - 100 / (1 + g / s)).to_numpy().reshape(c.shape)

def detect(q, m):
    """q = daily() of the stock, m = of SPY. Returns fires[event 1..16, dir 0 up / 1 down, day, bar] (bool, ALL true bars, first-of-day taken later), elig[day], beta[day], tradable bar mask"""
    T = len(q["pc"]); raw = q["c"]; o9, o950 = q["o"][:, 0], q["o"][:, 4]; ok = (q["rawp"] >= 5) & (q["adv"] >= 50e6) & (q["atr"] / q["pc"] >= .015) & (q["atr"] / q["pc"] <= .12) & np.isfinite(o9) & np.isfinite(o950) & (q["jump"] <= .4)
    good = np.isfinite(o9) & (q["jump"] <= .4); C = ffill(raw); C[~good] = np.nan; atr = q["atr"][:, None]; pc = q["pc"][:, None]
    prev = lambda x, n=1: np.concatenate([np.full((T, n), np.nan), x[:, :-n]], 1)
    r5 = C / np.concatenate([o9[:, None], C[:, :-1]], 1) - 1; mC = ffill(m["c"]); m5 = mC / np.concatenate([m["o"][:, :1], mC[:, :-1]], 1) - 1
    g = np.isfinite(r5).all(1); xy = roll(np.where(g, (r5 * m5).sum(1), np.nan)[:, None], W, MINW)[:, 0]; xx = roll(np.where(g, (m5 ** 2).sum(1), np.nan)[:, None], W, MINW)[:, 0]; beta = np.clip(xy / xx, .2, 2.5)
    s5 = np.sqrt(roll(r5 ** 2, W, MINW)); v = np.where(good[:, None], q["v"], np.nan); rv = v / roll(v, 20, 18)
    # own move since 09:50, today's beta, usual size of the same window on the prior 60 sessions with today's beta
    ra, ma = C / o950[:, None] - 1, mC / m["o"][:, 4:5] - 1; ra[:, :4] = np.nan; mm = np.where(np.isfinite(ra), ma, np.nan); a, b_, c_ = roll(ra * ra, W, MINW), roll(ra * mm, W, MINW), roll(mm * mm, W, MINW); B = beta[:, None]; z = (ra - B * ma) / np.sqrt(a - 2 * B * b_ + B * B * c_)
    tp = (q["h"] + q["l"] + q["c"]) / 3; vw = np.nancumsum(tp * q["v"], 1) / np.maximum(np.cumsum(q["v"], 1), 1); R = rsi(np.where(good[:, None], raw, np.nan)); pR = np.r_[np.nan, R.ravel()[:-1]].reshape(R.shape)
    F = np.zeros((17, 2, T, NB), bool); idx = np.arange(NB)
    for d, s in ((0, 1.), (1, -1.)):                                       # DOWN = the same rules on mirrored prices
        c, h, l, o = (C, q["h"], q["l"], q["o"]) if s > 0 else (-C, -q["l"], -q["h"], -q["o"]); P, PH, VW = s * pc, (q["ph"] if s > 0 else -q["pl"])[:, None], s * vw; op = s * o9[:, None]
        hh = np.fmax.accumulate(h, 1); ll = np.fmin.accumulate(l, 1); h0 = prev(hh); newh = h >= hh                                     # bars that set / equal the day's high
        last = np.maximum.accumulate(np.where(np.isfinite(h) & (h > np.where(np.isfinite(h0), h0, -np.inf)), idx, 0), 1); lastp = np.c_[np.zeros((T, 1), int), last[:, :-1]]
        F[1, d] = c > np.nanmax(h[:, :4], 1)[:, None]
        F[2, d] = (c > h0) & (idx - lastp >= 12)
        F[3, d] = (c > PH) & (op < PH)
        rh = pd.DataFrame(h.T).rolling(12, min_periods=10).max().to_numpy().T; rl = pd.DataFrame(l.T).rolling(12, min_periods=10).min().to_numpy().T; F[4, d] = (c > prev(rh)) & (prev(rh) - prev(rl) <= .15 * atr) & (idx >= 12)
        F[5, d] = c >= P + atr
        F[6, d] = s * (C / pc - 1) >= .10
        F[7, d, :, 4] = s * (o9 / pc[:, 0] - 1) >= .03
        F[8, d] = (s * (o9[:, None] / pc - 1) <= -.02) & (c > P)
        below = (c < VW).astype(int); cb = np.cumsum(below, 1); run = cb - np.c_[np.zeros((T, 12), int), cb[:, :-12]]; F[9, d] = (c > VW) & (prev(run.astype(float)) == 12)
        F[10, d] = c >= VW + .75 * atr
        F[11, d] = (s * r5 >= 3 * s5) & (rv >= 3)
        F[12, d] = (rv >= 5) & (np.abs(r5) <= s5) & (c > op)
        F[13, d] = ((R > 30) & (pR <= 30)) if s > 0 else ((R < 70) & (pR >= 70))
        up = (s * r5 > 0).astype(int); cu = np.cumsum(up, 1); F[14, d] = cu - np.c_[np.zeros((T, 6), int), cu[:, :-6]] == 6
        F[15, d] = s * z >= 2
        leg = hh - op; low = np.full_like(c, np.nan)                                                                                 # lowest low since the day's high was set
        for b in range(1, NB): low[:, b] = np.where(last[:, b] == b, np.nan, np.fmin(low[:, b - 1], l[:, b]))
        ret = (hh - low) / leg; F[16, d] = (leg >= .5 * atr) & (ret >= .4) & (ret <= .6) & (c > prev(h))
    live = np.isfinite(raw); live = live | prev(live.astype(float)).astype(float).__eq__(1) | prev(live.astype(float), 2).__eq__(1)
    F &= live & (ok & np.isfinite(beta))[:, None]; return F, ok & np.isfinite(beta), beta, live
def outcome(q, m, beta):
    """hedged forward return in bp from the open of bar k+1, per horizon; and with entry one bar later (same exit distance)"""
    T = len(beta); O, M = q["o"], m["o"]; H = np.full((2, 4, T, NB), np.nan, np.float32); raw = np.full((4, T, NB), np.nan, np.float32)
    O = np.where(np.isfinite(O), O, np.c_[np.full((T, 1), np.nan), ffill(q["c"])[:, :-1]]); M = np.where(np.isfinite(M), M, np.c_[np.full((T, 1), np.nan), ffill(m["c"])[:, :-1]])   # no print = last known price
    for j, e in enumerate((1, 2)):
        for n, hz in enumerate(HZ):
            k = np.arange(NB - e - hz); a = O[:, k + e + hz] / O[:, k + e] - 1; H[j, n, :, k] = ((a - beta[:, None] * (M[:, k + e + hz] / M[:, k + e] - 1)) * 1e4).T
            if j == 0: raw[n, :, k] = (a * 1e4).T
    return H, raw
def load(rg):
    global A, ME, SP; A = np.load(D / f"cube_{rg}.npy", mmap_mode="r"); ME = pickle.load(open(D / f"meta_{rg}.pkl", "rb")); SP = daily(A[0], ME["days"], ME["f"][0])
def work(i):
    q = daily(A[i], ME["days"], ME["f"][i]); F, ok, beta, live = detect(q, SP); H, raw = outcome(q, SP, beta); first = F & (np.cumsum(F, 3) == 1); first[..., :K0] = False; first[..., K1 + 1:] = False; ok = ok & ME['etb'][i]; first &= ok[:, None]; g = np.random.default_rng(1000 + i)
    for d in (0, 1):                                                         # E00 placebo: each eligible stock-day gets one random bar with probability 1/4
        t = np.flatnonzero(ok & (g.random(len(ok)) < .25)); first[0, d, t, g.integers(K0, K1 + 1, len(t))] = True
    first[0] &= live; e, d, t, k = np.nonzero(first); ev = pd.DataFrame(dict(ev=e.astype("i1"), dir=np.where(d == 0, 1, -1).astype("i1"), i=np.int16(i), t=t.astype("i2"), k=k.astype("i1")))
    pct = q["atr"] / q["pc"]; C = ffill(q["c"]); ssr = (np.fmin.accumulate(q["l"], 1) <= .9 * q["pc"][:, None]) | q["pssr"][:, None]; cv = np.cumsum(q["v"], 1); plunge = (C - q["o"][:, 4:5] <= -q["atr"][:, None]) & (cv / roll(cv, 20, 18) < 1.5); ghost = ~np.isfinite(np.c_[q["o"][:, 1:], np.full((len(ok), 1), np.nan)])
    pre = dict(ssr=ssr[t, k], plunge=plunge[t, k], ghost=ghost[t, k], beta=beta[t], atrp=pct[t], pf=q["pf"][t], entry_ref=C[t, k], gap=(q["o"][:, 0] / q["pc"] - 1)[t]); ev = ev.assign(**{a: b.astype("f4") for a, b in pre.items()})
    out = pd.DataFrame({**{f"h{x * 5}": H[0, n, t, k] for n, x in enumerate(HZ)}, **{f"d{x * 5}": H[1, n, t, k] for n, x in enumerate(HZ)}, **{f"r{x * 5}": raw[n, t, k] for n, x in enumerate(HZ)}})
    base = np.where((ok[:, None] & live)[None], H[0], np.nan)[:, :, K0:K1 + 1]; return i, ev, out, ok, pct, base
def events(rg):
    load(rg); n = len(ME["sym"]); days = np.array([x for x in ME["days"] if x not in HALF | BAD]); T = len(days); P = np.full((n, T), np.nan, np.float32); OK = np.zeros((n, T), bool)
    BM = np.lib.format.open_memmap(D / f"base_{rg}.npy", "w+", np.float16, (n, 4, T, K1 - K0 + 1)); E, X = [], []; BM[0] = np.nan
    with Pool(4, initializer=load, initargs=(rg,)) as p:
        for i, e, x, ok, pct, b in p.imap_unordered(work, range(1, n), chunksize=8): E.append(e); X.append(x); OK[i] = ok; P[i] = np.where(ok, pct, np.nan); BM[i] = b
    e, x = pd.concat(E, ignore_index=True), pd.concat(X, ignore_index=True); ter = np.full((n, T), -1, np.int8)
    for t in range(T):
        if OK[:, t].sum() >= 30: ter[OK[:, t], t] = np.searchsorted(np.nanquantile(P[:, t], [1 / 3, 2 / 3]), P[OK[:, t], t])
    e["ter"] = ter[e.i, e.t]; e["date"] = days[e.t]; e.to_parquet(D / f"ev_{rg}.parquet"); mean = np.full((3, 4, T, K1 - K0 + 1), np.nan, np.float32)
    for g in range(3):
        s = np.zeros((4, T, K1 - K0 + 1)); c = np.zeros_like(s)
        for i in range(1, n):
            d = np.flatnonzero(ter[i] == g)
            if len(d): b = np.array(BM[i][:, d], np.float64); f = np.isfinite(b); s[:, d] += np.where(f, b, 0); c[:, d] += f
        mean[g] = s / np.where(c >= 10, c, np.nan)
    for n_, h in enumerate(HZ): x[f"b{h * 5}"] = mean[e.ter, n_, e.t, e.k - K0]
    x.to_parquet(D / f"OUT_{rg}.parquet"); os.remove(D / f"base_{rg}.npy"); print(rg, len(e), "events", T, "days", OK.sum(0)[W:].mean(), "eligible a day")
if __name__ == "__main__": {"cube": cube, "events": events}[sys.argv[1]](sys.argv[2])
