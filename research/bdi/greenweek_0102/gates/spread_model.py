"""GW17 Part B step 2: SPREAD PROXY. log(spread_bps) ~ log price + log adv + tod bucket (OLS, normal residual), fitted on Live
decision-time quotes 12-02..12-15 (journal signals' info.spread_bps), validated on 12-16..12-31. adv = universe.csv adv
(newest, 2027-01-01 build; not point-in-time - labelled). Writes OUT/spread_model.json. Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd
D, O = sys.argv[1], sys.argv[2]
s = pd.read_parquet(f"{D}/sig.parquet")
s["sp"] = s["info"].fillna("").map(lambda x: json.loads(x).get("spread_bps") if x.startswith("{") else None).astype(float)
s = s[s.sp.notna() & (s.sp > 0) & (s.ref_price > 0)].copy()
u = pd.read_csv(f"{D}/universe.csv", usecols=["symbol", "adv"])
s = s.merge(u, on="symbol", how="inner")
s["hm"] = pd.to_datetime(s.ts, utc=True, format="mixed").dt.tz_convert("America/New_York")
s["tod"] = s.hm.dt.hour * 100 + s.hm.dt.minute
s["stop_bps"] = (s.ref_price - s.stop).abs() / s.ref_price * 1e4
s = s.drop_duplicates(["symbol", "ts"])
BK = [0, 1000, 1100, 1300, 1430, 2400]
def X(price, adv, tod):
    b = np.digitize(tod, BK[1:-1])
    cols = [np.ones(len(price)), np.log(price), np.log(adv)] + [(b == i).astype(float) for i in range(1, len(BK) - 1)]
    return np.column_stack(cols)
fit, val = s[s.day <= "2026-12-15"], s[s.day > "2026-12-15"]
beta, *_ = np.linalg.lstsq(X(fit.ref_price.values, fit.adv.values, fit.tod.values), np.log(fit.sp.values), rcond=None)
res = np.log(fit.sp.values) - X(fit.ref_price.values, fit.adv.values, fit.tod.values) @ beta
sig = float(res.std())
from math import erf, sqrt
def p_pass(price, adv, tod, stop_bps):
    mu = X(np.asarray(price, float), np.asarray(adv, float), np.asarray(tod, float)) @ beta
    lim = np.log(np.minimum(30.0, 0.25 * np.asarray(stop_bps, float)))
    z = (lim - mu) / sig
    return 0.5 * (1 + np.vectorize(erf)(z / sqrt(2)))
vp = p_pass(val.ref_price, val.adv, val.tod, val.stop_bps)
act = ((val.sp <= 30) & (val.sp <= 0.25 * val.stop_bps)).values
from itertools import combinations
def auc(p, y):
    r = pd.Series(p).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
dec = pd.qcut(vp, 10, labels=False, duplicates="drop")
cal = pd.DataFrame({"pred": vp, "act": act, "d": dec}).groupby("d").agg(pred=("pred", "mean"), act=("act", "mean"), n=("act", "size")).round(3)
out = {"beta": beta.tolist(), "sigma": sig, "tod_buckets": BK, "n_fit": len(fit), "n_val": len(val),
       "val_auc": round(auc(vp, act), 3), "val_pred_pass": round(float(vp.mean()), 3), "val_act_pass": round(float(act.mean()), 3),
       "val_corr_logspread": round(float(np.corrcoef(X(val.ref_price.values, val.adv.values, val.tod.values) @ beta, np.log(val.sp.values))[0, 1]), 3),
       "calibration_deciles": cal.reset_index().to_dict("records"),
       "note": "universe.csv adv is the 2027-01-01 build (not point-in-time); Live rows are signals that reached the quote check (borrow skips have no quote)"}
json.dump(out, open(f"{O}/spread_model.json", "w"), indent=1); print(json.dumps({k: v for k, v in out.items()}, indent=1))
