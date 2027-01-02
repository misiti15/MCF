"""KH-20 analyst C: who the dropped names are, and the time profile (PREREG section 8, D1-D6) + own-code
recompute of L3 and L6.  BAR STUDY on Live session bars / 2-year history bars; no trade, no R.
Educational only - not financial advice.

Reads only the builder's files in /home/user/kh20-scratch/build/.  Own code: the survivor-style universe is
REBUILT here from raw facts and own moves (catalogue, percentiles, repeat flags, score, top-50 lists) and compared
with the builder's columns; the same function gives the put-back variants.
Run:  /home/user/kh20-scratch/venv/bin/python analyst_c_main.py
"""
from __future__ import annotations

import glob
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
from mcf.analytics.robust import day_t  # noqa: E402

S = "/home/user/kh20-scratch/build"
OUT = os.path.join(RUN, "analyst_c")
os.makedirs(OUT, exist_ok=True)
FACTS = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
COEF = json.load(open(os.path.join(ROOT, "research/kestrel/runs/2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json")))["holdout"]["main"]["B"]
RES: dict = {"configs": {}, "notes": []}


def tcdf2(t: float, df: int) -> float:
    """two-sided p of Student t (numerical integration; no scipy in the venv)."""
    if df <= 0 or not math.isfinite(t):
        return float("nan")
    x = np.linspace(0, abs(t), 20001)
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    y = c * (1 + x * x / df) ** (-(df + 1) / 2)
    return float(max(0.0, 1 - 2 * np.trapezoid(y, x)))


# ----------------------------------------------------------------------------------------------- load
st = pd.read_csv(f"{S}/sessions.csv")
ent = pd.read_csv(f"{S}/entities.csv", keep_default_na=False, na_values=[""])
UL = pd.read_parquet(f"{S}/universe_live.parquet")
live_s = st[(st.block == "LIVE") & st.scored_base].session.tolist()
rep_s = st[(st.block == "LIVE") & st.scored_repeat].session.tolist()
dist = dict(zip(st.session, st.dist_sessions))
assert len(live_s) == 57 and len(rep_s) == 52 and UL.session.min() >= "2026-10-06"
for c in UL.columns:
    if str(UL[c].dtype) == "boolean":
        UL[c] = UL[c].astype("float").where(UL[c].notna())  # nullable -> float with nan


# ----------------------------------------------------------------------------------------------- own rebuild
def rebuild(df: pd.DataFrame, drop_entities: set) -> pd.DataFrame:
    """Everything downstream rebuilt inside the universe 'df minus drop_entities' (PREREG sections 4-5)."""
    u = df[~df.entity.isin(drop_entities)][["session", "symbol", "entity", "gidx", "mv_up", "mv_dn"] + FACTS].copy()
    u = u.sort_values(["session", "symbol"]).reset_index(drop=True)
    g = u.groupby("session", sort=False)
    u["n_E"] = g.symbol.transform("size")
    for side in ("up", "dn"):
        # rank 1 = largest move, ties A-Z (rows are already A-Z inside a session: a stable sort keeps that)
        o = u.sort_values(["session", f"mv_{side}"], ascending=[True, False], kind="mergesort")
        o = o[np.isfinite(o[f"mv_{side}"])]
        u[f"rk_{side}"] = o.groupby("session", sort=False).cumcount().add(1).reindex(u.index).fillna(0).astype(int)
    u["y"] = u.rk_up.between(1, 25) | u.rk_dn.between(1, 25)
    score = np.full(len(u), COEF["intercept"])
    for f in FACTS:
        pr = (g[f].rank(method="average") - 0.5) / g[f].transform("count")
        u[f + "_pr"] = pr.fillna(0.5)
        score = score + COEF["coef"][f + "_pr"] * u[f + "_pr"].to_numpy()
    u["score"] = score
    for nm, col in (("score", "score"), ("or", "or20_pr"), ("gap", "gap_pr")):
        o = u.sort_values(["session", col], ascending=[True, False], kind="mergesort")
        u["top50_" + nm] = o.groupby("session", sort=False).cumcount().add(1).reindex(u.index) <= 50
    mem = set(zip(u.gidx[u.y], u.entity[u.y]))
    gmin = int(df.gidx.min())
    cnt = np.zeros(len(u), int)
    for k in range(1, 6):
        cnt += np.fromiter(((gi - k, e) in mem for gi, e in zip(u.gidx, u.entity)), bool, len(u)) & (u.gidx.to_numpy() - k >= gmin)
    u["cnt5"] = cnt
    u["rep5"] = cnt > 0
    return u


