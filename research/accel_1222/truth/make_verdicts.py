import sys, json, re, hashlib
sys.path.insert(0, sys.argv[1]); import truth
import numpy as np, pandas as pd
ss, tr = truth.load()
rec = truth.record(tr)
rec["verdict"] = truth.verdict_of(rec)
meta = ss.groupby("setup").agg(family=("family", "first"), side=("side", "first"),
                               seat_sessions=("seated", "sum"),
                               accounts=("account", lambda v: ",".join(sorted(set(v)))),
                               first_seat=("date", "min"), last_seat=("date", "max")).reset_index()
nongy = ss[(ss.account != "graveyard") & (ss.seated == 1)].groupby("setup").agg(seat_sessions_testing=("date", "nunique")).reset_index()
gy = ss[(ss.account == "graveyard") & (ss.seated == 1)].groupby("setup").agg(seat_sessions_gy=("date", "nunique")).reset_index()
v = meta.merge(nongy, on="setup", how="left").merge(gy, on="setup", how="left").merge(rec, on="setup", how="left")
v[["seat_sessions_testing", "seat_sessions_gy"]] = v[["seat_sessions_testing", "seat_sessions_gy"]].fillna(0).astype(int)
v["verdict"] = v["verdict"].fillna("NO_TRADES")
v["trades"] = v["trades"].fillna(0).astype(int); v["active"] = v["active"].fillna(0).astype(int)
# parent group: copies / FD / WB / spinoffs share a group so a by-setup split never puts parent and copy on both sides
def group(s):
    g = re.sub(r"(-WB\d+)+$", "", s)
    g = re.sub(r"-WB\d+", "", g)
    g = re.sub(r"(-FD|-fd)$", "", g)
    g = re.sub(r"^NM-", "", g)
    return g
v["group"] = v.setup.map(group)
# eventual verdict date = the session the reps gate is met (earliest session a verdict is allowed under today's rules)
# and the "stable" session = first active session from which the running firm verdict equals the final one forever after
vd, st, vd_seat, sf = {}, {}, {}, {}
for s, g in tr.sort_values(["date", "entry_time"]).groupby("setup"):
    dd = g.groupby("date")["r"].agg(["sum", "size"]).reset_index()
    fin = v.loc[v.setup == s, "verdict"].iat[0]
    if fin not in ("GOOD", "BAD", "UNDECIDED"):
        continue
    run = []
    for k in range(1, len(dd) + 1):
        sub = g[g.date.isin(dd.date.iloc[:k])]
        r = truth.record(sub)
        run.append(truth.verdict_of(r).iat[0])
    reps_k = next(i for i, x in enumerate(run) if x != "NO_REPS")
    vd[s] = (reps_k + 1, dd.date.iat[reps_k])
    stable = None
    for i in range(len(run) - 1, -1, -1):
        if run[i] == fin:
            stable = i
        else:
            break
    st[s] = (stable + 1 if stable is not None else None, dd.date.iat[stable] if stable is not None else None)
    free = [truth.verdict_of(truth.record(g[g.date.isin(dd.date.iloc[:k])]), 0, 0).iat[0] for k in range(1, len(dd) + 1)]
    fs = None
    for i in range(len(free) - 1, -1, -1):
        if free[i] == fin:
            fs = i
        else:
            break
    sf[s] = fs + 1 if fs is not None else None
v["reps_met_active"] = v.setup.map(lambda s: vd.get(s, (None, None))[0])
v["reps_met_date"] = v.setup.map(lambda s: vd.get(s, (None, None))[1])
v["stable_active"] = v.setup.map(lambda s: st.get(s, (None, None))[0])
v["stable_date"] = v.setup.map(lambda s: st.get(s, (None, None))[1])
v["stable_nogate_active"] = v.setup.map(lambda s: sf.get(s))
v["verdict_lenient"] = np.where(v.verdict.isin(["NO_REPS", "NO_TRADES"]), v.verdict,
                         np.where((v.avg_r > 0) & (v.avg_r_wo_best > 0), "POS", np.where(v.verdict == "BAD", "BAD", "MIXED")))
seats = ss[ss.seated == 1][["setup", "date"]].drop_duplicates().sort_values("date")
def seats_until(s, d):
    if d is None or (isinstance(d, float) and np.isnan(d)):
        return None
    x = seats[seats.setup == s]
    return int((x.date <= d).sum())
v["reps_met_seat_sessions"] = [seats_until(s, d) for s, d in zip(v.setup, v.reps_met_date)]
v["stable_seat_sessions"] = [seats_until(s, d) for s, d in zip(v.setup, v.stable_date)]
v = v.sort_values(["verdict", "setup"])
v.to_csv(f"{sys.argv[1]}/verdicts.csv", index=False)
print(v.verdict.value_counts().to_string())

# ------------------------------------------------------------------ split (seeded hash, groups kept together, stratified)
SEED = "accel-truth-20261222"
g = v.groupby("group").agg(verdict=("verdict", lambda x: x.mode().iat[0]), side=("side", "first"), family=("family", "first")).reset_index()
fam_n = g.family.value_counts()
g["fam_s"] = g.family.where(g.family.map(fam_n) >= 4, "_small")
g["stratum"] = g.verdict + "|" + g.side.fillna("na") + "|" + g.fam_s
g["h"] = g.group.map(lambda x: int(hashlib.sha256((SEED + x).encode()).hexdigest()[:12], 16))
test_groups = set()
for _, sg in g.sort_values("h").groupby("stratum"):
    k = int(round(0.30 * len(sg)))
    # small strata: carry fractional remainder by hash order (deterministic)
    if len(sg) < 4:
        k = int(sg.h.iat[0] % 10 < 3) if len(sg) == 1 else max(0, int(round(0.30 * len(sg))))
    test_groups |= set(sg.group.iloc[:k])
v["part"] = np.where(v.group.isin(test_groups), "test", "fit")
sp = {"asof": "2026-12-22", "seed": SEED,
      "by_setup": {"rule": "70/30 by parent group (copies -WBn/-FD/NM- kept with parent), stratified by eventual verdict x side x family (families < 4 groups pooled); seeded sha256 order",
                   "fit": sorted(v[v.part == "fit"].setup), "test": sorted(v[v.part == "test"].setup),
                   "counts": {p: v[v.part == p].verdict.value_counts().to_dict() for p in ("fit", "test")}},
      "out_of_time": {"cutoff": truth.OOT_CUTOFF, "fit": "sessions 2026-10-06 .. 2026-12-01 (40 sessions)",
                      "test": "sessions 2026-12-02 .. 2026-12-21 (14 sessions, ARENA rulebook)",
                      "warning": "the cutoff is also a rule change (ARENA U2: 1R = 0.125% equity, -2R per-setup daily stop on closed R in every account, 400 slots). OOT results mix setup drift with the rule change; say so."},
      "eventual_verdict_note": "verdicts.csv uses the FULL record (both periods). For out-of-time work, score predictions made from fit-period data against test-period outcomes (truth.record on the test slice), not against verdicts.csv alone, or the label leaks the test period."}
json.dump(sp, open(f"{sys.argv[1]}/split.json", "w"), indent=1)
print(json.dumps(sp["by_setup"]["counts"]))
v.sort_values(["verdict", "setup"]).to_csv(f"{sys.argv[1]}/verdicts.csv", index=False)
