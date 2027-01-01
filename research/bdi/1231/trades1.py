# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
# 1218: pc.json in scratch = top 10 of the membership_log entry after 2026-12-21 (the list in force on 12-18; card generated 12-18 (asof 12-18)). Betas window 11-03..12-21.
"""BDI 1218 step 1: candidates (membership_log entry after 2026-12-21 (list in force today), top 10) + today's top contenders: MFE/MAE, give-back, loss type by exit, same-symbol
stacking (same underlying, same side, overlapping holds, across setups/accounts; leveraged/inverse ETFs mapped by underlying via
mcf.data symbol map when available). Usage: python trades1.py <scratch>. Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd
S = sys.argv[1].rstrip("/") + "/"; D = "2026-12-31"
T = pd.read_parquet(S + f"T_{D}.parquet"); MEM = json.load(open(S + "pc.json"))["membership"]["10"]["members"]
NM = {"primary": "H", "testing": "G", "testing2": "A", "explore1": "B", "livelab": "C", "testingd": "D", "testinge": "E", "testingf": "F", "gen": "Gen", "graveyard": "GY"}
g = T.groupby(["acct", "strategy"]).R.agg(["count", "sum"]); tops = list(g.sort_values("sum").head(4).index) + list(g.sort_values("sum").tail(3).index)
def show(lab, X):
    gb = X[X.mfe_r >= 1.0]
    print(f"{lab}: n {len(X)} R {X.R.sum():+.2f} avg {X.R.mean():+.3f}; MFE avg {X.mfe_r.mean():+.2f} MAE avg {X.mae_r.mean():+.2f}; "
          f">=+1R MFE {len(gb)} closed avg {gb.R.mean():+.2f} vs MFE {gb.mfe_r.mean():+.2f}; never +0.25R {int((X.mfe_r < 0.25).sum())} ({X[X.mfe_r < 0.25].R.sum():+.2f}R); "
          f"exits " + ", ".join(f"{k} {v['count']}/{v['sum']:+.2f}" for k, v in X.groupby('exit_reason').R.agg(['count', 'sum']).iterrows()))
C = T[T.strategy.isin(MEM) & (T.acct != "graveyard")]
show("CANDIDATES (all homes)", C)
for (a, s), X in C.groupby(["acct", "strategy"]): show(f"  {NM[a]} {s[:60]}", X)
print("TOP CONTENDERS / PILE-UPS")
for a, s in tops: show(f"  {NM[a]} {s[:60]}", T[(T.acct == a) & (T.strategy == s)])
# stacking: same symbol same side overlapping in time, different (acct, setup)
try:
    from mcf.data.etf_map import underlying  # optional
except Exception:
    underlying = lambda s: s
T["und"] = T.symbol.map(underlying); rows = []
for (u, sd), X in T[T.acct != "graveyard"].groupby(["und", "side"]):
    X = X.sort_values("et").reset_index(drop=True)
    for i, r in X.iterrows():
        ov = X[(X.index != i) & (X.et < r.xt) & (X.xt > r.et) & ((X.acct != r.acct) | (X.strategy != r.strategy))]
        if len(ov): rows.append((u, sd, r.acct, r.strategy, r.R))
st = pd.DataFrame(rows, columns=["und", "side", "acct", "strategy", "R"])
rest = T[(T.acct != "graveyard")]
print(f"STACKED lots (9 non-GY, same underlying+side, overlapping, other setup/account): {len(st)} lots {st.R.sum():+.2f}R avg {st.R.mean():+.3f} vs all {rest.R.mean():+.3f}")
print(st.groupby(["und", "side"]).R.agg(["count", "sum"]).sort_values("sum").head(8).round(2).to_string())
print("Educational only - not financial advice.")