def rates(u: pd.DataFrame) -> pd.DataFrame:
    """Per session R1..R6 of PREREG section 6."""
    r = []
    for s, x in u.groupby("session", sort=True):
        ny, nE, nrep = int(x.y.sum()), len(x), int(x.rep5.sum())
        R1 = 100 * ny / nE
        R2 = 100 * (x.y & x.rep5).sum() / nrep if nrep else np.nan
        rec = lambda c: (x.y & x[c]).sum() / ny  # noqa: E731
        r.append(dict(session=s, n_E=nE, n_mov=ny, n_rep=nrep, R1=R1, R2=R2, R3=R2 / R1, A5=R2 - R1,
                      R4=rec("top50_or") / (50 / nE), R5=rec("top50_gap") / (50 / nE), R6=100 * rec("top50_score")))
    return pd.DataFrame(r).set_index("session")


def bias_stats(full: pd.Series, surv: pd.Series) -> dict:
    d = (full - surv).dropna()
    n = len(d)
    m = d.mean()
    sd = d.std(ddof=1)
    se = sd / math.sqrt(n)
    t = day_t(d.tolist())
    sgn = 1 if m >= 0 else -1
    o = (d * sgn).sort_values(ascending=False)  # largest in the direction of the mean first
    wo1 = d.drop(o.index[:1]).mean()
    wo2 = d.drop(o.index[:2]).mean()
    blocks = [d.iloc[i:i + 5].mean() for i in range(0, n, 5)]  # date order; a short last block stands alone
    ms = surv.loc[d.index].mean()
    return dict(sessions=n, mean_full=full.loc[d.index].mean(), mean_surv=ms, mean_d=m, rel_bias_pct=100 * m / ms,
                day_t=t, p_raw=tcdf2(t, n - 1), se=se, wo_best=wo1, wo_top2=wo2,
                best_day=str(o.index[0]), best_day_share=float(o.iloc[0] * sgn / d.sum()) if d.sum() else float("nan"),
                share_d0=float((d.abs() < 1e-12).mean()), n_nonzero=int((d.abs() >= 1e-12).sum()),
                block5_t=day_t(blocks), n_blocks=len(blocks),
                ci_lo=m - 2 * se, ci_hi=m + 2 * se, firm_none_band=0.03 * ms)


drop_sl = set(UL.entity[UL.in_slist == 0])
assert drop_sl == {"KVUE", "ROKU", "VRNS", "INDV", "VAL"}, drop_sl
UT = rebuild(UL, set())
USL = rebuild(UL, drop_sl)

# check own rebuild against the builder's columns (names / flags exact, score to 1e-9)
chk = {}
for tag, own in (("t", UT), ("sl", USL)):
    b = UL[UL[f"n_E_{tag}"].notna()].sort_values(["session", "symbol"]).reset_index(drop=True)
    assert len(b) == len(own) and (b.symbol.values == own.symbol.values).all()
    chk[tag] = dict(rows=len(own),
                    y=int((b[f"y_{tag}"].astype(bool).values != own.y.values).sum()),
                    rep5=int((b[f"rep5_{tag}"].astype(bool).values != own.rep5.values).sum()),
                    cnt5=int((b[f"cnt5_{tag}"].astype(int).values != own.cnt5.values).sum()),
                    top50_score=int((b[f"top50_score_{tag}"].astype(bool).values != own.top50_score.values).sum()),
                    top50_or=int((b[f"top50_or_{tag}"].astype(bool).values != own.top50_or.values).sum()),
                    top50_gap=int((b[f"top50_gap_{tag}"].astype(bool).values != own.top50_gap.values).sum()),
                    score_maxdiff=float(np.abs(b[f"score_{tag}"].values - own.score.values).max()))
RES["own_rebuild_vs_builder_mismatches"] = chk
print("own rebuild vs builder:", chk)

RT, RSL = rates(UT), rates(USL)
per = RT.add_suffix("_true").join(RSL.add_suffix("_slist"))
per["dist_sessions"] = [dist[s] for s in per.index]
dr = UL[UL.in_slist == 0].groupby("session").symbol.agg(lambda v: " ".join(sorted(v)))
per["dropped_in_E"] = dr.reindex(per.index).fillna("")
per["n_dropped_in_E"] = per.dropped_in_E.str.split().str.len()
for R in ("R1", "R2", "R3", "R4", "R5", "R6"):
    per["d_" + R] = per[R + "_true"] - per[R + "_slist"]
per.loc[~per.index.isin(rep_s), ["d_R2", "d_R3"]] = np.nan
per.round(6).to_csv(f"{OUT}/per_session_live.csv")

