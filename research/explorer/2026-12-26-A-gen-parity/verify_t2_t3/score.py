"""Verifier scoring of T2 and T3 with own swap, polls, bootstraps, permutation, S1 in several orders, regression. Offline recompute / Live as labelled. Educational only — not financial advice."""
import json, glob, re, numpy as np, pandas as pd; from scipy import stats
S = "/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad/"; ACC = "gen primary testing testing2 explore1 livelab testingd testinge testingf".split(); OTH = ACC[1:]
rd = lambda p: pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(S + p))], ignore_index=True)
R = {"note": "Educational only — not financial advice"}; r2 = lambda x: round(float(x), 2)
W = rd("a13_v/sw_*.parquet"); P = rd("a13_v/p_*.parquet"); Hv = rd("a13_v/h_*.parquet")
SS = pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/setup_sessions.csv.gz"); SS = SS[SS.setup.str.startswith("GEN-") & (SS.seated == 1) & (SS.seat_inferred == 0) & (SS.account != "graveyard") & SS.date.between("2026-12-02", "2026-12-24")]
sig = pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz", keep_default_na=False, usecols=["date", "account", "setup"]).drop_duplicates(); tr = pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/trades.csv.gz", usecols=["date", "account", "setup"]).drop_duplicates()
live = set(map(tuple, pd.concat([sig, tr])[["date", "account", "setup"]].to_numpy()))
K = SS[["date", "account", "setup", "signals", "trades"]].copy(); K["sd"] = [t in live for t in K[["date", "account", "setup"]].itertuples(index=False, name=None)]; R["sd_table_vs_journal_mismatch"] = int((K.sd != ((K.signals > 0) | (K.trades > 0))).sum()); K["G"] = K.account == "gen"
w = W[W.home.notna()]; pr = w[w.basis == "prior"]; H = pr[pr.k == pr.home].set_index(["date", "setup"])
K = K.set_index(["date", "setup"]); K["td"] = H.td; K["n"] = H.n; K = K.reset_index(); m = K[K.date <= "2026-12-22"].reset_index(drop=True)
# against the build's hits (own inputs)
B = rd("t1/hits_*.parquet"); B = B[B.setup.str.startswith("GEN-") & B.emit]; bs = set(map(tuple, B[["date", "account", "setup", "symbol", "tod"]].to_numpy())); hm = SS.set_index(["date", "setup"]).account.to_dict(); vs = {(d, k, s, n, t) for d, s, k, n, t in Hv.itertuples(index=False, name=None) if hm.get((d, s)) == k}
df = bs ^ vs; R["own_hits_vs_build"] = dict(build=len(bs), mine=len(vs), only_one=len(df), setups=sorted({x[2][:60] for x in df}))
pb = rd("t3/hits_primary_*.parquet"); pb = set(map(tuple, pb[pb.emit][["date", "setup", "symbol", "tod"]].to_numpy())); pv = set(map(tuple, Hv[Hv.k == "primary"][["date", "setup", "symbol", "tod"]].to_numpy())); R["panel_hits_vs_t3"] = dict(t3=len(pb), mine=len(pv), only_one=len(pb ^ pv), setups=sorted({x[1][:60] for x in pb ^ pv}))
def g(x, c): return 100 * (x.loc[x.G, c].mean() - x.loc[~x.G, c].mean())
def fr(x, c): return {"G": [int(x[c][x.G].sum()), int(x.G.sum())], "O": [int(x[c][~x.G].sum()), int((~x.G).sum())]}
# ---- B2
def b2(basis, last):
    q = w[(w.date <= last)].copy(); base = q[(q.basis == "prior") & (q.k == q.home)].set_index(["date", "setup"])[["td", "hits", "ctx", "nnames", "n"]].add_prefix("h_"); q = q[q.basis == basis].join(base, on=["date", "setup"]); q["flip"] = q.td != q.h_td; q["dh"] = q.hits != q.h_hits; q["chg"] = (q.ctx != q.h_ctx) | (q.nnames != q.h_nnames); o = {}
    for nm, z in (("G", q[(q.home == "gen") & q.k.isin(OTH)]), ("O_with_gen", q[(q.home != "gen") & (q.k == "gen")]), ("all", q[q.k.isin(ACC) & (q.k != q.home)]), ("drop10", q[q.k == "drop10"][lambda t: t.home == "gen"])):
        o[nm] = dict(swaps=len(z), flips=int(z.flip.sum()), hitset_changed=int(z.dh.sum()), input_changed_ctx_or_namecount=int(z.chg.sum()), days_changed=int(z[z.chg].groupby(["date", "setup"]).ngroups), dates=sorted(z[z.chg].date.unique()) if nm != "drop10" else None, emitted=[int(z.h_n.sum()), int(z.n.sum())])
    return o
