"""A13 T4: B4 capture (+ item 11), S2 leavers, S3 movers before/after, S5 signal-day to active-day. Educational only — not financial advice.
Live = seat table, signals; Offline recompute = S/t1 hits, S/t2 tracer. No R is read anywhere. usage: movers.py -> results.json + csv tables here."""
import json, os, sys; from pathlib import Path; import numpy as np, pandas as pd
S = Path(os.environ.get("A11_S", "/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad")); sys.path.insert(0, str(S)); HERE = Path(__file__).resolve().parent
from pop import d as POP
K = ["date", "account", "setup"]; out = {"note": "Educational only — not financial advice", "configs": {"planned": ["B4", "S2", "S3", "S5"], "added": []}}; pc = lambda x: round(100 * float(x), 2)
POP = POP[POP.gen].copy(); POP["G"] = POP.account.eq("gen"); POP["sd"] = ~POP.nosig; POP["act"] = POP.trades > 0
DAYS = sorted(POP.date.unique()); H = pd.concat([pd.read_parquet(S / f"t1/hits_{d}.parquet") for d in DAYS]); Q = pd.concat([pd.read_parquet(S / f"t1/stats_{d}.parquet") for d in DAYS])
td = set(map(tuple, H[H.emit][K].drop_duplicates().to_numpy())); POP["td"] = [tuple(x) in td for x in POP[K].to_numpy()]
Q["cls"] = Q.cls.fillna("").astype(str); q = Q[K + ["cls", "nan_open", "gate_nan_bars", "n_hits"]]; POP = POP.merge(q, on=K, how="left", validate="one_to_one"); assert POP.cls.notna().all()
POP["nt"] = ~POP.td & ((POP.cls.str.contains("NOT TESTED")) | (POP.nan_open.fillna(0) > 0) | (POP.gate_nan_bars.fillna(0) > 0)); POP["closed"] = POP.cls.str[0] == "0"
def diff_ci(x, num, den, n=5000, seed=13):
    """share(num|den) in G minus O; bootstrap over sessions (both groups together) and over setups within group; the wider/worse limits reported."""
    x = x[x[den]] if den else x; x = x.assign(y=x[num].astype(float)); f = lambda z: (int(z.y.sum()), len(z)); g, o = f(x[x.G]), f(x[~x.G]); r = np.random.default_rng(seed)
    t = x.groupby(["date", "G"]).y.agg(["sum", "size"]).unstack(fill_value=0); a = t.to_numpy(float); c = list(t.columns); ix = [c.index(k) for k in [("sum", True), ("size", True), ("sum", False), ("size", False)]]
    s = a[r.integers(0, len(a), (n, len(a)))].sum(1)[:, ix]; ses = 100 * (s[:, 0] / s[:, 1] - s[:, 2] / s[:, 3]); p = []
    for v in (True, False):
        z = x[x.G == v].groupby("setup").y.agg(["sum", "size"]).to_numpy(float); w = z[r.integers(0, len(z), (n, len(z)))].sum(1); p.append(w[:, 0] / w[:, 1])
    st = 100 * (p[0] - p[1]); a, b = np.nanpercentile(ses, [2.5, 97.5]).round(2).tolist(), np.nanpercentile(st, [2.5, 97.5]).round(2).tolist()
    return dict(G=g, G_pct=pc(g[0] / g[1]), O=o, O_pct=pc(o[0] / o[1]), diff=round(100 * (g[0] / g[1] - o[0] / o[1]), 2), ci_session=a, ci_setup=b, worst=[min(a[0], b[0]), max(a[1], b[1])])
def rate(x, c): return [int(x[c].sum()), len(x), pc(x[c].mean()) if len(x) else None]
# ---------- B4
T = POP.assign(cap=POP.sd); two = POP[POP.date <= "2026-12-22"].groupby("setup").G.nunique(); two = list(two[two > 1].index)
def b4(x):
    y = x[~x.nt]; r = dict(capture=diff_ci(y.assign(cap=y.sd), "cap", "td"), live_gap=diff_ci(x, "sd", None), offline_gap=diff_ci(y, "td", None), nt={g: [int(z.nt.sum()), len(z)] for g, z in (("G", x[x.G]), ("O", x[~x.G]))}, sd_without_td={g: [int((z.sd & ~z.td).sum()), int(z.sd.sum())] for g, z in (("G", x[x.G]), ("O", x[~x.G]))})
    r["live_gap_tested"] = diff_ci(y, "sd", None)["diff"]; r["b5_ratio"] = round(100 * r["offline_gap"]["diff"] / r["live_gap_tested"], 1); r["b5_absdiff"] = round(abs(r["live_gap_tested"] - r["offline_gap"]["diff"]), 2)
    for k, v in (("nt_as_td", True), ("nt_as_not_td", False)):
        z = x.assign(td=np.where(x.nt, v, x.td).astype(bool), cap=x.sd); r[k] = diff_ci(z, "cap", "td")
    return r
