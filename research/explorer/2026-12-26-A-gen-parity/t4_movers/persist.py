"""A13 T4 [added, post hoc]: who is still in gen of the 23 setups that stayed on 11-16, and does the 11-02..11-13 rate carry over to 12-02..12-22? Live. Educational only — not financial advice."""
import json; from pathlib import Path; import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; p = pd.read_csv(H / "s2_wave1116.csv", comment="#").set_index("setup"); r = np.random.default_rng(13); out = {"note": "Educational only — not financial advice"}
A = pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/setup_sessions.csv.gz"); A = A[(A.seated == 1) & (A.seat_inferred == 0) & A.setup.str.startswith("GEN-")]; A["sd"] = (A.signals > 0) | (A.trades > 0)
s = p[~p.left]; x = s.sd.to_numpy(); m = s.in_gen_1202.to_numpy(bool); ob = x[m].mean() - x[~m].mean(); z = np.array([(lambda q: x[q].mean() - x[~q].mean())(r.permutation(m)) for _ in range(10000)])
out["stayers_still_vs_gone"] = dict(n=[int(m.sum()), int((~m).sum())], still=round(100 * x[m].mean(), 1), gone=round(100 * x[~m].mean(), 1), diff=round(100 * ob, 1), p=round((1 + (abs(z) >= abs(ob) - 1e-12).sum()) / 10001, 4))
W = A[(A.date >= "2026-12-02") & (A.date <= "2026-12-22") & (A.account != "graveyard")]; w = W.groupby("setup").sd.agg(["mean", "size"]); j = p.join(w[w["size"] >= 5], how="inner"); G = {s for s in W[W.account == "gen"].setup}
out["carry_over"] = {k: dict(n=len(q), before=round(100 * q.sd.mean(), 1), window=round(100 * q["mean"].mean(), 1), spearman=round(q.sd.corr(q["mean"], method="spearman"), 2)) for k, q in (("all", j), ("gen", j[j.index.isin(G)]), ("A-H", j[~j.index.isin(G)]))}
g = W[W.account == "gen"]; o = W[W.account != "gen"]; old = g.setup.isin(p.index); f = lambda q: [int(q.sd.sum()), len(q), round(100 * q.sd.mean(), 2), q.setup.nunique()]; out["gen_window"] = dict(oct=f(g[old]), later=f(g[~old]), A_H=f(o), gap_without_oct=round(100 * (g[~old].sd.mean() - o.sd.mean()), 2))
a = o.groupby("setup").sd.agg(["sum", "size"]).to_numpy(float); b = g[~old].groupby("setup").sd.agg(["sum", "size"]).to_numpy(float); bs = lambda c: (lambda y: y[:, 0] / y[:, 1])(c[r.integers(0, len(c), (5000, len(c)))].sum(1)); out["gen_window"]["ci_setup"] = np.percentile(100 * (bs(b) - bs(a)), [2.5, 97.5]).round(1).tolist()
q = s[["sd", "act", "sig", "in_gen_1202"]].copy(); q.index = q.index.str[:14]; print(q.round(2).sort_values("sd").to_string())
v = A[A.date.between("2026-11-02", "2026-11-13") & (A.account == "gen")]; out["gen_before_halted"] = dict(rows=int(v.sig_halted.sum()), seat_days_with=int((v.sig_halted > 0).sum()), only_halted_no_trade=int(((v.sig_halted == v.signals) & (v.signals > 0) & (v.trades == 0)).sum()), seat_days=len(v), sd=int(v.sd.sum()))
json.dump(out, open(H / "persist.json", "w"), indent=1); print(json.dumps(out))
R = json.load(open(H / "results.json")); print(json.dumps(R["S5"]["gen_halt"][-1]), R["S5"]["gen_halt_total"])
for k in R["S3"]["other_movers"]: print(json.dumps(k))
print(R["S3"]["constant_gen_set"])
for k in R["S2"]["other_departures"]: print(k)
