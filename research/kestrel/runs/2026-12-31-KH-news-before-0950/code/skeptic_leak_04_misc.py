# Educational only — not financial advice
"""KH-10 leak skeptic, step 4: survivorship counts, Monday / long-window split of the replicated per-session
series (no new configuration: a split of rows already scored), tag-error bound.  Research only."""
import json, os
import numpy as np, pandas as pd
SCR = "/home/user/kh10-scratch"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "skeptic_leak")
res = {"note": "Educational only - not financial advice."}
st = pd.read_csv(os.path.join(RUN, "build", "sessions.csv"))
sc = st[st.good & st.block10.isin(["dev", "holdout"])]
res["pack_symbols_per_scored_session"] = {"min": int(sc.n_symbols.min()), "max": int(sc.n_symbols.max()),
                                          "first": int(sc.n_symbols.iloc[0]), "last": int(sc.n_symbols.iloc[-1])}
U = pd.concat([pd.read_parquet(f"{SCR}/universe10_dev.parquet", columns=["session", "symbol", "hl_any", "y", "kind"]),
               pd.read_parquet(f"{SCR}/locked/universe10_holdout.parquet", columns=["session", "symbol", "hl_any", "y", "kind"])])
U["session"] = U.session.astype(str)
first = pd.read_parquet(f"{SCR}/skl/raw/1min-2026-10-20.parquet", columns=["symbol"]).symbol.astype(str).unique()
last = pd.read_parquet(f"{SCR}/skl/raw/1min-2026-12-23.parquet", columns=["symbol"]).symbol.astype(str).unique()
gone, new = set(first) - set(last), set(last) - set(first)
e_first = set(U.symbol[U.session <= "2026-11-10"])
res["survivorship"] = {"symbols_in_the_2026-10-20_pack": len(first), "in_the_2026-12-23_pack": len(last),
                       "in_first_not_in_last": len(gone), "in_last_not_in_first": len(new),
                       "DEV_eligible_names": len(e_first), "DEV_eligible_names_absent_from_the_last_pack": len(e_first & gone),
                       "their_name_sessions": int(U.symbol.isin(e_first & gone).sum()),
                       "of_which_hl_any": int(U.hl_any[U.symbol.isin(e_first & gone)].sum()),
                       "examples": sorted(e_first & gone)[:20]}
pulled = set(json.load(open(f"{SCR}/news_raw/pulled_symbols.json")))
res["survivorship"]["eligible_names_not_in_the_news_pull"] = int((~U.symbol.isin(pulled)).sum())
na = pd.read_parquet(f"{SCR}/news_all.parquet", columns=["symbol"]).symbol.astype(str)
res["survivorship"]["eligible_names_with_no_item_in_3_months"] = int(len(set(U.symbol) - set(na)))
res["survivorship"]["eligible_names"] = int(U.symbol.nunique())
# Monday split of the replicated series
P = pd.read_csv(os.path.join(OUT, "03_per_session.csv"), index_col=0)
wd = pd.to_datetime(P.index).dayofweek
out = {}
for c in ("A1|holdout", "A2|holdout", "B1|holdout", "B1/net|holdout", "C1|holdout"):
    v = P[c].dropna()
    w = pd.to_datetime(v.index).dayofweek
    out[c] = {"long_window_sessions(Mon+1130)": int((w == 0).sum()), "mean_long": float(v[w == 0].mean()),
              "one_night_sessions": int((w != 0).sum()), "mean_one_night": float(v[w != 0].mean())}
res["long_window_split"] = out
json.dump(res, open(os.path.join(OUT, "04_misc.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
