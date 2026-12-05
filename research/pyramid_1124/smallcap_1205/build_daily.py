"""Merge daily tables: Alpaca list names + delisted old tickers (merger acquirees / worthless removals only; name-change
old tickers dropped because Alpaca maps their history onto the new ticker). Extra-ticker bars are kept only up to the
delisting date (ticker reuse after it is cut). Educational only - not financial advice."""
import json, pandas as pd, numpy as np, sclib as L
S = L.SCD
d = pd.read_parquet(S / "daily.parquet"); x = pd.read_parquet(S / "daily_extra.parquet")
ca = pd.read_parquet(S / "corp_actions.parquet")
nc = set(ca.loc[ca.kind == "name_changes", "sym"])
gone = ca[ca.kind.isin(["cash_mergers", "stock_mergers", "stock_and_cash_mergers", "worthless_removals"]) & ~ca.sym.isin(nc)]
last = gone.groupby("sym").date.min()          # first delisting event
x = x[x.sym.isin(last.index)]
x = x[x.date < x.sym.map(last)]
x["src"] = "corp_delisted"
t = pd.read_parquet(S / "symbol_table.parquet").drop_duplicates("sym")
st = t.set_index("sym").status
d["src"] = np.where(d.sym.map(st) == "inactive", "alpaca_inactive", np.where(d.sym.isin(["SPY", "IWM"]), "context", "alpaca_active"))
a = pd.concat([d, x], ignore_index=True).sort_values(["sym", "date"]).reset_index(drop=True)
assert not a.date.map(L.locked).any()
a.to_parquet(S / "daily_all.parquet", index=False)
print(a.groupby("src").sym.nunique().to_dict(), len(a))
json.dump({"extra_candidates": int(len(json.load(open(S / 'extra_syms.json')))), "extra_kept": int(x.sym.nunique()),
           "name_change_old_dropped": len(nc)}, open(S / "surv_extra.json", "w"))
