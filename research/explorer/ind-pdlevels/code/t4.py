"""I16 T4 part A (ind-bb's t4.py with the 15 prior-day / round-number readings): per-month skill, direction spreads and horizon decay (2-year backtest bars).
usage: t4.py PACK_DIR SCRATCH_DIR TAG LABELS READINGS        Educational only - not financial advice.
  LABELS = comma list of h1,h2,h3,m2,m3 ; READINGS = all | comma list ; writes SCRATCH/t4_cells_TAG.parquet and SCRATCH/t4_months_TAG.csv (t4_sum.py makes the result tables)
Labels: h1/h2/h3 = close h bars later > this close (own fit, own training base rate); m2/m3 = bar 2 / bar 3 ALONE,
close(b+2) > close(b+1), close(b+3) > close(b+2), read at bar b. h1 is the T1 fit again (ielib.Bin1, 20 bins, k 2000, the 7 categories as
categories, all training rows), not a new configuration. Planned: 15 readings x (h2, h3) = 30 always; m2 / m3 only for readings that pass Holm in T1.
Code = ind-bb's t4.py (I14; itself I12's) with the reading list changed (meta pd15 / pd_cat); the same fit is also summed on rows where the reading EXISTS
(ebr / ebr0 / en). One change in fifths(), fixed before any run: a yes / no category whose "no" is the lowest value (on_round) has nothing below it, so its
direction is yes against no. Direction for the other categories = values above the common one against values below it (pd_break: +1 / +2 against -1 / -2, so a
break and a failed break on the same side are pooled there: T1's per-category table is the place to read them apart).
Sums are kept per date x bar so the bar-clustered standard error is printed next to the day-clustered one; top / bottom fifth counts per cell for the direction checks."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import ielib as L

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
    if lo == hi:
        a, b = x > hi, x < lo
        if not (tr < lo).any(): b = x == lo                                      # yes / no reading: yes against no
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
            B = L.Bin1(cat=v in CAT).fit(xtr[a], ytr); p = B.prob(x); br, ll = L.bl(p, y); br0, ll0 = L.bl(np.full(len(y), B.base), y); k = com[b]; c0 = c.min(); cc = c - c0; n = cc.max() + 1; ex = np.isfinite(x)
            A_, B_ = fifths(x, xtr[a])
            q = {s: np.bincount(cc, z, n) for s, z in dict(br=br, br0=br0, ll=ll, ll0=ll0, n=np.ones(len(y)), cbr=br * k, cbr0=br0 * k, cn=k * 1., ebr=br * ex, ebr0=br0 * ex, en=ex * 1., nA=A_ * 1., sA=A_ * y, nB=B_ * 1., sB=B_ * y).items()}
            t = pd.DataFrame(q); t.insert(0, "cell", np.arange(n) + c0); t = t[t.n > 0]; t.insert(1, "day", t.cell // 121); t.insert(0, "month", m); t.insert(0, "label", l); t.insert(0, "reading", v); D.append(t)
            rr = pk.ret[int(l[1])][te][b] - (pk.ret[int(l[1]) - 1][te][b] if l[0] == "m" else 0); d = c // 121; dd = d - d.min()
            M.append([v, l, m, len(np.unique(d)), len(y), B.base, y.mean(), 100 * (1 - br.sum() / br0.sum()), 100 * (1 - ll.sum() / ll0.sum()), 100 * (1 - (br * ex).sum() / (br0 * ex).sum()), float(ex.mean()), slope(p, y), *spread(A_, B_, y, rr.astype(np.float64), dd)])
    print(v, round(time.time() - t0), "s", flush=True); return pd.concat(D), M

MCOL = "reading label month days n base_train up_rate brier_skill logloss_skill brier_skill_exists share_exists cal_slope top_bottom_up_pts top_bottom_t top_bottom_bp n_top n_bottom".split()
if __name__ == "__main__":
    P, S, TAG = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; S.mkdir(exist_ok=True, parents=True); LAB = sys.argv[4].split(",")
    pk = L.Pack(P); ALL, CAT = pk.m["pd15"], set(pk.m["pd_cat"]); assert len(ALL) == 15 and len(CAT) == 7; VAR = ALL if sys.argv[5] == "all" else sys.argv[5].split(","); assert set(VAR) <= set(ALL) and set(LAB) <= {"h1", "h2", "h3", "m2", "m3"}
    Y = labels(pk); print("rows", len(pk.valid), {l: int(np.isfinite(Y[l][pk.valid]).sum()) for l in LAB}, "fits", len(VAR) * len(LAB), flush=True)
    O = [one(v) for v in VAR]
    pd.concat([o[0] for o in O], ignore_index=True).to_parquet(S / f"t4_cells_{TAG}.parquet"); pd.DataFrame(sum([o[1] for o in O], []), columns=MCOL).to_csv(S / f"t4_months_{TAG}.csv", index=False, float_format="%.6g"); print("DONE")
