"""A13 B2 + B3 + item 11 tables from swap.py and polls.py. Offline recompute (B3 on Live poll logs). Educational only — not financial advice."""
import json, glob, numpy as np, pandas as pd; from pathlib import Path
S = Path("/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"); O = S / "a13_t2"; HERE = Path(__file__).resolve().parent
ACC = ["gen", "primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf"]; OTH = ACC[1:]
rd = lambda p: pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(p)))], ignore_index=True)
W = rd(O / "swap_2026*.parquet"); H = rd(O / "polls_2026*.parquet"); T = rd(S / "t1/stats_*.parquet"); T = T[T.setup.str.startswith("GEN-")]
T["home"] = T.account; T["nt"] = ((T.n_hits.fillna(0) == 0) & ((T.gate_nan_bars.fillna(0) > 0) | (T.nan_open.fillna(0) > 0) | T.cls.str.startswith("NOT"))); T["c0"] = T.cls.str.startswith("0")
F = T.set_index(["date", "home", "setup"])[["nt", "c0"]]; W = W.join(F, on=["date", "home", "setup"]); K = ["date", "home", "setup"]; H["home"] = H.account; H = H[[c for c in H if c != "account"]]
key = W[K + ["nt", "c0", "min_adv", "wb"]].drop_duplicates(K).reset_index(drop=True); E = H.groupby(K)[ACC + ["gen~cut11", "ok"]].any(); key = key.join(E, on=K); key["td"] = key.set_index(K).index.isin(E.index)
for c in ACC + ["gen~cut11", "ok"]: key[c] = key[c].eq(True)
key["own"] = [getattr(r, r.home) for r in key.itertuples()]; key["G"] = key.home == "gen"; key["td_nt0"] = key.td
LS = W[K + ["live_sd"]].drop_duplicates(K); ADV = {(f[-18:-8], n): v for f in glob.glob(str(S / "pri/*.parquet")) for n, v in pd.read_parquet(f).adv.items()}
def boot(x, num, by, n=5000, seed=13):                                 # x rows with G and num; statistic = mean(num|G) - mean(num|O)
    r = np.random.default_rng(seed); x = x.assign(n=x[num].astype(float)); a = x.groupby([by, "G"]).n.agg(["sum", "size"]).unstack(fill_value=0)
    gs, gn, os_, on = [a[(p, q)].to_numpy(float) if (p, q) in a else np.zeros(len(a)) for p, q in (("sum", True), ("size", True), ("sum", False), ("size", False))]
    if by == "date": i = r.integers(0, len(a), (n, len(a))); d = gs[i].sum(1) / gn[i].sum(1) - os_[i].sum(1) / on[i].sum(1)
    else:
        A, B = np.flatnonzero(gn > 0), np.flatnonzero(on > 0); i = A[r.integers(0, len(A), (n, len(A)))]; j = B[r.integers(0, len(B), (n, len(B)))]; d = gs[i].sum(1) / gn[i].sum(1) - os_[j].sum(1) / on[j].sum(1)
    return [round(100 * float(v), 2) for v in np.nanpercentile(d, [2.5, 97.5])]
