"""KQ-07 SKEPTIC 2 - Block S re-run with my own code and seed, plus realised-rate / tail / dependence stress.
Educational only - not financial advice.

Source: Live (paper run 1), R after LR8 costs, arena setup x active session, DEV only (idx 0..39, before ARENA 12-02);
X1. Scenario R0 is the registered design re-coded (their seeds); everything else is POST HOC (not in PREREG, in no
bar, counted in SKEPTIC_2.md). Report-only.

Scenarios (each 2,000 calibration + 2,000 evaluation worlds, 42 series, shared day draws):
  R0     registered worlds (seed 70700000 + w, CAL 0..1999, EVAL 6000..7999), centred on +0.10R
  M1     my seed (91310000 + w), same construction
  M2     my seed, NOT centred: every series keeps its own DEV mean (the level is not known to the rule)
  M3     my seed, moving blocks of 5 consecutive real sessions (keeps real day-to-day dependence)
  SG/ST/SP/SN  synthetic: 42 series with the real sds, a shared-day factor (corr 0.17) and a dominant shared day
         (1 day in 40 at -5 sd of the factor); noise Gaussian / Student-t3 / AR(1) +0.3 / AR(1) -0.3
Threshold variants per configuration:
  frozen   FROZEN.md value            own      pooled 10% on this scenario's calibration worlds (16..45)
  cond     threshold giving 10% false alarms in 26..45 among worlds with none in 16..25 (the delay window)
  perser   one threshold per series, 10% each
Usage: python s2_blockS.py [scenario ...]
"""
import json, sys, time
import numpy as np, pandas as pd
import s2_core as C

SIZES = (-0.40, -0.60)
TAU = 26
PAIRS = [("B-ROLL10", "A-PH-d025"), ("B-ROLL10", "A-CUS-S-k025"), ("B-ROLL10", "B-BOC-l60-L10"),
         ("B-ROLLZ10", "A-PH-d025"), ("B-ROLLZ10", "A-CUS-S-k025"), ("B-ROLLZ10", "B-BOC-l60-L10")]
names, VAL, LOTS, ACT = C.load_dev()
S_N = len(names)
SD = np.array([np.nanstd(VAL[i][ACT[i]], ddof=1) for i in range(S_N)])
MEDLOT = np.array([np.median(LOTS[i][ACT[i]]) for i in range(S_N)])


def gen_real(kind):
    if kind == "R0":
        D = np.concatenate([C.day_draws(70700000, 0, 2000), C.day_draws(70700000, 6000, 8000)])
        centre = True
    elif kind == "M1":
        D = C.day_draws(C.MY_SEED, 0, 4000); centre = True
    elif kind == "M2":
        D = C.day_draws(C.MY_SEED, 0, 4000); centre = False
    elif kind == "M3":
        D = C.day_draws(C.MY_SEED + 500000, 0, 4000, block=5); centre = True
    return lambda i: C.streams(D, i, VAL, LOTS, ACT, centre=centre)


def gen_syn(kind):
    W = 4000
    rng = np.random.default_rng(C.MY_SEED + {"SG": 900001, "ST": 900002, "SP": 900003, "SN": 900004}[kind])
    f = rng.standard_normal((W, C.T))
    f = np.where(rng.random((W, C.T)) < 1 / 40, -5.0, f)            # dominant shared day, hits all series

    def one(i):
        r = np.random.default_rng(C.MY_SEED + 910000 + 100 * i + ord(kind[1]))
        if kind == "ST":
            e = r.standard_t(3, size=(W, C.T)) / np.sqrt(3.0)
        else:
            e = r.standard_normal((W, C.T))
        if kind in ("SP", "SN"):
            rho = 0.3 if kind == "SP" else -0.3
            for t in range(1, C.T):
                e[:, t] = rho * e[:, t - 1] + np.sqrt(1 - rho * rho) * e[:, t]
        x = 0.10 + SD[i] * (np.sqrt(0.17) * f + np.sqrt(0.83) * e)
        return x, np.full((W, C.T), MEDLOT[i])
    return one


def cond_far(M1, M2, thr):
    ok = M1 < thr
    return float(((M2 >= thr) & ok).sum() / max(ok.sum(), 1))


