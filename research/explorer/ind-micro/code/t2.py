"""I12 bar micro-structure, TEST 2 (I5's t2.py with the I12 versions): what bar-shape readings add on top of a Hunch-v2-like model (PREREG.md, T2). 2-year backtest bars.
usage: t2.py r2 | fit | score | parity
env:   PACK, T2OUT (scratch, never in git), RES (default ../results), GUESSES (parity only: origin/mcf-data-hunch guesses/*.csv),
       PART / PARTS (this process fits only the folds k with k % PARTS == PART, so several one-thread processes share the months),
       STAGES (default "primary,bounce,rest": the order of work; every stage goes through all of this process's folds before the next stage starts)
r2      input against input, no outcome: linear R-squared of each removed input (meta "nomicro", "nomicro_wide") on the inputs that version keeps in its half, and of
        each ms_* reading on FULL's inputs (micro half, context half, both). Runs by itself before the first fit.
fit     stage "primary" (label M1): FULL (+ L-FULL = its logistic parts), NOMICRO, PLUS
        stage "bounce"  (first-minute label, files bc_*; NaN where that label does not exist): FULL, NOMICRO, PLUS
        stage "rest"    (label M1): PLACEBO, L-3bar, L-streak, L-pattern, NOMICRO-WIDE
          FULL          as v2: (GBT + logistic) / 2 on the micro inputs, averaged in logit with the per-ticker logistic on the context inputs
          NOMICRO       FULL minus clv0, clv1, body, uwick, lwick, at_hi, at_lo, m_last_clv (micro half) and pressure (context half)
          NOMICRO-WIDE  NOMICRO minus cbv_bp, cbv_z, clvflow5, flow5 (described)
          PLUS          FULL + the 10 ms_* readings in both halves
          PLACEBO       PLUS with the 10 scrambled by whole sessions (I2's method: one swap per fold, seed 0, train within train, test within the test month, no session keeps its own)
          L-FULL        the logistic parts of FULL only;   L-3bar / L-streak / L-pattern = L-FULL + group (b) 4 / (c) 3 / (d) 3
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
STAGE = {"primary": ["FULL", "NOMICRO", "PLUS"], "bounce": ["FULL", "NOMICRO", "PLUS"], "rest": ["L-3bar", "L-streak", "L-pattern", "PLACEBO", "NOMICRO-WIDE"]}
LGRP = {"L-3bar": "ms_b", "L-streak": "ms_c", "L-pattern": "ms_d"}
FITTED = ["FULL", "NOMICRO", "NOMICRO-WIDE", "PLUS", "PLACEBO", "L-FULL", "L-3bar", "L-streak", "L-pattern"]; assert len(FITTED) == 9
half2 = lambda a, b: sig((logit(a) + logit(b)) / 2)


def gbt(X, y):
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    return H(max_iter=300, learning_rate=.04, max_leaf_nodes=31, min_samples_leaf=5000, l2_regularization=1., early_stopping=False, random_state=0).fit(X, y)


def design(pk):
    """{version: (micro-half inputs, context-half inputs, tree?)}, all columns to load, the 10 ms_* readings"""
    m = pk.m; mi, cx, MS = m["micro"], m["ctx"], m["ms"]; assert len(MS) == 10 and not set(MS) & set(mi + cx) and MS == m["ms_b"] + m["ms_c"] + m["ms_d"]
    nm, nw = m["nomicro"], m["nomicro_wide"]; assert len(nm) == 9 and len(nw) == 13 and set(nm) <= set(nw) <= set(mi + cx)
    drop = lambda s: ([c for c in mi if c not in s], [c for c in cx if c not in s])
    V = {"FULL": (mi, cx, 1), "NOMICRO": (*drop(nm), 1), "NOMICRO-WIDE": (*drop(nw), 1), "PLUS": (mi + MS, cx + MS, 1)}; V.update({k: (mi + m[g], cx + m[g], 0) for k, g in LGRP.items()})
    assert len(V["NOMICRO"][0]) == len(mi) - 8 and len(V["NOMICRO"][1]) == len(cx) - 1 and len(V["NOMICRO-WIDE"][0]) + len(V["NOMICRO-WIDE"][1]) == len(mi) + len(cx) - 13
    return V, list(dict.fromkeys(mi + cx + MS)), MS


def sample(tr, lab):
    s = np.sort(np.random.default_rng(0).choice(tr, N, replace=False)) if len(tr) > N else tr; return s[np.isfinite(lab[s])]


def fitver(X, y, T, g, a, c, tree):
    """one version on training rows -> predict(Xt, Tt, gt) returning (p of the version, p of its logistic parts only)"""
    z = np.zeros(len(y), int); A = X[:, a]; lm = LR(100., 1).fit(A, y, T, z); gm = gbt(A, y) if tree else None; del A; lc = LR(100., 200).fit(X[:, c], y, T, g)
    def predict(Xt, Tt, gt):
        At = Xt[:, a]; pl = lm.prob(At, Tt, np.zeros(len(Tt), int)); pm = (gm.predict_proba(At)[:, 1] + pl) / 2 if tree else pl; pc = lc.prob(Xt[:, c], Tt, gt); return half2(pm, pc), half2(pl, pc)
    return predict


def order(pk, rows, rng):
    """the placebo's session order: every session in `rows` gets another session of `rows` (one cycle; no session keeps its own). Returns (sessions, their source sessions)."""
    u = np.unique(pk.dayof(rows)); q = rng.permutation(len(u)); nx = np.empty(len(u), int); nx[q] = np.roll(q, 1); return u, u[nx]


