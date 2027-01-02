"""GW4 POST HOC P1 display: total friction (estimated spread crossing + LR8) vs mid gross by the PREREG bucket edges
(stop width, price, spread), ARENA and PRE windows. Usage: python posthoc3.py ARENA.parquet PRE.parquet OUTCSV. Live only."""
import sys
import pandas as pd
rows = []
for lab, p in (("ARENA", sys.argv[1]), ("PRE", sys.argv[2])):
    t = pd.read_parquet(p); t = t[t.account != "gen"].copy()
    t["risk_ps"] = (t.entry - t.stop).abs(); t["stopbps"] = t.risk_ps / t.entry * 1e4
    t["xspread"] = t.spread_bps / 2e4 * t.entry / t.risk_ps * (1 + (t.exit_reason != "target"))
    t["lr8"] = t.gross - t.net; t["fric"] = t.xspread + t.lr8; t["midg"] = t.gross + t.xspread
    rows.append(dict(window=lab, dim="ALL", bucket="all", lots=len(t), midg=t.midg.mean(), spread=t.xspread.mean(), lr8=t.lr8.mean(),
                     net=t.net.mean(), pct_fric_gt10=(t.fric > 0.10).mean(), pct_lr8_gt10=(t.lr8 > 0.10).mean()))
    for dim, col, e in (("stop_bps", "stopbps", [0, 50, 100, 200, 1e9]), ("price", "entry", [0, 10, 20, 50, 100, 1e9]),
                        ("spread_bps", "spread_bps", [0, 5, 10, 20, 1e9])):
        for b, y in t.groupby(pd.cut(t[col], e, right=False), observed=True):
            rows.append(dict(window=lab, dim=dim, bucket=str(b), lots=len(y), midg=y.midg.mean(), spread=y.xspread.mean(), lr8=y.lr8.mean(),
                             net=y.net.mean(), pct_fric_gt10=(y.fric > 0.10).mean(), pct_lr8_gt10=(y.lr8 > 0.10).mean()))
R = pd.DataFrame(rows).round(3); R.to_csv(sys.argv[3], index=False); print(R.to_string(index=False))
