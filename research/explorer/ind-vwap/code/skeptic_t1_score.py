"""Skeptic T1/T4, step 2: own walk-forward scoring of v_reclaim, v_touch, v_sd on the skeptic's own readings (step 1), and attacks.
No ielib. All [added]. usage: skeptic_t1_score.py SCRATCH RESULTS. 2-year backtest bars. Educational only - not financial advice."""
import json, sys, time; from pathlib import Path; import numpy as np, pandas as pd
S, RES = Path(sys.argv[1]), Path(sys.argv[2]); O = S / "sk1"; m = json.load(open(S / "pack/meta.json")); DT, SY = m["dates"], m["symbols"]; MO = np.array([d[:7] for d in DT]); nd, ns = len(DT), len(SY); t0 = time.time()
A = lambda n: np.load(O / f"{n}.npy"); c, fil, m1c, op = A("c"), A("filled"), A("m1c"), A("o"); s0, s1, s2, s3 = (slice(6 + h, 127 + h) for h in range(4)); at = lambda a, h: a[:, 6 + h:127 + h]
live = (at(fil, 0) == 0) & (at(fil, 1) == 0); V = np.flatnonzero(live.ravel()); D = V // (121 * ns); T = V % ns; B = (V // ns) % 121; C0 = at(c, 0).ravel()[V].astype(np.float64); C1 = at(c, 1).ravel()[V].astype(np.float64)
f = lambda n: at(A(n), 0).ravel()[V]; X = {n: f(n) for n in ("v_reclaim", "v_touch", "rec_lag", "v_sd")}; atr = f("atr"); prev = np.stack([c[:, 5:126].ravel()[V], c[:, 3:124].ravel()[V]]); r1 = np.where(atr > 0, (C0 - prev[0]) / atr, 0); r3 = np.where(atr > 0, (C0 - prev[1]) / atr, 0)
FM, OP = at(m1c, 1).ravel()[V].astype(float), at(op, 1).ravel()[V].astype(float); up = (C1 > C0).astype(float); tie = C1 == C0; bp = np.log(C1 / C0) * 1e4
def later(h):
    a, b = at(c, h).ravel()[V].astype(float), at(fil, h).ravel()[V]; return a, b == 0
Y = {"next bar": up, "next bar, ties dropped": np.where(tie, np.nan, up), "after its first minute": np.where(np.isfinite(FM), C1 > FM, np.nan), "after next open": np.where(np.isfinite(OP), C1 > OP, np.nan)}
C2, k2 = later(2); C3, k3 = later(3); Y["2 bars"] = np.where(k2, C2 > C0, np.nan); Y["3 bars"] = np.where(k3, C3 > C0, np.nan); Y["bar 2 alone"] = np.where(k2, C2 > C1, np.nan); Y["bar 3 alone"] = np.where(k3 & k2, C3 > C2, np.nan)
fold = [(q, max(0, np.flatnonzero(MO == q)[0] - 240), np.flatnonzero(MO == q)[0], np.flatnonzero(MO == q)[-1] + 1) for q in sorted(set(MO)) if q >= "2025-09"]; cut = lambda d: np.searchsorted(D, d); T0 = cut(fold[0][2]); te = slice(T0, None); d_, t_ = D[te], T[te]
def cells(x, tr, kind):
    if kind == "cat": return np.where(np.isfinite(x), x, 9).astype(int) + 1, 11
    e = np.unique(np.quantile(x[tr][np.isfinite(x[tr])], np.arange(1, 20) / 20)); return np.where(np.isfinite(x), np.digitize(x, e), len(e) + 1), len(e) + 2
def wf(parts, y, tick=False, base_parts=None, K=2000):
    """cell table over the product of `parts`, shrunk K rows to the table of base_parts (or the ticker rate / overall rate); returns p and reference p"""
    p, q = np.full(len(V) - T0, np.nan), np.full(len(V) - T0, np.nan)
    for _, a, b, e in fold:
        tr, ts = slice(cut(a), cut(b)), slice(cut(b), cut(e)); rng = slice(cut(a), cut(e)); L = tr.stop - tr.start; loc = slice(0, L); ok = np.isfinite(y[tr]); yt = y[tr][ok]; base = yt.mean(); ref = np.full(rng.stop - rng.start, base)
        def tab(code, n, ref): 
            k = code[loc][ok]; s = np.bincount(k, yt - ref[loc][ok], n) / (np.bincount(k, minlength=n) + K); return ref + s[code]
        if tick: ref = tab(T[rng], ns, ref)
        cc, n = 0, 1
        for x, kd in (base_parts or []): u, w = cells(x[rng], loc, kd); cc = cc * w + u; n *= w
        if base_parts: ref = tab(cc, n, ref)
        for x, kd in parts: u, w = cells(x[rng], loc, kd); cc = cc * w + u; n *= w
        pr = tab(cc, n, ref); o = slice(ts.start - T0, ts.stop - T0); p[o] = pr[L:]; q[o] = ref[L:]
    return p, q
