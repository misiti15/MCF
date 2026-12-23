"""B3 ADDENDUM step (POST HOC): what carries over? 8 FIT ranking measures, ALL eligible specs, deciles inside cells
(side x capped/open exit x context direction) vs VALID R and VALID excess; days resampled jointly, never specs. Reverse time too. 2-year screen.
Educational only - not financial advice.   carry.py <score dir> <results dir>"""
import json
import filters as F
from filters import *

MEAS = ["avg", "t", "eq_t", "wo2", "share", "eff", "x_t", "x_eq_t"]


def stats(sel):
    a = day_stats(N[:, sel], S[:, sel]); b = day_stats(N[:, sel], X[:, sel]); a["x_avg"], a["x_t"], a["x_eq_t"] = b.avg, b.t, b.eq_t
    return a


def decile(v, ok):
    """0..9 inside each cell among ok specs with v defined, else -1 (ties broken by position)."""
    d = np.full(len(v), -1)
    for c in np.unique(cell):
        k = np.flatnonzero(ok & (cell == c) & np.isfinite(v))
        if len(k) >= 50: d[k] = (np.argsort(np.argsort(v[k], kind="stable")) * 10) // len(k)
    return d


def cellw(d, q, n_ok):
    """weights of decile q: mean inside each cell, cells weighted by their eligible specs."""
    w = np.zeros(len(d)); cs = [c for c in np.unique(cell) if ((d >= 0) & (cell == c)).any()]; tot = sum(((d >= 0) & (cell == c)).sum() for c in cs)
    for c in cs:
        k = (d == q) & (cell == c); w[k] = ((d >= 0) & (cell == c)).sum() / tot / k.sum()
    return w


class Boot:
    """per-spec mean R under day draws, kept once for all contrasts. draws: B random, nd leave-one-out, 2 halves, 1 plain."""
    def __init__(s, k, n, dd, W, vals):
        nd = len(dd); h = np.arange(nd) < nd // 2; s.k, s.dd, s.B, s.nd = k, dd, len(W), nd
        s.W = np.vstack([W, 1 - np.eye(nd, dtype=np.float32), h[None], ~h[None], np.ones((1, nd))]).astype(np.float32); a = s.W @ n[k].T; s.g = a > 0; s.m = {}
        for q, v in vals.items(): b = s.W @ v[k].T; s.m[q] = np.where(s.g, b / np.where(s.g, a, 1), 0).astype(np.float32); del b
        s.n, s.v = n, vals

    def __call__(s, w, q):
        w = w[s.k].astype(np.float32); m = s.m[q]; P, Q = np.maximum(w, 0), np.maximum(-w, 0)
        f = lambda m, g: (m @ P) / np.maximum(g @ P, 1e-9) * P.sum() - ((m @ Q) / np.maximum(g @ Q, 1e-9) * Q.sum() if Q.any() else 0)
        o = f(m, s.g); d, lo, h1, h2, v = o[:s.B], o[s.B:s.B + s.nd], o[-3], o[-2], o[-1]; i = lo.argmin()
        return dict(v=float(v), se=float(d.std()), ci=[float(x) for x in np.percentile(d, [2.5, 97.5])], p2=float(min(1, 2 * min((d <= 0).mean(), (d >= 0).mean()))),
                    wo_best=float(lo[i]), best_day=str(s.dd[i]), wo_worst=float(lo.max()), h1=float(h1), h2=float(h2))


def pooled(k, n, s):
    """the group as one book: trades, avg R, day-clustered t, w/o best day, best-day share."""
    a, b = n[k].sum(0)[None], s[k].sum(0)[None]; f = day_stats(a, b).iloc[0]; return {q: float(f[q]) for q in ("n", "days", "avg", "t", "wo1", "wo2", "share")}