M = POP[POP.date <= "2026-12-22"]; L = POP[~POP.closed]
out["B4"] = dict(main=b4(M), to_1224=b4(L), dropped_closed_1224=[int((POP.closed & POP.G).sum()), int((POP.closed & ~POP.G).sum())], without_1202=b4(M[M.date > "2026-12-02"]), without_both_group_setups=b4(M[~M.setup.isin(two)]), both_group_setups=two)
lost = M[M.td & ~M.sd]; lost[K + ["G"]].to_csv(HERE / "b4_lost_days.csv", index=False); out["B4"]["lost_days"] = lost[K].assign(setup=lost.setup.str[:13]).to_numpy().tolist()
# item 11: never-evaluated share of emitted hits, GEN seats
X = pd.concat([pd.read_parquet(S / f"t2/traced_{d}.parquet") for d in DAYS]); X = X[X.emit].merge(POP[K + ["G", "b"]], on=K); X["lost"] = ~X.ok.astype(bool); X["adv"] = [float(b.get("min_adv") or 0) for b in X.b]; X["band"] = pd.cut(X.adv, [-1, 20e6 - 1, 200e6, 1e15], labels=["<20M", "20-200M", ">200M"]).astype(str)
i11 = lambda x: diff_ci(x, "lost", None); m = X[X.date <= "2026-12-22"]
out["item11"] = dict(main=i11(m), to_1224=i11(X), by_adv={b: (i11(z) if z.G.nunique() == 2 else {g: rate(z[z.G == v], "lost") for g, v in (("G", True), ("O", False))}) for b, z in m.groupby("band")}, causes={g: m[(m.G == v) & m.lost].cause.value_counts().to_dict() for g, v in (("G", True), ("O", False))})
m2 = X[X.date <= "2026-12-22"].groupby(K).agg(G=("G", "first"), n=("lost", "size"), all_lost=("lost", "all")).reset_index(); out["item11"]["setup_days_all_hits_never_evaluated"] = {g: [int(m2[m2.G == v].all_lost.sum()), int((m2.G == v).sum())] for g, v in (("G", True), ("O", False))}
# ---------- seats since 10-19
A = pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/setup_sessions.csv.gz"); A = A[(A.seated == 1) & (A.seat_inferred == 0) & A.setup.str.startswith("GEN-")].copy(); A["sd"] = (A.signals > 0) | (A.trades > 0); A["act"] = A.trades > 0; assert not A.duplicated(["date", "setup"]).any()
D = sorted(A.date.unique()); HM = A.pivot(index="setup", columns="date", values="account")
W = []      # every departure from gen
for s, r in HM.iterrows():
    for i in range(1, len(D)):
        if r[D[i - 1]] == "gen" and r[D[i]] != "gen": W.append((D[i], s, r[D[i]] if isinstance(r[D[i]], str) else "off"))
W = pd.DataFrame(W, columns=["date", "setup", "to"]); out["S2"] = dict(departures={d: z.to.value_counts().to_dict() for d, z in W.groupby("date")}); rows = []
for w in W.itertuples():
    pre = [d for d in D if d < w.date][-10:]; g = A[(A.account == "gen") & A.date.isin(pre)]; me = g[g.setup == w.setup]; stay = g[g.setup.isin(HM.index[HM[w.date] == "gen"]) & g.date.isin(me.date)]
    rows.append(dict(date=w.date, setup=w.setup, to=w.to, sd=int(me.sd.sum()), seats=len(me), sd_pct=pc(me.sd.mean()), stayers_sd_pct_same_sessions=pc(stay.sd.mean()), stayers=stay.setup.nunique()))
