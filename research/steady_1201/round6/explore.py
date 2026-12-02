"""ROUND 6 FIT exploration with internal walk-forward (expanding by month: FIT months in order 2024-10, 2025-03 ..
2025-09; a month is predicted by a model trained only on the FIT months before it; months 1-2 are training-only).
Models: ridge on standardised features (3-10 features per feature set) and a small gradient-boosted tree model, target
= forward mid return over the hold (bps, winsorised at 1/99 %). Trades: long if pred >= thr, short if <= -thr, with
thr = a quantile of |pred| on the TRAINING months; one position per symbol at a time; fixed hold h. Balanced books
rank the prediction across symbols every k minutes (top n long, bottom n short). Every cell evaluated is a config
and is logged to out/configs_fit.jsonl. FIT only. Educational only - not financial advice."""
import json, sys, itertools
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
sys.path.insert(0, str(Path(__file__).parent))
import r6lib as L

HERE = Path(__file__).parent
FSETS = {
    "flow4": ["ofi5", "tsi5", "qimb5", "micro"],
    "flow7": ["ofi1", "ofi5", "ofi15", "tsi5", "qimb", "micro", "spy_ofi5"],
    "flow10": ["ofi1", "ofi5", "ofi15", "tsi1", "tsi5", "qimb", "micro", "sprst", "vburst", "spy_ofi5"],
    "flowret9": ["ofi1", "ofi5", "ofi15", "tsi5", "qimb", "micro", "spy_ofi5", "ret5", "ret15"],
}


def fit_pred(tr, te, feats, h, kind):
    y = tr[f"g{h}"].clip(*np.nanpercentile(tr[f"g{h}"], [1, 99]))
    Xtr = tr[feats].astype(float).fillna(0).clip(-10, 10); Xte = te[feats].astype(float).fillna(0).clip(-10, 10)
    if kind == "ridge":
        mu, sd = Xtr.mean(), Xtr.std().replace(0, 1)
        m = Ridge(alpha=10.0).fit((Xtr - mu) / sd, y)
        return m.predict((Xtr - mu) / sd), m.predict((Xte - mu) / sd), dict(zip(feats, np.round(m.coef_, 3)))
    m = HistGradientBoostingRegressor(max_iter=150, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=2000,
                                      l2_regularization=1.0, random_state=0).fit(Xtr, y)
    return m.predict(Xtr), m.predict(Xte), {}


def wf(df, feats, h, kind):
    months = sorted(df.date.str[:7].unique())
    preds = []; thrs = {}
    for i in range(2, len(months)):
        tr = df[df.date.str[:7].isin(months[:i]) & np.isfinite(df[f"g{h}"])]
        te = df[df.date.str[:7] == months[i]]
        ptr, pte, coef = fit_pred(tr, te, feats, h, kind)
        thrs[months[i]] = np.quantile(np.abs(ptr), [0.9, 0.98, 0.995, 0.999])
        preds.append(pd.Series(pte, index=te.index))
    return pd.concat(preds), thrs


def book_balanced(d, pred, h, every, n):
    x = d.assign(_p=pred)
    x = x[(x.m % every == 0) & np.isfinite(x[f"g{h}"])]
    x = x.assign(_r=x.groupby(["date", "m"])._p.rank(ascending=False), _k=x.groupby(["date", "m"])._p.transform("count"))
    x = x.assign(side=np.where(x._r <= n, 1, np.where(x._r > x._k - n, -1, 0)))
    x = x[x.side != 0].sort_values(["date", "sym", "m"])
    keep = np.zeros(len(x), bool); last = {}
    for i, (dd, ss, mm) in enumerate(zip(x.date, x.sym, x.m)):
        if mm >= last.get((dd, ss), -1):
            keep[i] = True; last[(dd, ss)] = mm + h
    return L.trades(x[keep], h)


if __name__ == "__main__":
    df = pd.read_parquet(sys.argv[1]); log = open(HERE / "out/configs_fit.jsonl", "a")
    assert not df.date.between("2024-11-01", "2025-02-28").any()
    rows = []
    for (fs, feats), kind, h in itertools.product(FSETS.items(), ["ridge", "hgb"], L.HOLDS):
        pred, thrs = wf(df, feats, h, kind)
        te = df.loc[pred.index]; days = sorted(te.date.unique())
        ic = float(pd.Series(pred).corr(te[f"g{h}"], method="spearman"))
        for qi, q in enumerate(["q90", "q98", "q995", "q999"]):
            thr = te.date.str[:7].map({k: v[qi] for k, v in thrs.items()}).to_numpy()
            sc = pred.to_numpy() / thr
            for sides, sn in (((1, -1), "LS"), ((1,), "L"), ((-1,), "S")):
                T = L.select(te, sc, 1.0, h, sides)
                s = L.dstats(T, days); s.update(fs=fs, model=kind, h=h, q=q, sides=sn, oof_ic=ic, book="thr")
                rows.append(s); log.write(json.dumps({k: s.get(k) for k in ("fs", "model", "h", "q", "sides", "book", "n", "r", "t", "gross_bps", "spread_bps", "cost_bps")}) + "\n")
        for every, n in ((5, 2), (15, 3)):
            T = book_balanced(te, pred.to_numpy(), h, every, n)
            s = L.dstats(T, days); s.update(fs=fs, model=kind, h=h, q=f"bal{every}x{n}", sides="BAL", oof_ic=ic, book="bal")
            rows.append(s); log.write(json.dumps({k: s.get(k) for k in ("fs", "model", "h", "q", "sides", "book", "n", "r", "t", "gross_bps", "spread_bps", "cost_bps")}) + "\n")
        print(fs, kind, h, "oof IC", round(ic, 4), flush=True)
    o = pd.DataFrame(rows); o.to_csv(HERE / "out/explore_fit.csv", index=False)
    cols = ["fs", "model", "h", "q", "sides", "n", "tpd", "gross_bps", "spread_bps", "cost_bps", "net_bps", "net_lr8_bps", "r", "t", "green_days", "oof_ic"]
    pd.set_option("display.width", 250)
    print(o[cols].sort_values("t", ascending=False).head(40).round(3).to_string(index=False))
