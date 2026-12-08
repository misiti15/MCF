"""OV-08 scoring (PREREG.md + addendum A). Educational only - not financial advice.
Engine label: 2-year backtest-type history scored with the swarm_1207 harness stock_r (1-ATR stop, LR8 costs)."""
import glob, json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/wt_ov_NEWDATA/research/swarm_1207/harness")
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/wt_ov_NEWDATA/research/overnight_1207/OV-08")
import swarmlib as S
from ovstats import summ

D = sys.argv[1]  # data dir (ovnd)
OUT = sys.argv[2]

def load(dirn):
    X = pd.concat([pd.read_parquet(f) for f in glob.glob(f"{D}/{dirn}/p_*.parquet")], ignore_index=True)
    X["t"] = pd.to_datetime(X.t, utc=True).dt.tz_convert("America/New_York")
    X["d"] = X.t.dt.strftime("%Y-%m-%d"); X["hm"] = X.t.dt.hour * 100 + X.t.dt.minute
    X["dv"] = X.v * X.vw.fillna(X.c)
    return X.drop_duplicates(["sym", "t"])

E = load("ext")
rth = E[(E.hm >= 930) & (E.hm <= 1530)]
day = rth.groupby(["sym", "d"]).agg(o=("o", "first"), c=("c", "last"), nb=("c", "size")).reset_index()
day = day[day.nb >= 10].sort_values(["sym", "d"])
day["pd"] = day.groupby("sym").d.shift(); day["pc"] = day.groupby("sym").c.shift()
day = day[(pd.to_datetime(day.d) - pd.to_datetime(day.pd)).dt.days <= 5]
pm = E[(E.hm >= 400) & (E.hm < 930)].groupby(["sym", "d"]).agg(pm_last=("c", "last"), pm_dv=("dv", "sum")).reset_index()
ah = E[(E.hm >= 1600) & (E.hm < 2000)].groupby(["sym", "d"]).agg(ah_last=("c", "last"), ah_dv=("dv", "sum")).reset_index()
ah = ah.rename(columns={"d": "pd"})
B = load("boats")
# overnight window 20:00 D-1 .. 04:00 D -> assign to the next RTH date: evening bars belong to the following session
B = B[(B.hm >= 2000) | (B.hm < 400)].copy()
ev_ = B.hm >= 2000
B["pd_key"] = np.where(ev_, B.d, None)
B["d_key"] = np.where(~ev_, B.d, None)
day_idx = day[["sym", "d", "pd"]]
Bev = B[ev_].merge(day_idx, left_on=["sym", "d"], right_on=["sym", "pd"], suffixes=("_b", ""))
Bmo = B[~ev_].merge(day_idx, left_on=["sym", "d"], right_on=["sym", "d"])
Bn = pd.concat([Bev[["sym", "d", "t", "c", "dv"]], Bmo[["sym", "d", "t", "c", "dv"]]]).sort_values("t")
ng = Bn.groupby(["sym", "d"]).agg(n_last=("c", "last"), n_dv=("dv", "sum")).reset_index()

ev = day.merge(pm, on=["sym", "d"], how="left").merge(ah, on=["sym", "pd"], how="left").merge(ng, on=["sym", "d"], how="left")
ev["gap"] = ev.o / ev.pc - 1
ev = ev[ev.gap.abs() >= 0.02]
den = ev.o - ev.pc
ev["ext_share"] = ((ev.pm_last - ev.pc) / den).clip(-1, 2)
ev["ah_share"] = ((ev.ah_last - ev.pc) / den).clip(-1, 2)
ev["night_share"] = ((ev.n_last - ev.pc) / den).clip(-1, 2)
T = pd.read_parquet(f"{D}/tgt_X300.parquet")
ev = ev.rename(columns={"sym": "symbol", "d": "date"}).merge(T, on=["symbol", "date"], how="inner", suffixes=("", "_p"))
ev["ext_vol"] = (ev.pm_dv.fillna(0) + ev.ah_dv.fillna(0)) / ev.adv20
ev["night_vol"] = ev.n_dv / ev.adv20
ev["gap_pct"] = ev.gap
ev = ev[(ev.px >= 5)]
S.no_locked(ev.date)
ev["split"] = np.where(ev.date <= "2025-09-30", "TRAIN", "TEST")
side_c = np.sign(ev.gap).to_numpy()
for h in ("60", "rod"):
    ev[f"r_cont_{h}"] = S.stock_r(ev, side_c, h)
    ev[f"r_fade_{h}"] = S.stock_r(ev, -side_c, h)
ev.to_parquet(f"{D}/ov08_events.parquet")

res = {"events": {k: int((ev.split == k).sum()) for k in ("TRAIN", "TEST")},
       "days": {k: int(ev[ev.split == k].date.nunique()) for k in ("TRAIN", "TEST")},
       "coverage": {f: round(float(ev[f].notna().mean()), 3) for f in ("ext_share", "ah_share", "night_share", "night_vol")},
       "baseline": {}, "cells": [], "finalists": []}
TR, TE = ev[ev.split == "TRAIN"], ev[ev.split == "TEST"]
for h in ("60", "rod"):
    for sd in ("cont", "fade"):
        res["baseline"][f"{sd}_{h}"] = {k: summ(x[f"r_{sd}_{h}"], x.date) for k, x in (("TRAIN", TR), ("TEST", TE))}
FEATS = ["ext_share", "ah_share", "ext_vol", "night_share", "night_vol"]
for f in FEATS:
    tr = TR[TR[f].notna()]
    q1, q2 = tr[f].quantile([1 / 3, 2 / 3])
    def bucket(x):
        return np.select([x[f] <= q1, x[f] <= q2], [0, 1], 2)
    for h in ("60", "rod"):
        cells = []
        for b in range(3):
            for sd in ("cont", "fade"):
                x = tr[bucket(tr) == b]
                s = summ(x[f"r_{sd}_{h}"], x.date)
                cells.append({"feature": f, "horizon": h, "tercile": b, "side": sd, "cuts": [round(q1, 4), round(q2, 4)], "TRAIN": s})
        res["cells"] += cells
        best = max(cells, key=lambda c: c["TRAIN"]["avg_r"])
        te = TE[TE[f].notna()]
        x = te[bucket(te) == best["tercile"]]
        fin = dict(best); fin["TEST"] = summ(x[f"r_{best['side']}_{h}"], x.date)
        fin["TEST_baseline_same_side"] = summ(te[f"r_{best['side']}_{h}"], te.date)
        fin["TEST_mean_move_cont_atr"] = round(float((np.sign(x.gap) * x[f"f_{h}_atr"]).mean()), 4)
        res["finalists"].append(fin)
json.dump(res, open(OUT, "w"), indent=1, default=float)
for fn in res["finalists"]:
    print(fn["feature"], fn["horizon"], fn["tercile"], fn["side"], "TRAIN", fn["TRAIN"]["avg_r"], fn["TRAIN"]["day_t"], fn["TRAIN"]["n"],
          "| TEST", fn["TEST"].get("avg_r"), fn["TEST"].get("day_t"), fn["TEST"].get("n"), "base", fn["TEST_baseline_same_side"].get("avg_r"))
print(json.dumps(res["baseline"])[:1500]); print(res["events"], res["days"], res["coverage"])
