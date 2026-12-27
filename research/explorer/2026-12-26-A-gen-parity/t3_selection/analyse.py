"""A13 T3: B5, S1, S4 and the chance test of the gap. Reads S/t1 (own inputs), S/t3 (panel.py). Educational only — not financial advice.
G = GEN seats in the Setup Generator account, O = GEN seats in Testing A-H. sd = Live signal-day, td = Offline recompute trigger-day."""
import sys, json, re; from pathlib import Path; import numpy as np, pandas as pd
S = Path("/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"); sys.path.insert(0, str(S)); HERE = Path(__file__).resolve().parent
from pop import d as POP
from math import log
ND = 5000; SEED = 13; DAYS = sorted(POP.date.unique()); DEAD = ("GEN-261220-02-", "GEN-261221-08-", "GEN-261221-14-", "GEN-261221-18-")
def is_dead(s): return s.startswith(DEAD) or (s.startswith("GEN-261022-05-") and s.endswith("-WB2"))
def load(pre, suf):
    st = pd.concat([pd.read_parquet(S / f"{pre}/stats{suf}{d}.parquet") for d in DAYS], ignore_index=True); h = pd.concat([pd.read_parquet(S / f"{pre}/hits{suf}{d}.parquet") for d in DAYS], ignore_index=True)
    k = ["date", "account", "setup"]; em = set(map(tuple, h.loc[h.emit.astype(bool), k].to_numpy())); st["td"] = [tuple(x) in em for x in st[k].to_numpy()]
    c = st.cls.astype(str); st["nt"] = c.str.contains("NOT TESTED") | ((st.nan_open.fillna(0) > 0) & c.str[0].isin(["2", "3", "4"])); st["c0"] = c.str[0].eq("0"); st["gate_on"] = np.where(st.n_market.fillna(0) > 0, st.bars_gate_on > 0, True)
    st["gate_share"] = np.where(st.n_market.fillna(0) > 0, st.bars_gate_on / st.bars.replace(0, np.nan), 1.0); return st
own = load("t1", "_"); own = own[own.setup.str.startswith("GEN-")]; PH = load("t3", "_primary_"); PE = load("t3", "_testinge_")
ui = pd.concat([pd.read_parquet(S / f"t1/hitsunk_{d}.parquet") for d in DAYS]); ui = set(map(tuple, ui.loc[ui.emit.astype(bool), ["date", "account", "setup"]].to_numpy()))
M = POP[POP.gen].copy(); M["g"] = M.account.eq("gen"); M["sd"] = ~M.nosig; M = M.merge(own[["date", "account", "setup", "td", "nt", "c0", "gate_on"]], on=["date", "account", "setup"], validate="1:1", how="left"); assert M.td.notna().all()
for n, P in (("H", PH), ("E", PE)): M = M.merge(P[["date", "setup", "td", "nt"]].rename(columns={"td": "td" + n, "nt": "nt" + n}), on=["date", "setup"], how="left", validate="m:1")
M["unk"] = [tuple(x) in ui for x in M[["date", "account", "setup"]].to_numpy()]
main = M[M.date <= "2026-12-22"].reset_index(drop=True); sec = M[~((M.date == "2026-12-24") & M.c0)].reset_index(drop=True)
R = {"note": "Educational only — not financial advice", "labels": "sd = Live; td = Offline recompute"}
f = lambda x, n=2: round(float(x), n); pct = lambda a: [f(v) for v in np.percentile(a, [2.5, 97.5])]
def gap(x, c): return 100 * (x.loc[x.g, c].mean() - x.loc[~x.g, c].mean())
def frac(x, c): return {k: [int(x.loc[m, c].sum()), int(m.sum()), f(100 * x.loc[m, c].mean())] for k, m in (("G", x.g), ("O", ~x.g))}
class Boot:
    """Draws of cluster weights. session: both groups together. setup: within group."""
    def __init__(s, x, by, seed=SEED):
        r = np.random.default_rng(seed); s.x = x; g = x.g.to_numpy()
        if by == "session": c, u = pd.factorize(x.date); W = np.stack([np.bincount(r.integers(0, len(u), len(u)), minlength=len(u)) for _ in range(ND)]); s.day = W; s.days = list(u); s.w = W[:, c]
        else:
            s.w = np.zeros((ND, len(x)), int)
            for v in (True, False): i = np.flatnonzero(g == v); c, u = pd.factorize(x.setup.to_numpy()[i]); W = np.stack([np.bincount(r.integers(0, len(u), len(u)), minlength=len(u)) for _ in range(ND)]); s.w[:, i] = W[:, c]
        s.g = g
    def gap(s, y):
        y = np.asarray(y, float); G, O = s.w[:, s.g], s.w[:, ~s.g]
        if y.ndim == 1: return 100 * (G @ y[s.g] / G.sum(1) - O @ y[~s.g] / O.sum(1))
        return 100 * ((G * y[:, s.g]).sum(1) / G.sum(1) - (O * y[:, ~s.g]).sum(1) / O.sum(1))
