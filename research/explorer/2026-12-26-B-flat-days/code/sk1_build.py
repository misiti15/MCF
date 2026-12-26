"""B14 skeptic 1, step 1: every stock rebuilt from raw bars (events A, C, B with own peer lists), saved to scratch/sk1. python sk1_build.py old|new. Educational only - not financial advice."""
import sys, time, warnings; from multiprocessing import Pool
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, sk1_core as K
rg = sys.argv[1]; SP = K.spy_state(rg); FAC = K.factors(); S, ETB = K.classes(); KEEP = ["zA", "zP", "rp", "rvol", "rng", "pos", "entry", "r60", "r55", "live"]; DAY = ["atr", "adv", "pc", "pf", "gap", "beta", "el"]
def f(s):
    if s not in FAC: return None
    r = K.symbol(s, rg, SP, FAC[s]); return None if r is None else {k: r[k].astype("f8" if k in ("zA", "zP", "pos") else "f4") for k in KEEP + DAY + ["r30"]}
if __name__ == "__main__":
    t0 = time.time(); T = len(SP["days"]); N = len(S); A = {k: np.full((N, T, 9), np.nan, "f8" if k in ("zA", "zP", "pos") else "f4") for k in KEEP} | {k: np.full((N, T), np.nan, "f4") for k in DAY} | {"r30": np.full((N, T, 13), np.nan, "f4")}
    with Pool(4) as p:
        for i, r in enumerate(p.imap(f, S, chunksize=6)):
            if r is not None:
                for k in A: A[k][i] = r[k]
    print(rg, "symbols", time.time() - t0); el = A["el"] == 1; B = A["beta"].astype(float); P0 = SP["P"]; u = SP["use"]
    m30 = np.column_stack([P0.o930] + [P0.last(m) for m in range(600, 961, 30)]); m30 = (m30[:, 1:] / m30[:, :-1] - 1)[u]; mp = np.column_stack([P0.last(c) / (P0.last(c - 60) if c > 630 else P0.o930) - 1 for c in K.CS])[u]; m60 = np.column_stack([P0.open(c + 65) / P0.open(c + 5) - 1 for c in K.CS])[u]; m55 = np.column_stack([P0.open(955) / P0.open(c + 5) - 1 for c in K.CS])[u]
    # event B: own peers. Pairwise-complete correlation of residual 30-minute returns over the 60 sessions before the first session of the month
    peerz = np.full((N, T, 9), np.nan); PE = {}; mon = pd.Series(SP["days"]).str[:7]
    for mth, idx in mon.groupby(mon).groups.items():
        t0m = idx[0]
        if t0m < 60: continue
        R = A["r30"][:, t0m - 60:t0m].astype(float); full = np.isfinite(R).all(2).sum(1) >= 50; ok = np.flatnonzero(el[:, t0m] & full); E = R[ok] - B[ok, t0m][:, None, None] * m30[t0m - 60:t0m][None]; E = E.reshape(len(ok), -1); F = np.isfinite(E).astype(float); Q = np.where(F > 0, E, 0)
        n = F @ F.T; sx = Q @ F.T; sxx = (Q ** 2) @ F.T; C = (Q @ Q.T - sx * sx.T / n) / np.sqrt((sxx - sx ** 2 / n) * (sxx.T - sx.T ** 2 / n)); np.fill_diagonal(C, -np.inf); top = np.argpartition(-C, 10, axis=1)[:, :10]; PE[mth] = {S[a]: sorted(S[ok[j]] for j in row) for a, row in zip(ok, top)}
        for a, row in zip(ok, top):
            pr = ok[row]; w = A["rp"][pr, t0m - 60:idx[-1] + 1].astype(float); cnt = np.isfinite(w).sum(0); comp = np.where(cnt >= 7, np.nansum(w, 0) / np.maximum(cnt, 1), np.nan)
            for t in idx:
                b = np.nanmean(B[pr, t]); j = t - (t0m - 60); h = comp[j - 60:j] - b * mp[t - 60:t]; k = np.isfinite(h).sum(0); peerz[a, t] = np.where(k >= 50, (comp[j] - b * mp[t]) / np.sqrt(np.nansum(h ** 2, 0) / np.maximum(k, 1)), np.nan)
    print("peers", time.time() - t0); etb = np.array([ETB[s] for s in S]); ev = []; days = SP["days"]; per = np.where((days >= "2021-04-01") & (days <= "2022-12-30"), "FIT", np.where((days >= "2023-01-03") & (days <= "2024-09-30"), "CHECK", np.where(days >= "2025-03-03", "RECENT", ""))); lab = SP["lab"]
    for lv in (1, 0):
        base = el[:, :, None] & ((A["live"] == 1) | (lv == 0)) & (per != "")[None, :, None] & (lab >= 0)[None]
        for v in "ABC":
            for sd in (1, -1):
                g = base & (etb[:, None, None] | (sd == 1))
                if v == "A": g &= (A["rng"] >= .5) & (A["rvol"] < 1.5) & (A["pos"] <= .1 if sd == 1 else A["pos"] >= .9)
                if v == "B": g &= (np.abs(A["zP"]) <= .5) & (sd * peerz >= 1.5)
                if v == "C": g &= (sd * A["zA"] >= 2.5) & (A["rvol"] >= 2)
                i, t, k = np.nonzero(K.firsts(g)); ev.append(pd.DataFrame(dict(ev=v, side=sd, i=i, t=t, k=k, livefilter=lv)))
        if lv: base1 = base
    e = pd.concat(ev, ignore_index=True); e["symbol"] = np.array(S)[e.i]; e["date"] = days[e.t]; e["per"] = per[e.t]; e["tape"] = lab[e.t, e.k]
    for n in DAY[:-1]: e[n] = A[n][e.i, e.t]
    for n in ("zA", "zP", "rvol", "rng", "pos", "entry", "r60", "r55"): e[n] = A[n][e.i, e.t, e.k]
    e["peer"] = peerz[e.i, e.t, e.k]; e["m60"] = m60[e.t, e.k]; e["m55"] = m55[e.t, e.k]; e["h60"] = e.side * (e.r60 - e.beta * e.m60) * 1e4; e["h55"] = e.side * (e.r55 - e.beta * e.m55) * 1e4; H = (A["r60"] - B[:, :, None] * m60[None]) * 1e4
    al = {sd: np.nanmean(np.where(base1 & (etb[:, None, None] | (sd == 1)), H, np.nan), 0) for sd in (1, -1)}; e["b60"] = np.where(e.side == 1, al[1][e.t, e.k], -al[-1][e.t, e.k]); e["x60"] = e.h60 - e.b60
    # cost from the PREREG text: 2 x (one raw cent + 1 bp) + 1.4 bp, x3 tier on |gap| >= 20%, + 2.2 bp x beta. raw price = split-adjusted entry x factor
    leg = .01 / (e.entry * e.pf) * 1e4 + 1; e["cost_u"] = np.where(e.gap.abs() >= .2, 3, 1) * 2 * leg + 1.4; e["cost_h"] = e.cost_u + 2.2 * e.beta
    e.to_pickle(K.X / f"ev_{rg}.pkl"); np.savez(K.X / f"arr_{rg}.npz", days=days, sym=np.array(S), etb=etb, lab=lab, mv=SP["mv"], sr=SP["sr"], base=base1, peer=peerz.astype("f4"), **{k: A[k].astype("f4") for k in DAY + ["zA", "zP", "rvol", "rng", "pos", "entry", "r60", "r55", "live"]}); pd.to_pickle(PE, K.X / f"peers_{rg}.pkl"); print(e.groupby(["livefilter", "ev", "tape"]).size().unstack(), time.time() - t0)
