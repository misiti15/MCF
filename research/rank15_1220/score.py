"""RANK15-1220: live sessions-and-trades ranking score (pre-registered in PREREG.md). Report only.

    python research/rank15_1220/score.py --live LIVE_TRADES.parquet --features FEATURES.csv --status STATUS.json \
        --out research/rank15_1220

LIVE_TRADES = factory_1218 lot file (run 1, all 10 accounts, LR8 R, identical signals once, 10-06..12-18).
FEATURES = factory_1218 prelive/features.csv (2-year backtest avg R; only for the composite_1219 baseline / blend).
STATUS = rookie_1219 status.json (current config state per setup). No engine, no simulator, no locked block.
Educational only - not financial advice."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

C3_PRIOR, C3_K, SIG = -0.10, 150, 0.61
TAUS = [0.03, 0.05, 0.08, 0.12, 0.20]
CUTS = [("none", 0, 0), (">=20 trades", 20, 0), (">=30 trades", 30, 0), (">=45 trades", 45, 0), (">=60 trades", 60, 0),
        (">=90 trades", 90, 0), (">=120 trades", 120, 0), (">=2/session", 0, 2), (">=3/session", 0, 3)]
B = 2000
GREEN = "05 % green sessions (metric only)"
C3 = "17 C3-BAR2 shrunk (baseline)"
COMP = "18 composite_1219 winner (baseline)"


def bt_map(bt):
    return min(-0.096 + 0.52 * bt, 0.05)


def side_mean(lt, s, cutoff, side):
    o = lt[(lt.strategy != s) & (lt.date <= cutoff) & (lt.side_s == side)]
    return o["r"].mean() if len(o) >= 50 else C3_PRIOR


def card(d: pd.DataFrame) -> dict:
    """d = per-session rows (n trades, R total) in date order."""
    n, tot, S = d.n.sum(), d.R.sum(), len(d)
    dm = (d.R / d.n).to_numpy()
    avg = tot / n
    bi = d.R.idxmax()
    wob = (tot - d.R[bi]) / (n - d.n[bi]) if n > d.n[bi] else np.nan
    top = d.nlargest(2, "R")
    wo2 = (tot - top.R.sum()) / (n - top.n.sum()) if S > 2 and n > top.n.sum() else np.nan
    sd = dm.std(ddof=1) if S > 1 else np.nan
    mean_d = dm.mean()
    se = sd / math.sqrt(S) if S > 1 else np.nan
    t = mean_d / se if S > 2 and se > 0 else 0.0
    srt = np.sort(d.R.to_numpy())
    return dict(sessions=S, trades=int(n), totR=tot, avgR=avg, sess_mean=mean_d, med_sess=float(np.median(d.R)),
                green=float((d.R > 0).mean()), wo_best=wob, wo_top2=wo2, day_t=t,
                trim=srt[1:-1].mean() if S > 2 else np.nan, lb=mean_d - 1.2816 * se, se=se,
                best_share=d.R[bi] / tot if tot > 0 else np.nan,
                c3=n / (n + C3_K) * avg + C3_K / (n + C3_K) * C3_PRIOR)


def eb(prior, x, se2, tau):
    w = tau ** 2 / (tau ** 2 + se2)
    return w * x + (1 - w) * prior


def score_cols(c: dict, side_m: float, comp_prior: float) -> dict:
    out = {"01 total R (= R/session at fixed S)": c["totR"], "02 avg R per trade": c["avgR"],
           "03 session mean (per-session avg R)": c["sess_mean"], "04 median session R": c["med_sess"],
           GREEN: c["green"], "06 avg R w/o best day": c["wo_best"], "07 avg R w/o top 2 days": c["wo_top2"],
           "08 day t": c["day_t"], "09 trimmed session mean": c["trim"], "10 session-mean lower bound": c["lb"]}
    se2 = c["se"] ** 2 if not np.isnan(c["se"]) else SIG ** 2 / c["sessions"]
    for i, tau in enumerate(TAUS):
        out[f"{11 + i} shrunk session mean tau={tau}"] = eb(side_m, c["sess_mean"], se2, tau)
    out[C3] = c["c3"]
    out[COMP] = eb(comp_prior, c["avgR"], SIG ** 2 / c["sessions"], 0.04)
    out["19 blend: session mean + short-backtest prior"] = eb(comp_prior, c["sess_mean"], se2, 0.04)
    return out


def build(lt, feats, S, min_later):
    D = lt.groupby(["strategy", "date"]).agg(n=("r", "size"), R=("r", "sum")).reset_index().sort_values(["strategy", "date"])
    rows = []
    for s, g in D.groupby("strategy"):
        g = g.reset_index(drop=True)
        if len(g) < S + min_later:
            continue
        early, later = g.iloc[:S].reset_index(drop=True), g.iloc[S:].reset_index(drop=True)
        c = card(early)
        side = feats["side_s"].get(s)
        sm = side_mean(lt, s, early.date.iloc[-1], side)
        bt = feats["bt"].get(s, np.nan)
        cp = bt_map(bt) if (side == "short" and pd.notna(bt)) else sm
        lc = card(later)
        r = dict(setup=s, side=side, first=g.date.iloc[0], date_S=early.date.iloc[-1], side_m=sm, **c)
        r.update(score_cols(c, sm, cp))
        r.update(out_avg=lc["avgR"], out_per_sess=lc["totR"] / lc["sessions"], out_wo=lc["wo_best"],
                 out_sessions=lc["sessions"], out_trades=lc["trades"])
        rows.append(r)
    return pd.DataFrame(rows)


def rho_mat(P, Y):
    """Spearman along axis 1 for (B, n) arrays."""
    rp, ry = rankdata(P, axis=1), rankdata(Y, axis=1)
    rp -= rp.mean(1, keepdims=True)
    ry -= ry.mean(1, keepdims=True)
    den = np.sqrt((rp ** 2).sum(1) * (ry ** 2).sum(1))
    with np.errstate(invalid="ignore", divide="ignore"):
        return (rp * ry).sum(1) / den


def auc(p, lab):
    ok = ~np.isnan(p) & ~np.isnan(lab)
    p, lab = p[ok], lab[ok].astype(bool)
    if lab.all() or (~lab).all():
        return np.nan
    r = rankdata(p)
    n1 = lab.sum()
    return (r[lab].sum() - n1 * (n1 + 1) / 2) / (n1 * (~lab).sum())


def cv_tau(df, rng):
    folds = rng.permutation(len(df)) % 5
    pred = np.full(len(df), np.nan)
    pick = []
    cols = [f"{11 + i} shrunk session mean tau={t}" for i, t in enumerate(TAUS)]
    y = df.out_avg.to_numpy()
    for f in range(5):
        tr = folds != f
        best = max(cols, key=lambda c: rho_mat(df[c].to_numpy()[tr][None], y[tr][None])[0])
        pick.append(best.split("=")[1])
        pred[~tr] = df[best].to_numpy()[~tr]
    return pred, pick


def evaluate(df, scores, label, rng, boots=None):
    n = len(df)
    if boots is None:
        boots = rng.integers(0, n, size=(B, n))
    res, bdict = [], {}
    for outc in ("out_avg", "out_per_sess"):
        y = df[outc].to_numpy()
        Yb = y[boots]
        for sc in scores:
            p = df[sc].to_numpy(float).copy()
            p[np.isnan(p)] = np.nanmin(p) - 1 if np.isfinite(np.nanmin(p)) else 0  # missing w/o-best -> bottom
            rho = rho_mat(p[None], y[None])[0]
            br = rho_mat(p[boots], Yb)
            bdict[(outc, sc)] = br
            top = np.argsort(-p, kind="stable")[:10]
            true = set(np.argsort(-df.out_avg.to_numpy(), kind="stable")[:10])
            res.append(dict(panel=label, outcome=outc, score=sc, n=n, rho=rho, rho_lo=np.nanpercentile(br, 2.5),
                            rho_hi=np.nanpercentile(br, 97.5),
                            auc_wo_pos=auc(p, (df.out_wo > 0).astype(float).where(df.out_wo.notna()).to_numpy()),
                            top10_overlap=len(true & set(top)) if n >= 20 else np.nan,
                            top10_later_avg=df.out_avg.to_numpy()[top].mean() if n >= 20 else np.nan,
                            panel_later_avg=df.out_avg.mean()))
    R = pd.DataFrame(res)
    d = []
    for (outc, sc), br in bdict.items():
        dr = br - bdict[(outc, C3)]
        d.append(dict(outcome=outc, score=sc, d_rho=np.nanmean(dr), d_lo=np.nanpercentile(dr, 2.5),
                      d_hi=np.nanpercentile(dr, 97.5)))
    return R.merge(pd.DataFrame(d), on=["outcome", "score"])


def main():
    ap = argparse.ArgumentParser()
    for a in ("--live", "--features", "--status", "--out"):
        ap.add_argument(a, required=True)
    a = ap.parse_args()
    out = Path(a.out)
    rng = np.random.default_rng(1220)
    lt = pd.read_parquet(a.live)
    lt["date"] = lt["date"].astype(str).str[:10]
    f = pd.read_csv(a.features).set_index("setup")
    tside = lt.groupby("strategy")["side"].agg(lambda x: "short" if (x < 0).mean() >= 0.5 else "long")
    side_s = f["side"].reindex(tside.index).fillna(tside)
    lt["side_s"] = lt["strategy"].map(side_s)
    feats = dict(side_s=side_s.to_dict(), bt=f["bt_avg"].to_dict())
    status = json.load(open(a.status))
    summary = {"lots": len(lt), "setups": int(lt.strategy.nunique()), "dates": [lt.date.min(), lt.date.max()]}
    allcut, panels = [], {}
    for S, ml, tag in ((15, 5, "S15"), (20, 5, "S20"), (15, 3, "S15-later3")):
        df = build(lt, feats, S, ml)
        df["16 shrunk session mean, tau by 5-fold CV"], picks = cv_tau(df, rng)
        scores = [c for c in df.columns if c[:2].isdigit()]
        scores = sorted(scores, key=lambda c: int(c[:2]))
        panels[tag] = df
        summary[tag] = dict(n=len(df), cv_tau_picks=picks, later_avg_mean=float(df.out_avg.mean()),
                            later_pos=float((df.out_avg > 0).mean()), later_wo_pos=float((df.out_wo > 0).mean()))
        R = evaluate(df, scores, tag, rng)
        R.to_csv(out / f"scores_{tag}.csv", index=False, float_format="%.4f")
        df.to_csv(out / f"panel_{tag}.csv", index=False, float_format="%.5f")
        if tag == "S15-later3":
            continue
        for cname, mt, mr in CUTS:
            q = df[(df.trades >= mt) & (df.trades >= mr * S)].reset_index(drop=True)
            if len(q) < 8:
                allcut.append(dict(S=S, cut=cname, n=len(q), share=len(q) / len(df)))
                continue
            Rq = evaluate(q, scores, f"{tag} {cname}", rng)
            Rq["S"], Rq["cut"], Rq["share"] = S, cname, len(q) / len(df)
            allcut.append(Rq)
    C = pd.concat([x if isinstance(x, pd.DataFrame) else pd.DataFrame([x]) for x in allcut], ignore_index=True)
    C.to_csv(out / "by_trade_min_all.csv", index=False, float_format="%.4f")
    json.dump(summary, open(out / "summary.json", "w"), indent=1, default=float)
    print(json.dumps(summary, indent=1, default=float))


if __name__ == "__main__":
    main()
