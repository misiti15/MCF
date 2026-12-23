# Evidence attribution of shadow-only (`only`, Testing A) misses and extras vs the same setups' Live trades.
# Live = run 1 (LR8 after costs, truth trades.csv), Shadow = testing2 run 3 mode only (fills B).
# usage: python attrib.py design|holdout|all  [tol]      Educational only - not financial advice.
import pickle, sys, json, collections
import pandas as pd, numpy as np

F = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r2/verify_shadowrepair/"
T = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth/"
PART = sys.argv[1] if len(sys.argv) > 1 else "design"
TOL = int(sys.argv[2]) if len(sys.argv) > 2 else 2
CUT = "2026-12-08"
d = pickle.load(open(F + "inputs.pkl", "rb"))
kk, only, L, tr, sh, po = d["kk"], d["only"], d["L"], d["tr"], d["sh"], d["polls"]
pdiff = pd.read_csv(F + "params_diff.csv")
pbad = set(zip(pdiff[pdiff.ndiff > 0].setup, pdiff[pdiff.ndiff > 0].day))
inpart = (lambda day: day < CUT) if PART == "design" else (lambda day: day >= CUT) if PART == "holdout" else (lambda day: True)
RES = ("halted", "daily loss limit", "max trades/day", "max concurrent positions", "max positions for this setup", "twin held",
       "already in symbol", "opposite side held", "lot cap", "position mismatch", "rejected", "same setup, same moment",
       "scaled loss limit", "shock-v failsafe")

# ---- live entries = Live trades joined to their submitted signal (decision minute)
sub = L[L.status.isin(["submitted", "dry_run"])].drop_duplicates("broker_order_id")
lt = tr.merge(sub[["broker_order_id", "min", "poll", "side", "reason"]].rename(columns={"side": "side_i"}), on="broker_order_id", how="left")
assert lt["min"].notna().all(), "live trade without a submitted signal"
lt = lt[[inpart(x) for x in lt.date]].reset_index(drop=True)
lt["side_i"] = lt.side_i.astype(int)
ent = only[only.status == "shadow_entered"].copy()
ent = ent[[inpart(x) for x in ent.day]].reset_index(drop=True)
ent = ent.merge(sh[["broker_order_id", "r_shadow"]], on="broker_order_id", how="left")
oskip = only[(only.status == "shadow_skipped")]

# ---- match (greedy nearest within TOL, r1 rule)
idx = collections.defaultdict(list)
for j, y in ent.iterrows():
    idx[(y.strategy, y.day, y.symbol, int(y.side))].append(j)
used, mt = set(), {}
order = sorted(range(len(lt)), key=lambda i: (lt.loc[i, "date"], lt.loc[i, "min"]))
for i in order:
    x = lt.loc[i]
    best = None
    for j in idx.get((x.setup, x.date, x.symbol, x.side_i), []):
        if j in used: continue
        dd = abs(ent.loc[j, "min"] - x["min"])
        if dd <= TOL and (best is None or dd < best[0]): best = (dd, j)
    if best:
        used.add(best[1]); mt[i] = best[1]

# ---- poll evidence (testing2): polls whose latest bar == the decision bar; scanned-ness
po = po.copy(); po["ts"] = pd.to_datetime(po.day + " " + po.t); po = po.sort_values("ts").drop_duplicates("ts").reset_index(drop=True)
po["lmm"] = [int(s[:2]) * 60 + int(s[3:5]) if isinstance(s, str) and len(s) >= 5 else -1 for s in po.lm]
po["gap"] = po.groupby("day").ts.diff().dt.total_seconds()
po["seg"] = ((po.gap.isna()) | (po.gap > 300)).cumsum()
po["k"] = po.groupby("seg").cumcount()
orow = d["t2all"]; orow = orow[(orow["mode"] == "only") & (orow.status != "shadow_session")]
# AMENDMENT A1 (after design-day look, before any held-out scoring): scanned-ness is proven only by an `only` row of
# ANOTHER setup at that poll (own rows would make it circular); parity uses the day's poll index, +-10 polls.
orow = orow.assign(ps=orow.poll.dt.floor("s"))
rows_at = orow.groupby("ps").strategy.agg(set).to_dict()
po["kd"] = po.groupby("day").cumcount()
po_by = {k: g for k, g in po.groupby(["day", "lmm"])}
po_day = {k: g for k, g in po.groupby("day")}


