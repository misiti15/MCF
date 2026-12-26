"""B15 S5 stock choice: where the `pick` part (own stock minus 20 similar stocks, same window) comes from, and whether it is an artefact. Run a5_extra.py first. Source: Live. Diagnosis only.
Every line written to results/a5_*.csv is one cell (group x measure) and is counted. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
from lib15 import RES, EXCL, load, stat, flip_p
x = load().merge(pd.read_parquet(RES / "a5_extra.parquet"), on="lot"); N = {}
x["per"] = np.where(x.arena, "ARENA", "PRE"); x["sd"] = np.where(x.side > 0, "long", "short")
def fam(s):
    for k in ("GEN", "heat_fade", "L3", "CWT", "RW", "ULT"):
        if s.startswith(k): return k
    return "others"
x["fam"] = x.setup.map(fam); C = lambda c, b, l: pd.cut(x[c], [-np.inf, *b, np.inf], labels=l).astype(str)
x["open_bin"] = C("since_open", [-.5, 0, .5], ["1 fell >0.5 ATR", "2 fell 0-0.5", "3 rose 0-0.5", "4 rose >0.5"]); x["l30_bin"] = C("last30", [-.2, 0, .2], ["1 fell >0.2 ATR", "2 fell 0-0.2", "3 rose 0-0.2", "4 rose >0.2"])
x["tod"] = C("es", [3600, 9000, 16200], ["1 to 10:30", "2 10:30-12:00", "3 12:00-14:00", "4 after 14:00"]); x["far_bin"] = C("far", list(x.far.quantile([.5, .9])), ["1 near half", "2 50-90%", "3 far 10%"]);
x["hold_bin"] = pd.cut(x["mx"] - x.me, [-1, 5, 30, 120, 400], labels=["1 0-5m", "2 6-30m", "3 31-120m", "4 >120m"]).astype(str); x["D_bin"] = C("D_atr", [.15, .3], ["1 stop <0.15 ATR", "2 0.15-0.3", "3 >0.3"]); x["pick_c3"] = x["pick"].clip(-3, 3); x["placebo_c3"] = x.placebo.clip(-3, 3); x["pick_group"] = x["pick"] + x.group
def tab(name, by, cols, d=None, flip=False):
    rows = []
    for k, g in (x if d is None else d).groupby(["per", "sd", *by]):
        for c in cols:
            s = stat(g[c], g.date); s["clust_t"] = s.pop("t"); rows.append({**dict(zip(["per", "sd", *by], k)), "part": c, **s, **({"flip_p": flip_p(g[c], g.date)} if flip else {})})
    r = pd.DataFrame(rows); r.to_csv(RES / f"a5_{name}.csv", index=False, float_format="%.4f"); N[name] = len(r); print(f"\n== {name} ({len(r)} cells)"); return r
W = ["n", "days", "avg", "wo_best", "best_share", "day_t", "clust_t"]; show = lambda r, by: print(r[["per", "sd", *by, "part", *W, *(["flip_p"] if "flip_p" in r else [])]].round(3).to_string(index=False))
P = ["pick", "state", "trigger"]; FH = ["h60", "heod"]
show(tab("total", [], [*P, "pick_c3", "pick_group", "pick_x1", "pick_e1", "pick_e2", "pick_e1x1", "pick_k10", "pick_k50", "placebo", "placebo_c3", "pre30", "m1", "h5", "h15", "h30", "h60", "h120", "heod", "h60_e1", "heod_e1", "after", "h60_R", "heod_R"], flip=True), [])
show(tab("no1125_sens", [], [*P, *FH], x[~x.date.isin([*EXCL, "2026-11-25"])]), [])
for nm, by in (("family", ["fam"]), ("since_open", ["open_bin"]), ("last30", ["l30_bin"]), ("tod", ["tod"])): r = tab(nm, by, [*P, *FH]); show(r[r.part.isin(["pick", "state", "heod", "h60"])], by)
show(tab("fam_open", ["fam", "rose"], ["pick", "heod"], x.assign(rose=np.where(x.since_open > 0, "rose", "fell"))), ["fam", "rose"])
for nm, by in (("exit", ["exit_reason"]), ("hold", ["hold_bin"]), ("far", ["far_bin"]), ("stopsize", ["D_bin"])): r = tab(nm, by, ["pick", "pick_x1", "pick_e1", "h60", "after"]); show(r[r.part.isin(["pick", "pick_x1"])], by)
# setups: is the spread of setup-level t wider than chance? and same setup PRE v ARENA
rows = []
for (p, s, k), g in x.groupby(["per", "sd", "setup"]):
    if len(g) >= 30 and g.date.nunique() >= 8: rows.append(dict(per=p, sd=s, setup=k, **stat(g["pick"], g.date), heod=stat(g.heod, g.date)["avg"], pick_total=g["pick"].sum()))
q = pd.DataFrame(rows).rename(columns={"t": "clust_t"}); q.to_csv(RES / "a5_setup.csv", index=False, float_format="%.4f"); N["setup"] = len(q)
print("\n== setups >= 30 lots, >= 8 days:", len(q)); print(q.groupby(["per", "sd"]).day_t.agg(n="size", mean="mean", sd="std", below_m2=lambda v: (v < -2).sum(), above_2=lambda v: (v > 2).sum()).round(2))
for p in ("PRE", "ARENA"): z = q[(q.per == p) & (q.sd == "long")].sort_values("pick_total"); print(pd.concat([z.head(6), z.tail(4)])[["per", "setup", "n", "days", "avg", "wo_best", "best_share", "day_t", "heod", "pick_total"]].round(3).to_string(index=False))
a = q.pivot(index=["sd", "setup"], columns="per", values="avg").dropna(); print("same setup pick, PRE v ARENA correlation:", {s: (len(v), round(v.corr(method="spearman").iloc[0, 1], 2)) for s, v in a.groupby("sd")}); N["corr"] = 2
# ARENA minus PRE and long minus short, day-clustered
rows = []
for s in ("long", "short"):
    for c in [*P, *FH]:
        A, B = (stat(g[c], g.date) for g in (x[(x.sd == s) & x.arena], x[(x.sd == s) & ~x.arena])); rows.append(dict(cmp=f"{s} ARENA-PRE", part=c, diff=A["avg"] - B["avg"], t=(A["avg"] - B["avg"]) / np.hypot(A["se"], B["se"])))
for p in ("PRE", "ARENA"):
    g = x[x.per == p]; nl, ns = (g.side > 0).sum(), (g.side < 0).sum()
    for c in [*P, *FH]:
        v = g[c] * np.where(g.side > 0, 1 / nl, -1 / ns); d = v.groupby(g.date).sum(); d_ = d.to_numpy() * len(d); rows.append(dict(cmp=f"{p} long-short", part=c, diff=d.sum(), t=d_.mean() / (d_.std(ddof=1) / len(d) ** .5), flip_p=flip_p(d_, d.index)))
r = pd.DataFrame(rows); r.to_csv(RES / "a5_diff.csv", index=False, float_format="%.4f"); N["diff"] = len(r); print(r.round(3).to_string(index=False)); print("\nCELLS", N, "total", sum(N.values()))
