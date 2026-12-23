import sys, time, json
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fastval/r4/mechplateau")
import nb_lib as N, pandas as pd
P = pd.read_json(N.HERE/"popP.json")
r = P[P.setup.str.startswith("GEN-261125-09")].iloc[0]
cfg = N.F.lone_cfg(r.account, pd.Timestamp(r.cfg_day).date(), r.setup)
g, info = N.build_grid(r.setup, r.module, cfg["strategies"][r.setup], ["2026-11-19"])
g = [x for x in g if x["id"] in ("C", "T1-0.050", "Wlo+", "A-1", "X+1")][:4]
rels = {nb["id"]: N.write_module(r.setup+"TEST", r.module, nb) for nb in g}
t=time.time(); ks = N.keepsets(r.setup, r.account, "2026-11-19", r.cfg_day, g, rels["C"]); print("keepsets", round(time.time()-t,1), {k: len(v) for k,v in ks.items()})
for nb in g:
    t=time.time(); a = N.run_nb(r.setup, r.account, "2026-11-19", r.cfg_day, nb, rels[nb["id"]], N.HERE/"runs_test_slow"); ts=time.time()-t
    t=time.time(); b = N.run_nb_fast(r.setup, r.account, "2026-11-19", r.cfg_day, nb, rels[nb["id"]], N.HERE/"runs_test_fast", ks[nb["id"]]); tf=time.time()-t
    A = pd.read_csv(N.HERE/"runs_test_slow"/r.setup[:90]/"2026-11-19"/f"{nb['id']}.trades.csv.gz")
    try: B = pd.read_csv(N.HERE/"runs_test_fast"/r.setup[:90]/"2026-11-19"/f"{nb['id']}.trades.csv.gz")
    except Exception: B = pd.DataFrame()
    cols=["symbol","entry_time","entry","exit","pnl"]
    same = (len(A)==len(B)) and (len(A)==0 or A[cols].reset_index(drop=True).equals(B[cols].reset_index(drop=True)))
    print(nb["id"], "slow kept", a["prefilter"]["kept"], "fast kept", len(ks[nb["id"]]), "trades", len(A), len(B), "identical", same, "t", round(ts,1), round(tf,1))
