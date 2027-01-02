"""GW10 step 4: per-week decomposition table (PREREG item 1). python -I <this> <workdir> <outdir>."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
W, O = Path(sys.argv[1]), Path(sys.argv[2])
T = pd.read_parquet(W / "lots_x.parquet")
wk = lambda d: "W1" if d <= "2026-12-04" else "W2" if d <= "2026-12-11" else "W3" if d <= "2026-12-18" else "W4" if d <= "2026-12-24" else "W5"
T["wk"] = T.date.map(wk)
h = T.et.dt.hour + T.et.dt.minute / 60
T["win"] = pd.cut(h, [0, 11, 13, 15, 24], labels=["0950-11", "11-13", "13-15", "15+"], right=False)
T["has_tgt"] = T.target.notna()
T["book"] = np.where(T.acct == "gen", "Gen", "AH")
T.to_parquet(W / "lots_w.parquet")
def tab(x):
    t = x[x.has_tgt]
    q = lambda s, p: s.quantile(p)
    return pd.Series({
        "lots": len(x), "R": x.r.sum(), "avgR": x.r.mean(), "win%": (x.r > 0).mean() * 100,
        "tgt% all": (x.exit_reason == "target").mean() * 100, "has_tgt%": x.has_tgt.mean() * 100,
        "tgt% of tgt-lots": (t.exit_reason == "target").mean() * 100,
        "stop%": (x.exit_reason == "stop").mean() * 100, "flat%": (x.exit_reason == "flatten").mean() * 100,
        "R tgt": x[x.exit_reason == "target"].r.sum(), "R stop": x[x.exit_reason == "stop"].r.sum(),
        "R flat": x[x.exit_reason == "flatten"].r.sum(),
        "MFEh<0.25 %": (x.mfe_h < 0.25).mean() * 100, "jMFE<0.25 %": (x.mfe_r.fillna(0) < 0.25).mean() * 100,
        "MFEh p25": q(x.mfe_h, .25), "MFEh p50": q(x.mfe_h, .5), "MFEh p75": q(x.mfe_h, .75),
        "MAEh p50": q(x.mae_h, .5), "MFEday p50": q(x.mfe_day, .5), "MFEday_atr p50": q(x.mfe_day_atr, .5),
        "MFEday>=1R %": (x.mfe_day >= 1).mean() * 100,
        "t_MFE p50": q(x.t_mfe, .5), "hold p50": q(x.hold_min, .5),
        "tgtR p50": q(t.tgt_r, .5), "tgtATR p50": q(t.tgt_atr, .5), "stopATR p50": q(x.stop_atr, .5),
        "reach_tgt_day %": t.reach_tgt_day.astype(float).mean() * 100,
        "tgt_before_stop %": t.tgt_before_stop.astype(float).mean() * 100,
        "missed_tgt %": t.missed_tgt.astype(float).mean() * 100,
        "stop gross p50": q(x[x.exit_reason == "stop"].r_multiple, .5), "stop gross mean": x[x.exit_reason == "stop"].r_multiple.mean(),
        "eslip_r p50": q(x.eslip_r, .5), "eslip_r mean": x.eslip_r.mean(), "eslip_bps p50": q(x.eslip_bps, .5),
        "cost/lot": (x.r_multiple - x.r).mean(), "short%": (x.side == -1).mean() * 100,
    })
out = []
for b in ["AH", "Gen"]:
    x = T[T.book == b]
    g = x.groupby("wk").apply(tab).T
    g["prior W3+W4"] = tab(x[x.wk.isin(["W3", "W4"])]); g["W1-W4"] = tab(x[x.wk != "W5"])
    g.to_csv(O / f"weekly_{b}.csv"); out.append(f"## {b}\n\n" + g.round(3).to_markdown())
for col in ["win", "side", "acct"]:
    x = T[T.book == "AH"]
    c = x.groupby([col, "wk"]).apply(lambda y: pd.Series({"lots": len(y), "R": y.r.sum(), "tgt%": (y.exit_reason == "target").mean() * 100,
        "tgt% tgt-lots": (y[y.has_tgt].exit_reason == "target").mean() * 100, "win%": (y.r > 0).mean() * 100,
        "MFEh<0.25%": (y.mfe_h < 0.25).mean() * 100})).round(2).unstack("wk")
    out.append(f"## AH by {col}\n\n" + c.to_markdown())
(O / "weekly.md").write_text("Educational only — not financial advice\n\nSource: Live, LR8 R after costs; excursions rebuilt from stored 1-min bars.\n\n" + "\n\n".join(out))
print("\n\n".join(out))
