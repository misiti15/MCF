"""GW11 step 4: 2-year backtest of ST3-rsi5up-short-pm-t1s1-FD and the 3 pre-registered derived ideas (PREREG AMEND-1).
Engine = research/history2y frames + mcf.research.gates.lab_trades (production costs, tod entry costs), window 09:50-15:00,
adv20 >= 95M, first bar per symbol-day, t1s1. Locked months never loaded (lib.months() lists open months only).
Run from /home/user/MCF:  python bt.py OUT_DIR.  Educational only - not financial advice."""
import importlib.util, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF"); sys.path.insert(0, "/home/user/MCF/research/history2y")
from lib import load_month, months, LOCKED_MONTHS
from mcf.research import gates as G
OUT = sys.argv[1]
MOD = "/home/user/MCF/research/bdi/fullday/ST3-rsi5up-short-pm-t1s1-FD.py"
spec = importlib.util.spec_from_file_location("st3", MOD); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
VAR = {"P": [["fo_with", 3.0], ["vwap_against", None], ["gap_against", 1.0]],
       "D1": [["fo_with", 3.0], ["vwap_against", None], ["gap_against", 0.5]],
       "D2": [["fo_with", 2.0], ["vwap_against", None], ["gap_against", 1.0]],
       "D3": [["fo_with", 2.0], ["vwap_against", None], ["gap_against", 0.5]]}
COLS = ["symbol", "date", "tod", "close", "atr_d", "vwapDistPct", "dist_hod_atr", "dist_lod_atr", "dist_pdh_atr", "dist_pdl_atr",
        "rsi5", "rsi", "fromOpen", "gap", "adv20", "r_short_t1s1", "win_short_t1s1", "emaDiff", "macdPct", "volumeRatio",
        "sma50_dist_pct", "sma20_dist_pct", "sma20_slope_pct", "flow3", "buyPressure"]
rows = []
for mo in months():
    assert mo not in LOCKED_MONTHS
    df = load_month(mo, columns=COLS)
    tod, adv = df["tod"].to_numpy(), df["adv20"].fillna(0).to_numpy()
    base = (tod >= 950) & (tod <= 1500) & (adv >= 95_000_000)
    for k, f in VAR.items():
        m.FILTERS = f
        tr = G.lab_trades(df, np.asarray(m.mask(df), bool) & base, "short", "t1s1"); tr["v"] = k; rows.append(tr)
    print(mo, len(df), flush=True); del df
x = pd.concat(rows, ignore_index=True); x["symbol"] = x["symbol"].astype(str); x["date"] = x["date"].astype(str)
assert not ((x.date >= "2024-11-01") & (x.date <= "2025-02-28")).any()
x.to_parquet(f"{OUT}/bt_trades.parquet", index=False); print(x.groupby("v").r.agg(["size", "mean"]))
