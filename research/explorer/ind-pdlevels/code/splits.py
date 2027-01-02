"""I16 / T1 split sensitivity, step 0 (PREREG "Split sensitivity"): the list of Hunch's 200 names that had a split (forward or reverse) with an ex-date on or after 2025-03-01.
INPUTS ONLY: no label, forward return or R is read here. Run BEFORE any scoring; the list and its count are written to RESULTS/t1_split_names.csv and t1_split_log.txt.
Source 1 (the planned one, defines the list): Alpaca corporate-actions GET (forward_split, reverse_split, unit_split), ex-date 2025-03-01..today.
Source 2 (cross-check only, printed; it is the plan's fallback and defines the list ONLY if source 1 fails): 1Day SIP bars 2025-03-03..2026-12-31, raw against split-adjusted close;
a name whose raw / adjusted ratio is ever off 1 by more than 0.1% had a split after that day.
Alpaca GET only, keys from the environment (never printed or written), one request at a time, <= 70 requests a minute. Nothing before 2025-03-01 is requested.
usage: python splits.py PACK_DIR RESULTS_DIR SCRATCH_DIR      Educational only - not financial advice."""
import json, os, sys, time
from pathlib import Path
import pandas as pd, requests
PK, RES, SC = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); RES.mkdir(exist_ok=True, parents=True); SC.mkdir(exist_ok=True, parents=True)
SYM = json.load(open(PK / "meta.json"))["symbols"]; assert len(SYM) == 200
A, Z = "2025-03-01", str(pd.Timestamp.now(tz="America/New_York").date())
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}; last = [0.0]; nreq = [0]; LOG = []
def say(*a): s = " ".join(str(x) for x in a); LOG.append(s); print(s, flush=True)
def get(url, p):
    for a in range(5):
        w = last[0] + 0.9 - time.time()
        if w > 0: time.sleep(w)
        last[0] = time.time(); nreq[0] += 1
        try:
            r = requests.get(url, params=p, headers=H, timeout=60)
            if r.status_code == 200: return r.json()
            say("http", r.status_code)
            if r.status_code in (400, 403, 404, 422): raise RuntimeError(f"http {r.status_code}")
        except requests.RequestException as e: say("err", type(e).__name__)
        time.sleep(4 * (a + 1))
    raise RuntimeError("gave up")

ca, ok1 = [], True
try:
    for i in range(0, 200, 50):
        tok = None
        while True:
            p = dict(symbols=",".join(SYM[i:i + 50]), types="forward_split,reverse_split,unit_split", start=A, end=Z, limit=1000)
            if tok: p["page_token"] = tok
            j = get("https://data.alpaca.markets/v1/corporate-actions", p)
            for typ, rows in (j.get("corporate_actions") or {}).items():
                for r in rows: ca.append(dict(symbol=r.get("symbol") or r.get("old_symbol"), type=typ, ex_date=r.get("ex_date"), new_rate=r.get("new_rate"), old_rate=r.get("old_rate")))
            tok = j.get("next_page_token")
            if not tok: break
except RuntimeError as e: ok1 = False; say("source 1 (corporate-actions GET) FAILED:", e)
CA = pd.DataFrame(ca, columns=["symbol", "type", "ex_date", "new_rate", "old_rate"])
CA = CA[CA.symbol.isin(SYM) & (CA.ex_date >= A)].sort_values(["symbol", "ex_date"]).reset_index(drop=True)
if ok1: say(f"source 1: corporate-actions GET {A}..{Z}: {len(CA)} split events on {CA.symbol.nunique()} of the 200 names; requests so far {nreq[0]}")

def daily(adj):
    f = SC / f"daily_{adj}.parquet"
    if f.exists(): return pd.read_parquet(f)
    out = []
    for i in range(0, 200, 100):
        tok = None
        while True:
            p = dict(symbols=",".join(SYM[i:i + 100]), timeframe="1Day", start="2025-03-03", end="2026-12-31", limit=10000, adjustment=adj, feed="sip")
            if tok: p["page_token"] = tok
            j = get("https://data.alpaca.markets/v2/stocks/bars", p)
            for s, b in (j.get("bars") or {}).items():
                x = pd.DataFrame(b)[["t", "c"]]; x.insert(0, "symbol", s); out.append(x)
            tok = j.get("next_page_token")
            if not tok: break
    x = pd.concat(out); x["date"] = x.t.str[:10]; x = x[["symbol", "date", "c"]]; assert x.date.min() >= "2025-03-03"; x.to_parquet(f); return x
ok2 = True
try:
    d = daily("raw").merge(daily("split"), on=["symbol", "date"], suffixes=("_raw", "_adj")); d["k"] = d.c_raw / d.c_adj
    g = d.groupby("symbol").agg(days=("k", "size"), kmax=("k", "max"), kmin=("k", "min"), last_off=("date", lambda s: s[(d.loc[s.index, "k"] - 1).abs() > 1e-3].max()))
    S2 = g[(g.kmax > 1.001) | (g.kmin < 0.999)]
    say(f"source 2 (cross-check): daily raw against split-adjusted close 2025-03-03..2026-12-31: {d.symbol.nunique()} names with bars, {len(S2)} with a ratio off 1 by > 0.1% on some day; requests so far {nreq[0]}")
except RuntimeError as e: ok2 = False; say("source 2 FAILED:", e)

if ok1:
    names = sorted(CA.symbol.unique()); src = "corporate-actions GET"
    if ok2:
        s2 = set(S2.index); say("in source 1 not source 2:", sorted(set(names) - s2), "| in source 2 not source 1:", sorted(s2 - set(names)))
        say("(a split with an ex-date after 2026-12-31 or on / before the first bar 2025-03-03 cannot show in source 2; a difference is reported, the list stays source 1's)")
elif ok2: names = sorted(S2.index); src = "fallback: raw against adjusted daily bars"
else: say("NO SPLIT LIST: both sources failed -> the split sensitivity is 'not run'"); (RES / "t1_split_log.txt").write_text("Educational only - not financial advice\n" + "\n".join(LOG) + "\n"); sys.exit(1)
out = pd.DataFrame(dict(symbol=names)); out["source"] = src
if ok1: out = out.merge(CA.groupby("symbol").agg(events=("ex_date", "size"), ex_dates=("ex_date", lambda s: " ".join(s)), types=("type", lambda s: " ".join(s)),
                                               rates_new_for_old=("new_rate", lambda s: " ".join(f"{a}:{b}" for a, b in zip(s, CA.loc[s.index, "old_rate"])))).reset_index(), on="symbol", how="left")
if ok2: out = out.merge(S2[["kmax", "kmin", "last_off"]].rename(columns=dict(kmax="raw_over_adj_max", kmin="raw_over_adj_min", last_off="last_day_off_1")).reset_index(), on="symbol", how="left")
out.to_csv(RES / "t1_split_names.csv", index=False)
say(f"SPLIT LIST ({src}): {len(names)} of 200 names had a split with an ex-date on or after {A}; {200 - len(names)} names kept for the sensitivity"); say("names:", " ".join(names)); say("requests:", nreq[0])
(RES / "t1_split_log.txt").write_text("Educational only - not financial advice\n" + "\n".join(LOG) + "\n")
