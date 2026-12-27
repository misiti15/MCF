"""B17 skeptic 3 (POST HOC): does 'the price part of a wider stop is about zero' hold for tighter / wider stops and other exits? python sk3_paths.py old|new ; `report`. env B16_DATA.
Stops 0.10 0.15 0.25 0.5 1.0 1.5 2.0 none; exits H (15:55), M (60 minutes after entry), R (target = 1x the stop, so it moves with the stop). Same entries (events, random; pool in old). One-off 5-minute simulator (E4, B17). Educational only - not financial advice."""
import os, sys
from multiprocessing import Pool
from pathlib import Path
import numba, numpy as np, pandas as pd
import score as S; import stops as Q   # this order: stops puts another score.py first on the path
P = Q.P; OUT = Path(os.environ["SK3"]); RES = Path(__file__).resolve().parents[1] / "results"; ST = np.array([.10, .15, .25, .5, 1., 1.5, 2., np.inf]); EX = "HMR"; NM = ("n", "P", "N", "K", "B")
@numba.njit(cache=False)
def walk(o, h, l, c, t, k, side, atr, ST):
    n = len(t); G = np.full((n, 3, len(ST)), np.nan); K = np.zeros((n, 3, len(ST)))
    for q in range(n):
        d, a, s = t[q], k[q] + 1, side[q]; e = o[d, a]
        if not (e > 0) or not (atr[q] > 0): continue
        for x in range(3):
            for w in range(len(ST)):
                st = e - s * ST[w] * atr[q]; tg = e + s * ST[w] * atr[q]; end = 77 if x != 1 else min(77, a + 12); px = np.nan; kd = 0.; last = e
                for j in range(a, end):
                    if not (c[d, j] > 0): continue
                    lo, hi, op = l[d, j], h[d, j], o[d, j]; last = c[d, j]
                    if x == 2 and j > a and s * (op - tg) >= 0: px = tg; kd = 1.
                    elif (lo <= st) if s > 0 else (hi >= st): px = op if (j > a and s * (op - st) < 0) else st; kd = 2.
                    elif x == 2 and ((hi >= tg) if s > 0 else (lo <= tg)): px = tg; kd = 1.
                    if kd > 0: break
                if kd == 0.:
                    px = o[d, end] if o[d, end] > 0 else last
                    if s * (px - st) <= 0: kd = 2.
                G[q, x, w] = s * (px / e - 1) * 1e4; K[q, x, w] = kd
    return G, K
