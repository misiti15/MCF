"""Part 3: the 12 pre-registered new up-tape shorts (PREREG.md). Source: 2-year screen. Educational only - not financial advice."""
import json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path[:0] = [str(Path(__file__).parent), "/home/user/MCF"]
from common import Panel, stats
from mcf.research.generator.screen import _cmp
from mcf.research.generator.spec import WINDOWS
T0 = time.time(); ROOT = Path(__file__).parents[1]; OUT = ROOT / "results"
SCR = Path("/tmp/claude-0/-home-user-MCF/d5002f0b-ea09-58dc-89da-810b1339a6e7/scratchpad")
P = Panel(); a = P.a; NDRAW = 200; BIG = "2025-04-07"
IDEAS = {
    "S1_CLIMAX": (950, 1100, [("or_high_dist_atr", ">=", .5), ("range_exp", ">=", 1.5), ("upper_wick", ">=", .5)]),
    "S2_STALL": (1100, 1400, [("ret_since950_atr", ">=", .5), ("bars_since_hod", ">=", 3), ("ret3", "<", 0)]),
    "S3_SPENT": (1400, 1500, [("fromOpen_atr", ">=", 1.0), ("day_vs_prev_range", ">=", 1.25), ("ret3", "<", 0)]),
    "S4_THIN": (1030, 1400, [("bear_div", "==", 1), ("fromOpen_atr", ">=", .5), ("rvol_day", "<=", 1.0)]),
}
GEOMS = ("t05s1", "t1s1", "holdtr")
day, tod = np.asarray(P.day), np.asarray(a["tod"])
base = np.flatnonzero(_cmp(a["spy_fo"], ">", np.float16(.25)))              # up tape; whole minutes, spy_fo is constant within a minute
base = base[a["adv20"][base] >= 95e6]

def conds(idx, lo, hi, cs, fl=0):
    idx = idx[(tod[idx] >= lo) & (tod[idx] <= hi)]
    if fl: idx = idx[a["adv20"][idx] >= fl]
    for c, op, v in cs:
        idx = idx[_cmp(a[c][idx].astype(np.float32), op, np.float32(np.float16(v)))]
    return P.first(idx)

class Minutes:
    """Finite-R universe rows grouped by date+minute: exact same-minute mean and random same-minute draws."""
    def __init__(self, geom, fl):
        rows = base[a["adv20"][base] >= fl] if fl > 95e6 else base
        v = P.r(geom, rows); ok = np.isfinite(v); v = v[ok].astype(np.float32); rows = rows[ok]
        k = day[rows].astype(np.int32) * 2400 + tod[rows].astype(np.int32)
        o = np.argsort(k, kind="stable"); self.v = v[o]; k = k[o]
        self.u, self.s, self.n = np.unique(k, return_index=True, return_counts=True)
        self.mu = np.add.reduceat(self.v.astype(np.float64), self.s) / self.n
    def at(self, idx):
        k = day[idx].astype(np.int32) * 2400 + tod[idx].astype(np.int32)
        j = np.searchsorted(self.u, k); assert (self.u[j] == k).all(); return j
    def draw(self, j, rng):
        return self.v[self.s[j] + (rng.random(len(j)) * self.n[j]).astype(np.int64)]

f = lambda x: -9e9 if x is None else x
rows, trades, yrs = [], [], []
def score(name, idx, geom, mn, new=True):
    r = P.r(geom, idx); ok = np.isfinite(r); idx, r = idx[ok], r[ok]
    d = day[idx]; va = P.split[idx] == 1; dt = P.daytype[d]; up = dt == "up"; big = P.days[d] == BIG
    j = mn.at(idx); x = r - mn.mu[j]; rng = np.random.default_rng(20261223)
    dr = np.array([[(q := mn.draw(j, rng)).mean(), q[up].mean()] for _ in range(NDRAW)])
    m = {"setup": name, "exit": geom, "dropped_nan": int((~ok).sum())}
    for lab, s in dict(all=slice(None), fit=~va, valid=va, up=up, flat=dt == "flat", down=dt == "down", up_fit=up & ~va, up_valid=up & va,
                       all_ex0407=~big, up_ex0407=up & ~big, up_fit_ex0407=up & ~va & ~big).items():
        z = stats(r[s], d[s]); m.update({f"{lab}_{k}": v for k, v in z.items()})
    for lab, s in dict(all=slice(None), fit=~va, valid=va, up=up, up_fit=up & ~va, up_valid=up & va, up_ex0407=up & ~big).items():
        z = stats(x[s], d[s]); m[f"excess_{lab}"], m[f"excess_{lab}_t"] = z.get("avg"), z.get("t")
    S = pd.Series(r).groupby(P.days[d]).sum()
    m.update(best_day=S.idxmax(), best_day_r=S.max(), worst_day=S.idxmin(), worst_day_r=S.min(), total_r=r.sum(), win=(r > 0).mean(), control=mn.mu[j].mean(),
        rand_p95=np.percentile(dr[:, 0], 95), rand_p50=np.median(dr[:, 0]), rand_beat=(r.mean() > dr[:, 0]).mean(), rand_up_p95=np.percentile(dr[:, 1], 95),
        per_day=len(r) / P.n_days, per_active_day=len(r) / len(np.unique(d)), up_share_trades=up.mean(), topup_r=(P.r(geom, idx, False) - r).mean(), green_days=(S > 0).mean())
    p = {"fit>0": m["fit_avg"] > 0, "valid>0": m["valid_avg"] > 0, "t>=2.87": f(m["all_t"]) >= 2.87, "wo_best>0": f(m["all_wo_best"]) > 0,
         "share<50%": m["all_best_share"] is not None and m["all_best_share"] < .5, "up_fit>0": m["up_fit_avg"] > 0, "up_valid>0": m["up_valid_avg"] > 0,
         "up_wo_best>0": f(m["up_wo_best"]) > 0, "rand_p95": m["all_avg"] > m["rand_p95"]}
    q = {"avg>0": m["all_avg"] > 0, "valid>0": m["valid_avg"] > 0, "wo_best>0": f(m["all_wo_best"]) > 0, "up>0": m["up_avg"] > 0,
         "excess_fit>0": m["excess_fit"] > 0, "excess_valid>0": m["excess_valid"] > 0}
    m["verdict"] = "PASS" if all(p.values()) else "PROMISING" if all(q.values()) else "FAIL"
    m["fails_pass"] = "; ".join(k for k, v in p.items() if not v); m["fails_promising"] = "; ".join(k for k, v in q.items() if not v)
    m["avg<=-.05 & t<=-2"] = m["all_avg"] <= -.05 and f(m["all_t"]) <= -2
    if not new: m["verdict"] = "reference (not one of the 12)"
    rows.append(m)
    trades.append(pd.DataFrame(dict(setup=name, exit=geom, symbol=P.sym_names[P.sym_codes[idx]], date=P.days[d], tod=tod[idx], r=r.round(5), r_pool_basis=P.r(geom, idx, False).round(5),
        control=mn.mu[j].round(5), atr_d_pct=a["atr_d_pct"][idx].astype(float).round(4), adv20=a["adv20"][idx].round(0), spy_fo=a["spy_fo"][idx].astype(float).round(4),
        split=np.where(va, "VALID", "FIT"), daytype=dt, row=idx)))
    return m

