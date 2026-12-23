"""Part 0 gate: data / loader checks and reproduction of 8 pool shorts. Educational only - not financial advice."""
import json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path[:0] = [str(Path(__file__).parent), "/home/user/MCF"]
from common import Panel, stats, STOP
from mcf.research.generator.spec import WINDOWS, CONTEXT
from mcf.research.generator.screen import _cmp
T0 = time.time()
OUT = Path(__file__).parents[1] / "results"
P = Panel(); a = P.a
res = {}

def mask_idx(s):
    lo, hi = WINDOWS[s["window"]]
    t = a["tod"]
    m = (t >= lo) & (t <= hi)
    for c in s["conds"]:
        if c[0] in CONTEXT:
            m &= _cmp(a[c[0]], c[1], np.float16(c[2]))
    idx = np.flatnonzero(m)
    idx = idx[a["adv20"][idx] >= s["min_adv"]]
    for c in s["conds"]:
        if c[0] not in CONTEXT:
            idx = idx[_cmp(a[c[0]][idx].astype(np.float32), c[1], np.float32(np.float16(c[2])))]
    return idx

# --- structure
sd, day = np.asarray(P.sd), np.asarray(P.day)
chg = sd[1:] != sd[:-1]
res["rows"], res["days"] = int(P.n), int(P.n_days)
res["sd_contiguous"] = bool(chg.sum() + 1 == sd.max() + 1 == len(np.unique(sd[np.r_[True, chg]])))
tod = np.asarray(a["tod"])
res["tod_ascending_in_sd"] = bool((np.diff(tod.astype(int))[~chg] > 0).all())
res["one_day_per_sd"] = bool((day[1:] == day[:-1])[~chg].all())
res["tod_range"] = [int(tod.min()), int(tod.max())]; res["dtypes"] = {k: str(a[k].dtype) for k in ("tod", "adv20", "spy_fo", "atr_d_pct")}
res["days_chronological"] = bool((P.days[1:] > P.days[:-1]).all())
res["days_unique"] = len(set(P.days)) == P.n_days
used = np.unique(day)
res["locked_dates_in_panel"] = int(sum("2024-11-01" <= P.days[d] <= "2025-02-28" for d in used))
res["first_last"] = [min(P.days), max(P.days)]
sp = np.asarray(P.split)
res["split_ok"] = bool((sp == (P.days[day] > "2025-12-31")).all())
res["daytype_na_days"] = [d for d, t in zip(P.days, P.daytype) if t == "na"]
res["daytype_counts"] = {k: int((P.daytype == k).sum()) for k in ("up", "flat", "down", "na")}
# --- context constant per (day, tod); NaN shares
s = day.astype(np.int64) * 2400 + tod
rng = np.random.default_rng(0); pick = np.sort(rng.choice(P.n, 1_000_000, False))
for c in CONTEXT:
    g = pd.Series(a[c][pick].astype(float)).groupby(s[pick])
    res[f"{c}_constant_in_minute"] = bool(((g.max() - g.min()).fillna(0) == 0).all())
    res[f"{c}_nan_share"] = float(np.isnan(a[c][pick]).mean())
res["atr_d_pct_quantiles"] = np.nanquantile(a["atr_d_pct"][pick].astype(float), [0, .01, .05, .5, .95, .99, 1]).round(3).tolist()
res["atr_d_pct_bad"] = float((~(a["atr_d_pct"][pick] > 0)).mean())
res["inf_short_r"] = {k: int(np.isinf(a[f"r_short_{k}"][pick]).sum()) for k in STOP}
res["nan_short_r"] = {k: float(np.isnan(a[f"r_short_{k}"][pick]).mean()) for k in STOP}
res["short_r_min_max_sample"] = {k: [float(np.nanmin(a[f"r_short_{k}"][pick])), float(np.nanmax(a[f"r_short_{k}"][pick]))] for k in STOP}