def run(kind):
    t0 = time.time()
    gen = gen_real(kind) if kind[0] in "RM" else gen_syn(kind)
    half = 2000
    M1 = {c: np.empty((S_N, 2 * half)) for c in C.CFG}       # max over 16..25
    M2 = {c: np.empty((S_N, 2 * half)) for c in C.CFG}       # max over 26..45
    PL = {(c, s): np.empty((S_N, half, 30)) for c in C.CFG for s in SIZES}   # planted, sessions 16..45, EVAL half
    for i in range(S_N):
        X, N = gen(i)
        S = C.all_stats(X, N)
        for c in C.CFG:
            M1[c][i] = S[c][:, 15:25].max(1); M2[c][i] = S[c][:, 25:45].max(1)
        for s in SIZES:
            Y = X[half:].copy(); Y[:, TAU - 1 :] += s
            SP = C.all_stats(Y, N[half:])
            for c in C.CFG:
                PL[(c, s)][i] = SP[c][:, 15:45]
    rows, per = [], {}
    for c in C.CFG:
        M = np.maximum(M1[c], M2[c])
        cal, ev = slice(0, half), slice(half, 2 * half)
        thr = {"frozen": C.FROZEN[c], "own": C.q_higher(M[:, cal].ravel(), 0.90)}
        grid = np.quantile(M[:, cal].ravel(), np.arange(0.70, 0.9991, 0.0005), method="higher")
        cf = np.array([cond_far(M1[c][:, cal].ravel(), M2[c][:, cal].ravel(), g) for g in grid])
        thr["cond"] = float(grid[np.argmin(np.abs(cf - 0.10))])
        ps = np.array([C.q_higher(M[i, cal], 0.90) for i in range(S_N)])
        for v in ("frozen", "own", "cond", "perser"):
            th = ps[:, None] if v == "perser" else thr[v]
            fa = (M[:, ev] >= th)
            fser = fa.mean(1)
            okpre = M1[c][:, ev] < th
            cfar = ((M2[c][:, ev] >= th) & okpre).sum() / okpre.sum()
            r = dict(scenario=kind, config=c, variant=v, threshold=(np.nan if v == "perser" else th),
                     far_eval=fa.mean(), far_se=fser.std(ddof=1) / np.sqrt(S_N), far_ser_p10=np.quantile(fser, .1),
                     far_ser_p90=np.quantile(fser, .9), far_ser_max=fser.max(), cond_far_26_45=cfar)
            for s in SIZES:
                P = PL[(c, s)]
                thb = ps[:, None, None] if v == "perser" else th
                hit = P >= thb
                pre = hit[:, :, :10].any(2)
                post = hit[:, :, 10:30]
                d = np.where(post.any(2), post.argmax(2) + 1, 20).astype(float)
                d[pre] = np.nan
                rm = np.nanmean(d, axis=1)
                per[(c, v, s)] = rm
                r[f"rmd20_{abs(s):.2f}"] = rm.mean()
                r[f"pd20_{abs(s):.2f}"] = np.nanmean(np.where(pre, np.nan, post.any(2)), axis=1).mean()
                r[f"pre_tau_{abs(s):.2f}"] = pre.mean()
            rows.append(r)
    drows = []
    for v in ("frozen", "own", "cond", "perser"):
        for s in SIZES:
            for b, o in PAIRS:
                m, lo, hi = C.boot_ci(per[(b, v, s)] - per[(o, v, s)])
                drows.append(dict(scenario=kind, variant=v, plant=s, baseline=b, outside=o, delta=m, lo=lo, hi=hi,
                                  n_series_outside_faster=int((per[(b, v, s)] > per[(o, v, s)]).sum())))
    print(kind, "done", round(time.time() - t0), "s", flush=True)
    return pd.DataFrame(rows), pd.DataFrame(drows)


if __name__ == "__main__":
    kinds = sys.argv[1:] or ["R0", "M1", "M2", "M3", "SG", "ST", "SP", "SN"]
    A, B = [], []
    for k in kinds:
        a, b = run(k); A.append(a); B.append(b)
    tag = "_".join(kinds)
    pd.concat(A).to_csv(C.RES / f"s2_blockS_{tag}.csv", index=False, float_format="%.5g")
    pd.concat(B).to_csv(C.RES / f"s2_delta_{tag}.csv", index=False, float_format="%.4g")
