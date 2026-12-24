"""B3 task 2d (descriptive): the 200 GEN-POOL-1222 picks against F1-F6 on FIT, with a parity check on the pool's own numbers.
t2_pool.py <pool.csv> <results dir>.  2-year screen.  Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd
from common import *
P = Panel(); pool = pd.read_csv(sys.argv[1]); OUT = Path(sys.argv[2]); ND = P.n_days; tr = P.days <= "2025-12-31"; NN, SS, chk = [], [], []
for q in pool.itertuples():
    j = json.loads(q.spec_json); s = Spec(j["side"], j["window"], j["geom"], j["min_adv"], [tuple(c) for c in j["conds"]]); assert s.key() == q.spec_key
    ix = SC.first_rows(P.sd, SC.spec_mask_idx(P, s)); d = P.day[ix]; r0 = P.r(s.side, s.geom, ix, lr8=False); ok = np.isfinite(r0); ix, d, r0 = ix[ok], d[ok], r0[ok]
    a = tr[d]; chk.append((a.sum(), r0[a].mean())); r = P.r(s.side, s.geom, ix).astype(float); NN.append(np.bincount(d, minlength=ND)); SS.append(np.bincount(d, r, minlength=ND))
o = np.argsort(P.days); o = o[P.fit[o]]; N, S = np.array(NN)[:, o], np.array(SS)[:, o]; f = day_stats(N, S); nf = len(o)
f["el"] = (f.n >= 60) & (f.days >= 20) & f.n.div(nf).between(1, 40); f["pos"] = f.avg > 0
f["F1"], f["F2"], f["F3"], f["F4"], f["F5"] = f.share < .5, f.share < .2, f.wo2 > 0, f["eq"] > 0, f.eff >= 60; f["F6"] = f.F2 & f.F4 & f.F5; f["T15"] = f.t >= 1.5
f["best_day"] = P.days[o][np.where(N > 0, S, -np.inf).argmax(1)]; c = np.array(chk); f.insert(0, "pool_id", pool.pool_id); f["side"], f["geom"] = pool.side, pool.geom
f["train_n_pool"], f["train_n_here"], f["train_avg_pool"], f["train_avg_here"] = pool.train_n, c[:, 0], pool.train_exp_r, c[:, 1]
f.round(4).to_csv(OUT / "t2_pool.csv", index=False); b = f.el & f.pos; F = ["F1", "F2", "F3", "F4", "F5", "F6", "T15"]
J = {"parity": {"n_equal": int((c[:, 0] == pool.train_n).sum()), "n_max_rel_diff": float(np.abs(c[:, 0] / pool.train_n - 1).max()), "avg_max_diff": float(np.abs(c[:, 1] - pool.train_exp_r).max())}, "eligible": int(f.el.sum()), "avg_pos_fit": int(f.pos.sum()), "base": int(b.sum()),
     "pass_of_200_raw": f[F].sum().astype(int).to_dict(), "pass_of_200_with_avg_pos": f[f.pos][F].sum().astype(int).to_dict(), "pass_of_base": f[b][F].sum().astype(int).to_dict(), "med_base": f[b][["n", "days", "eff", "avg", "t", "share", "wo1"]].median().round(4).to_dict(),
     "med_all": f[["n", "days", "eff", "avg", "t", "wo1"]].median().round(4).to_dict(), "best_days": f[b].best_day.value_counts().head(6).to_dict()}
json.dump(J, open(OUT / "t2_pool.json", "w"), indent=1); print(json.dumps(J, indent=1)); print(f[f.pos & (f.F1 | f.F2 | f.F5)].sort_values("t", ascending=False)[["pool_id", "side", "geom", "n", "days", "eff", "avg", "t", "wo1", "wo2", "share", "eq", "F1", "F2", "F3", "F4", "F5", "best_day"]].round(3).to_string())