CFG = {"L1": ("R1", live_s), "L3": ("R3", rep_s), "L5": ("R5", live_s), "L6": ("R6", live_s)}
top5 = UL[UL.in_slist == 0].groupby("entity").size().sort_values(ascending=False).index.tolist()
putback = {e: rates(rebuild(UL, drop_sl - {e})) for e in top5}
for cfg, (R, ss) in CFG.items():
    b = bias_stats(RT.loc[ss, R], RSL.loc[ss, R])
    pb = {e: float((RT.loc[ss, R] - putback[e].loc[ss, R]).mean()) for e in top5}
    b["putback_mean_d"] = pb
    b["putback_range"] = [min(pb.values()), max(pb.values())]
    big = top5[0]
    b["sign_holds_wo_top2"] = bool(np.sign(b["wo_top2"]) == np.sign(b["mean_d"]) and b["wo_top2"] != 0)
    b["sign_holds_largest_putback"] = bool(np.sign(pb[big]) == np.sign(b["mean_d"]) and pb[big] != 0)
    firm_sign = b["sign_holds_wo_top2"] and b["sign_holds_largest_putback"]
    fn = abs(b["rel_bias_pct"]) < 2 and b["ci_lo"] > -b["firm_none_band"] and b["ci_hi"] < b["firm_none_band"]
    # Holm over 12: C holds only some of the 12 p-values, so bound it: best case p x 1, worst case p x 12
    p = b["p_raw"]
    if p * 12 < 0.05 and firm_sign and abs(b["block5_t"]) >= 2:
        cls = "MATERIAL" if abs(b["rel_bias_pct"]) >= 10 else "FIRM-SMALL"
    elif fn:
        cls = "FIRM-NONE"
    elif p < 0.05 and p * 12 >= 0.05 and firm_sign and abs(b["block5_t"]) >= 2:
        cls = "depends on Holm rank (A/B hold the other p-values); else UNSTABLE"
    else:
        cls = "UNSTABLE"
    b["class_by_C"] = cls
    b["firm_none_test"] = bool(fn)
    RES["configs"][cfg] = b
    print(cfg, {k: (round(v, 5) if isinstance(v, float) else v) for k, v in b.items()})

# A5 (difference) beside the ratio, TRUE universe
RES["true_levels"] = {k: float(RT.loc[rep_s if k in ("R2", "R3", "A5") else live_s, k].mean()) for k in ("R1", "R2", "R3", "A5", "R4", "R5", "R6")}
RES["slist_levels"] = {k: float(RSL.loc[rep_s if k in ("R2", "R3", "A5") else live_s, k].mean()) for k in ("R1", "R2", "R3", "A5", "R4", "R5", "R6")}
print("TRUE levels", RES["true_levels"])

# ----------------------------------------------------------------------------------------------- D1 who
packs = {}
for f in sorted(glob.glob(f"{S}/daily/*.parquet")):
    s = os.path.basename(f)[:10]
    assert "2025-03-01" <= s <= "2026-12-31"
    packs[s] = pd.read_parquet(f, columns=["symbol", "close", "dv", "high", "low", "n_bars"] if s >= "2026-10-06" else ["symbol"])
E = ent.set_index("symbol")


def reason(sym: str) -> str:
    e = E.loc[sym]
    if e.list_status == "off_list":
        return "rename carried" if isinstance(e.successor, str) and e.successor else "off the list"
    if e.list_status == "inactive":
        return "inactive"
    if e.cand_fail_reason == "exchange":
        return "exchange"
    if e.cand_fail_reason == "not_tradable":
        return "not tradable"
    if e.cand_fail_reason == "ptp":
        return "partnership flag"
    return "kept"


E["reason"] = [reason(s) for s in E.index]
rows = []
for s in live_s:
    p = packs[s]
    rp = E.reason.reindex(p.symbol).value_counts()
    re_ = E.reason.reindex(UL.symbol[UL.session == s]).value_counts()
    tg = E.loc[[x for x in p.symbol if E.reason.get(x) == "off the list"], "type_guess"].value_counts()
    row = dict(session=s, dist_sessions=dist[s], n_pack=len(p), n_E=int((UL.session == s).sum()))
    for k in ("off the list", "rename carried", "inactive", "exchange", "not tradable", "partnership flag"):
        row[f"pack_{k}"] = int(rp.get(k, 0))
        row[f"E_{k}"] = int(re_.get(k, 0))
    for k in ("pinned", "distress", "other"):
        row[f"pack_offlist_{k}"] = int(tg.get(k, 0))
    rows.append(row)
D1 = pd.DataFrame(rows)
D1.to_csv(f"{OUT}/d1_per_session.csv", index=False)
print(D1.describe().loc[["mean", "min", "max"]].T.to_string())

# list of names: every not-kept symbol seen in a Live pack, with a bars-only profile from its Live pack sessions
live_all = pd.concat([packs[s].assign(session=s) for s in live_s], ignore_index=True)
live_all["range_pct"] = 100 * (live_all.high - live_all.low) / live_all.close
prof = live_all.groupby("symbol").agg(live_pack_sessions=("session", "size"), first_live=("session", "min"), last_live=("session", "max"),
                                      med_close=("close", "median"), med_dollar_vol=("dv", "median"), med_min_bars=("n_bars", "median"),
                                      med_range_pct=("range_pct", "median"))
