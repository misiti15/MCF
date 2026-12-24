"""B4 step 2: apply the PREREG 'Finalists and bars' rule to the 124 trading configs (FIT only) and freeze results/finalists.json.
Each finalist is rebuilt from lib.py and must match the grid file. Educational only - not financial advice."""
import json, os
import pandas as pd
import lib
R = lib.RES; g = pd.read_csv(f"{R}/t1_grid_fit.csv"); t = pd.read_csv(f"{R}/t3_fit.csv"); b2 = pd.read_csv(f"{R}/t2_fit.csv")
p = g.config.str.split("|", expand=True)
a = pd.DataFrame(dict(test="T1", config=g.config, leg=p[1], form=p[2], mean=g.full_bp, t=g.full_t, min_days=g.min_full_year))
c = t.test + "|" + t.c.astype(str) + "|" + t.leg + "|hed|" + t.condition.fillna("none") + "|eod|" + t.direction
a = pd.concat([a, pd.DataFrame(dict(test=t.test, config=c, leg=t.leg, form="hed", mean=t.net_bp, t=t.net_t, min_days=t.min_days_full_year))], ignore_index=True)
assert len(a) == 124 and a.config.is_unique and a.t.notna().all()
best = a.loc[a.groupby(["leg", "form"]).t.idxmax()].copy()
best["qualifies"] = (best["mean"] > 0) & (best.min_days >= 40)
print(best.to_string())
d = lib.load("FIT"); fin = []
for _, b in best[best.qualifies].iterrows():
    assert b.test == "T1"; tm, leg, form, stren, hold, dr = b.config.split("|"); s = lib.side(leg, dr); cm = int(tm[:2]) * 60 + int(tm[3:])
    x = lib.pick(d[d.c == cm], leg); x = x[x.z.abs() >= 2] if stren == "strong" else x
    def ser(form, cost, entry="e"):
        r = s * lib.gross(x, form, hold, entry)
        return pd.Series((r - (x[cost] if cost else 0)).values, index=x.date.values).dropna()
    k = ("cost_h", "cost_h_sf") if form == "hed" else ("cost", "cost_sf")
    ru = pd.Series(x.r_unit.values, index=x.date.values); out = {}
    for nm, q in (("before_cost", None), ("spread_fees_only", k[1]), ("full_cost", k[0])):
        n = ser(form, q); m = lib.summary(n); mr = lib.summary(n / ru.reindex(n.index))
        out[nm] = dict(bp=round(m["mean"], 2), day_t=round(m["t"], 2), R=round(mr["mean"], 4), R_day_t=round(mr["t"], 2))
        if q == k[0]:
            y = n.groupby(n.index.str[:4]); out["fit"] = dict(days=m["n"], se_bp=round(m["se"], 2), wo_best_day_bp=round(m["wo1"], 2),
                wo_best_2_days_bp=round(m["wo2"], 2), best_day_share=round(m["best_share"], 3), R_wo_best_day=round(mr["wo1"], 4), R_wo_best_2_days=round(mr["wo2"], 4),
                year_bp=y.mean().round(2).to_dict(), year_days=y.size().to_dict(), unseen_2016_20_bp=round(n[n.index < "2021"].mean(), 2))
    G = g.set_index("config").loc[b.config]
    assert abs(out["full_cost"]["bp"] - G.full_bp) < .011 and abs(out["full_cost"]["day_t"] - G.full_t) < .011 and out["fit"]["days"] == G.trades
    assert min(v for y, v in out["fit"]["year_days"].items() if y != "2016") >= 40
    tw = {nm: lib.summary(ser("hed", q)) for nm, q in (("before_cost", None), ("full_cost", "cost_h"))}
    out["fit"]["hedged_twin"] = {n: dict(bp=round(v["mean"], 2), day_t=round(v["t"], 2)) for n, v in tw.items()}
    fin.append(dict(id=b.config, test="T1", c=tm, c_minutes=cm, leg=leg, form=dict(out="outright", hed="SPY-hedged")[form], strength="z >= 2" if leg == "leader" and stren == "strong" else "z <= -2" if stren == "strong" else "every day",
        names="CORE", min_names=8, condition=None, direction=dr, position="long" if s > 0 else "short", side=s,
        entry="open of the bar starting at c + 5 minutes; missing bar = no trade", exit="60 minutes after entry" if hold == "60" else "15:55",
        cost="lib.leg_cost, column " + k[0], lib_call=f"pick(d[c=={cm}], '{leg}') with |z|>=2; {s:+d} * gross(form='{form}', hold='{hold}', entry='e') - {k[0]}",
        warning="MARKET DRIFT risk: FIT gain is mostly SPY falling and 2020; about zero or negative in R", **out))
out = dict(source="10-year ETF bars, event-study returns, FIT 2016-04..2021-12 only", configs_considered=124, finalists=fin,
    t2_survivors=b2[b2.bh_q <= .10].to_dict("records") , best_fit_config_if_none=None,
    best_per_cell=best.round(3).to_dict("records"),
    note="PREREG rule applied as written, in bp: best FIT day t after full cost per leg x form over T1 + T3 + T3b, FIT mean > 0, >= 40 days in every full FIT year (2017-2021). "
         "Both hedged cells have no finalist. best_fit_config_if_none is null because finalists exist. t2_survivors: 10% false-discovery control on FIT, none passed. "
         "Frozen before any VALID / TEST outcome was scored. Educational only - not financial advice.")
assert len(b2) == 46 and len(out["t2_survivors"]) == b2.bh10.sum()
json.dump(out, open(f"{R}/finalists.json", "w"), indent=1, default=lambda v: v.item()); print(json.dumps(out["finalists"], indent=1), out["t2_survivors"])