# --- reproduction
pool = pd.read_csv("/tmp/claude-0/-home-user-MCF/d5002f0b-ea09-58dc-89da-810b1339a6e7/scratchpad/res/research/gen_pool_1222/pool.csv")
sh = pool[pool.side == "short"].copy(); sh["s"] = sh.spec_json.map(json.loads)
lowctx = [r.pool_id for r in sh.itertuples() if any(c[0] in ("spy_fo", "breadth") and c[1] == "<" for c in r.s["conds"])]
geo = {}
for i in lowctx:                       # three "<" contexts, one per exit where possible (order of the file)
    geo.setdefault(sh.set_index("pool_id").geom[i], i)
ids = ["POOL1222-006", "POOL1222-166", "POOL1222-117", "POOL1222-144", "POOL1222-188"] + list(geo.values())[:3]
rows = []
for i in ids:
    q = sh[sh.pool_id == i].iloc[0]; idx = P.first(mask_idx(q.s))
    r = P.r(q.geom, idx, False); ok = np.isfinite(r); idx, r = idx[ok], r[ok]
    old = P.days[day[idx]] <= "2026-12-21"
    x, y = stats(r[old], day[idx[old]]), stats(r, day[idx]); z = stats(P.r(q.geom, idx), day[idx])
    f, v = r[old & (sp[idx] == 0)], r[old & (sp[idx] == 1)]
    u = P.daytype[day[idx]] == "up"
    rows.append(dict(pool_id=i, geom=q.geom, ctx=str([c for c in q.s["conds"] if c[0] in CONTEXT]), pool_n=q.all_n, n=x["n"], pool_avg=q.all_exp_r, avg=x["avg"],
        d_avg=x["avg"] - q.all_exp_r, pool_t=q.all_day_t, t=x["t"], pool_wo=q.avg_wo_best_day, wo_best=x["wo_best"], pool_share=q.best_day_share, best_share=x["best_share"],
        d_train=f.mean() - q.train_exp_r, d_valid=v.mean() - q.valid_exp_r, pool_up_n=q.up_n, up_n=int((u & old).sum()), pool_up=q.up_exp_r, up=r[u & old].mean(),
        full_n=y["n"], full_avg=y["avg"], lr8_avg=z["avg"], lr8_t=z["t"], lr8_wo_best=z["wo_best"], lr8_best_share=z["best_share"], lr8_up=P.r(q.geom, idx)[u].mean(),
        max_r=r.max(), min_r=r.min()))
rep = pd.DataFrame(rows); rep.round(4).to_csv(OUT / "p0_reproduction.csv", index=False)
print(rep.round(4).T.to_string())
# --- loader: control() vs brute force, stats() vs brute force, trailing / flat exits under STOP rule
idx = P.first(mask_idx(sh[sh.pool_id == "POOL1222-006"].iloc[0].s)); c = P.control("holdtr", idx); e = []
for j in rng.choice(len(idx), 6, False):
    k = np.flatnonzero((day == day[idx[j]]) & (tod == tod[idx[j]])); k = k[a["adv20"][k] >= 95e6]
    e.append(abs(np.nanmean(P.r("holdtr", k)) - c[j]))
res["control_max_err"] = float(max(e)); res["control_nan"] = int(np.isnan(c).sum())
r = P.r("holdtr", idx, False); g = pd.Series(r).groupby(day[idx]); tot = g.sum(); b = tot.idxmax(); st = stats(r, day[idx])
bp = .25 * a["atr_d_pct"][idx].astype(float) * 100
res["stats_err"] = [abs(st["wo_best"] - r[day[idx] != b].mean()), abs(st["best_share"] - tot.max() / r.sum()),
                    abs(st["t"] - r.mean() / (np.sqrt(((g.sum() - g.count() * r.mean()) ** 2).sum()) / len(r)))]
res["006_1R_bp_median"] = float(np.median(bp)); res["006_topup_mean_R"] = float((r - P.r("holdtr", idx)).mean()); res["006_full_stop_share"] = float((r <= -1).mean())
res["seconds"] = round(time.time() - T0)
(OUT / "p0_gate.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
