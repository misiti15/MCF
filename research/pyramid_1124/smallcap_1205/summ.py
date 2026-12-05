"""Per-config cards (PREREG section 6). Book = testing-book filters with the -2R latch on SC R (decides); LR8 / LIVE-L /
gross shown on the same book. Educational only - not financial advice.
    python summ.py TRADES.parquet WINDOW OUT.json"""
import json, sys
import numpy as np, pandas as pd
import sclib as L
import scengine as E


def sessions(win):
    d = pd.read_parquet(L.SCD / "daily_all.parquet", columns=["date", "sym"])
    a, b = L.WIN[win]
    return d[(d.sym == "SPY") & (d.date >= a) & (d.date <= b)].date.nunique()


def card(t, nsess):
    if not len(t):
        return dict(n=0)
    o = E.L4.dstats(t.sc.to_numpy(float), t.date.astype(str).to_numpy())
    dd = t.groupby("date").sc.sum()
    o.update(tr_per_sess=round(len(t) / nsess, 3), sc=round(t.sc.mean(), 4), livel=round(t.livel.mean(), 4),
             lr8=round(t.lr8.mean(), 4), gross=round(t.gross.mean(), 4), median_day=round(float(dd.median()), 3),
             sub5_n=int((t.e < 5).sum()), sub5_sc=round(float(t[t.e < 5].sc.mean()), 4) if (t.e < 5).any() else None,
             ge5_sc=round(float(t[t.e >= 5].sc.mean()), 4) if (t.e >= 5).any() else None,
             by_year={y: round(float(g.sc.mean()), 4) for y, g in t.groupby(t.date.str[:4])},
             kinds=t.kind.value_counts().to_dict(), med_cost=round(float((t.gross - t.sc).median()), 3),
             src=t.src.value_counts().to_dict())
    return o


def summarize(T, win):
    ns = sessions(win)
    B = E.book(T)
    out = {}
    for cid in sorted(T.cfg.unique()):
        a = T[T.cfg == cid]
        b = B[B.cfg == cid]
        c = card(b, ns)
        c.update(signals=len(a), raw_gross=round(float(a.gross.mean()), 4), raw_sc=round(float(a.sc.mean()), 4),
                 f_cost=int(a.f_cost.sum()), f_cap=int(a.f_cap.sum()), f_etb=int(a.f_etb.sum()),
                 filtered_gross=round(float(a[a.f_cost | a.f_cap | a.f_etb].gross.mean()), 4) if (a.f_cost | a.f_cap | a.f_etb).any() else None,
                 sessions=ns)
        out[cid] = c
    return out


if __name__ == "__main__":
    T = pd.read_parquet(sys.argv[1]); win = sys.argv[2]
    o = summarize(T, win)
    json.dump(o, open(sys.argv[3], "w"), indent=1, default=str)
    cols = ["signals", "raw_gross", "f_cost", "f_cap", "f_etb", "n", "tr_per_sess", "gross", "lr8", "livel", "sc", "wo_best",
            "wo_top2", "best_share", "day_t", "green_days", "median_day", "med_cost", "sub5_n", "sub5_sc", "ge5_sc"]
    print(pd.DataFrame(o).T.reindex(columns=cols).to_string())
