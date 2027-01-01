"""I14 Bollinger / z-score bands, TEST 2 (I1's t2.py in I12's resumable form, with the I14 versions): what the 15 band readings add on top of a Hunch-v2-like model
(PREREG.md, T2). 2-year backtest bars.
usage: t2.py fit | score | parity
env:   PACK, T2OUT (scratch, never in git), RES (default ../results), GUESSES (parity only: origin/mcf-data-hunch guesses/*.csv),
       PART / PARTS (this process fits only the folds k with k % PARTS == PART, so two one-thread processes share the months),
       STAGES (default "primary,rest"; "bounce" is run ONLY if a primary comparison has its 95% CI above 0, PREREG). Every stage goes through all of this
       process's folds before the next stage starts, so FULL / NOZ / PLUS finish for all 16 months first.
fit     stage "primary" (label M1): FULL, NOZ, PLUS
        stage "rest"    (label M1): PLACEBO, PLUS-OWN
        stage "bounce"  (first-minute label, files bc_*; NaN where that label does not exist): FULL, NOZ, PLUS   [conditional]
          FULL      as v2: (GBT + logistic) / 2 on the micro inputs, averaged in logit with the per-ticker logistic on the context inputs
          NOZ       FULL minus meta "noz" (z10, zopen: v2's own stretch z-scores; both live in the micro half)
          PLUS      FULL + the 15 readings (meta "bb") in both halves
          PLUS-OWN  FULL + the 13 own-stock readings (meta "bb_own": not bb_xs20, bb_spy20) in both halves
          PLACEBO   FULL + 15 scrambled columns, PREREG critic clarification 6: seed 0; ONE random permutation of the pack's sessions per name, the same permutation
                    for all 15 columns of that name, drawn once over all sessions before any fit (values move by bar number b; a source session in which the name
                    has no reading at that bar leaves it missing). Saved to T2OUT/placebo_perm.npy.
        Writes T2OUT/{version}_{month}.npy (float32, one value per pack row in idx_{month}.npy) as each version of each fold finishes; resumable.
score   t2_score.py.     The forward check is t2_forward.py.
parity  the pack's inputs through the frozen live model against the real live p_v2 of 12-10..12-31 (input check, as I1; no outcome compared with any reading).
Settings, 1.0M training rows and seed 0 are I1's. Educational only - not financial advice."""
import json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from ielib import Pack, LR, sig, logit
N = 1_000_000
STAGE = {"primary": ["FULL", "NOZ", "PLUS"], "bounce": ["FULL", "NOZ", "PLUS"], "rest": ["PLACEBO", "PLUS-OWN"]}
FITTED = ["FULL", "NOZ", "PLUS", "PLUS-OWN", "PLACEBO"]; assert len(FITTED) == 5
half2 = lambda a, b: sig((logit(a) + logit(b)) / 2)


def gbt(X, y):
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    return H(max_iter=300, learning_rate=.04, max_leaf_nodes=31, min_samples_leaf=5000, l2_regularization=1., early_stopping=False, random_state=0).fit(X, y)


def design(pk):
    """{version: (micro-half inputs, context-half inputs)}, all columns to load, the 15 readings"""
    m = pk.m; mi, cx, BB, OWN, nz = m["micro"], m["ctx"], m["bb"], m["bb_own"], m["noz"]
    assert len(BB) == 15 and len(OWN) == 13 and set(OWN) <= set(BB) and set(BB) - set(OWN) == {"bb_xs20", "bb_spy20"} and not set(BB) & set(mi + cx) and nz == ["z10", "zopen"] and set(nz) <= set(mi + cx)
    drop = lambda s: ([c for c in mi if c not in s], [c for c in cx if c not in s])
    V = {"FULL": (mi, cx), "NOZ": drop(nz), "PLUS": (mi + BB, cx + BB), "PLUS-OWN": (mi + OWN, cx + OWN)}
    assert len(V["NOZ"][0]) + len(V["NOZ"][1]) == len(mi) + len(cx) - 2
    return V, list(dict.fromkeys(mi + cx + BB)), BB


def sample(tr, lab):
    s = np.sort(np.random.default_rng(0).choice(tr, N, replace=False)) if len(tr) > N else tr; return s[np.isfinite(lab[s])]


def fitver(X, y, T, g, a, c):
    """one version on training rows -> predict(Xt, Tt, gt)"""
    z = np.zeros(len(y), int); A = X[:, a]; lm = LR(100., 1).fit(A, y, T, z); gm = gbt(A, y); del A; lc = LR(100., 200).fit(X[:, c], y, T, g)
    def predict(Xt, Tt, gt):
        At = Xt[:, a]; pl = lm.prob(At, Tt, np.zeros(len(Tt), int)); pm = (gm.predict_proba(At)[:, 1] + pl) / 2; pc = lc.prob(Xt[:, c], Tt, gt); return half2(pm, pc)
    return predict


def placebo_perm(pk):
    """(names, sessions) array: perm[j, d] = the session whose readings name j shows in session d. Seed 0, drawn once, before any fit."""
    f = OUT / "placebo_perm.npy"
    if not f.exists():
        rng = np.random.default_rng(0); P = np.stack([rng.permutation(len(pk.dates)) for _ in pk.sym]).astype(np.int32); tmp = OUT / f"tmp_perm_{os.getpid()}.npy"; np.save(tmp, P); os.replace(tmp, f)
    P = np.load(f); assert P.shape == (len(pk.sym), len(pk.dates)) and (np.sort(P, 1) == np.arange(len(pk.dates))).all()
    Q = np.stack([np.random.default_rng(0).permutation(len(pk.dates))]); assert (P[0] == Q[0]).all(); return P


