"""PILEUP-1130 walk-forward of pile-up weighting methods (PREREG.md). Library + runner.
Lots frame columns: setup, date (YYYY-MM-DD), ord (entry order within the day), r (R after costs).
Usage (cwd = repo checkout):
  python research/pileup_1130/wf.py live  LIVE_ET.parquet OUTDIR
  python research/pileup_1130/wf.py bench TRADES_T2.parquet ETB.parquet OUTDIR
Educational only - not financial advice."""
import json
import sys

import numpy as np
import pandas as pd


def spearman(a, b):
    a, b = pd.Series(np.asarray(a, float)), pd.Series(np.asarray(b, float))
    m = a.notna() & b.notna()
    return float(a[m].rank().corr(b[m].rank())) if m.sum() >= 3 else np.nan

NOTE = "Educational only - not financial advice. PILEUP-1130 (research/pileup_1130/wf.py)."
METHODS = ["A", "B1", "B2", "C5", "C10", "D", "E"]


def day_table(x):
    """per setup-day: lots, total R, avg R."""
    g = x.groupby(["setup", "date"]).r
    return pd.DataFrame({"lots": g.size(), "R": g.sum(), "avg": g.mean()}).reset_index()


def pile_flags(dt, med=None):
    """pile-up setup-day: lots > max(20, 3 x the setup's median lots per traded day). med from training if given."""
    if med is None:
        med = dt.groupby("setup").lots.median()
    thr = np.maximum(20.0, 3.0 * dt.setup.map(med).fillna(0.0))
    return dt.lots > thr


def capk(x, k):
    return x[x.groupby(["setup", "date"]).cumcount() < k]


def scores(x):
    """x = training lots sorted by setup, date, ord. Returns DataFrame of method scores + descriptors per setup."""
    dt = day_table(x)
    med = dt.groupby("setup").lots.median()
    dt["pile"] = pile_flags(dt, med)
    out = {}
    n = x.groupby("setup").size(); tot = x.groupby("setup").r.sum()
    out["n"] = n; out["days"] = dt.groupby("setup").size()
    out["A"] = tot / (n + 20)
    d = dt.groupby("setup")
    out["B1"] = d.avg.mean() * out["days"] / (out["days"] + 5)
    out["B2"] = dt.assign(c=dt.R.clip(-2, 2)).groupby("setup").c.mean() * out["days"] / (out["days"] + 5)
    for k in (5, 10):
        y = capk(x, k)
        out[f"C{k}"] = y.groupby("setup").r.sum() / (y.groupby("setup").size() + 20)
    np_ = dt[~dt.pile].groupby("setup"); pp = dt[dt.pile].groupby("setup")
    r_np = np_.R.sum().reindex(n.index, fill_value=0.0); l_np = np_.lots.sum().reindex(n.index, fill_value=0)
    r_p = pp.R.sum().reindex(n.index, fill_value=0.0); l_p = pp.lots.sum().reindex(n.index, fill_value=0)
    out["D"] = r_np / (l_np + 20)
    out["E"] = (r_np + np.minimum(0.0, r_p)) / (l_np + 20)
    out["pile_days"] = pp.size().reindex(n.index, fill_value=0)
    out["pile_lots"] = l_p; out["pile_R"] = r_p; out["med"] = med
    return pd.DataFrame(out)


def target(y):
    """future results per setup: T-ALL avg R per lot, T-CAP avg R per lot of first 10 lots/day; totals."""
    c = capk(y, 10)
    return pd.DataFrame({"n_fut": y.groupby("setup").size(), "t_all": y.groupby("setup").r.mean(),
                         "R_all": y.groupby("setup").r.sum(), "t_cap": c.groupby("setup").r.mean(),
                         "R_cap": c.groupby("setup").r.sum()})


def walk(lots, origins, horizons, period_of):
    """origins: list of period labels; train = periods <= origin; test = next h periods."""
    lots = lots.sort_values(["setup", "date", "ord"], kind="mergesort").reset_index(drop=True)
    lots["per"] = period_of(lots.date)
    pers = sorted(lots.per.unique())
    rows, top = [], []
    for o in origins:
        tr = lots[lots.per <= o]
        S = scores(tr)
        S = S[S.n >= 20]
        for h in horizons:
            i = pers.index(o)
            if i + h >= len(pers):
                continue
            fut = pers[i + 1:i + 1 + h]
            T = target(lots[lots.per.isin(fut)])
            J = S.join(T, how="inner")
            J = J[J.n_fut >= 5]
            for m in METHODS:
                for tg in ("t_all", "t_cap"):
                    rho = spearman(J[m], J[tg]) if len(J) >= 5 else np.nan
                    tot = "R_all" if tg == "t_all" else "R_cap"
                    t20 = J.sort_values(m, ascending=False).head(20)
                    t10 = J.sort_values(m, ascending=False).head(10)
                    rows.append(dict(origin=o, h=h, method=m, target=tg, n_setups=len(J), rho=rho,
                                     top20_hit=float((t20[tot] > 0).mean()), top10_R=float(t10[tot].sum()),
                                     top10_avgR=float(t10[tg].mean())))
            J2 = J.copy(); J2["origin"] = o; J2["h"] = h
            top.append(J2)
    return pd.DataFrame(rows), pd.concat(top)


