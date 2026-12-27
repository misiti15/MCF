"""[added] who is behind the 60+ band: biggest clusters, result without the biggest one, Generator pairs. Educational only - not financial advice."""
import sys, re, json, io, contextlib
src = open(sys.path[0] + "/t2_rule60.py").read().split("ALL = np.ones(len(P), bool)")[0].replace("__file__", "sys.argv[0]")
exec(src)
mm = moments(I, J, E); n = mm[0].sum(1); r = corr(mm); g = (n >= 5) & np.isfinite(r) & (s == 1) & (ov > .6); c = cl[I]; o = {}
v = pd.Series(c[g]).value_counts(); o["pairs_by_cluster"] = v.tolist(); big = v.index[0]; o["biggest_cluster_setups"] = sorted({names[k] for k in set(I[g & (c == big)]) | set(J[g & (c == big)])})
def bm(m):
    w = n[m] - 3; e = pw(I[m], J[m]) * w[:, None]; return dict(pairs=int(m.sum()), clusters=len(set(c[m])), live_r=f3((w * r[m]).sum() / w.sum()), setup_range=rg((e * r[m][:, None]).sum(0) / e.sum(0)))
o["60+ without biggest cluster"] = bm(g & (c != big)); q = [bm(g & (c == k)) for k in v.index]; o["cluster_mean_equal_weight"] = f3(np.mean([x["live_r"] for x in q])); o["clusters_with_positive_mean"] = sum(x["live_r"] > 0 for x in q)
gen = np.array([a.startswith("GEN") or b.startswith("GEN") for a, b in zip(P.a, P.b)]); k = (n >= 5) & np.isfinite(r) & (s == 1)
o["pairs_with_a_Generator_setup_same_side"] = {l: int((k & gen & (ov > a) & (ov <= b)).sum()) for l, a, b in (("0-20", -1, .2), ("20-40", .2, .4), ("40-60", .4, .6), ("60+", .6, 2))}
R = json.load(open(O + "/results.json")); R["D2_60plus_concentration_added"] = o; R["configs"] += [] if any("biggest" in x for x in R["configs"]) else ["[added] 60+ band without biggest cluster"]
R["configs_added"] = sum(x.startswith("[added]") for x in R["configs"]); json.dump(R, open(O + "/results.json", "w"), indent=1); print(json.dumps(o, indent=0), R["configs_added"])
