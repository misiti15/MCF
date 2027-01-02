"""KH-20 skeptic (meaning lens), script 4. POST-HOC look (1, counted): could the dead names of the WIDER universe be traded?
Alpaca SIP QUOTES sample (GET only; no bars, no orders), 09:49:30-09:50:30 ET, Live session dates 2026-10-06..2026-12-31 only,
for the dead name-sessions of the $5M-floor universe that analyst C did not already sample (ADV20 under $95M), and one kept
control per row (same session, same ADV20 and ATR% bucket, nearest ADV20).  Gate as analyst C: spread <= 30 bp AND spread <=
25% of a 0.25 x ATR14 stop (an assumption).  Keys from the environment, never printed.  Under 50 requests a minute.
Educational only - not financial advice.
"""
import json, os, time
import numpy as np, pandas as pd, requests

SC = "/home/user/kh20-scratch/skeptic_meaning"
RUN = "/home/user/MCF-research/research/kestrel/runs/2027-01-01-KH-survivorship-bend"
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
a = pd.read_parquet(f"{SC}/wide_rows.parquet")
assert a.session.min() >= "2026-10-06" and a.session.max() <= "2026-12-31"
a["atr14"] = a.atrp * a.prev_close
d = a[a.dead & (a.adv20 < 9.5e7)].copy(); d["role"] = "dead"; d["for"] = ""
rows = [d]
for _, r in d.iterrows():
    k = a[(a.session == r.session) & ~a.dead & (a.adv_b == r.adv_b) & (a.atr_b == r.atr_b)].copy()
    if not len(k):
        continue
    k["g"] = (np.log(k.adv20) - np.log(r.adv20)).abs()
    c = k.sort_values(["g", "symbol"]).head(1).drop(columns="g"); c["role"] = "control"; c["for"] = r.symbol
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
    try:
        x = requests.get(f"https://data.alpaca.markets/v2/stocks/{r.symbol}/quotes", headers=H, params=p, timeout=30)
        nreq += 1
        if x.status_code != 200:
            C[key] = {"err": x.status_code}
            if x.status_code == 429:
                time.sleep(20)
        else:
            q = [(b["bp"], b["ap"]) for b in (x.json().get("quotes") or []) if b.get("bp", 0) > 0 and b.get("ap", 0) > b.get("bp", 0)]
            if q:
                bb, aa = np.array(q).T
                C[key] = {"n": len(q), "spread": float(np.median(aa - bb)), "mid": float(np.median((aa + bb) / 2))}
            else:
                C[key] = {"n": 0}
    except Exception as e:  # network fault: recorded, never retried in a loop
        C[key] = {"err": -1}
    json.dump(C, open(cache, "w"))
    time.sleep(max(0, 1.3 - (time.time() - t0)))
for c_ in ("n", "err", "spread", "mid"):
    Q[c_] = [C[f"{s}|{y}"].get(c_, np.nan) for s, y in zip(Q.session, Q.symbol)]
Q["spread_bp"] = 1e4 * Q.spread / Q.mid
Q["frac_stop"] = Q.spread / (0.25 * Q.atr14)
Q["pass_30bp"] = Q.spread_bp <= 30
Q["pass_gate"] = Q.pass_30bp & (Q.frac_stop <= 0.25)
Q.drop(columns=["dead"]).round(5).to_csv(f"{RUN}/skeptic_meaning/wide_dead_quotes.csv", index=False)
ok = Q[Q.n > 0]
res = {"alpaca_requests_this_run": nreq, "rows_asked": len(Q), "rows_with_quotes": len(ok), "errors": Q.err.dropna().astype(int).value_counts().to_dict()}
for role, g in ok.groupby("role"):
    res[role] = dict(rows=len(g), names=int(g.symbol.nunique()), sessions=int(g.session.nunique()), median_bp=float(g.spread_bp.median()),
                     mean_bp=float(g.spread_bp.mean()), p90_bp=float(g.spread_bp.quantile(.9)), pass_30bp=int(g.pass_30bp.sum()), pass_gate=int(g.pass_gate.sum()),
                     movers=int(g.y.sum()), movers_pass_30bp=int((g.y.eq(1) & g.pass_30bp).sum()), movers_pass_gate=int((g.y.eq(1) & g.pass_gate).sum()))
dd = ok[ok.role == "dead"]
res["per_dead_name"] = dd.groupby("symbol").agg(rows=("session", "size"), movers=("y", "sum"), median_bp=("spread_bp", "median"), pass_30bp=("pass_30bp", "sum"),
                                                pass_gate=("pass_gate", "sum"), adv_musd=("adv20", lambda v: v.median() / 1e6)).round(2).reset_index().to_dict("records")
# mover rate among gate-passing rows, dead vs control
for role, g in ok.groupby("role"):
    gp = g[g.pass_gate]
    res[role]["mover_rate_pass_gate_pct"] = float(100 * gp.y.mean()) if len(gp) else None
    res[role]["mover_rate_all_pct"] = float(100 * g.y.mean())
json.dump(res, open(f"{RUN}/skeptic_meaning/wide_dead_quotes.json", "w"), indent=1)
print(json.dumps(res, indent=1))
