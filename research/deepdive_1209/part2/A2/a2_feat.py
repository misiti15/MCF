"""P2-A2 features: SPY bounce/drop off its running 09:50+ low/high at the decision bar (both sources, same definition),
Live crowding proxy rebuilt like the backtest one, and the SPY path per Live date. Educational only - not financial advice."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
import research.history2y.lib as lib
A = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2"


def bd(df):   # df: date, tod, spy_fo (tod 950..1500) -> adds bounce, drop
    df = df.sort_values(["date", "tod"]).copy()
    g = df.groupby("date").spy_fo
    df["bounce"] = df.spy_fo - g.cummin(); df["drop"] = g.cummax() - df.spy_fo
    return df


# backtest SPY path
ms = [m for m in lib.months() if "2024-10" <= m <= "2026-10" and m not in lib.LOCKED_MONTHS]
ctx = pd.concat([lib.load_context(m)[["date", "tod", "spy_fo"]] for m in ms]); ctx["date"] = ctx.date.astype(str)
ctx = bd(ctx[(ctx.tod >= 950) & (ctx.tod <= 1500)])
assert not ctx.date.between("2024-11-01", "2025-02-28").any()
ctx.to_parquet(A + "/A2/work/spy_bt.parquet")
bt = pd.read_csv(A + "/pack/bt_trades.csv.gz", low_memory=False)
bt = bt[bt.sim_split.isin(["FIT", "VALIDATE"]) & bt.book_proxy_ok]
bt = bt[["setup", "symbol", "date", "tod", "side", "r_lr8", "sim_split", "studyset_same_dir_sigs_prev60m", "geom"]].rename(
    columns={"studyset_same_dir_sigs_prev60m": "crowd"})
bt = bt.merge(ctx[["date", "tod", "bounce", "drop"]], on=["date", "tod"], how="left")
bt.to_parquet(A + "/A2/work/bt_aug.parquet")

# Live SPY path (Alpaca 5-min SIP); bar timestamp = bar start (UTC) -> close tod in ET
b = pd.read_parquet(A + "/live_work/bars5.parquet")
s = b[b.symbol == "SPY"].copy()
ts = pd.to_datetime(s.timestamp).dt.tz_convert("America/New_York")
s["date"] = ts.dt.date.astype(str); s["start"] = ts.dt.hour * 100 + ts.dt.minute
op = s[s.start == 930].set_index("date").open
ce = ts + pd.Timedelta(minutes=5); s["tod"] = ce.dt.hour * 100 + ce.dt.minute
s["spy_fo"] = (s.close / s.date.map(op) - 1) * 100
sl = bd(s[(s.tod >= 950) & (s.tod <= 1500) & s.spy_fo.notna()][["date", "tod", "spy_fo"]])
sl.to_parquet(A + "/A2/work/spy_live.parquet")
lv = pd.read_csv(A + "/pack/live_trades.csv.gz", low_memory=False)
lv = lv[lv.dup_first.astype(bool)].copy()
tm = (lv.tod // 100) * 60 + lv.tod % 100
out = np.zeros(len(lv), int)
for (dt, sd), ix in lv.groupby(["date", "side"]).indices.items():
    m = tm.to_numpy()[ix]; o = np.argsort(m, kind="stable"); mo = m[o]
    out[ix[o]] = np.searchsorted(mo, mo, side="left") - np.searchsorted(mo, mo - 60, side="left")
lv["crowd"] = out
lv = lv.merge(sl[["date", "tod", "bounce", "drop"]], on=["date", "tod"], how="left")
lv.to_parquet(A + "/A2/work/live_aug.parquet")
print(len(bt), bt.bounce.isna().mean().round(4), len(lv), lv.bounce.isna().mean().round(4), lv.window.value_counts().to_dict())
print("Live crowd pctl pre_1102:", lv[lv.window == "pre_1102"].groupby("side").crowd.quantile([.8, .9, .95]).to_dict())
print("BT crowd pctl FIT:", bt[bt.sim_split == "FIT"].groupby("side").crowd.quantile([.8, .9, .95]).to_dict())
