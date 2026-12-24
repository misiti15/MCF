"""B3 step 1: score the 36,000 random specs. Writes per-spec per-day N, S (LR8 R) and C (same-minute mean, LR8).
Educational only - not financial advice.   score.py <out dir>"""
import json, pickle, sys, time
from multiprocessing import get_context
import numpy as np, pandas as pd
from common import *

OUT = Path(sys.argv[1]); P = Panel(); ND = P.n_days; G = {}


def control(args):
    side, g = args                                                             # mean over all names above each floor
    r = P.r(side, g); ok = np.isfinite(r); slot = G["slot"]; adv = G["adv"]; out = {}
    for a in ADV_FLOORS:
        m = ok & (adv >= a); n = np.bincount(slot[m], minlength=ND * 63)
        with np.errstate(all="ignore"):
            out[(side, g, a)] = (np.bincount(slot[m], r[m].astype(np.float64), minlength=ND * 63) / n).astype(np.float32)
    return out


def task(a):
    win, specs = a
    lo, hi = WINDOWS[win]; tod = G["tod"]
    rows = np.flatnonzero((tod >= lo) & (tod <= hi)).astype(np.int32)
    need = {}
    for _, s in specs:
        for c in s.conds: need.setdefault(c[0], set()).add((c[1], c[2]))
    M = {}
    for k, cs in need.items():
        v = P.a[k][rows]; v = v if k in CONTEXT else v.astype(np.float32)
        for op, x in cs:
            M[(k, op, x)] = np.packbits(SC._cmp(v, op, np.float16(x) if k in CONTEXT else np.float32(np.float16(x))))
    A = {f: np.packbits(G["adv"][rows] >= f) for f in ADV_FLOORS}
    sdw, out = P.sd[rows], []
    for i, s in specs:
        m = A[s.min_adv].copy()
        for c in s.conds: m &= M[(c[0], c[1], c[2])]
        j = np.flatnonzero(np.unpackbits(m, count=len(rows)))
        if len(j):
            q = sdw[j]; j = j[np.r_[True, q[1:] != q[:-1]]]
        idx = rows[j]; r = P.r(s.side, s.geom, idx).astype(np.float64); ok = np.isfinite(r); idx, r = idx[ok], r[ok]
        d = P.day[idx]; c = G[(s.side, s.geom, s.min_adv)][G["slot"][idx]]
        out.append((i, np.bincount(d, minlength=ND).astype(np.int32), np.bincount(d, r, minlength=ND).astype(np.float32),
                    np.bincount(d, c, minlength=ND).astype(np.float32)))
    return out


if __name__ == "__main__":
    t0 = time.time(); OUT.mkdir(exist_ok=True); H = Path(__file__).resolve().parents[3]
    pool = set(pd.read_csv(H / "gen_pool_1222" / "pool.csv").spec_key)
    from mcf.research.generator import apply as AP
    specs = draw(P, pool, AP.registry_keys()); print("drawn", len(specs), f"{time.time()-t0:.0f}s", flush=True)
    G["tod"] = np.asarray(P.a["tod"]); G["adv"] = np.asarray(P.a["adv20"])
    G["slot"] = np.asarray(P.day, np.int32) * 63 + P.bar()
    with get_context("fork").Pool(3) as p:
        for o in p.imap_unordered(control, [(s, g) for s in SIDES for g in GEOMS]): G.update(o)
    print("controls", f"{time.time()-t0:.0f}s", flush=True)
    assert (np.diff(P.sd) >= 0).all() and G["slot"].max() < ND * 63 and P.bar().min() == 0
    for i in range(0, len(specs), 900):                                         # parity with the generator's own screen
        s = specs[i][1]; o = task((s.window, [(i, s)]))[0]; ix = SC.first_rows(P.sd, SC.spec_mask_idx(P, s))
        ix = ix[np.isfinite(P.r(s.side, s.geom, ix))]; assert np.array_equal(o[1], np.bincount(P.day[ix], minlength=ND)), i
    print("parity ok", f"{time.time()-t0:.0f}s", flush=True)
    by = {w: [(i, s) for i, (_, s) in enumerate(specs) if s.window == w] for w in WINDOWS}
    tasks = [(w, q[k:k + 700]) for w, q in by.items() for k in range(0, len(q), 700)]
    N, S, C = (np.zeros((len(specs), ND), t) for t in (np.int32, np.float32, np.float32))
    with get_context("fork").Pool(3, maxtasksperchild=2) as p:
        for k, o in enumerate(p.imap_unordered(task, tasks)):
            for i, n, s, c in o: N[i], S[i], C[i] = n, s, c
            print(k + 1, "/", len(tasks), f"{time.time()-t0:.0f}s", flush=True)
    for m in (N, S, C): m[:, ~P.keep] = 0                                       # excluded days
    np.savez(OUT / "days.npz", N=N, S=S, C=C, days=P.days.astype("U10"), keep=P.keep)
    pickle.dump([(sd, s.canon(), s.key(), s.family(), s.geom) for sd, s in specs], open(OUT / "specs.pkl", "wb"))
    print("done", f"{time.time()-t0:.0f}s")
