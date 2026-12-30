# Educational only — not financial advice
"""KH-04 skeptic STATS, part 1: own rebuild of the primary numbers + robustness of their statistics.

Source of every number: a bar study on 2-year history bars (DEV; first 88 HOLDOUT sessions) and Live session bars
(last 53 HOLDOUT sessions). Not Live trades, not a 2-year backtest. Trade rows: engine "KH-04 bar-return event study
with costs". The holdout was already scored once by the freeze stage; every row here that is not a plain rebuild of
a frozen cell is POST-HOC, counted, and cannot be a finalist.

Own code: does not import the builder's, analysts' or freeze scripts. Rebuilt from lower-level columns:
  target      top 25 up / down from today's move sizes (mv_u_atr / mv_d_atr), ties A-Z
  flags       REP5 / CNT5 / lag_last / last_side from the catalogue lists (catalogue.parquet, all blocks)
  bins        own percentile ranks of raw rr5 / or20 / atr_pct
  rankers     own percentile ranks of the nine raw features, own fit
  B1          own adjusted move from prices, own choice of the 5 matched controls, own excess
  trade form  own stop walk on the 1-minute O/H/L windows (win/*.npz), own LR8-strict cost

Run: /home/user/kh04-scratch/venv/bin/python code/skeptic_stats_1_rebuild.py
"""
import json, math, os, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = "/home/user/kh04-scratch"
OUT = os.path.join(RUN, "skeptic_stats")
os.makedirs(OUT, exist_ok=True)
DISC = "# Educational only — not financial advice\n"
BASE = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
ROWS = []


def wcsv(df, name):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(DISC); df.to_csv(f, index=False)


def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) < 3 or not x.std(ddof=1) > 0:
        return 0.0
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))


def nw_t(x, L):
    """Newey-West (Bartlett) t of the mean of a session series."""
    x = np.asarray(x, float); n = len(x); e = x - x.mean()
    v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def row(block, cell, label, ps, n=None, **kw):
    """ps = per-session Series (index session). Session-mean basis; best days = highest session values."""
    v = pd.Series(ps).dropna().astype(float)
    s = np.sort(v.values)[::-1]; tot = s.sum()
    wk = v.groupby(pd.to_datetime(v.index).strftime("%G-%V")).mean()
    mo = v.groupby(pd.Series(v.index, index=v.index).str[:7]).mean()
    r = dict(block=block, cell=cell, label=label, n=n, sessions=len(v), avg=s.mean(), wo_best=s[1:].mean(),
             wo_top2=s[2:].mean(), best_share=(s[0] / tot if tot > 0 else np.nan), day_t=tstat(v.values),
             ac1=float(np.corrcoef(v.values[1:], v.values[:-1])[0, 1]) if len(v) > 3 else np.nan,
             nw5_t=nw_t(v.values, 5), nw10_t=nw_t(v.values, 10), week_t=tstat(wk.values), weeks=len(wk),
             wo_best_week=float(v[~pd.to_datetime(v.index).strftime("%G-%V").isin([wk.idxmax()])].mean()),
             months=len(mo), months_pos=int((mo > 0).sum()), median=float(v.median()), pos_share=float((v > 0).mean()))
    r.update(kw); ROWS.append(r); return r


def twoway(df, col):
    """Pooled (event-weighted) mean with session-, symbol- and two-way-clustered t."""
    d = df[["session", "symbol", col]].dropna(); x = d[col].values; n = len(x); m = x.mean(); e = x - m
    vs = (pd.Series(e).groupby(d.session.values).sum() ** 2).sum() / n ** 2
    vy = (pd.Series(e).groupby(d.symbol.values).sum() ** 2).sum() / n ** 2
    vi = (e ** 2).sum() / n ** 2
    v2 = vs + vy - vi
    return dict(pooled=m, t_session=m / math.sqrt(vs), t_symbol=m / math.sqrt(vy), t_twoway=m / math.sqrt(v2) if v2 > 0 else np.nan,
                n=n, symbols=d.symbol.nunique())


def pr(g):
    return (g.rank(method="average") - 0.5) / len(g)


