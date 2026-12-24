"""B3 step 2: do the six FIT concentration filters predict VALID? (PREREG Q1-Q5). 2-year screen.
Educational only - not financial advice.   filters.py <score dir> <results dir>"""
import json, pickle, sys, warnings
from multiprocessing import get_context
import numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import spearmanr, rankdata
from common import day_stats, CONTEXT

warnings.filterwarnings('ignore')
D, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
z = np.load(D / "days.npz"); o = np.argsort(z["days"]); o = o[z["keep"][o]]          # calendar order, usable days
days = z["days"][o]; N, S, C = (z[k][:, o].astype(np.float32) for k in "NSC"); X = S - C
specs = pickle.load(open(D / "specs.pkl", "rb"))
side = np.array([s[1]["side"] for s in specs]); geom = np.array([s[4] for s in specs])
ctx = np.array([next(c[1] for c in s[1]["conds"] if c[0] in CONTEXT) for s in specs])
cell = np.char.add(np.char.add(np.where(side == "long", "L-", "S-"), np.where(np.isin(geom, ["t05s1", "t1s1", "t05s05"]), "cap-", "open-")), np.where(ctx == ">", "up", "dn"))
POSS = np.flatnonzero((N[:, days <= "2025-12-31"].sum(1) >= 40) & (N[:, days <= "2025-12-31"].sum(1) <= 60 * (days <= "2025-12-31").sum()))
FIT, VAL = days <= "2025-12-31", days > "2025-12-31"
rng = np.random.default_rng(20261223)


def make(fs, nf):
    """base mask and filters from selection-window stats fs (nf usable sessions)."""
    el = (fs.n >= 60) & (fs.days >= 20) & (fs.n / nf >= 1) & (fs.n / nf <= 40)
    base = (el & (fs.avg > 0)).to_numpy()
    f = {"F1": fs.share < .5, "F2": fs.share < .2, "F3": fs.wo2 > 0, "F4": fs["eq"] > 0, "F5": fs.eff >= 60, "T15": fs.t >= 1.5}
    f["F6"] = f["F2"] & f["F4"] & f["F5"]
    return el.to_numpy(), base, {k: v.to_numpy() for k, v in f.items()}


def okout(n): return (n.sum(1) >= 15) & ((n > 0).sum(1) >= 10)


def q1w(base, f, cell=cell):
    """spec weights of the cell-stratified lift (passers +, failers -); weights sum to +1 and -1."""
    w = np.zeros(len(base)); tot = used = 0
    cs = []
    for c in np.unique(cell):
        a, b = base & f & (cell == c), base & ~f & (cell == c); tot += a.sum()
        if a.sum() >= 20 and b.sum() >= 20: cs.append((a, b)); used += a.sum()
    for a, b in cs: w[a] += 1 / used; w[b] -= a.sum() / used / b.sum()
    return w, used / max(tot, 1)


def match(base, f, t, avg=None, cal=.10):
    w = np.zeros(len(base)); pairs = []; tot = (base & f).sum()
    for c in np.unique(cell):
        a, b = np.flatnonzero(base & f & (cell == c)), np.flatnonzero(base & ~f & (cell == c))
        if not len(a) or not len(b): continue
        d = np.abs(t[a][:, None] - t[b]); ok = d <= cal
        if avg is not None: ok &= np.abs(np.log(avg[a][:, None] / avg[b])) <= .2; d = d / cal + np.abs(np.log(avg[a][:, None] / avg[b])) / .2
        d = np.where(ok, d, np.inf); j = d.argmin(1); g = np.isfinite(d[np.arange(len(a)), j]); pairs += list(zip(a[g], b[j[g]]))
    if not pairs: return w, 0., np.nan
    p = np.array(pairs); np.add.at(w, p[:, 0], 1 / len(p)); np.add.at(w, p[:, 1], -1 / len(p))
    return w, len(p) / tot, float((t[p[:, 0]] - t[p[:, 1]]).mean())


def day_draws(nd, B, block=5):
    st = rng.integers(0, nd, (B, int(np.ceil(nd / block)))); ix = ((st[:, :, None] + np.arange(block)) % nd).reshape(B, -1)[:, :nd]
    W = np.zeros((B, nd), np.float32); np.add.at(W, (np.arange(B)[:, None], ix), 1); return W


