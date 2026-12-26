"""B13 gate: pub basis on all names, all dates to 2026-12-21, against pool.csv; borrow-list stability. No new-basis score is printed. Educational only - not financial advice."""
import json, numpy as np, pandas as pd, lib
d = lib.load("new"); p = pd.read_csv(lib.ROOT / "research/gen_pool_1222/pool.csv").set_index("pool_id"); x = d[(d.date <= "2026-12-21") & d["pub"].notna()]; g = x.groupby("id")["pub"].agg(["size", "mean"])
g["pool_n"], g["pool_avg"] = p.all_n, p.all_exp_r; g["dn"] = g["size"] / g.pool_n - 1; g["d"] = g["mean"] - g.pool_avg; ok = (g.dn.abs() <= .02) & (g.d.abs() <= .01); g["ok"] = ok; g.round(4).to_csv(lib.RES / "gate.csv")
r = dict(rules=len(g), ok=int(ok.sum()), n_ok=int((g.dn.abs() <= .02).sum()), avg_ok=int((g.d.abs() <= .01).sum()), max_dn=float(g.dn.abs().max()), max_d=float(g.d.abs().max()), nx_missing=d[d["pub"].notna() & d.nx.isna()].groupby("kind").size().to_dict())
print(json.dumps(r, indent=1)); print(g[~ok].round(3).to_string()); (lib.RES / "gate.json").write_text(json.dumps(r, indent=1))