# ------------------------------------------------------------------------------------------------ load
cols = ["session", "symbol", "split", "dev_part", "tier", "gidx", "hist_gap", "lev_inv", "etb", "ssr", "kind",
        "mv_u_atr", "mv_d_atr", "y", "y_up", "y_dn", "y_pct", "CNT5", "REP5", "lag_last", "last_side", "pattern", "flip",
        "H", "H_pr", "m_e", "p_e", "px90", "mx90", "pxcl", "atr14", "beta", "spy_lr90", "spy_lrcl", "valid90", "validcl",
        "adj90", "e90", "ecl", "ctrl_n90", "fo20_signed", "one_r", "tl_valid", "ts_valid", "tl_gross_R", "ts_gross_R",
        "tl_R_lr8", "ts_R_lr8", "tl_R_strict", "ts_R_strict", "tl_stopped", "ts_stopped", "cost_tier", "prev_close",
        "elig_1", "elig_2", "elig_3", "elig_4", "elig_5"] + BASE + [f + "_pr" for f in BASE] + ["rr5_q5", "or20_q5", "atr_t3"]
U = pd.read_parquet(f"{DATA}/universe.parquet", columns=cols)
U["session"] = U.session.astype(str); U["split"] = U.split.astype(str)
for c in ["y", "y_up", "y_dn", "y_pct", "REP5", "hist_gap", "lev_inv", "etb", "ssr", "valid90", "validcl", "tl_valid", "ts_valid"]:
    U[c] = U[c].astype(bool)
U = U.sort_values(["session", "symbol"]).reset_index(drop=True)
assert U.session.min() >= "2025-03-31"
CAT = pd.read_parquet(f"{DATA}/catalogue.parquet"); CAT["session"] = CAT.session.astype(str)
CAT = CAT[CAT.top25.astype(bool)]
sess_all = sorted(CAT.session.unique()); sidx = {s: i for i, s in enumerate(sess_all)}
print("rows", len(U), "sessions with a catalogue", len(sess_all))

# ------------------------------------------------------------------------------------------------ own target
g = U.groupby("session")
U["o_ru"] = U.sort_values(["session", "mv_u_atr", "symbol"], ascending=[True, False, True]).groupby("session").cumcount().reindex(U.index)
U["o_rd"] = U.sort_values(["session", "mv_d_atr", "symbol"], ascending=[True, False, True]).groupby("session").cumcount().reindex(U.index)
U["oy_up"] = (U.o_ru < 25) & U.mv_u_atr.notna(); U["oy_dn"] = (U.o_rd < 25) & U.mv_d_atr.notna()
U["oy"] = U.oy_up | U.oy_dn
# ------------------------------------------------------------------------------------------------ own flags
best = CAT.sort_values(["session", "symbol", "move_atr"], ascending=[True, True, False]).drop_duplicates(["session", "symbol"])
best = best.assign(i=best.session.map(sidx), sd=np.where(best.side == "up", 1, -1))[["i", "symbol", "sd"]]
U["i"] = U.session.map(sidx)
cnt = np.zeros(len(U), int); ll = np.zeros(len(U), int); ls = np.zeros(len(U), int)
for k in range(1, 6):
    mk = U[["i", "symbol"]].merge(best.assign(i=best.i + k), on=["i", "symbol"], how="left").sd.values
    hit = ~np.isnan(mk); U[f"om_{k}"] = hit; cnt += hit
    first = hit & (ll == 0); ll[first] = k; ls[first] = mk[first].astype(int)
U["oCNT5"] = cnt; U["oREP5"] = cnt > 0; U["olag"] = ll; U["oside"] = ls
S = U[U.split.isin(["dev", "holdout"])].copy()
chk = dict(rows=len(S), y_mismatch=int((S.oy != S.y).sum()), cnt5_mismatch=int((S.oCNT5 != S.CNT5).sum()),
           lag_mismatch=int((S.olag != S.lag_last.fillna(0)).sum()), side_mismatch=int(((S.oside != S.last_side) & S.oREP5).sum()),
           holdout_rows=int((S.split == "holdout").sum()),
           holdout_cnt5_mismatch=int(((S.oCNT5 != S.CNT5) & (S.split == "holdout")).sum()))
print("own target / flag rebuild vs builder:", chk)
# own bins and percentile ranks
for f in BASE:
    S["o_" + f] = S.groupby("session")[f].transform(pr)
