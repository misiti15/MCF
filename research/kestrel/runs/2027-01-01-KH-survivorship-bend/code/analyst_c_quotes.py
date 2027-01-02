"""KH-20 analyst C, POST-HOC descriptive look PH-C1 (counted: 1): would the dropped names pass a live-style
spread gate at the 09:50 decision?  Alpaca SIP QUOTES sample (GET only, no bars, no orders), 09:49:30-09:50:30 ET,
for the 56 S-LIST-dropped eligible name-sessions and 2 kept control names per row (nearest adv20, same session).
Gate (config/default.yaml live block): spread <= 30 bp AND spread <= 25% of the stop distance
(stop distance taken as KH-04's 1R = 0.25 x ATR14).  Keys from the environment, never printed.
Educational only - not financial advice.
"""
import json, os, sys, time
import numpy as np, pandas as pd, requests

S = "/home/user/kh20-scratch/build"
SC = "/home/user/kh20-scratch/analyst_c"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "analyst_c")
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
U = pd.read_parquet(f"{S}/universe_live.parquet", columns=["session", "symbol", "entity", "in_slist", "prev_close", "atr14", "adv20"])
assert U.session.min() >= "2026-10-06"
d = U[~U.in_slist].copy(); d["role"] = "dropped"
rows = [d]
for _, r in d.iterrows():
    k = U[(U.session == r.session) & U.in_slist].copy()
    k["gap"] = (np.log(k.adv20) - np.log(r.adv20)).abs()
    c = k.sort_values(["gap", "symbol"]).head(2).drop(columns="gap"); c["role"] = "control"; c["for"] = r.symbol
    rows.append(c)
Q = pd.concat(rows, ignore_index=True)
cache = f"{SC}/quotes_cache.json"
C = json.load(open(cache)) if os.path.exists(cache) else {}
nreq = 0
for i, r in Q.iterrows():
    key = f"{r.session}|{r.symbol}"
    if key in C:
        continue
    off = "-04:00" if r.session < "2026-11-01" else "-05:00"
    p = dict(start=f"{r.session}T09:49:30{off}", end=f"{r.session}T09:50:30{off}", limit=10000, feed="sip")
    t0 = time.time()
    x = requests.get(f"https://data.alpaca.markets/v2/stocks/{r.symbol}/quotes", headers=H, params=p, timeout=30)
    nreq += 1
    if x.status_code != 200:
        C[key] = {"err": x.status_code}
    else:
        q = [(a["bp"], a["ap"]) for a in (x.json().get("quotes") or []) if a.get("bp", 0) > 0 and a.get("ap", 0) > a.get("bp", 0)]
        if q:
            b, a = np.array(q).T
            C[key] = {"n": len(q), "spread": float(np.median(a - b)), "mid": float(np.median((a + b) / 2))}
        else:
            C[key] = {"n": 0}
    json.dump(C, open(cache, "w"))
    time.sleep(max(0, 1.15 - (time.time() - t0)))   # under 60 requests a minute
Q["n_quotes"] = [C[f"{a}|{b}"].get("n", -1) for a, b in zip(Q.session, Q.symbol)]
Q["err"] = [C[f"{a}|{b}"].get("err") for a, b in zip(Q.session, Q.symbol)]
Q["spread"] = [C[f"{a}|{b}"].get("spread", np.nan) for a, b in zip(Q.session, Q.symbol)]
Q["mid"] = [C[f"{a}|{b}"].get("mid", np.nan) for a, b in zip(Q.session, Q.symbol)]
Q["spread_bp"] = 1e4 * Q.spread / Q.mid
Q["spread_frac_stop"] = Q.spread / (0.25 * Q.atr14)
Q["pass_30bp"] = Q.spread_bp <= 30
Q["pass_gate"] = Q.pass_30bp & (Q.spread_frac_stop <= 0.25)
Q.round(5).to_csv(f"{OUT}/ph_c1_quotes.csv", index=False)
ok = Q[Q.n_quotes > 0]
res = {"alpaca_requests_this_run": nreq, "rows_asked": len(Q), "rows_with_quotes": len(ok), "errors": Q.err.dropna().astype(int).value_counts().to_dict()}
for role, g in ok.groupby("role"):
    res[role] = dict(rows=len(g), names=int(g.symbol.nunique()), sessions=int(g.session.nunique()), median_spread_bp=float(g.spread_bp.median()), mean_spread_bp=float(g.spread_bp.mean()),
                     p90_spread_bp=float(g.spread_bp.quantile(.9)), median_spread_frac_stop=float(g.spread_frac_stop.median()),
                     pass_30bp=int(g.pass_30bp.sum()), pass_full_gate=int(g.pass_gate.sum()))
res["per_dropped_name"] = ok[ok.role == "dropped"].groupby("symbol").agg(rows=("session", "size"), median_spread_bp=("spread_bp", "median"), max_spread_bp=("spread_bp", "max"),
                                                                          median_frac_stop=("spread_frac_stop", "median"), pass_30bp=("pass_30bp", "sum"), pass_gate=("pass_gate", "sum")).round(3).reset_index().to_dict("records")
json.dump(res, open(f"{OUT}/ph_c1_quotes.json", "w"), indent=1)
print(json.dumps(res, indent=1))
