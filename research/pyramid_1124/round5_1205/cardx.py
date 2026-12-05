"""Round 5 card extras for the positive-on-T2 items (lane 1 W2 / W1 re-check, lane 2 NM-RWN4 restructure): random-entry
control on the SAME 1-minute walk (50 draws per trade: a random eligible symbol at the same date and decision bar, same
side, min_adv, price >= $5, ETB for shorts; same stop / exit spec; LIVE-L) -> percentile of the candidate's pre-book avg;
correlation of daily R with the Primary-short proxy book (L3-fromopen + RW3 + RW5 as-is, same pipeline) and R on that
book's 10 worst days; median hold. T2 only (the deciding window).
    cwd = engine root; python cardx.py OUT.json         Educational only - not financial advice."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5lib as R  # noqa: E402
import lane1 as L1  # noqa: E402
from lanes import BOOK  # noqa: E402

O = Path("/tmp/claude-0/s/804116598332/scratchpad/r5out")
ND = 50
RNG = np.random.default_rng(20261205)


def frames_rows(dates):
    import research.history2y.lib as lib
    lib.DATA = R.T2 / "data"
    out = []
    for m in sorted({d[:7] for d in dates}):
        f = lib.load_month(m, columns=["symbol", "date", "tod", "close", "atr_d", "adv20"], context=False)
        f["symbol"] = f.symbol.astype(str); f["date"] = f.date.astype(str)
        out.append(f[f.date.isin(dates)])
    f = pd.concat(out, ignore_index=True)
    R.B.no_locked(f.date.unique())
    return f


def random_trades(T, F, min_adv, side, r_frac, up):
    F = F[(F.adv20 >= min_adv) & (F.close >= 5) & (F.atr_d > 0)]
    if side < 0:
        F = F[F.symbol.map(R.E.ETB).fillna(0) >= 0.9]
    g = {k: v for k, v in F.groupby(["date", "tod"])}
    rows = []
    for j, t in enumerate(T.itertuples()):
        p = g.get((t.date, int(t.tod)))
        if p is None or not len(p):
            continue
        k = p.iloc[RNG.integers(0, len(p), ND)]
        e = k.close.to_numpy(); Rr = r_frac * k.atr_d.to_numpy()
        rows.append(pd.DataFrame({"symbol": k.symbol.to_numpy(), "date": t.date, "tod": int(t.tod), "side": side, "entry": e,
                                  "stop": e - side * Rr, "tgt": e + side * up * Rr if up == up else np.nan,
                                  "trail_trig": np.nan, "trail_dist": np.nan, "tstop": np.nan, "tstop_r": 99.0,
                                  "spy_exit": np.nan, "draw": np.arange(ND), "trade": j, "gap": 0.0}))
    X = pd.concat(rows, ignore_index=True)
    X["risk"] = (X.entry - X.stop).abs(); X["var"] = "rand"
    return X


def book_stats(name, bl, bookday):
    d = bl.groupby("date").rl.sum()
    idx = bookday.index
    dd = d.reindex(idx, fill_value=0.0)
    worst = bookday.nsmallest(10).index
    return dict(corr_with_book=round(float(np.corrcoef(dd, bookday)[0, 1]), 3), r_on_book_worst10=round(float(dd.loc[worst].sum()), 2),
                book_worst10=round(float(bookday.loc[worst].sum()), 1),
                sym_day_overlap=None, med_hold=float(np.median(bl.xm - bl.em)))


if __name__ == "__main__":
    t2b = pickle.load(open(O / "t2/t2_books.pkl", "rb"))
    l1b = pickle.load(open(O / "l1/lane1_books.pkl", "rb"))
    bk = pd.concat([t2b[f"{p}||ASIS"]["L"] for p in BOOK], ignore_index=True)
    bookday = bk.groupby("date").rl.sum()
    alld = sorted(set(R.split_of(pd.Series(sorted(bookday.index)))) )
    cands = {"W2": (l1b["W2"]["L"], 95e6, -1, 0.5, float("nan")), "W1": (l1b["W1"]["L"], 95e6, -1, 0.5, 1.0),
             "NM-RWN4-RS": (t2b["NM-RWN4-ns2-spyup05-notfri-short||RS"]["L"], 95e6, -1, 0.5, float("nan"))}
    res = {}
    for name, (bl, adv, side, rf, up) in cands.items():
        bl = bl[R.split_of(bl.date) == "T2"].reset_index(drop=True)
        F = frames_rows(sorted(bl.date.unique()))
        X = random_trades(bl, F, adv, side, rf, up)
        R.use_cache("T2")
        S = R.E.walk_all(X, workers=2)
        a = R.costs(R.B.add_r(S))
        dm = a.groupby("draw").rl.mean().to_numpy()
        o = book_stats(name, bl, bookday)
        o["rand_draw_means"] = [round(float(np.percentile(dm, q)), 4) for q in (5, 50, 95)]
        o["rand_pct"] = round(float((dm < bl.rl.mean()).mean() * 100), 1)
        o["cand_avg"] = round(float(bl.rl.mean()), 4)
        bsd = set(zip(bk.symbol, bk.date)); o["sym_day_overlap"] = round(float(np.mean([(s, d) in bsd for s, d in zip(bl.symbol, bl.date)])), 3)
        res[name] = o
        print(name, o, flush=True)
    json.dump(res, open(O / "cardx_t2.json", "w"), indent=1)
