"""KQ-02 analyst C - placebo calibration PL1 / PL2 / PL3 (prereg section 6). Educational only - not financial advice.
Usage: python code/c_placebo.py <arena|graveyard> <ALL|PRE|POST> <PL1|PL2|PL3> [K=2000]
Source: Live closed lots, R after LR8 costs; worlds are "Live, resampled sessions" (whole sessions redrawn or
sign-flipped, nothing simulated). Seeds: worlds 2026122821, inner 2026122822 (prereg).
Writes results/c_<pl>_<pop>_<win>_tests.csv (per unit x test) and ..._theta.csv (per unit spread of the estimators).
"""
import sys
import time
import numpy as np
import pandas as pd
from scipy import stats as st
import c_common as cc

pop, win, pl = sys.argv[1], sys.argv[2], sys.argv[3]
K = int(sys.argv[4]) if len(sys.argv) > 4 else 2000
B_IN, B_WILD, MIN_DIST, MIN_VALID = 999, 9999, 8, 200
P = cc.Panel(pop, win)
S, D, U = P.S, P.D, P.U
W0 = cc.slot_stats(S)
O0 = cc.outer(W0)
rw = np.random.default_rng(2026122821)
ri = np.random.default_rng(2026122822)
if pl == "PL1":
    signs = rw.integers(0, 2, size=(K, D)) * 2.0 - 1.0
    idxs = None
    th0 = {k: np.zeros(U) for k in ("tl", "tc", "td")}
    Kc, Ks = np.ones((K, D)), signs
else:
    idxs = rw.integers(0, D, size=(K, D)) if pl == "PL2" else cc.stationary_idx(rw, K, D, 3)
    signs = None
    th0 = {k: O0[k].copy() for k in ("tl", "tc", "td")}
    Kc = Ks = cc.counts_from_idx(idxs, D)
dist_real = (Kc > 0).astype(float) @ S["a"] if pl != "PL1" else np.tile(S["a"].sum(0), (K, 1))
ENUM = D <= 17
if ENUM:
    pat = ((np.arange(2 ** D)[:, None] >> np.arange(D)[None, :]) & 1) * 2.0 - 1.0

TESTS = ["a_196", "b_196", "c_20", "c_tD", "d_lot", "d_cell", "d_day", "e_2way", "f1_cr1", "f2_lot", "f2_day"]
if pl == "PL3":
    TESTS += ["d3_lot", "d3_cell", "d3_day"]
rej = {t: np.zeros((K, U), dtype=np.int8) for t in TESTS}       # +1 too high, -1 too low, 0 no
scored = {t: np.zeros((K, U), dtype=bool) for t in TESTS}
keep = {k: np.full((K, U), np.nan) for k in ["tl", "tc", "td", "se_a", "se_b", "se_c", "se_f1", "se_cc", "v_cell",
                                              "N", "Da", "inv1", "inv3"]}


def put(test, k, tstat, crit_or_p, is_p, ok):
    with np.errstate(invalid="ignore"):
        r = (crit_or_p < 0.05) if is_p else (np.abs(tstat) > crit_or_p)
        ok = ok & np.isfinite(tstat) & np.isfinite(crit_or_p)
        rej[test][k] = np.where(ok & r, np.sign(tstat), 0).astype(np.int8)
    scored[test][k] = ok


t0 = time.time()
for k in range(K):
    W = cc.slot_stats(S, None if idxs is None else idxs[k], None if signs is None else signs[k])
    O = cc.outer(W)
    for q in ("tl", "tc", "td", "se_a", "se_b", "se_c", "se_f1", "se_cc", "v_cell", "N", "Da"):
        keep[q][k] = O[q]
    ok = dist_real[k] >= MIN_DIST
    with np.errstate(divide="ignore", invalid="ignore"):
        dl, dc, dd = O["tl"] - th0["tl"], O["tc"] - th0["tc"], O["td"] - th0["td"]
        tcrit = st.t.ppf(0.975, np.maximum(O["Da"] - 1, 1))
        put("a_196", k, dl / O["se_a"], 1.96, False, ok)
        put("b_196", k, dc / O["se_b"], 1.96, False, ok)
        put("c_20", k, dd / O["se_c"], 2.0, False, ok)
        put("c_tD", k, dd / O["se_c"], tcrit, False, ok)
        put("f1_cr1", k, dl / O["se_f1"], tcrit, False, ok)
        that = (dl / O["se_f1"], dc / O["se_cc"], dd / O["se_c"])
    # (d) L = 1 inner day bootstrap-t, B = 999
    tabs = cc.boot_t(W, O, cc.multinomial_counts(ri, B_IN, D), MIN_DIST)
    for name, ta, th in zip(("d_lot", "d_cell", "d_day"), tabs, that):
        p, nv = cc.boot_p(ta, th)
        put(name, k, th, p, True, ok & (nv >= MIN_VALID))
    keep["inv1"][k] = 1 - np.isfinite(tabs[2]).mean(0)
    if pl == "PL3":
        tabs = cc.boot_t(W, O, cc.counts_from_idx(cc.stationary_idx(ri, B_IN, D, 3), D), MIN_DIST)
        for name, ta, th in zip(("d3_lot", "d3_cell", "d3_day"), tabs, that):
            p, nv = cc.boot_p(ta, th)
            put(name, k, th, p, True, ok & (nv >= MIN_VALID))
        keep["inv3"][k] = 1 - np.isfinite(tabs[2]).mean(0)
    # (f2) wild cluster bootstrap-t, null imposed, whole-day sign flips
    u = W["T"] - th0["tl"] * W["n"]
    v = (W["m"] - th0["td"]) * W["a"]
    Wr = pat if ENUM else ri.integers(0, 2, size=(B_WILD, D)) * 2.0 - 1.0
    R = Wr @ np.concatenate([u, u * W["n"], v], axis=1)
    su, sun, sv = R[:, :U], R[:, U:2 * U], R[:, 2 * U:]
    with np.errstate(divide="ignore", invalid="ignore"):
        N = O["N"]
        dstar = su / N
        rstar = dstar ** 2 / ((u * u).sum(0) - 2 * dstar * sun + dstar ** 2 * W["n2"].sum(0))
        dob = u.sum(0) / N
        rob = dob ** 2 / ((u * u).sum(0) - 2 * dob * (u * W["n"]).sum(0) + dob ** 2 * W["n2"].sum(0))
        ge_l = (rstar >= rob * (1 - 1e-10)).sum(0)
        ge_d = (np.abs(sv) >= np.abs(v.sum(0)) * (1 - 1e-10)).sum(0)
    if ENUM:
        p_l, p_d = ge_l / len(Wr), ge_d / len(Wr)
    else:
        p_l, p_d = (1 + ge_l) / (B_WILD + 1), (1 + ge_d) / (B_WILD + 1)
    put("f2_lot", k, that[0], p_l, True, ok)
    put("f2_day", k, that[2], p_d, True, ok)
    if k in (20, 200) or (k + 1) % 500 == 0:
        print(f"{pop} {win} {pl} world {k + 1}/{K} {time.time() - t0:.0f}s", flush=True)

