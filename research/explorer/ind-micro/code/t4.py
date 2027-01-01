"""I12 T4 part A (I1's t4.py with the 16 bar micro-structure readings): per-month skill, direction flips and horizon decay (2-year backtest bars).
usage: t4.py PACK_DIR SCRATCH_DIR RESULTS_DIR [workers=1] [parity]     Educational only - not financial advice.
Labels: h1/h2/h3 = close h bars later > this close (own fit, own training base rate); m2/m3 = bar 2 / bar 3 ALONE,
close(b+2) > close(b+1), close(b+3) > close(b+2), read at bar b. h1 is the T1 fit again (ielib.Bin1, 20 bins, k 2000, the 6 categories as
categories, all training rows), not a new configuration: 16 readings x (h2, h3, m2, m3) = 64 planned.
All 16 test months are full and all count (2025-09..2026-12). Code = I11's t4.py (ind-market) with only the reading list changed (meta ms16 / ms16_cat):
sums are kept per date x bar so the bar-clustered standard error is printed next to the day-clustered one; top / bottom fifth counts are kept per
day for the direction checks (t4_flip.py). `parity` [added, 1 fit]: ret1 alone through the same code, next to I1's +0.0624% (pipeline check).
Writes SCRATCH/t4_cells.parquet, RESULTS/t4_months.csv, t4_horizon.csv (+ t4_parity.csv)."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import ielib as L
P, S, R = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); S.mkdir(exist_ok=True, parents=True); R.mkdir(exist_ok=True, parents=True)
LAB = ["h1", "h2", "h3", "m2", "m3"]

def labels(pk):
    g0 = pk.m["g0"]; c = np.load(pk.d / "raw_c.npy", mmap_mode="r"); at = lambda h: np.asarray(c[:, g0 + h:g0 + h + 121]).ravel(); Y = {f"h{h}": pk.up[h] for h in (1, 2, 3)}
    for h in (2, 3):
        ok = np.isfinite(pk.ret[h]) & np.isfinite(pk.ret[h - 1]); Y[f"m{h}"] = np.where(ok, (at(h) > at(h - 1)).astype(np.float32), np.nan).astype(np.float32)
    return Y

def slope(p, y):
    """logistic of y on logit(p): 1 = calibrated, <= 0 = the month ran against what training said"""
    x = L.logit(p); m = x.mean(); x = x - m
    if x.std() < 1e-9 or y.std() == 0: return np.nan
    a, b = L.logit(y.mean()), 1.
    for _ in range(8):
        q = L.sig(a + b * x); h = q * (1 - q); H = np.array([[h.sum(), (h * x).sum()], [(h * x).sum(), (h * x * x).sum()]]); g = np.array([(q - y).sum(), ((q - y) * x).sum()]); d = np.linalg.solve(H, g); a -= d[0]; b -= d[1]
        if abs(d).max() < 1e-7: break
    return b

def fifths(x, tr):
    """top / bottom fifth masks, fifths cut on TRAINING rows (a category with one value in both tails: above / below it)"""
    lo, hi = np.nanquantile(tr[:: max(1, len(tr) // 1000000)], [.2, .8]); a, b = x >= hi, x <= lo
    if lo == hi: a, b = x > hi, x < lo
    return a, b

def spread(a, b, y, r, d):
    """up-rate (pts) and return (bp) of the top minus bottom fifth; day-clustered t of the daily differences"""
    if a.sum() < 100 or b.sum() < 100: return [np.nan] * 3 + [int(a.sum()), int(b.sum())]
    n = d.max() + 1; A, B = np.bincount(d[a], minlength=n), np.bincount(d[b], minlength=n); mu = (y[a].mean() - y[b].mean()) * 100; bp = r[a].mean() - r[b].mean()
    e = np.bincount(d[a], y[a] - y[a].mean(), n) / A.sum() - np.bincount(d[b], y[b] - y[b].mean(), n) / B.sum(); G = len(np.unique(d)); se = np.sqrt((e ** 2).sum() * G / max(G - 1, 1)) * 100
    return [mu, mu / se if se > 0 else np.nan, bp, int(a.sum()), int(b.sum())]

def one(v):
    t0 = time.time(); F = np.load(pk.d / f"{v}.npy", mmap_mode="r").reshape(-1); D, M = [], []; ns = len(pk.sym)
    for m, tr, te in pk.folds():
        xtr, xte = np.asarray(F[tr], np.float32), np.asarray(F[te], np.float32); cte = te // ns; com = np.isfinite(Y["h3"][te]) & np.isfinite(Y["h2"][te])   # cell = date x bar
        for l in LAB:
            a, b = np.isfinite(Y[l][tr]), np.isfinite(Y[l][te]); ytr, y, x, c = Y[l][tr][a].astype(np.float64), Y[l][te][b].astype(np.float64), xte[b], cte[b]
            B = L.Bin1(cat=v in CAT).fit(xtr[a], ytr); p = B.prob(x); br, ll = L.bl(p, y); br0, ll0 = L.bl(np.full(len(y), B.base), y); k = com[b]; c0 = c.min(); cc = c - c0; n = cc.max() + 1
            A_, B_ = fifths(x, xtr[a])
            q = {s: np.bincount(cc, z, n) for s, z in dict(br=br, br0=br0, ll=ll, ll0=ll0, n=np.ones(len(y)), cbr=br * k, cbr0=br0 * k, cn=k * 1., nA=A_ * 1., sA=A_ * y, nB=B_ * 1., sB=B_ * y).items()}
            t = pd.DataFrame(q); t.insert(0, "cell", np.arange(n) + c0); t = t[t.n > 0]; t.insert(1, "day", t.cell // 121); t.insert(0, "month", m); t.insert(0, "label", l); t.insert(0, "reading", v); D.append(t)
            rr = pk.ret[int(l[1])][te][b] - (pk.ret[int(l[1]) - 1][te][b] if l[0] == "m" else 0); d = c // 121; dd = d - d.min()
            M.append([v, l, m, len(np.unique(d)), len(y), B.base, y.mean(), 100 * (1 - br.sum() / br0.sum()), 100 * (1 - ll.sum() / ll0.sum()), slope(p, y), *spread(A_, B_, y, rr.astype(np.float64), dd)])
    print(v, round(time.time() - t0), "s", flush=True); return pd.concat(D), M

def wo_top(g, k):
    """skill without the k days that add most"""
    d = g.groupby("day")[["br", "br0"]].sum(); x = (d.br0 - d.br).sort_values(ascending=False); d = d.drop(x.index[:k]); return 100 * (1 - d.br.sum() / d.br0.sum())

if __name__ == "__main__":
    pk = L.Pack(P); VAR, CAT = pk.m["ms16"], set(pk.m["ms16_cat"]); assert len(VAR) == 16 and len(CAT) == 6; Y = labels(pk); print("rows", len(pk.valid), {l: int(np.isfinite(Y[l][pk.valid]).sum()) for l in LAB}, flush=True)
    if "parity" in sys.argv:      # [added, 1 fit] ret1 alone, h1 only, all 336 sessions and I1's 332 (I1's pack ended 2026-12-24)
        D, _ = one("ret1"); g = D[D.label == "h1"]; dts = pk.dates[g.day.to_numpy()]; rows = []
        for nm, k in (("336 sessions", np.ones(len(g), bool)), ("I1's 332 sessions (to 2026-12-24)", dts <= "2026-12-24")):
            s = L.skill(g.br.to_numpy()[k], g.br0.to_numpy()[k], g.day.to_numpy()[k]); s["n"] = int(g.n.to_numpy()[k].sum()); rows.append(dict(reading="ret1", rows=nm, **s))
        T = pd.DataFrame(rows); T.to_csv(R / "t4_parity.csv", index=False, float_format="%.6g"); print(T.round(4).to_string()); sys.exit()
    W = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    if W > 1:
        with Pool(W) as pool: O = pool.map(one, VAR, chunksize=1)
    else: O = [one(v) for v in VAR]
    D = pd.concat([o[0] for o in O], ignore_index=True); D.to_parquet(S / "t4_cells.parquet")
    M = pd.DataFrame(sum([o[1] for o in O], []), columns="reading label month days n base_train up_rate brier_skill logloss_skill cal_slope top_bottom_up_pts top_bottom_t top_bottom_bp n_top n_bottom".split()); M.to_csv(R / "t4_months.csv", index=False, float_format="%.6g")
    T = []
    for (v, l), g in D.groupby(["reading", "label"], sort=False):
        s = L.skill(g.br.to_numpy(), g.br0.to_numpy(), g.day.to_numpy()); s["n"] = int(g.n.sum()); sb = L.skill(g.br.to_numpy(), g.br0.to_numpy(), g.cell.to_numpy())
        c = L.skill(g.cbr.to_numpy(), g.cbr0.to_numpy(), g.day.to_numpy()); k = L.skill(g.ll.to_numpy(), g.ll0.to_numpy(), g.day.to_numpy()); f = M[(M.reading == v) & (M.label == l)]
        sg = np.sign(f.top_bottom_up_pts); T.append(dict(reading=v, label=l, **s, se_bar=sb["se"], t_bar=sb["t"], bars=sb["days"], wo_top2_days=wo_top(g, 2), logloss_skill=k["skill"], logloss_t=k["t"], common_rows_skill=c["skill"], common_lo=c["lo"], common_hi=c["hi"], common_n=int(g.cn.sum()),
                 full_months=len(f), months_pos=int((f.brier_skill > 0).sum()), share_pos=(f.brier_skill > 0).mean(), worst_month=f.brier_skill.min(), best_month=f.brier_skill.max(), months_slope_neg=int((f.cal_slope <= 0).sum()),
                 spread_med=f.top_bottom_up_pts.median(), spread_months_plus=int((sg > 0).sum()), spread_months_minus=int((sg < 0).sum()), spread_sig_plus=int((f.top_bottom_t > 1.96).sum()), spread_sig_minus=int((f.top_bottom_t < -1.96).sum())))
    T = pd.DataFrame(T); T.to_csv(R / "t4_horizon.csv", index=False, float_format="%.6g"); pd.set_option("display.width", 300); print(T.round(4).to_string()); print("DONE")