R = pd.DataFrame(rows); R.to_csv(HERE / "s2_departures.csv", index=False); out["S2"]["other_departures"] = [{**r, "setup": r["setup"][:13]} for r in rows if r["date"] != "2026-11-16"]
R["kind"] = np.where(R.to.isin(["graveyard", "off"]), "graveyard/off", "testing"); out["S2"]["by_kind_excluding_1116"] = {f"{d} {k}": dict(n=len(z), leavers=pc(z.sd_pct.mean() / 100), stayers=pc(z.stayers_sd_pct_same_sessions.mean() / 100)) for (d, k), z in R[R.date != "2026-11-16"].groupby(["date", "kind"])}
led = next(r for r in map(json.loads, open("/home/user/MCF/research/ledger.jsonl")) if r["id"] == "2026-11-16-rot1-arena-block1"); spot = set(led["metrics_at_approval"]["spotlight"]); mv = {str(x).split(": ")[0] for x in led["moves"]}
bef = [d for d in D if "2026-11-02" <= d <= "2026-11-13"]; aft = [d for d in D if "2026-11-16" <= d <= "2026-11-30"]; g = A[(A.account == "gen") & A.date.isin(bef)]; here = HM.index[HM["2026-11-13"] == "gen"]; g = g[g.setup.isin(here)]
p = g.groupby("setup").agg(sd=("sd", "mean"), n=("sd", "size"), act=("act", "mean"), sig=("signals", "mean")); p["left"] = [HM.loc[s, "2026-11-16"] != "gen" for s in p.index]; assert set(p.index[p.left]) == mv, (set(p.index[p.left]) ^ mv)
p["spot"] = p.index.isin(spot); later = set(W[(W.date > "2026-11-16") & W.to.isin(["graveyard", "off"])].setup); back = [s for s in p.index if HM.loc[s, "2026-12-02"] == "gen"]; p["in_gen_1202"] = p.index.isin(back)
def perm(p, a, b, c="sd", n=10000, seed=13):
    x = np.r_[p[c][a], p[c][b]]; k = int(a.sum()); ob = x[:k].mean() - x[k:].mean(); r = np.random.default_rng(seed); z = np.array([(lambda y: y[:k].mean() - y[k:].mean())(r.permutation(x)) for _ in range(n)])
    return dict(n=[k, int(b.sum())], leavers=pc(x[:k].mean()), stayers=pc(x[k:].mean()), diff=round(100 * ob, 2), p_two_sided=round(float((1 + (abs(z) >= abs(ob) - 1e-12).sum()) / (n + 1)), 4))
W16 = dict(sessions=bef, all=perm(p, p.left, ~p.left), spotlight_vs_stayers=perm(p, p.left & p.spot, ~p.left), rebalance_vs_stayers=perm(p, p.left & ~p.spot, ~p.left), all_active_days=perm(p, p.left, ~p.left, "act"))
sg, so = p[~p.left], p[p.left]; W16["pooled_days"] = {k: rate(g[g.setup.isin(z.index)], "sd") for k, z in (("leavers", so), ("spotlight", so[so.spot]), ("rebalance", so[~so.spot]), ("stayers", sg), ("stayers still in gen 12-02", sg[sg.in_gen_1202]), ("stayers gone by 12-02", sg[~sg.in_gen_1202]))}
W16["equal_weight"] = {k: [len(z), pc(z.sd.mean())] for k, z in (("stayers still in gen 12-02", sg[sg.in_gen_1202]), ("stayers gone by 12-02", sg[~sg.in_gen_1202]), ("leavers seated A-H in window", so[so.index.isin(M[~M.G].setup)]), ("leavers gone (Graveyard/off)", so[~so.index.isin(M[~M.G].setup)]), ("stayers seated in gen in window", sg[sg.index.isin(M[M.G].setup)]))}; W16["note"] = "spotlight = least-traded by rule"; W16["median_signals_per_seat_day"] = dict(leavers=round(so.sig.median(), 2), stayers=round(sg.sig.median(), 2), stayers_mean=round(sg.sig.mean(), 1), leavers_mean=round(so.sig.mean(), 1)); out["S2"]["wave_1116"] = W16; p.reset_index().round(4).to_csv(HERE / "s2_wave1116.csv", index=False)
# cohorts of the window's two groups [added]
ever = set(A[A.account == "gen"].setup)
def coh(s): return "WB/PYR copy" if "-WB" in s or "-PYR" in s else ("Oct batches (in gen on 11-13)" if s in p.index else ("other Oct (left gen before 11-13)" if s in ever and (HM.loc[s, D[:20]] == "gen").any() else s.split("-")[1][:4] + " batches"))
M = M.assign(cohort=M.setup.map(coh), ever=M.setup.isin(ever)); out["cohorts_added"] = {g: {c: dict(setups=z.setup.nunique(), sd=rate(z, "sd"), act=rate(z, "act")) for c, z in M[M.G == v].groupby("cohort")} for g, v in (("G", True), ("O", False))}; out["O_split"] = {n: dict(setups=z.setup.nunique(), sd=rate(z, "sd")) for n, z in (("ever in gen", M[~M.G & M.ever]), ("never in gen", M[~M.G & ~M.ever]), ("-WB", M[~M.G & M.wb]))}; out["configs"]["added"].append("cohort table")
# ---------- S3
def s3(gy, drop=()):
    a = A if gy else A[A.account != "graveyard"]; B = a[a.date.isin(bef)].groupby("setup").sd.agg(["mean", "size"]); F = a[a.date.isin([d for d in aft if d not in drop])]; tot = {"mover": int(p.left.sum()), "stayer": int((~p.left).sum())}
    if not gy: F = F[[(x.account == "gen") != bool(p.left.get(x.setup, False)) for x in F.itertuples()]]
    F = F.groupby("setup").sd.agg(["mean", "size"]); j = B.join(F, lsuffix="_b", rsuffix="_a", how="inner").loc[lambda x: x.index.isin(p.index) & (x.size_b >= 5) & (x.size_a >= 5)]; j["mv"] = p.left.reindex(j.index).astype(bool); j["spot"] = j.index.isin(spot); j["ch"] = 100 * (j.mean_a - j.mean_b); r = np.random.default_rng(13)
    bs = lambda x, y: np.percentile([r.choice(x, len(x)).mean() - r.choice(y, len(y)).mean() for _ in range(5000)], [2.5, 97.5]).round(2).tolist(); st = j[~j.mv]; o = dict(kept={"mover": int(j.mv.sum()), "stayer": len(st)}, of=tot)
    for n, z in (("stayers", st), ("movers", j[j.mv]), ("movers spotlight", j[j.mv & j.spot]), ("movers rebalance", j[j.mv & ~j.spot])):
        o[n] = dict(n=len(z), before=pc(z.mean_b.mean()), after=pc(z.mean_a.mean()), change=round(z.ch.mean(), 2)) if len(z) else dict(n=0)
        if n != "stayers" and len(z) > 1: o[n].update(minus_stayers=round(z.ch.mean() - st.ch.mean(), 2), ci_setup=bs(z.ch.to_numpy(), st.ch.to_numpy()))
    Z = np.c_[np.ones(len(j)), j.mv, j.mean_b]; f = lambda i: np.linalg.lstsq(Z[i], j.mean_a.to_numpy()[i], rcond=None)[0][1]; idx = np.arange(len(j)); o["mover_coef_given_before_added"] = [pc(f(idx)), [pc(v) for v in np.percentile([f(r.choice(idx, len(idx))) for _ in range(3000)], [2.5, 97.5])]]; return o, j
