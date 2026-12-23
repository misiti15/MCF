"""SKEPTIC sk_repro3: carry-over numbers with own code (N,S,C from days.npz; cost arrays K,Kc from decomp.npz checked apart in sk_repro4).
Imports only sk_repro2 helpers. 2-year screen. Educational only - not financial advice."""
import sys; from sk_repro2 import *
from scipy.stats import spearmanr
T3 = sys.argv[3]; np.seterr(all="ignore"); q = np.load(T3 + "/decomp.npz"); ids = q["ids"]; n = N[ids]; s = S[ids]; x = X[ids]; K = q["K"][:, o].astype(float); Kc = q["Kc"][:, o].astype(float); E = q["E"][:, o].astype(float); ce = cell[ids]
WV, WF = draws(va.sum(), 1500, 8), draws(fi.sum(), 1500, 9)
def dec(v, ok, k=10):
    d = np.full(len(v), -1)
    for c in range(8): j = np.flatnonzero(ok & (ce == c) & np.isfinite(v)); d[j] = (np.argsort(np.argsort(v[j], kind="stable")) * k) // len(j)
    return d
def wt(d, a):
    w = np.zeros(len(d)); T = (d >= 0).sum()
    for c in range(8): j = (d == a) & (ce == c); w[j] = ((d >= 0) & (ce == c)).sum() / T / j.sum()
    return w
OUT = {"R": s, "X": x, "GR": s + K, "K": K, "KX": Kc - K, "GX": x - Kc + K}
for lab, a, b, W in (("FWD", fi, va, WV), ("REV", va, fi, WF)):
    f, fx = st(n[:, a], s[:, a]), st(n[:, a], x[:, a]); ok = elig(f, a.sum()) & ((n[:, b].sum(1) >= 15) & ((n[:, b] > 0).sum(1) >= 10)); d = dec(fx.t.to_numpy(), ok); print(lab, "scored", ok.sum())
    for k in OUT: print(" x_t top-bot", k, fm(rep(wt(d, 9) - wt(d, 0), n[:, b], OUT[k][:, b], W)))
    if lab == "REV": break
    h = np.arange(b.sum()) < b.sum() // 2; print(" halves X", [round(sc(wt(d, 9) - wt(d, 0), n[:, b], x[:, b], m[None].astype(float))[0], 4) for m in (h, ~h)])
    for k in ("R", "X", "GR", "K"): print(" top", k, fm(rep(wt(d, 9), n[:, b], OUT[k][:, b], W)))
    print(" top by cell R", [round(sc(((d == 9) & (ce == c)) / ((d == 9) & (ce == c)).sum(), n[:, b], s[:, b], np.ones((1, b.sum())))[0], 4) for c in range(8)], "top n", (d == 9).sum())
    m = lambda Y, w_: Y[ok][:, w_].sum(1) / n[ok][:, w_].sum(1); print(" spearman FIT/VALID", {k: round(spearmanr(m(OUT[k], a), m(OUT[k], b))[0], 3) for k in OUT})
    # winners v losers
    win = ok & (f.avg > 0).to_numpy(); los = ok & ~win; one = np.ones((1, b.sum())); print(" winners", win.sum(), "FIT", f.avg[win].mean(), fm(rep(win / win.sum(), n[:, b], s[:, b], W)), "| losers", los.sum(), f.avg[los].mean(), fm(rep(los / los.sum(), n[:, b], s[:, b], W)))
    w = np.zeros(len(ok))
    for c in range(8): p, r = win & (ce == c), los & (ce == c); w[p] = 1 / win.sum(); w[r] = -p.sum() / win.sum() / r.sum()
    for k in ("R", "K", "GR"): print(" win-lose in cells", k, fm(rep(w, n[:, b], OUT[k][:, b], W)))
    sh = dec(f.share.to_numpy(), ok); print(" share specs", (sh >= 0).sum(), *(f"{k} " + fm(rep(wt(sh, 9) - wt(sh, 0), n[:, b], OUT[k][:, b], W)) for k in ("R", "X")))
    # slope, with FIT cost and cost advantage as controls
    dm = lambda v: (v - pd.Series(v).groupby(ce[ok]).transform("mean").to_numpy()); A = dm(m(x, a)); Q = np.c_[dm(m(E, a)), dm(m(OUT["KX"], a))]; GXf = dm(m(OUT["GX"], a))
    for nm, u in (("none", A), ("cost+adv", A - Q @ np.linalg.lstsq(Q, A, rcond=None)[0]), ("FIT gross excess alone", GXf)):
        w = np.zeros(len(ok)); w[ok] = u / (u @ u); print(" slope", nm, "X", fm(rep(w, n[:, b], x[:, b], W)), "| GX", fm(rep(w, n[:, b], OUT["GX"][:, b], W)))
    # top minus bottom quarter, cells vs cells x exit x window x floor
    win_ = np.array([sp[i][1]["window"] for i in ids]); ad = np.array([sp[i][1]["min_adv"] for i in ids]); L2 = pd.factorize(pd.Series(ce.astype(str)) + geom[ids] + win_ + ad.astype(str))[0]
    for nm, l in (("cells", ce), ("fine", L2)):
        w = np.zeros(len(ok)); u = 0; v = fx.t.to_numpy()
        for g_ in np.unique(l[ok]):
            j = np.flatnonzero(ok & (l == g_)); 
            if len(j) < 8: continue
            j = j[np.argsort(v[j])]; h_ = len(j) // 4; w[j[-h_:]] += len(j) / h_; w[j[:h_]] -= len(j) / h_; u += len(j)
        print(" quarter", nm, "X", fm(rep(w / u, n[:, b], x[:, b], W)))
