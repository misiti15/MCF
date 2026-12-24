"""B3 task 3 (POST HOC): rescore specs eligible in either window with a cost / composition split, per spec and day:
 So,Co opposite side on the same rows and its control; K,Kc full cost in R of the trade and of its control; E mean entry cost;
 CE,CA control matched also on entry-cost decile / ATR% decile (same date, minute, floor); n20 trades whose CE cell has < 20 names.
Educational only - not financial advice.   carry_decomp_score.py <score dir> <scratch dir>"""
import pickle, sys, time
from multiprocessing import get_context
from common import *
import score as Q
D, T = Path(sys.argv[1]), Path(sys.argv[2]); P = Panel(); ND = P.n_days; G = Q.G; UP = {"t05s1": .5, "t1s1": 1., "t1s05": 1., "t05s05": .5}
F = ("Co", "K", "Kc", "So", "E", "CE", "CA", "n20")


def cost(side, g, r0, idx):
    """full cost in R: entry (+ timed exit) (+ 2c on stops) x tier + LR8 top-up. Trailing exits after +1R are charged as timed exits (2c short)."""
    ec, xc, two, bp = G["ec"][idx], G["xc"][idx], G["two"][idx], G["bp"][idx]
    stop = r0 <= -STOP[g] * 1.0; win = np.zeros(r0.shape, bool) if g not in UP else np.abs(r0 - (UP[g] - ec)) < .004
    l8 = np.ones(r0.shape, bool) if g == "holdtr" else stop
    return ec + np.where(win, 0, xc) + np.where(stop, two, 0) + ((1.4 if side == "short" else .2) + 3. * l8) / bp


def control(a):
    side, g = a; r0 = np.asarray(P.a[f"r_{side}_{g}"], np.float32); r = P.r(side, g); ok = np.isfinite(r); k = cost(side, g, r0, slice(None)); out = {}
    for fi, f in enumerate(ADV_FLOORS):
        m = np.flatnonzero(ok & (G["adv"] >= f)); s = G["slot"][m]; n = np.bincount(s, minlength=ND * 63); v = r[m]
        with np.errstate(all="ignore"):
            o = {"C": (np.bincount(s, v, minlength=ND * 63) / n).astype(np.float32), "Kc": (np.bincount(s, k[m], minlength=ND * 63) / n).astype(np.float32)}
            for z in ("e", "a"):
                b = s.astype(np.int64) * 10 + G["b" + z][fi][m]; nb = np.bincount(b, minlength=ND * 630); o["C" + z] = (np.bincount(b, v, minlength=ND * 630) / nb).astype(np.float32); o["n" + z] = nb.astype(np.int32) if z == "e" else None
        out[(side, g, f)] = o
    return out


def task(a):
    win, specs = a; lo, hi = WINDOWS[win]; rows = np.flatnonzero((G["tod"] >= lo) & (G["tod"] <= hi)).astype(np.int32); need = {}
    for _, s in specs:
        for c in s.conds: need.setdefault(c[0], set()).add((c[1], c[2]))
    M = {}
    for k, cs in need.items():
        v = P.a[k][rows]; v = v if k in CONTEXT else v.astype(np.float32)
        for op, x in cs: M[(k, op, x)] = np.packbits(SC._cmp(v, op, np.float16(x) if k in CONTEXT else np.float32(np.float16(x))))
    A = {f: np.packbits(G["adv"][rows] >= f) for f in ADV_FLOORS}; sdw, out = P.sd[rows], []
    for i, s in specs:
        m = A[s.min_adv].copy()
        for c in s.conds: m &= M[(c[0], c[1], c[2])]
        j = np.flatnonzero(np.unpackbits(m, count=len(rows)))
        if len(j): q = sdw[j]; j = j[np.r_[True, q[1:] != q[:-1]]]
        idx = rows[j]; r0 = np.asarray(P.a[f"r_{s.side}_{s.geom}"][idx], np.float32); ok = np.isfinite(r0); idx, r0 = idx[ok], r0[ok]
        d, sl = P.day[idx], G["slot"][idx]; os_ = "short" if s.side == "long" else "long"; c, co = G[(s.side, s.geom, s.min_adv)], G[(os_, s.geom, s.min_adv)]; fi = ADV_FLOORS.index(s.min_adv)
        be = sl.astype(np.int64) * 10 + G["be"][fi][idx]; ba = sl.astype(np.int64) * 10 + G["ba"][fi][idx]
        V = (co["C"][sl], cost(s.side, s.geom, r0, idx), c["Kc"][sl], np.nan_to_num(P.r(os_, s.geom, idx)), G["ec"][idx], c["Ce"][be], c["Ca"][ba], c["ne"][be] < 20)
        out.append((i, np.bincount(d, minlength=ND), np.stack([np.bincount(d, v.astype(np.float64), minlength=ND) for v in V]).astype(np.float32)))
    return out


