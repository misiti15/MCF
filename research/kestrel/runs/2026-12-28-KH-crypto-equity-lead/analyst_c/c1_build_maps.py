"""Step 1: own sigma, betas, point-in-time flags, shock lists and unsigned hedged-drift maps for every minute.
Writes scratch analyst_c/maps.npz + own_shocks.parquet. Prints only counts and input comparisons (no outcome mean)."""
import sys, pickle
sys.path.insert(0, __import__("os").path.dirname(__file__))
from c_lib import *

SHIFT = int(sys.argv[1]) if len(sys.argv) > 1 else 1
TAG = "" if SHIFT == 1 else "_alt"
B = Bars()
print("sessions", len(B.sessions), "dev", len(B.dev_idx), B.sessions[0], B.sessions[-1])
sig = {s: B.sigma(s)[0] for s in ["IBIT", "ETHA", "SPY", "QQQ"]}
sd = dev("sigma")
for s in sig:
    m = sd.assign(own=[sig[s][B.si[d]] for d in sd.session])
    print("sigma", s, "max rel diff", float((m.own / m[f"sigma_{s}"] - 1).abs().max()))
pit = B.pit()
bet = {"IBIT": B.betas("IBIT", SHIFT), "ETHA": B.betas("ETHA", SHIFT)}
pr = dev("priors")
for trig in bet:
    d = []
    for sym, (bT, bS) in bet[trig].items():
        p = pr[pr.symbol == sym]
        for _, r in p.iterrows():
            i = B.si[r.session]; d.append((sym, r.session, bT[i], r[f"bT_{trig}"], bS[i], r[f"bS_{trig}"], pit[sym][i], r.pit_base))
    d = pd.DataFrame(d, columns=["sym", "session", "bT", "bT_b", "bS", "bS_b", "pit", "pit_b"])
    print(trig, "beta rows", len(d), "max |bT diff|", float((d.bT - d.bT_b).abs().max()), "max |bS diff|", float((d.bS - d.bS_b).abs().max()),
          "nan mismatch", int((d.bT.isna() != d.bT_b.isna()).sum()), d[d.bT.isna() != d.bT_b.isna()].sym.unique(), "pit mismatch", int((d.pit != d.pit_b.astype(bool)).sum()))
DEFS = {"IBIT_1m_K3": ("IBIT", 1, 3, "IBIT"), "IBIT_1m_K4": ("IBIT", 1, 4, "IBIT"), "IBIT_5m_K3": ("IBIT", 5, 3, "IBIT"),
        "ETHA_1m_K3": ("ETHA", 1, 3, "ETHA"), "SPY_1m_K3": ("SPY", 1, 3, "IBIT"), "QQQ_1m_K3": ("QQQ", 1, 3, "IBIT")}
own = []
for d, (sym, form, K, hedge) in DEFS.items():
    e = B.shocks(sym, form, K, sig[sym]); e["def_id"] = d; own.append(e)
own = pd.concat(own, ignore_index=True)
sh = dev("shocks")
for d in DEFS:
    a = set(map(tuple, own[own.def_id == d][["session", "t", "side"]].values.tolist()))
    b = set(map(tuple, sh[sh.def_id == d][["session", "t", "side"]].values.tolist()))
    print("shocks", d, "own", len(a), "builder", len(b), "common", len(a & b))
own.to_parquet(f"{S}/analyst_c/own_shocks.parquet")
# unsigned maps: for hedge IBIT form 1 (all followers), form 5, and hedge ETHA form 1
maps = {}
n = len(B.sessions)
for key, hedge, form, delay in [("I1", "IBIT", 1, 2), ("I5", "IBIT", 5, 2), ("E1", "ETHA", 1, 2)]:
    syms = [s for s in ALL if s in bet[hedge]]
    for h in HS:
        maps[f"{key}_H{h}"] = np.full((n, len(syms), 390), np.nan, dtype=np.float32)
        maps[f"{key}_raw{h}"] = np.full((n, len(syms), 390), np.nan, dtype=np.float32)
        maps[f"{key}_trig{h}"] = np.full((n, len(syms), 390), np.nan, dtype=np.float32)
    maps[f"{key}_me"] = np.full((n, len(syms), 390), -1, dtype=np.int16)
    maps[f"{key}_syms"] = np.array(syms)
    for j, sym in enumerate(syms):
        bT, bS = bet[hedge][sym]
        for i in B.dev_idx:
            if not (pit[sym][i] and np.isfinite(bT[i])): continue
            u = B.umap(i, sym, hedge, bT[i], bS[i], form, delay)
            maps[f"{key}_me"][i, j] = u["m_e"]
            for h in HS:
                maps[f"{key}_H{h}"][i, j] = u[h][1]; maps[f"{key}_raw{h}"][i, j] = u[h][2]; maps[f"{key}_trig{h}"][i, j] = u[h][3]
np.savez_compressed(f"{S}/analyst_c/maps{TAG}.npz", **maps)
pickle.dump({"sessions": B.sessions, "dev_idx": B.dev_idx, "sig": sig, "pit": pit, "bet": bet},
            open(f"{S}/analyst_c/meta{TAG}.pkl", "wb"))
print("maps written")
