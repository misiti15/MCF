"""Step 1 (no live data): per-pick scores RAW, RAW-T, DSR, PBO, DEFL, Z from out/*.npz -> scores.csv + sha256.
Educational only - not financial advice."""
import glob, hashlib, itertools, json, os
import numpy as np, pandas as pd
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "../deflatedscreen/out")
G = 0.5772156649
COMB = list(itertools.combinations(range(10), 5))


def relrank(v, ok):
    """fraction of eligible values strictly below each value (eligible only), nan otherwise"""
    out = np.full(len(v), np.nan)
    vv = v[ok]
    if len(vv) < 2:
        return out
    s = np.sort(vv)
    out[ok] = np.searchsorted(s, vv, side="left") / (len(vv) - 1)
    return out


rows, runrows = [], []
for f in sorted(glob.glob(os.path.join(OUT, "*.npz"))):
    tag = os.path.basename(f)[:-4]
    z = np.load(f, allow_pickle=False)
    meta = json.load(open(os.path.join(OUT, tag + ".meta.json")))
    keys = list(z["keys"]); RL = z["real"]
    n, sumR, Tn, S2, S3, S4, SN, N2 = RL[:, 0], RL[:, 1], RL[:, 2], RL[:, 4], RL[:, 5], RL[:, 6], RL[:, 7], RL[:, 8]
    with np.errstate(invalid="ignore", divide="ignore"):
        mu = sumR / n
        t = mu / (np.sqrt(np.maximum(S2 - 2 * mu * SN + mu ** 2 * N2, 0)) / n)
        m1 = sumR / Tn
        sd1 = np.sqrt(np.maximum(S2 - Tn * m1 ** 2, 0) / (Tn - 1))
        SR = m1 / sd1
        m2c = S2 / Tn - m1 ** 2
        m3c = S3 / Tn - 3 * m1 * S2 / Tn + 2 * m1 ** 3
        m4c = S4 / Tn - 4 * m1 * S3 / Tn + 6 * m1 ** 2 * S2 / Tn - 3 * m1 ** 4
        G3 = m3c / m2c ** 1.5; G4 = m4c / m2c ** 2
    t[n < 2] = np.nan; SR[(Tn < 3) | ~(sd1 > 0)] = np.nan
    nb = RL[:, 13:23]; sb = RL[:, 23:33]

    def tstat(A):
        with np.errstate(invalid="ignore", divide="ignore"):
            m = A[..., 1] / A[..., 0]
            tt = m / (np.sqrt(np.maximum(A[..., 2] - 2 * m * A[..., 3] + m ** 2 * A[..., 4], 0)) / A[..., 0])
        return np.where(A[..., 0] >= 2, tt, np.nan)
    N = meta["n_tried"]
    okv = (n >= 30) & np.isfinite(SR)
    V = float(np.var(SR[okv], ddof=1))
    SR0 = np.sqrt(V) * ((1 - G) * norm.ppf(1 - 1 / N) + G * norm.ppf(1 - 1 / (N * np.e)))
    tnull = tstat(z["null"]); nullmax = float(np.nanmax(tnull[n >= 30])) if (n >= 30).any() else np.nan
    # CSCV
    isr, oosr, isok, oosok = [], [], [], []
    for c in COMB:
        m = np.zeros(10, bool); m[list(c)] = True
        ni, si = nb[:, m].sum(1), sb[:, m].sum(1); no, so = nb[:, ~m].sum(1), sb[:, ~m].sum(1)
        a, b = ni >= 10, no >= 10
        with np.errstate(invalid="ignore", divide="ignore"):
            pi_, po = si / ni, so / no
        isr.append(relrank(pi_, a)); oosr.append(relrank(po, b)); isok.append(a); oosok.append(b)
    isr, oosr = np.array(isr), np.array(oosr)
    # run-level classic PBO
    below = []
    for j in range(len(COMB)):
        both = isok[j] & oosok[j]
        if both.sum() < 10:
            continue
        cand = np.where(both, np.nan_to_num(isr[j], nan=-1), -1)
        i = int(np.argmax(cand))
        below.append(oosr[j][i] < 0.5)
    runrows.append({"tag": tag, "date": meta["date"], "n_tried": N, "n_trials_eval": len(keys), "V_SR": round(V, 5),
                    "SR0": round(float(SR0), 4), "null_max_t": round(nullmax, 3), "max_t_real": round(float(np.nanmax(t[n >= 30])), 3),
                    "pbo_run": round(float(np.mean(below)), 3), "regen_in_registry": meta["regen_in_registry"],
                    "n_random_regen": meta["n_random_regen"], "picks_in_regen": sum(p["in_regen"] for p in meta["picks"]), "n_picks": len(meta["picks"])})
    kidx = {k: i for i, k in enumerate(keys)}
    pnull = tstat(z["pz"])
    for pj, p in enumerate(meta["picks"]):
        i = kidx[p["key"]]
        sr, T, g3, g4 = SR[i], Tn[i], G3[i], G4[i]
        den = 1 - g3 * sr + (g4 - 1) / 4 * sr ** 2
        dz = float((sr - SR0) * np.sqrt(max(T - 1, 1)) / np.sqrt(den)) if den > 0 and np.isfinite(sr) else np.nan
        dsr = float(norm.cdf(dz)) if np.isfinite(dz) else np.nan
        top = isr[:, i] >= 0.8
        valid = top & ~np.isnan(oosr[:, i])
        pbo = float((oosr[valid, i] < 0.5).mean()) if valid.any() else 1.0
        nt = pnull[pj]; nt = nt[np.isfinite(nt)]
        zz = float((t[i] - nt.mean()) / nt.std(ddof=1)) if len(nt) > 2 and nt.std() > 0 else np.nan
        rows.append({"setup": p["name"], "run": tag, "date": meta["date"], "key": p["key"], "in_regen": p["in_regen"],
                     "is_seed": p["is_seed"], "side": p["spec"]["side"],
                     "rec_train_n": p["train"]["n"], "rec_train_exp": p["train"]["exp_r"], "rec_valid_n": p["valid"]["n"],
                     "rec_valid_exp": p["valid"]["exp_r"], "chk_train_n": int(RL[i, 9]), "chk_train_exp": round(RL[i, 10] / max(RL[i, 9], 1), 4),
                     "chk_valid_n": int(RL[i, 11]), "chk_valid_exp": round(RL[i, 12] / max(RL[i, 11], 1), 4),
                     "n_panel": int(n[i]), "T_days": int(T), "mu_panel": round(float(mu[i]), 4),
                     "RAW": p["score"], "RAW_T": round(float(t[i]), 3), "DSR_p": dsr, "DSR": round(dz, 4) if np.isfinite(dz) else np.nan,
                     "PBO": round(pbo, 4), "PBO_ntop": int(valid.sum()), "DEFL": round(float(t[i] - nullmax), 3), "Z": round(zz, 3)})
sc = pd.DataFrame(rows); rr = pd.DataFrame(runrows)
sc.to_csv(os.path.join(HERE, "scores.csv"), index=False); rr.to_csv(os.path.join(HERE, "runs_summary.csv"), index=False)
h = hashlib.sha256(open(os.path.join(HERE, "scores.csv"), "rb").read()).hexdigest()
open(os.path.join(HERE, "scores.sha256"), "w").write(h + "  scores.csv\n")
print(rr.to_string()); print(sc.drop(columns=["key"]).describe().T.to_string()); print(h)
