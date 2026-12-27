"""Tracer rebuild against A11's published never-evaluated table (per account, no group split). Offline recompute on Live poll logs. Educational only — not financial advice."""
import os, sys, json; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H / "t2_trace")); from tracer import *
X = pd.concat([pd.read_parquet(f) for f in sorted(T.glob("traced_*.parquet"))], ignore_index=True); E = X[X.emit]; g = E.assign(no=~E.ok.astype(bool)).groupby("account").no.agg(["sum", "size"]); g.loc["ALL"] = g.sum()
O = pd.read_csv(H.parent.parent / "2026-12-26-A-no-signal-day/t2_trace/never_evaluated_by_account.csv", index_col=0); print(g); print(O)
j = json.load(open(H / "results.json")); j["trace_rebuild"] = {"unevaluated_of_emitted": {k: [int(a), int(b)] for k, (a, b) in g.iterrows()}, "a11_table": json.loads(O.to_json(orient="index"))}; json.dump(j, open(H / "results.json", "w"), indent=1)