S["q_rr5"] = np.minimum((5 * S.o_rr5).astype(int), 4); S["q_or20"] = np.minimum((5 * S.o_or20).astype(int), 4)
S["t_atr"] = np.minimum((3 * S.o_atr_pct).astype(int), 2)
chk["bin_mismatch"] = int(((S.q_rr5 != S.rr5_q5) | (S.q_or20 != S.or20_q5) | (S.t_atr != S.atr_t3)).sum())
chk["pr_max_abs_diff"] = float(max((S["o_" + f] - S[f + "_pr"]).abs().max() for f in BASE))
print(chk)


# ------------------------------------------------------------------------------------------------ cells
def a5(df, flag="oREP5"):
    base = df.groupby("session").oy.mean() * 100
    r = df[df[flag]].groupby("session").oy.mean() * 100
    return r - base, r, base


def a6(df, keys=("q_rr5", "q_or20", "t_atr"), minother=3):
    keys = ["session"] + list(keys)
    d = df.assign(yy=df.oy.astype(float))
    r = d[d.oREP5].groupby(keys).yy.agg(sr="sum", nr="count")
    o = d[~d.oREP5].groupby(keys).yy.agg(so="sum", no="count")
    c = r.join(o, how="left").fillna(0); ok = c[c.no >= minother]
    ok = ok.assign(exp=ok.so / ok.no * ok.nr)
    s = ok.groupby("session")[["sr", "exp", "nr"]].sum()
    return 100 * (s.sr - s.exp) / s.nr, 100 * s.sr / s.nr, 100 * s.exp / s.nr, int(ok.nr.sum()), 1 - ok.nr.sum() / c.nr.sum()


def fit_lr(df, feats, ycol):
    from sklearn.linear_model import LogisticRegression
    m = LogisticRegression(C=1.0, max_iter=5000, tol=1e-9).fit(df[feats].values.astype(float), df[ycol].values.astype(int))
    return m


def recall(df, score, ycol, K):
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "y": df[ycol].values.astype(int), "s": score})
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    t["r"] = t.groupby("session").cumcount()
    return 100 * t[t.r < K].groupby("session").y.sum().reindex(t.session.unique()).fillna(0) / t.groupby("session").y.sum()


OB = ["o_" + f for f in BASE]; OM = [f"om_{k}" for k in range(1, 6)]
S["ocnt"] = S.oCNT5 / 5.0
for k in range(1, 6):
    S[f"om_{k}"] = S[f"om_{k}"].astype(float)
DEV = S[S.split == "dev"]; HO = S[S.split == "holdout"]
PS = {}
for block, fit, sc in (("dev", DEV[DEV.dev_part == "fit"], DEV[DEV.dev_part == "score"]), ("holdout", DEV, HO)):
    full = DEV if block == "dev" else HO
    mB = fit_lr(fit, OB, "oy"); mR = fit_lr(fit, OB + OM + ["ocnt"], "oy")
    sB = mB.decision_function(sc[OB].values); sR = mR.decision_function(sc[OB + OM + ["ocnt"]].values)
    rB = recall(sc, sB, "oy", 50); rR = recall(sc, sR, "oy", 50)
    row(block, "A1", "own rebuild: recall@50 B+R minus B, points", rR - rB, len(sc), level=rR.mean(), base=rB.mean())
    PS[(block, "A1")] = rR - rB
    d, r, b = a5(full)
    row(block, "A5", "own rebuild: P(mover | REP5) minus P(mover | all), points", d, int(full.oREP5.sum()), level=r.mean(), base=b.mean(), ratio=r.mean() / b.mean())
    PS[(block, "A5")] = d
    d6, r6, b6, n6, out6 = a6(full)
    row(block, "A6", "own rebuild: matched repeat rate minus no-history rate, points", d6, n6, level=r6.mean(), base=b6.mean(), ratio=r6.mean() / b6.mean(), outside=out6)
    PS[(block, "A6")] = d6
    # A4 % label
    mB4 = fit_lr(fit, OB, "y_pct"); mR4 = fit_lr(fit, OB + OM + ["ocnt"], "y_pct")
    d4 = recall(sc, mR4.decision_function(sc[OB + OM + ["ocnt"]].values), "y_pct", 50) - recall(sc, mB4.decision_function(sc[OB].values), "y_pct", 50)
    row(block, "A4", "own rebuild: recall@50 B+R minus B, % label", d4, len(sc)); PS[(block, "A4")] = d4

