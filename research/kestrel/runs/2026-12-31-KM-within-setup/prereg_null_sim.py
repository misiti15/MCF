"""KM-03 pre-scoring review: null simulation of the PREREG primary metrics.

SYNTHETIC DATA ONLY. No journal, no bar, no real outcome is read. The only real numbers used are published
counts (V2_RESULTS.md / PREREG.md): 36 OOS sessions, 34,656 OOS lots, 306 setups, ten largest setups ~20% of lots.
Cell sizes are an assumption (lognormal setup activity, sigma 1.0 gives top-10 share ~20%); a sensitivity is run.
Educational only - not financial advice.
"""
import sys
import numpy as np
from scipy import stats

N_SESS, N_SETUP, LOTS_PER_SESS = 36, 306, 34656 / 36


def rank(a):
    return stats.rankdata(a)


def spearman(s, r):
    if np.ptp(s) == 0 or np.ptp(r) == 0:
        return 0.0
    a, b = rank(s), rank(r)
    a -= a.mean(); b -= b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def partial_spearman(s, r, o):
    """rank corr of s with r after taking the within-cell rank of o (entry order) out of both."""
    if np.ptp(s) == 0 or np.ptp(r) == 0:
        return 0.0
    a, b, c = rank(s), rank(r), rank(o)
    a -= a.mean(); b -= b.mean(); c -= c.mean()
    cc = (c * c).sum()
    if cc > 0:
        a = a - (a * c).sum() / cc * c
        b = b - (b * c).sum() / cc * c
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den > 1e-12 else 0.0


def gap(s, r, tie):
    n = len(r)
    k = max(1, int(np.floor(n / 4 + 0.5)))
    order = np.lexsort((tie, -s))
    top = order[:k]
    rest = order[k:]
    return k, r[top].mean() - r[rest].mean()


def draw_r(rng, n):
    """R after costs, synthetic: 50% stop, 20% target, 30% time exit; mean about -0.13, sd about 1.1."""
    u = rng.random(n)
    r = np.where(u < 0.50, -1.08 + 0.05 * rng.standard_normal(n),
                 np.where(u < 0.70, 1.45 + 0.3 * rng.standard_normal(n), 0.40 + 0.7 * rng.standard_normal(n)))
    return r


def cell_sizes(rng, w, p_active=0.6, shape=1.5):
    act = rng.random(len(w)) < p_active
    mu = w * LOTS_PER_SESS / (w.sum() * p_active)
    lam = mu * rng.gamma(shape, 1 / shape, len(w))
    return np.where(act, rng.poisson(lam), 0)


def session_metrics(cells, score_fn, rng, partial=False):
    """cells = list of (r, order). eligible: n >= 5, non-constant r. session eligible: >= 3 cells, >= 30 lots."""
    el = [(r, o) for r, o in cells if len(r) >= 5 and np.ptp(r) > 0]
    if len(el) < 3 or sum(len(r) for r, _ in el) < 30:
        return None
    num_r = den_r = num_g = den_g = num_p = num_pg = 0.0
    for r, o in el:
        s = score_fn(r, o, rng)
        n = len(r)
        num_r += n * spearman(s, r); den_r += n
        if partial:
            num_p += n * partial_spearman(s, r, o)
        tie = rng.random(n)
        k, g = gap(s, r, tie)
        num_g += k * g; den_g += k
        if partial:  # order-neutral gap: top quarter by the score's rank with the entry-order rank taken out
            a, c = rank(s), rank(o)
            a -= a.mean(); c -= c.mean()
            cc = (c * c).sum()
            num_pg += k * gap(a - (a * c).sum() / cc * c if cc > 0 else a, r, tie)[1]
    return num_r / den_r, num_g / den_g, num_p / den_r, den_r, len(el), num_pg / den_g


