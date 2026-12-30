"""I5 relative strength, TEST 2 (I3's t2.py with the I5 versions): what relative-strength readings add on top of a Hunch-v2-like model (PREREG.md, T2). 2-year backtest bars.
usage: t2.py r2 | fit | bounce | score | parity
env:   PACK (main pack, END=2026-12-24), T2OUT (scratch, never in git), RES (default ../results), GUESSES (parity only: origin/mcf-data-hunch guesses/*.csv),
       PART / PARTS (optional: this process fits only the folds k with k % PARTS == PART, so two processes can share the months), DRY=1 (code test on a sample pack: rslib.py)
r2      input against input, no outcome: linear R-squared of each of the six removed inputs (meta "no_rs") on the inputs NO-RS keeps in its half. Runs by itself before the first fit.
fit     13 fitted versions, M1 label. Writes T2OUT/{version}_{month}.npy (float32, one value per pack row in idx_{month}.npy); resumable per version.
          FULL            as v2: (GBT + logistic) / 2 on the micro inputs, averaged in logit with the per-ticker logistic on the context inputs
          NO-RS           FULL minus resid_fo, resid1, resid3, xs_z_resid1, m1_resid (context) and resid0 (micro)
          NO-RS-PAIR      NO-RS minus exp1, xs_r0            NO-RS-RANK   NO-RS minus xs_rank1, xs_rank3, xs_rank_fo        (described)
          PLUS            FULL + the 13 rs_* readings in both halves
          PLACEBO         PLUS with the 13 scrambled by whole sessions (I2's method: one swap per fold, seed 0, train within train, test within the test month, no session keeps its own)
          PLUS-WRONGMKT   PLUS with the 13 recomputed by build_rs.wrongmkt from ANOTHER session's SPY / QQQ / median leg (the placebo's session order), own leg kept (described)
          OWN950          FULL + ctl_own950 in both halves (described)
          L-FULL          the logistic parts of FULL only;   L-950 / L-open / L-recent / L-event = L-FULL + that group of readings (meta "t2")
bounce  FULL, NO-RS, PLUS refitted on the first-minute label (files bc_*; NaN where that label does not exist).
score   t2_score.py (paired skills, gate, splits, bounce and tie checks).     The forward check is t2_forward.py.
parity  the pack's inputs through the frozen live model against the real live p_v2 of 12-10..12-24 (input check, as I1).
Educational only - not financial advice."""
import json, os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "4")      # before build_rs is imported (it defaults to 1 thread for its own worker pool); the boosted trees use all 4 cores
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from ielib import Pack, LR, sig, logit, bl, skill, ece, TOD
import rslib as RL
N = 1_000_000; TREES = ["FULL", "NO-RS", "NO-RS-PAIR", "NO-RS-RANK", "PLUS", "OWN950"]; SCR = ["PLACEBO", "PLUS-WRONGMKT"]; LGRP = ["L-950", "L-open", "L-recent", "L-event"]; BOUNCE = ["FULL", "NO-RS", "PLUS"]
FITTED = TREES + SCR + ["L-FULL"] + LGRP; assert len(FITTED) == 13
half2 = lambda a, b: sig((logit(a) + logit(b)) / 2)


def gbt(X, y):
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    return H(max_iter=5 if RL.DRY else 300, learning_rate=.04, max_leaf_nodes=31, min_samples_leaf=50 if RL.DRY else 5000, l2_regularization=1., early_stopping=False, random_state=0).fit(X, y)