def clus(x, z, g):
    u, k = np.unique(g, return_inverse=True); a, b = np.bincount(k, x), np.bincount(k, z); s = a.sum() / b.sum(); e = a - s * b; G = len(u); return s, e, (e ** 2).sum() * G / (G - 1) / b.sum() ** 2, a, b, u
rows, mon, keep = [], [], {}
def score(nm, lab, p, q, y, extra=None):
    y = y[te]; k = np.isfinite(y); y, p, q, d, t = y[k], p[k], q[k], d_[k], t_[k]; g, z = (q - y) ** 2 - (p - y) ** 2, (q - y) ** 2; s, e, vd, a, b, u = clus(g, z, d); _, _, vt, at_, bt_, ut = clus(g, z, t); vr = (((g - s * z) ** 2).sum()) / z.sum() ** 2
    nw = (e ** 2).sum() + 2 * sum((1 - l / 6) * (e[l:] * e[:-l]).sum() for l in range(1, 6)); i = a.argmax(); top = np.argsort(-at_)[:10]; o10 = np.argsort(-a)[:10]; w = np.setdiff1d(np.arange(len(a)), o10); wt = np.setdiff1d(np.arange(len(at_)), top)
    full = [100 * g[(d >= q0) & (d < q1)].sum() / z[(d >= q0) & (d < q1)].sum() for _, _, q0, q1 in fold]
    r = dict(config=nm, label=lab, skill=100 * s, lo=100 * (s - 1.96 * vd ** .5), hi=100 * (s + 1.96 * vd ** .5), t_day=s / vd ** .5, t_nw5=s * b.sum() / max(nw, 1e-30) ** .5, t_day_and_ticker=s / max(vd + vt - vr, 1e-30) ** .5, best_day_share=a[i] / a.sum(), wo_best_day=100 * (a.sum() - a[i]) / (b.sum() - b[i]), wo_top10_days=100 * a[w].sum() / b[w].sum(), wo_top10_names=100 * at_[wt].sum() / bt_[wt].sum(), names_pos=(at_ > 0).mean(), top_names=" ".join(SY[ut[x]] for x in top[:5]), months_pos15=sum(x > 0 for x in full[:15]), dec=full[15], n=len(y), days=len(u)); rows.append(r | (extra or {}))
    mon.extend(dict(config=nm, label=lab, month=fo[0], skill=x) for fo, x in zip(fold, full)); print(f"{nm:44s}|{lab:24s} {r['skill']:+.4f} [{r['lo']:+.4f},{r['hi']:+.4f}] t {r['t_day']:+.2f} nw {r['t_nw5']:+.2f} 2way {r['t_day_and_ticker']:+.2f} wo1 {r['wo_best_day']:+.4f} wo10d {r['wo_top10_days']:+.4f} wo10n {r['wo_top10_names']:+.4f} names+ {r['names_pos']:.2f} mo {r['months_pos15']}/15 {time.time()-t0:.0f}s", flush=True)
K = {"v_reclaim": "cat", "v_touch": "cat", "v_sd": "q", "rec_lag": "cat"}; print("rows", len(V), "test", len(V) - T0, "days", len(np.unique(d_)), "up", up[te].mean(), "ties", tie[te].mean())
def run(nm, lab, *a, **k): p, q = wf(a[0], Y[lab], **k); score(nm, lab, p, q, Y[lab]); return p, q
for v in ("v_reclaim", "v_touch", "v_sd"):
    for lab in Y: r = run(v, lab, [(X[v], K[v])]); keep[v, lab] = r
for v in ("v_reclaim", "v_touch", "v_sd"):
    run(v + " over ticker rate", "next bar", [(X[v], K[v])], tick=True); run(v + " over ticker rate", "next bar, ties dropped", [(X[v], K[v])], tick=True)
    run(v + " over ret1", "next bar", [(X[v], K[v])], base_parts=[(r1, "q")])
