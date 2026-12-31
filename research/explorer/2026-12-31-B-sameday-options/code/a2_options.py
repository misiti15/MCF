"""B22 Analyst 2 - C18 dose pull. For each treated name and each Monday / Wednesday (or holiday-shifted) weekday expiry in 2026:
option volume (calls + puts, contracts) traded ON the expiry day in the contracts that expire that day.
Alpaca GET only (contract list = read-only reference endpoint, as in the data build; daily option bars = market data).
Refuses to run 09:25-16:05 ET. 2026 dates only, so the locked block (2024-11-01..2025-02-28) cannot be touched; lib.guard is still called.
Output (scratch, never committed): b22/options/dose_raw.csv. Educational only - not financial advice."""
import os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

OBARS = "https://data.alpaca.markets/v1beta1/options/bars"


OK = re.compile(r"^[A-Z][A-Z0-9]{0,4}\d{6,7}[CP]\d{8}$")      # the bars endpoint rejects adjusted contracts such as 1NVDA...; they are skipped and counted


def contracts(sym, a, b):
    """All contracts (calls + puts, expired and live) of one underlying expiring a..b: {expiry date: [symbols]}."""
    lib.guard(a, b); out = {}
    for st in ("inactive", "active"):
        p = dict(underlying_symbols=sym, status=st, expiration_date_gte=a, expiration_date_lte=b, limit=10000)
        while True:
            j = lib.get(lib.REF + "options/contracts", p)
            for c in j.get("option_contracts") or []: out.setdefault(c["expiration_date"], set()).add(c["symbol"])
            p["page_token"] = j.get("next_page_token")
            if not p["page_token"]: break
    return out


def one(arg):
    sym, day, allsyms = arg; lib.guard(day, day); syms = sorted(s for s in allsyms if OK.match(s)); vol = 0; ntr = 0; nb = 0
    for i in range(0, len(syms), 100):
        p = dict(symbols=",".join(syms[i:i + 100]), timeframe="1Day", start=day, end=day, limit=10000)
        while True:
            j = lib.get(OBARS, p)
            for s, v in (j.get("bars") or {}).items():
                for b in v:
                    if b["t"][:10] == day: vol += b["v"]; ntr += b.get("n", 0); nb += 1
            p["page_token"] = j.get("next_page_token")
            if not p["page_token"]: break
    return dict(symbol=sym, date=day, n_contracts=len(syms), n_skipped=len(allsyms) - len(syms), n_with_bar=nb, opt_volume=vol, opt_trades=ntr)


def main():
    if lib.market_hours(): raise SystemExit("market hours: no bulk pull")
    p = pd.read_parquet(lib.D + "/panel/panel.parquet", columns=["date", "symbol", "block", "treated", "post", "expiry_day", "weekday"]); lib.guard_dates(p.date)
    q = p[(p.block == "S") & (p.treated == 1) & (p.post == 1) & (p.expiry_day == 1) & p.weekday.isin([0, 2])]      # Monday / Wednesday expiry days after listing
    t = time.time(); C = {s: contracts(s, "2026-02-02", lib.LAST) for s in sorted(q.symbol.unique())}; print("contract lists", lib.N[0], "requests", round(time.time() - t), "s", flush=True)
    jobs = [(s, d, C[s].get(d, set())) for s, d in sorted(set(zip(q.symbol, q.date)))]
    with ThreadPoolExecutor(6) as ex: rows = list(ex.map(one, jobs))
    os.makedirs(lib.D + "/options", exist_ok=True); d = pd.DataFrame(rows); d.to_csv(lib.D + "/options/dose_raw.csv", index=False)
    print(len(d), "expiry days,", lib.N[0], "requests,", round(time.time() - t), "seconds"); print(d.groupby("symbol").agg(n=("date", "size"), contracts=("n_contracts", "median"), vol=("opt_volume", "median"), zero=("opt_volume", lambda x: int((x == 0).sum()))).to_string())


if __name__ == "__main__": main()
