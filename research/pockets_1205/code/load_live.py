"""Load live paper trades from 10 journals, LR8 + LIVE-L costs. Educational only - not financial advice."""
import sqlite3, sys, json, glob, os
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
import yaml
from mcf.costs import with_cost_r
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/pk_wt/research/pyramid_1124/round4_1204")
J = "/tmp/claude-0/s/804116598332/scratchpad/pk/j"
cfg = yaml.safe_load(open("/home/user/MCF/config/default.yaml"))
fr = []
for p in sorted(glob.glob(J + "/*.db")):
    c = sqlite3.connect(p)
    t = pd.read_sql("select t.* from trades t join runs r on t.run_id=r.id where r.kind='paper'", c)
    t["acct"] = os.path.basename(p)[:-3].replace("mcf-data-", "").replace("mcf-data", "primary")
    fr.append(t)
T = pd.concat(fr, ignore_index=True)
print("raw", len(T), T.meta.str.contains("status=skipped").sum())
T = T[~T.meta.fillna("").str.contains("status=skipped")]
T = T[(T.date >= "2026-10-06") & (T.date <= "2026-12-04")]
T = T[T.exit.notna() & T.r_multiple.notna()]
T = with_cost_r(T, cfg)
T["r8"] = T.r_multiple
import r4lib as L4
risk = (T.entry - T.stop).abs()
T = T[risk > 0].copy(); risk = (T.entry - T.stop).abs()
er = T.exit_reason.fillna("").str
kind = np.where(er.contains("target"), "target", np.where(er.contains("stop") & ~er.contains("timestop"), "stop", "market"))
wbps = risk / T.entry * 1e4
bor = np.where(T.side < 0, 1.2e-4 * T.entry / risk, 0.0)
T["kname"] = kind
T["rl"] = T.r_raw - L4.livel_cost(T.entry.to_numpy(float), wbps.to_numpy(float), kind) - bor
T["wbps"] = wbps
def mj(s):
    try: return json.loads(s.split(";")[0])
    except Exception: return {}
m = T.meta.fillna("").map(mj)
T["spread_bps"] = m.map(lambda d: d.get("spread_bps"))
print(len(T), T.strategy.nunique(), T.acct.value_counts().to_dict())
print("mean r_raw %.4f r8 %.4f rl %.4f" % (T.r_raw.mean(), T.r8.mean(), T.rl.mean()))
T.drop(columns=["meta"]).to_parquet("/tmp/claude-0/s/804116598332/scratchpad/pk/out/live_trades.parquet")
