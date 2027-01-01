"""Educational only - not financial advice.
KH-15 ANALYST B: exploratory, POST-HOC rows on DEV-score (each counted; none can be a finalist).
Run after b_score.py: PYTHONPATH=/home/user/kwt /home/user/kh15-scratch/venv/bin/python b_posthoc.py"""
import json, os
import numpy as np, pandas as pd
import b_common as C

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
U = C.load_units(); U = U[U.is_event].copy()
U["grp_shock30"] = pd.read_parquet(C.O + "units15_dev.parquet", columns=["grp_shock30"]).grp_shock30.reindex(U.index)
P = C.load_pool()
pairs = pd.read_parquet(C.O + "analyst_b_pairs_dev.parquet", columns=["uid", "ctl_rank", "ctl_symbol", "ctl_y", "ctl_m0", "d_m0", "n_cand"])
L = C.lift_rows(U, pairs)
P0 = L[(L.tag_kind == "fund_only") & L.group.isin(C.KEPT)]
per0 = P0.groupby("session").d.mean()
rows, conf = [], []

def add(u, label, cfg, col="d", **kw):
    r = C.lift_stat(u, label, col=col, **kw); rows.append(r); conf.append(cfg); return r

def paired(a, b, label, n):
    rows.append(C.stat((a - b).dropna(), n, label)); conf.append(None)

# X1-X4 where does the shortfall sit: by the member's own shock-minute move
for b, nm in enumerate(["z1 0-1", "z1 1-2", "z1 2-3", "z1 3+"]):
    add(P0[P0.z1_bin == b], f"X{b+1} P0, {nm}", f"X{b+1}")
# X5-X6 clock
add(P0[P0.t < 30], "X5 P0, events 09:50-09:59", "X5")
add(P0[P0.t >= 30], "X6 P0, events 10:00-14:24", "X6")
# X7-X8 halves of DEV-score by date
ss = sorted(P0.session.unique()); cut = ss[len(ss) // 2]
add(P0[P0.session < cut], f"X7 P0, first half (< {cut})", "X7")
add(P0[P0.session >= cut], f"X8 P0, second half (>= {cut})", "X8")
# X9-X10 PB2 under the two other readings of its exclusion
k2 = L.group.isin(C.KEPT) & L.src_group.isin(C.KEPT) & (L.tag_kind == "rot")
r9 = L[k2 & ~L.grp_shock30]
add(r9, "X9 PB2, exclusion read as t-30..t only", "X9")
paired(per0, r9.groupby("session").d.mean(), "P0 minus X9 (paired by session)", len(P0))
add(L[k2], "X10 PB2, no exclusion", "X10")
pb2 = L[k2 & ~L.rot_excl]
paired(per0, pb2.groupby("session").d.mean(), "P0 minus registered PB2 (paired; PB2 is an INFRA cell)", len(P0))

# X11 standing-member placebo: members of every OTHER kept group at fund-only event minutes, own fund without a
# 3-sigma shock within 30 minutes either side (all shocks in the file); same matcher.
sh = C.load_shocks()
ev = P0[["session", "t", "group"]].drop_duplicates()
evmin = ev.groupby(["session", "t"]).group.apply(set)
shd = {k: v.to_numpy() for k, v in sh.groupby(["session", "group"]).t}
cand = P[P.group.isin(C.KEPT)].merge(evmin.rename("evg").reset_index(), on=["session", "t"])
keep = np.zeros(len(cand), bool)
for i, (s, t, g, eg) in enumerate(zip(cand.session, cand.t, cand.group, cand.evg)):
    if g in eg:
        continue
    m = shd.get((s, g))
    keep[i] = m is None or not bool((np.abs(m - t) <= 30).any())
SM = cand[keep].drop(columns="evg").reset_index(drop=True)
SM["event_id"] = SM.session + "_" + SM.t.astype(str)
psm = C.match(SM, P)
Lsm = C.lift_rows(SM, psm)
print("X11 units", len(SM), "with control", len(Lsm))
add(Lsm, "X11 standing-member placebo (other kept groups' members, own fund quiet +-30 min)", "X11")
persm = Lsm.groupby("session").d.mean()
paired(per0, persm, "P0 minus X11 (paired by session) = tag net of plain membership", len(P0))
for g in C.KEPT:
    a = P0[P0.group == g].groupby("session").d.mean(); b = Lsm[Lsm.group == g].groupby("session").d.mean()
    rows.append(C.lift_stat(Lsm[Lsm.group == g], f"X11 by group: {g} members, fund quiet")); conf.append(None)
    paired(a, b, f"  {g}: tagged minus untagged (sessions with both)", int((P0.group == g).sum()))

# X12-X13 who the controls are
Pn = P[P.group == ""]; Pm = P[P.group != ""]
u0 = U.loc[P0.index]
for cfg, pool, nm in [("X12", Pn, "controls = stocks in no group"), ("X13", Pm, "controls = members of other groups only")]:
    pr = C.match(u0, pool); add(C.lift_rows(u0, pr), f"{cfg} P0, {nm}", cfg)
pq_ = pairs[pairs.uid.isin(P0.index)].copy()
pq_["session"] = U.loc[pq_.uid, "session"].values; pq_["t"] = U.loc[pq_.uid, "t"].values
pq_ = pq_.merge(P[["session", "t", "symbol", "group"]].rename(columns={"symbol": "ctl_symbol", "group": "cg"}), on=["session", "t", "ctl_symbol"], how="left")
print("P0 control rows that sit in no group: %.1f%%" % (100 * pq_.cg.eq("").mean()))
# X14 M0-gap adjusted
P0a = P0.assign(da=P0.d - (P0.m0 - P0.cm0))
add(P0a, "X14 P0 minus the M0 gap left by the match", "X14", col="da")
# X15 levels against the minute's base rate (all ranked names)
P0b = P0.assign(db=P0.y.astype(float) - P0.n_y1 / P0.n_ranked, cy=P0.n_y1 / P0.n_ranked)
add(P0b, "X15 P0 units against the minute's base rate (no own-state control)", "X15", col="db")
P0c = P0.assign(db=P0.cy - P0.n_y1 / P0.n_ranked, y=P0.cy, cy=P0.n_y1 / P0.n_ranked)
add(P0c, "X16 matched controls against the minute's base rate", "X16", col="db")

T = pd.DataFrame(rows)
T.to_csv(os.path.join(C.HERE, "04_posthoc_rows.csv"), index=False)
print(T.drop(columns=["best_day", "sd_pts"]).round(3).to_string())
json.dump({"posthoc_scored": [c for c in conf if c], "n_posthoc": len([c for c in conf if c])},
          open(os.path.join(C.HERE, "configs_posthoc.json"), "w"), indent=1)
