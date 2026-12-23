import pandas as pd, numpy as np
D = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/livelost/"
po = pd.read_csv(D + "polls.csv.gz"); sg = pd.read_csv(D + "sigs.csv.gz")
po = po[po.lm.notna() & (po.lm != "")]
po["lmm"] = po.lm.str[:2].astype(int) * 60 + po.lm.str[3:5].astype(int)
ev = set(zip(po[po.stale != True].account, po[po.stale != True].day, po[po.stale != True].lmm))
evall = set(zip(po.account, po.day, po.lmm))
have = set(zip(po.account, po.day))
sg = sg[[(a, d) in have for a, d in zip(sg.account, sg.day)]]
sg = sg[(sg["min"] >= 590) & (sg["min"] <= 955)]
for name, x in [("live run1 market", sg[(sg.run_id == 1) & (sg.entry_type == "market")]),
                ("live run1 all", sg[sg.run_id == 1]), ("whatif run2", sg[sg.run_id == 2]),
                ("shadow of_live", sg[(sg.run_id == 3) & (sg["mode"] == "of_live")]),
                ("shadow only", sg[(sg.run_id == 3) & (sg["mode"] == "only")])]:
    x = x[x.status != "shadow_session"]
    k = np.array([(a, d, m) in ev for a, d, m in zip(x.account, x.day, x["min"])])
    k2 = np.array([(a, d, m) in evall for a, d, m in zip(x.account, x.day, x["min"])])
    print(f"{name}: n={len(x)} in_evaluated={k.mean():.4f} in_any_poll={k2.mean():.4f} has_bar_time={x.has_bt.mean():.3f}")
    if name == "live run1 market":
        bad = x[~k]; print(bad.groupby("status").size().to_dict()); print(bad.reason.value_counts().head(8).to_dict()); print(bad[["account","day","strategy","min","poll_et","has_bt"]].head(8).to_string())
print("stale polls share", (po.stale == True).mean())
