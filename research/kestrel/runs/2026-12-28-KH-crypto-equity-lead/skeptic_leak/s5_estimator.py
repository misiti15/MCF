"""KH-03 skeptic (LEAK) step 5: does the registered statistic (t of per-session means) hide or flatter anything?
Per-event mean with a session-clustered standard error, for the three frozen cells (ROBUSTNESS, 3 configurations;
the registered statistic stays the day-clustered t). Educational only - not financial advice. Bar study, bp before costs.
"""
import json, os
import numpy as np, pandas as pd
from sk_lib import S, day_stats
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}
for key in ("P0_cell2", "F2_cell7", "F1_cell22"):
    e = pd.read_parquet(f"{S}/skeptic_leak_{key}.parquet")
    for sp in ("dev", "holdout"):
        x = e[e.split == sp]; m = x.H.mean(); n = len(x)
        g = (x.H - m).groupby(x.session).sum()
        se = np.sqrt((g ** 2).sum()) / n * np.sqrt(len(g) / (len(g) - 1))
        ds = day_stats(x, "H")
        ev = x.groupby("session").size()
        OUT[f"{key}|{sp}"] = {"n": n, "sessions": int(len(g)), "per_event_mean": float(m), "cluster_t": float(m / se),
                              "day_mean": ds["avg_day"], "day_t": ds["day_t"], "median_event": float(x.H.median()),
                              "share_events_positive": float((x.H > 0).mean()), "max_events_in_a_session": int(ev.max()),
                              "sessions_with_one_event": int((ev == 1).sum())}
        o = OUT[f"{key}|{sp}"]
        print(f"{key:10s} {sp:8s} n {n} / {o['sessions']} | per event {m:+.2f} bp, session-clustered t {o['cluster_t']:+.2f} | registered: day mean {o['day_mean']:+.2f}, day t {o['day_t']:+.2f}"
              f" | median event {o['median_event']:+.2f} | events > 0: {100*o['share_events_positive']:.0f}%")
j = json.load(open(f"{HERE}/s3_robust.json"))
print("\nplacebo LEVEL (mean hedged drift at the placebo minutes themselves, signed by the fund's small move), registered reading")
for k, v in j["placebo"].items():
    if "|registered|" in k:
        p = v["placebo_level"]; print(f"  {k:34s} avg(day means) {p['avg_day']:+.2f} | per event {p['avg_event']:+.2f} | day t {p['day_t']:+.2f} | n {p['n']} / {p['sessions']}")
        OUT[f"placebo_level|{k}"] = p
json.dump(OUT, open(f"{HERE}/s5_estimator.json", "w"), indent=1)