R["B2"] = {f"{b}_{l[-2:]}": b2(b, l) for b in ("prior", "file") for l in ("2026-12-22", "2026-12-24")}; R["blocks_changed_vs_first_seat"] = int((~w.same_block).sum())
# ---- B3 + item 11
p = P[[hm.get((d, s)) == k for d, s, k in zip(P.date, P.setup, P.k)]].copy(); p["home"] = p.k; p["own"] = [getattr(z, z.home) for z in p.itertuples()]; E = p.groupby(["date", "setup"])[ACC + ["gen_cut", "own"]].any(); k3 = K.join(E, on=["date", "setup"]); 
for c in ACC + ["gen_cut", "own"]: k3[c] = k3[c].eq(True)
def b3(x):
    z = x[x.G]; o = dict(td=fr(x, "td"), own=fr(x, "own"), d={a: r2(100 * (z[a].mean() - z.gen.mean())) for a in OTH}, gross=int(sum((z[a] != z.gen).sum() for a in OTH)), cut=int(z.gen_cut.sum()), O_gen=int(x.gen[~x.G].sum()), O_lost=x[~x.G & x.td & ~x.own].account.value_counts().to_dict()); o["mean"] = r2(np.mean(list(o["d"].values()))); o["gap_common"] = {a: r2(g(x, a)) for a in ACC}; return o
m3 = k3[k3.date <= "2026-12-22"]; R["B3"] = b3(m3); R["B3_24"] = b3(k3)
def cb(x, c, by, n=5000, seed=77, stat=None):
    r = np.random.default_rng(seed); A = x.groupby([by, "G"])[c].agg(["sum", "size"]).unstack(fill_value=0); a = A.to_numpy(float); sO, sG, nO, nG = a.T
    if by == "date": i = j = r.integers(0, len(a), (n, len(a)))
    else: gi = np.flatnonzero(nG > 0); oi = np.flatnonzero(nO > 0); i = gi[r.integers(0, len(gi), (n, len(gi)))]; j = oi[r.integers(0, len(oi), (n, len(oi)))]
    return 100 * (sG[i].sum(1) / nG[i].sum(1) - sO[j].sum(1) / nO[j].sum(1))
ci = lambda v: [r2(q) for q in np.nanpercentile(v, [2.5, 97.5])]
t = p[p.date <= "2026-12-22"].copy(); t["G"] = t.home == "gen"; t["nev"] = ~t.own.astype(bool); R["item11"] = dict(all=fr(t, "nev"), diff=r2(g(t, "nev")), session=ci(cb(t, "nev", "date")), setup=ci(cb(t, "nev", "setup")), G_under={a: int((~t[t.G][a].astype(bool)).sum()) for a in ACC}, by_home={a: [int(v.nev.sum()), len(v)] for a, v in t.groupby("home")}, leave_out_C_A=r2(g(t[~t.home.isin(["livelab", "testing2"])], "nev")))
adv = {d: pd.read_parquet(f"{S}pri/{d}.parquet").adv for d in t.date.unique()}; t["a"] = [adv[d][s] for d, s in zip(t.date, t.symbol)]; R["item11"]["name_adv"] = {n: fr(z, "nev") for n, z in (("<200M", t[t.a < 2e8]), (">=200M", t[t.a >= 2e8]))}
one = K[(K.date <= "2026-12-22") & (K.n == 1)]; R["one_trigger_days"] = [int(one.G.sum()), int((~one.G).sum())]; x = m3; R["live_vs_own_polls_agree"] = [int((x.own == x.sd).sum()), len(x), int((k3.own == k3.sd).sum()), len(k3)]
pi = rd("a13_v/pi_*.parquet"); R["poll_diff_mean15"] = pi[pi.date <= "2026-12-22"].groupby("account").mean(numeric_only=True).round(1).to_dict("index")
# ---- gap, B5
def perm(x, c, n=20000, seed=5, merge=False):
    u = x.groupby(["G", "setup"])[c].agg(["sum", "size"]).reset_index(); s, z = u["sum"].to_numpy(float), u["size"].to_numpy(float); k = int(u.G.sum()); r = np.random.default_rng(seed); i = np.argsort(r.random((n, len(u))), 1); T = 100 * (s[i[:, :k]].sum(1) / z[i[:, :k]].sum(1) - s[i[:, k:]].sum(1) / z[i[:, k:]].sum(1)); q = s / z; Q = 100 * (q[i[:, :k]].mean(1) - q[i[:, k:]].mean(1)); e = 100 * (q[u.G].mean() - q[~u.G].mean())
    return dict(p=round(float((abs(T) >= abs(g(x, c)) - 1e-9).mean()), 4), eq=r2(e), eq_p=round(float((abs(Q) >= abs(e) - 1e-9).mean()), 4))
