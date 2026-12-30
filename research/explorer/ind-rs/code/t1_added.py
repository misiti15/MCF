"""I5 T1, planned (PREREG.md "Relative or just strong?" + the described cells). I1's t1_added.py method (a joint table against the table of the thing it might only repeat).
usage: t1_added.py PACK RESULTS SCRATCH [workers=3]     after t1.py (needs SCRATCH/rows.npz, RESULTS/t1_main.csv); env DRY=1 = code test on a sample pack
1. Own-leg tables, 13 planned configurations: the joint table (20 bins of the reading's OWN leg x the reading's Bin1 cells, shrunk k=2000 to the own-leg bin) against the
   own-leg-only table. Pairs = meta.json "own_leg" (rs_spy950, rs_qqq950, rs_b950, rs_datr950, rs_hilo, rs_div over ctl_own950; rs_open_spy, rs_open_univ, resid_fo over ctl_fo;
   rs_spy1 over ctl_lr1; rs_spy5, rs_accel over ctl_lr5; rs_spy10 over ctl_lr10). resid1 has the over-ret1 table (t1_ret1.py); rs_rank950 is the own move by definition.
   Holm with the family fixed at 15. A gain here is what the MARKET's move adds to the own move: it is printed next to ctl_spy950 alone (t1_main.csv), not as stock selection.
   -> RESULTS/t1_over_ownleg.csv
2. Described, not configurations: next-bar up / down / unchanged share by rs_div cell, rs_hilo cell and rs_spy950 decile (deciles cut on each fold's TRAINING rows), for the
   whole next bar and for the next bar after its first minute: 16 cells x 2 labels = 32 (x 5 time buckets = 160, x 3 day types = 96). A stand-out is "one of N cells".
   -> RESULTS/t1_cells.csv
2-year backtest bars. Educational only - not financial advice."""
import sys; from pathlib import Path; from multiprocessing import Pool; import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L, rslib as RL
pk = RL.load(sys.argv[1]); RES, SCR = Path(sys.argv[2]), Path(sys.argv[3]); V = pk.valid; y = pk.y[V].astype(float); Z = np.load(SCR / "rows.npz"); T0 = np.searchsorted(V, Z["idx"][0]); T1 = T0 + len(Z["idx"]); d = Z["day"].astype(int)
FO = RL.folds_pos(pk); assert FO[0][2].start == T0 and FO[-1][2].stop == T1; OWN, CAT = pk.m["own_leg"], set(pk.m["rs_cat"]); tk = pk.s(V[T0:T1]); assert len(OWN) == 13
def one(v):
    p, p0 = RL.joint(FO, T0, T1, y, pk.f(OWN[v], V), pk.f(v, V), v in CAT); np.save(SCR / f"p_{v}_over_ownleg.npy", p.astype(np.float32)); return RL.paired_row(p, p0, y[T0:T1], d, tk, variant=v, vs=OWN[v] + " alone")
def cells():
    it = V[T0:T1]; r1 = pk.ret[1][it].astype(float); sk = pk.skip[it].astype(float); tod, dty = Z["tod"].astype(int), Z["daytype"].astype(int); code = {}
    for v in ("rs_div", "rs_hilo"): x = pk.f(v, it); code[v] = np.where(np.isfinite(x), x + 1, -1).astype(int), ["-1", "0", "+1"]
    x = pk.f("rs_spy950", V); c = np.full(T1 - T0, -1)
    for _, a, b in FO: B = L.Bin1(10, 2000).fit(x[a], y[a]); cc = B.code(x[b]); c[b.start - T0:b.stop - T0] = np.where(np.isfinite(x[b]), np.minimum(cc, 9), -1)
    code["rs_spy950"] = c, [f"decile {j + 1}" for j in range(10)]; out = []; D = int(d.max()) + 1
    S = [("all", "all", np.ones(T1 - T0, bool))] + [("time", L.TOD[j], tod == j) for j in range(5)] + [("spy_day", n, dty == j) for j, n in enumerate(["down third", "middle third", "up third"])]
    for lab, mv in (("whole next bar", r1), ("next bar after its first minute", sk)):
        ok = np.isfinite(mv); up = (mv > 0).astype(float)
        for sp, bu, u in S:
            u = u & ok; A, N = np.bincount(d[u], up[u], D), np.bincount(d[u], minlength=D); R = A.sum() / max(N.sum(), 1)
            for v, (cd, names) in code.items():
                for j, nm in enumerate(names):
                    g = u & (cd == j); n = int(g.sum())
                    if n == 0: continue
                    a, m = np.bincount(d[g], up[g], D), np.bincount(d[g], minlength=D); r = a.sum() / n; e = (a - r * m) / n - (A - R * N) / N.sum(); G = int((N > 0).sum()); se = 100 * np.sqrt((e ** 2).sum() * G / max(G - 1, 1))
                    out.append(dict(reading=v, cell=nm, label=lab, split=sp, bucket=bu, n=n, days=int((m > 0).sum()), p_up=100 * r, p_down=100 * (mv[g] < 0).mean(), p_unchanged=100 * (mv[g] == 0).mean(), lean_pts=100 * (r - R), lean_se=se, lean_t=100 * (r - R) / se if se > 0 else np.nan, mean_bp=float(mv[g].mean())))
    C = pd.DataFrame(out); C.to_csv(RES / "t1_cells.csv", index=False, float_format="%.6g"); return C
if __name__ == "__main__":
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 3) as P: R = pd.DataFrame(P.map(one, list(OWN), chunksize=1))
    R["p_holm"] = RL.holm(R.p2.to_numpy(), 15); R["pass_holm"] = (R.p_holm < .05) & (R.skill > 0); M = pd.read_csv(RES / "t1_main.csv").query("label == 'M1'").set_index("variant")
    R["own_leg_alone_skill"] = [M.brier_skill[OWN[v]] for v in R.variant]; R["ctl_spy950_alone_skill"] = M.brier_skill["ctl_spy950"]; R.to_csv(RES / "t1_over_ownleg.csv", index=False, float_format="%.6g"); C = cells()
    if RL.DRY: print("ran (DRY):", len(R), "own-leg configs,", len(C), "described cells", C.groupby("split").size().to_dict())
    else: pd.set_option("display.width", 250); print(R.round(5).to_string()); print(C[C.split == "all"].round(3).to_string())