def go(sel, out, W, lab):
    fs = stats(sel); el, base, _ = make(fs, sel.sum()); okv = okout(N[:, out]); ok = el & okv
    n, s, x, dd = N[:, out], S[:, out], X[:, out], days[out]; B = Boot(np.flatnonzero(ok), n, dd, W, {"R": s, "X": x})
    os_ = {"R": day_stats(n, s), "X": day_stats(n, x)}; R = {"eligible": int(el.sum()), "scored": int(ok.sum()), "drop_win": float(1 - okv[base].mean()), "drop_lose": float(1 - okv[el & ~base].mean()), "meas": {}}; rows = []
    allw = ok / ok.sum(); R["all"] = {q: B(allw, q) for q in "RX"}
    for m in MEAS:
        v = fs[m].to_numpy(float); d = decile(v, ok); w = cellw(d, 9, ok) - cellw(d, 0, ok); r = {"specs": int((d >= 0).sum()), "top_minus_bottom": {q: B(w, q) for q in "RX"}, "top": {q: B(cellw(d, 9, ok), q) for q in "RX"}, "bottom": {q: B(cellw(d, 0, ok), q) for q in "RX"}}
        r["rho"] = {q: float(np.average([spearmanr(v[(d >= 0) & (cell == c)], os_[q].avg[(d >= 0) & (cell == c)])[0] for c in np.unique(cell[d >= 0])], weights=[((d >= 0) & (cell == c)).sum() for c in np.unique(cell[d >= 0])])) for q in "RX"}
        for c in np.unique(cell[d >= 0]):
            u, l = (d == 9) & (cell == c), (d == 0) & (cell == c); r.setdefault("cells", {})[str(c)] = {q: [B(u / u.sum() - l / l.sum(), q)["v"], B(u / u.sum(), q)["v"]] for q in "RX"} | {"n_top": int(u.sum())}
        for q in range(10):
            g = d == q; cw = cellw(d, q, ok); a, b = B(cw, "R"), B(cw, "X")
            rows.append({"dir": lab, "measure": m, "decile": q + 1, "specs": int(g.sum()), "sel_value": float(np.nanmean(v[g])), "sel_R": float(cw @ np.nan_to_num(fs.avg)), "sel_X": float(cw @ np.nan_to_num(fs.x_avg)), "R": a["v"], "R_se": a["se"], "X": b["v"], "X_se": b["se"], "X_wo_best": b["wo_best"], "share_specs_R_pos": float((os_["R"].avg[g] > 0).mean())})
        R["meas"][m] = r; print(lab, m, r["specs"], {q: {k: (np.round(z, 4) if not isinstance(z, str) else z) for k, z in r["top_minus_bottom"][q].items()} for q in "RX"}, "TOP R %.4f X %.4f" % (r["top"]["R"]["v"], r["top"]["X"]["v"]), {k: round(z, 3) for k, z in r["rho"].items()}, flush=True)
    # winner's curse
    win, los = ok & base, ok & ~base; f = base; wc, cov = q1w(ok, f); R["curse"] = {"winners": int(win.sum()), "losers": int(los.sum()), "cover": float(cov)}
    for g, m in (("win", win), ("lose", los)):
        R["curse"][g] = {"sel_R": float(fs.avg[m].mean()), "sel_X": float(fs.x_avg[m].mean()), "out_R": B(m / m.sum(), "R"), "out_X": B(m / m.sum(), "X"), "out_pos_specs": float((os_["R"].avg[m] > 0).mean()), "pooled_R": pooled(m, n, s), "pooled_X": pooled(m, n, x)}
    R["curse"]["raw_diff"] = {q: B(win / win.sum() - los / los.sum(), q) for q in "RX"}; R["curse"]["cell_diff"] = {q: B(wc, q) for q in "RX"}
    print(lab, json.dumps(R["curse"], indent=0)[:6000], json.dumps(R["all"]))
    return R, rows


if __name__ == "__main__":
    WV, WF = day_draws(VAL.sum(), 2000), day_draws(FIT.sum(), 2000); a, r1 = go(FIT, VAL, WV, "forward"); b, r2 = go(VAL, FIT, WF, "reverse")
    json.dump({"note": "POST HOC, 2-year screen, LR8 R; Educational only - not financial advice", "forward": a, "reverse": b}, open(OUT / "carry.json", "w"), indent=0)
    pd.DataFrame(r1 + r2).round(5).to_csv(OUT / "carry_deciles.csv", index=False)
