"""UP1218-GEN pass 2: gate ON / OFF / 5-min proxy for the pass-1 picks on ALL open sessions (same generator panel code,
only the picks' indicators). Educational only - not financial advice."""
import json
import sys
import time

import os  # noqa: E402
S = os.environ.get("UP1218_SCRATCH", "<scratch>/up1218")
sys.path.insert(0, S + "/work/gen")
import run_gen as RG  # noqa: E402  (applies the same patches: data paths, long only, windows >= 10:30)
import numpy as np
import pandas as pd
from pathlib import Path
from mcf.research.generator import data as D, screen as SC, spec as SP
from mcf.research.arena import data as AD

OUT = S + "/work/gen"
rep = json.loads(Path(OUT + "/pass1.json").read_text())
SPECS = [SP.Spec(p["spec"]["side"], p["spec"]["window"], p["spec"]["geom"], p["spec"]["min_adv"],
                 [tuple(c) for c in p["spec"]["conds"]]) for p in rep["picks"]]
NAMES = sorted({c[0] for s in SPECS for c in s.conds if c[0] in SP.ALL_IND})


class MiniP:
    pass


def eval_month(item):
    """One half-month (all its sessions), rows tod >= 1030: each pick's first qualifying bar per symbol-day ->
    (date, r, ctrl). Half-months only to cap memory; every calculation is per row / symbol-day / date-minute."""
    m, half = item
    ds_ = sorted({str(d) for d in RG.lib.load_context(m)["date"]})
    cut = len(ds_) // 2
    RG._DATES = ds_[:cut] if half == 0 else ds_[cut:]
    x = D.build_month(m, names=NAMES)
    keep = x["tod"] >= 1030
    P = MiniP()
    P.a = {k: v[keep] for k, v in x.items() if k != "sym_names"}
    P.sd = pd.factorize(P.a["sym"].astype(np.int64) * 100_000_000 + P.a["date"].astype(np.int64))[0]
    out = {}
    for s in SPECS:
        o = "r_long_" + s.geom
        v = P.a[o].astype(np.float64)
        slot = P.a["date"].astype(np.int64) * 2400 + P.a["tod"].astype(np.int64)
        okv = np.isfinite(v)
        mu = pd.Series(v[okv]).groupby(slot[okv]).mean()
        idx = SC.first_rows(P.sd, SC.spec_mask_idx(P, s))
        r = v[idx]
        ok = np.isfinite(r)
        idx = idx[ok]
        out[s.key()] = (P.a["date"][idx].astype(np.int64), r[ok], mu.reindex(slot[idx]).to_numpy(float))
    return item, out


def robust(r, day):
    if not len(r):
        return {}
    df = pd.DataFrame({"d": day, "r": r})
    by = df.groupby("d")["r"].sum().sort_values(ascending=False)
    tot = float(by.sum())
    n = len(r)
    wo1 = (tot - by.iloc[0]) / max(1, n - int((df.d == by.index[0]).sum()))
    top2 = by.index[:2]
    wo2 = float(df.loc[~df.d.isin(top2), "r"].mean()) if (~df.d.isin(top2)).any() else None
    pm = df.groupby("d")["r"].mean()
    dt = float(pm.mean() / (pm.std(ddof=1) / np.sqrt(len(pm)))) if len(pm) > 2 and pm.std(ddof=1) > 0 else None
    return {"n": n, "days": int(len(by)), "avg": round(float(r.mean()), 4), "tot": round(tot, 2),
            "avg_wo_best_day": round(float(wo1), 4), "best_day_share": round(float(by.iloc[0] / tot), 3) if tot > 0 else None,
            "avg_wo_top2": None if wo2 is None else round(wo2, 4), "day_t_permean": None if dt is None else round(dt, 2),
            "green_days": round(float((by > 0).mean()), 3),
            "shrunk": round(n / (n + 150) * float(r.mean()) + 150 / (n + 150) * -0.10, 4)}


def main():
    t0 = time.time()
    ms = list(AD.months("all"))
    # proxy gate from the context tables (spy_fo > 0 at every 5-min close 09:50..10:30)
    ctx = pd.concat([RG.lib.load_context(m) for m in ms])
    c = ctx[(ctx.tod >= 950) & (ctx.tod <= 1030)]
    prox = c.groupby("date")["spy_fo"].apply(lambda v: bool((v > 0).all() and len(v) == 9))
    PROXY = {int(str(d).replace("-", "")) for d, v in prox.items() if v}
    acc = {s.key(): [] for s in SPECS}
    got = RG.robust_map(eval_month, [(m, h) for m in ms for h in (0, 1)], t0)
    for o in got.values():
        for k, v in o.items():
            acc[k].append(v)
    days_all = sorted({int(str(d).replace("-", "")) for d in ctx["date"]})
    di = np.array(days_all)
    split = lambda d: np.where(d <= 20251231, 0, np.where(d < RG.FWD0, 1, 2))
    gate = np.isin(di, list(RG.GATE_INT))
    pxy = np.isin(di, list(PROXY))
    agree = {"sessions": int(len(di)), "exact": int(gate.sum()), "proxy": int(pxy.sum()), "both": int((gate & pxy).sum()),
             "exact_only": int((gate & ~pxy).sum()), "proxy_only": int((~gate & pxy).sum())}
    print("gate agreement", agree, flush=True)
    res = {"agreement": agree, "picks": {}}
    for p, s in zip(rep["picks"], SPECS):
        d = np.concatenate([v[0] for v in acc[s.key()]])
        r = np.concatenate([v[1] for v in acc[s.key()]])
        x = r - np.concatenate([v[2] for v in acc[s.key()]])
        g_on, p_on = np.isin(d, list(RG.GATE_INT)), np.isin(d, list(PROXY))
        o = {}
        for lab, sel, nd in (("gate_on", g_on, gate.sum()), ("gate_off", ~g_on, (~gate).sum()),
                             ("proxy_on", p_on, pxy.sum()), ("all", np.ones_like(g_on), len(di))):
            o[lab] = {"all": robust(r[sel], d[sel]),
                      "excess_vs_random": round(float(np.nanmean(x[sel])), 4) if sel.any() else None,
                      "per_session": round(float(sel.sum()) / max(1, int(nd)), 3)}
            for k, nm in ((0, "train"), (1, "valid"), (2, "fwd")):
                ss = sel & (split(d) == k)
                o[lab][nm] = SC._dstats(r[ss], d[ss])
        on, off = o["gate_on"]["all"], o["gate_off"]["all"]
        o["on_minus_off"] = round(on["avg"] - off["avg"], 4) if on and off else None
        res["picks"][p["key"]] = o
        print(p["key"], json.dumps({k: (v["all"].get("n"), v["all"].get("avg"), v["all"].get("day_t_permean"))
                                    for k, v in o.items() if isinstance(v, dict)}), o["on_minus_off"], flush=True)
    res["configs_extra"] = 3 * len(SPECS)
    Path(OUT + "/pass2.json").write_text(json.dumps(res, indent=1, default=str))
    print(f"done {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