def design(pk):
    """column lists of every version: {version: (micro-half inputs, context-half inputs, tree?)} + all columns to load"""
    m = pk.m; mi, cx, VW, T2 = m["micro"], m["ctx"], m["rs_new"], m["t2"]; assert not set(VW + m["rs_ctl"]) & set(mi + cx) and set(T2) == set(FITTED) - {"FULL", "L-FULL"} and set(m["no_rs"]) <= set(mi + cx)
    def cols(d):
        mn = set(d.get("minus", [])); assert mn <= set(mi + cx); pl = d.get("plus", []); return [c for c in mi if c not in mn] + pl, [c for c in cx if c not in mn] + pl
    V = {"FULL": (mi, cx, 1)}; V.update({k: (*cols(T2[k]), 1) for k in TREES[1:]}); V.update({k: (*cols(T2[k]), 0) for k in LGRP})
    assert V["PLUS"][0] == mi + VW and len(V["NO-RS"][0]) + len(V["NO-RS"][1]) == len(mi) + len(cx) - 6 and len(V["NO-RS-PAIR"][0]) + len(V["NO-RS-PAIR"][1]) == len(mi) + len(cx) - 8 and len(V["NO-RS-RANK"][1]) == len(V["NO-RS"][1]) - 3
    return V, list(dict.fromkeys(mi + cx + VW + ["ctl_own950"])), VW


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
    V, allc, VW = design(pk); mi, cx = pk.m["micro"], pk.m["ctx"]; no = pk.m["no_rs"]; v = pk.valid; s = np.sort(np.random.default_rng(0).choice(v, N, replace=False)) if len(v) > N else v; out = []
    for half, cols in (("micro", mi), ("context", cx)):
        keep = [c for c in cols if c not in no]; X = pk.X(keep, s).astype(np.float64); mu = np.nanmean(X, 0); sd = np.nanstd(X, 0); X = np.nan_to_num(np.clip((X - mu) / np.where(sd > 0, sd, 1), -5, 5)); X = np.hstack([X, np.eye(5)[pk.tod(s)]])
        for t in [c for c in cols if c in no]:
            yv = pk.f(t, s).astype(np.float64); k = np.isfinite(yv); b = np.linalg.lstsq(X[k], yv[k], rcond=None)[0]; e = yv[k] - X[k] @ b; out.append(dict(removed_input=t, half=half, kept_inputs=len(keep), rows=int(k.sum()), r2_linear=1 - e.var() / yv[k].var() if yv[k].var() > 0 else np.nan))
    R = pd.DataFrame(out); assert len(R) == 6; R.to_csv(RES / "t2_r2.csv", index=False, float_format="%.6f"); print("linear R-squared of each removed input on the inputs NO-RS keeps in its half (input against input, no outcome):"); print(R.to_string() if not RL.DRY else "ran (DRY)", flush=True)


def run(pk, bounce):
    if not (RES / "t2_r2.csv").exists(): r2(pk)
    from build_rs import wrongmkt
    V, allc, VW = design(pk); ix = {c: j for j, c in enumerate(allc)}; pre = "bc_" if bounce else ""; w = 121 * len(pk.sym); jv = [ix[k] for k in VW]; tmp = OUT / f"tmp_{pre}{os.getpid()}.npy"
    lab = np.where(np.isfinite(pk.skip), (pk.skip > 0).astype(np.float32), np.nan).astype(np.float32) if bounce else pk.y
    names = BOUNCE if bounce else FITTED; part, parts = int(os.environ.get("PART", "0")), int(os.environ.get("PARTS", "1"))
    for kf, (mon, tr, te) in enumerate(pk.folds()):
        todo = [v for v in names if not (OUT / f"{pre}{v}_{mon}.npy").exists()]
        if kf % parts != part or not todo: continue
        t0 = time.time(); base = float(np.nanmean(lab[tr])); assert tr.max() < te.min(); s = sample(tr, lab); te_ok = np.isfinite(lab[te]); t = te[te_ok]
        X, Xt, y = pk.X(allc, s), pk.X(allc, t), lab[s]; T, Tt, g, gt = pk.tod(s), pk.tod(t), pk.s(s), pk.s(t)
        def save(v, p): f = np.full(len(te), np.nan, np.float32); f[te_ok] = p; np.save(tmp, f); os.replace(tmp, OUT / f"{pre}{v}_{mon}.npy")
        np.save(OUT / f"idx_{mon}.npy", te)
        for v in [x for x in V if x in names]:
            if v not in todo and not (v == "FULL" and "L-FULL" in todo): continue
            a, c, tree = V[v]; p, pl = fitver(X, y, T, g, [ix[k] for k in a], [ix[k] for k in c], tree)(Xt, Tt, gt); save(v, p)
            if v == "FULL" and not bounce: save("L-FULL", pl)
            print("  ", pre + v, mon, round(time.time() - t0), "s", flush=True)
        if not bounce and set(SCR) & set(todo):
            rng = np.random.default_rng(0); (ua, sa), (ub, sb) = order(pk, s, rng), order(pk, t, rng); a, c, _ = V["PLUS"]; a, c = [ix[k] for k in a], [ix[k] for k in c]; assert not (sa == ua).any() or len(ua) < 2
            for v in [x for x in SCR if x in todo]:
                if v == "PLACEBO":                                              # the 13 readings of another session at the same bar and name
                    src = lambda rows, u, so: pk.X(VW, so[np.searchsorted(u, pk.dayof(rows))] * w + rows % w); X[:, jv], Xt[:, jv] = src(s, ua, sa), src(t, ub, sb)
                else:                                                           # the 13 readings rebuilt with another session's market leg, own leg kept
                    perm = np.arange(len(pk.dates)); perm[ua] = sa; perm[ub] = sb; W = wrongmkt(pk.d, perm)
                    for k_, r in zip(jv, VW): flat = W[r].reshape(-1); X[:, k_], Xt[:, k_] = flat[s], flat[t]
                    del W
                save(v, fitver(X, y, T, g, a, c, 1)(Xt, Tt, gt)[0]); print("  ", v, mon, round(time.time() - t0), "s", flush=True)
            json.dump(dict(month=mon, train=[int(x) for x in ua], train_src=[int(x) for x in sa], test=[int(x) for x in ub], test_src=[int(x) for x in sb]), open(OUT / f"order_{mon}.json", "w"))
        if not bounce: np.save(OUT / f"tb_{mon}.npy", np.array([lab[tr][pk.ret[1][tr] != 0].mean()]))                              # training up-rate among changed closes (tie check)
        json.dump(dict(month=mon, base=base, train_rows=len(tr), sampled=len(s), test=len(t), train_sessions=len(np.unique(pk.dayof(tr))), test_sessions=len(np.unique(pk.dayof(te)))), open(OUT / f"{pre}meta_{mon}.json", "w"))
        print(pre or "M1", mon, len(tr), len(s), len(t), round(time.time() - t0), "s", flush=True)
    if all((OUT / f"{pre}{v}_{mon}.npy").exists() for v in names for mon, _, _ in pk.folds()): (OUT / ("DONE_bounce" if bounce else "DONE_fit")).write_text("ok")


