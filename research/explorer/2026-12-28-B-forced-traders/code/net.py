"""Alpaca GET helper (keys from env, never printed). Refuses any request that touches the locked block. Educational only - not financial advice."""
import os, threading, time, requests
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
B = "https://data.alpaca.markets/v2/stocks/"; L = threading.local(); LOCK = ("2024-11-01", "2025-03-01")
N = [0]
def get(u, p):
    if not hasattr(L, "s"): L.s = requests.Session(); L.s.headers.update(H)
    for a in range(8):
        try:
            r = L.s.get(u, params=p, timeout=60); N[0] += 1
            if r.status_code == 429: time.sleep(5 * (a + 1)); continue
            if r.status_code == 400: raise ValueError(r.text[:200])
            r.raise_for_status(); return r.json()
        except ValueError: raise
        except Exception as e: err = e; time.sleep(1.5 ** a)
    raise RuntimeError(repr(err)[:200])
def pages(kind, syms, start, end, cap=None, **k):
    """All pages of bars / quotes for a list of symbols: {symbol: rows}."""
    assert end[:10] < LOCK[0] or start[:10] >= LOCK[1], ("locked block", start, end)
    p = dict(symbols=",".join(syms), start=start, end=end, feed="sip", limit=10000, **k); out = {}; n = 0
    while True:
        j = get(B + kind, p)
        for s, v in (j.get(kind) or {}).items(): out.setdefault(s, []).extend(v)
        n += 1; p["page_token"] = j.get("next_page_token")
        if not p["page_token"] or (cap and n >= cap): return out