def run(pk):
    V, allc, BB = design(pk); ix = {c: j for j, c in enumerate(allc)}; w = 121 * len(pk.sym); jv = [ix[k] for k in BB]; part, parts = int(os.environ.get("PART", "0")), int(os.environ.get("PARTS", "1")); tmp = OUT / f"tmp_{os.getpid()}.npy"
    PERM = placebo_perm(pk)
    for stage in os.environ.get("STAGES", "primary,rest").split(","):
        bounce = stage == "bounce"; pre = "bc_" if bounce else ""; names = STAGE[stage]
        lab = np.where(np.isfinite(pk.skip), (pk.skip > 0).astype(np.float32), np.nan).astype(np.float32) if bounce else pk.y
        for kf, (mon, tr, te) in enumerate(pk.folds()):
            todo = [v for v in names if not (OUT / f"{pre}{v}_{mon}.npy").exists()]
            if kf % parts != part or not todo: continue
            t0 = time.time(); base = float(np.nanmean(lab[tr])); assert tr.max() < te.min(); s = sample(tr, lab); te_ok = np.isfinite(lab[te]); t = te[te_ok]
            X, Xt, y = pk.X(allc, s), pk.X(allc, t), lab[s]; T, Tt, g, gt = pk.tod(s), pk.tod(t), pk.s(s), pk.s(t)
            def save(v, p): f = np.full(len(te), np.nan, np.float32); f[te_ok] = p; np.save(tmp, f); os.replace(tmp, OUT / f"{pre}{v}_{mon}.npy")
            if not (OUT / f"idx_{mon}.npy").exists(): np.save(tmp, te); os.replace(tmp, OUT / f"idx_{mon}.npy")
            for v in todo:
                if v == "PLACEBO":                                              # the 15 readings of the name's permuted session at the same bar; X is restored afterwards
                    keep = X[:, jv].copy(), Xt[:, jv].copy(); src = lambda rows: pk.X(BB, PERM[pk.s(rows), pk.dayof(rows)].astype(np.int64) * w + rows % w)
                    X[:, jv], Xt[:, jv] = src(s), src(t); a, c = V["PLUS"]
                else: a, c = V[v]
                p = fitver(X, y, T, g, [ix[k] for k in a], [ix[k] for k in c])(Xt, Tt, gt); save(v, p)
                if v == "PLACEBO": X[:, jv], Xt[:, jv] = keep
                print("  ", pre + v, mon, round(time.time() - t0), "s", flush=True)
            if stage != "rest": json.dump(dict(month=mon, base=base, train_rows=len(tr), sampled=len(s), test=len(t), train_sessions=len(np.unique(pk.dayof(tr))), test_sessions=len(np.unique(pk.dayof(te)))), open(OUT / f"{pre}meta_{mon}.json", "w"))
            print(stage, mon, len(tr), len(s), len(t), round(time.time() - t0), "s", flush=True); del X, Xt
        print("STAGE DONE", stage, "part", part, flush=True)


def live(pk, lo="2026-12-10", hi="2026-12-31"):
    d = pd.concat([pd.read_csv(f, dtype={"date": str}) for f in sorted(Path(os.environ["GUESSES"]).glob("2026-12-*.csv"))]); d = d[(d.date >= lo) & (d.date <= hi) & (d.backfill == 0) & d.p_v2.notna() & d.date.isin(set(pk.dates))]
    di = {x: i for i, x in enumerate(pk.dates)}; si = {x: i for i, x in enumerate(pk.sym)}
    d["row"] = (d.date.map(di) * 121 + d.b - pk.m["g0"]) * len(pk.sym) + d.symbol.map(si); assert d.row.notna().all(); d["row"] = d.row.astype(np.int64); return d.reset_index(drop=True)


def parity(pk):
    from mcf.hunch import v2 as V2
    M = V2.load(); assert M.symbols == pk.sym; d = live(pk); i = d.row.to_numpy(); mi, cx = pk.m["micro"], pk.m["ctx"]; Xm = pk.X(mi, i).astype(float); Xc = np.column_stack([pk.X(cx, i), pk.s(i)]); assert mi == V2.MICRO_FEATURES and cx + ["sym_id"] == V2.CTX_FEATURES
    ok = np.isfinite(pk.c0.reshape(-1)[i]); d["p"] = M.proba(Xm, Xc); d["y"] = pk.y[i]; r = []
    for k, g in [("ALL", d[ok])] + list(d[ok].groupby("date")):
        e = g.p - g.p_v2; q = g[g.y.notna() & g.outcome.notna()]; r.append(dict(date=k, n=len(g), corr=np.corrcoef(g.p, g.p_v2)[0, 1], mad=e.abs().mean(), p99_abs=e.abs().quantile(.99), bias=e.mean(), same_side=((g.p > .5) == (g.p_v2 > .5)).mean(), label_match=(q.y == q.outcome).mean()))
    r = pd.DataFrame(r); r.to_csv(RES / "t2_parity.csv", index=False, float_format="%.5f"); print(r.to_string(), "\nrows not in pack:", int((~ok).sum()))


if __name__ == "__main__":
    PACK, OUT, RES = Path(os.environ["PACK"]), Path(os.environ["T2OUT"]), Path(os.environ.get("RES", Path(__file__).parents[1] / "results")); RES.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True, parents=True)
    pk = Pack(PACK); w = sys.argv[1]
    if w == "parity": parity(pk)
    elif w == "fit": run(pk)
    else: import t2_score; t2_score.score(pk, OUT, RES)