def work(i):
    ME, A, SP = Q.ME, Q.A, Q.SP; q = P.daily(A[i], ME["days"], ME["f"][i]); _, _, beta, _ = P.detect(q, SP); U = np.array([x not in P.HALF | P.BAD for x in ME["days"]]); fac = ME["f"][i][U]
    base = ME["etb"][i] & (q["rawp"] >= 5) & (q["jump"] <= .4) & np.isfinite(q["atr"]) & (q["atr"] / q["pc"] <= .12) & (q["atr"] / q["pc"] >= .015) & np.isfinite(beta) & np.isfinite(fac); g = np.random.default_rng(1700 + i); t0 = np.flatnonzero(base & (q["adv"] >= 50e6) & (g.random(len(base)) < .5)); e = [pd.DataFrame(dict(src=np.int8(2), fam=np.int16(0), i=np.int16(i), t=t0.astype("i2"), k=g.integers(3, 66, len(t0)).astype("i1"), side=np.int8(1)))]
    if i in Q.EN: e.append(Q.EN[i])
    e = pd.concat(e, ignore_index=True); t, k = e.t.to_numpy(np.int64), e.k.to_numpy(np.int64); m = base[t] & (k < 76) & ((e.src == 1).to_numpy() | (q["adv"][t] >= 50e6)) & (t >= LO) & (t <= HI); e = e[m].reset_index(drop=True); T = HI - LO + 1; Z = np.zeros((4, 3, len(ST), len(NM), T))   # events follow, events fade, random, pool (each trade once)
    if not len(e): return Z
    t, k = t[m], k[m]; O, H, L, C = (q[x] for x in "ohlc"); atr = q["atr"][t]
    for mir in (1, -1):
        s = e.side.to_numpy(np.int64) * mir; G, K = walk(O, H, L, C, t, k, s, atr, ST); ep = O[t, k + 1]; ok = np.isfinite(G).all(axis=(1, 2)); ct = 100 / (fac[t] * ep); ab = atr / ep * 1e4; tier = np.where(q["jump"][t] >= .2, 3., 1.); ent = (ct + 1) * np.where(k < 11, 1.4, 1.); mk = np.maximum(ct, 1.); sp = np.maximum(2 * ct, 4.)
        for gi, sel in enumerate((((e.src == 0) & (mir > 0)), ((e.src == 0) & (mir < 0)), (e.src == 2), ((e.src == 1) & (mir > 0)))):
            v = sel.to_numpy() & ok
            if not v.any(): continue
            d = t[v] - LO; f = lambda y: np.bincount(d, y[v], minlength=T)
            for x in range(3):
                cost = tier[:, None] * (ent[:, None] + np.where(K[:, x] == 2, sp[:, None], np.where(K[:, x] == 1, 0., mk[:, None]))) + 1.4
                for w in range(len(ST)): u = ab * (ST[w] if np.isfinite(ST[w]) else 1.); Z[gi, x, w] += np.stack([f(np.ones(len(e))), f(G[:, x, w] - G[:, x, 2]), f((G[:, x, w] - cost[:, w]) / u), f((K[:, x, w] == 2) * 1.), f((G[:, x, w] - cost[:, w]) - (G[:, x, 2] - cost[:, 2]))])
    return Z
def init(rg):
    global LO, HI
    Q.init(rg); days = np.load(S.D / f"days_{rg}.npy", allow_pickle=True); lo, hi = dict(old=("2021-04-01", "2024-09-30"), new=("2025-05-28", "2026-12-23"))[rg]; kp = np.flatnonzero((days >= lo) & (days <= hi)); LO, HI = int(kp[0]), int(kp[-1])
if __name__ == "__main__":
    if sys.argv[1] != "report":
        rg = sys.argv[1]; init(rg); n = len(Q.ME["sym"]); tot = 0.
        with Pool(2, initializer=init, initargs=(rg,)) as p:
            for z in p.imap_unordered(work, range(1, n), chunksize=8): tot = tot + z
        np.save(OUT / f"paths_{rg}.npy", tot); print(rg, "done", n); sys.exit()
    R = []; L = {}
    for rg in ("old", "new"):
        Z = np.load(OUT / f"paths_{rg}.npy"); W = S.draws(Z.shape[-1], 41); ls = []
        for gi, gn in enumerate(("events follow", "events fade", "random", "pool")):
            if Z[gi, 0, 0, 0].sum() == 0: continue
            for x in range(3):
                for w in range(len(ST)):
                    n = Z[gi, x, w, 0]; tn = n.sum(); r = dict(period=dict(old="MAIN", new="RECENT")[rg], group=gn, exit=EX[x], stop=ST[w], n=int(tn), days=int((n > 0).sum()), stopped=Z[gi, x, w, 3].sum() / tn, netR=Z[gi, x, w, 2].sum() / tn, effect_bp=Z[gi, x, w, 4].sum() / tn)
                    if w != 2: mu, u = S.infl(Z[gi, x, w, 1], n); t, b, se = S.stud(np.float64(mu), u, W); ls.append(np.abs(b)); r |= dict(price_bp=mu, se=se, t=t)
                    R.append(r)
        L[r["period"]] = np.quantile(np.max(ls, 0), .95)
    o = pd.DataFrame(R); o["crit"] = o.period.map(L); o["lo"] = o.price_bp - o.crit * o.se; o["hi"] = o.price_bp + o.crit * o.se; o.to_csv(RES / "sk3_other_stops.csv", index=False, float_format="%.4f"); pd.set_option("display.width", 220, "display.max_rows", 300); print(o.round(3).to_string())
