"""Finalist-card extras for W1/W2 (BearDiv short, R = 0.5 ATR): random-entry control (same date and bar, random ETB
symbol with adv20 >= $95M and price >= $5, same exit, 20 draws), hold minutes (5-minute resolution), book proxy daily
correlation and R on the book's 10 worst days, by year. Same labeler as wave2.py. Educational only - not financial advice.
    python card_w2.py SCANDIR W2DIR OUT.json"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import r4lib as L
from wave2 import tail_rows
from mcf.research.setup_lab import _outcomes_asym

NDR = 20
RNG = np.random.default_rng(1205)
CF = {"W1": (1.0,), "W2": (1000.0,)}


def day_frame(g, tt):
    day = pd.concat([g[["tod", "close", "high", "low", "atr_d"]], tt[["tod", "close", "high", "low"]].assign(atr_d=g.atr_d.iat[0])],
                    ignore_index=True).sort_values("tod").reset_index(drop=True)
    day.index = pd.DatetimeIndex(pd.to_datetime(g.date.iat[0]) + pd.to_timedelta((day.tod // 100) * 60 + day.tod % 100, unit="m"))
    return day


def net_short(day, i, up):
    o = _outcomes_asym(day, 0.5, 0.0, up, 1.0, close_by=1555)
    gross = o["r_short"][i]; win = o["win_short"][i]
    e = day.close.iat[i]; R = 0.5 * day.atr_d.iat[i]
    kind = "target" if win == 1 else ("stop" if np.isclose(gross, -1.0, atol=1e-9) else "market")
    wb = R / e * 1e4
    net = gross - L.livel_cost([e], [wb], [kind])[0] - 1.2e-4 * e / R
    # exit bar (5-minute): first later bar through stop (or target), else 15:55
    h, lo, tod = day.high.to_numpy(), day.low.to_numpy(), day.tod.to_numpy()
    later = np.arange(len(day)) > i
    hs = np.flatnonzero(later & (h >= e + R)); ht = np.flatnonzero(later & (lo <= e - up * R))
    k = min([x[0] for x in (hs, ht) if len(x)] + [len(day) - 1])
    hold = ((tod[k] // 100) * 60 + tod[k] % 100) - ((tod[i] // 100) * 60 + tod[i] % 100)
    return net, hold


if __name__ == "__main__":
    scan, w2, out = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    W = pd.concat([pd.read_parquet(p) for p in sorted(w2.glob("w2_*.parquet"))], ignore_index=True)
    W = W[W.cfg.isin(["W1", "W2"])]
    rows = []
    for m in sorted(W.date.str[:7].unique()):
        t2 = m <= "2024-09"
        x = W[W.date.str[:7] == m]
        f = L.load_month(m, cols=["vwapDistPct"], context=False)
        f = f[(f.tod >= 950) & (f.tod <= 1500)]
        etb = L.etb_ok(f.symbol.to_numpy())
        elig = f[etb & (f.adv20.fillna(0) >= 95e6) & (f.close >= 5) & (f.atr_d > 0)][["symbol", "date", "tod"]]
        pool = {k: v.symbol.to_numpy() for k, v in elig.groupby(["date", "tod"])}
        tl = tail_rows(m, t2)
        tlg = {k: v for k, v in tl.groupby(["symbol", "date"])}
        fg = {k: v.sort_values("tod") for k, v in f.groupby(["symbol", "date"])}
        for _, t in x.iterrows():
            up = CF[t.cfg][0]
            g = fg[(t.symbol, t.date)]; day = day_frame(g, tlg.get((t.symbol, t.date), tl.iloc[:0]))
            i = int(np.flatnonzero(day.tod.to_numpy() == t.tod)[0])
            _, hold = net_short(day, i, up)
            rn = []
            cand = pool.get((t.date, int(t.tod)), np.array([]))
            for s in (cand[RNG.integers(0, len(cand), NDR)] if len(cand) else []):
                g2 = fg[(s, t.date)]; d2 = day_frame(g2, tlg.get((s, t.date), tl.iloc[:0]))
                j = np.flatnonzero(d2.tod.to_numpy() == t.tod)
                if len(j):
                    rn.append(net_short(d2, int(j[0]), up)[0])
            rows.append(dict(cfg=t.cfg, date=t.date, split=t.split, net=t.net, hold=hold,
                             **{f"rd{k}": (rn[k] if k < len(rn) else np.nan) for k in range(NDR)}))
        print(m, len(x), flush=True)
    R = pd.DataFrame(rows)
    F = pd.concat([pd.read_parquet(p, columns=["date", "net", "split"]) for p in sorted(scan.glob("fam_*.parquet"))])
    res = {}
    for c in ("W1", "W2"):
        res[c] = {}
        for w in ("FIT", "CHECK", "T2"):
            x = R[(R.cfg == c) & (R.split == w)]
            rd = x[[f"rd{k}" for k in range(NDR)]].to_numpy(float)
            ok = np.isfinite(rd).all(1)
            dist = rd[ok].mean(0) if ok.sum() else np.array([np.nan])
            fd = F[F.split == w].groupby("date").net.sum(); cd = x.groupby("date").net.sum()
            alld = sorted(set(fd.index) | set(cd.index))
            a, b = fd.reindex(alld, fill_value=0), cd.reindex(alld, fill_value=0)
            yrs = pd.to_datetime(x.date).dt.year
            res[c][w] = dict(rand_pct=round(float((dist < x.net.to_numpy()[ok].mean()).mean() * 100), 1) if ok.sum() else None,
                             rand_mean=round(float(np.nanmean(dist)), 4), hold_med_min=float(x.hold.median()) if len(x) else None,
                             corr_book=round(float(np.corrcoef(a, b)[0, 1]), 3) if len(alld) > 5 else None,
                             r_on_book_worst10=round(float(cd.reindex(fd.nsmallest(10).index, fill_value=0).sum()), 2),
                             by_year={int(k): round(float(v), 4) for k, v in x.net.groupby(yrs).mean().items()})
        print(c, res[c])
    json.dump(res, open(out, "w"), indent=1)
