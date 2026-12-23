# Per-setup cost of a scanned `only` poll in Testing A (testing2), from recorded poll-start gaps (GitHub runner).
# gap after a poll = that poll's duration when the loop overran its 60 s cadence. Educational only - not financial advice.
import pickle, json, sys, pandas as pd, numpy as np
DEC = sys.argv[1] == "dec"
F = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r2/verify_shadowrepair/"
d = pickle.load(open(F + "inputs.pkl", "rb")); po = d["polls"].copy(); t2 = d["t2all"]
po["ts"] = pd.to_datetime(po.day + " " + po.t); po = po.sort_values("ts").drop_duplicates("ts").reset_index(drop=True)
po["nxt"] = po.groupby("day").ts.shift(-1); po["dur"] = (po.nxt - po.ts).dt.total_seconds()
po["kd"] = po.groupby("day").cumcount()
o = t2[(t2["mode"] == "only") & (t2.status != "shadow_session")]
scan = set(o.poll.dt.floor("s"))
po["sc"] = po.ts.isin(scan)
nonly = t2[(t2.status == "shadow_session") & (t2["mode"] == "only")].groupby("day").strategy.nunique()
rows = []
for day, g in po.groupby("day"):
    g = g[(g.t >= "10:00:00") & (g.t <= "15:40:00")]
    g = g[g.lm.astype(str).str[-1].isin(["4", "9"])] if DEC else g[~g.lm.astype(str).str[-1].isin(["4", "9"])]
    ev = g[g.sc]
    # unscanned = opposite parity of >=2 scanned polls within +-10 (same rule as attrib A1), no own scan rows
    uns = []
    for r in g[~g.sc].itertuples():
        w = ev[ev.kd.between(r.kd - 10, r.kd + 10)]
        if len(w) >= 2 and len(set(w.kd % 2)) == 1 and (r.kd % 2) not in set(w.kd % 2): uns.append(r.Index)
    u = g.loc[uns]
    a, b = ev[ev.dur > 62].dur, u[u.dur > 62].dur
    rows.append(dict(day=day, only_setups=int(nonly.get(day, 0)), polls=len(g), scanned_cert=len(ev), unscanned_likely=len(u),
                     scan_over=len(a), unscan_over=len(b), med_scan=a.median() if len(a) else None, med_unscan=b.median() if len(b) else None,
                     share_over_scan=round((ev.dur > 62).mean(), 3) if len(ev) else None,
                     share_over_unscan=round((u.dur > 62).mean(), 3) if len(u) else None))
r = pd.DataFrame(rows)
r["diff_s"] = r.med_scan - r.med_unscan
r["s_per_setup"] = r.diff_s / r.only_setups
print(r.to_string())
ok = r[(r.scan_over >= 3) & (r.unscan_over >= 3)]
print("days usable", len(ok), "median s/setup", ok.s_per_setup.median(), "IQR", ok.s_per_setup.quantile([.25, .75]).tolist(),
      "median diff s", ok.diff_s.median())
r.to_csv(F + f"scancost_days_{sys.argv[1]}.csv", index=False)
json.dump(dict(days_usable=len(ok), median_s_per_setup=ok.s_per_setup.median(), q25=ok.s_per_setup.quantile(.25), q75=ok.s_per_setup.quantile(.75),
               median_diff_s=ok.diff_s.median(), median_only_setups=ok.only_setups.median()), open(F + f"scancost_{sys.argv[1]}.json", "w"), indent=1, default=float)
