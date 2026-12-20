"""COMP1219 composite-score study (pre-registered in PREREG.md). Scores 32 formulas x 4 ages on the vetted panel.

    python research/composite_1219/score.py --fac DIR_WITH_factory_1218_work --out research/composite_1219

Inputs are the factory_1218 study files (live_trades.parquet, prelive/features.csv) and research/replay2y/per_setup.csv.
No engine, no simulator, no locked-block data. Educational only - not financial advice."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
SIG = 0.61                      # day noise of avg R (factory_1218)
BT_HAIR = {"long": -0.19, "short": -0.10}
SCR_HAIR, RP_HAIR = -0.18, -0.01
C3_PRIOR, C3_K = -0.10, 150
TAUS = [0.04, 0.07, 0.11]
AGES = [0, 5, 10, 15]
OUT_FROM = 16                   # outcome = active days 16..end
B = 2000
rng = np.random.default_rng(1219)


def day_stats(g: pd.DataFrame) -> dict:
    """avg R per trade, avg w/o best day, day-clustered t and SE for a set of lots."""
    n = len(g)
    if n == 0:
        return dict(n=0, days=0, avg=np.nan, wo=np.nan, t=np.nan, se=np.nan)
    d = g.groupby("date")["r"].agg(["sum", "size", "mean"])
    avg = g["r"].mean()
    k = len(d)
    if k > 1:
        b = d["sum"].idxmax()
        rest = d.drop(b)
        wo = rest["sum"].sum() / rest["size"].sum()
        se = math.sqrt(k / (k - 1) * float(((d["sum"] - avg * d["size"]) ** 2).sum())) / n
        sd = d["mean"].std(ddof=1)
        t = d["mean"].mean() / (sd / math.sqrt(k)) if sd > 0 else np.nan
    else:
        wo, se, t = np.nan, np.nan, np.nan
    return dict(n=n, days=k, avg=avg, wo=wo, t=t, se=se)


def build(fac: Path):
    lt = pd.read_parquet(fac / "bt_vs_live" / "live_trades.parquet")
    f = pd.read_csv(fac / "prelive" / "features.csv").set_index("setup")
    rp = pd.read_csv(ROOT / "research" / "replay2y" / "per_setup.csv")
    rp = rp.groupby("setup").apply(lambda g: pd.Series(dict(
        rp_avg=np.average(g["rp_avg_r"], weights=g["rp_trades"].clip(lower=1)),
        rp_days=g["rp_trade_days"].sum(), rp_n=g["rp_trades"].sum())), include_groups=False)
    side = f["side"].to_dict()
    fam = f["family"].to_dict()
    lt["side_s"] = lt["strategy"].map(side)
    lt["fam"] = lt["strategy"].map(fam)
    days = lt.groupby("strategy")["date"].apply(lambda s: sorted(s.unique()))
    return lt, f, rp, days


def tau_hat(lt, days, panel):
    """Method of moments on setups >= 10 active days outside the panel, by epoch and pooled."""
    out = {}
    for name, lo, hi in [("e1", "2026-10-06", "2026-11-16"), ("e2", "2026-11-17", "2026-12-18"), ("pooled", "0", "9")]:
        rows = []
        for s, g in lt[(lt.date >= lo) & (lt.date <= hi)].groupby("strategy"):
            if s in panel:
                continue
            st = day_stats(g)
            if st["days"] >= 10 and not np.isnan(st["se"]):
                rows.append((st["avg"], st["se"]))
        a = np.array(rows)
        v = a[:, 0].var(ddof=1) - (a[:, 1] ** 2).mean()
        out[name] = dict(n=len(a), tau=float(math.sqrt(max(v, 0.0))), var_avg=float(a[:, 0].var(ddof=1)),
                         mean_se2=float((a[:, 1] ** 2).mean()))
    return out


def honest_prior(lt, s, cutoff, strict, side, fam):
    o = lt[(lt.strategy != s) & ((lt.date < cutoff) if strict else (lt.date <= cutoff))]
    so = o[o.side_s == side]
    sm = so["r"].mean() if len(so) >= 50 else C3_PRIOR
    fo = o[o.fam == fam]
    if len(fo):
        D = fo.groupby(["strategy", "date"]).ngroups
        fm = (D * fo["r"].mean() + 20 * sm) / (D + 20)
    else:
        fm = sm
    return sm, fm


def rows_for_panel(lt, f, rp, days, panel):
    R = []
    for s in panel:
        dl = days[s]
        g = lt[lt.strategy == s]
        out = day_stats(g[g.date.isin(dl[OUT_FROM - 1:])])
        fi = f.loc[s] if s in f.index else pd.Series(dtype=float)
        sd = fi.get("side", "short")
        bt = fi.get("bt_avg", np.nan)
        pre = []
        if pd.notna(bt):
            pre.append(bt + BT_HAIR[sd])
        if pd.notna(fi.get("scr_avg", np.nan)):
            pre.append(fi["scr_avg"] + SCR_HAIR)
        rpa = rp.loc[s] if s in rp.index else None
        if rpa is not None and rpa["rp_n"] > 0:
            pre.append(rpa["rp_avg"] + RP_HAIR)
        if pd.notna(fi.get("par_avg", np.nan)):
            pre.append(fi["par_avg"])
        for k in range(0, 16):
            gi = g[g.date.isin(dl[:k])]
            st = day_stats(gi)
            cutoff = dl[k - 1] if k > 0 else dl[0]
            sm, fm = (honest_prior(lt, s, cutoff, k == 0, sd, fi.get("family")) if k in AGES
                      else (np.nan, np.nan))
            R.append(dict(setup=s, k=k, side=sd, family=fi.get("family"), bt=bt, bt2x=fi.get("bt_avg_2xcost", np.nan),
                          btcost=fi.get("bt_cost", np.nan), rp=(rpa["rp_avg"] if rpa is not None and rpa["rp_n"] > 0 else np.nan),
                          rp_days=(rpa["rp_days"] if rpa is not None else 0), par=fi.get("par_avg", np.nan),
                          pre=np.mean(pre) if pre else np.nan, n_pre=len(pre), side_m=sm, fam_m=fm,
                          live_n=st["n"], live_avg=st["avg"], live_wo=st["wo"], live_t=st["t"],
                          out_avg=out["avg"], out_wo=out["wo"], out_days=out["days"], out_n=out["n"],
                          mined=any(x in s for x in ("GEN-", "-WB", "ULT", "RQ"))))
    return pd.DataFrame(R)


def eb(m0, live, k, tau):
    if k == 0 or pd.isna(live):
        return m0, tau ** 2
    se2 = SIG ** 2 / k
    pv = 1 / (1 / tau ** 2 + 1 / se2)
    return pv * (m0 / tau ** 2 + live / se2), pv


def bt_map(bt):
    return min(-0.096 + 0.52 * bt, 0.05)


def formulas(df: pd.DataFrame, taus: dict) -> pd.DataFrame:
    """Return long frame: setup, k, formula, pred, var (nan where no band)."""
    out = []
    for r in df.itertuples():
        k = r.k
        live = r.live_avg if k > 0 else np.nan
        add = lambda name, p, v=np.nan: out.append((r.setup, k, name, p, v))  # noqa: E731
        add("B0 live raw", C3_PRIOR if k == 0 else live)
        add("B1 C3-BAR2 shrunk", C3_PRIOR if k == 0 else r.live_n / (r.live_n + C3_K) * live + C3_K / (r.live_n + C3_K) * C3_PRIOR)
        add("B2 live day t", C3_PRIOR if k == 0 or pd.isna(r.live_t) else r.live_t)
        pre = r.pre if not pd.isna(r.pre) else C3_PRIOR
        for k0 in (5, 15, 30):
            p = pre if k == 0 else (k0 * pre + k * live) / (k0 + k)
            add(f"FW k0={k0}", p, 1 / (k0 / SIG ** 2 + k / SIG ** 2))
        side_m = r.side_m if not pd.isna(r.side_m) else C3_PRIOR
        fam_m = r.fam_m if not pd.isna(r.fam_m) else side_m
        for tn, tau in taus.items():
            pri = {"EB-side": side_m, "EB-fam": fam_m,
                   "EB-bt": bt_map(r.bt) if not pd.isna(r.bt) else side_m,
                   "EB-btshort": bt_map(r.bt) if (not pd.isna(r.bt) and r.side == "short") else side_m}
            # EB-all: precision mix
            comps = [(fam_m, tau ** 2)]
            if not pd.isna(r.bt):
                comps.append((bt_map(r.bt), 0.04 ** 2 + 0.06 ** 2))
            if not pd.isna(r.rp) and r.rp_days > 0:
                comps.append((r.rp + RP_HAIR, SIG ** 2 / r.rp_days + tau ** 2))
            if not pd.isna(r.par):
                comps.append((r.par, SIG ** 2 / 20 + tau ** 2))
            w = np.array([1 / v for _, v in comps])
            m_all = float(np.dot(w, [m for m, _ in comps]) / w.sum())
            pri["EB-all"] = m_all
            for pn, m0 in pri.items():
                t_eff = tau if pn != "EB-all" else math.sqrt(1 / w.sum())
                p, v = eb(m0, live, k, t_eff)
                add(f"{pn} tau={tn}", p, v)
    return pd.DataFrame(out, columns=["setup", "k", "formula", "pred", "var"])


FEATS = ["live_avg", "live_wo", "live_t", "log_n", "is_short", "bt0", "bt_miss", "bt_short", "bt2x0", "btcost0", "rp0",
         "rp_miss", "fam_m"]


def ridge_preds(df: pd.DataFrame) -> pd.DataFrame:
    out = []
    for k in AGES:
        d = df[df.k == k].copy()
        d["log_n"] = np.log1p(d["live_n"])
        d["is_short"] = (d["side"] == "short").astype(float)
        d["bt_miss"] = d["bt"].isna().astype(float)
        d["bt0"] = d["bt"].fillna(0)
        d["bt_short"] = d["bt0"] * d["is_short"]
        d["bt2x0"] = d["bt2x"].fillna(0)
        d["btcost0"] = d["btcost"].fillna(0)
        d["rp_miss"] = d["rp"].isna().astype(float)
        d["rp0"] = d["rp"].fillna(0)
        for c in ("live_avg", "live_wo", "live_t"):
            d[c] = d[c].fillna(0)
        d["fam_m"] = d["fam_m"].fillna(C3_PRIOR)
        X = d[FEATS].to_numpy(float)
        if k == 0:
            X = X[:, 3:]  # no live features at age 0 (log_n = 0)
        y = d["out_avg"].to_numpy(float)
        for scheme, groups in (("LOSO", d["setup"].to_numpy()), ("LOFO", d["family"].to_numpy())):
            for a in (1, 10, 100):
                pred = np.full(len(d), np.nan)
                for gval in np.unique(groups):
                    te = groups == gval
                    tr = ~te
                    mu, sd = X[tr].mean(0), X[tr].std(0)
                    sd[sd == 0] = 1
                    Xt = (X[tr] - mu) / sd
                    ym = y[tr].mean()
                    beta = np.linalg.solve(Xt.T @ Xt + a * np.eye(Xt.shape[1]), Xt.T @ (y[tr] - ym))
                    pred[te] = ym + ((X[te] - mu) / sd) @ beta
                for s, p in zip(d["setup"], pred):
                    out.append((s, k, f"Ridge {scheme} a={a}", p, np.nan))
    return pd.DataFrame(out, columns=["setup", "k", "formula", "pred", "var"])


def metrics(p, y, ywo, v, nd):
    m = dict(rho=spearmanr(p, y).statistic, rho_wo=spearmanr(p, ywo).statistic, mae=float(np.mean(np.abs(p - y))),
             sign=float(np.mean((p > 0) == (y > 0))))
    bad = (y <= 0) & (ywo <= 0)
    call = p < -0.10
    m["gy_acc"] = float(np.mean(call == bad))
    tp = np.mean(call[bad]) if bad.any() else np.nan
    tn = np.mean(~call[~bad]) if (~bad).any() else np.nan
    m["gy_bal"] = float(np.nanmean([tp, tn]))
    if not np.all(np.isnan(v)):
        half = 1.2816 * np.sqrt(v + SIG ** 2 / nd)
        m["cover80"] = float(np.mean(np.abs(y - p) <= half))
    else:
        m["cover80"] = np.nan
    return m


def evaluate(P: pd.DataFrame, df: pd.DataFrame, panel_name: str, drop_mined=False):
    base = df[df.k == 0].set_index("setup")
    if drop_mined:
        base = base[~base.mined]
    setups = base.index.to_numpy()
    y = base["out_avg"].to_numpy()
    ywo = base["out_wo"].to_numpy()
    nd = base["out_days"].to_numpy()
    idx = {s: i for i, s in enumerate(setups)}
    boots = rng.integers(0, len(setups), size=(B, len(setups)))
    res, bootrho = [], {}
    for (k, fn), g in P.groupby(["k", "formula"]):
        g = g.set_index("setup").reindex(setups)
        p, v = g["pred"].to_numpy(float), g["var"].to_numpy(float)
        m = metrics(p, y, ywo, v, nd)
        br = np.array([spearmanr(p[b], y[b]).statistic for b in boots])
        bm = np.array([np.mean(np.abs(p[b] - y[b])) for b in boots])
        bootrho[(k, fn)] = (br, bm)
        m.update(panel=panel_name, k=k, formula=fn, n=len(setups), rho_lo=np.nanpercentile(br, 2.5),
                 rho_hi=np.nanpercentile(br, 97.5), mae_lo=np.percentile(bm, 2.5), mae_hi=np.percentile(bm, 97.5))
        res.append(m)
    R = pd.DataFrame(res)
    # deltas vs B1 at the same age
    d = []
    for (k, fn), (br, bm) in bootrho.items():
        b1r, b1m = bootrho[(k, "B1 C3-BAR2 shrunk")]
        dr, dm = br - b1r, bm - b1m
        d.append(dict(panel=panel_name, k=k, formula=fn, d_rho=np.nanmean(dr), d_rho_lo=np.nanpercentile(dr, 2.5),
                      d_rho_hi=np.nanpercentile(dr, 97.5), d_mae=np.mean(dm), d_mae_lo=np.percentile(dm, 2.5),
                      d_mae_hi=np.percentile(dm, 97.5)))
    R = R.merge(pd.DataFrame(d), on=["panel", "k", "formula"])
    base_rate = dict(pos=float(np.mean(y > 0)), bad=float(np.mean((y <= 0) & (ywo <= 0))))
    return R, base_rate


def live_curve(df, panel_name):
    base = df[df.k == 0].set_index("setup")
    y = base["out_avg"]
    out = []
    for k in range(1, 16):
        d = df[df.k == k].set_index("setup").reindex(base.index)
        raw = d["live_avg"]
        c3 = d["live_n"] / (d["live_n"] + C3_K) * raw + C3_K / (d["live_n"] + C3_K) * C3_PRIOR
        for name, p in (("B0 live raw", raw), ("B1 C3-BAR2 shrunk", c3), ("B2 live day t", d["live_t"].fillna(0))):
            ok = p.notna()
            out.append(dict(panel=panel_name, k=k, formula=name, rho=spearmanr(p[ok], y[ok]).statistic,
                            mae=float(np.mean(np.abs(p[ok] - y[ok]))) if name != "B2 live day t" else np.nan))
    return pd.DataFrame(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fac", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    lt, f, rp, days = build(Path(a.fac))
    nd = days.apply(len)
    panels = {"P25": nd[nd >= 25].index.tolist(), "P20": nd[nd >= 20].index.tolist(), "P30": nd[nd >= 30].index.tolist()}
    th = tau_hat(lt, days, set(panels["P20"]))
    taus = {"0.04": 0.04, "0.07": 0.07, "0.11": 0.11, "hat": max(th["pooled"]["tau"], 0.01)}
    allR, curves, bases, rowsets = [], [], {}, {}
    for pn, panel in panels.items():
        df = rows_for_panel(lt, f, rp, days, panel)
        rowsets[pn] = df
        P = pd.concat([formulas(df[df.k.isin(AGES)], taus), ridge_preds(df)], ignore_index=True)
        if pn == "P25":
            P.to_csv(out / "predictions_P25.csv", index=False, float_format="%.5f")
        R, br = evaluate(P, df, pn)
        bases[pn] = br
        allR.append(R)
        if pn == "P25":
            R2, br2 = evaluate(P, df, "P25-no-mined", drop_mined=True)
            bases["P25-no-mined"] = br2
            allR.append(R2)
        curves.append(live_curve(df, pn))
    R = pd.concat(allR, ignore_index=True)
    R.to_csv(out / "scores.csv", index=False, float_format="%.4f")
    pd.concat(curves).to_csv(out / "live_curve.csv", index=False, float_format="%.4f")
    rowsets["P25"].to_csv(out / "panel_P25_rows.csv", index=False, float_format="%.5f")
    json.dump(dict(tau_hat=th, taus_used=taus, base_rates=bases, n={k: len(v) for k, v in panels.items()},
                   formulas_per_age=int(R[R.panel == "P25"].groupby("k")["formula"].nunique().iloc[0])),
              open(out / "summary.json", "w"), indent=1, default=float)
    print(json.dumps(dict(tau_hat=th, base_rates=bases), indent=1, default=float))


if __name__ == "__main__":
    main()
