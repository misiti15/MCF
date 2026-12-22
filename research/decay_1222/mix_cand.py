"""DECAY-1222 ADDED AFTER SCORING: day-type mix split for the rows that looked good at the cutoff (past avg > 0 and
w/o best day > 0), H = 15. Educational only - not financial advice."""
import json

import pandas as pd

R = pd.read_csv("research/decay_1222/rows.csv")
D = R[(R.H == 15) & (R.fn >= 5)].dropna(subset=["mixexp"])
out = {}
for name, G in {"candidate_like": D[(D.avg > 0) & (D.exbest > 0)], "past_top_quintile": D[D.avg >= D.avg.quantile(0.8)]}.items():
    out[name] = dict(rows=len(G), past=G.avg.mean(), mixexp=G.mixexp.mean(), future=G.fut.mean(),
                     mix_part=(G.avg - G.mixexp).mean(), within_part=(G.mixexp - G.fut).mean(),
                     share_past={b: float(G[f"pastn_{b}"].sum() / G.n.sum()) for b in ("up", "flat", "down")},
                     share_future={b: float(G[f"futn_{b}"].sum() / G.fn.sum()) for b in ("up", "flat", "down")},
                     by_type={b: dict(rows=int(len(m)), past=float(m[f"past_{b}"].mean()), future=float(m[f"fut_{b}"].mean()))
                              for b in ("up", "flat", "down")
                              for m in [G[(G[f"pastn_{b}"] >= 5) & (G[f"futn_{b}"] >= 3)]]})
res = json.load(open("research/decay_1222/results.json")); res["added_after_scoring"]["mix_candidate_like"] = out
json.dump(res, open("research/decay_1222/results.json", "w"), indent=1, default=lambda o: None if o is None else float(o))
print(json.dumps(out, indent=1))
