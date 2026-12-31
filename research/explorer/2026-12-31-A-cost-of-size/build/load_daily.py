"""A21 cost of size: daily inputs for the model reading M, from files already on the data branches (no Alpaca request).
avg_volume (shares, 20-day mean) and atr_pct (ATR as % of price, 20 days to 2026-12-29) from universe.csv on mcf-data at the
frozen commit; a symbol missing there is taken from mcf-data-gen's file. Prints coverage only; no cost number.
usage: python3 build/load_daily.py  -> _scratch/daily.csv ; or  from load_daily import daily
Educational only - not financial advice."""
import os, io, subprocess, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(HERE + "/.."); RB = os.path.abspath(HERE + "/../../../..")
SRC = (("mcf-data", "04933b4061"), ("mcf-data-gen", "ded84b7cd1"))

def daily():
    out = None
    for b, sha in SRC:
        raw = subprocess.run(["git", "-C", RB, "show", f"{sha}:universe.csv"], capture_output=True, check=True).stdout
        u = pd.read_csv(io.BytesIO(raw), dtype={"symbol": str}, keep_default_na=False, na_values=[""])
        u = u[["symbol", "price", "avg_volume", "atr", "atr_pct", "days", "built_at"]].assign(src=b)
        u = u[(u.avg_volume > 0) & (u.atr_pct > 0)].drop_duplicates("symbol")
        out = u if out is None else pd.concat([out, u[~u.symbol.isin(out.symbol)]], ignore_index=True)
    return out

if __name__ == "__main__":
    d = daily(); d.to_csv(TOP + "/_scratch/daily.csv", index=False)
    print("symbols with inputs", len(d), d.src.value_counts().to_dict(), "| built_at", sorted(d.built_at.unique())[:3], "| days", d.days.value_counts().to_dict())
    t = pd.read_pickle(TOP + "/_scratch/live.pkl"); s = pd.read_csv(TOP + "/sample.csv", dtype={"symbol": str}, keep_default_na=False)
    for name, x in (("population lots", t), ("sample events", s), ("sample entries", s[s.leg == "entry"]), ("sample stops", s[s.leg == "stop"])):
        m = x.symbol.isin(d.symbol)
        print(f"{name:16s} n {len(x):5d}  covered {m.mean():.2%}  symbols {x.symbol.nunique()} ({x.symbol[~m].nunique()} missing: {sorted(x.symbol[~m].unique())})")
    m = s.symbol.isin(d.symbol); print(f"sample entries covered, weighted: {s.weight[m & (s.leg == 'entry')].sum() / s.weight[s.leg == 'entry'].sum():.2%}")
