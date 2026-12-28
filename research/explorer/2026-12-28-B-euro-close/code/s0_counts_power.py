"""B20 step 0 (pre-registration, OUTCOME-BLIND): session and name-day counts, the frozen 'large' cuts (FIT signals only), event counts and
concentration, the hedge-beta leak check, the cost K at entry prices, and the smallest visible effect.
No signed post-T return is aggregated: every outcome is multiplied by one seeded random sign per session (lib.outcome blind_seed) and only
sqrt(mean square) dispersions are printed. Writes results/cuts.json and results/prereg_counts.json. Source: 2-year history bars.
Usage: B20_DATA=<dir> python s0_counts_power.py        Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

SEED = 2820
WIN = dict(W1130=(0, 20), W1230=(0, 32), PRE=(0, 8), POST=(12, 20), POSTM=(24, 32), W1135=(0, 21))     # signal windows as path columns
cu = lib.cube(); S = lib.symbols().set_index("symbol"); ses = cu["cal"]; N = len(S); syms = list(S.index); grp = S.group.to_numpy()
out = dict(source=lib.SOURCE, note="outcome-blind: dispersions only, every outcome multiplied by one random sign per session", seed=SEED)

# ---- sessions
sc = ses[ses.scored]; out["sessions"] = dict(built=len(ses), scored=len(sc),
    dropped=dict(half_day=list(ses.day[ses.half == 1]), truncated=list(ses.day[ses.trunc == 1]), fewer_than_4_prior=list(ses.day[(ses.half == 0) & (ses.trunc == 0) & (ses.n_prior < lib.MIN_PRIOR)])),
    by_period={p: dict(all=int((sc.period == p).sum()), normal=int(((sc.period == p) & ~sc.mismatch).sum()), mismatch=int(((sc.period == p) & sc.mismatch).sum())) for p in ("FIT", "CHECK")},
    n_prior_in_mismatch_mar25=sorted(set(int(x) for x in sc.n_prior[sc.day.str.startswith("2025-03")])))
print(json.dumps(out["sessions"], indent=1))

# ---- signal table (no outcome)
rows = []
for d in np.where(ses.scored)[0]:
    day = ses.day[d]; b, raw, nobs = lib.beta(cu, d); e1 = lib.eligible(cu, d); e2 = lib.eligible(cu, d, lib.FLOOR)
    home = np.array([lib.home_status(s, day) for s in syms]); pxe = {k: cu["o"][d, :, k].astype(float) for k in (13, 25, 26, 37, 38)}
    t = pd.DataFrame(dict(day=day, d=d, sym=syms, grp=grp, per=ses.period[d], mm=bool(ses.mismatch[d]), elig=e1[:N], floor=e2[:N], home=home, beta=b[:N], raw=raw[:N],
                          pc=cu["pc"][d, :N], adv=cu["adv"][d, :N], atr_ok=lib.atr_ok(cu, d)[:N]))
    for w, (a, c) in WIN.items():
        g = lib.signal(cu, d, a, c); t["gap_" + w], t["z_" + w], t["er_" + w] = g["gap"][:N], g["z"][:N], g["etf_ret"][:N]
        t["ok_" + w] = lib.entry_ok(cu, d, 3 + c)[:N]
    for k, v in pxe.items(): t[f"o{k}"] = v[:N]; t[f"eo{k}"] = v[cu["etf_ix"]][:N]
    rows.append(t)
T = pd.concat(rows, ignore_index=True)
T["use"] = T.elig & ((T.grp != "EU") | (T.home == "open")) & ((T.grp != "EU_EARLY") | (T.home == "open"))
T.to_pickle(os.path.join(os.environ["B20_DATA"], "signals.pkl"))

c = T[T.use].groupby(["grp", "per"]).size().unstack(); out["eligible_name_days"] = {g: {p: int(c.loc[g, p]) for p in c.columns} for g in c.index}
c2 = T[T.use & T.floor].groupby(["grp", "per"]).size().unstack(); out["eligible_name_days_contrast_floor"] = {g: {p: int(c2.loc[g, p]) for p in c2.columns} for g in c2.index}
per_s = T[T.use].groupby(["grp", "day"]).size().groupby("grp").agg(["mean", "min", "max"]).round(1); out["eligible_names_per_session"] = per_s.T.to_dict()
el = T[T.use].groupby("sym").size().reindex(syms, fill_value=0); out["names_with_zero_eligible_sessions"] = list(el.index[el == 0]); out["names_under_100_eligible_sessions"] = {s: int(n) for s, n in el[(el > 0) & (el < 100)].items()}
hs = T[T.elig & (T.grp == "EU")].groupby("home").size(); out["EU_name_days_by_home_status"] = {k: int(v) for k, v in hs.items()}
out["jump_guard_atr_not_ok"] = {s: int(n) for s, n in T[T.elig & ~T.atr_ok].groupby("sym").size().items()}
print(json.dumps({k: out[k] for k in ("eligible_name_days", "eligible_name_days_contrast_floor", "eligible_names_per_session", "names_with_zero_eligible_sessions", "names_under_100_eligible_sessions", "EU_name_days_by_home_status", "jump_guard_atr_not_ok")}, indent=1))

# ---- frozen cuts: FIT scored sessions, normal and clock-change weeks together, per group and signal window
cuts = {}
for g in ("EU", "ASIA", "US_PRIMARY", "EU_EARLY"):
    for w in WIN:
        z = T.loc[T.use & (T.grp == g) & (T.per == "FIT"), "z_" + w].abs().dropna()
        cuts[f"{g}|{w}"] = dict(n_fit=int(len(z)), top10=float(z.quantile(.90)), top5=float(z.quantile(.95)), top25=float(z.quantile(.75)), median=float(z.median()))
json.dump(dict(source=lib.SOURCE, rule="quantiles of |z| over eligible FIT name-sessions (signals only, no outcome); frozen and applied unchanged to CHECK", cuts=cuts), open(os.path.join(lib.RES, "cuts.json"), "w"), indent=1)
print(pd.DataFrame(cuts).T.round(3).to_string())

# ---- P1 events (EU at the true close) and their concentration
T["wT"] = np.where(T.mm, "W1230", "W1130")
for q in ("z", "gap", "er", "ok"): T[q + "_T"] = np.where(T.mm, T[q + "_W1230"], T[q + "_W1130"])
T["oT"] = np.where(T.mm, T.o37, T.o25); T["eoT"] = np.where(T.mm, T.eo37, T.eo25)
def events(g, col="top10", zc="z_T", wc=None, okc="ok_T"):
    w = T.wT if wc is None else wc; cut = w.map(lambda x: cuts[f"{g}|{x}"][col]); return T[T.use & (T.grp == g) & (T[zc].abs() >= cut) & T[okc].astype(bool)]
E = events("EU"); ev = {}
for col in ("top10", "top5", "top25"):
    e = events("EU", col); base = T[T.use & (T.grp == "EU")]; n_s = e.groupby("day").size().reindex(sc.day, fill_value=0)
    lost = T[T.use & (T.grp == "EU") & (T.z_T.abs() >= T.wT.map(lambda x: cuts[f"EU|{x}"][col])) & ~T.ok_T.astype(bool)]
    ev[col] = dict(events={p: int((e.per == p).sum()) for p in ("FIT", "CHECK")}, sessions_with_event={p: int(e[e.per == p].day.nunique()) for p in ("FIT", "CHECK")},
                   share_flagged={p: round(float((e.per == p).sum() / (base.per == p).sum()), 4) for p in ("FIT", "CHECK")}, lost_to_print_guard=int(len(lost)),
                   per_session_median=float(n_s.median()), share_sessions_none=round(float((n_s == 0).mean()), 3), top10_sessions_share=round(float(n_s.sort_values().iloc[-10:].sum() / n_s.sum()), 3),
                   top5_names_share=round(float(e.groupby("sym").size().sort_values().iloc[-5:].sum() / len(e)), 3), events_mismatch={p: int(((e.per == p) & e.mm).sum()) for p in ("FIT", "CHECK")},
                   share_price_ge_10=round(float((e.pc >= 10).mean()), 3), mean_abs_gap_bp=round(float(e.gap_T.abs().mean() * 1e4), 1), median_abs_gap_bp=round(float(e.gap_T.abs().median() * 1e4), 1))
out["P1_events_EU"] = ev; print(json.dumps(ev, indent=1))
ea = events("ASIA", zc="z_W1130", wc=pd.Series("W1130", index=T.index), okc="ok_W1130")
out["ASIA_events_1130_top10"] = dict(events={p: int((ea.per == p).sum()) for p in ("FIT", "CHECK")}, china_share=round(float(ea.sym.map(S["sub"]).eq("CHINA").mean()), 3), mean_abs_gap_bp=round(float(ea.gap_W1130.abs().mean() * 1e4), 1))
out["signal_size_by_window"] = {f"{g}|{w}": dict(mean_abs_gap_bp=round(float(T.loc[T.use & T.floor & (T.grp == g), "gap_" + w].abs().mean() * 1e4), 1)) for g in ("EU", "ASIA") for w in ("W1130", "PRE", "POST")}

# ---- hedge-beta leak check (signals only): does the sign of the gap line up with the sign of the peer ETF's move in the same window?
leak = {}
for g in ("EU", "ASIA", "US_PRIMARY"):
    a = T[T.use & (T.grp == g)].dropna(subset=["gap_W1130"]); x, y = np.sign(a.gap_W1130), np.sign(a.er_W1130)
    leak[g] = dict(all=round(float(np.corrcoef(x, y)[0, 1]), 3), n=int(len(a)), beta_median=round(float(a.beta.median()), 3), raw_beta_median=round(float(a.raw.median()), 3))
x = E.dropna(subset=["gap_T"]); leak["EU_P1_events"] = round(float(np.corrcoef(np.sign(x.gap_T), np.sign(x.er_T))[0, 1]), 3)
out["beta_leak_sign_corr"] = leak; print("beta leak:", leak)
out["beta_by_etf_EU_ASIA_median"] = {k: round(float(v), 2) for k, v in T[T.use & T.grp.isin(["EU", "ASIA"])].groupby(T.sym.map(S.us_sector_etf)).beta.median().items()}

# ---- cost K at the entry prices of the FIT P1 events (prices at entry are not outcomes)
def K(e, **kw): return np.array([float(lib.K_bp(p, q, b, d, a, **kw)) for p, q, b, d, a in zip(e.oT, e.eoT, e.beta, e.day, e.adv)])
F = E[E.per == "FIT"]; kh = K(F); out["K_bp_FIT_P1_events"] = dict(n=int(len(F)), hedged_mean=round(float(kh.mean()), 2), hedged_median=round(float(np.median(kh)), 2), hedged_p90=round(float(np.quantile(kh, .9)), 2),
    unhedged_mean=round(float(K(F, hedged=False).mean()), 2), hedged_stress2_mean=round(float(K(F, stress=2.0).mean()), 2), hedged_adv_ge_50m_mean=round(float(kh[(F.adv >= 5e7).to_numpy()].mean()), 2),
    share_adv_ge_50m=round(float((F.adv >= 5e7).mean()), 3))
atr = np.array([cu["atr"][d, cu["ix"][s]] for d, s in zip(F.d, F.sym)]); out["K_bp_FIT_P1_events"]["median_1R_bp_at_k1_atr"] = round(float(np.nanmedian(atr / F.oT) * 1e4), 1)
Kbar = out["K_bp_FIT_P1_events"]["hedged_mean"]; print("K:", out["K_bp_FIT_P1_events"])

# ---- power: blind dispersion of the day series (one random sign per session; sqrt(mean square) only)
def blind_outcome(e, ke_n, ke_m, exit_):
    v = np.full(len(e), np.nan); ii = e.sym.map(cu["ix"]).to_numpy()
    for d in e.d.unique():
        m = (e.d == d).to_numpy(); ke = ke_m if ses.mismatch[d] else ke_n
        v[m] = lib.outcome(cu, d, ke, exit_, blind_seed=SEED)["ret"][ii[m]]
    return v
pw = {}
for col in ("top10", "top5", "top25"):
    e = events("EU", col).copy(); e["y"] = np.sign(e.gap_T) * blind_outcome(e, 25, 37, ("x", 77)) * 1e4; Dv = e.dropna(subset=["y"]).groupby(["per", "day"]).y.mean()
    r = {}
    for p, x in (("FIT", Dv["FIT"]), ("CHECK", Dv["CHECK"]), ("ALL", Dv)):
        se = lib.blind_se(x.to_numpy()); r[p] = dict(sessions=int(len(x)), blind_se_bp=round(se, 2), smallest_visible_bp=round(lib.mde(se), 1), in_K=round(lib.mde(se) / Kbar, 2))
    r["dropped_no_exit_print"] = int(e.y.isna().sum()); pw["P1_" + col] = r
# contrasts as per-session cross-sectional slopes of the standardised outcome on winsorised z (common floor)
def slope_series(g, win, ke, exit_):
    a, b = WIN[win]; xc = 73 if exit_[0] == "x" else exit_[1] - 3; res = {}
    for d, t in T[T.use & T.floor & (T.grp == g) & T["ok_" + win].astype(bool)].groupby("d"):
        ii = t.sym.map(cu["ix"]).to_numpy(); o = lib.outcome(cu, d, ke, exit_, blind_seed=SEED)["ret"][ii]; s = lib.scale(cu, d, ke - 4, xc)[ii]
        res[ses.day[d]] = lib.fm_slope(t["z_" + win].to_numpy(), o / s)
    return pd.Series(res)
mmday = set(ses.day[ses.mismatch]); isn = lambda x: x[[d not in mmday for d in x.index]]; ism = lambda x: x[[d in mmday for d in x.index]]
A = (slope_series("EU", "W1130", 25, ("x", 77)) - slope_series("ASIA", "W1130", 25, ("x", 77))).dropna()
B = (slope_series("EU", "W1130", 25, ("c", 34)) - slope_series("ASIA", "W1130", 25, ("c", 34))).dropna()
G = (slope_series("EU", "W1230", 37, ("c", 47)) - slope_series("EU", "W1130", 25, ("c", 34))).dropna()
C = ((slope_series("EU", "POST", 25, ("c", 35)) - slope_series("EU", "PRE", 13, ("c", 23))) - (slope_series("ASIA", "POST", 25, ("c", 35)) - slope_series("ASIA", "PRE", 13, ("c", 23)))).dropna()
P1s = slope_series("EU", "W1130", 25, ("x", 77))
two = lambda x, y: float(np.sqrt(lib.blind_se(x.to_numpy()) ** 2 + lib.blind_se(y.to_numpy()) ** 2))
# translate a slope into bp for a typical large EU event: slope x mean |z| (winsorised at 3) of P1 events x that event's outcome scale
zbar = float(np.clip(E.z_T.abs(), 0, 3).mean())
def typ_scale(xc_n, ke_n):
    v = [lib.scale(cu, d, ke_n - 4, xc_n)[cu["ix"][s]] for d, s in zip(E.d, E.sym)]; return float(np.nanmedian(v) * 1e4)
sc_eod, sc_55 = typ_scale(73, 25), typ_scale(31, 25)
con = dict(a=(lib.blind_se(isn(A).to_numpy()), len(isn(A)), sc_eod), b1=(two(isn(B), ism(B)), f"{len(isn(B))} normal / {len(ism(B))} clock-change", sc_55),
           b2=(two(ism(G), isn(G)), f"{len(ism(G))} clock-change / {len(isn(G))} normal", sc_55), c=(lib.blind_se(isn(C).to_numpy()), len(isn(C)), sc_55))
for k, (se, n, s_bp) in con.items():
    pw["contrast_" + k] = dict(sessions=n, blind_se_slope=round(se, 4), smallest_visible_slope=round(lib.mde(se, 3.2), 3), as_bp_for_a_typical_large_event=round(lib.mde(se, 3.2) * zbar * s_bp, 1),
                               in_K=round(lib.mde(se, 3.2) * zbar * s_bp / Kbar, 2))
pw["slope_units"] = dict(mean_abs_z_of_P1_events_winsorised=round(zbar, 2), median_outcome_scale_bp_1135_to_1555=round(sc_eod, 1), median_outcome_scale_bp_55min=round(sc_55, 1),
                         P1_slope_form_blind_se=round(lib.blind_se(P1s.dropna().to_numpy()), 4), names_per_session_slope_EU=round(float(T[T.use & T.floor & (T.grp == "EU")].groupby("day").size().mean()), 1),
                         names_per_session_slope_ASIA=round(float(T[T.use & T.floor & (T.grp == "ASIA")].groupby("day").size().mean()), 1))
out["power"] = pw; print(json.dumps(pw, indent=1))
json.dump(out, open(os.path.join(lib.RES, "prereg_counts.json"), "w"), indent=1, default=str)
print("Educational only - not financial advice")
