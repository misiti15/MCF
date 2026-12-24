"""Shared scoring for T3. Educational only - not financial advice."""
import numpy as np, pandas as pd
from clock import Clock
def add_models(X, C):
    """K0/K1/K2/K* fetch seconds; own family hidden; X needs account day t sym strat fam side srank oi fetch."""
    lag, how = [], []
    for r in X.itertuples():
        lag.append(C.lag_seconds(r.account, r.day, r.t, r.sym, r.fam, (r.srank, r.oi), "K2")); how.append(C.last)
    X = X.copy(); X["K2_lag"], X["how"] = lag, how
    for k in ("K3a", "K3b"):                                # [added]
        X[k + "_lag"] = [C.lag_seconds(r.account, r.day, r.t, r.sym, r.fam, (r.srank, r.oi), k) for r in X.itertuples()]
    for m, l in (("K0", 0.0), ("K1", C.k1), ("K2", X.K2_lag), ("K3a", X.K3a_lag), ("K3b", X.K3b_lag)):
        X[m] = (X.t + pd.to_timedelta(l, unit="s")).dt.floor("s").astype("datetime64[ns, UTC]").astype("int64")
    X["Kstar"] = X.fetch.dt.floor("s").astype("datetime64[ns, UTC]").astype("int64")
    return X
def gate(b, a, ref, stop):      # runner._realism: bps rounded to 0.1, > 30; spread / |ref - stop| > 0.25. True = skip
    sp = a - b; risk = np.abs(ref - stop)
    return (np.round(sp / ((a + b) / 2) * 1e4, 1) > 30) | ((risk > 0) & (sp / np.where(risk > 0, risk, 1) > 0.25))
MODELS = ["K0", "K1", "K2", "Kstar", "K3a", "K3b"]   # K3a / K3b [added]
def score_rows(X, cache):
    X = X.copy(); X["g_rec"] = gate(X.bid.values, X.ask.values, X.ref.values, X.stop.values)
    for m in MODELS:
        V = [cache[(s, k)] for s, k in zip(X.sym, X[m])]     # KeyError = never fetched: stop
        b = np.array([v[0] if v else np.nan for v in V], float); a = np.array([v[1] if v else np.nan for v in V], float)
        g = gate(b, a, X.ref.values, X.stop.values); no = np.isnan(b)
        X[m + "_none"], X[m + "_g"] = no, g
        X[m + "_ok"] = np.where(no, False, g == X.g_rec.values)      # A5: no SIP quote = disagreement
    return X
def summary(X):
    out = {"rows": len(X), "sessions": int(X.day.nunique()), "always_pass_agree": round(100 * (~X.g_rec).mean(), 2), "recorded_skip_rate": round(100 * X.g_rec.mean(), 2)}
    for m in MODELS:
        ok = X[m + "_ok"].astype(float); g = X[m + "_g"]; n = X[m + "_none"]
        out[m] = {"agree": round(100 * ok.mean(), 2), "session_equal": round(100 * ok.groupby(X.day).mean().mean(), 2),
                  "sip_skips_live_passed": round(100 * (g & ~X.g_rec & ~n).mean(), 2), "sip_passes_live_skipped": round(100 * (~g & X.g_rec & ~n).mean(), 2), "no_sip": int(n.sum())}
    return out