def both(x, c):
    a = {b: Boot(x, b).gap(x[c]) for b in ("session", "setup")}; o = {b: pct(v) for b, v in a.items()}; w = max(o, key=lambda b: o[b][1] - o[b][0]); return dict(point=f(gap(x, c)), by_session=o["session"], by_setup=o["setup"], worse=w, worse_includes_0=bool(o[w][0] <= 0 <= o[w][1]), counts=frac(x, c))
# ---------- the gap itself
def eq(x, c): m = x.groupby(["g", "setup"])[c].mean(); return 100 * (m[True].mean() - m[False].mean())
def perm(x, c, n=10000, seed=SEED):
    """Shuffle account labels between setup units (a setup that sat on both sides is two units, 5 of them), statistic = pooled rate gap; second = every setup weighted equally."""
    u = x.groupby(["g", "setup"])[c].agg(["sum", "size"]).reset_index(); k = int(u.g.sum()); s, m = u["sum"].to_numpy(float), u["size"].to_numpy(float); r = np.random.default_rng(seed); t0, e0 = gap(x, c), eq(x, c); T, Q = [], []
    for _ in range(n): i = r.permutation(len(u)); a, b = i[:k], i[k:]; T.append(100 * (s[a].sum() / m[a].sum() - s[b].sum() / m[b].sum())); q = s / m; Q.append(100 * (q[a].mean() - q[b].mean()))
    T, Q = np.array(T), np.array(Q); return dict(units=[k, len(u) - k], pooled=f(t0), p_two_sided=f((1 + (abs(T) >= abs(t0) - 1e-9).sum()) / (n + 1), 4), p_lower=f((1 + (T <= t0 + 1e-9).sum()) / (n + 1), 4), chance_95=pct(T), equal_weight=f(e0), equal_weight_p=f((1 + (abs(Q) >= abs(e0) - 1e-9).sum()) / (n + 1), 4))
two = set(main.groupby("setup").g.nunique()[lambda z: z > 1].index)
L1 = {s: gap(main[main.setup != s], "sd") for s in main.setup.unique()}
R["live_gap"] = dict(main=both(main, "sd"), to_1224=both(sec, "sd"), permutation=perm(main, "sd"), leave_one_setup_out=dict(min=[min(L1, key=L1.get), f(min(L1.values()))], max=[max(L1, key=L1.get), f(max(L1.values()))]), setups=[int(main[main.g].setup.nunique()), int(main[~main.g].setup.nunique())], in_both=sorted(two),
    without_both=[f(gap(main[~main.setup.isin(two)], "sd")), perm(main[~main.setup.isin(two)], "sd")["p_two_sided"]], without_1202=f(gap(main[main.date != "2026-12-02"], "sd")), without_never_signalled=[f(gap(main[~main.setup.map(is_dead)], "sd")), int(main.setup.map(is_dead).sum())], without_WB=[f(gap(main[~main.wb], "sd")), frac(main[~main.wb], "sd")],
    offline_permutation=perm(main[~main.nt], "td"))