nk = E[(E.reason != "kept") & E.index.isin(prof.index)].join(prof)
el = UL.groupby("symbol").agg(live_elig_sessions=("session", "size"), elig_first=("session", "min"), elig_last=("session", "max"),
                              movers_true=("y_t", "sum"), rep_flag_sessions=("rep5_t", "sum"), top50_score_sessions=("top50_score_t", "sum"),
                              top50_or_sessions=("top50_or_t", "sum"), top50_gap_sessions=("top50_gap_t", "sum"),
                              med_adv20_musd=("adv20", lambda v: v.median() / 1e6), med_atr_pct=("atr_pct", "median"), med_prev_close=("prev_close", "median"))
nk = nk.join(el)
nk["live_elig_sessions"] = nk.live_elig_sessions.fillna(0).astype(int)
nk["sessions_after_last_pack"] = [dist[x] for x in nk.last_live]
# liquidity part of a live-style gate, from bars (config/default.yaml: min_price 5, core $5M / extended $1M a day)
nk["gate_price5"] = nk.med_close >= 5
nk["gate_core_5m"] = nk.med_dollar_vol >= 5e6
nk["gate_ext_1m"] = nk.med_dollar_vol >= 1e6
nk["study_floor_95m"] = nk.live_elig_sessions > 0
cols = ["entity", "reason", "list_status", "cand_fail_reason", "type_guess", "first_pack", "last_pack", "live_pack_sessions", "first_live", "last_live",
        "sessions_after_last_pack", "last_price", "ret20_last", "last10_tr_pct", "med_close", "med_dollar_vol", "med_min_bars", "med_range_pct",
        "gate_price5", "gate_core_5m", "gate_ext_1m", "study_floor_95m", "live_elig_sessions", "elig_first", "elig_last", "movers_true",
        "rep_flag_sessions", "top50_score_sessions", "top50_or_sessions", "top50_gap_sessions", "med_adv20_musd", "med_atr_pct", "med_prev_close"]
nk[cols].sort_values(["reason", "live_elig_sessions", "med_dollar_vol"], ascending=[True, False, False]).round(4).to_csv(f"{OUT}/dropped_names.csv")
off = nk[nk.reason == "off the list"]
RES["D1"] = {
    "live_pack_symbols_not_kept_by_reason": nk.reason.value_counts().to_dict(),
    "off_list_in_live_packs": int(len(off)),
    "off_list_type_guess": off.type_guess.value_counts().to_dict(),
    "off_list_gate": {"price>=5": int(off.gate_price5.sum()), "dollar_vol>=5M (core)": int((off.gate_price5 & off.gate_core_5m).sum()),
                      "dollar_vol>=1M (extended)": int((off.gate_price5 & off.gate_ext_1m).sum()),
                      "ever eligible (>= $95M, ATR>=1%)": int(off.study_floor_95m.sum())},
    "off_list_median_dollar_vol": float(off.med_dollar_vol.median()), "off_list_median_close": float(off.med_close.median()),
    "all_live_pack_median_dollar_vol": float(prof.med_dollar_vol.median()), "all_live_pack_median_close": float(prof.med_close.median()),
    "per_session_pack_off_list": {"mean": float(D1["pack_off the list"].mean()), "max": int(D1["pack_off the list"].max()), "first": int(D1["pack_off the list"].iloc[0]), "last": int(D1["pack_off the list"].iloc[-1])},
    "per_session_E_off_list": {"mean": float(D1["E_off the list"].mean()), "max": int(D1["E_off the list"].max()), "sessions_with_any": int((D1["E_off the list"] > 0).sum())},
    "per_session_E_by_reason_mean": {k: float(D1[f"E_{k}"].mean()) for k in ("off the list", "rename carried", "inactive", "exchange", "not tradable", "partnership flag")},
    "per_session_pack_by_reason_mean": {k: float(D1[f"pack_{k}"].mean()) for k in ("off the list", "rename carried", "inactive", "exchange", "not tradable", "partnership flag")},
}
print(json.dumps(RES["D1"], indent=1))


