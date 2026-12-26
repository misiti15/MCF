"""B15 S5 follow-up checks on `pick`: bid-ask bounce at the entry close, funds v single stocks, other yardsticks, same setups in both periods, PRE by month, how pick and group offset each other, choice (60-minute hold) v exit timing.
Run a5_extra.py first. Source: Live. Diagnosis only. Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.environ["MCF_ROOT"])
from mcf.longhold.signals import etf_set
from lib15 import RES, load, stat, flip_p
x = load().merge(pd.read_parquet(RES / "a5_extra.parquet"), on="lot"); x["per"] = np.where(x.arena, "ARENA", "PRE"); x["sd"] = np.where(x.side > 0, "long", "short"); E = etf_set(); x["etf"] = np.where(x.symbol.isin(E), "fund", "stock"); R = []
def add(tag, g, c, **k): s = stat(g[c], g.date); s["clust_t"] = s.pop("t"); R.append(dict(check=tag, **k, part=c, **s))
def q(v):
    try: return json.JSONDecoder().raw_decode(v)[0]
    except Exception: return {}
m = x.meta.map(q); x["bid"], x["ask"], x["age"] = (pd.to_numeric(m.map(lambda d: d.get(k)), errors="coerce") for k in ("bid", "ask", "quote_age_s")); mid = (x.bid + x.ask) / 2
# bars are dividend/split adjusted, quotes are not: compare close and quote only where they agree within 0.5% (returns elsewhere are not affected)
x["half_spread_R"] = (x.ask - x.bid) / 2 / x.D; ok = (x.ask >= x.bid) & (x.bid > 0) & ((x.ask - x.bid) / mid < .01) & (x.age < 5)
B = []
from build import S
for d, g in x[ok].groupby("date"):
    b = pd.read_parquet(S / f"bars/1min-{d}.parquet", columns=["symbol", "ts", "close"], filters=[("symbol", "in", list(g.symbol.unique()))]); t = b.ts.dt.tz_convert("America/New_York"); b["m"] = t.dt.hour * 60 + t.dt.minute - 570; C = b[(b.m >= 0) & (b.m < 390)].pivot(index="m", columns="symbol", values="close").reindex(range(390)).ffill()
    B.append(pd.Series([C[s].iloc[k - 1] if k > 0 else np.nan for s, k in zip(g.symbol, g.me)], g.index))
x["close0"] = pd.concat(B); x["close_v_mid2"] = np.where(ok & ((x.close0 / mid - 1).abs() < .005), x.side * (x.close0 - mid) / x.D, np.nan); print("medians", x.groupby(["per", "sd"]).close_v_mid2.median().round(4).to_dict()); print("quotes usable", int(ok.sum()), "of", len(x))
for (p, s), g in x.groupby(["per", "sd"]):
    for c in ("close_v_mid2", "half_spread_R"): add("bounce", g[ok[g.index]], c, per=p, sd=s, cut="usable quote")
    for e, h in g.groupby("etf"): [add("fund_v_stock", h, c, per=p, sd=s, cut=e) for c in ("pick", "group", "pick_x1", "h60", "heod")]
    g = g.assign(own_v_avg=g.w * (g.ret_own - g.ret_avg), own_v_spy1=g.w * (g.ret_own - g.ret_spy), own_v_betaspy=g["pick"] + g.group, similar_v_avg=g.w * (g.ret_sim - g.ret_avg), exit_timing_R=g["pick"] - g.h60_R)
    for c in ("own_v_avg", "own_v_spy1", "own_v_betaspy", "similar_v_avg", "group", "h60_R", "exit_timing_R"): add("yardstick", g, c, per=p, sd=s, cut="all")
    z = g.groupby("date")[["pick", "group", "market", "r"]].mean(); print(p, s, "day-mean corr: pick-group", round(z["pick"].corr(z.group), 2), "pick-market", round(z["pick"].corr(z.market), 2), "pick-net", round(z["pick"].corr(z.r), 2), "lot corr pick-group", round(g["pick"].corr(g.group), 2))
for (mo, s), g in x.groupby([x.date.str[:7], "sd"]): [add("month", g[g.per == p], "pick", per=p, sd=s, cut=mo) for p in g.per.unique()]
# same setups in both periods
for s, g in x.groupby("sd"):
    n = g.groupby(["setup", "per"]).size().unstack(fill_value=0); keep = n[(n.ARENA >= 10) & (n.PRE >= 10)]; W = 2 / (1 / keep.ARENA + 1 / keep.PRE); a = g[g.setup.isin(keep.index)]
    for p, h in a.groupby("per"): add("same_setup", h, "pick", per=p, sd=s, cut="in both")
    b = g[g.arena & ~g.setup.isin(keep.index)]; add("same_setup", b, "pick", per="ARENA", sd=s, cut="ARENA only"); v = a.groupby(["setup", "per"])["pick"].mean().unstack(); d = v.ARENA - v.PRE; print(s, "same setups", len(keep), "harmonic-weighted ARENA-PRE pick", round((d * W).sum() / W.sum(), 3), "setups up", int((d > 0).sum()))
# ARENA longs, GEN by market gate and largest setups left out one at a time
g = x[x.arena & (x.side > 0)]; T = g.groupby("setup")["pick"].sum().sort_values(ascending=False); print("ARENA long pick total", round(T.sum(), 1), "setups", len(T), "positive", int((T > 0).sum()), "top 3 share", round(T.head(3).sum() / T.sum(), 2)); add("leave_top3_out", g[~g.setup.isin(T.index[:3])], "pick", per="ARENA", sd="long", cut="without top 3 setups")
r = pd.DataFrame(R); r.to_csv(RES / "a5_checks.csv", index=False, float_format="%.4f"); print(r[["check", "per", "sd", "cut", "part", "n", "days", "avg", "wo_best", "best_share", "day_t", "clust_t"]].round(3).to_string(index=False)); print("CELLS", len(r) + 16 + 2 + 1 + 4)
