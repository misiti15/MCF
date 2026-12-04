"""Replay FIT-half losers vs winners (C3-WB rule 3: choice on the FIT sessions only). Usage (cwd wbt/root, WBT=n1204/sp):
python rfeat.py PARENT_PREFIX [spec_json]. Builds the parent (or copy spec) on the FIT sessions of the replay (first live day ..
fit_last), walks, costs + book, joins the bar features, prints per-feature loser/winner medians, effect size and tercile avg R,
plus exit kinds. Educational only."""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/n1204/wbcode")
import evalx as E
pre = sys.argv[1]; spec = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
split = json.load(open(E.SP / "split.json"))
p = [k for k in E.INV if k.startswith(pre)][0]; spec["parent"] = p
sp = split[p]
E.set_ctx950()
H = E.load_hits(); H = H[(H.setup == p) & (H.date >= sp["first"]) & (H.date <= sp["fit_last"])]
H["dow"] = pd.to_datetime(H.date).dt.dayofweek
H["spy_since950"] = H.spy_fo - H.date.map(E.SPY950); H["qqq_since950"] = H.qqq_fo - H.date.map(E.QQQ950)
T = E.build(H, spec).assign(var="X")
S = E.scored(E.walk_all(T, workers=1))
F = S[["symbol", "date", "tod", "r", "kind"]].merge(T.drop(columns=["r"], errors="ignore"), on=["symbol", "date", "tod"], how="left", suffixes=("", "_t"))
d = F.groupby("date").r.sum()
print(p, "FIT replay", sp["first"], "..", sp["fit_last"], "n", len(F), "days", len(d), "avg", round(F.r.mean(), 3), "day R", d.round(1).to_dict())
W, L = F[F.r > 0], F[F.r <= 0]
skip = {"symbol", "date", "r", "kind", "side", "entry", "stop", "tgt", "px", "xt", "risk", "trail_trig", "trail_dist", "tstop", "tstop_r", "spy_exit"}
out = []
for c in F.columns:
    if c in skip or F[c].dtype.kind not in "fiub" or F[c].notna().mean() < .8: continue
    iqr = (F[c].quantile(.75) - F[c].quantile(.25)) or 1
    q = pd.qcut(F[c].rank(method="first"), 3, labels=False)
    out.append((c, round(W[c].median(), 3), round(L[c].median(), 3), round((W[c].median() - L[c].median()) / iqr, 2),
                F.groupby(q).r.mean().round(3).tolist(), F.groupby(q)[c].max().round(3).tolist()[:2]))
out.sort(key=lambda x: -abs(x[3]))
for o in out[:14]: print(o)
print("exit kinds", F.groupby("kind").r.agg(["size", "mean"]).round(3).to_dict())
