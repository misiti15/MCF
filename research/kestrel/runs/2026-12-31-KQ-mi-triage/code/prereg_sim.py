"""KQ-08 pre-registration simulation. SYNTHETIC numbers only: no bar, no outcome, no MCF data is read.
Educational only - not financial advice.

Checks the estimator noise floors quoted from memory in SOURCES.md / DISPATCH.md and sizes the design:
 1. binned (10 x 2, 10 x 3) plug-in MI with Miller-Madow under independence, N = 1,000,000
 2. KSG (k = 5, 10; Chebyshev; rank -> normal scores) under independence, N = 10,000 / 50,000
 3. session-clustered worlds (session-random slope): power of the out-of-sample per-session log-loss gain G,
    the shape score H and the plain per-session rank correlation, 115 holdout sessions, bar t >= 3.3
Run: OMP_NUM_THREADS=1 /home/user/kq08-scratch/venv/bin/python prereg_sim.py
"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.special import digamma
from scipy.stats import norm, rankdata

rng = np.random.default_rng(20261231)


def mi_binned(xb, yb, kx, ky):
    n = len(xb)
    c = np.bincount(xb * ky + yb, minlength=kx * ky).reshape(kx, ky).astype(float)
    p = c / n
    px, py = p.sum(1, keepdims=True), p.sum(0, keepdims=True)
    nz = p > 0
    plug = float((p[nz] * np.log(p[nz] / (px @ py)[nz])).sum())
    mm = plug - ((nz.sum() - 1) - ((px > 0).sum() - 1) - ((py > 0).sum() - 1)) / (2 * n)
    return plug, mm


def ksg1(x, y, k):
    n = len(x)
    xy = np.c_[x, y]
    d = cKDTree(xy).query(xy, k=k + 1, p=np.inf)[0][:, -1] - 1e-12
    nx = cKDTree(x[:, None]).query_ball_point(x[:, None], d, p=np.inf, return_length=True) - 1
    ny = cKDTree(y[:, None]).query_ball_point(y[:, None], d, p=np.inf, return_length=True) - 1
    return digamma(k) + digamma(n) - np.mean(digamma(nx + 1) + digamma(ny + 1))


print("== 1. binned MI under independence, N = 1,000,000, 200 draws ==")
N = 1_000_000
for ky in (2, 3):
    out = np.array([mi_binned(rng.integers(0, 10, N), rng.integers(0, ky, N), 10, ky) for _ in range(200)])
    df = 9 * (ky - 1)
    print(f"10x{ky}: plug-in mean {out[:,0].mean():.2e} (theory {df/(2*N):.2e}); Miller-Madow mean {out[:,1].mean():+.2e}, "
          f"sd {out[:,1].std():.2e} (theory {np.sqrt(2*df)/(2*N):.2e}), 99.9th pct {np.quantile(out[:,1],0.999):.2e}")

print("== 2. KSG-1 under independence (normal scores) ==")
for n, reps in ((10_000, 30), (50_000, 12)):
    for k in (5, 10):
        v = [ksg1(norm.ppf(rankdata(rng.standard_normal(n)) / (n + 1)), norm.ppf(rankdata(rng.standard_normal(n)) / (n + 1)), k)
             for _ in range(reps)]
        print(f"N={n:>6} k={k:>2}: mean {np.mean(v):+.5f} sd {np.std(v, ddof=1):.5f} nats ({reps} draws)")
n = 50_000
for rho in (0.045, 0.10):
    v = []
    for _ in range(8):
        x = rng.standard_normal(n); y = rho * x + np.sqrt(1 - rho**2) * rng.standard_normal(n)
        v.append(ksg1(x, y, 5))
    print(f"N=50,000 k=5 rho={rho}: KSG mean {np.mean(v):+.5f} sd {np.std(v, ddof=1):.5f} (true {-0.5*np.log(1-rho**2):.5f})")

print("== 3. clustered worlds: 291 DEV + 115 holdout sessions, 4,000 rows a session, 100 worlds, bar 3.3 ==")
S_DEV, S_HO, n, W, BAR = 291, 115, 4000, 100, 3.3
S = S_DEV + S_HO


def tstat(v):
    return v.mean() / (v.std(ddof=1) / np.sqrt(len(v)))


for shape in ("monotone", "U-shape"):
    for tau in (0.05, 0.10):
        for r0 in (0.0, 0.02, 0.03, 0.045, 0.07, 0.10):
            res = []
            for _ in range(W):
                x = rng.standard_normal((S, n)).astype(np.float32)
                f = x if shape == "monotone" else (x * x - 1) / np.sqrt(2).astype(np.float32)
                slope = (r0 + tau * rng.standard_normal((S, 1))).astype(np.float32)
                y = slope * f + rng.standard_normal((S, n)).astype(np.float32)
                up = (y > np.median(y, axis=1, keepdims=True))
                cuts = np.quantile(x[:S_DEV].ravel()[::7], np.arange(1, 10) / 10)
                b = np.searchsorted(cuts, x)
                cnt = np.bincount(b[:S_DEV].ravel(), minlength=10)
                pu = (np.bincount(b[:S_DEV].ravel(), weights=up[:S_DEV].ravel(), minlength=10) + 1) / (cnt + 2)
                pb = pu[b[S_DEV:]]; u = up[S_DEV:]
                G = (np.where(u, np.log(pb), np.log1p(-pb)) - np.log(0.5)).mean(1)
                g = np.log(pu / (1 - pu))[b[S_DEV:]]
                H = (g * (2 * u - 1)).mean(1)
                xr = x[S_DEV:]; s = (2.0 * u - 1)
                ic = ((xr - xr.mean(1, keepdims=True)) * s).mean(1) / xr.std(1)
                res.append((G.mean(), tstat(G), tstat(H), abs(tstat(ic))))
            r = np.array(res)
            print(f"{shape:9s} tau={tau:.2f} rho={r0:.3f}: G mean {r[:,0].mean():+.6f} nats | share of worlds t>=3.3: "
                  f"G {np.mean(r[:,1]>=BAR):.2f}  H {np.mean(r[:,2]>=BAR):.2f}  |rank corr| {np.mean(r[:,3]>=BAR):.2f}"
                  f" | median t: G {np.median(r[:,1]):+.2f} H {np.median(r[:,2]):+.2f} IC {np.median(r[:,3]):.2f}")