# ------------------------------------------------------------------------------------------------ own B1
S["o_adj"] = (np.log(S.px90 / S.p_e) - S.beta * S.spy_lr90) * S.p_e / S.atr14
S.loc[~S.valid90 | ~(S.p_e > 0), "o_adj"] = np.nan
chk["adj90_max_abs_diff"] = float((S.o_adj - S.adj90).abs().max())
ctrl_mean = np.full(len(S), np.nan); ctrl_n = np.zeros(len(S), int)
S = S.reset_index(drop=True)
for (s, q, t), gi in S[S.o_adj.notna()].groupby(["session", "q_rr5", "t_atr"]).groups.items():
    gi = np.asarray(gi); sub = S.loc[gi]
    pool = sub[sub.oCNT5 == 0].sort_values("symbol"); ev = sub[sub.oREP5]
    if not len(ev) or not len(pool):
        continue
    D = np.abs(ev.or20.values[:, None] - pool.or20.values[None, :])
    idx = np.argsort(D, axis=1, kind="stable")[:, :5]          # pool is A-Z, stable sort -> ties A-Z
    ctrl_mean[ev.index.values] = pool.o_adj.values[idx].mean(1); ctrl_n[ev.index.values] = idx.shape[1]
S["o_ctrl"] = ctrl_mean; S["o_e90"] = S.oside * (S.o_adj - S.o_ctrl)
EV = S[S.oREP5 & S.o_e90.notna()].copy()
chk["e90_max_abs_diff_own_controls"] = float((EV.o_e90 - EV.e90).abs().max())
chk["e90_rows_differing_gt_1e-9"] = int(((EV.o_e90 - EV.e90).abs() > 1e-9).sum())
chk["b1_events_dev"] = int((EV.split == "dev").sum()); chk["b1_events_holdout"] = int((EV.split == "holdout").sum())
for block in ("dev", "holdout"):
    e = EV[EV.split == block]
    row(block, "B1", "own rebuild (own controls): excess e_90, ATR", e.groupby("session").o_e90.mean(), len(e))
    PS[(block, "B1")] = e.groupby("session").o_e90.mean()

# ------------------------------------------------------------------------------------------------ own trade form (T-CONT)
def own_trades(ev):
    """Stop walk on 1-minute O/H/L from the entry bar; 1R = 0.25 x ATR14; stop first; gap through -> bar open; 90-minute exit."""
    out = []
    for s, e in ev.groupby("session"):
        z = np.load(f"{DATA}/win/{s}.npz", allow_pickle=True)
        pos = {x: j for j, x in enumerate(z["syms"])}
        O, H, L = z["O"], z["H"], z["L"]
        for sym, side, me, pe, px, mx, atr in zip(e.symbol, e.oside, e.m_e, e.p_e, e.px90, e.mx90, e.atr14):
            j = pos.get(sym)
            if j is None:
                out.append((s, sym, np.nan, False, np.nan)); continue
            R = 0.25 * atr; a = int(me) - 21; b = int(mx) - 21
            o, h, l = O[j, a:b + 1], H[j, a:b + 1], L[j, a:b + 1]
            stop = pe - side * R; fill = None
            for oo, hh, lo_ in zip(o, h, l):
                if np.isnan(oo):
                    continue
                if side > 0 and lo_ <= stop:
                    fill = min(stop, oo); break
                if side < 0 and hh >= stop:
                    fill = max(stop, oo); break
            stopped = fill is not None
            ex = fill if stopped else px
            gross = side * (ex - pe) / R
            strict = 2 * (0.01 + 1e-4 * pe) + 1.4e-4 * pe + (max(0.02, 4e-4 * ex) if stopped else 0.0)
            out.append((s, sym, gross, stopped, gross - strict / R))
    return pd.DataFrame(out, columns=["session", "symbol", "o_gross", "o_stopped", "o_strict"])