def summarize(R):
    s = R.groupby(["method", "target"]).agg(rho=("rho", "mean"), rho_min=("rho", "min"), top20_hit=("top20_hit", "mean"),
                                            top10_R=("top10_R", "mean"), top10_avgR=("top10_avgR", "mean"),
                                            cells=("rho", "size")).reset_index()
    return s


def stability(lots, half_of, period_of):
    """pile-up as a setup trait: half A vs half B, and walk-forward conditional rates."""
    lots = lots.sort_values(["setup", "date", "ord"], kind="mergesort")
    res = {}
    halves = {}
    for hname in ("a", "b"):
        x = lots[half_of(lots.date) == hname]
        dt = day_table(x)
        dt["pile"] = pile_flags(dt)
        g = dt.groupby("setup")
        H = pd.DataFrame({"days": g.size(), "lots": g.lots.sum(), "R": g.R.sum(),
                          "pile_rate": g.pile.mean(),
                          "pile_lots": dt[dt.pile].groupby("setup").lots.sum(),
                          "pile_R": dt[dt.pile].groupby("setup").R.sum()}).fillna({"pile_lots": 0, "pile_R": 0.0})
        H["pile_rpl"] = H.pile_R / H.pile_lots.replace(0, np.nan)
        H["nonpile_rpl"] = (H.R - H.pile_R) / (H.lots - H.pile_lots).replace(0, np.nan)
        H["pile_lot_share"] = H.pile_lots / H.lots
        halves[hname] = H
    A, B = halves["a"], halves["b"]
    J = A.join(B, lsuffix="_a", rsuffix="_b", how="inner")
    J = J[(J.days_a >= 3) & (J.days_b >= 3)]
    res["n_setups_both_halves"] = len(J)
    for k in ("pile_rate", "pile_lot_share"):
        res[f"rho_{k}"] = float(spearman(J[f"{k}_a"], J[f"{k}_b"]))
    K = J.dropna(subset=["pile_rpl_a", "pile_rpl_b"])
    res["n_setups_pile_both"] = len(K)
    res["rho_pile_rpl"] = float(spearman(K.pile_rpl_a, K.pile_rpl_b)) if len(K) >= 5 else None
    res["rho_nonpile_rpl"] = float(spearman(J.nonpile_rpl_a, J.nonpile_rpl_b))
    # does pile-up loss in half A predict pile-up loss in half B?
    pa = J.pile_rpl_a.notna()
    res["P_pile_b_given_pile_a"] = float((J[pa].pile_rpl_b.notna()).mean()) if pa.any() else None
    res["P_pile_b_given_nopile_a"] = float((J[~pa].pile_rpl_b.notna()).mean()) if (~pa).any() else None
    la = K.pile_rpl_a < 0
    res["P_pile_loss_b_given_pile_loss_a"] = float((K[la].pile_rpl_b < 0).mean()) if la.any() else None
    res["P_pile_loss_b_given_pile_win_a"] = float((K[~la].pile_rpl_b < 0).mean()) if (~la).any() else None
    res["n_pile_loss_a"] = int(la.sum()); res["n_pile_win_a"] = int((~la).sum())
    # within a setup, are pile-up days worse than its other days? (both halves pooled)
    dt = day_table(lots); dt["pile"] = pile_flags(dt)
    g = dt.groupby("setup")
    W = pd.DataFrame({"p": dt[dt.pile].groupby("setup").R.sum() / dt[dt.pile].groupby("setup").lots.sum(),
                      "np": dt[~dt.pile].groupby("setup").R.sum() / dt[~dt.pile].groupby("setup").lots.sum()}).dropna()
    res["setups_with_pile_and_normal"] = len(W)
    res["share_pile_rpl_below_normal"] = float((W.p < W.np).mean()) if len(W) else None
    res["median_pile_minus_normal_rpl"] = float((W.p - W.np).median()) if len(W) else None
    # market share: pile-up R on the top 3 dates
    P = dt[dt.pile]
    by = P.groupby("date").R.sum()
    res["pile_setup_days"] = int(len(P)); res["setup_days"] = int(len(dt))
    res["pile_lot_share_all"] = float(P.lots.sum() / dt.lots.sum()); res["pile_R"] = float(P.R.sum()); res["all_R"] = float(dt.R.sum())
    res["pile_dates"] = int(by.size)
    res["top3_dates_share_of_pile_lots"] = float(P.groupby("date").lots.sum().nlargest(3).sum() / P.lots.sum()) if len(P) else None
    res["top3_dates"] = {str(k): round(float(v), 1) for k, v in by.loc[P.groupby("date").lots.sum().nlargest(3).index].items()}
    # same-day co-movement: on dates with >= 3 pile-up setups, share of those setup-days with the same sign as the date's majority
    pd_ = P.groupby("date").filter(lambda q: len(q) >= 3)
    if len(pd_):
        maj = pd_.groupby("date").R.apply(lambda q: np.sign(np.sign(q).sum()))
        res["pile_same_sign_as_date_majority"] = float((np.sign(pd_.R).values == pd_.date.map(maj).values).mean())
    # walk-forward conditional rates (per period)
    lots = lots.copy(); lots["per"] = period_of(lots.date)
    pers = sorted(lots.per.unique()); rows = []
    for i in range(1, len(pers)):
        tr = lots[lots.per < pers[i]]; te = lots[lots.per == pers[i]]
        dtr = day_table(tr); med = dtr.groupby("setup").lots.median(); dtr["pile"] = pile_flags(dtr, med)
        dte = day_table(te); dte["pile"] = pile_flags(dte, med)
        a = dtr.groupby("setup").agg(pb=("pile", "any"))
        a["pl_b"] = dtr[dtr.pile].groupby("setup").R.sum() < 0
        b = dte.groupby("setup").agg(pn=("pile", "any"))
        b["pl_n"] = dte[dte.pile].groupby("setup").R.sum() < 0
        J = a.join(b, how="inner"); J["per"] = pers[i]
        rows.append(J)
    C = pd.concat(rows)
    C["pl_b"] = C.pl_b.fillna(False).astype(bool)
    res["wf_P_pile_next_given_before"] = float(C[C.pb].pn.mean())
    res["wf_P_pile_next_given_none"] = float(C[~C.pb].pn.mean())
    res["wf_n_given_before"] = int(C.pb.sum()); res["wf_n_given_none"] = int((~C.pb).sum())
    X = C[C.pn]
    X = X.assign(pl_n=X.pl_n.fillna(False).astype(bool))
    res["wf_P_pile_loss_next_given_pile_loss_before"] = float(X[X.pl_b].pl_n.mean()) if X.pl_b.any() else None
    res["wf_P_pile_loss_next_given_not"] = float(X[~X.pl_b].pl_n.mean()) if (~X.pl_b).any() else None
    res["wf_n_pile_next_with_loss_before"] = int(X.pl_b.sum()); res["wf_n_pile_next_without"] = int((~X.pl_b).sum())
    return res, J


