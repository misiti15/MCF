"""Educational only - not financial advice.
KH-15 ANALYST B: the registered lane-B rows on DEV-score (rows 1, 3-7, 12-20) + matching fairness.
Run: PYTHONPATH=/home/user/kwt /home/user/kh15-scratch/venv/bin/python b_score.py"""
import json, os
import numpy as np, pandas as pd
import b_common as C

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
U = C.load_units(); P = C.load_pool()
U = U[U.is_event].copy()
print("units in events by tag_kind", U.tag_kind.value_counts().to_dict())

# sanity on bins (builder columns against my own reading of the text)
zb = np.digitize(U.z1.fillna(0).to_numpy(), [1, 2, 3])
print("z1_bin mismatches", int((zb != U.z1_bin.to_numpy()).sum()), "of", len(U))

# my own matched controls for every event unit
pairs = C.match(U, P, extra_cols=[f + "_pr" for f in C.FACTS] + C.FACTS)
pairs.to_parquet(C.O + "analyst_b_pairs_dev.parquet")
bp = pd.read_parquet(C.O + "ctrl15_dev.parquet")
mine = set(zip(U.loc[pairs.uid, "event_id"], U.loc[pairs.uid, "tag_kind"], U.loc[pairs.uid, "group"], U.loc[pairs.uid, "symbol"], pairs.ctl_symbol))
theirs = bp.merge(U[["event_id", "tag_kind", "group", "symbol"]].drop_duplicates(), on=["event_id", "tag_kind", "group", "symbol"])
theirs = set(zip(theirs.event_id, theirs.tag_kind, theirs.group, theirs.symbol, theirs.ctl_symbol))
print("pairs mine", len(mine), "builder (event units)", len(theirs), "common", len(mine & theirs))

L = C.lift_rows(U, pairs)
rows, conf = [], []

def add(u, label, cfg, **kw):
    r = C.lift_stat(u, label, **kw); rows.append(r); conf.append(cfg); return r

kept = L.group.isin(C.KEPT)
P0 = L[(L.tag_kind == "fund_only") & kept]
allP0 = U[(U.tag_kind == "fund_only") & U.group.isin(C.KEPT)]
print("P0 units", len(allP0), "with control", len(P0), "no-control share %.2f%%" % (100 * (1 - len(P0) / len(allP0))))
r0 = add(P0, "1 P0=B1 matched lift (7 groups, fund-only)", "P0")
per0 = P0.groupby("session").d.mean()
sd = per0.std(ddof=1); n = len(per0)
print("MDE line: sd of per-session P0 %.2f pts, sessions %d, MDE(2.15+0.84) DEV %.2f pts; at 141 sessions %.2f pts"
      % (100 * sd, n, 100 * 2.99 * sd / np.sqrt(n), 100 * 2.99 * sd / np.sqrt(141)))

# row 3 B2 quiet members
B2 = P0[(P0.z1 < 1.0) & (P0.rng_30_pr < 0.5)]
add(B2, "3 B2 quiet members (z1<1 and rng_30 below minute median)", "B2")

# row 4 PB1: first control against its other controls (P0 units with >= 2 controls)
pp = pairs[pairs.uid.isin(P0.index)]
first = pp[pp.ctl_rank == 1].set_index("uid").ctl_y
oth = pp[pp.ctl_rank > 1].groupby("uid").ctl_y.mean()
pb = pd.DataFrame({"y": first, "cy": oth}).dropna()
pb["d"] = pb.y - pb.cy
pb = pb.join(U[["session", "event_id"]])
add(pb, "4 PB1 matcher placebo (first control vs its other controls)", "PB1")
per1 = pb.groupby("session").d.mean()
net = (per0 - per1).dropna()
rows.append(C.stat(net, len(P0), "1-4 P0 net of PB1 (paired by session)")); conf.append(None)

# row 5 PB2 rotated map (cell-level INFRA at the builder: floor missed; shown for information)
R = L[(L.tag_kind == "rot") & (~L.rot_excl) & L.group.isin(C.KEPT) & L.src_group.isin(C.KEPT)]
Rall = L[(L.tag_kind == "rot") & (~L.rot_excl)]
print("PB2 units (not excluded, with control): all", len(Rall), "both groups kept", len(R), "floor", len(allP0) / 2)
add(R, "5 PB2 rotated-map placebo (both groups kept; floor missed = INFRA cell)", "PB2")

# row 6 J1, row 7 D1
add(L[(L.tag_kind == "joint") & kept], "6 J1 joint SPY-jolt minutes", "J1")
add(P0[P0.fund_z.abs() >= 4.0], "7 D1 dose fund |z|>=4", "D1")

# rows 12-19 by group (CHINA dropped before any score: counted, not scored)
grp = {}
for i, g in zip([12, 13, 14, 15, 16, 18, 19], C.KEPT):
    grp[g] = add(P0[P0.group == g], f"{i} G {g}", "G_" + g)
conf.append("G_CHINA(dropped, not scored)")
# H7 arithmetic: pooled P0 with each group left out
for g in C.KEPT:
    rows.append(C.lift_stat(P0[P0.group != g], f"H7 arithmetic: P0 without {g}")); conf.append(None)

# row 20 BT
bt = L[(L.tag_kind == "btc")]
print("btc units joint split", U[U.tag_kind == "btc"].joint.value_counts().to_dict())
add(bt[~bt.joint], "20 BT bitcoin apart (fund-only IBIT shocks)", "BT")

T = pd.DataFrame(rows)
T.to_csv(os.path.join(C.HERE, "01_registered_rows.csv"), index=False)
print(T.drop(columns=["best_day", "sd_pts"]).round(3).to_string())
pd.DataFrame({"P0": per0, "PB1": per1, "n_units": P0.groupby("session").size()}).to_csv(os.path.join(C.HERE, "02_P0_per_session.csv"))

# matching fairness: P0 units against the mean of their controls, 16 facts (percentile and raw) + M0
cm = pairs[pairs.uid.isin(P0.index)].groupby("uid")[[f + "_pr" for f in C.FACTS] + C.FACTS + ["ctl_m0"]].mean()
fr = []
for f in C.FACTS + ["m0"]:
    for suf in (["_pr", ""] if f != "m0" else [""]):
        a = P0[f + suf].astype(float); b = cm["ctl_m0" if f == "m0" else f + suf].reindex(P0.index)
        sdp = np.sqrt((a.var() + b.var()) / 2)
        fr.append({"fact": f + suf, "unit_mean": a.mean(), "ctl_mean": b.mean(), "unit_median": a.median(), "ctl_median": b.median(),
                   "smd": (a.mean() - b.mean()) / sdp if sdp > 0 else np.nan, "in_match": f in ("z1", "rng_30", "rvol_sofar", "m0")})
F = pd.DataFrame(fr); F.to_csv(os.path.join(C.HERE, "03_fairness.csv"), index=False)
print(F.round(4).to_string())
print("controls per unit", pairs[pairs.uid.isin(P0.index)].groupby("uid").size().value_counts().sort_index().to_dict())
print("distinct control rows", pairs[pairs.uid.isin(P0.index)].assign(s=U.loc[pairs[pairs.uid.isin(P0.index)].uid, "session"].values, t=U.loc[pairs[pairs.uid.isin(P0.index)].uid, "t"].values)[["s", "t", "ctl_symbol"]].drop_duplicates().shape[0])
json.dump({"registered_scored": [c for c in conf if c], "n_registered_scored": len([c for c in conf if c and "dropped" not in c])},
          open(os.path.join(C.HERE, "configs_registered.json"), "w"), indent=1)
