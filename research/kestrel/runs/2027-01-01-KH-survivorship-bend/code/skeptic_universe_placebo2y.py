"""KH-20 skeptic (universe lens): 2-year tier placebo.  Drop 15 random kept entities, each on the sessions of one
real P-GONE entity (eligible on >= 80% of them), rebuild everything, compare d with the real P-GONE d.
BAR STUDY, 2-year history bars.  Educational only - not financial advice."""
import sys, math, json
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF-research/research/kestrel/runs/2027-01-01-KH-survivorship-bend/code")
import skeptic_universe_rates as K
shard, n = int(sys.argv[1]), int(sys.argv[2])
U = K.load("2y"); assert U.session.min() >= "2025-04-07"
G = K.groups_of(U); P = K.rates(G, None)
ok2 = sorted(U.session.unique())[5:]
real = {e: set(x.session) for e, x in U[~U.in_pgone].groupby("entity")}
by_ent = U[U.in_pgone].groupby("entity").session.apply(set)
cand = {e: [k for k, v in by_ent.items() if len(v & ss) >= max(1, math.ceil(0.8 * len(ss)))] for e, ss in real.items()}
rng = np.random.default_rng(1000 + shard); ent = U.entity.to_numpy(); sess = U.session.to_numpy()
out = []
for i in range(n):
    drop = np.zeros(len(U), bool)
    for e, ss in real.items():
        k = cand[e][rng.integers(len(cand[e]))]
        drop |= (ent == k) & np.isin(sess, list(ss))
    X = K.rates(G, K.mask(U, G, ~drop))
    r = {"rows": int(drop.sum()), "ncand_min": min(len(v) for v in cand.values())}
    for c in ("R1", "R2", "R3", "R4", "R5", "R6"):
        ix = ok2 if c in ("R2", "R3") else P.index
        r[c] = float((P.loc[ix, c] - X.loc[ix, c]).mean())
    out.append(r)
pd.DataFrame(out).to_csv(f"{K.SC}/placebo_2y_{shard}.csv", index=False)
