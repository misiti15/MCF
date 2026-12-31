"""I9 slope / trend, TEST 2: what the slope readings add on top of a Hunch-v2-like model (PREREG.md, T2). Source: 2-year backtest bars (the forward check, t2_forward.py, adds Live guesses).
Educational only - not financial advice.

usage:  t2.py bench                      timing only, on made-up random arrays of the full size (no pack, no data read, nothing scored)
        t2.py parity                     the pack's Hunch inputs through the frozen live v2 against the stored live p_v2 (input check, reads no outcome; 0 configurations)
        t2.py fit                        the 5 pre-registered versions x every month, next-bar label M1 (5 configurations). Resumable per version and month.
        t2.py score                      t2_score.py: gate, paired skills, first-minute and tie scores without a refit (6 configurations), splits, hits, months, T2 side of the verdict
        t2.py safeguard PLUS FULL        CONDITIONAL (PREREG "STRONG safeguard", 2 configurations): only when `score` prints that it is triggered. Refits the two named versions on the
        t2.py safeguard FULL NOSLOPE     first-minute label (files bc_*), I1's method; run `score` again afterwards and it adds the refit rows.
env:    PACK      data pack of build_slope.py (meta.json keys micro, ctx, sl_new, t2, no_slope, no_slope_w)
        T2OUT     scratch dir for predictions (never in git)
        RES       results dir for the CSV tables (default ../results; with DRY=1 it must be given and must lie outside the repo)
        GUESSES   dir of guesses/<date>.csv exported from origin/mcf-data-hunch (parity only here)
        MCF_ROOT  code checkout (default /home/user/MCF)        RSLIB  dir of rslib.py for the day-and-ticker t (default ../../ind-rs/code)
        OMP_NUM_THREADS (default 3: PREREG "trees on 3 threads")        PART / PARTS  optional: this process fits only the folds k with k % PARTS == PART
        DRY=1     CODE TEST ONLY on the small sample pack: made-up month folds, 5 boosting rounds, and every outcome label SHUFFLED WITHIN DAY, so no DRY number means anything.
                  Without DRY=1 the script refuses a pack of fewer than 300 sessions (the sample can never be scored on real labels).

Versions (PREREG table; the column lists come from the pack's meta.json "t2", never typed again):
  FULL       as v2: micro half = mean of (boosted trees, logistic without ticker intercepts); context half = logistic with ticker intercepts; logit mean of the halves
  NOSLOPE    FULL minus ret3, ret5, fo (context) and z10, zopen (micro)
  PLUS       FULL + the 13 new readings in both halves
  PLACEBO    PLUS with the 13 scrambled by whole sessions (I2's method: one swap per fold, seed 0, train within train, test within the test month, no session keeping its own;
             the 13 readings and 200 names stay together). The swap is saved in T2OUT/order_<month>.json.
  NOSLOPE-W  NOSLOPE minus xs_rank3, xs_rank_fo, resid3, resid_fo (described)
Each fit also saves its logistic-only prediction (L-<version>): the PREREG's "logistic parts, no extra fit".
Files: T2OUT/{version}_{month}.npy and L-{version}_{month}.npy (float32, one value per pack row in idx_{month}.npy), meta_{month}.json (training base rates of M1, of the
first-minute label and of M1 among changed closes), DONE_fit. A half whose inputs are the same in two versions (NOSLOPE-W's micro half = NOSLOPE's) is fitted once per month and reused:
the same numbers, less time."""
import json, os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "3")
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(1, os.environ.get("MCF_ROOT", "/home/user/MCF")); sys.path.append(os.environ.get("RSLIB", str(HERE.parents[1] / "ind-rs" / "code")))
from ielib import Pack, LR, sig, logit
DRY = os.environ.get("DRY") == "1"
N = 1_000_000; ROUNDS, LEAF = (5, 50) if DRY else (300, 5000)
VERS = ["FULL", "NOSLOPE", "PLUS", "PLACEBO", "NOSLOPE-W"]; FM_OK = ["FULL", "NOSLOPE", "PLUS"]
DRYNOTE = "*** DRY=1: code test only. Outcome labels are SHUFFLED WITHIN DAY and the folds are made up, so every score is meaningless by construction. No number below is a result. ***"
half2 = lambda a, b: sig((logit(a) + logit(b)) / 2)


