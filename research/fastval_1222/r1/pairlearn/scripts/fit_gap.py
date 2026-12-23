"""Step A: per-trade R gap models, LOSO on calibration setups only. Educational only - not financial advice."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import pl
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
P, W = pl.load(); L = pl.live()
T = pl.pair_table(L, P, W, pl.CAL)
X = pl.features(T, P).fillna(0)
X["minute"] = X.minute.clip(0, 390); X["hold_min"] = X.hold_min.clip(0, 390)
X["spread_bps"] = X.spread_bps.clip(0, 100); X["stop_bps"] = X.stop_bps.clip(0, 2000)
y = T.gap.clip(-1.5, 1.5).values   # winsorise the target only (scoring always uses raw R)
print("pairs", len(T), "trade", (T.src == "trade").sum(), "whatif", (T.src == "whatif").sum(),
      "mean gap trade %.4f whatif %.4f" % (T.gap[T.src == "trade"].mean(), T.gap[T.src == "whatif"].mean()))
cell = lambda d: d.exit_reason.astype(str).str.replace("scaled+", "", regex=False) + "|" + d.side.astype(str) + "|" + d.src


def fit_pred(kind, tr, te):
    if kind == "A0":
        return np.zeros(len(te))
    if kind == "A1":
        return np.full(len(te), np.mean(y[tr]))
    if kind == "A2":
        c = cell(T.iloc[tr]); g = pd.Series(y[tr]).groupby(c.values).agg(["mean", "count"])
        glob = np.mean(y[tr]); k = 30
        shr = (g["mean"] * g["count"] + glob * k) / (g["count"] + k)
        return cell(T.iloc[te]).map(shr).fillna(glob).values
    if kind == "A3":
        m = Ridge(alpha=10.0).fit(X.iloc[tr], y[tr]); return m.predict(X.iloc[te])
    if kind == "A4":
        m = HistGradientBoostingRegressor(max_iter=150, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=80,
                                          random_state=0).fit(X.iloc[tr], y[tr]); return m.predict(X.iloc[te])


res = {}
for kind in ["A0", "A1", "A2", "A3", "A4"]:
    rows = []
    for s in pl.CAL:
        te = np.where(T.setup.values == s)[0]; tr = np.where(T.setup.values != s)[0]
        if not len(te):
            continue
        g = fit_pred(kind, tr, te)
        m = 0.0 if kind == "A0" else 0.005
        corr = T.r.values[te] - g - m
        rows.append(dict(setup=s, n=len(te), bias=float(np.mean(corr - T.live_r.values[te])),
                         bias_trade=float(np.mean((corr - T.live_r.values[te])[T.src.values[te] == "trade"])) if (T.src.values[te] == "trade").any() else np.nan))
    R = pd.DataFrame(rows)
    res[kind] = dict(loso_mean_abs_setup_bias=float(R.bias.abs().mean()), pooled_bias=float((R.bias * R.n).sum() / R.n.sum()),
                     sd_setup_bias=float(R.bias.std()), per_setup=R.round(4).to_dict("records"))
    print(kind, round(res[kind]["loso_mean_abs_setup_bias"], 4), "pooled", round(res[kind]["pooled_bias"], 4), "sd", round(res[kind]["sd_setup_bias"], 4))
json.dump(res, open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/out_A_gap_loso.json", "w"), indent=1)