pc = lambda a, b: round(100 * a / b, 2) if b else None
def pop(name, last, nt="drop"):
    k = key[key.date <= last]; w = W[W.date <= last]
    if last > "2026-12-22": k = k[~k.c0]; w = w[~w.c0]
    r = dict(days_G=int(k.G.sum()), days_O=int((~k.G).sum()), not_tested_G=int((k.nt & k.G).sum()), not_tested_O=int((k.nt & ~k.G).sum()), window_never_open_dropped={q: int((key[key.date <= last].c0 & (key[key.date <= last].G == b)).sum()) for q, b in (("G", True), ("O", False))})
    if nt == "drop": k = k[~k.nt]; w = w[~w.nt]
    G, Q = k[k.G], k[~k.G]; add = 0 if nt != "td" else 1
    r["td_G"] = [int(G.td.sum()), len(G), pc(G.td.sum(), len(G))]; r["td_O"] = [int(Q.td.sum()), len(Q), pc(Q.td.sum(), len(Q))]
    # B2
    g = w[(w.home == "gen") & w.k.isin(OTH)].copy(); g["flip"] = g.td != g.home_td; g["changed"] = (g.names_changed > 0) | g.ctx_changed | (g.earn_changed > 0); g["eff"] = (g.names_changed > 0) | g.ctx_changed; n = len(G); s = g.groupby("k").agg(flips=("flip", "sum"), gained=("td", "sum"), names_changed_days=("names_changed", lambda x: int((x > 0).sum())), ctx_changed_days=("ctx_changed", "sum"), earn_changed_days=("earn_changed", lambda x: int((x > 0).sum())), any_change_days=("changed", "sum"), emit_lost=("emit_lost", "sum"), emit_new=("emit_new", "sum"), max_names_changed=("names_changed", "max")).reindex(OTH)
    s["net_days"] = s.gained - int(G.td.sum()); s["gross_pct"] = 100 * s.flips / n; s["net_pct"] = 100 * s.net_days / n; ch = g[g.changed]; perday = g.groupby(K).agg(any=("changed", "any"), eff=("eff", "any"), names=("names_changed", lambda x: (x > 0).any()), ctx=("ctx_changed", "any"))
    r["B2_G"] = dict(per_swap=json.loads(s.round(3).to_json(orient="index")), swaps=len(g), flips=int(g.flip.sum()), mean_gross_pct=round(s.gross_pct.mean(), 3), max_gross_pct=round(s.gross_pct.max(), 3), max_abs_net_pct=round(s.net_pct.abs().max(), 3), changed_swaps=len(ch), changed_swaps_flips=int(ch.flip.sum()), G_days_any_change=int(perday["any"].sum()), G_days_names_or_context=int(perday.eff.sum()), G_days_names_changed=int(perday.names.sum()), G_days_context_changed=int(perday.ctx.sum()), dates_with_change=sorted(ch.date.unique()), home_emitted=int(w[(w.home == "gen") & (w.k == "gen")].home_emit.sum()))
    q = w[(w.home != "gen") & (w.k == "gen")].copy(); q["flip"] = q.td != q.home_td; q["changed"] = (q.names_changed > 0) | q.ctx_changed | (q.earn_changed > 0)
    r["B2_O_with_gen_inputs"] = dict(days=len(q), flips=int(q.flip.sum()), net_days=int(q.td.sum() - q.home_td.sum()), changed_days=int(q.changed.sum()), names_changed_days=int((q.names_changed > 0).sum()), ctx_changed_days=int(q.ctx_changed.sum()), flips_on_changed=int(q[q.changed].flip.sum()), emit_lost=int(q.emit_lost.sum()), emit_new=int(q.emit_new.sum()), home_emitted=int(q.home_emit.sum()), by_home={a: [int(v.flip.sum()), len(v)] for a, v in q.groupby("home")})
    al = w[w.k.isin(ACC) & (w.k != w.home)]; r["B2_all_swaps"] = dict(swaps=len(al), flips=int((al.td != al.home_td).sum()), emit_lost=int(al.emit_lost.sum()), emit_new=int(al.emit_new.sum()))
    c = w[w.k == "gen~drop10"]; r["B2_control_drop10"] = dict(days=len(c), flips=int((c.td != c.home_td).sum()), pct=pc((c.td != c.home_td).sum(), len(c)), emit_lost=int(c.emit_lost.sum()), home_emitted=int(c.home_emit.sum()))
    r["B2_strategy_block_same_object"] = int(g.strat_obj_same.sum()); r["a11_same_hits"] = [int(w[w.k == w.home].a11_same_hits.sum()), int((w.k == w.home).sum())]; r["refire_on"] = int(w[w.k == w.home].refire.sum())
    # B3
    n = len(G); o = {}
    for a in OTH: o[a] = dict(evaluated=int(G[a].sum()), lost_vs_gen=int((G.gen & ~G[a]).sum()), won_vs_gen=int((~G.gen & G[a]).sum()), d_pts=round(100 * (G[a].mean() - G.gen.mean()), 2))
    r["B3_G"] = dict(days=n, td=int(G.td.sum()), evaluated_own=int(G.gen.sum()), td_lost_own=int((G.td & ~G.gen).sum()), per_swap=o, mean_d_pts=round(float(np.mean([100 * (G[a].mean() - G.gen.mean()) for a in OTH])), 3), min_d=min(v["d_pts"] for v in o.values()), max_d=max(v["d_pts"] for v in o.values()), lost_days=G[G.td & ~G.gen][["date", "setup"]].to_dict("records"))
    x = G.assign(m=G[OTH].astype(float).mean(axis=1) - G.gen.astype(float)); e = x.groupby("date").m.agg(["sum", "size"]); rg = np.random.default_rng(13); i = rg.integers(0, len(e), (5000, len(e))); e1 = x.groupby("setup").m.agg(["sum", "size"]); j = rg.integers(0, len(e1), (5000, len(e1)))
    r["B3_G"]["mean_d_ci_session"] = [round(100 * float(v), 2) for v in np.percentile(e["sum"].to_numpy()[i].sum(1) / e["size"].to_numpy()[i].sum(1), [2.5, 97.5])]; r["B3_G"]["mean_d_ci_setup"] = [round(100 * float(v), 2) for v in np.percentile(e1["sum"].to_numpy()[j].sum(1) / e1["size"].to_numpy()[j].sum(1), [2.5, 97.5])]
    sess = pd.DataFrame({"gen_lost": G[G.td & ~G.gen].groupby("date").size(), **{a: G[G.td & ~G[a]].groupby("date").size() for a in OTH}}).reindex(sorted(G.date.unique())).fillna(0); sess["excess"] = sess.gen_lost - sess[OTH].mean(axis=1); r["B3_G"]["per_session_lost"] = json.loads(sess.round(3).to_json(orient="index")); r["B3_G"]["worst_session_excess"] = [sess.excess.idxmax(), round(float(sess.excess.max()), 3)]
    r["B3_G_control_cut11"] = dict(evaluated=int(G["gen~cut11"].sum()), days_changed=int((G.gen != G["gen~cut11"]).sum()), d_pts=round(100 * (G["gen~cut11"].mean() - G.gen.mean()), 2))
    r["B3_O"] = dict(days=len(Q), td=int(Q.td.sum()), evaluated_own=int(Q.own.sum()), evaluated_gen_polls=int(Q.gen.sum()), lost_with_gen=int((Q.own & ~Q.gen).sum()), won_with_gen=int((~Q.own & Q.gen).sum()), net_pts=round(100 * (Q.gen.mean() - Q.own.mean()), 2), by_home={a: dict(days=len(v), td=int(v.td.sum()), own=int(v.own.sum()), gen=int(v.gen.sum())) for a, v in Q.groupby("home")})
    r["B3_common_polls_gap"] = {"own": round(100 * (G.own.mean() - Q.own.mean()), 2), "no poll filter": round(100 * (G.td.mean() - Q.td.mean()), 2), **{a: round(100 * (G[a].mean() - Q[a].mean()), 2) for a in ACC}}
    r["matrix_days_evaluated"] = {h: {a: [int(v[a].sum()), len(v)] for a in ["td"] + ACC} for h, v in k.groupby("home")}
    # item 11
    m = H[H.date <= last].merge(k[K + ["G", "min_adv"]], on=K); m["own"] = [getattr(z, z.home) for z in m.itertuples()]; m["never"] = ~m.own.astype(bool); m["tier"] = pd.cut(m.min_adv, [-1, 2e7 - 1, 2e8, 1e15], labels=["<20M", "20-200M", ">200M"]).astype(str)
    f = lambda z: {q: [int(v.never.sum()), len(v), pc(v.never.sum(), len(v))] for q, v in (("G", z[z.G]), ("O", z[~z.G]))}; I = f(m); d = m[m.G].never.mean() - m[~m.G].never.mean()
    r["item11"] = dict(all=I, diff_pts=round(100 * d, 2), ci_session=boot(m, "never", "date"), ci_setup=boot(m, "never", "setup"), by_min_adv={t: f(z) for t, z in m.groupby("tier")}, G_hits_never_under_each_poll={a: [int((~m[m.G][a].astype(bool)).sum()), int(m.G.sum())] for a in ACC}, hits_status_differs_from_gen={a: int((m[m.G][a] != m[m.G].gen).sum()) for a in OTH}, O_hits_never_under_gen_polls=[int((~m[~m.G].gen.astype(bool)).sum()), int((~m.G).sum())], causes_G=m[m.G & m.never].cause.value_counts().to_dict(), causes_O=m[~m.G & m.never].cause.value_counts().to_dict(), hits_on_names_not_polled_by_k={a: int((~m[m.G]["in_" + a]).sum()) for a in ACC}, a11_rule_differs=int((m.ok.astype(bool) != m.own.astype(bool)).sum()))
    r["item11"]["by_home"] = {a: [int(v.never.sum()), len(v), pc(v.never.sum(), len(v))] for a, v in m.groupby("home")}
    m["nadv"] = pd.cut([ADV[(a, b)] for a, b in zip(m.date, m.symbol)], [-1, 2e7, 2e8, 1e15], labels=["<20M", "20-200M", ">200M"]).astype(str); r["item11"]["by_name_adv_added"] = {t: f(z) for t, z in m.groupby("nadv")}
    lone = m.groupby(K).size(); r["one_trigger_days"] = {q: int((lone.reindex(pd.MultiIndex.from_frame(v[v.td][K])) == 1).sum()) for q, v in (("G", G), ("O", Q))}
    lv = k.merge(LS, on=K); r["evaluated_vs_live_signal_day"] = {q: dict(both=int((v.own & v.live_sd).sum()), live_only=int((~v.own & v.live_sd).sum()), evaluated_only=int((v.own & ~v.live_sd).sum()), neither=int((~v.own & ~v.live_sd).sum())) for q, v in (("G", lv[lv.G]), ("O", lv[~lv.G]))}; r["O_td_lost_own"] = Q[Q.td & ~Q.own][K].to_dict("records")
    w3 = [(a, dt, su) for a in OTH for dt, su in G[G.gen & ~G[a]][["date", "setup"]].to_numpy()]; r["B3_G"]["days_lost_under_others"] = w3
    r["min_adv_mix_days"] = {q: pd.cut(v.min_adv, [-1, 2e7 - 1, 2e8, 1e15], labels=["<20M", "20-200M", ">200M"]).value_counts().to_dict() for q, v in (("G", G), ("O", Q))}
    return r