# ---------- B5
def b5(x):
    n = x[x.nt]; y = x[~x.nt].reset_index(drop=True); L, O = gap(y, "sd"), gap(y, "td"); o = dict(not_tested={k: int((n.g == v).sum()) for k, v in (("G", True), ("O", False))}, sd=frac(y, "sd"), td=frac(y, "td"), live_gap=f(L), offline_gap=f(O), ratio_pct=f(100 * O / L, 1), live_minus_offline=f(L - O))
    for b in ("session", "setup"):
        B = Boot(y, b); l, t = B.gap(y.sd), B.gap(y.td); o[b] = dict(offline_gap=pct(t), live_minus_offline=pct(l - t), ratio_pct=[f(v, 1) for v in np.percentile(100 * t / l, [2.5, 97.5])], draws_live_gap_above_minus1=f((l > -1).mean(), 3))
    o["bar_80_120"] = bool(80 <= 100 * O / L <= 120); o["bar_1p3"] = bool(abs(L - O) <= 1.3); o["td_no_sd"] = {k: int((y.td & ~y.sd & (y.g == v)).sum()) for k, v in (("G", True), ("O", False))}; o["sd_no_td"] = {k: int((~y.td & y.sd & (y.g == v)).sum()) for k, v in (("G", True), ("O", False))}
    o["if_not_tested_all_td"] = [f(100 * gap(x.assign(q=x.td | x.nt), "q") / gap(x, "sd"), 1), f(gap(x, "sd") - gap(x.assign(q=x.td | x.nt), "q"))]; o["if_not_tested_all_no_td"] = [f(100 * gap(x.assign(q=x.td & ~x.nt), "q") / gap(x, "sd"), 1), f(gap(x, "sd") - gap(x.assign(q=x.td & ~x.nt), "q"))]
    o["if_unsure_thin_names_count"] = [f(100 * gap(y.assign(q=y.td | y.unk), "q") / L, 1), int((y.unk & ~y.td & y.g).sum()), int((y.unk & ~y.td & ~y.g).sum())]; return o
R["B5"] = dict(main=b5(main), to_1224=b5(sec))
# ---------- S1
def s1(x, P, n, days):
    x = x[~x.nt & ~x["nt" + n]].reset_index(drop=True); p = P[P.date.isin(days) & ~P.nt & ~(P.date.eq("2026-12-24") & P.c0)]; A = p.pivot(index="setup", columns="date", values="td").reindex(columns=days); V = A.notna().to_numpy(); A0 = A.fillna(False).to_numpy(float); ps = pd.Series(A0.sum(1) / V.sum(1), A.index); si = A.index.get_indexer(x.setup)
    def parts(L, own, sw, mix): return dict(setup_mix=mix, day_mix=sw - mix, inputs=own - sw, account=L - own, live_gap=L)
    x["ps"] = x.setup.map(ps); pt = parts(gap(x, "sd"), gap(x, "td"), gap(x, "td" + n), gap(x, "ps")); L = pt["live_gap"]; o = dict(n=[int(x.g.sum()), int((~x.g).sum())], points={k: f(v) for k, v in pt.items()}, share_pct={k: f(100 * v / L, 1) for k, v in pt.items()}, setup_rate_same_days={"G": f(100 * x.ps[x.g].mean()), "O": f(100 * x.ps[~x.g].mean())})
    for b in ("session", "setup"):
        B = Boot(x, b); 
        if b == "session": D = np.zeros((ND, len(days))); D[:, [days.index(q) for q in B.days]] = B.day; pp = (D @ A0.T) / np.maximum(D @ V.T.astype(float), 1e-9); mix = B.gap(pp[:, si])
        else: mix = B.gap(x.ps)
        q = parts(B.gap(x.sd), B.gap(x.td), B.gap(x["td" + n]), mix); o[b] = {k: pct(v) for k, v in q.items()}; o[b]["setup_mix_share_pct"] = [f(v, 1) for v in np.percentile(100 * mix / q["live_gap"], [2.5, 97.5])]
    # [added] how much of the day part is plain calendar (which sessions the seats fall on) rather than setup x day
    dr = A.mean(); y = x.assign(q=x.date.map(dr).astype(float)); o["calendar_only_points"] = f(gap(y, "q")); o["flips_vs_own_inputs"] = {k: [int(((x.td != x["td" + n]) & (x.g == v)).sum()), int((x.g == v).sum())] for k, v in (("G", True), ("O", False))}
    u = x.drop_duplicates(["g", "setup"]); o["setup_mix_permutation"] = perm(x, "ps"); return o, ps
D15 = [d for d in DAYS if d <= "2026-12-22"]; R["S1"] = {}
R["S1"]["main_15d_TestingH_inputs"], ps = s1(main, PH, "H", D15); R["S1"]["17d_TestingH_inputs"], ps17 = s1(sec, PH, "H", DAYS); R["S1"]["15d_TestingE_inputs"], psE = s1(main, PE, "E", D15); R["S1"]["main_population_17d_rates_TestingE"], _ = s1(main, PE, "E", DAYS)
hw = main.merge(ps.rename("p"), left_on="setup", right_index=True); R["S1"]["panel_not_tested_setup_days"] = [int(PH[PH.date.isin(D15)].nt.sum()), int(PH.date.isin(D15).sum())]; R["S1"]["panel_H_vs_E_flips_17d"] = int((PH.set_index(["date", "setup"]).td != PE.set_index(["date", "setup"]).td).sum())
b = {}; ok = {}
for r in POP[POP.gen].sort_values("date", kind="stable").itertuples():
    k = json.dumps({q: r.b.get(q) for q in ("type", "module", "context", "min_adv", "window", "refire", "refire_cooldown", "prefilter", "symbols")}, sort_keys=True); b.setdefault(r.setup, set()).add(k)
