"""A5 overall skeptic: tries to break the t4 PASS. All checks are [added]. Live (paper) vs SIP tape; target run-ons = Live + 1-min counterfactual.
usage: skeptic.py datadir prefill.json   (prefill.json from prefill.py, GET only). Educational only - not financial advice."""
import sys, os, json, glob, math
import numpy as np, pandas as pd
D, PF = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); NB = 2000; rng = np.random.default_rng(5)
t = pd.read_parquet(D + "/table.parquet"); A = t[t.testing].copy(); u = A[A.usable].copy(); DAYS = sorted(A.date.unique()); G = len(DAYS)
W = np.stack([np.bincount(rng.integers(0, G, G), minlength=G) for _ in range(NB)])
def st(x, v):
    v = pd.Series(np.asarray(v, float), index=x.index); ok = v.notna(); g = pd.DataFrame(dict(a=v[ok], d=x.date[ok])).groupby("d").a.agg(["sum", "size"]).reindex(DAYS).fillna(0)
    a, n = g["sum"].to_numpy(), g["size"].to_numpy(float); m = a.sum() / n.sum(); k = (n > 0).sum(); N_ = W @ n; b = (W @ a)[N_ > 0] / N_[N_ > 0]
    se = np.sqrt(((a - m * n) ** 2).sum() * k / (k - 1)) / n.sum() if k > 1 else np.nan
    return dict(n=int(n.sum()), mean=round(m, 5), lo=round(np.quantile(b, .05), 5), hi=round(np.quantile(b, .95), 5), t=round(m / se, 2) if se else None)
CE = [("account", v) for v in ("H", "G", "A", "B", "C", "D", "E", "F", "Gen")] + [("size_cell", v) for v in ("1_2", "3_9", "10_49", "50p")] + [("time_cell", v) for v in ("before1030", "1030_1200", "1200_1400", "1400_1545", "after1545")]
def cells(x, v):
    """pooled + letter verdict with the 18 testing cells"""
    v = pd.Series(np.asarray(v, float), index=x.index); p = st(x, v); c = {f"{a}:{k}": st(x[x[a] == k], v[x[a] == k]) for a, k in CE}
    low = min(c, key=lambda k: c[k]["mean"]); bad = [k for k, z in c.items() if z["mean"] < 0 and (z["hi"] < 0 or z["mean"] < -.01)]   # screen, stricter than Holm
    return p | dict(lowest=low, lowest_mean=c[low]["mean"], lowest_lo=c[low]["lo"], n_neg=sum(z["mean"] < 0 for z in c.values()), flagged=bad)
R = {}
ev = {}
for f in sorted(glob.glob(D + "/ev/*.jsonl")):
    for l in open(f): e = json.loads(l); ev[(e["acct"], e["id"])] = e
E = [ev.get(k, {}) for k in zip(u.acct, u.id)]; s = u.side.to_numpy(); rk = u.risk_ps.to_numpy(); mk = u.exit_kind.isin(["flatten", "timestop", "spy_exit"]).to_numpy(); isst = (u.exit_kind == "stop").to_numpy(); tg = (u.exit_kind == "target").to_numpy()
def Q(k, l, i): return np.array([((e.get(k) or {}).get("q") or {}).get(l, [np.nan] * 5)[i] for e in E], float)
LAT = ["0", "0.1", "0.25", "0.5", "1", "2"]
far = lambda k, l: np.where(s > 0, Q(k, l, 2), Q(k, l, 1)); near = lambda k, l: np.where(s > 0, Q(k, l, 1), Q(k, l, 2))
eq = lambda a, b: float(np.nanmean(np.abs(a - b) < 1e-3))
en, ex = u.entry.to_numpy(), u.exit.to_numpy()
# 1 whose quote does paper copy? exact match rate by clock; + cost = paper better than that quote
R["match_entry"] = {f"{k}+{l}": dict(match=eq(en, far(k, l)), addon=st(u, s * (far(k, l) - en) / rk)) for k in ("ent_sub", "ent_fill") for l in LAT}
R["match_exit"] = {f"fill+{l}": {nm: dict(match=eq(ex[z], near("ex_fill", l)[z]), addon=st(u[z], (s * (ex - near("ex_fill", l)) / rk)[z])) for nm, z in (("market", mk), ("stop", isst))} for l in LAT}
# placebo A: pure tape drift with no paper fill in it
R["drift_no_paper"] = {"entry fill 0->1s": st(u, s * (far("ent_fill", "1") - far("ent_fill", "0")) / rk), "entry fill 0->2s": st(u, s * (far("ent_fill", "2") - far("ent_fill", "0")) / rk),
    "entry submit 0->2s": st(u, s * (far("ent_sub", "2") - far("ent_sub", "0")) / rk), "market exit fill 0->2s": st(u[mk], (s * (near("ex_fill", "0") - near("ex_fill", "2")) / rk)[mk]),
    "stop exit fill 0->2s": st(u[isst], (s * (near("ex_fill", "0") - near("ex_fill", "2")) / rk)[isst])}
