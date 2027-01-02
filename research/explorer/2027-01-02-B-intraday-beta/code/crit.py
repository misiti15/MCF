"""B27 criterion: E(f), the difference Delta and its day-redraw standard error, exactly as PREREG.md "Truth" and "Primary statistic".

  E(f) = sum over days [ mean over stocks of sum over steps (stock step return - f x SPY step return)^2 ]
         / sum over days sum over steps (SPY step return)^2                                  (no intercept)
  Delta(f, g) = E(f) - E(g): > 0 means g is the better beta. In beta^2 units, weighted toward days when SPY moved.
  Standard error: whole days are redrawn with replacement (5,000 draws); numerator and denominator are both redrawn; nothing is
  refitted. Check: non-overlapping blocks of 5 consecutive sessions redrawn instead of single days.
  Smallest visible effect = 2.8 x that standard error.

Inputs are the arrays of features.load_period: r [N x K] stock step returns (already clipped at +-1,000 bp), x [D x K] SPY step
returns, di [N] the day row of each stock-day, f / g [N] forecasts (one beta per stock-day). Forecasts are scored after clip_f.
Source label for numbers made with this on the panel: "2-year history bars".  Self-test: python crit.py
Educational only - not financial advice."""
import numpy as np
LO, HI, SMAX, DRAWS = .2, 3., 2., 5000

def clip_f(f): return np.clip(f, LO, HI)                       # every scored forecast is clipped 0.2-3

def blend(hist, s, q, kappa):
    """BLEND = HIST + w x s, s limited to +-2, w = 1 / (1 + kappa x q); pieces not clipped first, the result clipped 0.2-3."""
    return clip_f(hist + np.clip(s, -SMAX, SMAX) / (1 + kappa * q))

def day_mean(v, di, nd):
    """Mean of v over the stocks of each day (equal weight inside the day)."""
    n = np.bincount(di, minlength=nd); assert (n > 0).all(), "a day with no stock"; return np.bincount(di, weights=v, minlength=nd) / n

def parts(f, r, x, di):
    """Per-day pieces of E(f), by the definition itself: N_d = mean over stocks of sum over steps (r - f x)^2; C_d = sum of x^2."""
    f = np.asarray(f, float); assert np.isfinite(f).all() and np.isfinite(r).all() and np.isfinite(x).all() and len(f) == len(r) == len(di)
    e = r - f[:, None] * x[di]; return day_mean((e * e).sum(1), di, len(x)), (x * x).sum(1)

def E(f, r, x, di):
    N, C = parts(f, r, x, di); return N.sum() / C.sum()

def suff(r, x, di):
    """Per stock-day sums that are enough for any Delta: B = sum over steps of r x, and the stock-day's C = sum of x^2."""
    xx = x[di]; return (r * xx).sum(1), (xx * xx).sum(1)

def dparts(f, g, B, Cs, di, nd):
    """Per-day numerator of E(f) - E(g) from the sums of suff (the stock's own squared return cancels exactly):
    D_d = mean over stocks of [ -2 (f - g) B + (f^2 - g^2) C ]."""
    return day_mean(-2 * (f - g) * B + (f * f - g * g) * Cs, di, nd)

def delta(f, g, r, x, di):
    """Delta = E(f) - E(g) with the per-day numerator D and denominator C (for day_se)."""
    B, Cs = suff(r, x, di); D = dparts(np.asarray(f, float), np.asarray(g, float), B, Cs, di, len(x)); C = (x * x).sum(1); return D.sum() / C.sum(), D, C

def redraw(nd, draws=DRAWS, block=1, seed=27):
    """[draws x nd] how many times each day is drawn. block=1: nd single days with replacement. block=5: the days (in date order) are
    cut into consecutive non-overlapping blocks of 5 (the last may be shorter) and whole blocks are drawn, as many as there are."""
    rng = np.random.default_rng(seed)
    if block == 1: return rng.multinomial(nd, np.full(nd, 1 / nd), size=draws).astype(float)
    nb = int(np.ceil(nd / block)); w = rng.multinomial(nb, np.full(nb, 1 / nb), size=draws).astype(float); return np.repeat(w, block, axis=1)[:, :nd]

def day_se(D, C, draws=DRAWS, block=1, seed=27):
    """Standard error of sum(D) / sum(C) from redrawing whole days (numerator and denominator together). D may be [nd] or [m x nd]
    (m series on the same days, same draws: returns m standard errors). Days must be in date order for block > 1."""
    W = redraw(D.shape[-1], draws, block, seed); return (np.atleast_2d(D) @ W.T / (W @ C)).std(1, ddof=1).squeeze()

def report(f, g, r, x, di, block_check=True):
    """Delta, day-redraw SE, t, smallest visible effect (2.8 x SE) and the 5-session-block SE."""
    d, D, C = delta(f, g, r, x, di); se = float(day_se(D, C)); out = dict(delta=d, se=se, t=d / se, visible=2.8 * se, days=len(C), stock_days=len(r))
    if block_check: out["se_block5"] = float(day_se(D, C, block=5))
    return out

def fifth(v, key):
    """1..5 inside each group of `key` (B5's rule: rank with ties by order, ceil(rank / n x 5))."""
    import pandas as pd
    return pd.Series(v).groupby(np.asarray(key)).transform(lambda g: np.ceil(g.rank(method="first") / len(g) * 5)).to_numpy().astype(int)

def selftest():
    """Synthetic only: (1) the fast Delta equals E(f) - E(g) from the definition; (2) a known planted beta error is recovered;
    (3) day_se matches a brute-force redraw; (4) a better beta has the lower E."""
    rng = np.random.default_rng(0); nd, K = 60, 10; n = rng.integers(20, 40, nd); di = np.repeat(np.arange(nd), n); N = len(di)
    x = rng.normal(0, .002, (nd, K)) * rng.uniform(.3, 3, (nd, 1)); bt = rng.uniform(.3, 2.5, N); r = bt[:, None] * x[di] + rng.normal(0, .004, (N, K))
    f = clip_f(bt + rng.normal(0, .5, N)); g = clip_f(bt + rng.normal(0, .2, N)); d, D, C = delta(f, g, r, x, di)
    assert np.isclose(d, E(f, r, x, di) - E(g, r, x, di), rtol=1e-9, atol=1e-12)
    Nf, Cf = parts(f, r, x, di); Ng, _ = parts(g, r, x, di); assert np.allclose(D, Nf - Ng) and np.allclose(C, Cf)
    r0 = bt[:, None] * x[di]; want = (day_mean((f - bt) ** 2, di, nd) * C).sum() / C.sum(); assert np.isclose(E(f, r0, x, di), want)   # no noise: E = SPY-weighted mean squared beta error
    assert E(bt, r, x, di) < E(g, r, x, di) < E(f, r, x, di)
    W = redraw(nd, 5000); brute = np.array([(w * D).sum() / (w * C).sum() for w in W]); assert np.isclose(brute.std(ddof=1), day_se(D, C))
    assert W.sum(1).min() == nd == W.sum(1).max() and redraw(nd, 50, block=5).shape == (50, nd)
    assert np.array_equal(fifth(np.arange(10.), np.zeros(10)), np.repeat([1, 2, 3, 4, 5], 2))
    print("crit self-test passed")

if __name__ == "__main__":
    selftest()
