"""Round 5 lane 1 (PREREG section 2): BearDiv family (GEN-261021-01) on the 1-minute walk: B1 / B2 / B3 / W1 / W2 re-checks
and the new W2-R (W2 only when SPY's prior close <= its 20-day SMA of daily closes).
    cwd = engine root; python lane1.py raw OUTDIR WIN          (raw hits per month, WIN = T1 | T2)
                       python lane1.py score OUTDIR [workers]  (build, walk, book, cards)
Educational only - not financial advice."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r5lib as R  # noqa: E402

PAR = "GEN-261021-01-BearDiv-RVolDayle0p47-BarsSinceHODle0-LAM-SPYltm0p25-t1s1-short"
BLK = {"type": "lab", "module": "research/generator/modules/GEN-261021-01-beardiv-lam-short.py", "context": ["spy_fo"],
       "min_adv": 95000000, "window": [1030, 1200], "refire": False}
EXTRA = {PAR: BLK,
         "BD-B2": dict(BLK, module=str(HERE / "modules/GEN-261021-01-BearDiv-R4B2.py"), window=[1000, 1100]),
         "BD-B3": dict(BLK, module=str(HERE / "modules/GEN-261021-01-BearDiv-R4B3.py"), window=[1000, 1200])}
SETUPS = list(EXTRA)


def spy_regime():
    """date -> True when SPY's prior-session close <= SMA20 of the prior 20 daily closes (no dip-buy regime)."""
    parts = []
    for p in (R.T1DATA / "daily.parquet", R.T2 / "data/daily.parquet", R.T3 / "data/daily.parquet"):
        if not p.exists():
            continue
        d = pd.read_parquet(p, columns=["symbol", "date", "close"])
        parts.append(d[d.symbol.astype(str) == "SPY"])
    d = pd.concat(parts); d["date"] = d.date.astype(str)
    d = d[~((d.date >= "2024-11-01") & (d.date <= "2025-02-28"))].drop_duplicates("date").sort_values("date")
    c = d.set_index("date").close.astype(float)
    sma = c.rolling(20).mean()
    prev_ok = (c <= sma).shift(1)     # known at the open of the next session
    return prev_ok.dropna().astype(bool).to_dict()


if __name__ == "__main__":
    mode, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    R.add_extra(EXTRA)
    if mode == "raw":
        win = sys.argv[3]
        if win == "T1":
            import research.history2y.lib as lib
            lib.DATA = R.T1DATA
            ms = [m for m in lib.months() if m not in lib.LOCKED_MONTHS]
            data, head = R.T1DATA, None
        else:
            TT = R.T2 if win == "T2" else R.T3
            ms = sorted(p.name.split("=", 1)[1] for p in (TT / "data/frames").glob("month=*"))
            data, head = TT / "data", TT / "head.parquet"
        for m in ms:
            p = out / f"bdraw_{m}.parquet"
            if p.exists():
                continue
            h = R.raw_month(m, SETUPS, data, head)
            h.to_parquet(p)
            print(m, len(h), flush=True)
    else:
        nw = int(sys.argv[3]) if len(sys.argv) > 3 else 2
        H = pd.concat([pd.read_parquet(p) for p in sorted(out.glob("bdraw_*.parquet"))], ignore_index=True)
        H["setup"] = H.setup.astype(str)
        R.B.no_locked(H.date.unique())
        H = H.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
        specs = {"B1": {"parent": PAR}, "B2": {"parent": "BD-B2"}, "B3": {"parent": "BD-B3"},
                 "W1": {"parent": PAR, "r_frac": 0.5}, "W2": {"parent": PAR, "r_frac": 0.5, "geom": "hold"}}
        reg = spy_regime()
        books = {}
        legs = [("T1", H.date >= "2024-10-01"), ("T2", (H.date >= "2023-01-03") & (H.date <= "2024-09-13")),
                ("T3", H.date <= "2022-12-30")]
        for leg, sel in legs:
            if not sel.any():
                continue
            T = []
            for k, sp in specs.items():
                t = R.E.build(H[sel & (H.setup == sp["parent"])], sp)
                T.append(t.assign(var=k))
                if k == "W2":
                    g = t[t.date.map(reg).fillna(False).astype(bool)]
                    T.append(g.assign(var="W2-R"))
                    T.append(t[~t.date.map(reg).fillna(True).astype(bool)].assign(var="W2-uptrend"))
            T = pd.concat(T, ignore_index=True)
            print(leg, "trades to walk", len(T), flush=True)
            b = R.score_trades(T, workers=nw, cache=leg)
            for k, v in b.items():
                books.setdefault(k, {"L": [], "8": []})
                books[k]["L"].append(v["L"]); books[k]["8"].append(v["8"])
        books = {k: {c: pd.concat(v[c], ignore_index=True) for c in v} for k, v in books.items()}
        pickle.dump(books, open(out / "lane1_books.pkl", "wb"))
        cards = {k: R.card(books, k) for k in books}
        json.dump(cards, open(out / "lane1_cards.json", "w"), indent=1, default=float)
        for k, c in cards.items():
            print(k, {w: (c[w].get("n"), c[w].get("avg"), c[w].get("wo_best"), c[w].get("day_t"), c[w].get("lr8")) for w in c}, flush=True)