# 1b only entries where the tape quote moved between submit+0.25 s and the fill: the only informative ones
mv = np.abs(far("ent_sub", "0.25") - far("ent_fill", "0")) > 1e-3; a025 = s * (far("ent_sub", "0.25") - en) / rk
R["entry_quote_moved"] = dict(share=float(mv.mean()), addon=st(u[mv], a025[mv]), match_fill_quote=eq(en[mv], far("ent_fill", "0")[mv]), match_submit_quote=eq(en[mv], far("ent_sub", "0.25")[mv]))
# 1c market exits: quote 2 / 1.5 / 1 / 0 s BEFORE the paper fill (new pull, 1,500 random lots)
P = {(p["acct"], p["id"]): p for p in json.load(open(PF)) if "err" not in p}; x = u[[k in P for k in zip(u.acct, u.id)]]; px = {}
for l in LAT: px[l] = np.array([(P[k]["q"].get(l) or [np.nan] * 5)[1 if sd > 0 else 2] for k, sd in zip(zip(x.acct, x.id), x.side)], float)
R["market_exit_prefill"] = {f"fill-{2 - float(l):g}s": dict(match=eq(x.exit.to_numpy(), px[l]), addon=st(x, x.side * (x.exit - px[l]) / x.risk_ps), M_exit=st(x, (x.lr8_market_ps - x.side * (x.exit - px[l])) / x.risk_ps)) for l in LAT}
# 2 what the test could detect: null (tape = paper) and positive control (as if paper had filled at mid)
hs = u.spread_ps.to_numpy() / 2; hx = (Q("ex_fill", "0", 2) - Q("ex_fill", "0", 1)) / 2; legs = hs + np.where(tg, 0, hx)
R["null_tape_equals_paper"] = cells(u, u.lr8_exfee_r); R["control_paper_at_mid"] = cells(u, u.M - legs / rk)
kk = np.linspace(0, 1, 401); mm = u.M.mean(); hh = np.nanmean(2 * legs / rk); R["breakeven_share_of_quoted_spread"] = dict(k=mm / hh, spread_r_per_lot=hh)
wbe = {}
for a, k in CE:
    z = (u[a] == k).to_numpy(); wbe[f"{a}:{k}"] = float(u.M[z].mean() / np.nanmean((2 * legs / rk)[z]))
R["breakeven_share_by_cell"] = wbe
for f in (.1, .25): R[f"stress_extra_{f}_spread_per_market_order"] = cells(u, u.M - np.nan_to_num(f * 2 * legs / rk))
# 2b depth: shares above the displayed size pay one extra full spread (same-minute orders added up)
fe = np.clip(1 - u.ent_disp_size / u.ent_agg_shares, 0, 1); fx = np.where(tg, 0, np.clip(1 - u.ex_disp_size / u.ex_agg_shares, 0, 1)); fx = np.nan_to_num(fx)
R["stress_depth"] = cells(u, u.M - (fe * 2 * hs + fx * 2 * np.nan_to_num(hx)) / rk)
# 3 target through-rule ladder on all single-part targets, no-print lots decided by bars
BAR = {}
T = A[(A.exit_kind == "target") & ~A.multi_part].copy(); need = set(zip(T.date, T.symbol))
for d in DAYS:
    for dr in ("bars_extra", "bars"):
        fn = f"{D}/{dr}/{d}.parquet"
        if not os.path.exists(fn): continue
        b = pd.read_parquet(fn); b = b[b.symbol.isin({y for dd, y in need if dd == d})]
        if not len(b): continue
        k = pd.to_datetime(b.t, utc=True).dt.tz_convert("America/New_York"); b = b.assign(m=(k.dt.hour * 60 + k.dt.minute).to_numpy()); b = b[(b.m >= 570) & (b.m < (775 if d == "2026-11-27" else 955))].sort_values(["symbol", "m"])
        for y, g in b.groupby("symbol"): BAR[(d, y)] = tuple(g[c].to_numpy() for c in "mohlc")