def b5(x):
    o = dict(sd=fr(x, "sd"), td=fr(x, "td"), live=r2(g(x, "sd")), off=r2(g(x, "td")), ratio=r2(100 * g(x, "td") / g(x, "sd")), diff=r2(g(x, "sd") - g(x, "td")), td_no_sd=fr(x.assign(q=x.td & ~x.sd), "q"), sd_no_td=fr(x.assign(q=~x.td & x.sd), "q"))
    for b in ("date", "setup"): L, T = cb(x, "sd", b), cb(x, "td", b); o[b] = dict(live=ci(L), off=ci(T), diff=ci(L - T), ratio=ci(100 * T / L), ratio_in_80_120=r2(100 * ((T / L >= .8) & (T / L <= 1.2)).mean()))
    # sessions and setups at once
    r = np.random.default_rng(9); di = {d: i for i, d in enumerate(sorted(x.date.unique()))}; dd = x.date.map(di).to_numpy(); out = []
    sG, sO = x.setup[x.G].unique(), x.setup[~x.G].unique(); ig = {s: i for i, s in enumerate(sG)}; io = {s: i for i, s in enumerate(sO)}; cc = np.array([ig[s] if q else io[s] for s, q in zip(x.setup, x.G)]); G = x.G.to_numpy(); Y = x.sd.to_numpy(float)
    for _ in range(3000): wd = np.bincount(r.integers(0, len(di), len(di)), minlength=len(di))[dd]; wg = np.bincount(r.integers(0, len(sG), len(sG)), minlength=len(sG)); wo = np.bincount(r.integers(0, len(sO), len(sO)), minlength=len(sO)); v = wd * np.where(G, wg[np.minimum(cc, len(sG) - 1)], wo[np.minimum(cc, len(sO) - 1)]); out.append(100 * ((v * Y)[G].sum() / v[G].sum() - (v * Y)[~G].sum() / v[~G].sum()))
    o["live_two_way"] = ci(out); o["perm_live"] = perm(x, "sd"); o["perm_off"] = perm(x, "td"); return o