hits = {k: conds(base, lo, hi, cs) for k, (lo, hi, cs) in IDEAS.items()}
chk = {}
for g in GEOMS:
    mn = Minutes(g, 95e6)
    for k, idx in hits.items(): score(k, idx, g, mn)
    if g == "holdtr":                                        # cross-check of the grouped control with brute force on 8 trades
        t = hits["S4_THIN"][::max(1, len(hits["S4_THIN"]) // 8)]; e = []
        for i, c in zip(t, mn.mu[mn.at(t)]):
            k = np.flatnonzero((day == day[i]) & (tod == tod[i])); k = k[a["adv20"][k] >= 95e6]; e.append(abs(np.nanmean(P.r(g, k)) - c))
        chk["control_max_err"] = float(max(e))
    del mn
pool = pd.read_csv(SCR / "res/research/gen_pool_1222/pool.csv"); q = pool[pool.pool_id == "POOL1222-006"].iloc[0]; s = json.loads(q.spec_json); chk["spec006"] = s
lo, hi = WINDOWS[s["window"]]
score("POOL1222-006", conds(base, lo, hi, s["conds"], s["min_adv"]), q.geom, Minutes(q.geom, s["min_adv"]), new=False)
R = pd.DataFrame(rows); new = R[R.setup != "POOL1222-006"]
best = new.loc[new.groupby("setup").fit_avg.idxmax()]; bt = new.loc[new.groupby("setup").fit_t.idxmax()]
fin = set(zip(best.setup, best.exit)); R["finalist"] = [(a_, b_) in fin for a_, b_ in zip(R.setup, R.exit)]
chk["finalists"] = sorted(map(list, fin)); chk["best_by_fit_t"] = sorted(map(list, zip(bt.setup, bt.exit)))
T = pd.concat([t for t in trades if (t.setup.iloc[0], t.exit.iloc[0]) in fin or t.setup.iloc[0] == "POOL1222-006"])
T.to_csv(SCR / "tmp/finalist_trades.csv", index=False); chk["trade_rows"] = T.groupby("setup").size().to_dict()
assert not ((T.date >= "2024-11-01") & (T.date <= "2025-02-28")).any()
INV = {"SQQQ","SOXS","SPXU","SDS","PSQ","SH","TZA","UVXY","SPXS","SDOW","QID","TECS","FAZ","LABD","VXX","VIXY","UVIX","TSLQ","TSLZ","NVDQ","NVD","MSTZ","SMST","KOLD","SCO","DXD","RWM","TWM","DOG","YANG","ERY","DRIP","TBT","TMV","SARK","SBIT","ZSL","JDST","DUST","FNGD","BITI","ETHD","AMDS","WEBS"}
I = T[T.symbol.isin(INV)]; chk["inverse_etfs"] = {k: {"n": len(g), "avg": round(g.r.mean(), 3), "share_total_r": round(g.r.sum() / T[T.setup == k].r.sum(), 3)} for k, g in I.groupby("setup")}
chk["rows_uptape"] = len(base); chk["seconds"] = round(time.time() - T0)
import resource; chk["peak_gb_incl_mmap"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2)
R.round(4).to_csv(OUT / "p3_configs.csv", index=False); (OUT / "p3_summary.json").write_text(json.dumps(chk, indent=1, default=str))
pd.set_option("display.width", 250); print(R.round(4).set_index(["setup", "exit"]).T.to_string()); print(json.dumps(chk, indent=1, default=str))