# ----------------------------------------------------------------------------------------------- D2 time slope
def slope(x: np.ndarray, y: np.ndarray) -> dict:
    """OLS y = a + b x; slope per 21 sessions, plain t, and a t with a Newey-West (10 lags) standard error,
    because neighbouring sessions share the same dropped names."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    xc = x - x.mean()
    b = (xc * y).sum() / (xc ** 2).sum()
    a = y.mean() - b * x.mean()
    e = y - a - b * x
    se = math.sqrt((e ** 2).sum() / (n - 2) / (xc ** 2).sum())
    o = np.argsort(x)
    u = (xc * e)[o]
    L = 10
    s = (u ** 2).sum() + 2 * sum((1 - k / (L + 1)) * (u[k:] * u[:-k]).sum() for k in range(1, L + 1))
    se_nw = math.sqrt(max(s, 0)) / (xc ** 2).sum()
    return dict(n=n, intercept=a, slope_per_session=b, slope_per_21=21 * b, t=b / se if se else float("nan"),
                t_newey_west10=b / se_nw if se_nw else float("nan"), mean_y=float(y.mean()))


D1["share_E_pct"] = 100 * D1["E_off the list"] / D1.n_E
D1["share_pack_pct"] = 100 * D1["pack_off the list"] / D1.n_pack
RES["D2"] = {"E_share_pct_vs_dist": slope(D1.dist_sessions, D1.share_E_pct), "pack_share_pct_vs_dist": slope(D1.dist_sessions, D1.share_pack_pct)}
# through-origin version (share must be 0 at distance 0) for the model
for k, c in (("E", "share_E_pct"), ("pack", "share_pack_pct")):
    x, y = D1.dist_sessions.to_numpy(float), D1[c].to_numpy(float)
    RES["D2"][f"{k}_slope_through_origin_per_21"] = float(21 * (x * y).sum() / (x * x).sum())
# thirds
D1["third"] = np.repeat(["early (far)", "middle", "late (near)"], 19)
RES["D2"]["by_third"] = D1.groupby("third", sort=False).agg(sessions=("session", "size"), first=("session", "min"), last=("session", "max"), mean_dist=("dist_sessions", "mean"),
                                                            E_share_pct=("share_E_pct", "mean"), pack_share_pct=("share_pack_pct", "mean"),
                                                            E_dropped=("E_off the list", "mean"), pack_dropped=("pack_off the list", "mean")).round(4).reset_index().to_dict("records")
# 2-year tier, visible later-gone names (P-GONE removed) by distance: descriptive only
dps = pd.read_csv(f"{S}/dropped_per_session.csv")
y2 = dps[(dps.block == "2Y") & dps.good & dps.n_E.notna()].copy()
y2["share_E_pct"] = 100 * y2.n_E_drop_pgone / y2.n_E
y2["share_pack_pct"] = 100 * y2.n_pack_drop_pgone / y2.n_pack
RES["D2"]["2y_pgone_E_share_pct_vs_dist"] = slope(y2.dist_sessions, y2.share_E_pct)
RES["D2"]["2y_pgone_pack_share_pct_vs_dist"] = slope(y2.dist_sessions, y2.share_pack_pct)
tp = pd.concat([D1[["session", "dist_sessions", "n_pack", "n_E"]].assign(tier="Live session bars", rule="S-LIST (off the list)", dropped_pack=D1["pack_off the list"], dropped_E=D1["E_off the list"],
                                                                        share_pack_pct=D1.share_pack_pct, share_E_pct=D1.share_E_pct),
                y2[["session", "dist_sessions", "n_pack", "n_E"]].assign(tier="2-year history bars", rule="P-GONE (off the list or inactive; visible part only)", dropped_pack=y2.n_pack_drop_pgone,
                                                                        dropped_E=y2.n_E_drop_pgone, share_pack_pct=y2.share_pack_pct, share_E_pct=y2.share_E_pct)])
print(json.dumps(RES["D2"], indent=1, default=float))


# ----------------------------------------------------------------------------------------------- D3 shares and pooled rates
def pooled(x: pd.DataFrame, flag: str, ycol: str, rcol: str) -> dict:
    out = {}
    for nm, sub in (("dropped", x[x[flag]]), ("kept", x[~x[flag]])):
        nr = int(sub[rcol].sum())
        out[nm] = dict(rows=len(sub), names=int(sub.entity.nunique()), sessions=int(sub.session.nunique()), movers=int(sub[ycol].sum()),
                       mover_rate_pct=100 * sub[ycol].mean(), rep_rows=nr, rep_share_pct=100 * sub[rcol].mean(),
                       rep_movers=int((sub[ycol] & sub[rcol]).sum()), repeat_rate_pct=100 * (sub[ycol] & sub[rcol]).sum() / nr if nr else float("nan"))
        out[nm]["ratio"] = out[nm]["repeat_rate_pct"] / out[nm]["mover_rate_pct"] if out[nm]["mover_rate_pct"] else float("nan")
    return out


def paired_days(x: pd.DataFrame, flag: str, col: str, cond: str | None = None) -> dict:
    """per-session (rate of dropped names - rate of kept names), sessions with at least one dropped row."""
    if cond:
        x = x[x[cond]]
    v = {}
    for s, g in x.groupby("session"):
        a, b = g[g[flag]][col], g[~g[flag]][col]
        if len(a) and len(b):
            v[s] = 100 * (a.mean() - b.mean())
    d = pd.Series(v).sort_index()
    if len(d) < 3:
        return dict(sessions=len(d))
    o = d.sort_values(ascending=(d.mean() < 0))
    return dict(sessions=len(d), mean_diff_pts=d.mean(), day_t=day_t(d.tolist()), wo_best=d.drop(o.index[:1]).mean(), wo_top2=d.drop(o.index[:2]).mean(),
                best_day=str(o.index[0]), best_day_share=float(o.iloc[0] / d.sum()) if d.sum() else float("nan"))


L = UL.copy()
L["dropped"] = L.in_slist == 0
for c in ("y_t", "rep5_t", "top50_score_t", "top50_or_t", "top50_gap_t"):
    L[c] = L[c].astype(bool)
Lr = L[L.session.isin(rep_s)]
sh = {}
for nm, x, c in (("eligible names E(s)", L, None), ("TRUE catalogue (movers)", L, "y_t"), ("top 50 by 09:50 score", L, "top50_score_t"), ("top 50 by opening range", L, "top50_or_t"),
                 ("top 50 by gap", L, "top50_gap_t"), ("eligible names, repeat-scored sessions", Lr, None), ("repeat-flag names (REP5)", Lr, "rep5_t")):
    z = x if c is None else x[x[c]]
    sh[nm] = dict(rows=len(z), dropped_rows=int(z.dropped.sum()), share_pct=100 * z.dropped.mean(), sessions=int(z.session.nunique()))
RES["D3"] = {"share_of_lists": sh, "pooled_base_all57": pooled(L, "dropped", "y_t", "rep5_t"), "pooled_repeat_scored52": pooled(Lr, "dropped", "y_t", "rep5_t"),
             "per_session_diff_mover_rate": paired_days(L, "dropped", "y_t"), "per_session_diff_repeat_rate": paired_days(Lr, "dropped", "y_t", "rep5_t"),
             "per_session_diff_rep_share": paired_days(Lr, "dropped", "rep5_t"),
             "per_session_diff_top50_score_share": paired_days(L, "dropped", "top50_score_t"),
             "per_session_diff_top50_or_share": paired_days(L, "dropped", "top50_or_t"), "per_session_diff_top50_gap_share": paired_days(L, "dropped", "top50_gap_t")}
# same restricted to the 24 sessions where a dropped name is eligible (kept names of the same days)
s24 = sorted(L.session[L.dropped].unique())
RES["D3"]["pooled_same_24_sessions"] = pooled(L[L.session.isin(s24)], "dropped", "y_t", "rep5_t")
# per dropped entity
pe = L[L.dropped].groupby("entity").agg(elig_sessions=("session", "size"), first=("session", "min"), last=("session", "max"), movers=("y_t", "sum"), up=("y_up_t", "sum"), dn=("y_dn_t", "sum"),
                                        rep_rows=("rep5_t", "sum"), top50_score=("top50_score_t", "sum"), top50_or=("top50_or_t", "sum"), top50_gap=("top50_gap_t", "sum"),
                                        med_price=("prev_close", "median"), med_adv_musd=("adv20", lambda v: v.median() / 1e6), med_atr_pct=("atr_pct", "median"),
                                        max_gap_atr=("gap", "max"), med_score_pr=("score_t", "median"))
pe["rep_movers"] = L[L.dropped & L.rep5_t & L.y_t].groupby("entity").size().reindex(pe.index).fillna(0).astype(int)
RES["D3"]["per_entity"] = pe.round(3).reset_index().to_dict("records")
print(pe.round(3).to_string())
print(json.dumps({k: v for k, v in RES["D3"].items() if k != "per_entity"}, indent=1, default=float))

# ----------------------------------------------------------------------------------------------- D4 bias by date third
d4 = []
for cfg, (R, ss) in CFG.items():
    d = (RT.loc[ss, R] - RSL.loc[ss, R])
    k = len(ss)
    cut = [0, (k + 2) // 3, (k + 2) // 3 + (k + 1) // 3, k]
    for i, nm in enumerate(("early (far)", "middle", "late (near)")):
        z = d.iloc[cut[i]:cut[i + 1]]
        d4.append(dict(config=cfg, rate=R, third=nm, sessions=len(z), first=z.index[0], last=z.index[-1], mean_dist=float(np.mean([dist[s] for s in z.index])),
                       mean_d=z.mean(), day_t=day_t(z.tolist()), sessions_d_nonzero=int((z.abs() > 1e-12).sum()),
                       dropped_name_sessions=int(per.loc[z.index, "n_dropped_in_E"].sum()), mean_surv=RSL.loc[z.index, R].mean()))
    sl = slope(np.array([dist[s] for s in ss]), d.to_numpy())
    RES.setdefault("D4_slope_d_vs_dist", {})[cfg] = sl
D4 = pd.DataFrame(d4)
RES["D4"] = D4.round(6).to_dict("records")
print(D4.round(5).to_string())

# ----------------------------------------------------------------------------------------------- D5 2-year tier
U2 = pd.read_parquet(f"{S}/universe_2y.parquet", columns=["session", "symbol", "entity", "gidx", "in_pgone", "hist_gap", "y_p", "rep5_p"])
assert U2.session.min() >= "2025-04-07" and U2.session.max() <= "2026-10-05"
U2["y_p"] = U2.y_p.astype(bool)
U2["rep5_p"] = U2.rep5_p.astype(bool)
U2["dropped"] = ~U2.in_pgone.astype(bool)
U2["status"] = E.list_status.reindex(U2.symbol).to_numpy()
U2["succ"] = E.successor.reindex(U2.symbol).notna().to_numpy()
D5 = {"pgone_removed_vs_kept_all373": pooled(U2, "dropped", "y_p", "rep5_p"),
      "per_session_diff_mover_rate": paired_days(U2, "dropped", "y_p"), "per_session_diff_repeat_rate": paired_days(U2, "dropped", "y_p", "rep5_p")}
U2["off"] = U2.dropped & (U2.status == "off_list")
U2["inact"] = U2.dropped & (U2.status == "inactive")
D5["pgone_off_list_only"] = pooled(U2[~U2.inact], "off", "y_p", "rep5_p")["dropped"]
D5["pgone_inactive_only"] = pooled(U2[~U2.off], "inact", "y_p", "rep5_p")["dropped"]
# KH-04 PH6 cut: symbols absent from every pack of the last 20 good sessions to 2026-12-23
good = st[st.good].session.tolist()
g1223 = [s for s in good if s <= "2026-12-23"]
last20 = set().union(*[set(packs[s].symbol) for s in g1223[-20:]])
U2["gone20"] = ~U2.symbol.isin(last20)
dev = U2[(U2.session >= "2025-04-07") & (U2.session <= "2026-05-21")]
D5["kh04_ph6_reproduction_DEV"] = pooled(dev, "gone20", "y_p", "rep5_p")
D5["gone20_all373"] = pooled(U2, "gone20", "y_p", "rep5_p")
U2["g_dead"] = U2.gone20 & (U2.status == "off_list") & ~U2.succ
U2["g_rename"] = U2.gone20 & (U2.status == "off_list") & U2.succ
U2["g_inact"] = U2.gone20 & (U2.status == "inactive")
U2["g_quiet"] = U2.gone20 & (U2.status == "active")
for blk, x in (("DEV", U2[(U2.session <= "2026-05-21")]), ("all373", U2)):
    D5[f"gone20_split_{blk}"] = {k: pooled(x, c, "y_p", "rep5_p")["dropped"] for k, c in
                                 (("dead (off the list)", "g_dead"), ("rename carried", "g_rename"), ("inactive on the list", "g_inact"), ("merely quiet (still active)", "g_quiet"))}
    D5[f"gone20_split_{blk}"]["still in the last 20 packs"] = pooled(x, "gone20", "y_p", "rep5_p")["kept"]
    D5[f"gone20_quiet_vs_dead_per_session_{blk}"] = {
        "dead_minus_still_there": paired_days(x[x.g_dead | ~x.gone20], "g_dead", "y_p"),
        "quiet_minus_still_there": paired_days(x[x.g_quiet | ~x.gone20], "g_quiet", "y_p")}
# mover rate by good sessions before the symbol's last pack appearance
gi = dict(zip(st.session[st.good], st.gidx[st.good].astype(int)))
lastpack_g = {}
for s in good:
    g = gi[s]
    for sym in packs[s].symbol:
        lastpack_g[sym] = g
U2["before_last"] = U2.symbol.map(lastpack_g) - U2.gidx
U2["bucket"] = pd.cut(U2.before_last, [-1, 5, 20, 10000], labels=["0-5", "6-20", "21+"])
tb = []
for nm, c in (("P-GONE removed (off the list or inactive)", "dropped"), ("gone from the last 20 packs: dead", "g_dead"), ("gone from the last 20 packs: merely quiet", "g_quiet")):
    for b, x in U2[U2[c]].groupby("bucket", observed=False):
        base = U2[U2.session.isin(x.session.unique()) & ~U2.dropped & ~U2.gone20].y_p.mean() * 100 if len(x) else float("nan")
        tb.append(dict(group=nm, sessions_before_last_pack=b, rows=len(x), names=int(x.entity.nunique()), sessions=int(x.session.nunique()), movers=int(x.y_p.sum()),
                       mover_rate_pct=100 * x.y_p.mean() if len(x) else float("nan"), rep_rows=int(x.rep5_p.sum()),
                       repeat_rate_pct=100 * (x.y_p & x.rep5_p).sum() / x.rep5_p.sum() if x.rep5_p.sum() else float("nan"), kept_rate_same_sessions_pct=base))
D5["by_sessions_before_last_pack"] = tb
pe2 = U2[U2.dropped].groupby("entity").agg(status=("status", "first"), rows=("session", "size"), first=("session", "min"), last=("session", "max"), movers=("y_p", "sum"), rep_rows=("rep5_p", "sum"))
pe2["rep_movers"] = U2[U2.dropped & U2.rep5_p & U2.y_p].groupby("entity").size().reindex(pe2.index).fillna(0).astype(int)
pe2["type_guess"] = E.type_guess.reindex(pe2.index)
pe2["last_pack"] = E.last_pack.reindex(pe2.index)
D5["pgone_per_entity"] = pe2.reset_index().to_dict("records")
RES["D5"] = D5
print(pe2.to_string())
print(pd.DataFrame(tb).round(3).to_string())
print(json.dumps({k: v for k, v in D5.items() if k not in ("pgone_per_entity", "by_sessions_before_last_pack")}, indent=1, default=float))

# ----------------------------------------------------------------------------------------------- D6 MODEL
# missing share(distance) = slope x distance (two slopes: OLS and through-origin, eligible names, Live block);
# bias of a pooled rate = share x (rate of dropped - rate of kept).  NOT a measurement.
p_live = RES["D3"]["pooled_repeat_scored52"]
p_live_b = RES["D3"]["pooled_base_all57"]
p_2y = D5["pgone_removed_vs_kept_all373"]
p_dead = D5["gone20_split_all373"]["dead (off the list)"]
p_still = D5["gone20_split_all373"]["still in the last 20 packs"]
srcs = {"Live dropped names (S-LIST, 5 entities)": (p_live_b["dropped"]["mover_rate_pct"] - p_live_b["kept"]["mover_rate_pct"], p_live["dropped"]["repeat_rate_pct"] - p_live["kept"]["repeat_rate_pct"],
                                                     p_live["dropped"]["rep_share_pct"] / p_live["kept"]["rep_share_pct"], p_live_b["kept"]["mover_rate_pct"], p_live["kept"]["repeat_rate_pct"]),
        "2-year visible later-gone names (P-GONE removed, 15 entities)": (p_2y["dropped"]["mover_rate_pct"] - p_2y["kept"]["mover_rate_pct"], p_2y["dropped"]["repeat_rate_pct"] - p_2y["kept"]["repeat_rate_pct"],
                                                                          p_2y["dropped"]["rep_share_pct"] / p_2y["kept"]["rep_share_pct"], p_2y["kept"]["mover_rate_pct"], p_2y["kept"]["repeat_rate_pct"]),
        "2-year 'gone from the last 20 packs AND off the list' names": (p_dead["mover_rate_pct"] - p_still["mover_rate_pct"], p_dead["repeat_rate_pct"] - p_still["repeat_rate_pct"],
                                                                        p_dead["rep_share_pct"] / p_still["rep_share_pct"], p_still["mover_rate_pct"], p_still["repeat_rate_pct"])}
mrows = []
for sl_nm, sl_v in (("OLS slope of the eligible dropped share (D2)", RES["D2"]["E_share_pct_vs_dist"]["slope_per_21"]), ("through-origin slope (D2)", RES["D2"]["E_slope_through_origin_per_21"]),
                    ("PREREG arithmetic prior 0.3% a quarter", 0.1)):
    for months in (3, 9, 15, 21):
        share = sl_v * months / 100  # fraction of eligible names missing
        for src, (dm, drr, repmult, keptm, keptr) in srcs.items():
            share_rep = share * repmult  # missing share among repeat-flag names
            b1 = share * dm
            b2 = share_rep * drr
            r1s, r2s = keptm, keptr
            r1t, r2t = keptm + b1, keptr + b2
            mrows.append(dict(slope_source=sl_nm, slope_pct_per_21_sessions=sl_v, months=months, missing_share_pct=100 * share, rates_from=src,
                              dropped_minus_kept_mover_pts=dm, dropped_minus_kept_repeat_pts=drr,
                              proj_bias_R1_pts_composition=b1, proj_bias_R1_pts_mechanical=-share * keptm, proj_bias_R2_pts=b2,
                              proj_rel_bias_R2_pct=100 * b2 / keptr, proj_bias_R3_ratio_composition=r2t / r1t - r2s / r1s,
                              proj_bias_R3_ratio_mechanical=(keptr + b2) / (keptm * (1 - share)) - keptr / keptm, label="MODEL, not a measurement"))
M = pd.DataFrame(mrows)
M.round(6).to_csv(f"{OUT}/model.csv", index=False)
print(M[M.slope_source.str.startswith("OLS")].round(4).to_string())
tp.round(5).to_csv(f"{OUT}/time_profile.csv", index=False)
D4.round(6).to_csv(f"{OUT}/d4_bias_by_third.csv", index=False)
RES["configs_scored_by_C"] = {"preregistered recomputes (not new)": ["L3", "L6"], "needed for D4 (A's and B's rows, recomputed)": ["L1", "L5"],
                              "descriptive looks": ["D1", "D2", "D3", "D4", "D5", "D6"]}
json.dump(RES, open(f"{OUT}/results.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("written", OUT)