T = EV.merge(own_trades(EV), on=["session", "symbol"], how="left")
T["b_gross"] = np.where(T.oside > 0, T.tl_gross_R, T.ts_gross_R); T["b_strict"] = np.where(T.oside > 0, T.tl_R_strict, T.ts_R_strict)
T["b_lr8"] = np.where(T.oside > 0, T.tl_R_lr8, T.ts_R_lr8)
chk["trade_gross_max_abs_diff"] = float((T.o_gross - T.b_gross).abs().max())
chk["trade_strict_max_abs_diff"] = float((T.o_strict - T.b_strict).abs().max())
chk["trade_rows_gross_diff_gt_1e-6"] = int(((T.o_gross - T.b_gross).abs() > 1e-6).sum())
chk["trade_rows_strict_diff_gt_1e-3"] = int(((T.o_strict - T.b_strict).abs() > 1e-3).sum())
for block in ("dev", "holdout"):
    t = T[T.split == block]
    for nm, d in (("long", t[t.oside > 0]), ("short etb not ssr", t[(t.oside < 0) & t.etb & ~t.ssr])):
        for lab, c in (("before costs", "o_gross"), ("after LR8 (builder's cost column)", "b_lr8"), ("after LR8-strict (own cost)", "o_strict")):
            row(block, f"TCONT-{nm.split()[0]}", f"own stop walk: T-CONT {nm}, {lab}, R", d.groupby("session")[c].mean(), len(d),
                trade_avg=d[c].mean(), stopped=d.o_stopped.mean())
        PS[(block, f"TCONT-{nm.split()[0]}-strict")] = d.groupby("session").o_strict.mean()

# ------------------------------------------------------------------------------------------------ clustering by symbol, concentration, weighting
CL = []
S["a5x"] = 100 * (S.oy.astype(float) - S.groupby("session").oy.transform("mean"))
S["cellbase"] = S[~S.oREP5].groupby(["session", "q_rr5", "q_or20", "t_atr"]).oy.transform("mean")
cb = S[~S.oREP5].groupby(["session", "q_rr5", "q_or20", "t_atr"]).oy.agg(cb="mean", cn="count").reset_index()
S = S.merge(cb, on=["session", "q_rr5", "q_or20", "t_atr"], how="left")
S["a6x"] = np.where(S.cn >= 3, 100 * (S.oy.astype(float) - S.cb), np.nan)
for block in ("dev", "holdout"):
    d = S[(S.split == block) & S.oREP5]
    for cell, col, src in (("A5", "a5x", d), ("A6", "a6x", d), ("A5-lag1", "a5x", d[d.olag == 1]), ("A5-cnt3+", "a5x", d[d.oCNT5 >= 3])):
        CL.append(dict(block=block, cell=cell, unit="points", **twoway(src, col)))
    e = EV[EV.split == block]
    CL.append(dict(block=block, cell="B1", unit="ATR", **twoway(e, "o_e90")))
    t = T[T.split == block]
    CL.append(dict(block=block, cell="TCONT-long-strict", unit="R", **twoway(t[t.oside > 0], "o_strict")))
    CL.append(dict(block=block, cell="TCONT-short-strict", unit="R", **twoway(t[(t.oside < 0) & t.etb & ~t.ssr], "o_strict")))
CL = pd.DataFrame(CL); wcsv(CL, "cluster_twoway.csv")
print(CL.round(4).to_string())

# name concentration (checklist 4 / 9)
CONC = []
for block in ("dev", "holdout"):
    d = S[(S.split == block) & S.oREP5]
    by = d.groupby("symbol").agg(rep_rows=("oy", "size"), rep_hits=("oy", "sum"), a5x=("a5x", "sum")).sort_values("rep_rows", ascending=False)
    top20 = by.index[:20]; tophit = by.sort_values("a5x", ascending=False).index[:20]
    full = S[S.split == block]
    for lab, drop in (("without the 20 names with most repeat rows", top20), ("without the 20 names with the largest A5 contribution", tophit)):
        dd, r, b = a5(full[~full.symbol.isin(drop)])
        row(block, "A5-conc", f"POST-HOC A5 {lab}", dd, None, level=r.mean(), base=b.mean(), ratio=r.mean() / b.mean())
    e = EV[EV.split == block]; es = e.groupby("symbol").o_e90.sum()
    CONC.append(dict(block=block, names_with_a_repeat_row=len(by), top20_share_of_repeat_rows=by.rep_rows[:20].sum() / by.rep_rows.sum(),
                     top20_share_of_repeat_hits=by.rep_hits[:20].sum() / by.rep_hits.sum(),
                     top20_names=" ".join(top20), top20_contrib_share_of_A5_sum=by.a5x.sort_values(ascending=False)[:20].sum() / by.a5x.sum(),
                     b1_sum=es.sum(), b1_top5_names_abs_sum=es.abs().sort_values(ascending=False)[:5].sum(),
                     kinds_top20=json.dumps(full[full.symbol.isin(top20)].drop_duplicates("symbol").kind.astype(str).value_counts().to_dict())))