late = K[~((K.date == "2026-12-24") & K.setup.isin(set()))]; c0 = rd("t1/stats_*.parquet"); c0 = set(map(tuple, c0[c0.cls.str.startswith("0")][["date", "setup"]].to_numpy())); K24 = K[[(a, b) not in c0 for a, b in zip(K.date, K.setup)]].reset_index(drop=True); R["B5"] = b5(m); R["B5_24"] = b5(K24)
R["B2_B3_24_dropping_unopened"] = {**fr(K24, "td"), "dropped": fr(K.assign(q=[(a, b) in c0 for a, b in zip(K.date, K.setup)]), "q")}
two = m.groupby("setup").G.nunique(); two = set(two[two > 1].index); LO = {s: g(m[m.setup != s], "sd") for s in m.setup.unique()}; dead = m.setup.str.contains("GEN-261220-02-|GEN-261221-08-|GEN-261221-14-|GEN-261221-18-") | (m.setup.str.startswith("GEN-261022-05-") & m.setup.str.endswith("WB2")); pod = m.setup.str.contains("POD1022"); wb = m.setup.str.contains(r"-WB\d")
R["gap_cuts"] = dict(loo=[r2(min(LO.values())), r2(max(LO.values()))], no_both=r2(g(m[~m.setup.isin(two)], "sd")), no_1202=r2(g(m[m.date > "2026-12-02"], "sd")), no_dead=[r2(g(m[~dead], "sd")), int(dead.sum())], no_wb=r2(g(m[~wb], "sd")), no_pod=[r2(g(m[~pod], "sd")), fr(m[~pod], "sd"), ci(cb(m[~pod], "sd", "setup")), perm(m[~pod], "sd")], pod={s[:15]: [int(v.sd.sum()), int(v.td.sum()), len(v)] for s, v in m[pod].groupby("setup")}, setups=[m.setup[m.G].nunique(), m.setup[~m.G].nunique(), len(two)])
# ---- S1, three orders
pan = W[(W.k == "primary") & (W.basis == "prior")].drop_duplicates(["date", "setup"]); A = pan.pivot(index="setup", columns="date", values="td").astype(float); D = [d for d in A.columns if d <= "2026-12-22"]; A15 = A[D]
def s1(x, A):
    ps = A.mean(1); pd_ = A.mean(0); x = x.assign(tH=[A.at[s, d] for s, d in zip(x.setup, x.date)], ps=x.setup.map(ps), dy=x.date.map(pd_)); L, o, h, mix, day = (g(x, c) for c in ("sd", "td", "tH", "ps", "dy")); out = dict(registered=dict(mix=mix, day=h - mix, inputs=o - h, account=L - o))
    # other order: day first. counterfactual = O's setups' ... day effect via calendar mean, remainder to setup
    out["day_first_calendar"] = dict(day=day, setup=h - day, inputs=o - h, account=L - o)
    a = x.assign(res=x.tH - x.dy); out["shapley_avg"] = dict(mix=(mix + h - day) / 2, day=(day + h - mix) / 2)
    # additive two-way fit: setup effect + day effect
    long = A.stack().rename("y").reset_index(); long.columns = ["setup", "date", "y"]; out["interaction_after_both"] = h - mix - day
    # leave-own-day-out setup rate: does the mix part survive when a seat's own day is not used?
    n = A.shape[1]; x["loo"] = [(A.loc[s].sum() - A.at[s, d]) / (n - 1) for s, d in zip(x.setup, x.date)]; out["leave_own_day_out_mix"] = g(x, "loo")
    out = json.loads(json.dumps(out, default=float), parse_float=lambda z: round(float(z), 2)); out["mix_share_pct"] = r2(100 * mix / L); out["flips_H_vs_own"] = int((x.tH.astype(bool) != x.td).sum())
    v = {}; 
    for b in ("date", "setup"): M_, L_ = cb(x, "ps", b), cb(x, "sd", b); v[b] = dict(mix_ps_fixed=ci(M_), share=ci(100 * M_ / L_))
    # session draw with rates recomputed
    r = np.random.default_rng(4); ds = list(A.columns); a0 = A.to_numpy(); si = A.index.get_indexer(x.setup); di = x.date.map({d: i for i, d in enumerate(ds)}).to_numpy(); G = x.G.to_numpy(); mm, ss = [], []
    for _ in range(5000): z = np.bincount(r.integers(0, len(ds), len(ds)), minlength=len(ds)); q = (a0 @ z / z.sum())[si]; v_ = z[di]; f = lambda y: 100 * ((v_ * y)[G].sum() / v_[G].sum() - (v_ * y)[~G].sum() / v_[~G].sum()); mm.append(f(q)); ss.append(f(x.sd.to_numpy(float)))
    v["date"]["mix_rates_redrawn"] = ci(mm); v["date"]["share_rates_redrawn"] = ci(100 * np.array(mm) / np.array(ss)); v["share_below_80_setup_draws_pct"] = r2(100 * np.mean(cb(x, "ps", "setup") / cb(x, "sd", "setup") < .8)); out["ci"] = v; out["perm_mix"] = perm(x, "ps"); return out
R["S1"] = s1(m, A15); A17 = A.copy(); 
for d_, s_ in c0:
    if d_ == "2026-12-24" and s_ in A17.index: A17.at[s_, d_] = np.nan