o1, j1 = s3(False); j1.round(4).reset_index().to_csv(HERE / "s3_1116.csv", index=False); out["S3"] = dict(before=bef, after=aft, main=o1, without_1127=s3(False, ("2026-11-27",))[0], with_graveyard_seats=s3(True)[0]); out["configs"]["added"].append("S3 regression on own before-rate")
later = []
for d0 in ("2026-11-12", "2026-12-07", "2026-12-10", "2026-12-15"):
    for s in W[(W.date == d0) & ~W.to.isin(["graveyard", "off"])].setup:
        pre = [d for d in D if d < d0][-10:]; post = [d for d in D if d0 <= d <= "2026-12-22"][:10]; a = A[A.account != "graveyard"]; x = a[a.setup == s]; e = x[x.date.isin(post)]; c = [t for t in HM.index if all(HM.loc[t, d] == "gen" for d in (d0, post[-1], [d for d in D if d < d0][-1]))]; y = a[a.setup.isin(c) & (a.account == "gen")]; f = POP[(POP.setup == s) & (POP.date <= "2026-12-22")]
        later.append(dict(date=d0, setup=s[:13], before=rate(x[x.date.isin(pre)], "sd"), after=rate(e, "sd"), n_controls=len(c), controls_before=rate(y[y.date.isin(pre)], "sd")[2], controls_after=rate(y[y.date.isin(post)], "sd")[2], offline_td_before_in_window=rate(f[f.date < d0], "td") if d0 > "2026-12-02" else None, offline_td_after=rate(f[f.date >= d0], "td") if d0 > "2026-12-02" else None))