# (e) two-way cluster-robust t (setup and session), vectorised over worlds per unit
flag2 = np.full((K, U), np.nan)
for j in range(U):
    if P.n_setups[j] < 2:
        continue
    ns, Ts = P.setup_mats[j]
    nk, Tk = Kc @ ns, Ks @ Ts
    tl, N = keep["tl"][:, j], keep["N"][:, j]
    with np.errstate(divide="ignore", invalid="ignore"):
        Sact = (nk > 0).sum(1).astype(float)
        v_setup = Sact / (Sact - 1) * ((Tk - tl[:, None] * nk) ** 2).sum(1) / N ** 2
        v_sess = keep["se_f1"][:, j] ** 2
        V = v_sess + v_setup - keep["v_cell"][:, j]
        fl = (v_setup < keep["v_cell"][:, j]) | ~(V > 0)
        se = np.sqrt(np.where(fl, v_sess, V))
        tstat = (tl - th0["tl"][j]) / se
        crit = st.t.ppf(0.975, np.maximum(np.minimum(keep["Da"][:, j], Sact) - 1, 1))
        ok = (dist_real[:, j] >= MIN_DIST) & (Sact >= 2) & np.isfinite(tstat)
        rej["e_2way"][:, j] = np.where(ok & (np.abs(tstat) > crit), np.sign(tstat), 0).astype(np.int8)
    scored["e_2way"][:, j] = ok
    flag2[:, j] = np.where(ok, fl, np.nan)

rows = []
for t in TESTS:
    sc = scored[t].sum(0)
    for j in range(U):
        if sc[j] == 0:
            continue
        rows.append(dict(population=pop, window=win, placebo=pl, unit_class=P.units.unit_class[j],
                         unit=P.units.unit[j], test=t, worlds_scored=int(sc[j]), K=K,
                         size=float((rej[t][:, j] != 0).sum() / sc[j]),
                         size_too_high=float((rej[t][:, j] > 0).sum() / sc[j]),
                         size_too_low=float((rej[t][:, j] < 0).sum() / sc[j])))
pd.DataFrame(rows).round(5).to_csv(f"{cc.RES}/c_{pl.lower()}_{pop}_{win}_tests.csv", index=False)

okw = dist_real >= MIN_DIST
rows = []
for j in range(U):
    w = okw[:, j]
    g = lambda q: keep[q][w, j]
    rows.append(dict(population=pop, window=win, placebo=pl, unit_class=P.units.unit_class[j], unit=P.units.unit[j],
                     n_setups=int(P.n_setups[j]), worlds_scored=int(w.sum()), K=K,
                     real_theta_lot=O0["tl"][j], real_theta_cell=O0["tc"][j], real_theta_day=O0["td"][j],
                     real_se_a=O0["se_a"][j], real_se_b=O0["se_b"][j], real_se_c=O0["se_c"][j],
                     real_se_cr1=O0["se_f1"][j],
                     sd_theta_lot=np.std(g("tl"), ddof=1), sd_theta_cell=np.std(g("tc"), ddof=1),
                     sd_theta_day=np.std(g("td"), ddof=1),
                     mean_theta_lot=g("tl").mean(), mean_theta_cell=g("tc").mean(), mean_theta_day=g("td").mean(),
                     mean_se_a=np.nanmean(g("se_a")), mean_se_b=np.nanmean(g("se_b")), mean_se_c=np.nanmean(g("se_c")),
                     mean_se_cr1=np.nanmean(g("se_f1")),
                     inner_invalid_share_L1=np.nanmean(g("inv1")),
                     inner_invalid_share_L3=np.nanmean(g("inv3")) if pl == "PL3" else np.nan,
                     twoway_fallback_share=np.nanmean(flag2[:, j]) if P.n_setups[j] >= 2 else np.nan))
T = pd.DataFrame(rows)
for e, x in (("lot", "a"), ("cell", "b"), ("day", "c")):
    T[f"ir_{x}_vs_mean_naive"] = T[f"sd_theta_{e}"] / T[f"mean_se_{x}"]
    T[f"ir_{x}_vs_real_naive"] = T[f"sd_theta_{e}"] / T[f"real_se_{x}"]
T.round(6).to_csv(f"{cc.RES}/c_{pl.lower()}_{pop}_{win}_theta.csv", index=False)
print(f"done {pop} {win} {pl} K={K} {time.time() - t0:.0f}s")
