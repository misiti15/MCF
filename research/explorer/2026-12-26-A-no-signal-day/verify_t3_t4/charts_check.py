"""Verifier: the numbers printed on both charts (read off the images by eye) against own counts; STAG's rank; BEG-GNG 12-18. Educational only."""
from gates import *; from pop import d as P; import coded as K
off = "48 47 54 56 61 51 55 51 47 66 45 55 56 67 66 61 45".split(); tot = "80 81 85 94 97 81 97 93 80 100 77 82 89 115 112 112 133".split(); pat = "22 22 22 23 26 17 31 22 19 19 14 18 19 30 27 33 31".split()
C = pd.read_parquet(S / "classes.parquet"); C["c"] = C.cls.str[0]; g = C.groupby(["date", "c"]).size().unstack(fill_value=0); n = P[P.nosig].groupby("date").size(); print("chart 2: total", [int(x) for x in tot] == n.tolist(), "gate", [int(x) for x in off] == g["2"].tolist(), "pattern", [int(x) for x in pat] == g["4"].tolist(), "sum", sum(map(int, tot)), "seats", P.groupby("date").size().min(), P.groupby("date").size().max())
v = dict(gate=931, pattern=395, never=99, coded=93, half=44, unch=28, missed=18); print("chart 1 sum", sum(v.values()), {k: round(100 * x / 1608, 1) for k, x in v.items()}); print("12-24 gate off vs half-day bar", g.loc["2026-12-24"].to_dict())
from loo import priors
d = "2026-12-18"; x = raw(d); B = {s: q for s, q in x.groupby("symbol")}; p = priors(d); PF = K.profile(d); have = set(PF.index.get_level_values(0)); a = "livelab"; sn = snap(a, d); u = sn["universe"]; Q = p.loc[sorted((uni(a, d) - earn(a, d)) & set(p.index) & set(B) & have)]; Q = Q[(Q.pc >= 5) & (Q.atr / Q.pc * 100 >= u["min_atr_pct"]) & (Q.adv >= 1e6)]; R = {}
for s in Q.index:
    b = B[s]
    if len(b) < 20: continue
    m = b.m.to_numpy(); r = K.ref_at(PF, s)[m]; rv = b.volume.cumsum().to_numpy() / r
    if Q.adv[s] < 5e6 and not rv[4] >= 3: continue
    R[s] = (m[19], rv[19])
R = pd.DataFrame(R, index=["m", "rv"]).T
for cut in (21, 22, 23, 24): z = R[R.m < cut].rv.rank(ascending=False); print("STAG rank, bars to minute", cut, z.get("STAG"))
e = "explore1"; Q2 = p.loc[sorted((uni(e, d) - earn(e, d)) & set(p.index) & set(B) & have)]; k = 0; mx = []
for s in Q2.index[(Q2.pc.between(5, 200)) & (Q2.adv >= 20e6) & (Q2.atr / Q2.pc >= .01)]:
    b = B[s]; m = b.m.to_numpy()
    if m[0] == 0 and (b.open.iloc[0] / Q2.pc[s] - 1) * 100 >= 3: k += 1; j = np.flatnonzero(m == 19); mx.append(b.volume.iloc[:j[0] + 1].sum() / K.ref_at(PF, s)[19] if len(j) else np.nan)
print("12-18 gap >= 3% names", k, "highest relative volume", round(np.nanmax(mx), 2))