out = dict(label="Offline recompute (B3 on Live poll logs). Educational only — not financial advice", configs=2, seats=dict(gen_setups_all_lab=bool((W.home_td.notna()).all()), rows=len(key)), main=pop("main", "2026-12-22"), second=pop("second", "2026-12-24"), main_nt_kept=pop("m", "2026-12-22", "keep"))
I = {Path(f).stem[-10:]: json.load(open(f)) for f in sorted(glob.glob(str(O / "inputs_*.json")))}; P = {Path(f).stem[-10:]: json.load(open(f)) for f in sorted(glob.glob(str(O / "pollmeta_*.json")))}
out["inputs_diff_vs_gen"] = {d: {a: dict(polled_only_here=v["poll_only_here"], polled_gen_only=v["gen_only"], tradable_only_here=v["trad_only_here"], tradable_gen_only=v["trad_gen_only"], earnings_names_differ=v["earn_diff"], breadth_max_diff=v["breadth_max_diff"]) for a, v in x.items() if a != "gen" and (v["poll_only_here"] or v["gen_only"] or v["trad_only_here"] or v["trad_gen_only"] or v["earn_diff"])} for d, x in I.items()}
out["inputs_sizes"] = {d: {a: [v["polled"], v["tradable"]] for a, v in x.items()} for d, x in I.items()}; out["blocks_same"] = {k: [sum(v[k] for x in I.values() for v in x.values()), sum(len(x) for x in I.values())] for k in ("same_universe_block", "same_exits")}; out["lab_live"] = {a: sorted({json.dumps(x[a]["lab_live"]) for x in I.values()}) for a in ACC}
M = pd.DataFrame([dict(date=d, account=a, **v) for d, x in P.items() for a, v in x.items()]); M15 = M[M.date <= "2026-12-22"]; out["poll_differences_mean_15_sessions"] = json.loads(M15.groupby("account")[["files", "polls", "stale", "minutes_covered", "minutes_not_in_gen", "gen_minutes_missing", "decision_minutes_missing", "median_second", "median_abs_sec_vs_gen", "late_names_per_poll", "late_overlap_vs_gen", "late_diff_names_per_minute"]].mean().round(3).to_json(orient="index")); out["no_poll_log"] = M[M.polls == 0][["date", "account"]].to_dict("records")
import gzip
def put(df, p):
    h = "# Offline recompute. Educational only - not financial advice. Read with comment='#'.\n" + df.to_csv(index=False); (gzip.open if str(p).endswith("gz") else open)(p, "wt").write(h)
put(key.drop(columns=["td_nt0"]), HERE / "poll_matrix.csv.gz"); put(M, HERE / "poll_differences.csv"); put(W[(W.k != W.home) & ((W.names_changed > 0) | W.ctx_changed | (W.earn_changed > 0))], HERE / "account_swap_changed.csv.gz")
json.dump(out, open(HERE / "results.json", "w"), indent=1, default=str)
