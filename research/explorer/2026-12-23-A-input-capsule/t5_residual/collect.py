"""T5: root-cause table and results.json from lots_by_cause.csv, stop_estimate_*.json, daily_stop_*.csv and T3's test_rows.csv. usage: collect.py <scratch>"""
import json, sys
from pathlib import Path
import pandas as pd
S = Path(sys.argv[1]); H = Path(__file__).resolve().parent; T = pd.read_csv(H / "lots_by_cause.csv"); T["t"] = pd.to_datetime(T.poll_utc, utc=True, format="ISO8601").dt.floor("s")
BR = {("GEN-261125-03", "2026-12-02"), ("GEN-261026-07", "2026-12-15"), ("GEN-261204-02", "2026-12-23")}
def rc(x):
    if (x.setup[:13], x.date) in BR and x.cause in ("no signal", "timing (other poll)"): return "breadth value within 0.003 of the rule's cut-off"
    if x.setup.startswith("ULT-09") and x.cause == "no signal": return "engine prefilter bug (row-wise verdict)"
    if x.symbol in ("RRC", "DRAM") and x.cause in ("no signal", "timing (other poll)"): return "bar feature on the rule's cut-off"
    if x.cause == "book: burst brake" and x.setup.startswith("GEN-261020-10"): return "burst brake: poll time cut to whole seconds"
    return x.cause
T["root"] = [rc(x) for x in T.itertuples()]
Q = pd.read_csv(H.parent / "t3_clock/test_rows.csv"); Q["t"] = pd.to_datetime(Q.t, utc=True, format="ISO8601").dt.floor("s"); Q = Q.drop_duplicates(["account", "t", "sym", "strat"])
k = T[(T.arm == "K2") & (T.cause == "spread gate")].merge(Q, left_on=["account", "t", "symbol", "setup"], right_on=["account", "t", "sym", "strat"], how="left")
m = k[k.Kstar_ok.notna()]; sp = {"lots": len(k), "joined_to_T3_rows": len(m), "right_gate_with_SIP_at_live's_own_second": int((m.Kstar_ok.astype(bool)).sum()), "abs_lag_error_s_median": float((m.lag - m.K2_lag).abs().median()), "abs_lag_error_share_over_10s": float(((m.lag - m.K2_lag).abs() > 10).mean()), "fallback_share": float((m.how == "fallback").mean())}
o = {"note": "Educational only - not financial advice. FASTSIG-KA (K2) / FASTSIG-LEAK (LEAK, LEAKSIP) vs Live run 1, TEST, 1,619 live lots. Descriptive; nothing re-tuned.", "configs_scored": 0, "estimates_added": 6, "estimates_note": "[added] 3 variants x 2 arms of stop_estimate.py (offline, not engine runs)", "sample15": "seed 20261224, 9 spread gate + 6 daily stop: 15 of 15 agree with the assigned cause (sample15.txt)", "caveat_12_02": "LATCH-OPEN was off outside primary on 12-02, so the closed+open columns of daily_stop_*.csv and stop_gap.csv do not apply to the non-primary 12-02 rows; stop_estimate.py uses each day config", "live_lots": 1619, "spread_gate_K2": sp, "root": {}}
for w, q in (("TEST", T), ("TEST-FRESH", T[T.date >= "2026-12-21"])):
    o["root"][w] = {a: {s: g.root.value_counts().to_dict() for s, g in x.groupby("status")} for a, x in q.groupby("arm")}
o["by_day"] = {a: x.groupby(["date", "status", "group"]).size().rename("n").reset_index().to_dict("records") for a, x in T.groupby("arm")}
a = T[T.arm == "K2"]; b = T[T.arm == "LEAKSIP"]; o["archive_ceiling"] = {"K2_mismatched": len(a), "LEAKSIP_mismatched": len(b), "closed": len(a) - len(b), "share": (len(a) - len(b)) / len(a)}
o["stop_estimate"] = {x: json.loads((H / f"stop_estimate_{x}.json").read_text()) for x in ("K2", "LEAKSIP")}; o["split"] = json.loads((H / "results_split.json").read_text())
E = pd.read_csv(H / "stop_estimate_LEAKSIP.csv"); st = b[(b.cause == "book: setup daily stop") & (b.status == "extra")]; o["LEAKSIP_stop_extras_removed_by_estimate"] = {}
for v, g in E.groupby("variant"):
    z = {(r.setup, r.date): r.trip for r in g.itertuples()}; o["LEAKSIP_stop_extras_removed_by_estimate"][v] = [int(sum((r.setup, r.date) in z and pd.Timestamp(r.t).tz_convert("America/New_York").strftime("%H:%M:%S") >= z[r.setup, r.date] for r in st.itertuples())), len(st)]
T.drop(columns=["t", "group"]).to_csv(H / "lots_by_cause.csv.tmp", index=False); (H / "lots_by_cause.csv.tmp").replace(H / "lots_with_root.csv"); (H / "results.json").write_text(json.dumps(o, indent=1))
print(json.dumps({k: o[k] for k in ("spread_gate_K2", "root", "archive_ceiling", "LEAKSIP_stop_extras_removed_by_estimate")}, indent=1)); print(pd.crosstab([T.arm, T.status, T.root], T.date).to_string())
