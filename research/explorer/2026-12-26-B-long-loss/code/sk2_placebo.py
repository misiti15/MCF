"""B15 skeptic 2 placebo: same stock, day, side, stop and hold length, but a random entry minute (any time / after the real entry), run through build.one unchanged. Clean days only. Source: Live lots, 1-minute bars.
Educational only - not financial advice."""
import sys, numpy as np, pandas as pd
from multiprocessing import Pool
import build, lib15
from lib15 import stat, flip_p
def job(a):
    d, q = a; rng = np.random.default_rng(int(d.replace("-", ""))); end = 60 * (205 if d in ("2026-11-27", "2026-12-24") else 385); P = []
    for kind, n in (("real", 1), ("any", 4), ("after", 4)):
        for i in range(n):
            z = q.copy(); hold = z["xs"] - z.es; top = np.maximum(end - hold, 60); lo = np.minimum(z.es, top) if kind == "after" else 60.
            if kind != "real": z["es"] = lo + rng.random(len(z)) * (top - lo); z["xs"] = z.es + hold
            z["kind"] = kind; P.append(z)
    y = build.one((d, pd.concat(P, ignore_index=True))); y["market"] = y.w * y.beta * y.ret_spy; y["group"] = y.w * y.ret_sim - y.market; y["pick"] = y.w * (y.ret_own - y.ret_sim); y["own"] = y.w * y.ret_own; return y.groupby(["lot", "side", "date", "kind"])[["own", "market", "group", "pick"]].mean().reset_index()
if __name__ == "__main__":
    x = lib15.load()[["lot", "date", "symbol", "side", "entry", "D", "es", "xs", "arena"]]; per = sys.argv[1]; x = x[x.arena & ~x.date.isin(["2026-12-02", "2026-12-15"])] if per == "ARENA" else x[~x.arena]; ds = sorted(x.date.unique()); ds = ds if per == "ARENA" else ds[::2]
    with Pool(3) as p: y = pd.concat(p.map(job, [(d, x[x.date == d].drop(columns="arena")) for d in ds], chunksize=1))
    O = []
    for (s, k), q in y.groupby(["side", "kind"]):
        for c in ("own", "market", "group", "pick"): O.append(dict(period=per, side=s, kind=k, part=c, **stat(q[c], q.date), p=flip_p(q[c], q.date)))
    w = y.pivot_table(index=["lot", "side", "date"], columns="kind", values="pick").reset_index()
    for s, q in w.groupby("side"):
        for k in ("any", "after"): O.append(dict(period=per, side=s, kind=f"real-{k}", part="pick", **stat(q.real - q[k], q.date), p=flip_p((q.real - q[k]).dropna(), q.date[(q.real - q[k]).notna()])))
    q = y[y.kind == "real"]; rng = np.random.default_rng(3); sg = rng.choice([-1, 1], (2000, len(q))); v = (sg * q.pick.to_numpy()).mean(1); print(per, "side shuffle pick 2.5/97.5%", np.quantile(v, [.025, .975]).round(4))
    O = pd.DataFrame(O); O.to_csv(lib15.RES / f"sk2_placebo_{per}.csv", index=False); print(O.round(4).to_string())