def run(lots, origins, horizons, period_of, half_of, out, tag):
    R, top = walk(lots, origins, horizons, period_of)
    S = summarize(R)
    st, _ = stability(lots, half_of, period_of)
    open(f"{out}/{tag}_wf_cells.csv", "w").write("# " + NOTE + "\n" + R.round(4).to_csv(index=False))
    open(f"{out}/{tag}_wf_summary.csv", "w").write("# " + NOTE + "\n" + S.round(4).to_csv(index=False))
    open(f"{out}/{tag}_wf_setups.csv", "w").write("# " + NOTE + "\n" + top.round(4).to_csv())
    json.dump({"note": NOTE, "stability": st}, open(f"{out}/{tag}_stability.json", "w"), indent=1, default=str)
    pd.set_option("display.width", 220)
    print(tag, "lots", len(lots), "setups", lots.setup.nunique())
    print(S.round(3).to_string())
    print(json.dumps(st, indent=1, default=str))
    return R, S, st


if __name__ == "__main__":
    kind = sys.argv[1]
    if kind == "live":
        t = pd.read_parquet(sys.argv[2]); out = sys.argv[3]
        t = t[(t.account != "graveyard") & (t.date >= "2026-10-23") & (t.date <= "2026-11-27")]
        lots = pd.DataFrame({"setup": t.strategy, "date": t.date, "ord": t.entry_time, "r": t.r})

        def per(d):  # Monday-based week; 10-23 (Fri) joins the week of 10-26
            w = pd.to_datetime(d).dt.to_period("W-SUN").dt.start_time.dt.strftime("%Y-%m-%d")
            return w.replace("2026-10-19", "2026-10-26")

        def half(d):
            return np.where(d <= "2026-11-11", "a", "b")
        run(lots, ["2026-10-26", "2026-11-02", "2026-11-09", "2026-11-16"], [1, 2], per, half, out, "live")
    else:
        sys.path.insert(0, "research/ultimate_1119/top10")
        import bench10 as B
        t = B.add_r(pd.read_parquet(sys.argv[2])); etb = pd.read_parquet(sys.argv[3]).rate; out = sys.argv[4]
        t = t[(t.date >= "2023-01-03") & (t.date <= "2024-09-13")]
        B.no_locked(t.date.unique())
        t = t[t.entry >= 5.0]
        t = t[(t.side > 0) | t.symbol.map(etb).fillna(0).ge(0.9)]
        lots = pd.DataFrame({"setup": t.setup, "date": t.date.astype(str), "ord": t.em, "r": t.r})
        lots = lots.sort_values(["setup", "date", "ord"])

        def per(d):  # 4-week blocks from 2023-01-02
            k = ((pd.to_datetime(d) - pd.Timestamp("2023-01-02")).dt.days // 28)
            return k.map(lambda v: f"P{v:02d}")

        def half(d):
            return np.where(d <= "2023-12-31", "a", "b")
        P = sorted(per(lots.date).unique())
        run(lots, P[1:-1], [1, 2], per, half, out, "bench")
