"""STEADY-1201 mechanism leg: decision-time quoted spreads per symbol from every account journal's signals.info
(spread_bps, written by the runner's realism check), read-only via `git show origin/<data branch>:journal.db`.
Output: spreads_by_symbol.csv (median / p75 spread in bps, n quotes, median by time-of-day band). No secrets.
Educational only - not financial advice."""
import os, sqlite3, subprocess, sys, tempfile
import pandas as pd
from mcf.research.shadow_calib import BRANCHES

OUT = sys.argv[1]; TMP = sys.argv[2]
rows = []
for acct, br in BRANCHES.items():
    raw = subprocess.run(["git", "-C", "/home/user/MCF", "show", f"origin/{br}:journal.db"], capture_output=True).stdout
    if not raw:
        print("no journal", acct); continue
    with tempfile.NamedTemporaryFile(suffix=".db", dir=TMP) as f:
        f.write(raw); f.flush(); del raw
        con = sqlite3.connect(f.name)
        s = pd.read_sql("SELECT day, symbol, info FROM signals WHERE info LIKE '%spread_bps%'", con)
        con.close()
    s["spread_bps"] = s["info"].str.extract(r'"spread_bps": ([\d.]+)')[0].astype(float)
    s["bar_time"] = s["info"].str.extract(r'"bar_time": "(\d+)"')[0]
    s["acct"] = acct
    rows.append(s.drop(columns=["info"]))
    print(acct, len(s), flush=True)
S = pd.concat(rows, ignore_index=True)
S = S[S.spread_bps.notna() & (S.spread_bps > 0)]
S = S.drop_duplicates(["day", "symbol", "bar_time"])           # one quote per symbol-minute across accounts
S["band"] = pd.cut(pd.to_numeric(S.bar_time, errors="coerce"), [0, 1000, 1030, 1500, 2400], labels=["<1000", "1000-1030", "1030-1500", ">=1500"], right=False).astype(str)
g = S.groupby("symbol").spread_bps
T = pd.DataFrame({"n": g.size(), "med_bps": g.median(), "p75_bps": g.quantile(0.75)})
for b in ["<1000", "1000-1030", "1030-1500", ">=1500"]:
    T[f"med_{b}"] = S[S.band == b].groupby("symbol").spread_bps.median()
T.round(3).to_csv(f"{OUT}/spreads_by_symbol.csv")
print("symbols", len(T), "quotes", len(S), "days", S.day.min(), S.day.max())
print(T.loc[[x for x in ["SPY", "QQQ", "IWM", "TQQQ", "SOXL", "XLK", "XLF", "SMH", "TNA", "SQQQ", "AAPL", "NVDA", "TSLA"] if x in T.index]])