pc0 = rd("t3/stats_primary_*.parquet"); 
for d_, s_ in pc0[pc0.cls.str.startswith("0")][["date", "setup"]].to_numpy(): A17.at[s_, d_] = np.nan
R["S1_17"] = s1(K24, A17); R["S1_without_pod"] = s1(m[~pod].reset_index(drop=True), A15)
# split-half: setup rates on odd days explain the gap on even days
od, ev = D[::2], D[1::2]; R["S1_split_half"] = {n: [r2(g(m[m.date.isin(y)].assign(q=m.setup.map(A15[z].mean(1))), "q")), r2(g(m[m.date.isin(y)], "sd"))] for n, y, z in (("even_days_gap_with_odd_rates", ev, od), ("odd_days_gap_with_even_rates", od, ev))}
# ---- S4 regression
bl = {}
for a, d, s in SS.sort_values("date")[["account", "date", "setup"]].itertuples(index=False): bl.setdefault(s, (a, d))
J = {k: json.load(open(f"{S}live/{k[0]}/setups/{k[1]}.json"))["strategies"] for k in set(bl.values())}; bk = {s: J[k][s] for s, k in bl.items()}
def cx(b): c = b.get("context") or []; c = [c] if isinstance(c, str) else c; return "none" if not c else c[0] if len(c) == 1 else "multi"
m["cx"] = m.setup.map(lambda s: cx(bk[s])); m["win"] = m.setup.str.extract(r"-(OPEN|LAM|AM|MID|LUNCH|PM|LATE)-")[0].fillna("other"); m["side"] = np.where(m.setup.str.contains("-short"), "short", "long"); m["adv"] = m.setup.map(lambda s: float(bk[s].get("min_adv") or 0)); m["born"] = pd.to_datetime(m.setup.str.extract(r"GEN-(?:POD)?(\d+)")[0].map(lambda z: "20" + (z if len(z) == 6 else "26" + z)), format="%Y%m%d"); m["young"] = (pd.to_datetime(m.date) - m.born).dt.days <= 30; m["pd"] = m.setup.map(lambda s: ((bk[s].get("gen") or {}).get("screen") or {}).get("per_day")).astype(float); m["pod"] = pod; m["wb"] = wb
def ols(x, cs):      # Frisch-Waugh: residualise the seat dummy, cluster its scores
    Z = pd.get_dummies(x[cs].astype(str)).to_numpy(float) if cs else np.empty((len(x), 0)); Z = np.column_stack([np.ones(len(x)), Z]); q = lambda v: v - Z @ np.linalg.lstsq(Z, v, rcond=None)[0]; gr = q(x.G.to_numpy(float)); yr = q(x.sd.to_numpy(float)); b = gr @ yr / (gr @ gr); u = gr * (yr - gr * b); k = np.linalg.matrix_rank(np.column_stack([Z, x.G.astype(float)])); o = {"cols": int(k)}
    for c in ("date", "setup"): s = pd.Series(u).groupby(x[c].to_numpy()).sum(); n = len(s); se = (float((s ** 2).sum()) * n / (n - 1) * (len(x) - 1) / (len(x) - k)) ** .5 / (gr @ gr); h = stats.t.ppf(.975, n - 1) * se; o[c] = [r2(100 * b), [r2(100 * (b - h)), r2(100 * (b + h))]]
    return o
m["advb"] = np.where(m.adv < 5e7, "a", np.where(m.adv < 1.5e8, "b", "c")); R["S4"] = dict(fixed=ols(m, ["cx", "win", "side"]), none=ols(m, []), plus=ols(m, ["cx", "win", "side", "advb", "young"]), fixed_no_pod=ols(m[~m.pod], ["cx", "win", "side"]))
def rate(z, c): return {str(v): {q: [int(y.sd.sum()), len(y), r2(100 * len(y) / max(1, len(z[z.G == gg])))] for q, gg in (("G", True), ("O", False)) for y in [z[(z.G == gg) & (z[c] == v)]]} for v in sorted(z[c].unique(), key=str)}
R["S4"]["tabs"] = {c: rate(m, c) for c in ("side", "win", "young", "wb", "cx", "advb")}; R["S4"]["old_no_pod"] = rate(m[~m.pod], "young"); R["S4"]["pd_le2"] = [r2(100 * (m.pd[m.G] <= 2).mean()), r2(100 * (m.pd[~m.G] <= 2).mean())]
e = m.drop_duplicates(["G", "setup"]); R["S4"]["med_pd"] = [r2(e.pd[e.G].median()), int(e.pd[e.G].notna().sum()), r2(e.pd[~e.G].median()), int(e.pd[~e.G].notna().sum())]
st = rd("t1/stats_*.parquet").set_index(["date", "setup"]); m["gate"] = [bool(x.n_market == 0 or not x.n_market == x.n_market or x.bars_gate_on > 0) for x in st.loc[list(zip(m.date, m.setup))].itertuples()]; gg = {q: [int(z.gate.sum()), len(z), int((z.td & z.gate).sum())] for q, z in (("G", m[m.G]), ("O", m[~m.G]))}; R["S4"]["gate_from_build_stats"] = dict(**gg, ci=ci(cb(m, "gate", "setup")))
json.dump(R, open("results.json", "w"), indent=1, default=str); print(json.dumps(R, default=str))
