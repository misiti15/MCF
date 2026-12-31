"""T1 of I9 slope / trend (PREREG.md), part 1: each reading ALONE -> P(next 3-min bar up), walk-forward by month. Source of every number: 2-year backtest bars.
usage: t1.py PACK_DIR RESULTS_DIR SCRATCH_DIR [workers=3]
       PACK_DIR = the full pack of build_slope.py; RESULTS_DIR = where the CSVs go (results/ on the real run, a scratch folder on a dry run); SCRATCH_DIR = predictions (never in git).
       env DRY=1 = code test on the sample pack: labels shuffled within day, made-up folds, "ran (DRY)" printed in place of scores (sl14lib.py). Never a result.
Scored here: 21 of T1's 94 planned configurations (the lists come from the pack's meta.json; the other 73 are in t1_added.py, which runs after this):
  15 readings alone on the M1 label (next close > this close, a tie = no)   Holm over 15 (first step |t| >= 2.96); queue bar t >= 3.73; the 20 x 15 bar printed next to it
   3 reference rows alone (ret5, z10, zopen)                                 counted, outside Holm, cannot make a WEAK
   3 controls alone: ret1 (the last bar), the per-ticker rate (k = 2000), lag1_lr6 (the trend before the last bar)
Model: ielib.Bin1, 20 training-quantile bins, k = 2000 toward the training base rate; s_stack and s_turn as categories; missing = its own cell.
Every row: Brier (primary) and log-loss skill against the training base rate, day-clustered t and 95% CI (ielib.skill), day-and-ticker t, without the best day and without
the top 2 days, best day's share, hit rate next to the majority rate, ECE (20 groups), calibration slope, and the same skill on the sessions to 2026-12-24 (I1-I7 comparison).
Described, same predictions, no new fit, not configurations: 5 time buckets, hindsight SPY day type (terciles cut on the test sessions), 3 name classes; signed / unsigned column;
the 36 described cells (up / down / unchanged share of the next bar by decile of s_lr6, s_emadiff, s_a950, deciles cut on each fold's TRAINING rows, and by cell of s_stack, s_turn);
t1_bins.csv = the fitted table of every reading, bin by bin (calibration view, I1's file).
Writes RESULTS/t1_main.csv, t1_time.csv, t1_daytype.csv, t1_nameclass.csv, t1_bins.csv, t1_cells.csv, t1_counts.csv; SCRATCH/rows.npz, p_<name>_M1.npy, base_M1.npy.
Last line: "configs 21". Educational only - not financial advice."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L, sl14lib as S
K = 2000


def calib(p, y):
    x = np.column_stack([np.ones(len(p)), L.logit(p)]); w = np.array([0., 1.])
    if x[:, 1].std() < 1e-9 or y.std() == 0: return np.nan
    for _ in range(25):
        q_ = L.sig(x @ w); st = np.linalg.solve((x * (q_ * (1 - q_))[:, None]).T @ x, x.T @ (y - q_)); w += st
        if abs(st).max() < 1e-8: break
    return w[1]


def score(p, b0, y, tag, splits=True):
    r = S.paired_row(p, b0, y, day, sy, pk.dates, **tag); k = np.isfinite(y) & np.isfinite(p); p, b0, y, d, tk = p[k], b0[k], y[k], day[k], sy[k]; (B, G), (B0, G0) = L.bl(p, y), L.bl(b0, y)
    r.update(base_oos=y.mean(), hit=((p > .5) == y).mean(), hit_majority=((b0 > .5) == y).mean(), share_guess_up=(p > .5).mean(), ece=L.ece(p, y), ece_base=L.ece(b0, y), calib_slope=calib(p, y), p_sd=p.std()); sp = []
    for nm, z, lab in (SPLITS if splits else ()):
        z = z[k]
        for j, lb in enumerate(lab):
            u = z == j
            if u.sum() < 2: continue
            a, e = L.skill(B[u], B0[u], d[u]), L.skill(G[u], G0[u], d[u]); sp.append(dict(tag, source=S.SRC, split=nm, bucket=lb, brier_skill=a["skill"], lo=a["lo"], hi=a["hi"], t=a["t"], **S.robust((B0 - B)[u], B0[u], d[u], tk[u]), ll_skill=e["skill"], n=a["n"], days=a["days"], wo_best_day=a["wo_best_day"], best_day_share=a["best_day_share"], p_up=y[u].mean(), p_up_model=p[u].mean()))
    return r, sp


def lean(mask, y):
    """realised P(up) in mask minus the overall rate, points, day-clustered"""
    k = np.isfinite(y); m, y_, d = mask[k], y[k], day[k]; D = pk.day.max() + 1; f = lambda u: (np.bincount(d, u * y_, D), np.bincount(d, u, D)); a, n = f(m.astype(float)); A, N = f(np.ones(len(d))); r, R = a.sum() / max(n.sum(), 1), A.sum() / N.sum()
    e = (a - r * n) / max(n.sum(), 1) - (A - R * N) / N.sum(); G = (N > 0).sum(); return 100 * (r - R), 100 * np.sqrt((e ** 2).sum() * G / max(G - 1, 1)), 100 * r, int(n.sum())


def one(v):
    t0 = time.time(); y = Y; yt = y[T0:T1]
    if v == "ticker":
        x = pk.s(V); p, b0 = np.full(T1 - T0, np.nan), np.full(T1 - T0, np.nan); c = None; G = len(pk.sym)
        for _, a, b in F: base = y[a].mean(); t = (np.bincount(x[a], y[a], G) + K * base) / (np.bincount(x[a], minlength=G) + K); s = slice(b.start - T0, b.stop - T0); p[s] = t[x[b]]; b0[s] = base
    else: x = pk.f(v, V); p, b0, c = S.bin1(F, T0, T1, x, y, v in CAT, K)
    r, sp = score(p, b0, yt, dict(variant=v, label="M1", kind=KIND[v], side="unsigned" if v in UNS else ("-" if v == "ticker" else "signed"))); np.save(OUT / f"p_{v}_M1.npy", p.astype(np.float32)); bins = []
    if v == R15[0]: np.save(OUT / "base_M1.npy", b0.astype(np.float32))
    if c is not None:
        xt = x[T0:T1]
        for j in np.unique(c):
            u = c == j; w = np.isfinite(xt[u]); l_, se, pu, n = lean(u, yt)
            bins.append(dict(variant=v, source=S.SRC, bin=int(j), missing=bool(not w.any()), x_mean=float(xt[u][w].mean()) if w.any() else np.nan, n=n, p_up_model=100 * p[u].mean(), p_up_real=pu, lean_pts=l_, lean_se=se, p_down_real=100 * (ret1[u] < 0).mean(), p_tie=100 * (ret1[u] == 0).mean(), mean_next_bp=float(ret1[u].mean())))
    print(f"{v:15s} M1 " + ("ran (DRY)" if S.DRY else f"skill {r['brier_skill']:+.4f}% [{r['lo']:+.4f},{r['hi']:+.4f}] t {r['t']:+.2f} 2way {r['t_day_ticker']:+.2f} ll {r['ll_skill']:+.4f} wo1 {r['wo_best_day']:+.4f} wo2 {r['wo_top2_days']:+.4f} hit {r['hit']:.4f}/{r['hit_majority']:.4f}") + f" {time.time()-t0:.0f}s", flush=True)
    return r, sp, bins


def cells():
    """the 36 described cells: next-bar up / down / unchanged share; deciles cut on each fold's training rows (inputs only), rows with a missing reading left out and counted"""
    code = {}
    for v in ("s_lr6", "s_emadiff", "s_a950"):
        x = pk.f(v, V); c = np.full(T1 - T0, -1)
        for _, a, b in F: B = L.Bin1(10, K).fit(x[a], Y[a]); c[b.start - T0:b.stop - T0] = np.where(np.isfinite(x[b]), np.minimum(B.code(x[b]), 9), -1)
        code[v] = c, [f"decile {j + 1}" for j in range(10)]
    for v in ("s_stack", "s_turn"): x = pk.f(v, V[T0:T1]); code[v] = np.where(np.isfinite(x), x + 1, -1).astype(int), ["-1", "0", "+1"]
    out = []; D = int(day.max()) + 1; up = (ret1 > 0).astype(float); A, N = np.bincount(day, up, D), np.bincount(day, minlength=D); R = A.sum() / N.sum()
    for v, (cd, names) in code.items():
        for j, nm in enumerate(names):
            g = cd == j; n = int(g.sum())
            if n == 0: out.append(dict(reading=v, cell=nm, source=S.SRC, n=0)); continue
            a, m = np.bincount(day[g], up[g], D), np.bincount(day[g], minlength=D); r = a.sum() / n; e = (a - r * m) / n - (A - R * N) / N.sum(); G = int((N > 0).sum()); se = 100 * np.sqrt((e ** 2).sum() * G / max(G - 1, 1))
            out.append(dict(reading=v, cell=nm, source=S.SRC, n=n, days=int((m > 0).sum()), rows_missing_reading=int((cd == -1).sum()), p_up=100 * r, p_down=100 * (ret1[g] < 0).mean(), p_unchanged=100 * (ret1[g] == 0).mean(), lean_pts=100 * (r - R), lean_se=se, lean_t=100 * (r - R) / se if se > 0 else np.nan, mean_bp=float(ret1[g].mean()), note="one of 36 cells"))
    return pd.DataFrame(out)