def poll_state(setup, day, m):
    pp = po_by.get((day, int(m)))
    if pp is None or not len(pp): return "no_poll_on_bar"
    if any(len(rows_at.get(t, set()) - {setup}) for t in pp.ts): return "scan_proven"
    g = po_day[day]
    for r in pp.itertuples():
        w = g[g.kd.between(r.kd - 10, r.kd + 10)]
        ev = [k for t, k in zip(w.ts, w.kd) if len(rows_at.get(t, set()) - {setup})]
        par = {k % 2 for k in ev}
        if len(ev) >= 2 and len(par) == 1 and (r.kd % 2) not in par: continue
        return "unproven"
    return "throttle_likely"


# ---- classify each unmatched live trade
def cls_miss(x):
    key = (x.setup, x.date)
    out = []
    if key in pbad: out.append("a1_params")
    pp = po_by.get((x.date, int(x["min"])))
    if pp is not None and len(pp) and all((x.symbol in s) for s in pp.none_sub) and not any(pp.none_trunc & False):
        out.append("a2_no_bars")
    sk = oskip[(oskip.strategy == x.setup) & (oskip.day == x.date) & (oskip.symbol == x.symbol) & (oskip.side == x.side_i)]
    if (sk.reason == "not shortable/ETB").any(): out.append("c_etb")
    sk5 = sk[(sk["min"] - x["min"]).abs() <= 5]
    if len(sk5[sk5.reason != "not shortable/ETB"]): out.append("skip:" + str(sk5[sk5.reason != "not shortable/ETB"].reason.iloc[0])[:28])
    en = ent[(ent.strategy == x.setup) & (ent.day == x.date) & (ent.symbol == x.symbol) & (ent.side == x.side_i)]
    if len(en): out.append("d_align" if (en["min"] - x["min"]).abs().min() > TOL else "d_taken_by_other")
    ps = poll_state(x.setup, x.date, x["min"])
    out.append({"no_poll_on_bar": "b_no_poll_on_bar", "throttle_likely": "b_throttle", "unproven": "b_unproven",
                "scan_proven": "scanned_no_signal"}[ps])
    return out


WF = ["a1_params", "a2_no_bars", "c_etb", "skip", "d_align", "d_taken_by_other", "b_no_poll_on_bar", "b_throttle", "b_unproven",
      "scanned_no_signal"]
lt["matched"] = [i in mt for i in range(len(lt))]
lt["poll_state"] = [poll_state(a, b, c) for a, b, c in zip(lt.setup, lt.date, lt["min"])]
labs = {i: cls_miss(lt.loc[i]) for i in range(len(lt)) if i not in mt}
def first(ls):
    for w in WF:
        for l in ls:
            if l.split(":")[0] == w: return w
    return "unattributed"
lt["cause"] = ["matched" if i in mt else first(labs[i]) for i in range(len(lt))]
lt["labels"] = ["" if i in mt else "|".join(labs[i]) for i in range(len(lt))]
lt["skipreason"] = [next((l[5:] for l in labs.get(i, []) if l.startswith("skip:")), "") for i in range(len(lt))]

# ---- extras
L2 = L[[inpart(x) for x in L.day]]
def cls_extra(y):
    c = L2[(L2.strategy == y.strategy) & (L2.day == y.day) & (L2.symbol == y.symbol) & (L2.side == y.side)]
    c2 = c[(c["min"] - y["min"]).abs() <= TOL]
    if len(c2):
        r = str(c2.reason.iloc[0]); s = c2.status.iloc[0]
        if s in ("submitted", "dry_run"): return "e4_live_entered_other_match"
        if r.startswith("burst brake") or r.startswith("setup daily loss limit"): return "e1_burst_or_latch"
        if any(r.startswith(x) for x in RES): return "e2_resource"
        return "e3_other_live_skip:" + r[:24]
    if len(c[c.status.isin(["submitted", "dry_run"])]): return "e4_live_entered_gt_tol"
    if len(c): return "e3b_live_signal_gt_tol"
    if (y.strategy, y.day) in pbad: return "e5_params"
    return "e5_no_live_signal"
ex = ent[[j not in used for j in range(len(ent))]].copy()
ex["cause"] = [cls_extra(y) for _, y in ex.iterrows()]