for v in ("v_reclaim", "v_touch"): run(v + " over ret1 x ret3", "next bar", [(X[v], K[v])], base_parts=[(r1, "q"), (r3, "q")])
run("ret1", "next bar", [(r1, "q")]); run("ret1", "after its first minute", [(r1, "q")])
for lab in ("next bar", "after its first minute"): run("reclaim read 1 min before close", lab, [(X["rec_lag"], "cat")])
# placebos: the same out-of-sample tilt (p - base) moved to other days (same name, same bar, same month) or to other names (same day, same bar)
y = up[te]; dn = np.full((nd, 121, ns), np.nan, np.float32); ix = (D[te], B[te], t_); z0 = None; pl = []; rng = np.random.default_rng(5)
for v in ("v_reclaim", "v_touch"):
    p, q = keep[v, "next bar"]; dn[:] = 0; dn[ix] = p - q; z = ((q - y) ** 2).sum(); sk = lambda w: 100 * (2 * w * (y - q) - w * w).sum() / z; real = sk((p - q)); 
    for kind in ("day shuffle", "name shuffle"):
        o = []
        for _ in range(100):
            if kind == "day shuffle": pm = np.arange(nd); [pm.__setitem__(slice(a, b), rng.permutation(np.arange(a, b))) for _, _, a, b in fold]; w = dn[pm[ix[0]], ix[1], ix[2]]
            else: ps = rng.permutation(ns); w = dn[ix[0], ix[1], ps[ix[2]]]
            o.append(sk(w.astype(float)))
        pl.append(dict(config=v, placebo=kind, real=real, mean=np.mean(o), sd=np.std(o), max=np.max(o), share_ge_real=np.mean(np.array(o) >= real), z=(real - np.mean(o)) / np.std(o))); print(pl[-1], flush=True)
pd.DataFrame(pl).to_csv(RES / "skeptic_t1_placebo.csv", index=False, float_format="%.6g")
# where the next-bar move happens, price groups, base-rate drift
de = []; px = C0[te]; bpt, fm = bp[te], np.log(FM[te] / C0[te]) * 1e4; opn = np.log(OP[te] / C0[te]) * 1e4; yF = Y["after its first minute"][te]; k_ = np.isfinite(fm)
def dif(u1, u2, val):
    k = np.isfinite(val); s1, e1 = clus(val[u1 & k], np.ones((u1 & k).sum()), d_[u1 & k]), clus(val[u2 & k], np.ones((u2 & k).sum()), d_[u2 & k]); E = np.zeros(nd); E[s1[5]] += s1[1] / s1[4].sum(); E[e1[5]] -= e1[1] / e1[4].sum(); return s1[0] - e1[0], (s1[0] - e1[0]) / np.sqrt((E ** 2).sum())
for v, hi, lo in (("v_reclaim", lambda x: x == 1, lambda x: x == -1), ("v_touch", lambda x: x == 1, lambda x: x == -1), ("v_sd", lambda x: x > 2, lambda x: x < -2)):
    x = X[v][te]
    for g, u in [("all", np.ones(len(x), bool)), ("price < 20", px < 20), ("20-100", (px >= 20) & (px < 100)), ("price >= 100", px >= 100)]:
        a, b = hi(x) & u, lo(x) & u; r = dict(reading=v, group=g, n_hi=int(a.sum()), n_lo=int(b.sum()))
        for nm, val, sc in (("up_pts", y, 100), ("up_pts_no_ties", np.where(tie[te], np.nan, y), 100), ("move_bp", bpt, 1), ("to_next_open_bp", opn, 1), ("first_minute_bp", fm, 1), ("after_first_minute_bp", bpt - fm, 1), ("up_pts_after_first_minute", yF, 100)): s, t = dif(a, b, val); r[nm], r[nm + "_t"] = s * sc, t
        de.append(r)
E = pd.DataFrame(de); E.to_csv(RES / "skeptic_t1_moves.csv", index=False, float_format="%.6g"); print(E.round(3).T.to_string())
p, q = keep["v_reclaim", "next bar"]; print("level-shift share of v_reclaim gain", 100 * (2 * (p - q).mean() * (y - q).sum()) / ((q - y) ** 2).sum())
# T2 / T4 models rescored on the skeptic's own labels
L = np.full(434 * 121 * ns, -1, np.int64); L[V] = np.arange(len(V)); T2 = S / "t2"; I = [np.load(T2 / f"idx_{fo[0]}.npy") for fo in fold]; j = L[np.concatenate(I)]; print("T2 rows not in mine", int((j < 0).sum()), "mine", len(V) - T0); g = j >= 0
for a, b in (("PLUS", "FULL"), ("FULL", "NOVWAP")):
    pa, pb = (np.concatenate([np.load(T2 / f"{v}_{fo[0]}.npy") for fo in fold]).astype(float) for v in (a, b)); P, Q = np.full(len(V) - T0, np.nan), np.full(len(V) - T0, np.nan); P[j[g] - T0], Q[j[g] - T0] = pa[g], pb[g]
    for lab in ("next bar", "2 bars", "3 bars"): yy = Y[lab].copy(); yy[T0:][~np.isfinite(P)] = np.nan; score(f"{a} over {b} (saved p)", lab, P, Q, yy)
pd.DataFrame(rows).to_csv(RES / "skeptic_t1_scores.csv", index=False, float_format="%.6g"); pd.DataFrame(mon).to_csv(RES / "skeptic_t1_months.csv", index=False, float_format="%.6g"); print("configs", len(rows), "+ placebos", len(pl))
