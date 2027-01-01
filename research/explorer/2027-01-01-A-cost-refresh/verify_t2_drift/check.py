"""A22 verify_t2_drift - independent recomputation of track T2's main numbers from the RAW pack.
Live (paper, run 1), costs in. Own cleaning (re-implemented from calib_live.py prep()), own statistics.
Educational only - not financial advice.   python check.py [PACK_DIR]"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.research.gates import tod_cost_mult  # noqa
HERE = os.path.dirname(os.path.abspath(__file__))
PACK = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/-home-user-MCF/2d099b3b-c492-519d-ae2f-4a83d6a91648/scratchpad/pack"
CELLS = json.load(open("/home/user/MCF/research/primshorts_1126/cells_live.json"))
OUT = {}

# ---------- cleaning (own code) ----------
t = pd.read_parquet(PACK + "/live.parquet").merge(pd.read_parquet(PACK + "/exitbars.parquet").drop_duplicates("k"), on="k", how="left")
OUT["raw"] = len(t)
assert not ((t.date >= "2024-11-01") & (t.date <= "2025-02-28")).any()
KIND = {"stop": "stop", "target": "target", "flatten": "market", "timestop": "market", "spy_exit": "market"}
t["kind"] = t.exit_reason.map(KIND)
ok = t.ref_price.notna() & t.bar_time.notna() & (~t.multi_part) & t.kind.notna()
ok &= ((t.entry - t.ref_price).abs() / t.ref_price <= 0.02) & (t.ref_price >= 5)
ok &= (t.kind == "target") | t.x_open.notna()
t["risk"] = (t.ref_price - t.stop).abs()
ok &= t.risk > 0
sm = t.kind.isin(["stop", "market"])
bad = sm & ((t.x_open / t.exit - 1).abs() > 0.10)
moved = (t.kind == "stop") & (t.side * (t.stop - t.exit) < -0.25 * t.risk)
t["moved"] = moved
raw_stops = t[ok & ~bad & (t.kind == "stop")]
t = t[ok & ~bad & ~moved].copy()
s, p, sh = t.side, t.ref_price, t.shares.abs()
eng = np.where(s > 0, np.fmin(t.x_open, t.stop), np.fmax(t.x_open, t.stop))
xs = np.select([t.kind == "stop", t.kind == "market"], [s * (eng - t.exit), s * (t.x_open - t.exit)], 0.0)
t["eslip"] = s * (t.entry - p); t["efee"] = t.lr8_entry_usd / sh
t["xslip"] = xs; t["xfee"] = (t.lr8_usd - t.lr8_entry_usd) / sh
t["bor"] = np.where(s < 0, 1.2e-4 * p, 0.0)
t["ent_ps"] = t.eslip + t.efee; t["ext_ps"] = t.xslip + t.xfee
t["real_ps"] = t.ent_ps + t.ext_ps + t.bor
t["w"] = t.risk / p * 1e4
t["pb"] = pd.cut(p, [5, 10, 20, 50, 100, 1e9], labels=["5-10", "10-20", "20-50", "50-100", "100+"], right=False).astype(str)
t["wb"] = pd.cut(t.w, [0, 50, 100, 200, 1e9], labels=["<50", "50-100", "100-200", "200+"], right=False).astype(str)
for c in ("real", "ent", "ext"): t[c + "_R"] = t[c + "_ps"] / t.risk
ab = np.array([CELLS.get(f"{a}|{k}", CELLS[f"*|{k}"])[:2] for a, k in zip(t.pb, t.kind)])
t["pred"] = ab[:, 0] / t.w + ab[:, 1]
t["win"] = np.where(t.date <= "2026-11-25", "FIT", np.where(t.date <= "2026-12-01", "GAP", "TEST"))
F, T = t[t.win == "FIT"].copy(), t[t.win == "TEST"].copy()
OUT["n"] = {w: int((t.win == w).sum()) for w in ("FIT", "GAP", "TEST")}
OUT["dates"] = {w: [g.date.min(), g.date.max(), int(g.date.nunique())] for w, g in t.groupby("win")}
LO, HI = F.real_R.quantile([0.01, 0.99]); OUT["A1_bounds"] = [float(LO), float(HI)]
for d in (t, F, T): d["y"] = d.real_R.clip(LO, HI); d["E"] = d.pred - d.y
OUT["clip_share"] = {w: [float((d.real_R < LO).mean()), float((d.real_R > HI).mean())] for w, d in (("FIT", F), ("TEST", T))}

# ---------- session-clustered bootstrap (own implementation: per-date sums, resample dates) ----------
NB = 2000
FD, TD = sorted(F.date.unique()), sorted(T.date.unique())
IT = np.random.default_rng(20270101).integers(0, len(TD), size=(NB, len(TD)))
IF = np.random.default_rng(20270102).integers(0, len(FD), size=(NB, len(FD)))
def sums(d, col, dates, wts=None):
    w = np.ones(len(d)) if wts is None else wts
    g = pd.DataFrame({"d": d.date.to_numpy(), "s": d[col].to_numpy() * w, "n": w}).groupby("d").sum().reindex(dates).fillna(0)
    return g.s.to_numpy(), g.n.to_numpy()
def bmean(d, col, dates, idx, wts=None):
    sv, nv = sums(d, col, dates, wts); return sv.sum() / nv.sum(), sv[idx].sum(1) / nv[idx].sum(1)
def rng90(x): return [round(float(np.nanpercentile(x, 5)), 4), round(float(np.nanpercentile(x, 95)), 4)]
def diff(f, tt, col="y", wf=None, wt=None):
    a, ba = bmean(f, col, FD, IF, wf); b, bb = bmean(tt, col, TD, IT, wt)
    return {"fit": round(a, 4), "test": round(b, 4), "d": round(b - a, 4), "r": rng90(bb - ba), "n": [len(f), len(tt)]}
def one(tt, col="E", wt=None):
    b, bb = bmean(tt, col, TD, IT, wt); return {"v": round(b, 4), "r": rng90(bb), "n": len(tt)}

OUT["pooled_cost"] = diff(F, T)
for d in (F, T):
    d["bps"] = d.real_ps / d.ref_price * 1e4; d["cps"] = d.real_ps * 100
for c in ("bps", "cps"):
    l, h = F[c].quantile([0.01, 0.99])
    for d in (F, T): d[c + "w"] = d[c].clip(l, h)
    OUT["pooled_" + c] = diff(F, T, c + "w"); OUT["pooled_" + c + "_raw_mean"] = [round(F[c].mean(), 3), round(T[c].mean(), 3)]
OUT["pooled_E_test"] = one(T); OUT["pooled_E_fit"] = round(float(F.E.mean()), 5)
pm = T.groupby("date").E.mean(); OUT["pooled_E_t_session"] = round(float(pm.mean() / (pm.std(ddof=1) / np.sqrt(len(pm)))), 2)
OUT["pred"] = [round(F.pred.mean(), 4), round(T.pred.mean(), 4)]

# ---------- by kind ----------
el, eh = F.ent_R.quantile([0.01, 0.99]); xl, xh = F.ext_R.quantile([0.01, 0.99])
for d in (F, T): d["entw"] = d.ent_R.clip(el, eh); d["extw"] = d.ext_R.clip(xl, xh)
OUT["kind"] = {}
for k in ("stop", "market", "target"):
    f, tt = F[F.kind == k], T[T.kind == k]
    OUT["kind"][k] = {"cost": diff(f, tt), "entry": diff(f, tt, "entw"), "exit": diff(f, tt, "extw"), "E": one(tt), "E_fit": round(float(f.E.mean()), 4)}
OUT["stop_cells_E"] = {pb: one(T[(T.kind == "stop") & (T.pb == pb)]) for pb in ["5-10", "10-20", "20-50", "50-100", "100+"]}
OUT["mix"] = {k: [round(float((F.kind == k).mean()), 4), round(float((T.kind == k).mean()), 4)] for k in ("market", "stop", "target")}
def tod(d):
    bt = d.bar_time.astype(int); return (bt // 100) * 60 + bt % 100 + 1
OUT["mix"]["entry<1030"] = [round(float((tod(F) < 630).mean()), 4), round(float((tod(T) < 630).mean()), 4)]

# ---------- mix vs within-cell (price x kind x width) ----------
def reweight(src, tgt, keys):
    """weights that give src the cell shares of tgt (cells missing in src are dropped, share renormalised)."""
    ks = src[keys].astype(str).agg("|".join, axis=1); kt = tgt[keys].astype(str).agg("|".join, axis=1)
    sh_t = kt.value_counts(normalize=True); sh_s = ks.value_counts(normalize=True)
    return (ks.map(sh_t).fillna(0) / ks.map(sh_s)).to_numpy()
K3 = ["pb", "kind", "wb"]
wT = reweight(T, F, K3); wF = reweight(F, T, K3)
a = diff(F, T, wt=wT); b = diff(F, T, wf=wF)
OUT["within_fitw"] = a; OUT["within_testw"] = b
OUT["mix_fitw"] = round(OUT["pooled_cost"]["d"] - a["d"], 4); OUT["mix_testw"] = round(OUT["pooled_cost"]["d"] - b["d"], 4)
OUT["E_at_fit_mix_15cells"] = one(T, wt=reweight(T, F, ["pb", "kind"]))
OUT["pred_within_change"] = round(float(np.average(T.pred, weights=wT) - F.pred.mean()), 4)

# ---------- accounts / ARENA ----------
G = lambda d: d[d.account == "graveyard"]; NG = lambda d: d[d.account != "graveyard"]
OUT["graveyard"] = {"cost": diff(G(F), G(T)), "exit": diff(G(F), G(T), "extw"), "E": one(G(T))}
OUT["testing"] = {"cost": diff(NG(F), NG(T)), "E": one(NG(T))}
t["riskusd"] = t.shares.abs() * t.risk
pre = t[(t.date >= "2026-11-16") & (t.date <= "2026-11-25")].groupby("account").riskusd.median()
post = t[t.win == "TEST"].groupby("account").riskusd.median()
OUT["risk_ratio"] = (post / pre).round(2).sort_values().to_dict()
UNCH = ["graveyard", "livelab", "testingd", "testingf"]
u = diff(F[F.account.isin(UNCH)], T[T.account.isin(UNCH)]); c = diff(F[~F.account.isin(UNCH)], T[~T.account.isin(UNCH)])
def bdiff(f, tt): return bmean(tt, "y", TD, IT)[1] - bmean(f, "y", FD, IF)[1]
dd = bdiff(F[~F.account.isin(UNCH)], T[~T.account.isin(UNCH)]) - bdiff(F[F.account.isin(UNCH)], T[T.account.isin(UNCH)])
OUT["dose"] = {"unchanged": u, "cut": c, "cut_minus_unch": round(c["d"] - u["d"], 4), "r": rng90(dd)}
# same account x setup, >= 20 trades each side, TEST weights
F["as_"] = F.account + "|" + F.strategy; T["as_"] = T.account + "|" + T.strategy
cf, ct = F.as_.value_counts(), T.as_.value_counts()
pairs = [k for k in ct.index if ct[k] >= 20 and cf.get(k, 0) >= 20]
f2, t2 = F[F.as_.isin(pairs)], T[T.as_.isin(pairs)]
r = diff(f2, t2, wf=reweight(f2, t2, ["as_"]))
OUT["same_acct_setup"] = {"pairs": len(pairs), "share_test": round(len(t2) / len(T), 3), **r}
# fees per share at same price bucket
fee = lambda d, pb: round(float(((d.efee + d.xfee)[(d.pb == pb) & (d.kind == "stop")] * 100).mean()), 2)
OUT["fees_c_stop"] = {pb: [fee(F, pb), fee(T, pb)] for pb in ("10-20", "50-100")}

# ---------- holiday weeks ----------
H, E_ = T[T.date >= "2026-12-21"], T[T.date < "2026-12-21"]
def tdiff(a_, b_, wa=None):  # both inside TEST: same draws
    x, bx = bmean(a_, "y", TD, IT, wa); y, by = bmean(b_, "y", TD, IT)
    return {"d": round(x - y, 4), "r": rng90(bx - by), "n": [len(a_), len(b_)], "sessions": [a_.date.nunique(), b_.date.nunique()]}
OUT["holiday"] = {"raw": tdiff(H, E_), "equal_mix": tdiff(H, E_, reweight(H, E_, K3))}

# ---------- width ----------
OUT["width_median"] = {k: [round(float(f.w.median())), round(float(tt.w.median()))] for k, f, tt in
                       [("all", F, T), ("target", F[F.kind == "target"], T[T.kind == "target"]), ("stop", F[F.kind == "stop"], T[T.kind == "stop"])]}
OUT["cost_by_width"] = {wb: diff(F[F.wb == wb], T[T.wb == wb]) for wb in ["<50", "50-100", "100-200", "200+"]}
t["aw"] = ab[:, 0] / t.w; F["aw"] = t.loc[F.index, "aw"]; T["aw"] = t.loc[T.index, "aw"]
OUT["a_over_w_at_fit_mix"] = diff(F, T, "aw", wt=reweight(T, F, ["pb", "kind"]))
# spread quartiles
q = F.spread_bps.quantile([.25, .5, .75]).to_numpy()
for d in (F, T): d["sq"] = np.where(d.spread_bps.isna(), -1, np.searchsorted(q, d.spread_bps.to_numpy(), side="left"))
OUT["spread_q_edges"] = [round(float(v), 1) for v in q]
OUT["E_by_spread_q"] = {"FIT": [round(float(F[F.sq == i].E.mean()), 3) for i in range(4)], "TEST": [round(float(T[T.sq == i].E.mean()), 3) for i in range(4)]}

# ---------- [added] stops: holding time, 11-20 step, holdtr ----------
for d in (t, F, T):
    d["hold"] = (pd.to_datetime(d.exit_time, utc=True, format="mixed") - pd.to_datetime(d.entry_time, utc=True, format="mixed")).dt.total_seconds() / 60
SF, ST = F[F.kind == "stop"].copy(), T[T.kind == "stop"].copy()
OUT["quick_stop_share"] = [round(float((SF.hold < 15).mean()), 4), round(float((ST.hold < 15).mean()), 4)]
OUT["stop_cost_under5min_fit"] = round(float(SF[SF.hold < 5].y.mean()), 4)
for d in (SF, ST): d["hb"] = pd.cut(d.hold, [-1, 5, 15, 60, 1e9], labels=False, right=False)
hw = diff(SF, ST, wt=reweight(ST, SF, ["hb"]))
OUT["stop_hold_reweight"] = {"within": hw, "mix_part": round(OUT["kind"]["stop"]["cost"]["d"] - hw["d"], 4)}
S = t[t.kind == "stop"].copy(); S["per"] = np.where(S.date < "2026-11-20", "pre1120", np.where(S.win == "FIT", "fit1120_25", S.win))
S["xc"] = S.xslip * 100; S["xsR"] = S.xslip / S.risk
OUT["stop_slip"] = {k: {"n": len(g), "sessions": int(g.date.nunique()), "median_c": round(float(g.xc.median()), 2),
                        "at_or_better": round(float((g.xc <= 0).mean()), 3), "max_day_n": int(g.date.value_counts().max())} for k, g in S.groupby("per")}
P0, P1 = S[S.per == "pre1120"], S[S.per == "TEST"]
l, h = S[S.win == "FIT"].xc.quantile([.01, .99]); l2, h2 = S[S.win == "FIT"].xsR.quantile([.01, .99])
P0 = P0.assign(xcw=P0.xc.clip(l, h), xrw=P0.xsR.clip(l2, h2)); P1 = P1.assign(xcw=P1.xc.clip(l, h), xrw=P1.xsR.clip(l2, h2))
OUT["stop_slip_test_minus_pre1120"] = {"cents": diff(P0, P1, "xcw"), "R": diff(P0, P1, "xrw")}
ht = lambda d: d.strategy.str.contains("holdtr")
OUT["holdtr"] = {"stops_without": {"cost": diff(SF[~ht(SF)], ST[~ht(ST)]), "E": one(ST[~ht(ST)])},
                 "holdtr_only": {"E_fit": round(float(SF[ht(SF)].E.mean()), 4), "E_test": round(float(ST[ht(ST)].E.mean()), 4), "n": [int(ht(SF).sum()), int(ht(ST).sum())]}}
OUT["moved_share_of_stops"] = {w: round(float(g.moved.mean()), 4) for w, g in raw_stops.assign(win=np.where(raw_stops.date <= "2026-11-25", "FIT", np.where(raw_stops.date <= "2026-12-01", "GAP", "TEST"))).groupby("win")}
# entry delay: decision-bar close (bar_time + 1 min, ET) to entry fill
for nm, d in (("FIT", F), ("TEST", T)):
    et = pd.to_datetime(d.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
    bt = d.bar_time.astype(int); close = et.dt.normalize() + pd.to_timedelta((bt // 100) * 60 + bt % 100 + 1, unit="m")
    OUT.setdefault("entry_delay_s_median", {})[nm] = round(float((et - close).dt.total_seconds().median()), 1)

# ---------- variant: cell shares re-drawn with the sessions (the track's convention) ----------
def cellmat(d, col, keys, dates, cats):
    k = d[keys].astype(str).agg("|".join, axis=1)
    S = pd.crosstab(d.date, k, values=d[col], aggfunc="sum").reindex(index=dates, columns=cats).fillna(0).to_numpy()
    N = pd.crosstab(d.date, k).reindex(index=dates, columns=cats).fillna(0).to_numpy()
    return S, N
def cnt(idx, n):
    c = np.zeros((len(idx), n)); np.add.at(c, (np.repeat(np.arange(len(idx)), idx.shape[1]), idx.ravel()), 1); return c
def rw_draws(src, sd, sC, ref, rd, rC, keys, col="y"):
    cats = sorted(set(src[keys].astype(str).agg("|".join, axis=1)) | set(ref[keys].astype(str).agg("|".join, axis=1)))
    S, N = cellmat(src, col, keys, sd, cats); _, NR = cellmat(ref, col, keys, rd, cats)
    s_, n_, r_ = sC @ S, sC @ N, rC @ NR
    okk = (n_ > 0) & (r_ > 0); w = np.where(okk, r_, 0)
    return (np.where(okk, s_ / np.where(n_ > 0, n_, 1), 0) * w).sum(1) / w.sum(1)
CT, CF = cnt(IT, len(TD)), cnt(IF, len(FD))
bF = bmean(F, "y", FD, IF)[1]; bT = bmean(T, "y", TD, IT)[1]
OUT["within_fitw_range_redrawn_shares"] = rng90(rw_draws(T, TD, CT, F, FD, CF, K3) - bF)
OUT["within_testw_range_redrawn_shares"] = rng90(bT - rw_draws(F, FD, CF, T, TD, CT, K3))
OUT["mix_fitw_range_redrawn"] = rng90(bT - rw_draws(T, TD, CT, F, FD, CF, K3))
OUT["holiday_equal_mix_range_redrawn"] = rng90(rw_draws(H, TD, CT, E_, TD, CT, K3) - bmean(E_, "y", TD, IT)[1])
OUT["same_acct_setup_range_redrawn"] = rng90(bmean(t2, "y", TD, IT)[1] - rw_draws(f2, FD, CF, t2, TD, CT, ["as_"]))
OUT["stop_hold_within_range_redrawn"] = rng90(rw_draws(ST, TD, CT, SF, FD, CF, ["hb"]) - bmean(SF, "y", FD, IF)[1])
# E change FIT -> TEST (what the track's "E range" really is) vs E in TEST alone (A3)
def Echg(f, tt): return rng90(bmean(tt, "E", TD, IT)[1] - bmean(f, "E", FD, IF)[1])
OUT["E_change_range_FITtoTEST"] = {"all": Echg(F, T), "stop": Echg(SF, ST), "market": Echg(F[F.kind == "market"], T[T.kind == "market"]),
                                   "target": Echg(F[F.kind == "target"], T[T.kind == "target"]),
                                   **{"stop|" + pb: Echg(SF[SF.pb == pb], ST[ST.pb == pb]) for pb in ["5-10", "10-20", "20-50", "50-100", "100+"]}}
# same setup x account x kind ; same setup x kind any account
for nm, keys in (("acct_setup_kind", ["account", "strategy", "kind"]), ("setup_kind", ["strategy", "kind"])):
    kf = F[keys].astype(str).agg("|".join, axis=1); kt = T[keys].astype(str).agg("|".join, axis=1)
    a_, b_ = kf.value_counts(), kt.value_counts(); keep = [k for k in b_.index if b_[k] >= 20 and a_.get(k, 0) >= 20]
    f3, t3 = F[kf.isin(keep)].assign(kk=kf), T[kt.isin(keep)].assign(kk=kt)
    OUT["same_" + nm] = {"cells": len(keep), "share_test": round(len(t3) / len(T), 3),
                         "d": round(float(t3.y.mean() - np.average(f3.y, weights=reweight(f3, t3, ["kk"]))), 4),
                         "r_redrawn": rng90(bmean(t3, "y", TD, IT)[1] - rw_draws(f3, FD, CF, t3, TD, CT, ["kk"]))}
# quick-stop share inside the same setups (>= 30 stops each side)
a_, b_ = SF.strategy.value_counts(), ST.strategy.value_counts(); keep = [k for k in b_.index if b_[k] >= 30 and a_.get(k, 0) >= 30]
f4, t4 = SF[SF.strategy.isin(keep)], ST[ST.strategy.isin(keep)]
OUT["quick_stop_same_setups"] = {"setups": len(keep), "fit_at_test_w": round(float(np.average(f4.hold < 15, weights=reweight(f4, t4, ["strategy"]))), 4),
                                 "fit_raw": round(float((f4.hold < 15).mean()), 4), "test": round(float((t4.hold < 15).mean()), 4)}
OUT["stop_slip_at_or_better_tol"] = {k: round(float((g.xc <= 1e-6).mean()), 3) for k, g in S.groupby("per")}
OUT["cost_by_week_test"] = T.assign(wk=pd.to_datetime(T.date).dt.to_period("W-SAT").astype(str)).groupby("wk").agg(n=("y", "size"), cost=("y", "mean"), E=("E", "mean")).round(3).to_dict("index")
json.dump(OUT, open(HERE + "/check.json", "w"), indent=1, default=str)
print(json.dumps(OUT, indent=1, default=str))
