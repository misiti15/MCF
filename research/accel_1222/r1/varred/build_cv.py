"""Build per-trade control variates (CV-A..E inputs). Educational only - not financial advice."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import truth
ss, tr, wi, _, _ = truth.load(extra=True)
tr = tr.reset_index(drop=True)
tr["sgn"] = np.where(tr.side == "long", 1, -1)
tr["bucket"] = pd.to_datetime(tr.entry_time).dt.floor("30min").dt.strftime("%H:%M")

def loo(df, keys, val, base):
    """trade-weighted mean of val over rows with same keys but OTHER family. returns (mean, count)."""
    g_all = df.groupby(keys)[val].agg(["sum", "size"])
    g_fam = df.groupby(keys + ["family"])[val].agg(["sum", "size"])
    a = g_all.reindex(pd.MultiIndex.from_frame(base[keys])).to_numpy()
    f = g_fam.reindex(pd.MultiIndex.from_frame(base[keys + ["family"]])).fillna(0).to_numpy()
    s, n = a[:, 0] - f[:, 0], a[:, 1] - f[:, 1]
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, s / n, np.nan), n

tr["X_A"], tr["n_A"] = loo(tr, ["date", "side"], "r", tr)
xb, nb = loo(tr, ["date", "side", "bucket"], "r", tr)
tr["X_B"] = np.where(nb >= 10, xb, tr.X_A)
# CV-E: live + what-if (gross, no costs) of other families
w = wi.copy(); w["side"] = np.where(w.side.astype(str).isin(["1", "long"]), "long", "short")
w = w.rename(columns={"r_whatif_gross": "r"})[["date", "side", "family", "r"]]
pool = pd.concat([tr[["date", "side", "family", "r"]], w], ignore_index=True)
tr["X_E"], _ = loo(pool, ["date", "side"], "r", tr)
# CV-C SPY over the hold
spy = pd.read_csv("spy_1m.csv")
spy["t"] = pd.to_datetime(spy.t, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
spy = spy.sort_values("t")
def px(times):
    q = pd.DataFrame({"t": pd.to_datetime(times).dt.floor("min"), "i": range(len(times))}).sort_values("t")
    m = pd.merge_asof(q, spy, on="t", direction="backward", tolerance=pd.Timedelta("15min"))
    return m.sort_values("i").c.to_numpy()
pe, px_ = px(tr.entry_time), px(tr.exit_time)
tr["X_C"] = tr.sgn * (px_ / pe - 1) * 100
print("missing X_A", tr.X_A.isna().mean(), "X_C", tr.X_C.isna().mean(), "X_E", tr.X_E.isna().mean())
tr[["account", "setup", "family", "side", "date", "entry_time", "r", "X_A", "n_A", "X_B", "X_C", "X_E"]].to_csv("trades_cv.csv", index=False)