def plain_cells(rng, w, sym_sd=0.0, **kw):
    out = []
    for n in cell_sizes(rng, w, **kw):
        if n == 0:
            continue
        r = draw_r(rng, n)
        if sym_sd:  # clustered outcomes inside the cell (same symbol / same minute): groups of ~3 lots share r
            g = rng.integers(0, max(1, n // 3), n)
            r = draw_r(rng, max(1, n // 3))[g] + 0.2 * rng.standard_normal(n)
        out.append((r, np.arange(n, dtype=float)))
    return out


def latch_cells(rng, w, latch=-2.0, hold_mean=40.0):
    """iid outcomes, entries in time order, the setup stops ENTERING once its CLOSED R of the day <= latch."""
    out = []
    for n in cell_sizes(rng, w):
        if n == 0:
            continue
        t_in = np.sort(rng.uniform(20, 360, n))
        r = draw_r(rng, n)
        t_out = np.minimum(t_in + rng.exponential(hold_mean, n), 385)
        keep = []
        for j in range(n):
            closed = sum(r[i] for i in keep if t_out[i] <= t_in[j])
            if closed <= latch:
                break
            keep.append(j)
        k = np.array(keep, dtype=int)
        out.append((r[k], t_in[k]))
    return out


def run(name, make_cells, score_fn, n_rep, seed, sigma=1.0, partial=False):
    rng = np.random.default_rng(seed)
    means_pg, means_r, means_g, means_p, ts_r, ts_g, sds_r, sds_g, cov, ncell, nsess = [], [], [], [], [], [], [], [], [], [], []
    for _ in range(n_rep):
        w = rng.lognormal(0, sigma, N_SETUP)
        vals = [session_metrics(make_cells(rng, w), score_fn, rng, partial) for _ in range(N_SESS)]
        vals = [v for v in vals if v is not None]
        a = np.array(vals)
        n = len(a)
        nsess.append(n)
        for col, ms, ts, sd in ((0, means_r, ts_r, sds_r), (1, means_g, ts_g, sds_g)):
            m, s = a[:, col].mean(), a[:, col].std(ddof=1)
            ms.append(m); ts.append(m / (s / np.sqrt(n))); sd.append(s)
        means_p.append(a[:, 2].mean()); means_pg.append(a[:, 5].mean())
        cov.append(a[:, 3].mean()); ncell.append(a[:, 4].mean())
    tq = stats.t.ppf(0.975, N_SESS - 1) + stats.t.ppf(0.80, N_SESS - 1)
    f = lambda x: float(np.mean(x))
    print(f"\n[{name}] reps {n_rep}, sessions/rep {f(nsess):.1f}, eligible cells/session {f(ncell):.0f}, "
          f"covered lots/session {f(cov):.0f} of ~{LOTS_PER_SESS:.0f}")
    print(f"  P-RHO: mean of mean rho_d {f(means_r):+.5f}  null sd of the 36-session mean {np.std(means_r, ddof=1):.5f}"
          f"  median session sd {np.median(sds_r):.4f}  MDE {tq * np.std(means_r, ddof=1):.4f}"
          f"  share day t >= 2.0: {np.mean(np.array(ts_r) >= 2.0):.3f}  (t sd {np.std(ts_r):.2f}, mean t {f(ts_r):+.2f})")
    print(f"  P-GAP: mean of mean G_d  {f(means_g):+.5f}R null sd of the 36-session mean {np.std(means_g, ddof=1):.5f}R"
          f" median session sd {np.median(sds_g):.4f}R MDE {tq * np.std(means_g, ddof=1):.4f}R"
          f"  share day t >= 2.0: {np.mean(np.array(ts_g) >= 2.0):.3f}  share mean >= +0.05R: {np.mean(np.array(means_g) >= 0.05):.4f}")
    if partial:
        print(f"  order-partial P-RHO: mean {f(means_p):+.5f}  sd {np.std(means_p, ddof=1):.5f}"
              f"   order-neutral P-GAP: mean {f(means_pg):+.5f}R  sd {np.std(means_pg, ddof=1):.5f}R")


if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    ONLY = sys.argv[2] if len(sys.argv) > 2 else ""      # run one block (A1..B4) so blocks can run in parallel
    _run = run
    def run(name, *a, **k):
        if not ONLY or name.startswith(ONLY):
            _run(name, *a, **k)
    rnd = lambda r, o, rng: rng.standard_normal(len(r))
    coarse = lambda r, o, rng: rng.integers(0, 3, len(r)).astype(float)          # heavy score ties
    first = lambda r, o, rng: o                                                  # score = entry order (later = higher)
    mixed = lambda r, o, rng: 0.5 * stats.zscore(o) + rng.standard_normal(len(r)) if np.ptp(o) > 0 else rng.standard_normal(len(r))
    x = draw_r(np.random.default_rng(1), 400000)
    print(f"synthetic R: mean {x.mean():+.3f} sd {x.std():.3f}")
    run("A1 pure noise score, iid R", plain_cells, rnd, R, 11)
    run("A2 pure noise, coarse score (ties)", plain_cells, coarse, R, 12)
    run("A3 pure noise, R clustered inside cells (groups of ~3 share R)", lambda g, w: plain_cells(g, w, sym_sd=1.0), rnd, R, 13)
    run("A4 pure noise, flatter setup sizes (sigma 0.6)", plain_cells, rnd, R, 14, sigma=0.6)
    run("A5 pure noise, more skewed setup sizes (sigma 1.4)", plain_cells, rnd, R, 15, sigma=1.4)
    run("B1 -2R closed-R latch, iid R, score = entry order", latch_cells, first, R, 21, partial=True)
    run("B2 -2R latch, iid R, score = noise + 0.5 z(order)", latch_cells, mixed, R, 22, partial=True)
    run("B3 -2R latch, iid R, pure noise score", latch_cells, rnd, R, 23, partial=True)
    early = lambda r, o, rng: -0.5 * stats.zscore(o) + rng.standard_normal(len(r)) if np.ptp(o) > 0 else rng.standard_normal(len(r))
    run("B5 -2R latch, iid R, score = noise - 0.5 z(order) (earlier = higher)", latch_cells, early, R, 25, partial=True)
    run("B6 milder latch (-4R closed), iid R, score = noise - 0.5 z(order)", lambda g, w: latch_cells(g, w, latch=-4.0), early, R, 26, partial=True)
    run("B4 NO latch, iid R, score = entry order", lambda g, w: latch_cells(g, w, latch=-1e9), first, R, 24, partial=True)