if __name__ == "__main__":
    PK, RES, OUT = sys.argv[1], S.resdir(sys.argv[2]), Path(sys.argv[3]); NW = int(sys.argv[4]) if len(sys.argv) > 4 else 3; OUT.mkdir(exist_ok=True, parents=True)
    t00 = time.time(); pk = S.load(PK); V = pk.valid; F = S.folds_pos(pk); T0, T1 = F[0][2].start, F[-1][2].stop; it = V[T0:T1]
    R15, CAT, REF, UNS, CTRL = pk.m["sl"], set(pk.m["sl_cat"]), pk.m["sl_ref"], set(pk.m["sl_unsigned"]), ["ret1", "ticker"] + pk.m["sl_ctl"]; assert "ret1" in pk.m["base"] and not set(REF) & set(R15)
    KIND = {**{v: "reading" for v in R15}, **{v: "reference" for v in REF}, **{v: "control" for v in CTRL}}
    day, tod, sy = pk.day[T0:T1], pk.tod(it), pk.s(it); Y = pk.y[V].astype(np.float64); sk = pk.skip[V]; ysk = np.where(np.isfinite(sk), (sk > 0).astype(float), np.nan); ret1 = pk.ret[1][it]
    ud = np.unique(day); _, spy, _ = L.daytype(pk); q = np.quantile(spy[ud], [1 / 3, 2 / 3]); dty = np.digitize(spy, q)[day]; ncl = S.name_class(pk)[sy]; Q300 = float(stats.t.isf(.025 / 300, max(len(ud) - 1, 2)))
    SPLITS = (("time", tod, L.TOD), ("spy_day", dty, ["down third", "middle third", "up third"]), ("name_class", ncl, S.NC))
    print("source:", S.SRC, "bars | rows valid", len(V), "test", T1 - T0, "test sessions", len(ud), "of them to 12-24:", int((pk.dates[ud] <= S.CUT1224).sum()), "| pack", pk.dates[0], "..", pk.dates[-1], len(pk.dates), "sessions | December a full month:", S.full_dec(pk), flush=True)
    print("folds (month, training sessions):", [(m, len(np.unique(pk.day[a]))) for m, a, b in F], "| SPY tercile cuts %", q.round(3), flush=True)
    print("test rows without a first-minute trade", int(np.isnan(ysk[T0:T1]).sum()), "| Holm first step |t| >= 2.96 | queue bar t", S.QBAR, "| 20 x 15 queue bar t", round(Q300, 2), flush=True)
    np.savez(OUT / "rows.npz", idx=it, day=day.astype(np.int16), tod=tod.astype(np.int8), daytype=dty.astype(np.int8), nameclass=ncl.astype(np.int8), y=Y[T0:T1].astype(np.float32), y_skip=ysk[T0:T1].astype(np.float32), dates=pk.dates, dry=S.DRY)
    # input-only counts (no outcome): name-days without a 09:50 anchor, rows missing each reading
    g0 = pk.m["g0"]; p9 = np.load(pk.d / "raw_p950.npy", mmap_mode="r")[ud.min():, g0]; tr0 = np.isfinite(np.load(pk.d / "raw_c.npy", mmap_mode="r")[ud.min():, g0]) & (np.load(pk.d / "raw_filled.npy", mmap_mode="r")[ud.min():, g0] == 0)
    cnt = dict(source=S.SRC, dry=S.DRY, first_session=pk.dates[ud.min()], last_session=pk.dates[ud.max()], test_sessions=len(ud), test_rows=T1 - T0, name_days_traded_0951=int(tr0.sum()), of_them_without_0950_anchor=int((tr0 & ~np.isfinite(p9)).sum()), next_close_unchanged_share=np.nan if S.DRY else float((ret1 == 0).mean()), **{f"missing_{v}": int((~np.isfinite(pk.f(v, it))).sum()) for v in R15 + pk.m["sl_ctl"]})
    pd.DataFrame([cnt]).to_csv(RES / "t1_counts.csv", index=False); print({k: v for k, v in cnt.items() if not k.startswith("missing_") or v}, flush=True)
    with Pool(NW) as pool: O = pool.map(one, R15 + REF + CTRL, chunksize=1)
    M = pd.DataFrame([o[0] for o in O]); M = S.add_holm(M, (M.kind == "reading").to_numpy()); M.to_csv(RES / "t1_main.csv", index=False, float_format="%.6g"); Sp = pd.DataFrame(sum([o[1] for o in O], []))
    for nm, f in (("time", "t1_time.csv"), ("spy_day", "t1_daytype.csv"), ("name_class", "t1_nameclass.csv")): Sp[Sp.split == nm].to_csv(RES / f, index=False, float_format="%.6g")
    pd.DataFrame(sum([o[2] for o in O], [])).to_csv(RES / "t1_bins.csv", index=False, float_format="%.6g"); C = cells(); C.to_csv(RES / "t1_cells.csv", index=False, float_format="%.6g"); assert len(C) == 36
    if S.DRY: print("ran (DRY):", len(M), "rows in t1_main.csv,", len(Sp), "split rows,", len(C), "described cells;", S.DRYMSG)
    else:
        pd.set_option("display.width", 260); print(M[["variant", "kind", "side", "brier_skill", "lo", "hi", "t", "t_day_ticker", "wo_best_day", "wo_top2_days", "best_day_share", "skill_to1224", "t_to1224", "p_holm", "pass_holm", "pass_queue_bar", "pass_queue_bar_20x15"]].round(5).to_string()); print(C.round(3).to_string())
    assert len(M) == 21; print("configs", len(M), "(T1 part 1 of 94: 15 readings + 3 reference rows + 3 controls, alone, M1 label;", S.SRC, "bars) done", round(time.time() - t00), "s")
