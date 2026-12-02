"""ROUND 9 post-scoring diagnostics from the scored trade files (no new data, no new configs):
  * corrected random-direction control: final9 passed realised gross (spread already inside) to r6lib.sign_control,
    which expects gross before spread, so its 'sign_ctrl_p95' field drops the spread and is wrong (reporting-only
    field; the strict bar uses the random-entry control). Here: random side on the same entries, mid move flips,
    spread and cost stay, 200 reps.
  * mid-to-mid gross, spread and cost in R per config; long / short; LR8 view of the SOLID bar.
  python diag9.py -> out/diag_post.json. Educational only - not financial advice."""
import json
import numpy as np, pandas as pd
import r9lib as L
out = {}
for sp in ("CHECK", "T2"):
    T = pd.read_csv(L.HERE / f"out/trades_{sp}.csv.gz")
    for c, t in T.groupby("cfg"):
        mm, spc, cost, w, side = t.mid_move.to_numpy(), (t.mid_move - t.gross).to_numpy(), t.cost.to_numpy(), t.w.to_numpy(), t.side.to_numpy()
        sh = np.where(side < 0, 1.2, 0.0)
        rng = np.random.default_rng(9); reps = []
        for _ in range(200):
            f = rng.choice([-1, 1], len(t))
            reps.append(np.mean((f * mm - spc - (cost - sh + np.where(side * f < 0, 1.2, 0.0))) / w))
        out[f"{c}|{sp}"] = dict(n=len(t), R=float(t.R.mean()), mid_R=float((mm / w).mean()), spread_R=float((spc / w).mean()),
                                cost_R=float((cost / w).mean()), sign_ctrl_mean=float(np.mean(reps)),
                                sign_ctrl_p95=float(np.percentile(reps, 95)), mid_bps=float(mm.mean()), w_bps=float(w.mean()),
                                win=float((t.R > 0).mean()), R_lr8=float(t.R_lr8.mean()))
json.dump(out, open(L.HERE / "out/diag_post.json", "w"), indent=1)
print(pd.DataFrame(out).T.round(4).to_string())
