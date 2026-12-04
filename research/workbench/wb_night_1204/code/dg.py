import pandas as pd, numpy as np, sys, json
t = pd.read_pickle("/tmp/claude-0/s/804116598332/scratchpad/n1204/tx1204.pkl")
split = json.load(open("/tmp/claude-0/s/804116598332/scratchpad/wbt/split.json"))
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
for pre in sys.argv[1:]:
    g = t[t.setup.str.startswith(pre)].copy()
    s = g.setup.iloc[0]; print("=" * 30, s, len(g), "fit_last", split.get(s, {}).get("fit_last"))
    g["et"] = pd.to_datetime(g.entry_time, utc=True).dt.tz_convert("America/New_York")
    g["xt"] = pd.to_datetime(g.exit_time, utc=True).dt.tz_convert("America/New_York")
    g["tod"] = g.et.dt.hour * 100 + g.et.dt.minute
    g["hold"] = (g.xt - g.et).dt.total_seconds() / 60
    g["xr"] = g.exit_reason.astype(str).str[:12]
    d = g.groupby("date").agg(n=("r", "size"), R=("r", "sum"), win=("r", lambda x: (x > 0).mean()), acct=("account", "first"))
    print(d.round(2).T.to_string())
    g["tb"] = pd.cut(g.tod, [0, 1030, 1100, 1200, 1300, 1400, 1430, 1500, 1600])
    print(g.groupby("tb", observed=True).r.agg(["size", "mean", "sum"]).round(3).T.to_string())
    print(g.groupby("xr").r.agg(["size", "mean", "sum"]).round(3).T.to_string())
    print("mfe/mae losers", g[g.r < 0][["mfe_r", "mae_r", "hold"]].describe().loc[["mean", "50%"]].round(2).to_dict())
    print("mfe/mae winners", g[g.r > 0][["mfe_r", "mae_r", "hold"]].describe().loc[["mean", "50%"]].round(2).to_dict())
    if len(g) < 45:
        print(g.sort_values("et")[["date", "tod", "symbol", "side", "entry", "stop", "target", "exit", "xr", "hold", "mfe_r", "mae_r", "r"]].round(2).to_string(index=False))
