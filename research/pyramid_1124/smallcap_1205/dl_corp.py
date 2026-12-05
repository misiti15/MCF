"""Survivorship patch: old tickers of delisted / renamed names from Alpaca corporate actions (market-data GET), queried
in quarters outside the locked block; their daily bars appended. Educational only - not financial advice."""
import json, pandas as pd, sclib as L
qs = []
for a, b in L.DSEG:
    for s in pd.date_range(a, b, freq="QS"):
        e = min(s + pd.offsets.QuarterEnd(0), pd.Timestamp(b)); qs.append((max(s, pd.Timestamp(a)).strftime("%Y-%m-%d"), e.strftime("%Y-%m-%d")))
rows = []
for a, b in qs:
    L.assert_open(a, b); tok = None
    while True:
        p = {"types": "cash_merger,stock_merger,stock_and_cash_merger,worthless_removal,name_change", "start": a, "end": b, "limit": 1000}
        if tok: p["page_token"] = tok
        j = L.get("https://data.alpaca.markets/v1/corporate-actions", p)
        for k, v in (j.get("corporate_actions") or {}).items():
            for x in v:
                s = x.get("acquiree_symbol") or x.get("old_symbol") or x.get("symbol")
                dt = x.get("effective_date") or x.get("process_date") or x.get("ex_date")
                rows.append((k, s, dt))
        tok = j.get("next_page_token")
        if not tok: break
ca = pd.DataFrame(rows, columns=["kind", "sym", "date"]).dropna()
ca.to_parquet(L.SCD / "corp_actions.parquet", index=False)
t = pd.read_parquet(L.SCD / "symbol_table.parquet")
known = set(t.sym)
ex = sorted({s for s in ca.sym if s.isalpha() and len(s) <= 5 and s not in known and not (len(s) == 5 and s.endswith("X"))})
print("corp actions", len(ca), ca.kind.value_counts().to_dict(), "new old-tickers", len(ex), flush=True)
parts = [L.daily(ex, a, b) for a, b in L.DSEG]
d = pd.concat(parts, ignore_index=True)
assert not d.date.map(L.locked).any()
d.to_parquet(L.SCD / "daily_extra.parquet", index=False)
json.dump(ex, open(L.SCD / "extra_syms.json", "w"))
print("extra with bars", d.sym.nunique(), "rows", len(d))