R["S1"]["setups_whose_signal_block_changed_12_02_to_12_24"] = [s for s, v in b.items() if len(v) > 1]
# ---------- S4
W = {(950, 1030): "OPEN", (950, 1100): "AM", (1030, 1200): "LAM", (1100, 1300): "MID", (1130, 1400): "LUNCH", (1300, 1500): "PM", (1400, 1500): "LATE"}
def desc(r):
    c = r.b.get("context") or []; t = re.search(r"-(OPEN|AM|LAM|MID|LUNCH|PM|LATE)-", r.setup); g = r.b.get("gen") or {}; m = re.match(r"GEN-(?:POD)?(\d{4,6})", r.setup).group(1); m = m if len(m) == 6 else "26" + m
    return dict(ctx="none" if not c else c[0] if len(c) == 1 else "two or more", window=t.group(1) if t else "other", side="short" if re.search(r"-short(-|$)", r.setup) else "long", adv=float(r.b.get("min_adv") or 0), born=f"20{m[:2]}-{m[2:4]}-{m[4:]}", per_day=(g.get("screen") or {}).get("per_day"), n_conds=len((g.get("spec") or {}).get("conds") or []) or np.nan, hold=bool(re.search(r"-(hold|holdtr)-", r.setup)))
T = POP[POP.gen].sort_values("date", kind="stable").drop_duplicates("setup").reset_index(drop=True); T = pd.concat([T[["setup", "wb"]], pd.DataFrame([desc(r) for r in T.itertuples()])], axis=1)
q = PH[PH.date.isin(D15) & ~PH.nt]; T = T.merge(q.groupby("setup").agg(gate_on_days=("gate_on", "mean"), gate_bar_share=("gate_share", "mean"), td15=("td", "mean")).reset_index(), on="setup", how="left"); T["td_given_gate"] = T.setup.map(q[q.gate_on].groupby("setup").td.mean())
X = main.merge(T.drop(columns="wb"), on="setup", validate="m:1"); X["age"] = (pd.to_datetime(X.date) - pd.to_datetime(X.born)).dt.days; X["adv_b"] = np.select([X.adv < 5e7, X.adv < 1.5e8], ["<50M", "50-150M"], ">=150M"); X["age_b"] = np.where(X.age <= 30, "<=30d", ">30d")
X["pd_b"] = pd.cut(X.per_day.astype(float), [0, 2, 4, 1e9], labels=["<=2", "2-4", ">4"]).astype(object).where(X.per_day.notna(), "unknown")
def tab(c): return {str(v): dict(G=[int((X.g & (X[c] == v)).sum()), f(100 * (X[c][X.g] == v).mean(), 1), f(100 * X.sd[X.g & (X[c] == v)].mean(), 1) if (X.g & (X[c] == v)).any() else None, int(X.setup[X.g & (X[c] == v)].nunique())], O=[int((~X.g & (X[c] == v)).sum()), f(100 * (X[c][~X.g] == v).mean(), 1), f(100 * X.sd[~X.g & (X[c] == v)].mean(), 1) if (~X.g & (X[c] == v)).any() else None, int(X.setup[~X.g & (X[c] == v)].nunique())]) for v in sorted(X[c].unique(), key=str)}
R["S4"] = {"table_columns": "[setup-days, % of group's setup-days, Live signal-day %, setups]", **{c: tab(c) for c in ("ctx", "window", "side", "adv_b", "age_b", "pd_b", "wb")}}
S15 = T.set_index("setup"); su = {k: S15.loc[main[main.g == v].setup.unique()] for k, v in (("G", True), ("O", False))}
R["S4"]["per_setup_medians"] = {k: {c: f(pd.to_numeric(z[c]).median(), 3) for c in ("per_day", "adv", "gate_on_days", "gate_bar_share", "td15", "td_given_gate")} | {"per_day_known": int(z.per_day.notna().sum()), "setups": len(z), "born_median": sorted(z.born)[len(z) // 2]} for k, z in su.items()}
# gate split on own days: P(gate on some time) and P(trigger | gate on)
y = X[~X.nt].reset_index(drop=True); y["gate_on"] = y.gate_on.astype(bool); a = {}
for k, v in (("G", True), ("O", False)): z = y[y.g == v]; a[k] = dict(gate_on=[int(z.gate_on.sum()), len(z), f(100 * z.gate_on.mean())], td_when_on=[int(z.td[z.gate_on].sum()), int(z.gate_on.sum()), f(100 * z.td[z.gate_on].mean())])
g1, g0 = a["G"]["gate_on"][2] / 100, a["O"]["gate_on"][2] / 100; h1, h0 = a["G"]["td_when_on"][2] / 100, a["O"]["td_when_on"][2] / 100; a["points_from_gate"] = f(100 * (g1 - g0) * (h1 + h0) / 2); a["points_from_pattern"] = f(100 * (h1 - h0) * (g1 + g0) / 2); a["gate_gap"] = both(y, "gate_on"); R["S4"]["gate_vs_pattern_offline_own_days"] = a
from scipy import stats
def ols(x, yc, cols):
    D = pd.get_dummies(x[cols].astype(str), drop_first=True).astype(float) if cols else pd.DataFrame(index=x.index); Z = np.column_stack([np.ones(len(x)), x.g.astype(float), D.to_numpy()]); Y = x[yc].astype(float).to_numpy(); I = np.linalg.pinv(Z.T @ Z); be = I @ Z.T @ Y; e = Y - Z @ be; k = np.linalg.matrix_rank(Z); o = dict(coef_points=f(100 * be[1]), n=len(x), columns=int(k))
    for nm, c in (("session", x.date), ("setup", x.setup)):
        s = pd.DataFrame(Z * e[:, None]).groupby(c.to_numpy()).sum().to_numpy(); G = len(s); Vv = I @ (s.T @ s) @ I * G / (G - 1) * (len(x) - 1) / (len(x) - k); se = Vv[1, 1] ** .5; t = stats.t.ppf(.975, G - 1); o[nm] = dict(se=f(100 * se), ci=[f(100 * (be[1] - t * se)), f(100 * (be[1] + t * se))])
    o["quoted"] = max(("session", "setup"), key=lambda b: o[b]["se"]); return o
R["S4"]["regression_fixed"] = ols(X, "sd", ["ctx", "window", "side"]); R["S4"]["regression_no_controls"] = ols(X, "sd", [])
R["S4"]["added_plus_adv_age"] = ols(X, "sd", ["ctx", "window", "side", "adv_b", "age_b"])
# [added] the three hand-specified GEN-POD1022 seats are the only G seats without a one-column gate; and the panel's inputs really differ between H and E?
np_ = X[~X.setup.str.startswith("GEN-POD")].reset_index(drop=True); R["S4"]["added_without_POD_setups"] = dict(live=both(np_, "sd"), permutation=perm(np_, "sd"), regression=ols(np_, "sd", ["ctx", "window", "side"]), pod_days=frac(X[X.setup.str.startswith("GEN-POD")].assign(g=True), "sd")["G"], age=dict(old={k: frac(np_[np_.age > 30], "sd")[k] for k in "GO"}, young={k: frac(np_[np_.age <= 30], "sd")[k] for k in "GO"}))
hh = {n: set(map(tuple, pd.concat([pd.read_parquet(S / f"t3/hits_{n}_{d}.parquet") for d in DAYS])[["date", "setup", "symbol", "tod", "emit"]].to_numpy())) for n in ("primary", "testinge")}; R["S1"]["hit_rows_H_E_only_H_only_E"] = [len(hh["primary"]), len(hh["testinge"]), len(hh["primary"] - hh["testinge"]), len(hh["testinge"] - hh["primary"])]
z = pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz", keep_default_na=False); zz = set(map(tuple, z[["date", "account", "setup"]].to_numpy())); m2 = main.assign(j=[tuple(q) in zz for q in main[["date", "account", "setup"]].to_numpy()]); R["check_sd_against_signals_arena_mismatches"] = int((m2.j != m2.sd).sum())
O = main.groupby(["setup", "g"]).agg(days=("sd", "size"), sd=("sd", "sum"), td=("td", "sum")).reset_index().merge(T, on="setup"); O["seat"] = np.where(O.g, "gen", "Testing A-H"); O["note"] = "Educational only — not financial advice"; O.drop(columns=["g"]).sort_values(["seat", "td15"]).round(3).to_csv(HERE / "setups.csv", index=False)
json.dump(R, open(HERE / "results.json", "w"), indent=1, default=str); print(json.dumps(R, indent=None, default=str))