def r2(pk):
    V, allc, MS = design(pk); mi, cx = pk.m["micro"], pk.m["ctx"]; v = pk.valid; s = np.sort(np.random.default_rng(0).choice(v, N, replace=False)) if len(v) > N else v; out = []; tod = np.eye(5)[pk.tod(s)]
    def Z(cols): X = pk.X(cols, s).astype(np.float64); mu = np.nanmean(X, 0); sd = np.nanstd(X, 0); return np.hstack([np.nan_to_num(np.clip((X - mu) / np.where(sd > 0, sd, 1), -5, 5)), tod])
    def one(t, X, **kw):
        yv = pk.f(t, s).astype(np.float64); k = np.isfinite(yv); b = np.linalg.lstsq(X[k], yv[k], rcond=None)[0]; e = yv[k] - X[k] @ b; out.append(dict(input=t, **kw, rows=int(k.sum()), r2_linear=1 - e.var() / yv[k].var() if yv[k].var() > 0 else np.nan))
    for ver in ("NOMICRO", "NOMICRO-WIDE"):
        rem = pk.m["nomicro" if ver == "NOMICRO" else "nomicro_wide"]
        for half, cols, keep in (("micro", mi, V[ver][0]), ("context", cx, V[ver][1])):
            X = Z(keep)
            for t in [c for c in cols if c in rem]: one(t, X, kind="removed input", version=ver, on=f"{half} half kept ({len(keep)})")
    for nm, cols in (("micro half", mi), ("context half", cx), ("both halves", list(dict.fromkeys(mi + cx)))):
        X = Z(cols)
        for t in MS: one(t, X, kind="new reading", version="PLUS", on=f"FULL {nm} ({len(cols)})")
    R = pd.DataFrame(out); R.to_csv(RES / "t2_r2.csv", index=False, float_format="%.6f"); pd.set_option("display.width", 200); print("linear R-squared, input against input, no outcome:"); print(R.to_string(), flush=True)


def run(pk):
    V, allc, MS = design(pk); ix = {c: j for j, c in enumerate(allc)}; w = 121 * len(pk.sym); jv = [ix[k] for k in MS]; part, parts = int(os.environ.get("PART", "0")), int(os.environ.get("PARTS", "1")); tmp = OUT / f"tmp_{os.getpid()}.npy"
    for stage in os.environ.get("STAGES", "primary,bounce,rest").split(","):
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
                if v == "PLACEBO":                                              # the 10 readings of another session at the same bar and name; X is restored afterwards
                    rng = np.random.default_rng(0); (ua, sa), (ub, sb) = order(pk, s, rng), order(pk, t, rng); assert not (sa == ua).any() and not (sb == ub).any(); keep = X[:, jv].copy(), Xt[:, jv].copy()
                    src = lambda rows, u, so: pk.X(MS, so[np.searchsorted(u, pk.dayof(rows))] * w + rows % w); X[:, jv], Xt[:, jv] = src(s, ua, sa), src(t, ub, sb); a, c, tree = V["PLUS"]
                    json.dump(dict(month=mon, train=[int(x) for x in ua], train_src=[int(x) for x in sa], test=[int(x) for x in ub], test_src=[int(x) for x in sb]), open(OUT / f"order_{mon}.json", "w"))
                else: a, c, tree = V[v]
                p, pl = fitver(X, y, T, g, [ix[k] for k in a], [ix[k] for k in c], tree)(Xt, Tt, gt)
                if v == "FULL" and not bounce: save("L-FULL", pl)
                save(v, p)
                if v == "PLACEBO": X[:, jv], Xt[:, jv] = keep
                print("  ", pre + v, mon, round(time.time() - t0), "s", flush=True)
            if stage == "primary": np.save(OUT / f"tb_{mon}.npy", np.array([lab[tr][pk.ret[1][tr] != 0].mean()]))                 # training up-rate among changed closes (tie check companion)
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
    elif w == "r2": r2(pk)
    elif w == "fit": run(pk)
    else: import t2_score; t2_score.score(pk, OUT, RES)