def ladder(need_ps, use_print=True):
    add, nf = [], []
    for r in T.itertuples():
        sd = r.side; lim = r.tgt_limit; thr = need_ps(r) - 1e-6; bp = (ev.get((r.acct, r.id)) or {}).get("best_print")
        base = sd * (r.exit - lim)
        if use_print and bp is not None and sd * (bp - lim) >= thr: add.append(base); nf.append(0); continue
        b = BAR.get((r.date, r.symbol))
        if b is None: add.append(np.nan); nf.append(np.nan); continue
        m, o, h, l, c = b; i = np.flatnonzero(m > r.exit_min); g = np.flatnonzero(sd * ((h if sd > 0 else l)[i] - lim) >= thr); q = np.flatnonzero(sd * ((l if sd > 0 else h)[i] - r.stop) <= 1e-9)
        gi, qi = (g[0] if len(g) else 9999), (q[0] if len(q) else 9999)
        if gi < qi: add.append(base); nf.append(0); continue
        if qi < 9999: p = min(r.stop, o[i[qi]]) if sd > 0 else max(r.stop, o[i[qi]]); ch = max(.02, 4e-4 * p)
        else:
            j = i if len(i) else np.flatnonzero(m <= r.exit_min)
            if not len(j): add.append(np.nan); nf.append(np.nan); continue
            p = c[j[-1]]; ch = max(.01, 1e-4 * p)
        add.append(sd * (r.exit - p) + ch); nf.append(1)
    return np.array(add), np.array(nf)
allT = A[(A.usable) | A.index.isin(T.index)].copy(); base = (T.side * (T.exit - T.tgt_limit)).to_numpy(); R["target_ladder"] = {}
RULE = {"touch (0c)": (lambda r: 0., True), "1c": (lambda r: .01, True), "2c or 0.03%": (lambda r: max(.02, 3e-4 * r.tgt_limit), True), "5c": (lambda r: .05, True), "one entry spread": (lambda r: max(.01, r.spread_ps), True), "1c, later full bars only": (lambda r: .01, False)}
for nme, (f, up) in RULE.items():
    ad, nf = ladder(f, up); MT = (T.lr8_exfee_r - (T.tape_entry_ps_l025 + ad) / T.risk_ps); v = allT.M.copy(); v.loc[T.index] = MT; z = v.notna()
    R["target_ladder"][nme] = dict(unfilled=int(np.nansum(nf)), n=int((~np.isnan(ad)).sum()), cost_per_target=st(T, (ad - base) / T.risk_ps), target_lot_M=st(T, MT), pooled=cells(allT[z], v[z]))
    if nme in ("1c", "2c or 0.03%"): allT["v_" + nme[:2].strip()] = v
# 4 concentration
R["loo_account"] = {a: st(u[u.account != a], u.M[u.account != a]) for a in sorted(u.account.unique())}
ds = u.groupby("date").M.sum(); top = list(ds.sort_values().index[::-1]); R["drop_top5_days"] = [top[:5], st(u[~u.date.isin(top[:5])], u.M[~u.date.isin(top[:5])])]
z = (u.account != "Gen") & ~u.date.isin(top[:2]); R["drop_gen_and_top2_days"] = st(u[z], u.M[z]); lo, hi = u.M.quantile([.01, .99]); R["winsor_1_99"] = st(u, u.M.clip(lo, hi))
R["risk_cells"] = {str(k): st(g, g.M) for k, g in u.groupby(pd.qcut(u.risk_ps / u.entry * 1e4, 5))}; R["price_cells"] = {k: st(g, g.M) | dict(lr8=g.lr8_exfee_r.mean(), lr8_stop_leg=g.M_exit[g.exit_kind == "stop"].mean()) for k, g in u.groupby("price_cell")}
# 5 excluded lots: how bad must they be to break the pooled number?
xx = A[~A.usable]; R["excluded"] = dict(by=xx.excl.value_counts().to_dict(), M_each_needed_to_zero_pooled=float(-u.M.sum() / len(xx)))
# 6 everything against us at once (2 s latency, 2c target rule, missed stops, 1.2 bp borrow, depth)
v = allT["v_2c"] - (allT.M - allT.M_l2).fillna(0) - (allT.M - allT.M_msstop).fillna(0) - np.where(allT.side < 0, 1.2e-4 * allT.entry / allT.risk_ps, 0)
v = v - (((fe * 2 * hs + fx * 2 * np.nan_to_num(hx)) / rk).reindex(allT.index).fillna(0)); z = v.notna(); R["stack_all"] = cells(allT[z], v[z])
q10 = pd.Series(np.nan_to_num(.1 * 2 * legs / rk), index=u.index).reindex(allT.index).fillna(0); R["stack_all_plus_10pct_spread"] = cells(allT[z], (v - q10)[z])
json.dump(R, open(HERE + "/results.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
