"""KH-20 skeptic (universe lens): Live sessions to 2026-11-16 against what the ACTUAL 2-year pull (2026-11-17..20) carried.
BAR STUDY, Live session bars. Educational only - not financial advice."""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF-research/research/kestrel/runs/2027-01-01-KH-survivorship-bend/code")
import skeptic_universe_rates as K
ent = pd.read_csv(f"{K.S}/entities.csv"); E = ent.set_index("symbol")
ses = pd.read_csv(f"{K.S}/sessions.csv"); rep_ok = set(ses[ses.scored_repeat == True].session)
U = K.load("live"); G = K.groups_of(U)
in2y = set(ent[ent.first_pack <= "2026-10-05"].symbol)
# carried by the ACTUAL 2-year pull (2026-11-17..20): the symbol, or its entity / rename successor, is in some 2-year pack
succ = {"INDV": "SUPN", "BKH": "HZN", "MSGS": "MSGK"}
carried = pd.Series(U.symbol.isin(in2y).to_numpy(bool) | U.entity.isin(in2y).to_numpy(bool) | U.symbol.map(lambda s: succ.get(s, "") in in2y).to_numpy(bool), index=U.index)
early = pd.Series((U.session <= "2026-11-16").to_numpy(bool), index=U.index)
drop = early & ~carried
d = U[drop].groupby("symbol").agg(rows=("session", "size"), first=("session", "min"), last=("session", "max"), movers=("y_t", "sum"))
d["status"] = d.index.map(E.list_status.to_dict()); d["first_pack"] = d.index.map(E.first_pack.to_dict())
print(d.to_string())
T = K.rates(G, None); X = K.rates(G, K.mask(U, G, ~drop))
ss = [s for s in T.index if s <= "2026-11-16"]
out = {"dropped": [int(U[drop].entity.nunique()), int(drop.sum())], "sessions": len(ss)}
for c in ("R1", "R2", "R3", "R4", "R5", "R6"):
    ix = [s for s in ss if c not in ("R2", "R3") or s in rep_ok]
    dd = T.loc[ix, c] - X.loc[ix, c]
    out[c] = dict(full=float(T.loc[ix, c].mean()), surv=float(X.loc[ix, c].mean()), rel=float(dd.mean() / X.loc[ix, c].mean()), **K.stat(dd))
json.dump(out, open(f"{K.SC}/actual_nov.json", "w"), indent=1, default=float)
for k, v in out.items(): print(k, {a: round(b, 5) for a, b in v.items()} if isinstance(v, dict) else v)
# ECHO / SATS
A = pd.read_parquet("/home/user/kh20-scratch/scout/assets_2027-01-02.parquet")
print(A[A.symbol.isin(["ECHO", "SATS", "SKYD", "SUPN"])].to_string())
print(ent[ent.symbol.isin(["ECHO", "SATS", "SKYD", "PSKY", "SUPN", "INDV"])][["symbol", "first_pack", "last_pack", "n_pack_sessions", "n_elig_sessions", "list_status"]].to_string())
