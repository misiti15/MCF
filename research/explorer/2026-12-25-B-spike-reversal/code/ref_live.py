"""B11 referee: separate rebuild of the Live description from journal copies. Trigger days from lib.events, R from mcf.costs.cost_r_lr8.
Run: B11_DATA=<bars> python ref_live.py <mcf checkout> <dir with journal copies>. Educational only - not financial advice."""
import sys, glob, sqlite3, numpy as np, pandas as pd
sys.path.insert(0, sys.argv[1]); from mcf.costs import cost_r_lr8; from mcf.config import load_config
from lib import bars, events, RES
T = []
for f in sorted(glob.glob(sys.argv[2] + "/*.db")):
    c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); T.append(pd.read_sql("select t.* from trades t join runs r on r.id=t.run_id where t.run_id=1 and r.kind='paper' and t.exit_time is not null", c)); c.close()
T = pd.concat(T, ignore_index=True); et = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"] = et.dt.strftime("%Y-%m-%d"); T["min"] = et.dt.hour * 60 + et.dt.minute; T = T[(T.date >= "2026-10-06") & (T.date <= "2026-12-23")].copy()
T["R"] = cost_r_lr8(T, load_config()).astype(float); T = T.dropna(subset=["R"]).drop_duplicates(["strategy", "symbol", "side", "date", "min"])
out = []
for s in ("SPY", "QQQ"):
    b = bars(s); ses = set(b.date[b.date >= "2026-10-06"]); e = events(s, 15, 3, b); e = e[e.date >= "2026-10-06"]; quiet = ses - set(e.date); gap = {}
    for rel in (1, -1):
        rows = []
        for r in e.itertuples():
            w = T[(T.side == rel * r.dir) & T["min"].between(r.close_min, r.close_min + 119)]
            x = w[w.date == r.date].R; rows.append((r.date, x.mean(), w[w.date.isin(quiet)].groupby("date").R.mean().mean(), x.sum(), len(x)))
        d = pd.DataFrame(rows, columns="day R base sum n".split()).set_index("day"); q = d.R - d.base; gap[rel] = d.R; t = lambda v: v.mean() / v.std() * len(v) ** .5
        out.append(dict(index=s, side="with" if rel > 0 else "against", days=len(d), quiet_days=len(quiet), trades=d.n.sum(), total_R=d["sum"].sum(), day_mean_R=d.R.mean(), day_t=t(d.R),
            baseline=d.base.mean(), diff=q.mean(), diff_t=t(q), day_mean_wo_best=d.R.sort_values()[:-1].mean(), best_total_day=d["sum"].idxmax(), best_day_R=d["sum"].max()))
    g = gap[1] - gap[-1]; out.append(dict(index=s, side="with minus against", days=len(g), diff=g.mean(), diff_t=t(g)))
r = pd.DataFrame(out).round(4); r.to_csv(RES + "/ref_live.csv", index=False); print(r.to_string())
