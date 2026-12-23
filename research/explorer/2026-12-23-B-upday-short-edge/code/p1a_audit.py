"""Part 1a: reproduce all 111 pool shorts, re-cost (LR8), split. Part 1c: POOL1222-006 27-cell plateau. Educational only - not financial advice."""
import json, sys, time, itertools
from pathlib import Path
import numpy as np, pandas as pd
sys.path[:0] = [str(Path(__file__).parent), "/home/user/MCF"]
from common import Panel, stats
from mcf.research.generator.spec import WINDOWS, CONTEXT
from mcf.research.generator.screen import _cmp
T0 = time.time(); R = Path(__file__).parents[1]; OUT = R / "results"
P = Panel(); a = P.a; day = P.day; sp = P.split
tod = np.asarray(a["tod"]); adv = np.asarray(a["adv20"])
WR = {w: np.flatnonzero((tod >= lo) & (tod <= hi)) for w, (lo, hi) in WINDOWS.items()}

def rows(s):
    idx = WR[s["window"]]; idx = idx[adv[idx] >= s["min_adv"]]
    for c in sorted(s["conds"], key=lambda c: c[0] not in CONTEXT):     # context first
        v = a[c[0]][idx]
        idx = idx[_cmp(v, c[1], np.float16(c[2])) if c[0] in CONTEXT else _cmp(v.astype(np.float32), c[1], np.float32(np.float16(c[2])))]
    return P.first(idx)
def fin(g, idx):
    return idx[np.isfinite(P.r(g, idx, False))]
def st(r, idx, m, pre):
    x = stats(r[m], day[idx][m])
    return {f"{pre}_{k}": x.get(k) for k in ("n", "days", "avg", "t", "wo_best", "wo_top2", "best_share")}

pool = pd.read_csv(R.parents[1] / "gen_pool_1222/pool.csv"); sh = pool[pool.side == "short"]
rep, spl = [], []
for q in sh.itertuples():
    s = json.loads(q.spec_json); idx = fin(q.geom, rows(s)); d = P.days[day[idx]]
    r0, r1 = P.r(q.geom, idx, False), P.r(q.geom, idx); old = d <= "2026-12-21"
    dt, v = P.daytype[day[idx]], np.asarray(sp[idx]) == 1; up = dt == "up"
    ctx = [c for c in s["conds"] if c[0] in CONTEXT][0]
    x = stats(r0[old], day[idx][old]); m = lambda r, k: float(r[k].mean()) if k.any() else np.nan
    row = dict(pool_id=q.pool_id, window=q.window, geom=q.geom, min_adv=q.min_adv, ctx=" ".join(map(str, ctx)), up_ctx=ctx[1] in (">", ">="), pool_n=q.all_n, n_cut=x["n"],
        pool_avg=q.all_exp_r, avg_cut=x["avg"], d_avg=x["avg"] - q.all_exp_r, d_up=m(r0, up & old) - q.up_exp_r if pd.notna(q.up_exp_r) else np.nan, d_n=x["n"] - q.all_n,
        pool_t=q.all_day_t, t_cut=x["t"], pool_up_n=q.up_n, pool_up=q.up_exp_r, pool_up_positive=q.up_day_positive, topup=float((r0 - r1).mean()))
    al = np.ones(len(idx), bool); row |= st(r1, idx, al, "lr8") | st(r1, idx, up, "up")
    row |= dict(fit=m(r1, ~v), valid=m(r1, v), up_fit_n=int((up & ~v).sum()), up_fit=m(r1, up & ~v), up_valid_n=int((up & v).sum()), up_valid=m(r1, up & v), flat_n=int((dt == "flat").sum()), flat=m(r1, dt == "flat"), down_n=int((dt == "down").sum()), down=m(r1, dt == "down"))
    rep.append(row)
    if q.up_day_positive:
        c = P.control(q.geom, idx, True, s["min_adv"]); apr = d != "2025-04-07"
        for w, wm in (("ALL", al), ("FIT", ~v), ("VALID", v)):
            for t, tm in (("all", al), ("up", up), ("flat", dt == "flat"), ("down", dt == "down")):
                k = wm & tm
                if not k.any(): continue
                e = r1 - c; g = pd.Series(r1[k]).groupby(d[k]).sum(); ek = k & np.isfinite(e); es = stats(e[ek], day[idx][ek]); ea = ek & apr
                spl.append(dict(pool_id=q.pool_id, geom=q.geom, split=w, tape=t, **stats(r1[k], day[idx][k]), best_day=g.idxmax(), avg_ex_0407=m(r1, k & apr), t_ex_0407=stats(r1[k & apr], day[idx][k & apr]).get("t"),
                    excess=es.get("avg"), excess_t=es.get("t"), excess_ex_0407=m(e, ea)))
