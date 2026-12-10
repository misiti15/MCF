"""Fair RANDOM control for the SX configs: same symbol-day, a uniformly random in-window bar AT OR AFTER the rule's
trigger bar (the pack's RANDOM can pick bars before the trigger, i.e. it rides the very move that made the symbol-day
qualify - look-ahead). Same lab_trades engine, side, geometry, costs. Educational only - not financial advice."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as ds
sys.path.insert(0, "/home/user/MCF/research/history2y"); sys.path.insert(0, "/home/user/MCF")
import lib  # noqa
from mcf.research.gates import lab_trades  # noqa
OUT = Path(sys.argv[1]); LK = ("2024-11-01", "2025-02-28")
CFG = json.load(open(OUT / "configs.json")); T = pd.read_csv(OUT / "trades.csv.gz")
COLS = ["symbol", "date", "tod", "close", "atr_d"] + [f"{k}_{s}_{g}" for k in ("r", "win") for s in ("long", "short") for g in ("t1s1", "t1s05")]
rng = np.random.default_rng(11); RR = []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    f = ds.dataset(str(lib.DATA / "frames" / f"month={m}"), format="parquet").to_table(columns=COLS).to_pandas()
    f["symbol"] = f.symbol.astype(str); f["date"] = pd.to_datetime(f.date).dt.strftime("%Y-%m-%d")
    assert not f.date.between(*LK).any()
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True); f["_i"] = np.arange(len(f))
    Tm = T[T.date.str[:7] == m]
    for c in CFG:
        t = Tm[Tm.cfg == c["id"]][["symbol", "date", "tod"]].rename(columns={"tod": "t0"})
        if not len(t):
            continue
        j = f[f.tod.between(*c["window"])].merge(t, on=["symbol", "date"])
        j = j[j.tod >= j.t0]
        pick = j.groupby(["symbol", "date"]).sample(1, random_state=int(rng.integers(1e9)))._i.to_numpy()
        rm = np.zeros(len(f), bool); rm[pick] = True
        r = lab_trades(f, rm, c["side"], c["geom"]); r["date"] = r.date.astype(str); r["cfg"] = c["id"]; RR.append(r)
    print(m, flush=True)
pd.concat(RR).to_csv(OUT / "random_post.csv.gz", index=False); print("done")
