"""Batch scorer for the pre-registered SX1-SX4 configs (PREREG.md). Same engine as the pack's score_rule.py: lab frames +
mcf.research.gates.lab_trades (LR8-basis production costs, tod entry multiplier, first qualifying bar per symbol-day),
RANDOM baseline = same symbol-days, a uniformly random in-window bar, same side/geom/costs. Adds a per-config cap of 10
entries per day (earliest first, ties by strength). Locked block never read. Educational only - not financial advice."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as ds
sys.path.insert(0, "/home/user/MCF/research/history2y"); sys.path.insert(0, "/home/user/MCF")
import lib  # noqa
from mcf.research.gates import lab_trades  # noqa

PACK = Path(sys.argv[1]); OUT = Path(sys.argv[2])
LK = ("2024-11-01", "2025-02-28")
PM = pd.read_csv(OUT / "peermap.csv")
ETFS = set(PM.peer_etf) | {"SPY"}
P = pd.read_csv(PACK / "precursors.csv.gz", usecols=["symbol", "date", "liquid", "tradable", "shortable_etb", "pclass"], low_memory=False)
P = P.rename(columns={"shortable_etb": "short_ok"})
assert not P.date.between(*LK).any()
FUNDS = ["lev_long", "inv_broad", "inv_sector", "inv_single", "inv_name"]

CFG = []
for E in (0.5, 0.75):
    for L in (0.25, 0.5):
        for g in ("t1s1", "t1s05"):
            CFG.append(dict(id=f"SX1-E{E}-L{L}-{g}-long", setup="SX1", side="long", geom=g, window=(950, 1130),
                            expr=f"tradable and peer_corr >= 0.4 and em >= {E} and em - sm >= 0.25 and nm >= em + {L} and vwapDistPct > 0 and volumeRatio >= 1.2",
                            strength="nm - em"))
            CFG.append(dict(id=f"SX1-E{E}-L{L}-{g}-short", setup="SX1", side="short", geom=g, window=(950, 1130),
                            expr=f"tradable and short_ok and peer_corr >= 0.4 and em <= -{E} and em - sm <= -0.25 and nm <= em - {L} and vwapDistPct < 0 and volumeRatio >= 1.2",
                            strength="em - nm"))
for E in (0.5, 0.75):
    for G in (0.5, 0.75):
        for g in ("t1s1", "t1s05"):
            CFG.append(dict(id=f"SX2-E{E}-G{G}-{g}-long", setup="SX2", side="long", geom=g, window=(1000, 1200),
                            expr=f"tradable and peer_corr >= 0.5 and peer_beta >= 0.8 and em >= {E} and em - sm >= 0.25 and nm <= em - {G} and nm >= -0.25 and rsi5 >= 50",
                            strength="em - nm"))
            CFG.append(dict(id=f"SX2-E{E}-G{G}-{g}-short", setup="SX2", side="short", geom=g, window=(1000, 1200),
                            expr=f"tradable and short_ok and peer_corr >= 0.5 and peer_beta >= 0.8 and em <= -{E} and em - sm <= -0.25 and nm >= em + {G} and nm <= 0.25 and rsi5 <= 50",
                            strength="nm - em"))
for M in (0.5, 0.75, 1.0):
    for wn, w in (("A", (1030, 1355)), ("B", (1400, 1455))):
        for g in ("t1s1", "t1s05"):
            CFG.append(dict(id=f"SX3-M{M}-{wn}-{g}-long", setup="SX3", side="long", geom=g, window=w,
                            expr=f"liquid and fund and nm >= {M} and vwapDistPct > 0 and dist_hod_atr <= 0.25", strength="nm"))
for K in (1.0, 1.5):
    for V in (1.5, 2.5):
        for g in ("t1s1", "t1s05"):
            CFG.append(dict(id=f"SX4-K{K}-V{V}-{g}-long", setup="SX4", side="long", geom=g, window=(950, 1100),
                            expr=f"tradable and peer_corr >= 0.3 and abs(em) <= 0.3 and resid >= {K} and volumeRatio >= {V} and vwapDistPct > 0 and dist_hod_atr <= 0.25",
                            strength="resid"))
            CFG.append(dict(id=f"SX4-K{K}-V{V}-{g}-short", setup="SX4", side="short", geom=g, window=(950, 1100),
                            expr=f"tradable and short_ok and peer_corr >= 0.3 and abs(em) <= 0.3 and resid <= -{K} and volumeRatio >= {V} and vwapDistPct < 0 and dist_lod_atr <= 0.25",
                            strength="-resid"))
assert len(CFG) == 60, len(CFG)
json.dump(CFG, open(OUT / "configs.json", "w"), indent=1)

COLS = ["symbol", "date", "tod", "close", "fromOpen", "vwapDistPct", "volumeRatio", "rsi5", "dist_hod_atr", "dist_lod_atr", "atr_d"]
COLS += [f"{k}_{s}_{g}" for k in ("r", "win") for s in ("long", "short") for g in ("t1s1", "t1s05")]
rng = np.random.default_rng(7)
TR, RR = [], []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    f = ds.dataset(str(lib.DATA / "frames" / f"month={m}"), format="parquet").to_table(columns=COLS).to_pandas()
    f["symbol"] = f.symbol.astype(str); f["date"] = pd.to_datetime(f.date).dt.strftime("%Y-%m-%d")
    assert not f.date.between(*LK).any()
    f["nm"] = f.fromOpen / (f.atr_d / f.close * 100)
    e = f[f.symbol.isin(ETFS)][["symbol", "date", "tod", "nm"]]
    spy = e[e.symbol == "SPY"][["date", "tod", "nm"]].rename(columns={"nm": "sm"})
    e = e.rename(columns={"symbol": "peer_etf", "nm": "em"})
    f = f.merge(P, on=["symbol", "date"], how="left").merge(PM[["symbol", "peer_etf", "peer_corr", "peer_beta"]], on="symbol", how="left")
    f = f.merge(e, on=["peer_etf", "date", "tod"], how="left").merge(spy, on=["date", "tod"], how="left")
    for b in ["liquid", "tradable", "short_ok"]:
        f[b] = f[b].fillna(False).astype(bool)
    f["fund"] = f.pclass.isin(FUNDS)
    f["resid"] = f.nm - f.peer_beta * f.em
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    key = f.symbol + "|" + f.date
    for c in CFG:
        inw = f.tod.between(*c["window"])
        if c["side"] == "short":
            inw &= f.short_ok
        mask = (inw & f.eval(c["expr"]).fillna(False).astype(bool)).to_numpy()
        t = lab_trades(f, mask, c["side"], c["geom"])
        if not len(t):
            continue
        t["date"] = t.date.astype(str)
        st = f.loc[mask, ["symbol", "date", "tod"]].assign(strength=f.loc[mask].eval(c["strength"]))
        t = t.merge(st, on=["symbol", "date", "tod"], how="left")
        t = t.sort_values(["date", "tod", "strength"], ascending=[True, True, False]).groupby("date").head(10)
        t["cfg"] = c["id"]; TR.append(t)
        sd = set(t.symbol + "|" + t.date)
        cand = f[inw.to_numpy() & key.isin(sd).to_numpy()]
        pick = cand.groupby(["symbol", "date"]).sample(1, random_state=int(rng.integers(1e9))).index
        rm = np.zeros(len(f), bool); rm[pick] = True
        r = lab_trades(f, rm, c["side"], c["geom"]); r["date"] = r.date.astype(str); r["cfg"] = c["id"]; RR.append(r)
    print(m, sum(len(x) for x in TR), flush=True)
    del f
pd.concat(TR).to_csv(OUT / "trades.csv.gz", index=False)
pd.concat(RR).to_csv(OUT / "random.csv.gz", index=False)
print("done")
