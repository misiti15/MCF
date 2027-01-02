# Educational only — not financial advice
"""KQ-10 FIT-side pass: (a) with three placebos, (b) group verdicts, FIT predictions for (c). Reads FIT sessions only
(2026-10-06..12-01). Writes results/fit_frozen.json, which is hashed and committed BEFORE any HOLDOUT R is aggregated."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kq10_lib as K
from multiprocessing import Pool

def fit_side(score, cut="all", drop_date=None, nperm=1000, ndraw=2000, shift=0.0, light=False):
    P = K.load(score, cut); fitm = P["dates"] <= K.FIT_END
    if drop_date:
        fitm &= P["dates"] != drop_date
    X = P["X"][:, fitm]; U = P["U"]; side = U.side.to_numpy()
    m, v, D, keep = K.stage1(X)
    out = {"score": score, "cut": cut, "fit_sessions": int(fitm.sum()), "units": int(keep.sum()),
           "unit_sessions": int((~np.isnan(X)).sum()), "levels": {}}
    rng = np.random.default_rng(K.SEED)
    # P_grand per side
    out["P_grand"] = {s: float(np.nanmean(np.nanmean(X[side == s], 0))) for s in ("long", "short")}
    for L in K.LEVELS:
        lab = U[L].to_numpy()
        f0 = K.fit(m[keep], v[keep], lab[keep], side[keep], "M0"); f1 = K.fit(m[keep], v[keep], lab[keep], side[keep], "M1")
        o = {"M0_tau": f0["tau"], "M0_omega": f0["omega"], "M1_tau": f1["tau"], "M1_omega": f1["omega"]}
        gl, el, nu, ns = K.eligible(X, lab)
        _, Y = K.day_series(X, lab)
        th = dict(zip(f0["groups"], f0["theta"])); yb = dict(zip(f0["groups"], f0["ybar"]))
        o["groups"] = {g: dict(units=int(nu[j]), fit_eligible=bool(el[j]), theta=float(th.get(g, np.nan)),
                               ybar_w=float(yb.get(g, np.nan)), lots=int(np.nansum(P["NL"][:, fitm][lab == g])),
                               **K.seven(Y[j])) for j, g in enumerate(gl)}
        if not light:
            # (a) three placebos on M1 tau^2
            real = f1["tau"] ** 2 if f1["tau"] >= K.TAU0 else 0.0
            def tau2(mm, vv, ll, kk):
                t = K.fit(mm[kk], vv[kk], ll[kk], side[kk], "M1", starts=K.STARTS[:3])["tau"]
                return t * t if t >= K.TAU0 else 0.0
            cnt = {"label": 0, "flip": 0, "label_gen": 0}
            isg = U.is_gen.to_numpy()
            for _ in range(nperm):
                pl = lab.copy()
                for s in ("long", "short"):
                    ix = np.where(side == s)[0]; pl[ix] = lab[rng.permutation(ix)]
                cnt["label"] += tau2(m, v, pl, keep) >= real
                pl = lab.copy()
                for s in ("long", "short"):
                    for gflag in (0, 1):
                        ix = np.where((side == s) & (isg == gflag))[0]; pl[ix] = lab[rng.permutation(ix)]
                cnt["label_gen"] += tau2(m, v, pl, keep) >= real
                sg = rng.choice([-1.0, 1.0], X.shape[1]); mf, vf, Df, kf = K.stage1(X * sg)
                cnt["flip"] += tau2(mf, vf, lab, kf) >= real
            o["a_p"] = {k: (1.0 if real == 0 else (1 + c) / (nperm + 1)) for k, c in cnt.items()}
            o["a_cleared"] = bool(all(p <= 0.0167 for p in o["a_p"].values()))
            # (b) cond 2: whole-session bootstrap interval of theta
            gb, TH = K.boot_theta(X, lab, side, ndraw, K.SEED, shift)
            for j, g in enumerate(gb):
                col = TH[:, j]; val = ~np.isnan(col)
                o["groups"][g]["boot_valid"] = float(val.mean())
                if val.mean() >= 0.9:
                    o["groups"][g]["theta_ci"] = [float(np.percentile(col[val], 2.5)), float(np.percentile(col[val], 97.5))]
            # penalised tau where tau^2 = 0 (S8, never a bar)
            if f0["tau"] < K.TAU0:
                o["M0_tau_penalised"] = K.fit(m[keep], v[keep], lab[keep], side[keep], "M0", penal=True)["tau"]
            if f1["tau"] < K.TAU0:
                o["M1_tau_penalised"] = K.fit(m[keep], v[keep], lab[keep], side[keep], "M1", penal=True)["tau"]
        out["levels"][L] = o
    return out

def job(a):
    return a[0], fit_side(*a[1:])

if __name__ == "__main__":
    t0 = time.time()
    jobs = [("primary", "adjb"), ("raw", "raw"), ("S1_arena", "adjb", "arena"), ("S1_arena_raw", "raw", "arena"),
            ("S4_no1125", "adjb", "all", "2026-11-25"), ("S4_no1125_raw", "raw", "all", "2026-11-25"),
            ("S10_adj1", "adj1", "all", None, 0, 0, 0.0, True)]
    with Pool(4) as p:
        res = dict(p.map(job, jobs))
    # (b) verdicts on the primary score, raw sign from the raw fit (conditions 1-4, A1.1 bar)
    for key, rawkey in (("primary", "raw"), ("S1_arena", "S1_arena_raw"), ("S4_no1125", "S4_no1125_raw")):
        for L in K.LEVELS:
            for g, r in res[key]["levels"][L]["groups"].items():
                if not r.get("fit_eligible") or "day_t" not in r:
                    continue
                rr = res[rawkey]["levels"][L]["groups"].get(g, {})
                ci = r.get("theta_ci")
                c1 = abs(r["day_t"]) >= r["bar"]
                c2 = bool(ci) and ((ci[0] > 0 and r["mean"] > 0) or (ci[1] < 0 and r["mean"] < 0))
                sg = 1 if r["mean"] > 0 else -1
                c3 = r["wo_best"] * sg > 0 and r["wo_top2"] * sg > 0 and r["best_share"] < 0.5
                c4 = rr.get("mean", 0) * sg > 0
                r["b"] = dict(c1=bool(c1), c2=bool(c2), c3=bool(c3), c4=bool(c4), flag=bool(c1 and c2 and c3 and c4),
                              nominal=bool(abs(r["day_t"]) >= r["nominal"]))
    os.makedirs(os.path.join(K.HERE, "..", "results"), exist_ok=True)
    json.dump(res, open(os.path.join(K.HERE, "..", "results", "fit_frozen.json"), "w"), indent=1, default=float)
    print("seconds", round(time.time() - t0))
    for key in ("primary", "raw"):
        for L in K.LEVELS:
            o = res[key]["levels"][L]
            ne = sum(1 for r in o["groups"].values() if r.get("fit_eligible"))
            print(key, L, "M0 tau %.4f om %.4f | M1 tau %.4f" % (o["M0_tau"], o["M0_omega"], o["M1_tau"]), "a_p", o.get("a_p"), "elig", ne,
                  "flags", [g for g, r in o["groups"].items() if r.get("b", {}).get("flag")],
                  "nominal", [g for g, r in o["groups"].items() if r.get("b", {}).get("nominal")])
