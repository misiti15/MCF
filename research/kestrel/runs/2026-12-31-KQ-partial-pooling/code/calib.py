# Educational only — not financial advice
"""KQ-10 test (e): calibration and positive control on FIT only (analyst C). Null worlds: group labels permuted
within side AND every FIT session's unit-session values multiplied by one random +-1. 500 worlds each: no plant,
+0.05 R, +0.10 R on one random FIT-eligible group. Seed 20261233. Bootstrap inside (e) cut to 400 draws (registered)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kq10_lib as K
from multiprocessing import Pool

P = K.load("adjb"); R = K.load("raw"); fitm = P["dates"] <= K.FIT_END
XP = P["X"][:, fitm]; XR = R["X"][:, fitm]; U = P["U"]; side = U.side.to_numpy()
LAB = {L: U[L].to_numpy() for L in K.LEVELS}

def world(a):
    w, delta = a
    rng = np.random.default_rng([20261233, w])
    perm = np.arange(len(side))
    for s in ("long", "short"):
        ix = np.where(side == s)[0]; perm[ix] = rng.permutation(ix)
    sg = rng.choice([-1.0, 1.0], XP.shape[1])
    xp = XP * sg; xr = XR * sg
    labs = {L: LAB[L][perm] for L in K.LEVELS}
    elig = {}
    for L in K.LEVELS:
        gl, el, nu, ns = K.eligible(xp, labs[L]); elig[L] = list(gl[el])
    planted = None
    if delta:
        allg = [(L, g) for L in K.LEVELS for g in elig[L]]
        planted = allg[rng.integers(len(allg))]
        m = labs[planted[0]] == planted[1]
        xp = xp.copy(); xr = xr.copy(); xp[m] += delta; xr[m] += delta
    n_tests = n_nom = 0; any_full = False; plant_nom = plant_full = False; any_bare = False
    for L in K.LEVELS:
        gl, Y = K.day_series(xp, labs[L]); _, Yr = K.day_series(xr, labs[L])
        cand = []
        for j, g in enumerate(gl):
            if g not in elig[L]:
                continue
            r = K.seven(Y[j]); n_tests += 1
            nom = abs(r["day_t"]) >= r["nominal"]; n_nom += nom
            if planted == (L, g):
                plant_nom = bool(nom)
            c1 = abs(r["day_t"]) >= r["bar"]; any_bare |= bool(c1)
            sgn = 1 if r["mean"] > 0 else -1
            c3 = r["wo_best"] * sgn > 0 and r["wo_top2"] * sgn > 0 and r["best_share"] < 0.5
            c4 = np.nanmean(Yr[j]) * sgn > 0
            if c1 and c3 and c4:
                cand.append((j, g, sgn))
        if cand:
            gb, TH = K.boot_theta(xp, labs[L], side, 400, 20261233 + w)
            for j, g, sgn in cand:
                col = TH[:, list(gb).index(g)]; val = ~np.isnan(col)
                if val.mean() >= 0.9:
                    lo, hi = np.percentile(col[val], [2.5, 97.5])
                    if (lo > 0 and sgn > 0) or (hi < 0 and sgn < 0):
                        any_full = True
                        if planted == (L, g):
                            plant_full = True
    return dict(n_tests=n_tests, n_nom=int(n_nom), any_full=any_full, any_bare=any_bare, plant_nom=plant_nom,
                plant_full=plant_full)

if __name__ == "__main__":
    out = {}
    with Pool(4) as p:
        for name, delta in (("no_plant", 0.0), ("plant_005", 0.05), ("plant_010", 0.10)):
            rs = p.map(world, [(w, delta) for w in range(500)], chunksize=5)
            out[name] = dict(worlds=500, nominal_false_alarm=sum(r["n_nom"] for r in rs) / sum(r["n_tests"] for r in rs),
                             any_full_rule_b=float(np.mean([r["any_full"] for r in rs])),
                             any_bare_bar=float(np.mean([r["any_bare"] for r in rs])),
                             plant_seen_nominal=float(np.mean([r["plant_nom"] for r in rs])),
                             plant_seen_rule_b=float(np.mean([r["plant_full"] for r in rs])))
            print(name, out[name], flush=True)
    out["e1_met"] = bool(0.02 <= out["no_plant"]["nominal_false_alarm"] <= 0.08)
    out["e2_met"] = bool(out["no_plant"]["any_full_rule_b"] <= 0.10)
    json.dump(out, open(os.path.join(K.HERE, "..", "results", "calib_e.json"), "w"), indent=1)
