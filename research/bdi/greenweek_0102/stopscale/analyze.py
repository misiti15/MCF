"""GW12 Leg A scoring per PREREG.md. Usage: python analyze.py ROOT WALK3.parquet OUTDIR [exitspread]
exitspread (AMENDMENTS A1, post hoc sensitivity): also charge half the logged decision spread at non-target exits.
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT, WALK, OUT = sys.argv[1:4]
XS = len(sys.argv) > 4 and sys.argv[4] == "exitspread"
sys.path.insert(0, ROOT)
from mcf.analytics.robust import day_t, wo_top_days

x = pd.read_parquet(WALK)
if XS:   # half spread (bps of exit price) on shares_m at stop / market exits, in R
    hs = x.spread_bps.fillna(x.spread_bps.median()) / 2 / 1e4
    x["net_m"] = x.net_m - np.where(x.kind != 2, hs * x.px * (x.shares / x.m) / x.risk_usd, 0.0)
W = x.pivot_table(index="k", columns="m", values="net_m")
meta = x[x.m == 1.0].set_index("k")[["strategy", "account", "date", "tod", "xt"]]
W = W.join(meta)
MS = [1.25, 1.5]
H1 = W.date <= "2026-12-15"


def rob(r, d):
    days = {}
    for v, dd in zip(r, d):
        a = days.setdefault(dd, [0, 0.0]); a[0] += 1; a[1] += v
    n = len(r); tot = float(np.sum(r))
    best = max(days.items(), key=lambda kv: kv[1][1])
    wo = (tot - best[1][1]) / (n - best[1][0]) if n > best[1][0] else None
    share = best[1][1] / tot if tot > 0 else None
    return dict(n=n, days=len(days), avg=tot / n, wo_best=wo, best_share=share,
                day_t=day_t([v[1] / v[0] for v in days.values()]), wo_top2=wo_top_days(days, 2))


def paired(a, b, d):
    dd = pd.Series(np.asarray(b) - np.asarray(a)).groupby(np.asarray(d)).mean()
    return float(np.mean(np.asarray(b) - np.asarray(a))), day_t(dd.values)


res = {"pooled": {}, "per_setup": [], "exitspread": XS}
base = rob(W[1.0].values, W.date.values)
res["pooled"]["base"] = base
for m in MS:
    r = rob(W[m].values, W.date.values)
    dlt, t = paired(W[1.0], W[m], W.date)
    te, tt = paired(W[1.0] / m, W[m], W.date)          # trade-change effect vs "just smaller"
    h = {k: paired(W[1.0][msk], W[m][msk], W.date[msk]) for k, msk in (("H1", H1), ("H2", ~H1))}
    res["pooled"][str(m)] = dict(stats=r, d_avg=dlt, d_day_t=t, d_wo_best=(r["wo_best"] - base["wo_best"]),
                                 trade_effect=te, trade_effect_t=tt, halves=h)
# per setup (>= 30 lots)
PS = []
for s, g in W.groupby("strategy"):
    if len(g) < 30:
        continue
    b = rob(g[1.0].values, g.date.values)
    row = dict(setup=s, lots=len(g), days=b["days"], base_avg=b["avg"], base_wo=b["wo_best"], base_t=b["day_t"],
               base_wo2=b["wo_top2"], base_share=b["best_share"])
    for m in MS:
        r = rob(g[m].values, g.date.values)
        row[f"avg_{m}"] = r["avg"]; row[f"d_avg_{m}"] = r["avg"] - b["avg"]
        row[f"d_wo_{m}"] = (r["wo_best"] - b["wo_best"]) if r["wo_best"] is not None and b["wo_best"] is not None else None
        row[f"d_t_{m}"] = r["day_t"] - b["day_t"]; row[f"wo2_{m}"] = r["wo_top2"]; row[f"share_{m}"] = r["best_share"]
        row[f"te_{m}"] = float(np.mean(g[m] - g[1.0] / m))
    PS.append(row)
ps = pd.DataFrame(PS).sort_values("lots", ascending=False)
ps.to_csv(Path(OUT) / ("per_setup_xs.csv" if XS else "per_setup.csv"), index=False, float_format="%.4f")
for m in MS:
    d = ps[f"d_avg_{m}"]
    winners = ps.base_avg > 0
    wl = W[W.strategy.isin(ps.setup[winners])]
    res["pooled"][str(m)]["setups"] = dict(
        eligible=len(ps), improve=int((d > 0).sum()), worsen=int((d < 0).sum()), med_improve=float(d[d > 0].median()),
        med_worsen=float(d[d < 0].median()) if (d < 0).any() else None, worst=float(d.min()), best=float(d.max()),
        worse_than_m005=int((d < -0.05).sum()),
        winners_n=int(winners.sum()), winners_lots=len(wl), winners_d_avg=float((wl[m] - wl[1.0]).mean()),
        winners_improve=int((d[winners] > 0).sum()))
# pooled daily R + green days with -2R per-setup daily latch on closed net R (per account, exit order), SIMULATED
def latch_book(col):
    keep = []
    for (a, s, d), g in W.groupby(["account", "strategy", "date"]):
        g = g.sort_values("tod"); taken = []
        for ix, tod, r, xt in zip(g.index, g.tod, g[col], g.xt):
            closed = sum(rr for xx, rr in taken if xx <= tod)
            if closed <= -2.0:
                continue
            taken.append((xt, r)); keep.append((ix, d, r))
    k = pd.DataFrame(keep, columns=["k", "date", "r"])
    daily = k.groupby("date").r.sum()
    return dict(lots=len(k), total=float(daily.sum()), green=int((daily > 0).sum()), sessions=int(len(daily)),
                median_day=float(daily.median()), worst_day=float(daily.min()), daily={d: round(v, 2) for d, v in daily.items()})
res["book"] = {str(m): latch_book(m) for m in [1.0] + MS}
# A-H subset (GW4 parity context)
ah = W.account != "gen"
res["pooled_AH"] = {str(m): float(W[m][ah].mean()) for m in [1.0] + MS}
# pass bar
for m in MS:
    p = res["pooled"][str(m)]; s = p["setups"]
    c = [p["d_avg"] > 0 and p["d_day_t"] >= 2.0,
         s["improve"] >= 0.6 * s["eligible"] and s["worse_than_m005"] == 0,
         p["d_wo_best"] > 0,
         s["winners_d_avg"] >= 0 and p["trade_effect"] >= 0,
         all(v[0] > 0 for v in p["halves"].values())]
    p["criteria"] = c
    p["verdict"] = "PASS" if all(c) else ("PROMISING" if all(c[:3]) else "FAIL")
json.dump(res, open(Path(OUT) / ("results_xs.json" if XS else "results.json"), "w"), indent=1, default=float)
print(json.dumps({k: v for k, v in res.items() if k != "book"}, indent=1, default=float)[:6000])
for m, b in res["book"].items():
    print(m, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in b.items() if k != "daily"})
