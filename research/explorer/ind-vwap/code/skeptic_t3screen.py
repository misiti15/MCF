"""Skeptic for I1 / T3, 2-year screen part + Live against screen. Own statistics (skeptic_t3screen_live.py), saved signals re-read; no import from t3_screen.py / t3_live.py.
usage: skeptic_t3screen.py SCRATCH RESULTS     Sources: 2-year screen (screen costs) and Live (LR8), never pooled. Educational only - not financial advice."""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from skeptic_t3screen_live import z_, ols, full, dem
S, RES = Path(sys.argv[1]), Path(sys.argv[2]); pd.set_option("display.width", 260, "display.max_columns", 40)
R = pd.read_csv(RES / "t3_live_rules.csv").set_index("setup"); t = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(S / "screen/ck/*.sig")))], ignore_index=True); t["group"] = t.setup.map(R.group); t["date"] = t.date.astype(str)
print("signals", len(t), t.setup.nunique(), "sessions", t.date.nunique(), t.date.min(), t.date.max(), t.date.str[:7].value_counts().sort_index().to_dict(), "dup setup-stock-day", t.duplicated(["setup", "symbol", "date"]).sum(), "cost check: best/worst R", t.groupby("geom").r.agg(["min", "max", "mean"]).round(2).to_dict("index")); print("signals before 09:50 or after 15:00", ((t.tod < 950) | (t.tod > 1500)).sum())
L = pd.read_pickle(S / "skeptic_t3screen/live.pkl").rename(columns={"strategy": "setup"}); L["group"] = L.setup.map(R.group); G = L[L.acct == "graveyard"].copy(); L = L[L.acct != "graveyard"].copy(); M, C, PS = [], [], []
t["ds"] = t.date + t.side.astype(str); L["ds"] = L.date + L.side.astype(str); t["b"] = t.tod
for x in ("v_sd", "v_datr"):
    for g in ("USES", "NOT"):
        u = z_(t[t.group == g], x); M.append(full(u, "main (re-derived)", reading=x, group=g))
        for nm, kw in (("setup + day x side fixed effects", dict(fe=("setup", "ds"))), ("setup x day fixed effects", dict(fe=(("setup", "date"),)))): M.append(dict(reading=x, group=g, test=nm, **ols(u, **kw)[0]))
        v = z_(t[t.group == g].drop_duplicates(["symbol", "side", "date", "tod"]), x); M.append(full(v, "one signal per symbol, side, bar", reading=x, group=g))
        # Live against screen on the SAME setups; screen setups weighted as they traded Live
        l = z_(L[L.group == g], x); both = set(l.setup) & set(u.setup); l2, u2 = l[l.setup.isin(both)], u[u.setup.isin(both)]; a, b = ols(l2)[0], ols(u2)[0]
        pl, pu = ({s: (float((k.z - k.z.mean()) @ k.r / ((k.z - k.z.mean()) ** 2).sum()), len(k)) for s, k in q.groupby("setup")} for q in (l2, u2)); D = pd.DataFrame(dict(live=pd.Series({s: v[0] for s, v in pl.items()}), scr=pd.Series({s: v[0] for s, v in pu.items()}), n=pd.Series({s: v[1] for s, v in pl.items()}), ns=pd.Series({s: v[1] for s, v in pu.items()})))
        w = u2.setup.map(D.n / D.ns); z, y = dem(u2, u2.z, ("setup",)), dem(u2, u2.r, ("setup",)); Q = (w * z * z).sum(); bw = (w * z * y).sum() / Q; i = pd.Series((w * z * (y - bw * z) / Q).to_numpy()).groupby(u2.date.to_numpy()).sum(); sw = np.sqrt((i ** 2).sum() * len(i) / (len(i) - 1)); k = D[(D.n >= 50) & (D.ns >= 50)]
        C.append(dict(reading=x, group=g, setups=len(both), live=a["slope"], live_t=a["t"], screen=b["slope"], screen_t=b["t"], screen_live_weights=bw, slw_t=bw / sw, live_minus_screen=a["slope"] - bw, t_gap=(a["slope"] - bw) / np.hypot(a["se"], sw), same_sign=((D.live > 0) == (D.scr > 0)).mean(), rank_corr=D.live.corr(D.scr, method="spearman"), setups50=len(k), same_sign50=((k.live > 0) == (k.scr > 0)).mean(), rank_corr50=k.live.corr(k.scr, method="spearman"), live_pos=(D.live > 0).mean(), scr_pos=(D.scr > 0).mean()))
