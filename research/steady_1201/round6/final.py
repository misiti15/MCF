"""ROUND 6 frozen configs and the single scoring run.
  python final.py freeze FIT_PANEL           -> out/frozen.json (ridge fits on ALL FIT months + |pred| thresholds)
  python final.py score FIT_PANEL CHECK_PANEL T2_PANEL   -> out/results.json, out/tables.md, out/trades.csv.gz
Configs (PREREG.md):
  R6A  pooled ridge flow7, drift-free target, hold 30, |pred| >= FIT q99.5, long+short
  R6B  pooled ridge flowret9, hold 60, |pred| >= FIT q98, long+short
  R6C  SPY+QQQ traded on their own flow (ridge own9), hold 60, |pred| >= FIT q90, long+short
  R6D  balanced cross-sectional ridge flowret9, hold 60, every 15 min top 3 long / bottom 3 short
  R6E  raw quote-imbalance rule: long if qimb >= +0.6, short if <= -0.6, hold 5 (no model)
Diagnostic (pre-registered, every split): gross edge by hold 1/2/5/15/30/60 of (i) the qimb top-vs-bottom decile,
(ii) the R6A model's top 2 % |pred| (sign-aligned), each next to the spread paid and the non-spread cost.
Educational only - not financial advice."""
import json, sys, math, hashlib
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import r6lib as L
from explore import book_balanced
from explore2 import FSETS, OWN

HERE = Path(__file__).parent
CUM_BEFORE = 3_068_981
CFG = {"R6A": dict(fam="A", fs="flow7", h=30, q=0.995), "R6B": dict(fam="A", fs="flowret9", h=60, q=0.98),
       "R6C": dict(fam="C", fs="own9", h=60, q=0.90), "R6D": dict(fam="B", fs="flowret9", h=60, q=None),
       "R6E": dict(fam="E", fs="qimb", h=5, q=None)}


def feats_of(c):
    return OWN if c["fs"] == "own9" else [f for f in FSETS[c["fs"]] if not (c["fam"] == "B" and f == "spy_ofi5")]


def prep(df, c):
    d = df[df.ctx == (1 if c["fam"] == "C" else 0)].copy()
    if c["fam"] == "B":
        for f in feats_of(c):
            g = d.groupby(["date", "m"])[f]
            d[f] = (d[f] - g.transform("mean")) / g.transform("std").replace(0, 1)
    return d


def target(d, c):
    h = c["h"]
    if c["fam"] == "A":
        return d[f"g{h}"] - d.groupby("date")[f"g{h}"].transform("mean")
    if c["fam"] == "B":
        return d[f"g{h}"] - d.groupby(["date", "m"])[f"g{h}"].transform("mean")
    return d[f"g{h}"]


def freeze(fit):
    from sklearn.linear_model import Ridge
    out = {}
    for k, c in CFG.items():
        if c["fam"] == "E":
            out[k] = {"rule": "qimb>=0.6 long, <=-0.6 short"}; continue
        d = prep(fit, c); y = target(d, c); ok = np.isfinite(y)
        f = feats_of(c); X = d.loc[ok, f].astype(float).fillna(0).clip(-10, 10)
        mu, sd = X.mean(), X.std().replace(0, 1); yy = y[ok].clip(*np.nanpercentile(y[ok], [1, 99]))
        m = Ridge(alpha=10.0, fit_intercept=False).fit((X - mu) / sd, yy - yy.mean())
        p = m.predict((X - mu) / sd)
        out[k] = {"feats": f, "mu": mu.round(8).tolist(), "sd": sd.round(8).tolist(), "coef": np.round(m.coef_, 8).tolist(),
                  "thr": float(np.quantile(np.abs(p), c["q"])) if c["q"] else None,
                  "thr_q98": float(np.quantile(np.abs(p), 0.98))}
    return out


def predict(d, z):
    X = d[z["feats"]].astype(float).fillna(0).clip(-10, 10)
    return ((X - np.array(z["mu"])) / np.array(z["sd"])).to_numpy() @ np.array(z["coef"])


def run(df, k, z):
    c = CFG[k]; d = prep(df, c); days = sorted(df.date.unique())
    if c["fam"] == "E":
        T = L.select(d, d.qimb.to_numpy() / 0.6, 1.0, c["h"])
    elif c["fam"] == "B":
        T = book_balanced(d, predict(d, z), c["h"], 15, 3)
    else:
        T = L.select(d, predict(d, z) / z["thr"], 1.0, c["h"])
    return T, days


