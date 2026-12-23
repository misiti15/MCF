# M1 fit (pre-registered): account-day mean compute C ~ b*N + c*Wk + account FE + date FE; date-cluster bootstrap.
import pandas as pd, numpy as np, json, warnings
warnings.filterwarnings("ignore")
O = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/pollcost/out/"
k = pd.read_parquet(O + "polls_D.parquet")
st = pd.read_csv(O + "setups_per_day.csv")
ad = k.groupby(["account", "day", "dec"]).agg(C=("C", "mean"), Cmed=("C", "median"), D=("D", "mean"),
                                              fetch=("ms", lambda x: x.mean() / 1000), polls=("C", "size"),
                                              n=("n", "median")).reset_index()
ad = ad.merge(st, on=["account", "day"], how="inner")
ad["Wk"] = ad.n / 1000
ad["N"] = ad.n_setups
ad.to_csv(O + "acct_day.csv", index=False)
DES, HO = ad.day < "2026-12-08", (ad.day >= "2026-12-08") & (ad.day <= "2026-12-21")


def _fit(Z, acc, dayc, y, w):
    A = np.zeros((len(y), acc.max() + 1)); A[np.arange(len(y)), acc] = 1
    D = np.zeros((len(y), dayc.max() + 1)); D[np.arange(len(y)), dayc] = 1
    X = np.hstack([Z, A, D[:, 1:]])
    sw = np.sqrt(w)
    b, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    return b


def twfe(d, cols, y="C"):
    acc = pd.factorize(d.account)[0]; dayc = pd.factorize(d.day)[0]
    b = _fit(d[cols].to_numpy(float), acc, dayc, d[y].to_numpy(float), d.polls.to_numpy(float))
    co = dict(zip(cols, b[:len(cols)]))
    an = pd.factorize(d.account)[1]; dn = pd.factorize(d.day)[1]
    for i, a in enumerate(an):
        co[f"account_{a}"] = b[len(cols) + i]
    for j, x in enumerate(dn[1:]):
        co[f"day_{x}"] = b[len(cols) + len(an) + j]
    co["const"] = 0.0
    return co, cols


def boot(d, cols, B=2000, seed=20261223):
    rng = np.random.default_rng(seed)
    days = d.day.unique()
    acc = pd.factorize(d.account)[0]; Z = d[cols].to_numpy(float); y = d.C.to_numpy(float); w = d.polls.to_numpy(float)
    rows = {x: np.where(d.day.to_numpy() == x)[0] for x in days}
    out = []
    for _ in range(B):
        pick = rng.choice(days, len(days), replace=True)
        idx = np.concatenate([rows[x] for x in pick])
        dc = np.concatenate([np.full(len(rows[x]), j) for j, x in enumerate(pick)])
        a_ = pd.factorize(acc[idx])[0]
        b = _fit(Z[idx], a_, dc, y[idx], w[idx])
        out.append(b[:len(cols)])
    a = np.array(out)
    return {c: [round(float(np.percentile(a[:, i], 2.5)), 3), round(float(np.percentile(a[:, i], 97.5)), 3)]
            for i, c in enumerate(cols)}


R = {}
for dec in (1, 0):
    for name, cols in (("primary", ["N", "Wk"]), ("lab_split", ["n_lab", "n_other", "Wk"])):
        for per, m in (("design", DES), ("holdout", HO), ("all", DES | HO)):
            d = ad[(ad.dec == dec) & m].reset_index(drop=True)
            co, _ = twfe(d, cols)
            ci = boot(d, cols, B=600 if name != "primary" else 2000)
            R[f"dec{dec}_{name}_{per}"] = {"n_acct_days": len(d), "coef": {c: round(co[c], 4) for c in cols}, "ci95": ci}
            print(dec, name, per, len(d), {c: round(co[c], 3) for c in cols}, ci, flush=True)
# held-out prediction: design coefficients + design account FE + mean date effect, vs account-mean baseline
for dec in (1, 0):
    d0 = ad[(ad.dec == dec) & DES].reset_index(drop=True)
    d1 = ad[(ad.dec == dec) & HO].reset_index(drop=True)
    co, cols = twfe(d0, ["N", "Wk"])
    dayfx = np.mean([0.0] + [v for c, v in co.items() if c.startswith("day_")])
    pred = [co.get(f"account_{r.account}", 0.0) + dayfx + co["N"] * r.N + co["Wk"] * r.Wk
            for r in d1.itertuples()]
    base = d1.account.map(d0.groupby("account").apply(lambda x: np.average(x.C, weights=x.polls)))
    e1, e0 = np.abs(d1.C - pred), np.abs(d1.C - base)
    rng = np.random.default_rng(7); days = d1.day.unique(); diffs = []
    for _ in range(2000):
        pk = rng.choice(days, len(days))
        idx = np.concatenate([np.where(d1.day == x)[0] for x in pk])
        diffs.append(e1[idx].mean() - e0[idx].mean())
    R[f"dec{dec}_holdout_pred"] = {"mae_model": round(e1.mean(), 2), "mae_acct_mean": round(e0.mean(), 2),
                                   "diff_ci95": [round(np.percentile(diffs, 2.5), 2), round(np.percentile(diffs, 97.5), 2)],
                                   "n": len(d1)}
    print("pred", dec, R[f"dec{dec}_holdout_pred"])
json.dump(R, open(O + "m1_fit.json", "w"), indent=1)