wcsv(pd.DataFrame(CONC), "name_concentration.csv"); print(pd.DataFrame(CONC).T.to_string())

# weighting of thin sessions: session-mean vs pooled vs sqrt(n)-weighted, on the small groups
W = []
for block in ("dev", "holdout"):
    full = S[S.split == block]
    for lab, m in (("REP5", full.oREP5), ("lag 1", full.olag == 1), ("CNT5 = 2", full.oCNT5 == 2), ("CNT5 3+", full.oCNT5 >= 3)):
        d = full[m]; g = d.groupby("session").oy; base = full.groupby("session").oy.mean()
        ses = (100 * g.mean()); n = g.size()
        W.append(dict(block=block, group=lab, rows=len(d), sessions=len(ses), names_per_session_median=float(n.median()), names_per_session_min=int(n.min()),
                      rate_session_mean=ses.mean(), rate_pooled=100 * d.oy.mean(), base_session_mean=100 * base.mean(), base_pooled=100 * full.oy.mean(),
                      ratio_session_mean=ses.mean() / (100 * base.reindex(ses.index).mean()), ratio_pooled=d.oy.mean() / full.oy.mean(),
                      sessions_with_fewer_than_5_names=int((n < 5).sum())))
    e = EV[EV.split == block]
    for lab, m in (("B1 all", e.oREP5), ("DB6 CNT5 3+", e.oCNT5 >= 3)):
        d = e[m]; g = d.groupby("session").o_e90
        W.append(dict(block=block, group=lab, rows=len(d), sessions=g.ngroups, names_per_session_median=float(g.size().median()), names_per_session_min=int(g.size().min()),
                      rate_session_mean=g.mean().mean(), rate_pooled=d.o_e90.mean(), sessions_with_fewer_than_5_names=int((g.size() < 5).sum()),
                      t_session_mean=tstat(g.mean().values), **{"t_" + k: v for k, v in twoway(d, "o_e90").items() if k.startswith("t_")}))
wcsv(pd.DataFrame(W), "weighting.csv"); print(pd.DataFrame(W).round(4).to_string())

# DEV vs HOLDOUT difference (Welch t on per-session values)
DH = []
for cell in ("A1", "A4", "A5", "A6", "B1", "TCONT-long-strict", "TCONT-short-strict"):
    a = PS[("dev", cell)].dropna().values; b = PS[("holdout", cell)].dropna().values
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    DH.append(dict(cell=cell, dev=a.mean(), holdout=b.mean(), diff=b.mean() - a.mean(), welch_t=(b.mean() - a.mean()) / se))
wcsv(pd.DataFrame(DH), "dev_vs_holdout.csv"); print(pd.DataFrame(DH).round(4).to_string())

R = pd.DataFrame(ROWS); wcsv(R, "rebuild_rows.csv")
pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 60)
print(R[["block", "cell", "label", "n", "sessions", "avg", "wo_best", "wo_top2", "best_share", "day_t", "ac1", "nw5_t", "nw10_t", "week_t", "wo_best_week", "months", "months_pos"]].round(4).to_string())
json.dump({"note": "Educational only — not financial advice", **chk}, open(os.path.join(OUT, "rebuild_checks.json"), "w"), indent=1)
pd.concat({f"{b}|{c}": v for (b, c), v in PS.items()}, axis=1).to_csv(os.path.join(DATA, "skeptic_stats_per_session.csv"))
print(json.dumps(chk, indent=1))
