"""Power FIRST. Uses only counts (who traded when) and tags; simulated results only. Educational only - not financial advice."""
import json, os, datetime
import numpy as np, pandas as pd
from panel import *
assert not os.path.exists(f"{HERE}/results.json"), "power must precede the real statistic"
rng = np.random.default_rng(SEED); T, dd = trades(); day = daily(T)
day["r"] = 0.0                                        # results blanked: nothing below can see them
ses, _, info, x = panel(day); N = len(ses); tg = tags()
FS = np.round(np.arange(0, .61, .05), 2); M, B = 4000, 999
def run(codes, sides):
    N = len(codes); K = codes.max() + 1; Po, Ps, Pc = nulls(codes, B, rng); out = {}
    for f in FS:
        e = rng.normal(size=(M, K))[:, codes]; e -= e.mean(1, keepdims=True); e /= e.std(1, keepdims=True)
        Y = np.sqrt(f) * e[:, None, :] + np.sqrt(1 - f) * rng.normal(size=(M, sides, N))
        o = S(Po, Y); ps = (1 + (S(Ps, Y) >= o - 1e-6).sum(1)) / (1 + B); pc = (1 + (S(Pc, Y) >= o - 1e-6).sum(1)) / N
        out[f] = dict(shuffle_only=float((ps < .05).mean()), both=float((np.maximum(ps, pc) < .05).mean()))
    def at80(k):
        y = np.array([out[f][k] for f in FS]); i = np.argmax(y >= .8)
        return round(float(np.interp(.8, y[i-1:i+1], FS[i-1:i+1])), 3) if y.max() >= .8 else None
    return dict(N=N, true_share_seen_80pct=dict(shuffle_only=at80("shuffle_only"), both=at80("both")), power_by_true_share={str(k): v for k, v in out.items()})
c = pd.factorize(tg[ses])[0]; c57 = pd.factorize(tg[sessions()])[0]
r = dict(label="Simulated results on Live tags and counts; no real result read", written=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
         doubles=dd, panel=info, tag_kinds_in_kept=int(c.max() + 1), smallest_shift_p=1 / N, sims=M,
         one_side=run(c, 1), two_independent_sides=run(c, 2), one_side_57=run(c57, 1))
# how much of a tag effect survives own-mean removal, given who traded when
ret = []
for _ in range(500):
    e = pd.Series(rng.normal(size=len(tg.unique())), index=tg.unique())
    z = day.assign(r=e[tg[day.date].to_numpy()].to_numpy()); _, Y, _, _ = panel(z)
    t = e[tg[ses].to_numpy()].to_numpy(); ret.append(Y.var(1).sum() / (2 * t.var()))
r["own_mean_removal_keeps_share_of_tag_variance"] = dict(median=float(np.median(ret)), p10=float(np.quantile(ret, .1)), p90=float(np.quantile(ret, .9)))
json.dump(r, open(f"{HERE}/power.json", "w"), indent=1); print(json.dumps(r, indent=1))