def live(pk, lo="2026-12-10", hi="2026-12-24"):
    d = pd.concat([pd.read_csv(f, dtype={"date": str}) for f in sorted(Path(os.environ["GUESSES"]).glob("2026-12-*.csv"))]); d = d[(d.date >= lo) & (d.date <= hi) & (d.backfill == 0) & d.p_v2.notna() & d.date.isin(set(pk.dates))]
    di = {x: i for i, x in enumerate(pk.dates)}; si = {x: i for i, x in enumerate(pk.sym)}
    d["row"] = (d.date.map(di) * 121 + d.b - pk.m["g0"]) * len(pk.sym) + d.symbol.map(si); assert d.row.notna().all(); d["row"] = d.row.astype(np.int64); return d.reset_index(drop=True)


def parity(pk):
    from mcf.hunch import v2 as V2
    M = V2.load(); assert M.symbols == pk.sym; d = live(pk); i = d.row.to_numpy(); mi, cx = pk.m["micro"], pk.m["ctx"]; Xm = pk.X(mi, i).astype(float); Xc = np.column_stack([pk.X(cx, i), pk.s(i)]); assert mi == V2.MICRO_FEATURES and cx + ["sym_id"] == V2.CTX_FEATURES
    ok = np.isfinite(pk.c0.reshape(-1)[i]); d["p"] = M.proba(Xm, Xc); d["y"] = pk.y[i]; r = []
    for k, g in [("ALL", d[ok])] + list(d[ok].groupby("date")):
        e = g.p - g.p_v2; q = g[g.y.notna() & g.outcome.notna()]; r.append(dict(date=k, n=len(g), corr=np.corrcoef(g.p, g.p_v2)[0, 1], mad=e.abs().mean(), p99_abs=e.abs().quantile(.99), bias=e.mean(), same_side=((g.p > .5) == (g.p_v2 > .5)).mean(), label_match=(q.y == q.outcome).mean()))
    r = pd.DataFrame(r); r.to_csv(RES / "t2_parity.csv", index=False, float_format="%.5f"); print(r.to_string() if not RL.DRY else "ran (DRY)", "\nrows not in pack:", int((~ok).sum()))


if __name__ == "__main__":
    PACK, OUT, RES = Path(os.environ["PACK"]), Path(os.environ["T2OUT"]), Path(os.environ.get("RES", Path(__file__).parents[1] / "results")); RES.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True, parents=True)
    pk = RL.load(PACK); w = sys.argv[1]
    if w == "parity": parity(pk)
    elif w == "r2": r2(pk)
    elif w in ("fit", "bounce"): run(pk, w == "bounce")
    else: import t2_score; t2_score.score(pk, OUT, RES)