out["S3"]["other_movers"] = later
# regime line: gen-wide and arena-wide sd rate of a constant set around 11-16
con = [s for s in HM.index if (HM.loc[s, bef + aft] == "gen").all()]; out["S3"]["constant_gen_set"] = dict(n=len(con), before=rate(A[A.setup.isin(con) & A.date.isin(bef)], "sd"), after=rate(A[A.setup.isin(con) & A.date.isin(aft)], "sd"))
# ---------- S5
N = {"sig_halted": "halt", "sig_setup_daily_loss": "latch", "sig_cost_filter": "cost filter", "sig_spread": "spread", "sig_not_shortable": "borrow", "sig_submitted": "sent, no trade recorded"}; sc = [c for c in A.columns if c.startswith("sig_")]
Z = A[(A.date >= "2026-12-02") & (A.date <= "2026-12-22") & (A.account != "graveyard")].copy(); Z["G"] = Z.account.eq("gen"); assert len(Z) == 1374
def why(r):
    c = [N.get(k, k[4:]) for k in sc if r[k] > 0]; return "mixed" if len(c) > 1 else c[0]
def s5(Z):
    o = {}
    for n, v in (("G", True), ("O", False)):
        x = Z[Z.G == v]; s = x[x.sd]; na = s[~s.act].copy(); na["why"] = na.apply(why, axis=1); o[n] = dict(seats=len(x), signal_days=len(s), active_days=int(x.act.sum()), signal_pct=pc(x.sd.mean()), active_pct=pc(x.act.mean()), conversion_pct=pc(s.act.mean()), no_trade=len(na), single_reason=na.why.value_counts().to_dict(), any_row_reason={N.get(k, k[4:]): int((na[k] > 0).sum()) for k in sc if (na[k] > 0).any()}, mixed_with_halt=int(((na.why == "mixed") & (na.sig_halted > 0)).sum()))
    g, q = o["G"], o["O"]; a = g["active_pct"] - q["active_pct"]; cg, cq = g["active_days"] / g["signal_days"], q["active_days"] / q["signal_days"]; f = (g["signal_pct"] - q["signal_pct"]) * (cg + cq) / 2; o["gap"] = dict(active=round(a, 2), from_signal_days=round(f, 2), from_conversion=round(a - f, 2))
    o["per_100_seats_no_trade_by_single_reason_G_minus_O"] = {k: round(100 * (g["single_reason"].get(k, 0) / g["seats"] - q["single_reason"].get(k, 0) / q["seats"]), 2) for k in sorted(set(g["single_reason"]) | set(q["single_reason"]))}; return o
HD = ["2026-12-09", "2026-12-10", "2026-12-11", "2026-12-14", "2026-12-15"]; ci = Z.assign(cv=Z.act)
out["S5"] = dict(main=s5(Z), conversion_ci=diff_ci(ci, "cv", "sd"), active_ci=diff_ci(Z, "act", None), without_the_5_halt_dates=s5(Z[~Z.date.isin(HD)]), only_5_halt_dates=s5(Z[Z.date.isin(HD)]), conversion_ci_without_5_halt_dates=diff_ci(ci[~ci.date.isin(HD)], "cv", "sd"))
sg = pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz"); sg = sg[(sg.account == "gen")]; h = []
for d in sorted(sg[sg.bucket == "halted"].date.unique()):
    x = Z[(Z.date == d) & Z.G]; r = sg[(sg.date == d) & (sg.bucket == "halted")]; k = x.sig_halted > 0; oth = x[sc].drop(columns="sig_halted").sum(axis=1)
    h.append(dict(date=d, first_halted_row=r.ts.min()[11:], halted_rows_GEN=int(x.sig_halted.sum()), halted_rows_all_setups=len(r), seats=len(x), signal_days=int(x.sd.sum()), active=int(x.act.sum()), with_halted_row=int(k.sum()), of_those_traded_earlier=int((k & x.act).sum()), silenced_no_trade=int((k & ~x.act).sum()), silenced_only_halted_rows=int((k & ~x.act & (oth == 0)).sum())))
out["S5"]["gen_halt"] = h; out["S5"]["gen_halt_total"] = {k: sum(x[k] for x in h) for k in h[0] if k not in ("date", "first_halted_row")}
o = Z[~Z.G & (Z.sig_halted > 0)]; out["S5"]["O_halted"] = dict(seat_days=len(o), no_trade=int((~o.act).sum()), dates=o.date.value_counts().to_dict())
Z.assign(reason=[("active" if r.act else why(r) if r.sd else "no signal") for _, r in Z.iterrows()]).groupby(["account", "reason"]).size().unstack(fill_value=0).to_csv(HERE / "s5_by_account.csv")
json.dump(out, open(HERE / "results.json", "w"), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)); print(json.dumps(out, indent=None, default=lambda v: v.item() if hasattr(v, "item") else str(v)).replace('}, "', '},\n "'))
for f in HERE.glob("*.csv"):      # every file carries the notice; read these tables with comment="#"
    t = f.read_text(); f.write_text(t if t.startswith("#") else "# Educational only — not financial advice\n" + t)
