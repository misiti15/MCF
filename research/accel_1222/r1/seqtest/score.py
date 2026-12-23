"""Pre-registered scoring (PREREG.md). Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd
from seq import *

rng = np.random.default_rng(20261222)
ssT = ss[(ss.account != "graveyard") & (ss.seated == 1)]
tseat = ssT.groupby("setup").date.apply(lambda x: sorted(set(x))).to_dict()
trS = {s: g[["date", "r"]].values for s, g in tr.groupby("setup")}

def boot_diff(a, b, B=1000):
    """a, b: lists of (sumR, n) per setup -> pooled avg diff a-b with 90% and 95% CI."""
    a = np.array(a, float).reshape(-1, 2); b = np.array(b, float).reshape(-1, 2)
    if len(a) == 0 or len(b) == 0: return None
    pa = a[:, 0].sum() / max(a[:, 1].sum(), 1); pb = b[:, 0].sum() / max(b[:, 1].sum(), 1)
    ds = []
    for _ in range(B):
        x = a[rng.integers(0, len(a), len(a))]; y = b[rng.integers(0, len(b), len(b))]
        if x[:, 1].sum() == 0 or y[:, 1].sum() == 0: continue
        ds.append(x[:, 0].sum() / x[:, 1].sum() - y[:, 0].sum() / y[:, 1].sum())
    ds = np.array(ds)
    return dict(killed=round(pa, 4), kept=round(pb, 4), diff=round(pa - pb, 4),
                ci95=[round(float(np.percentile(ds, 2.5)), 4), round(float(np.percentile(ds, 97.5)), 4)],
                n_killed=int(len(a)), n_kept=int(len(b)), tr_killed=int(a[:, 1].sum()), tr_kept=int(b[:, 1].sum()))

def fwd(st, after_date):
    x = trS.get(st)
    if x is None: return (0.0, 0)
    m = x[:, 0] > after_date
    return (float(x[m, 1].sum()), int(m.sum()))

def metrics(res, setups, tl):
    out = {}
    vv = V.loc[[s for s in setups if s in V.index]]
    ver = vv[vv.verdict.isin(["BAD", "UNDECIDED", "GOOD"])]
    bad = ver[ver.verdict == "BAD"].index; nb = ver[ver.verdict != "BAD"].index; good = ver[ver.verdict == "GOOD"].index
    k = lambda s: s in res and res[s]["kill"] is not None
    out["bad_killed"] = f"{sum(k(s) for s in bad)}/{len(bad)}"
    out["bad_killed_before_reps"] = f"{sum(k(s) and res[s]['kill_date'] < V.loc[s,'reps_met_date'] for s in bad)}/{len(bad)}"
    out["nonbad_killed"] = f"{sum(k(s) for s in nb)}/{len(nb)}"
    out["nonbad_killed_before_reps"] = f"{sum(k(s) and res[s]['kill_date'] < V.loc[s,'reps_met_date'] for s in nb)}/{len(nb)}"
    out["good_killed"] = f"{sum(k(s) for s in good)}/{len(good)}"
    out["lenient_pos_killed"] = f"{sum(k(s) for s in ver[ver.verdict_lenient=='POS'].index)}/{int((ver.verdict_lenient=='POS').sum())}"
    # saved vs R0 for BAD (seat-days between kill and reps date)
    sv = []
    for s in bad:
        if k(s):
            idx = [r[0] for r in tl[s]]
            sv.append(sum(1 for d in idx if res[s]["kill_date"] < d <= V.loc[s, "reps_met_date"]))
    out["bad_seatdays_saved_vs_reps_median"] = float(np.median(sv)) if sv else None
    out["bad_seatdays_saved_vs_reps_total"] = int(sum(sv))
    kil = [s for s in setups if k(s)]
    out["n_killed_all"] = f"{len(kil)}/{len([s for s in setups if s in tl])}"
    if kil:
        out["kill_seatday_median"] = float(np.median([res[s]["kill"] + 1 for s in kil]))
        out["kill_active_median"] = float(np.median([res[s]["kill_active"] for s in kil]))
        out["testing_seatdays_after_kill_total"] = int(sum(sum(1 for d in tseat.get(s, []) if d > res[s]["kill_date"]) for s in kil))
        midx = int(np.median([res[s]["kill"] for s in kil]))
        A = [fwd(s, res[s]["kill_date"]) for s in kil]
        Bk = [fwd(s, tl[s][midx][0]) for s in setups if s in tl and not k(s) and len(tl[s]) > midx]
        out["fwd"] = boot_diff([a for a in A if a[1] > 0], [b for b in Bk if b[1] > 0])
        out["fwd_killed_totalR"] = round(sum(a[0] for a in A), 1)
    return out

def bysetup():
    fit = set(SP["by_setup"]["fit"]); test = set(SP["by_setup"]["test"])
    trf = tr[tr.setup.isin(fit)]
    H = hyper(trf); fp = FamPrior(trf)
    tl = timelines(tr, ss)
    R = {}
    for name, rule in RULES.items():
        res = run_rule(rule, tl, H, fp)
        R[name] = {"fit": metrics(res, sorted(fit), tl), "test": metrics(res, sorted(test), tl)}
        print(name, json.dumps(R[name]["test"])[:400], flush=True)
    return H, R

def oot():
    pre = tr[tr.date < CUT]; post = tr[tr.date >= CUT]
    H = hyper(pre); fp = FamPrior(pre)
    tl = timelines(tr, ss, maxdate=CUT)
    rec = truth.record(post).set_index("setup")
    lab = rec[rec.trades >= 10]
    badish = set(lab[(lab.avg_r <= 0) & (lab.avg_r_wo_best <= 0)].index); ok = set(lab.index) - badish
    R = {}
    for name, rule in RULES.items():
        res = run_rule(rule, tl, H, fp)
        killed = {s for s, x in res.items() if x["kill"] is not None}
        A = [(float(rec.loc[s, "total_r"]), int(rec.loc[s, "trades"])) for s in killed if s in rec.index]
        Bk = [(float(rec.loc[s, "total_r"]), int(rec.loc[s, "trades"])) for s in tl if s not in killed and s in rec.index]
        R[name] = dict(badish_killed=f"{len(badish & killed)}/{len(badish)}", ok_killed=f"{len(ok & killed)}/{len(ok)}",
                       n_killed=len(killed), fwd=boot_diff(A, Bk),
                       fwd_killed_totalR=round(sum(a[0] for a in A), 1))
        print("OOT", name, json.dumps(R[name])[:400], flush=True)
    return H, R

if __name__ == "__main__":
    H1, R1 = bysetup()
    H2, R2 = oot()
    json.dump({"hyper_bysetup": H1, "bysetup": R1, "hyper_oot": H2, "oot": R2}, open("results.json", "w"), indent=1, default=str)