def paths(need_out=True):
    """PACK, T2OUT, RES from the environment. A DRY run may never write into the repo's results."""
    pack = Path(os.environ["PACK"]); out = Path(os.environ["T2OUT"]) if need_out else None; res = Path(os.environ.get("RES", HERE.parent / "results")).resolve()
    if DRY: assert "RES" in os.environ and HERE.parents[3] not in res.parents, "DRY=1 needs RES set to a scratch dir outside the repo"
    res.mkdir(exist_ok=True, parents=True)
    if out is not None: out.mkdir(exist_ok=True, parents=True)
    return pack, out, res


def load(pack):
    """ielib.Pack + the I9 lists. DRY: made-up folds on the sample sessions and all outcome arrays shuffled within day (features untouched)."""
    pk = Pack(pack); m = pk.m; nd = len(pk.dates)
    assert all(k in m for k in ("micro", "ctx", "sl", "sl_new", "no_slope", "no_slope_w", "t2")), "not an I9 pack (build_slope.py)"; assert len(m["sl_new"]) == 13 and set(m["t2"]) == set(VERS)
    if DRY:
        assert 5 <= nd <= 60, "DRY=1 is for the small sample pack only"; pk.month = np.array(["2025-08"] * 2 + ["2026-11"] + ["2026-12"] * (nd - 3)); rng = np.random.default_rng(12345); w = 121 * len(pk.sym)
        for d in range(nd):
            v = pk.valid[np.searchsorted(pk.valid, d * w):np.searchsorted(pk.valid, (d + 1) * w)]; q = rng.permutation(v)
            for a in (pk.ret[1], pk.ret[2], pk.ret[3], pk.up[1], pk.up[2], pk.up[3], pk.skip): a[v] = a[q]
        assert pk.y is pk.up[1]; print(DRYNOTE, flush=True)
    else: assert nd >= 300, "fewer than 300 sessions: this is not the full pack. The sample pack runs with DRY=1 only (PREREG blindness)."
    return pk


def gbt(X, y):
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    return H(max_iter=ROUNDS, learning_rate=.04, max_leaf_nodes=31, min_samples_leaf=LEAF, l2_regularization=1., early_stopping=False, random_state=0).fit(X, y)


def design(pk):
    """{version: (micro-half inputs, context-half inputs)}, all columns to load, the 13 new readings"""
    m = pk.m; mi, cx, NEW, T2 = m["micro"], m["ctx"], m["sl_new"], m["t2"]; assert not set(NEW) & set(mi + cx) and set(m["no_slope_w"]) <= set(mi + cx)
    def cols(d):
        mn = set(d.get("minus", [])); assert mn <= set(mi + cx); pl = d.get("plus", []); return [c for c in mi if c not in mn] + pl, [c for c in cx if c not in mn] + pl
    V = {v: cols(T2[v]) for v in VERS}; n = lambda v: len(V[v][0]) + len(V[v][1]); tot = len(mi) + len(cx)
    assert V["FULL"] == (mi, cx) and V["PLUS"] == (mi + NEW, cx + NEW) and V["PLACEBO"] == V["PLUS"] and T2["PLACEBO"].get("scramble") == "whole sessions"
    assert T2["NOSLOPE"]["minus"] == m["no_slope"] == ["ret3", "ret5", "fo", "z10", "zopen"] and n("NOSLOPE") == tot - 5 and T2["NOSLOPE-W"]["minus"] == m["no_slope_w"] and n("NOSLOPE-W") == tot - 9
    return V, list(dict.fromkeys(mi + cx + NEW)), NEW