M = pd.DataFrame(M); C = pd.DataFrame(C); M.round(5).to_csv(RES / "skeptic_t3screen_main.csv", index=False); C.round(5).to_csv(RES / "skeptic_t3screen_live_vs_screen.csv", index=False)
print(M[["reading", "group", "test", "n", "days", "setups", "slope", "lo", "hi", "t", "best_day", "best_share", "wo_best", "low", "mid", "high", "hl", "hl_se", "auc"]].round(4).to_string()); print(C.round(3).T.to_string())
# Live without 11-25, by side, by era; month sign; Graveyard
X = []
for x in ("v_sd", "v_datr"):
    for g in ("USES", "NOT"):
        u = z_(L[L.group == g], x)
        for nm, q in (("no 11-25", u.date != "2026-11-25"), ("shorts", u.side == -1), ("shorts no 11-25", (u.side == -1) & (u.date != "2026-11-25")), ("longs", u.side == 1), ("Oct", u.date < "2026-11"), ("Nov", u.date.str[:7] == "2026-11"), ("Dec", u.date >= "2026-12"), ("pre 12-02", u.date < "2026-12-02"), ("from 12-02", u.date >= "2026-12-02")): X.append(dict(reading=x, group=g, cut=nm, **ols(u[q])[0]))
        X.append(dict(reading=x, group=g, cut="GRAVEYARD", **ols(z_(G[G.group == g], x))[0]))
        X.append(dict(reading=x, group=g, cut="GRAVEYARD day x side FE", **ols(z_(G.assign(ds=G.date + G.side.astype(str))[G.group == g], x), fe=("setup", "ds"))[0]))
X = pd.DataFrame(X); X.round(5).to_csv(RES / "skeptic_t3screen_cuts.csv", index=False); print(X.round(3).to_string())
# described width reading (their reading, own statistic): unsigned
th = pd.read_pickle(S / "t3live/t3_trades.pkl"); th["group"] = th.setup.map(R.group); th = th[th.account != "Graveyard"]; th["ds"] = th.date + th.side.astype(str); th["v_width"] *= th.side
for g in ("USES", "NOT"): u = z_(th[th.group == g], "v_width"); print("v_width", g, {k: round(v, 4) for k, v in ols(u)[0].items()}, "| day x side FE", {k: round(v, 4) for k, v in ols(u, fe=("setup", "ds"))[0].items() if k in ("slope", "t")})
# readings rebuilt from bars1 for a fresh sample, two-sided check of the cut-off: bars that START before the signal minute
have = {Path(f).stem for f in glob.glob(str(S / "bars1/*.parquet"))}; q = t[t.symbol.isin(have)].sample(500, random_state=77).sort_values("symbol"); o = []
for s, k in q.groupby("symbol"):
    b = pd.read_parquet(S / f"bars1/{s}.parquet"); 
    if "t" in b: b = b.set_index("t")
    b = b.tz_convert("America/New_York").sort_index()
    for r in k.itertuples():
        T = pd.Timestamp(f"{r.date} {r.tod // 100:02d}:{r.tod % 100:02d}", tz="America/New_York"); 
        for cut in (0, 1): p = b[(b.index >= T.normalize() + pd.Timedelta(minutes=570)) & (b.index < T + pd.Timedelta(minutes=cut))]; tp = (p.high + p.low + p.close) / 3; w = p.volume / p.volume.sum(); m = (tp * w).sum(); o.append((cut, r.v_sd, np.clip((p.close.iloc[-1] - m) / np.sqrt((w * (tp - m) ** 2).sum()), -8, 8)))
o = pd.DataFrame(o, columns=["cut", "saved", "own"]); print("rebuilt v_sd: max gap with bars ended by the signal", (o.saved - o.own)[o.cut == 0].abs().max(), "| if one unfinished bar were used, median gap", (o.saved - o.own)[o.cut == 1].abs().median())
# rule table: setups counted as NOT although their own rule text / layers read the stock's VWAP
print(R.loc[["LD3-st2-idxturn-t05s1-long", "LD5-st2-breadthup-t05s1-long"], ["live_trades", "group", "by", "mask_fires", "mask_changed"]]); fix = ["LD3-st2-idxturn-t05s1-long", "LD5-st2-breadthup-t05s1-long"]; t.loc[t.setup.isin(fix), "group"] = "USES"; print("signals moved", t.setup.isin(fix).sum())
for x in ("v_sd", "v_datr"):
    for g in ("USES", "NOT"): e = ols(z_(t[t.group == g], x))[0]; print("screen, the two moved to USES", x, g, round(e["slope"], 4), round(e["t"], 2))
B = L[(pd.to_datetime(L.signal_time, utc=True, format="mixed") > pd.to_datetime(L.entry_time, utc=True, format="mixed"))]; print("Live trades with signal stamped after entry", len(B)); print(B[["acct", "setup", "symbol", "signal_time", "entry_time", "r"]].head(8).to_string())