def value(w, n, s):
    k = np.flatnonzero(w); a = n[k].sum(1); m = np.where(a > 0, s[k].sum(1) / np.where(a > 0, a, 1), 0); return float(w[k] @ m)


def boot(w, n, s, W):
    """weighted sum over specs of sum(S)/sum(N) under day weights W; specs without trades leave the draw, weights rescaled by sign."""
    k = np.flatnonzero(w); a = W @ n[k].T; b = W @ s[k].T; g = a > 0; m = np.where(g, b / np.where(g, a, 1), 0)
    p, q = np.maximum(w[k], 0).astype(np.float32), np.maximum(-w[k], 0).astype(np.float32)
    out = (m @ p) / np.maximum(g @ p, 1e-9) * p.sum()
    return out - ((m @ q) / np.maximum(g @ q, 1e-9) * q.sum() if q.any() else 0)


def report(w, n, s, W, dd):
    v = value(w, n, s); d = boot(w, n, s, W); nd = len(dd); J = 1 - np.eye(nd, dtype=np.float32); lo = boot(w, n, s, J)      # leave one day out
    k = np.argsort(lo); w2 = np.ones((1, nd), np.float32); w2[0, k[:2]] = 0; h = np.arange(nd) < nd // 2
    H = [float(boot(w, n, s, m[None].astype(np.float32))[0]) for m in (h, ~h)]
    return dict(v=v, se=float(d.std()), p2=float(min(1, 2 * min((d <= 0).mean(), (d >= 0).mean()))), p1=float((d <= 0).mean()), ci=[float(x) for x in np.percentile(d, [2.5, 97.5])],
                wo_best=float(lo[k[0]]), best_day=str(dd[k[0]]), wo_top2=float(boot(w, n, s, w2)[0]), h1=H[0], h2=H[1])


def run(sel, out, W):
    """select on mask sel, score on mask out."""
    fs = day_stats(N[:, sel], S[:, sel]); el, base0, F = make(fs, sel.sum()); okv = okout(N[:, out]); base = base0 & okv
    n, s, x, dd = N[:, out], S[:, out], X[:, out], days[out]; R = {"eligible": int(el.sum()), "base": int(base0.sum()), "base_scored": int(base.sum())}
    t = fs.t.to_numpy(); a = fs.avg.to_numpy()
    for k, f in F.items():
        w, cov = q1w(base, f); raw = np.where(base & f, 1 / max((base & f).sum(), 1), np.where(base & ~f, -1 / max((base & ~f).sum(), 1), 0))
        r = {"passers": int((base & f).sum()), "failers": int((base & ~f).sum()), "drop_pass": float(1 - okv[base0 & f].mean()), "drop_fail": float(1 - okv[base0 & ~f].mean()), "cell_cover": float(cov),
             "Q1_R": report(w, n, s, W, dd), "Q1_X": report(w, n, x, W, dd), "raw_R": report(raw, n, s, W, dd), "raw_X": report(raw, n, x, W, dd)}
        for lab, av in (("Q2", None), ("Q2b", a)):
            m, sh, dt = match(base, f, t, av); r[lab] = {"matched": sh, "dt": dt, "R": report(m, n, s, W, dd), "X": report(m, n, x, W, dd)} if sh > 0 else {"matched": 0}
        L, Sh = base & f & (side == "long"), base & f & (side == "short")
        lv = {"long": L / max(L.sum(), 1), "short": Sh / max(Sh.sum(), 1)}; lv["5050"] = (lv["long"] + lv["short"]) / 2; lv["fail5050"] = ((base & ~f & (side == "long")) / max((base & ~f & (side == "long")).sum(), 1) + (base & ~f & (side == "short")) / max((base & ~f & (side == "short")).sum(), 1)) / 2
        r["Q4"] = {q: {"R": report(v, n, s, W, dd), "X": report(v, n, x, W, dd)} for q, v in lv.items()}
        r["mix"] = {g: {c: int((base & m & (cell == c)).sum()) for c in np.unique(cell)} for g, m in (("pass", f), ("fail", ~f))}
        R[k] = r
    return R, fs, base, F


