"""FIT-only robustness neighbourhood of the best family-X structure (residual continuation, held to the close):
time window x market-opposition filter x volume filter x group x stop width. 96 configs, counted. Educational only."""
import sys, os, itertools
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evlib as V
from search import evalc, prims
from search2 import st
F = V.load(("FIT",), fam="fx"); VA = V.variants("fx"); KS = V.FAM["fx"][0]
CM = V.cost_matrix(F, fam="fx")
days = np.array(sorted(F.date.unique())); day = np.searchsorted(days, F.date.values).astype(np.int64)
hA = days < "2025-07-01"; hB = ~hA
sym = pd.factorize(F.sym)[0].astype(np.int64); t = F.t.values.astype(np.int64); order = np.lexsort((t, day, sym)).astype(np.int64)
P = prims(F, "fx"); flat = {o: m for d in P.values() for o, m in d.items()}
TW = {"11-1130": np.isin(t, [89, 119]), "1030-1130": np.isin(t, [59, 89, 119]), "1030-1330": np.isin(t, [59, 89, 119, 179, 239]), "am": t <= 119}
OPP = {"brd_op": flat["brd_op"], "spy_op": flat["spy_op"], "none": np.ones(len(F), bool)}
VRF = {"vr12": flat["vr12"], "none": np.ones(len(F), bool)}
GRP = {"grpA": flat["grpA"], "all": np.ones(len(F), bool)}
rows = []
for (tw, tm), (on, om), (vn, vm), (gn, gm), key in itertools.product(TW.items(), OPP.items(), VRF.items(), GRP.items(), [(1, 0, 0, 2), (1, 1, 0, 2)]):
    if on == "none" and vn == "none" and gn == "all":
        pass
    v = VA.index(key)
    m = (np.abs(F.zo.values) >= 1.0) & tm & om & vm & gm
    net = ((F[f"g{v}"].values - CM[:, v]) / (KS[key[1]] * F.u_bps.values)).astype(np.float64)
    ds, dn = evalc(order, sym, day, t, F[f"x{v}"].values.astype(np.int64), net, m, hA, len(days))
    a = st(ds, dn, hA); b = st(ds, dn, hB); al = st(ds, dn, np.ones(len(days), bool))
    rows.append(dict(tw=tw, opp=on, vr=vn, grp=gn, k=KS[key[1]], nA=a[0], rA=a[1], tA=a[2], gdA=a[3], nB=b[0], rB=b[1], tB=b[2], gdB=b[3], tpd=al[0] / len(days), t=al[2], gd=al[3]))
R = pd.DataFrame(rows).round(3)
print(len(R)); print(R.sort_values("t", ascending=False).head(30).to_string())
R.to_csv(os.path.dirname(os.path.abspath(__file__)) + "/out/scan7_neighbourhood_fit.csv", index=False)
