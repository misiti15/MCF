"""Verifier extras. Offline recompute. Educational only — not financial advice."""
import json, glob, os, gzip, numpy as np, pandas as pd
S = "/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad/"; ACC = "gen primary testing testing2 explore1 livelab testingd testinge testingf".split(); O = {"note": "Educational only — not financial advice"}
rd = lambda p: pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(S + p))], ignore_index=True)
W = rd("a13_v/sw_*.parquet"); D = sorted(W.date.unique())
# file ADV: home file against k file
f = W[(W.basis == "file") & W.home.notna()]; h = f[f.k == f.home].set_index(["date", "setup"])[["td", "hits", "nnames"]].add_prefix("h_"); f = f[f.k.isin(ACC) & (f.k != f.home) & (f.date <= "2026-12-22")].join(h, on=["date", "setup"])
for n, z in (("G", f[f.home == "gen"]), ("O_with_gen", f[(f.home != "gen") & (f.k == "gen")]), ("all", f)): O["file_vs_file_" + n] = dict(swaps=len(z), flips=int((z.td != z.h_td).sum()), hits_changed=int((z.hits != z.h_hits).sum()), dates=z[z.hits != z.h_hits].date.value_counts().to_dict())
# universe / polled names and breadth differences
b5 = {}; mx = {}
for d in D:
    pol = {}; U = {}
    for a in ACC: q = f"{S}live/{a}/earnings/{d}.json"; e = set(json.load(open(q))["symbols"]) if os.path.exists(q) else set(); u = set(pd.read_csv(f"{S}uni/{a}_{d}.csv.gz", keep_default_na=False, usecols=["symbol"]).symbol); pol[a] = u - e; U[a] = (u, e)
    if len({frozenset(v) for v in pol.values()}) == 1: continue
    b = pd.read_parquet(f"{S}five/{d}.parquet").sort_values(["symbol", "ts"]); b["symbol"] = b.symbol.astype(str); b["pv"] = (b.high + b.low + b.close) / 3 * b.volume; cs = b.groupby("symbol")[["pv", "volume"]].cumsum(); b["up"] = (b.close > cs.pv / cs.volume).astype(float); b["upo"] = (b.close > b.groupby("symbol").open.transform("first")).astype(float); br = {a: b[b.symbol.isin(pol[a] | {"SPY", "QQQ"})].groupby("ts")[["up", "upo"]].mean() for a in ACC}
    for a in ACC[1:]:
        x, y = pol[a] - pol["gen"], pol["gen"] - pol[a]
        if x or y: b5[f"{d} {a} vs gen"] = [sorted(x), sorted(y), round(float((br[a] - br["gen"]).abs().max().max()), 5)]
    x, y = pol["primary"] - pol["testinge"], pol["testinge"] - pol["primary"]
    if x or y: b5[f"{d} H vs E"] = [sorted(x), sorted(y), round(float((br["primary"] - br["testinge"]).abs().max().max()), 5)]
O["polled_names_differ"] = b5
p = rd("a13_v/p_*.parquet"); p = p[(p.k == "gen") & (p.date <= "2026-12-22")]
seats = W[W.home == "gen"][["date", "setup"]].drop_duplicates(); p = p.merge(seats, on=["date", "setup"]); O["moments"] = len(p); O["status_differs_from_gen"] = {a: int((p[a] != p.gen).sum()) for a in ACC[1:]}
# CI of B3 mean
e = p.groupby(["date", "setup"])[ACC].any(); s = seats[seats.date <= "2026-12-22"].join(e, on=["date", "setup"]); 
for a in ACC: s[a] = s[a].eq(True).astype(float)
s["m"] = s[ACC[1:]].mean(axis=1) - s.gen; r = np.random.default_rng(3)
for c in ("date", "setup"): g = s.groupby(c).m.agg(["sum", "size"]).to_numpy(); i = r.integers(0, len(g), (5000, len(g))); O["B3_ci_" + c] = [round(100 * float(v), 2) for v in np.percentile(g[i, 0].sum(1) / g[i, 1].sum(1), [2.5, 97.5])]
O["lost_days"] = [(a, *x) for a in ACC[1:] for x in s[s[a] < s.gen][["date", "setup"]].to_numpy().tolist()]
# late-list overlap on 3 sessions
ov = {}
for d in ("2026-12-03", "2026-12-10", "2026-12-18"):
    L = {}
    for a in ACC:
        for q in glob.glob(f"{S}polls/{a}/polls/{d}/*.gz"):
            for l in gzip.open(q, "rt"):
                j = json.loads(l)
                if "09:50" <= j["lm"][:5] <= "15:00": L.setdefault(a, {}).setdefault(j["lm"], set()).update(x for v in j["late"].values() for x in v)
    for a in ACC[1:]: c = set(L[a]) & set(L["gen"]); ov.setdefault(a, []).append(round(sum(len(L[a][m] & L["gen"][m]) for m in c) / max(1, sum(len(L[a][m] | L["gen"][m]) for m in c)), 4))
O["late_overlap_3_sessions"] = ov
# causes of gen's never-evaluated from my own data: did the name trade in the bucket's last minute?
t = rd("t2/traced_*.parquet"); O["min_adv_of_moments"] = [float(p.merge(W[["date", "setup", "min_adv"]].drop_duplicates(["date", "setup"]), on=["date", "setup"]).min_adv.min()), float(p.merge(W[["date", "setup", "min_adv"]].drop_duplicates(["date", "setup"]), on=["date", "setup"]).min_adv.max())]
z = p[~p.gen].merge(t[t.account == "gen"][["date", "setup", "symbol", "cm", "cause"]], on=["date", "setup", "symbol", "cm"], how="left"); O["causes_gen_from_build"] = z.cause.value_counts().to_dict()
st = rd("t3/stats_primary_*.parquet"); st = st[st.date <= "2026-12-22"]; O["pod_gate"] = st[st.setup.str.contains("POD1022")].groupby("setup").agg(gate=("bars_gate_on", list), conds=("gate_conds", "first")).to_dict("index")
json.dump(O, open("extra.json", "w"), indent=1, default=str); print(json.dumps(O, default=str))