def fmlabel(pk):
    """first-minute label: next bar's close > the close of its own first minute (tie = no); NaN where it does not exist"""
    return np.where(np.isfinite(pk.skip), (pk.skip > 0).astype(np.float32), np.nan).astype(np.float32)


def sample(tr, lab):
    s = np.sort(np.random.default_rng(0).choice(tr, N, replace=False)) if len(tr) > N else tr; return s[np.isfinite(lab[s])]


def order(pk, rows, rng):
    """the placebo's session order: every session in `rows` gets another session of `rows` (one cycle; no session keeps its own). Returns (sessions, their source sessions)."""
    u = np.unique(pk.dayof(rows)); q = rng.permutation(len(u)); nx = np.empty(len(u), int); nx[q] = np.roll(q, 1); return u, u[nx]


def run(pk, OUT, vers, fm):
    V, allc, NEW = design(pk); ix = {c: j for j, c in enumerate(allc)}; pre = "bc_" if fm else ""; w = 121 * len(pk.sym); jv = [ix[k] for k in NEW]; tmp = OUT / f"tmp_{pre}{os.getpid()}.npy"
    lab = fmlabel(pk) if fm else pk.y; lf = fmlabel(pk); part, parts = int(os.environ.get("PART", "0")), int(os.environ.get("PARTS", "1")); G = len(pk.sym)
    vers = [v for v in VERS if v in vers and v != "PLACEBO"] + [v for v in vers if v == "PLACEBO"]; folds = list(pk.folds()); assert DRY or len(folds) == 16, f"{len(folds)} test months, 16 expected"
    for kf, (mon, tr, te) in enumerate(folds):
        todo = [v for v in vers if not (OUT / f"{pre}{v}_{mon}.npy").exists()]
        if kf % parts != part or not todo: continue
        t0 = time.time(); base = float(np.nanmean(lab[tr])); assert tr.max() < te.min(); s = sample(tr, lab); te_ok = np.isfinite(lab[te]); t = te[te_ok]
        X, Xt, y = pk.X(allc, s), pk.X(allc, t), lab[s]; T, Tt, g, gt, z, zt = pk.tod(s), pk.tod(t), pk.s(s), pk.s(t), np.zeros(len(s), int), np.zeros(len(t), int); cache = {}
        def save(v, p): f = np.full(len(te), np.nan, np.float32); f[te_ok] = p; np.save(tmp, f); os.replace(tmp, OUT / f"{pre}{v}_{mon}.npy")
        def half(kind, cols, scr):
            """one half fitted on the training rows and applied to the test rows; kept per (inputs, scrambled?) so an identical half is fitted once"""
            key = (kind, tuple(cols), scr)
            if key not in cache:
                j = [ix[k] for k in cols]; A, At = X[:, j], Xt[:, j]
                if kind == "m": pl = LR(100., 1).fit(A, y, T, z).prob(At, Tt, zt); cache[key] = ((gbt(A, y).predict_proba(At)[:, 1] + pl) / 2, pl)
                else: pc = LR(100., G).fit(A, y, T, g).prob(At, Tt, gt); cache[key] = (pc, pc)
            return cache[key]
        np.save(tmp, te); os.replace(tmp, OUT / f"idx_{mon}.npy")
        for v in todo:
            t1 = time.time()
            if v == "PLACEBO":                                                  # the 13 readings of another session at the same bar and name (always the last version of the loop)
                rng = np.random.default_rng(0); (ua, sa), (ub, sb) = order(pk, s, rng), order(pk, t, rng); assert len(ua) < 2 or not (sa == ua).any(); assert len(ub) < 2 or not (sb == ub).any()
                src = lambda rows, u, so: pk.X(NEW, so[np.searchsorted(u, pk.dayof(rows))] * w + rows % w); X[:, jv], Xt[:, jv] = src(s, ua, sa), src(t, ub, sb)
                json.dump(dict(month=mon, train=[int(x) for x in ua], train_src=[int(x) for x in sa], test=[int(x) for x in ub], test_src=[int(x) for x in sb]), open(OUT / f"order_{mon}.json", "w"))
            a, c = V[v]; scr = v == "PLACEBO"; (pm, pl), (pc, _) = half("m", a, scr), half("c", c, scr)
            save("L-" + v, half2(pl, pc)); save(v, half2(pm, pc)); print("  ", pre + v, mon, round(time.time() - t1), "s", flush=True)
        json.dump(dict(month=mon, base=base, base_fm=float(np.nanmean(lf[tr])), tb=float(pk.y[tr][pk.ret[1][tr] != 0].mean()), train_rows=len(tr), sampled=len(s), test=len(t),
                       train_sessions=len(np.unique(pk.dayof(tr))), test_sessions=len(np.unique(pk.dayof(te)))), open(OUT / f"{pre}meta_{mon}.json", "w"))
        print(pre or "M1", mon, len(tr), len(s), len(t), round(time.time() - t0), "s", flush=True)
    done = all((OUT / f"{pre}{v}_{mon}.npy").exists() for v in vers for mon, _, _ in folds)
    if done and not fm: (OUT / "DONE_fit").write_text("ok")
    return done


