"""T3 step 0: quoted decision rows (non-Graveyard) + as-traded processing order. Prints CAL facts only; TEST rows are stored, not summarised.
Educational only - not financial advice."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); from ka_root import root
S = Path(sys.argv[1]); O = Path(__file__).parent
TEST = ["2026-12-02", "2026-12-15", "2026-12-21", "2026-12-22", "2026-12-23"]
BR = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "gen": "mcf-data-gen", "livelab": "mcf-data-livelab",
      "explore1": "mcf-data-explore1", "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf"}
q = pd.read_parquet(S / "tables/quotes.parquet"); q["day"] = q.file.str.split("/").str[1]
q = q[q.account.isin(BR)].reset_index(drop=True); q["row"] = np.arange(len(q))
order = {}; live = {}
for a, b in BR.items():
    for d in sorted(q.day.unique()):
        r = subprocess.run(["git", "-C", "/home/user/MCF", "show", f"origin/{b}:setups/{d}.json"], capture_output=True)
        if r.returncode: print("NO SNAPSHOT", a, d); continue
        j = json.loads(r.stdout); L = j.get("live") or {}
        so = {n: i for i, n in enumerate(L.get("setup_order") or [])}
        names = [k for k, v in j["strategies"].items() if isinstance(v, dict) and v.get("enabled")]
        names.sort(key=lambda n: so.get(n, len(so)))       # stable = build_strategies
        order[f"{a}|{d}"] = names
        live[f"{a}|{d}"] = {k: L.get(k) for k in ("longs_first_on_ties", "max_spread_bps", "max_spread_risk_frac")}
json.dump({"order": order, "live": live}, open(O / "order.json", "w"), separators=(",", ":"))
print("live variants", pd.Series([json.dumps(v) for v in live.values()]).value_counts().to_dict())
z = q[(q.bid > 0) & (q.ask >= q.bid) & q.stop.notna() & q.ref.notna() & q.qts.notna()].copy()
print("rows", len(q), "bid not null", int(q.bid.notna().sum()), "usable quoted", len(z))
z["fam"] = z.strat.map(root); z["t"] = pd.to_datetime(z.t, utc=True, format="ISO8601"); z["qts"] = pd.to_datetime(z.qts, utc=True, format="ISO8601")
z["fetch"] = z.qts + pd.to_timedelta(z.age_s.fillna(0), unit="s"); z["lag"] = (z.fetch - z.t).dt.total_seconds()
pos = {k: {n: i for i, n in enumerate(v)} for k, v in order.items()}
z["oi"] = [pos.get(f"{a}|{d}", {}).get(s, -1) for a, d, s in zip(z.account, z.day, z.strat)]
z["lf"] = [bool(live.get(f"{a}|{d}", {}).get("longs_first_on_ties")) for a, d in zip(z.account, z.day)]
z["srank"] = np.where(z.lf & (z.side != 1), 1, 0)
z["split"] = np.where(z.day.isin(TEST), "TEST", "CAL")
z = z[["row", "account", "day", "t", "sym", "strat", "fam", "side", "srank", "oi", "status", "why", "ref", "stop", "bid", "ask", "bps", "qts", "age_s", "fetch", "lag", "split"]]
z.to_parquet(S / "t3_clock/rows.parquet")
z[["account", "day", "t", "sym", "strat", "fam", "side", "srank", "oi", "status", "fetch"]].to_parquet(O / "anchors.parquet", compression="zstd")
c = z[z.split == "CAL"]
print("CAL rows", len(c), "setup not in snapshot", int((c.oi < 0).sum()), "lag q", c.lag.quantile([0, .05, .25, .5, .75, .95, 1]).round(1).to_dict(), "age0", round((c.age_s == 0).mean(), 4))