# ---- summary
tst = set(json.load(open(T + "split.json"))["by_setup"]["test"])
def summ(m):
    n = len(m); c = m.cause.value_counts().to_dict()
    return dict(live_trades=n, matched=int(m.matched.sum()), match=round(m.matched.mean(), 4) if n else None,
                causes={k: [v, round(v / n, 4)] for k, v in sorted(c.items(), key=lambda z: -z[1])})
res = {"part": PART, "tol": TOL, "all": summ(lt), "bysetup_test": summ(lt[lt.setup.isin(tst)])}
res["match_by_poll_state"] = {k: [int(len(g)), int(g.matched.sum()), round(g.matched.mean(), 4)] for k, g in lt.groupby("poll_state")}
res["match_by_poll_state_test"] = {k: [int(len(g)), int(g.matched.sum()), round(g.matched.mean(), 4)] for k, g in lt[lt.setup.isin(tst)].groupby("poll_state")}
res["only_entries"] = len(ent); res["extras"] = len(ex); res["extra"] = round(len(ex) / max(len(ent), 1), 4)
res["extra_causes"] = ex.cause.str.split(":").str[0].value_counts().to_dict()
res["extra_detail"] = ex.cause.value_counts().head(15).to_dict()
res["skip_detail"] = lt[lt.cause == "skip"].skipreason.value_counts().head(15).to_dict()
res["multilabel"] = dict(collections.Counter(l.split(":")[0] for x in lt.labels for l in x.split("|") if l))
# bias on matched pairs: shadow R - live R, day-clustered
pr = pd.DataFrame([(lt.loc[i, "date"], lt.loc[i, "setup"], ent.loc[j, "r_shadow"] - lt.loc[i, "r"]) for i, j in mt.items()],
                  columns=["day", "setup", "b"]).dropna()
if len(pr):
    dm = pr.groupby("day").b.mean()
    res["bias"] = dict(pairs=len(pr), mean_trade=round(pr.b.mean(), 4), days=len(dm), day_mean=round(dm.mean(), 4),
                       day_t=round(dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm))), 2) if len(dm) > 1 else None)
    ps = pr.groupby("setup").b.agg(["mean", "size"]); ps = ps[ps["size"] >= 3]
    res["bias"]["setups_ge3"] = len(ps); res["bias"]["share_setups_optimistic"] = round((ps["mean"] > 0).mean(), 3) if len(ps) else None
lt.to_csv(F + f"miss_{PART}_t{TOL}.csv", index=False); ex.to_csv(F + f"extra_{PART}_t{TOL}.csv", index=False)
json.dump(res, open(F + f"attrib_{PART}_t{TOL}.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))

# ---- A1 repair metrics
rng = np.random.default_rng(20261222)
pv = lt[lt.poll_state == "scan_proven"]
def boot(df):
    g = {s: x.matched.to_numpy() for s, x in df.groupby("setup")}; ks = list(g)
    if not ks: return None
    v = []
    for _ in range(2000):
        pick = rng.choice(len(ks), len(ks)); a = np.concatenate([g[ks[i]] for i in pick]); v.append(a.mean())
    return [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
e = ex.cause.str.split(":").str[0]
n1, n2 = int((e == "e1_burst_or_latch").sum()), int((e == "e2_resource").sum())
rep_extra = (len(ex) - n1 - n2) / max(len(ent) - n1 - n2, 1)
rep = dict(proven_live=len(pv), proven_matched=int(pv.matched.sum()), proven_match=round(pv.matched.mean(), 4) if len(pv) else None,
           proven_match_ci=boot(pv), proven_miss_causes=pv[~pv.matched].cause.value_counts().to_dict(),
           proven_miss_skip=pv[~pv.matched].skipreason.value_counts().to_dict(),
           upper_bound_all_poll_fixes=round((lt.matched.sum() + lt.cause.str.startswith("b_").sum()) / len(lt), 4),
           repaired_extra=round(rep_extra, 4), extra_removed_e1=n1, extra_removed_e2=n2)
b = res.get("bias", {})
m = rep["proven_match"] or 0
rep["tier"] = ("calibrated 0.35" if m >= .98 and rep_extra <= .02 and abs(b.get("day_mean", 1)) <= .01 and (b.get("day_t") or 0) < 1.645
               else "partial 0.2" if m >= .95 else "below 0")
res["repair"] = rep
json.dump(res, open(F + f"attrib_{PART}_t{TOL}.json", "w"), indent=1, default=str)
print("REPAIR", json.dumps(rep, default=str))