def guesses(GS, lo, hi=None):
    """Live guess rows of origin/mcf-data-hunch (backfill rows out, p_v2 present). DRY: the live outcome is shuffled within the session."""
    d = pd.concat([pd.read_csv(f, dtype={"date": str, "bar_close": str}) for f in sorted(Path(GS).glob("20*.csv")) if f.stem >= lo and (hi is None or f.stem <= hi)]); d = d[(d.backfill == 0) & d.p_v2.notna()].reset_index(drop=True)
    if DRY: rng = np.random.default_rng(54321); d["outcome"] = d.groupby("date").outcome.transform(lambda x: rng.permutation(x.to_numpy()))
    return d


def rows_of(pk, d):
    di = {x: i for i, x in enumerate(pk.dates)}; si = {x: i for i, x in enumerate(pk.sym)}; r = (d.date.map(di) * 121 + d.b - pk.m["g0"]) * len(pk.sym) + d.symbol.map(si); assert r.notna().all(); return r.to_numpy(np.int64)


def parity(pk, RES):
    """input check, no outcome: the pack's 102 Hunch inputs through the frozen live model against the stored live p_v2"""
    from mcf.hunch import v2 as V2
    M = V2.load(); assert M.symbols == pk.sym; d = guesses(os.environ["GUESSES"], "2026-12-10"); d = d[d.date.isin(set(pk.dates)) & (d.b >= pk.m["g0"]) & (d.b <= pk.m["g0"] + 120)].reset_index(drop=True); i = rows_of(pk, d)
    mi, cx = pk.m["micro"], pk.m["ctx"]; assert mi == V2.MICRO_FEATURES and cx + ["sym_id"] == V2.CTX_FEATURES; ok = np.isfinite(pk.c0.reshape(-1)[i]); d, i = d[ok].reset_index(drop=True), i[ok]
    d["p"] = M.proba(pk.X(mi, i).astype(float), np.column_stack([pk.X(cx, i), pk.s(i)])); r = []
    for k, g in [("ALL", d), ("to 12-24", d[d.date <= "2026-12-24"])] + list(d.groupby("date")):
        if len(g) < 2: continue
        e = g.p - g.p_v2; r.append(dict(date=k, n=len(g), corr=np.corrcoef(g.p, g.p_v2)[0, 1], mad=e.abs().mean(), p99_abs=e.abs().quantile(.99), bias=e.mean(), same_side=((g.p > .5) == (g.p_v2 > .5)).mean()))
    r = pd.DataFrame(r); r.to_csv(RES / "t2_parity.csv", index=False, float_format="%.5f"); print("parity of the pack's inputs (2-year backtest bars) through the frozen live v2 against the Live p_v2; no outcome is read:")
    print(r.to_string(), "\nguess rows not in the pack:", int((~ok).sum())); print("CONFIGS scored by this command: 0 (input check)")