def wide_draw(b):
    g = np.random.default_rng([20261223, b]); fi, va = np.flatnonzero(FIT), np.flatnonzero(VAL)
    a = g.integers(0, len(fi), len(fi)); q = g.integers(0, len(va), len(va)); L = POSS                      # only specs that can be eligible
    f2 = day_stats(N[L][:, fi[a]], S[L][:, fi[a]]); _, b2, F2 = make(f2, len(fi)); nn = N[L][:, va[q]]; b2 = b2 & okout(nn); xx = X[L][:, va[q]]
    return {k: value(q1w(b2, F2[k], cell[L])[0], nn, xx) for k in F2}


if __name__ == "__main__":
    WV, WF = day_draws(VAL.sum(), 4000), day_draws(FIT.sum(), 4000)
    fwd, fs, base, F = run(FIT, VAL, WV)
    fwd["Q1_SE_F6_X"], fwd["min_detect"] = fwd["F6"]["Q1_X"]["se"], 2.8 * fwd["F6"]["Q1_X"]["se"]
    rev, vs, _, _ = run(VAL, FIT, WF)
    json.dump({"forward": fwd, "reverse": rev}, open(OUT / "filters.json", "w"), indent=1); print("Q1-Q5 done", flush=True)
    # wider interval: resample FIT and VALID days, redo eligibility and filters
    with get_context("fork").Pool(4) as p: res = p.map(wide_draw, range(500), chunksize=5)
    wide = {k: [r[k] for r in res] for k in F}
    for k in F: fwd[k]["wide_X"] = {"lo5": float(np.percentile(wide[k], 5)), "mean": float(np.mean(wide[k])), "p1": float((np.array(wide[k]) <= 0).mean())}
    # Q3
    j = base & (fs.share.notna() & vs.share.notna()).to_numpy(); q3 = {"n": int(j.sum()), "share_rho": float(spearmanr(fs.share[j], vs.share[j])[0]), "eff_rho": float(spearmanr(fs.eff[base], vs.eff[base])[0]), "partial": {}}
    for c in np.unique(np.char.add(side, geom)):
        m = j & (np.char.add(side, geom) == c); A = np.c_[np.ones(m.sum()), rankdata(fs.n[m]), rankdata(fs.eff[m]), rankdata(fs.t[m])]
        e = [v - A @ np.linalg.lstsq(A, v, rcond=None)[0] for v in (rankdata(fs.share[m]), rankdata(vs.share[m]))]; q3["partial"][c] = float(np.corrcoef(*e)[0, 1])
    json.dump({"forward": fwd, "reverse": rev, "Q3": q3}, open(OUT / "filters.json", "w"), indent=1)
    rows = []
    for k in ("F1", "F2", "F3", "F4", "F5", "F6", "T15"):
        r, v = fwd[k], rev[k]; q = r["Q2"]
        rows.append({"filter": k, "passers": r["passers"], "failers": r["failers"], "lift_R": r["Q1_R"]["v"], "p_R": r["Q1_R"]["p2"], "lift_X": r["Q1_X"]["v"], "se_X": r["Q1_X"]["se"], "p_X": r["Q1_X"]["p2"], "X_wo_best": r["Q1_X"]["wo_best"], "X_h1": r["Q1_X"]["h1"], "X_h2": r["Q1_X"]["h2"],
                     "Q2_X": q["X"]["v"] if q["matched"] else np.nan, "Q2_p1": q["X"]["p1"] if q["matched"] else np.nan, "matched": q["matched"], "dt": q.get("dt"), "level_5050": r["Q4"]["5050"]["R"]["v"], "level_p1": r["Q4"]["5050"]["R"]["p1"], "fail_5050": r["Q4"]["fail5050"]["R"]["v"], "rev_X": v["Q1_X"]["v"], "rev_X_wo_best": v["Q1_X"]["wo_best"], "wide_lo5": r["wide_X"]["lo5"]})
    T = pd.DataFrame(rows).round(4); T.to_csv(OUT / "filters.csv", index=False); print(T.T.to_string()); print({k: fwd[k] for k in ("eligible", "base", "base_scored", "Q1_SE_F6_X", "min_detect")}, q3)
