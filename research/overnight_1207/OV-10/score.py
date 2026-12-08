"""OV-10 "Where do costs eat the edge?" - per-lot decomposition, cost-eaten setups, features, and the walk-forward
picker re-ranked on cost-blind / all-in R (reuses mcf.report.primary_candidates._wf_proven / _sim_book and
mcf.report.c20.lots_frame - no new simulator). Analysis only. Educational only - not financial advice.
    OV_SCRATCH=... python score.py <mcf_package_root>   -> $OV_SCRATCH/ov10.json"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, sys.argv[1])
from mcf.report import c20 as C20                      # noqa: E402
from mcf.report import primary_candidates as PC        # noqa: E402

OUT = Path(os.environ["OV_SCRATCH"])
t = pd.read_parquet(OUT / "live.parquet")
assert not ((t.date >= "2024-11-01") & (t.date <= "2025-02-28")).any()
for c in ("entry", "stop", "exit", "shares", "pnl", "entry_ref", "r_lr8", "r_multiple"):
    t[c] = pd.to_numeric(t[c], errors="coerce")
t["risk_d"] = (t.entry_ref - t.stop).abs()
t["risk_f"] = (t.entry - t.stop).abs()
ok = (t.risk_d > 0) & (t.risk_f > 0) & (t.shares.abs() > 0) & ((t.entry / t.entry_ref - 1).abs() < 0.05)
dropped = int((~ok).sum())
t = t[ok].copy()
sh = t.shares.abs()
t["cost_usd"] = t.pnl - t.r_lr8 * t.risk_f * sh
is_stop = t.exit_reason.isin(["stop", "scaled+breakeven"])
t["exit_ideal"] = np.where(t.exit_reason == "stop", t.stop, t.exit)
t["gross_dec"] = t.side * (t.exit_ideal - t.entry_ref) / t.risk_d
t["entry_slip"] = t.side * (t.entry - t.entry_ref) / t.risk_d
t["stop_slip"] = np.where(t.exit_reason == "stop", t.side * (t.stop - t.exit) / t.risk_d, 0.0)
t["lr8_cost"] = t.cost_usd / (t.risk_d * sh)
t["allin"] = (t.pnl - t.cost_usd) / (t.risk_d * sh)
ident = (t.gross_dec - t.entry_slip - t.stop_slip - t.lr8_cost - t.allin).abs().max()
t["friction"] = t.gross_dec - t.allin
t["spread_bps"] = pd.to_numeric(t.meta.fillna("").str.extract(r'"spread_bps": ([0-9.]+)')[0], errors="coerce")
t["stop_bps"] = t.risk_d / t.entry_ref * 1e4
t["hour"] = pd.to_datetime(t.entry_time.str[:16], errors="coerce", utc=True).dt.tz_convert("America/New_York").dt.hour
res = {"lots": int(len(t)), "dropped_bad_ref": dropped, "identity_max_err": float(ident),
       "window": [t.date.min(), t.date.max()], "sessions": int(t.date.nunique())}
cols = ["gross_dec", "r_multiple", "r_lr8", "allin", "entry_slip", "stop_slip", "lr8_cost", "friction"]
res["all_lots_avg"] = {c: round(float(t[c].mean()), 4) for c in cols}
res["by_side_avg"] = {("long" if k == 1 else "short"): {c: round(float(g[c].mean()), 4) for c in cols} | {"n": int(len(g))}
                      for k, g in t.groupby("side")}


def robust(g: pd.DataFrame, col: str) -> dict:
    day = g.groupby("date")[col].agg(["sum", "size"])
    tot, n = day["sum"].sum(), day["size"].sum()
    b = day["sum"].idxmax()
    top2 = day["sum"].nlargest(2).index
    per = g.groupby("date")[col].mean()
    tt = per.mean() / (per.std(ddof=1) / np.sqrt(len(per))) if len(per) > 2 and per.std(ddof=1) > 0 else np.nan
    return {"avg": round(float(tot / n), 4),
            "wo_best_day": round(float((tot - day.loc[b, "sum"]) / max(n - day.loc[b, "size"], 1)), 4),
            "wo_top2_days": round(float((tot - day.loc[top2, "sum"].sum()) / max(n - day.loc[top2, "size"].sum(), 1)), 4),
            "best_day_share": round(float(day.loc[b, "sum"] / tot), 3) if tot > 0 else None,
            "day_t": round(float(tt), 2) if np.isfinite(tt) else None}


# ---------------------------------------------------------------- per setup (>= 30 lots, all 10 accounts merged)
ps = []
for s, g in t.groupby("strategy"):
    if len(g) < 30:
        continue
    r = {"setup": s, "n": int(len(g)), "sessions": int(g.date.nunique()), "short_share": round(float((g.side == -1).mean()), 2),
         "accounts": sorted(g.account.unique().tolist())}
    for c in ("gross_dec", "r_multiple", "r_lr8", "allin", "entry_slip", "stop_slip", "lr8_cost", "friction"):
        r[c] = round(float(g[c].mean()), 4)
    r["lr8_robust"] = robust(g, "r_lr8")
    r["gross_robust"] = robust(g, "gross_dec")
    r["med_price"] = round(float(g.entry_ref.median()), 2)
    r["med_spread_bps"] = round(float(g.spread_bps.median()), 1) if g.spread_bps.notna().any() else None
    r["med_shares"] = int(sh.loc[g.index].median())
    r["med_stop_bps"] = round(float(g.stop_bps.median()), 1)
    ps.append(r)
ps = pd.DataFrame(ps).set_index("setup")
res["setups_ge30"] = int(len(ps))
res["setups_gross_pos"] = int((ps.gross_dec > 0).sum())
res["setups_fill_pos"] = int((ps.r_multiple > 0).sum())
res["setups_lr8_pos"] = int((ps.r_lr8 > 0).sum())
res["setups_allin_pos"] = int((ps.allin > 0).sum())
eaten = ps[(ps.gross_dec > 0) & (ps.r_lr8 <= 0)]
eaten_allin = ps[(ps.gross_dec > 0) & (ps.allin <= 0)]
res["cost_eaten_lr8"] = json.loads(eaten.sort_values("n", ascending=False).reset_index()[
    ["setup", "n", "sessions", "short_share", "gross_dec", "r_multiple", "r_lr8", "allin", "entry_slip", "stop_slip",
     "lr8_cost", "med_price", "med_spread_bps", "med_shares", "med_stop_bps", "accounts", "gross_robust"]].to_json(orient="records"))
res["cost_eaten_allin_only"] = sorted(set(eaten_allin.index) - set(eaten.index))
res["setup_table"] = json.loads(ps.reset_index()[["setup", "n", "gross_dec", "r_multiple", "r_lr8", "allin", "friction",
                                                  "med_price", "med_spread_bps", "med_shares", "med_stop_bps"]]
                                .sort_values("friction", ascending=False).to_json(orient="records"))
res["friction_median_setup"] = round(float(ps.friction.median()), 4)
grp = np.where(t.strategy.isin(eaten.index), "eaten", np.where(t.strategy.isin(ps.index), "other_ge30", "lt30"))
res["eaten_vs_rest"] = {k: {"n": int(len(g)), "friction": round(float(g.friction.mean()), 4),
                            "entry_slip": round(float(g.entry_slip.mean()), 4), "stop_slip": round(float(g.stop_slip.mean()), 4),
                            "lr8_cost": round(float(g.lr8_cost.mean()), 4), "med_price": round(float(g.entry_ref.median()), 2),
                            "med_spread_bps": round(float(g.spread_bps.median()), 1), "med_stop_bps": round(float(g.stop_bps.median()), 1),
                            "med_shares": int(g.shares.abs().median()), "short_share": round(float((g.side == -1).mean()), 2)}
                        for k, g in t.groupby(grp)}

# ---------------------------------------------------------------- feature buckets (friction per lot)
def bucket(name, s, bins=None, labels=None, q=None):
    if q:
        b = pd.qcut(s, q, duplicates="drop")
    else:
        b = pd.cut(s, bins=bins, labels=labels, right=False)
    g = t.groupby(b, observed=True)
    return {str(k): {"n": int(len(x)), "friction": round(float(x.friction.mean()), 4),
                     "entry_slip": round(float(x.entry_slip.mean()), 4), "stop_slip": round(float(x.stop_slip.mean()), 4),
                     "lr8_cost": round(float(x.lr8_cost.mean()), 4), "gross_dec": round(float(x.gross_dec.mean()), 4),
                     "allin": round(float(x.allin.mean()), 4)} for k, x in g}


res["features"] = {
    "price": bucket("price", t.entry_ref, [0, 10, 30, 100, 1e9], ["<10", "10-30", "30-100", ">=100"]),
    "spread_bps": bucket("spread", t.spread_bps, q=4),
    "shares": bucket("shares", sh, [0, 10, 50, 200, 1e12], ["<10", "10-49", "50-199", ">=200"]),
    "hour_et": bucket("hour", t.hour, [9, 10, 11, 12, 13, 14, 15, 16], ["9", "10", "11", "12", "13", "14", "15"]),
    "side": {("long" if k == 1 else "short"): {"n": int(len(x)), "friction": round(float(x.friction.mean()), 4)}
             for k, x in t.groupby("side")},
    "stop_bps": bucket("stop", t.stop_bps, q=4)}

# ---------------------------------------------------------------- picker walk-forward re-rank (non-Graveyard)
ng = t[t.account != "graveyard"].copy()
ng["entry_time"] = ng.entry_time.astype(str)
ng["week"] = PC._week(ng.date)


def lots_with(col):
    x = ng.copy()
    x["r"] = x[col]
    return C20.lots_frame(x)


rankers = {"P0_lr8": lots_with("r_lr8"), "P1_gross": lots_with("gross_dec"), "P2_allin": lots_with("allin")}
weeks = sorted(ng.week.unique())
picks = {k: {} for k in rankers}
for k, L in rankers.items():
    for wk in weeks:
        el = PC._wf_proven(L, wk)
        if len(el):
            picks[k][wk] = list(el.index)
start = min(min(v) for v in picks.values() if v)
sim = ng[ng.week >= start].copy()
sim["et"] = pd.to_datetime(sim.entry_time.str[:19], errors="coerce", utc=True)
sim["xt"] = pd.to_datetime(sim.exit_time.astype(str).str[:19], errors="coerce", utc=True)
sim["rps"] = sim.risk_f
sim = sim[sim.et.notna() & sim.xt.notna()]


def book(k, n):
    return sim[[s in picks[k].get(w, [])[:n] for s, w in zip(sim.strategy, sim.week)]]


def summ(b, col):
    if not len(b):
        return {"trades": 0}
    rr = robust(b.assign(_r=b[col]), "_r")
    return {"trades": int(len(b)), "total_r": round(float(b[col].sum()), 1), **rr,
            "green_sessions_share": round(float((b.groupby("date")[col].sum() > 0).mean()), 2)}


rng = np.random.default_rng(20261208)
pk = {}
for n in (5, 10):
    base = book("P0_lr8", n)
    bd0 = base.groupby("date").r_lr8.sum()
    for k in rankers:
        b = book(k, n)
        ov = [len(set(picks[k].get(w, [])[:n]) & set(picks["P0_lr8"].get(w, [])[:n])) / max(len(picks["P0_lr8"].get(w, [])[:n]), 1)
              for w in sorted(picks["P0_lr8"]) if w >= start]
        bd = b.groupby("date").r_lr8.sum()
        diff = bd.reindex(bd0.index.union(bd.index), fill_value=0) - bd0.reindex(bd0.index.union(bd.index), fill_value=0)
        tt = diff.mean() / (diff.std(ddof=1) / np.sqrt(len(diff))) if diff.std(ddof=1) > 0 else None
        tr = b.assign(r=b.r_lr8)[["date", "et", "xt", "entry", "rps", "r"]].copy()
        tr["et"] = tr.et.dt.tz_convert(None)
        tr["xt"] = tr.xt.dt.tz_convert(None)
        acc = PC._sim_book(tr, 1.0)
        pk[f"{k}_top{n}"] = {"lr8": summ(b, "r_lr8"), "allin": summ(b, "allin"),
                             "avg_weekly_overlap_with_P0": round(float(np.mean(ov)), 3),
                             "paired_daily_diff_vs_P0_lr8": round(float(diff.mean()), 3) if len(diff) else None,
                             "paired_day_t": round(float(tt), 2) if tt is not None and np.isfinite(tt) else None,
                             "per_trade_diff_vs_P0_lr8": round(float(b.r_lr8.mean() - base.r_lr8.mean()), 4) if len(b) else None,
                             "acct_1pct": {x: acc.get(x) for x in ("final", "ret_pct", "max_dd_pct", "taken", "skipped")}}
    # random baseline: n random setups from the week's P0-eligible pool
    tots, avgs = [], []
    for _ in range(200):
        ch = {w: list(rng.choice(v, size=min(n, len(v)), replace=False)) for w, v in picks["P0_lr8"].items()}
        b = sim[[s in ch.get(w, []) for s, w in zip(sim.strategy, sim.week)]]
        tots.append(b.r_lr8.sum())
        avgs.append(b.r_lr8.mean())
    pk[f"random_top{n}"] = {"total_r_mean": round(float(np.mean(tots)), 1), "total_r_p5_p95": [round(float(np.percentile(tots, 5)), 1),
                                                                                                round(float(np.percentile(tots, 95)), 1)],
                            "avg_r_mean": round(float(np.mean(avgs)), 4)}
res["picker"] = pk
res["picker_weeks"] = {k: {w: v[:10] for w, v in picks[k].items() if w >= start} for k in picks}
res["picker_start"] = start
(OUT / "ov10.json").write_text(json.dumps(res, indent=1, default=str))
print(json.dumps({k: v for k, v in res.items() if k not in ("setup_table", "picker_weeks")}, indent=1, default=str)[:9000])