def bench():
    """fit time of one month of each version at the real size, on made-up random numbers (labels random): 1.0M training rows, 500k test rows"""
    assert not DRY, "bench uses the real learner settings: run it without DRY"; rng = np.random.default_rng(0); n, nt = N, 500_000; X = rng.standard_normal((n, 72), dtype=np.float32); Xt = rng.standard_normal((nt, 72), dtype=np.float32)
    y = (rng.random(n) < sig(.05 * X[:, 0])).astype(np.float32); T, Tt = rng.integers(0, 5, n), rng.integers(0, 5, nt); g, gt = rng.integers(0, 200, n), rng.integers(0, 200, nt); z, zt = np.zeros(n, int), np.zeros(nt, int); r = {}
    for k in (41, 43, 56):
        t0 = time.time(); m = gbt(X[:, :k], y); m.predict_proba(Xt[:, :k]); a = time.time() - t0; t0 = time.time(); LR(100., 1).fit(X[:, :k], y, T, z).prob(Xt[:, :k], Tt, zt); r["m", k] = (a, time.time() - t0); print(f"micro half, {k} inputs: trees {a:.0f} s, logistic {r['m', k][1]:.0f} s", flush=True)
    for k in (52, 56, 59, 72):
        t0 = time.time(); LR(100., 200).fit(X[:, :k], y, T, g).prob(Xt[:, :k], Tt, gt); r["c", k] = time.time() - t0; print(f"context half, {k} inputs: logistic with ticker intercepts {r['c', k]:.0f} s", flush=True)
    per = {"FULL": sum(r["m", 43]) + r["c", 59], "NOSLOPE": sum(r["m", 41]) + r["c", 56], "PLUS": sum(r["m", 56]) + r["c", 72], "PLACEBO": sum(r["m", 56]) + r["c", 72], "NOSLOPE-W (micro half reused)": r["c", 52]}
    tot = sum(per.values()); print({k: round(v) for k, v in per.items()}); print(f"threads {os.environ['OMP_NUM_THREADS']}: one month of 5 versions about {tot:.0f} s; 16 months about {16 * tot / 60:.0f} min (every month samples 1.0M training rows), plus a few seconds of loading per month. The conditional safeguard (2 versions) is not in this figure.")
    print("CONFIGS scored by this command: 0 (timing on made-up numbers)")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "bench": bench(); sys.exit()
    PACK, OUT, RES = paths(); pk = load(PACK)
    if cmd == "parity": parity(pk, RES)
    elif cmd == "fit":
        done = run(pk, OUT, VERS, False); print("fit complete (DONE_fit written)" if done else "fit NOT complete yet (other PART still to run, or a restart is needed)")
        print("source: 2-year backtest bars. CONFIGS scored by this command: 5 fitted versions (FULL, NOSLOPE, PLUS, PLACEBO, NOSLOPE-W), each x", len(list(pk.folds())), "months; T2 running count 5 of 13 to 15")
    elif cmd == "safeguard":
        pair = sys.argv[2:4]; assert pair in (["PLUS", "FULL"], ["FULL", "NOSLOPE"]), "safeguard PLUS FULL | safeguard FULL NOSLOPE"; assert (OUT / "DONE_fit").exists()
        done = run(pk, OUT, pair, True); (OUT / f"DONE_safeguard_{pair[0]}_{pair[1]}").write_text("ok") if done else None
        print("source: 2-year backtest bars, first-minute label. CONFIGS scored by this command: 2 [conditional, PREREG STRONG safeguard]:", pair, "; T2 running count 15 of 13 to 15 once score and forward have run")
    elif cmd == "score": import t2_score; t2_score.score(pk, OUT, RES)
    else: raise SystemExit(__doc__)
    if DRY: print(DRYNOTE)
