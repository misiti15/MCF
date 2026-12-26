"""B14 skeptic 1, step 3: own trade path from raw bars for every eligible stock, side and quiet slot (frozen exits), so event trades and the same-minute average stock both come from this code. python sk1_t3.py old|new. Educational only - not financial advice."""
import sys, time, warnings; from multiprocessing import Pool
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, sk1_core as K
rg = sys.argv[1]; Z = {k: v for k, v in np.load(K.X / f"arr_{rg}.npz", allow_pickle=True).items() if k in ("days", "sym", "etb", "lab", "base", "atr", "pf", "gap")}; SP = K.spy_state(rg)
def paths(P, u, t, c, side, atr, cent, tier, exit_):
    """stop 0.5 ATR checked first, gap fills at the open; '1R' target and flat at 15:55, or '60m'. t = usable-day rows"""
    o, h, l, cl = (x[u][t] for x in (P.o, P.h, P.l, P.c)); start = c[:, None] + 5; end = (950 if exit_ == "1R" else c[:, None] + 60); inw = (K.CLOCK[None] >= start) & (K.CLOCK[None] <= end) & np.isfinite(cl); e = o[np.arange(len(t)), (c + 5 - 570) // 5]; R = .5 * atr; s = side[:, None].astype(float)
    adverse, favour = np.where(s > 0, l, h), np.where(s > 0, h, l); st, tg = (e - side * R), (e + side * R); hs = inw & (s * (adverse - st[:, None]) <= 0); ht = inw & (s * (favour - tg[:, None]) >= 0) & (exit_ == "1R"); big = 999; first = lambda m: np.where(m.any(1), m.argmax(1), big); a, b = first(hs), first(ht); r = np.arange(len(t))
    kind = np.where((a <= b) & (a < big), 2, np.where(b < a, 1, 0)); op = o[r, np.minimum(a, 77)]; stopfill = np.where(side > 0, np.fmin(st, op), np.fmax(st, op)); lastj = np.where(inw.any(1), 77 - inw[:, ::-1].argmax(1), 0); x = np.where(kind == 2, stopfill, np.where(kind == 1, tg, cl[r, lastj])); x = np.where(inw.any(1), x, e)
    leg = lambda p: cent + p * 1e-4; cost = leg(e) + np.where(kind == 1, 0, leg(x)) + np.where(kind == 2, 2 * cent, 0); cost = tier * cost + e * (1.4e-4 + np.where(kind == 2, 3e-4, 0)); return side * (x - e) / R, cost / R, kind
def f(i):
    t, k = np.nonzero(Z["base"][i] & (Z["lab"] == 0)); 
    if not len(t): return None
    P = K.Px(K.raw(str(Z["sym"][i]), rg), SP["cal"]); out = np.full((3, 2, 2) + Z["lab"].shape, np.nan, "f4"); a, cent, tier = Z["atr"][i, t].astype(float), .01 / Z["pf"][i, t].astype(float), np.where(np.abs(Z["gap"][i, t]) >= .2, 3, 1)
    for q, sd in enumerate((1, -1)):
        if sd == -1 and not Z["etb"][i]: continue
        for x, ex in enumerate(("1R", "60m")):
            for n, v in enumerate(paths(P, SP["use"], t, K.CS[k], np.full(len(t), sd), a, cent, tier, ex)): out[n, x, q, t, k] = v
    return i, out
if __name__ == "__main__":
    t0 = time.time(); e = pd.read_pickle(K.X / f"ev_{rg}.pkl"); e = e[(e.livefilter == 1) & (e.tape == 0)].reset_index(drop=True); G = {n: np.full(len(e), np.nan) for n in ("g", "c", "kind")}; by = e.groupby("i").indices; s = np.zeros((2, 2, 2) + Z["lab"].shape); n = np.zeros((2, 2) + Z["lab"].shape)
    with Pool(4) as p:
        for r in p.imap_unordered(f, range(len(Z["sym"])), chunksize=6):
            if r is None: continue
            i, o = r; ok = np.isfinite(o[0]) & np.isfinite(o[1]); s[0] += np.where(ok, o[0], 0); s[1] += np.where(ok, o[1], 0); n += ok
            if i in by:
                w = by[i]; d = e.iloc[w]; x = (d.ev == "B").astype(int).to_numpy(); q = (d.side == -1).astype(int).to_numpy()
                for j, nm in enumerate(("g", "c", "kind")): G[nm][w] = o[j, x, q, d.t, d.k]
    for nm in G: e[nm] = G[nm]
    e["r"] = e.g - e.c; x = (e.ev == "B").astype(int).to_numpy(); q = (e.side == -1).astype(int).to_numpy(); e["avg_g"] = s[0][x, q, e.t, e.k] / n[x, q, e.t, e.k]; e["avg_c"] = s[1][x, q, e.t, e.k] / n[x, q, e.t, e.k]; e["dif"] = e.r - e.avg_g + e.avg_c; e.to_pickle(K.X / f"t3_{rg}.pkl"); print(rg, len(e), "no price", e.r.isna().sum(), time.time() - t0)
