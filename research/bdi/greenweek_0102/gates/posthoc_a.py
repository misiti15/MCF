"""GW17 Part A POST HOC (labelled, not pre-registered): is the gate-skipped loss signal quality or cost arithmetic?
(1) pre-cost what-if R (engine costs added back) per bucket; (2) the quoted spread charged on spread / cost-filter skips
(info.spread_bps of the skip row; borrow skips have no quote). Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from mcf.analytics.robust import day_t
D, O = sys.argv[1], sys.argv[2]
w = pd.read_parquet(f"{D}/whatif.parquet"); s = pd.read_parquet(f"{D}/sig.parquet")
m = w.meta.fillna("").astype(str)
w["status"] = m.str.extract(r"status=([^;]*)")[0]; w["reason"] = m.str.extract(r"why=(.*)$")[0].fillna("")
w = w[(w.status == "skipped") & np.isfinite(w.r_multiple.astype(float))].copy(); w["date"] = w.date.astype(str).str[:10]
rr = w.reason.str.lower()
w["b"] = np.select([rr.str.contains("shortable|etb"), rr.str.startswith("spread"), rr.str.startswith("cost filter"),
                    rr.str.startswith(("lot cap", "opposite side held")), rr.str.startswith("setup daily loss limit") | (rr == "halted"),
                    rr.str.startswith("burst brake")], ["G-BORROW", "G-SPREAD", "G-COST", "CONTROL", "C-LATCH", "C-BURST"], "excluded")
risk = (w.entry - w.stop).abs()
why = w.exit_reason.astype(str).str.replace(r"^scaled\+", "", regex=True)
cost = 0.01 + w.entry * 1e-4 + np.where(why == "target", 0, 0.01 + w.exit * 1e-4) + np.where(why == "stop", 0.02, 0)
w["gross"] = w.r_multiple + cost / risk
w["cost_r"] = cost / risk
# quoted spread from the skip row
s = s[s.status == "skipped"].copy()
s["hm"] = pd.to_datetime(s.ts, utc=True, format="mixed").dt.tz_convert("America/New_York").dt.strftime("%H:%M")
s["sp"] = s["info"].fillna("{}").map(lambda x: json.loads(x).get("spread_bps") if x.startswith("{") else None)
w["hm"] = pd.to_datetime(w.signal_time, utc=True, format="mixed").dt.tz_convert("America/New_York").dt.strftime("%H:%M")
k = ["acct", "strategy", "symbol", "hm", "reason"]
s2 = s.rename(columns={"day": "d2"}).drop_duplicates(k)[k + ["sp"]]
w = w.merge(s2, on=k, how="left")
w["sp_r"] = w.sp.astype(float) / 1e4 * w.entry / risk          # full quoted spread per round trip (half in, half out)
w["r_spread"] = w.r_multiple - w.sp_r.fillna(0)
out = {}
for b, g in w.groupby("b"):
    d = g.groupby("date")
    out[b] = dict(n=len(g), net=round(g.r_multiple.mean(), 4), precost=round(g.gross.mean(), 4), precost_day_t=round(day_t(d.gross.mean().tolist()), 2),
                  engine_cost_r=round(g.cost_r.mean(), 4), median_stop_bps=round(float((risk / g.entry * 1e4).loc[g.index].median()), 1),
                  spread_known=int(g.sp.notna().sum()), spread_r_mean=round(g.sp_r.mean(), 4) if g.sp.notna().any() else None,
                  net_after_quoted_spread=round(g.loc[g.sp.notna(), "r_spread"].mean(), 4) if g.sp.notna().any() else None)
json.dump(out, open(f"{O}/posthoc_a.json", "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