if __name__ == "__main__":
    t0 = time.time(); specs = [(sd, Spec(**{k: (tuple(map(tuple, v)) if k == "conds" else v) for k, v in c.items()})) for sd, c, *_ in pickle.load(open(D / "specs.pkl", "rb"))]
    z = np.load(D / "days.npz"); N0 = z["N"]; nn = [N0[:, m] for m in (P.fit, P.valid)]
    el = np.zeros(len(specs), bool)
    for n in nn: s = n.sum(1); el |= (s >= 60) & ((n > 0).sum(1) >= 20) & (s >= n.shape[1]) & (s <= 40 * n.shape[1])
    ids = np.flatnonzero(el); print("specs", len(ids), flush=True)
    G["tod"] = np.asarray(P.a["tod"]); G["adv"] = np.asarray(P.a["adv20"]); G["slot"] = np.asarray(P.day, np.int32) * 63 + P.bar()
    px = np.load(T / "px.npy"); atr = np.asarray(P.a["atr_d_pct"], np.float32); Rd = np.maximum(.0025 * atr * px, 1e-4); tier = np.where((np.abs(np.asarray(P.a["gap"], np.float32)) >= 20) | (px < 5), 3, 1).astype(np.float32)
    G["xc"] = (tier * (.01 + px * 1e-4) / Rd).astype(np.float32); G["ec"] = G["xc"] * np.where(G["tod"] < 1030, 1.4, 1.).astype(np.float32); G["two"] = (tier * .02 / Rd).astype(np.float32); G["bp"] = 25 * atr
    for k, v in (("be", G["ec"]), ("ba", atr)):
        G[k] = [np.searchsorted(np.quantile(v[G["adv"] >= f][::50], np.arange(.1, 1, .1)), v).astype(np.int8) for f in ADV_FLOORS]
    del px, atr, Rd, tier; print("setup", f"{time.time()-t0:.0f}s", flush=True)
    with get_context("fork").Pool(2, maxtasksperchild=2) as p:
        for o in p.imap_unordered(control, [(s, g) for s in SIDES for g in GEOMS]): G.update(o)
    print("controls", f"{time.time()-t0:.0f}s", flush=True)
    by = {w: [(i, specs[i][1]) for i in ids if specs[i][1].window == w] for w in WINDOWS}; tasks = [(w, q[k:k + 500]) for w, q in by.items() for k in range(0, len(q), 500)]
    pos = {i: j for j, i in enumerate(ids)}; R = np.zeros((len(F), len(ids), ND), np.float32)
    with get_context("fork").Pool(2, maxtasksperchild=4) as p:
        for k, o in enumerate(p.imap_unordered(task, tasks)):
            for i, n, V in o:
                assert np.array_equal(n[P.keep], N0[i][P.keep]); R[:, pos[i]] = V
            if k % 6 == 0: print(k + 1, "/", len(tasks), f"{time.time()-t0:.0f}s", flush=True)
    R[:, :, ~P.keep] = 0; print("nan", {f: int(np.isnan(R[j]).sum()) for j, f in enumerate(F)})
    np.savez(T / "decomp.npz", ids=ids, **{f: R[j] for j, f in enumerate(F)}); print("done", f"{time.time()-t0:.0f}s")
