# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
"""BDI 1218 step 0 (copy of 1204, date only): one line per account (10, display names). Run-1 lots of 2026-12-30, R after costs (LR8 basis via
mcf.costs.with_cost_r; pnl_adj / $risk), peak vs close on a 5-min curve (open lots marked at the 1-min close, no costs while open),
best / worst setup, day-type tag (mcf.report.c3score.day_type). Usage: python acct.py <T parquet> <1-min parquet> <daily parquet>.
Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from mcf.report.c3score import day_type
TZ = "America/New_York"; D = "2026-12-31"
T = pd.read_parquet(sys.argv[1]); m = pd.read_parquet(sys.argv[2]).reset_index(); m["ts"] = pd.to_datetime(m.timestamp, utc=True).dt.tz_convert(TZ)
d = pd.read_parquet(sys.argv[3]).reset_index(); d["day"] = pd.to_datetime(d.timestamp, utc=True).dt.tz_convert(TZ).dt.date.astype(str)
spy = m[m.symbol == "SPY"].set_index("ts").between_time("09:30", "15:59")
pc = d[(d.symbol == "SPY") & (d.day < D)].sort_values("day").close.iloc[-1]
tag = day_type(spy, pc); spy_oc = (spy.close.iloc[-1] / spy.open.iloc[0] - 1) * 100
px = m.pivot_table(index="ts", columns="symbol", values="close").ffill()
grid = pd.date_range(f"{D} 09:35", f"{D} 16:00", freq="5min", tz=TZ)
NAMES = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "explore1": "Testing B", "livelab": "Testing C",
         "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F", "gen": "Gen", "graveyard": "Graveyard"}
T["rps"] = (T.entry - T.stop).abs()
out = [f"SPY day type at 09:50: {tag}; SPY open->close {spy_oc:+.2f}% (gap vs prior close {(spy.open.iloc[0] / pc - 1) * 100:+.2f}%)"]
for a, nm in NAMES.items():
    G = T[T.acct == a]; curve = []
    for t in grid:
        p = px[px.index <= t].iloc[-1]; cl = G[G.xt <= t]; op = G[(G.et <= t) & (G.xt > t)]
        curve.append(cl.R.sum() + ((op.side * (op.symbol.map(p) - op.entry) / op.rps).sum() if len(op) else 0))
    c = pd.Series(curve, index=grid.strftime("%H:%M")); pk = c.idxmax()
    s = G.groupby("strategy").R.agg(["count", "sum"]).sort_values("sum")
    b, w = s.iloc[-1], s.iloc[0]
    out.append(f"- **{nm}**: ${G.pnl_adj.sum():+.2f} after costs, {len(G)} trades, {G.R.sum():+.2f}R (avg {G.R.mean():+.3f}R); peak {c.max():+.2f}R {pk} vs close {G.R.sum():+.2f}R; "
               f"best `{s.index[-1]}` {b['sum']:+.2f}R ({int(b['count'])}), worst `{s.index[0]}` {w['sum']:+.2f}R ({int(w['count'])}); "
               f"long {G[G.side == 1].R.sum():+.2f}R / short {G[G.side == -1].R.sum():+.2f}R on a {tag} day")
X = T[T.acct != "graveyard"]
out.append(f"All 9 non-GY: {len(X)} trades {X.R.sum():+.2f}R; longs {X[X.side == 1].R.sum():+.2f}R ({(X.side == 1).sum()}), shorts {X[X.side == -1].R.sum():+.2f}R ({(X.side == -1).sum()})")
out.append("Educational only - not financial advice.")
print("\n".join(out)); (Path(__file__).resolve().parent / "acct_out.txt").write_text("\n".join(out) + "\n")
