# POST-HOC (labelled): N-only TWFE (Wk dropped: near-collinear with the FEs, coef unstable), held-out prediction;
# MixedLM random intercepts (account, date) robustness. Educational only.
import pandas as pd, numpy as np, json, warnings
warnings.filterwarnings("ignore")
import statsmodels.formula.api as smf
O = "out/"
ad = pd.read_csv(O + "acct_day.csv")
DES, HO = ad.day < "2026-12-08", (ad.day >= "2026-12-08") & (ad.day <= "2026-12-21")
exec(open("m1_fit.py").read().split("R = {}")[0].split("DES, HO")[1].split("\n", 1)[1])  # twfe, boot, _fit
R = {}
for dec in (1, 0):
    for per, m in (("design", DES), ("holdout", HO), ("all", DES | HO)):
        d = ad[(ad.dec == dec) & m].reset_index(drop=True)
        co, _ = twfe(d, ["N"]); ci = boot(d, ["N"])
        md = smf.mixedlm("Cy ~ N", d.assign(Cy=d.C).drop(columns=["C"]), groups=np.ones(len(d)), vc_formula={"a": "0+C(account)", "d": "0+C(day)"}).fit()
        R[f"dec{dec}_Nonly_{per}"] = {"twfe_N": round(co["N"], 3), "ci95": ci["N"], "mixed_N": round(md.params["N"], 3),
                                      "mixed_ci95": [round(x, 3) for x in md.conf_int().loc["N"]], "n": len(d)}
        print(dec, per, R[f"dec{dec}_Nonly_{per}"], flush=True)
    d0 = ad[(ad.dec == dec) & DES].reset_index(drop=True); d1 = ad[(ad.dec == dec) & HO].reset_index(drop=True)
    co, _ = twfe(d0, ["N"])
    dfx = np.mean([0.0] + [v for c, v in co.items() if c.startswith("day_")])
    pred = np.array([co[f"account_{r.account}"] + dfx + co["N"] * r.N for r in d1.itertuples()])
    base = d1.account.map(d0.groupby("account").apply(lambda x: np.average(x.C, weights=x.polls))).to_numpy()
    e1, e0 = np.abs(d1.C - pred).to_numpy(), np.abs(d1.C - base)
    rng = np.random.default_rng(7); days = d1.day.unique(); diffs = []
    for _ in range(2000):
        idx = np.concatenate([np.where(d1.day == x)[0] for x in rng.choice(days, len(days))])
        diffs.append(e1[idx].mean() - e0.to_numpy()[idx].mean())
    R[f"dec{dec}_Nonly_holdout_pred"] = {"mae_model": round(e1.mean(), 2), "mae_acct_mean": round(e0.mean(), 2),
                                         "diff_ci95": [round(np.percentile(diffs, 2.5), 2), round(np.percentile(diffs, 97.5), 2)]}
    print(R[f"dec{dec}_Nonly_holdout_pred"])
json.dump(R, open(O + "m1_post.json", "w"), indent=1)
