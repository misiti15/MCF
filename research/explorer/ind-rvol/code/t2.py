"""I3 relative volume, TEST 2 (I1's t2.py, new readings + PLACEBO): what volume readings add on top of a Hunch-v2-like model (PREREG.md, T2). 2-year backtest bars unless said otherwise.
usage: t2.py parity | fit | bounce | score      env: PACK, T2OUT, GUESSES (origin/mcf-data-hunch guesses/*.csv), RES
fit / bounce write T2OUT/{version}_{month}.npy (float32, one value per pack row in idx_{month}.npy) and are resumable.
bounce = the same models refitted on the first-minute label (files bc_*; NaN where that label does not exist).
Educational only - not financial advice."""
import json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from ielib import Pack, LR, sig, logit, bl, skill, ece, TOD
PACK, OUT, RES = Path(os.environ["PACK"]), Path(os.environ["T2OUT"]), Path(os.environ.get("RES", Path(__file__).parents[1] / "results"))
RES.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True, parents=True)
VW = ["q_cum14", "q_open20", "q_now5", "q_accel", "q_ratio5", "q_surge5", "q_day", "q_trend", "q_sgn", "q_dir", "q_climax", "q_spy", "q_mkt"]
GRP = {"L-level": ["q_cum14", "q_open20", "q_now5", "q_accel"], "L-setup5m": ["q_ratio5", "q_surge5", "q_day", "q_trend"], "L-signed": ["q_sgn", "q_dir", "q_climax"], "L-market": ["q_spy", "q_mkt"]}
OLD = ["vol20", "vol_tod", "xs_rank_vol", "lv_tod", "lv_ew", "m_last_vsh"]; N = 1_000_000
half2 = lambda a, b: sig((logit(a) + logit(b)) / 2)

def gbt(X, y, Xt):
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    m = H(max_iter=300, learning_rate=.04, max_leaf_nodes=31, min_samples_leaf=5000, l2_regularization=1., early_stopping=False, random_state=0).fit(X, y)
    return m.predict_proba(Xt)[:, 1]

def run(pk, bounce):
    mi, cx = pk.m["micro"], pk.m["ctx"]; assert set(VW) == set(pk.m["rvol"]) and not set(VW) & set(mi + cx)
    allc = list(dict.fromkeys(mi + cx + VW)); ix = {c: j for j, c in enumerate(allc)}; pre = "bc_" if bounce else ""
    V = {"FULL": (mi, cx, 1), "NOVOL": ([c for c in mi if c not in OLD], [c for c in cx if c not in OLD], 1), "PLUS": (mi + VW, cx + VW, 1)}
    if not bounce: V.update({k: (mi + g, cx + g, 0) for k, g in GRP.items()})
    def scramble(rows, rng):
        """the 13 readings of another session at the same bar and name; no session keeps its own"""
        w = 121 * len(pk.sym); d = pk.dayof(rows); u = np.unique(d); q = rng.permutation(len(u)); nx = np.empty(len(u), int); nx[q] = np.roll(q, 1); to = u[nx][np.searchsorted(u, d)]; return pk.X(VW, to * w + rows % w)
    lab = np.where(np.isfinite(pk.skip), (pk.skip > 0).astype(np.float32), np.nan).astype(np.float32) if bounce else pk.y
    names = list(V) + ([] if bounce else ["L-FULL", "PLACEBO"])
    for mon, tr, te in pk.folds():
        if all((OUT / f"{pre}{v}_{mon}.npy").exists() for v in names): continue
        t0 = time.time(); base = float(np.nanmean(lab[tr])); assert tr.max() < te.min()
        s = np.sort(np.random.default_rng(0).choice(tr, N, replace=False)) if len(tr) > N else tr
        s = s[np.isfinite(lab[s])]; te_ok = np.isfinite(lab[te]); t = te[te_ok]
        X, Xt, y = pk.X(allc, s), pk.X(allc, t), lab[s]; T, Tt, g, gt, z, zt = pk.tod(s), pk.tod(t), pk.s(s), pk.s(t), np.zeros(len(s), int), np.zeros(len(t), int)
        def save(v, p): f = np.full(len(te), np.nan, np.float32); f[te_ok] = p; np.save(OUT / f"tmp_{pre}.npy", f); os.replace(OUT / f"tmp_{pre}.npy", OUT / f"{pre}{v}_{mon}.npy")
        np.save(OUT / f"idx_{mon}.npy", te)
        for v, (a, c, tree) in V.items():
            a, c = [ix[k] for k in a], [ix[k] for k in c]
            A, At = X[:, a], Xt[:, a]; pl = LR(100., 1).fit(A, y, T, z).prob(At, Tt, zt); pm = (gbt(A, y, At) + pl) / 2 if tree else pl; del A, At
            C = X[:, c]; pc = LR(100., 200).fit(C, y, T, g).prob(Xt[:, c], Tt, gt); del C
            if v == "FULL" and not bounce: save("L-FULL", half2(pl, pc))
            save(v, half2(pm, pc))
        if not bounce:
            rng = np.random.default_rng(0); j = [ix[k] for k in VW]; X[:, j] = scramble(s, rng); Xt[:, j] = scramble(t, rng); a, c = V["PLUS"][:2]; a, c = [ix[k] for k in a], [ix[k] for k in c]
            A, At = X[:, a], Xt[:, a]; pm = (gbt(A, y, At) + LR(100., 1).fit(A, y, T, z).prob(At, Tt, zt)) / 2; del A, At; save("PLACEBO", half2(pm, LR(100., 200).fit(X[:, c], y, T, g).prob(Xt[:, c], Tt, gt)))
            np.save(OUT / f"tb_{mon}.npy", np.array([lab[tr][pk.ret[1][tr] != 0].mean()]))                                        # training up-rate among changed closes (tie check)
        json.dump(dict(month=mon, base=base, train_rows=len(tr), sampled=len(s), test=len(t), train_sessions=len(np.unique(pk.dayof(tr))), test_sessions=len(np.unique(pk.dayof(te)))), open(OUT / f"{pre}meta_{mon}.json", "w"))
        print(pre or "M1", mon, len(tr), len(s), len(t), round(time.time() - t0), "s", flush=True)
    (OUT / ("DONE_bounce" if bounce else "DONE_fit")).write_text("ok")

def live(pk):
    d = pd.concat([pd.read_csv(f, dtype={"date": str}) for f in sorted(Path(os.environ["GUESSES"]).glob("2026-12-*.csv"))]); d = d[(d.date >= "2026-12-10") & (d.date <= "2026-12-24") & (d.backfill == 0) & d.p_v2.notna()]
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
    pk = Pack(PACK); w = sys.argv[1]
    if w == "parity": parity(pk)
    elif w in ("fit", "bounce"): run(pk, w == "bounce")
    else: import t2_score; t2_score.score(pk, live(pk), OUT, RES)
