"""REPLAY-FILTER-1227 swarm B (skeptic), independent code. Session replay per-setup aggregates -> later Live (LR8).
Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd
D = sys.argv[1]; OUT = sys.argv[2]
live = pd.read_parquet(f"{D}/live.parquet")
live["dir"] = np.where(live.side.astype(float) > 0, "L", "S")

def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) < 2 or x.std(ddof=1) == 0: return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))

def group(tr):
    if not len(tr): return {}
    d = tr.groupby("date").r.agg(["sum", "count", "mean"])
    tot = tr.r.sum(); bd = d["sum"].idxmax()
    top2 = d["sum"].nlargest(2).index
    wo = tr[tr.date != bd].r.mean(); wo2 = tr[~tr.date.isin(top2)].r.mean()
    return dict(trades=len(tr), days=len(d), total_r=round(tot, 2), avg_r=round(tr.r.mean(), 4), wo_best=round(wo, 4),
                wo_top2=round(wo2, 4), best_share=round(d["sum"].max() / tot, 2) if tot > 0 else None,
                day_t=round(tstat(d["mean"]), 2))

def per_setup(tr):
    g = {}
    for s, x in tr.groupby("strategy"):
        d = x.groupby("date").r.sum(); bd = d.idxmax()
        g[s] = dict(ln=len(x), lavg=x.r.mean(), madj=x.radj.mean(), wo=x[x.date != bd].r.mean() if x.date.nunique() > 1 else np.nan)
    return pd.DataFrame(g).T.astype(float)

def run(name, pred, lo, hi, flag, min_pred=10, min_live=10, newonly=None):
    """pred: DataFrame index setup, cols n, avg, sess. flag(pred_elig)->bool Series."""
    tr = live[(live.date >= lo) & (live.date <= hi)].copy()
    tr["radj"] = tr.r - tr.groupby(["date", "dir"]).r.transform("mean")
    ps = per_setup(tr)
    p = pred[pred.n >= min_pred]
    if newonly is not None: p = p[p.index.isin(newonly)]
    surv_lost = sorted(set(p.index) - set(ps[ps.ln >= min_live].index))
    el = p[p.index.isin(ps[ps.ln >= min_live].index)].copy()
    if len(el) < 4: return dict(config=name, n_elig=len(el), note="too few")
    el["flag"] = flag(el)
    j = el.join(ps)
    F, K = j[j.flag], j[~j.flag]
    trF, trK = tr[tr.strategy.isin(F.index)], tr[tr.strategy.isin(K.index)]
    dF, dK = trF.groupby("date").r.mean(), trK.groupby("date").r.mean()
    both = dF.index.intersection(dK.index); diff = (dF[both] - dK[both])
    bad = j.lavg <= 0; good = (j.lavg > 0) & (j.wo > 0)
    prec = bad[j.flag].mean() if len(F) else np.nan; base = bad.mean()
    fd = (good & j.flag).sum()
    r = dict(config=name, n_elig=len(el), n_flag=len(F), n_kept=len(K), lost_no_later_live=len(surv_lost),
             lost_flagged=int(flag(p.loc[surv_lost]).sum()) if len(surv_lost) else 0 if False else None,
             ew_diff=round(F.lavg.mean() - K.lavg.mean(), 4) if len(F) and len(K) else None,
             madj_diff=round(F.madj.mean() - K.madj.mean(), 4) if len(F) and len(K) else None,
             pooled_F=round(trF.r.mean(), 4) if len(trF) else None, pooled_K=round(trK.r.mean(), 4) if len(trK) else None,
             paired_days=len(both), paired_mean=round(diff.mean(), 4) if len(both) else None, paired_t=round(tstat(diff), 2),
             paired_t_wo_best=round(tstat(diff.drop(diff.idxmin())) , 2) if len(both) > 2 else None,
             F_wo_best_setup_ew=round(F.wo.mean(), 4) if len(F) else None,
             precision=round(prec, 3) if len(F) else None, base_rate=round(base, 3),
             false_discards=int(fd), n_good=int(good.sum()), false_discard_share=round(fd / good.sum(), 3) if good.sum() else None,
             false_discard_names=sorted(j.index[good & j.flag]), F_group=group(trF), K_group=group(trK))
    try:
        r["lost_flagged"] = int(flag(pred.loc[surv_lost]).sum()) if surv_lost else 0
    except Exception: r["lost_flagged"] = None
    b = []
    b.append(r["ew_diff"] is not None and r["ew_diff"] <= -0.05 and r["madj_diff"] <= -0.05)
    b.append(r["paired_t"] == r["paired_t"] and r["paired_t"] <= -2.0)
    b.append(r["F_group"].get("wo_best", 1) <= 0)
    b.append(r["precision"] is not None and r["precision"] >= base + 0.15 and r["false_discard_share"] is not None and r["false_discard_share"] <= 0.25)
    b.append(len(F) >= 8 and len(K) >= 8)
    r["bars"] = b; r["pass"] = all(b)
    return r

def q(p): return lambda e: e.avg <= e.avg.quantile(p)
F1 = q(0.25)
F2 = lambda e: (e.avg <= -0.05) & (e.n >= 20)
F3 = lambda e: (e.n / e.sess > 15) & (e.avg <= 0)

snap = json.load(open(f"{D}/snap.json"))["setups"]
PB = pd.DataFrame({k: dict(n=v["trades"], avg=v["avg_r"], sess=v.get("sessions") or np.nan) for k, v in snap.items()}).T.astype(float)
w = json.load(open(f"{D}/w1217.json"))["setups"]
PA = pd.DataFrame({k: dict(n=v["trades"], avg=v["avg_r"], sess=v.get("sessions") or np.nan) for k, v in w.items()}).T.astype(float)
first = live.groupby("strategy").date.min()
newB = set(first[first > "2026-10-21"].index)
# Live benchmark for A: live record 11-17..12-17
lb = live[(live.date >= "2026-11-17") & (live.date <= "2026-12-17")]
PL = lb.groupby("strategy").agg(n=("r", "size"), avg=("r", "mean"), sess=("date", "nunique")).astype(float)
BH, AL, AH = ("2026-10-22", "2026-12-24"), "2026-12-18", "2026-12-24"
res = []
for fn, f in (("F1", F1), ("F2", F2), ("F3", F3)):
    res.append(run(f"B {fn}", PB, *BH, f))
    res.append(run(f"B-new {fn}", PB, *BH, f, newonly=newB))
    res.append(run(f"A {fn}", PA, AL, AH, f))
    res.append(run(f"A-LiveBench {fn}", PL, AL, AH, f))
for p in (0.10, 0.20, 0.33):
    res.append(run(f"B F1-cut{int(p*100)} (sens)", PB, *BH, q(p)))
# skeptic extras (counted, never verdicts)
extra = []
extra.append(run("X1 B F1 min_live20", PB, *BH, F1, min_live=20))
extra.append(run("X2 B F1 outcome post-ARENA 12-02..12-24 only", PB, "2026-12-02", "2026-12-24", F1))
extra.append(run("X3 B F1 outcome 10-22..12-01 (pre-ARENA)", PB, "2026-10-22", "2026-12-01", F1))
extra.append(run("X4 B F1 excl as_live snapshot setups", PB.loc[[k for k in PB.index if not json.load(open(f'{D}/snap.json'))['meta'].get(k, {}).get('as_live')]], *BH, F1))
extra.append(run("X5 A F1 replay 12-17 vs live 12-18..12-24, min_live 5", PA, AL, AH, F1, min_live=5))
extra.append(run("X6 A F2", PA, AL, AH, lambda e: (e.avg <= -0.05) & (e.n >= 20)))
json.dump(dict(prereg=res, extra=extra, n_newB_with_snapshot=len(newB & set(PB.index))), open(f"{OUT}/results.json", "w"), indent=1, default=str)
for r in res + extra:
    print(r["config"], {k: r.get(k) for k in ("n_elig", "n_flag", "n_kept", "lost_no_later_live", "lost_flagged", "ew_diff", "madj_diff", "paired_t", "precision", "base_rate", "false_discards", "n_good", "pass", "bars", "note")})
    if r.get("F_group"): print("   F:", r["F_group"], "\n   K:", r["K_group"])