def diag(df, z):
    st = df[df.ctx == 0]; rows = []
    dA = prep(df, CFG["R6A"]); pA = predict(dA, z["R6A"]); thr = z["R6A"]["thr_q98"]
    for h in (1, 2, 5, 15, 30, 60):
        ok = np.isfinite(st[f"g{h}"]).to_numpy()
        for name, sc, cut in (("qimb_decile", st.qimb.to_numpy(), None), ("R6A_top2pct", pA, thr)):
            if cut is None:
                hi, lo = np.nanquantile(sc[ok], [0.9, 0.1]); side = np.where(sc >= hi, 1, np.where(sc <= lo, -1, 0))
            else:
                side = np.where(sc >= cut, 1, np.where(sc <= -cut, -1, 0))
            m = ok & (side != 0); s = side[m]; x = st[m]
            g = s * x[f"g{h}"].to_numpy(); paid = np.where(s > 0, x[f"L{h}"], x[f"S{h}"])
            w = L.width(x.sig1.to_numpy(), h); ns = L.nonspread(x.px.to_numpy(), w, s)
            dd = pd.Series(g, index=x.date.to_numpy()).groupby(level=0).mean()
            rows.append({"signal": name, "h": h, "n": int(m.sum()), "gross_bps": float(g.mean()),
                         "gross_t_days": float(dd.mean() / dd.std() * math.sqrt(len(dd))),
                         "spread_paid_bps": float((g - paid).mean()), "nonspread_bps": float(ns.mean()),
                         "net_bps": float((paid - ns).mean())})
    return rows


if __name__ == "__main__":
    mode = sys.argv[1]
    fit = pd.read_parquet(sys.argv[2]); assert not fit.date.between("2024-11-01", "2025-02-28").any()
    if mode == "freeze":
        json.dump(freeze(fit), open(HERE / "out/frozen.json", "w"), indent=1); print("frozen"); sys.exit()
    z = json.load(open(HERE / "out/frozen.json"))
    panels = {"FIT_in_sample": fit}
    if mode == "score":
        panels["CHECK"] = pd.read_parquet(sys.argv[3]); panels["T2"] = pd.read_parquet(sys.argv[4])
        for k in ("CHECK", "T2"):
            assert not panels[k].date.between("2024-11-01", "2025-02-28").any()
    res = {"configs": CFG, "cum_trials": None, "splits": {}, "diag": {}}
    n_round = sum(1 for _ in open(HERE / "out/configs_fit.jsonl")) + 90 + 36 + len(CFG)   # + diag cells + cond cells + frozen configs
    res["round_configs"] = n_round; res["cum_trials"] = CUM_BEFORE + n_round
    allT = []
    for sp, df in panels.items():
        res["splits"][sp] = {}; res["diag"][sp] = diag(df, z)
        for k in CFG:
            T, days = run(df, k, z[k])
            s = L.dstats(T, days)
            if len(T) >= 5:
                ctrl = L.sign_control(T)
                b, ok = L.strict(s, ctrl); sb, sok = L.solid(s)
                ds = T.groupby("date").R.sum().reindex(days).fillna(0)
                sr = float(ds.mean() / ds.std()) if ds.std() > 0 else 0.0
                from scipy.stats import skew, kurtosis
                psr, emax = L.deflated_sharpe(sr, len(ds), res["cum_trials"], float(skew(ds)), float(kurtosis(ds, fisher=False)))
                s.update(ctrl95=ctrl, strict=b, strict_pass=ok, solid=sb, solid_pass=sok, dsr=psr, sr_daily=sr, sr_null_max=emax)
            res["splits"][sp][k] = s
            T = T.assign(split=sp, config=k); allT.append(T)
            print(sp, k, {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in s.items() if kk in ("n", "r", "t", "gross_bps", "spread_bps", "cost_bps", "net_bps", "green_days", "green_weeks", "pos_months", "strict_pass", "solid_pass")}, flush=True)
    tag = "" if mode == "score" else "_" + mode
    json.dump(res, open(HERE / f"out/results{tag}.json", "w"), indent=1, default=str)
    pd.concat(allT).round(4).to_csv(HERE / f"out/trades{tag}.csv.gz", index=False)
