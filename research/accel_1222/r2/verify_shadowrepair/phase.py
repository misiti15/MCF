# Phase-lock check: with the every-other-poll throttle, do the 5-minute decision polls land on one parity all day?
import pickle, pandas as pd, numpy as np, json
F = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r2/verify_shadowrepair/"
d = pickle.load(open(F + "inputs.pkl", "rb")); po = d["polls"].copy(); t2 = d["t2all"]
po["ts"] = pd.to_datetime(po.day + " " + po.t); po = po.sort_values("ts").drop_duplicates("ts").reset_index(drop=True)
po["kd"] = po.groupby("day").cumcount()
po["dec"] = po.lm.astype(str).str[-1].isin(["4", "9"]) & (po.t >= "09:50") & (po.t <= "15:40")
o = t2[(t2["mode"] == "only") & (t2.status != "shadow_session")]; sc = set(o.poll.dt.floor("s")); po["sc"] = po.ts.isin(sc)
rows = []
for day, g in po.groupby("day"):
    dd = g[g.dec]
    k = dd.kd.to_numpy(); between = np.diff(k)
    # longest run of decision polls with the same parity
    par = k % 2; runs = []; c = 1
    for i in range(1, len(par)):
        c = c + 1 if par[i] == par[i - 1] else 1; runs.append(c)
    scp = g[g.sc].kd % 2
    rows.append(dict(day=day, dec_polls=len(dd), polls_per_cycle_med=float(np.median(between)) if len(between) else None,
                     share_even_cycle=round(float((between % 2 == 0).mean()), 3) if len(between) else None,
                     dec_parity1=round(float(par.mean()), 3), longest_same_parity_run=max(runs) if runs else None,
                     scan_parity1=round(float(scp.mean()), 3) if len(scp) else None, dec_scanned=int(dd.sc.sum())))
r = pd.DataFrame(rows); print(r.to_string()); r.to_csv(F + "phase_days.csv", index=False)