rep, spl = pd.DataFrame(rep), pd.DataFrame(spl)
rep.round(4).to_csv(OUT / "p1a_pool111.csv", index=False); spl.round(4).to_csv(OUT / "p1a_six_split.csv", index=False)
# 1c
s6 = json.loads(sh[sh.pool_id == "POOL1222-006"].iloc[0].spec_json); print("006", s6)
cells = []
for o, x, f in itertools.product((.3, .42, .55), (1.4, 1.6, 1.8), (.25, .5, .75)):
    new = {"or_high_dist_atr": o, "range_exp": x, "spy_fo": f}
    assert set(new) <= {c[0] for c in s6["conds"]}
    s = dict(s6, conds=[[c[0], c[1], new.get(c[0], c[2])] for c in s6["conds"]])
    idx = fin("holdtr", rows(s)); r = P.r("holdtr", idx); v = np.asarray(sp[idx]) == 1; up = P.daytype[day[idx]] == "up"
    e = r - P.control("holdtr", idx, True, s6["min_adv"]); al = np.ones(len(idx), bool)
    row = dict(orh=o, rexp=x, spy_fo=f, **st(r, idx, al, "all"), **st(r, idx, ~v, "fit"), **st(r, idx, v, "valid"), **st(r, idx, up, "up"), **st(r, idx, up & ~v, "upfit"), **st(r, idx, up & v, "upvalid"),
               excess=np.nanmean(e), excess_t=stats(e[np.isfinite(e)], day[idx][np.isfinite(e)])["t"], excess_valid=np.nanmean(e[v]))
    row["ok"] = row["all_avg"] > 0 and (row["upvalid_avg"] or -1) > 0
    cells.append(row)
C = pd.DataFrame(cells); C.round(4).to_csv(OUT / "p1c_plateau006.csv", index=False)
six = rep[rep.pool_up_positive]
U = spl[(spl.tape == "up")].set_index(["pool_id", "split"])
crit = pd.DataFrame({i: dict(up_pos=U.avg[i, "ALL"] > 0, wo_best_up=(U.wo_best[i, "ALL"] or -1) > 0, fit_pos=U.avg.get((i, "FIT"), -1) > 0, valid_pos=U.avg.get((i, "VALID"), -1) > 0, ex0407=U.avg_ex_0407[i, "ALL"] > 0,
     all_wo_best=float(six.set_index("pool_id").lr8_wo_best[i]) > 0) for i in six.pool_id}).T.astype(bool)
crit["all4"] = crit[["up_pos", "wo_best_up", "fit_pos", "valid_pos"]].all(axis=1)
js = dict(n_short=len(rep), max_abs_d_avg=float(rep.d_avg.abs().max()), max_abs_d_up=float(rep.d_up.abs().max()), n_exact=int((rep.d_n == 0).sum()), within_005=int((rep.d_avg.abs() <= .005).sum()),
  pool_up_positive=int(rep.pool_up_positive.sum()), upctx=int(rep.up_ctx.sum()), upctx_and_pos=int((rep.up_ctx & rep.pool_up_positive).sum()), topup_mean=float(rep.topup.mean()), topup_median=float(rep.topup.median()),
  lr8_avg_pos=int((rep.lr8_avg > 0).sum()), lr8_fit_valid_pos=int(((rep.fit > 0) & (rep.valid > 0)).sum()), lr8_wo_best_pos=int((rep.lr8_wo_best > 0).sum()), lr8_t2=int((rep.lr8_t >= 2).sum()), lr8_up_pos=rep[rep.up_avg > 0].pool_id.tolist(),
  crit=crit.to_dict("index"), counts=crit.sum().to_dict(), plateau_ok=int(C.ok.sum()), plateau_all_pos=int((C.all_avg > 0).sum()), plateau_valid_pos=int((C.valid_avg > 0).sum()), plateau_fit_pos=int((C.fit_avg > 0).sum()), plateau_upvalid_pos=int((C.upvalid_avg > 0).sum()), plateau_upfit_pos=int((C.upfit_avg > 0).sum()),
  plateau_wo_best_pos=int((C.all_wo_best > 0).sum()), plateau_upvalid_wo_best_pos=int((C.upvalid_wo_best.astype(float) > 0).sum()), plateau_up_wo_best_pos=int((C.up_wo_best > 0).sum()), plateau_t2=int((C.all_t >= 2).sum()), plateau_excess_pos=int((C.excess > 0).sum()), seconds=round(time.time() - T0))
js = json.loads(json.dumps(js, default=lambda o: o.item())); (OUT / "p1a_summary.json").write_text(json.dumps(js, indent=1))
pd.set_option("display.width", 250); print(json.dumps(js, indent=0)); print(spl.round(3).to_string())
print(C[["orh","rexp","spy_fo","all_n","all_days","all_avg","all_t","all_wo_best","all_best_share","fit_avg","valid_avg","up_n","up_avg","up_t","up_wo_best","upfit_n","upfit_avg","upvalid_n","upvalid_days","upvalid_avg","upvalid_t","upvalid_wo_best","excess","excess_t","excess_valid","ok"]].round(3).to_string())
print(rep.loc[rep.d_n.ne(0) | rep.d_avg.abs().gt(1e-3), ["pool_id","pool_n","n_cut","pool_avg","avg_cut"]].to_string())
print(rep[rep.up_ctx][["pool_id","ctx","geom","lr8_n","lr8_avg","lr8_t","up_n","up_avg","up_t","down"]].round(3).to_string())
